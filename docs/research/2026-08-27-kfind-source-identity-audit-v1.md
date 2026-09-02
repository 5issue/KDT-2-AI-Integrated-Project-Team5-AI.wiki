# K-FIND 품목·대표식품 코드 정합성 감사 v1

> 기준 원천: `inbox/kfind_raw_food_observation_v1.parquet` (3,704 관측 행)
> 규칙: 원본 K-FIND 값은 정정하지 않고, 코드 단독 사용 가능 여부와 복합 branch key를 분리한다.

## 결과

| 대상 | 수 | 판정 |
| --- | ---: | --- |
| 대표식품 branch | 716 | `대분류 + 대표식품 코드 + 대표식품명`으로 식별 |
| 코드 단독 확인 branch | 708 | `CONFIRMED_UNIQUE_CODE` |
| 대표식품 코드 충돌 branch | 8 | `HOLD_REPRESENTATIVE_CODE_COLLISION` |
| 개별 품목 코드 | 3,701 | 행 식별에는 `source_row_number`을 함께 사용 |
| 동일 경로 재사용 품목 코드 | 2 | `SHARED_SAME_PATH`; branch 충돌 아님 |
| 서로 다른 경로 재사용 품목 코드 | 0 | 없음 |

## 결정

1. `representative_food_code`는 단독 primary key로 쓰지 않는다.
2. 외부 branch key는 `K-FIND:{large_category_code}:{representative_food_code}:{normalized_representative_food_name}`로 사용한다.
3. 대표식품 코드 충돌 4건(8 branch)은 공식 원천 정정 또는 사람 확정 전 Food Concept 자동 승인·상품 매핑에서 제외한다.
4. 품목 코드 중복 2건은 분류 경로가 동일하므로 오류로 병합·삭제하지 않는다. 영양 관측 행의 식별자는 `source_food_code + source_row_number`이다.

## 보류 대표식품 코드

| 대표식품 코드 | 관측 대표식품명 | 처리 |
| --- | --- | --- |
| `01010` | 멥쌀 국수 / 맵쌀 국수 | 표기 차이로 보이지만 원천 공식 정정 전 HOLD |
| `06066` | 무청 / 무순 | 서로 다른 식품명; 코드 단독 사용 금지 |
| `06101` | 상추 / 생강 | 서로 다른 식품명; 상추 branch 및 로메인 관계도 HOLD 유지 |
| `12845` | 진두발 / 청각 | 서로 다른 식품명; 코드 단독 사용 금지 |

## 산출물

- `data/food-master/kfind_source_identity_resolution_v1.parquet`
- `data/food-master/kfind_source_food_code_audit_v1.parquet`
- `scripts/build_kfind_source_identity_resolution_v1.py`

이 감사가 완료되기 전에는 판매명 alias가 source collision을 해소한 것으로 취급되지 않는다.
