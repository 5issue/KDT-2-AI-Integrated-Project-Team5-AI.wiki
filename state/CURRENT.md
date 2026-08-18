# Current Work

## Current goal

**컬리 퍼스널 큐레이터 PoC의 상품 카테고리보다, 합법적이고 충분한 상품·리뷰 데이터를 먼저
확정한다.**

요거트와 운동·식단 관리형 페르소나는 구현 전제에서 내리고 이전 제품 가설로 보존한다. 상품
facts와 실제 상품별 리뷰를 안정적으로 연결할 수 있는 데이터셋을 먼저 고른 뒤, 해당 데이터에서
상품 수·리뷰 밀도·정성 속성이 가장 좋은 세부 카테고리로 제품 기획과 설계를 다시 좁힌다.

## Repository

`../oish-repo` — `https://github.com/openLeeWorld/KDT-2-AI-Integrated-Project-Team5-AI`.
환경 세팅 완료(uv/Python 3.11/pre-commit). `crawler/`에 Scrapy·Playwright 브라우저 수집
PoC와 DuckDB 파이프라인이 구현되어 있으며, 그릭요거트 탐색 수집을 2026-08-18에 실행했다.

## Current branch

main. Wiki 조사·기획과 crawler PoC 실행을 수행했다. 팀 Repo의 crawler·의존성 변경과
수집 산출물은 아직 Git 커밋·원격 push 전이다.

## Working on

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
- **현재 최우선 구현 단위는 리뷰 분석이 아니라 상품별 `품목보고번호` 수집이다.** 기존 리뷰
  수집 결과의 `product_id`·`product_url`을 입력으로 받아, 각 PDP의 법정 표시사항 이미지에서
  `품목보고번호` 또는 `품목제조보고번호` 주변만 OCR한다. 영양표·원재료 전체 OCR과 식약처 API
  조인은 이번 단위에서 제외한다.
- 기준 상품 `https://www.kurly.com/goods/5035209`의 상세 라벨 이미지에서
  `품목보고번호 2009047601180`을 사람이 확인했다. 이 값은 OCR 파이프라인의 첫 회귀 테스트
  정답으로 사용한다. 컬리 `goods` ID `5035209`는 유통사 내부 키이며 식약처 조인 키가 아니다.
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

### Claude가 먼저 수행할 작업 — 품목보고번호 최소 OCR

1. 작업 전에 `oish-wiki/AGENTS.md`, 이 파일, `oish-repo/AGENTS.md`,
   `docs/research/2026-08-18-kurly-greek-yogurt-crawl-handoff.md`, `oish-repo/crawler/README.md`를 읽고
   양쪽 repository의 `git status`를 확인한다. 기존 사용자 변경을 덮어쓰거나 정리하지 않는다.
2. 기존 DuckDB `products`에서 `product_id`, `name`, `source_url`을 read-only로 읽는다. 기존 리뷰
   수집 로직·DB를 초기화하거나 전체 크롤링을 다시 시작하지 않는다.
3. 상품별 PDP에서 상세 이미지 후보를 확보하고, 법정 표시사항 이미지로 보이는 후보에서
   `품목보고번호`·`품목제조보고번호` 텍스트 위치를 먼저 찾는다. 상품마다 라벨 위치가 다르므로
   고정 좌표 crop만 사용하지 않는다.
4. 키워드 주변 ROI만 고해상도 OCR하고 숫자를 정규화한다. 기본 패턴은
   `품목\s*(?:제조\s*)?보고\s*번호\s*[:：-]?\s*([0-9\s-]{8,20})`로 시작하되, 보이지 않는 숫자를
   추측하거나 길이를 맞추기 위해 보충하지 않는다.
5. `5035209 → 2009047601180`을 회귀 테스트로 만든다. 컬리 상품 ID, 전화번호, 사업자등록번호,
   바코드를 품목보고번호로 오인하지 않는 실패 테스트도 둔다.
6. 최소 출력 필드는 `kurly_product_id`, `product_name`, `product_url`, `mfds_report_no`,
   `raw_ocr_text`, `source_image_url`, `crop_image_path`, `ocr_confidence`, `extraction_status`,
   `failure_reason`, `human_verified`, `collected_at`이다. 원본 이미지 URL과 ROI crop을 provenance로
   보존한다.
7. 상태는 최소 `extracted`, `review_required`, `label_image_not_found`, `report_no_not_found`,
   `image_unreadable`, `page_access_failed`, `not_applicable`, `manual_reviewed`로 구분한다. 실패 행도
   삭제하지 않는다.
8. 기준 상품 통과 후 무작위 10개만 파일럿하고 성공률·오탐률·사람 검수 비율·상품당 처리시간을
   보고한다. 이 Gate를 보기 전 전체 136개로 확장하지 않는다.
9. 이번 작업에서는 영양성분·원재료 전체 OCR, LLM 보정, 상품명 fuzzy join, 식약처 API 본조회를
   구현하지 않는다. 다만 다음 단계가 연결될 수 있도록 `match_status=pending_mfds_validation`을
   기록할 수 있다.
10. 직접 수집은 정직한 User-Agent·낮은 동시성·2~5초 지연·cache를 유지하고, 403·429·CAPTCHA가
    나오면 즉시 중단한다. 로그인·봇 탐지·접근통제를 우회하지 않는다.

### 리뷰 속성 파이프라인 — 사용자와 함께 진행 (병행 트랙)

1. v3 §7의 결정 5건을 사용자와 확인한다: taxonomy 초안 축, 추출 모델(Haiku 4.5 vs Sonnet 5 —
   gold A/B로 결정), FTS(pg_bigm vs PGroonga)·임베딩(KURE-v1 로컬 vs API), gold 라벨러 2인,
   증류(소형 분류기) 포함 여부. Sonnet 5 가격 표기 충돌($2/$10 vs $3/$15)은 공식 페이지로 재확인.
2. W1: DuckDB read-only → 규칙·dedup 필터(프로필 문자열 제거 포함) 통계, 층화 샘플 300건 gold
   가이드, 100건 opinion-unit 추출 파일럿으로 토큰·비용·evidence substring 검증률 실측.
   코드는 `oish-repo` 안에 두되 crawler 코드·DB를 수정하지 않는다.
3. W1–2: 2k 샘플 추출 → KURE-v1 임베딩 → HDBSCAN(+BERTopic 교차) → taxonomy 확정(사용자와).
4. 이후 W2–6은 v3 §6 주차 계획을 따른다. facts(식약처 조인)가 늦어지면 리뷰 트랙은
   `product_aspect`·`evidence` 구축까지만 진행하고 큐레이터 연동은 facts 확보 후로 미룬다.

### 품목보고번호 파일럿 다음 순서

1. 식약처 C005에서 품목보고번호의 제품명·제조사·바코드를 확인하고 컬리 라벨과 교차검증한다.
2. 검증된 번호만 K-FIND 영양성분과 C002 원재료 데이터에 연결한다.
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
- 상세 이미지 10개 파일럿에서 품목보고번호의 존재율·OCR 정확도·라벨 배치 다양성은 어느 정도인가?
- 동일 상품의 패키지 리뉴얼 뒤 품목보고번호가 유지되는가, 여러 번호가 한 PDP에 공존하는가?
- `2009047601180`이 C005·K-FIND·C002에서 동일 제품으로 확인되는가?
- 컬리 파일럿이 실패할 때 Amazon, Bangladesh, 동의 수집, facts-only 중 어느 대안으로 전환할 것인가?
