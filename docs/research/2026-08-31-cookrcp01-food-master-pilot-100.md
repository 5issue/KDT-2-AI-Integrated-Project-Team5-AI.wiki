# COOKRCP01 × Food Master 연결 파일럿 100건

> 상태: **사람 검수 전 기계 후보**  
> 규칙: `cookrcp01_food_master_pilot_v1`  
> 목적: 재료 분리 품질과 현재 Food Master의 레시피 커버리지·공백을 점검한다.

## 읽는 방법

- `후보`는 확정 정답이 아니다.
- `REVIEW`는 상품 카테고리를 전제로 승인된 alias가 레시피에서도 유효한지 확인해야 한다.
- `준비 표현`은 `다진`, `채 썬`처럼 사용자가 조리할 수 있는 동작이며 상품 필수 selector가 아니다.
- `골드셋 정답`에는 올바른 Food Concept 또는 `없음 + 사유`를 적는다.
- 필수·선택 여부는 원문 근거가 없어 이번 파일럿에서 확정하지 않는다.

## 레시피 재료 원문은 이렇게 생겼다

COOKRCP01은 재료가 이미 한 행씩 구조화돼 있지 않다. 하나의 `RCP_PARTS_DTLS` 문자열 안에
재료·수량·가정용 단위·섹션 제목·설명이 함께 들어 있다.

| 실제 원문 표현 | 의미 | 현재 파싱 결과 |
| --- | --- | --- |
| `연두부 75g(3/4모), 칵테일새우 20g(5마리)` | 쉼표로 분리된 기본 재료 목록 | 두 재료 행. `75g`은 정량, `(3/4모)`는 가정용 보조 단위로 보존 |
| `양념장 : 저염간장 3g, 다진 마늘 2g` | 섹션 제목과 같은 줄의 재료 | `양념장`은 section, 간장·마늘은 재료 행 |
| `[양념장]간장 2g` 또는 `2인분 기준<br>...` | 대괄호 섹션과 HTML 줄바꿈이 섞인 표현 | 대괄호는 section 경계, `<br>`은 줄바꿈으로 바꾼 뒤 분리 |
| `돼지고기(불고기용, 100g)` | 수량 괄호 안에 용도 설명이 포함된 표현 | 재료=`돼지고기`, 수량=`100g`, 한정 표현=`불고기용` |
| `된장 2, 대파 10` | 단위 없는 수량 | 재료와 숫자는 분리하되 단위는 비워 둠; `g`로 추정하지 않음 |
| `플레인 요거트(2Ts) + 꿀(1Ts)` | 하나의 구간에 두 재료가 합쳐진 표현 | 단일 재료로 억지 확정하지 않고 `MULTI_INGREDIENT_EXPRESSION`으로 검수 |

원문 전체는 CSV의 `source_ingredient_text`에 그대로 보존한다. 아래 파싱 결과는 원문을 대체하지 않는
검수용 파생값이다.

## 현재 파싱 방식

1. `<br>`는 줄바꿈으로, 대괄호 section은 section 경계로만 정규화한다.
2. 괄호 내부를 보호한 상태에서 쉼표·세미콜론·줄바꿈·글머리표로 구간을 나눈다.
3. `양념장`, `소스`, `육수`, `고명` 등 제목은 재료가 아닌 `SECTION_HEADER`로 보존한다.
4. 각 재료 구간에서 재료명, 수량, 단위, 괄호 안 가정용 단위, 준비·한정 표현을 분리한다.
5. 현재 Food Concept 정본명과 승인 alias만 대조한다. 상품 카테고리가 필요한 alias는 자동 확정하지 않는다.
6. `다진`, `채 썬` 등은 조리 준비 표현으로 보존할 뿐, 상품이 이미 손질돼 있어야 한다고 판단하지 않는다.

## 기계 후보 요약

- 표본 레시피: 100건
- 파싱된 재료 행: 1071건
- 상태: AMBIGUOUS 108, MATCHED 561, REVIEW 16, UNMAPPED 386
- 자동 연결 후보율: 52.4% (정확도가 아니라 검수 전 후보 비율)
- 원천 재료 결측 레시피: 3건

## 사유별 검토 목록

아래 사유는 정답 판정이 아니라, 사람이 어떤 종류의 결정을 내려야 하는지를 먼저 나누기 위한 기계 분류다.

### AMBIGUOUS_CONCEPT · 108행

같은 재료 표현이 현재 Food Master의 복수 branch와 연결된다.

| 재료 표현 | 빈도 | 기계 후보 |
| --- | ---: | --- |
| 양파 | 39 | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) |
| 마늘 | 26 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) |
| 다진 마늘 | 10 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) |
| 생강 | 7 | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) |
| 고구마 | 4 | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) |
| 다진마늘 | 4 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) |
| 마늘다진것 | 3 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) |
| 붉은 파프리카 | 2 | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) |
| 생강다진것 | 2 | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) |
| 고구마순 | 1 | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) |
| 노란 파프리카 | 1 | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) |
| 노랑파프리카 | 1 | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) |
| 녹차소금 | 1 | 녹차 (차류 > 녹차) / 소금 (조미료류 > 소금) |
| 다진양파 | 1 | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) |
| 마늘쫑 | 1 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) |
| 메밀면 | 1 | 메밀 (곡류 > 메밀) / 메밀 (채소류 > 메밀) |
| 빨강파프리카 | 1 | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) |
| 얇게 썬 생강 | 1 | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) |
| 톳 | 1 | 톳 (어패류 및 기타 수산물 > 톳) / 톳 (해조류 > 톳) |
| 편 마늘 | 1 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) |

### ALIAS_SCOPE_REVIEW · 16행

상품 카테고리 근거가 있어야 안전한 기존 alias가 레시피에 등장했다.

| 재료 표현 | 빈도 | 기계 후보 |
| --- | ---: | --- |
| 닭가슴살 | 4 | 닭고기 + part=가슴(껍질 제거) |
| 현미 | 4 | 멥쌀 + milling_form=현미 |
| 백미 | 2 | 멥쌀 + milling_form=백미 |
| 현미쌀 | 2 | 멥쌀 + milling_form=현미 |
| 대패삼겹살 | 1 | 돼지고기 + part=삼겹살 |
| 돼지등심 | 1 | 돼지고기 + part=등심 |
| 돼지목살다진것 | 1 | 돼지고기 + part=목심(목심살) |
| 우목심 | 1 | 돼지고기 + part=목심(목심살) |

### NO_FOOD_CONCEPT_CANDIDATE · 195행

현재 Concept명·승인 alias 어느 쪽에도 후보가 없다.

| 재료 표현 | 빈도 | 기계 후보 |
| --- | ---: | --- |
| 물 | 15 | 없음 |
| 두부 | 9 | 없음 |
| 깻잎 | 8 | 없음 |
| 다시마 | 6 | 없음 |
| 청주 | 6 | 없음 |
| 정종 | 5 | 없음 |
| 통깨 | 5 | 없음 |
| 검은깨 | 4 | 없음 |
| 오징어 | 4 | 없음 |
| 올리고당 | 4 | 없음 |
| 밥 | 3 | 없음 |
| 쪽파 | 3 | 없음 |
| 계란 | 2 | 없음 |
| 관자 | 2 | 없음 |
| 누룽지 | 2 | 없음 |
| 떡볶이떡 | 2 | 없음 |
| 라면 | 2 | 없음 |
| 맛술 | 2 | 없음 |
| 물엿 | 2 | 없음 |
| 배춧잎 | 2 | 없음 |
| 베이컨 | 2 | 없음 |
| 삼치 | 2 | 없음 |
| 숙주 | 2 | 없음 |
| 순두부 | 2 | 없음 |
| 실곤약 | 2 | 없음 |
| 어린잎 | 2 | 없음 |
| 어린잎채소 | 2 | 없음 |
| 파다진것 | 2 | 없음 |
| 판젤라틴 | 2 | 없음 |
| L.A갈비 | 1 | 없음 |
| 가다랑어포 | 1 | 없음 |
| 가쓰오부시 | 1 | 없음 |
| 가자미살 | 1 | 없음 |
| 건로즈메리 | 1 | 없음 |
| 검은콩 | 1 | 없음 |
| 검정깨 | 1 | 없음 |
| 곤약 | 1 | 없음 |
| 광어 | 1 | 없음 |
| 그린빈스 | 1 | 없음 |
| 김 | 1 | 없음 |

### DERIVED_FORM_OR_ALIAS_REVIEW · 118행

가루·즙·오일처럼 형태 alias 또는 별도 조리재료 Concept일 수 있다.

| 재료 표현 | 빈도 | 기계 후보 |
| --- | ---: | --- |
| 후춧가루 | 21 | 없음 |
| 식용유 | 12 | 없음 |
| 밀가루 | 8 | 없음 |
| 올리브오일 | 8 | 없음 |
| 레몬즙 | 7 | 없음 |
| 녹말가루 | 5 | 없음 |
| 빵가루 | 5 | 없음 |
| 튀김기름 | 5 | 없음 |
| 카레가루 | 4 | 없음 |
| 찹쌀가루 | 3 | 없음 |
| 겨자가루 | 2 | 없음 |
| 매실액 | 2 | 없음 |
| 튀김가루 | 2 | 없음 |
| 파슬리가루 | 2 | 없음 |
| 파인애플주스 | 2 | 없음 |
| 계피가루 | 1 | 없음 |
| 날콩가루 | 1 | 없음 |
| 넛맥가루 | 1 | 없음 |
| 다시마가루 | 1 | 없음 |
| 들깨가루 | 1 | 없음 |
| 땅콩가루 | 1 | 없음 |
| 라임즙 | 1 | 없음 |
| 레몬주스 | 1 | 없음 |
| 마늘가루 | 1 | 없음 |
| 매실원액 | 1 | 없음 |
| 메밀가루 | 1 | 없음 |
| 백년초가루 | 1 | 없음 |
| 백후춧가루 | 1 | 없음 |
| 부침가루 | 1 | 없음 |
| 뽕잎가루 | 1 | 없음 |
| 생강가루 | 1 | 없음 |
| 생강즙 | 1 | 없음 |
| 양파가루 | 1 | 없음 |
| 오렌지 주스 | 1 | 없음 |
| 오렌지주스 | 1 | 없음 |
| 오렌지즙 | 1 | 없음 |
| 치자가루 | 1 | 없음 |
| 카스텔라가루 | 1 | 없음 |
| 콩가루 | 1 | 없음 |
| 파프리카가루 | 1 | 없음 |

### PROCESSED_OR_COMPOUND_INGREDIENT · 72행

소스·장·크림 등 복합·가공 재료여서 원물 Concept으로 축약하면 위험하다.

| 재료 표현 | 빈도 | 기계 후보 |
| --- | ---: | --- |
| 식초 | 12 | 없음 |
| 생크림 | 11 | 없음 |
| 버터 | 8 | 없음 |
| 마요네즈 | 5 | 없음 |
| 고추장 | 2 | 없음 |
| 굴소스 | 2 | 없음 |
| 레드와인 | 2 | 없음 |
| 매실청 | 2 | 없음 |
| 무염버터 | 2 | 없음 |
| 케첩 | 2 | 없음 |
| 크림치즈 | 2 | 없음 |
| 녹인 무염 버터 | 1 | 없음 |
| 돈가스소스 | 1 | 없음 |
| 매실식초 | 1 | 없음 |
| 모짜렐라치즈 | 1 | 없음 |
| 모차렐라치즈 | 1 | 없음 |
| 발사믹드레싱 발사믹식초 | 1 | 없음 |
| 발사믹소스 | 1 | 없음 |
| 발사믹식초 | 1 | 없음 |
| 발 사믹식초 | 1 | 없음 |
| 볶음 소스 | 1 | 없음 |
| 사워크림 | 1 | 없음 |
| 생강청 | 1 | 없음 |
| 유자청 | 1 | 없음 |
| 적포도주 | 1 | 없음 |
| 조청 | 1 | 없음 |
| 치즈 | 1 | 없음 |
| 칠리소스 | 1 | 없음 |
| 커리 소스 | 1 | 없음 |
| 크림소스 | 1 | 없음 |
| 토마토소스 | 1 | 없음 |
| 토마토 페이스트 | 1 | 없음 |
| 파마산치즈 | 1 | 없음 |

### MULTI_INGREDIENT_EXPRESSION · 1행

한 구간에 둘 이상의 재료가 결합돼 있어 먼저 분리 규칙 검수가 필요하다.

| 재료 표현 | 빈도 | 기계 후보 |
| --- | ---: | --- |
| 플레인 요거트 | 1 | 없음 |

## 1. [413] 더덕비트물김치

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 더덕 50g | 더덕 | 50g | - | 더덕 | MATCHED |  |
| INGREDIENT | 양파 60g | 양파 | 60g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 청고추 15g | 청고추 | 15g | - | 고추 | MATCHED |  |
| INGREDIENT | 홍고추 15g | 홍고추 | 15g | - | 고추 | MATCHED |  |
| INGREDIENT | 식초 10g | 식초 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 국물 | 국물 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 국물 | 국물 : 비트 20g | 비트 | 20g | - | 비트 | MATCHED |  |
| 국물 | 함초소금 5g | 함초소금 | 5g | - | 소금 | MATCHED |  |
| 국물 | 생강청 30g | 생강청 | 30g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 국물 | 식초 15g | 식초 | 15g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |

## 2. [1037] 꽃게볶음

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 꽃게 70g | 꽃게 | 70g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 청주 2g | 청주 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 전분 3g | 전분 | 3g | - | 전분 | MATCHED |  |
| INGREDIENT | 실파 5g | 실파 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 참기름 2g | 참기름 | 2g | - | 참기름 | MATCHED |  |
| INGREDIENT | 건고추 3g | 건고추 | 3g | - | 고추 | MATCHED |  |
| INGREDIENT | 마늘다진것 3g | 마늘다진것 | 3g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 생강다진것 2g | 생강다진것 | 2g | 다진 | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루적당량 | 후춧가루 | 적당량 | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 양념장 | 양념장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념장 | 간장 2g | 간장 | 2g | - | 간장 | MATCHED |  |
| 양념장 | 청주 2g | 청주 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념장 | 설탕 3g | 설탕 | 3g | - | 설탕 | MATCHED |  |
| 양념장 | 물 3g | 물 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 3. [2973] 토마토 채소 계란찜

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 방울토마토 20g | 방울토마토 | 20g | - | 방울토마토 | MATCHED |  |
| INGREDIENT | 양파 5g | 양파 | 5g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 브로콜리 10g | 브로콜리 | 10g | - | 브로콜리 | MATCHED |  |
| INGREDIENT | 그린빈스 10g | 그린빈스 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 계란 80g | 계란 | 80g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 파마산치즈 3g | 파마산치즈 | 3g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 생크림 20g | 생크림 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 마늘 0.1g | 마늘 | 0.1g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 후추 0.1g | 후추 | 0.1g | - | 후추 | MATCHED |  |

## 4. [250] 단호박제육볶음

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 재료 | 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 재료 | 재료 돼지고기(불고기용, 100g) | 돼지고기 | 100g | 불고기용 | 돼지고기 | MATCHED |  |
| 재료 | 단호박(50g) | 단호박 | 50g | - | 단호박 | MATCHED |  |
| 재료 | 죽순(15g) | 죽순 | 15g | - | 죽순 | MATCHED |  |
| 재료 | 양파(10g) | 양파 | 10g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 재료 | 대파(10g) | 대파 | 10g | - | 대파 | MATCHED |  |
| 재료 | 마른 표고버섯(10g) | 마른 표고버섯 | 10g | - | 표고버섯 | MATCHED |  |
| 양념장 | 양념장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념장 | 양념장 저염간장(5g) | 저염간장 | 5g | - | 간장 | MATCHED |  |
| 양념장 | 고추장(10g) | 고추장 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 양념장 | 고춧가루(5g) | 고춧가루 | 5g | - | 고춧가루 | MATCHED |  |
| 양념장 | 된장육수 된장(5g) | 된장육수 된장 | 5g | - | 된장 | MATCHED |  |
| 양념장 | 물(150g) | 물 | 150g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 양념 다진 마늘(3g) | 다진 마늘 | 3g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념 | 부순 참깨(1g) | 부순 참깨 | 1g | - | 참깨 | MATCHED |  |
| 양념 | 참기름(1g) | 참기름 | 1g | - | 참기름 | MATCHED |  |

## 5. [808] 감자냉채

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 감자 40g | 감자 | 40g | - | 감자 | MATCHED |  |
| INGREDIENT | 래디쉬 5g | 래디쉬 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 오이 10g | 오이 | 10g | - | 오이 | MATCHED |  |
| 소스소개 단촛물 | 소스소개 단촛물 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스소개 단촛물 | 소스소개 단촛물:물60g | 물 | 60g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스소개 단촛물 | 식초 1.5g | 식초 | 1.5g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스소개 단촛물 | 설탕 1.5g | 설탕 | 1.5g | - | 설탕 | MATCHED |  |
| 소스소개 단촛물 | 파인애플주스 1.5g | 파인애플주스 | 1.5g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스소개 단촛물 | 소금 0.3g | 소금 | 0.3g | - | 소금 | MATCHED |  |
| 겨자초장 | 겨자초장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 겨자초장 | 겨자초장:겨자가루 1.5g | 겨자가루 | 1.5g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 겨자초장 | 물미지근한것 1g | 물미지근한것 | 1g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 겨자초장 | 설탕 2g | 설탕 | 2g | - | 설탕 | MATCHED |  |
| 겨자초장 | 식초 3g | 식초 | 3g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 겨자초장 | 소금 0.03g | 소금 | 0.03g | - | 소금 | MATCHED |  |
| 겨자초장 | 파인애플주스 1.6g | 파인애플주스 | 1.6g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 6. [314] 김말이두부스테이크

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 두부 100g | 두부 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 김 2g | 김 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 허브소금 1g | 허브소금 | 1g | - | 소금 | MATCHED |  |
| 소 | 소 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소 | 소 : 다진쇠고기 20g | 다진쇠고기 | 20g | 다진 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소 | 양파20g | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소 | 표고버섯10g | 표고버섯 | 10g | - | 표고버섯 | MATCHED |  |
| 소 | 새송이버섯 10g | 새송이버섯 | 10g | - | 큰느타리버섯(새송이버섯) | MATCHED |  |
| 소 | 밀가루 10g | 밀가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소 | 흰후추 0.3g | 흰후추 | 0.3g | - | 후추 | MATCHED |  |
| 곁들이채소 | 곁들이채소 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들이채소 | 곁들이채소 : 고구마 50g | 고구마 | 50g | - | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 곁들이채소 | 단호박 50g | 단호박 | 50g | - | 단호박 | MATCHED |  |
| 곁들이채소 | 양파 70g | 양파 | 70g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 곁들이채소 | 아스파라거스 10g | 아스파라거스 | 10g | - | 아스파라거스 | MATCHED |  |
| 레드와인소스 | 레드와인소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 레드와인소스 | 레드와인소스 : 레드와인 25g | 레드와인 | 25g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 레드와인소스 | 토마토 20g | 토마토 | 20g | - | 토마토 | MATCHED |  |
| 레드와인소스 | 마늘 3g | 마늘 | 3g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 레드와인소스 | 버터 5g | 버터 | 5g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 레드와인소스 | 올리브유 20g | 올리브유 | 20g | - | 올리브유 | MATCHED |  |
| 레드와인소스 | 허브소금 1g | 허브소금 | 1g | - | 소금 | MATCHED |  |
| 레드와인소스 | 발사믹식초 15g | 발사믹식초 | 15g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |

## 7. [468] L..A갈비구이

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | L.A갈비(200g) | L.A갈비 | 200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 배(20g) | 배 | 20g | - | 배 | MATCHED |  |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | - 양념 : 저염간장(20g) | 저염간장 | 20g | - | 간장 | MATCHED |  |
| 양념 | 월계수잎(5g) | 월계수잎 | 5g | - | 월계수 | MATCHED |  |
| 양념 | 통후추(5g) | 통후추 | 5g | - | 후추 | MATCHED |  |
| 양념 | 올리고당(20g) | 올리고당 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 정종(10g) | 정종 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 설탕(10g) | 설탕 | 10g | - | 설탕 | MATCHED |  |
| 양념 | 매실액(10g) | 매실액 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 양념 | 대파 다진것(20g) | 대파 다진것 | 20g | 다진 | 대파 | MATCHED |  |
| 양념 | 다진 마늘(20g) | 다진 마늘 | 20g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념 | 참기름(3g) | 참기름 | 3g | - | 참기름 | MATCHED |  |
| 양념 | 통깨(5g) | 통깨 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 8. [3466] 토마토 채소 가지롤

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2인분 기준 | 2인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 가정 간편식 재료 | 가정 간편식 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 가정 간편식 재료 | 순두부(1/2봉지=175g) | 순두부 | 1/2봉지=175g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 가정 간편식 재료 | 팽이버섯(150g) | 팽이버섯 | 150g | - | 팽이버섯 | MATCHED |  |
| 가정 간편식 재료 | 애호박(30g) | 애호박 | 30g | - | 애호박 | MATCHED |  |
| 가정 간편식 재료 | 양파(40g) | 양파 | 40g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 가정 간편식 재료 | 파(30g) | 파 | 30g | - | 파 | MATCHED |  |
| 가정 간편식 재료 | 청양고추(8g) | 청양고추 | 8g | - | 고추 | MATCHED |  |
| 가정 간편식 재료 | 느타리버섯(33g) | 느타리버섯 | 33g | - | 느타리버섯 | MATCHED |  |
| 가정 간편식 재료 | 마늘(18g) | 마늘 | 18g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 가정 간편식 재료 | 차돌박이(87g) | 차돌박이 | 87g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 추가 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 추가 재료 | 토마토(260g) | 토마토 | 260g | - | 토마토 | MATCHED |  |
| 추가 재료 | 가지(120g) | 가지 | 120g | - | 가지 | MATCHED |  |
| 추가 재료 | 올리브유(50g) | 올리브유 | 50g | - | 올리브유 | MATCHED |  |
| 추가 재료 | 레몬즙(8g) | 레몬즙 | 8g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 추가 재료 | 소금(15g) | 소금 | 15g | - | 소금 | MATCHED |  |
| 추가 재료 | 후추(6g) | 후추 | 6g | - | 후추 | MATCHED |  |

## 9. [886] 부추조개살 콩비지조림

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 콩비지 20g | 콩비지 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 조갯살 20g | 조갯살 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 부추 5g | 부추 | 5g | - | 부추 | MATCHED |  |
| INGREDIENT | 당근 5g | 당근 | 5g | - | 당근 | MATCHED |  |
| 소스소개 | 소스소개 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 조림장 | 조림장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 조림장 | 조림장:간장 1g | 간장 | 1g | - | 간장 | MATCHED |  |
| 조림장 | 청주 1g | 청주 | 1g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 조림장 | 조미술 1g | 조미술 | 1g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 조림장 | 설탕 1g | 설탕 | 1g | - | 설탕 | MATCHED |  |
| 조림장 | 생강즙 1g | 생강즙 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 조림장 | 마늘다진것 0.5g | 마늘다진것 | 0.5g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |

## 10. [458] 소고기채소볶음

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소고기등심(150g) | 소고기등심 | 150g | - | 소고기 | MATCHED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.3g) | 후춧가루 | 0.3g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 올리브오일(10g) | 올리브오일 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 브로컬리(30g) | 브로컬리 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 토마토(30g) | 토마토 | 30g | - | 토마토 | MATCHED |  |
| INGREDIENT | 파프리카(30g) | 파프리카 | 30g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 식용유(10g) | 식용유 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 포도주스(50g) | 포도주스 | 50g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 올리고당(10g) | 올리고당 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 칠리소스(50g) | 칠리소스 | 50g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |

## 11. [472] 맥적구이

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 돼지고기(120g) | 돼지고기 | 120g | - | 돼지고기 | MATCHED |  |
| INGREDIENT | 생강(10g) | 생강 | 10g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 소금(0.2g) | 소금 | 0.2g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 저염간장(20g) | 저염간장 | 20g | - | 간장 | MATCHED |  |
| INGREDIENT | 정종(10g) | 정종 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |
| INGREDIENT | 대파(10g) | 대파 | 10g | - | 대파 | MATCHED |  |
| INGREDIENT | 마늘(20g) | 마늘 | 20g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 참기름(5g) | 참기름 | 5g | - | 참기름 | MATCHED |  |
| INGREDIENT | 통깨(3g) | 통깨 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 새송이버섯(20g) | 새송이버섯 | 20g | - | 큰느타리버섯(새송이버섯) | MATCHED |  |
| INGREDIENT | 표고버섯(20g) | 표고버섯 | 20g | - | 표고버섯 | MATCHED |  |
| INGREDIENT | 가지(20g) | 가지 | 20g | - | 가지 | MATCHED |  |
| INGREDIENT | 홍피망(20g) | 홍피망 | 20g | - | 피망 | MATCHED |  |
| 된장소스 | 된장소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 된장소스 | - 된장소스 : 된장(10g) | 된장 | 10g | - | 된장 | MATCHED |  |
| 된장소스 | 마요네즈(20g) | 마요네즈 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 된장소스 | 생크림(10g) | 생크림 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 된장소스 | 다진 땅콩(20g) | 다진 땅콩 | 20g | 다진 | 땅콩 | MATCHED |  |

## 12. [181] 양배추감자전

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 : 감자 100g(1개) | 감자 | 100g(1개) | - | 감자 | MATCHED |  |
| 주재료 | 양배추 150g(1/2개) | 양배추 | 150g(1/2개) | - | 양배추 | MATCHED |  |
| 주재료 | 당근 15g(1/10개) | 당근 | 15g(1/10개) | - | 당근 | MATCHED |  |
| 주재료 | 두부 20g(1/20모) | 두부 | 20g(1/20모) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 주재료 | 돼지고기 30g | 돼지고기 | 30g | - | 돼지고기 | MATCHED |  |
| 주재료 | 청양고추 5g(1개) | 청양고추 | 5g(1개) | - | 고추 | MATCHED |  |
| 주재료 | 부침가루 45g(3큰술) | 부침가루 | 45g(3큰술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 주재료 | 달걀 60g(1개) | 달걀 | 60g(1개) | - | 달걀 | MATCHED |  |
| 주재료 | 식용유 15g(1큰술) | 식용유 | 15g(1큰술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | 소스 : 오렌지즙 15g(1큰술) | 오렌지즙 | 15g(1큰술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 간장 2g(1/2작은술) | 간장 | 2g(1/2작은술) | - | 간장 | MATCHED |  |
| 소스 | 식초 10g(2작은술) | 식초 | 10g(2작은술) | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |

## 13. [2981] 비타 오이 물김치

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 오이 30g | 오이 | 30g | - | 오이 | MATCHED |  |
| INGREDIENT | 무 50g | 무 | 50g | - | 무 | MATCHED |  |
| INGREDIENT | 홍고추 10g | 홍고추 | 10g | - | 고추 | MATCHED |  |
| INGREDIENT | 파프리카 20g | 파프리카 | 20g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 당근 20g | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 미나리 10g | 미나리 | 10g | - | 미나리 | MATCHED |  |
| INGREDIENT | 식초 30g | 식초 | 30g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 배 30g | 배 | 30g | - | 배 | MATCHED |  |
| INGREDIENT | 고춧가루 10g | 고춧가루 | 10g | - | 고춧가루 | MATCHED |  |
| INGREDIENT | 설탕 5g | 설탕 | 5g | - | 설탕 | MATCHED |  |

## 14. [535] 닭고기월남쌈

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기살(100g) | 닭고기살 | 100g | - | 닭고기 | MATCHED |  |
| INGREDIENT | 로즈마리(5g) | 로즈마리 | 5g | - | 로즈마리 | MATCHED |  |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 소금(0.5g) | 소금 | 0.5g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 오이(30g) | 오이 | 30g | - | 오이 | MATCHED |  |
| INGREDIENT | 파프리카(30g) | 파프리카 | 30g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 당근(30g) | 당근 | 30g | - | 당근 | MATCHED |  |
| INGREDIENT | 라이스페이퍼(20g) | 라이스페이퍼 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 녹말가루(30g) | 녹말가루 | 30g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 식용유(20g) | 식용유 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 다진 마늘(10g) | 다진 마늘 | 10g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 고춧가루(10g) | 고춧가루 | 10g | - | 고춧가루 | MATCHED |  |
| 소스 | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |
| 소스 | 식초(20g) | 식초 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 레몬즙(10g) | 레몬즙 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 15. [646] 깻잎애호박찜

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 애호박(1개) | 애호박 | 1개 | - | 애호박 | MATCHED |  |
| INGREDIENT | 깻잎(3장) | 깻잎 | 3장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 양파(30g) | 양파 | 30g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 피망(30g) | 피망 | 30g | - | 피망 | MATCHED |  |
| INGREDIENT | 파프리카(50g) | 파프리카 | 50g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 저염간장(50g) | 저염간장 | 50g | - | 간장 | MATCHED |  |
| INGREDIENT | 매실액(20g) | 매실액 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 16. [3016] 매운락교무침

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 필수 재료 | 필수 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 필수 재료 | 필수 재료 : 락교(30g) | 락교 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 필수 재료 | 쪽파(2g) | 쪽파 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 필수 재료 | 마늘(0.1g) | 마늘 | 0.1g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념장 | 양념장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념장 | 양념장 : 고춧가루(0.3g) | 고춧가루 | 0.3g | - | 고춧가루 | MATCHED |  |
| 양념장 | 설탕(0.3g) | 설탕 | 0.3g | - | 설탕 | MATCHED |  |
| 양념장 | 참기름(0.1g) | 참기름 | 0.1g | - | 참기름 | MATCHED |  |
| 양념장 | 참깨(0.1g) | 참깨 | 0.1g | - | 참깨 | MATCHED |  |

## 17. [563] 미니함박스테이크

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소고기(100g) | 소고기 | 100g | - | 소고기 | MATCHED |  |
| INGREDIENT | 돼지고기(100g) | 돼지고기 | 100g | - | 돼지고기 | MATCHED |  |
| INGREDIENT | 대추(2알) | 대추 | 2알 | - | 대추 | MATCHED |  |
| INGREDIENT | 양파(50g) | 양파 | 50g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 마늘(10g) | 마늘 | 10g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 새송이버섯(1개) | 새송이버섯 | 1개 | - | 큰느타리버섯(새송이버섯) | MATCHED |  |
| INGREDIENT | 파프리카(50g) | 파프리카 | 50g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 배춧잎(1장) | 배춧잎 | 1장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 단호박(1/4개) | 단호박 | 1/4개 | - | 단호박 | MATCHED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 배(1/4개) | 배 | 1/4개 | - | 배 | MATCHED |  |
| INGREDIENT | 저염간장(30g) | 저염간장 | 30g | - | 간장 | MATCHED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |

## 18. [3180] 고구마순들깨나물

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 고구마순 60g | 고구마순 | 60g | - | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 들깨가루 20g | 들깨가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 다시마 2g | 다시마 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소금 1g | 소금 | 1g | - | 소금 | MATCHED |  |
| INGREDIENT | 참기름 2g | 참기름 | 2g | - | 참기름 | MATCHED |  |

## 19. [819] 수삼 냉채

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 수삼 10g | 수삼 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 배 20g | 배 | 20g | - | 배 | MATCHED |  |
| INGREDIENT | 오이 20g | 오이 | 20g | - | 오이 | MATCHED |  |
| INGREDIENT | 샐러리 20g > | 샐러리 | 20g > | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스소개 | 소스소개 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 저나트륨내채소스 | 저나트륨내채소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 저나트륨내채소스 | 저나트륨내채소스:대추 1g | 대추 | 1g | - | 대추 | MATCHED |  |
| 저나트륨내채소스 | 유자청 10g | 유자청 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 저나트륨내채소스 | 소금 0.5g | 소금 | 0.5g | - | 소금 | MATCHED |  |
| 저나트륨내채소스 | 식초 2g | 식초 | 2g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 저나트륨내채소스 | 꿀 2g | 꿀 | 2g | - | 꿀 | MATCHED |  |

## 20. [3578] 열무톳김치

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1인분 기준 | 1인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 열무(30g) | 열무 | 30g | - | 열무 | MATCHED |  |
| 주재료 | 톳(10g) | 톳 | 10g | - | 톳 (어패류 및 기타 수산물 > 톳) / 톳 (해조류 > 톳) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 마늘(3g) | 마늘 | 3g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 생강(1g) | 생강 | 1g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 어간장(5g) | 어간장 | 5g | - | 간장 | MATCHED |  |
| 양념 | 고춧가루(2g) | 고춧가루 | 2g | - | 고춧가루 | MATCHED |  |
| 양념 | 통깨(2g) | 통깨 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 21. [3081] 매실입은가지닭볶음탕

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기 100g | 닭고기 | 100g | - | 닭고기 | MATCHED |  |
| INGREDIENT | 가지 30g | 가지 | 30g | - | 가지 | MATCHED |  |
| INGREDIENT | 매실엑기스 5g | 매실엑기스 | 5g | - | 매실 | MATCHED |  |
| INGREDIENT | 파 5g | 파 | 5g | - | 파 | MATCHED |  |
| INGREDIENT | 마늘2g | 마늘 | 2g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 대두유 3g | 대두유 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 간장 3g | 간장 | 3g | - | 간장 | MATCHED |  |
| INGREDIENT | 식초 2g | 식초 | 2g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 미림 2g | 미림 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 올리고당 2g | 올리고당 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 참기름 1g | 참기름 | 1g | - | 참기름 | MATCHED |  |

## 22. [861] 케이준 스타일 닭고기 요리

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살 100g | 닭가슴살 | 100g | - | 닭고기 + part=가슴(껍질 제거) | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 식용유 8g | 식용유 | 8g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 파프리카가루 2g | 파프리카가루 | 2g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 키엔페퍼 1g | 키엔페퍼 | 1g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 양파가루 1g | 양파가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 마늘가루 1g | 마늘가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 후추 1g | 후추 | 1g | - | 후추 | MATCHED |  |
| INGREDIENT | 흰후춧가루 1g | 흰후춧가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 오레가노마른것 0.5g | 오레가노마른것 | 0.5g | - | 오레가노 | MATCHED |  |
| INGREDIENT | 타임 마른것 0.5g | 타임 마른것 | 0.5g | - | 타임 | MATCHED |  |
| INGREDIENT | 바질마른것 1g | 바질마른것 | 1g | - | 바질 | MATCHED |  |
| INGREDIENT | 로즈마리마른것 0.5g | 로즈마리마른것 | 0.5g | - | 로즈마리 | MATCHED |  |
| *선택 | *선택 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| *선택 | *선택:황설탕 1g | 황설탕 | 1g | - | 설탕 | MATCHED |  |

## 23. [471] 샌드스테이크

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살(120g) | 닭가슴살 | 120g | - | 닭고기 + part=가슴(껍질 제거) | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 소금(0.1g) | 소금 | 0.1g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 버터(10g) | 버터 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 느타리버섯(20g) | 느타리버섯 | 20g | - | 느타리버섯 | MATCHED |  |
| INGREDIENT | 시금치(20g) | 시금치 | 20g | - | 시금치 | MATCHED |  |
| INGREDIENT | 굴소스(5g) | 굴소스 | 5g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 올리브오일(10g) | 올리브오일 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 카레소스 | 카레소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 카레소스 | - 카레소스 : 베이컨(20g) | 베이컨 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 카레소스 | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 카레소스 | 카레가루(20g) | 카레가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 카레소스 | 대파(10g) | 대파 | 10g | - | 대파 | MATCHED |  |
| 카레소스 | 생크림(20g) | 생크림 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 카레소스 | 우유(50g) | 우유 | 50g | - | 우유 | MATCHED |  |
| 곁들임 | 곁들임 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들임 | - 곁들임 : 어린잎채소(10g) | 어린잎채소 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 24. [391] 토마토소고기장조림

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소고기 우둔살 200g | 소고기 우둔살 | 200g | - | 소고기 | MATCHED |  |
| INGREDIENT | 메추리알 100g | 메추리알 | 100g | - | 메추리알 | MATCHED |  |
| INGREDIENT | 방울토마토 100g | 방울토마토 | 100g | - | 방울토마토 | MATCHED |  |
| INGREDIENT | 마늘 30g | 마늘 | 30g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 꽈리고추 50g | 꽈리고추 | 50g | - | 고추 | MATCHED |  |
| INGREDIENT | 양파 45g | 양파 | 45g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념장 | 양념장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념장 | 양념장 : 맛간장 30g | 맛간장 | 30g | - | 간장 | MATCHED |  |
| 양념장 | 흰후추 1g | 흰후추 | 1g | - | 후추 | MATCHED |  |
| 양념장 | 어간장 15g | 어간장 | 15g | - | 간장 | MATCHED |  |
| 양념장 | 설탕 15g | 설탕 | 15g | - | 설탕 | MATCHED |  |

## 25. [434] 훈제연어롤

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 훈제연어(100g) | 훈제연어 | 100g | - | 연어 | MATCHED |  |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 피클(20g) | 피클 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 오렌지(30g) | 오렌지 | 30g | - | 오렌지 | MATCHED |  |
| 소스 | 오렌지 주스(20g) | 오렌지 주스 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 설탕(10g) | 설탕 | 10g | - | 설탕 | MATCHED |  |
| 소스 | 레몬(10g) | 레몬 | 10g | - | 레몬 | MATCHED |  |
| 소스 | 물녹말(10g) | 물녹말 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 스위트칠리(20g) | 스위트칠리 | 20g | - | 칠리 | MATCHED |  |
| 곁들임채소 | 곁들임채소 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들임채소 | - 곁들임채소 : 아스파라거스(20g) | 아스파라거스 | 20g | - | 아스파라거스 | MATCHED |  |
| 곁들임채소 | 어린잎(10g) | 어린잎 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 26. [3469] 미옹 카레

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2인분 기준 | 2인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 간편식 재료 | 간편식 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 간편식 재료 | 커리 소스(80g) | 커리 소스 | 80g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 간편식 재료 | 홍새우 튀김(150g) | 홍새우 튀김 | 150g | - | 새우 | MATCHED |  |
| 간편식 재료 | 컬리플라워(50g) | 컬리플라워 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 간편식 재료 | 감자튀김(100g) | 감자튀김 | 100g | - | 감자 | MATCHED |  |
| 추가 재료 | 추가 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 추가 재료 | 감자(2개=360g) | 감자 | 2개=360g | - | 감자 | MATCHED |  |
| 추가 재료 | 불린 미역(70g, 마른 미역 10g) | 불린 미역 | 70g, 마른 미역 10g | 불린 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 양파(110g) | 양파 | 110g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 추가 재료 | 식용유(10g) | 식용유 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 추가 재료 | 물(100g) | 물 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 27. [3577] 부추 배무침

- 분류: 반찬
- 조리 방법: 기타
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1인분 기준 | 1인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 부추(30g) | 부추 | 30g | - | 부추 | MATCHED |  |
| 주재료 | 양파(10g) | 양파 | 10g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 배(15g) | 배 | 15g | - | 배 | MATCHED |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 다진 마늘(8g) | 다진 마늘 | 8g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념 | 고춧가루(8g) | 고춧가루 | 8g | - | 고춧가루 | MATCHED |  |
| 양념 | 멸치액젓(6g) | 멸치액젓 | 6g | - | 멸치 | MATCHED |  |
| 양념 | 저염간장(3g) | 저염간장 | 3g | - | 간장 | MATCHED |  |
| 양념 | 레몬즙(10g) | 레몬즙 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 양념 | 통깨(4g) | 통깨 | 4g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 28. [2969] 삼치튀김, 타르타르소스

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 삼치 50g | 삼치 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 튀김가루 30g | 튀김가루 | 30g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 계란 60g | 계란 | 60g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 마요네즈 15g | 마요네즈 | 15g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 홍고추 2g | 홍고추 | 2g | - | 고추 | MATCHED |  |
| INGREDIENT | 청양고추 2g | 청양고추 | 2g | - | 고추 | MATCHED |  |
| INGREDIENT | 후추 3g | 후추 | 3g | - | 후추 | MATCHED |  |
| INGREDIENT | 양파 5g | 양파 | 5g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 레몬즙 20g | 레몬즙 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 식용유 5g | 식용유 | 5g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 물 20g | 물 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 29. [751] 돼지갈비구이와 백김치와인조림

- 분류: 반찬
- 조리 방법: 굽기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료: 돼지등갈비 200(갈비살 70) | 돼지등갈비 | 200(갈비살 70) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 주재료 | 물 500 | 물 | 500 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 주재료 | 된장 2 | 된장 | 2 | - | 된장 | MATCHED |  |
| 주재료 | 대파 10 | 대파 | 10 | - | 대파 | MATCHED |  |
| 주재료 | 생강 3 | 생강 | 3 | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 올리브유 4 | 올리브유 | 4 | - | 올리브유 | MATCHED |  |
| 주재료 | 후추 0.02 | 후추 | 0.02 | - | 후추 | MATCHED |  |
| 주재료 | 소금 0.38 | 소금 | 0.38 | - | 소금 | MATCHED |  |
| 김치조림 | 김치조림 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 김치조림 | 김치조림: 백김치 60 | 백김치 | 60 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 김치조림 | 적포도주 40 | 적포도주 | 40 | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 김치조림 | 맛술 15 | 맛술 | 15 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 김치조림 | 꿀 3 | 꿀 | 3 | - | 꿀 | MATCHED |  |

## 30. [752] 오징어오곡밥순대

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료: 오징어 30 | 오징어 | 30 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 주재료 | 오곡밥 30 | 오곡밥 | 30 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 주재료 | 데친 취나물 10 | 데친 취나물 | 10 | 데친 | 취나물 | MATCHED |  |
| 주재료 | 간장 3 | 간장 | 3 | - | 간장 | MATCHED |  |
| 주재료 | 다진 마늘 2.5 | 다진 마늘 | 2.5 | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 후추 0.01 | 후추 | 0.01 | - | 후추 | MATCHED |  |
| 주재료 | 참기름 1 | 참기름 | 1 | - | 참기름 | MATCHED |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | 소스: 데쳐서 다진 취나물 5 | 데쳐서 다진 취나물 | 5 | 다진 | 취나물 | MATCHED |  |
| 소스 | 청양고추 2 | 청양고추 | 2 | - | 고추 | MATCHED |  |
| 소스 | 간장 1.5 | 간장 | 1.5 | - | 간장 | MATCHED |  |
| 소스 | 참기름 1 | 참기름 | 1 | - | 참기름 | MATCHED |  |
| 소스 | 설탕 1 | 설탕 | 1 | - | 설탕 | MATCHED |  |
| 소스 | 다진 마늘 1 | 다진 마늘 | 1 | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 된장 0.75 | 된장 | 0.75 | - | 된장 | MATCHED |  |

## 31. [21] 땅콩소스 버섯가지나물

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 필수 재료 | 필수 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 필수 재료 | 필수 재료 : 가지(15g) | 가지 | 15g | - | 가지 | MATCHED |  |
| 필수 재료 | 새송이버섯(15g) | 새송이버섯 | 15g | - | 큰느타리버섯(새송이버섯) | MATCHED |  |
| 필수 재료 | 표고버섯(10g) | 표고버섯 | 10g | - | 표고버섯 | MATCHED |  |
| 땅콩 소스 | 땅콩 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 땅콩 소스 | 땅콩 소스 : 땅콩가루(5g) | 땅콩가루 | 5g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 땅콩 소스 | 다진마늘(2g) | 다진마늘 | 2g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 땅콩 소스 | 참기름(2g) | 참기름 | 2g | - | 참기름 | MATCHED |  |
| 땅콩 소스 | 저염간장(1g) | 저염간장 | 1g | - | 간장 | MATCHED |  |

## 32. [638] 초계탕과 사색곤약

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기(1마리) | 닭고기 | 1마리 | - | 닭고기 | MATCHED |  |
| INGREDIENT | 가시오가피(10g) | 가시오가피 | 10g | - | 가시오가피 | MATCHED |  |
| INGREDIENT | 대파(20g) | 대파 | 20g | - | 대파 | MATCHED |  |
| INGREDIENT | 다시마(10g) | 다시마 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 건새우(20g) | 건새우 | 20g | - | 새우 | MATCHED |  |
| INGREDIENT | 실곤약(100g) | 실곤약 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 비트(30g) | 비트 | 30g | - | 비트 | MATCHED |  |
| INGREDIENT | 치자가루(10g) | 치자가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 마늘(20g) | 마늘 | 20g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.01g) | 후춧가루 | 0.01g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 양파(50g) | 양파 | 50g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 오이(50g) | 오이 | 50g | - | 오이 | MATCHED |  |
| INGREDIENT | 겨자가루(10g) | 겨자가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 식초(20g) | 식초 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |

## 33. [29] 부추 콩가루 찜

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 1인분 조선부추 50g | 조선부추 | 50g | - | 부추 | MATCHED |  |
| INGREDIENT | 날콩가루 7g(1⅓작은술) | 날콩가루 | 7g(1⅓작은술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 양념장 | 양념장 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념장 | ·양념장 : 저염간장 3g(2/3작은술) | 저염간장 | 3g(2/3작은술) | - | 간장 | MATCHED |  |
| 양념장 | 다진 대파 5g(1작은술) | 다진 대파 | 5g(1작은술) | 다진 | 대파 | MATCHED |  |
| 양념장 | 다진 마늘 2g(1/2쪽) | 다진 마늘 | 2g(1/2쪽) | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념장 | 고춧가루 2g(1/3작은술) | 고춧가루 | 2g(1/3작은술) | - | 고춧가루 | MATCHED |  |
| 양념장 | 요리당 2g(1/3작은술) | 요리당 | 2g(1/3작은술) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념장 | 참기름 2g(1/3작은술) | 참기름 | 2g(1/3작은술) | - | 참기름 | MATCHED |  |
| 양념장 | 참깨 약간 | 참깨 | 약간 | - | 참깨 | MATCHED |  |

## 34. [633] 양배추 쌈말이

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 양배추(120g) | 양배추 | 120g | - | 양배추 | MATCHED |  |
| INGREDIENT | 돼지고기(100g) | 돼지고기 | 100g | - | 돼지고기 | MATCHED |  |
| INGREDIENT | 깻잎(5장) | 깻잎 | 5장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 사과(1/2개) | 사과 | 1/2개 | - | 사과 | MATCHED |  |
| INGREDIENT | 파프리카(50g) | 파프리카 | 50g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 다시마(10g) | 다시마 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 마늘(10g) | 마늘 | 10g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 저염간장(20g) | 저염간장 | 20g | - | 간장 | MATCHED |  |
| INGREDIENT | 후춧가루(0.01g) | 후춧가루 | 0.01g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 가쓰오부시(10g) | 가쓰오부시 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 35. [3095] 단호박떡볶이

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 떡볶이떡 26g | 떡볶이떡 | 26g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 단호박 14.5 g | 단호박 | 14.5 g | - | 단호박 | MATCHED |  |
| INGREDIENT | 브로콜리 1.6g | 브로콜리 | 1.6g | - | 브로콜리 | MATCHED |  |
| INGREDIENT | 우유 4ml | 우유 | 4ml | - | 우유 | MATCHED |  |
| INGREDIENT | 생크림 2.6g | 생크림 | 2.6g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 검정깨 0.01g | 검정깨 | 0.01g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 36. [565] 봄옷을 입은 닭

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기(가슴살, 100g) | 닭고기 | 100g | 가슴살 | 닭고기 | MATCHED |  |
| INGREDIENT | 취나물(20g) | 취나물 | 20g | - | 취나물 | MATCHED |  |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 | - | 달걀 | MATCHED |  |
| INGREDIENT | 애호박(1/2개) | 애호박 | 1/2개 | - | 애호박 | MATCHED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 표고버섯(1개) | 표고버섯 | 1개 | - | 표고버섯 | MATCHED |  |
| INGREDIENT | 오이(50g) | 오이 | 50g | - | 오이 | MATCHED |  |
| INGREDIENT | 파프리카(50g) | 파프리카 | 50g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 고구마(50g) | 고구마 | 50g | - | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 누룽지(20g) | 누룽지 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 미나리(20g) | 미나리 | 20g | - | 미나리 | MATCHED |  |

## 37. [973] 수퍼 브리또

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 양파 10g | 양파 | 10g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 할라피뇨 3g | 할라피뇨 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 쇠고기갈은것 10g | 쇠고기갈은것 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 토마토콩카세 10g | 토마토콩카세 | 10g | 콩카세 | 토마토 | MATCHED |  |
| INGREDIENT | 양상추 10g | 양상추 | 10g | - | 상추 | MATCHED |  |
| INGREDIENT | 올리브오일 1g | 올리브오일 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 또띠아8인치 30g | 또띠아8인치 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 아보카도 6g | 아보카도 | 6g | - | 아보카도 | MATCHED |  |
| INGREDIENT | 사워크림 3g | 사워크림 | 3g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루 적당량 | 후춧가루 | 적당량 | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 강낭콩 퓨레 | 강낭콩 퓨레 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 강낭콩 퓨레 | 강낭콩 40g | 강낭콩 | 40g | - | 강낭콩 | MATCHED |  |
| 강낭콩 퓨레 | 베이컨 2g | 베이컨 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 강낭콩 퓨레 | 마늘 1g | 마늘 | 1g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 강낭콩 퓨레 | 양파 10g | 양파 | 10g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 강낭콩 퓨레 | 바질마른것 약간 | 바질마른것 | 약간 | - | 바질 | MATCHED |  |
| 살사 | 살사 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 살사 | 배 3g | 배 | 3g | - | 배 | MATCHED |  |
| 살사 | 오렌지 3g | 오렌지 | 3g | - | 오렌지 | MATCHED |  |
| 살사 | 레몬주스 2g | 레몬주스 | 2g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 살사 | 파프리카 가루 1g | 파프리카 가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 38. [781] 갯벌의 여왕 모시조개의 달콤한 유혹

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 바지락(모시조개( 200g(30개), 양파 15g(2*4cm), 마늘 10g(2쪽), 마른 홍고추 1g(1/5개), 올리브유 15g(1큰술), 호이트와인 15ml(1큰술), 쳥양고추 3g(1/3개), 저염치즈 10g(2작은술), 후추 약간, 바질 약간 | 바지락(모시조개 | 200g(30개), 양파 15g(2*4cm), 마늘 10g(2쪽), 마른 홍고추 1g(1/5개), 올리브유 15g(1큰술), 호이트와인 15ml(1큰술), 쳥양고추 3g(1/3개), 저염치즈 10g(2작은술), 후추 약간, 바질 약간 | - | 바지락 | MATCHED |  |

## 39. [2965] 브로콜리견과류복음

- 분류: 반찬
- 조리 방법: 볶기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 필수재료 | 필수재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 필수재료 | 필수재료 : 브로콜리 70g | 브로콜리 | 70g | - | 브로콜리 | MATCHED |  |
| 필수재료 | 아몬드슬라이스 5g | 아몬드슬라이스 | 5g | 슬라이스 | 아몬드 | MATCHED |  |
| 필수재료 | 캐슈넛 10g | 캐슈넛 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 양념 : 무염버터 10g | 무염버터 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 양념 | 소금 0.3g | 소금 | 0.3g | - | 소금 | MATCHED |  |

## 40. [567] 삼계치킨롤

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭고기(1마리) | 닭고기 | 1마리 | - | 닭고기 | MATCHED |  |
| INGREDIENT | 인삼(2뿌리) | 인삼 | 2뿌리 | - | 인삼 | MATCHED |  |
| INGREDIENT | 대추(3알) | 대추 | 3알 | - | 대추 | MATCHED |  |
| INGREDIENT | 찹쌀(100g) | 찹쌀 | 100g | - | 찹쌀 | MATCHED |  |
| INGREDIENT | 양파(50g) | 양파 | 50g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 대파(20g) | 대파 | 20g | - | 대파 | MATCHED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 마늘(20g) | 마늘 | 20g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 생강(5g) | 생강 | 5g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 월계수잎(2장) | 월계수잎 | 2장 | - | 월계수 | MATCHED |  |
| INGREDIENT | 통후추(10알) | 통후추 | 10알 | - | 후추 | MATCHED |  |

## 41. [692] 양배추두부찜과 양파케첩소스

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOURCE_MISSING | (원천 재료 없음) | - | - | - | 없음 | SOURCE_MISSING · SOURCE_INGREDIENT_TEXT_MISSING |  |

## 42. [946] 케첩 완자

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 돼지목살다진것 50g | 돼지목살다진것 | 50g | 다진 | 돼지고기 + part=목심(목심살) | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 청경채 20g | 청경채 | 20g | - | 청경채 | MATCHED |  |
| INGREDIENT | 케첩 10g | 케첩 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 파다진것 5g | 파다진것 | 5g | 다진 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 생강다진것 5g | 생강다진것 | 5g | 다진 | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 전분 5g | 전분 | 5g | - | 전분 | MATCHED |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 | - | 소금 | MATCHED |  |

## 43. [249] 해산물두부샌드

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 재료 | 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 재료 | 재료 두부(80g) | 두부 | 80g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 새우(20g) | 새우 | 20g | - | 새우 | MATCHED |  |
| 재료 | 관자(20g) | 관자 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 파프리카(20g) | 파프리카 | 20g | - | 파프리카 | MATCHED |  |
| 재료 | 새싹채소(20g) | 새싹채소 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 완두콩드레싱 삶은 완두콩(30g) | 완두콩드레싱 삶은 완두콩 | 30g | - | 완두 | MATCHED |  |
| 재료 | 두유(40g) | 두유 | 40g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 꿀(15g) | 꿀 | 15g | - | 꿀 | MATCHED |  |
| 재료 | 검은깨(5g) | 검은깨 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 44. [683] 깻잎단호박튀김

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 깻잎 5g | 깻잎 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 단호박 30g | 단호박 | 30g | - | 단호박 | MATCHED |  |
| INGREDIENT | 호두 5g | 호두 | 5g | - | 호두 | MATCHED |  |
| INGREDIENT | 꿀 3g | 꿀 | 3g | - | 꿀 | MATCHED |  |
| INGREDIENT | 찹쌀가루 10g | 찹쌀가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 물 15g | 물 | 15g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 콩기름 4g | 콩기름 | 4g | - | 콩기름 | MATCHED |  |

## 45. [28] 새우 두부 계란찜

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 새우두부계란찜 | 새우두부계란찜 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 새우두부계란찜 | 연두부 75g(3/4모) | 연두부 | 75g(3/4모) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 새우두부계란찜 | 칵테일새우 20g(5마리) | 칵테일새우 | 20g(5마리) | - | 새우 | MATCHED |  |
| 새우두부계란찜 | 달걀 30g(1/2개) | 달걀 | 30g(1/2개) | - | 달걀 | MATCHED |  |
| 새우두부계란찜 | 생크림 13g(1큰술) | 생크림 | 13g(1큰술) | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 새우두부계란찜 | 설탕 5g(1작은술) | 설탕 | 5g(1작은술) | - | 설탕 | MATCHED |  |
| 새우두부계란찜 | 무염버터 5g(1작은술) | 무염버터 | 5g(1작은술) | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 고명 | 고명 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 고명 | 시금치 10g(3줄기) | 시금치 | 10g(3줄기) | - | 시금치 | MATCHED |  |

## 46. [541] 닭가슴살현미스테이크

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살(150g) | 닭가슴살 | 150g | - | 닭고기 + part=가슴(껍질 제거) | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 정종(10g) | 정종 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 카레가루(20g) | 카레가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 현미쌀(50g) | 현미쌀 | 50g | - | 멥쌀 + milling_form=현미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 튀김기름(200g) | 튀김기름 | 200g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 토마토소스(50g) | 토마토소스 | 50g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 생크림(20g) | 생크림 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 곁들임채소 | 곁들임채소 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들임채소 | - 곁들임채소 : 적양배추(20g) | 적양배추 | 20g | - | 양배추 | MATCHED |  |
| 곁들임채소 | 양배추(20g) | 양배추 | 20g | - | 양배추 | MATCHED |  |

## 47. [366] 장어찜

- 분류: 반찬
- 조리 방법: 찌기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 장어 250g | 장어 | 250g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 우유 100g | 우유 | 100g | - | 우유 | MATCHED |  |
| INGREDIENT | 후추 1g | 후추 | 1g | - | 후추 | MATCHED |  |
| 곁들이 샐러드 | 곁들이 샐러드 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들이 샐러드 | 곁들이 샐러드 : 우엉 25g | 우엉 | 25g | - | 우엉 | MATCHED |  |
| 곁들이 샐러드 | 인삼 20g | 인삼 | 20g | - | 인삼 | MATCHED |  |
| 곁들이 샐러드 | 미나리 20g | 미나리 | 20g | - | 미나리 | MATCHED |  |
| 곁들이 샐러드 | 팽이 15g | 팽이 | 15g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 곁들이 샐러드 | 양파 40g | 양파 | 40g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 샐러드소스 | 샐러드소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 샐러드소스 | 샐러드소스 : 청고추 17g | 청고추 | 17g | - | 고추 | MATCHED |  |
| 샐러드소스 | 홍고추 15g | 홍고추 | 15g | - | 고추 | MATCHED |  |
| 샐러드소스 | 맛간장 7g | 맛간장 | 7g | - | 간장 | MATCHED |  |

## 48. [533] 누룽지새우튀김

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 새우(100g) | 새우 | 100g | - | 새우 | MATCHED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 튀김가루(100g) | 튀김가루 | 100g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 달걀(50g) | 달걀 | 50g | - | 달걀 | MATCHED |  |
| INGREDIENT | 누룽지(50g) | 누룽지 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 튀김기름(200g) | 튀김기름 | 200g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 오렌지주스(100g) | 오렌지주스 | 100g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 설탕(10g) | 설탕 | 10g | - | 설탕 | MATCHED |  |
| 소스 | 식초(10g) | 식초 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 곁들임채소 | 곁들임채소 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들임채소 | - 곁들임채소 : 어린잎(20g) | 어린잎 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 49. [538] 생선카레튀김

- 분류: 반찬
- 조리 방법: 튀기기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 생선살(150g) | 생선살 | 150g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 생강(10g) | 생강 | 10g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 정종(10g) | 정종 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 녹말가루(10g) | 녹말가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 깻잎(10g) | 깻잎 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 튀김반죽 | 튀김반죽 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 튀김반죽 | - 튀김반죽 : 콩가루(20g) | 콩가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 튀김반죽 | 밀가루(10g) | 밀가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 튀김반죽 | 카레가루(10g) | 카레가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 튀김반죽 | 녹말가루(10g) | 녹말가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 튀김반죽 | 달걀(50g) | 달걀 | 50g | - | 달걀 | MATCHED |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 마요네즈(20g) | 마요네즈 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 요구르트(20g) | 요구르트 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 설탕(10g) | 설탕 | 10g | - | 설탕 | MATCHED |  |
| 소스 | 식초(10g) | 식초 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 곁들임채소 | 곁들임채소 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 곁들임채소 | - 곁들임채소 : 양상추(30g) | 양상추 | 30g | - | 상추 | MATCHED |  |

## 50. [831] 곤약 콩조림

- 분류: 반찬
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOURCE_MISSING | (원천 재료 없음) | - | - | - | 없음 | SOURCE_MISSING · SOURCE_INGREDIENT_TEXT_MISSING |  |

## 51. [636] 우렁된장소스 배추롤

- 분류: 일품
- 조리 방법: 찌기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 돼지고기(50g) | 돼지고기 | 50g | - | 돼지고기 | MATCHED |  |
| INGREDIENT | 배춧잎(5장) | 배춧잎 | 5장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 부추(30g) | 부추 | 30g | - | 부추 | MATCHED |  |
| INGREDIENT | 쌀(100g) | 쌀 | 100g | - | 쌀 | MATCHED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 표고버섯(2개) | 표고버섯 | 2개 | - | 표고버섯 | MATCHED |  |
| INGREDIENT | 양파(50g) | 양파 | 50g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 애호박(1/2개) | 애호박 | 1/2개 | - | 애호박 | MATCHED |  |
| INGREDIENT | 우렁이(100g) | 우렁이 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 된장(30g) | 된장 | 30g | - | 된장 | MATCHED |  |

## 52. [644] 검은콩국수

- 분류: 일품
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 검은콩(200g) | 검은콩 | 200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 메밀면(120g) | 메밀면 | 120g | - | 메밀 (곡류 > 메밀) / 메밀 (채소류 > 메밀) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 오이(30g) | 오이 | 30g | - | 오이 | MATCHED |  |
| INGREDIENT | 방울토마토(1개) | 방울토마토 | 1개 | - | 방울토마토 | MATCHED |  |
| INGREDIENT | 땅콩(20g) | 땅콩 | 20g | - | 땅콩 | MATCHED |  |
| INGREDIENT | 잣(10g) | 잣 | 10g | - | 잣 | MATCHED |  |
| INGREDIENT | 참깨(5g) | 참깨 | 5g | - | 참깨 | MATCHED |  |

## 53. [417] 돼지머리수육맑은전골

- 분류: 일품
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 돼지머리 200g | 돼지머리 | 200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 우동면 100g | 우동면 | 100g | - | 우동 | MATCHED |  |
| INGREDIENT | 미나리 20g | 미나리 | 20g | - | 미나리 | MATCHED |  |
| INGREDIENT | 청고추 15g | 청고추 | 15g | - | 고추 | MATCHED |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | 소스 : 일본 된장 30g | 일본 된장 | 30g | - | 된장 | MATCHED |  |
| 소스 | 다진마늘 10g | 다진마늘 | 10g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 다진대파 10g | 다진대파 | 10g | 다진 | 대파 | MATCHED |  |
| 소스 | 청주 15g | 청주 | 15g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 무 25g | 무 | 25g | - | 무 | MATCHED |  |
| 육수 | 육수 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수 | 육수 : 해물육수 300g | 해물육수 | 300g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 청양고추 20g | 청양고추 | 20g | - | 고추 | MATCHED |  |
| 육수 | 맛간장 15g | 맛간장 | 15g | - | 간장 | MATCHED |  |

## 54. [599] 버섯과 두부 비프웰링턴

- 분류: 일품
- 조리 방법: 굽기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소고기(안심, 120g) | 소고기 | 120g | 안심 | 소고기 | MATCHED |  |
| INGREDIENT | 두부(50g) | 두부 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 양송이버섯(3개) | 양송이버섯 | 3개 | - | 양송이버섯 | MATCHED |  |
| INGREDIENT | 양파(30g) | 양파 | 30g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 단호박(1/2개) | 단호박 | 1/2개 | - | 단호박 | MATCHED |  |
| INGREDIENT | 가지(1/2개) | 가지 | 1/2개 | - | 가지 | MATCHED |  |
| INGREDIENT | 감자(50g) | 감자 | 50g | - | 감자 | MATCHED |  |
| INGREDIENT | 깻잎(3장) | 깻잎 | 3장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 마늘(20g) | 마늘 | 20g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 버터(20g) | 버터 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 밀가루(100g) | 밀가루 | 100g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 | - | 달걀 | MATCHED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |

## 55. [309] 삼겹살라면

- 분류: 일품
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 재료 | 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 재료 | 재료 라면(100g) | 라면 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 쪽파(3g) | 쪽파 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 육수 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수 | 육수 돼지고기(삼겹살, 60g) | 돼지고기 | 60g | 삼겹살 | 돼지고기 | MATCHED |  |
| 육수 | 대파(20g) | 대파 | 20g | - | 대파 | MATCHED |  |
| 육수 | 얇게 썬 생강(5g) | 얇게 썬 생강 | 5g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 육수 | 가다랑어포(3g) | 가다랑어포 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 조림양념 저염간장(3g) | 조림양념 저염간장 | 3g | - | 간장 | MATCHED |  |
| 육수 | 맛술(8g) | 맛술 | 8g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 흑설탕(3g) | 흑설탕 | 3g | - | 설탕 | MATCHED |  |

## 56. [3227] 토마토 비빔국수

- 분류: 일품
- 조리 방법: 기타
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 바질(10g) | 바질 | 10g | - | 바질 | MATCHED |  |
| INGREDIENT | 삶은 달걀(1개) | 삶은 달걀 | 1개 | - | 달걀 | MATCHED |  |
| INGREDIENT | 쌀국수(100g) | 쌀국수 | 100g | - | 국수 | MATCHED |  |
| INGREDIENT | 토마토(200g) | 토마토 | 200g | - | 토마토 | MATCHED |  |
| INGREDIENT | 고추장(½Ts) | 고추장 | ½Ts | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 고춧가루(½Ts) | 고춧가루 | ½Ts | - | 고춧가루 | MATCHED |  |
| INGREDIENT | 꿀(1Ts) | 꿀 | 1Ts | - | 꿀 | MATCHED |  |

## 57. [3208] 두부 새우볼

- 분류: 일품
- 조리 방법: 볶기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 두부(100g) | 두부 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 냉동 새우살(90g) | 냉동 새우살 | 90g | - | 새우 | MATCHED |  |
| INGREDIENT | 양파(30g) | 양파 | 30g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 새송이버섯(100g) | 새송이버섯 | 100g | - | 큰느타리버섯(새송이버섯) | MATCHED |  |
| INGREDIENT | 생강가루(1g) | 생강가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 후춧가루(1g) | 후춧가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 소금(1g) | 소금 | 1g | - | 소금 | MATCHED |  |
| INGREDIENT | 소금(1g) | 소금 | 1g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(1g) | 후춧가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 파슬리가루(2g) | 파슬리가루 | 2g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 식용유(25ml) | 식용유 | 25ml | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 버터(10g) | 버터 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 밀가루(10g) | 밀가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 우유(360㎖) | 우유 | 360㎖ | - | 우유 | MATCHED |  |

## 58. [486] 실곤약팟타야

- 분류: 일품
- 조리 방법: 볶기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 실곤약(120g) | 실곤약 | 120g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소고기(50g) | 소고기 | 50g | - | 소고기 | MATCHED |  |
| INGREDIENT | 숙주(50g) | 숙주 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 청피망(10g) | 청피망 | 10g | - | 피망 | MATCHED |  |
| INGREDIENT | 홍고추(10g) | 홍고추 | 10g | - | 고추 | MATCHED |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 굴소스(20g) | 굴소스 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 다진 마늘(10g) | 다진 마늘 | 10g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 액젓(10g) | 액젓 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 59. [3465] 해산물 완자볼을 곁들인 양장피 콩국수

- 분류: 일품
- 조리 방법: 기타
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2인분 기준 | 2인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 가정 간편식 재료 | 가정 간편식 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 가정 간편식 재료 | 새우(50g) | 새우 | 50g | - | 새우 | MATCHED |  |
| 가정 간편식 재료 | 오징어(60g) | 오징어 | 60g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 가정 간편식 재료 | 양장피 면(60g) | 양장피 면 | 60g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 가정 간편식 재료 | 건목이버섯(10g) | 건목이버섯 | 10g | - | 목이버섯 | MATCHED |  |
| 가정 간편식 재료 | 참기름(4g) | 참기름 | 4g | - | 참기름 | MATCHED |  |
| 가정 간편식 재료 | 양파(110g) | 양파 | 110g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 가정 간편식 재료 | 볶음 소스(20g) | 볶음 소스 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 가정 간편식 재료 | 크레미(40g) | 크레미 | 40g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 가정 간편식 재료 | 당근(40g) | 당근 | 40g | - | 당근 | MATCHED |  |
| 가정 간편식 재료 | 피망(45g) | 피망 | 45g | - | 피망 | MATCHED |  |
| 가정 간편식 재료 | 붉은 파프리카(45g) | 붉은 파프리카 | 45g | - | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 가정 간편식 재료 | 달걀지단(20g) | 달걀지단 | 20g | - | 달걀 | MATCHED |  |
| 추가 재료 | 추가 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 추가 재료 | 콩국물(1컵=200g) | 콩국물 | 1컵=200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 딜(1g) | 딜 | 1g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 올리브유(35g) | 올리브유 | 35g | - | 올리브유 | MATCHED |  |
| 추가 재료 | 달걀흰자(15g) | 달걀흰자 | 15g | - | 달걀 | MATCHED |  |
| 추가 재료 | 식용유(700g) | 식용유 | 700g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 60. [3210] 깻잎퓌레를 곁들인 삼치새우

- 분류: 일품
- 조리 방법: 굽기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 깻잎(20장) | 깻잎 | 20장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 청경채(1단) | 청경채 | 1단 | - | 청경채 | MATCHED |  |
| INGREDIENT | 새우(3마리) | 새우 | 3마리 | - | 새우 | MATCHED |  |
| INGREDIENT | 삼치(75g) | 삼치 | 75g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 생크림(230㎖) | 생크림 | 230㎖ | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 식용 꽃(약간) | 식용 꽃 | 약간 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 삶은 감자(150g) | 삶은 감자 | 150g | - | 감자 | MATCHED |  |
| INGREDIENT | 녹인 무염 버터(15㎖) | 녹인 무염 버터 | 15㎖ | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 우유(15㎖) | 우유 | 15㎖ | - | 우유 | MATCHED |  |
| INGREDIENT | 레몬즙(3g) | 레몬즙 | 3g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 소금(2g) | 소금 | 2g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(3g) | 후춧가루 | 3g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 건로즈메리(2g) | 건로즈메리 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 찹쌀가루(3g) | 찹쌀가루 | 3g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 전분(12g) | 전분 | 12g | - | 전분 | MATCHED |  |
| INGREDIENT | 올리브유(3㎖) | 올리브유 | 3㎖ | - | 올리브유 | MATCHED |  |
| INGREDIENT | 설탕(3g) | 설탕 | 3g | - | 설탕 | MATCHED |  |
| INGREDIENT | 후춧가루(3g) | 후춧가루 | 3g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 식용유(185㎖) | 식용유 | 185㎖ | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 61. [3214] 치즈 두부 튀김

- 분류: 일품
- 조리 방법: 튀기기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 고구마(50g) | 고구마 | 50g | - | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 호두(15g) | 호두 | 15g | - | 호두 | MATCHED |  |
| INGREDIENT | 우유(10㎖) | 우유 | 10㎖ | - | 우유 | MATCHED |  |
| INGREDIENT | 두부(150g) | 두부 | 150g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 빵가루(50g) | 빵가루 | 50g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 모차렐라치즈(15g) | 모차렐라치즈 | 15g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 식용유(100ml) | 식용유 | 100ml | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 62. [488] 깐풍파스타

- 분류: 일품
- 조리 방법: 튀기기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 밀가루(200g) | 밀가루 | 200g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 뽕잎가루(10g) | 뽕잎가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 백년초가루(10g) | 백년초가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 호박가루(10g) | 호박가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 올리브오일(10g) | 올리브오일 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 닭고기(200g) | 닭고기 | 200g | - | 닭고기 | MATCHED |  |
| INGREDIENT | 생강(5g) | 생강 | 5g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 정종(10g) | 정종 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소금(0.5g) | 소금 | 0.5g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 녹말가루(50g) | 녹말가루 | 50g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 달걀(50g) | 달걀 | 50g | - | 달걀 | MATCHED |  |
| INGREDIENT | 튀김기름(400g) | 튀김기름 | 400g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 크림소스(30g) | 크림소스 | 30g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 설탕(10g) | 설탕 | 10g | - | 설탕 | MATCHED |  |
| 소스 | 파프리카(20g) | 파프리카 | 20g | - | 파프리카 | MATCHED |  |
| 소스 | 청피망(20g) | 청피망 | 20g | - | 피망 | MATCHED |  |
| 소스 | 깻잎(10g) | 깻잎 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 63. [322] 한식풍닭가슴살스테이크

- 분류: 일품
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 닭가슴살 280g | 닭가슴살 | 280g | - | 닭고기 + part=가슴(껍질 제거) | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 미나리 50g | 미나리 | 50g | - | 미나리 | MATCHED |  |
| INGREDIENT | 쌀 50g | 쌀 | 50g | - | 쌀 | MATCHED |  |
| INGREDIENT | 청경채 60g | 청경채 | 60g | - | 청경채 | MATCHED |  |
| 무조림 | 무조림 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 무조림 | 무조림 : 무 150g | 무 | 150g | - | 무 | MATCHED |  |
| 무조림 | 맛간장 15g | 맛간장 | 15g | - | 간장 | MATCHED |  |
| 무조림 | 고춧가루 15g | 고춧가루 | 15g | - | 고춧가루 | MATCHED |  |
| 무조림 | 다진마늘 5g | 다진마늘 | 5g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 무조림 | 물 200g | 물 | 200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | 소스 : 된장 15g | 된장 | 15g | - | 된장 | MATCHED |  |
| 소스 | 매실청 15g | 매실청 | 15g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 들기름 10g | 들기름 | 10g | - | 들기름 | MATCHED |  |
| 소스 | 다진양파 10g | 다진양파 | 10g | 다진 | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 검은깨 5g | 검은깨 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 다진마늘 5g | 다진마늘 | 5g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |

## 64. [3245] 참나물페스토 파스타

- 분류: 일품
- 조리 방법: 볶기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 필수 재료 | 필수 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 필수 재료 | 필수 재료 : 참나물(45g) | 참나물 | 45g | - | 참나물 | MATCHED |  |
| 필수 재료 | 방울토마토(2개) | 방울토마토 | 2개 | - | 방울토마토 | MATCHED |  |
| 필수 재료 | 스파게티면(90g) | 스파게티면 | 90g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 참나물 페스토 | 참나물 페스토 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 참나물 페스토 | 참나물 페스토 : 참나물(18g) | 참나물 | 18g | - | 참나물 | MATCHED |  |
| 참나물 페스토 | 잣(4g) | 잣 | 4g | - | 잣 | MATCHED |  |
| 참나물 페스토 | 올리브유(4g) | 올리브유 | 4g | - | 올리브유 | MATCHED |  |
| 참나물 페스토 | 소금(1g) | 소금 | 1g | - | 소금 | MATCHED |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 양념 : 올리브유(2g) | 올리브유 | 2g | - | 올리브유 | MATCHED |  |

## 65. [664] 야채찜을 곁들인 광어스테이크

- 분류: 일품
- 조리 방법: 찌기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 광어(1마리) | 광어 | 1마리 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 당근(30g) | 당근 | 30g | - | 당근 | MATCHED |  |
| INGREDIENT | 단호박(30g) | 단호박 | 30g | - | 단호박 | MATCHED |  |
| INGREDIENT | 가지(1/2개) | 가지 | 1/2개 | - | 가지 | MATCHED |  |
| INGREDIENT | 파프리카(50g) | 파프리카 | 50g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 콜리플라워(50g) | 콜리플라워 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 레몬(1/4개) | 레몬 | 1/4개 | - | 레몬 | MATCHED |  |
| INGREDIENT | 와사비(5g) | 와사비 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 발사믹소스(50g) | 발사믹소스 | 50g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 저염간장(30g) | 저염간장 | 30g | - | 간장 | MATCHED |  |
| INGREDIENT | 청주(15g) | 청주 | 15g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 66. [440] 리코타치즈돈가스

- 분류: 일품
- 조리 방법: 튀기기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 돼지등심(120g) | 돼지등심 | 120g | - | 돼지고기 + part=등심 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.03g) | 후춧가루 | 0.03g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 올리브오일(10g) | 올리브오일 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 밀가루(10g) | 밀가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 달걀(50g) | 달걀 | 50g | - | 달걀 | MATCHED |  |
| INGREDIENT | 빵가루(20g) | 빵가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 튀김기름(200g) | 튀김기름 | 200g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 리코타치즈 | 리코타치즈 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 리코타치즈 | - 리코타치즈 : 우유(50g) | 우유 | 50g | - | 우유 | MATCHED |  |
| 리코타치즈 | 레몬즙(10g) | 레몬즙 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 리코타치즈 | 모짜렐라치즈(10g) | 모짜렐라치즈 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 토마토(30g) | 토마토 | 30g | - | 토마토 | MATCHED |  |
| 소스 | 마늘(10g) | 마늘 | 10g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소스 | 사과(20g) | 사과 | 20g | - | 사과 | MATCHED |  |
| 소스 | 케첩(20g) | 케첩 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 돈가스소스(20g) | 돈가스소스 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |

## 67. [1112] 약밥 닮은 호떡

- 분류: 후식
- 조리 방법: 굽기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 호떡반죽(200g) | 호떡반죽 | 200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 밤(30g) | 밤 | 30g | - | 밤 | MATCHED |  |
| INGREDIENT | 고구마(30g) | 고구마 | 30g | - | 고구마 (감자 및 전분류 > 고구마) / 고구마 (채소류 > 고구마) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 곶감(50g) | 곶감 | 50g | - | 곶감 | MATCHED |  |
| INGREDIENT | 호두(10g) | 호두 | 10g | - | 호두 | MATCHED |  |
| INGREDIENT | 호박씨(10g) | 호박씨 | 10g | - | 호박씨 | MATCHED |  |
| INGREDIENT | 잣(5g) | 잣 | 5g | - | 잣 | MATCHED |  |
| INGREDIENT | 대추(1알) | 대추 | 1알 | - | 대추 | MATCHED |  |
| INGREDIENT | 계피가루(8g) | 계피가루 | 8g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 식용유(15g) | 식용유 | 15g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 물(80g) | 물 | 80g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 68. [1117] 렌틸콩 크레이프

- 분류: 후식
- 조리 방법: 굽기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 렌틸콩(레드, 20g) | 렌틸콩 | 20g | 레드 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 중력분(15g) | 중력분 | 15g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 달걀(1/2개) | 달걀 | 1/2개 | - | 달걀 | MATCHED |  |
| INGREDIENT | 우유(50g) | 우유 | 50g | - | 우유 | MATCHED |  |
| INGREDIENT | 생크림(30g) | 생크림 | 30g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 설탕(3g) | 설탕 | 3g | - | 설탕 | MATCHED |  |
| INGREDIENT | 버터(2g) | 버터 | 2g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 크림치즈(10g) | 크림치즈 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 귤(60g) | 귤 | 60g | - | 귤 | MATCHED |  |
| INGREDIENT | 키위(60g) | 키위 | 60g | - | 키위 | MATCHED |  |
| INGREDIENT | 블루베리(20g) | 블루베리 | 20g | - | 블루베리 | MATCHED |  |

## 69. [214] 과일무스 테린

- 분류: 후식
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 : 딸기 100g(5개) | 딸기 | 100g(5개) | - | 딸기 | MATCHED |  |
| 주재료 | 키위 100g(1개) | 키위 | 100g(1개) | - | 키위 | MATCHED |  |
| 주재료 | 매실원액 15g(1큰술) | 매실원액 | 15g(1큰술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 주재료 | 젤라틴 20g | 젤라틴 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | 소스 : 망고 20g(1/5개) | 망고 | 20g(1/5개) | - | 망고 | MATCHED |  |
| 소스 | 우유 45g(3큰술) | 우유 | 45g(3큰술) | - | 우유 | MATCHED |  |

## 70. [470] 토마토젤리

- 분류: 후식
- 조리 방법: 기타
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 토마토(120g) | 토마토 | 120g | - | 토마토 | MATCHED |  |
| INGREDIENT | 판젤라틴(10g) | 판젤라틴 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 레몬(10g) | 레몬 | 10g | - | 레몬 | MATCHED |  |
| INGREDIENT | 올리고당(20g) | 올리고당 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 블루베리(20g) | 블루베리 | 20g | - | 블루베리 | MATCHED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |

## 71. [1049] 건강 마늘 꿀환

- 분류: 후식
- 조리 방법: 튀기기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 마늘 50g | 마늘 | 50g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 잣 2g | 잣 | 2g | - | 잣 | MATCHED |  |
| INGREDIENT | 꿀 10g | 꿀 | 10g | - | 꿀 | MATCHED |  |
| INGREDIENT | 검은깨 5g | 검은깨 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 카스텔라가루 10g | 카스텔라가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 72. [712] 단호박푸딩

- 분류: 후식
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 단호박 70g | 단호박 | 70g | - | 단호박 | MATCHED |  |
| INGREDIENT | 우유 80g | 우유 | 80g | - | 우유 | MATCHED |  |
| INGREDIENT | 달걀노른자 20g | 달걀노른자 | 20g | - | 달걀 | MATCHED |  |
| INGREDIENT | 꿀 2.5g | 꿀 | 2.5g | - | 꿀 | MATCHED |  |

## 73. [591] 망고무스케이크와 마카롱

- 분류: 후식
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 | - | 달걀 | MATCHED |  |
| INGREDIENT | 아몬드(30g) | 아몬드 | 30g | - | 아몬드 | MATCHED |  |
| INGREDIENT | 레몬(1/4개) | 레몬 | 1/4개 | - | 레몬 | MATCHED |  |
| INGREDIENT | 망고퓨레(20g) | 망고퓨레 | 20g | - | 망고 | MATCHED |  |
| INGREDIENT | 버터(20g) | 버터 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 생크림(20g) | 생크림 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 우유(50g) | 우유 | 50g | - | 우유 | MATCHED |  |
| INGREDIENT | 물엿(50g) | 물엿 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소금(0.2g) | 소금 | 0.2g | - | 소금 | MATCHED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |
| INGREDIENT | 판젤라틴(1장) | 판젤라틴 | 1장 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 74. [703] 생과일과가자미까나페

- 분류: 후식
- 조리 방법: 찌기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 식빵 40g | 식빵 | 40g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 딸기 30g | 딸기 | 30g | - | 딸기 | MATCHED |  |
| INGREDIENT | 참다래 30g | 참다래 | 30g | - | 다래 | MATCHED |  |
| INGREDIENT | 가자미살 20g | 가자미살 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 크래커 15g | 크래커 | 15g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 마요네즈 9g | 마요네즈 | 9g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 양파 10g | 양파 | 10g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |

## 75. [212] 구운 바나나

- 분류: 후식
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 : 바나나 100g(1개) | 바나나 | 100g(1개) | - | 바나나 | MATCHED |  |
| 주재료 | 설탕 5g(1/2작은술) | 설탕 | 5g(1/2작은술) | - | 설탕 | MATCHED |  |
| 장식 | 장식 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 장식 | 장식 : 다진 호두 15g(1큰술) | 다진 호두 | 15g(1큰술) | 다진 | 호두 | MATCHED |  |

## 76. [313] 검은깨라면크로켓

- 분류: 후식
- 조리 방법: 튀기기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 재료 | 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 재료 | 재료 검은깨(8g) | 검은깨 | 8g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 빵가루(80g) | 빵가루 | 80g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 재료 | 라면(50g) | 라면 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 달걀(45g) | 달걀 | 45g | - | 달걀 | MATCHED |  |
| 재료 | 녹말가루(15g) | 녹말가루 | 15g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 재료 | 다진 쇠고기(40g) | 다진 쇠고기 | 40g | 다진 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 다진 땅콩(5g) | 다진 땅콩 | 5g | 다진 | 땅콩 | MATCHED |  |
| 재료 | 어린잎채소(2g) | 어린잎채소 | 2g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 방울토마토(20g) 소스 통계피(20g) | 방울토마토 | 20g) 소스 통계피(20g | - | 방울토마토 | MATCHED |  |
| 재료 | 생강(10g) | 생강 | 10g | - | 생강 (채소류 > 생강) / 생강 (채소류 > 생강) / 생강 (조미료류 > 생강) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 재료 | 조청(10g) | 조청 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 재료 | 물엿(20g) | 물엿 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 흑설탕(20g) | 흑설탕 | 20g | - | 설탕 | MATCHED |  |
| 재료 | 발사믹드레싱 발사믹식초(15g) | 발사믹드레싱 발사믹식초 | 15g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 재료 | 올리브유(5g) | 올리브유 | 5g | - | 올리브유 | MATCHED |  |

## 77. [956] 김치떡

- 분류: 후식
- 조리 방법: 찌기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 메밀가루 20g | 메밀가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 찹쌀가루 20g | 찹쌀가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 밀가루 20g | 밀가루 | 20g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 물 20g | 물 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소금적당량 | 소금 | 적당량 | - | 소금 | MATCHED |  |
| 소재료 | 소재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소재료 | 김치 20g | 김치 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소재료 | 오징어 30g | 오징어 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 설탕 5g | 설탕 | 5g | - | 설탕 | MATCHED |  |
| 양념 | 깨소금 1g | 깨소금 | 1g | - | 깨소금 | MATCHED |  |
| 양념 | 파다진것 4g | 파다진것 | 4g | 다진 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 마늘다진것 3g | 마늘다진것 | 3g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 양념 | 참기름 1g | 참기름 | 1g | - | 참기름 | MATCHED |  |

## 78. [1057] 누룽지 요거트 파르페

- 분류: 후식
- 조리 방법: 기타
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 누룽지 | 누룽지 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 누룽지 | 누룽지: 밥 210g(1공기) | 밥 | 210g(1공기) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 요거트파르페 | 요거트파르페 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 요거트파르페 | 요거트파르페: 오렌지 40g(1/5개) | 오렌지 | 40g(1/5개) | - | 오렌지 | MATCHED |  |
| 요거트파르페 | 사과 30g(1/5개) | 사과 | 30g(1/5개) | - | 사과 | MATCHED |  |
| 요거트파르페 | 요거트 200g(1컵) | 요거트 | 200g(1컵) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 요거트파르페 | 블루베리 30g(2큰술) | 블루베리 | 30g(2큰술) | - | 블루베리 | MATCHED |  |

## 79. [125] 무 현미밥

- 분류: 밥
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 : 현미 140g(2/3컵) | 현미 | 140g(2/3컵) | - | 멥쌀 + milling_form=현미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| 주재료 | 찹쌀 140g(2/3컵) | 찹쌀 | 140g(2/3컵) | - | 찹쌀 | MATCHED |  |
| 주재료 | 무 35g(1/20개) | 무 | 35g(1/20개) | - | 무 | MATCHED |  |
| 주재료 | 표고버섯 30g(2개) 근대 10g | 표고버섯 | 30g(2개) 근대 10g | - | 표고버섯 | MATCHED |  |
| 주재료 | 올리브오일 15g(1큰술) | 올리브오일 | 15g(1큰술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 주재료 | 참기름 15g(1큰술) | 참기름 | 15g(1큰술) | - | 참기름 | MATCHED |  |
| 육수 | 육수 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수 | 육수 :뒤포리(밴댕이) 50g(5개) | 뒤포리(밴댕이 | 50g(5개) | - | 밴댕이 | MATCHED |  |
| 육수 | 다시마 15g(5cm) | 다시마 | 15g(5cm) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 간장 15g(1큰술) | 간장 | 15g(1큰술) | - | 간장 | MATCHED |  |

## 80. [350] 매생이찰범벅

- 분류: 밥
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 우유100g | 우유 | 100g | - | 우유 | MATCHED |  |
| INGREDIENT | 매생이 20g | 매생이 | 20g | - | 매생이 | MATCHED |  |
| INGREDIENT | 찹쌀 15g | 찹쌀 | 15g | - | 찹쌀 | MATCHED |  |
| INGREDIENT | 단호박 50g | 단호박 | 50g | - | 단호박 | MATCHED |  |
| INGREDIENT | 밤 30g | 밤 | 30g | - | 밤 | MATCHED |  |
| INGREDIENT | 녹차소금 1g | 녹차소금 | 1g | - | 녹차 (차류 > 녹차) / 소금 (조미료류 > 소금) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 멸치육수 150g | 멸치육수 | 150g | - | 멸치 | MATCHED |  |

## 81. [696] 봄나물주먹밥

- 분류: 밥
- 조리 방법: 볶기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 쌀 70g | 쌀 | 70g | - | 쌀 | MATCHED |  |
| INGREDIENT | 취나물 20g | 취나물 | 20g | - | 취나물 | MATCHED |  |
| INGREDIENT | 고사리 20g | 고사리 | 20g | - | 고사리 | MATCHED |  |
| INGREDIENT | 빨강파프리카 5g | 빨강파프리카 | 5g | - | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 노랑파프리카 5g | 노랑파프리카 | 5g | - | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 참기름 3g | 참기름 | 3g | - | 참기름 | MATCHED |  |
| INGREDIENT | 다진 마늘 1g | 다진 마늘 | 1g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 소금 0.7g | 소금 | 0.7g | - | 소금 | MATCHED |  |
| INGREDIENT | 통깨 0.5g | 통깨 | 0.5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 82. [589] 떡갈비와 미니잡곡밥

- 분류: 밥
- 조리 방법: 굽기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소고기(120g) | 소고기 | 120g | - | 소고기 | MATCHED |  |
| INGREDIENT | 돼지고기(120g) | 돼지고기 | 120g | - | 돼지고기 | MATCHED |  |
| INGREDIENT | 떡볶이떡(100g) | 떡볶이떡 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 흑미(20g) | 흑미 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 현미(20g) | 현미 | 20g | - | 멥쌀 + milling_form=현미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 백미(20g) | 백미 | 20g | - | 멥쌀 + milling_form=백미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 조(10g) | 조 | 10g | - | 조 | MATCHED |  |
| INGREDIENT | 애호박(1/4개) | 애호박 | 1/4개 | - | 애호박 | MATCHED |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 토마토(150g) | 토마토 | 150g | - | 토마토 | MATCHED |  |
| INGREDIENT | 양송이버섯(20g) | 양송이버섯 | 20g | - | 양송이버섯 | MATCHED |  |
| INGREDIENT | 양파(30g) | 양파 | 30g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 마늘(10g) | 마늘 | 10g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 달걀(1개) | 달걀 | 1개 | - | 달걀 | MATCHED |  |
| INGREDIENT | 시금치(30g) | 시금치 | 30g | - | 시금치 | MATCHED |  |
| INGREDIENT | 설탕(20g) | 설탕 | 20g | - | 설탕 | MATCHED |  |
| INGREDIENT | 소금(0.2g) | 소금 | 0.2g | - | 소금 | MATCHED |  |
| INGREDIENT | 저염간장(20g) | 저염간장 | 20g | - | 간장 | MATCHED |  |
| INGREDIENT | 참기름(5g) | 참기름 | 5g | - | 참기름 | MATCHED |  |

## 83. [576] 전복리조또

- 분류: 밥
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 쌀(100g) | 쌀 | 100g | - | 쌀 | MATCHED |  |
| INGREDIENT | 전복(1개) | 전복 | 1개 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 당근(20g) | 당근 | 20g | - | 당근 | MATCHED |  |
| INGREDIENT | 양파(30g) | 양파 | 30g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 양송이버섯(3개) | 양송이버섯 | 3개 | - | 양송이버섯 | MATCHED |  |
| INGREDIENT | 우유(200g) | 우유 | 200g | - | 우유 | MATCHED |  |
| INGREDIENT | 올리브오일(10g) | 올리브오일 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 소금(0.2g) | 소금 | 0.2g | - | 소금 | MATCHED |  |
| INGREDIENT | 후춧가루(0.01g) | 후춧가루 | 0.01g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 버터(10g) | 버터 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |

## 84. [443] 밥핫도그

- 분류: 밥
- 조리 방법: 튀기기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 소시지(100g) | 소시지 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 나무막대기(5개) | 나무막대기 | 5개 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 밀가루(30g) | 밀가루 | 30g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 달걀(50g) | 달걀 | 50g | - | 달걀 | MATCHED |  |
| INGREDIENT | 빵가루(30g) | 빵가루 | 30g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 튀김기름(200g) | 튀김기름 | 200g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 파프리카(30g) | 파프리카 | 30g | - | 파프리카 | MATCHED |  |
| INGREDIENT | 밥(50g) | 밥 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 감자(50g) | 감자 | 50g | - | 감자 | MATCHED |  |
| INGREDIENT | 달걀흰자(10g) | 달걀흰자 | 10g | - | 달걀 | MATCHED |  |
| INGREDIENT | 소금(0.3g) | 소금 | 0.3g | - | 소금 | MATCHED |  |

## 85. [3281] 채소롤초밥

- 분류: 밥
- 조리 방법: 기타
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 2인분  가지(1개) | 가지 | 1개 | - | 가지 | MATCHED |  |
| INGREDIENT | 오이(1개) | 오이 | 1개 | - | 오이 | MATCHED |  |
| INGREDIENT | 밥(400g) | 밥 | 400g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 소금(0.4ts) | 소금 | 0.4ts | - | 소금 | MATCHED |  |
| INGREDIENT | 다시마가루(2Ts) | 다시마가루 | 2Ts | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 매실식초(2ts) | 매실식초 | 2ts | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 참기름(2Ts) | 참기름 | 2Ts | - | 참기름 | MATCHED |  |
| INGREDIENT | 참깨(2Ts) | 참깨 | 2Ts | - | 참깨 | MATCHED |  |

## 86. [615] 겨자아욱쌈밥

- 분류: 밥
- 조리 방법: 찌기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 현미(200g) | 현미 | 200g | - | 멥쌀 + milling_form=현미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 두부(100g) | 두부 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 아욱(100g) | 아욱 | 100g | - | 아욱 | MATCHED |  |
| INGREDIENT | 날치알(50g) | 날치알 | 50g | - | 날치 | MATCHED |  |
| INGREDIENT | 단호박(1/6개) | 단호박 | 1/6개 | - | 단호박 | MATCHED |  |
| INGREDIENT | 새싹(20g) | 새싹 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 된장(20g) | 된장 | 20g | - | 된장 | MATCHED |  |
| INGREDIENT | 생크림(20g) | 생크림 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 매실청(20g) | 매실청 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| INGREDIENT | 참기름(5g) | 참기름 | 5g | - | 참기름 | MATCHED |  |

## 87. [438] 미니밥버거

- 분류: 밥
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 밥패티 | 밥패티 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 밥패티 | 밥패티 : 찹쌀(100g) | 찹쌀 | 100g | - | 찹쌀 | MATCHED |  |
| 밥패티 | 현미쌀(50g) | 현미쌀 | 50g | - | 멥쌀 + milling_form=현미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| 밥패티 | 올리브오일(10g) | 올리브오일 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 밥패티 | 버터(10g) | 버터 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소고기패티 | 소고기패티 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소고기패티 | - 소고기패티 : 다진소고기(50g) | 다진소고기 | 50g | 다진 | 소고기 | MATCHED |  |
| 소고기패티 | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소고기패티 | 마늘(10g) | 마늘 | 10g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 소고기패티 | 빵가루(10g) | 빵가루 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소고기패티 | 생크림(10g) | 생크림 | 10g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소고기패티 | 으깬두부(20g) | 으깬두부 | 20g | 으깬 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 소고기패티 | 소금(0.2g) | 소금 | 0.2g | - | 소금 | MATCHED |  |
| 소고기패티 | 후춧가루(0.02g) | 후춧가루 | 0.02g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 소스 | 소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 소스 | - 소스 : 마요네즈(20g) | 마요네즈 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 치즈(30g) | 치즈 | 30g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 소스 | 토마토(30g) | 토마토 | 30g | - | 토마토 | MATCHED |  |

## 88. [3569] 토마토를 곁들인 마늘밥

- 분류: 밥
- 조리 방법: 찌기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1인분 기준 | 1인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 현미(60g) | 현미 | 60g | - | 멥쌀 + milling_form=현미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| 주재료 | 백미(30g) | 백미 | 30g | - | 멥쌀 + milling_form=백미 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| 주재료 | 마늘(30g) | 마늘 | 30g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 토마토(60g) | 토마토 | 60g | - | 토마토 | MATCHED |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 올리브유(24g) | 올리브유 | 24g | - | 올리브유 | MATCHED |  |
| 양념 | 후추(1g) | 후추 | 1g | - | 후추 | MATCHED |  |
| 양념 | 파슬리가루(1g) | 파슬리가루 | 1g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 89. [2952] 바지락 미역국

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 바지락 10g | 바지락 | 10g | - | 바지락 | MATCHED |  |
| INGREDIENT | 미역 5g | 미역 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 저염간장 5g | 저염간장 | 5g | - | 간장 | MATCHED |  |
| INGREDIENT | 마늘 5g | 마늘 | 5g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 참기름 2g | 참기름 | 2g | - | 참기름 | MATCHED |  |
| INGREDIENT | 홍고추 2g | 홍고추 | 2g | - | 고추 | MATCHED |  |
| INGREDIENT | 무 10g | 무 | 10g | - | 무 | MATCHED |  |
| INGREDIENT | 건새우 10g | 건새우 | 10g | - | 새우 | MATCHED |  |
| INGREDIENT | 대파 5g | 대파 | 5g | - | 대파 | MATCHED |  |
| INGREDIENT | 함초가루 3g | 함초가루 | 3g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |

## 90. [3462] 토마토 해물누룽지탕

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2인분 기준 | 2인분 기준 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 간편식 재료 | 간편식 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 간편식 재료 | 알배추(40g) | 알배추 | 40g | - | 배추 | MATCHED |  |
| 간편식 재료 | 우목심(50g) | 우목심 | 50g | - | 돼지고기 + part=목심(목심살) | REVIEW · ALIAS_SCOPE_REVIEW |  |
| 간편식 재료 | 깻잎(5g) | 깻잎 | 5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 간편식 재료 | 청경채(25g) | 청경채 | 25g | - | 청경채 | MATCHED |  |
| 간편식 재료 | 팽이버섯(20g) | 팽이버섯 | 20g | - | 팽이버섯 | MATCHED |  |
| 간편식 재료 | 표고버섯(5g) | 표고버섯 | 5g | - | 표고버섯 | MATCHED |  |
| 간편식 재료 | 숙주(30g) | 숙주 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 추가 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 추가 재료 | 오징어(30g) | 오징어 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 새우(40g) | 새우 | 40g | - | 새우 | MATCHED |  |
| 추가 재료 | 홍합(164g) | 홍합 | 164g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 베트남 건고추(10g) | 베트남 건고추 | 10g | - | 고추 | MATCHED |  |
| 추가 재료 | 토마토(250g) | 토마토 | 250g | - | 토마토 | MATCHED |  |
| 추가 재료 | 청양고추(4g) | 청양고추 | 4g | - | 고추 | MATCHED |  |
| 추가 재료 | 양파(50g) | 양파 | 50g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 추가 재료 | 대파(흰 부분, 10g) | 대파 | 10g | 흰 부분 | 대파 | MATCHED |  |
| 추가 재료 | 편 마늘(10g) | 편 마늘 | 10g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 추가 재료 | 시판 누룽지(50g) | 시판 누룽지 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 토마토 페이스트(20g) | 토마토 페이스트 | 20g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 추가 재료 | 식용유(10g) | 식용유 | 10g | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 추가 재료 | 간장(5g) | 간장 | 5g | - | 간장 | MATCHED |  |
| 추가 재료 | 고춧가루(6g) | 고춧가루 | 6g | - | 고춧가루 | MATCHED |  |
| 추가 재료 | 후추(3g) | 후추 | 3g | - | 후추 | MATCHED |  |
| 추가 재료 | 다시팩(20g) | 다시팩 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 추가 재료 | 물(4컵=800g) | 물 | 4컵=800g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 91. [263] 관자해장국

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 재료 | 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 재료 | 재료 풋고추(2g) | 풋고추 | 2g | - | 고추 | MATCHED |  |
| 재료 | 붉은 고추(1g) | 붉은 고추 | 1g | - | 고추 | MATCHED |  |
| 재료 | 무(80g) | 무 | 80g | - | 무 | MATCHED |  |
| 재료 | 당근(30g) | 당근 | 30g | - | 당근 | MATCHED |  |
| 재료 | 양파(50g) | 양파 | 50g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 재료 | 노란 파프리카(30g) | 노란 파프리카 | 30g | - | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 재료 | 두부(100g) | 두부 | 100g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 육수 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수 | 육수 콩나물(80g) | 콩나물 | 80g | - | 콩나물 | MATCHED |  |
| 육수 | 다시마(7g) | 다시마 | 7g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 관자(70g) | 관자 | 70g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 물(300g) | 물 | 300g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 토마토소스 토마토(200g) | 토마토소스 토마토 | 200g | - | 토마토 | MATCHED |  |
| 육수 | 붉은 파프리카(30g) | 붉은 파프리카 | 30g | - | 파프리카(착색단고추) (채소류 > 파프리카(착색단고추)) / 파프리카 (조미료류 > 파프리카) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 육수 | 고춧가루(20g) | 고춧가루 | 20g | - | 고춧가루 | MATCHED |  |
| 육수 | 발 사믹식초(13g) | 발 사믹식초 | 13g | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 양념 다진 마늘(15g) | 다진 마늘 | 15g | 다진 | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |

## 92. [356] 황태두부무국

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 황태 30g | 황태 | 30g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 두부 50g | 두부 | 50g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 함초 25g | 함초 | 25g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 무 100g | 무 | 100g | - | 무 | MATCHED |  |
| INGREDIENT | 청고추 20g | 청고추 | 20g | - | 고추 | MATCHED |  |
| INGREDIENT | 홍고추 15g | 홍고추 | 15g | - | 고추 | MATCHED |  |
| INGREDIENT | 쪽파 10g | 쪽파 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 흰후추 1g | 흰후추 | 1g | - | 후추 | MATCHED |  |
| INGREDIENT | 어간장 7g | 어간장 | 7g | - | 간장 | MATCHED |  |
| INGREDIENT | 대파뿌리 7g | 대파뿌리 | 7g | - | 대파 | MATCHED |  |

## 93. [281] 백태순두부찌개

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 재료 | 재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 재료 | 재료 콩(백태, 30g) | 콩 | 30g | 백태 | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 재료 | 느타리버섯(10g) | 느타리버섯 | 10g | - | 느타리버섯 | MATCHED |  |
| 재료 | 표고버섯(10g) | 표고버섯 | 10g | - | 표고버섯 | MATCHED |  |
| 재료 | 애호박(20g) | 애호박 | 20g | - | 애호박 | MATCHED |  |
| 재료 | 양파(10g) | 양파 | 10g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 재료 | 대파(5g) | 대파 | 5g | - | 대파 | MATCHED |  |
| 재료 | 붉은 고추(2g) | 붉은 고추 | 2g | - | 고추 | MATCHED |  |
| 재료 | 풋고추(2g) | 풋고추 | 2g | - | 고추 | MATCHED |  |
| 재료 | 바지락(30g) | 바지락 | 30g | - | 바지락 | MATCHED |  |
| 재료 | 저염된장(10g) | 저염된장 | 10g | - | 된장 | MATCHED |  |
| 재료 | 새우(25g) | 새우 | 25g | - | 새우 | MATCHED |  |
| 재료 | 순두부(120g) | 순두부 | 120g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 육수 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수 | 육수 마른 다시마(1g) | 마른 다시마 | 1g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 멸치(1g) | 멸치 | 1g | - | 멸치 | MATCHED |  |
| 육수 | 물(250g) | 물 | 250g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |

## 94. [832] 도토리묵 콩국

- 분류: 국&찌개
- 조리 방법: 기타
- 파싱 복잡도: MEDIUM

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 곤약 10g | 곤약 | 10g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 서리태 20g | 서리태 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 마늘 2g | 마늘 | 2g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 마늘쫑 5g | 마늘쫑 | 5g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 파프리카 5g | 파프리카 | 5g | - | 파프리카 | MATCHED |  |
| 소스소개 | 소스소개 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 저나트륨 조림소스 | 저나트륨 조림소스 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 저나트륨 조림소스 | 저나트륨 조림소스:간장 3.4g | 간장 | 3.4g | - | 간장 | MATCHED |  |
| 저나트륨 조림소스 | 설탕 2.2g | 설탕 | 2.2g | - | 설탕 | MATCHED |  |
| 저나트륨 조림소스 | 물 20g | 물 | 20g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 저나트륨 조림소스 | 청주 1.5g | 청주 | 1.5g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 저나트륨 조림소스 | 소금 0.1g | 소금 | 0.1g | - | 소금 | MATCHED |  |

## 95. [777] 롤 삼계탕

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료: 마 30g(1/3개) | 마 | 30g(1/3개) | - | 마 | MATCHED |  |
| 주재료 | 대추20g(10개) | 대추 | 20g(10개) | - | 대추 | MATCHED |  |
| 주재료 | 은행35g(25개) | 은행 | 35g(25개) | - | 은행 | MATCHED |  |
| 주재료 | 단호박 40g(1/8개) | 단호박 | 40g(1/8개) | - | 단호박 | MATCHED |  |
| 주재료 | 아스파라거스 15g(1/3개) | 아스파라거스 | 15g(1/3개) | - | 아스파라거스 | MATCHED |  |
| 주재료 | 영콘 20g(1개) | 영콘 | 20g(1개) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 주재료 | 마늘 10g(2개) | 마늘 | 10g(2개) | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 주재료 | 쌀 200g(1컴) | 쌀 | 200g(1컴) | - | 쌀 | MATCHED |  |
| 육수 | 육수 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수 | 육수 : 닭 550g(1마리) | 닭 | 550g(1마리) | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수 | 파 15g(1큰술) | 파 | 15g(1큰술) | - | 파 | MATCHED |  |
| 육수 | 마늘 15(3개) | 마늘 | 15(3개) | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |

## 96. [2991] 닭곰탕

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 필수재료 | 필수재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 필수재료 | 필수재료 : 닭 정육(90g) | 닭 정육 | 90g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 필수재료 | 대파(10g) | 대파 | 10g | - | 대파 | MATCHED |  |
| 필수재료 | 무(70g) | 무 | 70g | - | 무 | MATCHED |  |
| 필수재료 | 양파(20g) | 양파 | 20g | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 필수재료 | 홍고추(5g) | 홍고추 | 5g | - | 고추 | MATCHED |  |
| 필수재료 | 마늘(3g) | 마늘 | 3g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 필수재료 | 청양고추(5g) | 청양고추 | 5g | - | 고추 | MATCHED |  |
| 육수재료 | 육수재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 육수재료 | 육수재료 : 닭뼈(200g) | 닭뼈 | 200g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수재료 | 다시마(3g) | 다시마 | 3g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 육수재료 | 대파(5g) | 대파 | 5g | - | 대파 | MATCHED |  |
| 육수재료 | 마늘(2g) | 마늘 | 2g | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| 육수재료 | 물(600g) | 물 | 600g | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| 양념 | 양념 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 양념 | 양념 : 후추(5g) | 후추 | 5g | - | 후추 | MATCHED |  |

## 97. [691] 호박잎다슬기된장국

- 분류: 국&찌개
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOURCE_MISSING | (원천 재료 없음) | - | - | - | 없음 | SOURCE_MISSING · SOURCE_INGREDIENT_TEXT_MISSING |  |

## 98. [210] 두릅 샐러드

- 분류: 기타
- 조리 방법: 굽기
- 파싱 복잡도: HIGH

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주재료 | 주재료 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 주재료 | 주재료 : 두릅 20g(2개) | 두릅 | 20g(2개) | - | 두릅 | MATCHED |  |
| 주재료 | 가지 20g(1/5개) | 가지 | 20g(1/5개) | - | 가지 | MATCHED |  |
| 주재료 | 레몬(껍질) 12g(1큰술) | 레몬(껍질 | 12g(1큰술) | - | 레몬 | MATCHED |  |
| 주재료 | 청경채 25g(2개) | 청경채 | 25g(2개) | - | 청경채 | MATCHED |  |
| 주재료 | 슬라이스연어 30g(2장) | 슬라이스연어 | 30g(2장) | 슬라이스 | 연어 | MATCHED |  |
| 주재료 | 크림치즈 5g(1작은술) | 크림치즈 | 5g(1작은술) | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 주재료 | 레몬 5g(1작은술) | 레몬 | 5g(1작은술) | - | 레몬 | MATCHED |  |
| 드레싱 | 드레싱 | - | - | - | 없음 | NOT_APPLICABLE · SECTION_HEADER_OR_TITLE |  |
| 드레싱 | 드레싱 : 레몬즙15g(1큰술) | 레몬즙 | 15g(1큰술) | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| 드레싱 | 레드와인 30g(2큰술) | 레드와인 | 30g(2큰술) | - | 없음 | UNMAPPED · PROCESSED_OR_COMPOUND_INGREDIENT |  |
| 드레싱 | 설탕 5g(1작은술) | 설탕 | 5g(1작은술) | - | 설탕 | MATCHED |  |

## 99. [3265] 카레삼겹살 파니니

- 분류: 기타
- 조리 방법: 볶기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 2인분  방울토마토(4개) | 방울토마토 | 4개 | - | 방울토마토 | MATCHED |  |
| INGREDIENT | 아보카도(1개) | 아보카도 | 1개 | - | 아보카도 | MATCHED |  |
| INGREDIENT | 로메인(4장) | 로메인 | 4장 | - | 로메인 | MATCHED |  |
| INGREDIENT | 양파(¼개) | 양파 | ¼개 | - | 양파 (채소류 > 양파) / 양파 (조미료류 > 양파) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 대파(15cm) | 대파 | 15cm | - | 대파 | MATCHED |  |
| INGREDIENT | 미나리(⅓줌=50g) | 미나리 | ⅓줌=50g | - | 미나리 | MATCHED |  |
| INGREDIENT | 마늘(5쪽) | 마늘 | 5쪽 | - | 마늘 (채소류 > 마늘) / 마늘 (조미료류 > 마늘) | AMBIGUOUS · AMBIGUOUS_CONCEPT |  |
| INGREDIENT | 대패삼겹살(100g) | 대패삼겹살 | 100g | - | 돼지고기 + part=삼겹살 | REVIEW · ALIAS_SCOPE_REVIEW |  |
| INGREDIENT | 치아바타(2개) | 치아바타 | 2개 | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 올리브유(0.5Ts) | 올리브유 | 0.5Ts | - | 올리브유 | MATCHED |  |
| INGREDIENT | 후춧가루(약간) | 후춧가루 | 약간 | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 간장(1Ts) | 간장 | 1Ts | - | 간장 | MATCHED |  |
| INGREDIENT | 꿀(1Ts) | 꿀 | 1Ts | - | 꿀 | MATCHED |  |
| INGREDIENT | 카레가루(1Ts) | 카레가루 | 1Ts | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 고운 고춧가루(0.3Ts) | 고운 고춧가루 | 0.3Ts | - | 고춧가루 | MATCHED |  |
| INGREDIENT | 플레인 요거트(2Ts) + 꿀(1Ts) | 플레인 요거트 | 2Ts) + 꿀(1Ts | - | 없음 | UNMAPPED · MULTI_INGREDIENT_EXPRESSION |  |

## 100. [3285] 시금치 후무스

- 분류: 기타
- 조리 방법: 끓이기
- 파싱 복잡도: LOW

| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INGREDIENT | 2인분  대파(15cm) | 대파 | 15cm | - | 대파 | MATCHED |  |
| INGREDIENT | 시금치(1줌=60g) | 시금치 | 1줌=60g | - | 시금치 | MATCHED |  |
| INGREDIENT | 불린 병아리콩(½컵) | 불린 병아리콩 | ½컵 | 불린 | 병아리콩 | MATCHED |  |
| INGREDIENT | 우유(1컵) | 우유 | 1컵 | - | 우유 | MATCHED |  |
| INGREDIENT | 올리브유(0.5Ts) | 올리브유 | 0.5Ts | - | 올리브유 | MATCHED |  |
| INGREDIENT | 천일염(0.5Ts) | 천일염 | 0.5Ts | - | 없음 | UNMAPPED · NO_FOOD_CONCEPT_CANDIDATE |  |
| INGREDIENT | 라임즙(0.3Ts) | 라임즙 | 0.3Ts | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 백후춧가루(약간) | 백후춧가루 | 약간 | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
| INGREDIENT | 넛맥가루(약간) | 넛맥가루 | 약간 | - | 없음 | UNMAPPED · DERIVED_FORM_OR_ALIAS_REVIEW |  |
