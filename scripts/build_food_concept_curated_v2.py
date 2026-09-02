"""Build the curated Food Master from the R1-R6 policy assignments.

Representative concepts retain safe K-FIND branches.  Middle concepts are
created only from HUMAN_APPROVED R2/R3 assignments; size-qualified seafood
edges coalesce to their normalized species name and keep size as a facet.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
REPS = DATA / "kfind_representative_policy_assignment_v1.parquet"
EDGES = DATA / "kfind_rep_middle_policy_assignment_v1.parquet"
RULE_VERSION = "food_concept_curated_v2"
SAFE = {"CONFIRMED_UNIQUE_CODE", "CONFIRMED_NORMALIZED_MERGE", "CONFIRMED_INTERNAL_BRANCH_CODE"}

# Logical parents are query and recipe-language concepts.  They deliberately
# have no K-FIND observation binding, so product matching must resolve to a
# mappable child such as 멥쌀 or 찹쌀.
LOGICAL_PARENTS = [
    {
        "food_concept_name": "쌀",
        "large_category_code": "01",
        "large_category_name": "곡류",
        "review_basis": "사용자 결정: 일반 검색·레시피 표현용 상위 Concept; 영양·상품 매핑은 멥쌀·찹쌀·백진주 child로 확정",
    },
]

LOGICAL_PARENT_CHILDREN = {"쌀": ["멥쌀", "찹쌀", "백진주"]}


def write(df: pd.DataFrame, stem: str) -> None:
    df.to_parquet(DATA / f"{stem}.parquet", index=False)
    df.to_csv(DATA / f"{stem}.csv", index=False, encoding="utf-8-sig")


def main() -> None:
    reps = pd.read_parquet(REPS)
    edges = pd.read_parquet(EDGES)
    rows: list[dict] = []
    for r in reps[reps.source_identity_status.isin(SAFE)].to_dict("records"):
        rows.append({
            "food_concept_name": r["resolved_representative_name"],
            "display_name": r["resolved_representative_name"], "concept_level": "REPRESENTATIVE",
            "source_dataset": "K-FIND", "source_dataset_version": "kfind_raw_food_observation_v1",
            "large_category_code": r["large_category_code"], "large_category_name": r["large_category_name"],
            "representative_food_code": r["representative_food_code"],
            "resolved_representative_code": r["resolved_representative_code"],
            "representative_food_name_raw": r["representative_food_name_raw"], "middle_category_code": "",
            "middle_category_name": "", "normalized_identity_name": "", "concept_status": "APPROVED",
            "review_status": "POLICY_APPROVED_REPRESENTATIVE",
            "review_basis": "확정 source identity의 representative anchor",
            "source_identity_status": r["source_identity_status"], "policy_rule_version": RULE_VERSION,
        })
    promoted = edges[
        edges.source_identity_status.isin(SAFE)
        & edges.review_status.eq("HUMAN_APPROVED")
        & edges.resolved_policy.isin(["R2", "R3"])
    ].copy()
    promoted["display_name"] = promoted.apply(
        lambda r: r["normalized_identity_name"] or (
            f"{r['middle_category_name']} {r['resolved_representative_name']}" if r["resolved_policy"] == "R3" else r["middle_category_name"]
        ), axis=1,
    )
    # Several size bands refer to one species concept.  Keep one record and
    # retain all source middle codes as provenance in the companion edge file.
    promoted = promoted.drop_duplicates(
        ["large_category_code", "resolved_representative_code", "display_name"], keep="first"
    )
    for r in promoted.to_dict("records"):
        rows.append({
            "food_concept_name": r["display_name"], "display_name": r["display_name"], "concept_level": "PROMOTED_MIDDLE",
            "source_dataset": "K-FIND", "source_dataset_version": "kfind_raw_food_observation_v1",
            "large_category_code": r["large_category_code"], "large_category_name": r["large_category_name"],
            "representative_food_code": r["representative_food_code"],
            "resolved_representative_code": r["resolved_representative_code"],
            "representative_food_name_raw": r["representative_food_name_raw"],
            "middle_category_code": r["middle_category_code"], "middle_category_name": r["middle_category_name"],
            "normalized_identity_name": r["normalized_identity_name"], "concept_status": "APPROVED",
            "review_status": r["review_status"], "review_basis": r["review_basis"],
            "source_identity_status": r["source_identity_status"], "policy_rule_version": RULE_VERSION,
        })
    concepts = pd.DataFrame(rows).sort_values(
        ["large_category_code", "resolved_representative_code", "concept_level", "food_concept_name"], kind="stable"
    ).reset_index(drop=True)
    composite_names = set(
        promoted.loc[promoted.resolved_policy.eq("R3"), "display_name"].astype(str)
    )
    if not {"고구마 전분", "옥수수 전분", "감자 전분", "고구마 당면"}.issubset(composite_names):
        raise AssertionError(f"composite Concept 누락: {composite_names}")
    if "고구마" in composite_names:
        raise AssertionError("고구마 전분이 원물 고구마로 축약됨")
    concepts.insert(0, "food_concept_id", concepts.index + 1)
    parent_rows = []
    for parent in LOGICAL_PARENTS:
        parent_rows.append({
            "food_concept_id": len(concepts) + len(parent_rows) + 1,
            "food_concept_name": parent["food_concept_name"], "display_name": parent["food_concept_name"],
            "concept_level": "LOGICAL_PARENT", "source_dataset": "OISH_POLICY",
            "source_dataset_version": RULE_VERSION,
            "large_category_code": parent["large_category_code"], "large_category_name": parent["large_category_name"],
            "representative_food_code": "", "resolved_representative_code": "",
            "representative_food_name_raw": "", "middle_category_code": "", "middle_category_name": "",
            "normalized_identity_name": "", "concept_status": "ABSTRACT",
            "review_status": "HUMAN_APPROVED", "review_basis": parent["review_basis"],
            "source_identity_status": "NOT_APPLICABLE_LOGICAL_PARENT", "policy_rule_version": RULE_VERSION,
        })
    concepts = pd.concat([concepts, pd.DataFrame(parent_rows)], ignore_index=True)
    write(concepts, "food_concept_curated_v2")
    parent_by_name = {
        row["food_concept_name"]: row
        for row in concepts[concepts.concept_level.eq("LOGICAL_PARENT")].to_dict("records")
    }
    child_by_name = {
        row["food_concept_name"]: row
        for row in concepts[
            concepts.concept_level.isin({"REPRESENTATIVE", "PROMOTED_MIDDLE"})
            & concepts.food_concept_name.isin({"멥쌀", "찹쌀", "백진주"})
        ].to_dict("records")
    }
    hierarchy_rows = []
    for parent_name, child_names in LOGICAL_PARENT_CHILDREN.items():
        parent = parent_by_name[parent_name]
        for child_name in child_names:
            child = child_by_name[child_name]
            hierarchy_rows.append({
                "parent_food_concept_id": parent["food_concept_id"], "parent_food_concept_name": parent_name,
                "child_food_concept_id": child["food_concept_id"], "child_food_concept_name": child_name,
                "relation_type": "IS_A", "relation_status": "APPROVED",
                "review_basis": "쌀 상위 Concept의 실제 매핑 child", "policy_rule_version": RULE_VERSION,
            })
    hierarchy = pd.DataFrame(hierarchy_rows)
    if len(hierarchy) != 3 or set(hierarchy.child_food_concept_name) != {"멥쌀", "찹쌀", "백진주"}:
        raise AssertionError("쌀 logical parent hierarchy 생성 실패")
    write(hierarchy, "food_concept_hierarchy_v1")
    manifest = {
        "rule_version": RULE_VERSION, "concept_count": int(len(concepts)),
        "representative_concept_count": int(concepts.concept_level.eq("REPRESENTATIVE").sum()),
        "promoted_middle_concept_count": int(concepts.concept_level.eq("PROMOTED_MIDDLE").sum()),
        "logical_parent_concept_count": int(concepts.concept_level.eq("LOGICAL_PARENT").sum()),
        "size_facet_edge_count": int((edges.facet_type == "size").sum()),
    }
    (DATA / "food_concept_curated_v2.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
