# Food Concept 생성·상품 매핑 정책 v1 — 정책과 적용 근거

> 상태: **PoC 정본**  
> 갱신일: 2026-08-27  
> 범위: K-FIND 계층에서 Food Concept을 생성하고, Food Master 대상 Product Variant를 해당 Concept과 Attribute에 연결하는 전체 절차

## 1. 문서의 역할과 전체 흐름

이 문서는 기존의 `Food Concept Resolution Policy`와 `상품 Variant → Food Concept 매핑 정책`을
하나로 합친 정본이다. 다음 두 질문을 연속해서 다룬다.

1. K-FIND의 representative·middle·small·detail 중 무엇을 Food Concept으로 사용할 것인가?
2. 실제 Product Variant를 승인된 Food Concept과 Attribute에 어떻게 연결할 것인가?

```text
K-FIND 원본 관측
→ representative-middle 관계 해석(R1~R6)
→ 승인된 Food Concept·논리 계층 생성
→ Food Master TARGET Product Variant 입력
→ 핵심 식품명·상품 카테고리·원천 branch 대조
→ Product–Food Attribute 분리
→ CANDIDATE / AMBIGUOUS / HOLD
→ 사람 검수 후 CONFIRMED
```

어떤 상품을 `TARGET`, `REVIEW`, `DEFER`, `OUT_OF_SCOPE`로 둘지는
[Food Master 정책](food-master-policy.md)이 담당한다. 용어의 정의는
[Food 데이터 유비쿼터스 용어 사전](food-terms-glossary.md)을 참고한다. 이 문서는 `TARGET`으로 들어온 상품의 Concept
후보 생성과, 복수 원물 여부 때문에 `REVIEW`로 보내야 하는 경계 사례를 다룬다.

## 2. K-FIND → Food Concept 생성 정책

K-FIND 계층의 특정 컬럼을 모든 식품군에서 일괄적으로 Food Concept으로 사용하지 않는다.
representative family의 기본 정책과 `(representative, middle)` edge의 의미를 분리해 판정하고,
사람이 승인한 edge가 family default보다 우선한다.

### 2.1 R1~R6 정책

| Policy | 기준 계층 | middle 처리 | 결정 규칙 | 예시: K-FIND 입력 → 결과 |
| --- | --- | --- | --- | --- |
| `R1_REPRESENTATIVE_FACET` | REPRESENTATIVE | FACET | middle을 제거해도 식품 identity가 유지되고 middle이 속성 역할이면 적용 | `고구마 > 베니하루까` → **고구마** + `variety=베니하루까` |
| `R2_MIDDLE_IDENTITY` | MIDDLE | PROMOTE | middle 제거 시 상품·레시피의 핵심 identity가 손실되면 적용 | `토마토 > 방울토마토` → **방울토마토** Concept으로 승격 |
| `R3_COMPOSITE_IDENTITY` | REPRESENTATIVE_PLUS_MIDDLE | PROMOTE | middle 단독명이 다른 원물과 충돌하고 parent+middle이 실제 식품명이면 적용 | `전분 > 고구마` → **고구마 전분** Concept으로 결합 승격 |
| `R4_REPRESENTATIVE_WITH_PART_OR_FORM` | REPRESENTATIVE | IGNORE | 서비스 차이가 identity보다 부위·형태·상태 선택에 의해 발생하면 적용 | `닭고기 > 가슴` → **닭고기** + `part=가슴`; 가슴 Concept은 만들지 않음 |
| `R5_SOURCE_BRANCH_IDENTITY` | SOURCE_BRANCH | IGNORE | 이름이 같아도 source branch와 서비스 사용 identity가 다르면 적용 | `채소류 > 마늘` / `조미료류 > 마늘` → 이름만 보고 병합하지 않고 source branch를 분리 |
| `R6_HOLD` | HOLD | HOLD | 원천과 승인 근거만으로 R1~R5를 설명할 수 없으면 적용 | 대표코드가 충돌하는 `무청 > 조선무` → 자동 Concept 생성 없이 **HOLD** |

예시의 굵은 식품명이 최종 Food Concept이며, `key=value`는 Concept과 분리해 저장하는 Attribute다.

### 2.2 공통 우선순위

1. source anomaly 또는 미해결 code collision은 항상 `R6_HOLD`다. 원본을 보존한 내부 branch
   resolution이 등록된 경우에만 해당 branch를 예외적으로 사용할 수 있다.
2. 승인된 edge role은 representative default보다 우선한다.
3. 이름이 같아도 source path가 다르면 `R5_SOURCE_BRANCH_IDENTITY`로 분리한다.
4. small category와 detail state는 기본적으로 Observation selector이며 Concept 자동 분할 근거가 아니다.
5. 수산·과일·채소의 크기 표현(`갈치(24cm이상)`, 미니오이, 대과 등)은 동일 identity의 `size`
   selector 또는 facet이다.
6. `AUTO_PROPOSED`는 기계 제안일 뿐 승인 결과가 아니다. 사람 또는 승인 작업지시서의 근거가 있는
   `HUMAN_APPROVED` edge만 curated Concept 생성에 사용한다.

### 2.3 Food Concept 이름과 논리 계층 계약

`food_concept_id`는 내부 조인 키이고, 사람·검색·상품 매핑에서 사용하는 canonical 이름은
`food_concept_name`이다. `display_name`은 하위 호환용 표시 필드이며 두 값은 같아야 한다.

`R3`의 이름은 middle 단독명이 아니라 representative와 결합한 실제 식품명으로 만든다. 따라서
`전분 > 고구마`의 `food_concept_name`은 `고구마`가 아니라 `고구마 전분`이다. K-FIND source path와
middle 원문은 별도 provenance로 보존한다.

`쌀`처럼 검색·레시피 표현에는 필요하지만 K-FIND 관측에 직접 연결하면 안 되는 상위 개념은
`concept_level=LOGICAL_PARENT`, `concept_status=ABSTRACT`로 둔다. 상품 후보로는 내지 않고 실제 child인
`멥쌀`, `찹쌀`, `백진주` 중 하나를 선택한다. 백진주는 사용자 결정에 따라 멥쌀·찹쌀 어느 쪽도 아닌
독립 Concept이며, K-FIND의 `찹쌀 > 백진주` 경로는 source provenance로만 보존한다.

## 3. Product Variant → Food Concept 후보 생성

### 3.1 입력

| 입력 | 쓰임 |
| --- | --- |
| `variant_id` | 실제 구매 단위 식별 |
| `variant_name` | 핵심 식품명 후보 추출 |
| `category_path` | 이름 충돌·형태 혼동 시 후보 검증; 승인된 축산 종 anchor |
| `option_split_complete` | 옵션이 실제 Variant로 분리됐는지 확인 |
| `food_concept_curated_v2` | 승인된 Concept ID·canonical 이름·K-FIND source path |
| `kfind_rep_middle_policy_assignment_v1` | R1~R6 edge 정책·검수 상태 |
| `kfind_source_identity_resolution_v1` | 원천 대표코드 충돌을 해소한 내부 branch 식별 |
| `food_concept_hierarchy_v1` | 상품 후보가 아닌 논리 상위 Concept과 실제 child 관계 |
| `food_attribute_definition_v1` | 허용 Attribute 키·타입·기본 역할 |
| `food_group_attribute_policy_v1` | 식품군별 허용 Attribute 검증 |
| `food_product_attribute_rule_v1` | 승인된 손질·형태 Attribute 추출 규칙 |

상품 카테고리는 원칙적으로 Food Concept 정답이 아니라 후보 검증 근거다. 컬리 `근채류 > 당근`과
K-FIND `채소류 > 당근`, 컬리 `과일 > 토마토`와 K-FIND `채소류 > 토마토`처럼 두 분류체계의 축이
다를 수 있기 때문이다.

단, 축산의 승인된 종 카테고리 prefix는 예외다. `한우/육우 > 육우`, `수입육 > 수입산 소고기`,
`닭/오리고기 > 닭고기`처럼 동물 종을 명시하는 경로는 상품명에 종이 없어도 species anchor로 쓴다.
브랜드는 이 anchor가 될 수 없다.

### 3.2 결정 규칙

1. 상품명에서 브랜드·용량·포장 문구를 제외한 핵심 식품명을 찾는다.
2. `&`, `혼합`, `믹스`, `모둠`, `나베용 채소`처럼 복수 원물이 명시·암시되면 단일 후보 생성보다
   복수 원물 판정을 우선한다.
3. `CONFIRMED_UNIQUE_CODE`인 source branch와 승인된 Food Concept·판매명 alias만 후보군으로 쓴다.
4. 더 긴 식품명이 일치하면 짧은 부분문자열 후보를 제거한다. `양배추`는 `배추`보다 우선한다.
   승인된 판매명 alias도 같은 규칙을 적용한다. `새송이버섯`이 있으면 그 안의 `송이버섯` 부분
   일치 후보는 제거한다.
5. 승인된 승격 Concept은 같은 branch의 상위 representative보다 우선한다. `애호박`은 `호박`,
   `방울토마토`는 `토마토`보다 우선한다.
6. 동일한 canonical 이름이 여러 K-FIND branch에 있을 때만 상품 카테고리와 양립하는 branch를
   우선한다. 일반적인 카테고리 불일치만으로 이름 후보를 제거하지 않는다.
7. 형태가 달라지면 어근이 같아도 병합하지 않는다. `양파`와 `양파가루`, `고구마`와 `고구마 전분`은
   서로 다른 identity 또는 source branch다.
8. 품종·원산지·생산방식·판매 변형·부위·손질 형태는 승인된 Attribute로 분리한다.
9. 원천 코드 충돌·복수 후보·미검수 관계는 하나를 억지로 고르지 않고 `AMBIGUOUS` 또는 `HOLD`로 남긴다.

## 4. Concept과 Attribute의 승인 경계

속성은 Food Concept별 전용 컬럼을 늘리지 않고 Product–Food 연결에 귀속된 공통 typed Attribute로
저장한다. 세부 스키마는 [Food Attribute 정규화 스키마 v1](food-attribute-normalized-schema-v1.md)을
따른다.

| 상품 표현 | Food Concept | Attribute | 근거 |
| --- | --- | --- | --- |
| 일반 쌀·백미·현미 | 멥쌀 | `milling_form=백미/현미` | 일반 쌀 상품의 기본 identity와 도정 형태 분리 |
| 찹쌀 | 찹쌀 | 도정 형태가 있으면 `milling_form` | 명시적인 찰 identity |
| 백진주 쌀 | 백진주 | `milling_form=백미` 등 | 멥·찰과 독립인 사용자 승인 예외 |
| 대추방울토마토 | 방울토마토 | `variety=대추` | 방울토마토는 독립 identity, 대추는 품종 |
| 완숙토마토 | 토마토 | `market_variant=완숙` | 완숙은 일반 토마토의 판매 변형 |
| 호박고구마 | 고구마 | `market_variant=호박고구마` | `호박`을 별도 원물 후보로 만들지 않음 |
| 미니 파프리카 | 파프리카(착색단고추) | `size=mini` | 크기는 identity가 아님 |
| 참타리버섯 | 느타리버섯 | `variety=참타리버섯` | 사용자 결정: 품종 facet |
| 새송이버섯 | 큰느타리버섯(새송이버섯) | 없음 | K-FIND 대표식품 07023의 승인 판매명 alias; `송이버섯`(07014)과 별도 identity |
| 닭가슴살 | 닭고기 | `part=가슴(껍질 제거)` | K-FIND 관측 부위 selector |
| 다진마늘 | 마늘 | `form=다진` | K-FIND 관측 형태 selector |
| 저민마늘 | 마늘 | `cut_style=저민` | 상품 손질 속성 |
| 깐마늘 | 마늘 | `peel_state=깐` | 상품 손질 속성 |

### 4.1 축산

한돈·수입산 돼지고기는 `돼지고기`, 한우·육우·수입산 소고기는 `소고기`, 닭고기 카테고리는
`닭고기` Concept으로 연결한다. 원산지·한우/육우는 facet, 삼겹살·목심·앞다리·등심·안심·가슴·다리
등은 Observation selector다. `[일상味소] 절단 국거리`처럼 상품명에 종이 없어도 승인된 육우
카테고리가 있으면 `소고기 + cattle_type=육우`로 연결하며, 부위가 없으면 `part`는 비워 둔다.

닭가슴살이라는 카테고리명만으로 원물·가공을 결정하지 않는다. `IQF`, `정육`, `무항생제`처럼
원육을 가리키는 근거가 있고 조리·양념 신호가 없으면 `닭고기 + part`로 연결한다. 반면 `불고기`(단,
`불고기용` 제외), `블랙페퍼`, 양념, 소스, 스테이크, 훈제, 수비드, 그릴, 바삭·크런치, 갈릭·바베큐·
데리야키·마라·트러플 등 맛·소스·조리·성형 신호가 있으면 가공상품으로 보고 Food Concept 자동 매핑
없이 Product·Ingredient 전용으로 보존한다. `다짐육`·`슬라이스`·`통살`처럼 부위 형태만 나타내는
표현은 그 자체로 가공 판정하지 않는다.

`오리지널`은 무양념이라는 판매 표현일 뿐 원물이라는 증거가 아니다. `수비드 닭가슴살 오리지널`은
수비드 조리 신호가 우선하므로 `DEFER`하고, `닭가슴살 통살 오리지널`처럼 조리·원육 근거가 모두
불명확하면 `REVIEW`로 보내 상품 상세를 확인한다. 가공상품의 맛 이름은 Food Concept Attribute가
아니라 Product·Ingredient 영역에 보존한다.

### 4.2 복수 원물

복수 원물 상품은 단일 Food Concept 후보가 여러 개인 `AMBIGUOUS`와 다르다. 상품 자체를
`multi_raw_mix/REVIEW`로 보내고, 표시 원재료가 확인되면 하나의 Variant 아래 원물별 component link를
만든다.

| 상품 | 처리 |
| --- | --- |
| 친환경 베이비케일&베이비시금치 | 케일·시금치 component link + 각 `growth_stage=baby` |
| 배추 가득 나베용 채소 | 배추 하나로 축약하지 않고 구성 채소 확인 전 `REVIEW` |
| 모둠버섯·가든샐러드 | 구성 원물별 component link; 구성 확인 전 단일 후보 없음 |

## 5. 실제 end-to-end 매핑 예시

| Product Variant·카테고리 | Concept 해석 근거 | 최종 후보 |
| --- | --- | --- |
| `친환경 애호박 1개`<br>`채소 > 과채류 > 호박` | `호박 > 애호박`은 R2 승인 edge; 긴 식품명·승격 우선 | `애호박` |
| `대추방울토마토`<br>`과일 > 토마토` | `토마토 > 방울토마토` R2; 대추는 variety | `방울토마토 + variety=대추` |
| `스테비아 미니 파프리카`<br>`채소 > 과채류` | 식품 머리말은 파프리카; 스테비아를 원물 후보로 만들지 않음 | `파프리카 + size=mini` |
| `[KF365] 한돈 삼겹살 구이용`<br>`돼지고기 > 한돈` | 카테고리 species anchor + 상품명 부위 | `돼지고기 + origin=국내산 + part=삼겹살` |
| `[일상味소] 절단 국거리`<br>`한우/육우 > 육우` | 상품명에 종이 없지만 승인된 육우 category anchor | `소고기 + cattle_type=육우`; `part` 없음 |
| `[하림] 닭안심 블랙페퍼`<br>`닭가슴살` | 블랙페퍼 맛·가공 신호가 원물명보다 우선 | Food 자동 매핑 없이 `DEFER` |
| `수비드 닭가슴살 오리지널` | `오리지널`보다 수비드 조리 신호가 우선 | Food 자동 매핑 없이 `DEFER` |
| `닭가슴살 통살 오리지널` | 오리지널만으로 원물·가공 상태 확인 불가 | `REVIEW` 후 상품 상세 확인 |
| `IQF 닭가슴살`<br>`무항생제 닭안심 다짐육` | 원육 근거가 있고 조리·양념 신호 없음 | `닭고기 + part` |
| `다진마늘`<br>`채소 > 양념채소` | 채소류 마늘 branch + 승인 form 규칙 | `마늘 + form=다진` |
| `새송이버섯`<br>`채소 > 버섯류 > 새송이버섯` | K-FIND 07023의 canonical name에 대한 승인 alias; 07014 송이버섯 부분 일치 차단 | `큰느타리버섯(새송이버섯)` |
| `배추 가득 나베용 채소` | 나베용 복수 채소 신호가 `배추` 부분명보다 우선 | `multi_raw_mix/REVIEW` |
| `조선무 잎`<br>`채소 > 무청` | `무청 > 조선무` 대표코드 충돌 | `HOLD_SOURCE_ANOMALY` |

애호박 사례의 실제 판정 순서는 다음과 같다.

```text
상품명·카테고리: 친환경 애호박 / 채소 > 과채류 > 호박
→ 핵심 식품명: 애호박
→ K-FIND source path: 채소류 > 호박 > 애호박
→ edge policy: R2_MIDDLE_IDENTITY / HUMAN_APPROVED
→ Food Concept: 애호박
→ 상품 후보 상태: CANDIDATE
```

카테고리의 `호박`은 정답이 아니라 후보 검증 근거다. 상품명과 K-FIND의 더 구체적인 승인 Concept이
일치하므로 `애호박`을 선택한다.

## 6. 검수 상태와 저장 계약

Concept edge 검수 상태와 Product 매핑 상태는 서로 다른 단계다.

| 단계 | 상태 | 의미 |
| --- | --- | --- |
| Concept edge | `HUMAN_APPROVED` | 사람이 R1~R5 역할과 Concept 생성 여부를 승인 |
| Concept edge | `AUTO_PROPOSED` | 기계가 역할을 제안했지만 curated 생성 근거로는 미승인 |
| Concept edge | `HOLD` | 의미 불명·원천 충돌로 사용 금지 |
| Product mapping | `CANDIDATE` | 단일 승인 Food Concept 후보가 남음 |
| Product mapping | `AMBIGUOUS` | 양립 가능한 후보가 둘 이상 남음 |
| Product mapping | `HOLD_SOURCE_ANOMALY` | 원천 코드 충돌·비정상 path가 관련됨 |
| Product mapping | `HOLD_NEEDS_REVIEW` | 옵션·형태·구성 원물을 추가 확인해야 함 |
| Product mapping | `CONFIRMED` | 사람이 Product·Concept·source path·Attribute를 확인한 최종 연결 |

`CANDIDATE`는 기계가 만든 검수 후보일 뿐 최종 연결이 아니다. 후보에는 Variant, 상품 카테고리,
Concept ID·canonical 이름·source path, 실제 일치어, Attribute, 보류 사유와 rule version을 남긴다.
사람 골드셋은 다음 값을 고정한다.

- `expected_food_concept`
- `expected_source_path`
- `expected_facets`
- `expected_status`
- `review_reason`
- `reviewer`

## 7. 정책 적용 근거

### 7.1 K-FIND 구조 실사

이 정책은 K-FIND 원본 관측 3,704행, representative branch 716개, representative-middle edge 997개를
실사한 결과다. representative default 하나만으로 일괄 결정하지 않고, edge별 의미와 승인 상태를
보존한다.

| K-FIND 식품군 | 관측된 representative default 분포 | 기본 해석 |
| --- | --- | --- |
| 곡류 | R6:22 / R1:3 / R5:3 / R2:2 | 품종형은 R1, 국수 family는 R2 |
| 감자 및 전분류 | R6:11 / R1:2 / R3:2 | 서류 품종은 R1, 전분·당면은 R3 |
| 채소류 | R6:143 / R1:15 / R5:14 / R2:3 | 대표식품 중심이나 subtype·재배조건 edge 혼재 |
| 버섯류 | R6:25 / R1:2 | 대표식품 중심, edge별 보수적 판정 |
| 과일류 | R6:73 / R1:4 / R5:2 | 대표식품 중심, 크기·품종 분리 |
| 육류 | R4:28 | 대표식품 + part/form selector |
| 난류 | R4:6 | 대표식품 + 크기·형태 Attribute |
| 어패류 및 기타 수산물 | R6:157 / R2:26 / R5:1 | 어종 identity와 크기 selector 분리 |
| 해조류 | R6:19 / R5:3 / R2:1 | edge별 identity·source branch 판정 |
| 조미료류 | R6:23 / R5:7 / R1:2 | 원물 동명 branch는 R5, style은 R1 |
| 당류·두류·견과·우유·유지·차·기타 | R6 중심 | 승인 근거가 있는 edge만 사용 |

PoC 우선 edge 200개 가운데 35개는 `HUMAN_APPROVED`, 101개는 `AUTO_PROPOSED`, 64개는 `HOLD`다.
전체 997개 edge에서는 사람 승인 37개, HOLD 859개이며 미승인 관계를 대량 Concept으로 만들지 않는다.

### 7.2 대표 회귀 사례

| 사례 | 판정 | 이유 |
| --- | --- | --- |
| 고구마 > 베니하루까·신자미 | R1 / VARIETY / FACET | 대표식품은 유지되고 하위는 품종 |
| 멥쌀 > 신동진·하이아미 | R1 / VARIETY / FACET | 품종은 멥쌀 identity를 바꾸지 않음 |
| 찹쌀 > 백진주 | R2 / PROMOTE + 사용자 예외 | K-FIND 경로는 provenance, identity는 멥·찰과 독립 |
| 호박 > 애호박·단호박 | R2 / IDENTITY_SUBTYPE | 구매·조리 identity가 독립적 |
| 토마토 > 방울토마토 | R2 / IDENTITY_SUBTYPE | 일반 토마토와 레시피·구매에서 구별됨 |
| 국수 > 소면·우동·중면 | R2 / IDENTITY_SUBTYPE | 상위 국수만으로는 검색 범위가 과도함 |
| 전분 > 옥수수·고구마·감자 | R3 / COMPOSITE_IDENTITY | 원료 단독명이 아닌 parent+원료 식품명 |
| 당면 > 고구마 | R3 / COMPOSITE_IDENTITY | 고구마 원물과 고구마 당면 분리 |
| 시금치 > 노지·하우스 | R1 / PRODUCTION_METHOD | 재배조건이며 Concept이 아님 |
| 시금치 > 섬초·포항초 | HOLD | 현재 승인 근거 부족 |
| 된장·간장 > 재래 | R1 / STYLE | 제조 style 속성 |
| 갈치류 > 갈치(24cm 이상·미만) | R2 identity + `size` | 갈치 Concept 하나에 크기 selector 연결 |
| 상추 > 로메인 | R2 / IDENTITY_SUBTYPE | 상추와 구별되는 구매·조리 identity |
| 느타리버섯 > 참타리버섯 | R1 / VARIETY | 사용자 결정: 느타리버섯의 variety |
| 버섯류 > 큰느타리버섯(새송이버섯) | R1 / REPRESENTATIVE | 판매명 `새송이버섯`은 07023으로 연결; 송이버섯 07014과 병합하지 않음 |
| 양파·마늘 원물/조미료 branch | R5 | 동명이더라도 source branch와 사용 identity가 다름 |
| 무 > 조선무 / 무청 > 조선무 | R1 / R6 | 같은 middle 이름도 parent path와 원천 상태가 다름 |

### 7.3 기존 seed 대비 영향

기존 seed는 middle 후보 997개와 representative fallback 446개를 모두 HOLD 상태의 Concept 후보로
보유했다. 현재 정책은 middle을 일괄 Concept으로 보지 않고 승인·제안·HOLD로 분리한다.

| 지표 | 건수 |
| --- | ---: |
| 기존 middle Concept 후보 | 997 |
| R2 middle 승격 edge | 57 |
| R3 composite edge | 4 |
| facet 전환 edge | 77 |
| R4 default representative branch | 34 |
| R5 default source branch | 31 |
| HOLD edge | 859 |
| 기존 중분류 display-name 중복 행 | 102 |
| 승격/composite 후보 중 middle-name 중복 행 | 2 |

## 8. 현재 구현 기준선

| 항목 | 현재 값 |
| --- | ---: |
| K-FIND 원본 관측 | 3,704 |
| representative branch | 716 |
| representative-middle edge | 997 |
| curated Food Concept | 738 |
| └ representative Concept | 716 |
| └ 승인 승격 Concept | 21 |
| └ 논리 상위 Concept | 1 |
| 입력 Product Variant | 1,562 |
| Food Master `TARGET` | 646 |
| 단일 `CANDIDATE` Variant | 646 |
| Product–Food Attribute 행 | 476 |
| 사람 검수 골드셋 | 646 |
| 골드셋 `CONFIRMED` | 646 |

현재 매퍼 규칙 버전은 `variant_food_mapping_v7`이다. 646건 전부가 단일 후보라는 사실은 자동 확정을
뜻하지 않는다. 사람 확정 정답은 TARGET 전체 골드셋 646건이며, 현재 후보와 정답의 Concept ID·source path·Attribute는
646/646 일치한다.

## 9. 정본 파일

- `data/food-master/food_concept_resolution_policy_v1.csv` — R1~R6 정의
- `data/food-master/kfind_representative_policy_assignment_v1.parquet` — representative default policy
- `data/food-master/kfind_rep_middle_policy_assignment_v1.parquet` — edge role·정책·검수 상태
- `data/food-master/kfind_source_identity_resolution_v1.parquet` — 원천 코드 충돌 branch resolution
- `data/food-master/food_concept_curated_v2.parquet` — 승인된 현재 Food Concept
- `data/food-master/food_concept_hierarchy_v1.parquet` — 논리 상위와 실제 매핑 child
- `data/food-master/variant_food_mapping_candidates_v3.parquet` — Product–Food 후보
- `data/food-master/variant_food_mapping_attributes_v1.parquet` — 후보별 정규화 Attribute
- `data/food-master/variant_food_mapping_goldset_v3_150.csv` — 초기 150건 사람 확정 골드 정답
- `data/food-master/variant_food_mapping_review_remaining_v1.csv` — 초기 150건 외 496건 승인 기록
- `data/food-master/variant_food_mapping_goldset_v3_646.csv` — TARGET 전체 646건 사람 확정 회귀 기준
- `scripts/build_variant_food_candidates_v3.py` — `variant_food_mapping_v7` 구현
- `scripts/build_variant_food_review_remaining_v1.py` — 잔여 검수셋과 승인값 보존
- `scripts/build_variant_food_goldset_v3_646.py` — 150건+496건 승인값을 전체 골드셋으로 결합
