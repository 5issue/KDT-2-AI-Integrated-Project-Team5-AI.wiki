# 식품 데이터 통합 및 RAG 서비스 최종 설계안

> 아래 레코드는 스키마의 의미와 데이터 간 연결을 설명하기 위한 대표 예시다. `K-DEMO-*`,
> `FOOD-*`, `SRC-*` 식별자는 설계용 예시이며 실제 서비스에서는 원천 데이터의 ID와 수집 시점을
> 저장한다.

# 0. 최종 구조 한눈에 보기

이 문서의 결론부터 말하면, 컬리 상품과 외부 식품 데이터를 바로 연결하지 않고
`Product - Ingredient - Food` 세 기준축을 거쳐 질문 유형에 맞는 도구를 호출한다.

```text
                         사용자
                           │
                     질문 조정자
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
      상품 조회          지식 검색           레시피 조회
        │                  │                  │
        ▼                  ▼                  ▼
   정형 데이터          RAG 문서           레시피 DB
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    공통 기준 지식
                           │
             ┌─────────────┴─────────────┐
             │                           │
       Ingredient Hub                 Food Hub
             │                           │
    ┌────────┼────────┐          ┌───────┼────────┐
    │        │        │          │       │        │
  식약처   영양성분  첨가물      보관    레시피    폐기
                         │          │
                       MFDS/Codex  USDA/RDA
```

데이터는 다음 세 형태로 나눈다.

| 계층 | 역할 | 대표 데이터 |
|---|---|---|
| RAW | 외부에서 받은 원본 보존 | API 응답, CSV, PDF, HTML |
| STRUCTURED KNOWLEDGE | 비교·필터·계산·관계 판정 | 상품, 원재료, 영양, 보관 기간, 폐기 유형 |
| RAG KNOWLEDGE | 설명·주의사항·조리법 검색 | 공식 보관 가이드, 첨가물 설명, 폐기 예외, 레시피 조리법 |

이 문서는 먼저 이 전체 구조를 기준으로 읽고, 이후 각 Entity와 데이터별 저장·연결 방식을
설명한다. 따라서 뒤에서 개별 테이블을 보더라도 최종적으로 어느 Hub와 검색 경로에 속하는지
확인할 수 있어야 한다.

## 1. 설계 목적

본 설계의 목적은 컬리의 상품정보와 외부 공공·전문 식품 데이터를 하나의 지식체계로 통합하여, 사용자의 식품 관련 질문에 **정확한 상품 사실과 공신력 있는 외부 지식을 함께 근거로 답할 수 있는 시스템**을 구축하는 것이다.

활용 가능한 데이터는 크게 다음과 같다.

- 컬리 상품정보
- 식약처 제품별 원재료 정보
- 식약처 식품 원재료 기준정보
- 식약처 영양성분 정보
- 식약처 식품첨가물 사용기준
- Codex 식품첨가물 데이터
- USDA·농촌진흥청 등의 식품 보관정보
- 환경부 계열 폐기방법 정보
- 국내외 레시피 데이터

핵심 설계 원칙은 다음과 같다.

> **모든 데이터를 RAG에 넣지 않는다.**

정확하게 비교·필터링·계산해야 하는 데이터는 **Structured DB**에 저장하고, 설명·가이드·전문 지식처럼 문맥 검색이 필요한 데이터만 **RAG Corpus**로 관리한다.

전체 구조는 다음 세 층으로 나눈다.

```text
                ┌─────────────────────┐
                │     User / LLM      │
                └──────────┬──────────┘
                           │
                    Query Orchestrator
                           │
              ┌────────────┴────────────┐
              │                         │
       Structured Knowledge        RAG Knowledge
              │                         │
       정확한 사실/관계              설명/가이드/근거
              │                         │
              └────────────┬────────────┘
                           │
                        Answer
```

---

# 2. 전체 데이터 구조

시스템 전체는 크게 다섯 개 영역으로 구성한다.

```text
1. Source Layer
   원본 데이터 보존

2. Canonical Knowledge Layer
   서로 다른 데이터의 공통 기준체계

3. Product Knowledge Layer
   컬리 상품에 연결되는 구조화 정보

4. Domain Knowledge Layer
   보관·폐기·첨가물·레시피 등의 외부 지식

5. Retrieval / Agent Layer
   질문에 따라 필요한 데이터 조합
```

이를 조금 더 구체적으로 표현하면 다음과 같다.

```text
                    [컬리 상품]
                         │
          ┌──────────────┼───────────────┐
          │              │               │
       제품정보        원재료          영양성분
          │              │               │
          │              ↓               │
          │       [Ingredient Master]     │
          │              │               │
          │      ┌───────┼────────┐      │
          │      │       │        │      │
          │   첨가물   일반원료  복합원료 │
          │      │                       │
          │      ↓                       │
          │   Codex / MFDS               │
          │                              │
          ↓                              ↓
                   [Food Concept]
                         │
       ┌─────────────────┼─────────────────┐
       │                 │                 │
     보관정보           폐기정보           레시피
   USDA / RDA           환경부          Recipe DB
```

이 구조에서 가장 중요한 것은 **컬리 상품 자체를 다른 외부 데이터에 직접 연결하지 않는 것**이다.

중간에 반드시

- `Ingredient`
- `Food Concept`

같은 기준 Entity를 둔다.

---

# 3. 핵심 Entity

## 3.1 Product

실제 컬리에서 판매하는 상품.

**예시 레코드 — `product`**

| product_id | product_name | brand | category_id | manufacturer | package_size | product_url | image_url | storage_label | product_status |
|---|---|---|---|---|---|---|---|---|---|
| K-DEMO-001 | 매일우유 오리지널 900mL | 매일유업 | dairy_milk | 매일유업(주) | 900mL | [상품 페이지](https://www.kurly.com/goods/5035209) | `/images/K-DEMO-001.jpg` | 냉장 | 판매중 |

예:

```text
product_id: K-DEMO-001
product_name: 매일우유 오리지널 900mL
brand: 매일유업
category: 우유
```

`Product`는 커머스 단위다.

---

# 4. Food

Food Concept는 외부 식품 지식에 연결하는 **일반 식품 정체성**이다. 상품의 브랜드·용량과 무관하게
보관·폐기·레시피·영양 관측의 기준점이 된다.

## 4.1 K-FIND 기반 생성 원칙

K-FIND 대표식품 branch를 기본 Concept으로 사용한다. 중분류는 먼저 대표식품과의 의미 관계를
판정하고, 실제 식품 정체성을 바꾸는 경우만 별도 Concept으로 승격한다.

```text
K-FIND 대표식품 ─────────────────────────→ 기본 Food Concept
       │
       └─ 중분류 역할 판정
            ├─ IDENTITY_SUBTYPE ─────────→ 별도 Concept
            ├─ COMPOSITE_IDENTITY ───────→ 결합명 Concept
            ├─ VARIETY / ORIGIN / STYLE ─→ 대표 Concept의 facet
            └─ HOLD ─────────────────────→ 자동 사용 금지
```

소분류와 `생것·삶은것·말린것` 같은 상태는 Concept을 늘리지 않고 Observation selector로 둔다.

**예시 레코드 — `food_concept_curated`**

| food_concept_id | display_name | concept_level | K-FIND source path | status |
| ---: | --- | --- | --- | --- |
| 37 | 감자 | `REPRESENTATIVE` | 감자 및 전분류 → 감자 | `APPROVED` |
| 252 | 애호박 | `PROMOTED_MIDDLE` | 채소류 → 호박 → 애호박 | `APPROVED` |
| 47 | 고구마 전분 | `PROMOTED_MIDDLE` | 감자 및 전분류 → 전분 → 고구마 | `APPROVED` |

`재래`처럼 제조 style인 중분류는 `재래` Concept을 만들지 않고 `된장 + style=재래`로 보존한다.
원천 코드 충돌이 있는 `무청 → 조선무` 같은 관계는 수정·병합하지 않고 `HOLD_SOURCE_ANOMALY`로
분리한다.

이 사전은 K-FIND 원천 구조를 보존하는 층이다. 현재 상품 매핑은 원물 중심으로 제한하며, 기초 조리
재료·가공식품 Concept이 사전에 존재한다는 이유만으로 상품에 자동 연결하지 않는다.

## 4.2 Concept와 관측의 연결

**예시 레코드 — `food_observation_link`**

| Food Concept | K-FIND 원본 관측 | selector | 연결 상태 |
| --- | --- | --- | --- |
| 애호박 | 애호박, 생것 | `detail_state=생것` | `LINKED_PROMOTED_MIDDLE` |
| 애호박 | 애호박, 데친것 | `detail_state=데친것` | `LINKED_PROMOTED_MIDDLE` |
| 된장 | 된장, 재래 | `style=재래` | `LINKED_APPROVED_FACET` |

이 구조 덕분에 하나의 Food Concept 아래에서 질문에 맞는 영양 관측이나 보관 지식을 선택할 수 있다.

## 4.3 상품 연결

**예시 레코드 — `product_food_link`**

| product_variant_id | Food Concept | 상태 | 일치 근거 | facet |
| --- | --- | --- | --- | --- |
| `10000095` 친환경 대파 250g | 대파 | `CANDIDATE` | 농산 원물, 상품명 `대파` | — |
| `10000097` 친환경 애호박 1개 | 애호박 | `CANDIDATE` | 농산 원물, 상품명 `애호박` | — |
| `[쌜모네 Light] 오로라 생연어 120g` | 연어 | `CANDIDATE` | 수산 원물, 상품명 `연어` | — |
| `[풀무원] 국산콩 두부 300g` | — | `PRODUCT_ONLY` | 가공·조합식품 | — |
| 조선무 잎 | — | `HOLD_SOURCE_ANOMALY` | 무청 대표코드 충돌 | `variety=조선무` 후보 |

`CANDIDATE`는 규칙을 통과한 기계 후보다. 서비스의 최종 연결인 `CONFIRMED`는 사람 검수 후에만
부여한다. 현재 TARGET 646건은 모두 단일 후보이며, 사람 확정은 전체 골드셋 646건에 반영됐다.
품종·부위·손질 형태는 Concept별 전용 컬럼이 아니라 Product–Food 연결에 귀속된 공통 typed
Attribute로 저장한다. 대상 범위는 `food-master-policy.md`, Concept 생성·상품 매핑 규칙은
`food-concept-resolution-policy.md`, 속성 스키마는 `food-attribute-normalized-schema-v1.md`에서 관리한다.

---

# 5. Ingredient Master

두 번째로 중요한 기준축이다. `Ingredient`는 상품의 원재료 표시를 해석하기 위한 통합 기준축이며,
식품첨가물만을 위한 별도의 원료 세계를 만들지 않는다. 일반 식품원료·가공원료·복합원재료·식품첨가물은
모두 `Ingredient`의 하위 유형으로 관리한다.

`Food Concept`가 상품의 대표 식품 정체성(예: 요거트·양파)을 표현한다면, `Ingredient`는 상품 표시상
무엇이 들어 있는지(예: 원유·설탕·아스파탐)를 표현한다. 따라서 두 연결은 분리한다.

```text
Product
 ├─ product_food_concept_map → Food Concept
 └─ product_ingredient       → Ingredient
```

### 5.1 MVP Ingredient 레코드

Ingredient는 상품 라벨 원재료를 해석하는 기준 사전이다. 일반 식품원료·가공원료·복합원재료·
식품첨가물을 한 모델에서 다룬다. MVP에서는 별칭·기관별 식별자·첨가물 기능을 별도 테이블로
쪼개지 않고, Master 레코드의 배열/JSON 필드로 함께 저장한다.

| 필드 | 의미 | 아스파탐 예시 |
|---|---|---|
| `ingredient_id` | 내부 기준 ID | `ING-ASPARTAME-001` |
| `name` | 기준 한국어명 | `아스파탐` |
| `ingredient_type` | 원재료 유형 | `additive` |
| `origin` | 확인 가능한 원료 성격 | `synthetic` |
| `aliases` | 별칭과 유형 | 아래 JSON 참조 |
| `functions` | 공식 출처로 확인된 기능 | `['감미료']` |
| `tags` | 고객 언어의 의미 묶음 | `['인공감미료', '설탕대체제']` |
| `caution_flags` | 성분 자체에서 확인되는 구성·주의 사실 | `['contains_phenylalanine']` |
| `source_refs` | 기관별 코드·명칭·출처 | MFDS·Codex·INS 등 |
| `status` | 운영 상태 | `active` |

```json
{
  "ingredient_id": "ING-ASPARTAME-001",
  "name": "아스파탐",
  "ingredient_type": "additive",
  "origin": "synthetic",
  "aliases": [
    {"name": "Aspartame", "type": "english_name"},
    {"name": "합성감미료(아스파탐)", "type": "label_name"}
  ],
  "functions": ["감미료"],
  "tags": ["인공감미료", "설탕대체제"],
  "caution_flags": ["contains_phenylalanine"],
  "source_refs": [
    {"source": "MFDS", "source_id": "B-DEMO-0001", "name": "아스파탐"},
    {"source": "Codex", "source_id": "CODEX-ASPARTAME", "ins_no": "951", "cas_no": "22839-47-0"}
  ],
  "status": "active"
}
```

초기 `ingredient_type`은 네 값으로 제한한다.

```text
food_material       일반 식품원료
processed_material  가공원료
compound            복합원재료
additive            식품첨가물
```

### 5.2 기능·태그·주의 사실의 구분

`감미료`는 공식 출처가 확인된 기능 사실이고, `인공감미료`·`설탕대체제`는 고객 검색과 설명을 위한
의미 태그다. 태그는 임의 생성하지 않고, 어떤 기능·원료 성격·검수 규칙에서 나왔는지 함께 관리한다.

`contains_phenylalanine`은 아스파탐 성분 자체의 구성·주의 사실이므로 Ingredient에 둘 수 있다.
그러나 고객에게 `이 상품에 페닐알라닌 관련 성분이 있습니다`라고 말하려면 실제 상품 라벨에서
아스파탐이 확인돼야 한다.

다음 값은 Ingredient에 넣지 않는다.

| 값 | 이유 | 올바른 위치 |
|---|---|---|
| `제로칼로리`, `저칼로리`, `무설탕` | 성분 하나로 상품 전체 영양·표시를 판단할 수 없음 | 상품 영양·표시·파생 프로필 |
| `저당류` | 기준량과 상품 영양값이 필요함 | 상품 영양·파생 프로필 |
| `이 상품에 아스파탐이 있음` | 사전은 실제 사용을 증명하지 않음 | `product_ingredient` |
| `이 상품에 페닐알라닌 관련 성분 있음` | 실제 원재료 연결이 있어야 성립 | 상품 파생 프로필 |
| 질환자에게 적합/부적합 | 의료·섭취 안전 판단 | MVP에서 만들지 않음 |

### 5.3 실제 상품 원재료와 상품 파생 결과

`product_ingredient`는 상품 라벨 원문과 Ingredient Master의 연결을 보존하는 **실제 사용 증거**다.
건강·영양 판정을 이 연결표에 직접 넣지 않는다.

| product_id | ingredient_id | raw_name | display_order | mapping_status | evidence |
|---|---|---|---:|---|---|
| K-DEMO-DRINK-001 | ING-ASPARTAME-001 | 아스파탐 | 3 | verified | 원재료명 라벨 |
| K-DEMO-001 | ING-MILK-001 | 원유 | 1 | verified | 원재료명 라벨 |

상품에 대한 결과는 실제 원재료·영양·표시를 함께 사용해 계산한다. MVP에서는 응답 시 계산하거나
캐시하고, 감사·반복 조회 요구가 커질 때만 `product_derived_profile` 테이블로 저장한다.

| product_id | derived_flag | value | 산출 근거 |
|---|---|---:|---|
| K-DEMO-DRINK-001 | `contains_phenylalanine_related_ingredient` | true | 라벨의 아스파탐 + Ingredient caution flag |
| K-DEMO-DRINK-001 | `low_sugar_assessment` | false | 100mL당 당류와 공개 기준 비교 |

기본 조회 경로는 다음과 같다.

```text
컬리 상품
    ↓
product_ingredient
    ↓
Ingredient Master
    ↓
상품 영양·표시와 함께 상품 단위 결과 계산
```

상품 파생 결과는 `의학적으로 안전함`이나 `질환에 적합함`을 뜻하지 않는다. 근거 있는 구성 사실과
수치·표시 기준 충족 여부만 말한다.

---

# 6. 식품첨가물·Tag 처리

식품첨가물은 독립된 원재료 세계가 아니라 `ingredient_type = additive`인 Ingredient다. 식약처·
Codex 식별자, 공식 기능, 소비자용 태그를 같은 Master 레코드에서 함께 관리한다.

```text
Ingredient: 아스파탐
  ├─ 유형: 식품첨가물
  ├─ 공식 기능: 감미료
  ├─ 소비자 태그: 인공감미료, 설탕대체제
  ├─ 구성·주의 사실: 페닐알라닌 관련 성분
  └─ 출처: MFDS / Codex / INS / CAS
```

### 6.1 Tag의 범위

Tag는 사실을 대체하는 만능 분류가 아니다. 고객이 찾고 이해하기 쉬운 의미를 보조하는 데만 쓴다.

| 값 | 성격 | 저장 위치 |
|---|---|---|
| `채소류` | Food의 구조 분류 | `food.category` |
| `감미료`, `보존료` | 첨가물 공식 기능 | `ingredient.functions` |
| `인공감미료`, `설탕대체제` | 소비자 의미 태그 | `ingredient.tags` |
| `contains_phenylalanine` | 성분 자체의 구성·주의 사실 | `ingredient.caution_flags` |
| `저당류`, `제로칼로리` | 상품 영양·표시 판정 | 상품 영양·표시·파생 프로필 |
| `냉동`, `손질됨` | 실제 판매 상품 속성 | Product |

MVP는 `food.tags`, `ingredient.tags`의 통제된 문자열 목록으로 시작한다. `tag_definition`,
`entity_tag` 같은 별도 테이블은 여러 엔터티에 태그가 대량으로 붙고 승인·변경 이력을 별도로
운영해야 할 때 추가한다.

### 6.2 질문 처리 예시

> 이 상품에 감미료가 들어 있나요?

```text
Product
→ product_ingredient
→ ingredient.functions 에 ‘감미료’ 존재 여부
```

이 질문의 정답은 tag가 아니라 원재료 연결과 공식 기능으로 판단한다.

> 아스파탐은 왜 들어가나요?

```text
Ingredient.functions
→ 감미료라는 사실 확인
→ 식약처·Codex의 공식 설명을 RAG로 검색
→ 근거를 붙여 자연어로 설명
```

> 이 상품이 제로칼로리인가요?

```text
Product Nutrition + Product Claim
→ 해당 표시·영양 기준 확인
→ Ingredient tag로 판정하지 않음
```

태그의 세부 근거·생성 규칙과 MVP 스키마 전체는
[`ingredient-tag-governance.md`](ingredient-tag-governance.md)를 따른다.

---

# 7. 영양성분

영양성분은 반드시 구조화 데이터로 관리한다.

Vector DB에 넣고 검색할 이유가 없다.

**예시 레코드 — `product_nutrition`**

| product_id | basis_amount | basis_unit | energy_kcal | carbohydrate_g | protein_g | fat_g | sugar_g | sodium_mg | saturated_fat_g | trans_fat_g | cholesterol_mg | dietary_fiber_g | source_id |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| K-DEMO-001 | 100 | mL | 62 | 4.8 | 3.1 | 3.3 | 4.8 | 45 | 2.1 | 0.1 | 12 | 0 | SRC-MFDS-NUTRITION-001 |

중요한 것은 **기준량을 반드시 함께 저장하는 것**이다.

예:

```text
100g 기준
1회 제공량 기준
전체 제품 기준
```

을 구분해야 한다.

그러면:

> 단백질이 가장 높은 상품은?

> A와 B 중 당류가 낮은 것은?

같은 질문은 SQL로 처리한다.

---

# 8. 식품 보관 데이터

보관정보는 **정형 데이터 + 문서 데이터**로 분리한다.

USDA FoodKeeper처럼 구조화된 자료는 구조화해서 저장한다.

**예시 레코드 — `food_storage`**

| food_id | storage_method | temperature_min | temperature_max | duration_min | duration_max | duration_unit | humidity_min | humidity_max | source_id |
|---|---|---:|---:|---:|---:|---|---:|---:|---|
| FOOD-APPLE-001 | 냉장 | 0 | 4 | 30 | 60 | day | 90 | 95 | SRC-USDA-FOODKEEPER-001 |

예:

```text
사과
냉장
0℃
30~60일
```

반면 농촌진흥청 등의 다음 정보는 문서 Knowledge로 보존한다.

- 후숙 방법
- 에틸렌 특성
- 씻어서 보관해야 하는지
- 물기를 제거해야 하는지
- 다른 식품과 분리해야 하는지
- 저온장해
- 포장 방법

**예시 레코드 — `knowledge_document`**

| document_id | food_id | domain | title | content | source_id |
|---|---|---|---|---|---|
| DOC-STORAGE-APPLE-001 | FOOD-APPLE-001 | storage | 사과의 에틸렌 관리 | 사과는 에틸렌을 발생시키므로 민감한 잎채소와 분리 보관 여부를 확인한다. | SRC-RDA-STORAGE-001 |

`domain = storage`

로 관리한다.

따라서:

> 사과는 냉장 몇 일 가능해?

→ Structured DB

> 사과와 상추를 같이 넣으면 안 되는 이유가 뭐야?

→ RAG

로 구분할 수 있다.

---

# 9. 폐기방법

폐기 정보 역시 `Food Concept`에 연결한다.

**예시 레코드 — `food_disposal`**

| food_id | waste_category | disposal_method | regional_scope | region_code | conditions | source_id |
|---|---|---|---|---|---|---|
| FOOD-EGGSHELL-001 | 일반폐기물 | 내용물을 제거한 뒤 종량제 봉투에 배출 | national | KR | 지자체별 세부 지침을 우선 확인 | SRC-LOCAL-WASTE-001 |

예:

```text
달걀껍데기
→ 일반폐기물

양파껍질
→ 일반폐기물
```

다만 폐기방법은 지역별 규정 차이가 있을 수 있으므로 반드시:

```text
national
province
city
district
```

등의 범위를 보존한다.

전국 공통 규정과 특정 지자체 지침을 동일한 사실처럼 저장하면 안 된다.

---

# 10. Recipe

레시피 역시 별도의 Entity로 둔다.

**예시 레코드 — `recipe`**

| recipe_id | title | servings | cooking_time | difficulty | instructions | source_id |
|---|---|---:|---|---|---|---|
| RECIPE-ARUGULA-001 | 루꼴라 토마토 샐러드 | 2 | 10분 | 쉬움 | 루꼴라와 토마토를 씻어 물기를 제거하고 드레싱과 섞는다. | SRC-MFDS-RECIPE-001 |

원재료는 문자열로만 저장하지 않고 가능한 경우 Ingredient Master와 연결한다.

**예시 레코드 — `recipe_ingredient`**

| recipe_id | ingredient_id | raw_name | amount | unit | required |
|---|---|---|---:|---|---|
| RECIPE-ARUGULA-001 | ING-ARUGULA-001 | 루꼴라 | 80 | g | true |
| RECIPE-ARUGULA-001 | ING-TOMATO-001 | 방울토마토 | 150 | g | true |
| RECIPE-ARUGULA-001 | ING-OLIVE-OIL-001 | 올리브오일 | 1 | tablespoon | false |

따라서:

```text
Product
  ↓
Ingredient

Ingredient
  ↑
Recipe Ingredient
  ↑
Recipe
```

로 연결된다.

이렇게 하면:

> 내가 산 루꼴라를 사용할 수 있는 레시피

를 찾을 수 있다.

```text
컬리 루꼴라
→ Food / Ingredient = 루꼴라
→ Recipe Ingredient
→ Recipe
```

---

# 11. Source / Provenance

이 시스템에서 가장 중요한 테이블 중 하나다.

외부 데이터는 반드시 **어디에서 왔는지 추적 가능해야 한다.**

**예시 레코드 — `source`**

| source_id | organization | dataset_name | source_url | country | license | published_at | updated_at | retrieved_at |
|---|---|---|---|---|---|---|---|---|
| SRC-USDA-FOODKEEPER-001 | USDA FSIS | FoodKeeper | [FoodKeeper](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/foodkeeper-app) | US | source_terms_check_required | — | 2026-01-15 | 2026-08-21 |
| SRC-MFDS-NUTRITION-001 | 식품의약품안전처 | 식품영양성분 DB | [식품영양성분 DB](https://various.foodsafetykorea.go.kr/nutrient/) | KR | public_data_terms_check_required | — | 2026-07-01 | 2026-08-21 |

예:

```text
S001
USDA FSIS
FoodKeeper
United States
CC0

S002
농촌진흥청
농산물 저장조건

S003
식품의약품안전처
식품영양성분 DB
```

그리고 중요한 사실에는 `source_id`를 붙인다.

```text
아스파탐
→ 감미료
→ source: MFDS

Aspartame
→ Sweetener
→ source: Codex
```

만약 두 기관의 정보가 다르면 **한쪽을 덮어쓰지 않는다.**

둘 다 보존한다.

---

# 12. Raw 데이터는 반드시 별도로 보존

외부 API 결과를 바로 서비스용 DB로 변환하고 원본을 버리면 안 된다.

세 단계로 관리한다.

```text
RAW
 ↓
NORMALIZED
 ↓
SERVING
```

## RAW

원본 그대로.

```text
/raw
   /mfds
   /usda
   /rda
   /codex
   /environment
   /recipes
```

JSON / XML / CSV / HTML / PDF 원본 보존.

---

## NORMALIZED

원본 스키마를 내부 표준 형태로 정규화.

예:

```text
Aspartame
아스파탐
아스파탐(감미료)
```

등을 표준 Entity로 연결.

---

## SERVING

실제 Agent / API / RAG가 사용하는 데이터.

```text
product
food
ingredient
nutrition
storage
recipe
...
```

---

# 13. 데이터 간 연결에서 반드시 Crosswalk를 둔다

서로 다른 기관의 이름을 직접 동일시하지 않는다.

예:

```text
USDA: Apple
RDA: 사과
Recipe: apples
Kurly: 경북 햇 홍로사과 1.5kg
```

이것들을 직접 하나의 문자열로 변경하는 것이 아니라:

**예시 레코드 — `entity_crosswalk`**

| entity_type | canonical_id | source_id | source_entity_id | source_name | mapping_method | confidence | verified |
|---|---|---|---|---|---|---:|---|
| food | FOOD-APPLE-001 | SRC-USDA-FOODKEEPER-001 | USDA-APPLE | Apple | official_alias | 0.98 | true |
| food | FOOD-APPLE-001 | SRC-RDA-STORAGE-001 | RDA-사과 | 사과 | exact_korean_name | 1.00 | true |
| food | FOOD-APPLE-001 | SRC-KURLY-CATALOG-001 | K-DEMO-APPLE | 경북 홍로사과 1.5kg | human_review | 0.92 | false |

로 관리한다.

예:

```text
canonical_food = FOOD_001

USDA      Apple
RDA       사과
Kurly     경북 홍로사과
Recipe    apple

             ↓

          FOOD_001
            사과
```

이 구조가 전체 시스템에서 가장 중요하다.

---

# 14. 전체 Canonical Knowledge Model

최종적으로는 아래 구조가 중심이 된다.

```text
                         Product
                            │
               ┌────────────┼────────────┐
               │            │            │
           Nutrition     Ingredient    Food Concept
                            │            │
                            │            │
                         Additive        ├─ Storage
                            │            │
                            │            ├─ Disposal
                     Functional Class    │
                            │            └─ Recipe
                        Codex/MFDS
```

조금 더 구체적으로:

```text
Kurly Product
│
├─ Product Nutrition
│      └─ MFDS Nutrition
│
├─ Product Ingredient
│      │
│      └─ Ingredient Master
│              │
│              ├─ MFDS Ingredient Info
│              │
│              └─ Additive
│                     ├─ MFDS Function
│                     └─ Codex Function
│
└─ Food Concept
       │
       ├─ USDA Storage
       ├─ RDA Storage
       ├─ Disposal
       └─ Recipe
```

---

# 15. Structured DB와 Vector DB의 역할

## PostgreSQL 등 관계형 DB

다음은 전부 Structured DB에 넣는다.

- 상품
- 브랜드
- 카테고리
- 원재료
- 제품-원재료 관계
- 영양성분
- 첨가물
- 첨가물 기능
- INS / CAS
- 보관 가능 기간
- 보관 온도
- 폐기 분류
- Recipe Ingredient
- Source
- Crosswalk

즉:

> **정답이 하나 존재하거나 비교·필터·계산할 수 있는 정보**

는 관계형 DB다.

---

## Vector DB / RAG Corpus

다음은 RAG에 적합하다.

- 농촌진흥청 상세 보관 가이드
- 농사로 품목별 보관 설명
- 식품첨가물 정의와 설명
- 사용기준 상세 설명
- 보관 시 주의사항
- 폐기 상세 가이드
- 레시피 조리방법
- 각 기관의 설명형 문서

즉:

> **문장을 읽고 의미를 해석해야 하는 정보**

를 넣는다.

---

# 16. RAG Document Metadata

RAG 문서 역시 그냥 텍스트만 embedding 하지 않는다.

**예시 레코드 — `document_chunk`**

| chunk_id | document_id | entity_type | entity_id | domain | source_id | title | content | embedding |
|---|---|---|---|---|---|---|---|---|
| CHUNK-STORAGE-APPLE-001 | DOC-STORAGE-APPLE-001 | food | FOOD-APPLE-001 | storage | SRC-RDA-STORAGE-001 | 사과의 에틸렌 관리 | 사과는 에틸렌을 발생시키므로 민감한 식품과 분리 보관 여부를 확인한다. | vector(1536) |

예:

```text
entity_type: food
entity_id: APPLE

domain: storage
source: RDA
content:
"사과는 에틸렌 발생량이 많기 때문에..."
```

그러면 사용자가 사과를 질문하면 전체 Vector DB를 무작정 검색하지 않고:

```text
entity_id = APPLE
domain = storage
```

조건으로 후보를 먼저 제한한 후 semantic retrieval을 수행할 수 있다.

---

# 17. 질문 처리 구조

Agent가 가장 먼저 해야 할 일은 **질문 유형을 판단하는 것**이다.

```text
User Question
      │
      ↓
Intent / Entity Parsing
      │
      ├─ Product?
      ├─ Ingredient?
      ├─ Nutrition?
      ├─ Storage?
      ├─ Additive?
      ├─ Disposal?
      └─ Recipe?
```

그 다음 필요한 Tool만 호출한다.

---

## 예시 1

> 이 요거트에 아스파탐 들어 있어?

```text
Product
→ Product Ingredient
→ Ingredient

Structured Query
```

RAG 필요 없음.

---

## 예시 2

> 아스파탐이 뭔데?

```text
Ingredient
→ Additive
→ Functional Class
→ 관련 공식 설명 검색
```

Structured + RAG.

---

## 예시 3

> A와 B 중 단백질이 높은 건?

```text
Product Nutrition
→ Normalize 100g
→ Compare
```

Structured Query.

---

## 예시 4

> 루꼴라 어떻게 보관해야 오래가?

```text
Product
→ Food Concept = 루꼴라
→ Storage facts
+
RAG storage documents
```

Structured + RAG.

---

## 예시 5

> 루꼴라 남았는데 뭐 해먹을까?

```text
Food Concept = 루꼴라
→ Recipe Ingredient
→ Recipe candidates
→ Recipe instructions retrieval
```

Structured + RAG.

---

# 18. Source Priority

같은 정보가 여러 기관에 존재할 경우 우선순위를 두되 데이터를 삭제하지 않는다.

예를 들어 국내 사용자를 대상으로 한다면:

### 식품 안전·규제

```text
MFDS
> Codex / WHO
> 기타 기관
```

### 국내 농산물 보관

```text
농촌진흥청
> USDA
> 기타 학술기관
```

### 식품첨가물 국제 식별

```text
MFDS
+
Codex
+
JECFA
```

각 기관이 서로 다른 역할을 가진다.

따라서 단순한 `source_priority = 1`보다 **domain별 source priority**를 관리하는 것이 좋다.

---

# 19. 업데이트 전략

각 데이터셋별 업데이트 주기가 다르므로 ETL도 분리한다.

**예시 레코드 — `dataset_registry`**

| dataset_id | source_id | update_frequency | last_ingested_at | last_source_updated_at | ingestion_status |
|---|---|---|---|---|---|
| DS-MFDS-INGREDIENT-001 | SRC-MFDS-INGREDIENT-001 | monthly | 2026-08-21T09:00:00+09:00 | 2026-08-01T00:00:00+09:00 | succeeded |
| DS-USDA-FOODKEEPER-001 | SRC-USDA-FOODKEEPER-001 | on_change | 2026-08-21T09:10:00+09:00 | 2026-01-15T00:00:00Z | succeeded |

예:

```text
MFDS Ingredient
→ API 정기 갱신

MFDS Nutrition
→ API 정기 갱신

Codex
→ 개정 시 갱신

USDA FoodKeeper
→ Dataset 변경 확인

RDA
→ 신규 보도자료 탐색
```

변경이 발생하면 기존 레코드를 단순 overwrite하기보다는 필요에 따라 `valid_from / valid_to`를 보존한다.

특히 규제·사용기준 정보에는 중요하다.

---

# 20. 권장 물리적 저장구조

PoC에서는 지나치게 복잡한 기술 스택이 필요하지 않다.

### PostgreSQL + pgvector

하나로 상당 부분 처리 가능하다.

```text
PostgreSQL

├─ product
├─ food
├─ ingredient
├─ product_ingredient
├─ nutrition
├─ additive
├─ function
├─ additive_function
├─ food_storage
├─ disposal
├─ recipe
├─ recipe_ingredient
├─ source
├─ entity_crosswalk
├─ document
└─ document_chunk + vector
```

즉 처음부터 Neo4j 같은 Graph DB까지 도입할 필요는 없다.

현재 관계 대부분은 PostgreSQL의 FK와 relation table로 충분히 표현 가능하다.

Graph DB는 향후 관계 탐색이 지나치게 복잡해질 때 검토한다.

---

# 21. 가장 중요한 두 개의 Hub

전체 설계를 복잡하게 생각할 필요 없이 결국 두 개의 허브가 핵심이다.

## Ingredient Hub

```text
               Ingredient
                   │
       ┌───────────┼───────────┐
       │           │           │
 Product       MFDS Info     Additive
 Ingredient                    │
                              ├─ MFDS
                              └─ Codex
```

**“이 제품에 무엇이 들어 있는가?”**

를 담당한다.

---

## Food Hub

```text
                   Food
                    │
       ┌────────────┼────────────┐
       │            │            │
     Product      Storage      Recipe
                    │
                 Disposal
```

**“이 식품을 어떻게 보관·활용·폐기하는가?”**

를 담당한다.

이 둘을 구분하는 것이 중요하다.

예를 들어 `우유`는 상황에 따라

```text
Ingredient로서의 우유
→ 어떤 상품에 들어 있는가?

Food로서의 우유
→ 어떻게 보관하는가?
→ 어떤 요리에 사용하는가?
```

두 역할을 가질 수 있다.

필요하면:

```text
ingredient_food_map
```

을 만들어 두 Entity를 연결하면 된다.

---

# 22. 최종 시스템 구조

전체 시스템의 최종 구조는 문서 맨 앞의 **「0. 최종 구조 한눈에 보기」**를 정본으로 삼는다.
이 절에서는 앞의 구조를 구현 요소와 연결해 다시 확인한다.

```text
사용자 질문
→ 의도·Entity 파악
→ Product Tool / Knowledge Tool / Recipe Tool 중 선택
→ Structured DB 또는 RAG Corpus 조회
→ 출처가 포함된 Evidence Pack 구성
→ LLM이 사실과 설명을 분리해 답변
```

새 데이터셋을 추가할 때도 먼저 `Ingredient Hub` 또는 `Food Hub` 중 어디에 속하는지 결정하고,
그 다음 Structured DB와 RAG Corpus 중 어느 저장 경로를 사용할지 결정한다.

---

# 23. 이 설계에서 하지 말아야 할 것

### 1. 모든 데이터를 Vector DB에 넣기

원재료 포함 여부, 영양성분 비교 등에 RAG를 사용하면 정확도가 떨어진다.

---

### 2. 기관별 데이터를 각각 독립적으로 검색

```text
컬리 DB
USDA DB
RDA DB
MFDS DB
Codex DB
```

를 LLM이 매번 알아서 연결하도록 하면 안 된다.

먼저 Canonical Entity로 연결한다.

---

### 3. 이름만 가지고 모든 데이터를 직접 Join

```text
"Apple" == "사과" == "홍로사과"
```

같은 암묵적 매핑을 운영 단계에서 반복하지 않는다.

Crosswalk를 명시적으로 관리한다.

---

### 4. 출처를 잃어버리는 정규화

`아스파탐 → 감미료`라는 정보만 남겨서는 안 된다.

```text
아스파탐
→ 감미료
→ MFDS
```

까지가 하나의 지식이다.

---

# 24. 최종 권장 구조 요약

전체 설계를 가장 짧게 표현하면 다음과 같다.

```text
                      Kurly Product
                           │
            ┌──────────────┴──────────────┐
            │                             │
      Ingredient Hub                   Food Hub
            │                             │
    ┌───────┼────────┐          ┌─────────┼────────┐
    │       │        │          │         │        │
  MFDS   Nutrition  Codex      Storage   Recipe   Disposal
    │                            │
 Additive                      USDA/RDA
```

그리고 데이터는 세 형태로 저장한다.

```text
① RAW
원본 보존

② STRUCTURED KNOWLEDGE
Product / Ingredient / Food / Nutrition /
Additive / Storage / Disposal / Recipe / Relation

③ RAG KNOWLEDGE
공식기관의 설명·가이드·주의사항·조리법
```

이 설계의 핵심은 **“RAG용 데이터를 모으는 것”이 아니라 서로 다른 식품 데이터를 `Product - Ingredient - Food`라는 공통 Entity를 중심으로 연결하고, 그 위에서 Structured Retrieval과 RAG를 선택적으로 사용하는 것**이다.

이렇게 구축하면 이후 데이터셋이 추가되어도 전체 구조를 다시 만들 필요 없이 새로운 Source와 Crosswalk만 추가하여 확장할 수 있다.
