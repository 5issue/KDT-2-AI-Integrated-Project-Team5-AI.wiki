# 딥리서치 2b — 구현사례 근거의 신뢰도 등급 재구성 (deep-02 부록)

> 2026-08-13. deep-02와 동일한 조사 에이전트가 산출한 2차 정리본.
> 같은 근거를 "문제 정의 → 근거+신뢰도 등급(높음/중간/낮음) → AI 해결 방식"으로 재구성.
> **주의**: 본문이 언급하는 "사용자가 제시한 '완성 장바구니 코파일럿' 문서"는 사용자가
> 제시한 것이 아니라 **에이전트가 가정 후 스스로 작성한 초안**이다
> ([docs/product/basket-copilot-proposal-draft.md](../product/basket-copilot-proposal-draft.md), 검토 대기).
> 정리본의 최종판은 [docs/decisions/2026-08-13-chatbot-problem-evidence-ai-decision.md](../decisions/2026-08-13-chatbot-problem-evidence-ai-decision.md)
> (권고안, 사용자 결정 대기) — 그쪽을 먼저 읽는다.

---

신뢰도 표기: **높음** = 해당 기업 1차 엔지니어링 블로그·논문·특허·공식 문서 / **중간** = 2차 미러(InfoQ·ZenML 등)·언론 보도·선택효과가 섞인 자사 발표 / **낮음** = 추론·미검증.

## 한 줄 제안

레시피·보관법·폐기법·목적 기반 장보기 질문에 답하는 컬리 푸드 어시스턴트를, "LLM이 상품·재고·사실을 자유 생성하지 못하게 막는" 검증된 4개 엔지니어링 패턴(후보 제약 생성, 오프라인 사전계산+캐시, 결정적 검증 레이어, 캘리브레이션된 평가 플라이휠) 위에 AgenticRAG로 구축한다.

---

## 문제와 근거

### 문제 1. 자연어 목적/레시피 → 판매 가능한 SKU 목록 변환이 기술적 본체 — LLM 단독으로 안 풀린다

- **관찰된 문제**: "4인 한식 저녁"이나 레시피 1건을 장바구니로 바꾸려면 ① 재료 라인 파싱 ② 재료→SKU 매핑 ③ 수량/단위→팩 사이즈 환산의 3단계가 필요하고, 각 단계에 문서화된 실패 모드가 있다.
- **근거**:
  - 재료 라인 구조 분해는 파인튜닝 모델 macro-F1 95.9~96.04%, **LLM few-shot은 "abysmal" 명시** — [arXiv 2402.17447](https://arxiv.org/abs/2402.17447) · **높음(피어리뷰)**
  - Instacart 레시피 API: 매칭 입력을 "브랜드·중량 없는 일반명"으로 강제, 수량은 복수 `measurements` 배열 — 파싱 정규화가 안 되면 매칭이 무너짐을 계약으로 못박음 — [공식 문서](https://docs.instacart.com/developer_platform_api/guide/concepts/recipe) · **높음**
  - 매칭 실패 시 n-gram 백오프 + 레시피 문맥 중의성 해소 — [Chicory 특허 US12026765](https://patents.google.com/patent/US12026765B2/en) · **높음**
  - 팩 사이즈가 피드에 없으면 상품명에서 정규식/NLP 복원 — [Whisk 특허 US12387249](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12387249) · **높음**
  - "1단·1모·1팩" 단위 애매성의 ML 공개 문헌은 사실상 부재(스키마 해법만: Instacart `par_weight`) · **높음(부재의 확인)**
- **AI 해결 방식**: 한국어 재료 표기용 라벨셋 파인튜닝 파서(제로샷 금지) → 하이브리드 후보 검색 → n-gram 백오프 → 상품 마스터 `par_weight` 컬럼 신설 후 올림 나눗셈. 컬리는 자체 레시피 콘텐츠 + 정규적 상품명 중량 표기("300g") 보유로 구조적 유리(**낮음 — 추론**).

### 문제 2. 환각은 "모델 선택"이 아니라 "후보 제약 + 컨텍스트 구조화"로 잡는다

- **근거**:
  - DoorDash: 후보 ~100개 ANN → LLM은 **그 안에서만 선택** → 환각 <1% — [ZenML 미러](https://www.zenml.io/llmops-database/llms-for-enhanced-search-retrieval-and-query-understanding) · **중간(2차)**
  - Instacart: LLM 생성 상품 아이디어를 **기존 검색엔진에 재쿼리해 실제 상품으로만 매핑** — [원문](https://tech.instacart.com/supercharging-discovery-in-search-with-llms-556c585d4720) · **높음**
  - Uber Cart Assistant: 후보 검색은 결정적 API, 가드레일을 **상태 그래프 각 단계에 내장** — [원문](https://www.uber.com/us/en/blog/uber-cart-assistant/) · **높음**
  - DoorDash Dasher봇: 환각 -90%의 최대 동인 = "case state layer" 11회 반복 개선 — [ByteByteGo](https://blog.bytebytego.com/p/how-doordash-built-a-testing-system) · **중간**
- **AI 해결 방식**: "SKU·가격·재고 비생성, 후보 내 선택"은 업계 검증 패턴과 일치 — 유지. 추가: ① 보관법/폐기법 "근거 문서 없는 생성 금지" 강제, ② 컨텍스트 구조화 반복 개선을 로드맵에 명시.

### 문제 3. 재고 grounding = "재고가 걸러진 후보만 보여주기"

- **근거**: Instacart — 쇼퍼 픽업 신호로 가용성 점수 예측(G-T-R), 점수를 **DB 인제스트 → 검색 필터**로 사용, head 1%만 실시간(비용 -80%), 낮은 점수 시 **대체안 선제 제시** — [ML](https://tech.instacart.com/how-instacart-modernized-the-prediction-of-real-time-availability-for-hundreds-of-millions-of-items-59b2a82c89fe), [시스템](https://tech.instacart.com/instacarts-item-availability-architecture-solving-for-scale-and-consistency-f5661acb20a6) · **높음**. "실시간 재고→LLM 컨텍스트" 엔드투엔드 공개는 없음 · **높음(부재)**
- **AI 해결 방식**: MVP는 "주기적 snapshot + 담기 직전 API 재검증"으로 충분히 정합적. 이후 가용성 점수의 검색 필터 통합 경로(**낮음 — 추론**).

### 문제 4. 품절 대체 = "승인 확률로 캘리브레이션된 랭킹 + 목적 보존" (청사진 공개됨)

- **근거**:
  - Instacart: 4풀 후보(>95% 커버) → 두 타워 랭킹(사이즈 차·브랜드·식이 속성) → 참여 점수 시그모이드 앙상블, 점수 = 승인 확률 캘리브레이션 — [원문](https://tech.instacart.com/how-instacart-uses-machine-learning-to-suggest-replacements-for-out-of-stock-products-8f80d03bb5af) · **높음**
  - Walmart: 수용률 >95% — [공식](https://corporate.walmart.com/news/2021/06/24/headline-how-walmart-is-using-a-i-to-make-smarter-substitutions-in-online-grocery-orders) · **중간(자사 수치)**
  - DoorDash MAGIC: "사용자 승인 없는 대체는 실패"를 심판 루브릭에 명문화 — [arXiv 2603.03565](https://arxiv.org/html/2603.03565v1) · **높음**
  - 승인 없는 자동 스왑·식이 라벨 무시 = 문서화된 실패 모드 — [Journal of Retailing 2022](https://www.sciencedirect.com/science/article/pii/S002243592200046X) · **높음**
- **AI 해결 방식**: cold-start(임베딩+속성)로 시작하되 **대체 제안 수락/거절을 첫날부터 학습 신호로 로깅**하는 설계 필수.

### 문제 5. 승자들은 전부 "오프라인 사전계산 + 캐시"로 갔다

- **근거**:
  - Instacart Intent Engine: 쿼리 이해 **98% 캐시**, 2%만 LoRA Llama-3-8B 실시간(H100 300ms, 프론티어와 F1 동등). 서열: "파인튜닝 > RAG > 프롬프팅". Maple 배치 = 비용 -50% — [Intent Engine](https://tech.instacart.com/building-the-intent-engine-how-instacart-is-revamping-query-understanding-with-llms-3ac8051ae7ac), [Maple](https://tech.instacart.com/simplifying-large-scale-llm-processing-across-instacart-with-maple-63df4508d5be) · **높음**
  - 네이버 2021 동일 결론(실시간 HyperCLOVA 불가 → 오프라인 사전 생성) — [DEVIEW PDF](https://deview.naver.com/data/deview/session/attach/1_AiTEMS.pdf) · **높음**
  - Rufus latency 레버: QP 300ms SLA, 프롬프트 캐싱, 병렬 툴 콜, 사전 페치 — [AWS](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock/) · **높음**
- **AI 해결 방식**: 보관법·폐기법은 **배치 사전 추출**(Instacart PARSE: 함의 자기검증 첫 토큰 logit = 신뢰도, 저신뢰만 MD 검수 — [원문](https://company.instacart.com/how-its-made/scaling-catalog-attribute-extraction-with-multi-modal-llms) · **높음**). 모델 계층화: 오케스트레이션=중형(DoorDash Sonnet급→Flash급 이관 latency -35% · **중간**), 심판=최상위, 배치=파인튜닝 소형.

### 문제 6. 품질을 결정하는 것은 평가 플라이휠 — 없는 챗봇들이 실제로 후퇴했다

- **근거(성공)**:
  - DoorDash 시뮬레이터: 5분 200+ 대화, 일 2,000세션 자동 채점, 인간 캘리브레이션 심판 — [InfoQ](https://www.infoq.com/news/2026/03/doordash-llm-chatbot-simulator/) · **중간**
  - MAGIC 루브릭: Execution 50% / Personalization 20% / **Safety 20%** / Conversational 10%, GEPA로 심판-인간 일치 84.1→91.4% — [arXiv](https://arxiv.org/html/2603.03565v1) · **높음**
  - Instacart LACE: 토론형 심판 >90% 정확도 — [원문](https://company.instacart.com/tech-innovation/turbocharging-customer-support-chatbot-development-with-llm-based-automated-evaluation) · **높음**
  - 가드레일 2계층 비대칭(전수 LLM 평가 = 응답 2배로 폐기) — DoorDash · **중간**
- **근거(실패)**:
  - Klarna "700 FTE 상당" 발표 후 "낮은 품질" 인정, 인간 상담 복원 — [Fortune](https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment) · **중간(복수 매체 일치)**
  - McDonald's×IBM 중단(정확도 80%대) vs Wendy's(인간 폴백 내장 + 자율 처리율 KPI) 확대 — [CNBC](https://www.cnbc.com/2024/06/17/mcdonalds-to-end-ibm-ai-drive-thru-test.html), [Forbes](https://www.forbes.com/sites/maribellopez/2025/01/15/wendys-serves-up-generative-ai-to-boost-its-customer-experience/) · **중간**
  - 2023 리테일러 자체 GPT 챗봇 코호트 대부분 소멸 → ChatGPT 내 커머스 표면 재진입 — [플러그인 폐기](https://www.dragapp.com/blog/what-happened-to-chatgpt-plugins/), [Instacart 재진입](https://www.instacart.com/company/pressreleases/instacart-app-launches-in-openai-chatgpt) · **중간**
- **AI 해결 방식**: 출시 전 필수 3종 — ① CS 로그 기반 페르소나 시뮬레이터 ② 이진 루브릭(안전 별도 20% 가중) ③ 툴 픽스처 회귀 테스트. 완전 자동화를 목표로 하지 말고 인간 폴백 내장.

---

## 장바구니 코파일럿 논의에 대한 검증 소견

(※ 원문의 "사용자 문서" 언급은 에이전트의 가정 — 4사 비교 리서치의 코파일럿 제안에 대입해 읽을 것)

- **"Instacart가 실재고 기반 완성 장바구니 assistant 공개"** — 확인. 더 강한 근거: Ask DoorDash 7일 프로덕션 평가 그로서리 결제 전환 +~24%, 장바구니 +17%, 구성 ~5배 고속화 — [InfoQ](https://www.infoq.com/news/2026/07/doordash-ai-ask-assistant/) · **중간(단일 출처, 무작위 배정 불명 — 선택효과 주의)**
- **"Rufus +60% 등은 선택효과 주의"** — 타당. Rufus는 7일 롤링 어트리뷰션 자사 산정 — [Fortune](https://fortune.com/2025/11/02/amazon-rufus-ai-shopping-assistant-chatbot-10-billion-sales-monetization/) · **중간**. 3군 A/B(Control/Non-AI Wizard/AI Copilot) 설계가 인과 식별의 올바른 방법.
- **"basket optimizer로 수량·예산 계산"** — Uber Cart Assistant가 정확히 이 분리 구현: 제약 집행·수량 산술은 **결정적 코드**, LLM은 의도·관련성·문구만 · **높음**. 구현 개요에 "LLM 단계 vs 결정적 단계" 경계선 명시 권고.
- **"검증된 수백 개 SKU로 시작"** — MAGIC의 "monolithic → 취약 → 분해" 교훈과 일치. 좁은 범위 시작이 맞다.
- **누락 보완 1**: 완성 장바구니의 재료 분해 정확도는 문제 1 파이프라인이 결정 — 우선 Job 300~500 SKU의 재료 표기 정규화·par_weight 데이터 구축을 산출물에 추가.
- **누락 보완 2**: 카탈로그 검색·장바구니 API를 **MCP 등 표준 인터페이스로 설계** → 외부 어시스턴트(ChatGPT 커머스, 네이버 에이전트) 노출 옵션 확보 · **낮음(전략적 추론)**
- **경쟁 공백 확인**: 네이버는 식품 특화(레시피·보관·폐기·목적 기반 장보기) 미커버 · **높음**; 쿠팡·GS리테일은 대화형 AI 기술 공개 자체 없음 · **높음(부재)**

---

## 다음 단계 (리서치가 추가한 것)

1. **내부 데이터로 확인할 가설 2건**: ① 검색 로그의 "목적형 쿼리"(집들이, 이유식, 캠핑 등) 비중과 이탈률 ② OOS 노출률과 결제 이탈 — 우선순위 정량화.
2. **가장 작은 기술 검증(2주 내 가능)**: 레시피 20건으로 "파인튜닝 파서 vs LLM 제로샷" 파싱 정확도, "후보 제약 vs 자유 생성" SKU 매핑 정확도를 오프라인 비교.
3. **평가 플라이휠 최소 버전을 A/B 이전에 구축**: 이진 루브릭 30~50개(안전 별도 가중) + 페르소나 10종 + 심판-인간 일치율 측정. "안전 오류 0건, 사실 오류 0.5% 미만" 류 성공 기준은 이것 없이 측정 불가.

---

주요 출처는 [deep-02](deep-02-grocery-chatbot-engineering.md) 근거 목록과 동일. DoorDash 원문 URL들은 봇 접근 차단이나 브라우저에서는 열림 — 팀 공유 시 원문 직접 확인 권장.
