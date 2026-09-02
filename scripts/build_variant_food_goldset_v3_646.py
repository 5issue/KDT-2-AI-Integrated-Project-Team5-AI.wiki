"""Build the complete approved goldset from the 150-row and remaining review labels."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
CANDIDATES = DATA / "variant_food_mapping_candidates_v3.parquet"
BASE_GOLDSET = DATA / "variant_food_mapping_goldset_v3_150.csv"
REMAINING_GOLDSET = DATA / "variant_food_mapping_review_remaining_v1.csv"
OUTPUT = DATA / "variant_food_mapping_goldset_v3_646.csv"
MANIFEST_OUTPUT = DATA / "variant_food_mapping_goldset_v3_646.manifest.json"
MD_OUTPUT = ROOT / "docs" / "research" / "2026-08-31-variant-food-master-goldset-v3-646.md"
REVIEW_COLUMNS = [
    "expected_food_concept",
    "expected_source_path",
    "expected_facets",
    "expected_status",
    "review_reason",
    "reviewer",
]


def markdown_value(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    return str(value).replace("|", r"\|").replace("\n", " ").strip()


def candidate_cell(row: pd.Series) -> str:
    value = (
        f"{markdown_value(row['food_concept_id'])} · {markdown_value(row['food_concept_name'])} "
        f"({markdown_value(row['food_concept_source_path'])})"
    )
    facets = markdown_value(row["matched_facets"])
    return f"{value} / 속성={facets}" if facets else value


def answer_cell(row: pd.Series) -> str:
    value = f"{markdown_value(row['expected_status'])} · {markdown_value(row['expected_food_concept'])}"
    path = markdown_value(row["expected_source_path"])
    facets = markdown_value(row["expected_facets"])
    if path:
        value += f" ({path})"
    if facets:
        value += f" / 속성={facets}"
    return value


candidates = pd.read_parquet(CANDIDATES).copy()
candidates["variant_id"] = candidates["variant_id"].astype(str)
if not candidates.candidate_rank.eq(1).all() or candidates.variant_id.duplicated().any():
    raise ValueError("the complete goldset requires exactly one candidate per TARGET variant")

label_frames = []
for source in [BASE_GOLDSET, REMAINING_GOLDSET]:
    labels = pd.read_csv(source, dtype={"variant_id": str}, keep_default_na=False)
    missing = [column for column in ["variant_id", *REVIEW_COLUMNS] if column not in labels.columns]
    if missing:
        raise ValueError(f"missing goldset label columns in {source}: {missing}")
    label_frames.append(labels[["variant_id", *REVIEW_COLUMNS]])
labels = pd.concat(label_frames, ignore_index=True)
if labels.variant_id.duplicated().any():
    raise ValueError("a Product Variant appears in both goldset inputs")
if not labels.expected_status.eq("CONFIRMED").all():
    raise ValueError("the complete goldset only accepts CONFIRMED human labels")

gold = candidates.merge(labels, on="variant_id", how="left", validate="one_to_one")
if gold.expected_status.isna().any():
    missing_ids = gold.loc[gold.expected_status.isna(), "variant_id"].tolist()
    raise ValueError(f"missing human labels for TARGET variants: {missing_ids[:10]}")
if len(labels) != len(gold):
    extra_ids = labels.loc[~labels.variant_id.isin(gold.variant_id), "variant_id"].tolist()
    raise ValueError(f"goldset labels outside current TARGET scope: {extra_ids[:10]}")

for label_column, candidate_column in [
    ("expected_food_concept", "food_concept_id"),
    ("expected_source_path", "food_concept_source_path"),
    ("expected_facets", "matched_facets"),
]:
    if not gold[label_column].astype(str).eq(gold[candidate_column].astype(str)).all():
        raise ValueError(f"current candidate output disagrees with confirmed gold labels: {label_column}")

gold["product_name"] = gold["variant_name"].fillna(gold["page_name"])
gold["machine_food_concepts"] = gold["food_concept_name"]
gold["machine_source_paths"] = gold["food_concept_source_path"]
gold["machine_facets"] = gold["matched_facets"]
gold.insert(0, "review_no", range(1, len(gold) + 1))
gold = gold.sort_values(["scope_class", "category_path", "product_name", "variant_id"], kind="stable")
gold["review_no"] = range(1, len(gold) + 1)

columns = [
    "review_no", "variant_id", "product_name", "category_path", "scope_class", "scope_reason",
    "mapping_status", "machine_food_concepts", "machine_source_paths", "machine_facets",
    "source_anomaly_conflicts", "qualifier_conflicts", *REVIEW_COLUMNS,
]
gold[columns].to_csv(OUTPUT, index=False, encoding="utf-8-sig")

lines = [
    f"# 원물 Food Master 매핑 전체 골드셋 {len(gold)}건",
    "",
    "> TARGET 646건 전체를 사람이 확정한 Product Variant → Food Concept 회귀 기준이다.",
    "> 2026-08-27의 150건 승인과 2026-08-31의 잔여 496건 일괄 승인을 합쳤다.",
    "",
    "| 상품명·카테고리 | 기계 후보 | 골드셋 정답 |",
    "| --- | --- | --- |",
]
for row in gold.itertuples(index=False):
    product = markdown_value(row.product_name)
    category = markdown_value(row.category_path)
    product_and_category = " — ".join(part for part in [product, category] if part)
    row_series = pd.Series(row._asdict())
    lines.append(f"| {product_and_category} | {candidate_cell(row_series)} | {answer_cell(row_series)} |")
MD_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

manifest = {
    "goldset_version": "variant_food_mapping_goldset_v3_646",
    "mapping_rule_version": sorted(gold.mapping_rule_version.dropna().unique().tolist()),
    "target_variant_count": int(len(gold)),
    "confirmed_count": int(gold.expected_status.eq("CONFIRMED").sum()),
    "label_sources": [
        "data/food-master/variant_food_mapping_goldset_v3_150.csv",
        "data/food-master/variant_food_mapping_review_remaining_v1.csv",
    ],
}
MANIFEST_OUTPUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(manifest, ensure_ascii=False, indent=2))
print(f"wrote {len(gold)} rows to {OUTPUT}")
print(f"wrote {len(gold)} rows to {MD_OUTPUT}")
