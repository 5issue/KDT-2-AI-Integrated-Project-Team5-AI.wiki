"""Generate Product Variant → curated Food Concept candidates (v2).

The mapper consumes only approved representative anchors and promoted middle
concepts. Approved middle facets may qualify a representative concept.
Unreviewed middle relations and source anomalies can block AUTO_ACCEPT even
when a single lexical candidate remains.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from build_variant_food_candidates import (
    allowed_large_categories,
    category_large_category_hints,
    compact,
    product_name_for_match,
)


WIKI_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = WIKI_ROOT / "data" / "food-master"
VARIANT_INPUT_PATH = DATA_DIR / "variant_input_v1.parquet"
CONCEPT_PATH = DATA_DIR / "food_concept_curated_v1.parquet"
MIDDLE_REVIEW_PATH = DATA_DIR / "kfind_middle_role_review_v1.parquet"
RAW_PATH = WIKI_ROOT / "inbox" / "kfind_raw_food_observation_v1.parquet"
RULE_VERSION = "variant_food_mapping_v2"


@dataclass
class MatchResult:
    status: str
    candidates: list[dict]
    source_anomaly_conflicts: list[str]
    qualifier_conflicts: list[str]


def category_hints_v2(category_path: str, route: str, variant_name: str) -> set[str]:
    categories = category_path.split(" > ") if category_path else []
    base = category_large_category_hints(categories, route)
    text = compact(f"{category_path} {variant_name}")
    if route == "processed":
        if "전분" in text:
            return {"02"}
        if "가루" in text or "분말" in text:
            return {"01", "02", "18"}
        if "면" in text or "국수" in text:
            return {"01", "02"}
    return base


def source_path(concept: dict) -> str:
    parent = concept["representative_food_name_raw"]
    middle = concept.get("middle_category_name") or ""
    if middle:
        return f"{concept['large_category_name']} > {parent} > {middle}"
    return f"{concept['large_category_name']} > {parent}"


class CuratedMatcher:
    def __init__(self) -> None:
        self.concepts = pd.read_parquet(CONCEPT_PATH).copy()
        self.review = pd.read_parquet(MIDDLE_REVIEW_PATH).copy()
        self.raw = pd.read_parquet(RAW_PATH).copy()
        self.concepts["_display_term"] = self.concepts["display_name"].map(compact)
        self.concepts["_representative_term"] = self.concepts[
            "representative_food_name_raw"
        ].map(compact)
        self.concepts["_middle_term"] = self.concepts["middle_category_name"].map(compact)

        self.rep_concept_lookup = {
            (
                row["large_category_code"],
                row["representative_food_code"],
                row["representative_food_name_raw"],
            ): row
            for row in self.concepts[
                self.concepts["concept_level"].eq("REPRESENTATIVE")
            ].to_dict("records")
        }
        self.approved_facets = self.review[
            self.review["review_status"].eq("RULE_APPROVED")
            & self.review["concept_action"].eq("FACET")
        ].copy()
        self.blocking_relations = self.review[
            ~self.review["review_status"].eq("RULE_APPROVED")
        ].copy()

    def _pool(self, variant: dict) -> pd.DataFrame:
        allowed = allowed_large_categories(variant["route"])
        pool = self.concepts[
            self.concepts["concept_status"].eq("APPROVED")
            & self.concepts["large_category_code"].isin(allowed)
        ].copy()
        hints = category_hints_v2(
            variant.get("category_path", ""), variant["route"], variant["variant_name"]
        )
        if hints:
            pool = pool[pool["large_category_code"].isin(hints)]
        return pool

    def _direct_candidates(self, variant: dict, name_text: str) -> list[dict]:
        candidates: list[dict] = []
        for concept in self._pool(variant).to_dict("records"):
            display_term = compact(concept["display_name"])
            rep_term = compact(concept["representative_food_name_raw"])
            terms = [display_term]
            if concept["concept_level"] == "REPRESENTATIVE" and rep_term != display_term:
                # Derived powder displays must match the derived identity, not
                # merely the raw representative name shared with a fresh branch.
                terms = [display_term]
            elif concept["concept_level"] == "REPRESENTATIVE":
                terms.append(rep_term)
            matched = max((term for term in terms if len(term) >= 2 and term in name_text), key=len, default="")
            if not matched:
                continue
            candidates.append(
                {
                    **concept,
                    "matched_term": matched,
                    "match_method": "direct_curated_name",
                    "matched_facets": [],
                    "match_score": len(matched) * 10
                    + (100 if concept["concept_level"] == "PROMOTED_MIDDLE" else 0),
                }
            )
        return candidates

    def _facet_candidates(self, variant: dict, name_text: str) -> list[dict]:
        candidates: list[dict] = []
        allowed = allowed_large_categories(variant["route"])
        for relation in self.approved_facets.to_dict("records"):
            if relation["large_category_code"] not in allowed:
                continue
            middle_term = compact(relation["middle_category_name"])
            if len(middle_term) < 2 or middle_term not in name_text:
                continue
            rep_key = (
                relation["large_category_code"],
                relation["representative_food_code"],
                relation["representative_food_name_raw"],
            )
            concept = self.rep_concept_lookup.get(rep_key)
            if concept is None:
                continue
            rep_term = compact(relation["representative_food_name_raw"])
            if relation["middle_role"] == "STYLE" and rep_term not in name_text:
                continue
            candidates.append(
                {
                    **concept,
                    "matched_term": relation["middle_category_name"],
                    "match_method": "approved_middle_facet",
                    "matched_facets": [
                        f"{relation['facet_type']}={relation['facet_value']}"
                    ],
                    "match_score": len(middle_term) * 10 + 50,
                }
            )
        return candidates

    def _blocking_conflicts(self, variant: dict, name_text: str) -> tuple[list[str], list[str]]:
        source_anomalies: list[str] = []
        qualifiers: list[str] = []
        allowed = allowed_large_categories(variant["route"])
        for relation in self.blocking_relations.to_dict("records"):
            if relation["large_category_code"] not in allowed:
                continue
            middle_term = compact(relation["middle_category_name"])
            if len(middle_term) < 2 or middle_term not in name_text:
                continue
            path = (
                f"{relation['large_category_name']} > "
                f"{relation['representative_food_name_raw']} > {relation['middle_category_name']}"
            )
            if relation["review_status"] == "HOLD_SOURCE_ANOMALY":
                source_anomalies.append(path)
            elif compact(relation["representative_food_name_raw"]) in name_text:
                qualifiers.append(path)
        return sorted(set(source_anomalies)), sorted(set(qualifiers))

    @staticmethod
    def _deduplicate(candidates: list[dict]) -> list[dict]:
        by_concept: dict[int, dict] = {}
        for candidate in candidates:
            concept_id = int(candidate["food_concept_id"])
            previous = by_concept.get(concept_id)
            if previous is None or candidate["match_score"] > previous["match_score"]:
                by_concept[concept_id] = candidate
            elif previous is not None:
                previous["matched_facets"] = sorted(
                    set(previous["matched_facets"]) | set(candidate["matched_facets"])
                )
        return list(by_concept.values())

    @staticmethod
    def _apply_hierarchy_preference(candidates: list[dict], name_text: str) -> list[dict]:
        promoted = [
            candidate
            for candidate in candidates
            if candidate["concept_level"] == "PROMOTED_MIDDLE"
            and compact(candidate["display_name"]) in name_text
        ]
        if not promoted:
            return candidates
        promoted_parents = {
            (
                candidate["large_category_code"],
                candidate["representative_food_code"],
                candidate["representative_food_name_raw"],
            )
            for candidate in promoted
        }
        composite_matched = any(
            candidate["display_name_rule"] == "MIDDLE_PLUS_REPRESENTATIVE_V1"
            for candidate in promoted
        )
        filtered: list[dict] = []
        for candidate in candidates:
            key = (
                candidate["large_category_code"],
                candidate["representative_food_code"],
                candidate["representative_food_name_raw"],
            )
            if candidate["concept_level"] == "REPRESENTATIVE" and key in promoted_parents:
                continue
            if composite_matched and candidate["concept_level"] == "REPRESENTATIVE":
                # An explicit composite phrase such as 옥수수전분 must beat a
                # raw-food anchor that matched only the middle token 옥수수.
                middle_terms = {
                    compact(item["middle_category_name"])
                    for item in promoted
                    if item["display_name_rule"] == "MIDDLE_PLUS_REPRESENTATIVE_V1"
                }
                if compact(candidate["display_name"]) in middle_terms:
                    continue
            filtered.append(candidate)
        return filtered

    @staticmethod
    def _apply_form_preference(
        candidates: list[dict], variant: dict, name_text: str
    ) -> list[dict]:
        context = compact(f"{variant.get('category_path', '')} {variant['variant_name']}")
        if "전분" in context:
            preferred = [
                candidate
                for candidate in candidates
                if "전분" in compact(candidate["display_name"])
                or candidate["representative_food_name_raw"] == "전분"
            ]
            return preferred or candidates
        if "가루" in context or "분말" in context:
            preferred = [
                candidate
                for candidate in candidates
                if candidate["display_name_rule"] == "POWDER_BRANCH_SUFFIX_V1"
                or "가루" in compact(candidate["display_name"])
            ]
            return preferred or candidates
        return candidates

    @staticmethod
    def _apply_lexical_specificity(candidates: list[dict]) -> list[dict]:
        """Drop a candidate matched only by a substring of a longer match.

        For example, `양배추` must not also yield `배추`. This rule compares
        the terms that actually matched the product text; it does not infer a
        hierarchy that is absent from the curated source.
        """
        matched_terms = [compact(item["matched_term"]) for item in candidates]
        return [
            candidate
            for candidate in candidates
            if not any(
                compact(candidate["matched_term"]) != other
                and compact(candidate["matched_term"]) in other
                for other in matched_terms
            )
        ]

    def match(self, variant: dict) -> MatchResult:
        if variant["route"] == "excluded_or_unknown":
            return MatchResult("EXCLUDED_OR_UNKNOWN", [], [], [])
        if variant.get("processed_scope") == "product_only_processed":
            return MatchResult("PRODUCT_ONLY", [], [], [])
        if not bool(variant.get("option_split_complete", True)):
            return MatchResult("HOLD_NEEDS_REVIEW", [], [], [])

        name_text = product_name_for_match(variant["variant_name"], variant.get("brand"))
        direct = self._direct_candidates(variant, name_text)
        facets = self._facet_candidates(variant, name_text)
        candidates = self._deduplicate(direct + facets)
        candidates = self._apply_hierarchy_preference(candidates, name_text)
        candidates = self._apply_form_preference(candidates, variant, name_text)
        candidates = self._apply_lexical_specificity(candidates)
        source_anomalies, qualifier_conflicts = self._blocking_conflicts(variant, name_text)

        candidates = sorted(
            candidates,
            key=lambda item: (-item["match_score"], int(item["food_concept_id"])),
        )
        if source_anomalies:
            status = "HOLD_SOURCE_ANOMALY"
        elif not candidates:
            status = "UNMAPPED"
        elif len(candidates) > 1:
            status = "AMBIGUOUS"
        elif qualifier_conflicts:
            status = "HOLD_NEEDS_REVIEW"
        else:
            only = candidates[0]
            auto_accept = (
                only["concept_status"] == "APPROVED"
                and not bool(only["source_anomaly_flag"])
            )
            status = "AUTO_ACCEPT" if auto_accept else "HOLD_NEEDS_REVIEW"
        return MatchResult(status, candidates, source_anomalies, qualifier_conflicts)


def option_split_status(variants: pd.DataFrame) -> pd.Series:
    option_count = variants.groupby("product_page_id")["variant_name"].transform(
        lambda values: values.map(compact).nunique()
    )
    page_variant_count = variants.groupby("product_page_id")["variant_id"].transform("size")
    return (page_variant_count == 1) | (option_count > 1)


def candidate_record(base: dict, result: MatchResult, candidate: dict, rank: int) -> dict:
    return {
        **base,
        "mapping_status": result.status,
        "candidate_rank": rank,
        "matched_term": candidate["matched_term"],
        "match_method": candidate["match_method"],
        "matched_facets": "|".join(candidate["matched_facets"]),
        "food_concept_id": candidate["food_concept_id"],
        "food_concept_name": candidate["display_name"],
        "food_concept_level": candidate["concept_level"],
        "food_concept_source_path": source_path(candidate),
        "kfind_large_category_code": candidate["large_category_code"],
        "kfind_large_category_name": candidate["large_category_name"],
        "kfind_representative_food_code": candidate["representative_food_code"],
        "kfind_representative_food_name": candidate["representative_food_name_raw"],
        "kfind_middle_category_code": candidate["middle_category_code"],
        "kfind_middle_category_name": candidate["middle_category_name"],
        "concept_status": candidate["concept_status"],
        "route_compatible": True,
        "source_anomaly_flag": candidate["source_anomaly_flag"],
        "explicit_qualifier_conflict": bool(result.qualifier_conflicts),
        "source_anomaly_conflicts": "|".join(result.source_anomaly_conflicts),
        "qualifier_conflicts": "|".join(result.qualifier_conflicts),
        "rule_version": RULE_VERSION,
    }


REGRESSION_CASES = [
    {
        "case_id": "rejae_doenjang",
        "variant_name": "맛있는 재래식 된장 1kg",
        "brand": "",
        "category_path": "양념/오일 > 양념/장류 > 된장",
        "route": "processed",
        "processed_scope": "basic_processed_food",
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "된장",
        "expected_evidence": "style=재래",
    },
    {
        "case_id": "fresh_sweet_potato",
        "variant_name": "신선 고구마 1kg",
        "brand": "",
        "category_path": "채소 > 근채류 > 고구마",
        "route": "fresh_crop",
        "processed_scope": None,
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "고구마",
        "expected_evidence": "",
    },
    {
        "case_id": "sweet_potato_starch",
        "variant_name": "고구마 전분 400g",
        "brand": "",
        "category_path": "양념/오일 > 분말류 > 밀가루/전분",
        "route": "processed",
        "processed_scope": "basic_processed_food",
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "고구마 전분",
        "expected_evidence": "",
    },
    {
        "case_id": "corn_starch",
        "variant_name": "옥수수 전분 400g",
        "brand": "",
        "category_path": "양념/오일 > 분말류 > 밀가루/전분",
        "route": "processed",
        "processed_scope": "basic_processed_food",
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "옥수수 전분",
        "expected_evidence": "",
    },
    {
        "case_id": "joseon_radish_leaf",
        "variant_name": "조선무 잎",
        "brand": "",
        "category_path": "채소 > 엽채류 > 무청",
        "route": "fresh_crop",
        "processed_scope": None,
        "expected_status": "HOLD_SOURCE_ANOMALY",
        "expected_food_concept": "",
        "expected_evidence": "채소류 > 무청 > 조선무",
    },
    {
        "case_id": "thin_noodle",
        "variant_name": "옛날국수 소면 900g",
        "brand": "",
        "category_path": "면/즉석식품/통조림 > 면 > 국수/우동면",
        "route": "processed",
        "processed_scope": "basic_processed_food",
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "소면",
        "expected_evidence": "",
    },
    {
        "case_id": "fresh_onion",
        "variant_name": "친환경 양파 1kg",
        "brand": "",
        "category_path": "채소 > 양념채소 > 양파",
        "route": "fresh_crop",
        "processed_scope": None,
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "양파",
        "expected_evidence": "",
    },
    {
        "case_id": "onion_powder",
        "variant_name": "양파가루 100g",
        "brand": "",
        "category_path": "양념/오일 > 분말류 > 양념가루",
        "route": "processed",
        "processed_scope": "basic_processed_food",
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "양파 가루",
        "expected_evidence": "",
    },
    {
        "case_id": "fresh_garlic",
        "variant_name": "국산 마늘 200g",
        "brand": "",
        "category_path": "채소 > 양념채소 > 마늘",
        "route": "fresh_crop",
        "processed_scope": None,
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "마늘",
        "expected_evidence": "",
    },
    {
        "case_id": "garlic_powder",
        "variant_name": "마늘가루 100g",
        "brand": "",
        "category_path": "양념/오일 > 분말류 > 양념가루",
        "route": "processed",
        "processed_scope": "basic_processed_food",
        "expected_status": "AUTO_ACCEPT",
        "expected_food_concept": "마늘 가루",
        "expected_evidence": "",
    },
]


def run_regression(matcher: CuratedMatcher) -> pd.DataFrame:
    rows: list[dict] = []
    for index, case in enumerate(REGRESSION_CASES, start=1):
        variant = {
            **case,
            "variant_id": -index,
            "product_page_id": -index,
            "page_name": case["variant_name"],
            "variant_order": 0,
            "sale_status": "test",
            "source_url": "synthetic_regression",
            "option_split_complete": True,
        }
        result = matcher.match(variant)
        actual_names = "|".join(candidate["display_name"] for candidate in result.candidates)
        actual_facets = "|".join(
            facet
            for candidate in result.candidates
            for facet in candidate["matched_facets"]
        )
        actual_evidence = "|".join(
            filter(None, [actual_facets, *result.source_anomaly_conflicts])
        )
        status_match = result.status == case["expected_status"]
        concept_match = (
            not case["expected_food_concept"]
            or case["expected_food_concept"] in actual_names.split("|")
        )
        evidence_match = (
            not case["expected_evidence"]
            or case["expected_evidence"] in actual_evidence
        )
        rows.append(
            {
                "case_id": case["case_id"],
                "input_name": case["variant_name"],
                "expected_status": case["expected_status"],
                "actual_status": result.status,
                "expected_food_concept": case["expected_food_concept"],
                "actual_food_concepts": actual_names,
                "expected_evidence": case["expected_evidence"],
                "actual_evidence": actual_evidence,
                "test_result": "PASS" if status_match and concept_match and evidence_match else "FAIL",
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    variants = pd.read_parquet(VARIANT_INPUT_PATH).copy()
    variants["option_split_complete"] = option_split_status(variants)
    matcher = CuratedMatcher()
    candidate_rows: list[dict] = []
    summary_rows: list[dict] = []

    for variant in variants.to_dict("records"):
        result = matcher.match(variant)
        base = {key: variant[key] for key in variants.columns}
        summary_rows.append(
            {
                **base,
                "mapping_status": result.status,
                "candidate_count": len(result.candidates),
                "source_anomaly_conflicts": "|".join(result.source_anomaly_conflicts),
                "qualifier_conflicts": "|".join(result.qualifier_conflicts),
                "rule_version": RULE_VERSION,
            }
        )
        for rank, candidate in enumerate(result.candidates, start=1):
            candidate_rows.append(candidate_record(base, result, candidate, rank))

    summary = pd.DataFrame(summary_rows).sort_values("variant_id", kind="stable")
    candidates = pd.DataFrame(candidate_rows).sort_values(
        ["variant_id", "candidate_rank"], kind="stable"
    )
    regression = run_regression(matcher)

    summary.to_parquet(DATA_DIR / "variant_food_mapping_summary_v2.parquet", index=False)
    summary.to_csv(
        DATA_DIR / "variant_food_mapping_summary_v2.csv", index=False, encoding="utf-8-sig"
    )
    candidates.to_parquet(
        DATA_DIR / "variant_food_mapping_candidates_v2.parquet", index=False
    )
    candidates.to_csv(
        DATA_DIR / "variant_food_mapping_candidates_v2.csv",
        index=False,
        encoding="utf-8-sig",
    )
    regression.to_parquet(DATA_DIR / "food_concept_regression_v1.parquet", index=False)
    regression.to_csv(
        DATA_DIR / "food_concept_regression_v1.csv", index=False, encoding="utf-8-sig"
    )

    manifest = {
        "rule_version": RULE_VERSION,
        "food_master_source": "data/food-master/food_concept_curated_v1.parquet",
        "input_variant_count": int(len(variants)),
        "mapping_status_counts": {
            str(key): int(value)
            for key, value in summary["mapping_status"].value_counts().sort_index().items()
        },
        "candidate_row_count": int(len(candidates)),
        "auto_accept_count": int(summary["mapping_status"].eq("AUTO_ACCEPT").sum()),
        "confirmed_mapping_count": 0,
        "regression_case_count": int(len(regression)),
        "regression_pass_count": int(regression["test_result"].eq("PASS").sum()),
    }
    (DATA_DIR / "variant_food_mapping_v2.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
