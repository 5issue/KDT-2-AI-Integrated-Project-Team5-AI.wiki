# Food Attribute 정규화 스키마 v1

> 상태: **PoC 구현 기준**  
> 작성일: 2026-08-27  
> 범위: Food Concept, Product Variant 매핑, facet, K-FIND Observation selector의 일관된 저장 구조

## 1. 결정

Food Concept마다 `egg_size`, `cattle_type`, `part`, `variety` 같은 전용 컬럼을 추가하지 않는다.
농산·축산·수산별로 서로 다른 정본 테이블도 만들지 않는다. 모든 속성은 공통 Attribute 구조로 저장하고,
속성의 의미와 적용 가능 식품군을 정의·정책 테이블로 검증한다.

```text
Product Variant
      │
      ▼
product_food_map ───────────────► food_concept
      │
      ▼
product_food_attribute ─────────► food_attribute_definition
                                      │
                                      ▼
                             food_group_attribute_policy

K-FIND Observation
      │
      ▼
food_observation_attribute ─────► food_attribute_definition
```

카테고리별 편의 컬럼이 필요하면 정본을 나누지 않고 `v_livestock_product_food`,
`v_egg_product_food` 같은 조회 View에서 pivot한다.

## 2. 왜 이 구조를 사용하는가

| 대안 | 문제 |
| --- | --- |
| 하나의 wide 테이블 | 대부분의 컬럼이 `NULL`이고 새 속성마다 migration이 필요하다. |
| 농산·축산·수산별 테이블 | `origin`, `size`, `form`처럼 여러 식품군에 걸친 속성과 조회 로직이 중복된다. |
| JSON 또는 `a=x\|b=y` 문자열만 저장 | 타입, 허용 값, 인덱스, 속성별 provenance를 검증하기 어렵다. |
| 정의 없는 EAV | 오타 속성과 잘못된 식품군 조합을 막을 수 없다. |

따라서 **정의와 적용 정책이 있는 typed long-form Attribute**를 정본으로 삼는다. JSON과 wide View는
API 응답 및 검수 화면을 위한 read model로만 사용한다.

## 3. 핵심 엔터티

### 3.1 `food_concept`

식품 identity만 저장한다. `소고기`, `닭고기`, `토마토`, `고구마 전분`이 여기에 해당한다.
부위·원산지·등급·판매 변형은 Concept 컬럼이 아니다.

`쌀`처럼 검색·레시피 표현에는 필요하지만 K-FIND 영양 관측에 직접 연결하면 안 되는 상위 개념은
`concept_level=LOGICAL_PARENT`, `concept_status=ABSTRACT`로 저장한다. 상품 매핑은 이 상위 Concept을
후보로 내지 않고 `멥쌀`, `찹쌀`, `백진주` 같은 child로 확정한다. 현재 parent-child 정본은
`food_concept_hierarchy_v1.parquet`이다.

현재 구현 정본은 `food_concept_curated_v2.parquet`이다. K-FIND source path와 검수 필드가 함께 있지만,
서빙 DB로 이관할 때는 `food_concept_source_binding`과 검수 이력으로 분리할 수 있다.

### 3.2 `product_food_map`

하나의 Product Variant와 Food Concept 후보 또는 확정 연결을 저장한다.

| 필드 | 의미 |
| --- | --- |
| `product_food_map_id` | 최종 DB의 연결 식별자 |
| `variant_id` | 실제 판매 Variant |
| `food_concept_id` | 연결된 Food Concept |
| `component_no` | 복수 원물 상품에서 구성 원물 순서 |
| `mapping_status` | `CANDIDATE`, `AMBIGUOUS`, `CONFIRMED` 등 |
| `mapping_method` | exact name, alias, category anchor, manual 등 |
| `rule_version` | 재현 가능한 매핑 규칙 버전 |

PoC에서는 `variant_id + candidate_rank + food_concept_id`를 임시 연결 키로 사용한다.

### 3.3 `product_food_attribute`

Product–Food 연결에 붙는 속성을 한 행에 하나씩 저장한다. 현재 구현 파일은
`variant_food_mapping_attributes_v1.parquet`이다.

| 필드 | 의미 |
| --- | --- |
| `variant_id`, `candidate_rank`, `food_concept_id` | 어느 매핑 후보의 속성인지 식별 |
| `attribute_key` | `part`, `origin`, `variety` 등 정규화 키 |
| `attribute_role` | `PRODUCT_FACET`, `OBSERVATION_SELECTOR`, `PRODUCT_PROPERTY` |
| `value_kind` | `enum`, `text`, `number`, `number_range`, `boolean` |
| `value_code`, `value_text` | enum 코드 또는 표시값 |
| `value_number`, `value_min`, `value_max`, `unit_code` | 수치·범위형 값 |
| `evidence_method`, `evidence_term` | 값이 나온 규칙과 실제 근거 |
| `attribute_status` | 후보·모호·확정 상태 |
| `mapping_rule_version` | 생성 규칙 버전 |

### 3.4 `food_attribute_definition`

허용 속성의 계약이다. 현재 정본은 `food_attribute_definition_v1.csv`이다.

| attribute | 기본 역할 | 허용 값 형태 | 예시 |
| --- | --- | --- | --- |
| `part` | `OBSERVATION_SELECTOR` | enum | 넓적다리, 삼겹살, 양지 |
| `form` | `OBSERVATION_SELECTOR` | enum | 백미, 현미, 분말 |
| `milling_form` | `OBSERVATION_SELECTOR` | enum | 백미, 현미, 칠분도미 |
| `rice_color` | `OBSERVATION_SELECTOR` | enum | 흑미 |
| `germination` | `OBSERVATION_SELECTOR` | enum | 발아 |
| `wash_state` | `PRODUCT_PROPERTY` | enum | 무세 |
| `state` | `OBSERVATION_SELECTOR` | enum | 생것, 삶은것 |
| `size` | `OBSERVATION_SELECTOR` | enum 또는 number range | mini, 24cm 이상 |
| `variety` | `PRODUCT_FACET` | enum 또는 text | 신동진, 참타리버섯 |
| `origin` | `PRODUCT_FACET` | enum 또는 text | 국내산, 수입산 |
| `cattle_type` | `PRODUCT_FACET` | enum | 한우, 육우 |
| `egg_size` | `PRODUCT_FACET` | enum | 특, 대, 초 |
| `cut_style` | `PRODUCT_PROPERTY` | enum 또는 text | 절단, 다짐 |
| `peel_state` | `PRODUCT_PROPERTY` | enum | 깐 |
| `trim_state` | `PRODUCT_PROPERTY` | enum | 손질, 뿌리손질 |
| `use` | `PRODUCT_PROPERTY` | enum 또는 text | 국거리, 구이용 |

### 3.5 `food_group_attribute_policy`

속성이 어느 K-FIND 식품군에 적용 가능한지 관리한다. 현재 정본은
`food_group_attribute_policy_v1.csv`이다.

예를 들어 `part`는 육류(09), `egg_size`는 난류(10), `market_variant`는 채소류(06)에 허용된다.
정의되지 않은 속성이나 허용되지 않은 `(food_group_code, attribute_key)` 조합이 생성되면 파이프라인을
실패시킨다.

## 4. 역할은 구분하되 저장 구조는 통일한다

| 역할 | 의미 | 사용 예 |
| --- | --- | --- |
| `PRODUCT_FACET` | Concept identity를 바꾸지 않는 판매·생산 속성 | 품종, 원산지, 한우·육우, 난각색 |
| `OBSERVATION_SELECTOR` | K-FIND 영양·상태 관측을 고르는 속성 | 부위, 형태, 상태, 크기 범위 |
| `PRODUCT_PROPERTY` | 영양 관측 selector가 아닌 상품 손질·용도 | 절단, 국거리, 구이용 |

`facet`과 `selector`를 서로 다른 카테고리 전용 테이블로 만들지 않는다. 같은 Attribute 테이블에 저장하되
`attribute_role`로 의미를 유지한다. K-FIND 관측 자체의 selector는 주체가 다르므로
`food_observation_attribute`에 같은 정의 키를 사용해 저장한다.

## 5. 현재 데이터의 실제 예시

### 5.1 상품명에 종이 없는 육우 국거리

```text
상품: [일상味소] 절단 국거리 200g
카테고리: 한우/육우 > 육우 > 육우
```

`product_food_map`:

| variant_id | food_concept_id | food_concept_name | status | method |
| ---: | ---: | --- | --- | --- |
| 1000085403 | 399 | 소고기 | `CANDIDATE` | `livestock_category_anchor` |

`product_food_attribute`:

| attribute_key | role | value | evidence |
| --- | --- | --- | --- |
| `cattle_type` | `PRODUCT_FACET` | 육우 | 카테고리 `한우/육우 > 육우` |

상품명만으로 정확한 부위를 알 수 없으므로 `part`는 만들지 않는다. `절단`, `국거리`는 속성 정의에는
등록했지만 아직 승인된 추출 규칙이 없으므로 현재 정본에는 생성하지 않는다.

### 5.2 한돈 삼겹살

```text
상품: [KF365] 한돈 삼겹살 구이용 600g (냉장)
카테고리: 돼지고기 > 국내산 돼지고기 > 한돈(백색돈)
Food Concept: 395 돼지고기
```

| attribute_key | role | value | evidence_method |
| --- | --- | --- | --- |
| `origin` | `PRODUCT_FACET` | 국내산 | `livestock_category_anchor` |
| `part` | `OBSERVATION_SELECTOR` | 삼겹살 | `approved_alias` |

### 5.3 닭가슴살

```text
상품: [KF365] 1등급 닭 가슴살 1kg (냉장)
Food Concept: 392 닭고기
```

| attribute_key | role | value | evidence |
| --- | --- | --- | --- |
| `part` | `OBSERVATION_SELECTOR` | 가슴(껍질 제거) | 상품명 `닭가슴살` |

### 5.4 신동진 쌀

```text
상품: 영광 신동진 쌀 10kg
Food Concept: 7 멥쌀
```

| attribute_key | role | value |
| --- | --- | --- |
| `milling_form` | `OBSERVATION_SELECTOR` | 백미 |
| `variety` | `PRODUCT_FACET` | 신동진 |

쌀은 `쌀` 상위 Concept 아래 `멥쌀`, `찹쌀`, `백진주`를 실제 매핑 child로 둔다. 백미·현미는
`milling_form`, 품종은 `variety`로 분리한다. 흑미는 멥·찰 모두에 존재할 수 있으므로 독립 Concept이
아닌 `rice_color=흑미` selector다. 일반명만으로 멥·찰을 알 수 없는 상품은 상위 `쌀`에 확정하지 않고
보류한다.

기존 `variety=None` 출력은 빈 승인값을 middle 이름으로 보완하도록 수정했다. 정규화 Attribute 정본은
`None`, `NaN`, 빈 문자열을 값으로 허용하지 않는다.

### 5.5 백진주 쌀의 K-FIND 분류 예외

```text
상품: 백진주 쌀 4kg
판매 카테고리: 쌀/잡곡 > 쌀 > 백미
K-FIND: 찹쌀 > 백진주
```

사용자 결정에 따라 백진주는 멥쌀·찹쌀 어느 쪽도 아닌 독립 Food Concept이다. 따라서 매퍼는
`백진주`로 확정하고, K-FIND의 `찹쌀 > 백진주` 경로는 영양 관측 출처 provenance로만 보존한다.
판매 카테고리의 `백미`는 별도 `milling_form=백미` selector로 연결할 수 있으며, 찹쌀 identity를
상속시키지 않는다.

### 5.6 복합 상품명의 Concept과 속성 귀속

`스테비아 미니 파프리카`는 식품 정체성을 나타내는 머리말 `파프리카`를 Concept으로 선택하고,
`size=mini`를 그 Product–Food 연결에 붙인다. `스테비아`는 이 상품명에서 별도 원물 후보로 만들지
않는다. 같은 원칙으로 `호박고구마`는 `고구마 + market_variant=호박고구마`로 저장한다.
Variant에 직접 JSON을 붙이면 어느 Food 연결의 속성인지 잃기 때문에 속성은 항상 Product–Food
연결 키에 귀속시킨다.

### 5.7 복수 원물 상품

`친환경 베이비케일&베이비시금치`는 한 Variant 아래 두 `product_food_map` 행을 만든다.

| component_no | Food Concept | 속성 |
| ---: | --- | --- |
| 1 | 케일 | `growth_stage=baby` |
| 2 | 시금치 | `growth_stage=baby` |

구성 원물이 확정되기 전에는 `REVIEW` 상태로 유지한다. 하나의 Concept 행에 배열로 합치지 않는다.

`배추 가득 나베용 채소`도 상품명에 대표 원물처럼 보이는 `배추`가 있더라도 여러 채소가 섞인
상품이므로 `배추` 하나로 축약하지 않는다. 현재는 `scope_class=multi_raw_mix`, `REVIEW`로 두고,
구성 원재료를 확인한 뒤 component link를 만든다.

### 5.8 다진마늘과 손질 원물

```text
다진마늘 → 마늘 + form=다진
저민마늘 → 마늘 + cut_style=저민
깐마늘   → 마늘 + peel_state=깐
뿌리손질 버섯 → 버섯 Concept + trim_state=뿌리손질
```

`다진`은 K-FIND에 마늘 구근의 별도 관측이 있어 `OBSERVATION_SELECTOR`로 처리한다. 반면 저민·깐·손질은
원물 identity를 바꾸지 않는 판매 전 처리이므로 `PRODUCT_PROPERTY`다. 이 규칙은 Concept 후보를 새로 만들지
않고, 이미 식별된 Product–Food 연결에만 속성을 추가한다.

## 6. 값·무결성 계약

1. Attribute는 반드시 `food_attribute_definition`에 등록되어야 한다.
2. `(food_group_code, attribute_key)`는 승인된 적용 정책이 있어야 한다.
3. `SINGLE` 속성은 하나의 매핑에 값 하나만 허용한다.
4. 동일 속성 후보가 겹치면 더 구체적인 근거의 값만 남긴다. 서로 다른 속성은 함께 보존한다.
5. 기계 생성 속성은 `evidence_method`, `evidence_term`, `rule_version`이 필수다.
6. 수치·범위 값은 문자열에 단위를 붙이지 않고 typed value와 `unit_code`로 분리한다.
7. `CONFIRMED`는 사람 검수 후에만 부여한다.

## 7. 호환 출력과 정본

현재 후보 파일의 `matched_facets="origin=국내산|part=삼겹살"`은 Markdown 골드셋과 기존 검수 도구를
위한 호환 출력으로 유지한다. 신규 구현과 서빙은 `variant_food_mapping_attributes_v1`의 행 단위 값을
정본으로 사용한다.

현재 v1 결과는 다음과 같다.

| 지표 | 건수 |
| --- | ---: |
| 매핑 후보 행 | 646 |
| Attribute 행 | 476 |
| `PRODUCT_FACET` | 269 |
| `OBSERVATION_SELECTOR` | 184 |
| `PRODUCT_PROPERTY` | 23 — 무세·깐·저민·손질 등 승인된 상품 형태 규칙 |

위 646건은 모두 기계가 만든 단일 `CANDIDATE`다. 이 중 층화 추출한 150건만 2026-08-27에 사람이
검수해 `CONFIRMED` 정답으로 고정했다. 전체 후보 수와 사람 확정 수를 같은 의미로 사용하지 않는다.

## 8. 구현 파일

- `data/food-master/food_attribute_definition_v1.csv`
- `data/food-master/food_group_attribute_policy_v1.csv`
- `data/food-master/food_product_attribute_rule_v1.csv`
- `data/food-master/food_concept_hierarchy_v1.parquet`
- `data/food-master/variant_food_mapping_attributes_v1.parquet`
- `data/food-master/variant_food_mapping_attributes_v1.csv`
- `scripts/build_variant_food_candidates_v3.py`

다음 구현 단계는 K-FIND 원본의 small category와 detail state를 같은 키로 변환한
`food_observation_attribute` 생성, 그리고 승인된 `use` 추출 규칙 추가다.
