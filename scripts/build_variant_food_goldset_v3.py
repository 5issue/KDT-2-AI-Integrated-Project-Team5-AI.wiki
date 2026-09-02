"""Create a target-only human-review template for the scope-filtered mapper."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
OUTPUT = DATA / "variant_food_mapping_goldset_v3_150.csv"
MD_OUTPUT = ROOT / "docs" / "research" / "2026-08-27-variant-food-master-goldset-v3-150.md"


def aggregate(candidates: pd.DataFrame, column: str) -> pd.Series:
    return candidates.groupby("variant_id")[column].apply(
        lambda values: " | ".join(dict.fromkeys(str(v) for v in values if str(v)))
    )


def markdown_value(value: object) -> str:
    """Keep a value in one Markdown table cell."""
    if value is None or pd.isna(value):
        return ""
    return str(value).replace("|", r"\|").replace("\n", " ").strip()


def render_candidate_cell(row: pd.Series, candidate_rows: pd.DataFrame) -> str:
    """Render machine candidates and the reason a row needs review."""
    rows = candidate_rows[candidate_rows.variant_id.eq(row.variant_id)].sort_values(
        "candidate_rank", kind="stable"
    )
    rendered = []
    for candidate in rows.itertuples(index=False):
        concept_id = markdown_value(candidate.food_concept_id)
        concept_name = markdown_value(candidate.food_concept_name)
        source_path = markdown_value(candidate.food_concept_source_path)
        text = f"`{concept_id}` · {concept_name} ({source_path})"
        facets = markdown_value(candidate.matched_facets)
        if facets:
            text += f" [일치 속성: {facets}]"
        rendered.append(text)

    status = markdown_value(row.mapping_status)
    if rendered:
        if status == "HOLD_NEEDS_REVIEW":
            rendered.append("추가 검토 필요")
        return "; ".join(rendered)

    anomaly = markdown_value(row.source_anomaly_conflicts)
    if anomaly:
        return f"없음 · 원천 충돌: {anomaly}"
    if status == "HOLD_NEEDS_REVIEW":
        return "없음 · 추가 검토 필요"
    if status == "AMBIGUOUS":
        return "없음 · 후보 식별 결과가 모호함"
    return "없음 · 승인된 K-FIND Food Concept 후보 없음"


def write_markdown_goldset(gold: pd.DataFrame, candidates: pd.DataFrame) -> None:
    """Write the human-facing three-column review template."""
    completed = bool(len(gold)) and gold.expected_status.eq("CONFIRMED").all()
    lines = [
        "# 원물 Food Master 매핑 골드셋 150건",
        "",
        "> Food Master 정책의 `TARGET` Variant 중 150건을 층화 추출한 사람 검수 골드셋이다.",
        "",
        "| 상품명 | 후보 | 골드셋 정답 |",
        "| --- | --- | --- |",
    ]
    if completed:
        lines[3:3] = [
            "> 2026-08-27 사용자 일괄 검수로 150건 모두 `CONFIRMED`되었다.",
            "> 후보 열은 당시 규칙 기반 매퍼의 출력이며, `골드셋 정답` 열이 이후 변경을 검증하는 고정 기준이다.",
        ]
    else:
        lines[3:3] = [
            "> 후보 열은 규칙 기반 매퍼가 만든 참고값이며 정답이 아니다. `골드셋 정답` 열에 최종 판단을 입력한다.",
            "> 정답에는 승인할 `food_concept_id` 또는 `HOLD_NEEDS_REVIEW`·`UNMAPPED` 같은 보류 상태를 기록한다.",
        ]
    for row in gold.itertuples(index=False):
        product_name = markdown_value(row.product_name)
        candidate = render_candidate_cell(pd.Series(row._asdict()), candidates)
        expected = markdown_value(getattr(row, "expected_food_concept", ""))
        expected_status = markdown_value(getattr(row, "expected_status", ""))
        expected_facets = markdown_value(getattr(row, "expected_facets", ""))
        answer = ""
        if expected:
            answer = f"`{expected}`"
            if expected_status:
                answer = f"{expected_status} · {answer}"
            if expected_facets:
                answer += f" [속성: {expected_facets}]"
        lines.append(f"| {product_name} | {candidate} | {answer} |")
    MD_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


scope = pd.read_parquet(DATA / "food_master_scope_v1.parquet")
summary = pd.read_parquet(DATA / "variant_food_mapping_summary_v3.parquet")
candidates = pd.read_parquet(DATA / "variant_food_mapping_candidates_v3.parquet")
summary["product_name"] = summary["variant_name"].fillna(summary["page_name"])

gold = summary.copy()
gold["product_name"] = gold["variant_name"].fillna(gold["page_name"])
gold["machine_food_concepts"] = gold.variant_id.map(aggregate(candidates, "food_concept_name")).fillna("")
gold["machine_source_paths"] = gold.variant_id.map(aggregate(candidates, "food_concept_source_path")).fillna("")
gold["machine_facets"] = gold.variant_id.map(aggregate(candidates, "matched_facets")).fillna("")

quotas = {
    "HOLD_SOURCE_ANOMALY": 6,
    "AMBIGUOUS": 19,
    "UNMAPPED": 40,
    "CANDIDATE": 85,
}
# Alias와 facet 규칙을 바꾼 핵심 원물은 이름순 층화 표본에서 누락되더라도
# 골드셋에 반드시 남겨 회귀를 검증한다. 이 목록은 매퍼의 정답이 아니라,
# 사람이 매 실행마다 확인할 대표 케이스다.
MANDATORY_CANDIDATE_VARIANT_IDS = {
    10059674,  # [KF365] 1등급 닭 가슴살 1kg (냉장)
    10090270,  # [자연실록] 무항생제 닭 가슴살 500g
    10059673,  # [KF365] 1등급 닭 다리살 1kg (냉장)
    10090273,  # [자연실록] 무항생제 닭 다리살 (정육) 500g
    10027535,  # [성지농장] 동물복지 한돈 앞다리살 불고기용 300g (냉장)
    10056512,  # [KF365] 한돈 삼겹살 구이용 600g (냉장)
    1000085403,  # [일상味소] 절단 국거리 200g (육우 카테고리 anchor)
    1000120374,  # [Kim's butcher] 호주산 앞다리 국거리 300g (수입 소고기 category anchor)
}
parts = []
for status, quota in quotas.items():
    pool = gold[gold.mapping_status.eq(status)].sort_values(
        ["scope_class", "category_path", "product_name", "variant_id"], kind="stable"
    )
    if status == "CANDIDATE":
        mandatory = pool[pool.variant_id.isin(MANDATORY_CANDIDATE_VARIANT_IDS)]
        remaining_pool = pool[~pool.variant_id.isin(mandatory.variant_id)]
        parts.append(pd.concat([mandatory, remaining_pool.head(max(0, quota - len(mandatory)))], ignore_index=True))
    else:
        parts.append(pool.head(quota))
gold = pd.concat(parts, ignore_index=True)
if len(gold) < 150:
    remaining = summary[~summary.variant_id.isin(gold.variant_id)].sort_values(
        ["mapping_status", "scope_class", "category_path", "product_name", "variant_id"],
        kind="stable",
    )
    gold = pd.concat([gold, remaining.head(150 - len(gold))], ignore_index=True)
gold = gold.head(150)
gold.insert(0, "review_no", range(1, len(gold) + 1))
review_columns = [
    "expected_food_concept",
    "expected_source_path",
    "expected_facets",
    "expected_status",
    "review_reason",
    "reviewer",
]
# Preserve completed human reviews by variant ID when candidates and the
# Markdown template are regenerated. A gold label must be a stable regression
# expectation, never an automatically refreshed copy of the current output.
previous_reviews = pd.DataFrame(columns=["variant_id", *review_columns])
if OUTPUT.exists():
    previous = pd.read_csv(OUTPUT, keep_default_na=False)
    if "variant_id" in previous.columns:
        previous_reviews = previous[[col for col in ["variant_id", *review_columns] if col in previous.columns]].copy()
        previous_reviews = previous_reviews.drop_duplicates("variant_id", keep="last")
for col in review_columns:
    if col in previous_reviews.columns:
        labels = previous_reviews.set_index("variant_id")[col]
        gold[col] = gold.variant_id.map(labels).fillna("")
    else:
        gold[col] = ""

columns = [
    "review_no", "variant_id", "product_name", "category_path", "scope_class", "scope_reason",
    "mapping_status", "machine_food_concepts", "machine_source_paths", "machine_facets",
    "source_anomaly_conflicts", "qualifier_conflicts", "expected_food_concept",
    "expected_source_path", "expected_facets", "expected_status", "review_reason", "reviewer",
]
gold[columns].to_csv(OUTPUT, index=False, encoding="utf-8-sig")
write_markdown_goldset(gold, candidates)
print(f"wrote {len(gold)} rows to {OUTPUT}")
print(f"wrote {len(gold)} rows to {MD_OUTPUT}")
print(gold.mapping_status.value_counts().to_string())
