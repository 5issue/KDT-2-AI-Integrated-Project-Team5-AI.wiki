# COOKRCP01 재료 정규화 작업 진행 기록

> 목적: 레시피의 재료 표현을 현재 Food Master의 Food Concept과 연결하기 전에, 원문 보존·파싱·의미 정규화를 단계적으로 분리한다.

## 작업 기준

1. 원문(`source_ingredient_text`)은 수정하지 않는다.
2. 구조 파싱과 의미 정규화(Food Concept, alias, selector)는 별도 단계로 둔다.
3. 원문에 없는 의미는 자동으로 만들지 않는다. 애매하면 `REVIEW` 또는 `HOLD`로 남긴다.
4. Food Concept 이름만 같다고 연결하지 않고, 부위·상태·형태·대체 가능성을 별도 보존한다.
5. 각 단계는 작은 관측 묶음별로 처리하고, 결과 수치와 잔여 사례를 기록한 뒤 다음 단계로 넘어간다.

## 진행 결과

| 단계 | 판단 기준 | 수행한 작업 | 결과 |
| --- | --- | --- | --- |
| 1. 구조 파싱 | section·인분·재료·수량의 경계를 먼저 확정하고, 의미 판단은 하지 않음 | HTML/괄호/대괄호/화살표 경계와 `반죽`·`육수` 접두사를 구조 행으로 분리 | 원천 1,156건 → 14,085행. `INGREDIENT` 13,088, `SECTION_HEADER` 917. HTML·화살표·section 접두사 잔재 0건 |
| 1-잔여 | 원문이 실제로 모호하면 추정하지 않음 | `포도씨유, 12g`, `표고버섯, 8g`, `케찹 5g,10g`을 `PARSE_HOLD`로 보존 | 3건. 사람 검수 전까지 보류 |
| 1-잔여 | 조성식은 구성 의미를 임의 분해하지 않음 | `전분물 60g(전분 30g + 물 30ml)` 등 `+` 표현을 `COMPOSITE_FORMULA_HOLD`로 보존 | 3건 |
| 1-잔여 | `또는`은 필수 재료 두 개가 아님 | `부추 또는 실파`를 `ALTERNATIVE_GROUP`과 선택지 2행으로 저장 | 대안 그룹 1건, 선택지 2건 |
| 2. 표기·alias 관측 | 같은 의미의 띄어쓰기·표기 차이만 검색용으로 통일하고 원문은 유지 | 표면형 빈도와 Food Concept 후보를 대조해 안전 alias와 의미 보존 대상을 분리 | `INGREDIENT` 13,088행·고유 표면형 1,771개. 사용자 1차 승인 반영 |

### 2단계에서 확인한 대표 표기 후보

| 후보 | 관측 건수 | 처리 방향 |
| --- | ---: | --- |
| `계란` → `달걀` | 24 → 166 | 동일 Concept alias 후보 |
| `쇠고기` → `소고기` | 12 → 46 | 동일 Concept alias 후보 |
| `올리브오일`·`올리 브유` → `올리브유` | 87·1 → 96 | 동일 Concept alias 후보 |
| `브로컬리` → `브로콜리` | 18 → 42 | 철자 alias 후보 |
| `케찹` → `케첩` | 2 → 15 | 철자 alias 후보 |
| `요구르트` → `요거트` | 5 → 22 | 이번 alias 적용에서 제외 |
| `양송이` → `양송이버섯` | 18 → 43 | 버섯 Concept alias 후보 |
| `후추`·`후춧가루`·`후추가루` | 97·207·1 | `후추` Concept. `후춧가루`는 ground 표기 |
| `통후추` | 34 | `후추` Concept + `form=whole` |
| 무표기 `간장` | 142 | `default_style=진간장` 후보. 명시된 간장 종류는 보존 |
| 무표기 `파` | 41 | `대파` Concept 기본값. 쪽파·실파 등은 보존 |
| `다진마늘`·`다진 양파` 등 띄어쓰기 | 77·18 등 | 검색용 표면 정리. `다진` 상태는 삭제하지 않음 |

### 사용자 승인 및 적용 원칙

- `요구르트` → `요거트`는 이번 alias에서 제외한다.
- `후추`·`후춧가루`·`후추가루`는 `후추` Concept으로 연결한다. `통후추`는 같은 Concept의
  `form=whole`로 구분하고, `후춧가루`는 필요할 때 `form=ground`를 보존한다.
- 표면이 정확히 `간장`일 때는 레시피 해석의 기본값을 `진간장`으로 둘 수 있다. 다만 현재 Food Master에는
  `진간장` Concept이 없으므로 우선 `간장` Concept + `default_style=진간장`으로 저장하고, 원문은 유지한다.
  `국간장`, `저염간장`, `맛간장`, `간장소스`는 이 기본값을 적용하지 않는다.
- 표면이 정확히 `파`일 때는 승인된 `대파` Concept(현재 promoted middle)으로 기본 연결한다.
  `쪽파`, `실파`, `파프리카`, `파슬리`, `파인애플` 등은 별도 표현으로 유지하고 부분문자열 매칭을 금지한다.
- `토마토`/`방울토마토`, `레몬`/`레몬즙`, `쌀`/`찹쌀`/`쌀가루`, `마늘`/`마늘가루`는 identity가 달라
  alias로 합치지 않는다.

## alias 이후 남은 정규화 묶음

아래 수치는 최신 `INGREDIENT` 13,088행에 정규식으로 관측한 중복 허용 규모다. 한 표현이 여러 묶음에
동시에 포함될 수 있으므로 합계로 해석하지 않는다.

| 묶음 | 관측 규모 | 정규화 방향 |
| --- | ---: | --- |
| 부위·부분 | 196행 / 66표면형 | Food Concept + `required_selector(part)` |
| 손질·상태 | 873행 / 285표면형 | Concept은 유지하고 `preparation_state`·상품 형태를 분리 |
| 가루·즙·오일·전분 등 | 2,094행 / 231표면형 | 원물로 축약하지 않고 별도 형태/가공 Concept 또는 HOLD |
| 중간 조리물 | 114행 / 31표면형 | `PREPARED_COMPONENT`로 보존하고 구성 원물과 분리 |
| 집합·복수 표현 | 41행 / 9표면형 | 논리 group 또는 복수 component link |
| 쌀·밥·누룽지 계열 | 295행 / 59표면형 | `쌀`·멥쌀·찹쌀·밥·쌀가루·누룽지를 별도 경계로 유지 |

예를 들어 `닭다리살`은 원문을 고치는 것이 아니라 `food_concept=닭고기`와
`required_selector(part=넓적다리)`를 별도 정규화 행에 저장한다. `불린 미역`은 `food_concept=미역`과
`preparation_state=불림`을 함께 남기며, `레몬즙`은 `레몬`으로 축약하지 않는다.

## 현재 산출물

- 파서: [`build_cookrcp01_recipe_parser_v1.py`](../../scripts/build_cookrcp01_recipe_parser_v1.py)
- 구조 데이터: `data/recipe/cookrcp01_recipe_component_v1.csv`
- 대안 선택지: `data/recipe/cookrcp01_recipe_alternative_option_v1.csv`
- 파서 골드셋: [`cookrcp01-recipe-parser-goldset-v1-50.md`](2026-08-31-cookrcp01-recipe-parser-goldset-v1-50.md)
- 의미 정규화 정책 초안: [`recipe-food-concept-normalization-policy-draft.md`](../architecture/recipe-food-concept-normalization-policy-draft.md)
- 묶음별 판단용: [`recipe-food-concept-normalization-decision-brief.md`](../architecture/recipe-food-concept-normalization-decision-brief.md)

## 다음 작업 순서

1. 표기·alias 적용: 위 후보를 승인 alias와 단순 표면 정리로 나눠 별도 저장
2. K-FIND `~류`와 일반명 연결: `다시마/다시마류`, `새우/새우류` 등
3. Food Concept과 selector 분리: 축산 부위, 난황·난백, 수산 살·알, 식물 부위
4. 형태·상태 분리: 다짐·절단·불림·건조·삶음·냉동
5. 파생·가공 형태 분리: 가루·즙·오일·전분·소스·장
6. 집합 재료·대안·중간 조리물의 논리 구조화

각 단계에서 먼저 관측 사례와 빈도를 제시하고, 사용자 결정이 필요한 항목과 자동 적용 가능한 항목을 나눈다.
