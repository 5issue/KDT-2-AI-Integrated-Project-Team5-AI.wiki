"""Generate Product Variant → K-FIND Food Master candidates.

Only Variant JSON fields, K-FIND Food Master seed, and deterministic route/name
rules are used. Existing crawler FOOD_* mappings are intentionally not read.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd


WIKI_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = WIKI_ROOT.parent / "KDT-2-AI-Integrated-Project-Team5-AI"
VARIANT_GLOB = REPO_ROOT / "crawler" / "output" / "food-concepts" / "variants" / "batch-*.jsonl"
FOOD_CONCEPT_PATH = WIKI_ROOT / "data" / "food-master" / "food_concept_seed_v1.parquet"
OUTPUT_DIR = WIKI_ROOT / "data" / "food-master"


def compact(value: object) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]", "", str(value or "")).lower()


def product_name_for_match(value: object, brand: object) -> str:
    name = re.sub(r"\[[^\]]*\]", " ", str(value or ""))
    if brand:
        name = name.replace(str(brand), " ")
    return compact(name)


def route_from_categories(categories: list[str]) -> tuple[str, str | None]:
    root = categories[0] if categories else ""
    category_path = " > ".join(categories)
    if root in {"채소", "쌀/잡곡", "과일/견과"}:
        return "fresh_crop", None
    if root in {"돼지고기", "한우/육우", "수입육", "달걀"}:
        return "livestock_egg", None
    if root == "닭/오리고기":
        return "livestock_egg", None
    if root == "수산":
        return "seafood_seaweed", None
    if root == "유제품":
        return "dairy_other_animal", None
    if root == "양념/오일":
        return "processed", "basic_processed_food"
    if root == "면/즉석식품/통조림" and "면" in category_path:
        return "processed", "basic_processed_food"
    if root in {"반찬", "양념육", "델리", "밀키트", "간식", "베이커리/디저트", "전통 간식"}:
        return "processed", "product_only_processed"
    return "excluded_or_unknown", None


def allowed_large_categories(route: str) -> set[str]:
    return {
        "fresh_crop": {"01", "02", "04", "05", "06", "07", "08"},
        "livestock_egg": {"09", "10"},
        "seafood_seaweed": {"11", "12"},
        "dairy_other_animal": {"13"},
        "processed": {"01", "02", "03", "14", "18"},
    }.get(route, set())


def category_large_category_hints(categories: list[str], route: str) -> set[str]:
    path = " > ".join(categories)
    if route == "fresh_crop":
        if "근채류" in path:
            return {"02"}
        if "버섯류" in path:
            return {"07"}
        if "전통채소" in path:
            return {"04"}
        if "쌀" in path or "잡곡" in path:
            return {"01"}
    if route == "livestock_egg" and categories and categories[0] == "달걀":
        return {"10"}
    if route == "seafood_seaweed" and "해조" in path:
        return {"12"}
    if route == "processed":
        if len(categories) > 1 and categories[1] == "식용유/오일":
            return {"14"}
        if len(categories) > 2 and ("설탕" in categories[2] or "대체감미료" in categories[2]):
            return {"03"}
        if "분말" in path or "밀가루" in path or "전분" in path or "면" in path:
            return {"01", "02"}
        return {"18"}
    return set()


def parent_matches_category(candidate: dict, category_path: str) -> bool:
    if candidate["source_level"] != "middle_category":
        return True
    candidate_term = compact(candidate["display_name"])
    parent_term = compact(candidate["parent_source_name"])
    category_term = compact(category_path)
    return (
        parent_term in category_term
        or candidate_term in parent_term
        or parent_term == candidate_term
    )


def form_matches_category(candidate: dict, category_path: str, variant_name: str) -> bool:
    category = compact(category_path)
    name = compact(variant_name)
    if ("분말" in category or "전분" in category) and ("전분" in name or "가루" in name):
        states = set(filter(None, str(candidate.get("source_detail_state_names", "")).split("|")))
        return "분말화한것" in states
    return True


def read_variant_records() -> pd.DataFrame:
    products: dict[int, dict] = {}
    variants: list[dict] = []
    for path in sorted(VARIANT_GLOB.parent.glob(VARIANT_GLOB.name)):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record["record_type"] == "product":
                products[int(record["product_id"])] = record
            elif record["record_type"] == "variant":
                variants.append(record)

    rows = []
    for variant in variants:
        page = products.get(int(variant["product_page_id"]))
        if page is None:
            continue
        categories = page.get("categories") or []
        route, processed_scope = route_from_categories(categories)
        rows.append(
            {
                "variant_id": int(variant["variant_id"]),
                "product_page_id": int(variant["product_page_id"]),
                "page_name": page.get("name"),
                "variant_name": variant.get("variant_name"),
                "brand": page.get("brand"),
                "variant_order": variant.get("variant_order"),
                "sale_status": variant.get("sale_status"),
                "category_path": " > ".join(categories),
                "route": route,
                "processed_scope": processed_scope,
                "source_url": variant.get("source_url"),
            }
        )
    return pd.DataFrame(rows).sort_values("variant_id", kind="stable").reset_index(drop=True)


def main() -> None:
    variants = read_variant_records()
    concepts = pd.read_parquet(FOOD_CONCEPT_PATH).copy()
    concepts["_term"] = concepts["display_name"].map(compact)
    concepts = concepts[concepts["_term"].str.len() >= 2].copy()

    option_count = variants.groupby("product_page_id")["variant_name"].transform(
        lambda values: values.map(compact).nunique()
    )
    page_variant_count = variants.groupby("product_page_id")["variant_id"].transform("size")
    variants["option_split_complete"] = (page_variant_count == 1) | (option_count > 1)

    candidate_rows: list[dict] = []
    summary_rows: list[dict] = []
    for variant in variants.to_dict("records"):
        base = {key: variant[key] for key in variants.columns}
        if variant["route"] == "excluded_or_unknown":
            summary_rows.append({**base, "mapping_status": "excluded_or_unknown", "candidate_count": 0})
            continue
        if variant["processed_scope"] == "product_only_processed":
            summary_rows.append({**base, "mapping_status": "product_only", "candidate_count": 0})
            continue
        if not variant["option_split_complete"]:
            summary_rows.append({**base, "mapping_status": "needs_option_split", "candidate_count": 0})
            continue

        name_text = product_name_for_match(variant["variant_name"], variant["brand"])
        allowed = allowed_large_categories(variant["route"])
        hints = category_large_category_hints(
            variant["category_path"].split(" > ") if variant["category_path"] else [],
            variant["route"],
        )
        pool = concepts[concepts["source_large_category_code"].isin(allowed)]
        if hints:
            pool = pool[pool["source_large_category_code"].isin(hints)]
        pool = pool[
            pool.apply(
                lambda candidate: parent_matches_category(
                    candidate.to_dict(), variant["category_path"]
                ),
                axis=1,
            )
        ]
        pool = pool[
            pool.apply(
                lambda candidate: form_matches_category(
                    candidate.to_dict(), variant["category_path"], variant["variant_name"]
                ),
                axis=1,
            )
        ]
        matches = pool[pool["_term"].map(lambda term: term in name_text)].copy()
        if matches.empty:
            summary_rows.append({**base, "mapping_status": "unmapped", "candidate_count": 0})
            continue

        max_length = matches["_term"].str.len().max()
        matches = matches[matches["_term"].str.len() == max_length].sort_values(
            ["food_concept_id"], kind="stable"
        )
        status = "candidate" if len(matches) == 1 else "ambiguous"
        summary_rows.append({**base, "mapping_status": status, "candidate_count": len(matches)})
        for rank, candidate in enumerate(matches.to_dict("records"), start=1):
            candidate_rows.append(
                {
                    **base,
                    "mapping_status": status,
                    "candidate_rank": rank,
                    "matched_term": candidate["display_name"],
                    "match_method": "route_filtered_longest_name_match",
                    "food_concept_id": candidate["food_concept_id"],
                    "food_concept_name": candidate["display_name"],
                    "food_concept_label": (
                        f"{candidate['parent_source_name']} > {candidate['display_name']}"
                        if candidate["source_level"] == "middle_category"
                        and compact(candidate["parent_source_name"])
                        != compact(candidate["display_name"])
                        else candidate["display_name"]
                    ),
                    "kfind_source_level": candidate["source_level"],
                    "kfind_source_code": candidate["source_code"],
                    "kfind_large_category_code": candidate["source_large_category_code"],
                    "kfind_large_category_name": candidate["source_large_category_name"],
                    "kfind_detail_state_names": candidate["source_detail_state_names"],
                }
            )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = pd.DataFrame(summary_rows).sort_values("variant_id", kind="stable")
    candidates = pd.DataFrame(candidate_rows).sort_values(
        ["variant_id", "candidate_rank"], kind="stable"
    )
    variants.to_parquet(OUTPUT_DIR / "variant_input_v1.parquet", index=False)
    summary.to_parquet(OUTPUT_DIR / "variant_food_mapping_summary_v1.parquet", index=False)
    candidates.to_parquet(OUTPUT_DIR / "variant_food_mapping_candidates_v1.parquet", index=False)

    manifest = {
        "input_source": "KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/food-concepts/variants/batch-*.jsonl",
        "food_master_source": "data/food-master/food_concept_seed_v1.parquet",
        "input_product_page_count": int(variants["product_page_id"].nunique()),
        "input_variant_count": int(len(variants)),
        "mapping_status_counts": {
            key: int(value)
            for key, value in summary["mapping_status"].value_counts().sort_index().items()
        },
        "candidate_row_count": int(len(candidates)),
        "confirmed_mapping_count": 0,
    }
    (OUTPUT_DIR / "variant_food_mapping_v1.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
