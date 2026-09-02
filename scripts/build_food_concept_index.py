"""Build the source-backed Food Master seed from K-FIND observations.

This script creates no food names. A concept is either a meaningful K-FIND
middle category or a representative-food fallback for an observation whose
middle category is `해당없음`.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


WIKI_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = WIKI_ROOT / "inbox" / "kfind_raw_food_observation_v1.parquet"
OUTPUT_DIR = WIKI_ROOT / "data" / "food-master"

SOURCE_NAME = "K-FIND"
SOURCE_DATASET_VERSION = "kfind_raw_food_observation_v1"


def is_meaningful_middle(series: pd.Series) -> pd.Series:
    value = series.fillna("").astype(str).str.strip()
    return ~value.isin(["", "해당없음"])


def distinct_source_values(values: pd.Series) -> str:
    cleaned = values.fillna("").astype(str).str.strip()
    cleaned = sorted(value for value in cleaned.unique() if value and value != "해당없음")
    return "|".join(cleaned)


def main() -> None:
    observations = pd.read_parquet(INPUT_PATH).copy()
    observations["_has_middle_category"] = is_meaningful_middle(
        observations["middle_category_name"]
    )

    middle = observations.loc[observations["_has_middle_category"]].copy()
    middle["source_level"] = "middle_category"
    middle["source_code"] = middle["middle_category_code"]
    middle["source_name"] = middle["middle_category_name"]

    fallback_mask = ~observations["_has_middle_category"]
    fallback = observations.loc[fallback_mask].copy()
    fallback["source_level"] = "representative_fallback"
    fallback["source_code"] = fallback["representative_food_code"]
    fallback["source_name"] = fallback["representative_food_name_raw"]

    concept_rows = pd.concat([middle, fallback], ignore_index=True)
    concept_key_columns = [
        "source_level",
        "source_code",
        "source_name",
    ]
    parent_count = concept_rows.groupby(concept_key_columns, dropna=False).apply(
        lambda group: group[["representative_food_code", "representative_food_name_raw"]]
        .drop_duplicates()
        .shape[0],
        include_groups=False,
    )
    if (parent_count > 1).any():
        raise ValueError("하나의 K-FIND Food Concept 원천 식별값이 복수 상위 그룹에 연결됩니다.")
    category_count = concept_rows.groupby(concept_key_columns, dropna=False).apply(
        lambda group: group[["large_category_code", "large_category_name"]]
        .drop_duplicates()
        .shape[0],
        include_groups=False,
    )
    if (category_count > 1).any():
        raise ValueError("하나의 K-FIND Food Concept 원천 식별값이 복수 대분류에 연결됩니다.")
    food_concept = (
        concept_rows.groupby(concept_key_columns, dropna=False)
        .agg(
            parent_source_code=("representative_food_code", "first"),
            parent_source_name=("representative_food_name_raw", "first"),
            source_large_category_code=("large_category_code", "first"),
            source_large_category_name=("large_category_name", "first"),
            source_small_category_names=("small_category_name", distinct_source_values),
            source_detail_state_names=("detail_state_name", distinct_source_values),
            source_observation_count=("source_row_number", "size"),
            source_food_code_count=("source_food_code", "nunique"),
        )
        .reset_index()
        .sort_values(concept_key_columns, kind="stable")
        .reset_index(drop=True)
    )
    food_concept.insert(0, "food_concept_id", food_concept.index + 1)
    food_concept.insert(1, "display_name", food_concept["source_name"])
    food_concept.insert(2, "master_status", "hold")
    food_concept.insert(3, "source_dataset", SOURCE_NAME)
    food_concept.insert(4, "source_dataset_version", SOURCE_DATASET_VERSION)
    concept_lookup = food_concept.set_index(concept_key_columns)["food_concept_id"].to_dict()

    observation_mapping = observations[
        [
            "source_row_number",
            "source_food_code",
            "source_food_name_raw",
            "representative_food_code",
            "representative_food_name_raw",
            "middle_category_code",
            "middle_category_name",
        ]
    ].copy()
    observation_mapping.insert(0, "source_dataset", SOURCE_NAME)
    observation_mapping.insert(1, "source_dataset_version", SOURCE_DATASET_VERSION)

    def concept_reference(row: pd.Series) -> tuple[str, str, str] | None:
        if is_meaningful_middle(pd.Series([row["middle_category_name"]])).iloc[0]:
            return ("middle_category", row["middle_category_code"], row["middle_category_name"])
        return (
            "representative_fallback",
            row["representative_food_code"],
            row["representative_food_name_raw"],
        )

    references = observation_mapping.apply(concept_reference, axis=1)
    observation_mapping["food_concept_id"] = references.map(
        lambda reference: concept_lookup.get(reference) if reference is not None else pd.NA
    ).astype("Int64")
    observation_mapping["mapping_status"] = "mapped"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    food_concept.to_parquet(OUTPUT_DIR / "food_concept_seed_v1.parquet", index=False)
    observation_mapping.to_parquet(
        OUTPUT_DIR / "food_concept_observation_map_v1.parquet", index=False
    )

    manifest = {
        "source": SOURCE_NAME,
        "source_dataset_version": SOURCE_DATASET_VERSION,
        "food_concept_count": int(len(food_concept)),
        "middle_category_concept_count": int(
            (food_concept["source_level"] == "middle_category").sum()
        ),
        "representative_fallback_concept_count": int(
            (food_concept["source_level"] == "representative_fallback").sum()
        ),
        "observation_count": int(len(observation_mapping)),
        "mapped_observation_count": int(observation_mapping["food_concept_id"].notna().sum()),
        "master_status": "hold",
    }
    (OUTPUT_DIR / "food_concept_seed_v1.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
