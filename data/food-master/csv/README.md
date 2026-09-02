# Food Master 검토용 CSV 묶음

Food Master 설계 재검토 브리프에 언급된 Parquet 파일을 원본 보존 상태로 CSV로 변환한 사본이다.
모델 입력·스프레드시트 확인을 위해 사용할 수 있으며, 정본은 각 원본 Parquet 파일이다.

| CSV | 원본 Parquet | 행 × 열 |
| --- | --- | ---: |
| `kfind_raw_food_observation_v1.csv` | `../../inbox/kfind_raw_food_observation_v1.parquet` | 3,704 × 60 |
| `food_concept_seed_v1.csv` | `../food_concept_seed_v1.parquet` | 1,443 × 16 |
| `variant_food_mapping_candidates_v1.csv` | `../variant_food_mapping_candidates_v1.parquet` | 528 × 24 |

- 인코딩: UTF-8 with BOM (`utf-8-sig`)
- 인덱스 컬럼은 추가하지 않음
- 변환 과정에서 값·행·컬럼을 임의로 정제하지 않음
- `food_concept_seed_v1`과 `variant_food_mapping_candidates_v1`은 실험용 파생 산출물이며 정답 데이터가 아님
