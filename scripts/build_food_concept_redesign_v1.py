"""Build the representative-anchor Food Concept redesign from K-FIND.

The raw K-FIND observations are never modified. Representative branches are
the default anchors. A middle category is promoted only when an explicit,
source-backed rule from the redesign instruction marks the relationship as an
identity subtype or composite identity. Heuristic classifications remain
PROPOSED and never enter the curated master without human approval.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path

import pandas as pd


WIKI_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = WIKI_ROOT / "inbox" / "kfind_raw_food_observation_v1.parquet"
SEED_V1_PATH = WIKI_ROOT / "data" / "food-master" / "food_concept_seed_v1.parquet"
VARIANT_INPUT_PATH = WIKI_ROOT / "data" / "food-master" / "variant_input_v1.parquet"
VARIANT_CANDIDATE_V1_PATH = (
    WIKI_ROOT / "data" / "food-master" / "variant_food_mapping_candidates_v1.parquet"
)
OUTPUT_DIR = WIKI_ROOT / "data" / "food-master"

SOURCE_DATASET = "K-FIND"
SOURCE_DATASET_VERSION = "kfind_raw_food_observation_v1"
RULE_VERSION = "food_concept_redesign_v1"
REVIEW_DATE = "2026-08-26"
POC_REVIEW_LIMIT = 200


def clean(value: object) -> str:
    return str(value or "").strip()


def compact(value: object) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]", "", clean(value)).lower()


def has_middle(value: object) -> bool:
    return clean(value) not in {"", "해당없음"}


def distinct_join(values: Iterable[object], limit: int | None = None) -> str:
    result: list[str] = []
    for raw in values:
        value = clean(raw)
        if not value or value == "해당없음" or value in result:
            continue
        result.append(value)
        if limit is not None and len(result) >= limit:
            break
    return "|".join(result)


def bool_any(values: pd.Series) -> bool:
    return bool(values.fillna(False).astype(bool).any())


EXPLICIT_RULES: dict[tuple[str, str], dict[str, str]] = {
    # Identity subtypes explicitly accepted by the instruction/current policy.
    ("호박", "애호박"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 식품 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("호박", "단호박"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 식품 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("호박", "늙은호박"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 식품 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("국수", "소면"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1·14.6의 국수 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("국수", "우동"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 국수 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("국수", "중면"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 국수 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("국수", "쫄면"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 국수 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("국수", "칼국수"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "작업지시서 4.1의 국수 subtype 예시",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("파", "대파"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "기존 정책의 상품·레시피 연결 단위",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("연어류", "연어"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "기존 정책의 상품·레시피 연결 단위",
        "display_rule": "MIDDLE_NAME_V1",
    },
    ("새우류", "새우"): {
        "role": "IDENTITY_SUBTYPE",
        "action": "PROMOTE",
        "basis": "현재 상품 매칭에서 쓰는 수산 식품 identity",
        "display_rule": "MIDDLE_NAME_V1",
    },
    # Composite identities explicitly accepted by the instruction.
    ("전분", "옥수수"): {
        "role": "COMPOSITE_IDENTITY",
        "action": "PROMOTE",
        "basis": "작업지시서 4.2·14.4의 composite 예시",
        "display_rule": "MIDDLE_PLUS_REPRESENTATIVE_V1",
    },
    ("전분", "고구마"): {
        "role": "COMPOSITE_IDENTITY",
        "action": "PROMOTE",
        "basis": "작업지시서 4.2·14.3의 composite 예시",
        "display_rule": "MIDDLE_PLUS_REPRESENTATIVE_V1",
    },
    ("전분", "감자"): {
        "role": "COMPOSITE_IDENTITY",
        "action": "PROMOTE",
        "basis": "작업지시서 4.2의 composite 예시",
        "display_rule": "MIDDLE_PLUS_REPRESENTATIVE_V1",
    },
    ("당면", "고구마"): {
        "role": "COMPOSITE_IDENTITY",
        "action": "PROMOTE",
        "basis": "작업지시서 4.2의 composite 예시",
        "display_rule": "MIDDLE_PLUS_REPRESENTATIVE_V1",
    },
    # Facets explicitly accepted by the instruction.
    ("고구마", "베니하루까"): {
        "role": "VARIETY",
        "action": "FACET",
        "facet_type": "variety",
        "basis": "작업지시서 4.3의 품종 예시",
    },
    ("고구마", "신자미"): {
        "role": "VARIETY",
        "action": "FACET",
        "facet_type": "variety",
        "basis": "작업지시서 4.3의 품종 예시",
    },
    ("고구마", "신율미"): {
        "role": "VARIETY",
        "action": "FACET",
        "facet_type": "variety",
        "basis": "작업지시서 4.3의 품종 예시",
    },
    ("멥쌀", "신동진"): {
        "role": "VARIETY",
        "action": "FACET",
        "facet_type": "variety",
        "basis": "작업지시서 4.3의 품종 예시",
    },
    ("무", "조선무"): {
        "role": "VARIETY",
        "action": "FACET",
        "facet_type": "variety",
        "basis": "작업지시서 14.5의 뿌리 branch 비교 대상",
    },
    ("무청", "조선무"): {
        "role": "VARIETY",
        "action": "FACET",
        "facet_type": "variety",
        "basis": "작업지시서 14.5의 잎 branch 비교 대상",
    },
    ("된장", "재래"): {
        "role": "STYLE",
        "action": "FACET",
        "facet_type": "style",
        "basis": "작업지시서 4.6·14.1의 style 예시",
    },
    ("간장", "재래"): {
        "role": "STYLE",
        "action": "FACET",
        "facet_type": "style",
        "basis": "작업지시서 4.6의 style 예시",
    },
}


ORIGIN_PATTERN = re.compile(r"(수입산|국내산|외국산|미국산|중국산|인도산|일본산|호주산|뉴질랜드산)")
PRODUCTION_TERMS = {"노지", "하우스", "재배", "야생", "유기재배"}
BREED_TERMS = {"토종", "재래종", "개량종"}
VARIETY_PARENTS = {"멥쌀", "찹쌀", "보리", "귀리", "고구마", "감자"}
IDENTITY_PARENTS = {"호박", "국수", "파", "상추", "양배추", "토마토", "파스타"}
COMPOSITE_PARENTS = {"전분", "당면"}


def classify_relationship(row: pd.Series) -> dict[str, str]:
    parent = clean(row["representative_food_name_raw"])
    middle = clean(row["middle_category_name"])
    explicit = EXPLICIT_RULES.get((parent, middle))
    if bool(row["source_anomaly_flag"]):
        return {
            "middle_role": "HOLD",
            "concept_action": "HOLD",
            "facet_type": "",
            "facet_value": "",
            "display_name_rule": "",
            "review_status": "HOLD_SOURCE_ANOMALY",
            "review_basis": clean(row["source_anomaly_reasons"]),
            "reviewer": "",
            "reviewed_at": "",
        }
    if explicit:
        return {
            "middle_role": explicit["role"],
            "concept_action": explicit["action"],
            "facet_type": explicit.get("facet_type", ""),
            "facet_value": middle if explicit["action"] == "FACET" else "",
            "display_name_rule": explicit.get("display_rule", ""),
            "review_status": "RULE_APPROVED",
            "review_basis": explicit["basis"],
            "reviewer": "user_instruction",
            "reviewed_at": REVIEW_DATE,
        }
    if not bool(row["selected_for_poc"]):
        return {
            "middle_role": "HOLD",
            "concept_action": "HOLD",
            "facet_type": "",
            "facet_value": "",
            "display_name_rule": "",
            "review_status": "OUT_OF_POC",
            "review_basis": "현재 200개 PoC 검토 우선순위 밖",
            "reviewer": "",
            "reviewed_at": "",
        }

    if ORIGIN_PATTERN.search(middle):
        role, action, facet = "ORIGIN", "FACET", "origin"
        basis = "원산지·국내외 표현 패턴에 따른 검수 제안"
    elif middle in PRODUCTION_TERMS:
        role, action, facet = "PRODUCTION_METHOD", "FACET", "production_method"
        basis = "재배·채취 방식 표현 사전에 따른 검수 제안"
    elif middle in BREED_TERMS:
        role, action, facet = "BREED", "FACET", "breed"
        basis = "품종군·계통 표현 사전에 따른 검수 제안"
    elif middle == "재래":
        role, action, facet = "STYLE", "FACET", "style"
        basis = "제조 style 가능성이 있어 부모별 사람 검수 필요"
    elif parent in COMPOSITE_PARENTS:
        role, action, facet = "COMPOSITE_IDENTITY", "PROMOTE", ""
        basis = "대표식품+중분류 결합 식재료 후보; 사람 승인 필요"
    elif parent in VARIETY_PARENTS:
        role, action, facet = "VARIETY", "FACET", "variety"
        basis = "곡류·서류 품종 후보; 사람 승인 필요"
    elif parent.endswith("류") or parent in IDENTITY_PARENTS:
        role, action, facet = "IDENTITY_SUBTYPE", "PROMOTE", ""
        basis = "대표식품 하위의 독립 식품 subtype 후보; 사람 승인 필요"
    else:
        return {
            "middle_role": "HOLD",
            "concept_action": "HOLD",
            "facet_type": "",
            "facet_value": "",
            "display_name_rule": "",
            "review_status": "HOLD_NEEDS_REVIEW",
            "review_basis": "원천 계층만으로 identity·facet을 결정할 수 없음",
            "reviewer": "",
            "reviewed_at": "",
        }

    return {
        "middle_role": role,
        "concept_action": action,
        "facet_type": facet,
        "facet_value": middle if action == "FACET" else "",
        "display_name_rule": (
            "MIDDLE_PLUS_REPRESENTATIVE_V1" if role == "COMPOSITE_IDENTITY" else "MIDDLE_NAME_V1"
        )
        if action == "PROMOTE"
        else "",
        "review_status": "PROPOSED",
        "review_basis": basis,
        "reviewer": "codex_proposal",
        "reviewed_at": "",
    }


def derived_display_name(parent: str, middle: str, rule: str) -> str:
    if rule == "MIDDLE_NAME_V1":
        return middle
    if rule == "MIDDLE_PLUS_REPRESENTATIVE_V1":
        return f"{middle} {parent}"
    raise ValueError(f"지원하지 않는 display rule: {rule}")


def build_profile(raw: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    rep = raw[
        [
            "large_category_code",
            "large_category_name",
            "representative_food_code",
            "representative_food_name_raw",
        ]
    ].drop_duplicates()
    middle = raw[raw["middle_category_name"].map(has_middle)].copy()
    rel = middle[
        [
            "large_category_code",
            "representative_food_code",
            "representative_food_name_raw",
            "middle_category_code",
            "middle_category_name",
        ]
    ].drop_duplicates()
    middle_name_counts = rel.groupby("middle_category_name").size()
    rep_code_name_counts = (
        rep.groupby("representative_food_code")["representative_food_name_raw"].nunique()
    )
    source_code_counts = raw.groupby("source_food_code").size()
    by_large = (
        raw.groupby(["large_category_code", "large_category_name"], dropna=False)
        .agg(
            observation_count=("source_row_number", "size"),
            representative_branch_count=("representative_food_code", "nunique"),
            middle_relation_count=("middle_category_code", lambda x: x[~x.fillna("").isin(["", "해당없음"])].nunique()),
            source_food_code_count=("source_food_code", "nunique"),
            source_anomaly_row_count=("representative_code_collision", lambda x: int(x.sum())),
        )
        .reset_index()
        .sort_values("large_category_code")
    )
    profile = {
        "source_dataset": SOURCE_DATASET,
        "source_dataset_version": SOURCE_DATASET_VERSION,
        "observation_count": int(len(raw)),
        "representative_branch_count": int(len(rep)),
        "middle_relation_count": int(len(rel)),
        "distinct_middle_name_count": int(rel["middle_category_name"].nunique()),
        "duplicate_middle_name_group_count": int((middle_name_counts > 1).sum()),
        "representative_code_collision_count": int((rep_code_name_counts > 1).sum()),
        "source_food_code_duplicate_count": int((source_code_counts > 1).sum()),
        "representative_collision_row_count": int(raw["representative_code_collision"].sum()),
        "source_food_code_duplicate_row_count": int(raw["source_food_code_duplicate"].sum()),
    }
    return profile, by_large


def build_relationship_review(raw: pd.DataFrame) -> pd.DataFrame:
    middle = raw[raw["middle_category_name"].map(has_middle)].copy()
    keys = [
        "large_category_code",
        "large_category_name",
        "representative_food_code",
        "representative_food_name_raw",
        "middle_category_code",
        "middle_category_name",
    ]
    review = (
        middle.groupby(keys, dropna=False)
        .agg(
            source_row_count=("source_row_number", "size"),
            example_source_food_codes=("source_food_code", lambda x: distinct_join(x, 5)),
            example_source_food_names=("source_food_name_raw", lambda x: distinct_join(x, 3)),
            representative_code_collision=("representative_code_collision", bool_any),
            source_food_code_duplicate=("source_food_code_duplicate", bool_any),
        )
        .reset_index()
    )
    abnormal_path = (
        review["representative_food_name_raw"].eq("된장")
        & review["middle_category_name"].eq("보리")
    )
    review["source_anomaly_flag"] = (
        review["representative_code_collision"]
        | review["source_food_code_duplicate"]
        | abnormal_path
    )

    def anomaly_reasons(row: pd.Series) -> str:
        reasons: list[str] = []
        if row["representative_code_collision"]:
            reasons.append("representative_code_collision")
        if row["source_food_code_duplicate"]:
            reasons.append("source_food_code_duplicate")
        if row["representative_food_name_raw"] == "된장" and row["middle_category_name"] == "보리":
            reasons.append("abnormal_source_path:된장>보리")
        return "|".join(reasons)

    review["source_anomaly_reasons"] = review.apply(anomaly_reasons, axis=1)

    name_parent_count = review.groupby("middle_category_name")["representative_food_code"].transform("nunique")
    review["middle_name_parent_count"] = name_parent_count

    used_codes: set[str] = set()
    if VARIANT_CANDIDATE_V1_PATH.exists():
        candidates = pd.read_parquet(VARIANT_CANDIDATE_V1_PATH)
        used_codes = set(
            candidates.loc[
                candidates["kfind_source_level"].eq("middle_category"), "kfind_source_code"
            ].map(clean)
        )
    variants = pd.read_parquet(VARIANT_INPUT_PATH) if VARIANT_INPUT_PATH.exists() else pd.DataFrame()
    variant_terms = [compact(value) for value in variants.get("variant_name", pd.Series(dtype=str))]

    def product_occurrence(name: str) -> int:
        term = compact(name)
        if len(term) < 2:
            return 0
        return sum(term in value for value in variant_terms)

    review["v1_candidate_relation"] = review["middle_category_code"].map(clean).isin(used_codes)
    review["product_name_occurrence"] = review["middle_category_name"].map(product_occurrence)
    review["explicit_rule"] = review.apply(
        lambda row: (clean(row["representative_food_name_raw"]), clean(row["middle_category_name"]))
        in EXPLICIT_RULES,
        axis=1,
    )
    review["priority_score"] = (
        review["explicit_rule"].astype(int) * 1_000_000
        + review["v1_candidate_relation"].astype(int) * 100_000
        + review["product_name_occurrence"].clip(upper=999) * 100
        + (review["middle_name_parent_count"] > 1).astype(int) * 50
        + review["source_row_count"].clip(upper=49)
    )
    ordered = review.sort_values(
        ["priority_score", "source_row_count", "middle_category_code"],
        ascending=[False, False, True],
        kind="stable",
    )
    selected_index = set(ordered.head(POC_REVIEW_LIMIT).index)
    review["selected_for_poc"] = review.index.isin(selected_index)

    classifications = review.apply(classify_relationship, axis=1, result_type="expand")
    review = pd.concat([review, classifications], axis=1)
    review["model"] = review["review_status"].map(
        lambda status: "none" if status == "RULE_APPROVED" else "gpt-5-proposal"
    )
    review["prompt_version"] = "kfind_food_concept_redesign_task_instruction_v1"
    review["rule_version"] = RULE_VERSION
    return review.sort_values(keys, kind="stable").reset_index(drop=True)


def representative_branches(raw: pd.DataFrame) -> pd.DataFrame:
    keys = [
        "large_category_code",
        "large_category_name",
        "representative_food_code",
        "representative_food_name_raw",
    ]
    branches = (
        raw.groupby(keys, dropna=False)
        .agg(
            source_row_count=("source_row_number", "size"),
            observed_detail_states=("detail_state_name", distinct_join),
            representative_code_collision=("representative_code_collision", bool_any),
            source_food_code_duplicate=("source_food_code_duplicate", bool_any),
        )
        .reset_index()
    )
    name_branch_count = branches.groupby("representative_food_name_raw")["representative_food_code"].transform("size")
    powder_only = branches["observed_detail_states"].map(
        lambda value: bool(value) and set(value.split("|")) <= {"분말화한것"}
    )
    branches["display_name"] = branches["representative_food_name_raw"]
    branches["display_name_source"] = "SOURCE_REPRESENTATIVE_NAME"
    branches["display_name_rule"] = "SOURCE_NAME_V1"
    powder_branch = (
        (name_branch_count > 1)
        & powder_only
        & branches["large_category_code"].eq("18")
    )
    branches.loc[powder_branch, "display_name"] = (
        branches.loc[powder_branch, "representative_food_name_raw"] + " 가루"
    )
    branches.loc[powder_branch, "display_name_source"] = "DERIVED_FROM_SOURCE_BRANCH"
    branches.loc[powder_branch, "display_name_rule"] = "POWDER_BRANCH_SUFFIX_V1"
    # A duplicated observation code invalidates the affected observation or
    # middle relationship, not every other food under the representative
    # branch. A representative-code collision does invalidate the branch key.
    branches["source_anomaly_flag"] = branches["representative_code_collision"]
    return branches


def build_curated_concepts(
    raw: pd.DataFrame, review: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    branches = representative_branches(raw)
    concept_rows: list[dict] = []
    for branch in branches.to_dict("records"):
        if branch["source_anomaly_flag"]:
            continue
        concept_rows.append(
            {
                "display_name": branch["display_name"],
                "concept_level": "REPRESENTATIVE",
                "source_dataset": SOURCE_DATASET,
                "source_dataset_version": SOURCE_DATASET_VERSION,
                "large_category_code": branch["large_category_code"],
                "large_category_name": branch["large_category_name"],
                "representative_food_code": branch["representative_food_code"],
                "representative_food_name_raw": branch["representative_food_name_raw"],
                "middle_category_code": "",
                "middle_category_name": "",
                "display_name_source": branch["display_name_source"],
                "display_name_rule": branch["display_name_rule"],
                "concept_status": "APPROVED",
                "review_status": "RULE_APPROVED",
                "review_basis": "작업지시서의 representative anchor 원칙; source anomaly 없음",
                "reviewer": "user_instruction",
                "reviewed_at": REVIEW_DATE,
                "source_anomaly_flag": False,
            }
        )

    promoted = review[
        review["review_status"].eq("RULE_APPROVED")
        & review["concept_action"].eq("PROMOTE")
        & ~review["source_anomaly_flag"]
    ]
    safe_branch_keys = {
        (row["large_category_code"], row["representative_food_code"], row["representative_food_name_raw"])
        for row in concept_rows
    }
    for relation in promoted.to_dict("records"):
        branch_key = (
            relation["large_category_code"],
            relation["representative_food_code"],
            relation["representative_food_name_raw"],
        )
        if branch_key not in safe_branch_keys:
            continue
        display_name = derived_display_name(
            relation["representative_food_name_raw"],
            relation["middle_category_name"],
            relation["display_name_rule"],
        )
        concept_rows.append(
            {
                "display_name": display_name,
                "concept_level": "PROMOTED_MIDDLE",
                "source_dataset": SOURCE_DATASET,
                "source_dataset_version": SOURCE_DATASET_VERSION,
                "large_category_code": relation["large_category_code"],
                "large_category_name": relation["large_category_name"],
                "representative_food_code": relation["representative_food_code"],
                "representative_food_name_raw": relation["representative_food_name_raw"],
                "middle_category_code": relation["middle_category_code"],
                "middle_category_name": relation["middle_category_name"],
                "display_name_source": "DERIVED_FROM_SOURCE_PATH"
                if relation["display_name_rule"] != "MIDDLE_NAME_V1"
                else "SOURCE_MIDDLE_NAME",
                "display_name_rule": relation["display_name_rule"],
                "concept_status": "APPROVED",
                "review_status": "RULE_APPROVED",
                "review_basis": relation["review_basis"],
                "reviewer": relation["reviewer"],
                "reviewed_at": relation["reviewed_at"],
                "source_anomaly_flag": False,
            }
        )

    concepts = pd.DataFrame(concept_rows).sort_values(
        [
            "large_category_code",
            "representative_food_code",
            "representative_food_name_raw",
            "concept_level",
            "middle_category_code",
        ],
        kind="stable",
    ).reset_index(drop=True)
    concepts.insert(0, "food_concept_id", concepts.index + 1)
    return concepts, branches


PART_TERMS = {
    "육",
    "잎",
    "줄기",
    "뿌리",
    "뿌리줄기",
    "구근",
    "내장",
    "살코기",
    "다리",
    "날개",
    "등심",
    "갈비",
    "안심",
    "채끝",
    "난백",
    "난황",
    "껍질",
    "전체",
    "갓",
    "순",
    "알",
    "머리",
    "몸통",
}
FORM_TERMS = {"백미", "현미", "도정", "압맥", "조곡", "할맥", "분말", "가루"}


def selector_part(value: object) -> str:
    text = clean(value)
    return text if text in PART_TERMS else ""


def selector_form(value: object) -> str:
    text = clean(value)
    return text if text in FORM_TERMS else ""


def build_observation_links(
    raw: pd.DataFrame, review: pd.DataFrame, concepts: pd.DataFrame
) -> pd.DataFrame:
    rep_lookup = {
        (
            row["large_category_code"],
            row["representative_food_code"],
            row["representative_food_name_raw"],
        ): row["food_concept_id"]
        for row in concepts[concepts["concept_level"].eq("REPRESENTATIVE")].to_dict("records")
    }
    promoted_lookup = {
        (
            row["large_category_code"],
            row["representative_food_code"],
            row["representative_food_name_raw"],
            row["middle_category_code"],
            row["middle_category_name"],
        ): row["food_concept_id"]
        for row in concepts[concepts["concept_level"].eq("PROMOTED_MIDDLE")].to_dict("records")
    }
    review_lookup = {
        (
            row["large_category_code"],
            row["representative_food_code"],
            row["representative_food_name_raw"],
            row["middle_category_code"],
            row["middle_category_name"],
        ): row
        for row in review.to_dict("records")
    }

    links: list[dict] = []
    for observation_id, row in enumerate(raw.to_dict("records"), start=1):
        rep_key = (
            row["large_category_code"],
            row["representative_food_code"],
            row["representative_food_name_raw"],
        )
        concept_id = rep_lookup.get(rep_key)
        selector_status = "LINKED_REPRESENTATIVE"
        relation: dict | None = None
        facet_values = {
            "variety": "",
            "origin": "",
            "production_method": "",
            "grade": "",
            "breed": "",
            "style": "",
        }
        if bool(row["source_food_code_duplicate"]):
            concept_id = None
            selector_status = "HOLD_SOURCE_ANOMALY"
        elif concept_id is None:
            selector_status = "HOLD_SOURCE_ANOMALY"
        elif has_middle(row["middle_category_name"]):
            middle_key = (
                *rep_key,
                row["middle_category_code"],
                row["middle_category_name"],
            )
            relation = review_lookup.get(middle_key)
            promoted_id = promoted_lookup.get(middle_key)
            if promoted_id is not None:
                concept_id = promoted_id
                selector_status = "LINKED_PROMOTED_MIDDLE"
            elif relation and relation["review_status"] == "RULE_APPROVED":
                selector_status = "LINKED_APPROVED_FACET"
                facet_type = clean(relation["facet_type"])
                if facet_type in facet_values:
                    facet_values[facet_type] = clean(relation["facet_value"])
            else:
                selector_status = "HOLD_MIDDLE_UNREVIEWED"

        links.append(
            {
                "food_observation_id": observation_id,
                "food_concept_id": concept_id if concept_id is not None else pd.NA,
                "source_row_number": row["source_row_number"],
                "source_food_code": row["source_food_code"],
                "source_food_name_raw": row["source_food_name_raw"],
                "small_category_code": row["small_category_code"],
                "small_category_name": row["small_category_name"],
                "detail_state_code": row["detail_state_code"],
                "detail_state_name": row["detail_state_name"],
                **facet_values,
                "part": selector_part(row["small_category_name"]),
                "form": selector_form(row["small_category_name"]),
                "selector_status": selector_status,
                "middle_review_status": clean(relation["review_status"]) if relation else "NONE",
            }
        )
    links_df = pd.DataFrame(links)
    links_df["food_concept_id"] = links_df["food_concept_id"].astype("Int64")
    return links_df


def build_hold_table(review: pd.DataFrame, branches: pd.DataFrame) -> pd.DataFrame:
    holds: list[dict] = []
    for branch in branches[branches["source_anomaly_flag"]].to_dict("records"):
        holds.append(
            {
                "source_path": f"{branch['large_category_name']} > {branch['representative_food_name_raw']}",
                "large_category_code": branch["large_category_code"],
                "representative_food_code": branch["representative_food_code"],
                "representative_food_name_raw": branch["representative_food_name_raw"],
                "middle_category_code": "",
                "middle_category_name": "",
                "hold_reason": "REPRESENTATIVE_SOURCE_ANOMALY",
                "candidate_interpretations": "대표식품 branch 유지|원천 코드 분리 검토",
                "source_anomaly": True,
                "required_evidence": "K-FIND 원천 코드·명칭의 공식 정정 또는 별도 식별 근거",
                "review_status": "HOLD_SOURCE_ANOMALY",
            }
        )
    for relation in review[~review["review_status"].eq("RULE_APPROVED")].to_dict("records"):
        holds.append(
            {
                "source_path": (
                    f"{relation['large_category_name']} > "
                    f"{relation['representative_food_name_raw']} > {relation['middle_category_name']}"
                ),
                "large_category_code": relation["large_category_code"],
                "representative_food_code": relation["representative_food_code"],
                "representative_food_name_raw": relation["representative_food_name_raw"],
                "middle_category_code": relation["middle_category_code"],
                "middle_category_name": relation["middle_category_name"],
                "hold_reason": relation["review_basis"],
                "candidate_interpretations": "REPRESENTATIVE|PROMOTED_MIDDLE|FACET",
                "source_anomaly": bool(relation["source_anomaly_flag"]),
                "required_evidence": (
                    "원천 이상 해소" if relation["source_anomaly_flag"] else "사람의 middle_role 검수"
                ),
                "review_status": relation["review_status"],
            }
        )
    return pd.DataFrame(holds).sort_values(
        ["review_status", "large_category_code", "representative_food_code", "middle_category_code"],
        kind="stable",
    ).reset_index(drop=True)


def write_dataframe(df: pd.DataFrame, stem: str) -> None:
    df.to_parquet(OUTPUT_DIR / f"{stem}.parquet", index=False)
    df.to_csv(OUTPUT_DIR / f"{stem}.csv", index=False, encoding="utf-8-sig")


def main() -> None:
    raw = pd.read_parquet(RAW_PATH).copy()
    raw_digest_before = {
        "row_count": int(len(raw)),
        "column_count": int(len(raw.columns)),
        "source_row_number_sum": int(raw["source_row_number"].sum()),
    }
    profile, profile_by_large = build_profile(raw)
    review = build_relationship_review(raw)
    concepts, branches = build_curated_concepts(raw, review)
    observation_links = build_observation_links(raw, review, concepts)
    holds = build_hold_table(review, branches)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_dataframe(profile_by_large, "kfind_hierarchy_profile_by_large_v1")
    write_dataframe(review, "kfind_middle_role_review_v1")
    write_dataframe(concepts, "food_concept_curated_v1")
    write_dataframe(observation_links, "food_observation_link_v1")
    write_dataframe(holds, "food_concept_review_hold_v1")

    seed_v1 = pd.read_parquet(SEED_V1_PATH)
    manifest = {
        **profile,
        "rule_version": RULE_VERSION,
        "poc_review_limit": POC_REVIEW_LIMIT,
        "selected_middle_relation_count": int(review["selected_for_poc"].sum()),
        "rule_approved_middle_relation_count": int(review["review_status"].eq("RULE_APPROVED").sum()),
        "proposed_middle_relation_count": int(review["review_status"].eq("PROPOSED").sum()),
        "hold_middle_relation_count": int(
            review["review_status"].isin(["HOLD_NEEDS_REVIEW", "HOLD_SOURCE_ANOMALY", "OUT_OF_POC"]).sum()
        ),
        "old_seed_concept_count": int(len(seed_v1)),
        "curated_concept_count": int(len(concepts)),
        "representative_concept_count": int(concepts["concept_level"].eq("REPRESENTATIVE").sum()),
        "promoted_middle_concept_count": int(concepts["concept_level"].eq("PROMOTED_MIDDLE").sum()),
        "observation_link_count": int(len(observation_links)),
        "observation_selector_status_counts": {
            str(key): int(value)
            for key, value in observation_links["selector_status"].value_counts().sort_index().items()
        },
        "hold_record_count": int(len(holds)),
        "raw_integrity_check": raw_digest_before,
    }
    (OUTPUT_DIR / "food_concept_redesign_v1.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
