"""Create the first human-review gold set from Variant → Food candidates."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


WIKI_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = WIKI_ROOT / "data" / "food-master"
OUTPUT_PATH = WIKI_ROOT / "docs" / "research" / "2026-08-26-variant-food-master-goldset-100.md"

STRATA = [
    ("candidate", "fresh_crop", 15),
    ("candidate", "livestock_egg", 10),
    ("candidate", "seafood_seaweed", 8),
    ("candidate", "dairy_other_animal", 8),
    ("candidate", "processed", 9),
    ("ambiguous", "fresh_crop", 1),
    ("ambiguous", "processed", 9),
    ("unmapped", "livestock_egg", 12),
    ("unmapped", "dairy_other_animal", 8),
    ("unmapped", "processed", 10),
    ("product_only", "processed", 5),
    ("excluded_or_unknown", "excluded_or_unknown", 5),
]


def candidate_text(rows: pd.DataFrame, status: str) -> str:
    if rows.empty:
        return f"— ({status})"
    return "; ".join(
        f"`{row.food_concept_id}` · {row.food_concept_label} "
        f"({row.kfind_large_category_name} · {row.kfind_source_code})"
        for _, row in rows.iterrows()
    )


def main() -> None:
    summary = pd.read_parquet(DATA_DIR / "variant_food_mapping_summary_v1.parquet")
    candidates = pd.read_parquet(DATA_DIR / "variant_food_mapping_candidates_v1.parquet")

    selected = []
    for index, (status, route, count) in enumerate(STRATA):
        population = summary[
            (summary["mapping_status"] == status) & (summary["route"] == route)
        ]
        if len(population) < count:
            raise ValueError(f"{status}/{route}: {count}건을 뽑을 수 없습니다.")
        selected.append(population.sample(n=count, random_state=20260826 + index))
    goldset = pd.concat(selected).sort_values("variant_id", kind="stable")

    lines = [
        "# Product Variant → Food Master 골드셋 100건",
        "",
        "> 상태: 사람 검수 대기  ",
        "> 입력: `data/food-master/variant_food_mapping_*_v1.parquet`  ",
        "> 정답 단위: `food_concept_id` 또는 보류 상태",
        "",
        "기계 후보는 정답이 아니다. `골드셋 정답`에는 아래 중 하나를 입력한다.",
        "",
        "- 후보가 맞으면 `food_concept_id`",
        "- 다른 Food Master면 `food_concept_id`와 간단한 이유",
        "- Food Master에 연결하지 않으면 `product_only`, `excluded_or_unknown`, `needs_option_split`, `unmapped` 중 하나",
        "",
        "| 상품 Variant | 기계 후보 | 골드셋 정답 |",
        "| --- | --- | --- |",
    ]
    for _, row in goldset.iterrows():
        variant = str(row["variant_name"]).replace("|", "\\|")
        candidate_rows = candidates[candidates["variant_id"] == row["variant_id"]]
        lines.append(
            f"| {variant} (`{row['variant_id']}`) | "
            f"{candidate_text(candidate_rows, row['mapping_status'])} |  |"
        )

    OUTPUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
