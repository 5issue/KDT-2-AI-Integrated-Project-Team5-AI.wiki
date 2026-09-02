# Current Work

## Current goal

**컬리 상품정보 확보를 전제로 원재료·영양·보관·폐기 데이터를 정본화하고, 구매 후 Food Care
Assistant가 근거 기반으로 조회할 수 있는 데이터 파이프라인과 검색 계약을 확정한다.**

요거트·운동·식단 관리형 퍼스널 큐레이터와 상품별 리뷰 파이프라인은 이전 탐색 결과로 보존한다.
현재 제품의 선행 조건은 상품 리뷰가 아니라, 서로 다른 원천의 보관·폐기·원재료·영양 정보를
동일한 컬리 상품과 식품 개념에 추적 가능하게 연결하는 것이다. 현재 파일의 건수와 커버리지는
서비스 범위 제약이 아니라 parser·schema·품질 Gate를 설계하기 위한 표본으로 사용한다.

## Repository

`../KDT-2-AI-Integrated-Project-Team5-AI` — `https://github.com/5issue/KDT-2-AI-Integrated-Project-Team5-AI`.
환경 세팅 완료(uv/Python 3.11/pre-commit). `crawler/`에 Scrapy·Playwright 브라우저 수집
PoC와 DuckDB 파이프라인이 구현되어 있으며, 그릭요거트 탐색 수집을 2026-08-18에 실행했다.

## Current branch

main. Wiki 조사·기획과 crawler PoC 실행을 수행했다. 팀 Repo의 crawler·의존성 변경과
수집 산출물은 아직 Git 커밋·원격 push 전이다.

## Working on

- **[2026-08-31] 레시피 재료를 Food Master에 연결하기 위한 정규화 정책 초안을 작성했다.**
  COOKRCP01 파서 v1의 재료 행 13,089개·고유 표면형 1,907개를 현재 Concept·alias에 대조해,
  축산·난류·수산 부위의 required selector, 식물 식용부위 승격, 불림·건조·조리 상태, 가루·즙·오일·
  전분의 별도 identity, 기본 가공식품 범위, 논리 상위 재료 그룹, 레시피 전용 K-FIND branch 규칙,
  K-FIND `~류` 명칭의 service canonical 처리 등 사용자 결정을 분리했다. `건포도→포도`,
  `새우젓→새우` 같은 부분문자열 거짓 연결과 section/markup 잔재는 정책 결정 전 자동 정제·HOLD
  대상으로 기록했다. 다음 Gate는 [정규화 정책 초안](../docs/architecture/recipe-food-concept-normalization-policy-draft.md)의
  결정 항목을 승인하는 것이다.

- **[2026-08-31] COOKRCP01 재료 파싱을 Food Master 연결과 분리해 v1 구조 데이터셋으로 만들었다.**
  공식 API 원천 1,156건을 모두 표현하는 14,085개 구조 행으로 변환했다. 재료 표면·수량 원문·section·
  인분 정보만 보존하며, Food Concept·alias·상품 속성은 읽지도 출력하지 않는다. `또는`은 대안 그룹
  1건과 선택지 2행으로, `+` 조성식 3건과 원천상 재료명 없는 수량 3건은 추정 없이 HOLD로 남겼다.
  `반죽`·`육수` 접두사와 HTML·화살표·괄호 section 경계를 구조 단계에서 분리하되, `육수 120g`은
  재료로 보존하는 회귀 규칙을 추가했다. 현재 INGREDIENT 13,088행·SECTION_HEADER 917행이다.
  형식 위험도를 층화한 50건 골드셋은 source 결측 3·HTML 5·bullet 5·bracket 6·colon 6·단위 없는
  수량 5·대안/복합 3·대략 수량 4·괄호 수량 7·일반 6건으로 구성했다. 다음 Gate는 이 골드셋의
  사람 검수로 구간 경계 precision·recall 및 유형 정확도 0.98 이상, 명시 단위 수량 정확도 0.95 이상을
  확인하는 것이다. 이전 100건 Food Master 파일은 **파서 정답셋이 아니라 후속 연결 실험**으로만 유지한다.
  [파서 골드셋](../docs/research/2026-08-31-cookrcp01-recipe-parser-goldset-v1-50.md) ·
  [정규화 진행 기록](../docs/research/2026-08-31-cookrcp01-normalization-progress.md)

- **[2026-08-31] 레시피 표기·alias 1차 기준을 정했다.**
  `요구르트→요거트`는 제외하고, 계란·쇠고기·올리브유·브로콜리·케첩·양송이의 표기 변형은 alias
  후보로 승인했다. `후추`·`후춧가루`는 같은 Concept, `통후추`는 `form=whole`, 무표기 `파`는
  `대파` 기본값으로 둔다. 무표기 `간장`은 `진간장`을 기본 style로 제안하되 현재 Master에 진간장
  Concept이 없어 실제 ID 변경은 보류한다. [결정 기록](DECISIONS.md#2026-08-31--레시피-표기alias와-기본값을-분리한다)
  묶음별 추가 판단은 [정규화 결정 브리프](../docs/architecture/recipe-food-concept-normalization-decision-brief.md)에서 진행한다.

- **[2026-08-31] K-FIND `~류`는 대표 Concept과 승인 middle Concept이 혼재한다.**
  `다시마류·김류·미역류·오징어류`는 대표 Concept만 현재 Master에 있고, `새우·연어·갈치`는
  승인된 middle Concept이 별도로 있다. 따라서 recipe layer의 명시 family alias만 추가하고,
  `류` 접미사를 일괄 삭제하거나 미승인 middle을 자동 승격하지 않는 방향을 검토 중이다.

- **[2026-08-31] 식품안전나라 COOKRCP01 레시피 원천과 Food Master 연결 파일럿을 만들었다.**
  `.env`의 `FOODSAFETY_API_KEY`로 공식 API 레시피 1,156건을 수집했으며, 요리 분류·조리법·원문
  복잡도를 층화한 100건에서 재료 1,071행을 결정적으로 분리했다. 기계 후보는 `MATCHED` 561,
  `AMBIGUOUS` 108, `REVIEW` 16, `UNMAPPED` 386이며, 이는 정확도가 아니라 사람 검수 전 후보
  분포다. `쌀`은 레시피에서 LOGICAL_PARENT로 연결하고, 상품 카테고리를 전제로 한 alias는
  `ALIAS_SCOPE_REVIEW`, 동일 이름의 K-FIND 복수 branch는 `AMBIGUOUS`로 유지했다. 다음 Gate는
  [100건 검수표](../docs/research/2026-08-31-cookrcp01-food-master-pilot-100.md)는 파서 검증을
  마친 뒤에 사용할 Food Master 연결 후보 파일이다. 파싱 품질은 별도 50건 파서 골드셋으로 먼저
  검증하며, 이 파일의 Concept 후보 분포를 파서 정확도로 해석하지 않는다.

- **[2026-08-27] Food Concept 생성과 상품 매핑 정책을 하나의 정본으로 통합했다.** K-FIND의
  representative-middle 관계를 R1~R6로 해석하는 단계부터 Product Variant 후보 생성, Attribute 분리,
  복수 원물·축산 규칙, 검수 상태까지
  [통합 정책](../docs/architecture/food-concept-resolution-policy.md) 하나에서 end-to-end로 설명한다.
  `food-master-policy.md`는 TARGET·REVIEW·DEFER 범위 판단만 담당하며, 기존
  `product-food-mapping-policy.md`는 중복을 없애기 위해 제거했다.

- **[2026-08-27] Food Concept resolution을 R1~R6 정책으로 전환하고 실행 파이프라인에 연결했다.**
  대분류별 고정 계층·65건 승격 목록은 비교용 이전 가설이다. 현재는 representative default와
  representative-middle edge를 분리하고, 사람 승인 edge만 middle Concept으로 생성한다. 원본 대표식품코드는
  보존한 채 `06066-01` 같은 내부 branch 식별자를 부여했고, 멥쌀/맵쌀은 정규화 병합했다. 수산·과일·채소의
  크기 표현은 identity를 분할하지 않는 `size` selector/facet이다. `food_concept_curated_v2`와 상품 후보
  생성기는 이 assignment를 입력으로 사용한다.
  [정책](../docs/architecture/food-concept-resolution-policy.md) ·
  `scripts/build_kfind_source_identity_resolution_v1.py` ·
  `scripts/build_food_concept_resolution_policy_v1.py` ·
  `scripts/build_food_concept_curated_v2.py`

- **[2026-08-31] 원물 매퍼 v7와 TARGET 전체 646건 사람 확정 골드셋을 완성했다.** 1,562개 Variant를
  `TARGET` 646·`REVIEW` 63·`DEFER` 837·`OUT_OF_SCOPE` 16으로 판정했다. TARGET 646건은 모두
  단일 `CANDIDATE`이며 `AMBIGUOUS`·`HOLD`·`UNMAPPED`는 0건이다. 생성된 Product–Food Attribute는
  476행(`PRODUCT_FACET` 269, `OBSERVATION_SELECTOR` 184, `PRODUCT_PROPERTY` 23)이다.
  646건은 기계 후보이며, 사용자가 150건 초기 골드셋과 잔여 496건을 모두 검수해 `CONFIRMED` 정답으로
  고정했다. 현재 후보와 전체 골드 정답은 646/646 일치한다. Markdown과 CSV 모두 확정 정답을 보존하며,
  골드셋 생성기는 `variant_id`별 기존 사람 정답을 덮어쓰지 않는다.

- **[2026-08-31] 버섯 판매명 부분 일치 오류를 교정했다.** K-FIND `송이버섯`(07014)과
  `큰느타리버섯(새송이버섯)`(07023)은 별도 representative다. 승인 alias `새송이버섯`을 07023에
  연결하고 긴 일치어 우선 규칙을 적용해 새송이버섯 TARGET 6건을 `food_concept_id=303`으로
  재생성했다. 새송이버섯 6건은 전체 646건 골드셋에도 포함되며 현재 후보와 일치한다.

- **[2026-08-31] 닭 부위 상품의 원물·가공 경계를 보강했다.** `훈제·수비드·그릴·양념·소스·맛·
  성형` 신호가 있으면 `DEFER`, `오리지널`만으로 상태가 불명확하면 `REVIEW`, `IQF·정육·무항생제`
  등 원육 근거가 있고 가공 신호가 없으면 `TARGET`으로 판정한다. 그 결과 닭 상품은 가공 144건,
  REVIEW 6건, 원물 TARGET 7건으로 정리했다.

- **[2026-08-27] Concept과 Attribute 경계를 상품 사례까지 확정했다.** curated Concept은 738개
  (대표 716, 승인 승격 21, 논리 상위 1)다. `쌀`은 상품 후보가 아닌 ABSTRACT parent이며 실제 child는
  `멥쌀·찹쌀·백진주`다. 백진주는 멥·찰 어느 쪽도 아닌 독립 Concept이고 K-FIND의
  `찹쌀 > 백진주`는 provenance로만 보존한다. 방울토마토는 독립 Concept, 대추는 variety다.
  호박고구마는 `고구마 + market_variant`, 미니 파프리카는 `파프리카 + size`다. 새송이버섯은
  `큰느타리버섯(새송이버섯)` alias이며 송이버섯과 별도 identity다. 다진·저민·깐·손질은
  새 Concept이 아니라 Product Attribute다. `배추 가득 나베용 채소`와 베이비채소 혼합은
  `multi_raw_mix/REVIEW`로 두고 단일 원물 후보를 만들지 않는다.

- **[2026-08-26] Food Master 식별자 단순화.** 내부 조인·RAG 메타데이터에는 증가 정수
  `food_concept_id`를 사용하고, K-FIND의 원천 수준·코드·명칭·상위 그룹은 별도 원천 식별값으로
  보존한다. 긴 복합 문자열은 기본키로 사용하지 않는다.

- **[2026-08-26] Food Master seed 생성.** K-FIND 원재료성 식품 관측에서 의미 있는 중분류 997개와
  중분류가 `해당없음`인 대표식품 fallback 446개를 추출해 `food_concept_id`를 부여했다. 결과는
  `data/food-master/food_concept_seed_v1.parquet`(1,443개)와 원본 관측 연결 파일이다. 모든 Master는
  아직 `hold`다. `양파`와 `자색 양파`처럼 기본 식품 fallback과 품종 중분류를 별도 Concept으로
  보존하며, 모든 원본 관측 3,704건을 한 Concept에 연결했다. 생성 규칙은
  `scripts/build_food_concept_index.py`에 재현 가능하게 저장했다. 같은 표시명이라도 K-FIND 대분류가
  다르면 Route에서 구분할 수 있도록 대분류 코드·명칭도 seed에 보존했다. 예: 채소류 양파(`06132`)와
  조미료류 양파가루(`18056`).

- **[2026-08-26] 실제 Variant 기반 Food Master 후보 생성.** 다른 세션의 컬리 Variant 원본 JSON
  1,562건(상품 페이지 1,013건)을 읽어, 기존 수작업 `FOOD_*` 매핑은 사용하지 않고 카테고리·Variant명
  기반 Route와 K-FIND 후보를 생성했다. 부모 식품군·상품 카테고리 대분류까지 검증한 현재 결과는
  단일 후보 508건, 동률 후보 10건, 후보 없음 904건, Product 전용 122건, 제외·불명 18건이며
  확정 매핑은 없다. 브랜드명을 식품명으로 오인한 거짓 매칭을 막기 위해 대괄호 브랜드·별도 브랜드
  필드를 후보 검색에서 제외했다. 결과·재현 스크립트·100건
  골드셋은 `data/food-master/`와 `docs/research/2026-08-26-variant-food-master-goldset-100.md`에 저장했다.

- **[2026-08-26] K-FIND 중분류명 충돌 감사.** Food Master seed의 중분류 997개·표시명 933개를
  대조한 결과, 동일 중분류명이 2개 이상 Concept에 반복되는 그룹이 38개(여러 부모·대분류에
  걸친 그룹 36개)였다. `재래`처럼 부모가 다른 이름, `재배·수입산·토종`처럼 조건에 가까운 이름,
  원물·조리품과 분말·원물의 충돌이 반복되며, 중분류와 대표식품 fallback의 표시명 충돌도 7개
  확인했다. 매핑 정책에 중분류명 단독 일치 금지, 부모·Route·대분류·형태·상태 검증, 조건형
  중분류의 보조 조건화와 동률 보류를 명시했다. 현재 Variant 후보에서는 `재래식 된장`과
  신선/전분 `고구마`가 이 규칙으로 좁혀졌지만, `소면/중면` 등 10개 Variant는 여전히
  중분류–fallback 충돌로 `ambiguous`다. [감사 문서](../docs/research/2026-08-26-kfind-middle-category-collision-audit.md)

- **[2026-08-26] Food Master 설계 재검토 브리프 작성.** 더 높은 모델에서 독립적인 대안을 검토할
  수 있도록 `원재료명.csv`가 상품 표시 원재료 자료이고 K-FIND가 식품 분류·영양 관측 원천이라는
  층위 차이, 중분류 충돌 38개 그룹과 fallback 충돌 7개, 현재 Route·후보 결과를 한 문서에
  정리했다. 대표식품·중분류·관측 단위 대안, Food/Ingredient 경계, 충돌 해결 필드, PoC 범위를
  다시 질문하도록 구성했으며 현재 seed를 정답으로 전제하지 않는다. [독립 검토 브리프](../docs/research/2026-08-26-food-master-design-review-brief.md)

- **[2026-08-26] 설계 재검토용 CSV 묶음 생성.** 브리프에 언급된 K-FIND 원천 관측,
  Food Concept seed, Variant 후보 Parquet 3개를 값 변경 없이 UTF-8 CSV로 변환해
  `data/food-master/csv/`에 모았다. 원본 Parquet는 그대로 정본으로 유지하고, CSV는 모델 입력·
  표 확인용 사본으로 구분했다. 세 파일의 행·열과 변환 규칙은 폴더 README에 기록했다.

- **[2026-08-25] Food Master 정책 초안(v1, 대체됨).** 당시에는 K-FIND 대표식품코드·대표식품명을
  원물 Food Master로 두었으나, 2026-08-26 K-FIND 원본 실사에서 `애호박·대파·연어`처럼 중분류가
  실제 연결 단위임을 확인해 v2로 대체됐다. 농정원 표준품목코드는 계속 후보·품종 보조 원천이다.

- **[2026-08-26] K-FIND 중간 데이터 계층 생성.** 원재료성 식품 원본 JSON/Parquet을 유지한 채,
  개별 관측 3,704행(`kfind_raw_food_observation_v1.parquet`)과 대표식품 Projection 716행
  (`kfind_representative_food_master_projection_v1.parquet`)을 inbox에 생성했다. `대표식품코드`
  충돌 4건(상추/생강 등), `식품코드` 중복 2건(5행)을 발견했으므로, Master 키는
  당시 Projection 식별값은 `대표식품코드+대표식품명` 복합값, 관측 키는 `source_row_number`로
  보존했다. 이는 현재 Food Master의 내부 기본키가 아니다.
  각 컬럼의 의미·필요성과 Raw/관측/Projection의 역할은 [컬럼 사전](../docs/architecture/kfind-intermediate-data-dictionary-v1.md)에
  정리했다.

- **[2026-08-26] 상품→K-FIND Projection 기초 매핑 테스트.** 컬리 원문 262건을 기존 수작업
  `food_concepts` 없이, 대표식품명 문자열 후보로만 Projection에 대조했다. 단일 후보 154건은
  확정 매핑이 아니며, 실제로 같은 대표식품명·서로 다른 Master가 21개 상품에서 중복 후보로
  발견됐다. `대추방울토마토→대추`, `양배추→배추`, 카테고리 `닭/오리고기→오리고기` 같은 거짓
  후보와 `대파→파` 명칭 공백, 고시 추출 부족, 옵션 상품의 1:N 문제가 함께 확인됐다. 다음은
  고시 추출률 점검·핵심 품목명 추출·검수형 alias·동일 이름 다중 Master 보류 규칙을 만들고,
  사람 검수 전에는 어떤 후보도 서비스 Food 연결에 쓰지 않는 것이다.
  [보고서](../docs/research/2026-08-26-product-to-kfind-projection-mapping-test.md)

- **[2026-08-26] 골드셋 초안 생성.** 위 기초 매핑 결과에서 100건·200건을 각각 층화 추출해,
  상품명·기계 후보·사람이 채울 골드셋 정답의 3열 Markdown 파일로 만들었다. 100건은 애매 후보
  30·미매핑 20·단일 후보 50, 200건은 애매 57·미매핑 51·단일 후보 92로 구성했다. 정답 칸에는
  단일 K-FIND Projection `master_key` 또는 `out_of_route`·`needs_option_split`·`unmapped` 사유를 직접
  입력한다. 이 정답으로 이후 후보 생성·경로 분류 규칙을 평가하며, 현재 기계 후보를 정답으로
  간주하지 않는다. [100건](../docs/research/2026-08-26-product-kfind-goldset-100.md) ·
  [200건](../docs/research/2026-08-26-product-kfind-goldset-200.md)

- **[2026-08-26] K-FIND Projection 전수 구조 감사.** 716행 Projection과 3,704행 원본 관측을
  대조했다. 같은 대표식품명·복수 코드 16개, 같은 코드·복수 대표식품명 4개, 중·소분류·상태가
  혼재한 Master 173·133·305개, 식품명 포함 관계 152쌍, 한 글자 이름 18개, 원본 식품코드 중복
  2개를 확인했다. 반대로 Projection `master_key` 중복·핵심 식별자 결측·Master 안의 대분류 혼재는 없었다.
  Projection은 상위 후보 사전으로 유지하되, 코드 단독 키·부분 문자열 자동 확정·요약 배열의 상품
  속성화는 금지한다. [전수 감사](../docs/research/2026-08-26-kfind-projection-review-audit.md)

- **[2026-08-26] Route 판정 실행 방식 명시.** 상품→Food Master 매핑 정책에 상품 카테고리만이
  아니라 카테고리·상품명·상품고시·옵션을 함께 사용하는 `규칙 → LLM 폴백 → 근거 검증 → 사람 검수`
  순서를 추가했다. LLM은 6개 Route와 핵심 품목명을 보조할 뿐 K-FIND Projection `master_key`를 선택하지
  않으며, Route 확정 뒤에만 허용된 Projection 후보를 검색한다.

- **[2026-08-26, 이후 통합 정책으로 대체] Food Master 정책과 상품 매핑 정책 분리.** `food-master-policy.md`는 원천·키·
  Projection의 정체성만 담당하고, 상품 카테고리·고시·상품명·옵션으로 Route를 판정한 뒤 Projection에
  연결하는 절차는 당시 별도 상품 매핑 정책으로 분리했다. 현재는
  [Food Concept 생성·상품 매핑 통합 정책](../docs/architecture/food-concept-resolution-policy.md)에
  다시 합쳐 관리한다.

- **[2026-08-26] 동일 대표식품명 복수 코드 관리 방식 명시.** Projection 행은 당시 `master_key`별로
  유지하고, `양파 → [06132, 18056]`처럼 이름으로 묶인 후보는 별도 검색 인덱스/View로 관리한다.
  K-FIND 대분류는 후보 구분용 원천 필드로 노출할 수 있지만 Product의 최종 `food_route`를 대신하지
  않는다. 이 기준을 상품 매핑 정책 5.1에 기록했다.

- **[2026-08-25] 이커머스 AI 리서치 3건 소화.** 오늘 inbox로 들어온 국내외 사례 리서치 세 건은
  원문으로 보존하고, 특정 프로젝트 적용 판단과 분리된 독립 분석으로 정리했다. 탐색·개인화·상품
  이해·대화·장바구니·구매 이후 서비스의 문제, 데이터·연동, 성숙도와 운영 한계를 비교했다. 최신
  수치·서비스 철수 등 2·3차 출처 비중이 큰 주장은 정본 근거로 승격하지 않았다.
  [독립 분석](../docs/research/2026-08-25-ecommerce-ai-research-ingest-synthesis.md)

- **[2026-08-25] 컬리 상품 ↔ 공식 Food 원천 후보 매칭 파일럿.** 기존 세션이 만든 50개
  `food_concepts`와 `product_food_mapping`은 전부 `verified=false`인 수작업/규칙 산출물이므로
  정답에서 제외했다. 컬리 원본 262개를 상품고시정보로 원물 후보 147·가공식품 108·혼합 2·
  비식품/불명 5개로 나누고, 원물 후보만 농정원 표준품목코드와 K-FIND 원재료성 식품의 대표식품
  코드·명칭에 직접 대조했다. 양쪽 단일 후보 명칭이 일치한 상품은 68개이며 나머지는 복수 후보,
  분류 관점 차이 또는 한 원천의 공백으로 남겼다. **원물 Food Master는 K-FIND 원재료성 식품**이며,
  농정원 표준품목코드는 후보·품종을 확인하는 보조 원천이다. 내부 Food ID는 발급하지 않았고 전체
  결과는 `unreviewed`다. 다음은 6개 식품군으로 먼저 경로를 나눈 뒤, 신선식품 경로의 상품을
  K-FIND 원재료성 Food Master에 검수·연결하는 것이다.
  [보고서](../docs/research/2026-08-25-kurly-official-food-source-matching-pilot.md) ·
  [후보 CSV](../docs/research/2026-08-25-kurly-official-food-source-matching-pilot.csv)
  단일 명칭 일치 68개는 16개 K-FIND 후보 검수 큐로 축소했다. 형태·손질·친환경·브랜드는 상품
  속성으로 보존하며, 양파가루처럼 가공된 상품은 신선식품 표준품목 매칭 전에 가공식품 경로로 분리한다.

- **[2026-08-25] Food·Ingredient·Tag MVP 스키마 재정렬.** 기존의 alias·identifier·function·tag
  별도 테이블 중심 구조를 PoC에 맞춰 축소했다. `Food`는 보관·폐기·레시피 지식의 일반 식품 기준,
  `Ingredient`는 원재료 사전, `product_ingredient`는 실제 라벨 사용 증거로 분리한다. 성분의 공식 기능·
  소비자 의미 태그·성분 자체 caution flag는 Ingredient에 두되, 저당·제로칼로리·특정 성분 포함 같은
  상품 수준 결과는 실제 원재료·영양·표시를 결합한 파생 결과에서만 만든다. 정본:
  [전체 설계안](../docs/architecture/food-data-rag-service-final-design.md),
  [스키마](../docs/architecture/ingredient-tag-governance.md).

- **[2026-08-25] Food·Ingredient·Tag 스키마 경계 축소·고정.** `Food`는 보관·레시피 지식에
  연결되는 일반 식품 개념, `Ingredient`는 상품 표시의 구성 성분이라는 서로 다른 기준 엔터티로
  분리했다. `Tag`는 엔터티 행의 자유 배열이 아니라 사전+N:M 연결로 붙는 선택적 파생값으로 한정했다.
  분류·첨가물 기능·영양값·상품 표시·보관 상태를 태그로 뭉치지 않도록 각 정형 사실의 저장 위치를
  명시했다. `Food Variant`는 MVP 기본 엔터티에서 제외하고, 외부 지식이 형태를 구분하고 해당 형태가
  보관·레시피·영양을 바꾸며 여러 상품이 재사용할 때만 추가한다. Food Master 후보와 실제 매핑 규칙은
  의도적으로 다음 별도 결정으로 남겼다. 정본: [스키마 문서](../docs/architecture/ingredient-tag-governance.md).

- **[2026-08-25] Ingredient 설계와 태그 설계를 분리해 보강.** `Ingredient`는 일반 식품원료·가공원료·
  복합원재료·식품첨가물을 포함하는 통합 기준축으로 유지하되, 내부 canonical fact/source identity와
  추천용 lean projection을 분리했다. CAS·INS·MFDS·Codex는 provenance·식별을 위해 보존하고,
  `consumer_tags`·`consumer_flags`는 검증된 fact와 규칙에서 파생하도록 정리했다. 이후 태그 대상이
  Ingredient에 한정되지 않고 Food Concept·Food Variant·Product까지 나뉘며, 영양 관측값 기반
  assessment와 실제 상품 표시 claim을 분리해야 함을 반영해 별도 [문서](../docs/architecture/ingredient-tag-governance.md)를
  다시 작성했다. 기존 최종 설계안의 Ingredient·식품첨가물 절을 갱신했으며 구현은 아직 시작하지 않았다.

- **[2026-08-21] 최종 설계안 두 건을 위키에 반영.** 사용자가 제공한 `식품 데이터 통합·RAG 구현
  설계안 v1`과 `식품 데이터 통합 및 RAG 서비스 최종 설계안`을 각각
  `docs/architecture/food-data-rag-implementation-design-v1.md`와
  `docs/architecture/food-data-rag-service-final-design.md`로 옮겼다. 스키마 필드만 나열하던
  Product·Food·Ingredient·첨가물·영양·보관·폐기·Recipe·Source·Crosswalk·RAG chunk·dataset
  registry에 대표 예시 레코드를 추가했으며, 예시 ID는 실제 원천 ID와 구분하도록 `DEMO`/`SRC` 접두사를
  사용했다. 가독성을 위해 필드가 있는 예시 레코드는 코드블록이 아닌 Markdown 표로 표시했다.
  `docs/INDEX.md`에도 두 문서를 등록했다. 최종 설계안은 최종 시스템 구조를 문서 앞의 0절로
  이동하고, 뒤의 22절은 앞의 구조를 구현 흐름으로 해석하는 참조 절로 축약했다.

- **[2026-08-21] 식품첨가물 기능 분류 데이터 실사 완료.** 식약처 원재료 코드 전체 24,256행에서
  B(식품첨가물) 3,766건을 분리하고, 식품첨가물의 기준 및 규격 최신 첨부문서(식약처고시
  제2026-50호, 시행 2028-01-01)의 품목별 `주용도`와 공식명·공식 이명으로 보수적으로 대조했다.
  B 전체 3,766건 중 519건(13.78%), 사용가능·제한적사용 3,700건 중 519건(14.03%)이 연결됐다.
  2,603건의 합성향료·273건의 천연향료 개별 코드처럼 코드와 공전 표의 관리 단위가 다른 구조적
  공백을 확인했다. INS/CAS가 전체 코드 다운로드 열에 없어 Codex GSFA Coverage는 산출하지
  않았고, 출처별 `ingredient_function` 관계와 unknown 보존을 권고했다. [실사 문서](../docs/research/2026-08-21-food-additive-function-coverage-audit.md)

- **[2026-08-21] Food Care 데이터·RAG 통합 설계안 v1 작성.** 현재 파일을 서비스 커버리지로
  제한하지 않고 입력 형식과 정제 난점 확인용 표본으로 감사했다. 실제 적용 시 컬리 상품정보와
  필요한 식별자를 확보할 수 있다고 가정하고, 컬리 상품 중심의 Source Adapter→원본 snapshot→
  정규화·entity resolution→Canonical DB→정형 SQL/문서 검색→Evidence Pack→근거 기반 답변의
  전체 구조를 [설계안](../docs/architecture/kurly-food-care-data-rag-design-v1.md)에 정리했다.
  원재료·영양은 정형 조회, 보관·폐기의 구조화 조건은 SQL, 서술형 공식 근거만 선택적 벡터 검색으로
  분리했다. 다음: Phase 0에서 컬리 상품정보 최소 계약과 도메인별 20~50개 gold 표본을 확정한다.

- **[2026-08-21] 장바구니 맥락 확장 별도 검토.** 장바구니 완성·누락 상품 추천 자료를 현재
  Food Care에 그대로 합치지 않고 별도 검토안으로 분리했다. 상품 ID↔식품 개념 ID 정규화와
  `Basket Context`는 구매 후 질문의 공통 입력으로 재사용 가능하다고 판단했으며, 목적별
  체크리스트 기반 누락 판정·동시구매 랭킹·자동 추가는 근거 데이터와 사용자 확인 흐름이
  마련될 때까지 보류한다. [검토안](../docs/architecture/kurly-basket-context-extension-assessment.md)

- **[2026-08-21] 전체 기능 통합 데이터·피처 설계.** 장바구니 보완, 원재료, 영양, 보관, 폐기,
  활용 기능을 모두 구현 후보로 놓고 공통 Canonical Data와 기능별 Feature View를 구분했다.
  원재료·영양·누락 계산은 SQL·규칙, 보관·폐기·활용 설명은 구조화 조건과 근거 문서 검색,
  장바구니·선택 레시피는 Context schema로 처리하는 기능별 파이프라인을 정리했다.
  [설계안](../docs/architecture/kurly-food-care-feature-data-engineering-plan-v1.md)

- **[2026-08-21] 장바구니 범위와 정규화 방법 보강.** 장바구니 보완은 상황·행사·생활 맥락을
  추론하지 않고, 사용자가 선택한 검증 레시피의 필수 재료와 장바구니의 식품 개념을 비교하는
  범위로 고정했다. 원본→정본 변환 6단계와 상품·레시피·원재료·영양·보관·폐기별 실제 parsing,
  mapping, 단위·상태 분리 과정을 추가했다. 파생 피처는 변수명 나열 대신 뜻·생성 방법·사용처를
  표로 정리했다.

- **[2026-08-21] 설계 문서 역할 분리.** 제품 기획안은 고객 문제·기능 범위, `데이터·RAG` 문서는
  전체 시스템의 런타임 흐름·도구 책임·안전 경계, `기능별 데이터·피처` 문서는 데이터 수집·정제·
  테이블·피처·품질 Gate를 맡도록 재편했다. 시스템 문서에는 데이터 변환 상세를 두지 않고,
  데이터 문서에는 챗봇 응답 흐름을 최소화한다.

- **[2026-08-21] 구매 후 Food Care Assistant 기획 초안 작성.** 세 갈래의 기획 입력을 종합해
  [제품 기획안](../docs/product/kurly-post-purchase-food-care-assistant.md)을 만들었다. 핵심 문제는
  `구매 후 식품을 어떻게 보관하고 활용할지 매번 찾아야 하는 부담`이며, 핵심 흐름은 보관 브리핑→
  활용 후보→식품 정보 통역→필요 시 폐기 분리배출 안내다. 소비기한 추정과 섭취 안전 판정은 메인
  기능에서 제외하고 제품 표시 확인 리마인더 수준으로 낮췄다. 원재료·영양은 단독 추천 기능이 아니라
  현재 보유 식품의 활용 판단을 돕는 사실 정보로 배치했다. 구매 이력은 재고를 단정하지 않고 고객
  확인 후보를 만드는 용도로만 사용한다. 다음: 이 제품 기획을 기반으로 데이터 계약과 정형 조회/
  RAG 경계를 포함한 설계안을 작성한다.

- **[방향 전환 검토, 2026-08-20] 팀 전체 기획(컬리 AI 푸드 어시스턴트)과의 정합을 위해
  "구매 이후 RAG 어시스턴트"로 재기획 착수.** 사용자가 전달한 팀 기획은 구매 이후
  라이프사이클(레시피·보관·유통기한·폐기·재구매·구독) 중심이라, 기존 큐레이터(구매 전
  상품 선택)와 어긋난다는 판단. 사용자는 RAG를 명시적으로 원함. 리서치 3건을 wiki에 반입:
  `docs/research/2026-08-20-post-purchase-rag-{A,B,C}-*.md` (A 커머스 RAG 사례,
  B 컬리 자산, C 공공데이터·RAG 설계). 핵심 발견: 식약처 소비기한 참고값 2,037건이
  **식품유형 키로 기존 품목보고번호→식약처 조인과 직결**(기존 자산 재활용), 레시피는
  COOKRCP01 1,156건(제한 없음), "우유 하수구 금지"는 공식 근거 미발견(팀 기획서 예시 문구
  주의). 사용자가 inbox에 반입한 외부 딥리서치 3건을 D·E·F로 이관했고
  (`2026-08-20-post-purchase-{D,E,F}-*.md`), 5건 통합 중복제거본을 만들었다
  (`2026-08-20-post-purchase-services-dedup.md` — 서비스 37항목, 수렴 결론 5가지:
  Rule vs RAG 분리·선제 개입·closed-loop·보유 재고 추정이 빈자리·외부 3건의 제안 수렴).
  사용자 피드백: "구매이력→기한·보관·폐기 조회형 RAG는 하루짜리, 깊이가 필요" — 상태·계획
  기반 에이전트(재고 추정+제약 식단 계획) 방향을 논의 중.
  **[2026-08-20 오후] 후보 검증 라운드**: 사용자가 후보 4개(A 페어링·B 활용·C 바스켓 완성·
  D 맥락 장보기)를 외부 딥리서치 3건(G·H·I)으로 검증해 반입 + FlavorGraph 논문
  (`2026-08-20-paper-flavorgraph.md`, 원문 PDF는 refs/). 비교 종합은
  `2026-08-20-post-purchase-candidates-synthesis.md` — G·H는 C 코어(+D 전처리 UX), I만 A 우선.
  3건 합의: 원인 진단 금지 / 상황→제약 추출+사용자 승인 / 4계층 신뢰 모델 / 수치·재고는
  비생성 / **재고는 추정이 아니라 구매이력 기반 확인 팝업**(기존 ② "추정" 아이디어의 수정).
  한식 anti-pairing(Ahn 2011) 경고로 FlavorGraph 화학 축은 보조로 강등. Codex 독립 비교는
  `docs/research/2026-08-20-ynthesis-codex.md`에 기록했다. Claude의 C+D 권고와 달리 A를 ②의 첫
  고객 기능, C를 후단 도구로 조건부 권고했으며, 차이의 핵심을 ①/② 책임 경계로 진단했다.
  다음: 사용자와 ②가 장바구니 완성까지 책임지는지 먼저 확정.
  기존 리뷰 속성 파이프라인·큐레이터 설계는 보존하되 이 방향이 확정되면 우선순위를 내린다.

- **[2026-08-19] 사람 검수 반영 — 완료. 층 1 검수 대기 0건.**
  사용자가 확인한 결과를 반영해 검수 대기가 **11건 → 0건**이 됐다. 확인값은 파서를 고치지 않고
  `products/overrides.yaml` 에 상품별로 적고 규칙보다 우선하게 했다(350mL 는 떠먹는 것,
  900mL 는 마시는 것이라 규칙으로 일반화하면 안 된다). 낡은 확인값을 막으려고 상품명을 같이
  적게 해 상품명이 바뀌면 빌드가 멈춘다.
  **식약처 매핑이 어긋난 건(덴마크 그릭요거트)을 3단계로 나눠 추적한 결과: 품목보고번호
  20070502002324 는 신뢰도 1.0·전처리 3종 일치로 제대로 읽혔고 K-FIND 조회도 1건 정확히
  나왔다. 문제는 그 기록이 대표식품유형 크림발효유·등재용량 150g·지방 39g 으로 실제 판매
  제품(100g X 2개, 사이트 표기 지방 26g)과 다른 규격이라는 것.** 즉 OCR 문제가 아니라 검증
  단계 문제였다. 다른 세션이 이미 매겨 둔 `product_mfds_map.validation` 등급(맞음 79 /
  확인필요 2)을 층 1이 읽도록 이었고, 확인필요 2건 중 1건이 정확히 이 건이었다.
  영양정보를 이미지에서 직접 읽는 것은 보류했다 — 컬리에 영양정보 텍스트가 아예 없어 OCR 외
  방법이 없지만, 표 해석(1회 제공량/100g/총 내용량)은 숫자 하나 읽기보다 오류 표면이 훨씬 넓고
  실제 피해가 81건 중 1건이다. 하게 되면 `확인필요` 등급 건에만 돌린다.
  **두 번째 확인에서 내 판정 규칙 자체가 틀린 곳 둘을 바로잡았다.**
  ① `확인필요` 등급이라고 다 매핑 오류가 아니다 — 어니스트그릭 플레인 오리지널 100g/350g 이
  품목보고번호 2012003662664 를 함께 쓰고 350g 쪽은 대조를 통과한다. 한 품목의 규격 차이라
  100g 당 영양성분은 동일하다. **같은 번호를 쓰는 다른 상품이 대조를 통과했으면 의심하지 않는다**
  로 규칙을 고쳤다. ② **알레르기는 `표기가 없다` 와 `해당 물질이 없다` 가 전혀 다르다.**
  코코넛 제품은 순수 코코넛 밀크 100% 라 우유·대두 모두 없음이 확인됐고(이 데이터셋 유일),
  나머지 3건은 표기만 없는 농후발효유다. 식약처 대표식품유형별로 세어 보니 우유 발효유 94건이
  **전부** 우유 함유이고 두유 제품은 유형이 달라(유산균음료·발효음료) 섞이지 않는다. 그래서
  표기 없는 발효유는 우유 함유로 추정하되 **값과 함께 근거**(표기있음 99 / 확인함·해당없음 1 /
  식품유형으로추정 3 / 모름 0)를 저장한다 — 안전 판정에 쓸 수 있는지 구분하기 위함이다.
  기록은 `docs/review-workstream/11-human-review-round1.md`. 테스트 442개 통과(50개 추가).

- **[2026-08-19] 영양성분 붙이기 — 완료, 사용자 검수 대기.**
  다른 세션(`kurly-product-notice-ocr`)이 만든 `product_nutrition` 표를 **읽어서** 당류·단백질·
  지방·탄수화물·나트륨·열량을 상품 사실에 붙였다(대상 103건 중 **81건**). 매핑을 다시 하지 않고
  그 세션 코드도 건드리지 않는다. 수치 기준은 100g/100ml 로 상품 가격 축과 같다.
  **핵심 발견: 상품명의 `무가당` 표기를 그대로 믿으면 양쪽으로 틀린다.** `무가당` 은 설탕을 넣지
  않았다는 뜻이라 유당이 남아 당류가 100g당 1.67g~9.0g 으로 5배 벌어진다. 표기로 거르면 13건만
  나오고 실제 수치로 거르면 46건이 나온다. 그래서 표기(`당`)와 수치(`당류`)를 따로 저장하고
  거를 때는 수치를 쓴다. 저당류 기준은 식약처 표시기준(고체 100g당 5g 미만 / 액체 100mL당
  2.5g 미만)을 `config` 한곳에 두었다 — **현행 고시와 한 번 대조 필요.**
  검사: 아트워터 정합성 81건 전부 통과, 지방 이상치 1건(덴마크 그릭요거트 → 지방 39g,
  매핑 오류 의심)을 검수 대상에 올렸다. 사람 검수는 10건에서 **11건**이 됐다.
  기록은 `docs/review-workstream/10-nutrition-join.md`. 테스트 391개 통과(20개 추가).

- **[2026-08-19] 상품 사실 뽑기(층 1) — 완료, 사용자 검수 대기.**
  리뷰가 아니라 상품 데이터에서 규칙으로만 상품의 사실을 뽑았다. 그릭요거트 상품 136건 중
  **여러 종 중 하나를 고르는 33건은 PoC 대상에서 뺐다** — 어느 선택지를 샀는지가 리뷰에 남지 않아
  리뷰를 상품에 붙일 수 없다(라벨링 규칙 G07 과 같은 이유). 남은 **103건**에서 맛 유형
  (플레인 60·특정맛 43, 미판정 0), 당·지방·원료·제형, 용량, 100단위 가격, 알레르기(함유와
  혼입 가능을 분리)를 뽑았다. 언어 모델을 쓰지 않는다 — 후보를 걸러 내는 값이라 틀리면 안 되기
  때문이다. 못 읽은 값은 지어내지 않고 **10건에 사람 검수 표시**를 달았다.
  정본 코드는 `../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/products/`, 검수용 표는
  `../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/products/product-facts.csv`(공개 저장소에서 제외된 경로).
  기록은 `docs/review-workstream/09-product-facts-layer1.md`. 테스트 366개 통과(79개 추가).
  이후 10단계에서 영양성분을 붙였다 — 바로 위 항목 참고.

- **[2026-08-18~19] 리뷰 → 의견 단위 → 속성 목록·라벨링 가이드 — 완료.**
  속성 목록을 **1.0 으로 확정**했다. 정본은 `../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/reviews/taxonomy.yaml`
  (속성 23개 · 4층 구조 · 규칙 18개)과 같은 폴더의 `ANNOTATION_GUIDE.md`.
  리뷰 300건을 직접 읽어 의견 단위 776개를 만들었고 근거 문장은 전부 원문과 코드로 대조했다.
  2차 검증에서 `기타` 비율 2.0% 로 목록 충분성을 확인했고, 반복된 담백함을 `mildness` 축으로 올렸다.
  단계별 기록은 `docs/review-workstream/`(00-overview → 08). 테스트 287개 통과.
  **남은 일 네 가지는 `docs/review-workstream/08-taxonomy-v10-final.md` §6 에 정리했다.**
  그중 첫째인 **층 1(상품 사실) 모듈은 2026-08-19 에 만들었다** — 바로 위 항목 참고.
  남은 셋은 3차 표본으로 담백함·깔끔함이 같은 축인지 확인, 전량 언어 모델 배치 추출(이 워크스트림
  밖), 식약처 조인(다른 세션)이다.
- **식약처 조인은 다른 세션(`kurly-product-notice-ocr`)이 담당한다.** `crawler/oish_crawler/mfds/`와
  `crawler/data/mfds/`(K-FIND CSV, inbox에서 이동)는 그 세션 소유. 이 세션은 건드리지 않는다.

- **[병행 트랙, 2026-08-18 오후] 팀 공유용 설계안 `docs/architecture/curator-team-design-v1.md` 작성.**
  컨셉 가이드 기준으로 전체 구조 → 작동 방식(대화 한 턴 예시) → 데이터 정제 순. 리뷰 워크스트림의
  속성 22개 초안과 품목보고번호 165건 확정 상태를 반영했다. PoC 실행 계획서 초안
  `docs/architecture/chatbot-poc-execution-plan-v0.1.md`도 함께 두었다(팀 설계안 확정 후 갱신).
  사용자 검토 대기. 홈 디렉토리 사본(`~/curator-team-design-v1.md`, `~/chatbot-poc-execution-plan-v0.1.md`)은
  Desktop 접근이 잠시 막혔을 때 만든 것으로 wiki가 정본이다.
- **[병행 트랙, 2026-08-18] 수집 이후 리뷰 속성 파이프라인·서빙 구조 설계 v3 권고안 완성.**
  `docs/architecture/kurly-personal-food-curator-design-v3-review-pipeline.md`가 정본. 핵심: LDA 제외,
  LLM opinion-unit 추출→KURE 임베딩 클러스터→사람 taxonomy 확정→LLM Batch 구조화 추출(evidence
  substring 검증)→Wilson/베이지안 집계; 저장은 `product_aspect`(필터·정렬)+`evidence`(인용) 이중
  구조; 영양·원재료·알레르겐은 정형 쿼리만; 대화는 고정 워크플로. **다음 작업은 사용자와 함께**
  §7의 5개 결정(taxonomy, 추출 모델, FTS·임베딩, gold 라벨러, 증류 여부)을 내리고 W1(필터·gold
  샘플·100건 파일럿)에 착수한다. 리뷰 파이프라인은 품목보고번호 OCR·식약처 조인과 병행하며
  facts 확보를 전제로 한다.
- **리뷰 데이터 품질 이슈(크롤러 담당에 전달 필요)**: `greek_yogurt_text_reviews.contents`에
  리뷰 본문 대신 프로필 문자열("40대", "40대/건성/웜톤/건조함" 등)이 들어간 행이 약 1,000건
  있다(2026-08-18 read-only 확인). 파싱 로직 점검 전까지는 `^\d0대(/.*)?$` 패턴으로 필터한다.
  리뷰 길이 중앙값 24자·p75 43자, 상품별 본문 리뷰 중앙값 144건.
- **품목보고번호 추출과 식약처 K-FIND 매핑을 2026-08-19에 완료했다.** 상품 245개 중 비식품
  41개를 제외한 204개에서 **179개(87.7%)의 품목보고번호를 확정**했고 검수 대기는 0건이다.
  작업 범위인 `greek_yogurt_products` 136개(리뷰 32,851건) 기준으로 **91개·리뷰 18,621건
  (56.7%)이 영양성분까지 연결**됐다. 실행 코드는 `../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/reportno/`
  와 `.../mfds/`, 결과는 각각 `output/reportno/REPORT.md`·`output/mfds/REPORT.md`에 있다.
- **남은 최대 덩어리는 `not_in_kfind` 19개·리뷰 7,549건이다.** 번호는 맞는데 이 데이터셋에
  제품이 없다. 근접 진단(편집거리 1)이 그것을 뒷받침한다 — 이웃 번호가 전부 명백히 다른
  제품이다. `통합식품영양성분정보`는 영양성분이 등록된 제품만 담긴 DB(30만 건)이지 품목보고
  원부가 아니다. **식약처 C005나 식품안전나라 API가 있어야 붙고, 원재료도 거기서 온다.**
- **작업 범위를 `greek_yogurt_products` 136개로 한정했다.** 검색에 딸려온 냉동 블루베리·무화과·
  꿀·미니토스트 등은 제외하되 삭제하지 않고 `out_of_scope`로 사유와 함께 기록한다. 사용자가
  아이스크림류 3건과 스낵 묶음 1건을 추가로 범위 밖으로 판정했다.
- 유형별 전체 정리는 `docs/research/2026-08-18-kurly-mfds-mapping-scope.md`가 정본이다.
- 기준 상품 `5035209`는 `품목보고번호 2009047601180`으로 정확히 추출됐고 이미지 없이 도는
  회귀 픽스처로 고정했다. 컬리 `goods` ID는 유통사 내부 키이며 식약처 조인 키가 아니다.
- **라벨 표기가 하나가 아니다.** 실물에서 `품목보고번호`·`품목제조번호`·`품목제조보고번호`·
  띄어쓰기형을 모두 확인했고 수입품은 표기가 아예 없다. 자릿수도 12·13·14가 섞여 있으며
  **14자리가 가장 흔하다**(84건 / 12자리 38 / 13자리 43). 자릿수로 값을 보정하지 않는다.
- **옵션(택1) 상품 21개는 맛마다 품목보고번호가 다르다.** 한 라벨에 `F1: ... / F2: ...`로
  병기하는 경우도 있다. `report_no_candidates`에 전부 보존했으므로 식약처 조회는 그 배열
  전체를 대상으로 해야 한다.
- **수집 원칙에 예외를 하나 두었다.** `상품·리뷰 이미지와 영상을 수집하지 않는다`에 대해
  법정 표시사항 이미지 한정 예외를 명시했다. 목적·보관범위·출력금지·삭제조건은
  `docs/architecture/chatbot-data-collection-license-cleaning-plan.md` §4.1과
  `state/DECISIONS.md`(2026-08-18)에 기록했다. 리뷰 이미지·영상은 여전히 수집하지 않는다.
- 목표 조인 구조는 `Kurly product_id → PDP 표시사항 이미지 → 품목보고번호 → 식약처 C005/K-FIND/C002`
  이다. 품목보고번호 추출 후 식약처가 돌려준 제품명·제조사·식품유형·용량을 다시 대조해야 하며,
  OCR 성공과 식약처 매칭 성공은 별도 상태로 기록한다.
- 첫 PoC 상품군은 아직 확정하지 않았다. 숙성 치즈를 컬리 차별성 기준 후보, 플레인·그릭요거트를
  기술 구현 기준 후보로 두고 김치·올리브오일·닭가슴살·그래놀라까지 최대 30개 PDP의 카테고리
  센서스를 수행한다. 실제 상품 수·리뷰 밀도·facts 완성도·옵션 조인·반복 정성 속성이 데이터
  Gate를 통과한 뒤 한 상품군만 채택한다.
- 2026-08-18 탐색 수집에서는 `그릭요거트` 검색의 렌더링된 3개 목록 페이지에서 원본 상품 245개와
  리뷰 47,484개를 확보했다. 분석용 뷰는 카테고리·상품명 필터 후 상품 136개, 리뷰 32,851개,
  본문 보유 리뷰 27,147개다. 이는 탐색용 결과이며 최종 카테고리·권리 Gate 통과를 뜻하지 않는다.
- 프로젝트 데이터는 출처와 관계없이 비상업 교육 PoC 내부에서만 저장·정제·번역·임베딩·RAG·평가에
  사용하며, 원본·가공본·인덱스·파생 label을 외부 공개·재배포하지 않는다. 범위가 바뀌면 권리
  판정을 처음부터 다시 한다.
- 데이터 하드 Gate: 명시적으로 허용된 Green 또는 공식 연구 배포·내부 비상업 최소 사용·비공개
  통제가 기록된 Yellow 승인과 안정적 상품 ID 조인은 공통 필수다. 외부 corpus는 20개 이상 상품에
  정제 후 리뷰 각 20건 이상, 상품 facts 완성도는 80% 이상을 시작 기준으로 둔다.
- 컬리는 2026-08-14 기준 `User-agent: * / Allow: /`와 상품 sitemap을 공개하며 상품 URL을 명시적으로
  제공한다. 이를 접근 제한이 전면적이지 않다는 근거로 쓰되 라이선스로 표현하지 않는다. 현재 약관
  전문 수동 검토와 리뷰 endpoint의 host·robots·인증 여부가 끝나야 20~30개 상품 파일럿을 시작한다.
- 직접 수집은 정직한 전용 User-Agent, 단일 동시성, 2~5초 지연, cache와 403·429·CAPTCHA 즉시 중단
  규칙을 적용한다. Chrome 위장, `undetected-chromedriver`, 프록시·IP 순환과 접근통제 우회는 금지한다.
- `기업교육 PoC에 바로 쓸 명시 라이선스 Green 식품 리뷰 corpus가 없다`는 기존 리서치 결론은
  유지한다. 다만 라이선스 부재를 자동 Red로 보던 판정을 수정해, 현재의 내부 비상업 범위에서
  통제 가능한 공식 연구 corpus는 Yellow로 별도 승인한다.
- Amazon Reviews 2023은 명시 라이선스와 원 UGC 권리를 보장받은 데이터는 아니지만, 연구 목적 공식
  배포와 비상업 학위논문 사용에 관한 연구팀 답변을 근거로 **내부 연구 PoC용 Yellow 대안**으로
  유지한다. 컬리 파일럿 Gate를 통과하지 못할 때 Grocery subset audit으로 전환한다.
- 방글라데시 이커머스 식품 데이터 7,947건·69상품은 Amazon audit 실패 시 검토할 2순위 Yellow
  후보로 둔다. Mendeley의 CC BY 표기와 Daraz/Pickaboo UGC 권리는 분리해 기록한다.
- 뷰티 주 corpus 후보는 Sephora 상품·스킨케어 리뷰지만 Kaggle의 CC BY 표기와 제3자 scrape
  원문의 권리는 분리해 검토한다.
- USDA·Open Food Facts·K-FIND는 상품 hard facts 후보이며 상품별 리뷰는 제공하지 않는다.
- AI Hub 속성기반 감정분석 데이터는 한국어 리뷰 속성 추출의 gold/eval 보조 후보이지 상품별
  RAG corpus가 아니다.
- Green 또는 Yellow 승인을 통과한 해외 corpus만 일부 번역하고, 자동 번역과 사람 검수 gold의 속성·polarity·
  숫자 보존 및 최종 선택 결과를 비교한다.
- 해외 리뷰 검색은 영어 원문을 정본으로 두고 `한국어 query의 다국어 직접 검색`과 `영어 번역·동의어
  확장 검색`을 병렬 수행하는 Dual Retrieval을 기본안으로 둔다. 선택된 근거만 한국어로 번역하며,
  Direct multilingual·Query translation·Dual·선별 Full translation을 gold query로 비교한다.
- Amazon 원문을 LLM으로 번역·요약해 파생 label만 남기는 방식도 upstream 이용권한을 자동 해결하지
  않는다는 판단은 유지한다. 번역본과 파생 label도 Amazon 원문 출처와 Yellow 사용 결정을 추적하고
  내부에서만 사용한다.
- 일본 NII Rakuten·Diet Review·Minhyo는 규모와 상품 연결성은 좋지만 공식적으로 대학·공공연구기관의
  학술연구용이며 민간기업은 제외되어 현재 프로젝트 후보에서 내린다.

## Relevant wiki

- `docs/architecture/kurly-personal-food-curator-design-v3-review-pipeline.md` — **리뷰 속성
  파이프라인·서빙 구조 권고안(사용자와 확정 예정).** 원문 리서치는
  `docs/research/2026-08-18-review-pipeline-{A,B,C}-*.md`
- `docs/product/kurly-poc-category-selection-plan.md` — **첫 상품군 선정 정본.** 후보 6개의 고객
  문제·비교 정보·위험과 카테고리 센서스·하드 Gate·최종 결정표
- `docs/research/2026-08-18-kurly-greek-yogurt-crawl-handoff.md` — **그릭요거트 수집 실행 인수인계.**
  실제 수집 수치, DuckDB 구조·뷰, 산출물 경로, 재현 방법과 Claude 후속 작업
- `docs/architecture/chatbot-data-collection-license-cleaning-plan.md` — **노션·팀 공유용 산출물.**
  데이터 수집 계획, 라이선스 점검, 정제·번역·gold·RAG 반입 기준
- `docs/research/2026-08-14-data-first-dataset-feasibility.md` — **현재 선행 Gate 정본.** 후보
  비교, 권리·조인·밀도 하드 Gate, 카테고리 선정 점수, 번역·gold 절차
- `docs/research/2026-08-14-food-product-review-data-feasibility.md` — **리뷰 데이터 후속 Gate 정본.**
  국내·해외 후보 audit, 방글라데시 식품 리뷰 조건부 활용범위, 동일상품 동의 수집 권고
- `docs/research/2026-08-14-food-review-multi-agent-synthesis.md` — **식품 리뷰 최신 정본.** 독립
  리서치 3건의 합의·충돌, 일본 NII·Amazon 2018 재검증, 폐기 주장과 최종 실행안
- `docs/product/kurly-personal-food-curator.md` — 데이터 Gate 전 잠정 제품 기획. 요거트·운동
  페르소나 포함 내용은 재확정 예정
- `docs/architecture/kurly-personal-food-curator-design-v2.md` — 데이터 Gate 전 잠정 설계.
  Hybrid Evidence RAG 구조는 보존하되 P1 카테고리·schema는 재작성 예정
- `docs/research/2026-08-13-replanning-03-data-feasibility-claude.md` — 기존 공개 데이터·라이선스
  조사 원문
- `docs/research/2026-08-13-replanning-03-data-feasibility-gemini.md` — 기존 데이터 타당성 조사 원문

## Completed

- 2026-08-19: 사람 검수를 붙여 품목보고번호를 179개(87.7%)까지 확정하고, 식약처
  `통합식품영양성분정보`(306,293행)와 정확 조인해 `product_mfds_map`·`product_nutrition`을
  만들었다. 작업 범위 136개 중 91개·리뷰 18,621건이 영양성분까지 연결됐다. 검수 과정에서
  코드 결함 2건을 찾아 고쳤다 — 블라인드 crop 결과를 무조건 버리던 규칙과, 두 곳에 걸쳐
  인쇄된 번호의 잘린 조각을 별개 값으로 세어 단일 상품을 다품목으로 오분류하던 문제다.
  사람 판정의 가치도 실증됐다. `1000133988`을 Claude가 `2014026208925`로 읽었으나 실제는
  `2014026208976`이었고, 둘 다 같은 제조사의 실재 번호(가당 400g / 무가당 300g)라 자동
  확정했다면 엉뚱한 영양성분이 붙었을 것이다. 매칭은 정확 일치만 인정하고 상품명 유사도는
  검증 신호로만 쓴다(이름 매칭 실측 정확도 44%, 식품중량은 소매 포장 중량이 아니라 하드필터
  불가). 근접 키는 진단으로만 남기고 자동 채택하지 않는다. 테스트 263개 통과.

- 2026-08-18: 상품 245개의 PDP 표시사항 이미지에서 품목보고번호를 추출하는 파이프라인
  (`../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/reportno/`)을 구현하고 전수 실행했다. PDP가 SSR이라
  Playwright 없이 `__NEXT_DATA__` 파싱으로 충분하고, 표시사항 이미지가 `noticeImages`·
  `legacyPiImages` 전용 필드에 있어 썸네일·연출컷 배제가 휴리스틱이 아니라 필드 타입으로
  해결된다는 것을 확인했다. 고정 좌표를 쓰지 않고 키워드 bbox를 찾은 뒤 그 주변만 확대해
  재판독하는 2단계 방식이며, OCR 엔진은 Apple Vision(revision 3 고정, 재현성 확보)이다.
  204개 대상 중 165개 확정(80.9%), 오추출 0건, 검수 대기 4건. 눈으로 검수하는 과정에서
  옆 칸 주소 숫자가 번호에 섞여 들어가는 버그를 포함해 실제 결함 3건을 찾아 고쳤고,
  자릿수 정책을 실측(14자리가 최다)으로 재보정했다. 단위 테스트 106개와 이미지 없이 도는
  회귀 픽스처를 함께 만들었다. 수집은 정직한 전용 UA·단일 동시성·2~5초 지연·캐시·403/429
  즉시 중단 규칙을 지켰고, 최종 실행은 캐시만으로 네트워크 요청 0건에 재현했다.

- 2026-08-18: 사용자 질문(리뷰 속성 추출은 LDA 말고 뭘 쓰나, 감성 모델 vs 별도 DB, 영양·원재료
  RAG 여부, 전체 대화·추천 설계)에 답하기 위해 리서치 에이전트 3건(속성 추출·ABSA / 저장·서빙·
  대화형 추천 / 한국어 NLP 툴링)을 실행하고 원문을 wiki에 반입했다. 실제 DuckDB를 read-only로
  관찰(리뷰 길이·상품별 분포·프로필 문자열 오염)해 설계 v3 권고안을 작성했다. 사용자 문답으로
  전제 4건(용도=인용+필터, 추출 방식 선호 없음, 예산 API 수만 원+Colab, facts=식약처 조인)을
  확인했고, 그 외 기술 선택은 아직 권고 상태다.
- 2026-08-18: 컬리 상품 `5035209`의 공개 PDP와 상세 라벨 이미지를 확인해
  `품목보고번호 2009047601180`을 식약처 연결 후보 키로 식별했다. PDP HTML에는 영양성분·제품명·
  식품유형·제조사·원재료가 `상품설명 및 상품이미지 참조`로만 노출되므로, 표시사항 이미지에서
  품목보고번호를 최소 OCR한 뒤 공식 데이터로 나머지 facts를 조회하는 방식을 채택했다. 식약처
  sample C005/C002 조회는 주간 일시 장애 `ERROR-503`으로 응답해 실제 레코드 일치 검증은 미완료다.
- 2026-08-18: `scrapy-playwright`의 Chromium 브라우저로 컬리 그릭요거트 검색 결과의 렌더링된
  목록·상품 상세·리뷰 페이지를 순회했다. 245개 원본 상품·47,484개 리뷰를 DuckDB에 저장하고,
  카테고리·상품명 기준 분석 뷰(136개 상품·32,851개 리뷰·본문 27,147개)를 생성했다. 중복 리뷰
  키와 고아 리뷰는 없었고 이미지 URL·작성자 식별정보는 수집하지 않았다. 실행 세부사항은
  `docs/research/2026-08-18-kurly-greek-yogurt-crawl-handoff.md`에 기록했다.

- 2026-08-14: 컬리·오아시스·Instacart·BuyWholeFoodsOnline의 robots와 컬리 상품 sitemap을 실제로
  확인했다. 컬리는 일반 bot의 상품 경로를 허용하고 sitemap에 상품 URL을 공개하지만 robots는
  라이선스가 아니라는 RFC 9309 경계를 반영했다. 컬리 직접 수집을 1순위 Yellow 파일럿으로 올리고,
  약관·리뷰 endpoint 추가 Gate, 최소 수집, 정직한 crawler, 우회 금지, 출력 제한과 판례 기반
  Crawl Compliance Bundle을 데이터 계획에 추가했다.
- 2026-08-14: Amazon 영어 리뷰의 한국어 활용 방식을 `전체 선번역`이 아니라 `영어 원문 정본 +
  한국어 직접 검색 + 영어 query 번역·확장 + 결과 fusion·reranking + 선택 근거 후단 번역`으로
  확정했다. 자연스러운 번역문과 검색용 canonical aspect, 영어 evidence span을 분리하고 네 검색
  실험군과 Recall·순위·의미보존·token·검수시간 지표를 데이터 계획에 추가했다.
- 2026-08-14: 모든 데이터를 비상업 교육 프로젝트 내부에서만 사용하고 외부 공개·재배포하지 않는다는
  공통 전제를 확정했다. 라이선스 부재를 자동 Red로 보던 정책을 Green/Yellow/Red 위험 기반 판정으로
  수정하고, Amazon Reviews 2023을 연구 목적 배포와 비상업 학위논문 관련 연구팀 답변에 근거한
  내부 PoC용 Yellow 후보로 승인했다. 데이터 수집·라이선스·정제 계획에 허용 처리, 금지 공개,
  인용·통제·삭제·범위 변경 조건을 반영했다.
- 2026-08-14: inbox의 식품 리뷰 Deep Research 3건을 원문 보존·교차검증했다. Amazon 2018,
  Rakuten, DietCafe, Minhyo, JD, Flipkart 신규 후보를 소화했으나 Green 리뷰 corpus는 추가되지
  않았다. NII 공식 대상·약관과 UCSD Amazon 공식 권리 문구를 재검증하고, Amazon 원문을 LLM
  파생 label로 바꾸면 권리 문제가 해결된다는 주장을 폐기했다.
- 2026-08-14: 다른 리서치 에이전트들이 기존 후보를 반복하지 않고 신규 국내·해외 식품 상품 리뷰를
  독립 검증하도록 Deep Research 프롬프트를 작성했다. 실제 파일 100~200건 audit, 상품별 밀도,
  K-FIND 조인, 파일 라이선스와 원 UGC 권리 분리, 대안 수집경로·PoC 3안을 동일 출력계약으로 요구한다.
- 2026-08-14: 국내·해외 식품 상품 리뷰 후보를 다시 조사했다. 방글라데시 이커머스 원파일에서
  식품 7개 category 7,947건·69상품을 확인하고 리뷰 길이·상품당 밀도·문자권을 audit했다. 외부
  리뷰와 K-FIND 상품 facts의 오조인을 금지하고, 외부 기술 proxy와 동일상품 동의 수집 리뷰를
  분리하는 실행안을 확정했다.
- 2026-08-14: 세션의 탐색 과정은 제외하고 팀이 실행할 수 있는 데이터 수집 계획·라이선스
  Source Register·카테고리 Gate·정제·번역·gold·RAG 반입 기준을 노션 공유용 독립 문서로 작성했다.
- 2026-08-14: Amazon Reviews 2023 Grocery 실제 공식 메타데이터·리뷰 파일 접근과 샘플 schema를
  확인했다. 60.32만 상품·1,430만 리뷰와 `parent_asin` 조인을 확인했으나 공식 라이선스 부재로
  채택은 보류했다.
- 2026-08-14: Sephora, USDA, Open Food Facts, K-FIND, AI Hub, HoloSelecta, PRDECT-ID, B2W,
  Olist, UCI Recipe Reviews를 규모·필드·조인·권리·컬리 적합성으로 비교했다.
- 2026-08-14: 데이터 하드 Gate와 100점 카테고리 점수표, 해외 리뷰 부분 번역과 사람 검수 gold
  구축 절차를 문서화했다.
- 2026-08-14: 기존 제품 기획과 설계의 요거트·운동 페르소나를 데이터 Gate 전 잠정안으로 표시했다.

## Next

### Food Concept 매핑 — 다음 단위

1. 사람 확정 골드 646건을 자동 회귀 테스트로 고정해 매퍼 변경마다 Concept ID·source path·Attribute
   646/646 일치를 검사한다.
2. 다음 범위는 돼지고기·소고기 부위처럼 레시피 대체 가능성을 좌우하는 `culinary cut` 계약을 도입하고,
   Recipe Ingredient 요구사항과 Product–Food Attribute를 연결하는 일이다.
3. `multi_raw_mix/REVIEW` 26건은 표시 원재료를 확보해 Product–Food component link 골드셋을 만든다
   (후속 예정; 현재는 아직 생성하지 않음).
4. 확정 Food Concept과 정규화 Attribute를 레시피·보관·폐기·K-FIND 영양 Observation에 연결한다.

### 품목보고번호 OCR · K-FIND 매핑 — 완료 (2026-08-19)

추출·사람 검수·매핑을 모두 마쳤다. 결과는
`../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/reportno/REPORT.md` 와 `.../output/mfds/REPORT.md`.
남은 것은 데이터 소스를 늘리는 일뿐이다(아래 `식약처 데이터 확장`).

### 리뷰 속성 파이프라인 — 사용자와 함께 진행 (병행 트랙)

1. v3 §7의 결정 5건을 사용자와 확인한다: taxonomy 초안 축, 추출 모델(Haiku 4.5 vs Sonnet 5 —
   gold A/B로 결정), FTS(pg_bigm vs PGroonga)·임베딩(KURE-v1 로컬 vs API), gold 라벨러 2인,
   증류(소형 분류기) 포함 여부. Sonnet 5 가격 표기 충돌($2/$10 vs $3/$15)은 공식 페이지로 재확인.
2. W1: DuckDB read-only → 규칙·dedup 필터(프로필 문자열 제거 포함) 통계, 층화 샘플 300건 gold
   가이드, 100건 opinion-unit 추출 파일럿으로 토큰·비용·evidence substring 검증률 실측.
   코드는 `KDT-2-AI-Integrated-Project-Team5-AI` 안에 두되 crawler 코드·DB를 수정하지 않는다.
3. W1–2: 2k 샘플 추출 → KURE-v1 임베딩 → HDBSCAN(+BERTopic 교차) → taxonomy 확정(사용자와).
4. 이후 W2–6은 v3 §6 주차 계획을 따른다. facts(식약처 조인)가 늦어지면 리뷰 트랙은
   `product_aspect`·`evidence` 구축까지만 진행하고 큐레이터 연동은 facts 확보 후로 미룬다.

### 식약처 데이터 확장 — 다음 단위

K-FIND(`통합식품영양성분정보`) 조인은 끝났다. 막힌 곳은 데이터 소스다.

1. **식약처 품목제조보고 원부(C005) 또는 식품안전나라 API를 확보한다.** `not_in_kfind`
   19개·리뷰 7,549건이 여기서 붙는다.
2. **원재료 정보(C002)를 확보한다.** 현재 파일에는 영양성분만 있고 원재료가 없다.
3. 다중옵션 14개(리뷰 3,428건)는 리뷰 재수집으로 되살릴 수 있다. 리뷰 카드에 옵션명이
   렌더링되고 `dealProductName`과 정확히 일치해 `dealProductNo` 환산이 결정론적이다.
   스파이더 수정 30분 + 재수집 15분이면 되지만 실제 이득은 8개·1,819건이라 우선순위는 낮다.
3. 공식 데이터 미존재·버전 불일치 상품에 한해서만 전체 라벨 OCR을 fallback으로 검토한다.
4. 그 뒤 상품별 리뷰 분포·상품 경험 리뷰 비율과 산미·단맛·질감·영양·가격 차별화 후보를 분석한다.
5. 결과를 바탕으로 첫 상품 카테고리와 퍼스널 큐레이터 schema를 확정한다.

## Open questions

- 컬리 현재 이용약관에 자동 수집·복제·AI 분석을 명시적으로 제한하는 조항이 있는가?
- 컬리 리뷰 endpoint는 `www.kurly.com`과 같은 host인가, 별도 API host인가?
- 리뷰는 로그인·cookie·서명 token 없이 일반 공개 요청으로 가져올 수 있는가?
- 상품 20~30개·리뷰 400~1,500건의 제한된 수집으로 필요한 맛·향·식감 속성을 확보할 수 있는가?
- 상품정보 중 공식 표시 사실과 MD의 창작적 서술을 기술적으로 분리할 수 있는가?
- K-FIND에서 한국 가공식품 상품 수·식별키·원재료·영양 필드의 실제 완성도는 얼마인가?
- ~~상세 이미지 파일럿에서 품목보고번호의 존재율·OCR 정확도·라벨 배치 다양성은?~~ **해소.**
  204개 전수 기준 존재율 약 83%(라벨에 아예 없는 상품 35건), 확정 165건에서 오추출 0건,
  표기는 `품목보고번호`/`품목제조번호`/`품목제조보고번호`/띄어쓰기형 4종이 실재한다.
- ~~여러 번호가 한 PDP에 공존하는가?~~ **공존한다.** 옵션(택1) 상품 21개는 맛마다 번호가
  다르고, 한 라벨에 `F1:`/`F2:`로 두 번호를 병기하는 사례도 확인했다. 다만 **패키지 리뉴얼 후
  번호가 유지되는지는 여전히 미확인**이다(시계열 데이터가 없다).
- `2009047601180`이 C005·K-FIND·C002에서 동일 제품으로 확인되는가?
- 컬리 파일럿이 실패할 때 Amazon, Bangladesh, 동의 수집, facts-only 중 어느 대안으로 전환할 것인가?
