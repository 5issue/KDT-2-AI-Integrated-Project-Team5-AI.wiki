# K-FIND 기반 Food Concept 재설계 작업지시서

## 0. 작업 목적

현재 프로젝트에서는 컬리 Product Variant를 여러 공식·공개 식품 데이터와 연결하기 위한 공통 식품 개념인 `Food Concept`을 만들고 있다.

기존 실험에서는 K-FIND의 중분류 997개와 중분류가 없는 대표식품 fallback 446개를 조합해 `food_concept_seed_v1.parquet`을 만들었으나, 실제 원천을 검토한 결과 다음 문제가 확인되었다.

- K-FIND `middle_category`는 일관되게 하나의 의미를 갖지 않는다.
  - 실제 식품 subtype인 경우가 있음: `호박 > 애호박`, `국수 > 소면`
  - 원재료/가공형태와 결합해 별도 식품을 이루는 경우가 있음: `전분 > 옥수수`
  - 품종인 경우가 있음: `고구마 > 베니하루까`
  - 재배조건·원산지·스타일인 경우가 있음: `시금치 > 하우스`, `된장 > 재래`
- 동일한 `middle_category_name`이 서로 다른 parent 아래 반복될 수 있다.
- 대표식품명 자체도 대분류나 원천 코드가 다르면 서로 다른 의미일 수 있다.
  - 예: 신선 `양파`와 조미료류 `양파 가루` branch
- `small_category`와 `detail_state`는 영양·레시피·보관 selector에 중요하지만, 이를 모두 Food Concept ID에 포함하면 Concept이 지나치게 세분화된다.
- K-FIND 일부 행에는 source anomaly 또는 code collision 가능성이 있으므로 자동 정정·병합하면 안 된다.

따라서 이번 작업에서는 기존 `중분류 우선 + 대표식품 fallback` 방식으로 Food Concept을 생성하지 않는다.

이번 작업의 목표는 다음이다.

> **K-FIND 대표식품을 기본 Food Concept anchor로 사용하되, 중분류가 실제로 식품의 정체성을 바꾸는 경우에만 별도 Food Concept으로 승격하고, 나머지 중분류·소분류·상태는 facet/selector로 분리하는 재현 가능한 구조를 만든다.**

---

# 1. 반드시 지켜야 할 원칙

## 1.1 원천 우선

- K-FIND 원천의 코드·명칭·계층·원문을 수정하지 않는다.
- 동일 이름을 근거 없이 병합하지 않는다.
- LLM이 새로운 식품 분류나 정답을 임의 생성하지 않는다.
- 파생 display name을 만들 경우 반드시 생성 규칙과 source path를 기록한다.
- 원천 오류처럼 보이는 값도 자동 삭제·교정하지 않는다.
- 판단이 어려운 경우 `HOLD` 또는 `AMBIGUOUS`를 허용한다.

## 1.2 Food Concept과 Observation을 분리

Food Concept은 서비스에서 여러 데이터를 연결할 비교적 안정적인 식품 identity다.

영양 관측값은 다음과 같이 별도의 Observation으로 유지한다.

```text
Food Concept
    ↓
Food Observation
    - source_food_code
    - part/form
    - detail_state
    - nutrition values
```

예:

```text
Food Concept = 애호박

Observation 1
- 애호박 / 생것

Observation 2
- 애호박 / 데친것

Observation 3
- 애호박 / 말린것
```

`생것`, `삶은것`, `말린것` 같은 상태를 이유로 Food Concept을 새로 만들지 않는다.

## 1.3 Product Food와 Product Ingredient를 분리

상품에 표시된 원재료 문자열은 Food Concept 자체가 아니다.

구조는 다음을 유지한다.

```text
Product Variant
 ├─ Product Food Concept Link
 └─ Product Ingredient Mention
       └─ Ingredient Entity
```

Ingredient Entity가 Food Concept과 연결될 수는 있지만 별도의 검증 가능한 relation을 통해서만 연결한다.

예:

```text
양파
→ Ingredient Entity = 양파
→ Food Concept 양파와 same_food 후보 가능

양파가루
→ Ingredient Entity = 양파가루
→ 신선 양파와 same_food 처리 금지
→ 별도 Food Concept 또는 derived_form 관계 검토
```

---

# 2. 입력 파일

현재 작업 폴더에서 아래 파일을 사용한다.

```text
kfind_raw_food_observation_v1.parquet
food_concept_seed_v1.parquet
variant_food_mapping_candidates_v1.parquet
원재료명.csv
```

각 파일의 역할은 다음과 같다.

## 2.1 `kfind_raw_food_observation_v1.parquet`

정본 원천.

주요 필드:

- `source_food_code`
- `source_food_name_raw`
- `representative_food_code`
- `representative_food_name_raw`
- `large_category_name`
- `middle_category_code`
- `middle_category_name`
- `small_category_name`
- `detail_state_name`
- 영양성분 컬럼
- source collision / duplicate 관련 검증 필드가 있다면 함께 사용

이 파일은 절대 덮어쓰지 않는다.

## 2.2 `food_concept_seed_v1.parquet`

기존 실험 결과.

현재 구조:

- 중분류 기반 seed 약 997개
- 중분류가 사실상 없는 대표식품 fallback 약 446개

이 파일을 정답으로 간주하지 않는다.

기존 seed가 어떤 문제를 발생시키는지 비교하기 위한 참고자료로만 사용한다.

## 2.3 `variant_food_mapping_candidates_v1.parquet`

기존 Product Variant → Food Concept 후보 결과.

기존 매칭 결과를 정답으로 간주하지 않는다.

새 Food Concept 구조에서 후보 생성과 ambiguity가 어떻게 변하는지 비교할 목적으로 사용한다.

## 2.4 `원재료명.csv`

상품 원재료 표시 원천.

주요 필드:

- `PRDLST_REPORT_NO`
- `PRDLST_NM`
- `PRDLST_DCNM`
- `BSSH_NM`
- `RAWMTRL_NM`
- `RAWMTRL_ORDNO`
- `CHNG_DT`

이 파일에서 등장한 원재료 이름을 Food Concept으로 자동 승격하지 않는다.

---

# 3. 이번 작업의 핵심 설계

## 3.1 Food Concept 기본 anchor

Food Concept의 기본 anchor는 다음으로 둔다.

```text
large_category
+
representative_food_code
```

단, `representative_food_code` 또는 원천 branch에 이상이 발견되면 자동 승인하지 않는다.

기본적으로:

```text
Food Concept = representative food
```

로 시작한다.

예:

```text
대표식품 = 고구마
→ 기본 Food Concept = 고구마

대표식품 = 시금치
→ 기본 Food Concept = 시금치

대표식품 = 된장
→ 기본 Food Concept = 된장
```

---

# 4. Middle Category 판정

중분류를 바로 Food Concept으로 만들지 않는다.

먼저 각 `(representative_food_code, middle_category_code)` 관계에 대해 `middle_role`을 판정한다.

필수 enum:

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

필요한 경우 enum을 추가할 수 있으나, 반드시 이유를 문서화한다.

---

## 4.1 `IDENTITY_SUBTYPE`

대표식품 아래의 중분류가 서비스에서 별도의 식재료/음식으로 취급되는 경우.

예:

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

처리:

```text
concept_action = PROMOTE
```

Concept identity에는 representative + middle source code/path를 포함한다.

예:

```text
Food Concept = 애호박
source path = 호박 > 애호박
```

---

## 4.2 `COMPOSITE_IDENTITY`

중분류 이름 자체만으로는 의미가 부족하고 대표식품과 결합했을 때 독립적인 식재료가 되는 경우.

대표 사례:

```text
전분 > 옥수수
전분 > 고구마
전분 > 감자

당면 > 고구마
```

이 경우:

```text
concept_action = PROMOTE
```

Concept identity는 representative + middle code/path로 만든다.

파생 display name이 필요하면 규칙 기반으로 생성한다.

예:

```text
source path:
전분 > 옥수수

derived display:
옥수수 전분
```

반드시 다음 metadata를 보존한다.

```text
display_name_source = DERIVED_FROM_SOURCE_PATH
display_name_rule = <명시적인 rule id>
```

LLM이 자유롭게 이름을 생성하지 않는다.

---

## 4.3 `VARIETY`

품종 또는 세부 cultivar에 해당하는 경우.

예:

```text
고구마 > 베니하루까
고구마 > 신자미
고구마 > 신율미

멥쌀 > 신동진
```

처리:

```text
Food Concept = representative food
concept_action = FACET
facet_type = variety
facet_value = middle category
```

별도 Food Concept을 만들지 않는다.

---

## 4.4 `ORIGIN`

원산지·산지·국내외 구분에 가까운 경우.

예:

```text
수입산
중국산
국내산
```

처리:

```text
concept_action = FACET
facet_type = origin
```

---

## 4.5 `PRODUCTION_METHOD`

재배·생산 조건인 경우.

예:

```text
노지
하우스
재배
야생
```

처리:

```text
concept_action = FACET
facet_type = production_method
```

---

## 4.6 `STYLE`

식품 자체가 아니라 제조 방식·스타일·전통 유형에 가까운 경우.

예:

```text
된장 > 재래
간장 > 재래
```

처리:

```text
Food Concept = 된장
style = 재래
```

또는

```text
Food Concept = 간장
style = 재래
```

`재래`를 독립 Food Concept으로 만들지 않는다.

---

## 4.7 `HOLD`

아래에 해당하면 자동 판정하지 않는다.

- 원천 의미를 확실히 해석할 수 없음
- representative와 middle 관계가 다의적임
- source anomaly 가능성
- 동일 코드가 의미상 다른 이름과 충돌
- 현재 서비스 범위에서 굳이 판정할 필요가 없음

처리:

```text
concept_action = HOLD
```

---

# 5. Small Category 처리

첫 PoC에서는 `small_category`를 Food Concept ID에 포함하지 않는다.

기본적으로 facet/selector로 사용한다.

예:

```text
육
잎
줄기
뿌리
구근
내장
살코기
다리
날개
등심
갈비
안심
채끝
난백
난황
백미
현미
```

예:

```text
Food Concept = 소고기
part = 등심

Food Concept = 달걀
part = 난황

Food Concept = 멥쌀
form = 현미
```

단, 서비스상 완전히 별도 식재료로 취급해야 하는 small category가 발견되면 즉시 자동 승격하지 말고 별도 검토 목록에 넣는다.

---

# 6. Detail State 처리

`detail_state_name`은 기본적으로 Observation selector다.

예:

```text
생것
삶은것
데친것
말린것
찐것
구운것
분말화한것
훈제
통조림
얼린것
```

처리:

```text
Food Concept ID에는 포함하지 않는다.
Food Observation selector로 사용한다.
```

단, 원천에서 대분류·대표식품 코드 자체가 이미 다른 branch로 분리되어 있는 경우 단순 state로 합치지 않는다.

예:

```text
채소류 / 양파
조미료류 / 양파 가루 branch
```

이 둘은 이름에 `양파`가 공통으로 있다고 해서 병합하지 않는다.

---

# 7. Food Concept 생성 규칙

Food Concept key는 우선 두 종류만 허용한다.

## 7.1 Representative Concept

```text
concept_key =
(
  source_dataset,
  large_category_code 또는 equivalent,
  representative_food_code
)
```

사용 조건:

```text
middle_role in {
  NONE,
  VARIETY,
  ORIGIN,
  PRODUCTION_METHOD,
  GRADE,
  BREED,
  STYLE,
  OTHER_ATTRIBUTE
}
```

---

## 7.2 Promoted Middle Concept

```text
concept_key =
(
  source_dataset,
  large_category_code 또는 equivalent,
  representative_food_code,
  middle_category_code
)
```

사용 조건:

```text
middle_role in {
  IDENTITY_SUBTYPE,
  COMPOSITE_IDENTITY
}
```

---

# 8. 원천 이상 처리

다음 경우 Concept 자동 생성 또는 자동 병합을 금지한다.

- `representative_code_collision = true`
- `source_food_code_duplicate = true`이고 의미가 동일하다고 증명되지 않음
- 동일 representative code에 명백히 다른 food name이 연결됨
- 계층 관계가 비정상적으로 보임
- 예: `된장 > 보리`처럼 원천 규칙인지 오류인지 현재 판단할 수 없음

이 경우:

```text
review_status = HOLD_SOURCE_ANOMALY
```

로 둔다.

원본 값을 수정하거나 “상식적으로 맞는 값”으로 교정하지 않는다.

---

# 9. 새로 만들 산출물

## 9.1 `kfind_middle_role_review_v1.parquet`

K-FIND 대표식품-중분류 관계 판정표.

필수 컬럼 예시:

```text
representative_food_code
representative_food_name_raw
large_category_name

middle_category_code
middle_category_name

middle_role
concept_action

facet_type
facet_value

review_status
review_basis
reviewer
reviewed_at

source_row_count
example_source_food_codes
example_source_food_names

source_anomaly_flag
```

`review_basis`에는 사람이 왜 해당 role로 판정했는지 짧게 남긴다.

---

## 9.2 `food_concept_curated_v1.parquet`

실제로 승인된 Food Concept.

필수 컬럼 예시:

```text
food_concept_id

display_name

concept_level
# REPRESENTATIVE
# PROMOTED_MIDDLE

source_dataset

large_category_code
large_category_name

representative_food_code
representative_food_name_raw

middle_category_code
middle_category_name

display_name_source
display_name_rule

concept_status

review_status
reviewer
reviewed_at
```

내부 `food_concept_id`는 surrogate key다.

식품의 의미적 identity는 반드시 source code/path로 재현 가능해야 한다.

---

## 9.3 `food_observation_link_v1.parquet`

K-FIND 원천 영양 관측과 Food Concept의 연결.

예시 컬럼:

```text
food_observation_id
food_concept_id

source_row_number
source_food_code
source_food_name_raw

small_category_code
small_category_name

detail_state_code
detail_state_name

variety
origin
production_method
grade
breed
style
part
form

selector_status
```

원래 영양값 자체는 raw 원천에서 가져올 수 있으므로 중복 저장 여부는 프로젝트 구조에 맞춰 결정한다.

---

## 9.4 `food_concept_review_hold_v1.parquet`

자동/수동 판정을 하지 못한 항목.

예:

```text
source path
hold_reason
candidate interpretations
source anomaly
required evidence
review_status
```

---

# 10. 기존 seed와의 비교

`food_concept_seed_v1.parquet`은 삭제하지 않는다.

새 구조와 기존 구조를 비교하는 리포트를 만든다.

파일 예:

```text
food_concept_seed_comparison_v1.md
```

최소 포함 내용:

- 기존 seed 총 개수
- 새 curated concept 총 개수
- middle → representative로 흡수된 개수
- promoted middle 개수
- HOLD 개수
- source anomaly 개수
- 기존 동일 display name collision이 새 구조에서 어떻게 처리되었는지
- 대표 사례

반드시 다음 사례를 포함한다.

```text
재래
고구마
옥수수
조선무
톳
소면
중면
양파
마늘
```

---

# 11. Product Variant 매칭 재생성

새 Food Concept을 만든 뒤 `variant_food_mapping_candidates_v1.parquet`을 바로 덮어쓰지 않는다.

새 파일을 만든다.

```text
variant_food_mapping_candidates_v2.parquet
```

매칭 순서:

```text
1. Product Route 확인
2. 상품명에서 식품 identity 후보 검색
3. Product Route와 K-FIND large category / representative branch compatibility 확인
4. 명시적 형태·부위·가공 표현 확인
5. representative concept 후보 생성
6. promoted middle concept 후보 생성
7. conflict 제거
8. unique candidate 여부 확인
```

---

# 12. 자동 승인 조건

아래를 모두 만족하는 경우에만 `AUTO_ACCEPT`를 허용한다.

```text
candidate_count == 1
AND route_compatible == true
AND source_anomaly_flag == false
AND explicit_qualifier_conflict == false
AND concept_status == APPROVED
```

`candidate_rank = 1`이라는 이유만으로 승인하면 안 된다.

---

# 13. 반드시 Ambiguous/Hold로 남길 조건

다음 중 하나라도 해당하면 자동 승인하지 않는다.

```text
동일 상품명 표현이 서로 다른 representative branch에 부합
동일 이름이 서로 다른 parent에서 다른 의미를 가짐
상품에 명시된 part/form과 후보가 충돌
Product Route가 불확실
source anomaly
middle_role이 미검수
식품과 Ingredient 경계가 불명확
완성식·밀키트·복합소스 등 Product-only가 더 적절함
```

상태 값:

```text
AMBIGUOUS
UNMAPPED
HOLD_SOURCE_ANOMALY
HOLD_NEEDS_REVIEW
PRODUCT_ONLY
INGREDIENT_ONLY
```

을 구분한다.

---

# 14. 반드시 확인할 예시

아래 사례를 regression test처럼 사용한다.

## 14.1 `재래식 된장`

기대:

```text
Food Concept = 된장
style = 재래
```

`간장 > 재래` 후보가 남으면 안 된다.

---

## 14.2 `신선 고구마`

기대:

```text
Food Concept = 고구마
```

고구마 품종 middle은 facet 후보일 수 있다.

다음은 제거:

```text
전분 > 고구마
당면 > 고구마
```

---

## 14.3 `고구마 전분`

기대:

```text
Food Concept = 전분 > 고구마
display = 고구마 전분
concept_level = PROMOTED_MIDDLE
```

원물 `고구마`와 동일 Concept으로 처리하지 않는다.

---

## 14.4 `옥수수 전분`

기대:

```text
Food Concept = 전분 > 옥수수
```

원물 옥수수 branch 제거.

---

## 14.5 `조선무 잎`

기대:

```text
Food Concept = 무청 계열
```

필요 시 `조선무`를 variety/source subtype facet으로 보존.

`무 > 조선무` root 후보는 제거.

---

## 14.6 `소면`

`국수 > 소면`이 식품 subtype임을 확인한다.

기존 fallback 또는 다른 branch와 충돌할 경우 source path를 비교한다.

source만으로 결정 불가능하면 억지로 tie-break하지 말고 `AMBIGUOUS`.

---

# 15. Ingredient 경로

`원재료명.csv`에서 추출된 문자열은 별도의 Ingredient pipeline에 둔다.

최소 구조:

```text
product_ingredient_mention

- product_id
- raw_ingredient_text
- normalized_text
- position
- parser_version
```

그리고:

```text
ingredient_entity
ingredient_alias
ingredient_food_relation
```

을 별도로 설계한다.

관계 예:

```text
SAME_FOOD
DERIVED_FORM_OF
INGREDIENT_OF
COMPOUND_OF
NO_FOOD_LINK
HOLD
```

예:

```text
양파
→ SAME_FOOD → Food Concept 양파

양파가루
→ Food Concept 양파가루가 공식 source에 존재하면 해당 Concept 연결
→ 그렇지 않으면 DERIVED_FORM_OF 양파 후보
→ 자동 SAME_FOOD 금지

고구마전분
→ Food Concept 고구마 전분과 연결 가능

육수
→ compound ingredient
→ 기본적으로 Food Concept 자동 연결 금지
```

---

# 16. PoC 범위

전체 K-FIND taxonomy를 완성하려고 하지 않는다.

첫 단계에서는 실제 컬리 Product Variant 매칭에 등장하는 source node를 우선한다.

목표 검수량:

```text
약 100~200개 대표식품-middle 관계
```

우선순위:

1. 농산 원물
2. 레시피에서 자주 쓰는 기본 조리재료
3. 전분·면·장류·유지류처럼 원물과 혼동하기 쉬운 가공재료
4. 축산·수산 중 부위/상태가 명시적인 항목
5. 기존 매칭에서 collision 또는 tie가 발생한 항목

첫 PoC에서는 다음을 억지로 Food Concept에 넣지 않는다.

```text
완성 즉석식
밀키트
복합 소스
복합 조미제품
옵션이 분리되지 않은 세트
비식품
source anomaly
상품 정보만으로 식품 identity가 불확실한 항목
```

---

# 17. 평가 기준

PoC의 목표는 최대 매핑률이 아니다.

아래 지표를 우선한다.

```text
precision
ambiguous detection accuracy
unmapped / product-only 판정 정확도
source reproducibility
human reviewability
```

나쁜 목표:

```text
150개 상품 중 145개를 어떤 Concept에든 연결
```

좋은 목표:

```text
연결 가능한 상품은 정확히 연결하고,
근거가 부족하거나 위험한 상품은 정확히 보류
```

---

# 18. 골드셋

약 100~200개 Product Variant를 사람이 검수할 수 있다는 전제로 골드셋을 만든다.

각 항목에 최소 다음을 기록한다.

```text
product_variant_id
product_name

expected_route

expected_food_concept
expected_source_path

expected_facets

expected_status
# MATCH
# AMBIGUOUS
# UNMAPPED
# PRODUCT_ONLY
# INGREDIENT_ONLY

review_reason
reviewer
```

가능하면 의도적으로 hard negative를 포함한다.

예:

```text
신선 옥수수
옥수수 전분
옥수수면
옥수수 함유 소스
```

처럼 이름이 비슷하지만 정답 route가 다른 상품을 함께 넣는다.

---

# 19. 구현 순서

반드시 아래 순서대로 진행한다.

## Phase 1. 원천 profiling

1. K-FIND 계층별 cardinality 확인
2. representative → middle 관계 집계
3. middle name collision 확인
4. representative code collision 확인
5. source code duplicate 확인
6. large category별 계층 패턴 확인

산출물을 먼저 저장한다.

---

## Phase 2. Middle Role 판정

컬리 상품 후보에 실제 등장하는 관계부터 100~200개 선정.

각 관계에:

```text
middle_role
concept_action
facet_type
review_basis
```

를 부여한다.

LLM은 판정 후보와 설명을 제안할 수 있으나 자동 승인하지 않는다.

---

## Phase 3. Curated Food Concept 생성

승인된 rule에 따라:

```text
Representative Concept
Promoted Middle Concept
```

만 생성한다.

---

## Phase 4. Observation 연결

3,704개 raw observation을 Food Concept에 연결한다.

small category와 detail state를 selector로 보존한다.

---

## Phase 5. 기존 Product Variant 후보 재평가

기존 v1과 새 v2 결과를 비교한다.

특히:

```text
single candidate
tie
unmapped
wrong-parent collision
source anomaly
```

변화를 집계한다.

---

## Phase 6. 골드셋 평가

사람이 검수한 100~200건에서:

```text
precision
coverage
ambiguous precision
unmapped precision
```

을 계산한다.

coverage보다 precision을 우선 해석한다.

---

# 20. LLM 사용 제한

LLM을 사용할 수 있는 영역:

- middle role 판정 후보 제안
- 상품명에서 qualifier 후보 추출
- 사람이 검수할 설명 생성
- anomaly 후보 설명

LLM이 해서는 안 되는 영역:

- K-FIND에 없는 식품 코드를 생성
- source path를 임의 수정
- 동일 이름을 근거 없이 병합
- 영양값 선택
- 자동 승인
- HOLD를 강제로 하나의 Concept에 배정
- Ingredient 문자열을 신선 Food Concept에 자동 연결

모든 LLM 판정 결과에는:

```text
model
prompt_version
rule_version
status = PROPOSED
```

를 기록하고, 사람이 승인하기 전에는 curated master에 반영하지 않는다.

---

# 21. 완료 조건

이번 작업은 아래가 충족되면 1차 완료로 본다.

- [ ] K-FIND raw 파일이 변경되지 않았다.
- [ ] middle category가 일괄 Food Concept으로 생성되지 않는다.
- [ ] representative anchor + promoted middle 구조가 구현되었다.
- [ ] `middle_role` 판정표가 존재한다.
- [ ] variety/origin/production/style 등이 facet으로 분리되었다.
- [ ] small category와 detail state가 Observation selector로 분리되었다.
- [ ] source anomaly가 별도 HOLD 경로로 격리되었다.
- [ ] Food Concept identity가 source code/path로 재현 가능하다.
- [ ] 기존 seed와 새 curated concept 비교 리포트가 생성되었다.
- [ ] Product Variant candidate v2가 별도 파일로 생성되었다.
- [ ] `재래`, `고구마`, `옥수수`, `조선무`, `소면`, `양파` 사례가 회귀 테스트에 포함되었다.
- [ ] 100~200건 골드셋 기준 평가 결과가 존재한다.
- [ ] 사람이 보류된 항목과 판정 근거를 직접 확인할 수 있다.

---

# 22. 최종적으로 만들고자 하는 구조

```text
K-FIND Raw Observation
        │
        ├─────────────── 그대로 보존
        │
        ▼
Source Taxonomy / Middle Role Review
        │
        ├─ IDENTITY_SUBTYPE ───────┐
        ├─ COMPOSITE_IDENTITY ─────┤
        │                           ▼
        │                    Food Concept
        │                           │
        ├─ VARIETY ────────────────┤
        ├─ ORIGIN ─────────────────┤ facet
        ├─ PRODUCTION_METHOD ──────┤
        ├─ STYLE ──────────────────┤
        │                           │
        └─ HOLD                     │
                                    ▼
                              Food Observation
                              part / form / state
                              nutrition values

Product Variant
        │
        ├──── product_food_link ───────> Food Concept
        │
        └──── ingredient mention ──────> Ingredient Entity
                                             │
                                             └─ 검증된 relation만 Food Concept과 연결
```

핵심 원칙은 다음 한 문장으로 유지한다.

> **대표식품은 기본 Food Concept anchor이고, 중분류는 먼저 대표식품과의 의미 관계를 판정한다. 중분류가 실제 식품 정체성을 바꾸는 `IDENTITY_SUBTYPE` 또는 `COMPOSITE_IDENTITY`인 경우에만 별도 Food Concept으로 승격하며, 나머지는 facet 또는 HOLD로 처리한다.**
