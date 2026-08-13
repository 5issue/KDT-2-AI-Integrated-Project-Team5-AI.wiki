# 딥리서치 1/5 — Agentic RAG 아키텍처 설계 패턴 (2025–2026)

> 2026-08-13, Claude 딥리서치 (조사 에이전트 산출물 원문).
> 컬리 AI 푸드 어시스턴트 ② AI 챗봇(AgenticRAG) 설계용.

# 커머스/식품 도메인 챗봇을 위한 Agentic RAG 아키텍처 설계 패턴 (2025–2026)

> 조사 시점: 2026-08-13. 각 항목에서 **[확인된 사실]**(출처 있는 검증 내용)과 **[해석]**(본 조사자의 판단)을 구분해 표기함.

---

## 1. Agentic RAG 아키텍처 패턴 비교: Single-agent Router + Tool Calling vs ReAct Loop vs Multi-agent

### [확인된 사실]

- **Agentic RAG의 스펙트럼**: Weaviate의 정의에 따르면 Agentic RAG는 가장 단순한 형태인 "single-agent router"(에이전트가 복수의 지식 소스 중 어디서 검색할지 결정)부터, "master agent가 여러 전문 검색 에이전트를 조율하는" multi-agent 구조까지 스펙트럼으로 존재한다. 에이전트는 검색 필요 여부 판단 → 도구/소스 선택 → 쿼리 재작성 → 검색 결과 검증 및 재검색의 반복(iterative) 검색을 수행하며, 이것이 one-shot 검색보다 프로덕션에서 견고하다. 단, 다중 LLM 호출로 인한 지연과 신뢰성 저하가 명시적 한계로 지적된다. ([Weaviate — What is Agentic RAG](https://weaviate.io/blog/what-is-agentic-rag))
- **Anthropic의 공식 가이드**: "가능한 가장 단순한 해법을 찾고, 필요할 때만 복잡성을 올려라"가 제1원칙이며, 많은 애플리케이션은 "검색과 in-context 예시를 갖춘 단일 LLM 호출 최적화로 충분"하다. 에이전트(LLM이 스스로 프로세스와 도구 사용을 지시하는 시스템)는 "필요한 단계 수를 예측할 수 없는 open-ended 문제"에 적합하고, 그 대가로 "높은 비용과 오류 누적 가능성"을 감수해야 한다. Routing은 "입력을 분류해 전문화된 후속 태스크로 보내는" 워크플로 패턴으로 명확히 구분된다. ([Anthropic — Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents))
- **ReAct의 위치**: ReAct(생각→행동→관찰 반복 루프)는 "가장 널리 적용 가능하고 문서화가 잘 되어 있으며 대부분의 프로덕션 프레임워크가 기반으로 삼는 패턴"으로, "ReAct가 명확한 한계에 부딪힐 때만 복잡성을 추가하라"는 것이 2026년 실무 가이드의 공통 결론이다. ReAct 에이전트는 고객지원 쿼리 1건당 5–7회의 LLM 호출을 수행하는 것이 일반적이다. ([DataScienceDojo — Agentic loops explained](https://datasciencedojo.com/blog/agentic-loops-explained-from-react-to-loop-engineering-2026-guide/), [Redis — AI Agent Architecture Patterns](https://redis.io/blog/ai-agent-architecture-patterns/))
- **Multi-agent의 비용과 조건**: Anthropic의 multi-agent 리서치 시스템은 단일 Opus 4 대비 90.2% 성능 향상을 보였지만 **토큰을 일반 채팅의 약 15배** 소모했으며, 이 이득은 "여러 독립 탐색 방향을 동시에 도는 breadth-first 리서치형 쿼리"에서 나왔다. ([ByteByteGo — How Anthropic Built a Multi-Agent Research System](https://blog.bytebytego.com/p/how-anthropic-built-a-multi-agent), 원문: [Anthropic engineering](https://www.anthropic.com/engineering))
- Anthropic의 후속 가이드는 더 직접적이다: "잘 설계된 단일 에이전트는 개발자 예상보다 훨씬 많은 것을 해낸다", multi-agent는 3–10배 토큰 오버헤드를 만들며, **컨텍스트 격리·병렬화·전문화**의 3가지 조건에서만 정당화된다. "20개 이상 도구를 가진 에이전트는 도구 선택에 어려움을 겪는다"는 임계값도 제시한다. 동일 태스크의 순차 단계, 강하게 결합된 컴포넌트, 공유 상태 의존 작업에는 multi-agent를 쓰지 말라고 명시한다. ([Claude Blog — When to use multi-agent systems](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them))
- **커머스 실무 사례(Shopify Sidekick)**: 수백만 머천트를 상대하는 Shopify의 프로덕션 에이전트 Sidekick은 **단일 에이전트 ReAct 루프**("agentic loop")로 구축되었으며, 엔지니어링 블로그에서 "**Avoid multi-agent architectures early** — 단순한 단일 에이전트 시스템이 예상보다 많은 복잡성을 감당할 수 있다"고 명시했다. ([Shopify Engineering — Building production-ready agentic systems](https://shopify.engineering/building-production-ready-agentic-systems))

### [해석]

- 2025–2026 커머스 챗봇 실무의 주류는 **"단일 에이전트 + tool calling 루프"**(사실상 router와 ReAct의 결합형)다. 세 패턴은 배타적이 아니라 포개져 있다: 단일 에이전트에게 도구를 주면 첫 턴의 도구 선택이 곧 라우팅이고, 도구 결과를 보고 재호출하면 곧 ReAct다. 즉 "router vs ReAct"는 아키텍처 선택이라기보다 **최대 반복 횟수(iteration budget)를 얼마로 허용하느냐**의 문제다.
- Multi-agent(supervisor/sub-agent)는 컬리 챗봇의 3개 도메인(레시피/보관법/폐기 안내)처럼 **단계 수가 예측 가능하고 도구가 10개 미만인 문제**에는 과잉이다. Anthropic·Shopify 양쪽의 프로덕션 교훈이 일치하며, 이 규모에서 multi-agent가 주는 것은 성능이 아니라 토큰 비용과 디버깅 난이도다.

---

## 2. 프레임워크 현황과 실무 평가 (2026년 기준)

### [확인된 사실]

- **LangGraph**: 프로덕션 채택이 가장 광범위하다. 벤더 확인 사례로 Klarna(8,500만 사용자 AI 어시스턴트, 고객 문제 해결 시간 80% 단축), LinkedIn(SQL Bot), Uber(테스트 자동 생성으로 약 21,000 개발자-시간 절감), Replit(코딩 에이전트) 등이 있고, JP Morgan·BlackRock·Cisco도 사용 기업으로 언급된다. ([LangChain — Built with LangGraph](https://www.langchain.com/built-with-langgraph), [LangChain Blog — Is LangGraph Used in Production?](https://blog.langchain.com/is-langgraph-used-in-production/), [Atlan — What is LangGraph](https://atlan.com/know/ai-agent/ai-agent-memory/what-is-langgraph/)) 2026년 비교 리뷰들은 "복잡한 상태 유지형(stateful) 에이전트의 프로덕션 기본값"으로 평가한다. ([Turing — AI Agent Frameworks 2026](https://www.turing.com/resources/ai-agent-frameworks), [AliceLabs — Best AI Agent Frameworks 2026](https://alicelabs.ai/en/insights/best-ai-agent-frameworks-2026))
- **LlamaIndex**: 데이터/검색 중심 뿌리 때문에 "검색 워크플로 밖의 복잡한 오케스트레이션은 LangGraph·CrewAI보다 부자연스럽다"는 평가가 일반적이며, "LlamaIndex를 검색 레이어로, 오케스트레이션은 다른 프레임워크로" 조합하는 팀이 많다. ([Turing — 위 링크](https://www.turing.com/resources/ai-agent-frameworks))
- **OpenAI Agents SDK**: 2025년 3월 출시. "GPT 중심 에이전트에 가장 마찰이 적은 선택"으로 평가되며, 2026년 4월 개편에서 네이티브 샌드박싱·서브에이전트·MCP 일급 지원이 추가되었다. 단 OpenAI 생태계 종속이 전제다. ([Turing — 위 링크](https://www.turing.com/resources/ai-agent-frameworks), [Developers Digest — LangChain vs OpenAI Agents SDK](https://www.developersdigest.tech/compare/langchain-vs-openai-agents-sdk))
- **Anthropic 방식(직접 tool use + MCP)**: Anthropic은 "프레임워크는 추상화 계층을 더해 프롬프트/응답을 가려 디버깅을 어렵게 하므로, **LLM API를 직접 사용하는 것부터 시작하라**"고 권고한다. ([Anthropic — Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)) MCP는 2025년 12월 Anthropic이 Linux Foundation 산하 Agentic AI Foundation에 기부해 벤더 중립 표준이 되었고, 월 9,700만 SDK 다운로드, 9,400개+ 공개 서버, Anthropic·OpenAI·Google·Microsoft 전부가 네이티브 지원한다. 조사 대상 조직의 41%가 MCP 서버를 제한적/전면적 프로덕션 운영 중이다. ([MCP Blog — 2026 Roadmap](https://blog.modelcontextprotocol.io/posts/2026-mcp-roadmap/), [Digital Applied — MCP Adoption Statistics 2026](https://www.digitalapplied.com/blog/mcp-adoption-statistics-2026-model-context-protocol))
- Shopify Sidekick은 프레임워크 오케스트레이션이 아닌 **자체 구현 단일 루프 + 내부 API function calling**으로 운영된다. ([Shopify Engineering — 위 링크](https://shopify.engineering/building-production-ready-agentic-systems))

### [해석]

- 컬리 조건(상용 LLM API 2개 벤더 병용 가능성 + PostgreSQL 단일 DB + 소규모 도구 세트)에서 2026년 합리적 선택지는 두 가지다. (a) **LangGraph**: 벤더 중립, 상태 관리/체크포인트/휴먼인루프 내장, 한국 포함 커뮤니티 자료 최다 — 팀이 프레임워크 학습 비용을 감수할 수 있을 때. (b) **프레임워크 없이 얇은 자체 루프**(Anthropic/OpenAI SDK의 tool use 직접 사용): 도구가 10개 미만인 이 규모에서는 루프 자체가 100~200줄 수준이라 충분히 현실적이며, Shopify가 이 노선의 실증 사례다. LlamaIndex 전체 채택은 권하지 않되, pgvector 위 검색 파이프라인(인덱싱·하이브리드 검색) 유틸리티로 부분 채택은 유효하다. OpenAI Agents SDK는 벤더 락인 때문에 "OpenAI 단독 확정"일 때만 후보다.

---

## 3. Intent Routing 설계: LLM 라우팅 vs 경량 분류기 vs 하이브리드

### [확인된 사실]

- **비용/속도 격차**: fine-tuned 경량 분류기는 LLM 분류 대비 약 65배 저렴하고, SetFit류 소형 모델은 프론티어 LLM 대비 56배 빠른 추론으로 F1 기준 8–10% 이내 격차를 보인다. 0.5B급 파인튜닝 모델은 잘 정의된 인텐트 범주에서 ~90% 라우팅 정확도를 수 ms 지연으로 달성한다. 임베딩 기반 라우터는 16–100ms 지연에 92–96% 정밀도(프로덕션 사례: 5,000ms → 100ms)지만, 분포 밖(OOD) 쿼리와 조합적 추론이 필요한 인텐트에 취약하다. ([Label Your Data — Intent Classification 2026](https://labelyourdata.com/articles/machine-learning/intent-classification), [TianPan — The Intent Classification Layer Most Agent Routers Skip](https://tianpan.co/blog/2026-04-16-intent-classification-agent-routers), [Zylos — LLM Routing](https://zylos.ai/research/2026-01-29-llm-routing-intelligent-model-selection/))
- **하이브리드가 프로덕션 표준**: 신뢰도 임계값(confidence thresholding)·엔트로피 기반 불확실성 라우팅으로 "애매한 케이스만 LLM에 보내는" 구조가 프로덕션급 권장 패턴이다. 마이크로초 단위 휴리스틱 → 경량 분류기 → (필요시) LLM의 계단식 구성이 문서화되어 있다. ([arXiv — Training-Free vs Training-Based Intent Classification](https://arxiv.org/html/2608.02415v1), [arXiv — Toward Super Agent System with Hybrid AI Routers](https://arxiv.org/pdf/2504.10519))
- 한편 Anthropic의 routing 패턴 설명에서는 라우팅 자체를 LLM 호출로 수행하는 것도 표준 워크플로의 하나다. ([Anthropic — Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents))

### [해석]

- 위 수치들이 시사하는 결정 기준은 **트래픽 규모와 인텐트 안정성**이다. 하루 수십만 쿼리 + 고정된 인텐트 체계라면 경량 분류기(또는 임베딩 라우터) 전단이 비용을 크게 깎는다. 그러나 컬리 챗봇 초기(인텐트 3~5종, 트래픽 미검증, 인텐트 정의가 자주 바뀔 단계)에는 **별도 라우터 레이어를 두지 말고, tool calling 자체를 라우팅으로 쓰는 것**이 정답에 가깝다 — LLM이 첫 턴에 어떤 도구를 고르는지가 곧 인텐트 분류이며, 이 방식은 라우터·에이전트 간 불일치 버그와 별도 학습 데이터 구축 비용이 없다. 경량 분류기는 (a) 비용이 실제로 문제가 된 후, (b) 로그로 라벨 데이터가 쌓인 후에 도입하는 최적화이지 초기 설계 요소가 아니다. 단, **가드레일용 분류(안전/이관 판단, 예: 식품 안전 위험 발언, CS 상담원 이관)**는 처음부터 결정론적 규칙 + 소형 모델로 LLM 루프 밖에 두는 편이 좋다.

---

## 4. Tool Calling 설계 모범 사례

### [확인된 사실]

- **Anthropic의 도구 설계 원칙** ([Anthropic — Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)):
  - 기존 API의 얇은 래퍼가 아니라 **레버리지 높은 소수의 도구**를 만들 것. 여러 API 호출을 묶은 통합 도구(예: `schedule_event`가 가용시간 조회+등록을 한 번에)가 낫다.
  - `list_contacts`처럼 전체를 쏟아내는 도구 대신 `search_contacts`처럼 **검색형 도구**를 만들 것. 응답에는 페이지네이션·truncation·필터링을 구현해 토큰을 아낄 것.
  - 명확한 네임스페이스와 이름으로 도구 간 경계를 구분하고, 설명(description)에 사용 예·엣지 케이스·입력 형식을 담을 것. "설명의 작은 개선이 큰 성능 향상을 낳는다."
  - 기술적 ID 나열보다 **사람이 읽을 수 있는 의미 있는 컨텍스트**를 반환할 것.
- **도구 개수 임계값**: Anthropic은 "도구가 20개를 넘으면 에이전트가 적절한 도구 선택에 어려움을 겪는다"고 밝혔고 ([Claude Blog — 위 링크](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)), Shopify는 도구가 0–20개일 때는 경계가 명확했으나 50+개가 되자 같은 일을 하는 경로가 여럿 생기는 문제를 겪었고 "**Quality over quantity** applies strongly to agent capabilities"라고 결론지었다. 또한 시스템 프롬프트 비대화("Death by a Thousand Instructions")를 피하기 위해 **JIT(Just-in-Time) instructions** — 도구 응답에 그 시점에 필요한 지침을 함께 반환 — 패턴을 도입했다. ([Shopify Engineering — 위 링크](https://shopify.engineering/building-production-ready-agentic-systems))
- **실시간 데이터 grounding**: 재고·가격 같은 동적 데이터는 임베딩(사전 인덱싱)이 아니라 **추론 시점에 API를 호출하는 tool use로 grounding**하는 것이 표준이다. "가격을 추측하는 대신 pricing API를 호출"하는 구조이며, RAG는 정적 문서(정책·가이드)용, tool calling은 실시간 데이터용으로 역할이 구분된다. 재고 확인 후 지역 내 품절 상품을 추천에서 제외·교정하는 패턴도 문서화되어 있다. ([Neuledge — What Is LLM Grounding](https://neuledge.com/blog/2026-02-20/what-is-llm-grounding), [Goodie — LLM Grounding](https://higoodie.com/blog/llm-grounding/)) Shopify Sidekick 역시 상점 데이터를 읽고 실제 함수를 호출하되 **변경(쓰기) 작업은 적용 전 사용자 승인**을 받는 구조다. ([ZenML LLMOps DB — Shopify Sidekick](https://www.zenml.io/llmops-database/building-and-evaluating-sidekick-a-production-agent-for-e-commerce-merchants))
- **Structured output**: OpenAI Structured Outputs는 JSON 스키마를 문법(grammar)으로 컴파일해 토큰 생성을 제약, 99.9% 스키마 준수를 보장한다. Anthropic도 2025년 Claude API에 Structured Outputs(응답 및 tool 스키마 강제 준수)를 출시했다. 스키마 강제가 없으면 LLM JSON 파싱 실패율이 8–15%에 달하지만 강제 시 0.1% 미만으로 떨어진다. ([Tessl — Anthropic Structured Outputs](https://tessl.io/blog/anthropic-brings-structured-outputs-to-claude-developer-platform-making-api-responses-more-reliable/), [TokenMix — Structured Output Guide 2026](https://tokenmix.ai/blog/structured-output-json-guide), [Agenta — Structured outputs and function calling guide](https://agenta.ai/blog/the-guide-to-structured-outputs-and-function-calling-with-llms))

### [해석]

- 컬리 챗봇에 적용하면: 도구는 **5~8개로 시작**하는 것이 적정하다. 후보: `search_recipes`(pgvector 하이브리드 검색), `search_food_guides`(보관법/폐기법 문서 검색), `get_product_info`(가격·재고 — 실시간 API 강제), `search_products`, `add_to_cart`(쓰기 — 확인 단계 필수), `get_user_context`(알레르기/식단 프로필). "폐기법 안내"와 "보관법"을 별도 도구로 쪼개기보다 하나의 문서 검색 도구 + 메타데이터 필터로 두는 편이 Anthropic의 granularity 원칙에 부합한다.
- **가격·재고를 절대 벡터 인덱스에 넣지 않는 것**이 이 도메인의 핵심 규율이다. 신선식품 커머스는 품절·가격 변동 주기가 짧아 stale 데이터의 사업적 피해(허위 재고 안내)가 크다. 시스템 프롬프트에 "가격/재고/유통기한은 반드시 도구 결과만 인용, 도구 없이는 답하지 않음"을 명시하고, 평가(eval)에서 이를 검증 항목으로 삼아야 한다.
- `add_to_cart`류 쓰기 도구는 Shopify처럼 **실행 전 사용자 확인(human-in-the-loop)**을 기본값으로 — 이는 UX 신뢰 문제이자 오호출 사고 방지책이다.

---

## 5. 대화 메모리 / 멀티턴 설계

### [확인된 사실]

- **메모리 프레임워크 지형(2026)**: Mem0는 개인화, Zep은 시간적 추론, LangMem은 LangChain 생태계, Letta는 장기 실행 에이전트에 각각 강점이 있다는 것이 비교 리뷰의 공통 결론이다. ([Atlan — Best AI Agent Memory Frameworks 2026](https://atlan.com/know/best-ai-agent-memory-frameworks-2026/))
- **Mem0 패턴**: 대화에서 핵심 사실을 "추출(extraction)"하고 LLM 판단으로 ADD/UPDATE/DELETE/NOOP을 수행해 메모리 일관성을 유지하는 2단계 구조. 사용 시에는 `user_id` + 현재 입력으로 관련 메모리를 검색해 **불릿 리스트로 시스템 프롬프트에 주입**하는 retrieval-injection 사이클이 표준이다. ([Mem0 — How to create AI agents with long-term memory](https://mem0.ai/blog/how-to-create-ai-agents-with-long-term-memory), [Medium — Mem0 + LangGraph Integration](https://medium.com/@godcodevo/ai-agents-memory-mem0-langgraph-agent-integration-95433a56054d))
- **LangMem 메모리 유형론**: episodic(과거 상호작용), semantic(사실·선호), procedural(에이전트의 자기 지침 갱신)의 3분류를 지원한다. ([Atlan — 위 링크](https://atlan.com/know/best-ai-agent-memory-frameworks-2026/))
- Anthropic의 augmented LLM 정의에서 memory는 retrieval·tools와 함께 에이전트의 3대 증강 요소다. ([Anthropic — Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents))
- LangGraph는 체크포인터를 통한 세션(thread) 상태 영속화를 내장하며, 이것이 프로덕션 채택의 주요 이유 중 하나로 꼽힌다. ([Atlan — What is LangGraph](https://atlan.com/know/ai-agent/ai-agent-memory/what-is-langgraph/))

### [해석]

- 컬리 챗봇의 메모리는 3층으로 단순화하는 것을 권한다. (1) **세션 메모리**: 대화 이력 그대로 + 일정 길이 초과 시 요약 압축, PostgreSQL에 저장(LangGraph 사용 시 Postgres checkpointer가 그대로 해결). (2) **구조화 사용자 프로필**: 알레르기·식단(비건/키토 등)·가구 구성은 자유 텍스트 메모리가 아니라 **정식 DB 컬럼/테이블로 관리하고 매 턴 시스템 프롬프트에 주입**해야 한다 — 알레르기는 안전 문제이므로 "LLM이 추출한 메모리에서 검색되면 반영"이 아니라 "항상 100% 주입"이어야 하며, 이는 Mem0류 확률적 검색 메모리에 맡기면 안 되는 영역이다. (3) **장기 선호 메모리**(자주 찾는 재료, 취향): 이건 Mem0 패턴(추출→갱신→주입)이 맞는 자리지만 초기 런칭 범위에서는 빼도 된다. 별도 메모리 SaaS 도입 없이 pgvector 단일 DB로 세 층 모두 구현 가능하다는 점이 컬리 스택의 이점이다.

---

## 6. 실패 사례와 안티패턴

### [확인된 사실]

- **프로덕션 실패의 4대 원인**: (1) 하드 스토핑 조건 부재, (2) 목표 명세 부족, (3) 긴 세션에서의 컨텍스트 오버플로(품질의 조용한 저하), (4) 비용 통제 부재. 무한 reflection 루프, 실제 부작용을 일으키는 환각 도구 호출, 종료 조건 없는 토큰 폭주가 대표 실패 모드다. 문서화된 극단 사례로 847 스텝을 돌며 분당 $47를 태우고도 답을 내지 못한 에이전트가 있다. 처방은 **최대 반복 횟수 + 무진전 감지(N회 반복에도 변화 없으면 중단) + 토큰/달러 예산**의 3중 하드 스톱이다. ([DataScienceDojo — Loop Engineering Design Patterns](https://datasciencedojo.com/blog/loop-engineering-design-patterns/), [DataScienceDojo — Agentic loops explained](https://datasciencedojo.com/blog/agentic-loops-explained-from-react-to-loop-engineering-2026-guide/), [Maxim — Troubleshooting agent loops](https://www.getmaxim.ai/articles/troubleshooting-agent-loops-patterns-alerts-safe-fallbacks-and-tool-governance-using-maxim-ai/))
- **Over-engineering 경고**: Anthropic — "많은 애플리케이션은 에이전트가 필요 없다"; Shopify — "초기에 multi-agent를 피하라"; 2026 가이드 공통 — "ReAct가 한계에 부딪히기 전까지 복잡성을 추가하지 말라". Gartner는 불명확한 가치·비용 상승·거버넌스 부재로 **2027년까지 agentic AI 프로젝트의 40% 이상이 취소될 수 있다**고 경고했다. ([Anthropic — 위 링크](https://www.anthropic.com/engineering/building-effective-agents), [Shopify — 위 링크](https://shopify.engineering/building-production-ready-agentic-systems), [Toloka — The future of MCP](https://toloka.ai/blog/the-future-of-mcp-enterprise-adoption/))
- **단순 RAG vs Agentic의 구분 기준**: Weaviate — 단일 지식 소스·one-pass 처리로 충분하면 vanilla RAG; 다중 소스 추론, 검증 루프, 자율 태스크 완수가 필요할 때 agentic. ([Weaviate — 위 링크](https://weaviate.io/blog/what-is-agentic-rag)) Anthropic — 에이전트는 "단계 수를 예측할 수 없고, 고정 경로를 하드코딩할 수 없으며, 환경이 피드백을 주는" 문제에만. ([Anthropic — 위 링크](https://www.anthropic.com/engineering/building-effective-agents)) ACL 2026 산업 트랙 논문 "Is Agentic RAG worth it?"은 vanilla/enhanced/agentic RAG를 실험 비교하며 성능-비용 트레이드오프 기반 선택 가이드를 제시한다(전문은 별도 확인 필요). ([arXiv 2601.07711](https://arxiv.org/abs/2601.07711))
- e-커머스 agentic RAG 챗봇 구축기(2026)에서도 "에이전트가 도구를 고르는 구조는 동작했지만, 도구 경계가 모호하면 잘못된 도구 선택이 반복됐다"는 유형의 실무 보고가 이어진다. ([Medium — I Built an Agentic RAG Chatbot for E-Commerce](https://medium.com/@vineetchachondia/i-built-an-agentic-rag-chatbot-for-e-commerce-what-actually-worked-and-what-broke-8c36d1b62902))

### [해석]

- 컬리 도메인을 이 기준에 대보면: "보관법·폐기법 문의"는 사실상 **단일 소스 one-pass 문제**라 그것만이라면 vanilla RAG로 충분하다. 에이전트가 정당화되는 이유는 **실시간 도구(재고/가격)와 쓰기 액션(장바구니)이 섞여 있고, "이 재료로 뭐 해먹지 → 레시피 검색 → 재료 재고 확인 → 담기"처럼 단계 수가 사용자 의도에 따라 달라지는 흐름** 때문이다. 즉 컬리 케이스는 "에이전트는 필요하되, 최소 형태(단일 에이전트, 얕은 루프)면 충분한" 전형이다.
- 안티패턴 체크리스트(이 프로젝트에서 실제로 저지르기 쉬운 순): (1) supervisor + 레시피 에이전트 + CS 에이전트식 조기 multi-agent 분할, (2) 재고·가격의 벡터 인덱싱(stale grounding), (3) 별도 인텐트 분류기 레이어의 조기 구축, (4) 반복 상한 없는 루프, (5) 도구 스키마 검증 없이 프롬프트로만 JSON 유도.

---

## 컬리 챗봇에의 권고

**권고 아키텍처: "단일 에이전트 + 도구 기반 라우팅 + 얕은 ReAct 루프(상한 4~5회)" — LangGraph 기반, pgvector 단일 DB, 도구 6개.**

```
사용자 발화
   │
[전처리 가드레일]  ← 결정론적 규칙: 식품안전 고위험 표현, CS 이관 키워드 (LLM 루프 밖)
   │
[단일 에이전트 (Claude Sonnet 또는 GPT 계열, structured tool use)]
   │   시스템 프롬프트: 페르소나 + 사용자 프로필(알레르기/식단 — 매 턴 100% 주입)
   │                  + grounding 규칙("가격/재고/유통기한은 도구 결과만 인용")
   │
   ├─ search_recipes(query, filters)      → pgvector 하이브리드 검색(HNSW + BM25/tsvector)
   ├─ search_food_guides(query, category) → 보관법/폐기법 문서, 같은 DB, 메타데이터 필터
   ├─ search_products(query)              → 상품 카탈로그 검색
   ├─ get_product_info(product_ids)       → 가격·재고·유통기한: 실시간 내부 API (벡터화 금지)
   ├─ get_user_context()                  → 최근 구매/선호 (구조화 테이블)
   └─ add_to_cart(items)                  → 쓰기 도구: 실행 전 사용자 확인 카드 필수
   │
[루프 제어] max 4~5 iterations + 무진전 감지 + 세션당 토큰 예산 → 초과 시 정중한 폴백/이관
   │
[세션 상태] LangGraph Postgres checkpointer (같은 PostgreSQL)
```

설계 결정의 근거 요약:

1. **패턴**: multi-agent 없이 단일 에이전트로 시작한다. 도구 6개는 Anthropic의 "20개 임계값"에 한참 못 미치고, Shopify가 동일 도메인(커머스 어시스턴트)에서 단일 루프로 프로덕션을 증명했다. 라우팅은 별도 레이어 없이 첫 턴의 도구 선택으로 해결하고, 경량 분류기는 트래픽·라벨 데이터가 쌓인 뒤의 비용 최적화로 미룬다.
2. **프레임워크**: LangGraph를 1순위로 권한다(벤더 중립이라 OpenAI/Anthropic 병용·전환 가능, Postgres 체크포인터로 세션 영속화가 스택과 맞물림, 커머스 프로덕션 레퍼런스 최다). 팀이 의존성 최소화를 원하면 Anthropic 권고대로 SDK 직접 사용 + 자체 루프도 이 규모에선 동급으로 유효하다. LlamaIndex는 전체 채택 대신 인덱싱 파이프라인 유틸로만 검토.
3. **Grounding 규율**: 레시피·보관법·폐기법 = pgvector RAG(정적, 갱신 주기 김) / 가격·재고·유통기한 = 실시간 tool 강제(동적). 이 경계를 시스템 프롬프트, 도구 설명, 그리고 평가셋("도구 없이 가격을 말하면 실패") 세 곳에 모두 박아 넣는다. 모든 도구 입출력은 structured output(스키마 강제)로 고정한다.
4. **안전**: 알레르기 프로필은 확률적 메모리가 아닌 DB 컬럼 → 매 턴 시스템 프롬프트 주입 + 레시피/상품 추천 결과에 대한 후처리 알레르겐 교차 검증(결정론적 코드)의 이중 방어로 처리한다. 유통기한 지난 상품 폐기 안내는 환각 리스크가 있는 생성 대신 검증된 가이드 문서 검색 결과만 인용하도록 도구 설명에 명시한다.
5. **운영 안전장치**: 루프 상한 4~5회, 세션 토큰 예산, 무진전 감지, `add_to_cart` 승인 게이트, 폴백 시 CS 이관. 런칭 전에 Shopify식으로 프로덕션 샘플 기반 LLM judge 평가셋(특히 grounding 준수·알레르겐 위반 항목)을 구축한다.

확장 경로(필요해질 때만): 트래픽 증가 시 임베딩 기반 라우터 전단 추가(비용 절감) → 도구가 15개를 넘거나 컨텍스트 오염이 측정되면 그때 도메인별 sub-agent 분리를 검토한다. 이 순서를 지키는 것이 2025–2026 프로덕션 교훈("단순하게 시작, 측정된 한계에서만 복잡화")의 핵심이다.
