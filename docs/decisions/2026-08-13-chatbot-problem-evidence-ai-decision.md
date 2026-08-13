# 컬리 AI 푸드 어시스턴트 — 문제 정의·근거 신뢰도·AI 해결 방식 (권고안, 사용자 결정 대기)

> 2026-08-13, Claude 딥리서치 최종 산출물. **이 문서는 리서치 에이전트의 권고안이며,
> 아직 사용자가 확정한 결정이 아니다.** 사용자 검토 후 확정되면 이 머리말을 갱신한다.
> 딥리서치 결과(deep-01~05, 특히 [deep-02](../research/deep-02-grocery-chatbot-engineering.md))를
> "어떤 문제가 있고 → 근거는 얼마나 신뢰할 수 있고 → AI로 어떻게 해결하는가" 구조로 재구성한 것.
> 본문이 검증 대상으로 언급하는 '완성 장바구니 코파일럿' 초안
> ([basket-copilot-proposal-draft.md](../product/basket-copilot-proposal-draft.md))은
> **사용자가 아니라 리서치 에이전트가 작성한 것**이다 — 해당 문서의 머리말 참조.
>
> 신뢰도 표기: **높음** = 해당 기업 1차 엔지니어링 블로그·논문·특허·공식 문서 /
> **중간** = 2차 미러(InfoQ·ZenML 등)·언론 보도·선택효과가 섞인 자사 발표 / **낮음** = 추론·미검증.

---

## 한 줄 제안

레시피·보관법·폐기법·목적 기반 장보기 질문에 답하는 컬리 푸드 어시스턴트를, "LLM이 상품·재고·사실을 자유 생성하지 못하게 막는" 검증된 4개 엔지니어링 패턴(후보 제약 생성, 오프라인 사전계산+캐시, 결정적 검증 레이어, 캘리브레이션된 평가 플라이휠) 위에 AgenticRAG로 구축한다.

---

## 문제와 근거 (핵심 섹션)

### 문제 1. 자연어 목적/레시피를 판매 가능한 SKU 목록으로 바꾸는 것이 이 제품의 기술적 본체다 — 그리고 이 문제는 LLM 단독으로 풀리지 않는다

- **관찰된 문제**: "4인 한식 저녁"이나 레시피 1건을 장바구니로 바꾸려면 ① 재료 라인 파싱 ② 재료→SKU 매핑 ③ 수량/단위→팩 사이즈 환산의 3단계가 필요하고, 각 단계에 문서화된 실패 모드가 있다.
- **근거**:
  - 재료 라인 구조 분해(이름/수량/단위/상태)는 파인튜닝 모델이 macro-F1 95.9~96.04%를 내는 반면, **LLM few-shot 프롬프팅은 "abysmal"(형편없음)이라고 논문에 명시** — [arXiv 2402.17447](https://arxiv.org/abs/2402.17447) · **신뢰도 높음(피어리뷰 논문)**
  - Instacart는 레시피 API 계약에서 매칭 입력을 "브랜드·중량 없는 일반명"으로 강제하고, 수량은 복수 `measurements` 배열로 받아 단위 변환을 시도 — 즉 파싱 정규화가 안 되면 매칭이 무너진다는 것을 계약으로 못박음 — [Instacart 공식 문서](https://docs.instacart.com/developer_platform_api/guide/concepts/recipe) · **높음**
  - 매칭 실패 시 n-gram 백오프로 재검색하고, 레시피 문맥으로 "pepper"류 중의성을 해소하는 파이프라인이 특허로 공개 — [Chicory 특허 US12026765](https://patents.google.com/patent/US12026765B2/en) · **높음(특허 원문)**
  - 팩 사이즈가 피드에 없으면 상품명에서 정규식/NLP로 복원하고, 필요량·재고·가격 가중으로 최종 랭킹 — [Whisk/Samsung Food 특허 US12387249](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12387249) · **높음**
  - "1단·1모·1팩" 같은 단위 애매성을 다룬 ML 공개 문헌은 사실상 부재(스키마 수준 해법만 존재: Instacart `par_weight` — [문서](https://docs.instacart.com/connect/fulfillment_guide/concepts/product_quantity)) · **높음(부재의 확인)**
- **AI 해결 방식**: 한국어 재료 표기용 소규모 라벨셋으로 파인튜닝한 파서(LLM 제로샷 금지) → 하이브리드(어휘+임베딩) 후보 검색 → 실패 시 n-gram 백오프 → 상품 마스터에 `par_weight`(추정 중량) 컬럼 신설 후 올림 나눗셈. 컬리는 자체 레시피 콘텐츠와 정규적인 상품명 중량 표기("300g")를 보유해 이 파이프라인 구축에 구조적으로 유리하다(**낮음 — 추론**).

### 문제 2. LLM이 상품·가격·재고를 지어내는 환각은 "모델 선택"이 아니라 "후보 제약 + 컨텍스트 구조화"로 잡는다

- **관찰된 문제**: 식품 커머스에서 존재하지 않는 SKU·가격·보관법을 생성하면 신뢰 붕괴와 안전 리스크로 직결된다.
- **근거**:
  - DoorDash: 택소노미 후보 ~100개를 ANN으로 먼저 뽑고 LLM은 **그 안에서만 선택**하게 강제 → 환각 <1% — [원문](https://careersatdoordash.com/blog/how-doordash-leverages-llms-for-better-search-retrieval/)(봇 차단), [ZenML 미러](https://www.zenml.io/llmops-database/llms-for-enhanced-search-retrieval-and-query-understanding) · **중간(2차 미러, 상세 일치)**
  - Instacart: LLM이 생성한 상품 아이디어를 **기존 검색엔진에 재쿼리해 실제 상품으로만 매핑** 후 노출 — [원문](https://tech.instacart.com/supercharging-discovery-in-search-with-llms-556c585d4720) · **높음**
  - Uber Eats Cart Assistant: 후보 검색은 결정적 카탈로그 API가 수행하고, 가드레일을 최종 검열이 아닌 **상태 그래프 각 단계에 내장**(스키마 검증, 가격·수량·재고, 프롬프트 인젝션, 카탈로그 대비 문구 충실성) — [원문](https://www.uber.com/us/en/blog/uber-cart-assistant/) · **높음**
  - DoorDash Dasher 지원봇: 환각 90% 감소의 최대 동인은 모델 교체가 아니라 원시 로그를 구조화 중간 표현으로 바꾸는 "case state layer"의 11회 반복 개선 — [원문](https://careersatdoordash.com/blog/large-language-modules-based-dasher-support-automation/), [ByteByteGo 미러](https://blog.bytebytego.com/p/how-doordash-built-a-testing-system) · **중간**
- **AI 해결 방식**: 초안의 "AI가 담당하지 않을 일"(SKU·가격·재고 비생성, authoritative catalog 통과 후보 내 선택)은 업계 검증 패턴과 정확히 일치하며 그대로 유지. 추가할 것은 ① 보관법/폐기법 답변에 "근거 문서 없는 생성 금지" 강제(식품 안전은 컴플라이언스 항목), ② 컨텍스트 구조화(상품·재고·사용자 상태를 정제된 중간 표현으로) 반복 개선을 로드맵에 명시.

### 문제 3. 실시간 재고 grounding은 "LLM에게 재고를 알려주는" 문제가 아니라 "재고가 걸러진 후보만 보여주는" 문제다

- **근거**:
  - Instacart: 리테일러 재고 피드는 하루 ~1회뿐이라 쇼퍼 픽업 신호로 가용성 점수(0.0~1.0)를 예측(G-T-R 계층 모델)하고, 이 점수를 RPC가 아니라 **DB에 인제스트해 검색 리트리벌 단계의 필터**로 사용; head 1%만 실시간 갱신하는 계층화로 비용 80% 절감; 점수가 낮으면 고객이 탐색하는 동안 **대체안을 선제 제시** — [ML 파트](https://tech.instacart.com/how-instacart-modernized-the-prediction-of-real-time-availability-for-hundreds-of-millions-of-items-59b2a82c89fe), [시스템 파트](https://tech.instacart.com/instacarts-item-availability-architecture-solving-for-scale-and-consistency-f5661acb20a6) · **높음**
  - "실시간 재고→LLM 컨텍스트" 엔드투엔드를 공개한 리테일러는 없음 · **높음(부재의 확인)**
- **AI 해결 방식**: 초안의 "주기적 snapshot + 담기 직전 기존 API 재검증" MVP 설계는 이 패턴과 정합적이며 타당. 컬리는 자체 물류(WMS)를 보유해 Instacart보다 재고 신호가 정확하므로, MVP 이후 가용성 점수를 검색 필터로 통합하는 경로가 자연스럽다(**낮음 — 추론**).

### 문제 4. 품절 대체는 "개별 유사상품"이 아니라 "승인 확률로 캘리브레이션된 랭킹 + 목적 보존"이며, 청사진이 공개되어 있다

- **근거**:
  - Instacart 대체 추천: 4풀 후보 생성(과거 대체 승인 데이터/카테고리/진열 근접/시맨틱; 실제 선택의 >95% 포함) → 두 타워 랭킹(최중요 피처: **사이즈 차, 브랜드 유사도, 식이 속성**) → 데이터 축적 시 참여 점수로 시그모이드 전환하는 앙상블; 점수를 "고객 승인 확률"로 캘리브레이션 — [원문](https://tech.instacart.com/how-instacart-uses-machine-learning-to-suggest-replacements-for-out-of-stock-products-8f80d03bb5af) · **높음**
  - Walmart: 실시간 수백 변수 + 고객 사전 승인 피드백 루프로 **수용률 >95%** — [Walmart 공식](https://corporate.walmart.com/news/2021/06/24/headline-how-walmart-is-using-a-i-to-make-smarter-substitutions-in-online-grocery-orders) · **중간(자사 발표 수치)**
  - DoorDash MAGIC 논문: "사용자 승인 없는 대체는 실패"를 LLM 심판 루브릭에 명문화; 수량은 가구 규모·레시피 비율 정합성으로 평가 — [arXiv 2603.03565](https://arxiv.org/html/2603.03565v1) · **높음**
  - 승인 없는 자동 스왑·식이 라벨 무시가 대표 실패 모드로 문서화 — [Journal of Retailing 2022](https://www.sciencedirect.com/science/article/pii/S002243592200046X) · **높음**
- **AI 해결 방식**: 컬리는 대체 승인 로그가 없으므로 cold-start(임베딩+속성)로 시작하되, **챗봇의 대체 제안 수락/거절을 첫날부터 학습 신호로 로깅**하는 설계가 필수. "품절의 독립 사업가치는 내부 OOS 노출률 확인 전 확정 불가"라는 초안의 유보는 타당 — 단, 위 근거는 "만들 경우의 방법"을 확정해 주므로 설계 리스크는 낮다.

### 문제 5. 실시간 LLM 호출 중심 설계는 비용·latency에서 지고, 승자들은 전부 "오프라인 사전계산 + 캐시"로 갔다

- **근거**:
  - Instacart Intent Engine: 쿼리 이해의 **98%를 캐시**로, 2%만 LoRA 파인튜닝 Llama-3-8B 실시간(H100에서 300ms; 프론티어 모델과 F1 동등 95.7 vs 95.8); 명시된 서열 "파인튜닝 > RAG > 프롬프팅"; 배치 플랫폼 Maple은 실시간 대비 비용 50% 절감 — [Intent Engine 원문](https://tech.instacart.com/building-the-intent-engine-how-instacart-is-revamping-query-understanding-with-llms-3ac8051ae7ac), [Maple 원문](https://tech.instacart.com/simplifying-large-scale-llm-processing-across-instacart-with-maple-63df4508d5be) · **높음**
  - 네이버도 2021년 동일 결론: "전 사용자 실시간 HyperCLOVA 호출은 계산량 문제로 불가" → LLM으로 오프라인 사전 생성 후 서빙 — [DEVIEW AiTEMS 슬라이드 PDF](https://deview.naver.com/data/deview/session/attach/1_AiTEMS.pdf) · **높음**
  - Amazon Rufus의 latency 레버: Query Planner 300ms SLA, 프롬프트 캐싱, 병렬 툴 콜, 예측 가능한 컨텍스트는 사전 페치 — [AWS Bedrock 블로그](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock/) · **높음**
- **AI 해결 방식**: 보관법·폐기법은 상품 마스터에 붙는 **정적 속성이므로 대화 시점 RAG가 아니라 배치 사전 추출**(Instacart PARSE 방식: 추출 → 함의 자기검증의 첫 토큰 logit을 신뢰도로 → 저신뢰만 MD 검수 — [원문](https://company.instacart.com/how-its-made/scaling-catalog-attribute-extraction-with-multi-modal-llms) · **높음**)로 구축. 초안의 "p95 3초, 추론 변동비 < 공헌이익" 기준은 이 구조여야 달성 가능하다(**낮음 — 추론**). 모델은 단일 고정이 아니라 계층화: 오케스트레이션=중형(DoorDash는 Sonnet급→Flash급 이관으로 latency -35% — [InfoQ](https://www.infoq.com/news/2026/07/doordash-ai-ask-assistant/) · **중간**), 심판=최상위 추론 모델, 배치=파인튜닝 소형 모델.

### 문제 6. 품질을 결정하는 것은 기능이 아니라 평가 플라이휠이고, 이것이 없는 챗봇들이 실제로 후퇴했다

- **근거(성공 측)**:
  - DoorDash: LLM이 고객 역할을 하는 시뮬레이터(과거 상담 로그에서 페르소나 마이닝, Mock Server, 이진 pass/fail 정책 평가)로 **5분에 200+ 대화**, 일 2,000세션 자동 채점, 심판은 인간 라벨과 캘리브레이션 — [원문](https://careersatdoordash.com/blog/doordash-simulation-evaluation-flywheel-to-develop-llm-chatbots-at-scale/), [InfoQ](https://www.infoq.com/news/2026/03/doordash-llm-chatbot-simulator/) · **중간**
  - DoorDash MAGIC: 루브릭 가중치 Shopping Execution 50% / Personalization 20% / **Safety & Compliance 20%** / Conversational 10%; GEPA 최적화로 심판-인간 일치 84.1→91.4% — [arXiv 2603.03565](https://arxiv.org/html/2603.03565v1) · **높음**
  - Instacart LACE: "비판적 고객 vs 옹호 상담사" 토론형 심판이 맥락 의존 기준에서 >90% 정확도 — [원문](https://company.instacart.com/tech-innovation/turbocharging-customer-support-chatbot-development-with-llm-based-automated-evaluation) · **높음**
  - 가드레일은 2계층 비대칭(전 응답 임베딩 유사도 검사 → 플래그만 LLM 평가; 전수 LLM 평가는 응답시간 2배로 실측 후 폐기) — DoorDash · **중간**
- **근거(실패 측)**:
  - Klarna: "700 FTE 상당" 발표([공식](https://www.klarna.com/international/press/klarna-ai-assistant-handles-two-thirds-of-customer-service-chats-in-its-first-month/)) 후 2025년 "낮은 품질" 인정, 인간 상담 복원 — [Fortune](https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment) · **중간(언론, 복수 매체 일치)**
  - McDonald's×IBM 드라이브스루: 정확도 80%대에서 중단 vs Wendy's: 인간 폴백 내장 + "자율 처리율 86%"를 KPI로 삼아 확대 — [CNBC](https://www.cnbc.com/2024/06/17/mcdonalds-to-end-ibm-ai-drive-thru-test.html), [Forbes](https://www.forbes.com/sites/maribellopez/2025/01/15/wendys-serves-up-generative-ai-to-boost-its-customer-experience/) · **중간**
  - 2023년 리테일러 자체 GPT 챗봇 코호트(Ask Instacart, Carrefour Hopla, ChatGPT 플러그인)는 대부분 조용히 흡수·소멸 — [플러그인 폐기](https://www.dragapp.com/blog/what-happened-to-chatgpt-plugins/), [Instacart ChatGPT 앱 재진입](https://www.instacart.com/company/pressreleases/instacart-app-launches-in-openai-chatgpt) · **중간**
- **AI 해결 방식**: 초안의 성공 기준("알레르기·안전 허위 정보 0건, 사실 오류 0.5% 미만")을 측정할 수단이 곧 이 플라이휠이다. **출시 전 필수 3종**: ① CS 로그 기반 페르소나 시뮬레이터 ② 이진 루브릭(안전을 MAGIC처럼 별도 20% 가중) ③ 툴 픽스처 기반 회귀 테스트. 완전 자동화를 목표로 하지 말고 인간 폴백을 설계에 내장(Klarna/McDonald's 교훈).

---

## '완성 장바구니 코파일럿' 초안에 대한 리서치 기반 검증 소견

- **"Instacart가 실재고 기반 완성 장바구니 assistant를 공개"** — 확인되며, 더 강한 근거가 있다: DoorDash Ask DoorDash의 7일 프로덕션 평가에서 그로서리 결제 전환 +~24%, 장바구니 +17%, 단일 프롬프트 장바구니 구성 ~5배 고속화 — [InfoQ](https://www.infoq.com/news/2026/07/doordash-ai-ask-assistant/) · **중간(2차, 단일 출처)**. 단 이것도 무작위 배정 여부가 불명확해 선택효과 주의는 동일하게 적용.
- **"Rufus 구매완료 +60%, Walmart Sparky AOV +35%는 선택효과 주의"** — 타당한 유보. 보완 사실: Rufus는 7일 롤링 어트리뷰션의 자사 산정 지표임을 명시 — [Fortune](https://fortune.com/2025/11/02/amazon-rufus-ai-shopping-assistant-chatbot-10-billion-sales-monetization/) · **중간**. 초안의 3군 A/B(Control/Non-AI Wizard/AI Copilot) 설계는 업계 공개 지표들이 갖지 못한 인과 식별을 확보하는 올바른 방법이다.
- **"basket optimizer로 수량·예산 계산"** — Uber Cart Assistant가 정확히 이 분리를 구현: 제약 집행("우유 5달러 이하", "총 30달러 이하")과 수량 산술은 **결정적 코드**, LLM은 의도·관련성·문구만 — [원문](https://www.uber.com/us/en/blog/uber-cart-assistant/) · **높음**. 구현 개요에 "LLM 단계 vs 결정적 단계"의 경계선을 명시할 것을 권고.
- **"검증된 수백 개 SKU로 시작"** — DoorDash MAGIC이 monolithic 에이전트로 시작했다가 취약해져 분해했다고 논문에 명시([arXiv 2603.03565](https://arxiv.org/html/2603.03565v1)) — 좁은 범위 + 분해된 구조로 시작하는 초안의 방향과 일치.
- **누락 보완 제안 1 — 레시피/보관법/폐기법 콘텐츠 레이어**: 완성 장바구니의 재료 분해 정확도는 문제 1의 파싱·매칭 파이프라인이 결정하므로, "우선 Job 300~500 SKU"에 대한 재료 표기 정규화·par_weight 데이터 구축을 예상 산출물에 추가해야 한다.
- **누락 보완 제안 2 — 툴 레이어 표준화**: Instacart·Carrefour 궤적(자체 챗봇 소멸 → ChatGPT 내 커머스 표면 재진입)과 DoorDash의 MCP 공유 툴 레이어를 볼 때, 카탈로그 검색·장바구니 API를 MCP 등 표준 인터페이스로 설계해 두면 외부 어시스턴트(ChatGPT 커머스, 네이버 에이전트) 노출 옵션이 열린다 · **낮음(전략적 추론)**.
- **경쟁 공백 확인**: 네이버 쇼핑 AI 에이전트는 멀티 에이전트+자체 커머스 LLM("쇼핑 인텔리전스")으로 진행 중이나 식품 특화(레시피·보관·폐기·목적 기반 장보기)는 미커버([네이버 보도자료](https://navercorp.com/media/pressReleasesDetail?seq=34353) · **높음**); 쿠팡·GS리테일은 대화형 AI 기술 공개 자체가 없음 · **높음(부재의 확인)**.

---

## 다음 단계 (리서치가 추가한 것만)

1. **내부 데이터로 확인할 가설 2건 추가**: ① 컬리 검색 로그에서 "목적형 쿼리"(집들이, 이유식, 캠핑 등)의 비중과 그 쿼리의 이탈률 — 문제 1의 사업 규모를 정량화 ② 내부 OOS 노출률과 그로 인한 결제 이탈 — 문제 4의 우선순위 결정.
2. **가장 작은 기술 검증(초안의 A/B와 병행 가능)**: 우선 Job의 레시피 20건에 대해 "파인튜닝 파서 vs LLM 제로샷"의 재료 파싱 정확도와 "후보 제약 vs 자유 생성"의 SKU 매핑 정확도를 오프라인 비교 — 문제 1·2의 패턴이 컬리 데이터에서도 성립하는지 2주 내 확인 가능.
3. **평가 플라이휠 최소 버전을 A/B 이전에 구축**: 이진 루브릭 30~50개(안전 별도 가중) + CS 로그 페르소나 10종 + LLM 심판의 인간 일치율 측정. 성공 기준의 "안전 오류 0건, 사실 오류 0.5% 미만"은 이것 없이는 측정 불가.

---

## 근거 링크 전체 목록 (신뢰도별)

**높음 (1차 출처)**
- [Instacart — 대체 추천 시스템](https://tech.instacart.com/how-instacart-uses-machine-learning-to-suggest-replacements-for-out-of-stock-products-8f80d03bb5af) / [가용성 아키텍처](https://tech.instacart.com/instacarts-item-availability-architecture-solving-for-scale-and-consistency-f5661acb20a6) / [가용성 ML](https://tech.instacart.com/how-instacart-modernized-the-prediction-of-real-time-availability-for-hundreds-of-millions-of-items-59b2a82c89fe) / [Intent Engine](https://tech.instacart.com/building-the-intent-engine-how-instacart-is-revamping-query-understanding-with-llms-3ac8051ae7ac) / [LLM 검색 디스커버리](https://tech.instacart.com/supercharging-discovery-in-search-with-llms-556c585d4720) / [Maple](https://tech.instacart.com/simplifying-large-scale-llm-processing-across-instacart-with-maple-63df4508d5be) / [LACE 평가](https://company.instacart.com/tech-innovation/turbocharging-customer-support-chatbot-development-with-llm-based-automated-evaluation) / [PARSE](https://company.instacart.com/how-its-made/scaling-catalog-attribute-extraction-with-multi-modal-llms) / [레시피 API](https://docs.instacart.com/developer_platform_api/guide/concepts/recipe) / [수량 스키마](https://docs.instacart.com/connect/fulfillment_guide/concepts/product_quantity)
- [Uber — Cart Assistant](https://www.uber.com/us/en/blog/uber-cart-assistant/) / [EAg-RAG](https://www.uber.com/us/en/blog/enhanced-agentic-rag/) / [GenAI Gateway](https://www.uber.com/en-CA/blog/genai-gateway/) / [Genie](https://www.uber.com/us/en/blog/genie-ubers-gen-ai-on-call-copilot/)
- [DoorDash MAGIC 논문 (arXiv 2603.03565)](https://arxiv.org/html/2603.03565v1) / [재료 NER 논문 (arXiv 2402.17447)](https://arxiv.org/abs/2402.17447) / [Chicory 특허](https://patents.google.com/patent/US12026765B2/en) / [Whisk 특허](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12387249)
- [Amazon Science — Rufus 기술](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus) / [AWS — Rufus Bedrock 에이전틱](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock/) / [AWS — 8만 칩 추론 인프라](https://aws.amazon.com/blogs/machine-learning/scaling-rufus-the-amazon-generative-ai-powered-conversational-shopping-assistant-with-over-80000-aws-inferentia-and-aws-trainium-chips-for-prime-day/)
- [네이버 쇼핑 AI 에이전트 보도자료](https://navercorp.com/media/pressReleasesDetail?seq=34353) / [DEVIEW AiTEMS PDF](https://deview.naver.com/data/deview/session/attach/1_AiTEMS.pdf) / [Walmart smart substitutions](https://corporate.walmart.com/news/2021/06/24/headline-how-walmart-is-using-a-i-to-make-smarter-substitutions-in-online-grocery-orders) / [Journal of Retailing 대체 연구](https://www.sciencedirect.com/science/article/pii/S002243592200046X)

**중간 (2차 미러·언론·자사 발표 지표)**
- [InfoQ — Ask DoorDash 성과](https://www.infoq.com/news/2026/07/doordash-ai-ask-assistant/) / [InfoQ — 시뮬레이터](https://www.infoq.com/news/2026/03/doordash-llm-chatbot-simulator/) / [ZenML — Dasher 지원봇](https://www.zenml.io/llmops-database/rag-based-dasher-support-automation-with-llm-guardrails-and-quality-monitoring) / [ZenML — DoorDash 검색 QU](https://www.zenml.io/llmops-database/llms-for-enhanced-search-retrieval-and-query-understanding) / [ByteByteGo — 시뮬레이션](https://blog.bytebytego.com/p/how-doordash-built-a-testing-system)
- [Fortune — Rufus $10B](https://fortune.com/2025/11/02/amazon-rufus-ai-shopping-assistant-chatbot-10-billion-sales-monetization/) / [Klarna 공식 발표](https://www.klarna.com/international/press/klarna-ai-assistant-handles-two-thirds-of-customer-service-chats-in-its-first-month/) / [Fortune — Klarna 후퇴](https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment) / [CNBC — McDonald's 중단](https://www.cnbc.com/2024/06/17/mcdonalds-to-end-ibm-ai-drive-thru-test.html) / [Forbes — Wendy's 확대](https://www.forbes.com/sites/maribellopez/2025/01/15/wendys-serves-up-generative-ai-to-boost-its-customer-experience/) / [ChatGPT 플러그인 폐기](https://www.dragapp.com/blog/what-happened-to-chatgpt-plugins/) / [Instacart ChatGPT 앱](https://www.instacart.com/company/pressreleases/instacart-app-launches-in-openai-chatgpt)

(DoorDash 원문 URL들은 봇 접근이 차단되어 있으나 브라우저에서는 열림: [Dasher 지원봇](https://careersatdoordash.com/blog/large-language-modules-based-dasher-support-automation/), [Ask DoorDash Part 1](https://careersatdoordash.com/blog/building-doordash-assistant-an-engineering-overview/), [대체 추천](https://careersatdoordash.com/blog/evolving-doordashs-substitution-recommendations-algorithm/) — 팀 공유 시 원문 직접 확인 권장.)
