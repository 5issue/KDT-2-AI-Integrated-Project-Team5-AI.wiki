# 식품 데이터 통합·RAG 구현 설계안 v1

> 아래 레코드는 각 데이터의 정제 결과와 연결 방식을 보여주기 위한 대표 예시다. 실제 구축 시에는
> 컬리 상품 원본, 식약처·공공기관 응답, 수집 시점과 원문 증거를 함께 저장한다.

## 1. 구현 방향

전체 시스템은 데이터를 수집해서 바로 RAG에 넣는 구조가 아니라, 다음 흐름으로 구축한다.

```text
외부 데이터 수집
      ↓
원본 보존
      ↓
데이터별 정제·표준화
      ↓
공통 Entity에 연결
      ↓
Structured DB / RAG Corpus 분리
      ↓
질문에 따라 필요한 데이터 조회
```

핵심 Entity는 세 가지다.

```text
Product
컬리에서 실제 판매하는 상품

Ingredient
상품을 구성하는 원재료

Food
보관·폐기·레시피를 연결하기 위한 식품 개념
```

각 외부 데이터는 이 셋 중 적절한 Entity에 연결한다.

---

# 2. 전체 데이터 처리 구조

데이터는 크게 세 단계로 관리한다.

## ① RAW

외부에서 받은 데이터를 원본 그대로 보관한다.

```text
MFDS
USDA
RDA
Codex
환경부
Recipe
Kurly
```

API 응답, CSV, JSON, PDF, HTML 등을 그대로 남긴다.

원본을 보존하는 이유는 이후 정제 규칙을 변경하더라도 다시 데이터를 받을 필요 없이 재처리할 수 있기 때문이다.

---

## ② NORMALIZED

각 데이터셋의 이름과 형식을 내부 기준으로 정리한다.

예를 들어:

```text
Aspartame
아스파탐
아스파탐(감미료)
```

처럼 출처마다 다른 표현을

```text
Ingredient = 아스파탐
```

이라는 하나의 기준 Entity에 연결한다.

이 단계에서 이름 정규화, 단위 통일, 중복 제거, 외부 ID 연결 등을 수행한다.

---

## ③ SERVING

실제 챗봇이 조회하는 데이터다.

크게 두 종류로 나눈다.

```text
Structured DB
+
RAG Corpus
```

정확하게 비교하거나 필터링할 수 있는 사실은 Structured DB에 두고, 설명형 정보만 RAG에 넣는다.

---

# 3. 컬리 상품정보

컬리 상품은 전체 데이터 연결의 출발점이다.

## 정제

상품마다 최소한 다음 정보를 정리한다.

```text
상품 ID
상품명
브랜드
상품 카테고리
판매단위
상품 설명
품목제조보고번호 등 외부 식별정보
```

상품명에서 브랜드명, 용량, 마케팅 문구 등을 그대로 식품명으로 사용하지 않는다.

예:

```text
[KF365] 무농약 루꼴라 50g

        ↓

Product = [KF365] 무농약 루꼴라 50g
Food = 루꼴라
```

## 저장

`Product` 테이블에 저장한다.

예시 레코드:

| product_id | product_name | brand | category_id | package_size | product_url | product_status |
|---|---|---|---|---|---|---|
| K-DEMO-001 | 친환경 루꼴라 50g | 컬리프레시 | leafy_vegetable | 50g | [상품 페이지](https://www.kurly.com/goods/DEMO-001) | 판매중 |

## 연결

상품별로 다음 Entity와 연결한다.

```text
Product
 ├─ Food
 ├─ Ingredient
 └─ Nutrition
```

---

# 4. 제품별 원재료 데이터

식약처의 품목제조보고 원재료 데이터는 **상품에 어떤 원재료가 들어 있는지**를 나타내는 관계 데이터로 사용한다.

## 정제

원재료 문자열을 가능한 범위에서 개별 원재료 단위로 분리한다.

예:

```text
원유, 설탕, 아스파탐, 구연산
```

↓

```text
원유
설탕
아스파탐
구연산
```

원문도 반드시 함께 보존한다.

## 저장

```text
Product
    ↓
Product Ingredient
    ↓
Ingredient
```

형태로 저장한다.

예시 레코드:

| product_ingredient_id | product_id | ingredient_id | raw_name | display_order | is_compound |
|---|---|---|---|---:|---|
| PI-DEMO-001 | K-DEMO-YOGURT-001 | ING-MILK-001 | 원유 | 1 | false |
| PI-DEMO-002 | K-DEMO-YOGURT-001 | ING-ASPARTAME-001 | 아스파탐 | 3 | false |
| PI-DEMO-003 | K-DEMO-YOGURT-001 | ING-CITRIC-001 | 구연산 | 4 | false |

## 연결

정제된 원재료명을 `Ingredient Master`와 매핑한다.

예:

```text
컬리 상품
→ 아스파탐
→ Ingredient Master의 아스파탐
```

이를 통해 이후 첨가물 기능이나 Codex 정보까지 따라갈 수 있게 한다.

---

# 5. 식품 원재료 정보

식약처 식품 원재료 정보는 **Ingredient Master를 만드는 기준 데이터**로 사용한다.

## 정제

다음과 같은 식별 정보를 최대한 유지한다.

```text
원재료명
영문명
이명
학명
대분류
중분류
식약처 코드
```

## 저장

`Ingredient` Master 테이블에 저장한다.

예시 레코드:

| ingredient_id | mfds_code | canonical_name_ko | canonical_name_en | ingredient_type | major_category | source_id |
|---|---|---|---|---|---|---|
| ING-ASPARTAME-001 | B-DEMO-0001 | 아스파탐 | Aspartame | 식품첨가물 | 감미료 | SRC-MFDS-INGREDIENT-001 |
| ING-MILK-001 | A-DEMO-0001 | 원유 | Raw milk | 식품원료 | 축산물 | SRC-MFDS-INGREDIENT-001 |
| ING-CITRIC-001 | B-DEMO-0002 | 구연산 | Citric acid | 식품첨가물 | 산도조절제 | SRC-MFDS-INGREDIENT-001 |

## 연결

원재료 종류에 따라 이후 연결 대상이 달라진다.

```text
Ingredient
│
├─ 일반 식품원료
│    └─ Food 또는 해외 식품 데이터
│
├─ 식품첨가물
│    └─ MFDS / Codex
│
└─ 복합원재료
     └─ 필요 시 세부 원재료 구조화
```

즉 이 데이터는 다른 원재료 데이터베이스를 연결하기 위한 **중심 사전** 역할을 한다.

---

# 6. 식품첨가물 데이터

식품첨가물은 Ingredient Master 중 `식품첨가물`에 해당하는 항목을 대상으로 별도 enrichment를 한다.

## 식약처

식품첨가물 사용기준에서 가능한 경우:

```text
첨가물
→ 주용도
```

를 연결한다.

예:

```text
아스파탐
→ 감미료
```

## Codex

Codex와는 다음 식별자를 활용하여 매핑한다.

```text
INS No.
영문명
CAS No.
동의어
```

가능하면 문자열 유사도보다는 공식 식별자를 우선한다.

## 저장

```text
Ingredient
    ↓
Ingredient Function
    ↓
Functional Class
```

구조로 관리한다.

예시 관계:

| ingredient_id | function_id | source_id | match_method | verified |
|---|---|---|---|---|
| ING-ASPARTAME-001 | FUNC-SWEETENER-001 | SRC-MFDS-ADDITIVE-001 | official_name | true |
| ING-CITRIC-001 | FUNC-ACIDITY-001 | SRC-MFDS-ADDITIVE-001 | official_name | true |

출처도 함께 저장한다.

```text
아스파탐
├─ MFDS → 감미료
└─ Codex → Sweetener
```

따라서 식약처와 Codex 정보가 다르더라도 하나를 삭제하지 않는다.

---

# 7. 영양성분 데이터

영양성분은 RAG가 아니라 구조화 데이터로 저장한다.

## 정제

가장 중요한 것은 기준량을 통일하는 것이다.

예:

```text
1회 제공량
100g
제품 전체
```

가 혼재할 수 있으므로 원본 값을 보존하면서 비교용 기준을 별도로 계산한다.

예:

```text
original:
150g당 단백질 12g

normalized:
100g당 단백질 8g
```

## 저장

```text
Product
    ↓
Nutrition
```

형태로 저장한다.

예시 레코드:

| product_id | basis_amount | basis_unit | energy_kcal | protein_g | sugar_g | sodium_mg | source_id |
|---|---:|---|---:|---:|---:|---:|---|
| K-DEMO-YOGURT-001 | 100 | g | 78 | 8.5 | 4.2 | 45 | SRC-MFDS-NUTRITION-001 |

## 활용

다음과 같은 질문은 SQL 또는 코드로 계산한다.

- 단백질이 높은 상품
- 당류가 낮은 상품
- A와 B의 나트륨 비교
- 100g당 열량 비교

LLM이 숫자를 직접 비교하지 않도록 한다.

---

# 8. 식품 보관 데이터

보관 데이터는 `Food` Entity에 연결한다.

```text
컬리 상품
→ Food
→ Storage
```

예:

```text
컬리 루꼴라 50g
→ 루꼴라
→ 루꼴라 보관정보
```

## USDA FoodKeeper

구조화되어 있는 항목은 그대로 정형 데이터로 변환한다.

예시 레코드:

| food_id | storage_method | temperature_min | temperature_max | duration_min | duration_max | duration_unit | source_id |
|---|---|---:|---:|---:|---:|---|---|
| FOOD-ARUGULA-001 | 냉장 | 0 | 4 | 3 | 7 | day | SRC-USDA-FOODKEEPER-001 |

예:

```text
보관 위치
냉장 기간
냉동 기간
실온 기간
```

## 농촌진흥청

다음과 같이 정량화 가능한 값은 Structured DB로 저장한다.

```text
적정 온도
적정 습도
에틸렌 발생
에틸렌 민감도
```

설명형 내용은 RAG 문서로 저장한다.

예:

```text
후숙 방법
세척 여부
포장 방법
저온장해
다른 식품과 함께 보관할 때 주의사항
```

즉 하나의 자료에서도:

```text
Structured Fact
+
RAG Document
```

로 나누어 사용할 수 있다.

---

# 9. 폐기방법 데이터

환경부 데이터에서 식품 및 식품 관련 폐기 항목을 우선 추출한다.

## 정제

원본 품목명을 Food Entity와 연결한다.

예:

```text
환경부:
달걀껍데기

↓

Food:
달걀껍데기
```

그리고:

```text
폐기물 유형
배출 방법
예외사항
지역 범위
```

를 분리한다.

## 저장

정확한 폐기 유형은 Structured DB에 저장한다.

설명이나 예외 조건은 RAG 문서로 관리할 수 있다.

예시 레코드:

| food_id | waste_category | disposal_method | regional_scope | conditions | source_id |
|---|---|---|---|---|---|
| FOOD-EGGSHELL-001 | 일반폐기물 | 내용물을 제거하고 종량제 봉투에 배출 | national | 지역별 지침 우선 확인 | SRC-LOCAL-WASTE-001 |

## 연결

```text
Food
  ↓
Disposal
```

형태가 기본이다.

---

# 10. 레시피 데이터

여러 레시피 데이터셋을 하나의 Recipe Entity 구조로 변환한다.

## 정제

최소한 다음 정보를 분리한다.

```text
레시피명
재료
재료량
단위
조리방법
조리시간
출처
```

가장 중요한 작업은 **레시피 재료를 Ingredient 또는 Food와 연결하는 것**이다.

예:

```text
Recipe:
루꼴라 토마토 샐러드

재료:
루꼴라
토마토
올리브오일

        ↓

Ingredient / Food Master
```

## 저장

정형 정보는 DB에 저장한다.

```text
Recipe
Recipe Ingredient
```

예시 레코드:

| recipe_id | title | servings | cooking_time | source_id |
|---|---|---:|---|---|
| RECIPE-ARUGULA-001 | 루꼴라 토마토 샐러드 | 2 | 10분 | SRC-MFDS-RECIPE-001 |

| recipe_id | ingredient_id | raw_name | amount | unit | required |
|---|---|---|---:|---|---|
| RECIPE-ARUGULA-001 | ING-ARUGULA-001 | 루꼴라 | 80 | g | true |
| RECIPE-ARUGULA-001 | ING-TOMATO-001 | 방울토마토 | 150 | g | true |

조리방법처럼 긴 문장은 RAG Corpus에 저장한다.

---

# 11. Food Entity 구축

보관·폐기·레시피를 연결하려면 별도의 Food Master가 필요하다.

처음부터 거대한 식품 ontology를 만들 필요는 없다.

실제로 사용하는 데이터에 등장하는 식품부터 구축한다.

예:

| food_id | canonical_name | food_category | aliases |
|---|---|---|---|
| FOOD-APPLE-001 | 사과 | 과일 | apple; 홍로; 부사 |
| FOOD-ARUGULA-001 | 루꼴라 | 엽채류 | arugula; rocket |
| FOOD-MILK-001 | 우유 | 유제품 | milk |

필요한 경우 간단한 hierarchy만 둔다.

```text
채소
 └─ 엽채류
     └─ 루꼴라
```

그리고 외부 데이터의 식품명을 Food Master와 연결한다.

| canonical_id | source | source_name | mapping_method | confidence | verified |
|---|---|---|---|---:|---|
| FOOD-ARUGULA-001 | USDA | Arugula | official_alias | 0.98 | true |
| FOOD-ARUGULA-001 | 농촌진흥청 | 루꼴라 | exact_korean_name | 1.00 | true |
| FOOD-ARUGULA-001 | 컬리 | 친환경 루꼴라 50g | human_review | 0.92 | false |

원문 표기는 다음처럼 남긴다.

```text
USDA: Arugula
RDA: 루꼴라
Recipe: rocket
Kurly: 친환경 루꼴라 50g

              ↓

          FOOD_루꼴라
```

---

# 12. 데이터 매핑 방식

모든 매핑을 동일한 방식으로 처리하지 않는다.

가능하면 다음 순서를 사용한다.

### 1. 공식 식별자

```text
품목제조보고번호
식약처 코드
INS
CAS
학명
```

### 2. 정확한 이름

```text
canonical name
영문명
이명
```

### 3. 정규화된 이름

브랜드·용량·불필요한 표현 제거 후 비교.

### 4. 자동 매핑

Embedding 또는 LLM을 이용해 후보를 생성한다.

단 자동 매핑은 바로 확정하지 않고:

```text
mapping_method
confidence
verified
```

를 저장한다.

---

# 13. RAG Corpus 구성

모든 외부 문서를 통째로 embedding 하지 않는다.

문서를 의미 단위로 나눈 후 Entity 정보를 metadata로 붙인다.

예:

```text
Chunk

chunk_id: CHUNK-STORAGE-ARUGULA-001
entity_type: food
entity_id: FOOD-ARUGULA-001
domain: storage
source_id: SRC-RDA-STORAGE-001
title: 루꼴라 세척·보관 방법
content: 물기를 제거한 뒤 냉장 보관하고, 잎이 무르기 시작하면 상태를 확인한다.
```

또는

```text
chunk_id: CHUNK-ADDITIVE-ASPARTAME-001
entity_type: ingredient
entity_id: ING-ASPARTAME-001
domain: additive
source_id: SRC-MFDS-ADDITIVE-001
title: 아스파탐의 주용도
content: 아스파탐은 식품첨가물공전에서 감미료로 분류된다.
```

그러면 검색할 때:

```text
사용자 질문
↓
Entity 파악
↓
Domain 파악
↓
해당 Entity + Domain 문서만 검색
```

하는 방식이 가능하다.

전체 Vector DB를 무작정 semantic search하는 것보다 안정적이다.

---

# 14. 최종 데이터 연결 구조

전체 구현 관계를 요약하면 다음과 같다.

```text
                     KURLY PRODUCT
                           │
             ┌─────────────┼─────────────┐
             │             │             │
             ▼             ▼             ▼
           FOOD        INGREDIENT     NUTRITION
             │             │
      ┌──────┼──────┐      │
      │      │      │      ├──────────────┐
      ▼      ▼      ▼      ▼              ▼
   STORAGE RECIPE DISPOSAL MFDS           CODEX
                              │
                              ▼
                       ADDITIVE FUNCTION
```

각 영역의 저장 방식은 다음과 같다.

| 데이터 | 주요 Entity | 저장 방식 | 주요 연결 대상 |
|---|---|---|---|
| 컬리 상품 | Product | Structured | Food, Ingredient, Nutrition |
| 제품별 원재료 | Product-Ingredient | Structured | Ingredient |
| 원재료 정보 | Ingredient | Structured | Product, Codex |
| 영양성분 | Nutrition | Structured | Product |
| 첨가물 사용기준 | Ingredient Function | Structured + RAG | Ingredient |
| Codex | Additive Knowledge | Structured + RAG | Ingredient |
| USDA 보관정보 | Storage | Structured | Food |
| 농진청 보관정보 | Storage | Structured + RAG | Food |
| 환경부 폐기정보 | Disposal | Structured + RAG | Food |
| 레시피 | Recipe | Structured + RAG | Food, Ingredient |

---

# 15. 실제 구축 순서

모든 데이터를 동시에 작업하지 않는다.

## Phase 1. 기준 Entity 구축

먼저:

```text
Product
Food
Ingredient
Source
```

를 만든다.

이 네 가지가 전체 데이터의 기준축이다.

---

## Phase 2. 상품 Knowledge 구축

```text
Product
↔ Ingredient
↔ Nutrition
```

을 연결한다.

이 단계만 완료해도:

- 원재료 포함 여부
- 첨가물 확인
- 영양성분 비교

같은 상품 QA가 가능하다.

---

## Phase 3. Ingredient Knowledge 확장

```text
Ingredient
↔ MFDS
↔ Codex
↔ Functional Class
```

를 구축한다.

이 단계부터:

> 이 성분이 뭐예요?

> 무슨 역할을 하는 성분이에요?

같은 질문을 설명할 수 있다.

---

## Phase 4. Food Knowledge 확장

```text
Food
↔ Storage
↔ Disposal
```

을 연결한다.

이 단계부터:

> 어떻게 보관해야 해?

> 얼마나 보관할 수 있어?

> 어떻게 버려야 해?

같은 구매 후 질문을 지원할 수 있다.

---

## Phase 5. Recipe 연결

마지막으로:

```text
Food / Ingredient
↔ Recipe
```

를 붙인다.

그러면 식품 정보 조회를 넘어:

```text
보유 상품
→ 보관 상태
→ 우선 소비할 식품
→ 활용 가능한 레시피
```

까지 확장할 수 있다.

---

# 16. 구현 시 유지해야 할 원칙

복잡한 데이터 구조보다 다음 다섯 가지 원칙을 유지하는 것이 중요하다.

### ① 원본은 버리지 않는다

RAW와 정제 데이터를 분리한다.

### ② 이름보다 Entity를 기준으로 연결한다

`사과`, `Apple`, `홍로사과`를 문자열로 매번 비교하지 않는다.

### ③ 숫자와 포함 여부는 RAG에 맡기지 않는다

영양성분, 원재료, 첨가물 여부는 Structured Query로 처리한다.

### ④ 설명이 필요한 지식만 RAG에 넣는다

보관 이유, 첨가물 설명, 조리 방법 등이 대상이다.

### ⑤ 모든 정보의 출처를 추적한다

Fact와 Document 모두 `source_id`를 가진다.

---

# 17. 최종 구현 프레임

전체 구현을 가장 간단하게 요약하면 다음 과정이다.

```text
[1] 데이터 확보
        ↓
[2] RAW 저장
        ↓
[3] 출처별 정제
        ↓
[4] Product / Food / Ingredient로 정규화
        ↓
[5] 데이터 간 Mapping
        ↓
[6] Structured / RAG 분리 저장
        ↓
[7] Source 연결
        ↓
[8] Query Orchestrator에서 필요한 데이터 조회
        ↓
[9] LLM이 최종 답변 생성
```

이 단계까지를 먼저 전체 데이터 파이프라인의 기준으로 잡는다.

세부 테이블 구조, 정확한 mapping 알고리즘, embedding 모델, chunk 크기 등의 구현 결정은 각 데이터의 실제 샘플과 coverage를 확인한 이후 별도로 결정한다.
