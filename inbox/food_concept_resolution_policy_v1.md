# Food Concept Resolution Policy v1.0

## 1. 문서 목적

이 문서는 컬리 Product Variant를 K-FIND 및 향후 연결할 공식·공개 식품 데이터와 일관되게 연결하기 위한 **Food Concept 결정 정책**을 정의한다.

핵심 목적은 다음 질문에 재현 가능하게 답하는 것이다.

> **왜 어떤 식품은 K-FIND의 대표식품을 Food Concept으로 사용하고, 어떤 식품은 중분류를 사용하며, 어떤 식품은 대표식품과 중분류를 결합하는가?**

본 정책은 개별 식품을 보고 사후적으로 임의 판단하지 않는다.

K-FIND의 실제 계층 구조를 관찰한 결과, `representative_food`, `middle_category`, `small_category`, `detail_state`가 모든 식품군에서 동일한 의미의 계층으로 사용되지 않는다는 점을 전제로 한다.

따라서 **하위 분류가 식품 identity에서 어떤 역할을 하는지 먼저 판정하고, 동일한 의미 패턴에는 동일한 Resolution Policy를 적용한다.**

---

# 2. 적용 범위

본 정책은 다음 연결에 사용되는 Food Concept을 생성하거나 선택할 때 적용한다.

- Product Variant → Food Concept
- Food Concept → 레시피
- Food Concept → 보관 정보
- Food Concept → 영양 관측
- Food Concept → 폐기·분리배출 정보
- Ingredient Entity → Food Concept crosswalk

본 정책은 다음을 직접 정의하지 않는다.

- 컬리 상품 taxonomy 전체
- 원재료명 parsing 방식
- 영양 수치 계산 방식
- 추천 ranking
- LLM 응답 생성 방식

---

# 3. 현재 판단의 출발점

현재 검토 대상 K-FIND 원천에는 약 3,704개의 식품 영양 관측이 있으며, 대표식품·중분류·소분류·상태가 함께 존재한다.

기존 실험에서는 다음 방식으로 Food Concept seed를 구성했다.

```text
중분류가 있으면 → middle_category 사용
중분류가 없으면 → representative_food fallback
```

그 결과 대략 다음 구조가 만들어졌다.

```text
중분류 기반 후보 약 997개
+
대표식품 fallback 약 446개
```

그러나 실제 원천을 검토하면 `middle_category`에는 다음 의미가 혼재한다.

```text
실제 독립 식재료
품종
원산지
재배조건
스타일
등급
주원료
기타 세부 속성
```

예:

```text
호박 > 애호박
→ 애호박은 독립 식재료

고구마 > 베니하루까
→ 베니하루까는 고구마 품종

시금치 > 하우스
→ 하우스는 재배 방식

된장 > 재래
→ 재래는 스타일

전분 > 옥수수
→ 옥수수는 '옥수수 전분'을 구성하는 원료
```

따라서 특정 K-FIND 컬럼 하나를 일괄 Food Concept으로 사용하는 방식을 폐기한다.

---

# 4. 핵심 원칙

## 4.1 Food Concept은 “공통 연결 identity”다

Food Concept은 상품 이름 자체도 아니고, 개별 영양 관측 row도 아니다.

서비스에서 다음 데이터를 공통으로 연결할 수 있을 정도로 안정적인 식품 identity를 뜻한다.

예:

```text
Product Variant: 친환경 애호박 1개
Food Concept: 애호박
Attribute: 친환경, 1개
Observation: 애호박 / 생것 / 특정 source_food_code
```

---

## 4.2 이름이 아니라 source path가 identity다

다음과 같은 판단은 금지한다.

```text
middle_category_name == "고구마"
→ Food Concept = 고구마
```

왜냐하면 K-FIND에는 다음과 같이 동일 문자열이 다른 의미로 나타날 수 있기 때문이다.

```text
대표식품 = 고구마

전분 > 고구마
→ 고구마 전분

당면 > 고구마
→ 고구마 기반 당면
```

따라서 Concept identity는 최소한 다음 source context로 재현 가능해야 한다.

```text
source_dataset
large_category
representative_food_code
middle_category_code (필요 시)
source path
```

---

## 4.3 Food Concept과 Observation을 분리한다

다음은 같은 Food Concept 아래의 Observation으로 본다.

```text
애호박 / 생것
애호박 / 데친것
애호박 / 말린것
```

구조:

```text
Food Concept = 애호박
    │
    ├─ Observation: 생것
    ├─ Observation: 데친것
    └─ Observation: 말린것
```

`detail_state`가 다르다는 이유만으로 Food Concept을 새로 만들지 않는다.

---

## 4.4 Food Concept과 Ingredient를 분리한다

상품 원재료 표시 문자열은 Food Concept과 동일한 entity가 아니다.

```text
Product Variant
 ├─ Product Food Concept Link
 └─ Product Ingredient Mention
       └─ Ingredient Entity
```

예:

```text
양파
→ Ingredient Entity
→ 검증 후 Food Concept 양파와 SAME_FOOD 가능

양파가루
→ Ingredient Entity
→ 신선 양파와 자동 SAME_FOOD 금지
```

---

# 5. Resolution Policy 요약

| Policy | 중분류/하위분류의 의미 | Food Concept 기준 | 대표 사례 |
|---|---|---|---|
| `R1_REPRESENTATIVE` | 품종·원산지·재배조건·등급·스타일 등 | **대표식품** | 고구마, 시금치, 된장 |
| `R2_MIDDLE_IDENTITY` | 실제 독립 식재료 종류 | **중분류 승격** | 호박→애호박, 국수→소면 |
| `R3_COMPOSITE` | parent와 child를 합쳐야 실제 식품이 됨 | **대표식품 + 중분류** | 전분→옥수수 |
| `R4_REP_WITH_PART` | 식품은 동일하고 부위·형태가 중요 | **대표식품**, 하위값 selector | 소고기→등심 |
| `R5_SOURCE_BRANCH` | 원천에서 이미 다른 식품 branch로 분리 | **각 source branch 유지** | 양파 / 양파가루 |
| `R6_HOLD` | 구조 불명확·충돌·원천 이상 | **결정 보류** | 된장→보리 등 |
| `R7_PRODUCT_OR_INGREDIENT_ONLY` | Food Concept 대상이 아님 | **Food Concept 미생성** | 밀키트, 복합소스 |

---

# 6. R1 — `REPRESENTATIVE`

## 6.1 정의

대표식품이 이미 충분한 식품 identity이고, middle category가 같은 식품 내부의 세부 속성을 나타내는 유형이다.

이 경우 Food Concept은 대표식품으로 유지한다.

```text
Food Concept = representative_food
```

middle은 삭제하지 않고 facet으로 보존한다.

---

## 6.2 R1에 포함되는 Middle Role

### A. `VARIETY`

품종·계통·cultivar.

예:

```text
고구마
 ├─ 베니하루까
 ├─ 신자미
 ├─ 신율미
 └─ 기타 품종
```

처리:

```text
Food Concept = 고구마
variety = 베니하루까
```

또 다른 예:

```text
멥쌀 > 신동진
```

처리:

```text
Food Concept = 멥쌀
variety = 신동진
```

### 판단 이유

품종별 영양 차이는 Observation selector에 중요할 수 있으나, 레시피·보관·Food Care 상위 연결에서는 같은 식품 identity로 묶는 것이 유리하다.

---

### B. `ORIGIN`

원산지·산지.

예:

```text
수입산
중국산
국내산
```

처리:

```text
Food Concept = 대표식품
origin = middle
```

원산지만 다르다는 이유로 새로운 Food Concept을 만들지 않는다.

---

### C. `PRODUCTION_METHOD`

재배·생산 방식.

예:

```text
시금치 > 하우스
시금치 > 노지
```

처리:

```text
Food Concept = 시금치
production_method = 하우스
```

다른 예:

```text
재배
야생
```

역시 production facet으로 처리한다.

---

### D. `GRADE`

품질·등급.

처리:

```text
Food Concept = 대표식품
grade = source value
```

등급 차이가 영양 selector에 필요하면 Observation 선택 조건으로 사용한다.

---

### E. `BREED`

축종·품종에 해당하지만 Food Concept을 분리할 필요가 없는 경우.

처리:

```text
Food Concept = 대표식품
breed = source value
```

단, 실제 상품·레시피에서 독립 식품 identity로 쓰이는 수준이라면 R2 승격 여부를 별도 검토한다.

---

### F. `STYLE`

제조 스타일·전통 방식·유형.

대표 사례:

```text
된장 > 재래
간장 > 재래
```

처리:

```text
Food Concept = 된장
style = 재래
```

```text
Food Concept = 간장
style = 재래
```

금지:

```text
Food Concept = 재래
```

`재래`는 독립 식품명이 아니며 parent에 따라 의미가 달라진다.

---

## 6.3 R1 판정 질문

다음 질문에 모두 또는 대부분 YES이면 R1이다.

1. middle을 제거해도 “무엇을 먹는 식품인가”가 유지되는가?
2. sibling 간 차이가 품종·산지·생산방법·등급·스타일에 가까운가?
3. 레시피·보관 검색에서는 같은 식품으로 묶는 편이 자연스러운가?
4. middle은 영양 Observation을 더 정확히 선택하는 조건으로 활용할 수 있는가?

---

# 7. R2 — `MIDDLE_IDENTITY`

## 7.1 정의

대표식품이 상위 Food Family 역할을 하고, middle category가 실제 구매·조리에서 독립적으로 취급되는 식품 identity를 나타내는 유형이다.

이 경우 middle을 Food Concept으로 승격한다.

```text
Food Family = representative_food
Food Concept = middle_category
```

단, 실제 identity에는 반드시 representative + middle source path를 보존한다.

---

## 7.2 대표 사례 — 호박

```text
호박
 ├─ 애호박
 ├─ 단호박
 ├─ 늙은호박
 ├─ 국수호박
 ├─ 쥬키니
 └─ 기타 subtype
```

처리:

```text
Food Concept = 애호박
source path = 호박 > 애호박
```

```text
Food Concept = 단호박
source path = 호박 > 단호박
```

### 왜 R1이 아닌가?

애호박과 단호박을 단순 품종 차이로만 보면:

```text
Food Concept = 호박
```

하나로 합쳐진다.

하지만 실제 서비스에서는:

```text
애호박전
단호박죽
```

처럼 레시피 사용이 다르고, 상품 검색에서도 서로 다른 재료로 취급된다.

대표식품 `호박`만 남기면 Food Concept granularity가 너무 거칠어진다.

---

## 7.3 대표 사례 — 국수

```text
국수
 ├─ 소면
 ├─ 중면
 ├─ 우동
 ├─ 쫄면
 └─ 칼국수
```

처리:

```text
Food Concept = 소면
Food Concept = 중면
Food Concept = 우동
Food Concept = 쫄면
Food Concept = 칼국수
```

대표식품 `국수`는 상위 family로 유지할 수 있다.

---

## 7.4 R2 판정 질문

다음 조건을 중심으로 판정한다.

1. middle 이름 자체로 독립적인 식품을 지칭할 수 있는가?
2. sibling끼리 실제 구매·조리에서 다른 재료로 취급되는가?
3. representative만 유지하면 레시피·상품 검색 범위가 지나치게 넓어지는가?
4. middle을 제거하면 상품의 핵심 identity가 손실되는가?

YES이면 R2 후보로 본다.

---

# 8. R3 — `COMPOSITE`

## 8.1 정의

대표식품과 middle을 함께 봐야 실제 식품 identity가 성립하는 유형이다.

대표식품은 가공형태·제품군을 의미하고, middle은 주원료 또는 세부 구성요소를 의미하는 경우가 대표적이다.

```text
Food Concept = representative + middle
```

---

## 8.2 대표 사례 — 전분

```text
전분
 ├─ 감자
 ├─ 고구마
 ├─ 옥수수
 ├─ 밀
 └─ 쌀
```

`middle = 옥수수`를 그대로 Concept으로 만들면 신선 옥수수와 충돌한다.

따라서:

```text
전분 > 옥수수
→ Food Concept = 옥수수 전분
```

```text
전분 > 고구마
→ Food Concept = 고구마 전분
```

```text
전분 > 감자
→ Food Concept = 감자 전분
```

으로 처리한다.

---

## 8.3 대표 사례 — 당면

예:

```text
당면 > 고구마
```

여기에서 `고구마`는 원물 고구마 Food Concept을 의미하지 않는다.

source path를 고려하면:

```text
Food Concept = 고구마 당면
```

또는 K-FIND 원천 구조에 충실한 composite identity로 관리해야 한다.

---

## 8.4 R2와 R3의 차이

| 판단 | R2 | R3 |
|---|---|---|
| middle 단독으로 식품 identity 성립 | O | X |
| parent가 없어도 의미 유지 | 대체로 O | X |
| 예 | 애호박 | 옥수수 전분 |
| source path | 호박 > 애호박 | 전분 > 옥수수 |

판정 질문:

> **middle만 말해도 원래 식품을 정확히 지칭하는가?**

```text
애호박
→ YES
→ R2
```

```text
전분 > 옥수수에서 '옥수수'
→ NO
→ R3
```

---

## 8.5 Display Name 정책

R3에서 source path를 사람이 읽기 좋은 이름으로 바꿀 필요가 있으면 규칙 기반으로만 생성한다.

예:

```text
source:
representative = 전분
middle = 옥수수

derived display:
옥수수 전분
```

반드시 다음을 기록한다.

```text
display_name_source = DERIVED_FROM_SOURCE_PATH
display_name_rule = R3_MATERIAL_PLUS_PRODUCT_TYPE_V1
```

LLM이 자유롭게 이름을 생성하지 않는다.

---

# 9. R4 — `REP_WITH_PART`

## 9.1 정의

기본 식품 identity는 대표식품으로 유지하되, small category 또는 다른 하위 분류가 부위·가식부·형태를 나타내는 유형이다.

첫 PoC에서는 이 값을 별도 Food Concept으로 승격하지 않고 selector로 둔다.

```text
Food Concept = representative_food
part/form = lower category
```

---

## 9.2 축산물 사례

```text
Food Concept = 소고기

part = 등심
part = 안심
part = 갈비
part = 채끝
```

예:

```text
Product = 한우 등심
Food Concept = 소고기
breed = 한우
part = 등심
```

영양을 조회할 때는:

```text
Food Concept = 소고기
+ breed = 한우
+ part = 등심
+ state = 생것
```

등을 selector로 사용한다.

---

## 9.3 난류 사례

```text
Food Concept = 달걀
part = 난백
```

```text
Food Concept = 달걀
part = 난황
```

---

## 9.4 곡류 형태 사례

```text
Food Concept = 멥쌀
form = 백미
```

```text
Food Concept = 멥쌀
form = 현미
```

---

## 9.5 식물 가식부

다음과 같은 값은 기본적으로 part selector다.

```text
잎
줄기
뿌리
구근
```

단, 한국 식생활에서 완전히 별도 식재료 identity로 정착한 경우는 R2 승격을 검토한다.

예:

```text
무
무청
```

처럼 실제 상품·레시피에서 독립적인 식재료라면 대표 source path를 확인한 뒤 별도 Concept으로 둘 수 있다.

---

## 9.6 R4를 채택하는 이유

부위까지 모두 Concept으로 만들면:

```text
소고기
소고기 등심
소고기 갈비
소고기 안심
...
```

식으로 Concept 수가 급격히 증가한다.

첫 PoC에서는:

> **공통 식품 identity는 유지하고, 필요한 서비스에서 part/form selector로 정밀도를 확보한다.**

는 원칙을 사용한다.

추후 레시피나 상품 검색에서 부위 자체가 독립 identity로 반드시 필요하다는 근거가 생기면 R2 승격을 검토할 수 있다.

---

# 10. R5 — `SOURCE_BRANCH`

## 10.1 정의

표면 이름이 같거나 공통 어근을 갖더라도 K-FIND 원천에서 다른 대분류·대표식품 코드·source branch로 분리되어 있고, 실제 사용 identity도 다른 유형이다.

이 경우 문자열 normalization으로 병합하지 않는다.

```text
Food Concept = 각 source branch별 identity
```

---

## 10.2 대표 사례 — 양파와 양파가루

원천에서 다음과 같은 구조가 관찰될 수 있다.

```text
채소류
 └─ 양파
```

```text
조미료류
 └─ 양파 계열
      └─ 분말화한것
```

이 경우:

```text
Food Concept = 양파
```

와

```text
Food Concept = 양파가루 계열
```

을 분리한다.

금지:

```text
양파가루
→ normalized "양파"
→ Food Concept 양파
```

---

## 10.3 대표 사례 — 마늘

동일 원칙:

```text
신선 마늘
≠
마늘가루
```

source branch가 분리되어 있다면 별도 Concept으로 유지한다.

---

## 10.4 R5와 단순 상태 차이의 구분

### Observation으로 보는 경우

```text
애호박 / 생것
애호박 / 데친것
```

같은 source identity 아래의 상태 변화.

→ 같은 Food Concept

### 별도 Concept으로 보는 경우

```text
신선 양파 branch
조미료류 양파가루 branch
```

원천 자체가 별도의 food branch로 분리되고 실제 사용 정체성도 다름.

→ R5

즉:

> **같은 source identity 안의 상태 변화는 Observation,  
> 다른 source identity로 분리된 가공식품은 별도 Concept 후보다.**

---

# 11. R6 — `HOLD`

## 11.1 정의

현재 원천만으로 어느 Food Concept 정책을 적용해야 하는지 재현 가능하게 결정할 수 없는 경우다.

HOLD는 실패가 아니라 정상적인 정책 결과다.

---

## 11.2 HOLD 조건

다음 중 하나라도 해당하면 자동 Concept 생성을 중단한다.

- 대표식품 코드 collision
- source_food_code 중복이 의미적으로 설명되지 않음
- 동일 source path에서 서로 다른 식품 의미가 관찰됨
- representative-middle 관계 자체가 불명확
- source anomaly 가능성
- R1/R2/R3 중 둘 이상이 동률
- 현재 서비스 범위에서 판단 근거가 부족함

---

## 11.3 사례 — `된장 > 보리`

예를 들어 원천에:

```text
source_food_name_raw = 된장_ 보리
representative = 된장
middle = 보리
```

처럼 보이는 구조가 있다고 가정한다.

이때 상식적으로:

```text
보리된장
```

이라고 해석해 새 Concept을 만들지 않는다.

먼저 다음을 확인한다.

- 공식 원천에서 실제 분류 규칙인가
- 원천 오류인가
- 다른 행에서도 동일 패턴이 반복되는가
- 별도의 공식 설명이 있는가

확인 전:

```text
policy = R6_HOLD
hold_reason = SOURCE_SEMANTICS_UNVERIFIED
```

로 유지한다.

---

# 12. R7 — `PRODUCT_OR_INGREDIENT_ONLY`

## 12.1 정의

식품이라는 이유만으로 모든 Product를 Food Concept에 연결할 필요는 없다.

완성식·밀키트·복합소스처럼 하나의 canonical food identity보다 상품 자체의 구성과 Ingredient가 더 중요한 경우에는 Food Concept 연결을 생략한다.

---

## 12.2 대표 대상

```text
밀키트
완성 즉석식
복합 소스
복합 조미료
복합 육수
옵션이 섞인 세트 상품
판정 불가능한 복합식품
```

---

## 12.3 HOLD와의 차이

### R6 HOLD

```text
Food Concept이 있을 수도 있지만
현재 근거가 부족해 결정하지 못함
```

### R7 PRODUCT_OR_INGREDIENT_ONLY

```text
현재 서비스 모델에서는
애초에 Food Concept으로 만들지 않는 편이 더 적절함
```

즉 R7은 매핑 실패가 아니라 **의도적 비매핑**이다.

---

# 13. 식품군별 Default Policy

대분류만으로 Policy를 100% 강제하지 않는다.

하지만 신규 항목을 판단할 때 시작점이 되는 Default Policy는 다음처럼 둔다.

| 식품군/구조 | 기본 Policy | 주요 하위정보 | 예외 |
|---|---|---|---|
| 곡류 원물 | R1 | variety | 백미/현미 등 form은 R4 |
| 서류 원물 | R1 | variety | 전분 등 가공품은 R3/R5 |
| 일반 채소 | R1 시작 | variety, production | 독립 식재료 subtype이면 R2 |
| 호박류 | R2 우선 | subtype | 실제 품종형 middle은 R1 가능 |
| 과일 원물 | R1 우선 | variety, origin | 독립 식재료 subtype이면 R2 |
| 버섯류 | R1/R2 검토 | species/subtype | middle 의미 확인 |
| 육류 | R4 우선 | breed, grade, part | 독립 상품 identity 필요 시 R2 재검토 |
| 난류 | R4 | part | - |
| 어패류 | R2/R4 혼합 | species, part | species이면 R2, 부위면 R4 |
| 해조류 | R2 우선 검토 | species | 동일 이름 collision 주의 |
| 국수·면 종류 | R2 | noodle type | 원료 결합형이면 R3 |
| 전분류 | R3 | raw material | - |
| 당면 등 원료 기반 가공품 | R3 우선 | raw material | source 구조 확인 |
| 장류 | R1 | style | 제품 subtype이 실제 독립 identity이면 R2 검토 |
| 신선 향신채소 | R1/R2 | variety | 분말·조미료 branch는 R5 |
| 조미료·분말 파생품 | R5 우선 | source branch | 동일 branch 상태 변화는 Observation |
| 완성식·밀키트·복합소스 | R7 | Product/Ingredient | canonical food 필요 시 별도 검토 |
| source anomaly | R6 | - | 공식 검증 후 해제 |

---

# 14. 대표식품 내부에 여러 Role이 섞이는 경우

대표식품 하나에 Policy 하나를 강제하지 않는다.

예:

```text
시금치
 ├─ 하우스
 ├─ 노지
 ├─ 섬초
 └─ 포항초
```

가능한 판정:

```text
시금치 → 하우스
middle_role = PRODUCTION_METHOD
policy = R1

시금치 → 노지
middle_role = PRODUCTION_METHOD
policy = R1

시금치 → 섬초
middle_role = VARIETY 또는 IDENTITY_SUBTYPE 후보
→ 별도 검수

시금치 → 포항초
middle_role = VARIETY 또는 IDENTITY_SUBTYPE 후보
→ 별도 검수
```

따라서 구조는:

```text
Food Group Default Policy
        ↓
Representative Default Policy
        ↓
Representative-Middle Edge Role
        ↓
필요 시 Edge Override
```

로 운영한다.

---

# 15. Middle Role 표준값

각 representative-middle 관계에는 다음 semantic role 중 하나를 지정한다.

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

Policy mapping:

| Middle Role | Policy | 처리 |
|---|---|---|
| `IDENTITY_SUBTYPE` | R2 | middle 승격 |
| `COMPOSITE_IDENTITY` | R3 | representative+middle |
| `VARIETY` | R1 | facet |
| `ORIGIN` | R1 | facet |
| `PRODUCTION_METHOD` | R1 | facet |
| `GRADE` | R1 | facet |
| `BREED` | R1 | facet |
| `STYLE` | R1 | facet |
| `OTHER_ATTRIBUTE` | R1 또는 검수 | facet |
| 부위/형태 | R4 | selector |
| 별도 source branch | R5 | branch 유지 |
| `HOLD` | R6 | 미생성 |

---

# 16. 정책 결정 순서

신규 K-FIND path가 들어오면 다음 순서로 판정한다.

## STEP 1. Source anomaly 확인

```text
원천 code/path가 비정상인가?
```

YES:

```text
R6_HOLD
```

---

## STEP 2. Food Concept 대상 여부

```text
완성식·밀키트·복합소스처럼
Product/Ingredient 중심으로 처리하는 편이 적절한가?
```

YES:

```text
R7_PRODUCT_OR_INGREDIENT_ONLY
```

---

## STEP 3. 별도 source branch 여부

```text
이름은 비슷하지만 공식 source branch가 이미 별도로 존재하는가?
```

YES:

```text
R5_SOURCE_BRANCH
```

---

## STEP 4. Parent가 반드시 필요한가?

```text
middle 단독 이름만으로는 원래 식품의 의미가 성립하지 않는가?
```

YES:

```text
R3_COMPOSITE
```

대표 사례:

```text
전분 > 옥수수
```

---

## STEP 5. Middle이 독립 식재료인가?

```text
middle이 실제 독립 식품명이고
대표식품만 남기면 핵심 식품 identity가 사라지는가?
```

YES:

```text
R2_MIDDLE_IDENTITY
```

---

## STEP 6. 차이가 부위·형태인가?

YES:

```text
R4_REP_WITH_PART
```

---

## STEP 7. 품종·산지·재배조건·등급·스타일인가?

YES:

```text
R1_REPRESENTATIVE
```

---

## STEP 8. 그래도 결정 불가

```text
R6_HOLD
```

---

# 17. 상세 예시 판정표

| 입력 또는 Source Path | Policy | Food Concept | Facet / Selector | 비고 |
|---|---|---|---|---|
| 고구마 > 베니하루까 | R1 | 고구마 | variety=베니하루까 | 품종 |
| 고구마 > 신자미 | R1 | 고구마 | variety=신자미 | 품종 |
| 멥쌀 > 신동진 | R1 | 멥쌀 | variety=신동진 | 품종 |
| 시금치 > 하우스 | R1 | 시금치 | production=하우스 | 재배방식 |
| 시금치 > 노지 | R1 | 시금치 | production=노지 | 재배방식 |
| 된장 > 재래 | R1 | 된장 | style=재래 | 독립 Concept `재래` 금지 |
| 간장 > 재래 | R1 | 간장 | style=재래 | 동일 middle name collision |
| 호박 > 애호박 | R2 | 애호박 | - | 호박은 family |
| 호박 > 단호박 | R2 | 단호박 | - | 독립 식재료 |
| 호박 > 늙은호박 | R2 | 늙은호박 | - | 독립 식재료 |
| 국수 > 소면 | R2 | 소면 | - | 독립 면 종류 |
| 국수 > 중면 | R2 | 중면 | - | 독립 면 종류 |
| 국수 > 우동 | R2 | 우동 | - | 독립 면 종류 |
| 전분 > 옥수수 | R3 | 옥수수 전분 | - | 옥수수 원물과 분리 |
| 전분 > 고구마 | R3 | 고구마 전분 | - | 고구마 원물과 분리 |
| 전분 > 감자 | R3 | 감자 전분 | - | 감자 원물과 분리 |
| 당면 > 고구마 | R3 후보 | 고구마 당면 계열 | - | source 구조 최종 확인 |
| 소고기 + 등심 | R4 | 소고기 | part=등심 | PoC selector |
| 소고기 + 갈비 | R4 | 소고기 | part=갈비 | PoC selector |
| 달걀 + 난황 | R4 | 달걀 | part=난황 | 구성부분 |
| 달걀 + 난백 | R4 | 달걀 | part=난백 | 구성부분 |
| 멥쌀 + 현미 | R4 | 멥쌀 | form=현미 | 형태 |
| 채소류 양파 | R5 기준 branch A | 양파 | state selector | 신선 원물 |
| 조미료류 양파가루 branch | R5 기준 branch B | 양파가루 계열 | - | 신선 양파와 병합 금지 |
| 채소류 마늘 | R5 기준 branch A | 마늘 | state selector | 원물 |
| 조미료류 마늘가루 branch | R5 기준 branch B | 마늘가루 계열 | - | 원물과 병합 금지 |
| 무 > 조선무 | R1 또는 source-specific | 무 | variety/type=조선무 후보 | 무청 branch와 분리 |
| 무청 > 조선무 | R2/R1 edge 검토 | 무청 | source subtype=조선무 | `조선무` 이름만으로 병합 금지 |
| 된장 > 보리 등 의미 불명 | R6 | 미생성 | - | 공식 검증 전 HOLD |
| 밀키트 | R7 | 미생성 | Product/Ingredient | 의도적 비매핑 |
| 복합 육수 | R7 | 미생성 | Ingredient Entity | 필요 시 구성 원재료 연결 |

---

# 18. 상품 예시

## 18.1 `친환경 애호박 1개`

```text
Product Variant = 친환경 애호박 1개
Food Concept = 애호박
Policy = R2
Product attributes:
- 친환경
- 1개
```

영양 선택 시:

```text
Food Concept = 애호박
state = 생것
→ 적절한 K-FIND Observation
```

---

## 18.2 `베니하루까 고구마`

```text
Product Variant = 베니하루까 고구마
Food Concept = 고구마
Policy = R1
variety = 베니하루까
```

---

## 18.3 `옥수수 전분`

```text
Product Variant = 옥수수 전분
source path = 전분 > 옥수수
Policy = R3
Food Concept = 옥수수 전분
```

금지:

```text
Food Concept = 옥수수
```

---

## 18.4 `재래식 된장`

```text
Food Concept = 된장
Policy = R1
style = 재래
```

`간장 > 재래` branch는 상품 type과 충돌하므로 제거한다.

---

## 18.5 `조선무 잎`

상품 표현에 `잎`이 명시되어 있다면 root branch보다 leaf branch를 우선한다.

```text
Food Concept = 무청
part/source subtype = 조선무 계열
```

단, K-FIND source path가 명확하지 않으면 HOLD 가능.

---

## 18.6 `양파가루`

```text
Product = 양파가루
```

처리 우선순위:

1. K-FIND 내 별도 조미료/분말 source branch 존재 확인
2. 존재 시 R5로 별도 Food Concept
3. 없으면 Ingredient Entity로 유지
4. 신선 양파와 자동 SAME_FOOD 금지

---

# 19. Product Ingredient 정책

상품 원재료 표시:

```text
상품 = 갓김치

원재료:
고춧가루
마늘
양파
갓
액젓
육수
...
```

이 경우:

```text
Product Food Concept
→ 김치 관련 Product/Food 판단

Ingredient Mention
→ 고춧가루
→ 마늘
→ 양파
→ 갓
→ 액젓
→ 육수
```

Ingredient 문자열이 존재한다는 이유만으로 상품 자체를 해당 Food Concept에 연결하지 않는다.

---

# 20. 자동 승인 조건

Food Concept 자동 연결은 아래 조건을 모두 만족할 때만 허용한다.

```text
candidate_count == 1
AND policy_resolved == true
AND source_anomaly_flag == false
AND explicit_part_form_conflict == false
AND product_route_compatible == true
AND concept_status == APPROVED
```

다음은 승인 근거가 아니다.

```text
candidate_rank == 1
name similarity가 가장 높음
LLM confidence가 높음
```

---

# 21. 보류 조건

다음 중 하나라도 해당하면 자동 승인하지 않는다.

```text
동일 이름이 서로 다른 parent에서 다른 의미
대표식품 코드 collision
source code duplicate 의미 불명
R1/R2/R3 판정 동률
상품에 명시된 부위/형태와 후보 충돌
Food/Ingredient 경계 불명확
source anomaly
policy 미검수
```

상태:

```text
AMBIGUOUS
UNMAPPED
HOLD_SOURCE_ANOMALY
HOLD_NEEDS_REVIEW
PRODUCT_ONLY
INGREDIENT_ONLY
```

---

# 22. Policy Assignment 데이터 구조

실제 K-FIND 적용 결과에는 최소 다음을 기록한다.

```text
large_category_code
large_category_name

representative_food_code
representative_food_name_raw

middle_category_code
middle_category_name

default_policy
middle_role
resolved_policy

concept_action
# REPRESENTATIVE
# PROMOTE_MIDDLE
# COMPOSITE
# SOURCE_BRANCH
# FACET
# HOLD
# NO_FOOD_CONCEPT

facet_type

source_row_count
example_source_food_names

source_anomaly_flag

review_status
review_basis
reviewer
reviewed_at
policy_version
```

---

# 23. 정책 버전 관리

본 정책은 원천 데이터와 서비스 요구가 추가되면 변경될 수 있다.

따라서 모든 판정 결과에는:

```text
policy_version
```

을 기록한다.

현재 버전:

```text
Food Concept Resolution Policy v1.0
```

정책 변경 시 기존 결과를 덮어쓰지 않고 변경 이유를 기록한다.

예:

```text
v1.0
소고기 부위 → R4 selector

v1.1
레시피 성능 검토 후 일부 부위를 R2 승격
```

변경 시 반드시:

```text
변경된 Policy
영향받는 Food Concept
변경 이유
영향받는 Product mapping 수
```

를 기록한다.

---

# 24. 정책이 해결하려는 대표 실패 사례

## 실패 1. 동일 문자열 병합

```text
전분 > 고구마
대표식품 = 고구마
```

둘을 이름만 보고 병합.

### 방지

```text
R1 vs R3
source path 기반 identity
```

---

## 실패 2. 속성을 Food Concept으로 생성

```text
Food Concept = 하우스
Food Concept = 재래
Food Concept = 수입산
```

### 방지

```text
R1
facet 처리
```

---

## 실패 3. 과도한 Concept 세분화

```text
애호박 생것
애호박 데친것
애호박 말린것
```

각각 Concept 생성.

### 방지

```text
Food Concept = 애호박
state = Observation selector
```

---

## 실패 4. 과도한 Concept 통합

```text
애호박
단호박
늙은호박
→ 모두 Food Concept = 호박
```

### 방지

```text
R2
middle identity 승격
```

---

## 실패 5. Ingredient와 Food 혼동

```text
김치 RAWMTRL_NM에 양파 존재
→ 김치 Product를 Food Concept 양파에 연결
```

### 방지

```text
Product Food Link
≠
Ingredient Mention
```

---

# 25. 팀 설명용 핵심 답변

## Q1. 왜 K-FIND 중분류를 그대로 Food Concept으로 쓰지 않았나?

K-FIND 중분류에는 실제 식품 subtype뿐 아니라 품종, 원산지, 재배조건, 스타일, 원료 등이 함께 들어 있다.

따라서 중분류라는 계층 위치 자체만으로 식품 identity라고 판단할 수 없다.

---

## Q2. 왜 고구마는 대표식품이고 애호박은 중분류인가?

고구마의 중분류는 베니하루까, 신자미처럼 주로 같은 식품 내부의 품종 차이를 나타내므로 대표식품 `고구마`를 identity로 유지한다.

반면 `호박 > 애호박`, `호박 > 단호박`은 실제 구매와 조리에서 서로 다른 식재료이기 때문에 middle을 별도 Food Concept으로 승격한다.

---

## Q3. 왜 옥수수 전분은 중분류 `옥수수`를 쓰지 않나?

`전분 > 옥수수`에서 옥수수는 원물 옥수수가 아니라 “옥수수로 만든 전분”의 원료를 나타낸다.

따라서 parent인 전분과 middle인 옥수수를 함께 사용해 `옥수수 전분`이라는 composite identity로 처리한다.

---

## Q4. 왜 소고기 등심은 애호박처럼 별도 Concept이 아닌가?

첫 PoC에서는 부위까지 모두 Concept으로 만들 경우 taxonomy가 지나치게 커진다고 판단했다.

따라서 기본 identity는 소고기로 유지하고 등심은 part selector로 관리한다.

추후 레시피·검색 품질에서 부위가 독립 Concept이어야 한다는 근거가 생기면 정책을 변경할 수 있다.

---

## Q5. 이것도 결국 사람이 임의로 정하는 것 아닌가?

개별 식품별로 임의 판단하는 대신, representative-middle 관계의 semantic role을 먼저 정의하고 동일 패턴에 동일 Resolution Policy를 적용한다.

또한 판정 근거가 부족한 항목은 강제로 분류하지 않고 HOLD로 남긴다.

---

# 26. 최종 정책 문장

> **K-FIND의 대표식품·중분류·소분류·상태는 모든 식품군에서 동일한 의미의 taxonomy level이 아니다. 따라서 특정 컬럼을 일괄 Food Concept으로 사용하지 않는다. 대표식품을 기본 anchor로 삼되, 하위 분류가 품종·원산지·재배조건·스타일이면 대표식품을 유지하고(R1), 실제 독립 식재료이면 중분류를 승격한다(R2). parent와 child를 함께 봐야 의미가 성립하면 composite identity를 생성하며(R3), 부위·형태는 selector로 유지한다(R4). 공식 원천이 별도 food branch로 분리한 가공 식품은 이름이 비슷하더라도 병합하지 않고(R5), 근거가 불충분하거나 원천 이상이 있으면 HOLD한다(R6). 완성식·밀키트·복합원재료처럼 하나의 Food Concept으로 만드는 것이 적절하지 않은 대상은 Product/Ingredient 경로로 유지한다(R7).**
