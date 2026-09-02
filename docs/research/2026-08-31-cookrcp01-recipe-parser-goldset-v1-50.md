# COOKRCP01 레시피 재료 파서 골드셋 v1 · 50건

> 상태: **사람 검수 전 파싱 후보**  
> 파서: `cookrcp01_recipe_parser_v1`  
> 범위: Food Master 연결 없이 원문 구조와 수량 표현만 검수한다.

## 검수 규칙

- 원문에 없는 재료, 단위, 필수·선택 의미를 만들지 않는다.
- section 제목은 `SECTION_HEADER`, 레시피 제목 반복은 `RECIPE_LABEL`로 둔다.
- `또는`은 `ALTERNATIVE_GROUP`과 선택지로 보존한다.
- `+`가 든 조성식은 의미 분해 없이 `COMPOSITE_FORMULA_HOLD`로 둔다.
- 잘못 분리됐거나 보류가 필요하면 골드 정답 열에 수정값과 사유를 적는다.

## 파서 출력 계약

- 각 행은 원문 재료표의 한 구조 구간이다. 원문 전체는 `source_ingredient_text`에 그대로 보존한다.
- `ingredient_surface_raw`·`quantity_raw`·`section_label_raw`는 원문 표면을 옮긴 값이며 Food Concept, alias, 속성 판정값이 아니다.
- `SERVING_META`, `SECTION_HEADER`, `RECIPE_LABEL`도 재료 행과 분리해 보존한다.
- `ALTERNATIVE_GROUP`의 선택지는 별도 option CSV에 보관한다. 선택지 둘을 필수 재료 두 개로 만들지 않는다.
- 모호한 조성식·재료명 없는 수량·원천 결측은 추정하지 않고 `parse_status=HOLD` 또는 `SOURCE_MISSING`과 사유로 남긴다.

## 이 골드셋의 완료 기준

- 사람 검수 뒤 구간 경계 precision·recall 각각 0.98 이상, 구간 유형 정확도 0.98 이상이어야 한다.
- 명시 단위 수량의 파싱 정확도는 0.95 이상이어야 하며, 원천 1,156건은 모두 최소 한 행으로 표현되어야 한다.
- 이 Gate를 통과하기 전에는 Food Master 연결이나 Food Concept 평가로 파서 품질을 해석하지 않는다.

## 표본 형식 분포

| 원문 주요 형식 | 레시피 수 |
| --- | ---: |
| SOURCE_MISSING | 3 |
| HTML_BREAK | 5 |
| BULLET_SECTION | 5 |
| BRACKET_SECTION | 6 |
| COLON_SECTION | 6 |
| BARE_AMOUNT | 5 |
| ALTERNATIVE_OR_MULTI | 3 |
| APPROXIMATE_AMOUNT | 4 |
| PARENTHESIZED_MEASURE | 7 |
| PLAIN | 6 |

## 1. [831] 곤약 콩조림

- 주요 형식: `SOURCE_MISSING`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
(원천 재료 결측)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SOURCE_MISSING |  |  |  |  | SOURCE_MISSING · SOURCE_INGREDIENT_TEXT_MISSING |  |

## 2. [691] 호박잎다슬기된장국

- 주요 형식: `SOURCE_MISSING`
- 분류·조리법: 국&찌개 · 끓이기

원문:

```text
(원천 재료 결측)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SOURCE_MISSING |  |  |  |  | SOURCE_MISSING · SOURCE_INGREDIENT_TEXT_MISSING |  |

## 3. [692] 양배추두부찜과 양파케첩소스

- 주요 형식: `SOURCE_MISSING`
- 분류·조리법: 반찬 · 찌기

원문:

```text
(원천 재료 결측)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SOURCE_MISSING |  |  |  |  | SOURCE_MISSING · SOURCE_INGREDIENT_TEXT_MISSING |  |

## 4. [3571] 토마토시금치 닭볶음탕

- 주요 형식: `HTML_BREAK`
- 분류·조리법: 반찬 · 볶기

원문:

```text
1인분 기준<br>
[주재료]닭다리살(25g), 닭안심살(30g), 토마토(35g), 방울토마토(15g), 시금치(5g), 양파(10g), 감자(7g), 스파게티면(건면)(5g)<br>
[양념]l고추장(5g), 고춧가루(3g), 다진 마늘(3g), 진간장(4g), 알룰로스(4g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 1인분 기준 |  |  |  | PARSED |  |
| SECTION_HEADER | 주재료 |  |  | 주재료 | PARSED |  |
| INGREDIENT | 닭다리살(25g) | 닭다리살 | 25g | 주재료 | PARSED |  |
| INGREDIENT | 닭안심살(30g) | 닭안심살 | 30g | 주재료 | PARSED |  |
| INGREDIENT | 토마토(35g) | 토마토 | 35g | 주재료 | PARSED |  |
| INGREDIENT | 방울토마토(15g) | 방울토마토 | 15g | 주재료 | PARSED |  |
| INGREDIENT | 시금치(5g) | 시금치 | 5g | 주재료 | PARSED |  |
| INGREDIENT | 양파(10g) | 양파 | 10g | 주재료 | PARSED |  |
| INGREDIENT | 감자(7g) | 감자 | 7g | 주재료 | PARSED |  |
| INGREDIENT | 스파게티면(건면)(5g) | 스파게티면(건면) | 5g | 주재료 | PARSED |  |
| SECTION_HEADER | 양념 |  |  | 양념 | PARSED |  |
| INGREDIENT | l고추장(5g) | l고추장 | 5g | 양념 | PARSED |  |
| INGREDIENT | 고춧가루(3g) | 고춧가루 | 3g | 양념 | PARSED |  |
| INGREDIENT | 다진 마늘(3g) | 다진 마늘 | 3g | 양념 | PARSED |  |
| INGREDIENT | 진간장(4g) | 진간장 | 4g | 양념 | PARSED |  |
| INGREDIENT | 알룰로스(4g) | 알룰로스 | 4g | 양념 | PARSED |  |

## 5. [851] 닭고기 편육

- 주요 형식: `HTML_BREAK`
- 분류·조리법: 반찬 · 굽기

원문:

```text
닭고기가슴살 100g [소스소개] 밑간양념:요구르트 6g, 식용유 1g, 후춧가루 0.03g<br /> 조림장:간장 3g, 설탕 5g, 꿀 1g, 홍고추마른것 1g, 정종 5g, 참기름 0.8g, 대파 10g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기가슴살 100g | 닭고기가슴살 | 100g |  | PARSED |  |
| SECTION_HEADER | 소스소개 |  |  | 소스소개 | PARSED |  |
| SECTION_HEADER | 밑간양념 |  |  | 밑간양념 | PARSED |  |
| INGREDIENT | 요구르트 6g | 요구르트 | 6g | 밑간양념 | PARSED |  |
| INGREDIENT | 식용유 1g | 식용유 | 1g | 밑간양념 | PARSED |  |
| INGREDIENT | 후춧가루 0.03g | 후춧가루 | 0.03g | 밑간양념 | PARSED |  |
| SECTION_HEADER | 조림장 |  |  | 조림장 | PARSED |  |
| INGREDIENT | 간장 3g | 간장 | 3g | 조림장 | PARSED |  |
| INGREDIENT | 설탕 5g | 설탕 | 5g | 조림장 | PARSED |  |
| INGREDIENT | 꿀 1g | 꿀 | 1g | 조림장 | PARSED |  |
| INGREDIENT | 홍고추마른것 1g | 홍고추마른것 | 1g | 조림장 | PARSED |  |
| INGREDIENT | 정종 5g | 정종 | 5g | 조림장 | PARSED |  |
| INGREDIENT | 참기름 0.8g | 참기름 | 0.8g | 조림장 | PARSED |  |
| INGREDIENT | 대파 10g | 대파 | 10g | 조림장 | PARSED |  |

## 6. [3568] 참깨가지말이밥

- 주요 형식: `HTML_BREAK`
- 분류·조리법: 밥 · 볶기

원문:

```text
1인분기준<br>
[주재료]닭다리살(25g), 닭안심살(30g), 토마토(35g), 방울토마토(15g), 시금치(5g), 양파(10g), 감자(7g), 스파게티면(건면)(5g)<br>
[양념]고추장(5g), 고춧가루(3g), 다진 마늘(3g), 진간장(4g), 알룰로스(4g),
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 1인분 기준 |  |  |  | PARSED |  |
| SECTION_HEADER | 주재료 |  |  | 주재료 | PARSED |  |
| INGREDIENT | 닭다리살(25g) | 닭다리살 | 25g | 주재료 | PARSED |  |
| INGREDIENT | 닭안심살(30g) | 닭안심살 | 30g | 주재료 | PARSED |  |
| INGREDIENT | 토마토(35g) | 토마토 | 35g | 주재료 | PARSED |  |
| INGREDIENT | 방울토마토(15g) | 방울토마토 | 15g | 주재료 | PARSED |  |
| INGREDIENT | 시금치(5g) | 시금치 | 5g | 주재료 | PARSED |  |
| INGREDIENT | 양파(10g) | 양파 | 10g | 주재료 | PARSED |  |
| INGREDIENT | 감자(7g) | 감자 | 7g | 주재료 | PARSED |  |
| INGREDIENT | 스파게티면(건면)(5g) | 스파게티면(건면) | 5g | 주재료 | PARSED |  |
| SECTION_HEADER | 양념 |  |  | 양념 | PARSED |  |
| INGREDIENT | 고추장(5g) | 고추장 | 5g | 양념 | PARSED |  |
| INGREDIENT | 고춧가루(3g) | 고춧가루 | 3g | 양념 | PARSED |  |
| INGREDIENT | 다진 마늘(3g) | 다진 마늘 | 3g | 양념 | PARSED |  |
| INGREDIENT | 진간장(4g) | 진간장 | 4g | 양념 | PARSED |  |
| INGREDIENT | 알룰로스(4g) | 알룰로스 | 4g | 양념 | PARSED |  |

## 7. [3569] 토마토를 곁들인 마늘밥

- 주요 형식: `HTML_BREAK`
- 분류·조리법: 밥 · 찌기

원문:

```text
1인분 기준<br>
[주재료]현미(60g), 백미(30g), 마늘(30g), 토마토(60g)<br>
[양념] 올리브유(24g), 후추(1g), 파슬리가루(1g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 1인분 기준 |  |  |  | PARSED |  |
| SECTION_HEADER | 주재료 |  |  | 주재료 | PARSED |  |
| INGREDIENT | 현미(60g) | 현미 | 60g | 주재료 | PARSED |  |
| INGREDIENT | 백미(30g) | 백미 | 30g | 주재료 | PARSED |  |
| INGREDIENT | 마늘(30g) | 마늘 | 30g | 주재료 | PARSED |  |
| INGREDIENT | 토마토(60g) | 토마토 | 60g | 주재료 | PARSED |  |
| SECTION_HEADER | 양념 |  |  | 양념 | PARSED |  |
| INGREDIENT | 올리브유(24g) | 올리브유 | 24g | 양념 | PARSED |  |
| INGREDIENT | 후추(1g) | 후추 | 1g | 양념 | PARSED |  |
| INGREDIENT | 파슬리가루(1g) | 파슬리가루 | 1g | 양념 | PARSED |  |

## 8. [3469] 미옹 카레

- 주요 형식: `HTML_BREAK`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
2인분 기준<br>
• [간편식 재료] 커리 소스(80g), 홍새우 튀김(150g), 컬리플라워(50g), 감자튀김(100g)<br>
• [추가 재료] 감자(2개=360g), 불린 미역(70g, 마른 미역 10g), 양파(110g), 식용유(10g), 물(100g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 2인분 기준 |  |  |  | PARSED |  |
| SECTION_HEADER | 간편식 재료 |  |  | 간편식 재료 | PARSED |  |
| INGREDIENT | 커리 소스(80g) | 커리 소스 | 80g | 간편식 재료 | PARSED |  |
| INGREDIENT | 홍새우 튀김(150g) | 홍새우 튀김 | 150g | 간편식 재료 | PARSED |  |
| INGREDIENT | 컬리플라워(50g) | 컬리플라워 | 50g | 간편식 재료 | PARSED |  |
| INGREDIENT | 감자튀김(100g) | 감자튀김 | 100g | 간편식 재료 | PARSED |  |
| SECTION_HEADER | 추가 재료 |  |  | 추가 재료 | PARSED |  |
| INGREDIENT | 감자(2개=360g) | 감자 | 2개=360g | 추가 재료 | PARSED |  |
| INGREDIENT | 불린 미역(70g, 마른 미역 10g) | 불린 미역 | 70g, 마른 미역 10g | 추가 재료 | PARSED |  |
| INGREDIENT | 양파(110g) | 양파 | 110g | 추가 재료 | PARSED |  |
| INGREDIENT | 식용유(10g) | 식용유 | 10g | 추가 재료 | PARSED |  |
| INGREDIENT | 물(100g) | 물 | 100g | 추가 재료 | PARSED |  |

## 9. [161] 유자 대구조림

- 주요 형식: `BULLET_SECTION`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
●주재료 : 대구살 120g, 홍파프리카 10g(1/10개), 황파프리카 10g(1/10개),청파프리카 10g(1/10개), 황금팽이버섯 10g, 미나리 20g, 밀가루 25g(2큰술)
●소스 : 유자청 20g(1⅓큰술), 발사믹식초 10g(2작은술), 화이트와인 10g(2작은술)
●장식 : 대파 30g(1개)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 주재료 |  |  | 주재료 | PARSED |  |
| INGREDIENT | : 대구살 120g | 대구살 | 120g | 주재료 | PARSED |  |
| INGREDIENT | 홍파프리카 10g(1/10개) | 홍파프리카 | 10g(1/10개) | 주재료 | PARSED |  |
| INGREDIENT | 황파프리카 10g(1/10개) | 황파프리카 | 10g(1/10개) | 주재료 | PARSED |  |
| INGREDIENT | 청파프리카 10g(1/10개) | 청파프리카 | 10g(1/10개) | 주재료 | PARSED |  |
| INGREDIENT | 황금팽이버섯 10g | 황금팽이버섯 | 10g | 주재료 | PARSED |  |
| INGREDIENT | 미나리 20g | 미나리 | 20g | 주재료 | PARSED |  |
| INGREDIENT | 밀가루 25g(2큰술) | 밀가루 | 25g(2큰술) | 주재료 | PARSED |  |
| SECTION_HEADER | 소스 |  |  | 소스 | PARSED |  |
| INGREDIENT | : 유자청 20g(1⅓큰술) | 유자청 | 20g(1⅓큰술) | 소스 | PARSED |  |
| INGREDIENT | 발사믹식초 10g(2작은술) | 발사믹식초 | 10g(2작은술) | 소스 | PARSED |  |
| INGREDIENT | 화이트와인 10g(2작은술) | 화이트와인 | 10g(2작은술) | 소스 | PARSED |  |
| SECTION_HEADER | 장식 |  |  | 장식 | PARSED |  |
| INGREDIENT | 대파 30g(1개) | 대파 | 30g(1개) | 장식 | PARSED |  |

## 10. [253] 토마토오리볶음

- 주요 형식: `BULLET_SECTION`
- 분류·조리법: 반찬 · 볶기

원문:

```text
•필수 재료 : 오리고기(90g), 가지(15g), 양파(15g), 파프리카(15g), 새송이버섯(10g), 브로콜리(15g), 부추(5g), 방울토마토(10g), 식용유(3g)
•고기 밑간 : 후춧가루(1g), 맛술(5g), 다진마늘(3g)
•토마토고추장소스 : 토마토(35g), 양파(5g), 풋고추(5g), 다진마늘(1g), 고추장(5g), 물엿(3g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 필수 재료 |  |  | 필수 재료 | PARSED |  |
| INGREDIENT | 오리고기(90g) | 오리고기 | 90g | 필수 재료 | PARSED |  |
| INGREDIENT | 가지(15g) | 가지 | 15g | 필수 재료 | PARSED |  |
| INGREDIENT | 양파(15g) | 양파 | 15g | 필수 재료 | PARSED |  |
| INGREDIENT | 파프리카(15g) | 파프리카 | 15g | 필수 재료 | PARSED |  |
| INGREDIENT | 새송이버섯(10g) | 새송이버섯 | 10g | 필수 재료 | PARSED |  |
| INGREDIENT | 브로콜리(15g) | 브로콜리 | 15g | 필수 재료 | PARSED |  |
| INGREDIENT | 부추(5g) | 부추 | 5g | 필수 재료 | PARSED |  |
| INGREDIENT | 방울토마토(10g) | 방울토마토 | 10g | 필수 재료 | PARSED |  |
| INGREDIENT | 식용유(3g) | 식용유 | 3g | 필수 재료 | PARSED |  |
| SECTION_HEADER | 고기 밑간 |  |  | 고기 밑간 | PARSED |  |
| INGREDIENT | 후춧가루(1g) | 후춧가루 | 1g | 고기 밑간 | PARSED |  |
| INGREDIENT | 맛술(5g) | 맛술 | 5g | 고기 밑간 | PARSED |  |
| INGREDIENT | 다진마늘(3g) | 다진마늘 | 3g | 고기 밑간 | PARSED |  |
| SECTION_HEADER | 토마토고추장소스 |  |  | 토마토고추장소스 | PARSED |  |
| INGREDIENT | 토마토(35g) | 토마토 | 35g | 토마토고추장소스 | PARSED |  |
| INGREDIENT | 양파(5g) | 양파 | 5g | 토마토고추장소스 | PARSED |  |
| INGREDIENT | 풋고추(5g) | 풋고추 | 5g | 토마토고추장소스 | PARSED |  |
| INGREDIENT | 다진마늘(1g) | 다진마늘 | 1g | 토마토고추장소스 | PARSED |  |
| INGREDIENT | 고추장(5g) | 고추장 | 5g | 토마토고추장소스 | PARSED |  |
| INGREDIENT | 물엿(3g) | 물엿 | 3g | 토마토고추장소스 | PARSED |  |

## 11. [89] 시금치 우유 소스와 그린매쉬드포테이토

- 주요 형식: `BULLET_SECTION`
- 분류·조리법: 반찬 · 찌기

원문:

```text
●그린매쉬드포테이토 : 감자 80g(1/2개), 시금치우유 소스 5g(1작은술), 아몬드 2g(1알), 설탕 2g(1/3작은술), 크랜베리 3g, 치커리 약간
●시금치우유 소스 : 시금치 10g, 우유 10g(2작은술)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 그린매쉬드포테이토 |  |  | 그린매쉬드포테이토 | PARSED |  |
| INGREDIENT | 감자 80g(1/2개) | 감자 | 80g(1/2개) | 그린매쉬드포테이토 | PARSED |  |
| INGREDIENT | 시금치우유 소스 5g(1작은술) | 시금치우유 소스 | 5g(1작은술) | 그린매쉬드포테이토 | PARSED |  |
| INGREDIENT | 아몬드 2g(1알) | 아몬드 | 2g(1알) | 그린매쉬드포테이토 | PARSED |  |
| INGREDIENT | 설탕 2g(1/3작은술) | 설탕 | 2g(1/3작은술) | 그린매쉬드포테이토 | PARSED |  |
| INGREDIENT | 크랜베리 3g | 크랜베리 | 3g | 그린매쉬드포테이토 | PARSED |  |
| INGREDIENT | 치커리 약간 | 치커리 | 약간 | 그린매쉬드포테이토 | PARSED |  |
| SECTION_HEADER | 시금치우유 소스 |  |  | 시금치우유 소스 | PARSED |  |
| INGREDIENT | 시금치 10g | 시금치 | 10g | 시금치우유 소스 | PARSED |  |
| INGREDIENT | 우유 10g(2작은술) | 우유 | 10g(2작은술) | 시금치우유 소스 | PARSED |  |

## 12. [651] 돼지고기 숙주덮밥

- 주요 형식: `BULLET_SECTION`
- 분류·조리법: 밥 · 끓이기

원문:

```text
•필수 재료 : 가다랑어포(10g), 돼지고기(100g), 양파(30g), 표고버섯(1개), 팽이버섯(20g), 쪽파(10g), 달걀(1개), 쌀(90g), 숙주(50g)
•밑간 : 소금(1g), 후춧가루(1g)
•육수 :다시마(10g), 저염간장(5g), 물(150g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 필수 재료 |  |  | 필수 재료 | PARSED |  |
| INGREDIENT | 가다랑어포(10g) | 가다랑어포 | 10g | 필수 재료 | PARSED |  |
| INGREDIENT | 돼지고기(100g) | 돼지고기 | 100g | 필수 재료 | PARSED |  |
| INGREDIENT | 양파(30g) | 양파 | 30g | 필수 재료 | PARSED |  |
| INGREDIENT | 표고버섯(1개) | 표고버섯 | 1개 | 필수 재료 | PARSED |  |
| INGREDIENT | 팽이버섯(20g) | 팽이버섯 | 20g | 필수 재료 | PARSED |  |
| INGREDIENT | 쪽파(10g) | 쪽파 | 10g | 필수 재료 | PARSED |  |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 | 필수 재료 | PARSED |  |
| INGREDIENT | 쌀(90g) | 쌀 | 90g | 필수 재료 | PARSED |  |
| INGREDIENT | 숙주(50g) | 숙주 | 50g | 필수 재료 | PARSED |  |
| SECTION_HEADER | 밑간 |  |  | 밑간 | PARSED |  |
| INGREDIENT | 소금(1g) | 소금 | 1g | 밑간 | PARSED |  |
| INGREDIENT | 후춧가루(1g) | 후춧가루 | 1g | 밑간 | PARSED |  |
| SECTION_HEADER | 육수 |  |  | 육수 | PARSED |  |
| INGREDIENT | :다시마(10g) | 다시마 | 10g | 육수 | PARSED |  |
| INGREDIENT | 저염간장(5g) | 저염간장 | 5g | 육수 | PARSED |  |
| INGREDIENT | 물(150g) | 물 | 150g | 육수 | PARSED |  |

## 13. [214] 과일무스 테린

- 주요 형식: `BULLET_SECTION`
- 분류·조리법: 후식 · 끓이기

원문:

```text
●주재료 : 딸기 100g(5개), 키위 100g(1개), 매실원액 15g(1큰술), 젤라틴 20g
●소스 : 망고 20g(1/5개), 우유 45g(3큰술)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 주재료 |  |  | 주재료 | PARSED |  |
| INGREDIENT | : 딸기 100g(5개) | 딸기 | 100g(5개) | 주재료 | PARSED |  |
| INGREDIENT | 키위 100g(1개) | 키위 | 100g(1개) | 주재료 | PARSED |  |
| INGREDIENT | 매실원액 15g(1큰술) | 매실원액 | 15g(1큰술) | 주재료 | PARSED |  |
| INGREDIENT | 젤라틴 20g | 젤라틴 | 20g | 주재료 | PARSED |  |
| SECTION_HEADER | 소스 |  |  | 소스 | PARSED |  |
| INGREDIENT | : 망고 20g(1/5개) | 망고 | 20g(1/5개) | 소스 | PARSED |  |
| INGREDIENT | 우유 45g(3큰술) | 우유 | 45g(3큰술) | 소스 | PARSED |  |

## 14. [3289] 카레크림 두부면 파스타

- 주요 형식: `BRACKET_SECTION`
- 분류·조리법: 기타 · 볶기

원문:

```text
[ 2인분 ] 콜리플라워(200g), 양송이버섯(2개), 양파(½개), 마늘(3쪽), 무가당 두유(2컵), 두부면(1팩=100g), 바질(3장), 올리브유(1Ts), 다진 마늘(1ts), 강황가루(2Ts), 식초(1ts), 파슬리가루(1ts)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 2인분 |  |  |  | PARSED |  |
| INGREDIENT | 콜리플라워(200g) | 콜리플라워 | 200g |  | PARSED |  |
| INGREDIENT | 양송이버섯(2개) | 양송이버섯 | 2개 |  | PARSED |  |
| INGREDIENT | 양파(½개) | 양파 | ½개 |  | PARSED |  |
| INGREDIENT | 마늘(3쪽) | 마늘 | 3쪽 |  | PARSED |  |
| INGREDIENT | 무가당 두유(2컵) | 무가당 두유 | 2컵 |  | PARSED |  |
| INGREDIENT | 두부면(1팩=100g) | 두부면 | 1팩=100g |  | PARSED |  |
| INGREDIENT | 바질(3장) | 바질 | 3장 |  | PARSED |  |
| INGREDIENT | 올리브유(1Ts) | 올리브유 | 1Ts |  | PARSED |  |
| INGREDIENT | 다진 마늘(1ts) | 다진 마늘 | 1ts |  | PARSED |  |
| INGREDIENT | 강황가루(2Ts) | 강황가루 | 2Ts |  | PARSED |  |
| INGREDIENT | 식초(1ts) | 식초 | 1ts |  | PARSED |  |
| INGREDIENT | 파슬리가루(1ts) | 파슬리가루 | 1ts |  | PARSED |  |

## 15. [3274] 꽈리고추 닭강정

- 주요 형식: `BRACKET_SECTION`
- 분류·조리법: 반찬 · 볶기

원문:

```text
[ 2인분 ] 꽈리고추(2줌=100g), 양파(½개), 건고추(3개), 마늘(10쪽), 대파(1대), 닭다릿살(400g), 백후춧가루(0.3Ts), 식용유(8Ts), 참깨(0.3Ts), 전분(2Ts), 달걀흰자(1개), 굴소스(1.5Ts), 올리고당(1Ts), 다진 마늘(0.5Ts), 생강가루(0.5Ts), 후춧가루(0.25Ts)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 2인분 |  |  |  | PARSED |  |
| INGREDIENT | 꽈리고추(2줌=100g) | 꽈리고추 | 2줌=100g |  | PARSED |  |
| INGREDIENT | 양파(½개) | 양파 | ½개 |  | PARSED |  |
| INGREDIENT | 건고추(3개) | 건고추 | 3개 |  | PARSED |  |
| INGREDIENT | 마늘(10쪽) | 마늘 | 10쪽 |  | PARSED |  |
| INGREDIENT | 대파(1대) | 대파 | 1대 |  | PARSED |  |
| INGREDIENT | 닭다릿살(400g) | 닭다릿살 | 400g |  | PARSED |  |
| INGREDIENT | 백후춧가루(0.3Ts) | 백후춧가루 | 0.3Ts |  | PARSED |  |
| INGREDIENT | 식용유(8Ts) | 식용유 | 8Ts |  | PARSED |  |
| INGREDIENT | 참깨(0.3Ts) | 참깨 | 0.3Ts |  | PARSED |  |
| INGREDIENT | 전분(2Ts) | 전분 | 2Ts |  | PARSED |  |
| INGREDIENT | 달걀흰자(1개) | 달걀흰자 | 1개 |  | PARSED |  |
| INGREDIENT | 굴소스(1.5Ts) | 굴소스 | 1.5Ts |  | PARSED |  |
| INGREDIENT | 올리고당(1Ts) | 올리고당 | 1Ts |  | PARSED |  |
| INGREDIENT | 다진 마늘(0.5Ts) | 다진 마늘 | 0.5Ts |  | PARSED |  |
| INGREDIENT | 생강가루(0.5Ts) | 생강가루 | 0.5Ts |  | PARSED |  |
| INGREDIENT | 후춧가루(0.25Ts) | 후춧가루 | 0.25Ts |  | PARSED |  |

## 16. [812] 단호박 두부찜

- 주요 형식: `BRACKET_SECTION`
- 분류·조리법: 반찬 · 찌기

원문:

```text
단호박 14g, 두부 14g,마늘 1.4g, 풋고추 10.5g [소스소개] 저나트륨조림소스:간장 2.4g, 청주 1.1g, 다시물 12.3g, 맛술 0.4g, 설탕 0.4g, 소금 0.1g, 식용유 0.7
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 단호박 14g | 단호박 | 14g |  | PARSED |  |
| INGREDIENT | 두부 14g | 두부 | 14g |  | PARSED |  |
| INGREDIENT | 마늘 1.4g | 마늘 | 1.4g |  | PARSED |  |
| INGREDIENT | 풋고추 10.5g | 풋고추 | 10.5g |  | PARSED |  |
| SECTION_HEADER | 소스소개 |  |  | 소스소개 | PARSED |  |
| SECTION_HEADER | 저나트륨조림소스 |  |  | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 간장 2.4g | 간장 | 2.4g | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 청주 1.1g | 청주 | 1.1g | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 다시물 12.3g | 다시물 | 12.3g | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 맛술 0.4g | 맛술 | 0.4g | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 설탕 0.4g | 설탕 | 0.4g | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 소금 0.1g | 소금 | 0.1g | 저나트륨조림소스 | PARSED |  |
| INGREDIENT | 식용유 0.7 | 식용유 | 0.7 | 저나트륨조림소스 | PARSED |  |

## 17. [3272] 레몬연어 파피요트

- 주요 형식: `BRACKET_SECTION`
- 분류·조리법: 일품 · 찌기

원문:

```text
[ 2인분 ] 브로콜리(¼개), 애호박(½개), 레몬(½개), 양파(½개), 노랑 파프리카(¼개), 방울토마토(5개), 마늘(8쪽), 연어 필레(270g), 로즈메리(3줄기), 올리브유(1Ts), 레몬즙(3.5Ts), 올리브유(7Ts), 소금(약간), 후춧가루(약간), 다진 양파(½컵)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 2인분 |  |  |  | PARSED |  |
| INGREDIENT | 브로콜리(¼개) | 브로콜리 | ¼개 |  | PARSED |  |
| INGREDIENT | 애호박(½개) | 애호박 | ½개 |  | PARSED |  |
| INGREDIENT | 레몬(½개) | 레몬 | ½개 |  | PARSED |  |
| INGREDIENT | 양파(½개) | 양파 | ½개 |  | PARSED |  |
| INGREDIENT | 노랑 파프리카(¼개) | 노랑 파프리카 | ¼개 |  | PARSED |  |
| INGREDIENT | 방울토마토(5개) | 방울토마토 | 5개 |  | PARSED |  |
| INGREDIENT | 마늘(8쪽) | 마늘 | 8쪽 |  | PARSED |  |
| INGREDIENT | 연어 필레(270g) | 연어 필레 | 270g |  | PARSED |  |
| INGREDIENT | 로즈메리(3줄기) | 로즈메리 | 3줄기 |  | PARSED |  |
| INGREDIENT | 올리브유(1Ts) | 올리브유 | 1Ts |  | PARSED |  |
| INGREDIENT | 레몬즙(3.5Ts) | 레몬즙 | 3.5Ts |  | PARSED |  |
| INGREDIENT | 올리브유(7Ts) | 올리브유 | 7Ts |  | PARSED |  |
| INGREDIENT | 소금(약간) | 소금 | 약간 |  | PARSED |  |
| INGREDIENT | 후춧가루(약간) | 후춧가루 | 약간 |  | PARSED |  |
| INGREDIENT | 다진 양파(½컵) | 다진 양파 | ½컵 |  | PARSED |  |

## 18. [832] 도토리묵 콩국

- 주요 형식: `BRACKET_SECTION`
- 분류·조리법: 국&찌개 · 기타

원문:

```text
곤약 10g, 서리태 20g, 마늘 2g, 마늘쫑 5g, 파프리카 5g[소스소개] 저나트륨 조림소스:간장 3.4g, 설탕 2.2g, 물 20g, 청주 1.5g, 소금 0.1g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 곤약 10g | 곤약 | 10g |  | PARSED |  |
| INGREDIENT | 서리태 20g | 서리태 | 20g |  | PARSED |  |
| INGREDIENT | 마늘 2g | 마늘 | 2g |  | PARSED |  |
| INGREDIENT | 마늘쫑 5g | 마늘쫑 | 5g |  | PARSED |  |
| INGREDIENT | 파프리카 5g | 파프리카 | 5g |  | PARSED |  |
| SECTION_HEADER | 소스소개 |  |  | 소스소개 | PARSED |  |
| SECTION_HEADER | 저나트륨 조림소스 |  |  | 저나트륨 조림소스 | PARSED |  |
| INGREDIENT | 간장 3.4g | 간장 | 3.4g | 저나트륨 조림소스 | PARSED |  |
| INGREDIENT | 설탕 2.2g | 설탕 | 2.2g | 저나트륨 조림소스 | PARSED |  |
| INGREDIENT | 물 20g | 물 | 20g | 저나트륨 조림소스 | PARSED |  |
| INGREDIENT | 청주 1.5g | 청주 | 1.5g | 저나트륨 조림소스 | PARSED |  |
| INGREDIENT | 소금 0.1g | 소금 | 0.1g | 저나트륨 조림소스 | PARSED |  |

## 19. [1006] 감자 주먹밥

- 주요 형식: `BRACKET_SECTION`
- 분류·조리법: 밥 · 끓이기

원문:

```text
감자 80g, 밥 80g, 당근다진것 20g, 시금치 20g, 잔멸치 5g, 삶은 달걀 노른자 5g, 검은깨 1g, 흰깨 2g[밥양념] 참기름 2g, 소금적당량, 흰 후춧가루 적당량
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 감자 80g | 감자 | 80g |  | PARSED |  |
| INGREDIENT | 밥 80g | 밥 | 80g |  | PARSED |  |
| INGREDIENT | 당근다진것 20g | 당근다진것 | 20g |  | PARSED |  |
| INGREDIENT | 시금치 20g | 시금치 | 20g |  | PARSED |  |
| INGREDIENT | 잔멸치 5g | 잔멸치 | 5g |  | PARSED |  |
| INGREDIENT | 삶은 달걀 노른자 5g | 삶은 달걀 노른자 | 5g |  | PARSED |  |
| INGREDIENT | 검은깨 1g | 검은깨 | 1g |  | PARSED |  |
| INGREDIENT | 흰깨 2g | 흰깨 | 2g |  | PARSED |  |
| SECTION_HEADER | 밥양념 |  |  | 밥양념 | PARSED |  |
| INGREDIENT | 참기름 2g | 참기름 | 2g | 밥양념 | PARSED |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 | 밥양념 | PARSED |  |
| INGREDIENT | 흰 후춧가루 적당량 | 흰 후춧가루 | 적당량 | 밥양념 | PARSED |  |

## 20. [546] 오징어토마토초무침

- 주요 형식: `COLON_SECTION`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
오징어(100g), 미나리(20g), 소금(0.3g), 토마토(50g)
양파(20g), 청고추(10g), 홍고추(10g), 대파(10g)
당근(20g), 통깨(5g)
- 양념장 : 토마토(50g), 고추장(20g), 식초(10g)
생강즙(10g), 올리고당(20g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 오징어(100g) | 오징어 | 100g |  | PARSED |  |
| INGREDIENT | 미나리(20g) | 미나리 | 20g |  | PARSED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g |  | PARSED |  |
| INGREDIENT | 토마토(50g) | 토마토 | 50g |  | PARSED |  |
| INGREDIENT | 양파(20g) | 양파 | 20g |  | PARSED |  |
| INGREDIENT | 청고추(10g) | 청고추 | 10g |  | PARSED |  |
| INGREDIENT | 홍고추(10g) | 홍고추 | 10g |  | PARSED |  |
| INGREDIENT | 대파(10g) | 대파 | 10g |  | PARSED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g |  | PARSED |  |
| INGREDIENT | 통깨(5g) | 통깨 | 5g |  | PARSED |  |
| SECTION_HEADER | 양념장 |  |  | 양념장 | PARSED |  |
| INGREDIENT | 토마토(50g) | 토마토 | 50g | 양념장 | PARSED |  |
| INGREDIENT | 고추장(20g) | 고추장 | 20g | 양념장 | PARSED |  |
| INGREDIENT | 식초(10g) | 식초 | 10g | 양념장 | PARSED |  |
| INGREDIENT | 생강즙(10g) | 생강즙 | 10g | 양념장 | PARSED |  |
| INGREDIENT | 올리고당(20g) | 올리고당 | 20g | 양념장 | PARSED |  |

## 21. [521] 양배추버섯말이

- 주요 형식: `COLON_SECTION`
- 분류·조리법: 반찬 · 찌기

원문:

```text
양배추(120g), 미나리(20g), 느타리버섯(30g), 표고버섯(20g)
팽이버섯(20g), 당근(30g), 오이(30g), 소금(1g)
소고기(100g), 파(10g), 마늘(10g), 참기름(5g), 설탕(20g)
- 양념장 : 저염간장(20g), 맛술(10g), 참기름(5g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 양배추(120g) | 양배추 | 120g |  | PARSED |  |
| INGREDIENT | 미나리(20g) | 미나리 | 20g |  | PARSED |  |
| INGREDIENT | 느타리버섯(30g) | 느타리버섯 | 30g |  | PARSED |  |
| INGREDIENT | 표고버섯(20g) | 표고버섯 | 20g |  | PARSED |  |
| INGREDIENT | 팽이버섯(20g) | 팽이버섯 | 20g |  | PARSED |  |
| INGREDIENT | 당근(30g) | 당근 | 30g |  | PARSED |  |
| INGREDIENT | 오이(30g) | 오이 | 30g |  | PARSED |  |
| INGREDIENT | 소금(1g) | 소금 | 1g |  | PARSED |  |
| INGREDIENT | 소고기(100g) | 소고기 | 100g |  | PARSED |  |
| INGREDIENT | 파(10g) | 파 | 10g |  | PARSED |  |
| INGREDIENT | 마늘(10g) | 마늘 | 10g |  | PARSED |  |
| INGREDIENT | 참기름(5g) | 참기름 | 5g |  | PARSED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g |  | PARSED |  |
| SECTION_HEADER | 양념장 |  |  | 양념장 | PARSED |  |
| INGREDIENT | 저염간장(20g) | 저염간장 | 20g | 양념장 | PARSED |  |
| INGREDIENT | 맛술(10g) | 맛술 | 10g | 양념장 | PARSED |  |
| INGREDIENT | 참기름(5g) | 참기름 | 5g | 양념장 | PARSED |  |

## 22. [352] 닭가슴살샌드스테이크

- 주요 형식: `COLON_SECTION`
- 분류·조리법: 반찬 · 굽기

원문:

```text
닭가슴살 150g, 시금치 30g, 양파 60g, 콜리플라워 30g
브로콜리 100g, 양송이 30g, 방울토마토 100g,
닭육수 200g, 다진마늘 5g, 버터 15g, 흰후추 1g, 올리브오일 15g
소스 : 버터 5g, 꿀 30g, 오렌지주스 200g, 레몬즙 15g, 흰후추 1g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살 150g | 닭가슴살 | 150g |  | PARSED |  |
| INGREDIENT | 시금치 30g | 시금치 | 30g |  | PARSED |  |
| INGREDIENT | 양파 60g | 양파 | 60g |  | PARSED |  |
| INGREDIENT | 콜리플라워 30g | 콜리플라워 | 30g |  | PARSED |  |
| INGREDIENT | 브로콜리 100g | 브로콜리 | 100g |  | PARSED |  |
| INGREDIENT | 양송이 30g | 양송이 | 30g |  | PARSED |  |
| INGREDIENT | 방울토마토 100g | 방울토마토 | 100g |  | PARSED |  |
| INGREDIENT | 닭육수 200g | 닭육수 | 200g |  | PARSED |  |
| INGREDIENT | 다진마늘 5g | 다진마늘 | 5g |  | PARSED |  |
| INGREDIENT | 버터 15g | 버터 | 15g |  | PARSED |  |
| INGREDIENT | 흰후추 1g | 흰후추 | 1g |  | PARSED |  |
| INGREDIENT | 올리브오일 15g | 올리브오일 | 15g |  | PARSED |  |
| SECTION_HEADER | 소스 |  |  | 소스 | PARSED |  |
| INGREDIENT | : 버터 5g | 버터 | 5g | 소스 | PARSED |  |
| INGREDIENT | 꿀 30g | 꿀 | 30g | 소스 | PARSED |  |
| INGREDIENT | 오렌지주스 200g | 오렌지주스 | 200g | 소스 | PARSED |  |
| INGREDIENT | 레몬즙 15g | 레몬즙 | 15g | 소스 | PARSED |  |
| INGREDIENT | 흰후추 1g | 흰후추 | 1g | 소스 | PARSED |  |

## 23. [368] 두부청국장죽

- 주요 형식: `COLON_SECTION`
- 분류·조리법: 밥 · 끓이기

원문:

```text
청국장가루 20g, 두부 60g, 밥 150g, 표고버섯 12g, 당근 20g, 애호박 25g
양념장 : 다진쇠고기 30g, 참기름 15g, 맛간장 10g, 버섯마늘소금 1g
흰후추 1g, 다진마늘 10g, 다진대파 7g, 흑임자 1g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 청국장가루 20g | 청국장가루 | 20g |  | PARSED |  |
| INGREDIENT | 두부 60g | 두부 | 60g |  | PARSED |  |
| INGREDIENT | 밥 150g | 밥 | 150g |  | PARSED |  |
| INGREDIENT | 표고버섯 12g | 표고버섯 | 12g |  | PARSED |  |
| INGREDIENT | 당근 20g | 당근 | 20g |  | PARSED |  |
| INGREDIENT | 애호박 25g | 애호박 | 25g |  | PARSED |  |
| SECTION_HEADER | 양념장 |  |  | 양념장 | PARSED |  |
| INGREDIENT | : 다진쇠고기 30g | 다진쇠고기 | 30g | 양념장 | PARSED |  |
| INGREDIENT | 참기름 15g | 참기름 | 15g | 양념장 | PARSED |  |
| INGREDIENT | 맛간장 10g | 맛간장 | 10g | 양념장 | PARSED |  |
| INGREDIENT | 버섯마늘소금 1g | 버섯마늘소금 | 1g | 양념장 | PARSED |  |
| INGREDIENT | 흰후추 1g | 흰후추 | 1g | 양념장 | PARSED |  |
| INGREDIENT | 다진마늘 10g | 다진마늘 | 10g | 양념장 | PARSED |  |
| INGREDIENT | 다진대파 7g | 다진대파 | 7g | 양념장 | PARSED |  |
| INGREDIENT | 흑임자 1g | 흑임자 | 1g | 양념장 | PARSED |  |

## 24. [359] 효도강정

- 주요 형식: `COLON_SECTION`
- 분류·조리법: 후식 · 끓이기

원문:

```text
볶은현미 25g, 볶은율무 25g, 볶은수수 25g, 혼합견과 50g, 흑임자 10g
소스 : 올리고당 25g, 설탕 25g, 기름 10g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 볶은현미 25g | 볶은현미 | 25g |  | PARSED |  |
| INGREDIENT | 볶은율무 25g | 볶은율무 | 25g |  | PARSED |  |
| INGREDIENT | 볶은수수 25g | 볶은수수 | 25g |  | PARSED |  |
| INGREDIENT | 혼합견과 50g | 혼합견과 | 50g |  | PARSED |  |
| INGREDIENT | 흑임자 10g | 흑임자 | 10g |  | PARSED |  |
| SECTION_HEADER | 소스 |  |  | 소스 | PARSED |  |
| INGREDIENT | : 올리고당 25g | 올리고당 | 25g | 소스 | PARSED |  |
| INGREDIENT | 설탕 25g | 설탕 | 25g | 소스 | PARSED |  |
| INGREDIENT | 기름 10g | 기름 | 10g | 소스 | PARSED |  |

## 25. [435] 크림닭

- 주요 형식: `COLON_SECTION`
- 분류·조리법: 반찬 · 볶기

원문:

```text
닭가슴살(120g), 우유(100g), 소금(0.5g), 후춧가루(0.02g)
밀가루(10g), 달걀(50g), 빵가루(20g), 튀김기름(100g)
양송이버섯(30g), 양파(20g), 버터(10g), 크림소스(20g)
캐슈넛(20g), 생크림(20g), 모짜렐라치즈(20g)
- 곁들임 : 어린잎(10g), 파슬리가루(0.5g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살(120g) | 닭가슴살 | 120g |  | PARSED |  |
| INGREDIENT | 우유(100g) | 우유 | 100g |  | PARSED |  |
| INGREDIENT | 소금(0.5g) | 소금 | 0.5g |  | PARSED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g |  | PARSED |  |
| INGREDIENT | 밀가루(10g) | 밀가루 | 10g |  | PARSED |  |
| INGREDIENT | 달걀(50g) | 달걀 | 50g |  | PARSED |  |
| INGREDIENT | 빵가루(20g) | 빵가루 | 20g |  | PARSED |  |
| INGREDIENT | 튀김기름(100g) | 튀김기름 | 100g |  | PARSED |  |
| INGREDIENT | 양송이버섯(30g) | 양송이버섯 | 30g |  | PARSED |  |
| INGREDIENT | 양파(20g) | 양파 | 20g |  | PARSED |  |
| INGREDIENT | 버터(10g) | 버터 | 10g |  | PARSED |  |
| INGREDIENT | 크림소스(20g) | 크림소스 | 20g |  | PARSED |  |
| INGREDIENT | 캐슈넛(20g) | 캐슈넛 | 20g |  | PARSED |  |
| INGREDIENT | 생크림(20g) | 생크림 | 20g |  | PARSED |  |
| INGREDIENT | 모짜렐라치즈(20g) | 모짜렐라치즈 | 20g |  | PARSED |  |
| SECTION_HEADER | 곁들임 |  |  | 곁들임 | PARSED |  |
| INGREDIENT | 어린잎(10g) | 어린잎 | 10g | 곁들임 | PARSED |  |
| INGREDIENT | 파슬리가루(0.5g) | 파슬리가루 | 0.5g | 곁들임 | PARSED |  |

## 26. [919] 버섯 리조또

- 주요 형식: `BARE_AMOUNT`
- 분류·조리법: 밥 · 끓이기

원문:

```text
쌀 70g, 양송이버섯 15g, 마늘다진것 2g, 닭육수 180g, 파슬리다진것 2g, 타임다진것 0.5, 올리브오일 1.5g, 파마산치즈 3g, 버터 1g, 소금적당량, 후추적당량
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 쌀 70g | 쌀 | 70g |  | PARSED |  |
| INGREDIENT | 양송이버섯 15g | 양송이버섯 | 15g |  | PARSED |  |
| INGREDIENT | 마늘다진것 2g | 마늘다진것 | 2g |  | PARSED |  |
| INGREDIENT | 닭육수 180g | 닭육수 | 180g |  | PARSED |  |
| INGREDIENT | 파슬리다진것 2g | 파슬리다진것 | 2g |  | PARSED |  |
| INGREDIENT | 타임다진것 0.5 | 타임다진것 | 0.5 |  | PARSED |  |
| INGREDIENT | 올리브오일 1.5g | 올리브오일 | 1.5g |  | PARSED |  |
| INGREDIENT | 파마산치즈 3g | 파마산치즈 | 3g |  | PARSED |  |
| INGREDIENT | 버터 1g | 버터 | 1g |  | PARSED |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 |  | PARSED |  |
| INGREDIENT | 후추적당량 | 후추 | 적당량 |  | PARSED |  |

## 27. [755] 잔멸치땅콩볶음

- 주요 형식: `BARE_AMOUNT`
- 분류·조리법: 반찬 · 볶기

원문:

```text
땅콩 10, 잔멸치 10, 맛술 2.5, 올리브유 2, 건홍고추 1, 참기름 1, 콩기름 1, 다진 마늘 1, 굴소스 0.3, 두반장 1, 물엿 6, 통깨 0.5
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 땅콩 10 | 땅콩 | 10 |  | PARSED |  |
| INGREDIENT | 잔멸치 10 | 잔멸치 | 10 |  | PARSED |  |
| INGREDIENT | 맛술 2.5 | 맛술 | 2.5 |  | PARSED |  |
| INGREDIENT | 올리브유 2 | 올리브유 | 2 |  | PARSED |  |
| INGREDIENT | 건홍고추 1 | 건홍고추 | 1 |  | PARSED |  |
| INGREDIENT | 참기름 1 | 참기름 | 1 |  | PARSED |  |
| INGREDIENT | 콩기름 1 | 콩기름 | 1 |  | PARSED |  |
| INGREDIENT | 다진 마늘 1 | 다진 마늘 | 1 |  | PARSED |  |
| INGREDIENT | 굴소스 0.3 | 굴소스 | 0.3 |  | PARSED |  |
| INGREDIENT | 두반장 1 | 두반장 | 1 |  | PARSED |  |
| INGREDIENT | 물엿 6 | 물엿 | 6 |  | PARSED |  |
| INGREDIENT | 통깨 0.5 | 통깨 | 0.5 |  | PARSED |  |

## 28. [750] 콩비지완자탕

- 주요 형식: `BARE_AMOUNT`
- 분류·조리법: 국&찌개 · 끓이기

원문:

```text
완자: 콩비지 50, 다진 돼지고기(기름기 없는 부위) 25, 깍두기 5, 새우젓 2.5, 계란 5, 감자전분 10, 후추 0.02, 다진 파 4, 다진 마늘 2 국물: 멸치다시마국물(물 300, 건멸치 2.5, 건다시마 2), 청경채 20, 어슷 썬 대파 5, 다진 마늘 1, 국간장 5
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 완자 |  |  | 완자 | PARSED |  |
| INGREDIENT | 콩비지 50 | 콩비지 | 50 | 완자 | PARSED |  |
| INGREDIENT | 다진 돼지고기(기름기 없는 부위) 25 | 다진 돼지고기(기름기 없는 부위) | 25 | 완자 | PARSED |  |
| INGREDIENT | 깍두기 5 | 깍두기 | 5 | 완자 | PARSED |  |
| INGREDIENT | 새우젓 2.5 | 새우젓 | 2.5 | 완자 | PARSED |  |
| INGREDIENT | 계란 5 | 계란 | 5 | 완자 | PARSED |  |
| INGREDIENT | 감자전분 10 | 감자전분 | 10 | 완자 | PARSED |  |
| INGREDIENT | 후추 0.02 | 후추 | 0.02 | 완자 | PARSED |  |
| INGREDIENT | 다진 파 4 | 다진 파 | 4 | 완자 | PARSED |  |
| INGREDIENT | 다진 마늘 2 | 다진 마늘 | 2 | 완자 | PARSED |  |
| SECTION_HEADER | 국물 |  |  | 국물 | PARSED |  |
| INGREDIENT | 멸치다시마국물(물 300, 건멸치 2.5, 건다시마 2) | 멸치다시마국물(물 300, 건멸치 2.5, 건다시마 2) |  | 국물 | PARSED |  |
| INGREDIENT | 청경채 20 | 청경채 | 20 | 국물 | PARSED |  |
| INGREDIENT | 어슷 썬 대파 5 | 어슷 썬 대파 | 5 | 국물 | PARSED |  |
| INGREDIENT | 다진 마늘 1 | 다진 마늘 | 1 | 국물 | PARSED |  |
| INGREDIENT | 국간장 5 | 국간장 | 5 | 국물 | PARSED |  |

## 29. [757] 해초탕수

- 주요 형식: `BARE_AMOUNT`
- 분류·조리법: 반찬 · 튀기기

원문:

```text
불린 미역(혹은 물미역) 7, 파래(생것) 10, 김 1.3, 양파 7, 유자청 15, 물 20, 다진 파 4, 다진 마늘 1, 감자전분 10, 계란 7, 콩기름 4
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 불린 미역(혹은 물미역) 7 | 불린 미역(혹은 물미역) | 7 |  | PARSED |  |
| INGREDIENT | 파래(생것) 10 | 파래(생것) | 10 |  | PARSED |  |
| INGREDIENT | 김 1.3 | 김 | 1.3 |  | PARSED |  |
| INGREDIENT | 양파 7 | 양파 | 7 |  | PARSED |  |
| INGREDIENT | 유자청 15 | 유자청 | 15 |  | PARSED |  |
| INGREDIENT | 물 20 | 물 | 20 |  | PARSED |  |
| INGREDIENT | 다진 파 4 | 다진 파 | 4 |  | PARSED |  |
| INGREDIENT | 다진 마늘 1 | 다진 마늘 | 1 |  | PARSED |  |
| INGREDIENT | 감자전분 10 | 감자전분 | 10 |  | PARSED |  |
| INGREDIENT | 계란 7 | 계란 | 7 |  | PARSED |  |
| INGREDIENT | 콩기름 4 | 콩기름 | 4 |  | PARSED |  |

## 30. [759] 호두떡볶이

- 주요 형식: `BARE_AMOUNT`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
호두 15, 올리브유 4, 떡볶이 떡 80, 올리고당 20, 간장 1.5, 검정깨(볶은 것) 0.5
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 호두 15 | 호두 | 15 |  | PARSED |  |
| INGREDIENT | 올리브유 4 | 올리브유 | 4 |  | PARSED |  |
| INGREDIENT | 떡볶이 떡 80 | 떡볶이 떡 | 80 |  | PARSED |  |
| INGREDIENT | 올리고당 20 | 올리고당 | 20 |  | PARSED |  |
| INGREDIENT | 간장 1.5 | 간장 | 1.5 |  | PARSED |  |
| INGREDIENT | 검정깨(볶은 것) 0.5 | 검정깨(볶은 것) | 0.5 |  | PARSED |  |

## 31. [816] 버섯 굴소스 볶음

- 주요 형식: `ALTERNATIVE_OR_MULTI`
- 분류·조리법: 반찬 · 볶기

원문:

```text
표고버섯 5g, 양송이버섯 10g, 느타리버섯 10g, 팽이버섯 5g, 새송이버섯 10g, 식용유 2g [소스소개]굴소스:굴소스 0.3g, 간장 0.3g, 마늘다진것 1g, 물 5g, 참기름 0.6g, 부추 또는 실파 10g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 표고버섯 5g | 표고버섯 | 5g |  | PARSED |  |
| INGREDIENT | 양송이버섯 10g | 양송이버섯 | 10g |  | PARSED |  |
| INGREDIENT | 느타리버섯 10g | 느타리버섯 | 10g |  | PARSED |  |
| INGREDIENT | 팽이버섯 5g | 팽이버섯 | 5g |  | PARSED |  |
| INGREDIENT | 새송이버섯 10g | 새송이버섯 | 10g |  | PARSED |  |
| INGREDIENT | 식용유 2g | 식용유 | 2g |  | PARSED |  |
| SECTION_HEADER | 소스소개 |  |  | 소스소개 | PARSED |  |
| SECTION_HEADER | 굴소스 |  |  | 굴소스 | PARSED |  |
| INGREDIENT | 굴소스 0.3g | 굴소스 | 0.3g | 굴소스 | PARSED |  |
| INGREDIENT | 간장 0.3g | 간장 | 0.3g | 굴소스 | PARSED |  |
| INGREDIENT | 마늘다진것 1g | 마늘다진것 | 1g | 굴소스 | PARSED |  |
| INGREDIENT | 물 5g | 물 | 5g | 굴소스 | PARSED |  |
| INGREDIENT | 참기름 0.6g | 참기름 | 0.6g | 굴소스 | PARSED |  |
| ALTERNATIVE_GROUP | 부추 또는 실파 10g | 부추 또는 실파 / 선택지=부추, 실파 | 10g | 굴소스 | PARSED |  |

## 32. [3265] 카레삼겹살 파니니

- 주요 형식: `ALTERNATIVE_OR_MULTI`
- 분류·조리법: 기타 · 볶기

원문:

```text
[ 2인분 ] 방울토마토(4개), 아보카도(1개), 로메인(4장), 양파(¼개), 대파(15cm), 미나리(⅓줌=50g), 마늘(5쪽), 대패삼겹살(100g), 치아바타(2개), 올리브유(0.5Ts), 후춧가루(약간), 간장(1Ts), 꿀(1Ts), 카레가루(1Ts), 고운 고춧가루(0.3Ts), 플레인 요거트(2Ts) + 꿀(1Ts)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SERVING_META | 2인분 |  |  |  | PARSED |  |
| INGREDIENT | 방울토마토(4개) | 방울토마토 | 4개 |  | PARSED |  |
| INGREDIENT | 아보카도(1개) | 아보카도 | 1개 |  | PARSED |  |
| INGREDIENT | 로메인(4장) | 로메인 | 4장 |  | PARSED |  |
| INGREDIENT | 양파(¼개) | 양파 | ¼개 |  | PARSED |  |
| INGREDIENT | 대파(15cm) | 대파 | 15cm |  | PARSED |  |
| INGREDIENT | 미나리(⅓줌=50g) | 미나리 | ⅓줌=50g |  | PARSED |  |
| INGREDIENT | 마늘(5쪽) | 마늘 | 5쪽 |  | PARSED |  |
| INGREDIENT | 대패삼겹살(100g) | 대패삼겹살 | 100g |  | PARSED |  |
| INGREDIENT | 치아바타(2개) | 치아바타 | 2개 |  | PARSED |  |
| INGREDIENT | 올리브유(0.5Ts) | 올리브유 | 0.5Ts |  | PARSED |  |
| INGREDIENT | 후춧가루(약간) | 후춧가루 | 약간 |  | PARSED |  |
| INGREDIENT | 간장(1Ts) | 간장 | 1Ts |  | PARSED |  |
| INGREDIENT | 꿀(1Ts) | 꿀 | 1Ts |  | PARSED |  |
| INGREDIENT | 카레가루(1Ts) | 카레가루 | 1Ts |  | PARSED |  |
| INGREDIENT | 고운 고춧가루(0.3Ts) | 고운 고춧가루 | 0.3Ts |  | PARSED |  |
| COMPOSITE_FORMULA_HOLD | 플레인 요거트(2Ts) + 꿀(1Ts) | 플레인 요거트 | 2Ts) + 꿀(1Ts |  | HOLD · PLUS_COMPOSITE_EXPRESSION_UNRESOLVED |  |

## 33. [3771] 곤드레야 순두부 아란치니

- 주요 형식: `ALTERNATIVE_OR_MULTI`
- 분류·조리법: 일품 · 튀기기

원문:

```text
주재료 
다진 돼지고기 100g, 순두부 100g, 건곤드레나물 15g,
현미밥 200g, 다진 마늘 35g, 감자전분 50g, 밀가루 50g, 달걀 50g,
빵가루 50g, 대파 30g, 참외 50g

양념 
참기름 30g, 올리브유 50g, 레몬즙 30g, 후추 5g, 쌈장 15g,
알룰로스 30g, 식용유 200g, 간장 5g, 전분물 60g(전분 30g + 물 30ml)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| SECTION_HEADER | 주재료 |  |  | 주재료 | PARSED |  |
| INGREDIENT | 다진 돼지고기 100g | 다진 돼지고기 | 100g | 주재료 | PARSED |  |
| INGREDIENT | 순두부 100g | 순두부 | 100g | 주재료 | PARSED |  |
| INGREDIENT | 건곤드레나물 15g | 건곤드레나물 | 15g | 주재료 | PARSED |  |
| INGREDIENT | 현미밥 200g | 현미밥 | 200g | 주재료 | PARSED |  |
| INGREDIENT | 다진 마늘 35g | 다진 마늘 | 35g | 주재료 | PARSED |  |
| INGREDIENT | 감자전분 50g | 감자전분 | 50g | 주재료 | PARSED |  |
| INGREDIENT | 밀가루 50g | 밀가루 | 50g | 주재료 | PARSED |  |
| INGREDIENT | 달걀 50g | 달걀 | 50g | 주재료 | PARSED |  |
| INGREDIENT | 빵가루 50g | 빵가루 | 50g | 주재료 | PARSED |  |
| INGREDIENT | 대파 30g | 대파 | 30g | 주재료 | PARSED |  |
| INGREDIENT | 참외 50g | 참외 | 50g | 주재료 | PARSED |  |
| SECTION_HEADER | 양념 |  |  | 양념 | PARSED |  |
| INGREDIENT | 참기름 30g | 참기름 | 30g | 양념 | PARSED |  |
| INGREDIENT | 올리브유 50g | 올리브유 | 50g | 양념 | PARSED |  |
| INGREDIENT | 레몬즙 30g | 레몬즙 | 30g | 양념 | PARSED |  |
| INGREDIENT | 후추 5g | 후추 | 5g | 양념 | PARSED |  |
| INGREDIENT | 쌈장 15g | 쌈장 | 15g | 양념 | PARSED |  |
| INGREDIENT | 알룰로스 30g | 알룰로스 | 30g | 양념 | PARSED |  |
| INGREDIENT | 식용유 200g | 식용유 | 200g | 양념 | PARSED |  |
| INGREDIENT | 간장 5g | 간장 | 5g | 양념 | PARSED |  |
| COMPOSITE_FORMULA_HOLD | 전분물 60g(전분 30g + 물 30ml) | 전분물 | 60g(전분 30g + 물 30ml) | 양념 | HOLD · PLUS_COMPOSITE_EXPRESSION_UNRESOLVED |  |

## 34. [914] 돼지고기 토마토 두부볶음

- 주요 형식: `APPROXIMATE_AMOUNT`
- 분류·조리법: 반찬 · 볶기

원문:

```text
돼지고기목살 30g, 두부 30g, 토마토 50g, 생강다진것 5g, 파다진것 5g, 땅콩기름 5g, 간장 5g, 닭육수 10g, 물전분 10g, 소금적당량
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 돼지고기목살 30g | 돼지고기목살 | 30g |  | PARSED |  |
| INGREDIENT | 두부 30g | 두부 | 30g |  | PARSED |  |
| INGREDIENT | 토마토 50g | 토마토 | 50g |  | PARSED |  |
| INGREDIENT | 생강다진것 5g | 생강다진것 | 5g |  | PARSED |  |
| INGREDIENT | 파다진것 5g | 파다진것 | 5g |  | PARSED |  |
| INGREDIENT | 땅콩기름 5g | 땅콩기름 | 5g |  | PARSED |  |
| INGREDIENT | 간장 5g | 간장 | 5g |  | PARSED |  |
| INGREDIENT | 닭육수 10g | 닭육수 | 10g |  | PARSED |  |
| INGREDIENT | 물전분 10g | 물전분 | 10g |  | PARSED |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 |  | PARSED |  |

## 35. [944] 유부 달걀찜

- 주요 형식: `APPROXIMATE_AMOUNT`
- 분류·조리법: 반찬 · 찌기

원문:

```text
유부 8g, 달걀 30g, 당근 7g, 멸치 육수 50g, 간장 3g, 설탕 2g, 소금적당량
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 유부 8g | 유부 | 8g |  | PARSED |  |
| INGREDIENT | 달걀 30g | 달걀 | 30g |  | PARSED |  |
| INGREDIENT | 당근 7g | 당근 | 7g |  | PARSED |  |
| INGREDIENT | 멸치 육수 50g | 멸치 육수 | 50g |  | PARSED |  |
| INGREDIENT | 간장 3g | 간장 | 3g |  | PARSED |  |
| INGREDIENT | 설탕 2g | 설탕 | 2g |  | PARSED |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 |  | PARSED |  |

## 36. [1023] 씨앗죽

- 주요 형식: `APPROXIMATE_AMOUNT`
- 분류·조리법: 밥 · 끓이기

원문:

```text
쌀 30g, 참깨 3g, 통아몬드 4g, 땅콩 4g, 호박씨 4g, 물 90g, 소금 적당량
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 쌀 30g | 쌀 | 30g |  | PARSED |  |
| INGREDIENT | 참깨 3g | 참깨 | 3g |  | PARSED |  |
| INGREDIENT | 통아몬드 4g | 통아몬드 | 4g |  | PARSED |  |
| INGREDIENT | 땅콩 4g | 땅콩 | 4g |  | PARSED |  |
| INGREDIENT | 호박씨 4g | 호박씨 | 4g |  | PARSED |  |
| INGREDIENT | 물 90g | 물 | 90g |  | PARSED |  |
| INGREDIENT | 소금 적당량 | 소금 | 적당량 |  | PARSED |  |

## 37. [3244] 치즈 단호박

- 주요 형식: `APPROXIMATE_AMOUNT`
- 분류·조리법: 일품 · 찌기

원문:

```text
단호박(1개=800g), 달걀(1개), 맛술(1T), 우유(1T), 모차렐라치즈(30g), 그라나파다노치즈(1Ts), 아몬드 플레이크(2Ts), 꿀(1Ts), 파슬리가루(약간)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 단호박(1개=800g) | 단호박 | 1개=800g |  | PARSED |  |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 |  | PARSED |  |
| INGREDIENT | 맛술(1T) | 맛술 | 1T |  | PARSED |  |
| INGREDIENT | 우유(1T) | 우유 | 1T |  | PARSED |  |
| INGREDIENT | 모차렐라치즈(30g) | 모차렐라치즈 | 30g |  | PARSED |  |
| INGREDIENT | 그라나파다노치즈(1Ts) | 그라나파다노치즈 | 1Ts |  | PARSED |  |
| INGREDIENT | 아몬드 플레이크(2Ts) | 아몬드 플레이크 | 2Ts |  | PARSED |  |
| INGREDIENT | 꿀(1Ts) | 꿀 | 1Ts |  | PARSED |  |
| INGREDIENT | 파슬리가루(약간) | 파슬리가루 | 약간 |  | PARSED |  |

## 38. [607] 체리젤리를 곁들인 고구마무스

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 후식 · 끓이기

원문:

```text
체리(50g), 고구마(150g), 화이트 초콜릿(50g), 판젤라틴(1장),
피스타치오(20g), 헤이즐넛(20g), 캐슈넛(20g), 호두(20g),
아몬드(20g), 라즈베리(20g), 건포도(20g), 애플민트(2g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 체리(50g) | 체리 | 50g |  | PARSED |  |
| INGREDIENT | 고구마(150g) | 고구마 | 150g |  | PARSED |  |
| INGREDIENT | 화이트 초콜릿(50g) | 화이트 초콜릿 | 50g |  | PARSED |  |
| INGREDIENT | 판젤라틴(1장) | 판젤라틴 | 1장 |  | PARSED |  |
| INGREDIENT | 피스타치오(20g) | 피스타치오 | 20g |  | PARSED |  |
| INGREDIENT | 헤이즐넛(20g) | 헤이즐넛 | 20g |  | PARSED |  |
| INGREDIENT | 캐슈넛(20g) | 캐슈넛 | 20g |  | PARSED |  |
| INGREDIENT | 호두(20g) | 호두 | 20g |  | PARSED |  |
| INGREDIENT | 아몬드(20g) | 아몬드 | 20g |  | PARSED |  |
| INGREDIENT | 라즈베리(20g) | 라즈베리 | 20g |  | PARSED |  |
| INGREDIENT | 건포도(20g) | 건포도 | 20g |  | PARSED |  |
| INGREDIENT | 애플민트(2g) | 애플민트 | 2g |  | PARSED |  |

## 39. [522] 단호박떡갈비

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 반찬 · 찌기

원문:

```text
단호박(150g), 육수(100g), 다진소고기(100g)
다진 파(10g), 다진 마늘(10g), 다진 양파(30g)
참기름(5g), 저염간장(10g), 후춧가루(0.2g)
매실액(10g), 찹쌀가루(20g), 설탕(10g), 잣(10g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 단호박(150g) | 단호박 | 150g |  | PARSED |  |
| INGREDIENT | 육수(100g) | 육수 | 100g |  | PARSED |  |
| INGREDIENT | 다진소고기(100g) | 다진소고기 | 100g |  | PARSED |  |
| INGREDIENT | 다진 파(10g) | 다진 파 | 10g |  | PARSED |  |
| INGREDIENT | 다진 마늘(10g) | 다진 마늘 | 10g |  | PARSED |  |
| INGREDIENT | 다진 양파(30g) | 다진 양파 | 30g |  | PARSED |  |
| INGREDIENT | 참기름(5g) | 참기름 | 5g |  | PARSED |  |
| INGREDIENT | 저염간장(10g) | 저염간장 | 10g |  | PARSED |  |
| INGREDIENT | 후춧가루(0.2g) | 후춧가루 | 0.2g |  | PARSED |  |
| INGREDIENT | 매실액(10g) | 매실액 | 10g |  | PARSED |  |
| INGREDIENT | 찹쌀가루(20g) | 찹쌀가루 | 20g |  | PARSED |  |
| INGREDIENT | 설탕(10g) | 설탕 | 10g |  | PARSED |  |
| INGREDIENT | 잣(10g) | 잣 | 10g |  | PARSED |  |

## 40. [648] 단호박 된장매쉬와 해물굴림만두

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 일품 · 찌기

원문:

```text
소고기(우둔살, 50g), 새우(3마리), 흰살생선(100g),
단호박(1/2개), 고구마(50g), 녹말(10g), 달걀(1개),
된장(30g), 소금(0.1g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소고기(우둔살, 50g) | 소고기 | 50g |  | PARSED |  |
| INGREDIENT | 새우(3마리) | 새우 | 3마리 |  | PARSED |  |
| INGREDIENT | 흰살생선(100g) | 흰살생선 | 100g |  | PARSED |  |
| INGREDIENT | 단호박(1/2개) | 단호박 | 1/2개 |  | PARSED |  |
| INGREDIENT | 고구마(50g) | 고구마 | 50g |  | PARSED |  |
| INGREDIENT | 녹말(10g) | 녹말 | 10g |  | PARSED |  |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 |  | PARSED |  |
| INGREDIENT | 된장(30g) | 된장 | 30g |  | PARSED |  |
| INGREDIENT | 소금(0.1g) | 소금 | 0.1g |  | PARSED |  |

## 41. [662] 소금없는 초밥

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 밥 · 끓이기

원문:

```text
참치(100g), 파프리카(50g), 아스파라거스(3개), 표고버섯(2개),
달걀(2개), 밥(200g), 김(10g), 다시마(100g), 무(30g),
가쓰오부시(20g), 와사비(20g), 식초(20g), 설탕(20g),
소금(0.1g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 참치(100g) | 참치 | 100g |  | PARSED |  |
| INGREDIENT | 파프리카(50g) | 파프리카 | 50g |  | PARSED |  |
| INGREDIENT | 아스파라거스(3개) | 아스파라거스 | 3개 |  | PARSED |  |
| INGREDIENT | 표고버섯(2개) | 표고버섯 | 2개 |  | PARSED |  |
| INGREDIENT | 달걀(2개) | 달걀 | 2개 |  | PARSED |  |
| INGREDIENT | 밥(200g) | 밥 | 200g |  | PARSED |  |
| INGREDIENT | 김(10g) | 김 | 10g |  | PARSED |  |
| INGREDIENT | 다시마(100g) | 다시마 | 100g |  | PARSED |  |
| INGREDIENT | 무(30g) | 무 | 30g |  | PARSED |  |
| INGREDIENT | 가쓰오부시(20g) | 가쓰오부시 | 20g |  | PARSED |  |
| INGREDIENT | 와사비(20g) | 와사비 | 20g |  | PARSED |  |
| INGREDIENT | 식초(20g) | 식초 | 20g |  | PARSED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g |  | PARSED |  |
| INGREDIENT | 소금(0.1g) | 소금 | 0.1g |  | PARSED |  |

## 42. [645] 겨자소스로 구운 산마샐러드

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 반찬 · 굽기

원문:

```text
산마(100g), 참나물(20g), 돈나물(20g), 토마토(100g),
레디쉬(1개), 어린잎(10g), 저염간장(20g), 식초(10g),
설탕(20g), 겨자가루(10g).
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 산마(100g) | 산마 | 100g |  | PARSED |  |
| INGREDIENT | 참나물(20g) | 참나물 | 20g |  | PARSED |  |
| INGREDIENT | 돈나물(20g) | 돈나물 | 20g |  | PARSED |  |
| INGREDIENT | 토마토(100g) | 토마토 | 100g |  | PARSED |  |
| INGREDIENT | 레디쉬(1개) | 레디쉬 | 1개 |  | PARSED |  |
| INGREDIENT | 어린잎(10g) | 어린잎 | 10g |  | PARSED |  |
| INGREDIENT | 저염간장(20g) | 저염간장 | 20g |  | PARSED |  |
| INGREDIENT | 식초(10g) | 식초 | 10g |  | PARSED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g |  | PARSED |  |
| INGREDIENT | 겨자가루(10g). | 겨자가루 | 10g). |  | PARSED |  |

## 43. [559] 룰룰랄라

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 반찬 · 볶기

원문:

```text
양상추(120g), 소고기(120g), 부추(100g), 닭고기(120g),
토마토(100g), 양파(50g), 전복(1개), 당근(20g),
양송이버섯(3개), 쌀(200g), 소금(0.3g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 양상추(120g) | 양상추 | 120g |  | PARSED |  |
| INGREDIENT | 소고기(120g) | 소고기 | 120g |  | PARSED |  |
| INGREDIENT | 부추(100g) | 부추 | 100g |  | PARSED |  |
| INGREDIENT | 닭고기(120g) | 닭고기 | 120g |  | PARSED |  |
| INGREDIENT | 토마토(100g) | 토마토 | 100g |  | PARSED |  |
| INGREDIENT | 양파(50g) | 양파 | 50g |  | PARSED |  |
| INGREDIENT | 전복(1개) | 전복 | 1개 |  | PARSED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g |  | PARSED |  |
| INGREDIENT | 양송이버섯(3개) | 양송이버섯 | 3개 |  | PARSED |  |
| INGREDIENT | 쌀(200g) | 쌀 | 200g |  | PARSED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g |  | PARSED |  |

## 44. [520] 인삼닭살찜

- 주요 형식: `PARENTHESIZED_MEASURE`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
닭가슴살(200g), 소금(0.5g), 후춧가루(0.03g), 정종(10g)
대추(20g), 인삼(50g), 밤(20g), 표고버섯(30g)
새송이버섯(30g),치킨육수(100g)
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살(200g) | 닭가슴살 | 200g |  | PARSED |  |
| INGREDIENT | 소금(0.5g) | 소금 | 0.5g |  | PARSED |  |
| INGREDIENT | 후춧가루(0.03g) | 후춧가루 | 0.03g |  | PARSED |  |
| INGREDIENT | 정종(10g) | 정종 | 10g |  | PARSED |  |
| INGREDIENT | 대추(20g) | 대추 | 20g |  | PARSED |  |
| INGREDIENT | 인삼(50g) | 인삼 | 50g |  | PARSED |  |
| INGREDIENT | 밤(20g) | 밤 | 20g |  | PARSED |  |
| INGREDIENT | 표고버섯(30g) | 표고버섯 | 30g |  | PARSED |  |
| INGREDIENT | 새송이버섯(30g) | 새송이버섯 | 30g |  | PARSED |  |
| INGREDIENT | 치킨육수(100g) | 치킨육수 | 100g |  | PARSED |  |

## 45. [840] 카레소스를 얹은 두부 스테이크

- 주요 형식: `PLAIN`
- 분류·조리법: 반찬 · 굽기

원문:

```text
두부 67g, 애호박 17g, 양송이 33g, 가지 17g, 파프리카 17g, 사과 50g, 감자 33g, 카레가루 10g, 식용유 2g, 녹말가루 5g, 물 5g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 두부 67g | 두부 | 67g |  | PARSED |  |
| INGREDIENT | 애호박 17g | 애호박 | 17g |  | PARSED |  |
| INGREDIENT | 양송이 33g | 양송이 | 33g |  | PARSED |  |
| INGREDIENT | 가지 17g | 가지 | 17g |  | PARSED |  |
| INGREDIENT | 파프리카 17g | 파프리카 | 17g |  | PARSED |  |
| INGREDIENT | 사과 50g | 사과 | 50g |  | PARSED |  |
| INGREDIENT | 감자 33g | 감자 | 33g |  | PARSED |  |
| INGREDIENT | 카레가루 10g | 카레가루 | 10g |  | PARSED |  |
| INGREDIENT | 식용유 2g | 식용유 | 2g |  | PARSED |  |
| INGREDIENT | 녹말가루 5g | 녹말가루 | 5g |  | PARSED |  |
| INGREDIENT | 물 5g | 물 | 5g |  | PARSED |  |

## 46. [2963] 닭가슴살 두부선

- 주요 형식: `PLAIN`
- 분류·조리법: 반찬 · 찌기

원문:

```text
닭고기(가슴살) 50g, 두부 120g, 비트 10g, 시금치 10g, 베이비채소 1g, 마늘 2g, 참기름 1.5g, 흑임자 3g, 플레인요거트 15g, 식초 0.5g, 설탕 1g, 소금 0.2g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기(가슴살) 50g | 닭고기(가슴살) | 50g |  | PARSED |  |
| INGREDIENT | 두부 120g | 두부 | 120g |  | PARSED |  |
| INGREDIENT | 비트 10g | 비트 | 10g |  | PARSED |  |
| INGREDIENT | 시금치 10g | 시금치 | 10g |  | PARSED |  |
| INGREDIENT | 베이비채소 1g | 베이비채소 | 1g |  | PARSED |  |
| INGREDIENT | 마늘 2g | 마늘 | 2g |  | PARSED |  |
| INGREDIENT | 참기름 1.5g | 참기름 | 1.5g |  | PARSED |  |
| INGREDIENT | 흑임자 3g | 흑임자 | 3g |  | PARSED |  |
| INGREDIENT | 플레인요거트 15g | 플레인요거트 | 15g |  | PARSED |  |
| INGREDIENT | 식초 0.5g | 식초 | 0.5g |  | PARSED |  |
| INGREDIENT | 설탕 1g | 설탕 | 1g |  | PARSED |  |
| INGREDIENT | 소금 0.2g | 소금 | 0.2g |  | PARSED |  |

## 47. [1034] 가지볶음

- 주요 형식: `PLAIN`
- 분류·조리법: 반찬 · 볶기

원문:

```text
가지 70g, 생강 0.5g, 고추장 2g, 물엿 2g, 통깨 0.5g, 들기름 2g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 가지 70g | 가지 | 70g |  | PARSED |  |
| INGREDIENT | 생강 0.5g | 생강 | 0.5g |  | PARSED |  |
| INGREDIENT | 고추장 2g | 고추장 | 2g |  | PARSED |  |
| INGREDIENT | 물엿 2g | 물엿 | 2g |  | PARSED |  |
| INGREDIENT | 통깨 0.5g | 통깨 | 0.5g |  | PARSED |  |
| INGREDIENT | 들기름 2g | 들기름 | 2g |  | PARSED |  |

## 48. [1055] 우유 생강차

- 주요 형식: `PLAIN`
- 분류·조리법: 후식 · 끓이기

원문:

```text
우유 180g, 생강 10g, 꿀 6g, 깨소금 3g, 계피가루 1g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 우유 180g | 우유 | 180g |  | PARSED |  |
| INGREDIENT | 생강 10g | 생강 | 10g |  | PARSED |  |
| INGREDIENT | 꿀 6g | 꿀 | 6g |  | PARSED |  |
| INGREDIENT | 깨소금 3g | 깨소금 | 3g |  | PARSED |  |
| INGREDIENT | 계피가루 1g | 계피가루 | 1g |  | PARSED |  |

## 49. [431] 미역전복죽

- 주요 형식: `PLAIN`
- 분류·조리법: 밥 · 끓이기

원문:

```text
전복 100g, 찹쌀 70g, 당근 25g, 다시마 사방 10x10cm
건조 자른미역 3g, 참기름 15g, 검정깨 5g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 전복 100g | 전복 | 100g |  | PARSED |  |
| INGREDIENT | 찹쌀 70g | 찹쌀 | 70g |  | PARSED |  |
| INGREDIENT | 당근 25g | 당근 | 25g |  | PARSED |  |
| INGREDIENT | 다시마 사방 10x10cm | 다시마 사방 10x | 10cm |  | PARSED |  |
| INGREDIENT | 건조 자른미역 3g | 건조 자른미역 | 3g |  | PARSED |  |
| INGREDIENT | 참기름 15g | 참기름 | 15g |  | PARSED |  |
| INGREDIENT | 검정깨 5g | 검정깨 | 5g |  | PARSED |  |

## 50. [733] 옥수수감자샐러드

- 주요 형식: `PLAIN`
- 분류·조리법: 반찬 · 끓이기

원문:

```text
감자 70g, 달걀 60g, 옥수수알 10g, 완두콩알 5g, 빨강파프리카 5g, 마요네즈 12g, 호상요구르트 10g, 소금 0.15g
```

| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |
| --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 감자 70g | 감자 | 70g |  | PARSED |  |
| INGREDIENT | 달걀 60g | 달걀 | 60g |  | PARSED |  |
| INGREDIENT | 옥수수알 10g | 옥수수알 | 10g |  | PARSED |  |
| INGREDIENT | 완두콩알 5g | 완두콩알 | 5g |  | PARSED |  |
| INGREDIENT | 빨강파프리카 5g | 빨강파프리카 | 5g |  | PARSED |  |
| INGREDIENT | 마요네즈 12g | 마요네즈 | 12g |  | PARSED |  |
| INGREDIENT | 호상요구르트 10g | 호상요구르트 | 10g |  | PARSED |  |
| INGREDIENT | 소금 0.15g | 소금 | 0.15g |  | PARSED |  |
