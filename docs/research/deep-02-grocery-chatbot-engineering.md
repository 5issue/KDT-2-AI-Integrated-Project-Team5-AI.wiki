# 딥리서치 2/5 — 글로벌 식품/그로서리 커머스 AI 챗봇 엔지니어링 구현 상세 (2024–2026)

> 2026-08-13, Claude 딥리서치 (조사 에이전트 산출물 원문).
> 컬리 AI 푸드 어시스턴트 ② AI 챗봇(AgenticRAG) 설계용.
> 기존 global-food-chatbot-benchmark.md(기능/UX 수준)를 보완하는 **엔지니어링 구현 레벨** 조사.

**표기 규약**: `[사실]` = 출처 원문에 명시, `[사실·2차]` = 원문(접근 차단 등)을 2차 출처(InfoQ, ZenML LLMOps DB 등)로 확인, `[추론]` = 합리적 추정.
**참고**: DoorDash 기술블로그(careersatdoordash.com)는 봇 접근 차단(403)이라 상세는 미러 출처 병기.

---

## 1. 미국 4사(DoorDash, Instacart, Uber Eats, Amazon)의 챗봇/에이전트 내부 구조

### 1-1. DoorDash — "Ask DoorDash" (컬리 챗봇의 가장 직접적 참고 모델)

원문 시리즈: [Part 1](https://careersatdoordash.com/blog/building-doordash-assistant-an-engineering-overview/), [Part 2 Intelligence](https://careersatdoordash.com/blog/building-ask-doordash-part-two-intelligence/), [Part 3 Evaluation](https://careersatdoordash.com/blog/building-ask-doordash-part-three-evaluation/) / 미러: [InfoQ](https://www.infoq.com/news/2026/07/doordash-ai-ask-assistant/), [ZenML](https://www.zenml.io/llmops-database/scalable-evaluation-harness-for-multi-agent-conversational-ai-system)

- `[사실·2차]` **계층형 멀티에이전트**: Orchestrator가 도메인 에이전트(Restaurant Discovery, Grocery Shopping)로 라우팅, 제어권 회수·재라우팅 가능.
- `[사실·2차]` **MCP 공유 툴 레이어**: 카탈로그 검색·추천·장바구니·결제·주문이력·메모리를 기존 백엔드 위의 MCP 툴로 노출 — 비즈니스 로직은 프롬프트가 아니라 툴에. 여러 AI 표면이 통합 레이어 공유.
- `[사실·2차]` **결정적 액션 분리**: 장바구니 수정 같은 결정적 작업은 LLM 호출 없이 버전 관리 아티팩트 직접 갱신 — latency/비용 절감 핵심.
- `[사실·2차]` **3계층 메모리**: 장기(과거 행동 오프라인 추출 — 선호 요리, 식이 제한) / 세션 / 명시 발화 기반. 분산 SQL + 벡터 저장소, 시맨틱+키워드 결합 쿼리 플래닝, 2단계 semantic deletion. 메모리 적용 후 의도 오해 약 **-33%**.
- `[사실·2차]` **모델**: 초기 Claude Sonnet 계열 → Gemini Flash급 이관 테스트에서 품질 동등 + **latency -35%**.
- `[사실·2차]` **평가 하네스**: OTel 트레이스 → ClickHouse, 시뮬레이터 ~50 시나리오 × 8회 = 400대화/스윕, recorded tool fixtures로 외부 상태 고정 — 회귀 테스트 6시간+ → 약 20분. LLM 심판을 GEPA로 인간과 캘리브레이션, **일 2,000세션 자동 채점**. 품질 +8pt, 오류율 -50%.
- `[사실·2차]` **성과(7일)**: 그로서리 결제 전환 **+~24%**, 장바구니 크기 **+17%**, 단일 프롬프트 장바구니 구성 수동 대비 **~5배 빠름**.

**DoorDash MAGIC 논문** ([arXiv 2603.03565](https://arxiv.org/html/2603.03565v1)):
- `[사실]` Orchestrator + 서브에이전트(item-selection, quantity-adjustment, Search Agent, Cart Agent). **단일(monolithic) 에이전트에서 출발했다가 취약해져 분해형으로 진화**했다고 명시.
- `[사실]` **LLM 심판 루브릭 가중치**: Shopping Execution 50% / Personalization 20% / **Safety & Compliance 20%** / Conversational Quality 10%. 이진 Pass/Fail, 로그된 트레이스·확정 툴 액션·최종 장바구니 상태만 근거. GEPA 캘리브레이션으로 인간 일치율 84.1% → **91.4%**.
- `[사실]` **MAMuT**: 서브에이전트 개별 프롬프트 최적화(77.1%)가 아니라 프롬프트 번들 전체 공동 최적화(**84.7%** 통과율).
- `[사실]` 그로서리 특화 심판 기준: **대체(substitution)는 사용자가 승인한 경우에만 인정**, 수량은 가구 규모·레시피 비율 정합성 평가.

**DoorDash Dasher 지원 RAG 챗봇** ([원문](https://careersatdoordash.com/blog/large-language-modules-based-dasher-support-automation/) / [ZenML](https://www.zenml.io/llmops-database/rag-based-dasher-support-automation-with-llm-guardrails-and-quality-monitoring)):
- `[사실·2차]` RAG 6단계: 멀티턴 요약 → 유사 해결 사례 검색 → KB 검색 → 템플릿 생성 → 실시간 가드레일 → 오프라인 심판.
- `[사실·2차]` **2계층 가드레일**: 1차 저비용 시맨틱 유사도 검사(응답 vs KB, 유사도 >0.9면 즉시 발송) → 플래그된 것만 2차 LLM 평가. **모든 응답에 LLM 평가를 돌린 첫 시도는 응답 시간 2배로 폐기.**
- `[사실·2차]` **성과**: 환각 **-90%**, 중대 컴플라이언스 이슈 **-99%**. 핵심 동력은 모델 교체가 아니라 **입력 컨텍스트 구조화("case state layer") 11회 반복 개선** ([ByteByteGo](https://blog.bytebytego.com/p/how-doordash-built-a-testing-system)).
- `[사실·2차]` **시뮬레이션**: LLM 고객 역할 + Mock Server, **5분 내 200+ 대화**, 50+ 평가 항목 ([InfoQ](https://www.infoq.com/news/2026/03/doordash-llm-chatbot-simulator/)).

**DoorDash 음성 콜센터** ([AWS 사례](https://aws.amazon.com/solutions/case-studies/doordash-bedrock-case-study/)): `[사실]` Connect + Lex + Bedrock KB + **Claude 3 Haiku**(속도), 지연 ≤2.5초, 8주 구축.

**DoorDash 상품 지식그래프/검색** ([KG](https://careersatdoordash.com/blog/building-doordashs-product-knowledge-graph-with-large-language-models/), [검색](https://careersatdoordash.com/blog/how-doordash-leverages-llms-for-better-search-retrieval/)):
- `[사실·2차]` 골든셋 + OpenAI 임베딩 ANN → GPT-4 few-shot 실버 라벨 → 소형 사내 모델 파인튜닝(LoRA/QLoRA, 증류).
- `[사실·2차]` **후보 제약 엔티티 링킹**: ANN으로 상위 ~100개 후보만 검색, LLM은 그 안에서만 선택 강제 → 환각 **<1%**. head 쿼리는 배치 LLM, 롱테일은 임베딩/BM25/규칙 하이브리드.

### 1-2. Instacart — Intent Engine, 오프라인 우선 LLM 서빙

- `[사실]` **Ask Instacart**(2023.5, ChatGPT 기반): LLM은 기존 검색 스택을 대체하지 않고 그 위에 얹는 구조 ([출시](https://www.instacart.com/company/updates/bringing-inspirational-ai-powered-search-to-the-instacart-app-with-ask-instacart)).
- `[사실]` **오프라인 우선 LLM 서빙** ([원문](https://tech.instacart.com/supercharging-discovery-in-search-with-llms-556c585d4720)): 배치 LLM 생성 → KV 스토어 적재 → **LLM 생성 상품명을 기존 검색엔진에 재쿼리해 실제 상품으로 매핑** → 런타임은 캐시 조회만. 전환 이력 주입 프롬프트가 참여도 +18%.
- `[사실]` **Intent Engine** (2025.11, [원문](https://tech.instacart.com/building-the-intent-engine-how-instacart-is-revamping-query-understanding-with-llms-3ac8051ae7ac)):
  - **교사–학생 하이브리드**: 오프라인 교사 = head 쿼리에 고비용 RAG로 캐시+파인튜닝 데이터 생성. 온라인 학생 = **Llama-3-8B + LoRA**로 캐시 미스만 실시간 — **전체 쿼리의 ~2%만 실시간 추론, 98% 캐시**.
  - 파인튜닝 8B vs 프론티어: F1 95.7% vs 95.8% (동등). Latency: A100 ~700ms → LoRA 병합 -30% → **H100 300ms**.
  - 명시된 효과 서열: **파인튜닝 > 컨텍스트 엔지니어링(RAG) > 프롬프팅**.
- `[사실]` **Maple**(배치 LLM 플랫폼, [원문](https://tech.instacart.com/simplifying-large-scale-llm-processing-across-instacart-with-maple-63df4508d5be)): Temporal + S3 + Parquet, 사내 AI Gateway 경유, 실시간 대비 **비용 50% 절감**.
- `[사실]` **LACE**(챗봇 평가, [원문](https://company.instacart.com/tech-innovation/turbocharging-customer-support-chatbot-development-with-llm-based-automated-evaluation)): 5차원 이진 기준. 심판 3종 — 직접 / 자기반성 / **토론(debate: 비판 에이전트 vs 옹호 에이전트 + Judge 중재)** — 맥락 의존 기준에서 >90% 정확도. **자유 서술 평가 먼저, JSON 변환은 별도 단계**(형식 제약이 품질을 해침).
- `[사실]` **PARSE**(멀티모달 카탈로그 속성 추출, [원문](https://company.instacart.com/how-its-made/scaling-catalog-attribute-extraction-with-multi-modal-llms)): **함의(entailment) 자기검증의 첫 토큰 logit 확률을 신뢰도로 사용**, 저신뢰는 인간 감사 라우팅.

### 1-3. Uber / Uber Eats — Cart Assistant 상태 그래프

- `[사실]` **Uber Eats Cart Assistant** (2026, [원문](https://www.uber.com/us/en/blog/uber-cart-assistant/)) — 그로서리 장바구니 에이전트의 가장 상세한 공개 설계:
  - **멀티 프롬프트 상태 그래프**: ① 장바구니 계획(LLM 구조화 출력) → ② 후보 검색(**결정적 카탈로그 API**, 재고·가격 보강) → ③ LLM 관련성 루브릭 평가 → ④ **결정적 제약 집행**("우유 5달러 이하", "총 30달러 이하") → ⑤ 수량(구어체는 LLM 추론 + 결정적 산술) → ⑥ 가드레일 → ⑦ LLM 문구 → ⑧ 결정적 장바구니 조립.
  - **가드레일을 최종 검열이 아니라 그래프 각 단계에 내장**: 결정적 검사(스키마/가격/수량/재고) + LLM 검사(도메인 내 여부, 프롬프트 인젝션 저항, 문구 충실성).
  - Latency: 품목 병렬 배치 처리, 가드레일·문구 동시 실행, 단계별 모델 크기 혼용.
- `[사실]` **EAg-RAG**(Genie Agentic RAG 개선, [원문](https://www.uber.com/us/en/blog/enhanced-agentic-rag/)): PDF 로더가 테이블 파괴 → 정확도 정체. LLM 문서 보강(테이블→마크다운, 요약/FAQ 메타데이터), 전처리 에이전트(Query Optimizer + Source Identifier), **벡터 ∪ BM25 하이브리드**, 후처리(중복 제거 + 원문서 순 재정렬), LangGraph. 수용 가능 답변 +27%, 오답 조언 **-60%**.
- `[사실]` **GenAI Gateway** ([원문](https://www.uber.com/en-CA/blog/genai-gateway/)): OpenAI API 미러링 Go 서비스, **PII 자동 마스킹→응답 후 복원**, 비용 귀속. 월 ~1,600만 쿼리.

### 1-4. Amazon Rufus

- `[사실]` 커스텀 쇼핑 LLM + 다중 소스 RAG(리뷰·카탈로그·Q&A) + 피드백 RL + 스트리밍 ([Amazon Science](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus)). 모델이 마크업 지시를 인라인 생성하고 "hydration" 단계가 상품 카드·가격을 채움.
- `[사실]` Query Planner **300ms SLA**, Prime Day 분당 수백만 쿼리 ([AWS](https://aws.amazon.com/blogs/machine-learning/how-rufus-doubled-their-inference-speed-and-handled-prime-day-traffic-with-aws-ai-chips-and-parallel-decoding/)). 8만+ Inferentia/Trainium 칩, P99 첫 토큰 <1초.
- `[사실]` **에이전틱 전환**(2025, [AWS Bedrock](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock/)): 쿼리 복잡도에 따라 **자체 LLM / Nova / Claude Sonnet 라우팅**. **프롬프트 캐싱 + 병렬 툴 콜링이 latency 레버**. 예측 가능한 컨텍스트(주문 이력)는 사전 페치, 나머지는 모델 주도 툴 콜.
- `[추론]` 컬리가 이식할 요소: 스트리밍+하이드레이션 분리, 프롬프트 캐싱, 사전 페치/툴 콜 하이브리드.

---

## 2. Recipe-to-Cart 구현 방법

### 2-1. 재료 파싱

- `[사실]` NYT ingredient-phrase-tagger: CRF로 quantity/unit/name/comment 분해, ~13만+ 라벨 ([GitHub](https://github.com/nytimes/ingredient-phrase-tagger)).
- `[사실]` **최신 벤치마크** ([arXiv 2402.17447](https://arxiv.org/abs/2402.17447)): 재료 NER에서 파인튜닝 spaCy-transformer **F1 95.9–96%** 최고, **"LLM few-shot은 이 과제에서 형편없는(abysmal) 성능"** 명시.
- `[추론]` 재료 라인 구조 분해는 LLM 제로샷에 맡기지 말고 파인튜닝 태거(또는 구조화 출력 강제 파인튜닝 LLM)로.

### 2-2. 재료→SKU 매핑

- `[사실]` **Instacart 레시피 API 매칭 규약** ([문서](https://docs.instacart.com/developer_platform_api/guide/concepts/recipe)): `name`은 무게·수량·브랜드 뺀 **일반명**, `measurements[]`는 수량+단위 쌍 배열(첫 항목으로 수량 계산, 배열 전체로 단위 변환 시도), `filters`로 브랜드·건강 속성 제약.
- `[사실]` **Chicory 특허 US 12,026,765** ([특허](https://patents.google.com/patent/US12026765B2/en)): NER 추출 → 카탈로그 검색 → 실패 시 **n-gram 백오프**(바이그램/유니그램 분해 재검색) → 최고 랭크 선택. 300만+ 레시피 분류 체계로 중의성 해소("pepper" → 후추 vs 피망).
- `[사실]` **Whisk/Samsung Food 특허 US 12,387,249**: 팩 중량을 피드에 없으면 **상품명에서 NLP/정규식으로 복원**, 최종 랭킹 = 필요량·정확도·재고·가격 가중.
- `[사실]` **Walmart×Northfork**: 매장 단위 실시간 재료 매칭, 레시피→결제 **CTR 25%** ([사례](https://northfork.ai/cases/walmart-turns-thousands-of-recipes-into-shoppable-experiences)).
- `[추론]` **업계 합의 파이프라인**: ① 파싱(파인튜닝 태거) → ② 단위 정규화(밀도 테이블 부피→중량) → ③ 후보 검색(어휘+임베딩 ANN) → ④ 재고·가격·식이 필터 랭킹 → ⑤ 팩 사이즈 올림 나눗셈.

### 2-3. 검증된 실패 모드

- `[사실]` 품절 시 식이 라벨 무시한 자동 스왑, 요리를 망치는 대체(딜 피클→스위트 렐리시), 매장 단위 재고 미반영 ([SideChef 비교](https://www.sidechef.com/business/recipe-platform/shoppable-recipe-button-comparison), [Journal of Retailing 2022](https://www.sciencedirect.com/science/article/pii/S002243592200046X)).
- `[추론]` 추가 실패 클래스: 팬트리 상비품(소금·기름) 과잉 구매, 개수/중량/부피 비호환, 브랜드 오매칭.

---

## 3. 그로서리 도메인 특유 문제

### 3-1. 품절 대체재 추천

- `[사실]` **Instacart 대체 추천** ([원문](https://tech.instacart.com/how-instacart-uses-machine-learning-to-suggest-replacements-for-out-of-stock-products-8f80d03bb5af)):
  - **2단계 깔때기**: 후보 생성 4풀(과거 대체 참여 / 택소노미 / 진열 근접 / 시맨틱 유사) — 실제 선택의 >95% 커버 → Siamese 두 타워 랭킹(최중요 피처: **사이즈 차, 브랜드 유사, 이름 일치, 임베딩 거리**).
  - **앙상블**: `engagement × w + cold_start × (1−w)`, w = sigmoid(대체 시도 횟수) — ~400회부터 참여 모델 지배. 점수는 **승인 확률로 캘리브레이션**.
  - 스키마 교훈: `(원상품, 대체품)` → `(리테일러ID, 원상품, 대체품)` 변경으로 대체 이슈 유의 감소.
- `[사실]` **Walmart**: 수백 개 변수 실시간 고려, 고객 수용률 **>95%** ([공식](https://corporate.walmart.com/news/2021/06/24/headline-how-walmart-is-using-a-i-to-make-smarter-substitutions-in-online-grocery-orders)).
- `[사실]` DoorDash: LightGBM → 검색 행동 기반 딥러닝 임베딩 전환 ([원문](https://careersatdoordash.com/blog/evolving-doordashs-substitution-recommendations-algorithm/)).

### 3-2. 실시간 재고 grounding

- `[사실]` **Instacart 가용성 아키텍처** ([ML](https://tech.instacart.com/how-instacart-modernized-the-prediction-of-real-time-availability-for-hundreds-of-millions-of-items-59b2a82c89fe), [시스템](https://tech.instacart.com/instacarts-item-availability-architecture-solving-for-scale-and-consistency-f5661acb20a6)): G-T-R 계층 모델(General/Trending/Real-Time). head ~1%만 실시간 추론 — 비용 **-80%**. 가용성 점수를 RPC가 아니라 **DB 인제스트 → 검색 리트리벌 필터**로 사용. 낮은 점수면 **대체품 사전 선택 플로우 선제 트리거**.
- `[추론]` 공개된 패턴 공통점: **LLM이 재고를 "기억"하지 않고, 재고가 걸러진 후보만 본다** (Instacart식 검색 필터 / Uber식 결정적 API 주입+가드레일 재검증).

### 3-3. 수량/단위 애매성

- `[사실]` Instacart 스키마: 개당 / 중량당 / **가변 중량**(단위 구매+중량 과금, `par_weight` 추정 중량) ([문서](https://docs.instacart.com/connect/fulfillment_guide/concepts/product_quantity)). catch weight 관행, 허용 오차 특허(20oz ± 10%).
- `[사실(부재의 확인)]` "1단(bunch)" 류 단위 애매성 해소 ML 문헌은 사실상 없음 — 카탈로그 스키마와 허용 오차 규칙 수준. `[추론]` 컬리가 자체 데이터로 차별화 가능한 공백.

---

## 4. 공개 성과 지표와 실패/후퇴 사례

### 4-1. 성과

| 서비스 | 지표 |
|---|---|
| Amazon Rufus | 2025년 사용자 2.5억+, 사용자 구매 완료 확률 **+60%**, 연환산 증분 매출 **$10B+** ([Fortune](https://fortune.com/2025/11/02/amazon-rufus-ai-shopping-assistant-chatbot-10-billion-sales-monetization/)) |
| Ask DoorDash | 그로서리 결제 전환 +~24%, 장바구니 +17%, 구성 ~5배 고속화 ([InfoQ](https://www.infoq.com/news/2026/07/doordash-ai-ask-assistant/)) |
| DoorDash Dasher봇 | 환각 -90%, 컴플라이언스 이슈 -99% |
| Klarna(비식품) | 첫 달 상담 2/3 처리, 처리 11분→2분 ([공식](https://www.klarna.com/international/press/klarna-ai-assistant-handles-two-thirds-of-customer-service-chats-in-its-first-month/)) |
| 업계 | 2025 홀리데이 AI 추천 유입 전환율 +31% (Adobe) |

### 4-2. 실패/후퇴 원장

- `[사실]` **Klarna 후퇴**(2025.5): AI-우선이 "낮은 품질"을 낳았다고 CEO 인정, 인간 상담사 재고용 ([Fortune](https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment)). `[추론]` 분쟁·사기 상황의 "자신 있는 오답"은 컴플라이언스 문제.
- `[사실]` **ChatGPT 플러그인 세대 소멸**: Instacart·Albertsons 2023 플러그인은 플러그인 생태계 폐기(2024.4)와 함께 종료. Instacart는 2025.12 ChatGPT 내 앱으로 재진입.
- `[사실]` **McDonald's×IBM 음성 AI 중단**(2024.6): 정확도 80%대로 목표 95% 미달 ([CNBC](https://www.cnbc.com/2024/06/17/mcdonalds-to-end-ibm-ai-drive-thru-test.html)). 대조: **Wendy's FreshAI**는 인간 폴백 전제 + 자율 처리율 KPI로 확대. `[추론]` **완전 자율을 요구한 쪽은 죽고, 폴백 내장한 쪽이 살아남는 패턴.**
- `[사실]` **Woolworths "Olive" 사건**(2026): 챗봇이 인간 행세 → 반발 → 의인화 스크립트 제거 ([NBC](https://www.nbcnews.com/world/australia/supermarket-giant-reins-ai-assistant-claiming-human-rcna260932)).

---

## 5. 한국 사례 보강

- `[사실]` **네이버**: 쇼핑 인텔리전스(자체 커머스 LLM) + 탐색/비교/추천 서브 에이전트 멀티 에이전트 + 자사/외부 모델 하이브리드 공식 언급 ([보도자료](https://navercorp.com/media/pressReleasesDetail?seq=34353)). **DEVIEW 2021 AiTEMS 슬라이드** ([PDF](https://deview.naver.com/data/deview/session/attach/1_AiTEMS.pdf)): **추천 사유 제공 시 클릭 8배**; HyperCLOVA 실시간 호출은 계산량 문제로 포기하고 **LLM 오프라인 사전 생성→서빙 절충** — Instacart 오프라인 우선 패턴과 동일 결론을 4년 먼저 낸 국내 사례.
- `[사실]` **카카오**: AI 쇼핑메이트(선물하기 특화, 추천 이유 설명). 선물하기 거래액 ~10%가 AI 경유 보도 (검증 필요).
- `[사실]` **배민**: 메뉴뚝딱AI(리뷰 분석 큐레이션, 법률 검토 + 주기 검수 프로세스 명시, [원문](https://techblog.woowahan.com/16877/)), 물어보새(사내 Text-to-SQL, RAG+LangChain), 프롬프트를 "핵심 프로덕트 로직"으로 버전 관리 ([원문](https://techblog.woowahan.com/22839/)).
- `[사실]` **컬리 자체 자산**: 리뷰 LLM(CoT 검증 + 판정 근거 로그 기반 프롬프트 개선 루프, [원문](https://helloworld.kurly.com/blog/2024-review-llm-application/)), 배송 도메인 LLM Wiki+RAG(역색인/텍스트 임베딩/요약 임베딩 3방식 비교, [원문](https://helloworld.kurly.com/blog/2026-delivery-domain-rag/)), BERT4Rec 장바구니 추천.
- `[사실(부재)]` 쿠팡·GS리테일의 대화형 AI 기술 상세 공개 없음.

---

## 6. 컬리 챗봇에의 시사점 (전체 `[추론]`)

1. **단일 프롬프트 에이전트는 아무도 안 쓴다**: 공통 수렴 구조 = **결정적 코드가 돈·수량·제약·장바구니 조립 담당, LLM은 의도 이해·관련성 판단·문구만 담당**. "LLM이 필요한 단계 vs 결정적 API로 충분한 단계"의 분리가 1순위 설계 결정. (MAGIC: "monolithic에서 출발했다 취약해져 분해" — 단, 초기 규모에선 얕은 단일 루프에서 시작하는 게 맞고, 이 경고는 복잡도가 커질 때의 진화 방향)
2. **후보 제약(candidate-constrained) 생성이 검증된 환각 방지책**: LLM이 상품명을 자유 생성하는 경로를 원천 차단, 항상 검색된 SKU 후보 집합 내 선택으로 제한 (DoorDash 환각 <1%, Instacart 재쿼리 매핑).
3. **재고 grounding = "재고가 걸러진 후보만 보여주기"**: 가용성 점수를 검색 필터로 DB 조인(Instacart) 또는 결정적 API 주입+가드레일 재검증(Uber). 낮은 가용성 → 선제적 대체 제안 플로우.
4. **오프라인 사전계산 + 캐시가 지배적 경제학**: head 질의는 교사 LLM 배치 생성→검증→캐시 서빙, 롱테일·멀티턴만 실시간 (Instacart 98% 캐시, 네이버 2021 동일 결론). **보관법/폐기법은 상품 마스터의 정적 속성으로 배치 사전 구축**(PARSE식 logit 신뢰도 + 저신뢰 MD 검수)이 대화 시점 RAG보다 싸고 정확.
5. **모델 계층화**: 저지연=소형(Haiku급), 오케스트레이션=중형, 심판=최상위, 대량 배치=파인튜닝 소형 오픈모델. 프롬프트 캐싱 + 병렬 툴 콜이 latency 레버.
6. **재료 파싱은 LLM 제로샷 금지**: 파인튜닝 태거 F1 96% vs LLM few-shot "abysmal". 한국어 재료 표기("대파 1대", "두부 1/2모") 라벨셋 구축 필요 — 컬리 레시피 콘텐츠 보유가 유리한 지점.
7. **매칭 파이프라인**: 일반명 정규화 → 하이브리드 후보 검색 → n-gram 백오프 → 재고·가격·식이 필터 → 밀도 테이블 단위 환산 + 팩 사이즈 올림 나눗셈. "1단/1모/1팩"은 par_weight식 추정 중량 컬럼 신설 필요(공개 문헌 없는 공백 = 자체 해결).
8. **팬트리 상비품 처리 + 사용자 승인 없는 자동 대체 금지**를 초기 스펙에 (MAGIC 심판 루브릭에 명문화된 기준).
9. **대체재 추천은 Instacart 공식 이식**: cold-start(임베딩+속성)로 시작하되 **챗봇의 대체 제안 수락/거절을 처음부터 학습 신호로 로깅**하는 설계 필수.
10. **평가 플라이휠이 실질적 해자**: 페르소나 시뮬레이터 + 이진 pass/fail 루브릭(식품 안전은 별도 가중 — MAGIC Safety 20% 참조) + recorded tool fixtures 회귀 테스트가 기능 추가보다 우선순위 높음.
11. **가드레일은 2계층 비대칭**: 전 응답 저비용 임베딩 유사도 검사 → 플래그만 LLM 평가 (전 응답 LLM 평가 = 응답 시간 2배 실측). 최대 개선 동인은 모델이 아니라 **입력 컨텍스트 구조화 반복 개선**.
12. **성과 지표는 Rufus/DoorDash 방식**: 사용/비사용 구매 완료율 차이, N일 롤링 어트리뷰션, 장바구니 구성 소요 시간. 교훈 3종: **인간 폴백 내장, 자율 처리율은 목표가 아닌 관측 지표, 봇 정체성 투명하게**.
13. **국내 공백 = 기회**: "식품 도메인 지식(레시피·보관·폐기) × 커머스 재고 결합 대화 에이전트"의 국내 공개 선행 사례 없음. 툴 레이어를 처음부터 **MCP 등 표준 인터페이스로 설계**해 외부 어시스턴트(ChatGPT 앱 등) 노출 가능성을 열어두는 것이 장기적으로 유리.
