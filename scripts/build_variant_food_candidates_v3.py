"""Map only Food Master-target Product Variants to curated K-FIND concepts."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from build_variant_food_candidates import compact, product_name_for_match


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
CONCEPTS = DATA / "food_concept_curated_v2.parquet"
REVIEW = DATA / "kfind_rep_middle_policy_assignment_v1.parquet"
SCOPE = DATA / "food_master_scope_v1.parquet"
ALIASES = DATA / "food_concept_alias_v1.csv"
LIVESTOCK_CATEGORY_ANCHORS = DATA / "livestock_category_anchor_v1.csv"
ATTRIBUTE_DEFINITIONS = DATA / "food_attribute_definition_v1.csv"
ATTRIBUTE_POLICIES = DATA / "food_group_attribute_policy_v1.csv"
PRODUCT_ATTRIBUTE_RULES = DATA / "food_product_attribute_rule_v1.csv"
IDENTITY_RESOLUTION = DATA / "kfind_source_identity_resolution_v1.parquet"
CONFIRMED_GOLDSET = DATA / "variant_food_mapping_goldset_v3_646.csv"
RULE_VERSION = "variant_food_mapping_v7"


ALLOWED = {
    "agricultural_raw": {"01", "02", "04", "05", "06", "07", "08"},
    "livestock_egg_raw": {"09", "10"},
    "seafood_seaweed_raw": {"11", "12"},
    "single_animal_food": {"13"},
}


def category_hints(scope_class: str, category_path: str) -> set[str]:
    """Use category only to narrow the K-FIND source group, never as the answer."""
    path = str(category_path or "")
    if scope_class == "agricultural_raw":
        if "근채류" in path:
            # 컬리's 근채류 contains both potato/starch and fresh root crops.
            # Use the explicit potato path for K-FIND 02; sweet potato and
            # other fresh roots belong to the K-FIND vegetable branch (06).
            return {"02"} if "감자" in path else {"06"}
        if "버섯류" in path:
            return {"07"}
        if "전통채소" in path:
            return {"04"}
        if path.startswith("쌀/잡곡"):
            return {"01"}
        if path.startswith("과일/견과"):
            return {"08"}
        return {"06"}
    if scope_class == "livestock_egg_raw":
        return {"10"} if path.startswith("달걀") else {"09"}
    if scope_class == "seafood_seaweed_raw":
        return {"12"} if "해조" in path else {"11"}
    if scope_class == "single_animal_food":
        return {"13"}
    return set()


def source_path(concept: dict) -> str:
    middle = str(concept.get("middle_category_name") or "").strip()
    parent = str(concept["representative_food_name_raw"]).strip()
    large = str(concept["large_category_name"]).strip()
    return f"{large} > {parent} > {middle}" if middle else f"{large} > {parent}"


class ScopeMatcher:
    def __init__(self) -> None:
        self.concepts = pd.read_parquet(CONCEPTS).copy()
        self.review = pd.read_parquet(REVIEW).copy()
        self.aliases = pd.read_csv(ALIASES, keep_default_na=False)
        self.livestock_category_anchors = pd.read_csv(LIVESTOCK_CATEGORY_ANCHORS, keep_default_na=False)
        self.attribute_definitions = pd.read_csv(ATTRIBUTE_DEFINITIONS, keep_default_na=False)
        self.attribute_policies = pd.read_csv(ATTRIBUTE_POLICIES, keep_default_na=False)
        self.product_attribute_rules = pd.read_csv(PRODUCT_ATTRIBUTE_RULES, keep_default_na=False)
        self.attribute_definition_by_key = self.attribute_definitions.set_index("attribute_key").to_dict("index")
        self.allowed_attributes = {
            (str(row["food_group_code"]).zfill(2), row["attribute_key"])
            for row in self.attribute_policies[self.attribute_policies.policy_status.eq("APPROVED")].to_dict("records")
        }
        resolution = pd.read_parquet(IDENTITY_RESOLUTION)
        confirmed_branch_keys = {
            (row["large_category_code"], row["representative_food_code"], row["representative_food_name_raw"])
            for row in resolution[
                resolution.source_identity_status.isin(
                    ["CONFIRMED_UNIQUE_CODE", "CONFIRMED_NORMALIZED_MERGE", "CONFIRMED_INTERNAL_BRANCH_CODE"]
                )
            ].to_dict("records")
        }
        self.concepts = self.concepts[
            self.concepts.apply(
                lambda row: (
                    row["large_category_code"],
                    row["representative_food_code"],
                    row["representative_food_name_raw"],
                )
                in confirmed_branch_keys,
                axis=1,
            )
        ].copy()
        self.concepts["_display"] = self.concepts.food_concept_name.map(compact)
        self.rep_lookup = {
            (r["large_category_code"], r["representative_food_code"], r["representative_food_name_raw"]): r
            for r in self.concepts[self.concepts.concept_level.eq("REPRESENTATIVE")].to_dict("records")
        }
        self.facets = self.review[
            self.review.review_status.eq("HUMAN_APPROVED") & self.review.concept_action.eq("FACET")
        ]
        self.blocking = self.review[~self.review.review_status.eq("HUMAN_APPROVED")]

    def _pool(self, scope_class: str) -> pd.DataFrame:
        return self.concepts[
            self.concepts.concept_status.eq("APPROVED")
            & self.concepts.large_category_code.isin(ALLOWED[scope_class])
        ].copy()

    def _pool_for_variant(self, variant: dict) -> pd.DataFrame:
        # Retail taxonomy and K-FIND taxonomy do not align one-to-one: e.g.
        # 컬리 근채류 → K-FIND 채소류(당근), 컬리 과일/견과 → K-FIND
        # 채소류(토마토).  Category is therefore a ranking signal, never a
        # candidate-elimination rule.
        return self._pool(variant["scope_class"])

    @staticmethod
    def _category_bonus(concept: dict, hints: set[str]) -> int:
        return 20 if hints and concept["large_category_code"] in hints else 0

    def _direct(self, variant: dict, name: str) -> list[dict]:
        out = []
        hints = category_hints(variant["scope_class"], variant.get("category_path", ""))
        for c in self._pool_for_variant(variant).to_dict("records"):
            display = compact(c["food_concept_name"])
            rep = compact(c["representative_food_name_raw"])
            terms = [display]
            if c["concept_level"] == "REPRESENTATIVE" and display == rep:
                terms.append(rep)
            matched = max((t for t in terms if len(t) >= 2 and t in name), key=len, default="")
            if matched:
                out.append({**c, "matched_term": matched, "match_method": "curated_name", "matched_facets": [], "score": len(matched) * 10 + self._category_bonus(c, hints) + (100 if c["concept_level"] == "PROMOTED_MIDDLE" else 0)})
        return out

    def _alias(self, variant: dict, name: str) -> list[dict]:
        """Map reviewed retail vocabulary without changing K-FIND source labels."""
        out = []
        category = compact(variant.get("category_path", ""))
        concept_by_id = self.concepts.set_index("food_concept_id").to_dict("index")
        concept_by_name = {
            compact(row["food_concept_name"]): row
            for row in self.concepts.to_dict("records")
            if row["concept_level"] == "REPRESENTATIVE"
            or row["concept_level"] == "PROMOTED_MIDDLE"
        }
        hints = category_hints(variant["scope_class"], variant.get("category_path", ""))
        for alias in self.aliases[self.aliases.alias_status.eq("APPROVED")].to_dict("records"):
            term = compact(alias["alias"])
            required_category = compact(alias.get("required_category_term", ""))
            # Most aliases match the normalized sale name.  A reviewed
            # ``category_synonym`` may also use an explicit retail taxonomy
            # label: this covers brands such as 도드람한돈 where the product
            # name itself contains only the cut and the domestic-pork fact is
            # supplied by the validated category path.
            category_match = alias.get("alias_kind") == "category_synonym" and term in category
            if (term not in name and not category_match) or (required_category and required_category not in category):
                continue
            # Alias IDs are provenance hints only: curated Concept IDs can be
            # reissued when the master is regenerated.  Resolve by the
            # explicit current display name whenever it is present.
            concept = concept_by_name.get(compact(alias.get("food_concept_name", "")))
            if concept is None:
                concept = concept_by_id.get(int(alias["food_concept_id"]))
            if concept is None or concept["large_category_code"] not in ALLOWED[variant["scope_class"]]:
                continue
            concept = {**concept, "alias_source_food_concept_id": int(alias["food_concept_id"])}
            facets = []
            if alias.get("facet_type"):
                facets.append(f"{alias['facet_type']}={alias['facet_value']}")
            # Category-only evidence is intentionally weaker than a sale-name
            # cut alias. Otherwise the generic category synonym ``돼지고기``
            # would outrank ``삼겹살`` and hide its selector.
            alias_term_score = 0 if alias.get("alias_kind") == "category_synonym" else len(term) * 10
            out.append({**concept, "matched_term": alias["alias"], "match_method": "approved_alias", "matched_facets": facets, "score": alias_term_score + self._category_bonus(concept, hints) + 40})
        return out

    def _livestock_category_anchor(self, variant: dict) -> list[dict]:
        """Anchor livestock species from an approved, exact retail path prefix.

        Agricultural category labels remain ranking evidence because their
        taxonomy often differs from K-FIND.  Livestock's explicit species
        branches are different: ``한우/육우 > 육우`` and ``수입산 돼지고기``
        state the animal identity even when a product name says only
        ``절단 국거리`` or ``삼겹살``.  Brand is never used as this anchor.
        """
        if variant["scope_class"] != "livestock_egg_raw":
            return []
        path = str(variant.get("category_path", "")).strip()
        concept_by_name = {
            compact(row["food_concept_name"]): row
            for row in self.concepts.to_dict("records")
            if row["concept_level"] in {"REPRESENTATIVE", "PROMOTED_MIDDLE"}
        }
        hints = category_hints(variant["scope_class"], path)
        out = []
        for anchor in self.livestock_category_anchors[
            self.livestock_category_anchors.anchor_status.eq("APPROVED")
        ].to_dict("records"):
            prefix = str(anchor["category_path_prefix"]).strip()
            if path != prefix and not path.startswith(prefix + " > "):
                continue
            concept = concept_by_name.get(compact(anchor["food_concept_name"]))
            if concept is None or concept["large_category_code"] not in ALLOWED[variant["scope_class"]]:
                continue
            facets = []
            if anchor.get("facet_type"):
                facets.append(f"{anchor['facet_type']}={anchor['facet_value']}")
            out.append(
                {
                    **concept,
                    "matched_term": prefix,
                    "match_method": "livestock_category_anchor",
                    "matched_facets": facets,
                    "score": 60 + self._category_bonus(concept, hints),
                }
            )
        return out

    def _facet(self, variant: dict, name: str) -> list[dict]:
        out = []
        for rel in self.facets.to_dict("records"):
            if rel["large_category_code"] not in ALLOWED[variant["scope_class"]]:
                continue
            middle = compact(rel["middle_category_name"])
            if len(middle) < 2 or middle not in name:
                continue
            key = (rel["large_category_code"], rel["representative_food_code"], rel["representative_food_name_raw"])
            c = self.rep_lookup.get(key)
            if c is None:
                continue
            hints = category_hints(variant["scope_class"], variant.get("category_path", ""))
            facet_value = rel.get("facet_value")
            if facet_value is None or pd.isna(facet_value) or not str(facet_value).strip():
                facet_value = rel["middle_category_name"]
            out.append({**c, "matched_term": rel["middle_category_name"], "match_method": "approved_facet", "matched_facets": [f"{rel['facet_type']}={facet_value}"], "score": len(middle) * 10 + self._category_bonus(c, hints) + 50})
        return out

    def _conflicts(self, variant: dict, name: str) -> tuple[list[str], list[str]]:
        anomalies, qualifiers = [], []
        for rel in self.blocking.to_dict("records"):
            if rel["large_category_code"] not in ALLOWED[variant["scope_class"]]:
                continue
            middle = compact(rel["middle_category_name"])
            if len(middle) < 2 or middle not in name:
                continue
            path = f"{rel['large_category_name']} > {rel['representative_food_name_raw']} > {rel['middle_category_name']}"
            if rel["review_status"] == "HOLD_SOURCE_ANOMALY":
                anomalies.append(path)
        return sorted(set(anomalies)), sorted(set(qualifiers))

    def _apply_product_attributes(self, variant: dict, name: str, candidates: list[dict]) -> list[dict]:
        """Attach reviewed cut/peel/trim rules to an already matched raw food.

        These rules never create a Food Concept candidate.  They only preserve
        a product's preparation state after identity has been resolved.
        """
        applicable = self.product_attribute_rules[
            self.product_attribute_rules.rule_status.eq("APPROVED")
            & self.product_attribute_rules.scope_class.eq(variant["scope_class"])
        ].to_dict("records")
        for candidate in candidates:
            selected: dict[str, dict] = {}
            for rule in applicable:
                if str(rule["food_group_code"]).zfill(2) != str(candidate["large_category_code"]).zfill(2):
                    continue
                required_name = compact(rule.get("required_food_concept_name", ""))
                if required_name and required_name != compact(candidate["food_concept_name"]):
                    continue
                term = compact(rule["match_term"])
                if not term or term not in name:
                    continue
                key = rule["attribute_key"]
                previous = selected.get(key)
                if previous is None or len(term) > len(compact(previous["match_term"])):
                    selected[key] = rule
            existing = {attribute["attribute_key"] for attribute in candidate["matched_attributes"]}
            for key, rule in selected.items():
                if key in existing:
                    continue
                candidate["matched_facets"].append(f"{key}={rule['attribute_value']}")
                candidate["matched_attributes"].append({
                    "attribute_key": key, "attribute_value": rule["attribute_value"],
                    "evidence_method": "approved_product_attribute_rule", "evidence_term": rule["match_term"],
                })
            candidate["matched_facets"] = sorted(candidate["matched_facets"])
            candidate["matched_attributes"] = sorted(candidate["matched_attributes"], key=lambda x: x["attribute_key"])
        return candidates

    @staticmethod
    def _terminal_head_guard(name: str, candidates: list[dict]) -> list[dict]:
        """Do not mistake modifiers in a compound food name for another food.

        대추방울토마토 is a tomato product, not a product containing the
        fruit 대추.  This guard is deliberately small and reviewable; broader
        vocabulary belongs in the alias table rather than fuzzy substring code.
        """
        if "토마토" in name:
            return [c for c in candidates if compact(c["representative_food_name_raw"]) == "토마토"]
        if "호박고구마" in name:
            return [c for c in candidates if compact(c["representative_food_name_raw"]) == "고구마"]
        if "파프리카" in name:
            return [c for c in candidates if compact(c["food_concept_name"]).startswith("파프리카")]
        return candidates

    @staticmethod
    def _dedupe(candidates: list[dict]) -> list[dict]:
        result: dict[int, dict] = {}
        for c in candidates:
            key = int(c["food_concept_id"])
            if key not in result:
                result[key] = {**c, "_facet_scores": {}}
            current = result[key]
            # Preserve independent selector dimensions (e.g. category-derived
            # origin plus name-derived part), but retain only the most specific
            # value when two aliases propose the same facet type.
            for facet in c["matched_facets"]:
                facet_type = facet.split("=", 1)[0]
                previous = current["_facet_scores"].get(facet_type)
                if previous is None or c["score"] > previous[0]:
                    current["_facet_scores"][facet_type] = (
                        c["score"],
                        facet,
                        c["match_method"],
                        c["matched_term"],
                    )
            if c["score"] > current["score"]:
                result[key] = {**c, "_facet_scores": current["_facet_scores"]}
        deduped = []
        for candidate in result.values():
            facet_evidence = candidate.pop("_facet_scores")
            candidate["matched_facets"] = sorted(value[1] for value in facet_evidence.values())
            candidate["matched_attributes"] = [
                {
                    "attribute_key": facet_type,
                    "attribute_value": value[1].split("=", 1)[1],
                    "evidence_method": value[2],
                    "evidence_term": value[3],
                }
                for facet_type, value in sorted(facet_evidence.items())
            ]
            deduped.append(candidate)
        return deduped

    @staticmethod
    def _prefer_category_branch(variant: dict, candidates: list[dict]) -> list[dict]:
        """Resolve duplicate canonical names across source branches.

        Category is not a general answer to a mapping question.  It is,
        however, a safe tie-breaker when the *same* canonical name occurs in
        multiple K-FIND branches (e.g. fresh ``고구마`` vs starch ``고구마``).
        Distinct names such as ``호박`` and ``고구마`` remain candidates for
        human review when both occur in one retail name.
        """
        hints = category_hints(variant["scope_class"], variant.get("category_path", ""))
        if not hints:
            return candidates
        groups: dict[str, list[dict]] = {}
        for candidate in candidates:
            groups.setdefault(compact(candidate["food_concept_name"]), []).append(candidate)
        result: list[dict] = []
        for group in groups.values():
            hinted = [c for c in group if c["large_category_code"] in hints]
            result.extend(hinted if hinted else group)
        return result

    @staticmethod
    def _specific(candidates: list[dict]) -> list[dict]:
        terms = [compact(c["matched_term"]) for c in candidates]
        return [c for c in candidates if not any(compact(c["matched_term"]) != other and compact(c["matched_term"]) in other for other in terms)]

    def match(self, variant: dict) -> tuple[str, list[dict], list[str], list[str]]:
        if not bool(variant.get("option_split_complete", True)):
            return "HOLD_NEEDS_REVIEW", [], [], []
        name = product_name_for_match(variant["variant_name"], variant.get("brand"))
        candidates = self._dedupe(
            self._direct(variant, name)
            + self._alias(variant, name)
            + self._livestock_category_anchor(variant)
            + self._facet(variant, name)
        )
        candidates = self._apply_product_attributes(variant, name, candidates)
        candidates = self._terminal_head_guard(name, candidates)
        candidates = self._prefer_category_branch(variant, candidates)
        promoted = [c for c in candidates if c["concept_level"] == "PROMOTED_MIDDLE" and compact(c["food_concept_name"]) in name]
        if promoted:
            parents = {(c["large_category_code"], c["representative_food_code"], c["representative_food_name_raw"]) for c in promoted}
            candidates = [c for c in candidates if not (c["concept_level"] == "REPRESENTATIVE" and (c["large_category_code"], c["representative_food_code"], c["representative_food_name_raw"]) in parents)]
            # A reviewed rice subtype such as 백진주 is more specific than the
            # retail-default ``쌀 → 멥쌀`` fallback. Its K-FIND source branch
            # can be historically misleading, so do not reintroduce either
            # generic rice child merely because the sale name also says 쌀.
            explicit_rice_subtype = any(c["large_category_code"] == "01" for c in promoted)
            if explicit_rice_subtype:
                candidates = [
                    c for c in candidates
                    if not (c["concept_level"] == "REPRESENTATIVE" and c["food_concept_name"] in {"멥쌀", "찹쌀"})
                ]
        candidates = self._specific(candidates)
        anomalies, qualifiers = self._conflicts(variant, name)
        candidates = sorted(candidates, key=lambda c: (-c["score"], int(c["food_concept_id"])))
        if anomalies:
            status = "HOLD_SOURCE_ANOMALY"
        elif not candidates:
            status = "UNMAPPED"
        elif len(candidates) > 1:
            status = "AMBIGUOUS"
        elif qualifiers:
            status = "HOLD_NEEDS_REVIEW"
        else:
            status = "CANDIDATE"
        return status, candidates, anomalies, qualifiers


scope = pd.read_parquet(SCOPE).copy()
target = scope[scope.scope_decision.eq("TARGET")].copy()
matcher = ScopeMatcher()
summary_rows, candidate_rows, attribute_rows = [], [], []
for variant in target.to_dict("records"):
    status, candidates, anomalies, qualifiers = matcher.match(variant)
    base = {k: variant[k] for k in target.columns}
    summary_rows.append({**base, "mapping_status": status, "candidate_count": len(candidates), "source_anomaly_conflicts": "|".join(anomalies), "qualifier_conflicts": "|".join(qualifiers), "mapping_rule_version": RULE_VERSION})
    for rank, c in enumerate(candidates, 1):
        candidate_rows.append({**base, "mapping_status": status, "candidate_rank": rank, "matched_term": c["matched_term"], "match_method": c["match_method"], "matched_facets": "|".join(c["matched_facets"]), "food_concept_id": c["food_concept_id"], "food_concept_name": c["food_concept_name"], "food_concept_level": c["concept_level"], "food_concept_source_path": source_path(c), "kfind_large_category_code": c["large_category_code"], "kfind_large_category_name": c["large_category_name"], "kfind_representative_food_code": c["representative_food_code"], "kfind_representative_food_name": c["representative_food_name_raw"], "kfind_middle_category_code": c["middle_category_code"], "kfind_middle_category_name": c["middle_category_name"], "source_anomaly_conflicts": "|".join(anomalies), "qualifier_conflicts": "|".join(qualifiers), "mapping_rule_version": RULE_VERSION})
        for attribute in c["matched_attributes"]:
            attribute_key = attribute["attribute_key"]
            definition = matcher.attribute_definition_by_key.get(attribute_key)
            if definition is None:
                raise ValueError(f"undefined food attribute: {attribute_key}")
            policy_key = (str(c["large_category_code"]).zfill(2), attribute_key)
            if policy_key not in matcher.allowed_attributes:
                raise ValueError(f"attribute not allowed for food group: {policy_key}")
            attribute_rows.append(
                {
                    "variant_id": variant["variant_id"],
                    "candidate_rank": rank,
                    "food_concept_id": c["food_concept_id"],
                    "food_concept_name": c["food_concept_name"],
                    "food_group_code": c["large_category_code"],
                    "food_group_name": c["large_category_name"],
                    "attribute_key": attribute_key,
                    "attribute_role": definition["default_role"],
                    "value_kind": "enum",
                    "value_code": "",
                    "value_text": attribute["attribute_value"],
                    "value_number": None,
                    "value_min": None,
                    "value_max": None,
                    "unit_code": "",
                    "evidence_method": attribute["evidence_method"],
                    "evidence_term": attribute["evidence_term"],
                    "attribute_status": status,
                    "mapping_rule_version": RULE_VERSION,
                }
            )

summary = pd.DataFrame(summary_rows).sort_values("variant_id", kind="stable")
candidates = pd.DataFrame(candidate_rows).sort_values(["variant_id", "candidate_rank"], kind="stable")
attributes = pd.DataFrame(attribute_rows).sort_values(
    ["variant_id", "candidate_rank", "attribute_key"], kind="stable"
)
summary.to_parquet(DATA / "variant_food_mapping_summary_v3.parquet", index=False)
summary.to_csv(DATA / "variant_food_mapping_summary_v3.csv", index=False, encoding="utf-8-sig")
candidates.to_parquet(DATA / "variant_food_mapping_candidates_v3.parquet", index=False)
candidates.to_csv(DATA / "variant_food_mapping_candidates_v3.csv", index=False, encoding="utf-8-sig")
attributes.to_parquet(DATA / "variant_food_mapping_attributes_v1.parquet", index=False)
attributes.to_csv(DATA / "variant_food_mapping_attributes_v1.csv", index=False, encoding="utf-8-sig")
confirmed_mapping_count = 0
if CONFIRMED_GOLDSET.exists():
    confirmed_goldset = pd.read_csv(CONFIRMED_GOLDSET, dtype={"variant_id": str}, keep_default_na=False)
    confirmed_mapping_count = int(confirmed_goldset.expected_status.eq("CONFIRMED").sum())

manifest = {
    "rule_version": RULE_VERSION,
    "scope_source": "data/food-master/food_master_scope_v1.parquet",
    "scope_rule_version": "food_master_scope_v2",
    "source_identity_resolution": "data/food-master/kfind_source_identity_resolution_v1.parquet",
    "target_variant_count": int(len(target)),
    "mapping_status_counts": {str(k): int(v) for k, v in summary.mapping_status.value_counts().sort_index().items()},
    "candidate_row_count": int(len(candidates)),
    "attribute_row_count": int(len(attributes)),
    "attribute_definition": "data/food-master/food_attribute_definition_v1.csv",
    "attribute_policy": "data/food-master/food_group_attribute_policy_v1.csv",
    "confirmed_mapping_count": confirmed_mapping_count,
    "confirmed_goldset_source": "data/food-master/variant_food_mapping_goldset_v3_646.csv",
}
(DATA / "variant_food_mapping_v3.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(manifest, ensure_ascii=False, indent=2))
