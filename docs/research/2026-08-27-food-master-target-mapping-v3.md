# Food Master 대상 선별 및 원물 매핑 v3

> 작성일: 2026-08-27  
> 상태: 150건 사람 검수 완료 · `variant_food_mapping_v6` 기준  
> 입력: `data/food-master/variant_input_v1.parquet` 1,562개 Variant

## 1. 이번 단계의 결정

세부 Route를 만들지 않고, Food Master 정책에 따라 상품을 먼저 범위로 나눈다. 그중 `TARGET`만
K-FIND Food Concept 후보를 만든다.

```text
상품 Variant
→ Food Master 범위 판정
→ TARGET 상품만 후보 매핑
→ K-FIND source path·중분류 관계 검증
→ 사람 검수
```

이전 v2 결과에 있던 세부 분기 필드는 이번 결과의 입력이나 정답으로 사용하지 않았다.

## 2. 범위 판정 결과

| 범위 클래스 | 결정 | Variant 수 |
| --- | --- | ---: |
| 농산 원물 | `TARGET` | 286 |
| 축산·난류 원물 | `TARGET` | 315 |
| 수산·해조 원물 | `TARGET` | 61 |
| 단일 동물성 식품(우유) | `TARGET` | 28 |
| 농산 손질·냉동 등 준비 형태 | `REVIEW` | 29 |
| 복수 원물 혼합상품 | `REVIEW` | 26 |
| 축산 가공·성형 또는 가공란 | `REVIEW` | 1 |
| 수산 가공품 | `REVIEW` | 1 |
| 가공·조합식품 | `DEFER` | 799 |
| 비식품·분류 불명 | `OUT_OF_SCOPE` | 16 |

현재 Food Master 후보는 총 690개다. `REVIEW`·`DEFER` 상품은 챗봇에서 사용할 수 없다는 뜻이
아니라, 현 단계 Food Concept 매핑 대상에서 제외했다는 뜻이다.

## 3. 원물 대상 매핑 결과

| 매핑 상태 | Variant 수 | 의미 |
| --- | ---: | --- |
| `CANDIDATE` | 690 | 승인된 K-FIND Concept 단일 후보 |
| `AMBIGUOUS` | 0 | 양립 가능한 후보가 복수 |
| `HOLD_NEEDS_REVIEW` | 0 | 품종·조건형 중분류 등 추가 검토 필요 |
| `HOLD_SOURCE_ANOMALY` | 0 | 원천 코드 충돌·비정상 path |
| `UNMAPPED` | 0 | 승인 Concept 후보가 없음 |

`CANDIDATE`는 자동 확정이 아니다. 사람 검수 후에만 `CONFIRMED`로 바꾼다.

### 실제 예시

| 상품 카테고리·상품명 | 후보 처리 |
| --- | --- |
| `채소 > 양념채소 > 대파` / 친환경 대파 250g | `채소류 > 파 > 대파` → 대파 후보 |
| `채소 > 과채류 > 호박` / 친환경 애호박 1개 | `채소류 > 호박 > 애호박` → 애호박 후보 |
| `수산 > 생선 > 연어/참치` / 오로라 생연어 120g | `어패류 및 기타 수산물 > 연어류 > 연어` → 연어 후보 |
| `채소 > 근채류 > 고구마` / 밤고구마 800g | 동일 canonical 고구마 branch 중 K-FIND 채소류(06) branch 우선 → 고구마 후보 |
| `채소 > 엽채류 > 상추` / 친환경 포기 로메인 | `채소류 > 상추 > 로메인` 승격 Concept → 로메인 후보 |
| `채소 > 엽채류 > 기타 엽채류` / 친환경 베이비케일&베이비시금치 | `MULTI_RAW_MIX` → 단일 Food 후보를 만들지 않고 구성 원물 검토 |
| `닭/오리고기 > 닭고기 > 일반등급 닭고기` / 1등급 닭 다리살 500g | `육류 > 닭고기` → 닭고기 후보 + `part=넓적다리` |
| `닭/오리고기 > 닭가슴살 > 닭가슴살` / 한입쏙 닭안심 블랙페퍼 | 맛 신호가 있는 가공상품 → `DEFER`, Product·Ingredient 전용 |
| `돼지고기 > 국내산 돼지고기 > 한돈(백색돈)` / 한돈 삼겹살 구이용 | `육류 > 돼지고기` → 돼지고기 후보 + `origin=국내산` |
| `수입육 > 수입산 돼지고기 > 수입 돼지고기` / 미국산 삼겹살 구이용 | `육류 > 돼지고기` → 돼지고기 후보 + `part=삼겹살` |
| `한우/육우 > 육우 > 육우` / 절단 국거리 | `육류 > 소고기` → 소고기 후보 + `cattle_type=육우`; 부위는 비움 |
| `수입육 > 수입산 소고기 > 호주산 (곡물비육)` / 호주산 앞다리 국거리 | `육류 > 소고기` → 소고기 후보 + `origin=수입산` |
| `과일 > 토마토` / 대추방울토마토 | 독립 `방울토마토` Concept + `variety=대추` |
| `채소 > 과채류` / 스테비아 미니 파프리카 | `파프리카(착색단고추)` + `size=mini`; 스테비아는 후보에서 제외 |
| `채소 > 근채류` / 호박고구마 | `고구마` + `market_variant=호박고구마`; 호박은 후보에서 제외 |
| `쌀/잡곡 > 쌀 > 백미` / 백진주 쌀 | 멥쌀·찹쌀이 아닌 독립 `백진주` + `milling_form=백미` |
| `채소 > 양념채소` / 다진마늘 | `마늘` + `form=다진` |
| `채소 > 간편채소` / 배추 가득 나베용 채소 | 복수 원물 상품으로 `multi_raw_mix/REVIEW`; 배추 단일 후보 없음 |

닭안심 블랙페퍼 사례는 닭안심이라는 원물명이 잘못됐다는 의미가 아니다. 양념된 완제품을 원물 닭고기로
축약하지 않기 위한 범위 판정이다.

## 4. 골드셋

`data/food-master/variant_food_mapping_goldset_v3_150.csv`에 TARGET 상품 150건의 사람 확정 정답을
저장했다. Markdown 문서는 같은 정답을 사람이 읽기 쉽게 표시한다.

| 포함 상태 | 건수 |
| --- | ---: |
| 기계 후보 `CANDIDATE` | 150 |
| `UNMAPPED` | 0 |
| `HOLD_NEEDS_REVIEW` | 0 |
| `HOLD_SOURCE_ANOMALY` | 0 |
| `AMBIGUOUS` | 0 |
| 사람 정답 `CONFIRMED` | 150 |

사용자가 150건을 전부 검수했고 `expected_food_concept`, `expected_source_path`, `expected_facets`,
`expected_status`, `review_reason`을 고정했다. 검수자는 `user_bulk_approval_2026-08-27`로 기록했다.
현재 v6 후보는 이 정답과 150/150 일치한다. 다만 이 표본 일치는 나머지 540건까지 사람 확정됐다는
뜻이 아니다.

## 5. 다음 단계

1. 확정된 150건을 매퍼 회귀 테스트로 고정하고 규칙 변경 때 150/150을 검증한다.
2. 나머지 540건은 위험도·식품군별 표본 검수로 확장하며, 전부를 자동 확정으로 간주하지 않는다.
3. 복수 원물 `REVIEW` 상품은 표시 원재료를 확보한 뒤 component link 골드셋을 별도로 만든다
   (후속 예정; 현재는 아직 생성하지 않음).
4. Food Concept과 Product Attribute를 보관·레시피·K-FIND 영양 관측 selector에 연결한다.

## 6. 재현 파일

- 범위 판정: `scripts/build_food_master_scope_v1.py`
- 원물 후보 매핑: `scripts/build_variant_food_candidates_v3.py`
- 골드셋 생성: `scripts/build_variant_food_goldset_v3.py`
- 범위 결과: `data/food-master/food_master_scope_v1.parquet`
- 매핑 결과: `data/food-master/variant_food_mapping_summary_v3.parquet`
- 후보 결과: `data/food-master/variant_food_mapping_candidates_v3.parquet`
- 잔여 검수 입력: `data/food-master/variant_food_mapping_review_remaining_v1.csv`
- 잔여 검수 문서(현재 v7): `docs/research/2026-08-31-variant-food-master-review-remaining-496.md`
