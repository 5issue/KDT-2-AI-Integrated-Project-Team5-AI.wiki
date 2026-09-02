"""Build a human-review set for TARGET variants not in the confirmed 150-row goldset."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
INPUT = DATA / "variant_food_mapping_candidates_v3.parquet"
CONFIRMED_GOLDSET = DATA / "variant_food_mapping_goldset_v3_150.csv"
CSV_OUTPUT = DATA / "variant_food_mapping_review_remaining_v1.csv"
MD_OUTPUT = ROOT / "docs" / "research" / "2026-08-31-variant-food-master-review-remaining-496.md"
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
    concept_id = markdown_value(row["food_concept_id"])
    concept_name = markdown_value(row["food_concept_name"])
    source_path = markdown_value(row["food_concept_source_path"])
    matched_term = markdown_value(row["matched_term"])
    method = markdown_value(row["match_method"])
    facets = markdown_value(row["matched_facets"])
    parts = [f"{concept_id} · {concept_name} ({source_path})"]
    if matched_term:
        parts.append(f"일치어={matched_term}")
    if method:
        parts.append(f"근거={method}")
    if facets:
        parts.append(f"속성={facets}")
    return " / ".join(parts)


def answer_cell(row: pd.Series) -> str:
    expected = markdown_value(row["expected_food_concept"])
    if not expected:
        return ""
    status = markdown_value(row["expected_status"])
    path = markdown_value(row["expected_source_path"])
    facets = markdown_value(row["expected_facets"])
    parts = [f"{status} · {expected}" if status else expected]
    if path:
        parts.append(path)
    if facets:
        parts.append(f"속성={facets}")
    return " / ".join(parts)


candidates = pd.read_parquet(INPUT).copy()
confirmed = pd.read_csv(CONFIRMED_GOLDSET, dtype={"variant_id": str}, keep_default_na=False)
candidates["variant_id"] = candidates["variant_id"].astype(str)
confirmed_ids = set(confirmed["variant_id"])

remaining = candidates[~candidates["variant_id"].isin(confirmed_ids)].copy()
target_count = candidates["variant_id"].nunique()
remaining = remaining.sort_values(
    ["scope_class", "category_path", "variant_name", "variant_id", "candidate_rank"],
    kind="stable",
)

counts = remaining.groupby("variant_id").size()
if not counts.eq(1).all():
    raise ValueError("The v6 target mapper must have exactly one candidate row per remaining variant.")

remaining.insert(0, "review_no", range(1, len(remaining) + 1))
previous_reviews = pd.DataFrame(columns=["variant_id", *REVIEW_COLUMNS])
if CSV_OUTPUT.exists():
    previous = pd.read_csv(CSV_OUTPUT, dtype={"variant_id": str}, keep_default_na=False)
    if "variant_id" in previous.columns:
        previous_reviews = previous[
            [column for column in ["variant_id", *REVIEW_COLUMNS] if column in previous.columns]
        ].drop_duplicates("variant_id", keep="last")
for column in REVIEW_COLUMNS:
    if column in previous_reviews.columns:
        labels = previous_reviews.set_index("variant_id")[column]
        remaining[column] = remaining["variant_id"].map(labels).fillna("")
    else:
        remaining[column] = ""

columns = [
    "review_no",
    "variant_id",
    "variant_name",
    "category_path",
    "scope_class",
    "scope_reason",
    "mapping_status",
    "candidate_rank",
    "matched_term",
    "match_method",
    "food_concept_id",
    "food_concept_name",
    "food_concept_source_path",
    "matched_facets",
    "source_anomaly_conflicts",
    "qualifier_conflicts",
    *REVIEW_COLUMNS,
]
remaining[columns].to_csv(CSV_OUTPUT, index=False, encoding="utf-8-sig")

completed = bool(len(remaining)) and remaining.expected_status.eq("CONFIRMED").all()
instruction = (
    f"> 이 파일의 확정값은 전체 {target_count}건 골드셋을 구성하는 회귀 기준이다."
    if completed
    else "> 기계 후보를 검토하고 검수 정답 칸에 Food Concept ID·source path·Attribute·상태를 입력한다."
)
lines = [
    f"# 원물 Food Master 매핑 잔여 검수셋 {len(remaining)}건",
    "",
    f"> v7 매퍼의 TARGET {target_count}건 중 2026-08-27에 사람 확정한 150건을 제외한 잔여 {len(remaining)}건이다.",
    instruction,
    "> 기존 150건 확정 골드셋은 이 파일에 포함하지 않는다.",
    "",
    "| 검수번호 | 상품명·카테고리 | 기계 후보 | 검수 정답 |",
    "| ---: | --- | --- | --- |",
]
if completed:
    lines[3:3] = [
        "> 2026-08-31 사용자 일괄 검수로 이 문서의 496건 모두 `CONFIRMED`되었다.",
    ]
for row in remaining.itertuples(index=False):
    product = markdown_value(row.variant_name)
    category = markdown_value(row.category_path)
    candidate = candidate_cell(pd.Series(row._asdict()))
    product_and_category = " — ".join(part for part in [product, category] if part)
    answer = answer_cell(pd.Series(row._asdict()))
    lines.append(f"| {row.review_no} | {product_and_category} | {candidate} | {answer} |")
MD_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

print(f"wrote {len(remaining)} rows to {CSV_OUTPUT}")
print(f"wrote {len(remaining)} rows to {MD_OUTPUT}")
