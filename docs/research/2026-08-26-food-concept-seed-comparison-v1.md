# K-FIND Food Concept 재설계 결과와 v1 비교

> 작성일: 2026-08-26  
> 상태: PoC 데이터 생성 완료, 사람 골드셋 검수 전  
> 비교 대상: `food_concept_seed_v1`과 대표식품 앵커 기반 `food_concept_curated_v1`

## 1. 결론

기존 v1은 K-FIND 중분류 997개를 거의 그대로 Concept 후보로 만들었기 때문에 `재래` 같은 style,
`베니하루까` 같은 품종, `수입산` 같은 원산지가 식품 정체성과 섞였다. v2 설계는 대표식품을 기본
앵커로 두고, 작업지시서에서 승인된 `IDENTITY_SUBTYPE`과 `COMPOSITE_IDENTITY`만 승격했다.

그 결과 Concept 수는 1,443개에서 723개로 줄었고, `애호박·소면·고구마 전분`처럼 서비스에서 별도
식품으로 필요한 개념은 유지했다. 원천 이상은 추정으로 수정하지 않고 HOLD에 남겼다.

## 2. 원천 프로파일

| 항목 | 수치 |
| --- | ---: |
| K-FIND 원본 관측 | 3,704 |
| 대표식품 branch | 716 |
| 대표식품-중분류 관계 | 997 |
| 중복 중분류명 그룹 | 38 |
| 대표식품 코드 충돌 | 4 |
| 중복 원본 식품코드 | 2 |
| 우선 검토 대상으로 선정한 중분류 관계 | 200 |

관측이 많은 대분류는 어패류 및 기타 수산물 1,722건, 채소류 546건, 육류 390건, 곡류 272건이다.
원천 이상 관측은 채소류 22건, 해조류 3건, 곡류 2건에서 확인됐다.

## 3. Concept 구조 비교

| 항목 | v1 | 재설계 v1 |
| --- | ---: | ---: |
| 전체 Concept | 1,443 | 723 |
| 중분류 기반 Concept | 997 | 승인 승격 15 |
| 대표식품 기반 Concept | fallback 446 | 승인 앵커 708 |
| 품종·원산지·생산방식·style | Concept에 혼재 | facet 또는 HOLD |
| 원천 이상 | 일반 후보와 섞일 수 있음 | 별도 HOLD |

중분류 997개 관계의 현재 상태는 다음과 같다.

| 검토 상태 | 관계 수 | curated master 반영 |
| --- | ---: | --- |
| `RULE_APPROVED` | 22 | 승격 15, facet 7 |
| `PROPOSED` | 110 | 미반영, 사람 승인 대기 |
| `HOLD_NEEDS_REVIEW` | 64 | 미반영 |
| `HOLD_SOURCE_ANOMALY` | 22 | 미반영 |
| `OUT_OF_POC` | 779 | 미반영 |

따라서 `중분류 Concept 997개가 15개로 확정됐다`는 뜻이 아니다. 현재 승인 근거가 있는 15개만
승격했고, 나머지는 facet 승인 또는 검토 대기 상태다.

## 4. 주요 사례

| 사례 | v1 문제 | 재설계 결과 |
| --- | --- | --- |
| 재래식 된장 | `재래`가 독립 식품처럼 중복 후보 | `된장 + style=재래` |
| 신선 고구마 | 품종 중분류와 대표식품 혼재 | 대표 Concept `고구마`; 품종은 facet |
| 고구마 전분 | 고구마 원물로 축약될 위험 | 결합 Concept `고구마 전분` |
| 옥수수 전분 | 옥수수 원물과 충돌 | 결합 Concept `옥수수 전분` |
| 조선무 잎 | 뿌리·잎 branch와 코드 충돌 | `HOLD_SOURCE_ANOMALY` |
| 소면 | 상위 `국수`로 축약될 위험 | 승격 Concept `소면` |
| 양파 / 양파가루 | 동일 표시명 branch 혼재 | 채소류 `양파`와 조미료류 `양파 가루` 분리 |
| 마늘 / 마늘가루 | 동일 표시명 branch 혼재 | 채소류 `마늘`과 조미료류 `마늘 가루` 분리 |

## 5. Product Variant 후보 비교

동일한 1,562개 Variant에 v1과 v2 후보 생성을 적용했다.

| v2 상태 | Variant 수 |
| --- | ---: |
| `AUTO_ACCEPT` | 525 |
| `AMBIGUOUS` | 21 |
| `HOLD_NEEDS_REVIEW` | 29 |
| `HOLD_SOURCE_ANOMALY` | 7 |
| `UNMAPPED` | 840 |
| `PRODUCT_ONLY` | 122 |
| `EXCLUDED_OR_UNKNOWN` | 18 |

v1의 `candidate` 508건 중 v2에서 407건은 단일 자동 후보가 됐고, 20건은 모호, 28건은 추가 검토,
4건은 원천 이상, 49건은 승인 Concept 부재로 미매핑됐다. 반대로 v1에서 미매핑이던 109건은 대표식품
앵커나 승인된 승격 Concept으로 단일 후보를 얻었다.

부분문자열 매칭은 가장 긴 실제 일치어를 우선하도록 보정했다. 예를 들어 `양배추` 상품이 `배추`까지
동시에 후보로 내지 않는다.

## 6. 회귀 검증

지시서의 핵심 사례에 원물·분말 분리 사례를 더한 10건이 모두 통과했다.

| 입력 | 예상 | 결과 |
| --- | --- | --- |
| 맛있는 재래식 된장 | 된장, `style=재래` | 통과 |
| 신선 고구마 | 고구마 | 통과 |
| 고구마 전분 | 고구마 전분 | 통과 |
| 옥수수 전분 | 옥수수 전분 | 통과 |
| 조선무 잎 | 원천 이상 HOLD | 통과 |
| 옛날국수 소면 | 소면 | 통과 |
| 친환경 양파 | 양파 | 통과 |
| 양파가루 | 양파 가루 | 통과 |
| 국산 마늘 | 마늘 | 통과 |
| 마늘가루 | 마늘 가루 | 통과 |

이 회귀 검증은 사람이 라벨링한 실제 상품 골드셋 평가를 대체하지 않는다.

## 7. 남은 검수

`variant_food_mapping_goldset_v2_150.csv`에 위험 상태를 우선 포함한 150개 Variant를 배정했다.
정답 열은 비워뒀으며 사람이 상품 식품군 판단, Concept, source path, facet, 최종 상태를 채워야 한다. 그 뒤에만
자동 확정 정밀도, 후보 재현율, ambiguity 탐지율, source anomaly 차단율을 계산한다.

현재 권고는 coverage를 높이기 위해 `PROPOSED` 관계를 일괄 승인하지 않는 것이다. 먼저 150건을
검수해 반복 오차를 확인하고, 근거가 명확한 중분류 관계만 다음 curated 버전에 추가한다.

## 8. 재현 파일

- 생성: `scripts/build_food_concept_redesign_v1.py`
- 상품 후보: `scripts/build_variant_food_candidates_v2.py`
- 골드셋 템플릿: `scripts/build_variant_food_goldset_v2.py`
- 집계: `data/food-master/food_concept_redesign_v1.manifest.json`
- 매핑 집계: `data/food-master/variant_food_mapping_v2.manifest.json`
