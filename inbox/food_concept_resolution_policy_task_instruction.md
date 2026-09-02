# Food Concept Resolution Policy 설계 작업지시서

## 0. 작업 목적

현재 프로젝트에서는 컬리 Product Variant를 K-FIND를 비롯한 공식·공개 식품 데이터와 연결하기 위한 `Food Concept`을 설계하고 있다.

기존 검토를 통해 다음 사실이 확인되었다.

- K-FIND의 `representative_food`를 모든 Food Concept의 기준으로 사용하면 지나치게 거칠다.
- 반대로 `middle_category`를 모두 Food Concept으로 사용하면 품종·재배조건·원산지·스타일·원료 등이 식품 identity와 혼재한다.
- `small_category`와 `detail_state`까지 Food Concept에 포함하면 Concept이 과도하게 세분화된다.
- 같은 `middle_category_name`이 다른 parent 아래에서 전혀 다른 의미를 가질 수 있다.
- 동일 대표식품 내부에서도 middle의 semantic role이 섞여 있는 경우가 있다.

따라서 이번 작업의 목적은 개별 식품마다 사후적으로 “대표식품을 쓸지, 중분류를 쓸지” 결정하는 것이 아니다.

이번 작업의 목표는 다음이다.

> **K-FIND의 식품군 및 대표식품-중분류 구조를 유형화하고, 각 유형에 대해 Food Concept을 어느 계층에서 생성할지 설명 가능한 Resolution Policy를 정의한다.**

최종적으로는 다음 질문에 일관되게 답할 수 있어야 한다.

> “왜 이 식품은 대표식품을 Food Concept으로 사용했고, 다른 식품은 중분류 또는 대표식품+중분류 조합을 사용했는가?”

---

# 1. 이번 작업의 핵심 산출물

이번 작업에서는 Food Concept 자체를 대량 생성하는 것이 1차 목적이 아니다.

먼저 다음 두 산출물을 만든다.

## 1.1 Policy 정의서

예상 파일명:

```text
food_concept_resolution_policy_v1.csv
```

또는 사람이 읽기 쉬운 문서 형태도 함께 생성한다.

```text
food_concept_resolution_policy_v1.md
```

이 파일은 “어떤 데이터 구조에 어떤 기준을 적용하는가”를 정의한다.

---

## 1.2 K-FIND 정책 적용표

예상 파일명:

```text
kfind_rep_middle_policy_assignment_v1.parquet
```

이 파일은 실제 K-FIND의 각 대표식품-중분류 관계가 어떤 정책에 해당하는지 기록한다.

---

# 2. 입력 파일

현재 작업 환경에서 아래 파일을 사용한다.

```text
kfind_raw_food_observation_v1.parquet
food_concept_seed_v1.parquet
variant_food_mapping_candidates_v1.parquet
원재료명.csv
```

이번 작업의 정본은 다음이다.

```text
kfind_raw_food_observation_v1.parquet
```

나머지 파일은 기존 가설 및 상품 매칭에서 어떤 문제가 발생했는지 확인하기 위한 참고자료로만 사용한다.

기존 seed 또는 candidate 결과를 정답으로 간주하지 않는다.

---

# 3. 기본 전제

## 3.1 특정 K-FIND 계층을 일괄 Food Concept으로 사용하지 않는다

다음 방식은 금지한다.

```text
모든 대표식품 = Food Concept
```

또는

```text
모든 중분류 = Food Concept
```

K-FIND의 계층 의미가 식품군별로 다르기 때문이다.

---

## 3.2 이름이 아니라 source path로 판단한다

예:

```text
고구마
```

라는 동일 문자열이 다음과 같이 존재할 수 있다.

```text
대표식품 = 고구마
전분 > 고구마
당면 > 고구마
```

따라서 다음 값만으로 Food Concept을 결정하지 않는다.

```text
middle_category_name
representative_food_name_raw
```

반드시 다음을 함께 확인한다.

```text
large_category
representative_food_code
representative_food_name
middle_category_code
middle_category_name
small_category
detail_state
source_food_name_raw
```

---

## 3.3 Food Concept과 Facet/Selector를 구분한다

Food Concept은 여러 서비스 데이터를 공통으로 연결할 식품 identity다.

다음 값은 기본적으로 Food Concept이 아니라 facet/selector 후보로 본다.

```text
품종
원산지
재배조건
등급
축종/품종
스타일
부위
형태
상태
```

단, 실제 사용 방식과 식품 identity가 달라지는 경우에는 별도 Concept 승격 가능성을 검토한다.

---

# 4. Resolution Policy 초안

최소 다음 Policy 클래스를 사용한다.

Policy 이름은 구현 과정에서 더 적절한 명칭으로 조정할 수 있으나 의미는 유지한다.

---

## R1. `REPRESENTATIVE_FACET`

### 정의

대표식품이 실제 Food Identity이고, 중분류는 품종·재배조건·원산지·스타일 등 세부 속성을 의미하는 유형.

### Food Concept 기준

```text
Food Concept = representative_food
```

### middle 처리

```text
facet
```

### 대표 사례

```text
고구마 > 베니하루까
고구마 > 신자미

시금치 > 하우스
시금치 > 노지

멥쌀 > 신동진

된장 > 재래
간장 > 재래
```

예:

```text
Food Concept = 고구마
variety = 베니하루까
```

---

## R2. `MIDDLE_IDENTITY`

### 정의

대표식품은 상위 Food Family에 가깝고, 중분류가 실제로 독립적인 식재료/음식 identity를 의미하는 유형.

### Food Concept 기준

```text
Food Concept = middle_category
```

단, 실제 identity는 이름이 아니라 대표식품+중분류 source path로 보존한다.

### 대표 사례

```text
호박 > 애호박
호박 > 단호박
호박 > 늙은호박

국수 > 소면
국수 > 우동
국수 > 중면
국수 > 쫄면
국수 > 칼국수
```

### 판단 기준

다음 조건을 중심으로 검토한다.

- middle이 독립적인 식품명으로 사용되는가
- sibling끼리 실제 구매·조리에서 다른 식재료로 취급되는가
- representative만 남기면 레시피·상품 검색 범위가 과도하게 넓어지는가
- middle을 제거하면 상품의 핵심 identity가 손실되는가

---

## R3. `COMPOSITE_IDENTITY`

### 정의

대표식품은 제품/가공형태를 의미하고, middle은 주원료 또는 세부 identity를 의미해 두 값의 결합으로 실제 식품 identity가 만들어지는 유형.

### Food Concept 기준

```text
representative + middle
```

### 대표 사례

```text
전분 > 옥수수
전분 > 고구마
전분 > 감자

당면 > 고구마
```

예:

```text
Food Concept = 옥수수 전분
```

### 중요 원칙

`middle_category_name = 옥수수`만 보고 원물 옥수수와 연결하지 않는다.

파생 display name을 만들 경우:

```text
display_name_source = DERIVED_FROM_SOURCE_PATH
display_name_rule = <rule_id>
```

를 기록한다.

---

## R4. `REPRESENTATIVE_WITH_PART_OR_FORM`

### 정의

대표식품이 공통 identity이며, 소분류 또는 다른 하위 값이 부위·형태를 의미하는 유형.

### Food Concept 기준

```text
Food Concept = representative_food
```

### 하위 값 처리

```text
part / form selector
```

### 대표 사례

```text
소고기 + 등심
소고기 + 갈비
달걀 + 난황
멥쌀 + 현미
```

예:

```text
Food Concept = 소고기
part = 등심
```

### PoC 원칙

첫 PoC에서는 부위·형태를 이유로 Concept을 과도하게 분할하지 않는다.

단, 추후 레시피/상품 연결에서 부위가 독립 identity로 반드시 필요하다는 근거가 생기면 정책을 재검토한다.

---

## R5. `SOURCE_BRANCH_IDENTITY`

### 정의

이름은 같거나 유사하지만 K-FIND 원천에서 다른 대분류/대표코드/source branch로 분리되어 있고, 서비스상 사용 방식도 다른 유형.

### Food Concept 기준

각 source branch를 별도 identity 후보로 유지한다.

### 대표 사례

```text
채소류 / 양파
조미료류 / 양파 가루 branch

채소류 / 마늘
조미료류 / 마늘 가루 branch
```

### 원칙

다음과 같이 자동 병합하지 않는다.

```text
양파 = 양파가루
마늘 = 마늘가루
```

같은 이름 또는 공통 어근보다 source branch를 우선한다.

---

## R6. `HOLD`

### 정의

현재 원천만으로 의미를 재현 가능하게 판정하기 어려운 유형.

### 조건

- source anomaly 가능성
- 동일 code와 서로 다른 의미의 name 충돌
- 대표식품-middle 관계의 의미 불명
- 하나의 representative 아래 middle role이 비정상적으로 혼재
- 현재 PoC 범위에서 판정 가치가 낮음

### 처리

```text
Food Concept 자동 생성 금지
review_status = HOLD
```

---

# 5. 식품군 Default Policy 설계

이번 작업의 핵심은 개별 관계 판정 전에 “어떤 식품군에서 어떤 Policy가 기본적으로 나타나는가”를 분석하는 것이다.

단, K-FIND `large_category_name`만으로 Policy를 강제하지 않는다.

다음 수준을 함께 사용해 식품군을 구성한다.

```text
large_category
representative_food
representative → middle 구조
small_category 패턴
detail_state 패턴
```

예상 식품군 후보:

```text
곡류
서류
채소류
과일류
버섯류
두류
견과·종실류
육류
난류
어패류
해조류
유제품
면류
전분류
장류
유지류
조미료류
기타 가공 조리재료
```

원천의 실제 `large_category_name` 값을 우선 사용하고, 위 이름을 강제로 새 taxonomy로 덮어쓰지 않는다.

---

# 6. Default Policy와 Edge Role을 분리한다

대표식품 하나에 하나의 Policy를 무조건 강제하지 않는다.

예:

```text
시금치
 ├─ 하우스
 ├─ 노지
 ├─ 섬초
 └─ 포항초
```

이 경우 한 representative 아래에서 middle의 semantic role이 섞일 수 있다.

따라서 2단계 구조로 관리한다.

## Level 1. Family / Representative Default Policy

예:

```text
representative_default_policy = R1_REPRESENTATIVE_FACET
```

## Level 2. Representative-Middle Edge Role

예:

```text
시금치 → 하우스
middle_role = PRODUCTION_METHOD

시금치 → 노지
middle_role = PRODUCTION_METHOD

시금치 → 섬초
middle_role = VARIETY 또는 HOLD

시금치 → 포항초
middle_role = VARIETY 또는 HOLD
```

Default와 개별 edge가 충돌할 경우 개별 edge 판정을 우선하되 반드시 예외 근거를 기록한다.

---

# 7. Middle Semantic Role

각 `(representative_food_code, middle_category_code)` 관계에 최소 다음 role 중 하나를 부여한다.

```text
IDENTITY_SUBTYPE
COMPOSITE_IDENTITY
VARIETY
ORIGIN
PRODUCTION_METHOD
GRADE
BREED
STYLE
OTHER_ATTRIBUTE
NONE
HOLD
```

필요할 경우 새 role 추가 가능.

단, 추가 시 다음을 기록한다.

```text
role definition
why existing roles are insufficient
examples
Food Concept action
```

---

# 8. Policy와 Middle Role의 연결

기본 mapping:

```text
IDENTITY_SUBTYPE
→ R2_MIDDLE_IDENTITY
→ PROMOTE

COMPOSITE_IDENTITY
→ R3_COMPOSITE_IDENTITY
→ PROMOTE

VARIETY
ORIGIN
PRODUCTION_METHOD
GRADE
BREED
STYLE
OTHER_ATTRIBUTE
→ R1_REPRESENTATIVE_FACET
→ FACET

part/form 중심 구조
→ R4_REPRESENTATIVE_WITH_PART_OR_FORM

separate source branch
→ R5_SOURCE_BRANCH_IDENTITY

HOLD
→ R6_HOLD
```

이 mapping 자체도 코드 상수 또는 reference table로 관리한다.

---

# 9. 분석해야 할 실제 K-FIND 패턴

`kfind_raw_food_observation_v1.parquet`의 전체 약 3,704행을 대상으로 최소 다음을 집계한다.

## 9.1 계층 cardinality

```text
large_category별 row 수
대표식품 코드 수
대표식품명 수
중분류 코드 수
중분류명 수
소분류명 수
detail_state 수
```

---

## 9.2 대표식품별 middle 구조

각 representative에 대해:

```text
middle_count
middle_names
small_category patterns
detail_state patterns
row_count
```

을 집계한다.

---

## 9.3 middle name collision

동일 `middle_category_name`이:

```text
몇 개 representative에 존재하는가
몇 개 large category에 존재하는가
각 source path는 무엇인가
```

를 확인한다.

---

## 9.4 대표식품 이름 collision / source branch

동일 또는 유사한 대표식품 이름이 서로 다른:

```text
large_category
representative_food_code
```

에 존재하는 사례를 확인한다.

대표 사례:

```text
양파
마늘
```

---

## 9.5 source anomaly

가능한 경우 기존 raw 검증 필드를 사용한다.

예:

```text
representative_code_collision
source_food_code_duplicate
```

이상 row는 정책 학습/판정 대상과 별도로 표시한다.

---

# 10. 식품군별 Policy 확정 절차

각 식품군에 대해 아래 순서로 판단한다.

## STEP 1. representative가 서비스상 충분한 identity인지 확인

질문:

```text
이 대표식품 하나로 상품/레시피/보관을 연결해도 지나치게 넓지 않은가?
```

YES이면 R1 또는 R4 후보.

NO이면 STEP 2.

---

## STEP 2. middle이 실제 독립 식품명인지 확인

질문:

```text
middle sibling들이 실제 구매·조리에서 독립 식재료로 취급되는가?
```

YES이면:

```text
R2_MIDDLE_IDENTITY
```

후보.

---

## STEP 3. representative와 middle 결합이 필요한지 확인

질문:

```text
middle 단독 이름은 다른 원물과 충돌하고,
대표식품+middle이 실제 식품 identity를 구성하는가?
```

YES이면:

```text
R3_COMPOSITE_IDENTITY
```

---

## STEP 4. middle이 속성인지 확인

다음이면 R1 facet 후보:

```text
품종
재배방식
원산지
등급
breed
style
```

---

## STEP 5. small category가 핵심 차이인지 확인

부위·형태 중심이면:

```text
R4_REPRESENTATIVE_WITH_PART_OR_FORM
```

---

## STEP 6. 다른 source branch인가 확인

동일/유사 이름이라도:

```text
large category가 다름
representative code가 다름
가공 및 사용 identity가 다름
```

이면:

```text
R5_SOURCE_BRANCH_IDENTITY
```

---

## STEP 7. 결정 근거가 부족하면 HOLD

추측으로 policy를 부여하지 않는다.

---

# 11. 정책 확정 시 사용할 판단 근거

가능한 한 아래 우선순위로 판단한다.

## 1순위. K-FIND 원천 구조

```text
source code
parent-child path
large category
small category
detail state
source_food_name_raw
```

## 2순위. 프로젝트 서비스 목적

다음 연결에서 identity 차이가 실제 결과를 바꾸는가?

```text
Product mapping
Recipe
Storage
Nutrition selector
Waste
Ingredient
```

## 3순위. 공식 외부 식품 분류/공공 원천

K-FIND만으로 역할 판정이 불가능한 경우에만 사용.

외부 자료를 사용했다면 source URL/자료명/확인일을 기록한다.

## 금지

LLM의 일반상식을 단독 근거로 policy를 확정하지 않는다.

---

# 12. Policy 정의 파일 스키마

`food_concept_resolution_policy_v1.csv`

예상 컬럼:

```text
policy_id
policy_name
definition

concept_source_level
# REPRESENTATIVE
# MIDDLE
# REPRESENTATIVE_PLUS_MIDDLE
# SOURCE_BRANCH
# HOLD

default_middle_action
# PROMOTE
# FACET
# IGNORE
# HOLD

small_category_action
detail_state_action

decision_rule
service_rationale

representative_examples
middle_examples

known_exceptions
status

created_at
updated_at
```

---

# 13. K-FIND Policy Assignment 파일 스키마

`kfind_rep_middle_policy_assignment_v1.parquet`

필수 컬럼 예시:

```text
large_category_code
large_category_name

representative_food_code
representative_food_name_raw

middle_category_code
middle_category_name

representative_default_policy
middle_role

resolved_policy
concept_action
# REPRESENTATIVE
# PROMOTE_MIDDLE
# COMPOSITE
# FACET
# HOLD

facet_type

source_row_count

example_source_food_codes
example_source_food_names
example_small_categories
example_detail_states

source_anomaly_flag

review_status
# AUTO_PROPOSED
# HUMAN_APPROVED
# HUMAN_REJECTED
# HOLD

review_basis
reviewer
reviewed_at
```

---

# 14. 식품군별 요약표 생성

사람이 한눈에 볼 수 있는 요약 문서를 반드시 만든다.

예상 파일:

```text
food_concept_policy_by_food_group_v1.md
```

형식 예:

| 식품군/구조 | 대표 사례 | 기본 Policy | Food Concept 기준 | middle 처리 | 예외 |
|---|---|---|---|---|---|
| 원물+품종형 | 고구마 | R1 | 대표식품 | variety facet | - |
| 상위명+subtype | 호박 | R2 | 중분류 | concept | 혼합 middle 확인 |
| 가공형태+원료 | 전분 | R3 | 대표+중분류 | concept | 혼합원료 |
| 부위 중심 | 소고기 | R4 | 대표식품 | part selector | 추후 분화 가능 |
| source branch 분리 | 양파/양파가루 | R5 | branch별 | 별도 | 이름 병합 금지 |

이 문서가 팀 설명 및 발표에서 핵심 근거 자료가 된다.

---

# 15. 반드시 검토할 대표 사례

아래 사례는 정책 검증용 regression set으로 사용한다.

## 고구마

확인할 것:

```text
고구마 > 베니하루까
고구마 > 신자미
```

기대:

```text
R1_REPRESENTATIVE_FACET
Food Concept = 고구마
middle_role = VARIETY
```

---

## 호박

확인:

```text
호박 > 애호박
호박 > 단호박
```

기대:

```text
R2_MIDDLE_IDENTITY
```

---

## 국수

확인:

```text
국수 > 소면
국수 > 우동
국수 > 중면
```

기대:

```text
R2_MIDDLE_IDENTITY
```

단, 기존 fallback과 collision이 있으면 별도 확인.

---

## 전분

확인:

```text
전분 > 옥수수
전분 > 고구마
전분 > 감자
```

기대:

```text
R3_COMPOSITE_IDENTITY
```

---

## 당면

확인:

```text
당면 > 고구마
```

기대:

```text
R3_COMPOSITE_IDENTITY 후보
```

원천 구조를 확인해 확정.

---

## 시금치

확인:

```text
시금치 > 하우스
시금치 > 노지
시금치 > 섬초
시금치 > 포항초
```

목적:

```text
한 representative 내부 middle role 혼합 여부 확인
```

필요 시 default policy + edge override 구조 사용.

---

## 된장 / 간장

확인:

```text
된장 > 재래
간장 > 재래
```

기대:

```text
R1_REPRESENTATIVE_FACET
middle_role = STYLE
```

---

## 양파 / 마늘

목적:

```text
원물 branch와 가루/조미료 branch가 동일 이름 normalization으로 병합되지 않는지 확인
```

기대:

```text
R5_SOURCE_BRANCH_IDENTITY
```

---

## 조선무

확인:

```text
무 > 조선무
무청 > 조선무
```

목적:

동일 middle name이 parent에 따라 다른 의미를 갖는 사례 검증.

`조선무` 이름만으로 Concept을 생성하지 않는다.

---

# 16. 기존 Food Concept Seed와 비교

정책 적용 후 기존:

```text
food_concept_seed_v1.parquet
```

과 비교한다.

최소 다음을 집계한다.

```text
기존 중분류 Concept 후보 수
대표식품으로 흡수되는 middle 수
R2로 승격되는 middle 수
R3 composite Concept 수
facet으로 전환되는 middle 수
R5 source branch 분리 수
HOLD 수
display name collision 감소 수
```

비교 결과는 별도 리포트로 만든다.

```text
food_concept_policy_impact_report_v1.md
```

---

# 17. 자동화와 사람 검수의 경계

## 자동화 가능한 부분

- source path 집계
- 동일 이름 collision 탐지
- known lexical pattern 기반 role 후보 제안
  - `하우스`, `노지` → production_method 후보
  - `수입산` → origin 후보
- 각 policy의 후보 그룹 생성
- 기존 seed와 신규 policy 결과 비교

## 사람이 확인해야 하는 부분

- middle이 품종인지 독립 식재료 subtype인지
- source path만으로 의미가 불명확한 항목
- 한 representative 내부 혼합 role
- 외부 공식 자료가 필요한 케이스
- policy exception
- source anomaly

LLM은 자동 분류기가 아니라 `PROPOSED` 후보 생성기로만 사용한다.

---

# 18. PoC 범위

전체 K-FIND taxonomy를 한 번에 완성하지 않는다.

우선 다음을 중심으로 policy를 확정한다.

```text
1. 실제 컬리 상품 후보와 연결되는 식품군
2. 기존 variant mapping에서 collision/tie가 발생한 식품
3. 레시피 연결에 자주 쓰이는 원물
4. 전분·면·장류·조미료 등 원물과 이름 충돌이 발생하기 쉬운 가공재료
5. 축산/수산처럼 part selector가 중요한 식품
```

최초 사람 검수 목표:

```text
대표식품-middle 관계 약 100~200개
```

이 범위에서 policy의 일관성과 설명 가능성을 먼저 검증한다.

---

# 19. 평가 기준

이번 작업은 Food Concept 개수나 매핑률로 평가하지 않는다.

다음 질문에 답할 수 있는지를 평가한다.

## 일관성

```text
같은 semantic pattern에 같은 policy가 적용되는가?
```

## 설명 가능성

```text
왜 representative / middle / composite를 선택했는지 한 문장으로 설명 가능한가?
```

## 재현성

```text
원천 source path와 policy rule만으로 같은 결론을 다시 만들 수 있는가?
```

## 충돌 방지

```text
동일 이름이 다른 parent에서 잘못 병합되지 않는가?
```

## 보수성

```text
판단 근거가 부족할 때 HOLD로 남길 수 있는가?
```

---

# 20. 팀 설명용 최종 답변이 가능해야 함

작업 완료 후 다음 질문에 구체적으로 답할 수 있어야 한다.

### Q. 왜 Food Concept을 K-FIND 중분류로 통일하지 않았는가?

예상 답변:

```text
K-FIND의 중분류에는 실제 식품 subtype뿐 아니라 품종, 재배조건,
원산지, 스타일, 가공 원료 등이 함께 들어 있어 하나의 의미 계층으로
사용할 수 없었다.
```

### Q. 왜 고구마는 대표식품인데 애호박은 중분류인가?

예상 답변:

```text
고구마의 하위 분류는 품종 역할을 하므로 대표식품을 identity로 유지했고,
호박의 하위 분류인 애호박·단호박은 실제 조리와 상품 검색에서 서로 다른
식재료이므로 중분류를 독립 Concept으로 승격했다.
```

### Q. 왜 옥수수 전분은 중분류 옥수수와 다르게 처리했는가?

예상 답변:

```text
전분 branch에서 옥수수는 원물 identity가 아니라 어떤 원료로 만든
전분인지를 나타낸다. 따라서 parent인 전분과 middle인 옥수수를 함께
사용해 옥수수 전분이라는 composite identity로 처리했다.
```

### Q. 이 판단이 임의적인 것 아닌가?

예상 답변:

```text
식품별로 임의 판단한 것이 아니라 representative-middle 관계의 semantic
role을 유형화하고, 동일 패턴에 동일 Resolution Policy를 적용했다.
근거가 부족하거나 혼합된 사례는 별도 HOLD/사람 검수 경로로 남겼다.
```

---

# 21. 작업 순서

반드시 아래 순서로 진행한다.

## Phase 1. K-FIND 구조 Profiling

- large category별 구조 확인
- representative-middle 관계 집계
- collision/anomaly 집계
- small/state 패턴 확인

## Phase 2. 식품군/구조 유형화

- 유사한 representative-middle 구조 묶기
- 예상 default policy 제안
- 혼합형 식품군 식별

## Phase 3. Resolution Policy 확정

- R1~R6 정의 검토
- 각 policy decision rule 확정
- 필요한 신규 policy 여부 검토

## Phase 4. Edge Role 판정

- 우선순위 100~200개 관계 검수
- middle_role 부여
- default policy와 예외 기록

## Phase 5. Policy Assignment 생성

- `kfind_rep_middle_policy_assignment_v1.parquet`
- `food_concept_resolution_policy_v1.csv`

## Phase 6. 팀 설명용 요약

- `food_concept_policy_by_food_group_v1.md`
- 실제 사례와 이유 포함

## Phase 7. 기존 Seed 영향 분석

- `food_concept_policy_impact_report_v1.md`
- 기존 seed와 비교

---

# 22. 완료 조건

- [ ] K-FIND 대분류/대표식품/중분류 구조가 profiling되었다.
- [ ] 대표식품을 쓸지 중분류를 쓸지를 개별 임의 판단하지 않는다.
- [ ] Resolution Policy가 최소 R1~R6 수준으로 정의되어 있다.
- [ ] 각 Policy에 명확한 decision rule이 있다.
- [ ] 식품군별 default policy 표가 존재한다.
- [ ] representative-middle edge별 semantic role을 저장할 수 있다.
- [ ] 혼합형 representative에 edge override를 적용할 수 있다.
- [ ] source branch가 다른 동일 이름을 자동 병합하지 않는다.
- [ ] HOLD가 정상적인 결과값으로 존재한다.
- [ ] 고구마, 호박, 국수, 전분, 시금치, 된장/간장, 양파/마늘, 조선무 사례가 검증되어 있다.
- [ ] 기존 Food Concept seed와 신규 정책 적용 결과의 차이를 설명할 수 있다.
- [ ] 팀원에게 “왜 이 계층을 Food Concept으로 사용했는가?”를 policy와 source path로 설명할 수 있다.

---

# 23. 최종 핵심 원칙

> **Food Concept 계층을 K-FIND의 특정 컬럼 하나에 고정하지 않는다.  
> 먼저 식품군 및 representative-middle 관계의 semantic pattern을 정의하고, 동일한 패턴에는 동일한 Resolution Policy를 적용한다. 대표식품은 기본 anchor로 활용하되, middle이 실제 독립 식재료를 의미하면 승격하고, parent와 결합해야 의미가 생기면 composite identity로 만들며, 품종·원산지·재배조건·스타일은 facet으로 분리한다. 불명확한 관계는 HOLD한다.**
