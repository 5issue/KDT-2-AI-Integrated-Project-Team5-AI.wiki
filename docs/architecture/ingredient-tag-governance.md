# Food·Ingredient·Tag MVP 스키마 v2

## 문서 목적과 범위

이 문서는 Food Care Assistant가 상품·보관·레시피·원재료 질문을 처리하기 위해 사용하는 `Food`,
`Ingredient`, `Tag`의 **MVP 데이터 모양과 책임 경계**를 정한다.

여기서는 Food Master의 실제 출처·상품 매핑 정확도·영양 표시 기준·알레르기 정책·RAG 인덱스 설계를
결정하지 않는다. 이 문서의 목표는 그 이전 단계인 **어떤 사실을 어느 레코드에 둘지**를 간단하게
고정하는 것이다.

## 1. 한눈에 보는 구조

```mermaid
flowchart LR
    상품[상품]
    식품[Food<br/>무슨 식품인가]
    원재료[Ingredient<br/>무엇이 들어 있는가]
    연결1[상품-식품 연결]
    연결2[상품-원재료 연결]
    상품판정[상품 파생 프로필<br/>상품 단위 판정]

    상품 --> 연결1 --> 식품
    상품 --> 연결2 --> 원재료
    원재료 --> 상품판정
    상품 --> 상품판정
```

| 대상 | 답하는 질문 | 예시 | MVP 저장 방식 |
|---|---|---|---|
| `Food` | 이 상품은 무슨 식품 지식에 연결되는가? | 양파, 우유, 브로콜리 | `food` 1행 |
| `Ingredient` | 상품 표시상 무엇이 들어 있는가? | 원유, 설탕, 아스파탐 | `ingredient` 1행 |
| 상품-식품 연결 | 이 상품에 어떤 Food 지식을 적용할까? | 냉동 브로콜리 → 브로콜리 | `product_food_map` |
| 상품-원재료 연결 | 이 상품에 실제 어떤 원재료가 표시됐나? | 제로 음료 → 아스파탐 | `product_ingredient` |
| 상품 파생 프로필 | 이 **상품**이 어떤 조건을 충족하는가? | 페닐알라닌 관련 성분 있음, 저당류 기준 충족 여부 | 조회 결과 또는 `product_derived_profile` |
| `Tag` | 고객이 이해하기 쉬운 의미 묶음은 무엇인가? | 인공감미료, 설탕 대체재 | Food/Ingredient 행의 제한된 배열 |

`Food`와 `Ingredient`는 이름이 같아도 역할이 다르다.

```text
Food: 우유
  → 우유는 어떻게 보관하지? 어떤 레시피에 쓰지?

Ingredient: 원유
  → 이 상품 표시 원재료에 원유가 들어 있나?
```

## 2. MVP 원칙: 테이블을 먼저 쪼개지 않는다

MVP에서는 별칭·기관별 식별자·첨가물 기능·소비자 태그를 각각 별도 테이블로 분해하지 않는다.
하나의 Food/Ingredient 레코드 안에 작은 배열 또는 JSON 필드로 함께 저장한다. 단, **무엇이 공식 사실이고
무엇이 소비자용 표현인지**는 필드 이름으로 구분한다.

데이터가 커져 별칭 검색·기관별 갱신·복수 출처 충돌을 독립적으로 운영해야 할 때만 별도 테이블로
분리한다. 지금은 정규화 자체가 목적이 아니다.

## 3. Food 스키마

Food는 브랜드·용량·가격과 무관한 일반 식품 개념이다. 보관·폐기·레시피 지식의 공통 연결점으로 쓴다.

### 3.1 `food`

| 필드 | 의미 | 예시 |
|---|---|---|
| `food_id` | 내부 식품 개념 ID | `FOOD-ONION-001` |
| `name` | 기준 한국어명 | `양파` |
| `category` | 일반 식품 분류 | `채소류` |
| `aliases` | 검색·매핑에 쓰는 다른 이름 | `['onion', '깐양파']` |
| `tags` | 검색·표시용 보조 의미. 통제된 목록만 사용 | `['구근채소']` |
| `source_refs` | 이 Food를 확인한 외부 기준의 참조 | `[{source:'RDA', source_id:'…'}]` |
| `status` | 운영 상태 | `active` |

```json
{
  "food_id": "FOOD-ONION-001",
  "name": "양파",
  "category": "채소류",
  "aliases": ["onion", "깐양파"],
  "tags": ["구근채소"],
  "source_refs": [
    {"source": "농촌진흥청", "source_id": "RDA-ONION-001"}
  ],
  "status": "active"
}
```

`category`는 Food의 구조화된 분류이며, `채소류`를 tag로 중복 저장하지 않는다. `tags`는 `구근채소`처럼
고객 검색 또는 표현에 도움이 되는 제한된 보조 표현에만 쓴다.

Food에 넣지 않는 값: 상품 가격·용량·판매 상태, 특정 상품의 영양성분·원재료, 실제 상품 라벨의
보관 지시, `저당`·`무가당` 같은 상품 판정.

## 4. Ingredient 스키마

Ingredient는 상품 라벨의 원재료를 해석하는 기준 엔터티다. 일반 식품원료·가공원료·복합원재료·
식품첨가물을 한 모델로 다룬다.

### 4.1 `ingredient`

| 필드 | 의미 | 아스파탐 예시 |
|---|---|---|
| `ingredient_id` | 내부 기준 ID | `ING-ASPARTAME-001` |
| `name` | 기준 한국어명 | `아스파탐` |
| `ingredient_type` | `food_material` / `processed_material` / `compound` / `additive` | `additive` |
| `origin` | 확인 가능한 경우 원료 성격 | `synthetic` |
| `aliases` | 별칭과 유형을 함께 보존 | 아래 예시 참조 |
| `functions` | 공식 출처로 확인된 기능 | `['감미료']` |
| `tags` | 고객 언어의 의미 묶음. 공식 기능과 구분 | `['인공감미료', '설탕대체제']` |
| `caution_flags` | 성분 자체에서 확인되는 주의·구성 사실 | `['contains_phenylalanine']` |
| `source_refs` | 기관별 코드·명칭·출처 | 아래 예시 참조 |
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

`functions`는 `감미료`처럼 출처가 있는 기능 사실이다. `tags`는 `인공감미료`, `설탕대체제`처럼 고객이
질문하거나 결과에서 이해하기 쉬운 의미 표현이다. 태그는 임의 생성하지 않고, 각각 어떤 `functions`·
`origin`·검수 규칙에서 나왔는지 운영 문서로 관리한다.

### 4.2 Ingredient에 두면 안 되는 값

| 값 | 이유 | 올바른 위치 |
|---|---|---|
| `제로칼로리`, `저칼로리`, `무설탕` | 원재료 하나의 속성만으로 상품 전체 표시·영양을 판정할 수 없음 | 상품 영양·표시·파생 프로필 |
| `저당류` | 기준량·상품 영양값이 필요함 | 상품 영양·파생 프로필 |
| `이 상품에 아스파탐이 있음` | Ingredient Master는 사전이며 실제 사용을 증명하지 않음 | `product_ingredient` |
| `이 상품에 페닐알라닌 관련 성분 있음` | 아스파탐이 실제로 들어간 상품에서만 성립 | 상품 파생 프로필 |
| 질환자에게 적합/부적합 | 의료·섭취 안전 판정임 | MVP에서 만들지 않음 |

`contains_phenylalanine`은 **아스파탐 성분 자체의 구성 사실**이므로 Ingredient의 `caution_flags`에 둘 수
있다. 그러나 고객에게 보여주는 `이 상품에 해당 성분이 있습니다`는 `product_ingredient`의 실제 매핑을
거친 상품 단위 결과여야 한다.

## 5. 상품과의 연결

### 5.1 `product_food_map`

상품을 어떤 Food 지식에 연결할지 기록한다.

| product_id | food_id | relation | mapping_method | confidence | evidence |
|---|---|---|---|---:|---|
| K-DEMO-ONION-001 | FOOD-ONION-001 | primary_food | 상품명·카테고리 검수 | 0.99 | 상품 상세정보 |

### 5.2 `product_ingredient`

상품 라벨에 실제로 적힌 원재료와 Ingredient Master의 연결을 기록한다. 이 표는 **실제 사용 증거**이며,
여기서 건강·영양 판정을 직접 붙이지 않는다.

| product_id | ingredient_id | raw_name | display_order | mapping_status | evidence |
|---|---|---|---:|---|---|
| K-DEMO-DRINK-001 | ING-ASPARTAME-001 | 아스파탐 | 3 | verified | 원재료명 라벨 |
| K-DEMO-MILK-001 | ING-MILK-001 | 원유 | 1 | verified | 원재료명 라벨 |

### 5.3 상품 파생 프로필

상품 파생 프로필은 Master에 붙은 사실과 실제 상품의 원재료·영양·표시를 합쳐 계산한다. MVP에서는
별도 정본 테이블을 미리 만들기보다 응답 시 계산하거나 캐시한다. 반복 조회·감사 요구가 생기면
`product_derived_profile`로 저장한다.

| product_id | derived_flag | value | basis | evidence |
|---|---|---:|---|---|
| K-DEMO-DRINK-001 | contains_phenylalanine_related_ingredient | true | `product_ingredient`에 아스파탐 존재 + Ingredient flag | 원재료명 라벨 + MFDS/Codex |
| K-DEMO-DRINK-001 | low_sugar_assessment | false | 100mL당 당류와 기준 비교 | 공식 영양표시 |

이 표의 결과는 `의학적으로 안전함` 또는 `질환에 적합함`을 뜻하지 않는다. 사실·표시·기준 충족 여부를
분리해 보여주는 데만 쓴다.

## 6. Tag의 정확한 범위

MVP의 Tag는 별도 `tag_definition`, `entity_tag` 테이블이 아니라 `food.tags`, `ingredient.tags`의
통제된 문자열 목록으로 시작한다. 허용 태그와 생성 근거는 코드/CSV의 작은 사전으로 관리한다.

| 값 | 분류 | 저장 위치 |
|---|---|---|
| `채소류` | Food 구조 분류 | `food.category` |
| `감미료` | 식품첨가물 공식 기능 | `ingredient.functions` |
| `인공감미료` | 소비자 의미 태그 | `ingredient.tags` |
| `설탕대체제` | 소비자 의미 태그 | `ingredient.tags` |
| `contains_phenylalanine` | 성분 구성·주의 사실 | `ingredient.caution_flags` → 상품 파생 |
| `저당류`, `제로칼로리` | 상품 수준 영양·표시 판정 | 상품 영양·표시·파생 프로필 |
| `냉동`, `손질됨` | 판매 상품의 실제 속성 | Product 속성 |

Tag는 답변 근거의 원천이 아니다. 챗봇은 태그로 후보를 좁힐 수 있지만, `감미료가 들어 있나요?` 같은
사실 질문은 반드시 `product_ingredient → ingredient.functions`로 다시 확인한다.

## 7. MVP 최소 저장 구조

```text
product
food
ingredient
product_food_map
product_ingredient
product_nutrition
product_claim              # 실제 상품 표시가 있을 때만
food_storage / food_disposal / recipe
source
```

`food_alias`, `ingredient_alias`, `ingredient_identifier`, `ingredient_function`, `tag_definition`,
`entity_tag`, `product_derived_profile`은 데이터 양·갱신·감사 요구가 커질 때 분리하는 후속 구조다.
MVP에서는 Food·Ingredient의 JSON/배열 필드와 상품 연결의 근거 열로 충분히 시작한다.

## 8. 구현 전 확인할 것

- Food Master를 어느 공식 데이터에서 만들지
- 상품명·카테고리·상세정보로 Food를 연결할 때의 사람 검수 기준
- 원재료명에서 복합원재료를 어느 깊이까지 분해할지
- Ingredient tag와 caution flag 각각의 근거·생성 규칙
- 상품 영양·표시값으로 만들 파생 판정의 기준과 출처

이 다섯 가지를 확인한 뒤에도, 지금의 MVP 스키마 자체를 더 쪼갤 필요가 생겼는지를 판단한다.
