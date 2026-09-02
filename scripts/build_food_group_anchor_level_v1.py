"""Food group anchor-level rules for the K-FIND raw-food Food Master.

Decision (2026-08-27): instead of judging all 997 middle-category relations
one by one, fix the default Food Concept level per K-FIND large category.

  MIDDLE          -> seafood / seaweed: the middle category is the food name.
  REPRESENTATIVE  -> everything else: the representative food is the anchor;
                     a short explicit promote list lifts specific middle
                     categories to their own concept.

Outputs (data/food-master/):
  food_group_anchor_level_v1.{csv,parquet}   one row per large category
  food_group_promote_list_v1.{csv,parquet}   explicit middle promotions
  food_group_concept_projection_v1.{csv,parquet}
                                             derived concept per source row
  food_group_anchor_level_v1.manifest.json   counts + verification result

Nothing here approves a concept; it only applies the group-level decision so
the remaining per-relation review shrinks to the C/D groups.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "inbox" / "전국통합식품영양성분정보_원재료성식품_표준데이터.parquet"
DATA = ROOT / "data" / "food-master"
RULE_VERSION = "food_group_anchor_level_v1"

# ---------------------------------------------------------------------------
# 1. Group-level rules
# ---------------------------------------------------------------------------
# anchor_level: REPRESENTATIVE | MIDDLE
# part_selector_required: small category (부위) must travel with the mapping
# mapping_scope: TARGET = current raw-food PoC, DEFER = later expansion
GROUP_RULES: list[dict] = [
    dict(code="11", name="어패류 및 기타 수산물", anchor_level="MIDDLE", group="A",
         part_selector_required=False, mapping_scope="TARGET",
         collapse_rule="strip_size_qualifier",
         basis="대표식품명이 '-류' 묶음(가자미류·돔류·오징어류·게류). 실제 식품명은 중분류. 중분류 결측 0%."),
    dict(code="12", name="해조류", anchor_level="MIDDLE", group="A",
         part_selector_required=False, mapping_scope="TARGET",
         collapse_rule="strip_size_qualifier",
         basis="김류→김/돌김/참김, 미역류→미역/곰피, 파래류→파래/가시파래. 중분류 결측 0%."),
    dict(code="10", name="난류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="달걀·메추리알·오리알. 유정란=생산방식 facet, 난백/난황=Observation."),
    dict(code="07", name="버섯류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="77%가 중분류 없음. 색상형·재배/야생은 facet."),
    dict(code="05", name="견과 및 종실류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="73%가 중분류 없음. 검정깨/흰깨·밤 품종·땅콩 크기는 facet."),
    dict(code="04", name="두류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="콩 색상·팥 품종·수입산은 facet. 보관·조리 지식이 품종 무관."),
    dict(code="13", name="우유류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="우유·산양유·분유(전지/탈지=form facet). 6행."),
    dict(code="14", name="유지류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="DEFER", collapse_rule="",
         basis="24개 전부 중분류 없음. 기름별 대표식품명이 곧 식품."),
    dict(code="15", name="차류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="DEFER", collapse_rule="",
         basis="85%가 중분류 없음."),
    dict(code="03", name="당류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="DEFER", collapse_rule="",
         basis="꿀 밀원·설탕 색상은 facet."),
    dict(code="18", name="조미료류", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="DEFER", collapse_rule="",
         basis="재래=style facet, 후추 흑/백=facet. 채소류와 동명인 분말은 대분류코드로 구분."),
    dict(code="20", name="기타", anchor_level="REPRESENTATIVE", group="B",
         part_selector_required=False, mapping_scope="DEFER", collapse_rule="",
         basis="대표식품명. 인삼(수삼/백삼/홍삼)만 승격."),
    dict(code="06", name="채소류", anchor_level="REPRESENTATIVE", group="C",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="64%가 중분류 없음. 소비자가 다른 식품으로 취급하는 하위형 14개 대표식품만 승격, 재배·원산지·품종은 facet."),
    dict(code="08", name="과일류", anchor_level="REPRESENTATIVE", group="C",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="중분류가 거의 전부 품종 → variety facet. 감(단감/연시/대봉)·귤(만감류)만 승격."),
    dict(code="01", name="곡류", anchor_level="REPRESENTATIVE", group="C",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="멥쌀 품종 41개 등은 facet, 백미/현미는 소분류 form selector. 국수·파스타·밀가루 승격은 기초 조리 재료 확장 때."),
    dict(code="02", name="감자 및 전분류", anchor_level="REPRESENTATIVE", group="C",
         part_selector_required=False, mapping_scope="TARGET", collapse_rule="",
         basis="감자·고구마·마 품종은 facet. 전분·당면은 결합명 승격(기초 조리 재료 확장 때)."),
    dict(code="09", name="육류", anchor_level="REPRESENTATIVE", group="D",
         part_selector_required=True, mapping_scope="TARGET", collapse_rule="",
         basis="중분류는 한우 등급·수입산·토종 = facet. 상품은 부위 단위로 팔리므로 소분류(부위)를 필수 selector로 둔다."),
]

# ---------------------------------------------------------------------------
# 2. Explicit promote list (representative code, middle code)
# ---------------------------------------------------------------------------
# promote_scope: TARGET = usable in the current raw-food mapping,
#                DEFER  = approved relation, mapping deferred with its group
# display_rule : MIDDLE_NAME | MIDDLE_PLUS_REPRESENTATIVE
PROMOTE: list[tuple[str, str, str, str, str]] = [
    # 채소류
    ("06198", "0619805", "MIDDLE_NAME", "TARGET", "호박 하위형"),
    ("06198", "0619804", "MIDDLE_NAME", "TARGET", "호박 하위형"),
    ("06198", "0619803", "MIDDLE_NAME", "TARGET", "호박 하위형"),
    ("06198", "0619806", "MIDDLE_NAME", "TARGET", "호박 하위형"),
    ("06198", "0619802", "MIDDLE_NAME", "TARGET", "호박 하위형"),
    ("06198", "0619807", "MIDDLE_NAME", "TARGET", "호박 하위형"),
    ("06191", "0619104", "MIDDLE_NAME", "TARGET", "파 하위형"),
    ("06191", "0619103", "MIDDLE_NAME", "TARGET", "파 하위형"),
    ("06191", "0619101", "MIDDLE_NAME", "TARGET", "파 하위형"),
    ("06087", "0608703", "MIDDLE_NAME", "TARGET", "배추 하위형"),
    ("06087", "0608706", "MIDDLE_NAME", "TARGET", "배추 하위형"),
    ("06101", "0610103", "MIDDLE_NAME", "TARGET", "상추 하위형(로메인)"),
    ("06101", "0610114", "MIDDLE_NAME", "TARGET", "상추 하위형(양상추)"),
    ("06129", "0612901", "MIDDLE_NAME", "TARGET", "양배추 하위형"),
    ("06132", "0613202", "MIDDLE_NAME", "TARGET", "양파 하위형"),
    ("06132", "0613205", "MIDDLE_NAME", "TARGET", "양파 하위형(샬롯)"),
    ("06186", "0618601", "MIDDLE_NAME", "TARGET", "토마토 하위형"),
    ("06077", "0607701", "MIDDLE_NAME", "TARGET", "미나리 하위형"),
    ("06077", "0607703", "MIDDLE_NAME", "TARGET", "미나리 하위형"),
    ("06047", "0604701", "MIDDLE_NAME", "TARGET", "두릅 하위형"),
    ("06047", "0604702", "MIDDLE_NAME", "TARGET", "두릅 하위형"),
    ("06177", "0617703", "MIDDLE_NAME", "TARGET", "취나물 하위형"),
    ("06177", "0617702", "MIDDLE_NAME", "TARGET", "취나물 하위형"),
    ("06177", "0617701", "MIDDLE_NAME", "TARGET", "취나물 하위형"),
    ("06091", "0609106", "MIDDLE_NAME", "TARGET", "부추 하위형"),
    ("06091", "0609105", "MIDDLE_NAME", "TARGET", "부추 하위형"),
    ("06091", "0609102", "MIDDLE_NAME", "TARGET", "부추 하위형"),
    ("06091", "0609101", "MIDDLE_NAME", "TARGET", "부추 하위형"),
    ("06018", "0601808", "MIDDLE_NAME", "TARGET", "고추 하위형"),
    ("06018", "0601802", "MIDDLE_NAME", "TARGET", "고추 하위형"),
    ("06018", "0601806", "MIDDLE_NAME", "TARGET", "고추 하위형"),
    ("06011", "0601101", "MIDDLE_NAME", "TARGET", "겨자 하위형"),
    ("06011", "0601102", "MIDDLE_NAME", "TARGET", "겨자 하위형"),
    ("06040", "0604001", "MIDDLE_NAME", "TARGET", "당귀 하위형"),
    ("06040", "0604004", "MIDDLE_NAME", "TARGET", "당귀 하위형"),
    # 과일류
    ("08001", "0800101", "MIDDLE_NAME", "TARGET", "감: 단감"),
    ("08001", "0800104", "MIDDLE_NAME", "TARGET", "감: 연시(홍시)"),
    ("08001", "0800102", "MIDDLE_NAME", "TARGET", "감: 대봉"),
    ("08010", "0801001", "MIDDLE_NAME", "TARGET", "귤: 만감류"),
    ("08010", "0801006", "MIDDLE_NAME", "TARGET", "귤: 만감류"),
    ("08010", "0801014", "MIDDLE_NAME", "TARGET", "귤: 만감류"),
    ("08010", "0801015", "MIDDLE_NAME", "TARGET", "귤: 만감류"),
    # 곡류 (기초 조리 재료 확장 때)
    ("01018", "0101801", "MIDDLE_NAME", "DEFER", "국수 하위형"),
    ("01018", "0101802", "MIDDLE_NAME", "DEFER", "국수 하위형"),
    ("01018", "0101807", "MIDDLE_NAME", "DEFER", "국수 하위형"),
    ("01018", "0101806", "MIDDLE_NAME", "DEFER", "국수 하위형"),
    ("01018", "0101805", "MIDDLE_NAME", "DEFER", "국수 하위형"),
    ("01024", "0102401", "MIDDLE_NAME", "DEFER", "파스타 하위형"),
    ("01024", "0102402", "MIDDLE_NAME", "DEFER", "파스타 하위형"),
    ("01016", "0101601", "MIDDLE_NAME", "DEFER", "밀가루(가공품)"),
    ("01016", "0101608", "MIDDLE_NAME", "DEFER", "밀가루(가공품)"),
    ("01016", "0101604", "MIDDLE_NAME", "DEFER", "밀가루(가공품)"),
    ("01016", "0101610", "MIDDLE_NAME", "DEFER", "밀가루(가공품)"),
    # 감자 및 전분류 (기초 조리 재료 확장 때)
    ("02014", "0201401", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "감자 전분"),
    ("02014", "0201402", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "고구마 전분"),
    ("02014", "0201405", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "옥수수 전분"),
    ("02014", "0201403", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "밀 전분"),
    ("02014", "0201404", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "쌀 전분"),
    ("02014", "0201409", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "칡 전분"),
    ("02014", "0201406", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "옥수수+밀 전분"),
    ("02007", "0200701", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "고구마 당면"),
    ("02007", "0200702", "MIDDLE_PLUS_REPRESENTATIVE", "DEFER", "고구마+감자 당면"),
    # 기타
    ("20021", "2002102", "MIDDLE_NAME", "DEFER", "인삼: 수삼"),
    ("20021", "2002101", "MIDDLE_NAME", "DEFER", "인삼: 백삼"),
    ("20021", "2002103", "MIDDLE_NAME", "DEFER", "인삼: 홍삼"),
]

# Representative code collisions (same code, different names) — never auto-apply.
CODE_COLLISION_HOLD = {("06", "06101"), ("06", "06066"), ("12", "12845"), ("01", "01010")}

SIZE_QUALIFIER = re.compile(r"\((?:\d+(?:-\d+)?cm(?:미만|이상)?|치어)\)$")


def strip_size_qualifier(name: str) -> str:
    return SIZE_QUALIFIER.sub("", name)


def main() -> None:
    df = pd.read_parquet(SOURCE)
    rules = pd.DataFrame(GROUP_RULES).rename(columns={"code": "large_category_code",
                                                      "name": "large_category_name",
                                                      "group": "decision_group",
                                                      "basis": "decision_basis"})
    rules["rule_version"] = RULE_VERSION
    rule_by_code = rules.set_index("large_category_code").to_dict("index")

    # --- promote list resolved against the source --------------------------
    rel = df.drop_duplicates(["식품대분류코드", "대표식품코드", "대표식품명", "식품중분류코드", "식품중분류명"])
    promote_rows = []
    for rep, mid, display_rule, scope, note in PROMOTE:
        hits = rel[(rel["대표식품코드"] == rep) & (rel["식품중분류코드"] == mid)]
        if len(hits) != 1:
            raise SystemExit(f"promote key must resolve to exactly one relation: {rep}/{mid} -> {len(hits)}")
        hit = hits.iloc[0]
        rep_name = hit["대표식품명"]
        mid_name = hit["식품중분류명"]
        display = mid_name if display_rule == "MIDDLE_NAME" else f"{mid_name} {rep_name}"
        promote_rows.append(dict(
            large_category_code=hit["식품대분류코드"], large_category_name=hit["식품대분류명"],
            representative_food_code=rep, representative_food_name=rep_name,
            middle_category_code=mid, middle_category_name=mid_name,
            display_name=display, display_name_rule=display_rule,
            promote_scope=scope, note=note, rule_version=RULE_VERSION))
    promote = pd.DataFrame(promote_rows)
    promote_keys = set(zip(promote["representative_food_code"], promote["middle_category_code"]))

    # --- derive one concept key per source row ------------------------------
    out = []
    for r in df.to_dict("records"):
        lc, rep, rep_name = r["식품대분류코드"], r["대표식품코드"], r["대표식품명"]
        mid, mid_name = r["식품중분류코드"], r["식품중분류명"]
        rule = rule_by_code[lc]
        hold = (lc, rep) in CODE_COLLISION_HOLD
        if rule["anchor_level"] == "MIDDLE":
            base = strip_size_qualifier(mid_name)
            level = "MIDDLE"
            key = f"{lc}|{rep}|M:{base}"
            display = base
            collapsed = base != mid_name
        elif (rep, mid) in promote_keys:
            level = "PROMOTED_MIDDLE"
            key = f"{lc}|{rep}|P:{mid}"
            display = promote.set_index(["representative_food_code", "middle_category_code"]).loc[(rep, mid), "display_name"]
            collapsed = False
        else:
            level = "REPRESENTATIVE"
            key = f"{lc}|{rep}|R:{rep_name}"
            display = rep_name
            collapsed = False
        out.append(dict(
            source_food_code=r["식품코드"], source_food_name=r["식품명"],
            large_category_code=lc, large_category_name=r["식품대분류명"],
            representative_food_code=rep, representative_food_name=rep_name,
            middle_category_code=mid, middle_category_name=mid_name,
            small_category_name=r["식품소분류명"], detail_state_name=r["식품세분류명"],
            concept_level=level, concept_key=key, concept_display_name=display,
            size_qualifier_collapsed=collapsed,
            part_selector_required=rule["part_selector_required"],
            status="HOLD_SOURCE_ANOMALY" if hold else "DERIVED",
            rule_version=RULE_VERSION))
    proj = pd.DataFrame(out)

    # --- verification ----------------------------------------------------------
    assert len(proj) == len(df) == 3704, len(proj)
    assert proj["concept_key"].notna().all()
    per_row_keys = proj.groupby("source_food_code")["concept_key"].nunique()
    dup_source_codes_with_different_concepts = int((per_row_keys > 1).sum())

    concepts = proj.groupby(["large_category_code", "large_category_name", "concept_level"])["concept_key"].nunique()
    concept_counts = {}
    for (lc, ln, lvl), n in concepts.items():
        concept_counts.setdefault(f"{lc} {ln}", {})[lvl] = int(n)
    total_concepts = int(proj["concept_key"].nunique())
    hold_concepts = int(proj.loc[proj["status"] != "DERIVED", "concept_key"].nunique())
    collapsed = proj[proj["size_qualifier_collapsed"]][["representative_food_name", "middle_category_name", "concept_display_name"]].drop_duplicates()

    manifest = dict(
        rule_version=RULE_VERSION,
        source=SOURCE.name,
        source_row_count=int(len(df)),
        group_rule_count=len(rules),
        promote_relation_count=int(len(promote)),
        promote_scope_counts=promote["promote_scope"].value_counts().to_dict(),
        concept_count_total=total_concepts,
        concept_count_hold_source_anomaly=hold_concepts,
        concept_counts_by_group=concept_counts,
        concept_level_row_counts=proj["concept_level"].value_counts().to_dict(),
        size_qualifier_collapsed_relations=collapsed.to_dict("records"),
        verification=dict(
            every_row_has_exactly_one_concept=bool(proj["concept_key"].notna().all()),
            source_food_codes_split_across_concepts=dup_source_codes_with_different_concepts,
        ),
    )

    DATA.mkdir(parents=True, exist_ok=True)
    rules.to_csv(DATA / "food_group_anchor_level_v1.csv", index=False, encoding="utf-8-sig")
    rules.to_parquet(DATA / "food_group_anchor_level_v1.parquet", index=False)
    promote.to_csv(DATA / "food_group_promote_list_v1.csv", index=False, encoding="utf-8-sig")
    promote.to_parquet(DATA / "food_group_promote_list_v1.parquet", index=False)
    proj.to_csv(DATA / "food_group_concept_projection_v1.csv", index=False, encoding="utf-8-sig")
    proj.to_parquet(DATA / "food_group_concept_projection_v1.parquet", index=False)
    (DATA / "food_group_anchor_level_v1.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
