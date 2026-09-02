"""Create a 150-row human-review template for Product Variant mapping v2."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
OUTPUT = DATA / "variant_food_mapping_goldset_v2_150.csv"


def joined_candidates(candidates: pd.DataFrame, column: str) -> pd.Series:
    return candidates.groupby("variant_id")[column].apply(
        lambda values: " | ".join(dict.fromkeys(str(v) for v in values if str(v)))
    )


summary = pd.read_parquet(DATA / "variant_food_mapping_summary_v2.parquet")
candidates = pd.read_parquet(DATA / "variant_food_mapping_candidates_v2.parquet")

summary = summary.copy()
summary["product_name"] = summary["variant_name"].fillna(summary["page_name"])
summary["machine_food_concepts"] = summary["variant_id"].map(
    joined_candidates(candidates, "food_concept_name")
).fillna("")
summary["machine_source_paths"] = summary["variant_id"].map(
    joined_candidates(candidates, "food_concept_source_path")
).fillna("")
summary["machine_facets"] = summary["variant_id"].map(
    joined_candidates(candidates, "matched_facets")
).fillna("")

# Review risky outcomes first, then sample common outcomes. This template is
# deterministic so 100-row and 150-row comparisons can be reproduced later.
quotas = {
    "HOLD_SOURCE_ANOMALY": 7,
    "AMBIGUOUS": 21,
    "HOLD_NEEDS_REVIEW": 22,
    "PRODUCT_ONLY": 15,
    "EXCLUDED_OR_UNKNOWN": 10,
    "UNMAPPED": 30,
    "AUTO_ACCEPT": 45,
}

parts: list[pd.DataFrame] = []
for status, quota in quotas.items():
    pool = summary[summary["mapping_status"].eq(status)].sort_values(
        ["category_path", "product_name", "variant_id"], kind="stable"
    )
    parts.append(pool.head(quota))

gold = pd.concat(parts, ignore_index=True)
if len(gold) < 150:
    remaining = summary[~summary["variant_id"].isin(gold["variant_id"])].sort_values(
        ["mapping_status", "category_path", "product_name", "variant_id"],
        kind="stable",
    )
    gold = pd.concat([gold, remaining.head(150 - len(gold))], ignore_index=True)

gold = gold.head(150).copy()
gold.insert(0, "review_no", range(1, len(gold) + 1))
for column in [
    "expected_route",
    "expected_food_concept",
    "expected_source_path",
    "expected_facets",
    "expected_status",
    "review_reason",
    "reviewer",
]:
    gold[column] = ""

columns = [
    "review_no",
    "variant_id",
    "product_name",
    "category_path",
    "route",
    "mapping_status",
    "machine_food_concepts",
    "machine_source_paths",
    "machine_facets",
    "source_anomaly_conflicts",
    "qualifier_conflicts",
    "expected_route",
    "expected_food_concept",
    "expected_source_path",
    "expected_facets",
    "expected_status",
    "review_reason",
    "reviewer",
]
gold[columns].to_csv(OUTPUT, index=False, encoding="utf-8-sig")
print(f"wrote {len(gold)} rows to {OUTPUT}")
print(gold["mapping_status"].value_counts().to_string())
