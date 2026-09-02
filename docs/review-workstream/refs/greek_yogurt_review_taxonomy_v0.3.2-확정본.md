# 속성 목록 v0.3.2 전체안 — 2차 검증 반영본

> **이 문서가 무엇인가:** 그릭요거트 리뷰에서 추출할 속성의 전체 목록과 라벨링 규칙이다.  
> v0.3을 2차 검증용 리뷰 150건에 적용한 결과를 반영해 수정했다.

- **작성일:** 2026-08-19
- **버전:** 0.3.2
- **상태:** 적용 전 결정본

## 근거 데이터

### 1차 표본
- 리뷰 150건
- 의견 단위 376개

### 2차 검증 표본
- 리뷰 150건
- 사용 가능 리뷰 146건
- 의견 단위 401개

2차 표본에서 기존 22개 속성이 모두 최소 1회 이상 다시 등장했다.

`other`는 8건이었으며 주요 내용은 다음과 같았다.

- 담백함 4건
- 깔끔함 3건
- 브랜드 신뢰 1건

따라서 기존 taxonomy의 전체적인 커버리지는 유지하되, 반복적으로 `other`로 빠진 표현을 중심으로 수정한다.

---

# 1. 설계 원칙

## 원칙 1. 강도와 선호를 분리한다

`level`은 상품 특성의 방향과 강도이고, `polarity`는 리뷰어의 선호다.

같은 특성에도 서로 다른 선호가 붙을 수 있다.

```text
덜 꾸덕하다
→ thickness = -1

덜 꾸덕해서 좋다
→ polarity = positive

덜 꾸덕해서 싫다
→ polarity = negative
```

---

## 원칙 2. Product Fact와 Review Experience를 분리한다

```text
무가당 상품
→ Product Fact

실제로 먹었을 때 안 달다
→ sweetness
```

상품명·옵션·공식 영양정보로 확인 가능한 사실을 리뷰에서 추론하지 않는다.

---

## 원칙 3. 상품 특성과 결과를 분리한다

```text
Product Experience
→ 점도, 단맛, 산미, 가격 등

Outcome
→ 전반만족, 재구매
```

`overall`, `repurchase`는 상품 특성 랭킹에 직접 사용하지 않는다.

---

## 원칙 4. 단어보다 문맥을 우선한다

다의적인 표현은 단어만으로 속성을 결정하지 않는다.

특히:

- 텁텁하다
- 진하다
- 상큼하다
- 담백하다
- 깔끔하다

는 문맥을 반드시 본다.

---

## 원칙 5. 검증 표본에서 반복되는 미분류 표현은 신규 축 후보로 올린다

고정 taxonomy를 적용한 2차 표본에서 동일 의미가 반복적으로 `other`로 등장하면 신규 속성을 검토한다.

---

# 2. 전체 구조

```text
Layer 1. Product Facts
공식 상품 데이터

Layer 2. Product Experience
리뷰에서 추출

Layer 3. Outcome
상품 경험의 결과

Layer 4. Non-product Experience
배송 등 상품 외부 경험
```

---

# 3. Layer 1 — Product Facts

리뷰가 아니라 상품명·옵션·공식 데이터에서 확보한다.

## 3-1. 상품 분류

### 맛 유형
- `plain`
- `flavored`
- `flavor_selectable`

### 베이스
- `dairy`
- `plant_based`
- `lactose_free`
- `A2`
- 기타

### 형태
- `spoonable`
- `drink`
- `pouch`
- `starter`

---

## 3-2. Label Claim

- 무가당
- 저당
- 무지방
- 저지방
- 고단백
- 락토프리
- 유기농

---

## 3-3. Nutrition Fact

- 열량
- 단백질
- 당류
- 지방
- 나트륨
- 제공량

---

## 3-4. 가격·용량

- 판매가격
- 총 용량
- 100g당 가격

---

# 4. Layer 2 — Product Experience

v0.3의 19개 리뷰 속성에 `mildness`를 추가한다.

총 **20개**.

---

## 4-1. Texture

### 점도 `thickness`

**정의:** 숟가락으로 떴을 때의 되기. 묽음 ↔ 꾸덕함.

| level | 의미 |
|---|---|
| -2 | 매우 묽음 |
| -1 | 덜 꾸덕함 |
| 0 | 적당함 |
| +1 | 꾸덕함 |
| +2 | 매우 되직함 |

대표 표현:

- 꾸덕
- 되직
- 걸쭉
- 묽다
- 흐르다

**상태:** 안정

---

### 입안질감 `mouthfeel`

**정의:** 먹고 삼키는 과정에서 느껴지는 질감.

| level | 의미 |
|---|---|
| -2 | 매우 퍽퍽·거침 |
| -1 | 다소 거침 |
| 0 | 보통 |
| +1 | 부드럽고 매끄러움 |
| +2 | 매우 크리미하고 매끄러움 |

대표 표현:

- 부드럽다
- 크리미하다
- 매끄럽다
- 쫀득하다
- 퍽퍽하다
- 목 막힌다
- 텁텁하다

#### aftertaste와 경계

```text
먹는 동안 텁텁하다
→ mouthfeel

텁텁한 맛이 남는다
→ aftertaste
```

**상태:** 안정

---

### 유청·물기 `whey`

**정의:** 상품 자체에서 경험되는 유청·물기·분리 정도.

| level | 의미 |
|---|---|
| -2 | 거의 없음 |
| -1 | 적음 |
| 0 | 보통 |
| +1 | 조금 있음 |
| +2 | 많이 생김 |

#### usage와 경계

```text
상품에 유청이 많이 생김
→ whey

유청을 일부러 분리해 그릭요거트를 만듦
→ usage
```

- **1차:** 1건
- **2차:** 1건
- **상태:** 가설 유지

---

## 4-2. Taste

### 산미 `sourness`

**정의:** 신맛·새콤함 정도.

| level | 의미 |
|---|---|
| -2 | 거의 없음 |
| -1 | 약함 |
| 0 | 적당함 |
| +1 | 새콤함 |
| +2 | 매우 시큼함 |

**상태:** 안정

---

### 단맛 `sweetness`

**정의:** 실제로 먹었을 때 느껴지는 단맛의 정도.

| level | 의미 |
|---|---|
| -2 | 전혀 달지 않음 |
| -1 | 덜 달음 |
| 0 | 적당함 |
| +1 | 단 편 |
| +2 | 매우 달음 |

#### nutrition_perception과 경계

```text
안 달아요
→ sweetness

무가당이라 좋아요
→ nutrition_perception

당 함량이 낮아서 좋아요
→ nutrition_perception
```

`무가당`, `저당`이라는 상품 표기 자체만으로 sweetness level을 만들지 않는다.

**상태:** 안정

---

### 고소함 `nuttiness`

**정의:** 고소하거나 구수하게 느껴지는 정도.

대표 표현:

- 고소하다
- 구수하다

`담백하다`는 기본적으로 이 축에 넣지 않는다.

**상태:** 안정

---

### 담백함 `mildness` — 신규 가설

**정의:** 맛이 과하거나 자극적이지 않고 담백하게 느껴지는 특성.

2차 검증에서 `other` 8건 중 4건이 반복적으로 담백함을 표현했다.

대표 표현:

- 담백하다
- 담백한 맛

#### 제외

현재 단계에서는 다음 표현을 자동으로 포함하지 않는다.

- 깔끔하다
- 순하다
- 심심하다
- 자극적이지 않다

이 표현들이 실제로 같은 축인지 다음 표본에서 확인한다.

강도는 당분간 사용하지 않고 `polarity`만 기록한다.

**상태:** 신규 가설

---

### 맛 정체성 `flavor_identity`

**정의:** 상품이 의도한 특정 맛·향·과육이 얼마나 잘 느껴지는가.

```text
딸기 제품이다
→ Product Fact

딸기 맛이 진하다
→ flavor_identity
```

| level | 의미 |
|---|---|
| -2 | 거의 느껴지지 않음 |
| -1 | 약함 |
| 0 | 적당함 |
| +1 | 잘 느껴짐 |
| +2 | 매우 진함 |

#### 적용 범위

Layer 1에서 `plain`으로 판정된 상품에는 적용하지 않는다.

```text
flavor_identity = N/A
```

#### off_note와 경계

```text
말차 맛이 진하다
→ flavor_identity

의도하지 않은 쿰쿰한 냄새가 난다
→ off_note
```

**상태:** 안정

---

### 이취·잡맛 `off_note`

**정의:** 상품이 의도하지 않은 원치 않는 맛·냄새.

| level | 의미 |
|---|---|
| -2 | 전혀 없음 |
| -1 | 거의 없음 |
| 0 | 조금 있음 |
| +1 | 신경 쓰임 |
| +2 | 먹기 어려울 정도 |

대표 표현:

- 쿰쿰하다
- 비린내
- 비릿하다
- 잡내
- 잡맛

케일·말차·콩처럼 상품이 의도한 원재료의 맛 자체는 `off_note`가 아니다.

- **1차:** 3건
- **2차:** 4건
- **상태:** 가설 유지, 재현성 확인

---

### 뒷맛 `aftertaste`

**정의:** 삼킨 뒤 입에 남는 맛·향·잔미.

원인을 가정하지 않는다.

| level | 의미 |
|---|---|
| -2 | 거의 남지 않음 |
| -1 | 약함 |
| 0 | 조금 남음 |
| +1 | 뚜렷하게 남음 |
| +2 | 매우 거슬림 |

대표 표현:

- 뒷맛
- 끝맛
- 여운
- 입에 남다
- 인공적인 단맛이 남다
- 감미료 맛이 남다

#### mouthfeel과 경계

```text
질감이 텁텁하다
→ mouthfeel

끝맛이 텁텁하다
→ aftertaste
```

- **1차:** 0건
- **2차:** 1건
- **상태:** 가설 유지

원래 제품 기획의 핵심 문제와 연결되므로 희소하더라도 다음 검증까지 유지한다.

---

## 4-3. Flavor

### 풍미 강도 `richness`

**정의:** 특정 가향이 아니라 요거트 자체의 전체적인 맛·풍미의 존재감과 진함.

| level | 의미 |
|---|---|
| -2 | 밍밍함 |
| -1 | 연함 |
| 0 | 보통 |
| +1 | 진함 |
| +2 | 매우 진함 |

대표 표현:

- 진한 맛
- 찐한 맛
- 풍미가 진하다
- 밍밍하다
- 연하다

#### 제외

다음 표현은 richness 자체로 보지 않는다.

- 깔끔하다
- 순하다
- 자극적이지 않다

`진하지만 깔끔하다`가 동시에 성립할 수 있으므로 `깔끔함`은 richness 축에 넣지 않는다.

깔끔함은 현재 `other`에 유지하고 추가 검증한다.

- **1차:** 4건
- **2차:** 7건
- **상태:** 가설 유지, 재현성 확인

---

## 4-4. Body Response

### 소화감 `digestion`

**정의:** 실제로 상품을 먹은 뒤 경험한 소화·장 관련 신체 반응.

강도는 사용하지 않는다.

#### 포함

- 먹고 속이 편했다
- 더부룩하지 않았다
- 먹고 나서 부대끼지 않았다
- 배가 불편했다
- 먹은 뒤 화장실이 편해졌다

#### 제외

```text
장에 좋다고 해서 먹는다
→ digestion 아님

락토프리라 걱정 없이 먹을 수 있을 것 같다
→ digestion 아님

유산균이 많아서 좋다
→ nutrition_perception
```

직접 경험이 없는 건강 효과를 리뷰에서 사실로 확장하지 않는다.

- **1차:** 6건
- **2차:** 5건
- **상태:** 유지 — 직접 경험 조건 강화

---

### 포만감 `satiety`

**정의:** 실제 먹은 뒤 느낀 배부름과 지속감.

강도는 기본적으로 사용하지 않는다.

대표 표현:

- 포만감
- 든든하다
- 배부르다

#### volume과 경계

```text
양이 많다
→ volume

먹고 나니 든든하다
→ satiety
```

- **1차:** 3건
- **2차:** 8건
- **상태:** 유지 — 재현성 강화

---

## 4-5. Value

### 가격 `price`

**정의:** 가격과 가성비에 대한 고객 평가.

강도는 사용하지 않는다.

대표 표현:

- 가격
- 가성비
- 비싸다
- 저렴하다
- 할인
- 세일
- 가격 대비

```text
할인가에 구매했다
→ neutral

세일할 때만 산다
→ negative 가능

가격 대비 괜찮다
→ positive
```

공식 가격 수치는 Layer 1에서 관리한다.

**상태:** 안정

---

### 용량 `volume`

**정의:** 한 통·한 팩의 양이 사용 목적에 적절한지에 대한 평가.

강도는 사용하지 않는다.

대표 표현:

- 용량
- 양
- 대용량
- 사이즈
- 크기

```text
양이 적어서 한 번 먹기 좋다
→ positive

양이 너무 적다
→ negative
```

**상태:** 안정

---

### 용기·휴대성 `package`

**정의:** 상품 용기의 형태와 사용·휴대 편의.

강도는 사용하지 않는다.

대표 표현:

- 파우치
- 용기
- 뚜껑
- 휴대
- 들고 다니다
- 숟가락

#### delivery와 경계

```text
파우치라 들고 다니기 좋다
→ package

뚜껑이 불편하다
→ package

배송 중 용기가 깨졌다
→ delivery
```

**상태:** 안정

---

## 4-6. Product Perception & Condition

### 영양 인식 `nutrition_perception`

**정의:** 영양성분·원재료·표시 Claim에 대한 리뷰어의 평가와 인식.

강도는 사용하지 않는다.

#### 포함

- 단백질이 높아서 좋다
- 저당이라 좋다
- 칼로리가 생각보다 높다
- 첨가물이 없어서 좋다
- 락토프리라 마음에 든다
- 유기농이라 선택했다

실제 영양 수치와 공식 성분은 Layer 1에서 관리한다.

리뷰어의 인식이 공식 Fact를 덮어쓰지 않는다.

**상태:** 안정

---

### 보관·신선 상태 `freshness_condition`

**정의:** 상품을 받았을 때의 신선 상태, 남은 소비·유통기한, 변질 의심 상태.

강도는 사용하지 않는다.

대표 표현:

- 유통기한
- 소비기한
- 임박
- 상하다
- 부풀다
- 신선하다
- 선도

가능하면 `aspect_value`로 세부 유형을 기록한다.

```text
shelf_life
→ 남은 소비·유통기한

freshness
→ 신선함

spoilage
→ 변질 의심
```

#### delivery와 경계

```text
유통기한이 너무 짧다
→ freshness_condition

속뚜껑이 부풀어 있다
→ freshness_condition

아이스팩이 터져 박스가 젖었다
→ delivery
```

**상태:** 안정

---

## 4-7. Usage

### 용도 `usage`

**정의:** 언제, 어떤 상황에서, 어떤 방식으로 상품을 먹거나 사용하는지.

강도는 사용하지 않는다.

2차 검증에서 높은 출현량이 재확인되었으므로 `aspect_value`로 세부 용도를 구조화한다.

권장 값:

- `topping`
- `breakfast`
- `meal_replacement`
- `pre_post_workout`
- `diet`
- `cooking_sauce`
- `baking`
- `snack`
- `kids_snack`
- `yogurt_making`
- `dessert`
- `portable_meal`
- `other`

예:

```json
{
  "aspect": "usage",
  "aspect_value": "breakfast",
  "polarity": "pos"
}
```

- **1차:** 37건
- **2차:** 55건
- **상태:** 안정

---

## 4-8. Other

### 기타 `other`

**정의:** 현재 taxonomy로 안정적으로 분류할 수 없는 상품 경험.

`aspect_free`에 자유 기술한다.

예:

```json
{
  "aspect": "other",
  "aspect_free": "깔끔함"
}
```

### 2차 검증 결과

`other` 8건:

- 담백함 4건 → `mildness` 신규 가설 축으로 승격
- 깔끔함 3건 → 계속 `other`에서 관찰
- 브랜드 신뢰 1건 → 상품 속성으로 사용하지 않음

운영 규칙:

- 동일 의미가 반복적으로 등장하면 새 축 후보
- `other` 비율을 taxonomy 커버리지 판단에 사용

**상태:** 검증용 필수 축

---

# 5. Layer 3 — Outcome

상품 특성이 아니라 상품 경험의 결과다.

상품 랭킹 점수에 직접 넣지 않는다.

---

## 전반만족 `overall`

**정의:** 특정 속성을 지목하지 않은 상품 전체 평가.

예:

- 맛있다
- 맛없다
- 괜찮다
- 만족스럽다

강도는 사용하지 않는다.

### 브랜드 신뢰와 경계

```text
맛있어요
→ overall

믿고 먹는 브랜드예요
→ overall 아님
```

브랜드 신뢰는 상품 자체 평가와 분리한다.

현재 별도 분석 축이 없으므로 `other` 또는 라벨 제외로 처리한다.

**상태:** 안정

---

## 재구매 `repurchase`

**정의:** 다시 구매할 의사 또는 실제 반복 구매 행동.

강도는 사용하지 않는다.

대표 표현:

- 재구매
- 재주문
- 또 사다
- 자주 사다
- 정착
- 최애
- 쟁여두다
- 계속 사다

```text
항상 이것만 산다
→ positive

다음에도 살 것 같다
→ positive

가끔 생각날 것 같다
→ neutral
```

**상태:** 안정

---

# 6. Layer 4 — Non-product Experience

## 배송·포장 상태 `delivery`

**정의:** 배송 속도와 배송 과정에서 발생한 상태.

상품 자체 속성이 아니다.

강도는 사용하지 않고 상품 점수에도 포함하지 않는다.

대표 표현:

- 배송
- 택배
- 아이스팩
- 새벽
- 도착
- 박스
- 파손

상품 경험 없이 배송 이야기만 있는 리뷰는 분석 대상에서 제외한다.

**상태:** 안정

---

# 7. 최종 Taxonomy 구조

```text
Layer 1. Product Facts
├── product_type
├── flavor_type
├── base
├── form
├── label_claim
├── nutrition_fact
├── volume_fact
└── price_fact


Layer 2. Product Experience

Texture
├── thickness
├── mouthfeel
└── whey

Taste
├── sourness
├── sweetness
├── nuttiness
├── mildness
├── flavor_identity
├── off_note
└── aftertaste

Flavor
└── richness

Body Response
├── digestion
└── satiety

Value
├── price
├── volume
└── package

Product Perception & Condition
├── nutrition_perception
└── freshness_condition

Usage
└── usage

Other
└── other


Layer 3. Outcome
├── overall
└── repurchase


Layer 4. Non-product
└── delivery
```

Layer 2~4 리뷰 taxonomy 합계: **23개**

---

# 8. 라벨 기록 형식

의견 단위 하나는 다음 구조로 기록한다.

```json
{
  "unit_id": "r2-133592442-2",
  "review_id": 133592442,
  "aspect": "sourness",
  "aspect_value": null,
  "aspect_free": null,
  "polarity": "neu",
  "level": 0,
  "comparative": null,
  "evidence": "맛은 뭐 시큼무난한 그릭요거트 맛인데",
  "note": null
}
```

## 필드

| 필드 | 값 |
|---|---|
| `aspect` | taxonomy code |
| `aspect_value` | 속성 내부 세부 유형. 없으면 null |
| `aspect_free` | `other`일 때 자유 기술 |
| `polarity` | `pos` / `neg` / `neu` / `mixed` |
| `level` | -2 ~ +2 또는 null |
| `comparative` | 비교 표현 구조 |
| `evidence` | 리뷰 원문 그대로 |
| `note` | 라벨러 메모 |

---

## comparative

```json
{
  "target_type": "named_product",
  "target_text": "풀무원",
  "direction": "less"
}
```

### target_type

- `named_product`
- `generic_other`
- `other_variant`
- `previous_batch`

### direction

- `more`
- `less`
- `similar`
- `better`
- `worse`

---

# 9. 공통 라벨링 규칙

## G01. 강도와 선호를 나눈다

`꾸덕하다`는 특성, `그래서 좋다`는 선호다.

---

## G02. 부정 표현은 강도를 낮춘다

```text
안 시다
→ sourness -2
```

좋다는 표현이 없으면 자동으로 positive 처리하지 않는다.

---

## G03. 비교 표현도 우선 현재 상품의 특성을 기록한다

```text
OO보다 덜 꾸덕하다
→ thickness 낮음
→ comparative 추가
```

---

## G04. 한 문장에 속성이 여러 개면 나눈다

```text
달지 않고 꾸덕하다
→ sweetness
→ thickness
```

---

## G05. 근거 문장은 그대로 복사한다

- 오타 보존
- 최소 구간
- 원문에 없는 표현 생성 금지

---

## G06. 목록에 없으면 `other`

`aspect_free`로 자유 기술한다.

동일 의미가 반복되면 새 속성 후보로 검토한다.

---

## G07. 맛 선택형 상품의 리뷰는 맛별 프로필에 직접 합치지 않는다

어느 옵션을 샀는지 확인되지 않으면 특정 맛에 귀속하지 않는다.

---

## G08. 아직 먹지 않은 리뷰는 경험 라벨 대상이 아니다

```text
맛있을 것 같아요
아직 안 먹어봤어요
```

→ 제외

---

## G09. 정보 없는 짧은 평가는 `overall`

```text
맛있어요
→ overall / pos
```

---

## G10. 배송·포장 파손은 상품 점수에 넣지 않는다

`delivery`로 별도 기록한다.

---

## G11. 다른 상품 후기는 현재 상품 라벨로 잡지 않는다

비교 대상에 대한 평가를 현재 상품 특성으로 추출하지 않는다.

---

## G12. 조건부 취향 표현은 자동으로 긍정·부정 처리하지 않는다

```text
단 거 좋아하시는 분께는 추천
```

리뷰어 본인의 선호가 불명확하면 neutral.

---

## G13. 비교 대상에 대한 판단을 현재 상품 라벨로 잡지 않는다

```text
무가당 제품은 너무 시큼한데 이건 괜찮다
```

앞부분의 `너무 시큼함`은 비교 대상에 대한 평가다.

---

## G14. 플레인 제품에는 `flavor_identity`를 적용하지 않는다

```text
flavor_identity = N/A
```

---

## G15. Label Claim과 실제 감각 경험을 구분한다

```text
무가당이라 좋다
→ nutrition_perception

먹어보니 안 달다
→ sweetness
```

---

## G16. 신체 효과는 직접 경험만 라벨한다

```text
먹고 속이 편했다
→ digestion

장에 좋다고 해서 먹는다
→ digestion 아님
```

---

## G17. 다의적인 감각어는 문맥으로 판단한다

특히:

- 텁텁하다
- 진하다
- 상큼하다
- 담백하다
- 깔끔하다

를 단어 하나만 보고 라벨하지 않는다.

---

## G18. `담백하다`는 우선 `mildness`로 분리한다

단, 고소함·구수함이 명확한 문맥이면 `nuttiness`를 함께 또는 대신 사용할 수 있다.

```text
고소하고 구수하다
→ nuttiness

담백해서 좋다
→ mildness
```

---

# 10. 상태 기준

## 안정

1차와 2차 표본에서 반복적으로 관찰되고 다른 속성과의 경계가 비교적 명확한 축.

## 가설

다음 중 하나에 해당한다.

- 표본이 적음
- 경계가 아직 불안정함
- 신규로 발견됨
- 추가 검증이 필요함

현재 주요 가설 축:

```text
whey
mildness
off_note
aftertaste
richness
```

`digestion`, `satiety`는 2차 표본에서 재현성을 확인했으므로 유지하되 경계 규칙을 엄격하게 적용한다.

---

# 11. v0.3 → v0.3.2 주요 변경

| 항목 | v0.3 | v0.3.2 |
|---|---|---|
| taxonomy 수 | 22개 | 23개 |
| nuttiness | 고소함 + 담백함 | 고소함·구수함 중심 |
| mildness | 없음 | 신규 가설: 담백함 |
| richness | 진함 + 깔끔함 | 풍미 강도만 |
| 깔끔함 | richness 포함 가능 | `other` 유지 |
| aftertaste | 희소 가설 | r2 재등장, 유지 |
| whey | 희소 가설 | r2 재등장, 유지 |
| off_note | 희소 가설 | r2 4건 재현, 유지 |
| digestion | 락토프리·장 건강 표현 포함 가능 | 직접 신체 경험만 |
| satiety | 희소 | r2 8건 재현, 유지 근거 강화 |
| usage | 세부 용도 비고 | `aspect_value` 구조화 |
| overall | 브랜드 신뢰 포함 가능 | 브랜드 신뢰 제외 |
| 규칙 | G01~G14 | G01~G18 |

---

# 12. 2차 검증 결과에 따른 결정

## 유지

- `thickness`
- `mouthfeel`
- `whey`
- `sourness`
- `sweetness`
- `nuttiness`
- `flavor_identity`
- `off_note`
- `aftertaste`
- `richness`
- `digestion`
- `satiety`
- `price`
- `volume`
- `package`
- `nutrition_perception`
- `freshness_condition`
- `usage`
- `other`
- `overall`
- `repurchase`
- `delivery`

## 신규 가설 추가

- `mildness`

따라서 리뷰 taxonomy는 **총 23개**로 확장한다.

---

# 13. 다음 단계

v0.3.2 승인 후:

1. `taxonomy.yaml` 버전 갱신
2. `mildness` 추가
3. 기존 `nuttiness` 정의에서 담백함 분리
4. `richness`에서 깔끔함 제거
5. `digestion`, `aftertaste`, `overall` 경계 규칙 갱신
6. `aspect_value` 필드 정식 반영
7. r1·r2 기존 라벨 필요 구간 재매핑
8. `units-r2.csv` 헤더와 실제 열 구조 정합성 수정
9. 3차 표본에서 `mildness`와 `깔끔함`을 집중 검증
10. 가설 축 유지·통합·삭제 여부 결정 후 1.0 후보 확정
