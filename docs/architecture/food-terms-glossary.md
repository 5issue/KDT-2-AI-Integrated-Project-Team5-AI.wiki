# Oish Food 데이터 유비쿼터스 용어 사전

> 상태: **공통 용어 계약 v1**  
> 작성일: 2026-08-31  
> 목적: Food Master, Food Concept, 상품 매핑, Attribute 문서에서 반복되는 내부 용어를 같은 의미로 사용하기 위한 사전

이 문서는 새로운 정책을 정하는 문서가 아니다. 이미 결정된 정책을 읽을 때 필요한 단어를 쉽게
설명하고, 팀 문서·코드·데이터에서 같은 단어가 다른 뜻으로 쓰이는 것을 막는 문서다.
정책의 정본은 [Food Concept 생성·상품 매핑 정책](food-concept-resolution-policy.md), 범위의 정본은
[Food Master 정책](food-master-policy.md), 속성 구조의 정본은
[Food Attribute 정규화 스키마](food-attribute-normalized-schema-v1.md)다.

## 1. 가장 먼저 구분할 세 단어

| 용어 | 쉬운 뜻 | 우리 시스템에서의 뜻 | 예시 |
| --- | --- | --- | --- |
| **Food Master** | 여러 기능이 함께 사용하는 식품 기준 사전 | 상품 자체가 아니라 레시피·보관·폐기·영양 관측을 연결하기 위한 식품 identity 사전 | 멥쌀, 토마토, 닭고기 |
| **Food Concept** | Food Master 안의 식품 하나 | 하나의 일반 식품 정체성을 나타내는 레코드. food_concept_id와 canonical 이름을 가짐 | 방울토마토, 고구마 전분 |
| **Product Variant** | 실제로 판매되는 한 가지 옵션 | 상품 페이지의 용량·맛·구성 등이 분리된 구매 단위 | [KF365] 방울토마토 500g |

~~~text
Product Variant
→ Food Concept
→ 레시피 / 보관·폐기 / 영양 Observation
~~~

상품의 브랜드·용량·가격·포장과 식품의 일반 정체성을 같은 레코드로 합치지 않는다.

## 2. 식품 데이터의 기본 엔터티

| 용어 | 뜻 | 혼동하면 안 되는 것 | 예시 |
| --- | --- | --- | --- |
| **Product** | 판매 상품을 관리하는 상업적 엔터티 | Food Concept. 상품은 브랜드·가격·포장 정보를 가짐 | 특정 판매 페이지 |
| **Product Variant** | Product에서 실제 구매 가능한 개별 옵션 | Product 전체 또는 옵션이 섞인 묶음 | 500g과 1kg이 각각 별도 Variant |
| **Ingredient** | 상품 표시 원재료를 해석하는 사전 엔터티 | Food Concept. Ingredient는 라벨 구성 성분 기준 | 소스에 들어간 설탕 |
| **Food Observation** | 특정 Food Concept의 영양·상태 관측값 | Food Concept identity 자체 | 토마토 + 생것의 영양 관측 |
| **K-FIND** | 식품 분류와 영양 관측의 원천 데이터 | 컬리 상품 카탈로그 | K-FIND 원재료성 식품 데이터 |
| **Food Concept ID** | 내부 조인용 증가 정수 | K-FIND 원천 코드. 둘은 별도 필드 | food_concept_id=240 |
| **canonical name** | 시스템에서 표준으로 쓰는 이름 | 상품명이 그대로 정답이라는 뜻 | food_concept_name=방울토마토 |
| **display name** | 화면·하위 호환용 표시 이름 | 별도의 새로운 identity | 현재는 canonical name과 동일 |
| **alias** | 상품명에서 표준 Concept을 찾기 위한 승인된 다른 표현 | 새 Food Concept | `새송이버섯`을 `큰느타리버섯(새송이버섯)`에 연결 |
| **curated** | 원천 데이터를 그대로 복사하지 않고 정책·검수를 적용해 정리한 상태 | 현재 서비스에서 사용할 수 있도록 선별된 데이터 | curated Food Concept 738개 |
| **PoC** | 본서비스 전 검증용 작은 구현 | 현재 규칙·데이터가 실제로 작동하는지 확인하는 단계 | 원물 매핑 PoC |
| **goldset(골드셋)** | 사람이 정답을 정해 둔 평가 표본 | 매퍼 규칙 변경을 비교하는 고정 기준 | 150건 사람 확정 골드셋 |

## 3. K-FIND 계층을 읽는 법

K-FIND의 계층은 모두 Food Concept이 아니다. 각 층이 어떤 의미인지 판정한 뒤 Concept, Attribute,
Observation selector 또는 HOLD로 처리한다.

| 용어 | 쉬운 뜻 | 우리 시스템에서의 뜻 | 예시 |
| --- | --- | --- | --- |
| **대분류(large category)** | K-FIND의 가장 큰 식품군 | 채소류, 육류, 어패류 및 기타 수산물 등. 후보 범위를 제한하는 원천 필드 | 채소류(06) |
| **대표식품(representative)** | K-FIND가 묶어 둔 기본 식품 이름 | Food Concept의 기본 후보가 되는 family. 항상 최종 Concept이라는 뜻은 아님 | 토마토, 고구마, 연어류 |
| **중분류(middle)** | 대표식품 아래의 세부 분류 | identity인지 품종·style인지 edge별로 판정 | 토마토 > 방울토마토 |
| **소분류(small)** | 중분류 아래의 더 작은 분류 | 보통 부위·용도·상태를 나타내는 selector | 육류의 삼겹살, 가슴 |
| **세분류(detail/state)** | 생것·삶은것·말린것 같은 상태 | 대체로 영양 Observation을 고르는 selector | 토마토 + 생것 |
| **source path** | 원천 데이터에서 Concept까지 이어지는 경로 | K-FIND 계층의 provenance | 채소류 > 토마토 > 방울토마토 |
| **branch** | 같은 이름이라도 원천 계통이 다른 한 갈래 | 대분류·대표 코드·대표명 등을 포함한 식별 단위 | 채소류 마늘과 조미료류 마늘 |
| **edge** | representative와 middle 사이의 관계 한 건 | middle이 identity인지 facet인지 판정하는 대상 | (토마토, 방울토마토) |
| **representative default** | 대표식품 family에 먼저 제안하는 기본 정책 | 모든 edge를 강제하지 않는 출발점 | 기본은 대표식품 유지 |
| **edge override** | edge 판정이 family 기본 정책을 덮어쓰는 것 | 승인된 중분류 identity가 default보다 우선하는 규칙 | 토마토 default를 방울토마토 승격이 덮음 |
| **source branch identity** | 원천 branch 자체가 identity인 경우 | 같은 표시명이라도 자동 병합하지 않음 | 채소류 마늘과 조미료류 마늘 |
| **source identity resolution** | 코드 충돌·재사용을 해석하는 과정 | 원천 코드를 고치지 않고 내부 branch 식별자를 부여 | 대표식품 코드 충돌 branch |

### 3.1 상위 개념과 하위 개념

| 용어 | 뜻 | 예시 |
| --- | --- | --- |
| **logical parent** | 검색·레시피에서 묶음으로 필요하지만 상품 매핑에는 직접 쓰지 않는 상위 개념 | 쌀 |
| **child** | logical parent 아래 실제 상품이 연결되는 구체 Concept | 쌀의 멥쌀, 찹쌀, 백진주 |
| **ABSTRACT** | 직접 영양 관측이나 상품에 연결하지 않는 추상 레코드 상태 | 쌀의 concept_level=LOGICAL_PARENT |
| **promoted middle** | 중분류가 독립 식품 identity라고 승인되어 Concept으로 올라간 것 | 애호박, 방울토마토, 로메인 |
| **composite identity** | 대표식품과 중분류를 합쳐야 실제 식품명이 되는 것 | 전분 > 고구마 → 고구마 전분 |

백진주는 K-FIND source path가 찹쌀 > 백진주에 있어도 찹쌀 child가 아니다. 우리 Food Concept에서는
멥쌀·찹쌀과 독립된 Concept이며, 원천 경로는 provenance로만 남긴다.

## 4. Concept과 Attribute를 구분하는 법

**Food Concept**은 “무엇인가”를, **Attribute**는 “그 식품이 어떤 상품·관측 조건으로 표시됐는가”를
나타낸다.

| 용어 | 쉬운 뜻 | 저장 위치 | 예시 |
| --- | --- | --- | --- |
| **Attribute** | Concept이나 상품 연결에 붙는 정형 속성 | 공통 typed long-form Attribute 행 | part=삼겹살 |
| **typed long-form** | 속성 하나를 한 행으로 저장하고 값의 타입도 함께 관리하는 방식 | 문자열 묶음이나 무제한 JSON 대신 정의·타입·근거를 검증 | value_kind=enum, value_text=국내산 |
| **attribute key** | 속성의 이름 | attribute_key | variety, origin, size |
| **attribute value** | 속성의 실제 값 | value_code, value_text, 수치 필드 | 국내산, mini |
| **PRODUCT_FACET** | Concept identity를 바꾸지 않는 상품·생산 특성 | Product–Food 연결 | 돼지고기 + origin=국내산 |
| **OBSERVATION_SELECTOR** | K-FIND 영양·상태 관측을 고르는 조건 | Product–Food 연결과 Food Observation | 닭고기 + part=가슴 |
| **PRODUCT_PROPERTY** | 관측 선택이 아닌 상품 손질·용도 | Product–Food 연결 | 마늘 + peel_state=깐 |
| **facet** | 상품의 품종·원산지·판매 변형 같은 분류용 속성 | 보통 PRODUCT_FACET | 고구마 + market_variant=호박고구마 |
| **selector** | 여러 관측 중 적절한 것을 고르는 선택 조건 | 보통 OBSERVATION_SELECTOR | size=mini, milling_form=백미 |
| **form** | 식품의 형태·가공 형태 | Attribute key | 마늘 + form=다진 |
| **part** | 축산·수산 등의 부위 | Observation selector | 돼지고기 + part=삼겹살 |
| **variety** | 품종·상품명에 표시된 품종형 표현 | Product facet | 방울토마토 + variety=대추 |
| **origin** | 원산지·생산지 조건 | Product facet | 돼지고기 + origin=국내산 |
| **market_variant** | identity를 새로 만들지 않는 판매 변형 | Product facet | 토마토 + market_variant=완숙 |
| **size** | 크기·규격 조건 | selector 또는 facet | 오이 + size=mini |
| **milling_form** | 쌀의 도정·형태 조건 | Observation selector | 멥쌀 + milling_form=현미 |
| **provenance** | 값이 어디에서 왔는지 추적하는 정보 | source path·evidence 필드 | K-FIND의 찹쌀 > 백진주 경로 |
| **evidence** | 판단을 뒷받침한 실제 근거 | evidence_method, evidence_term | 상품명 다진마늘 |

### 4.1 자주 쓰는 표현을 풀어 쓰기

~~~text
호박고구마
→ Food Concept: 고구마
→ Attribute: market_variant=호박고구마

대추방울토마토
→ Food Concept: 방울토마토
→ Attribute: variety=대추

다진마늘
→ Food Concept: 마늘
→ Attribute: form=다진

새송이버섯
→ Food Concept: 큰느타리버섯(새송이버섯)
→ `송이버섯`과는 별도 K-FIND representative(07014 vs 07023)
~~~

따라서 호박고구마 Concept, 대추 Concept, 다진마늘 Concept을 자동으로 만들지 않는다.

## 5. 범위·매핑·검수 상태

### 5.1 상품 범위 상태

범위 상태는 “현재 Food Master 매핑 작업에 넣을 것인가”를 나타낸다. Concept 후보가 만들어졌는지를
나타내는 상태가 아니다.

| 상태 | 쉬운 뜻 | 우리 시스템에서의 의미 | 예시 |
| --- | --- | --- | --- |
| **TARGET** | 지금 매핑할 대상 | Food Master 후보 생성 단계에 들어감 | 무양념 닭가슴살 |
| **scope class** | 상품이 어떤 종류인지 나타내는 분류 | agricultural_raw, multi_raw_mix 등 범위 판단의 입력 | multi_raw_mix |
| **REVIEW** | 사람이 구성·형태를 더 확인해야 함 | 현재 단일 Food Concept 후보를 확정하지 않음 | 나베용 혼합 채소 |
| **DEFER** | 다음 범위 확장에서 다룸 | 가공·조합식품 등은 Product·Ingredient 중심으로 보존 | 소스 닭안심 |
| **OUT_OF_SCOPE** | 현재 범위 밖 | 비식품·분류 불명 등 | 주방용품 |
| **Product-only** | 상품 정보만으로 다룸 | 레시피·보관 공통 Concept 자동 연결을 만들지 않음 | 복합 소스·완성식 |

### 5.2 Product 매핑 상태

매핑 상태는 TARGET 상품이 승인된 Food Concept에 얼마나 가까운지를 나타낸다.

| 상태 | 쉬운 뜻 | 다음 처리 |
| --- | --- | --- |
| **CANDIDATE** | 기계가 단일 후보를 찾음 | 사람 검수 전까지 최종 연결로 사용하지 않음 |
| **CONFIRMED_UNIQUE_CODE** | 원천 branch 코드가 하나로 안전하게 식별됨 | 후보 검색에 사용할 수 있는 K-FIND branch 조건 | 단일 대표식품 코드 branch |
| **AMBIGUOUS** | 맞을 수 있는 후보가 둘 이상 | 근거를 추가하거나 사람에게 보냄 |
| **HOLD_SOURCE_ANOMALY** | K-FIND 코드·경로에 이상이 있음 | 원천 조사·branch resolution 대기 |
| **HOLD_NEEDS_REVIEW** | 옵션·형태·구성 원물 확인이 필요 | 추가 상품 정보 또는 사람 검수 |
| **UNMAPPED** | 승인된 후보를 찾지 못함 | alias·범위·원천 coverage 재검토 |
| **CONFIRMED** | 사람이 최종 연결을 승인함 | 서비스 연결에 사용 가능 |

중요한 구분은 다음과 같다.

~~~text
TARGET(범위에 넣음)
→ CANDIDATE(기계 후보)
→ CONFIRMED(사람 확정)
~~~

현재 646건은 기계 출력에서는 모두 CANDIDATE이고, 사람 확정은 TARGET 전체 골드셋 646건이다.

현재 골드셋 646건은 단일 Product–Food 매핑용이다. 복수 원물의 구성 원물·순서·각 원물 Attribute를
검수하는 **component link 골드셋은 후속 작업으로 예정되어 있으며 아직 생성되지 않았다**.

### 5.3 Concept edge 검수 상태

Concept 생성 정책을 승인하는 상태와 상품 매핑 상태는 별개다.

| 상태 | 뜻 |
| --- | --- |
| **HUMAN_APPROVED** | 사람이 edge의 의미와 Concept 생성 여부를 승인함 |
| **AUTO_PROPOSED** | 기계가 역할을 제안했지만 아직 승인하지 않음 |
| **HOLD** | 의미 불명·원천 충돌로 사용하지 않음 |
| **APPROVED** | curated Concept 또는 facet에 반영 가능한 승인 상태 |

## 6. 매핑 과정에서 자주 나오는 용어

| 용어 | 쉬운 뜻 | 예시 |
| --- | --- | --- |
| **scope decision** | 상품을 TARGET·REVIEW·DEFER·OUT_OF_SCOPE로 나누는 판단 | multi_raw_mix → REVIEW |
| **core food name** | 브랜드·용량을 뺀 핵심 식품명 | [브랜드] 완숙토마토 1kg → 완숙토마토 |
| **longest match** | 짧은 이름보다 긴 이름을 먼저 선택하는 규칙 | 양배추를 배추보다 우선 |
| **category anchor** | 상품 카테고리에서 얻는 보조 식품 근거 | 한우/육우 > 육우 → 소고기 |
| **livestock category anchor** | 축산 종을 알려 주는 승인된 카테고리 근거 | 한돈 → 돼지고기, 육우 → 소고기 |
| **match method** | 후보가 선택된 이유를 나타내는 코드 | curated_name, approved_alias, category_anchor |
| **qualifier** | 식품명에 붙은 수식어 | 미니, 완숙, 대추, 호박 |
| **partial substring** | 이름의 일부만 우연히 겹치는 경우 | `새송이버섯`에서 `송이버섯`만 후보화하지 않도록 긴 승인 alias를 우선 |
| **component link** | 복수 원물 상품의 각 구성 원물 연결 | 케일 component + 시금치 component |
| **MULTI_RAW_MIX** | 여러 원물이 섞인 상품 유형 | 베이비케일&베이비시금치 |
| **single raw** | 한 가지 원물 중심 상품 | 친환경 대파 |
| **processed/composite food** | 조리·소스·여러 성분이 결합된 상품 | 수비드 닭가슴살 오리지널, 불고기 양념 닭안심 |
| **option split** | 맛·용량·구성이 별도 Variant로 나뉘었는지 여부 | 택1 옵션의 실제 분리 |
| **rule version** | 어떤 매핑 규칙으로 생성했는지 나타내는 버전 | variant_food_mapping_v7 |
| **candidate rank** | 한 Variant 안 후보의 순위 | candidate_rank=1 |
| **component_no** | 복수 원물 구성 순서 | 케일 1, 시금치 2 |
| **source anomaly** | 원천 코드·경로·명칭이 정상 규칙과 맞지 않는 이상 | 자동 선택하지 않고 HOLD_SOURCE_ANOMALY로 격리 | 무청 > 조선무 대표코드 충돌 |
| **code collision** | 하나의 원천 코드가 여러 이름·경로에 연결되거나 그 반대인 충돌 | 원천을 수정하지 않고 branch resolution을 별도로 기록 | 대표식품 코드 재사용 |
| **regression test** | 기존에 맞던 사례가 규칙 변경 후에도 계속 맞는지 확인하는 테스트 | 150건 골드셋과 정책 대표 사례를 매번 재검증 | 방울토마토·백진주 회귀 |

## 7. R1~R6 정책 이름

R은 K-FIND representative-middle 관계를 처리하는 정책 번호다.

| 코드 | 사람이 읽는 뜻 | 결과 | 대표 예시 |
| --- | --- | --- | --- |
| **R1_REPRESENTATIVE_FACET** | 대표식품은 유지하고 middle은 속성으로 둠 | Concept 1개 + facet | 고구마 > 베니하루까 → 고구마 + variety |
| **R2_MIDDLE_IDENTITY** | middle이 독립 식품 identity임 | middle을 Concept으로 승격 | 토마토 > 방울토마토 → 방울토마토 |
| **R3_COMPOSITE_IDENTITY** | parent와 middle을 합쳐야 실제 식품명임 | 결합명 Concept | 전분 > 고구마 → 고구마 전분 |
| **R4_REPRESENTATIVE_WITH_PART_OR_FORM** | 식품 identity는 대표식품, 차이는 부위·형태임 | Concept + selector | 닭고기 + part=가슴 |
| **R5_SOURCE_BRANCH_IDENTITY** | 같은 이름이라도 원천 branch가 다름 | branch 자동 병합 금지 | 채소류 마늘 / 조미료류 마늘 |
| **R6_HOLD** | 현재 근거로 안전하게 결정할 수 없음 | 자동 생성·연결 보류 | 코드 충돌 조선무 |

## 8. 데이터 파일 이름을 읽는 법

파일명 끝의 _v1, _v2, _v3는 데이터 계약·생성 규칙의 버전이다. 파일이 새로 생겼다고 해서
이전 원천 파일이 삭제되거나 수정됐다는 뜻은 아니다.

| 파일·용어 | 뜻 |
| --- | --- |
| **food_concept_curated_v2** | R1~R6 정책을 적용해 만든 현재 승인 Concept 사전 |
| **food_concept_hierarchy_v1** | 쌀 같은 logical parent와 실제 child 관계 |
| **kfind_rep_middle_policy_assignment_v1** | representative-middle edge별 정책·역할·검수 상태 |
| **kfind_source_identity_resolution_v1** | K-FIND 코드 충돌과 source branch 해석 결과 |
| **food_concept_review_hold_v1** | 아직 자동 사용하지 않는 Concept·edge 보류 목록 |
| **food_observation_link_v1** | Concept과 K-FIND 영양 관측을 연결한 결과 |
| **variant_food_mapping_candidates_v3** | Product Variant별 Food Concept 기계 후보 |
| **variant_food_mapping_attributes_v1** | 후보 연결에 붙은 정규화 Attribute 행 |
| **variant_food_mapping_goldset_v3_150** | 2026-08-27에 승인한 초기 150건 회귀 기준 |
| **variant_food_mapping_review_remaining_v1** | 초기 150건 외 496건의 승인 기록 |
| **variant_food_mapping_goldset_v3_646** | 150건과 496건을 결합한 TARGET 전체 646건 사람 확정 회귀 기준 |
| **component link goldset** | 복수 원물 상품을 원물별 component link로 나누는 후속 검수 기준. 현재는 예정 산출물이며 파일이 없음 |
| **food_attribute_definition_v1** | 허용 Attribute key·값 형태·기본 역할 사전 |
| **food_group_attribute_policy_v1** | 식품군별 허용 Attribute 조합 정책 |
| **food_product_attribute_rule_v1** | 상품명에서 Attribute를 뽑는 승인 규칙 |
| **manifest** | 산출물의 입력·규칙 버전·행 수·상태 분포를 기록한 검증 요약 |

## 9. 우리 데이터로 보는 한 번의 전체 예시

| 입력 | 범위 | Concept 결과 | Attribute·상태 |
| --- | --- | --- | --- |
| 호박고구마 | TARGET | 고구마 | market_variant=호박고구마, CANDIDATE |
| 대추방울토마토 | TARGET | 방울토마토 | variety=대추, CANDIDATE |
| 백진주 쌀 | TARGET | 백진주 | milling_form=백미, CANDIDATE |
| 다진마늘 | TARGET | 마늘 | form=다진, CANDIDATE |
| [일상味소] 절단 국거리 + 육우 category | TARGET | 소고기 | cattle_type=육우, 부위 없음 |
| [하림] 닭안심 블랙페퍼 | DEFER | 없음 | Product·Ingredient 전용 |
| 수비드 닭가슴살 오리지널 | DEFER | 없음 | 오리지널보다 수비드 조리 신호가 우선 |
| 닭가슴살 통살 오리지널 | REVIEW | 보류 | 오리지널만으로 원물·가공 상태 확인 불가 |
| 배추 가득 나베용 채소 | REVIEW | 단일 Concept 없음 | MULTI_RAW_MIX, 구성 확인 필요 |
| 베이비케일&베이비시금치 | REVIEW | 단일 Concept 없음 | 확인 후 케일·시금치 component link |

## 10. 표기 규칙

문서와 코드에서는 다음 표기를 유지한다.

1. Food Master는 전체 식품 기준 사전, Food Concept은 그 안의 개별 식품 identity를 뜻한다.
2. CANDIDATE는 기계 후보, CONFIRMED는 사람 확정이다. 둘을 같은 뜻으로 쓰지 않는다.
3. TARGET은 범위 상태, CANDIDATE는 매핑 상태다.
4. Concept 이름은 food_concept_name, 내부 조인은 food_concept_id를 사용한다.
5. facet, selector, property는 모두 Attribute 구조에 저장하지만 attribute_role로 구분한다.
6. 원천 경로와 사람이 판단한 결과를 섞지 않는다. source path는 provenance, 상품명·카테고리는 evidence다.
7. 새 용어·새 상태값을 추가할 때는 이 사전과 해당 enum 정의 파일을 함께 갱신한다.
