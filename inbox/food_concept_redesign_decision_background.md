# K-FIND 기반 Food Concept 기준 재설계 — 의사결정 배경 문서

## 1. 이 문서의 목적

이 문서는 Food Master / Food Concept 구조를 왜 현재 방식으로 재설계하게 되었는지를 팀원에게 설명하기 위한 의사결정 기록이다.

구현 방법이나 작업 절차를 정의하는 작업지시서가 아니라, 다음 질문에 답하는 것이 목적이다.

> **왜 기존의 `K-FIND 중분류 중심 Food Concept` 구조를 그대로 사용하지 않고,  
> `대표식품을 기본 anchor로 두되 중분류의 의미를 판정해 일부만 별도 Concept으로 승격하는 구조`로 변경했는가?**

이번 판단은 Food Concept을 최대한 많이 만드는 것이 목적이 아니라, 다음 서비스 연결에서 같은 식품을 잘못 묶거나 다른 식품을 하나로 합치는 문제를 줄이기 위한 것이다.

- 컬리 Product Variant → 식품 개념 연결
- 영양성분 관측값 선택
- 레시피 연결
- 보관 방법 연결
- 폐기·분리배출 정보 연결
- 상품 원재료 표시와 Ingredient 연결

---

# 2. 처음의 접근

초기에는 K-FIND의 계층 중 `middle_category`를 Food Concept의 기본 단위로 활용하는 방식을 검토했다.

현재 실험용 `food_concept_seed_v1.parquet`도 이 방향을 반영해 만들어졌다.

구조는 대략 다음과 같다.

```text
K-FIND 중분류가 존재함
→ middle_category를 Food Concept 후보로 사용

중분류가 사실상 없음
→ representative_food를 fallback으로 사용
```

그 결과 현재 seed에는 대략 다음 두 종류가 들어 있다.

```text
중분류 기반 후보 약 997개
+
대표식품 fallback 약 446개
```

이 방식은 처음에는 합리적으로 보였다.

대표식품보다 중분류가 더 구체적이기 때문에,

```text
호박
 └─ 애호박
```

처럼 상품과 연결할 때 `호박`보다 `애호박`이 더 적절한 Food Concept처럼 보였기 때문이다.

그러나 실제 K-FIND 원천 3,704개 관측을 다시 확인하면서 문제가 드러났다.

---

# 3. 실제 원천을 보면서 발견한 핵심 문제

## 3.1 `middle_category`는 하나의 의미를 갖는 계층이 아니었다

가장 중요한 발견은 K-FIND의 `middle_category`가 항상 “대표식품보다 한 단계 세분화된 식품명”을 의미하지 않는다는 점이다.

실제 데이터에서는 서로 다른 의미가 한 필드 안에 섞여 있다.

### 유형 A. 실제 별도 식품처럼 사용할 수 있는 중분류

```text
호박
 ├─ 애호박
 ├─ 단호박
 ├─ 늙은호박
 └─ 쥬키니
```

```text
국수
 ├─ 소면
 ├─ 우동
 ├─ 중면
 ├─ 쫄면
 └─ 칼국수
```

이 경우 `애호박`, `단호박`, `소면`, `우동`은 실제 상품·레시피·보관에서 서로 다른 식재료로 취급하는 것이 자연스럽다.

즉 이런 중분류는 Food Concept으로 승격할 가치가 있다.

---

### 유형 B. 품종인 중분류

반면 고구마 아래에는 다음과 같은 값이 존재한다.

```text
고구마
 ├─ 신율미
 ├─ 신자미
 ├─ 베니하루까
 ├─ 분질(밤) 고구마
 └─ 점질(호박) 고구마
```

이 값을 모두 별도 Food Concept으로 만들면 Food Master가 불필요하게 세분화된다.

예를 들어 서비스에서

```text
"고구마 보관법 알려줘"
"이 재료로 고구마 레시피 추천해줘"
```

라고 했을 때 베니하루까와 신율미를 완전히 다른 Food Concept으로 검색할 필요는 없다.

오히려

```text
Food Concept = 고구마
variety = 베니하루까
```

처럼 Food Concept과 품종 속성을 분리하는 것이 더 자연스럽다.

---

### 유형 C. 재배 방식이나 원산지인 중분류

시금치 등에서는 다음과 같은 값이 중분류에 들어 있다.

```text
시금치
 ├─ 노지
 └─ 하우스
```

또 다른 식품에는 다음과 같은 표현이 존재한다.

```text
재배
야생
수입산
토종
```

이 값들은 식품 identity가 아니라 생산·재배·원산지 속성에 가깝다.

따라서 이를 Food Concept으로 만들면,

```text
Food Concept = 하우스
Food Concept = 재배
Food Concept = 수입산
```

과 같은 의미 없는 Concept이 생성될 수 있다.

---

### 유형 D. parent와 결합해야 의미가 생기는 중분류

가장 중요한 충돌 사례 중 하나다.

예를 들어 K-FIND에는 다음과 같은 구조가 존재한다.

```text
전분
 ├─ 감자
 ├─ 고구마
 ├─ 옥수수
 └─ 밀
```

여기에서 중분류 이름 `옥수수`만 보면 신선 식품 옥수수와 동일한 이름이다.

하지만 실제 의미는

```text
전분 > 옥수수
= 옥수수 전분
```

이다.

마찬가지로

```text
당면 > 고구마
```

의 `고구마`도 신선 고구마가 아니라 고구마 계열 당면을 의미한다.

따라서 `middle_category_name`만 Food Concept 이름으로 사용하면 전혀 다른 식품이 같은 이름을 갖게 된다.

---

# 4. 이름만으로 Food Concept을 만들면 생기는 문제

실제 seed를 분석하면서 같은 중분류 표시명이 여러 source path에서 반복되는 사례가 확인되었다.

대표적으로 다음과 같다.

```text
재래
고구마
조선무
톳
겉보리
쌀보리
신동진
```

예를 들어 `재래`는 다음 두 path에 모두 나타날 수 있다.

```text
간장 > 재래
된장 > 재래
```

따라서

```text
Food Concept = 재래
```

라는 Concept은 의미가 없다.

정확한 의미는 각각

```text
Food Concept = 간장
style = 재래
```

```text
Food Concept = 된장
style = 재래
```

에 가깝다.

---

`고구마`도 마찬가지다.

K-FIND 안에서 `고구마`라는 문자열은 상황에 따라 다음처럼 다른 의미를 가질 수 있다.

```text
신선 고구마
전분 > 고구마
당면 > 고구마
```

따라서 `source_name = 고구마`만으로 상품을 연결하면,

```text
신선 고구마 상품
→ 고구마 전분
```

또는

```text
고구마 전분 상품
→ 신선 고구마
```

로 잘못 연결될 수 있다.

이 경우 단순 상품 검색 오류에서 끝나는 것이 아니라 이후 서비스 전체에 잘못된 정보가 전달될 수 있다.

```text
잘못된 Food Concept
→ 잘못된 영양 Observation
→ 잘못된 보관 정보
→ 잘못된 레시피
```

즉 Food Concept의 identity 문제는 이후 모든 RAG 연결의 기반 문제다.

---

# 5. 대표식품만 사용하면 해결되는가?

중분류 문제가 확인된 뒤 반대 방향도 검토했다.

```text
Food Concept = representative_food
```

로 모두 통일하는 방식이다.

이 방식은 단순하고 이름 충돌도 줄어든다.

하지만 너무 거칠다는 문제가 있다.

예를 들어:

```text
대표식품 = 호박
```

만 사용하면 다음 상품이 모두 같은 Food Concept이 된다.

```text
애호박
단호박
늙은호박
쥬키니
```

레시피 관점에서

```text
애호박전
단호박죽
```

의 재료는 서로 교환 가능한 동일 식품이라고 보기 어렵다.

국수도 마찬가지다.

```text
소면
우동
쫄면
칼국수
```

를 모두 `국수` 하나로만 묶으면 레시피 연결과 상품 검색의 정밀도가 너무 떨어진다.

따라서 대표식품만 사용하는 방식 역시 채택하기 어렵다.

---

# 6. Observation 단위 자체를 Food Concept으로 사용하는 방식도 검토

반대 극단으로 K-FIND의 개별 `source_food_code` 또는

```text
대표식품
+ 중분류
+ 소분류
+ 상태
```

전체를 Food Concept으로 사용하는 방법도 생각할 수 있다.

예를 들어:

```text
애호박 / 생것
애호박 / 데친것
애호박 / 말린것
```

을 각각 다른 Food Concept으로 만드는 방식이다.

이 방법은 영양성분 연결에는 매우 정확하다.

하지만 레시피·보관·상품 매칭에서는 과도하게 세분화된다.

사용자가

```text
"애호박으로 만들 수 있는 요리"
```

를 검색할 때 `생것`, `데친것`, `말린것`을 각각 별개의 식품 identity로 취급할 필요는 없다.

따라서 다음 두 층위를 분리해야 한다는 결론에 도달했다.

```text
Food Concept
= 식품의 비교적 안정적인 identity

Food Observation
= 특정 부위·형태·상태의 영양 관측
```

예:

```text
Food Concept = 애호박

Observation
├─ 애호박 / 생것
├─ 애호박 / 데친것
└─ 애호박 / 말린것
```

---

# 7. Small Category와 Detail State도 같은 이유로 분리

K-FIND의 소분류에는 다음과 같은 값이 들어 있다.

```text
잎
줄기
뿌리
구근
살코기
등심
갈비
안심
난백
난황
백미
현미
```

이 정보는 매우 중요하다.

예를 들어:

```text
소고기 등심
소고기 갈비
```

는 영양·조리법에서 차이가 있다.

하지만 모든 부위를 독립 Food Concept으로 만들면 Concept 수가 급격히 증가한다.

따라서 첫 PoC에서는 다음 구조가 더 적절하다고 판단했다.

```text
Food Concept = 소고기
part = 등심
```

```text
Food Concept = 달걀
part = 난황
```

```text
Food Concept = 멥쌀
form = 현미
```

즉 small category는 기본적으로 `part/form selector` 역할을 한다.

---

상태도 마찬가지다.

```text
생것
삶은것
말린것
데친것
찐것
구운것
훈제
얼린것
```

등은 Food Concept이 아니라 Observation selector로 두는 것이 기본이다.

---

# 8. 단, "가공 상태"처럼 보여도 별도 식품인 경우가 있다

여기서 단순히

> “상태는 전부 속성이다”

라고 해도 문제가 생긴다.

대표 사례가 양파와 양파가루다.

원천을 보면 신선 양파와 조미료류 양파 가루는 서로 다른 K-FIND branch로 존재할 수 있다.

즉

```text
양파
```

와

```text
양파가루
```

를

```text
Food Concept = 양파
state = 분말
```

로 단순 통합하면 안 된다.

레시피에서 양파 1개와 양파가루 1스푼은 같은 식재료가 아니며 보관 방식과 사용량도 다르다.

이 관찰을 통해 다음 기준을 추가했다.

> **상태·가공으로 인해 상품의 사용 방식과 식품 identity 자체가 달라진 경우는 별도 Food Concept을 허용한다.**

예:

```text
양파 ≠ 양파가루
고구마 ≠ 고구마 전분
옥수수 ≠ 옥수수 전분
참깨 ≠ 참기름
```

다만 이 역시 이름만 보고 새 Concept을 만드는 것이 아니라, K-FIND source path와 공식 원천을 근거로 판단한다.

---

# 9. Product Ingredient와 Food Concept을 분리해야 하는 이유

`원재료명.csv`도 함께 검토했다.

이 파일은 상품에 실제 표시된 원재료 문자열을 보여준다.

예:

```text
상품 = 갓김치

원재료 표시:
고춧가루
생강
건홍고추
정제소금
젓갈
백설탕
마늘
찹쌀풀
양파
액젓
육수
갓
```

여기에서 `양파`라는 문자열이 등장했다고 해서 해당 김치 상품을 Food Concept `양파`에 연결하는 것은 당연히 잘못이다.

따라서 두 관계를 분리하기로 했다.

```text
Product Variant
 ├─ Product Food Concept Link
 └─ Product Ingredient Mention
```

예:

```text
상품 = 갓김치
Product Food Concept = 김치 계열

Ingredient Mention
- 고춧가루
- 마늘
- 양파
- 갓
...
```

Ingredient 자체가 Food Concept과 연결될 수는 있지만 그것은 별도의 relation이다.

특히:

```text
양파
양파가루
옥수수
옥수수전분
```

처럼 원물과 가공 Ingredient가 섞이는 문제 때문에 이 분리는 필수라고 판단했다.

---

# 10. 최종적으로 채택한 기준

위 문제들을 종합해서 다음 기준을 채택했다.

## 기본 원칙

```text
대표식품 = Food Concept의 기본 anchor
```

하지만 대표식품 아래 중분류가 실제로 별도 식품 identity를 나타내는 경우에는 중분류까지 Concept에 포함한다.

이를 위해 `middle_category`를 바로 Concept으로 쓰지 않고 먼저 의미를 판정한다.

```text
middle_role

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

---

## 별도 Concept으로 승격

### `IDENTITY_SUBTYPE`

```text
호박 > 애호박
호박 > 단호박
국수 > 소면
국수 > 우동
```

→ 별도 Food Concept

---

### `COMPOSITE_IDENTITY`

```text
전분 > 옥수수
전분 > 고구마
당면 > 고구마
```

→ parent + middle을 함께 사용한 별도 Food Concept

예:

```text
옥수수 전분
고구마 전분
고구마 당면
```

---

## 별도 Concept으로 만들지 않음

### `VARIETY`

```text
고구마 > 베니하루까
멥쌀 > 신동진
```

→

```text
Food Concept = 고구마
variety = 베니하루까
```

---

### `PRODUCTION_METHOD`

```text
시금치 > 하우스
시금치 > 노지
```

→

```text
Food Concept = 시금치
production_method = 하우스
```

---

### `STYLE`

```text
된장 > 재래
간장 > 재래
```

→

```text
Food Concept = 된장
style = 재래
```

---

# 11. 최종 구조

결과적으로 다음 구조를 목표로 한다.

```text
K-FIND Raw Observation
        │
        ▼
Source Taxonomy
        │
        ▼
Representative + Middle Relation Review
        │
        ├─ IDENTITY_SUBTYPE
        ├─ COMPOSITE_IDENTITY
        │        ↓
        │   Food Concept 승격
        │
        ├─ VARIETY
        ├─ ORIGIN
        ├─ PRODUCTION_METHOD
        ├─ STYLE
        │        ↓
        │      Facet
        │
        └─ HOLD
                 ↓
             사람 검수
```

그리고 Food Concept 아래에 실제 관측을 연결한다.

```text
Food Concept
    ↓
Food Observation
    - source_food_code
    - small category
    - detail state
    - nutrition values
```

Product는 별도로:

```text
Product Variant
    │
    ├─ Product Food Concept Link
    │
    └─ Product Ingredient Mention
```

구조를 갖는다.

---

# 12. 이 방식의 장점

## 12.1 원천을 훼손하지 않는다

Food Concept을 임의로 새 taxonomy로 만드는 대신 K-FIND source code와 path를 기준으로 identity를 재현할 수 있다.

---

## 12.2 동일 이름 충돌을 설명할 수 있다

예를 들어 `고구마`라는 이름이 여러 곳에 있어도:

```text
대표식품 = 고구마
```

와

```text
전분 > 고구마
```

를 source path로 구분할 수 있다.

---

## 12.3 영양과 레시피의 granularity를 분리할 수 있다

레시피에서는:

```text
애호박
```

을 검색하면서,

영양 조회에서는:

```text
애호박 / 생것
```

이라는 정확한 Observation을 선택할 수 있다.

---

## 12.4 Concept 폭발을 막는다

품종, 재배조건, 상태, 부위를 모두 Concept으로 만들지 않으므로 Food Master가 불필요하게 커지지 않는다.

---

## 12.5 모르는 항목을 억지로 매핑하지 않을 수 있다

원천 이상이나 의미가 불명확하면:

```text
HOLD
AMBIGUOUS
UNMAPPED
```

상태로 둘 수 있다.

PoC에서는 높은 매핑률보다 이 보수적인 처리가 더 중요하다.

---

# 13. 이번 의사결정에서 중요한 원칙

이번 변경의 핵심은 “대표식품이 무조건 정답”이라는 의미가 아니다.

정확히는 다음과 같다.

> **K-FIND의 계층 이름을 그대로 Food Master 계층으로 간주하지 않고,  
> 대표식품을 기본 anchor로 삼은 뒤 각 하위 노드가 식품 identity인지, 품종인지, 상태인지, 속성인지 구분한다.**

또한 Food Concept은 모든 정보를 한 테이블에 집어넣는 Master가 아니다.

```text
Food Concept
= 공통 연결 identity

Observation
= 영양·상태·부위의 구체적 관측

Ingredient
= 상품에 표시된 원재료 entity

Product
= 실제 판매 상품
```

을 분리하는 것이 이번 설계의 핵심이다.

---

# 14. 한 문장 요약

> **기존에는 “K-FIND 중분류가 더 구체적이므로 Food Concept으로 쓰자”는 접근이었지만, 실제 3,704개 원천 관측을 확인한 결과 중분류에는 식품명·품종·재배조건·스타일·가공 원료 등이 혼재해 있었다. 따라서 대표식품을 기본 anchor로 두고, 중분류가 실제 식품 identity를 바꾸는 경우에만 별도 Concept으로 승격하며, 나머지는 facet·selector·HOLD로 분리하는 구조로 변경했다.**
