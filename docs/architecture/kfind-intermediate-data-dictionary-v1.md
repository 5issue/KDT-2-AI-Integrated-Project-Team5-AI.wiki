# K-FIND 중간 데이터 컬럼 사전 v1

> 상태: 중간 산출물 설명서  
> 기준 파일: `inbox/kfind_raw_food_observation_v1.parquet`, `inbox/kfind_representative_food_master_projection_v1.parquet`  
> 목적: K-FIND 원본을 Food Master와 상품 매핑에 사용하기 전에, 각 컬럼의 의미와 필요성을 설명한다.

## 1. 먼저 알아둘 점

이 파일들은 K-FIND 값을 새로 해석해 만든 정답 데이터가 아니다.

- 원본 JSON/Parquet의 값과 컬럼은 그대로 보존한다.
- 추가된 컬럼은 이름 정리, 원본 행 식별, 충돌 표시처럼 **재현 가능한 기계적 파생값**만 포함한다.
- 현재 v1에서는 영양 숫자를 임의의 단위로 환산하지 않았다. 영양값은 K-FIND가 제공한 기준량과 원문
  숫자 문자열을 보존한다. 단위 정규화는 다음 단계에서 별도 검증한다.
- `Master Projection`은 K-FIND의 `대표식품코드·대표식품명`을 묶어 보여주는 조회용 투영이다. 새
  `FOOD-*` ID를 발급하지 않는다.

Projection의 리스트 컬럼은 최종 SQL 정본 스키마가 아니다. 대표식품 하나에 여러 원본 관측이 붙는
일대다 관계를 중간 파일 한 행에서 확인하기 위한 요약 표현이다. 실제 서비스 DB에서는 Master 행과
관측 행을 분리하고, 필요한 경우 리스트 대신 `COUNT`·최신일 같은 집계값만 둔다.

## 2. 두 Parquet의 관계

```text
원본 K-FIND 행 3,704개
        │
        ├─ raw_food_observation: 원본 관측 1행을 1행으로 보존
        │
        └─ representative_food_master_projection: 대표식품코드+대표식품명으로 묶은 716행
```

예를 들어 `대표식품코드=06132`, `대표식품명=양파` 아래에는 생것·부위·원산지 등이 다른 여러 관측이
있을 수 있다. **판매 상품은 이 Master Projection에 매핑한다.** 그 다음 상품의 냉장·냉동·손질 형태와
질문 조건에 맞는 개별 관측을 선택한다.

```text
컬리 상품
  → food_master_projection의 master_key
  → food_observation에서 상태·부위·영양 관측 선택
```

## 3. 개별 관측 테이블 컬럼

파일: `kfind_raw_food_observation_v1.parquet` (3,704행, 60개 컬럼)

### 3.1 식별·원본 보존 컬럼

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `source_row_number` | 이번 snapshot에서의 원본 행 번호(1부터 시작) | 원본 `식품코드`가 중복될 때도 특정 행을 다시 찾기 위해 |
| `source_food_code` | K-FIND의 개별 `식품코드` | 영양·상태 관측의 원본 식별자를 보존하기 위해 |
| `source_food_name_raw` | K-FIND `식품명` 원문 | 상품명 대조와 근거 표시에서 원문을 잃지 않기 위해 |
| `source_food_name_normalized` | 원문에서 유니코드·공백만 정리한 이름 | 단순 문자열 대조를 재현하기 위해. 의미 변경·번역은 하지 않음 |
| `데이터구분코드` / `데이터구분명` | 데이터가 원재료성 식품인지 나타내는 구분 | 이 파일이 의도한 데이터 범위를 검증하기 위해 |

`source_food_code`는 항상 고유하다고 가정하지 않는다. 현재 2개 코드가 서로 다른 부위·유형 관측에
재사용됐기 때문에, 행 단위 식별에는 `source_row_number`를 함께 사용한다.

### 3.2 Food Master 연결 컬럼

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `representative_food_code` | K-FIND 대표식품코드 | 여러 관측을 대표 식품 단위로 묶는 공식 코드 |
| `representative_food_name_raw` | K-FIND 대표식품명 원문 | Master에 표시할 공식 대표 명칭 |
| `representative_food_name_normalized` | 대표식품명에서 유니코드·공백만 정리한 값 | 복합키 생성과 문자열 대조를 재현하기 위해 |
| `representative_code_collision` | 하나의 대표식품코드에 여러 대표식품명이 발견됐는지 | 코드 단독 사용을 막고 사람 검수 대상을 표시하기 위해 |

Food Master 후보의 외부 키는 다음처럼 만든다.

```text
K_FIND_REPRESENTATIVE_FOOD:{대표식품코드}:{대표식품명 정규화값}
```

코드의 단독 사용 가능 여부는 `kfind_source_identity_resolution_v1`에서 판정한다. `CONFIRMED_UNIQUE_CODE`
branch만 코드 정합성이 확인된 Food Concept 후보이며, 충돌 branch는 위 복합키를 관측 보존용으로만 쓰고
자동 승인하지 않는다.

### 3.3 식품 분류 계층 컬럼

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `food_origin_code` / `food_origin_name` | 식품 기원(식물성·동물성 등) | 보관·영양·검색 규칙의 큰 범위를 고르기 위해 |
| `large_category_code` / `large_category_name` | K-FIND 식품 대분류 | 과일·채소·해조류 등 검색·검증 범위를 정하기 위해 |
| `middle_category_code` / `middle_category_name` | 식품 중분류 | 대표식품과 세부 품목을 구분하기 위해 |
| `small_category_code` / `small_category_name` | 식품 소분류 | 품종·부위 같은 세부 차이를 보존하기 위해 |
| `detail_state_code` / `detail_state_name` | 세분류·상태(생것, 말린것, 삶은것 등) | 같은 Food라도 적용할 영양·보관·레시피 지식을 고르기 위해 |

분류 컬럼은 Master 이름을 새로 만드는 데 쓰지 않는다. 대표식품 아래에 어떤 관측이 존재하는지와
현재 상품의 상태에 맞는 관측을 선택하는 데 쓴다.

### 3.4 영양 관측 컬럼

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `영양성분함량기준량` | 영양값이 측정된 기준량(예: 100g) | 서로 다른 기준량을 섞어 비교하지 않기 위해 |
| `에너지(kcal)` | 열량 | 영양 비교·표시용 |
| `수분(g)` | 수분 함량 | 식품 상태·영양 관측의 원본 보존 |
| `단백질(g)` | 단백질 함량 | 영양 비교 |
| `지방(g)` | 지방 함량 | 영양 비교 |
| `회분(g)` | 회분 함량 | 원본 영양 필드 보존 |
| `탄수화물(g)` | 탄수화물 함량 | 영양 비교 |
| `당류(g)` | 당류 함량 | 사용자 조건 비교 |
| `식이섬유(g)` | 식이섬유 함량 | 영양 비교 |
| `칼슘(mg)` / `철(mg)` / `인(mg)` / `칼륨(mg)` / `나트륨(mg)` | 무기질 함량 | 영양 비교·표시 |
| `비타민 A(μg RAE)` / `레티놀(μg)` / `베타카로틴(μg)` | 비타민 A 관련 관측 | 영양 비교·표시 |
| `티아민(mg)` / `리보플라빈(mg)` / `니아신(mg)` / `비타민 C(mg)` / `비타민 D(μg)` | 비타민 함량 | 영양 비교·표시 |
| `콜레스테롤(mg)` | 콜레스테롤 함량 | 영양 비교 |
| `포화지방산(g)` / `트랜스지방산(g)` | 지방산 함량 | 영양 비교 |
| `폐기율(%)` | 손질·가식부 계산에 사용하는 폐기율 | 섭취 가능량 계산 시 원본 근거로 사용 |

빈 문자열은 “0”이 아니라 **미제공 또는 확인 불가**다. 챗봇이 빈 값을 임의로 0으로 바꾸지 않는다.

### 3.5 출처·시점 컬럼

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `출처코드` / `출처명` | 영양 관측을 생산한 기관·자료집 | 답변 근거와 출처 우선순위를 기록하기 위해 |
| `원산지국코드` / `원산지국명` / `원산지역명` | 관측 식품의 국가·지역 | 동일 식품의 지역별 관측을 구분하기 위해 |
| `수입여부` | 수입 관측 여부 | 국내·수입 관측을 섞지 않기 위해 |
| `데이터생성방법명` / `데이터생성방법코드` | 분석·환산 등 데이터 생성 방식 | 영양값의 산출 성격을 설명하기 위해 |
| `데이터생성일자` | 해당 관측이 생성된 날짜 | 원본 이력 확인 |
| `생산·채취·포획월` | 식품이 생산·채취·포획된 월 | 계절·시점별 관측을 구분하기 위해 |
| `데이터기준일자` | 데이터가 유효한 기준일 | 최신성 판단 |
| `제공기관코드` / `제공기관명` | 데이터를 제공한 기관 | provenance와 출처 표시 |

### 3.6 품질 플래그

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `source_food_code_duplicate` | 개별 식품코드가 여러 행에 재사용됐는지 | 코드만으로 행을 덮어쓰지 않기 위해 |
| `representative_code_collision` | 대표식품코드에 대표식품명이 여러 개 연결됐는지 | 대표식품코드 단독 Master 생성을 막기 위해 |
| `canonical_branch_id` | `대분류 코드 + 대표식품 코드 + 정규화 대표식품명` 복합 식별자 | 코드 충돌 시에도 원본 branch를 서로 덮어쓰지 않기 위해 |
| `source_identity_status` | 코드 정합성 판정 (`CONFIRMED_UNIQUE_CODE` / `HOLD_REPRESENTATIVE_CODE_COLLISION`) | Food Concept 자동 승인 가능 여부를 명시하기 위해 |

## 4. 대표식품 Master Projection 컬럼

파일: `kfind_representative_food_master_projection_v1.parquet` (716행, 17개 컬럼)

| 컬럼 | 의미 | 필요한 이유 |
| --- | --- | --- |
| `master_source` | Projection의 원천 이름(`K_FIND_REPRESENTATIVE_FOOD`) | 같은 코드가 다른 데이터셋에 있어도 출처를 구분하기 위해 |
| `representative_food_code` | 대표식품코드 | 그룹화 기준의 공식 코드 |
| `representative_food_name_raw` | 대표식품명 원문 | 공식 표시명 |
| `representative_food_name_normalized` | 대표식품명 정규화값 | 복합키·검색용 |
| `source_observation_count` | 이 대표식품 아래 원본 관측 행 수 | 상태·부위·지역 변형의 범위를 파악하기 위해 |
| `source_food_code_count` | 연결된 개별 식품코드 수 | 관측 식별자 규모를 파악하기 위해 |
| `source_food_codes` | 연결된 개별 식품코드 목록 | Master에서 원본 관측으로 내려가기 위해 |
| `observed_origin_names` | 관측된 식품 기원 목록 | 적용 가능한 원본 범위를 확인하기 위해 |
| `observed_large_category_names` | 관측된 대분류 목록 | 분류 충돌·범위를 확인하기 위해 |
| `observed_middle_category_names` | 관측된 중분류 목록 | 세부 품목 범위를 확인하기 위해 |
| `observed_small_category_names` | 관측된 소분류 목록 | 부위·품종 범위를 확인하기 위해 |
| `observed_detail_state_names` | 관측된 상태 목록 | 생것·말린것 등 지식 선택에 사용하기 위해 |
| `source_data_base_dates` | 관측된 데이터 기준일 목록 | 최신성·버전 차이를 확인하기 위해 |
| `source_agencies` | 관측을 제공한 기관 목록 | provenance 표시 |
| `master_key` | `원천:대표식품코드:대표식품명` 복합키 | 코드 충돌이 있어도 Master 후보를 구분하기 위해 |
| `representative_code_collision` | 대표식품코드 충돌 여부 | 자동 확정 금지 대상을 표시하기 위해 |
| `master_status` | `source_projection_only` 또는 `source_code_collision_review` | 아직 사람 검수·상품 연결 전임을 명확히 하기 위해 |

### 4.1 리스트 컬럼을 사용한 이유와 최종 저장 방식

Projection의 다음 컬럼은 한 대표식품에 여러 값이 실제로 존재할 수 있어 리스트로 저장했다.

```text
source_food_codes
observed_origin_names
observed_large_category_names
observed_middle_category_names
observed_small_category_names
observed_detail_state_names
source_data_base_dates
source_agencies
```

예를 들어 `양파` 대표식품 아래에 `생것`과 `말린것` 관측이 모두 있을 수 있다. 하나만 고르면 원본
관측을 잃고, 문자열 하나로 합치면 어느 관측에 속한 값인지 알 수 없게 된다. 그래서 탐색용 Parquet
에서는 리스트로 모두 보존했다.

최종 관계형 저장에서는 상품 연결을 포함해 다음처럼 분리하는 것을 권장한다.

| 테이블 | 한 행의 기준 | 저장하는 것 |
| --- | --- | --- |
| `food_master` | 대표식품코드 + 대표식품명 | 공식 Master 식별자·명칭·상태 |
| `food_observation` | 원본 관측 행 | 개별 식품코드, 부위, 상태, 영양값, 출처 |
| `product_food_mapping` | 판매 상품 + Food Master | 상품이 어떤 대표식품을 가리키는지, 매핑 상태·근거 |
| `food_master_summary` (선택) | 대표식품 Master | 관측 수·최신 기준일·충돌 플래그 같은 집계값 |

따라서 상품은 리스트 컬럼에 매핑하지 않는다. 상품은 `master_key`에 매핑하고, 리스트와 개별 관측은
해당 Master에 어떤 원본 범위가 있는지 확인하는 데 사용한다. 리스트 컬럼은 “반드시 리스트여야 하는
정본 필드”가 아니라 **중간 분석 파일에서 원본의 일대다 관계를 한눈에 보이게 한 편의 표현**이다.
RAG 검색 문서나 SQL 조건은 `food_observation`의 개별 행을 사용해야 하며, 리스트 문자열을 직접
검색 기준으로 삼지 않는다.

## 5. 이 컬럼들이 실제로 사용되는 위치

```text
상품 원문·상품군
  → K-FIND 이름·분류로 후보 생성
  → representative_food_code + representative_food_name으로 Food Master 후보 연결
  → detail_state / 부위 / 원산지로 영양 관측 선택
  → 출처·기준일과 함께 답변 근거 구성
```

다음 단계에서 추가할 수 있는 파생값은 영양 단위 정규화, 상품의 판매 상태 매핑, 보관·레시피 지식의
`food_master_key` 연결이다. 이 값들은 원본에 없는 내용을 생성하지 않고 별도 파생 테이블로 관리한다.
