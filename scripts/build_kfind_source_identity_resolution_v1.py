"""Audit K-FIND identifiers without altering the source observations.

`representative_food_code` is not a safe primary key when its source label
collides.  This script emits a branch-level composite identifier and keeps
colliding codes in HOLD until a source-authoritative correction is available.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
RAW = ROOT / "inbox" / "kfind_raw_food_observation_v1.parquet"
RULE_VERSION = "kfind_source_identity_resolution_v1"

# K-FIND publishes these representative-code collisions.  The raw five-digit
# value remains immutable.  This table only supplies a reproducible internal
# branch identifier: spelling variants are merged, genuinely different foods
# receive a stable suffix.
REPRESENTATIVE_CODE_RESOLUTION = {
    ("01", "01010", "멥쌀 국수"): ("01010", "멥쌀 국수", "CONFIRMED_NORMALIZED_MERGE", "맵쌀은 멥쌀의 표기 변이로 병합"),
    ("01", "01010", "맵쌀 국수"): ("01010", "멥쌀 국수", "CONFIRMED_NORMALIZED_MERGE", "맵쌀은 멥쌀의 표기 변이로 병합"),
    ("06", "06066", "무청"): ("06066-01", "무청", "CONFIRMED_INTERNAL_BRANCH_CODE", "동일 원본 코드의 서로 다른 식품 branch를 내부 식별자로 분리"),
    ("06", "06066", "무순"): ("06066-02", "무순", "CONFIRMED_INTERNAL_BRANCH_CODE", "동일 원본 코드의 서로 다른 식품 branch를 내부 식별자로 분리"),
    ("06", "06101", "상추"): ("06101-01", "상추", "CONFIRMED_INTERNAL_BRANCH_CODE", "동일 원본 코드의 서로 다른 식품 branch를 내부 식별자로 분리"),
    ("06", "06101", "생강"): ("06101-02", "생강", "CONFIRMED_INTERNAL_BRANCH_CODE", "동일 원본 코드의 서로 다른 식품 branch를 내부 식별자로 분리"),
    ("12", "12845", "진두발"): ("12845-01", "진두발", "CONFIRMED_INTERNAL_BRANCH_CODE", "동일 원본 코드의 서로 다른 식품 branch를 내부 식별자로 분리"),
    ("12", "12845", "청각"): ("12845-02", "청각", "CONFIRMED_INTERNAL_BRANCH_CODE", "동일 원본 코드의 서로 다른 식품 branch를 내부 식별자로 분리"),
}


def compact(value: object) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]", "", str(value or "")).lower()


def join_unique(values: pd.Series, limit: int = 8) -> str:
    items = list(dict.fromkeys(str(value) for value in values if str(value)))
    return "|".join(items[:limit])


def write(df: pd.DataFrame, stem: str) -> None:
    df.to_parquet(DATA / f"{stem}.parquet", index=False)
    df.to_csv(DATA / f"{stem}.csv", index=False, encoding="utf-8-sig")


def main() -> None:
    raw = pd.read_parquet(RAW).copy()
    branch_keys = [
        "large_category_code",
        "large_category_name",
        "representative_food_code",
        "representative_food_name_raw",
    ]
    code_name_count = raw.groupby("representative_food_code")["representative_food_name_raw"].nunique()
    branches = (
        raw.groupby(branch_keys, dropna=False)
        .agg(
            observation_row_count=("source_row_number", "size"),
            source_food_code_count=("source_food_code", "nunique"),
            example_source_food_codes=("source_food_code", join_unique),
            example_source_food_names=("source_food_name_raw", lambda x: join_unique(x, 3)),
        )
        .reset_index()
    )
    branches["representative_code_name_count"] = branches.representative_food_code.map(code_name_count)
    branches["representative_code_status"] = branches.representative_code_name_count.map(
        lambda count: "UNIQUE" if count == 1 else "COLLISION"
    )
    resolved = branches.apply(
        lambda row: REPRESENTATIVE_CODE_RESOLUTION.get(
            (row["large_category_code"], row["representative_food_code"], row["representative_food_name_raw"])
        ),
        axis=1,
    )
    branches["resolved_representative_code"] = [item[0] if item else row.representative_food_code for item, row in zip(resolved, branches.itertuples())]
    branches["resolved_representative_name"] = [item[1] if item else row.representative_food_name_raw for item, row in zip(resolved, branches.itertuples())]
    branches["source_identity_status"] = [
        item[2] if item else ("CONFIRMED_UNIQUE_CODE" if row.representative_code_status == "UNIQUE" else "HOLD_REPRESENTATIVE_CODE_COLLISION")
        for item, row in zip(resolved, branches.itertuples())
    ]
    branches["resolution_basis"] = [
        item[3] if item else (
            "대표식품 코드가 단일 대표식품명에만 연결됨"
            if row.representative_code_status == "UNIQUE"
            else "대표식품 코드가 복수 대표식품명에 연결됨; 내부 분기 규칙 등록 전 자동 병합·승인 금지"
        )
        for item, row in zip(resolved, branches.itertuples())
    ]
    branches["canonical_branch_id"] = branches.apply(
        lambda row: (
            f"K-FIND:{row['large_category_code']}:{row['resolved_representative_code']}:"
            f"{compact(row['resolved_representative_name'])}"
        ),
        axis=1,
    )
    branches["resolution_rule_version"] = RULE_VERSION
    branches = branches.sort_values(branch_keys, kind="stable")

    source_keys = [
        "large_category_code", "representative_food_code", "representative_food_name_raw",
        "middle_category_code", "middle_category_name", "small_category_code",
        "small_category_name", "detail_state_code", "detail_state_name",
    ]
    code_audit = (
        raw.groupby("source_food_code", dropna=False)
        .agg(
            observation_row_count=("source_row_number", "size"),
            path_count=("source_row_number", lambda rows: 0),
            source_food_name_count=("source_food_name_raw", "nunique"),
            example_source_food_names=("source_food_name_raw", join_unique),
        )
        .reset_index()
    )
    path_count = raw.groupby("source_food_code").apply(
        lambda group: group[source_keys].astype(str).drop_duplicates().shape[0], include_groups=False
    )
    code_audit["path_count"] = code_audit.source_food_code.map(path_count)
    code_audit["source_food_code_status"] = code_audit.apply(
        lambda row: "UNIQUE"
        if row.observation_row_count == 1
        else "SHARED_SAME_PATH"
        if row.path_count == 1
        else "HOLD_SOURCE_FOOD_CODE_REUSED_ACROSS_PATHS",
        axis=1,
    )
    code_audit["resolution_basis"] = code_audit.source_food_code_status.map(
        {
            "UNIQUE": "개별 식품코드가 한 관측 행에만 연결됨",
            "SHARED_SAME_PATH": "개별 식품코드가 여러 관측 행에 재사용됐지만 분류 경로는 동일함; 행 키에는 source_row_number 사용",
            "HOLD_SOURCE_FOOD_CODE_REUSED_ACROSS_PATHS": "개별 식품코드가 서로 다른 분류 경로에 재사용됨",
        }
    )
    code_audit["resolution_rule_version"] = RULE_VERSION
    code_audit = code_audit.sort_values("source_food_code", kind="stable")

    write(branches, "kfind_source_identity_resolution_v1")
    write(code_audit, "kfind_source_food_code_audit_v1")
    manifest = {
        "rule_version": RULE_VERSION,
        "source_dataset": "kfind_raw_food_observation_v1",
        "representative_branch_count": int(len(branches)),
        "confirmed_unique_branch_count": int(branches.source_identity_status.isin(["CONFIRMED_UNIQUE_CODE", "CONFIRMED_NORMALIZED_MERGE", "CONFIRMED_INTERNAL_BRANCH_CODE"]).sum()),
        "normalized_merge_branch_count": int(branches.source_identity_status.eq("CONFIRMED_NORMALIZED_MERGE").sum()),
        "internal_branch_code_count": int(branches.source_identity_status.eq("CONFIRMED_INTERNAL_BRANCH_CODE").sum()),
        "representative_code_collision_branch_count": int(branches.representative_code_status.eq("COLLISION").sum()),
        "source_food_code_count": int(len(code_audit)),
        "shared_same_path_source_food_code_count": int(code_audit.source_food_code_status.eq("SHARED_SAME_PATH").sum()),
        "source_food_code_path_conflict_count": int(code_audit.source_food_code_status.eq("HOLD_SOURCE_FOOD_CODE_REUSED_ACROSS_PATHS").sum()),
    }
    (DATA / "kfind_source_identity_resolution_v1.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
