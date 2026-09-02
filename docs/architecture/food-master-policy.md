# Food Master 정책 v7

> 상태: **PoC 기준 문서**  
> 갱신일: 2026-08-31  
> 범위: 상품과 레시피·보관·폐기·영양 관측을 연결하는 Food Concept의 생성 기준

## 1. 정의와 범위

Food Master는 판매 상품 목록이 아니라 여러 데이터가 공유하는 **일반 식품 정체성**이다.

이 문서의 내부 용어는 [Food 데이터 유비쿼터스 용어 사전](food-terms-glossary.md)을 따른다.

```text
상품 Variant → Food Concept → 레시피 / 보관·폐기 / 영양 관측
```

브랜드·용량·가격·등급·포장은 Product에 둔다. 완성식·밀키트·복합 소스처럼 일반 식재료 지식에
안정적으로 연결하기 어려운 상품은 Product 전용으로 처리한다. Ingredient는 상품 표시상 무엇이
들어 있는지를 나타내므로 Food Concept과 별도로 관리한다.

### 1.1 현재 매핑 범위

Food Master에 연결하지 않는다고 해서 챗봇에서 제외한다는 뜻은 아니다. `Product 전용` 상품도
원재료·영양·상품 표시 정보로 답할 수 있다. 다만 레시피·보관·폐기·영양 관측을 연결하는 공통
Food Concept을 지금 만들지 않는다는 뜻이다.

| 구분 | 예시 | 현재 Food Master 매핑 | 처리 이유 |
| --- | --- | --- | --- |
| 농산 원물 | 채소, 과일, 곡류, 버섯, 견과·종실 | 후보 생성 | K-FIND 원재료성 식품과 레시피·보관 지식의 공통 연결 단위 |
| 축산·난류 원물 | 소·돼지·닭의 원물 부위, 달걀 | 후보 생성 | 부위·상태는 Observation으로 분리 가능 |
| 수산·해조 원물 | 생선, 패류, 갑각류, 해조 | 후보 생성 | 원물 식품명과 보관·레시피 지식 연결 가치가 큼 |
| 단일 동물성 식품 | 흰우유, 벌꿀 등 | 원천 coverage 확인 후 후보 생성 | K-FIND와 외부 지식이 모두 있을 때만 사용 |
| 기초 조리 재료 | 식용유, 소금, 설탕, 밀가루, 건면, 장류 | **현 단계 보류** | K-FIND에 있어도 원물 중심 PoC를 먼저 검증한 뒤 별도 확장 |
| 가공·조합식품 | 두부, 치즈, 버터, 요거트, 소스, 가공육, 김치, 반찬, 완성식, 밀키트 | Product·Ingredient 전용 | 같은 이름이라도 제조법·구성·보관 조건이 달라 일반 Food 하나로 연결하기 어려움 |
| 비식품·복합 옵션·정보 부족 | 주방용품, 옵션 미분리 세트 | 범위 밖 또는 HOLD | 식품 정체성을 안전하게 확정할 수 없음 |

현재 PoC의 핵심은 위 표의 첫 세 행, 즉 원물 중심 매핑이다. 단일 동물성 식품은 coverage를 확인해
보조 대상으로 넣고, 기초 조리 재료와 가공식품은 원물 매핑의 정확도·검수량을 확인한 뒤 다음 단계에서
각각 다시 승인한다.

축산 상품 중에서도 원육 근거가 있는 무양념 정육만 `TARGET`으로 둔다. 훈제·수비드·그릴·양념·소스·
맛·성형이 확인되면 가공·조합식품으로 `DEFER`하고, `오리지널`만 표시되어 원육·조리 상태가 불명확하면
`REVIEW`로 보낸다. 상세 기준과 예시는 [Food Concept 생성·상품 매핑 정책](food-concept-resolution-policy.md)의
축산 절을 따른다.

## 2. K-FIND 원천 해석

### 2.0 Resolution Policy와 edge override (2026-08-27)

K-FIND 대분류 하나만으로 Food Concept 계층을 강제하지 않는다. 먼저 representative family의 default
policy를 제안하고, 각 representative-middle edge의 semantic role을 판정한다. 두 값이 충돌하면 승인된
edge 판정이 우선하며, 근거가 부족하면 정상적으로 HOLD한다. 기계 정본은
`data/food-master/food_concept_resolution_policy_v1.csv`와
`data/food-master/kfind_rep_middle_policy_assignment_v1.parquet`다. 사람용 정책·근거·영향 분석은
[Food Concept Resolution Policy](food-concept-resolution-policy.md)에 통합한다.

| Policy | Food Concept 기준 | middle 처리 |
| --- | --- | --- |
| `R1_REPRESENTATIVE_FACET` | 대표식품 | 품종·원산지·재배조건·style facet |
| `R2_MIDDLE_IDENTITY` | 중분류 source path | 독립 Concept 승격 |
| `R3_COMPOSITE_IDENTITY` | 대표식품+중분류 | 결합 Concept 승격 |
| `R4_REPRESENTATIVE_WITH_PART_OR_FORM` | 대표식품 | small/detail을 part·form·state selector로 유지 |
| `R5_SOURCE_BRANCH_IDENTITY` | 대분류+대표코드+대표명 branch | 동명 branch 자동 병합 금지 |
| `R6_HOLD` | 생성 금지 | 사람 검수 또는 공식 근거 대기 |

과거 `food_group_anchor_level_v1`과 65건 승격 목록은 비교용 이전 가설이며 더 이상 정책 정본이 아니다.

### 2.1 대표식품은 기본 anchor 후보다

Food Concept은 `K-FIND 대분류 + 대표식품 코드 + 대표식품명` branch에서 시작한다. 같은 이름이라도
대분류나 원천 branch가 다르면 자동 병합하지 않는다.

| K-FIND 경로 | 기본 Food Concept |
| --- | --- |
| 채소류 → 고구마 | 고구마 |
| 채소류 → 호박 | 호박 (승격 목록에 따라 애호박·단호박 등은 별도) |
| 어패류 및 기타 수산물 → 연어류 → 연어 | edge role 승인 시 연어 |

대표식품 코드 충돌이나 비정상 source path가 있으면 앵커를 자동 승인하지 않고
`HOLD_SOURCE_ANOMALY`로 격리한다.

### 2.2 모든 중분류 edge는 역할을 먼저 판정한다

중분류는 곧바로 Food Concept이 아니다. 대표식품과의 관계를 다음 enum으로 판정한다.

| 역할 | 처리 | 예시 |
| --- | --- | --- |
| `IDENTITY_SUBTYPE` | 별도 Concept 승격 | 호박 → 애호박, 국수 → 소면 |
| `COMPOSITE_IDENTITY` | 결합명 Concept 승격 | 전분 → 고구마 = 고구마 전분 |
| `VARIETY` | 대표식품 facet | 고구마 → 베니하루까 |
| `ORIGIN` | 대표식품 facet | 원산지 표현 |
| `PRODUCTION_METHOD` | 대표식품 facet | 노지, 하우스 |
| `GRADE` / `BREED` / `STYLE` / `OTHER_ATTRIBUTE` | facet | 된장 → 재래 = `style=재래` |
| `NONE` | 대표식품 유지 | 별도 의미 없음 |
| `HOLD` | 자동 사용 금지 | 의미 불명·원천 충돌 |

`IDENTITY_SUBTYPE`과 `COMPOSITE_IDENTITY`만 별도 Concept으로 승격한다. 나머지는 대표식품의
속성으로 보존하거나 검토 대기한다.

### 2.3 소분류와 상태는 Observation selector다

소분류·부위·생것·삶은것·말린것 등은 Food Concept ID를 새로 만들지 않는다. 영양 관측이나
도메인 지식에서 알맞은 레코드를 고르는 selector로 사용한다. 단 육류(D 묶음)에서는 소분류가 부위
(등심·갈비·가슴·다리 등 99개)이고 컬리 상품이 부위 단위로 팔리므로, Concept ID는 만들지 않되 상품 매핑
계약에서 `part`를 필수 값으로 요구한다.

```text
Food Concept = 애호박
  ├─ Observation: 생것
  ├─ Observation: 데친것
  └─ Observation: 말린것
```

## 3. 승인과 보류

- 원천 코드·명칭·계층·원문은 수정하지 않는다.
- 파생 표시명은 생성 규칙과 source path를 남긴다.
- LLM과 휴리스틱은 역할을 `PROPOSED`할 수 있지만 Concept을 승인하지 않는다.
- 작업지시서나 사람 검수로 승인된 관계만 `APPROVED` Concept·facet에 반영한다.
- 원천 이상, 복수 해석, 근거 부족은 `HOLD`로 남긴다.

현재 PoC에서 원천 관계까지 승인된 예시는 다음과 같다. 이 표는 상품 매핑 범위 표와 다르다. 앞 표는
어떤 상품군을 매핑 대상으로 삼을지, 아래 표는 K-FIND 내부에서 어떤 중분류 관계를 승격·facet·HOLD로
처리할지를 정한다. 기초 조리 재료의 관계가 승인돼도, 현 단계에서 해당 상품을 자동 매핑한다는 뜻은
아니다.

| 결과 | 원천 관계 | 처리 | 현재 상품 매핑 |
| --- | --- | --- | --- |
| 애호박 | 호박 → 애호박 | 승격 | 매핑 후보 |
| 연어 | 연어류 → 연어 | 승격 | 매핑 후보 |
| 소면 | 국수 → 소면 | 승격 | 기초 조리 재료 확장 때 검토 |
| 고구마 전분 | 전분 → 고구마 | 승격 | 기초 조리 재료 확장 때 검토 |
| 된장 | 된장 → 재래 | 대표식품 유지, `style=재래` | 기초 조리 재료 확장 때 검토 |
| 조선무 잎 | 무청 → 조선무 | 대표 코드 충돌로 HOLD | 매핑 보류 |
| 방울토마토 | 토마토 → 방울토마토 | 승격 | 독립 Concept 후보; 대추는 variety |
| 백진주 | 찹쌀 → 백진주 | 사용자 승인 예외 승격 | 멥쌀·찹쌀과 독립 Concept 후보 |

## 4. 데이터 구조

내부 키는 증가 정수 `food_concept_id`를 사용하고 K-FIND 식별값은 원천 필드로 보존한다.

### `food_concept_curated`

| food_concept_id | food_concept_name | display_name | concept_level | source_path | status |
| ---: | --- | --- | --- | --- | --- |
| 252 | 애호박 | 애호박 | `PROMOTED_MIDDLE` | 채소류 → 호박 → 애호박 | `APPROVED` |
| 37 | 감자 | 감자 | `REPRESENTATIVE` | 감자 및 전분류 → 감자 | `APPROVED` |
| 47 | 고구마 전분 | 고구마 전분 | `PROMOTED_MIDDLE` | 감자 및 전분류 → 전분 → 고구마 | `APPROVED` |

`food_concept_curated`는 K-FIND 원천 관계를 보존한 사전이다. 여기 들어 있는 모든 Concept이 현재
상품 매핑 대상이라는 뜻은 아니며, 실제 상품 연결 범위는 1.1절 표를 우선한다. 예를 들어
`고구마 전분`은 원천상 승인된 Concept이지만, 현 단계 상품 매핑은 보류다.

### `kfind_middle_role_review`

중분류 관계별 역할·처리·근거·검수 상태를 관리한다. `PROPOSED`는 curated master에 들어가지 않는다.

### `food_observation_link`

K-FIND 원본 관측 1행을 승인된 Food Concept에 연결하고 상태·부위·소분류를 selector로 보존한다.

### `food_concept_review_hold`

원천 이상, 미검수 관계, 여러 해석 가능성을 별도로 관리한다.

## 5. Product·Ingredient와의 경계

```text
Product Variant
 ├─ Product Food Concept Link → Food Concept
 └─ Product Ingredient Mention → Ingredient
```

`양파` Product는 신선 양파 Concept의 후보가 될 수 있다. `양파가루`는 조미료류의 별도 source branch와
연결될 수 있지만, 현재 원물 중심 범위에서는 Food Master 자동 후보를 만들지 않는다. 원재료 문자열도
검증 관계 없이 Food Concept으로 승격하지 않는다.

## 6. 현재 산출물

- `data/food-master/food_concept_resolution_policy_v1.csv` — R1~R6 정책 정의
- `data/food-master/kfind_representative_policy_assignment_v1.parquet` — 대표식품 716개 default policy
- `data/food-master/kfind_rep_middle_policy_assignment_v1.parquet` — 997개 edge role·resolved policy·검수 상태
- `data/food-master/kfind_resolution_structure_profile_v1.parquet` — 대분류별 구조 profile
- `data/food-master/kfind_middle_role_review_v1.parquet` — 기존 승인·제안 edge 근거
- `data/food-master/food_concept_curated_v2.parquet` — R1~R6 assignment를 소비해 생성하는 현재 curated master
- `data/food-master/food_concept_hierarchy_v1.parquet` — `쌀` ABSTRACT parent와 실제 매핑 child 관계
- `data/food-master/food_observation_link_v1.parquet`
- `data/food-master/food_concept_review_hold_v1.parquet`
- `data/food-master/variant_food_mapping_attributes_v1.parquet` — Product–Food 연결별 정규화 Attribute

현재 curated master v2는 대표식품 Concept 716개, 승인된 승격 Concept 21개, 논리 상위 Concept 1개로
총 738개다. 논리 상위 `쌀`은 상품 후보로 쓰지 않고 `멥쌀·찹쌀·백진주` child를 선택한다. 이 숫자는
K-FIND 전체 중분류를 검수 완료했다는 뜻이 아니며, 미승인 관계는 계속 HOLD로 유지한다.

현재 상품 범위 1,562건 중 TARGET은 646건이며 매퍼 v7가 모두 단일 `CANDIDATE`를 생성했다. 사람
확정은 TARGET 전체 골드셋 646건이다. Product Attribute는 476행이며 저장 계약은
[Food Attribute 정규화 스키마 v1](food-attribute-normalized-schema-v1.md)을 따른다.
