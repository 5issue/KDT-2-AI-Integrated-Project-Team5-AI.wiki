"""Build the explainable R1-R6 Food Concept Resolution Policy artifacts.

K-FIND raw observations are the source of truth.  The existing middle-role
review is joined only as reviewed/proposed edge evidence; seed and historical
product candidates are used only for impact and priority reporting.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
RAW_PATH = ROOT / "inbox" / "kfind_raw_food_observation_v1.parquet"
SEED_PATH = DATA / "food_concept_seed_v1.parquet"
REVIEW_PATH = DATA / "kfind_middle_role_review_v1.parquet"
IDENTITY_PATH = DATA / "kfind_source_identity_resolution_v1.parquet"
RULE_VERSION = "food_concept_resolution_policy_v1"
DATE = "2026-08-27"
CONFIRMED_IDENTITIES = {
    "CONFIRMED_UNIQUE_CODE", "CONFIRMED_NORMALIZED_MERGE", "CONFIRMED_INTERNAL_BRANCH_CODE",
}
SIZE_QUALIFIER = re.compile(r"^(?P<identity>.+?)\((?P<size>\d+(?:-\d+)?cm(?:이상|미만)?)\)$")


POLICIES = [
    {
        "policy_id": "R1", "policy_name": "REPRESENTATIVE_FACET",
        "definition": "대표식품이 Food identity이고 middle은 품종·원산지·재배조건·스타일 등의 속성인 유형",
        "concept_source_level": "REPRESENTATIVE", "default_middle_action": "FACET",
        "small_category_action": "SELECTOR", "detail_state_action": "SELECTOR",
        "decision_rule": "middle을 제거해도 식품 identity가 유지되고 middle이 속성 역할이면 적용",
        "service_rationale": "레시피·보관 연결 단위를 유지하면서 상품의 세부 특성을 facet으로 보존",
        "representative_examples": "고구마|시금치|멥쌀|된장|간장",
        "middle_examples": "베니하루까|신동진|하우스|노지|재래", "known_exceptions": "같은 parent 안의 독립 subtype edge는 R2 override",
    },
    {
        "policy_id": "R2", "policy_name": "MIDDLE_IDENTITY",
        "definition": "대표식품은 family이고 middle이 독립적인 구매·조리 identity인 유형",
        "concept_source_level": "MIDDLE", "default_middle_action": "PROMOTE",
        "small_category_action": "SELECTOR", "detail_state_action": "SELECTOR",
        "decision_rule": "middle 제거 시 상품·레시피의 핵심 identity가 손실되면 적용",
        "service_rationale": "상위 family로 과도하게 합쳐지는 검색·레시피 오연결 방지",
        "representative_examples": "호박|국수", "middle_examples": "애호박|단호박|소면|우동",
        "known_exceptions": "품종·제조조건 edge는 R1 override",
    },
    {
        "policy_id": "R3", "policy_name": "COMPOSITE_IDENTITY",
        "definition": "대표식품이 가공형태이고 middle이 원료라서 두 값을 결합해야 identity가 되는 유형",
        "concept_source_level": "REPRESENTATIVE_PLUS_MIDDLE", "default_middle_action": "PROMOTE",
        "small_category_action": "SELECTOR", "detail_state_action": "SELECTOR",
        "decision_rule": "middle 단독명이 다른 원물과 충돌하고 parent+middle이 실제 식품명이면 적용",
        "service_rationale": "옥수수와 옥수수 전분 같은 원물·가공재료 identity 혼동 방지",
        "representative_examples": "전분|당면", "middle_examples": "옥수수|고구마|감자",
        "known_exceptions": "혼합원료·의미 불명 edge는 HOLD",
    },
    {
        "policy_id": "R4", "policy_name": "REPRESENTATIVE_WITH_PART_OR_FORM",
        "definition": "대표식품이 공통 identity이고 small/detail 값이 부위·형태·상태 selector인 유형",
        "concept_source_level": "REPRESENTATIVE", "default_middle_action": "IGNORE",
        "small_category_action": "PART_OR_FORM_SELECTOR", "detail_state_action": "STATE_SELECTOR",
        "decision_rule": "서비스 차이가 identity보다 부위·형태·상태 선택에 의해 발생하면 적용",
        "service_rationale": "PoC에서 육류·난류 등을 부위별 Concept으로 과분할하지 않음",
        "representative_examples": "소고기|돼지고기|달걀", "middle_examples": "",
        "known_exceptions": "독립 식품 species/subtype edge는 R2 검토",
    },
    {
        "policy_id": "R5", "policy_name": "SOURCE_BRANCH_IDENTITY",
        "definition": "같은 이름이어도 대분류·대표코드·가공 용도가 다른 source branch를 분리하는 유형",
        "concept_source_level": "SOURCE_BRANCH", "default_middle_action": "IGNORE",
        "small_category_action": "SELECTOR", "detail_state_action": "SELECTOR",
        "decision_rule": "이름이 같아도 source branch와 서비스 사용 identity가 다르면 적용",
        "service_rationale": "양파 원물과 양파 가루 branch의 자동 병합 방지",
        "representative_examples": "채소류/양파|조미료류/양파|채소류/마늘|조미료류/마늘",
        "middle_examples": "", "known_exceptions": "동일 branch의 spelling variant는 resolution table에서 처리",
    },
    {
        "policy_id": "R6", "policy_name": "HOLD",
        "definition": "원천 이상·의미 불명·혼합 role 등으로 재현 가능한 자동 판정이 어려운 유형",
        "concept_source_level": "HOLD", "default_middle_action": "HOLD",
        "small_category_action": "HOLD", "detail_state_action": "HOLD",
        "decision_rule": "원천과 승인 근거만으로 R1~R5를 설명할 수 없으면 적용",
        "service_rationale": "추측에 의한 잘못된 Concept 생성과 branch 병합 방지",
        "representative_examples": "대표식품 코드 충돌 branch", "middle_examples": "의미 불명 middle",
        "known_exceptions": "사람 검수 또는 공식 외부 근거 확보 후 재판정",
    },
]

ROLE_POLICY = {
    "IDENTITY_SUBTYPE": ("R2", "PROMOTE_MIDDLE", ""),
    "COMPOSITE_IDENTITY": ("R3", "COMPOSITE", ""),
    "VARIETY": ("R1", "FACET", "variety"),
    "ORIGIN": ("R1", "FACET", "origin"),
    "PRODUCTION_METHOD": ("R1", "FACET", "production_method"),
    "GRADE": ("R1", "FACET", "grade"),
    "BREED": ("R1", "FACET", "breed"),
    "STYLE": ("R1", "FACET", "style"),
    "OTHER_ATTRIBUTE": ("R1", "FACET", "other_attribute"),
    "NONE": ("R1", "REPRESENTATIVE", ""),
    "HOLD": ("R6", "HOLD", ""),
}

DEFAULT_OVERRIDES = {
    "고구마": ("R1", "작업지시서 regression: 하위 품종을 facet으로 처리"),
    "멥쌀": ("R1", "작업지시서 regression: 하위 품종을 facet으로 처리"),
    "시금치": ("R1", "작업지시서 regression: 재배조건·품종 혼합 edge를 개별 override"),
    "된장": ("R1", "작업지시서 regression: 재래는 style facet"),
    "간장": ("R1", "작업지시서 regression: 재래는 style facet"),
    "호박": ("R2", "작업지시서 regression: 애호박·단호박은 독립 identity"),
    "국수": ("R2", "작업지시서 regression: 소면·우동·중면은 독립 identity"),
    "전분": ("R3", "작업지시서 regression: parent+원료 composite identity"),
    "당면": ("R3", "작업지시서 regression: parent+원료 composite identity"),
}

# Explicit human policy decisions for relations that cannot be inferred safely
# from the raw K-FIND labels alone.
EDGE_OVERRIDES = {
    # Rice cultivar names select K-FIND observations together with a milling
    # form. They remain facets rather than recipe-level Food Concepts.
    ("멥쌀", "하이아미"): {
        "middle_role": "VARIETY", "resolved_policy": "R1",
        "concept_action": "FACET", "facet_type": "variety", "facet_value": "하이아미",
        "normalized_identity_name": "", "review_status": "HUMAN_APPROVED",
        "review_basis": "사용자 결정: K-FIND 멥쌀 품종은 variety facet으로 보존",
    },
    ("멥쌀", "영호진미"): {
        "middle_role": "VARIETY", "resolved_policy": "R1",
        "concept_action": "FACET", "facet_type": "variety", "facet_value": "영호진미",
        "normalized_identity_name": "", "review_status": "HUMAN_APPROVED",
        "review_basis": "사용자 결정: K-FIND 멥쌀 품종은 variety facet으로 보존",
    },
    ("찹쌀", "백진주"): {
        "middle_role": "IDENTITY_SUBTYPE", "resolved_policy": "R2",
        "concept_action": "PROMOTE_MIDDLE", "facet_type": "", "facet_value": "",
        "normalized_identity_name": "", "review_status": "HUMAN_APPROVED",
        "review_basis": "사용자 결정: 백진주는 멥쌀·찹쌀 어느 쪽도 아닌 독립 쌀 identity; K-FIND 찹쌀 branch는 source provenance로만 보존",
    },
    ("토마토", "방울토마토"): {
        "middle_role": "IDENTITY_SUBTYPE", "resolved_policy": "R2",
        "concept_action": "PROMOTE_MIDDLE", "facet_type": "", "facet_value": "",
        "normalized_identity_name": "", "review_status": "HUMAN_APPROVED",
        "review_basis": "사용자 결정: 방울토마토는 토마토와 구별되는 구매·조리 identity로 승격",
    },
    ("상추", "로메인"): {
        "middle_role": "IDENTITY_SUBTYPE", "resolved_policy": "R2",
        "concept_action": "PROMOTE_MIDDLE", "facet_type": "", "facet_value": "",
        "normalized_identity_name": "", "review_status": "HUMAN_APPROVED",
        "review_basis": "사용자 결정: 로메인은 상추와 구별되는 구매·조리 identity로 승격",
    },
    ("느타리버섯", "참타리버섯"): {
        "middle_role": "VARIETY", "resolved_policy": "R1",
        "concept_action": "FACET", "facet_type": "variety", "facet_value": "참타리버섯",
        "normalized_identity_name": "", "review_status": "HUMAN_APPROVED",
        "review_basis": "사용자 결정: 참타리버섯은 느타리버섯의 variety facet",
    },
}


def join_unique(values: pd.Series, limit: int = 8) -> str:
    result = list(dict.fromkeys(str(v) for v in values if str(v) and str(v) != "해당없음"))
    return "|".join(result[:limit])


def write(df: pd.DataFrame, stem: str) -> None:
    df.to_parquet(DATA / f"{stem}.parquet", index=False)
    df.to_csv(DATA / f"{stem}.csv", index=False, encoding="utf-8-sig")


def build_profile(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    profile = (
        raw.groupby(["large_category_code", "large_category_name"], dropna=False)
        .agg(
            source_row_count=("source_row_number", "size"),
            representative_code_count=("representative_food_code", "nunique"),
            representative_name_count=("representative_food_name_raw", "nunique"),
            middle_code_count=("middle_category_code", "nunique"),
            middle_name_count=("middle_category_name", "nunique"),
            small_category_count=("small_category_name", "nunique"),
            detail_state_count=("detail_state_name", "nunique"),
            representative_code_collision_rows=("representative_code_collision", "sum"),
            source_food_code_duplicate_rows=("source_food_code_duplicate", "sum"),
        )
        .reset_index()
        .sort_values("large_category_code", kind="stable")
    )
    reps = (
        raw.groupby(
            ["large_category_code", "large_category_name", "representative_food_code", "representative_food_name_raw"],
            dropna=False,
        )
        .agg(
            source_row_count=("source_row_number", "size"),
            middle_count=("middle_category_name", lambda x: x[~x.fillna("").isin(["", "해당없음"])].nunique()),
            middle_names=("middle_category_name", join_unique),
            small_category_patterns=("small_category_name", join_unique),
            detail_state_patterns=("detail_state_name", join_unique),
            representative_code_collision=("representative_code_collision", "any"),
            source_food_code_duplicate=("source_food_code_duplicate", "any"),
        )
        .reset_index()
    )
    return profile, reps


def default_policy_for_rep(rep: dict, rep_name_branch_count: dict[str, int], roles: list[str]) -> tuple[str, str]:
    if rep.get("source_identity_status") not in CONFIRMED_IDENTITIES:
        return "R6", "대표식품 코드 충돌로 source identity HOLD"
    name = str(rep["representative_food_name_raw"])
    if name in DEFAULT_OVERRIDES:
        return DEFAULT_OVERRIDES[name]
    if rep_name_branch_count.get(name, 0) > 1:
        return "R5", "동일 대표식품명이 복수 source branch에 존재"
    if str(rep["large_category_code"]) in {"09", "10"}:
        return "R4", "육류·난류의 small/detail 값은 part/form selector 중심"
    known = [ROLE_POLICY[role][0] for role in roles if role in ROLE_POLICY and role != "HOLD"]
    if known and len(set(known)) == 1:
        return known[0], "검토된 edge role이 동일 policy pattern을 가리킴"
    return "R6", "대표식품 default를 자동 확정할 근거 부족; edge별 검토 필요"


def build_assignment(raw: pd.DataFrame, reps: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    review = pd.read_parquet(REVIEW_PATH).copy()
    resolution = pd.read_parquet(IDENTITY_PATH)[
        [
            "large_category_code", "representative_food_code", "representative_food_name_raw",
            "resolved_representative_code", "resolved_representative_name",
            "canonical_branch_id", "source_identity_status",
        ]
    ]
    rep_name_branch_count = reps.groupby("representative_food_name_raw").size().to_dict()
    role_by_rep = review.groupby(
        ["large_category_code", "representative_food_code", "representative_food_name_raw"]
    ).middle_role.apply(list).to_dict()
    defaults = {}
    default_basis = {}
    for rep in reps.to_dict("records"):
        key = (rep["large_category_code"], rep["representative_food_code"], rep["representative_food_name_raw"])
        policy, basis = default_policy_for_rep(rep, rep_name_branch_count, role_by_rep.get(key, []))
        defaults[key], default_basis[key] = policy, basis

    rep_assignment = reps.merge(
        resolution,
        on=["large_category_code", "representative_food_code", "representative_food_name_raw"],
        how="left",
        validate="one_to_one",
    )
    rep_records = rep_assignment.to_dict("records")
    for rep in rep_records:
        key = (rep["large_category_code"], rep["representative_food_code"], rep["representative_food_name_raw"])
        policy, basis = default_policy_for_rep(rep, rep_name_branch_count, role_by_rep.get(key, []))
        defaults[key], default_basis[key] = policy, basis
    rep_assignment["representative_default_policy"] = rep_assignment.apply(
        lambda row: defaults[(row.large_category_code, row.representative_food_code, row.representative_food_name_raw)], axis=1
    )
    rep_assignment["representative_default_policy_basis"] = rep_assignment.apply(
        lambda row: default_basis[(row.large_category_code, row.representative_food_code, row.representative_food_name_raw)], axis=1
    )
    rep_assignment["policy_rule_version"] = RULE_VERSION

    relation_keys = [
        "large_category_code", "large_category_name", "representative_food_code",
        "representative_food_name_raw", "middle_category_code", "middle_category_name",
    ]
    middle = raw[~raw.middle_category_name.fillna("").isin(["", "해당없음"])]
    assignment = (
        middle.groupby(relation_keys, dropna=False)
        .agg(
            source_row_count=("source_row_number", "size"),
            example_source_food_codes=("source_food_code", lambda x: join_unique(x, 5)),
            example_source_food_names=("source_food_name_raw", lambda x: join_unique(x, 3)),
            example_small_categories=("small_category_name", join_unique),
            example_detail_states=("detail_state_name", join_unique),
            representative_code_collision=("representative_code_collision", "any"),
            source_food_code_duplicate=("source_food_code_duplicate", "any"),
        )
        .reset_index()
    )
    review_columns = relation_keys + [
        "middle_role", "concept_action", "facet_type", "facet_value", "source_anomaly_flag",
        "source_anomaly_reasons", "selected_for_poc", "review_status", "review_basis", "reviewer", "reviewed_at",
    ]
    assignment = assignment.merge(review[review_columns], on=relation_keys, how="left", validate="one_to_one")
    assignment = assignment.merge(
        resolution,
        on=["large_category_code", "representative_food_code", "representative_food_name_raw"],
        how="left",
        validate="many_to_one",
    )
    assignment["representative_default_policy"] = assignment.apply(
        lambda row: defaults[(row.large_category_code, row.representative_food_code, row.representative_food_name_raw)], axis=1
    )
    assignment["representative_default_policy_basis"] = assignment.apply(
        lambda row: default_basis[(row.large_category_code, row.representative_food_code, row.representative_food_name_raw)], axis=1
    )

    def resolve(row: pd.Series) -> pd.Series:
        middle_name = str(row["middle_category_name"] or "")
        override = EDGE_OVERRIDES.get((str(row["representative_food_name_raw"]), middle_name))
        if override and row.get("source_identity_status") in CONFIRMED_IDENTITIES:
            return pd.Series({key: override[key] for key in [
                "middle_role", "resolved_policy", "concept_action", "facet_type",
                "facet_value", "normalized_identity_name", "review_status",
            ]})
        size_match = SIZE_QUALIFIER.match(middle_name)
        # A size-qualified seafood middle still carries a species identity.
        # The normalized species is the R2 Concept; the parentheses are a
        # selector/facet value and must never produce separate Concepts.
        if str(row["large_category_code"]) == "11" and size_match:
            status = "HUMAN_APPROVED"
            return pd.Series({
                "middle_role": "IDENTITY_SUBTYPE",
                "resolved_policy": "R2",
                "concept_action": "PROMOTE_MIDDLE",
                "facet_type": "size",
                "facet_value": size_match.group("size"),
                "normalized_identity_name": size_match.group("identity"),
                "review_status": status,
            })
        role = str(row.get("middle_role") or "HOLD")
        policy, action, inferred_facet = ROLE_POLICY.get(role, ROLE_POLICY["HOLD"])
        if (
            (bool(row.get("source_anomaly_flag")) and row.get("source_identity_status") not in CONFIRMED_IDENTITIES)
            or row.get("source_identity_status") not in CONFIRMED_IDENTITIES
        ):
            policy, action, inferred_facet, role = "R6", "HOLD", "", "HOLD"
        status = str(row.get("review_status") or "")
        assignment_status = (
            "HUMAN_APPROVED" if status == "RULE_APPROVED"
            else "AUTO_PROPOSED" if status == "PROPOSED"
            else "HOLD"
        )
        if policy == "R6":
            assignment_status = "HOLD"
        return pd.Series(
            {
                "middle_role": role,
                "resolved_policy": policy,
                "concept_action": action,
                "facet_type": str(row.get("facet_type") or inferred_facet),
                "review_status": assignment_status,
                "normalized_identity_name": "",
            }
        )

    resolved = assignment.apply(resolve, axis=1)
    for column in resolved.columns:
        assignment[column] = resolved[column]
    for (parent, middle_name), override in EDGE_OVERRIDES.items():
        mask = assignment.representative_food_name_raw.eq(parent) & assignment.middle_category_name.eq(middle_name)
        assignment.loc[mask, "review_basis"] = override["review_basis"]
        assignment.loc[mask, "reviewer"] = "user_instruction"
        assignment.loc[mask, "reviewed_at"] = DATE
    assignment["edge_overrides_default"] = assignment.resolved_policy.ne(assignment.representative_default_policy)
    assignment["policy_rule_version"] = RULE_VERSION
    columns = [
        *relation_keys, "canonical_branch_id", "resolved_representative_code", "resolved_representative_name", "source_identity_status",
        "representative_default_policy", "representative_default_policy_basis",
        "middle_role", "resolved_policy", "concept_action", "facet_type", "facet_value", "normalized_identity_name",
        "edge_overrides_default", "source_row_count", "example_source_food_codes",
        "example_source_food_names", "example_small_categories", "example_detail_states",
        "representative_code_collision", "source_food_code_duplicate", "source_anomaly_flag",
        "source_anomaly_reasons", "selected_for_poc", "review_status", "review_basis",
        "reviewer", "reviewed_at", "policy_rule_version",
    ]
    assignment = assignment[columns].sort_values(relation_keys, kind="stable").reset_index(drop=True)
    rep_assignment = rep_assignment.sort_values(
        ["large_category_code", "representative_food_code", "representative_food_name_raw"], kind="stable"
    ).reset_index(drop=True)
    return assignment, rep_assignment


def policy_markdown(policy: pd.DataFrame) -> str:
    lines = [
        "# Food Concept Resolution Policy v1", "",
        "> K-FIND 계층을 특정 컬럼 하나로 일괄 사용하지 않고 representative-middle semantic pattern에 따라 결정한다.", "",
        "| Policy | 기준 계층 | middle 처리 | 결정 규칙 |",
        "| --- | --- | --- | --- |",
    ]
    for row in policy.itertuples(index=False):
        lines.append(f"| `{row.policy_id}_{row.policy_name}` | {row.concept_source_level} | {row.default_middle_action} | {row.decision_rule} |")
    lines += [
        "", "## 공통 우선순위", "",
        "1. source anomaly 또는 미해결 code collision은 항상 `R6_HOLD`다. 원본 코드를 보존한 내부 branch resolution이 등록되면 그 branch는 예외적으로 확정할 수 있다.",
        "2. 승인된 edge role은 representative default보다 우선한다.",
        "3. 이름이 같아도 source path가 다르면 `R5_SOURCE_BRANCH_IDENTITY`로 분리한다.",
        "4. small category와 detail state는 기본적으로 selector이며, Concept 자동 분할 근거가 아니다.",
        "5. 수산·과일·채소의 크기 표현(예: `갈치(24cm이상)`, 미니오이, 대과)은 동일 identity의 `size` selector/facet이다.",
        "6. `AUTO_PROPOSED`는 후보일 뿐 승인 결과가 아니다.",
    ]
    return "\n".join(lines) + "\n"


def food_group_markdown(assignment: pd.DataFrame, rep_assignment: pd.DataFrame) -> str:
    counts = rep_assignment.groupby(["large_category_code", "large_category_name", "representative_default_policy"]).size().reset_index(name="branch_count")
    dominant = []
    for (_, name), group in counts.groupby(["large_category_code", "large_category_name"]):
        ordered = group.sort_values(["branch_count", "representative_default_policy"], ascending=[False, True])
        dominant.append((name, " / ".join(f"{r.representative_default_policy}:{r.branch_count}" for r in ordered.itertuples(index=False))))
    lines = [
        "# 식품군별 Food Concept Resolution Policy 요약 v1", "",
        "| K-FIND 식품군 | 관측된 representative default 분포 | 기본 해석 | 주요 예외 |",
        "| --- | --- | --- | --- |",
    ]
    descriptions = {
        "곡류": "품종형은 R1, 국수 family는 R2", "감자 및 전분류": "서류 품종은 R1, 전분·당면은 R3",
        "채소류": "원물 대표식품 중심이지만 subtype·재배조건 edge가 혼재", "육류": "R4 part/form selector 중심",
        "난류": "R4 part/form selector 중심", "조미료류": "원물 동명 branch는 R5, style은 R1",
    }
    for name, distribution in dominant:
        lines.append(f"| {name} | {distribution} | {descriptions.get(name, '원천 구조와 edge role별 보수적 판정')} | 승인 edge가 default를 override |")
    lines += [
        "", "## Regression 대표 사례", "",
        "| 사례 | 판정 | 이유 |", "| --- | --- | --- |",
        "| 고구마 > 베니하루까·신자미 | R1 / VARIETY / FACET | 대표식품은 유지되고 하위는 품종 |",
        "| 멥쌀 > 신동진·하이아미 / 찹쌀 > 백진주 | R1 facet / R2 promote | 백진주는 사용자 결정에 따라 멥·찰 어느 쪽도 아닌 독립 identity |",
        "| 호박 > 애호박·단호박 | R2 / IDENTITY_SUBTYPE / PROMOTE_MIDDLE | 구매·조리 identity가 독립적 |",
        "| 토마토 > 방울토마토 | R2 / IDENTITY_SUBTYPE / PROMOTE_MIDDLE | 사용자 결정: 레시피에서 구별되는 구매·조리 identity |",
        "| 국수 > 소면·우동·중면 | R2 / IDENTITY_SUBTYPE / PROMOTE_MIDDLE | 상위 국수만으로는 검색 범위가 과도함 |",
        "| 전분 > 옥수수·고구마·감자 | R3 / COMPOSITE_IDENTITY / COMPOSITE | 원료 단독명이 아닌 parent+원료 identity |",
        "| 당면 > 고구마 | R3 / COMPOSITE_IDENTITY / COMPOSITE | 고구마 원물과 고구마 당면을 분리 |",
        "| 시금치 > 노지·하우스 | R1 / PRODUCTION_METHOD / FACET | 재배조건이며 Concept이 아님 |",
        "| 시금치 > 섬초·포항초 | HOLD | 현재 승인 근거 부족; mixed edge를 억지로 통일하지 않음 |",
        "| 된장·간장 > 재래 | R1 / STYLE / FACET | 제조 style 속성 |",
        "| 갈치류 > 갈치(24cm 이상·미만) | R2 / IDENTITY_SUBTYPE + size facet | 갈치 Concept 하나에 size selector를 연결 |",
        "| 상추 > 로메인 | R2 / IDENTITY_SUBTYPE / PROMOTE_MIDDLE | 사용자 결정: 상추와 구별되는 구매·조리 identity |",
        "| 느타리버섯 > 참타리버섯 | R1 / VARIETY / FACET | 사용자 결정: 느타리버섯의 variety facet |",
        "| 양파·마늘 원물/조미료 branch | R5 | 동일 이름이어도 source branch와 사용 identity가 다름 |",
        "| 무 > 조선무 / 무청 > 조선무 | R1 facet / R6 HOLD | 동일 middle 이름도 parent path에 따라 의미와 원천 상태가 다름 |",
    ]
    return "\n".join(lines) + "\n"


def impact_markdown(seed: pd.DataFrame, assignment: pd.DataFrame, rep_assignment: pd.DataFrame) -> str:
    action_counts = Counter(assignment.concept_action)
    policy_counts = Counter(assignment.resolved_policy)
    old_middle = seed.source_level.eq("middle_category").sum()
    promoted = assignment.concept_action.isin(["PROMOTE_MIDDLE", "COMPOSITE"])
    proposed_names = assignment.loc[promoted, "middle_category_name"].astype(str)
    old_collision = int(seed[seed.source_level.eq("middle_category")].display_name.duplicated(keep=False).sum())
    new_collision = int(proposed_names.duplicated(keep=False).sum())
    lines = [
        "# Food Concept Resolution Policy v1 영향 분석", "",
        f"기존 seed는 middle 후보 {int(old_middle):,}개와 representative fallback {int(seed.source_level.eq('representative_fallback').sum()):,}개를 모두 HOLD로 보유했다.",
        "신규 정책은 middle을 일괄 Concept으로 보지 않고 승인·제안·HOLD를 분리한다.", "",
        "| 지표 | 건수 |", "| --- | ---: |",
        f"| 기존 middle Concept 후보 | {int(old_middle)} |",
        f"| R2 middle 승격 edge | {policy_counts['R2']} |",
        f"| R3 composite edge | {policy_counts['R3']} |",
        f"| facet 전환 edge | {action_counts['FACET']} |",
        f"| 대표식품으로 흡수되는 middle edge | {action_counts['FACET'] + action_counts['REPRESENTATIVE']} |",
        f"| R4 default representative branch | {int(rep_assignment.representative_default_policy.eq('R4').sum())} |",
        f"| R5 default source branch | {int(rep_assignment.representative_default_policy.eq('R5').sum())} |",
        f"| HOLD edge | {action_counts['HOLD']} |",
        f"| 기존 중분류 display-name 중복 행 | {old_collision} |",
        f"| 승격/composite 후보 중 middle-name 중복 행 | {new_collision} |",
        "", "`R3`의 실제 display name은 middle 단독명이 아니라 `대표식품+middle` 규칙으로 생성해야 하므로 위 신규 middle-name 중복 수는 최종 표시명 충돌 수가 아니라 검토 상한이다.",
    ]
    return "\n".join(lines) + "\n"


def combined_policy_document(policy: pd.DataFrame, seed: pd.DataFrame, assignment: pd.DataFrame, rep_assignment: pd.DataFrame) -> str:
    """Produce the sole human-facing policy and explanation document."""
    policy_section = policy_markdown(policy).replace("# Food Concept Resolution Policy v1", "# Food Concept Resolution Policy v1 — 정책과 적용 근거", 1)
    group_section = food_group_markdown(assignment, rep_assignment)
    group_section = group_section.replace("# 식품군별 Food Concept Resolution Policy 요약 v1", "## 식품군·구조별 적용", 1)
    impact_section = impact_markdown(seed, assignment, rep_assignment)
    impact_section = impact_section.replace("# Food Concept Resolution Policy v1 영향 분석", "## 기존 seed 대비 영향", 1)
    source_section = f"""## 적용 범위와 검수 상태

이 문서의 정본 입력은 `kfind_raw_food_observation_v1.parquet`이다. 기계 처리용 정본은
`data/food-master/food_concept_resolution_policy_v1.csv`,
`data/food-master/kfind_representative_policy_assignment_v1.parquet`,
`data/food-master/kfind_rep_middle_policy_assignment_v1.parquet`이다.

현재 PoC 우선 edge 200개 가운데 {int(assignment[assignment.selected_for_poc.fillna(False)].review_status.eq('HUMAN_APPROVED').sum())}개만 `HUMAN_APPROVED`이고, {int(assignment[assignment.selected_for_poc.fillna(False)].review_status.eq('AUTO_PROPOSED').sum())}개는 `AUTO_PROPOSED`, {int(assignment[assignment.selected_for_poc.fillna(False)].review_status.eq('HOLD').sum())}개는
`HOLD`다. 따라서 이 문서는 대량 Food Concept 생성 규칙이 아니라, 승인 edge를 늘리며 재현 가능하게
Concept을 생성하기 위한 정책과 설명이다.

### Food Concept 이름 필드 계약

`food_concept_id`는 내부 조인 키이고, 사람·검색·상품 매핑에서 사용하는 canonical 이름은
`food_concept_name`이다. `display_name`은 하위 호환을 위한 표시용 복제 필드이며 두 값은 항상
같아야 한다. 예를 들어 `전분 → 고구마`의 `food_concept_name`은 `고구마`가 아니라
`고구마 전분`이다. 원천 경로와 중분류는 별도 필드로 보존한다.

"""
    return policy_section + "\n" + source_section + group_section + "\n" + impact_section


def validate_regressions(assignment: pd.DataFrame) -> dict[str, bool]:
    def check(parent: str, middle: str, policy: str, role: str, action: str) -> bool:
        rows = assignment[
            assignment.representative_food_name_raw.eq(parent)
            & assignment.middle_category_name.eq(middle)
        ]
        return len(rows) == 1 and bool(
            rows.resolved_policy.eq(policy).all()
            and rows.middle_role.eq(role).all()
            and rows.concept_action.eq(action).all()
        )
    tests = {
        "sweet_potato_variety": check("고구마", "베니하루까", "R1", "VARIETY", "FACET"),
        "pumpkin_subtype": check("호박", "애호박", "R2", "IDENTITY_SUBTYPE", "PROMOTE_MIDDLE"),
        "noodle_subtype": check("국수", "소면", "R2", "IDENTITY_SUBTYPE", "PROMOTE_MIDDLE"),
        "starch_composite": check("전분", "옥수수", "R3", "COMPOSITE_IDENTITY", "COMPOSITE"),
        "glass_noodle_composite": check("당면", "고구마", "R3", "COMPOSITE_IDENTITY", "COMPOSITE"),
        "spinach_production": check("시금치", "하우스", "R1", "PRODUCTION_METHOD", "FACET"),
        "doenjang_style": check("된장", "재래", "R1", "STYLE", "FACET"),
        "soy_sauce_style": check("간장", "재래", "R1", "STYLE", "FACET"),
        "radish_path": check("무", "조선무", "R1", "VARIETY", "FACET"),
        "radish_leaf_hold": check("무청", "조선무", "R6", "HOLD", "HOLD"),
        "romaine_identity": check("상추", "로메인", "R2", "IDENTITY_SUBTYPE", "PROMOTE_MIDDLE"),
        "cherry_tomato_identity": check("토마토", "방울토마토", "R2", "IDENTITY_SUBTYPE", "PROMOTE_MIDDLE"),
        "rice_high_amylose_variety": check("멥쌀", "하이아미", "R1", "VARIETY", "FACET"),
        "rice_youngho_jinmi_variety": check("멥쌀", "영호진미", "R1", "VARIETY", "FACET"),
        "baekjinju_identity_exception": check("찹쌀", "백진주", "R2", "IDENTITY_SUBTYPE", "PROMOTE_MIDDLE"),
        "cham_tari_facet": check("느타리버섯", "참타리버섯", "R1", "VARIETY", "FACET"),
    }
    if not all(tests.values()):
        raise AssertionError({name: passed for name, passed in tests.items() if not passed})
    return tests


def main() -> None:
    raw = pd.read_parquet(RAW_PATH).copy()
    seed = pd.read_parquet(SEED_PATH).copy()
    profile, reps = build_profile(raw)
    assignment, rep_assignment = build_assignment(raw, reps)
    policy = pd.DataFrame(POLICIES)
    policy["status"] = "APPROVED_POLICY_DEFINITION"
    policy["created_at"] = DATE
    policy["updated_at"] = DATE
    tests = validate_regressions(assignment)
    assert len(assignment) == len(assignment.drop_duplicates([
        "large_category_code", "representative_food_code", "representative_food_name_raw",
        "middle_category_code", "middle_category_name",
    ]))
    unresolved_anomalies = assignment.source_anomaly_flag & ~assignment.source_identity_status.isin(CONFIRMED_IDENTITIES)
    assert assignment.loc[unresolved_anomalies, "resolved_policy"].eq("R6").all()
    assert assignment.loc[unresolved_anomalies, "concept_action"].eq("HOLD").all()
    assert set(assignment.resolved_policy) <= {f"R{i}" for i in range(1, 7)}
    assert rep_assignment[
        rep_assignment.representative_food_name_raw.isin(["양파", "마늘"])
        & rep_assignment.large_category_code.isin(["06", "18"])
    ].representative_default_policy.eq("R5").all()

    write(profile, "kfind_resolution_structure_profile_v1")
    write(reps, "kfind_representative_structure_profile_v1")
    write(rep_assignment, "kfind_representative_policy_assignment_v1")
    write(assignment, "kfind_rep_middle_policy_assignment_v1")
    policy.to_csv(DATA / "food_concept_resolution_policy_v1.csv", index=False, encoding="utf-8-sig")
    (ROOT / "docs/architecture/food-concept-resolution-policy.md").write_text(
        combined_policy_document(policy, seed, assignment, rep_assignment), encoding="utf-8"
    )
    manifest = {
        "rule_version": RULE_VERSION,
        "raw_observation_count": int(len(raw)),
        "representative_branch_count": int(len(reps)),
        "representative_middle_edge_count": int(len(assignment)),
        "representative_default_policy_counts": {str(k): int(v) for k, v in rep_assignment.representative_default_policy.value_counts().sort_index().items()},
        "selected_for_poc_edge_count": int(assignment.selected_for_poc.fillna(False).sum()),
        "selected_for_poc_review_status_counts": {
            str(k): int(v)
            for k, v in assignment[assignment.selected_for_poc.fillna(False)].review_status.value_counts().sort_index().items()
        },
        "assignment_review_status_counts": {str(k): int(v) for k, v in assignment.review_status.value_counts().sort_index().items()},
        "resolved_policy_counts": {str(k): int(v) for k, v in assignment.resolved_policy.value_counts().sort_index().items()},
        "concept_action_counts": {str(k): int(v) for k, v in assignment.concept_action.value_counts().sort_index().items()},
        "regression_checks": tests,
    }
    (DATA / "food_concept_resolution_policy_v1.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
