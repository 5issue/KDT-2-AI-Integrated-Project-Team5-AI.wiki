> **출처·상태**: 리서치 에이전트(Claude, 2026-08-18) 생성 원문. 사용자가 작성·검토한 문서가 아니며, 종합·판단은 [`../architecture/kurly-personal-food-curator-design-v3-review-pipeline.md`](../architecture/kurly-personal-food-curator-design-v3-review-pipeline.md)에 있다. 주제: 리뷰 지식 저장·서빙·대화형 추천 아키텍처. 인용 수치·가격은 조사 시점 기준이며 사용 전 원 출처 재확인 필요.

# 리서치 B — 대화형 "퍼스널 푸드 큐레이터"의 서빙/추천 아키텍처
(그릭요거트 136종 × MFDS 정형 데이터 + 리뷰 2.7만 건 기반, 4–6주 학생 PoC 관점)

작성일: 2026-08-18. 웹 조사 기반(2024–2026 논문·공식 문서·엔지니어링 블로그 우선). 프로젝트 파일은 열람하지 않음.

---

## 0. 한 줄 결론

- **리뷰 파생 지식은 "정형 속성 테이블 + 근거 문장 저장소(임베딩·FTS 포함)" 두 곳에 함께 둔다.** 정형 테이블은 *필터·정렬·랭킹*을, 근거 문장 저장소는 *인용·후속 질문*을 담당한다. 상품 단위 LLM 요약은 파생 캐시(선택), 지식그래프는 이 규모·기간에서는 불필요.
- **영양·알레르기·가격은 절대 RAG로 다루지 말고 PostgreSQL 정형 쿼리로만 처리한다.** LLM은 수치 비교·산술에서 검증된 실패 모드를 갖고, 벡터 검색은 범위 필터/집계에 구조적으로 약하다.
- **Text-to-SQL 대신 "LLM→검증된 JSON 기준 스키마→결정론적 쿼리 빌더"** (현재 잠정 설계)가 옳다. BIRD 최고 성능이 ~82%(사람 93%)인 반면, 스키마가 좁고 고정된 도메인에서는 typed-filter 방식이 사실상 100% 실행 안전성을 준다.
- **RAG는 "후보 제한(candidate-constrained)" 검색으로만 쓴다.** 상위 후보 1–3개 × 사용자가 언급한 aspect로 범위를 좁힌 뒤 하이브리드(FTS+벡터)로 근거 문장을 뽑아 인용한다. 136상품/≤10만 문장 규모에서 pgvector 인덱스는 필수가 아니다.
- **대화 구조는 "고정 워크플로 + 좁은 도구 몇 개"**(Anthropic "workflow"에 해당). 상태(기준 JSON, 후보, 근거)는 서버 세션에 명시적으로 저장하고, 후속 질문은 그 상태를 재사용하는 라우팅 노드로 처리한다. LangGraph는 선택(체크포인터·HITL이 필요해질 때).

---

## 1. 리뷰 파생 지식은 어디에 두어야 하나

### 1.1 네 가지 선택지 비교

| 저장 형태 | 답할 수 있는 질문 | 강점 | 약점 | 필요 시점 |
|---|---|---|---|---|
| (a) **정형 속성 테이블** product × aspect → score/polarity, mention_count, confidence | "덜 단 것", "산미 약한 순", "가성비 언급 많은" 등 필터·정렬·가중 랭킹 | 결정론적, 빠름, 설명 가능(수치 그대로 제시), LLM 호출 불필요 | 추출 파이프라인 품질에 종속; 스키마에 없는 aspect는 답 못함 | **필수** — 후보 선정·재랭킹의 근간 |
| (b) **근거 문장 저장소 + 임베딩/FTS (RAG)** | "왜 이게 덜 시다고?", "이건 뒷맛 어때?", 스키마 밖 롱테일 질문 | 인용·검증 가능, 스키마 외 질문 흡수 | 필터·집계 불가; 순위 결정에 쓰면 편향·불안정 | **필수** — 인용과 후속 질문 |
| (c) **상품별 LLM 요약 텍스트** ("Customers say") | 상품 카드/개요 | 저지연 UI, 사람이 읽기 좋음 | 근거 추적 어렵고 stale; 다시 인용하려면 결국 (b) 필요 | 선택 — (a)(b)에서 배치로 파생·캐시 |
| (d) **지식 그래프** | 관계 추론(브랜드·원재료·대체품·카테고리 계층) | 관계 질의, 다카테고리 확장 | 구축·유지 비용 큼; 단일 카테고리 136종에는 과함 | 카테고리 다수·관계 질의가 생길 때 |

### 1.2 프로덕션 시스템은 어떻게 결합하는가

- **Amazon 리뷰 하이라이트 / "Customers say"**: LLM이 리뷰를 읽어 요약 문단을 만들고, 그 아래 **aspect 칩**을 둔다. 칩을 누르면 "고객이 그 특징을 몇 번 언급했는지, 긍정/부정 리뷰 수, 그리고 해당 특징을 언급한 리뷰 스니펫"이 보인다. 녹색 체크=대체로 긍정, 주황 마이너스=대체로 부정, 회색=중립. Verified Purchase 텍스트 리뷰만 쓰고, "여러 고객이 같은 의견을 공유해야" 하이라이트를 만든다. → 정확히 (a)+(b)+(c)의 결합이며, (a)가 UI의 골격이고 (b)가 클릭 시 근거다. [aboutamazon 2023](https://www.aboutamazon.com/news/amazon-ai/amazon-improves-customer-reviews-with-generative-ai), [aboutamazon 2024](https://www.aboutamazon.com/news/retail/amazon-ai-generated-review-highlights)
- **Amazon Rufus**: 커스텀 쇼핑 LLM + RAG. "고객 리뷰, 상품 카탈로그, 커뮤니티 Q&A 등 신뢰할 수 있다고 아는 소스에서 정보를 끌어오고 관련 Stores API를 호출"하며, "데이터 소스가 다양하고 질문에 따라 각 소스의 관련도가 다르기 때문에 RAG 과정의 복잡도가 독특하다"고 명시. 소스 간 우선순위 로직은 비공개(제3자 블로그의 "데이터 소스 계층"은 추측). [Amazon Science](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus), [dejan.ai 분석](https://dejan.ai/blog/rufus/)
- **Yelp Review Insights (2024.12)**: LLM으로 리뷰를 음식·서비스·분위기·대기시간·음료 aspect로 분류하고 **aspect별 1–100 감성 점수**를 표시, 탭하면 해당 aspect가 하이라이트된 리뷰로 이동. "리뷰에 키워드가 명시되지 않아도 LLM이 주제를 식별·분류" ("drinks came out quickly"→서비스). → (a)+(b). [TechCrunch](https://techcrunch.com/2024/12/10/yelp-adds-ai-powered-review-insights-to-restaurants/), [Yelp 블로그](https://blog.yelp.com/news/end-of-year-product-release-2024/)
- **Airbnb**: LAEP(Listing Attribute Extraction Platform)로 비정형 텍스트에서 정형 속성 추출; Review Highlights는 리뷰 전체에서 반복 주제를 태그로 표면화. [PriceLabs 정리](https://hello.pricelabs.co/blog/airbnb-ai-reviews/)
- **DoorDash 상품 지식그래프(2024)**: LLM으로 SKU 텍스트에서 브랜드·유기농 여부 등 **속성을 추출해 KG/카탈로그를 채우는** 용도(=추출 단계). 서빙에서 리뷰 근거를 KG로 다루는 것은 아님. [DoorDash Eng](https://doordash.engineering/2024/04/23/building-doordashs-product-knowledge-graph-with-large-language-models/)
- **Instacart**: 카탈로그 속성 추출에서 "두 번째 스코어링 프롬프트로 entailment(예/아니오)를 시켜 신뢰도 점수를 얻는" 자기검증 기법; 쿼리 이해(Intent Engine)는 RAG+프롬프트 가드레일+소형 모델 파인튜닝의 계층 전략(SRL 정밀도 96.4%). [Instacart 속성추출](https://company.instacart.com/tech-innovation/scaling-catalog-attribute-extraction-with-multi-modal-llms), [Intent Engine](https://tech.instacart.com/building-the-intent-engine-how-instacart-is-revamping-query-understanding-with-llms-3ac8051ae7ac)
- **컬리 기술블로그 (2024) "LLM Application 구축 도전기(feat. 리뷰)"**: 리뷰에서 상품 속성 정보를 추출해 구매 결정을 돕는 요약 서비스. 베스트리뷰 기반은 "범용성과 시의성" 한계 → 리뷰 선별 조건 4가지(최신성·관련성·부정 여부·정보 제공도)를 정의하고 LLM을 "판단 근거를 함께 제시하는 검수자"로 사용, CoT로 단계 검증(다른 상품 언급? → 부정 포함? → 속성 정보 포함?). [helloworld.kurly.com](https://helloworld.kurly.com/blog/2024-review-llm-application/)
- **컬리 기술블로그 (2026.05) "LLM Wiki + RAG 혼합기"**: 역인덱스 → 본문 임베딩(multilingual-e5-small) → **"짧은 요약은 의미 검색용, 본문은 정확 매칭(FTS)용으로 분업"** 으로 두 번 재설계. 교훈: "무엇을 모델에 맡기고 무엇을 사람·다른 도구에 분담할지" 선을 옮기는 것이 핵심. [helloworld.kurly.com](https://helloworld.kurly.com/blog/2026-delivery-domain-rag/)
- **쿠팡 (2025.09→2026.08)**: 가전 카테고리 AI 리뷰 요약("가장 많이 언급된 긍정·부정 포인트 정리"), AI 상품 비교, 상품 하이라이트, AI 인포그래픽. 구현 상세 비공개. [ZDNet](https://zdnet.co.kr/view/?no=20250916155712), [뉴스핌](https://www.newspim.com/news/view/20260807000115)
- **네이버 쇼핑 AI 에이전트 베타(2026.02)**: 커머스 특화 LLM '쇼핑 인텔리전스'가 "상품 스펙과 구매 후기를 분석해 여러 상품군을 탐색하고 최적화된 상품을 제안", 멀티 서브에이전트 구조. 근거 제시 메커니즘은 미공개. 초기(2021) AI 리뷰 한줄요약은 키워드 분석→유사문장 병합→교정의 다단계였고 부정 리뷰 필터링 논란이 있었음. [ZDNet](https://zdnet.co.kr/view/?no=20260226092411), [한국일보](https://www.hankookilbo.com/News/Read/A2021073010310005752)

**패턴**: 규모와 무관하게 성숙한 시스템은 **"aspect별 정형 점수(랭킹·UI 골격) + 클릭/질문 시 근거 스니펫(인용) + 그 위의 텍스트 요약(선택)"** 을 층층이 쓴다. 지식그래프는 카탈로그 정규화(추출) 도구지 대화 서빙의 1차 저장소가 아니다.

### 1.3 권고
- (a) `product_aspect` 테이블: 필수. 추출 파이프라인의 출력 그대로(polarity 분포, mention_count, confidence, 대표 근거 id).
- (b) `evidence` 테이블(문장/짧은 스니펫 단위 + product_id + aspect + polarity + 임베딩 + FTS 컬럼): 필수. **모든 답변 문장은 여기의 evidence_id 또는 fact 컬럼을 참조**.
- (c) 상품별 3–4문장 요약: 배치로 만들어 캐시(카드 UI/첫 응답 지연 단축용). 답변 본문에서 인용은 여전히 (b)로.
- (d) KG: 하지 않음. 필요 시 `ingredient` 정규화 테이블(원재료→상위 카테고리)로 대체.

---

## 2. 정형 사실(영양·알레르기·가격) — RAG인가 정형 쿼리인가

### 2.1 정형 쿼리여야 하는 근거
- **LLM 수치 비교·연산의 실패 모드**: "9.11 > 9.9" 오류는 토크나이즈로 숫자가 자릿수 단위로 쪼개져 크기 정보를 잃는 데서 오며, 프롬프트 형식에 따라 0%↔100% 오류율이 갈릴 만큼 취약하다. [Triadic tokenization 논문 등](https://arxiv.org/pdf/2604.11582) 재무 검증 벤치마크(FinVerBench)에서는 단순 조회 95.6% → 다변수 계산에서 거의 0%로 붕괴. [FinVerBench](https://arxiv.org/pdf/2605.29586) 표 QA 서베이도 "정밀 계산·다단계 수치 추론"을 지속 약점으로 정리. [Table QA survey 2025](https://arxiv.org/pdf/2510.09671)
- **벡터 검색은 필터·집계에 구조적으로 약함**: "집계형 질의는 'before 2020', 'greater than 200 kg' 같은 필터 제약을 포함하며 벡터 검색은 이를 잘 다루지 못한다." S-RAG(스키마 유도 → SQL)로 바꾸면 Hotels 데이터셋에서 Answer Recall 0.352 → 0.845. [Structured RAG 2025](https://arxiv.org/html/2511.08505v1) 실무 가이드도 "계산·부등식/범위·집계는 SQL 도구만, 의미검색은 벡터 도구"로 분리. [Anyscale docs](https://docs.anyscale.com/rag/structured-data)
- 22종 법정 알레르기 필터는 **거짓 음성이 안전 문제**이므로 확률적 검색이 아니라 boolean 컬럼(또는 `allergens text[]` + `&&`/`<@` 연산)이어야 한다.

### 2.2 쿼리 생성 방식 비교

| 방식 | 정확도/안전 | 복잡도 | 비용 | 설명가능성 | 판단 |
|---|---|---|---|---|---|
| **Text-to-SQL** (LLM이 SQL 생성) | BIRD 테스트 최고 ~81.95%(2025.09, AskData+GPT-4o) vs 사람 92.96%; 컬럼 환각·의미 오해가 흔함; 검증 레이어 필요 | 중 (SQL 파서·정책·샌드박스) | 중 | SQL 노출은 가능하나 사용자에게 무의미 | 좁은 스키마엔 과잉·위험 |
| **Semantic layer/모델링된 뷰 위 Text-to-SQL** | Contoso 100문항: 45–50% → 시맨틱 문서 제공 시 68–69%(+17~23pp); 모델 차이는 통계적으로 무의미, "시맨틱 문서가 분산의 지배 요인" | 중 | 중 | 중 | 다테이블 BI용 |
| **LLM → 검증 JSON(기준 스키마) → 결정론적 쿼리 빌더** (현 설계) | 스키마 밖 필드·연산 불가 → 실행 안전; 오류는 "기준 해석" 단계에만 국한되어 사용자 확인 칩으로 교정 가능 | 낮음 (Pydantic + SQLAlchemy) | 낮음 | **최고**: 적용된 기준을 그대로 칩/문장으로 보여줌 | **채택** |
| **Function calling(typed tools: `filter_products(...)`)** | JSON 방식과 본질 동일(스키마 강제); OpenAI strict mode·Anthropic tool schema로 유효 JSON 보장 | 낮음 | 낮음 | 높음 | JSON 방식의 구현 수단으로 사용 |

출처: [BIRD leaderboard](https://bird-bench.github.io/), [Semantic layers 벤치 2026](https://arxiv.org/abs/2604.25149), [MotherDuck: data model is the semantic layer](https://motherduck.com/blog/bird-bench-and-data-models/), [Text-to-SQL 보안 10가지](https://www.dpriver.com/blog/text-to-sql-security-10-risks-before-production-deployment/), [OpenAI Structured Outputs](https://openai.com/index/introducing-structured-outputs-in-the-api/), [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)

핵심: 스키마가 작고 고정된(상품 1테이블 + 영양 + 알레르기 + aspect 점수) 도메인에서 Text-to-SQL의 유일한 장점(임의 질의)이 필요 없다. 기준 파서가 실패하면 "이해 못한 조건"으로 사용자에게 되묻는 것이 SQL 오류보다 훨씬 다루기 쉽다.

### 2.3 영양·성분을 RAG로 *보조*할 자리
- 원재료 문자열("탈지유, 유크림, 유산균…") 자체는 정형(배열/정규화 테이블)로 두되, "인공감미료 들어있어?" 같은 질문은 원재료 → 카테고리 매핑 사전(수동/LLM 배치 생성 후 사람이 검수)으로 정형화하는 편이 낫다. RAG는 "성분표에 그렇게 써 있다"를 **인용**할 때만 쓰고 판단은 하지 않게 한다.

---

## 3. 정성 근거 검색(RAG) 설계

### 3.1 후보 제한 하이브리드 검색
- 흐름: `WHERE product_id IN (후보 1–3) AND aspect = ANY(사용자 언급 aspect)` 로 먼저 좁힌 뒤(수백~수천 행) → FTS 점수와 벡터 거리로 RRF 병합 → (선택) 크로스엔코더 리랭크 → 상위 3–5문장 인용.
- 하이브리드의 근거: BM25+dense RRF가 각 단독보다 좋고(TAT-DQA Recall@5 +8.1pp; RRF NDCG 0.7068 vs BM25 0.6983 vs KNN 0.6953), 짧은 리터럴 토큰(브랜드명·"무설탕" 등)은 벡터가 놓치기 쉬움. [BM25→CRAG 벤치 2026](https://arxiv.org/html/2604.01733v1), [Anthropic Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval) (문맥 임베딩+문맥 BM25+리랭크로 top-20 검색 실패율 5.7%→1.9%, −67%).
- **컨텍스트 프리픽스**: 근거 문장을 임베딩할 때 "[상품명] [aspect] " 를 앞에 붙여 저장하면(Contextual Retrieval의 소형 버전) 짧은 한국어 문장의 모호성을 줄인다.

### 3.2 무엇을 임베딩하나: 문장 vs 리뷰 전체 vs aspect 태그 스니펫
- Dense X Retrieval(EMNLP 2024): 자기완결적 **명제(proposition)** 단위 색인이 문장·문단 단위보다 검색·다운스트림 QA 모두 우수. [Dense X](https://aclanthology.org/2024.emnlp-main.845/) → 추출 파이프라인이 만드는 "근거 문장(+aspect/polarity 태그)"이 사실상 명제에 가깝다. **aspect 태그된 문장/절 단위**를 기본으로 하고, 원문 리뷰 id·오프셋을 함께 저장해 UI에서 전체 리뷰로 점프 가능하게 한다. 리뷰 전체 임베딩은 불필요(집계는 (a) 테이블이 하므로).

### 3.3 리랭커·late interaction
- 후보 제한 후 남는 문서가 수십~수백 개이면 크로스엔코더 리랭크 비용은 무시할 수준. 선택지: `BAAI/bge-reranker-v2-m3`(다국어, 로컬, 한국어 파인튜닝 변형 `dragonkue/bge-reranker-v2-m3-ko` 존재), Cohere Rerank 3.5(한국어를 10대 비즈니스 언어로 명시), Voyage rerank-2.5(MAIR에서 Cohere 3.5 대비 +12.7%, 31개 언어에 한국어 포함). [bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3), [Cohere 3.5](https://aws.amazon.com/blogs/machine-learning/cohere-rerank-3-5-is-now-available-in-amazon-bedrock-through-rerank-api/), [Voyage rerank-2.5](https://blog.voyageai.com/2025/08/11/rerank-2-5/)
- ColBERT/late interaction(Jina-ColBERT-v2 다국어)은 정밀 매칭에 좋지만 다중 벡터 저장이 필요해 pgvector 단일 스택에 부담. 이 규모에서는 "하이브리드 + 소형 크로스엔코더"로 충분하며 late interaction은 불필요. [Jina-ColBERT-v2](https://arxiv.org/html/2408.16672v4)
- 임베딩 모델: 한국어 특화 KURE-v1(bge-m3 파인튜닝)이 다국어 범용보다 한국어 검색에서 견고하다는 보고; API 편의성을 원하면 OpenAI text-embedding-3 또는 Voyage multilingual. [KURE/KorFinMTEB](https://arxiv.org/pdf/2502.07131)

### 3.4 pgvector 실무 (5만–10만 행)
- pgvector 0.8.0은 소형 테이블에서 순차 스캔을 선택하도록 비용 추정이 개선됐고, 필터 후 결과 부족 시 인덱스를 더 훑는 **iterative index scan**(`hnsw.iterative_scan`)이 추가됨. 필터가 강한(product_id IN …) 쿼리에선 **필터 컬럼 B-tree 인덱스**가 더 중요하고, 필터 후 수천 행이면 정확(exact) 거리 계산으로 충분. HNSW는 전체 코퍼스 대상 탐색용 옵션으로만 두면 된다. [pgvector 0.8 iterative scans](https://docs.pgedge.com/pgvector/v0-8-0/iterative-index-scans/), [pgvector filtering](https://docs.pgedge.com/pgvector/v0-8-1/filtering/), [Crunchy Data hybrid](https://www.crunchydata.com/blog/hybrid-vector-search)
- 한국어 FTS: PostgreSQL 기본 파서는 한국어 미지원. 옵션은 `pg_bigm`(bigram, 설치 쉬움, 느릴 수 있음), `PGroonga`(다국어 전문검색, PG17 지원, Supabase 제공), `textsearch_ko`(mecab). PoC엔 pg_bigm 또는 PGroonga 권장. [PGroonga vs pg_bigm](https://pgroonga.github.io/reference/pgroonga-versus-pg-bigm.html), [textsearch_ko](https://github.com/i0seph/textsearch_ko)

### 3.5 속성 점수 테이블이 RAG를 대부분 불필요하게 만드는가?
그렇다. 후보 선정·정렬·"맞는 점/트레이드오프" 뼈대는 (a)로 결정되고, RAG는 (i) 각 주장 옆에 붙일 인용 문장 선택, (ii) 스키마 밖 후속 질문("뚜껑 열기 편해?")에만 쓰인다. 이는 Amazon 하이라이트의 "칩 클릭 → 스니펫" 구조와 동일한 역할 분담이다.

---

## 4. 추천/랭킹 로직

### 4.1 하드 제약 + 소프트 선호 결합
- **1단계 하드 필터(정형)**: 알레르기 제외, 예산 상한, "단백질 ≥ x g/100g" 등 수치 임계. 후보가 0이면 **가장 덜 중요한 제약부터 완화하고 그 사실을 답변에 명시**(제약 완화 로그 = 설명 재료).
- **2단계 소프트 점수(정형)**: 사용자 aspect 선호를 부호·가중치로 변환해 `Σ w_a · s_a`(s_a: polarity 비율 등 0–1 정규화, mention_count로 신뢰도 가중/shrinkage). 언급 수가 적은 aspect는 "미확인(unknown)"으로 표시. 가중합은 Pareto 프론트의 모든 점을 못 잡는다는 한계가 있으나 [Weighted-sum 한계](https://arxiv.org/html/2410.03931v1), 후보 136개·결과 1–3개인 상황에선 **가중합으로 상위 5를 뽑고 그 안에서 Pareto 비지배 여부를 계산해 트레이드오프를 서술**하는 절충이 실용적이다.
- **LLM 리랭킹은 좁게**: LLM은 zero-shot 랭커로 유망하지만 **위치·인기 편향**이 있고 [LLMRank ECIR'24](https://arxiv.org/abs/2305.08845), 하이브리드 "전통 모델 + LLM 설명형 리랭커"가 순수 LLM보다 정확하다는 보고 [LLM as Explainable Re-Ranker 2025](https://arxiv.org/abs/2512.03439). Chat-REC도 외부 추천기가 top-20 후보를 만들고 LLM이 재정렬·설명하는 구조 [Chat-REC](https://arxiv.org/pdf/2303.14524v2). → 이 PoC에서는 **결정론적 점수로 top-5까지 만들고, LLM은 (선택적으로) top-5 안에서 사용자 발화 뉘앙스에 맞춰 순서를 조정하되 "이유"를 근거 id와 함께 출력하도록** 제한. 위치 편향 완화를 위해 후보 순서를 섞어 2회 호출·합의(bootstrapping)를 쓸 수 있으나 PoC엔 과함.
- 소형 카탈로그(136)에서는 협업필터링/학습형 랭커가 데이터 부족으로 무의미. 규칙 기반 점수 + 명시적 사용자 기준이 정답이며, 대형 카탈로그의 검색-후보생성-리랭크 스택은 필요 없다.

### 4.2 설명(explainable) 형식
- 각 후보: **맞는 점**(기준 ↔ fact/aspect 값 + 근거 id), **트레이드오프**(사용자 기준 중 미충족/약함), **미확인**(언급 부족·데이터 없음). aspect 기반 설명 생성 연구는 리뷰에서 aspect를 추출해 명시적 아이템/사용자 특징으로 쓰는 방향이 주류. [HADSF 2025](https://arxiv.org/html/2510.26994), [Frontiers review 2024](https://www.frontiersin.org/journals/big-data/articles/10.3389/fdata.2024.1505284/full)

---

## 5. 대화 아키텍처

### 5.1 선택지
| 구조 | 장점 | 단점 | 이 PoC 적합도 |
|---|---|---|---|
| **고정 워크플로(prompt chaining + routing)** | 예측 가능·디버깅 쉬움·비용 통제; Anthropic: "가능한 가장 단순한 해법을 찾고 필요할 때만 복잡도를 올려라", "워크플로는 잘 정의된 작업에 예측 가능성과 일관성을 준다" | 예상 못한 흐름에 경직 | **최적** (단계가 미리 정해져 있음) |
| 단일 에이전트 + 도구(모델이 루프 제어) | 유연 | 비결정적, 도구 남용/누락, 검증 어려움; OpenAI 가이드도 단일 에이전트로 시작 후 필요 시 확장 권고 | 후속 질문 확장기에 부분 도입 |
| LangGraph 상태 머신 | 명시적 상태·체크포인터(스레드별 지속)·HITL·스트리밍 | 프레임워크 학습 비용 | 세션 지속·중단/재개가 필요하면 채택; 아니면 순수 Python 상태 객체로 충분 |

출처: [Anthropic Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents), [OpenAI practical guide](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf), [LangGraph workflows & agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents), [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) ("Own your control flow", "small focused agents").

### 5.2 권고 흐름(턴 단위)
1. **라우터**(LLM 소형 호출 또는 규칙): 새 추천 요청 / 기준 수정 / 후속 질문(비교·특정 aspect·근거 요청) / 잡담·범위 밖 분류.
2. **기준 파서**: 이전 `criteria` JSON + 발화 → 갱신된 `criteria` JSON(strict schema, enum aspect, 부호·가중치, 수치 제약, 알레르기 제외). 검증 실패·모호("너무 신 건 싫어"의 임계)는 **확인 칩**으로 되묻거나 기본값 적용 후 답변에 명시.
3. **결정론적 검색**: 하드 필터 → 소프트 점수 → top-K(=5) + 각 aspect별 값·언급수·미확인 목록.
4. **근거 검색**: top-3 × 사용자 aspect로 제한한 하이브리드 검색 → 근거 문장 3–5개/후보.
5. **컴포저(LLM)**: 입력을 fact/aspect/evidence의 id 있는 JSON으로만 주고, 모든 주장에 `[F:…]`/`[E:…]` 태그를 강제. 출력은 구조화(JSON: 후보별 matched/tradeoff/unknown + 문장별 citation ids) → 서버가 인용 유효성 검사 후 렌더.
6. **후속 질문**: "왜 이게 더 나아?" → 상태의 top-K 점수표를 비교 템플릿에 넣어 컴포저 호출(재검색 없음). "이건 산미 어때?" → 해당 상품×aspect의 정형 값 + 근거 검색. 기준 변경 → 2→3→4→5 재실행, **변경된 기준과 순위 변화**를 명시.
7. **상태**: `session {criteria, candidates(top-K + scores), shown_evidence_ids, turn_log}` 를 PostgreSQL(JSONB)에 저장. LangGraph 체크포인터를 쓰면 같은 역할.

---

## 6. 그라운딩·검증(간략)

- **인용 강제 + 서버 검증**: 컴포저 출력의 citation id가 실제 전달된 근거 집합에 존재하는지, 수치 주장은 fact 컬럼과 일치하는지 코드로 확인. 불일치 문장은 삭제/재생성.
- **Anthropic Citations API**: 문서를 문장 단위로 잘라 모델이 정확한 구절을 인용; 내부 평가에서 커스텀 구현 대비 recall 최대 15% 향상, 인용 텍스트는 출력 토큰 미과금. Claude 사용 시 근거 문장 목록을 document로 넣어 활용 가능. [Anthropic Citations](https://claude.com/blog/introducing-citations-api)
- **평가**: RAGAS faithfulness(지지되는 주장/전체 주장), DeepEval Faithfulness(모순 탐지 중심), Langfuse 트레이스+평가. Booking.com: 고품질 골든 라벨(높은 annotator 일치도) → 사람 판단을 재현하도록 캘리브레이션한 LLM-judge; 절대 점수보다 쌍대 비교가 쉬움. [Confident AI RAG metrics](https://www.confident-ai.com/blog/rag-evaluation-metrics-answer-relevancy-faithfulness-and-more), [Langfuse faithfulness](https://langfuse.com/resources/engineering/rag-faithfulness-evaluation), [Booking.com](https://booking.ai/llm-evaluation-practical-tips-at-booking-com-1b038a0d6662)
- **Unknown 처리**: 인스트럭션 튜닝 모델은 근거가 부족해도 그럴듯한 답을 내는 과잉 순응 경향(AbstentionBench). [AbstentionBench](https://arxiv.org/html/2506.09038v1) → "미확인"은 LLM 판단이 아니라 **데이터 규칙**(mention_count < n, confidence < c, fact NULL)으로 정한 뒤 컴포저에 그대로 전달.

---

## 7. 최종 권고 아키텍처 (4–6주 PoC)

### 7.1 PostgreSQL 스키마 스케치
```sql
-- 하드 팩트 (MFDS)
CREATE TABLE product (
  product_id serial PRIMARY KEY, name text, brand text, price_krw int, volume_g int,
  price_per_100g numeric GENERATED ALWAYS AS (price_krw*100.0/NULLIF(volume_g,0)) STORED,
  serving_g numeric, kcal_100g numeric, protein_100g numeric, sugar_100g numeric,
  fat_100g numeric, sat_fat_100g numeric, sodium_100g numeric, carbs_100g numeric,
  ingredients_raw text, ingredients text[],           -- 정규화 토큰
  allergens text[],                                   -- 22종 법정 알레르기 코드
  sweetener_type text, is_plain bool, source_url text, updated_at timestamptz);
CREATE INDEX ON product USING gin(allergens); CREATE INDEX ON product USING gin(ingredients);

-- 리뷰 파생 aspect 점수 (추출 파이프라인 출력)
CREATE TABLE product_aspect (
  product_id int REFERENCES product, aspect text,     -- enum: 산미,단맛,꾸덕함,물기,뒷맛,가성비,용도,...
  pos_cnt int, neg_cnt int, neu_cnt int, mention_cnt int,
  score numeric,          -- 예: (pos-neg)/(mention) 또는 강도 0~1 (파이프라인 정의)
  confidence numeric,     -- 언급수·모델 자기검증(entailment) 기반
  top_evidence_ids bigint[], model_version text, PRIMARY KEY(product_id, aspect));

-- 근거 문장 저장소 (RAG)
CREATE TABLE evidence (
  evidence_id bigserial PRIMARY KEY, product_id int, review_id text, sent_idx int,
  aspect text, polarity text, text text,              -- 원문 문장/절
  ctx_text text,                                       -- "[상품명][aspect] 문장" (임베딩 입력)
  embedding vector(1024), tsv tsvector,                -- pg_bigm/PGroonga면 별도 인덱스
  review_date date, rating int);
CREATE INDEX ON evidence(product_id, aspect);
-- (선택) CREATE INDEX ON evidence USING hnsw (embedding vector_cosine_ops);
-- (선택) 상품별 요약 캐시
CREATE TABLE product_summary (product_id int PRIMARY KEY, summary text, evidence_ids bigint[], model_version text, created_at timestamptz);
-- 세션 상태
CREATE TABLE session (session_id uuid PRIMARY KEY, criteria jsonb, candidates jsonb, turn_log jsonb, updated_at timestamptz);
```

### 7.2 요청 흐름과 LLM 사용 위치
```
사용자 발화
 └─ [LLM#1 라우터+기준파서] → criteria JSON (strict schema, Pydantic 검증) ── 실패/모호 → 확인 칩
     └─ [코드] 하드 필터 SQL → 소프트 가중합 → top-5 + aspect 표 + unknown 목록
         └─ [코드] top-3 × 요청 aspect 하이브리드 검색(FTS+pgvector, RRF) → (선택) 리랭커 → 근거 3–5/후보
             └─ [LLM#2 컴포저] JSON in → JSON out (문장별 citation id) → [코드] 인용 검증·렌더
후속 질문 → 라우터 → 상태 재사용(비교/aspect 조회/재랭킹) → 필요한 단계만 재실행
```
LLM이 **쓰이지 않는 곳**: 필터·정렬·점수·수치 비교·알레르기 판정·"미확인" 판정·인용 유효성 검사. LLM이 **쓰이는 곳**: 자연어→기준 JSON, 답변 문장 작성(근거 제한), (선택) top-5 내 뉘앙스 재정렬, (배치) 상품 요약 캐시.

### 7.3 설계 선택 비교표
| 결정 | 옵션 | 정확도 | 복잡도 | 비용 | 설명가능성 | 권고 |
|---|---|---|---|---|---|---|
| 리뷰 지식 저장 | 속성 테이블 / 근거 RAG / 상품 요약 / KG | 높음·중(검색 품질 의존)·중·높음(관계만) | 낮·중·낮·높 | 낮·중·낮·높 | 높·높·중·중 | **테이블+근거 RAG**, 요약은 캐시, KG 제외 |
| 정형 사실 접근 | RAG / Text-to-SQL / JSON→쿼리빌더 | 낮 / 중(~80%대) / 높 | 낮 / 중 / 낮 | 중 / 중 / 낮 | 낮 / 중 / 높 | **JSON→쿼리빌더** |
| 근거 검색 | 벡터만 / FTS만 / 하이브리드+RRF(+리랭크) | 중 / 중 / 높 | 낮 / 낮 / 중 | 낮 / 낮 / 중 | 동일 | **하이브리드**, 리랭커는 2주차 이후 선택 |
| 임베딩 단위 | 리뷰 전체 / 문장 / aspect 태그 문장(명제) | 낮 / 중 / 높 | 낮 / 중 / 중 | 낮 / 중 / 중 | 낮 / 높 / 높 | **aspect 태그 문장** |
| 랭킹 | 가중합 / Pareto / LLM 랭커 | 높(투명) / 높(트레이드오프) / 중(편향) | 낮 / 중 / 낮 | 낮 / 낮 / 중 | 높 / 높 / 중 | **가중합 top-5 + Pareto 서술**, LLM은 설명만 |
| 대화 제어 | 고정 워크플로 / 단일 에이전트 / LangGraph | 높 / 중 / 높 | 낮 / 낮 / 중 | 낮 / 중 / 낮 | 높 / 낮 / 높 | **고정 워크플로**(+필요 시 LangGraph 체크포인터) |
| 그라운딩 | 프롬프트만 / 인용 강제+서버 검증 / Citations API | 낮 / 높 / 높 | 낮 / 중 / 낮 | 낮 / 낮 / 낮 | 낮 / 높 / 높 | **인용 강제+검증**(Claude면 Citations 병용) |

### 7.4 솔직한 불확실성
- **aspect 점수의 스케일·신뢰도 정의**가 추천 품질을 지배한다. 언급 수 적은 상품(롱테일)에서 점수가 불안정 → shrinkage/최소 언급수 임계와 "미확인" 표기 규칙을 조기에 실험해야 한다(Amazon도 "여러 고객이 같은 의견"을 요구).
- **주관적 임계("너무 신")**를 수치로 옮기는 매핑은 사용자마다 다르다. 초기엔 기본값 + 확인 칩으로 처리하고, 로그로 보정하는 수밖에 없다.
- 한국어 FTS 확장 선택(pg_bigm vs PGroonga)과 임베딩 모델(KURE vs API)은 소규모 자체 골든셋(질문 30–50개)으로 직접 비교해야 한다. 공개 벤치마크는 리뷰 도메인을 대표하지 않는다.
- Rufus·네이버·쿠팡의 내부 랭킹/근거 로직은 비공개다. 위 정리는 공개 자료 범위 내 추정이며, 세부 우선순위(리뷰 vs 카탈로그)는 검증되지 않았다.
- LLM 리랭킹의 편익은 이 규모에서 계량된 근거가 없다. 기본은 끄고, A/B(사용자 만족)로만 켠다.

---

## 출처
- Amazon, "How Amazon continues to improve the customer reviews experience with generative AI" (2023) — https://www.aboutamazon.com/news/amazon-ai/amazon-improves-customer-reviews-with-generative-ai
- Amazon, "Here's how Amazon's AI-generated review highlights help…" (2024) — https://www.aboutamazon.com/news/retail/amazon-ai-generated-review-highlights
- Amazon Science, "The technology behind Amazon's GenAI-powered shopping assistant, Rufus" — https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus
- dejan.ai, "Rufus – Under the Hood" (제3자 분석) — https://dejan.ai/blog/rufus/
- TechCrunch, "Yelp adds AI-powered review insights to restaurants" (2024-12) — https://techcrunch.com/2024/12/10/yelp-adds-ai-powered-review-insights-to-restaurants/
- Yelp Blog, End-of-year product release 2024 — https://blog.yelp.com/news/end-of-year-product-release-2024/
- PriceLabs, "How Airbnb AI Analyzes Guest Reviews" — https://hello.pricelabs.co/blog/airbnb-ai-reviews/
- DoorDash Engineering, "Building DoorDash's product knowledge graph with LLMs" (2024) — https://doordash.engineering/2024/04/23/building-doordashs-product-knowledge-graph-with-large-language-models/
- Instacart, "Scaling Catalog Attribute Extraction with Multi-modal LLMs" — https://company.instacart.com/tech-innovation/scaling-catalog-attribute-extraction-with-multi-modal-llms
- Instacart, "Building The Intent Engine" (2025-11) — https://tech.instacart.com/building-the-intent-engine-how-instacart-is-revamping-query-understanding-with-llms-3ac8051ae7ac
- Instacart, "Supercharging Discovery in Search with LLMs" (2024-09) — https://tech.instacart.com/supercharging-discovery-in-search-with-llms-556c585d4720
- 컬리 기술블로그, "LLM Application 구축 도전기 (feat. 리뷰) 1부" (2024) — https://helloworld.kurly.com/blog/2024-review-llm-application/
- 컬리 기술블로그, "AI에게 도메인을 가르치다… LLM Wiki + RAG 혼합기" (2026-05) — https://helloworld.kurly.com/blog/2026-delivery-domain-rag/
- ZDNet Korea, 쿠팡 AI 리뷰 요약 (2025-09) — https://zdnet.co.kr/view/?no=20250916155712
- 뉴스핌, 쿠팡 상품 비교·리뷰 요약 (2026-08) — https://www.newspim.com/news/view/20260807000115
- ZDNet Korea, 네이버 AI 쇼핑 에이전트 (2026-02) — https://zdnet.co.kr/view/?no=20260226092411
- 한국일보, 네이버 AI 리뷰 한줄요약 우려 (2021) — https://www.hankookilbo.com/News/Read/A2021073010310005752
- Walmart Sparky 소개(Retail Dive) — https://www.retaildive.com/news/walmart-launches-generative-ai-assistant-sparky/750300/
- BIRD-SQL leaderboard — https://bird-bench.github.io/
- "Semantic Layers for Reliable LLM-Powered Data Analytics" (2026) — https://arxiv.org/abs/2604.25149
- MotherDuck, "Your Data Model Is the Semantic Layer" — https://motherduck.com/blog/bird-bench-and-data-models/
- DPRiver, "Text-to-SQL Security: 10 Risks" — https://www.dpriver.com/blog/text-to-sql-security-10-risks-before-production-deployment/
- "Structured RAG for Answering Aggregative Questions" (2025) — https://arxiv.org/html/2511.08505v1
- Anyscale docs, Integrating RAG with structured data — https://docs.anyscale.com/rag/structured-data
- FinVerBench (2026) — https://arxiv.org/pdf/2605.29586
- Table QA in the era of LLMs survey (2025) — https://arxiv.org/pdf/2510.09671
- "A Triadic Suffix Tokenization Scheme for Numerical Reasoning" (2026) — https://arxiv.org/pdf/2604.11582
- OpenAI, Introducing Structured Outputs — https://openai.com/index/introducing-structured-outputs-in-the-api/ ; Function calling guide — https://developers.openai.com/api/docs/guides/function-calling
- Anthropic, Building Effective Agents — https://www.anthropic.com/engineering/building-effective-agents
- Anthropic, Contextual Retrieval — https://www.anthropic.com/engineering/contextual-retrieval
- Anthropic, Introducing Citations — https://claude.com/blog/introducing-citations-api
- OpenAI, A practical guide to building agents (PDF) — https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
- LangGraph, Workflows and agents — https://docs.langchain.com/oss/python/langgraph/workflows-agents ; Persistence — https://docs.langchain.com/oss/python/langgraph/persistence
- HumanLayer, 12-Factor Agents — https://github.com/humanlayer/12-factor-agents
- "From BM25 to Corrective RAG: Benchmarking Retrieval Strategies" (2026) — https://arxiv.org/html/2604.01733v1
- Dense X Retrieval (EMNLP 2024) — https://aclanthology.org/2024.emnlp-main.845/
- Jina-ColBERT-v2 (2024) — https://arxiv.org/html/2408.16672v4
- BAAI/bge-reranker-v2-m3 — https://huggingface.co/BAAI/bge-reranker-v2-m3 ; dragonkue/bge-reranker-v2-m3-ko — https://huggingface.co/dragonkue/bge-reranker-v2-m3-ko
- Voyage AI, rerank-2.5 — https://blog.voyageai.com/2025/08/11/rerank-2-5/
- AWS, Cohere Rerank 3.5 on Bedrock — https://aws.amazon.com/blogs/machine-learning/cohere-rerank-3-5-is-now-available-in-amazon-bedrock-through-rerank-api/
- KURE / KorFinMTEB (ICLR 2025) — https://arxiv.org/pdf/2502.07131
- pgvector 0.8 iterative index scans — https://docs.pgedge.com/pgvector/v0-8-0/iterative-index-scans/ ; filtering — https://docs.pgedge.com/pgvector/v0-8-1/filtering/
- Crunchy Data, Hybrid search with pgvector — https://www.crunchydata.com/blog/hybrid-vector-search
- PGroonga vs pg_bigm — https://pgroonga.github.io/reference/pgroonga-versus-pg-bigm.html ; textsearch_ko — https://github.com/i0seph/textsearch_ko
- "LLMs are Zero-Shot Rankers for Recommender Systems" (ECIR 2024) — https://arxiv.org/abs/2305.08845
- "LLM as Explainable Re-Ranker for Recommendation" (2025) — https://arxiv.org/abs/2512.03439
- Chat-REC (2023) — https://arxiv.org/pdf/2303.14524v2
- Weighted-sum sampling insights (2024) — https://arxiv.org/html/2410.03931v1
- HADSF: Aspect Aware Semantic Control for Explainable Recommendation (2025) — https://arxiv.org/html/2510.26994
- Frontiers, "On explaining recommendations with LLMs: a review" (2024) — https://www.frontiersin.org/journals/big-data/articles/10.3389/fdata.2024.1505284/full
- Confident AI, RAG evaluation metrics — https://www.confident-ai.com/blog/rag-evaluation-metrics-answer-relevancy-faithfulness-and-more
- Langfuse, RAG faithfulness with LLM-as-judge — https://langfuse.com/resources/engineering/rag-faithfulness-evaluation
- Booking.com, LLM Evaluation: Practical Tips — https://booking.ai/llm-evaluation-practical-tips-at-booking-com-1b038a0d6662
- AbstentionBench (2025) — https://arxiv.org/html/2506.09038v1
