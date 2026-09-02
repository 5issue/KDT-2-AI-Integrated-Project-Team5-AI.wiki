"""Classify Product Variants by the current Food Master scope.

This is a scope gate, not a Food Concept matcher. It intentionally does not
use the historical `route` column from variant_input_v1.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "food-master"
INPUT = DATA / "variant_input_v1.parquet"
OUTPUT = DATA / "food_master_scope_v1.parquet"
SCOPE_RULE_VERSION = "food_master_scope_v2"


def classify(category_path: str, variant_name: str, option_complete: bool) -> tuple[str, str, str]:
    categories = [part.strip() for part in str(category_path or "").split(" > ") if part.strip()]
    root = categories[0] if categories else ""
    path = " > ".join(categories)
    if not option_complete:
        return "option_not_split", "REVIEW", "상품 Variant 옵션이 분리되지 않음"

    # 한끼통살은 맛·소스·조리법이 상품 identity를 이루는 가공 닭가슴살
    # 브랜드 라인이다. 원물 닭고기 Food Concept으로 자동 연결하지 않는다.
    if "한끼통살" in str(variant_name or ""):
        return "processed_or_composite", "DEFER", "한끼통살 가공 닭가슴살은 Product·Ingredient 전용으로 처리"

    # 닭안심을 포함한 닭 부위 상품도 맛·소스·조리·성형 신호가 명시되면 가공상품이다.
    # ``불고기용``, ``구이용``, ``그릴용``은 생육의 용도 표기라 해당 marker를 제거한 뒤
    # 판정한다. ``오리지널``은 무양념이라는 뜻일 뿐 원물이라는 증거가 아니므로 REVIEW로 보낸다.
    name = str(variant_name or "")
    if root == "닭/오리고기":
        # Bracketed brands are not evidence.  In particular, a future brand containing
        # a flavour-like word must not turn a raw cut into a processed product.
        name_for_signal = re.sub(r"\[[^\]]*\]", " ", name)
        name_without_raw_use = name_for_signal
        for usage_marker in ("불고기용", "구이용", "그릴용"):
            name_without_raw_use = name_without_raw_use.replace(usage_marker, "")
        processed_markers = {
            "불고기", "블랙페퍼", "양념", "소스", "스테이크", "훈제", "수비드", "그릴", "그릴드",
            "바삭", "크런치", "스모크", "스모크치즈", "데리야키", "데리야끼", "로제", "고추마요",
            "버터치킨커리", "마라", "하바네로", "트러플", "바질", "올리브", "바베큐", "엽떡",
            "페퍼", "갈릭", "치폴레", "핫칠리", "소금구이", "매콤", "허브솔트", "떡볶이", "불닭",
            "숯불", "커리", "패티", "완자", "꼬치", "튀김", "까스", "구운", "훈연",
        }
        matched_markers = sorted(
            marker for marker in processed_markers if marker in name_without_raw_use
        )
        flavor_suffix = bool(re.search(r"[가-힣]{2,}맛(?=\s|$|\(|[0-9])", name_without_raw_use))
        if matched_markers or flavor_suffix:
            evidence = ", ".join(matched_markers[:3])
            if flavor_suffix:
                evidence = f"{evidence}, 맛 suffix" if evidence else "맛 suffix"
            return "processed_or_composite", "DEFER", f"닭 부위 상품에 가공 신호({evidence})가 있어 Product·Ingredient 전용으로 처리"
        if "오리지널" in name_without_raw_use:
            return "livestock_egg_raw", "REVIEW", "오리지널만으로 원물·가공 상태를 판별할 수 없어 상품 상세 확인 필요"

    # 닭가슴살·닭다리살은 원물 부위 자체이므로 무양념 상품은 아래 축산 원물
    # 경로로 통과시킨다. 맛·소스·성형 표기는 위의 닭 전용 gate에서 제외한다.

    agricultural_roots = {"채소", "쌀/잡곡", "과일/견과"}
    livestock_roots = {"닭/오리고기", "돼지고기", "한우/육우", "수입육", "달걀"}
    if root in agricultural_roots:
        # A raw-food mix has several food identities.  It must not be forced into
        # one Product → Food Concept link merely because its shelf category is
        # an agricultural-raw category.
        name = str(variant_name or "")
        if "나베용 채소" in name:
            return "multi_raw_mix", "REVIEW", "나베용 채소 구성품; 단일 원물 대신 components 검토 필요"
        if any(marker in name for marker in {"&", "앤", "혼합", "믹스", "모둠", "모듬", "샐러드"}):
            return "multi_raw_mix", "REVIEW", "복수 원물 혼합상품; 구성 원물별 링크 검토 필요"
        ambiguous_forms = {"간편", "냉동", "믹스", "샐러드", "손질", "절단", "세척"}
        if any(term in path for term in ambiguous_forms):
            return "agricultural_processed_or_prepared", "REVIEW", "농산물 카테고리지만 손질·냉동·혼합 형태 확인 필요"
        return "agricultural_raw", "TARGET", "농산 원물 카테고리"
    if root in livestock_roots:
        if root == "달걀" and any(term in path for term in {"가공란", "구운란", "반숙란", "훈제란"}):
            return "livestock_processed_or_prepared", "REVIEW", "가공란 카테고리"
        if any(term in path for term in {"큐브", "스테이크"}):
            return "livestock_processed_or_prepared", "REVIEW", "가공·성형 육류 가능성 확인 필요"
        return "livestock_egg_raw", "TARGET", "축산·난류 원물 카테고리"
    if root == "수산":
        if any(term in path for term in {"수산가공품", "젓갈", "장류"}):
            return "seafood_processed_or_prepared", "REVIEW", "수산 가공품 카테고리"
        return "seafood_seaweed_raw", "TARGET", "수산·해조 원물 카테고리"
    if root == "유제품" and len(categories) > 1 and categories[1] == "우유":
        return "single_animal_food", "TARGET", "단일 동물성 식품(우유)"
    if root in {"유제품", "양념/오일", "면/즉석식품/통조림", "반찬", "양념육", "델리", "밀키트", "간식", "베이커리/디저트", "전통 간식", "커피/차", "주류"}:
        return "processed_or_composite", "DEFER", "원물 중심 PoC에서 가공·조합식품 매핑 보류"
    return "non_food_or_unknown", "OUT_OF_SCOPE", "식품군 또는 식품 여부 확인 불가"


variants = pd.read_parquet(INPUT).copy()
records: list[dict] = []
for row in variants.to_dict("records"):
    scope_class, decision, reason = classify(
        row.get("category_path", ""), row.get("variant_name", ""), bool(row.get("option_split_complete", True))
    )
    records.append(
        {
            "variant_id": row["variant_id"],
            "product_page_id": row["product_page_id"],
            "page_name": row["page_name"],
            "variant_name": row["variant_name"],
            "brand": row["brand"],
            "category_path": row["category_path"],
            "scope_class": scope_class,
            "scope_decision": decision,
            "scope_reason": reason,
            "option_split_complete": row.get("option_split_complete", True),
            "scope_rule_version": SCOPE_RULE_VERSION,
        }
    )

scope = pd.DataFrame(records).sort_values("variant_id", kind="stable")
scope.to_parquet(OUTPUT, index=False)
scope.to_csv(DATA / "food_master_scope_v1.csv", index=False, encoding="utf-8-sig")
manifest = {
    "rule_version": SCOPE_RULE_VERSION,
    "input_variant_count": int(len(scope)),
    "scope_class_counts": {str(k): int(v) for k, v in scope.scope_class.value_counts().sort_index().items()},
    "scope_decision_counts": {str(k): int(v) for k, v in scope.scope_decision.value_counts().sort_index().items()},
}
(DATA / "food_master_scope_v1.manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps(manifest, ensure_ascii=False, indent=2))
