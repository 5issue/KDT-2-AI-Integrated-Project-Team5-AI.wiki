# 딥리서치 5/5 — RAG/Agent 챗봇 평가 체계와 LLM 비용 통제 전략 (2025–2026)

> 2026-08-13, Claude 딥리서치 (조사 에이전트 산출물 원문).
> 컬리 AI 푸드 어시스턴트 ② AI 챗봇(AgenticRAG) 설계용.
> 가격·수치는 각 항목에 시점 명시. **[사실]** = 출처 확인 / **[해석]** = 판단·권고.

---

## 1. RAG/Agent 오프라인 평가

### 1.1 프레임워크 비교 (2026 기준)

| 프레임워크 | 성격 | 강점 | 약점/주의 |
|---|---|---|---|
| **RAGAS** | RAG 특화 메트릭 라이브러리 | faithfulness / answer relevancy / context precision / context recall — ground-truth 없이 사용 가능. 합성 테스트셋 생성기 내장 | RAG 국한. 사람 평가와 상관 낮다는 실증 보고(1.2) |
| **DeepEval** | 범용 LLM 평가 | 50+ 메트릭(RAG, 에이전트, 멀티턴, 안전성). **Pytest 네이티브 → CI/CD 회귀 게이트 최적** | 메트릭 대부분 LLM-as-judge 기반 |
| **TruLens** | 피드백 함수 + 트레이싱 | OTel 트레이싱 결합 모니터링 | 평가 메트릭은 위 둘보다 얇음 |
| **LangSmith** | 상용 SaaS | 트레이싱·평가·어노테이션 일체형 | 폐쇄형, 볼륨 커지면 비쌈(5절) |
| **Langfuse** | OSS(MIT) 관측성 | 셀프호스트 1급, OTel 수집, judge 평가를 트레이스 위에서 실행 | 구조화 평가는 DeepEval/RAGAS와 조합 |

**[사실]** 실무 권장 조합: "DeepEval을 pytest에 넣어 배포 차단 게이트로, RAGAS를 라이브 트레이스 1–5% 샘플링 배치잡으로 faithfulness 드리프트 감시".
- 출처: [Atlan](https://atlan.com/know/llm-evaluation-frameworks-compared/), [Particula](https://particula.tech/blog/deepeval-vs-ragas-vs-trulens-rag-evaluation-stack), [DeepEval 공식 비교](https://deepeval.com/blog/deepeval-vs-ragas)

### 1.2 메트릭의 실무 신뢰도

**[사실]**
- RAGAS 메트릭과 인간 평가 간 상관의 조화평균이 **0.55** 수준 — 자동 평가만으로 신뢰 부족 ([arXiv: Case-Aware LLM-as-a-Judge for Enterprise RAG](https://arxiv.org/html/2602.20379v1)).
- **answer relevancy는 정답 여부를 말해주지 않는다** — 자신 있게 틀린 답이 고득점 가능 ([Let's Data Science](https://letsdatascience.com/blog/llm-evaluation-ragas-llm-as-judge-and-production-evals)).

**[해석]** 이 메트릭들은 절대 점수가 아니라 **상대 비교/회귀 감지용**. "0.85가 좋은가?"가 아니라 "지난 배포 대비 0.85→0.72로 떨어졌는가?"를 묻는 도구. 비전공 팀원 보고도 절대점수보다 추이·회귀 그래프로.

### 1.3 LLM-as-judge의 함정과 보정법

**[사실]**
- 문서화된 편향: 위치, 장황함, 자기선호, 권위 편향 등 12종+(CALM). 같은 모델 계열로 자기 출력 심판 시 self-preference 증폭 ([Adaline](https://www.adaline.ai/blog/llm-as-a-judge-reliability-bias)).
- 보정법: 구조화 루브릭, 인간 라벨과의 상관으로 캘리브레이션(불일치율 20–25% 초과 시 루브릭 재보정), 정답 레퍼런스 기반 채점이 더 신뢰도 높음 ([LangChain — How to Calibrate LLM-as-Judge](https://www.langchain.com/resources/llm-as-a-judge)).

**[해석 — 보정 체크리스트]** ① judge는 응답 생성 모델과 다른 계열, ② pairwise는 위치 스왑 2회 후 일치할 때만 채택, ③ 1–10점 대신 3–4단계 이산 척도 + 기준 명문화, ④ 초기 50–100건 인간 라벨과 상관(Cohen's κ) 측정·문서화.

### 1.4 골든 데이터셋 구축 (규모, 한국어)

**[사실]**
- RAGAS TestsetGenerator로 합성 Q-A 생성 가능, 사람 검수 승격 워크플로가 표준 ([Microsoft — golden dataset](https://medium.com/data-science-at-microsoft/the-path-to-a-golden-dataset-or-how-to-evaluate-your-rag-045e23d1f13f)).
- 한국어 자원: **Allganize RAG-Evaluation-Dataset-KO**(금융/공공/의료/법률/**커머스** 5개 도메인, HuggingFace) ([데이터셋](https://huggingface.co/datasets/allganize/RAG-Evaluation-Dataset-KO)), **AutoRAG**(한국 팀 제작, RAG 파이프라인 자동 최적화 + 한국어 튜토리얼) ([GitHub](https://github.com/Marker-Inc-Korea/AutoRAG-tutorial-ko)).

**[해석 — 규모 가이드]** **MVP는 50–100문항**(인텐트별 5–10개, 사람 검수 필수)으로 회귀 감지 충분. 200–500문항이면 세그먼트별 분석 가능. 자체 CS/검색 로그에서 실제 질문 추출이 합성보다 가치 큼. **"정답이 없어야 하는 질문"(거절/에스컬레이션 케이스) 반드시 포함.**

---

## 2. 에이전트 특화 평가

**[사실]**
- 최종 출력만이 아니라 **trajectory(추론 단계 + 툴 호출 + 상태 전이) 전체** 평가가 2025년 이후 합의 ([LangChain — Trajectories vs. Outputs](https://www.langchain.com/resources/llm-evaluation-framework)).
- **Tool call 정확도**: 올바른 툴+인자 호출 여부 binary 측정, BFCL 방식이 표준 ([Braintrust](https://www.braintrust.dev/articles/top-5-platforms-agent-evals-2025)).
- **멀티턴 평가**: (a) grounding, (b) UX 품질, (c) 안전성 3축. 함정: **사용자는 만족했지만 에이전트가 틀린 경우**가 실측에서 상당 — 만족 신호로 정확성 대체 불가 ([arXiv: When Users Are Happy but Agents Are Wrong](https://arxiv.org/html/2510.19186v3)).

**[해석 — 컬리 챗봇용 4단 분해]** end-to-end 점수 하나보다 단계별 분해가 디버깅·보고 모두 유리:
1. **라우팅 정확도** — 인텐트 라벨 골든셋 분류 정확도. LLM judge 불필요, 가장 싸고 신뢰도 높음.
2. **리트리벌 품질** — recall@k / MRR. 결정적 계산.
3. **Tool call 일치율** — 기대 툴+인자 스키마 일치(정확 일치 우선, 애매한 것만 judge).
4. **생성 품질** — faithfulness + correctness (여기만 LLM-as-judge).
결정적 메트릭 최대화 + judge 의존 최소화가 소규모 팀의 비용·신뢰도 모두에 적합.

---

## 3. 온라인 평가 / 실험

### 3.1 챗봇 A/B 테스트 설계

**[사실]**
- GrowthBook: feature flag 배정 + **goal / secondary / guardrail 메트릭** 3층 구조, SQL로 임의 메트릭 정의(warehouse-native), Bayesian/frequentist/sequential/bandit 지원 ([GrowthBook](https://www.growthbook.io/products/experimentation)).
- LLM A/B에서 **응답 길이·지연 같은 모델 근접 메트릭은 모델 교체에 출렁이고, 리텐션·구매 같은 행동 결과 메트릭이 안정적** ([GrowthBook — How to A/B Test AI](https://www.growthbook.io/blog/how-to-a-b-test-ai-a-practical-guide)).

**[해석 — 컬리 설계]**
- 배정: **사용자 단위 50:50**. 사내 GrowthBook + ATC/ARPU 선례와 동일 인프라·메트릭 정의 재사용이 팀 설득에 가장 강력.
- 메트릭 계층: **Goal** = 챗봇 세션 후 24h 내 ATC율, 챗봇 경유 전환율. **Secondary** = 세션당 메시지 수, 챗봇→상품페이지 CTR, 재방문. **Guardrail** = 이탈률, CS 문의량, p95 지연, 가드레일 위반율.
- 주의: "챗봇 사용자 vs 비사용자" 비교는 자기선택 때문에 인과가 아니다. **챗봇 노출 자체 또는 버전 A/B를 무작위 배정**해야 한다. 트래픽 부족 시 A/B 대신 오프라인 평가+피드백 지표로 버티고, 트래픽 쌓인 후 전환.

### 3.2 가드레일 위반율 모니터링 & 사용자 피드백

**[사실]**
- 가드레일은 입력 검증 → 출력 필터 → 아키텍처 격리 3층 운영, **policy violation rate** 대시보드화 ([Fiddler](https://www.fiddler.ai/articles/ai-guardrails-metrics)).
- 👍/👎는 트레이스에 부착해 배포 후 회귀 감지에 사용, 메시지당 1건 제한 ([OpenObserve](https://openobserve.ai/blog/llm-monitoring-best-practices/)).

**[해석]** 👍/👎는 응답률 낮고 부정 편향 있어 **품질 점수로 쓰면 안 되고**, (1) 👎 트레이스를 골든셋 후보로 수확, (2) 배포 회귀 알람 트리거로 사용. 식품 도메인 가드레일 최우선: **식이제한/알레르기 오정보, 의학적 효능 주장, 재고·가격 hallucination** — 위반율을 GrowthBook guardrail 메트릭으로도 등록.

---

## 4. 비용 통제

### 4.1 주요 모델 단가

**[사실 — OpenAI, 2026-08-02 기준** ([CostGoat](https://costgoat.com/pricing/openai-api))**:** (1M 토큰, 입력/출력)
- GPT-5.6 Sol $5.00/$30.00, GPT-5.6 Terra $2.00/$12.00
- GPT-5.4 $2.50/$15.00, GPT-5.4 Mini $0.75/$4.50, **GPT-5.4 Nano $0.20/$1.25**
- **캐시된 입력 = 표준 단가의 10%**, **Batch API = 50% 할인**

**[사실 — Anthropic, 2026-06 공식 문서** ([pricing](https://platform.claude.com/docs/en/pricing))**:**
- Claude Opus 5 $5.00/$25.00, Claude Sonnet 5 $3.00/$15.00 (2026-08-31까지 인트로 $2/$10), **Claude Haiku 4.5 $1.00/$5.00**
- **프롬프트 캐싱: 읽기 ≈ 0.1×, 쓰기 5분 TTL 1.25× / 1시간 TTL 2×** ([캐싱 문서](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). **Batch API 50% 할인**.

**[사실 — 캐싱 구조 차이]** OpenAI는 1,024토큰+ 접두사 **자동 캐싱, 쓰기 프리미엄 없음**; Anthropic은 `cache_control` **명시 지정 + 쓰기 프리미엄 + 읽기 0.1×로 더 큰 할인**. Anthropic은 최소 길이(모델별 512–4096토큰) 미만이면 조용히 캐시 안 됨 — `cache_read_input_tokens`로 검증 필수.

**[해석]** 두 구조 모두 프리픽스 일치가 전제 → **시스템 프롬프트 동결(타임스탬프·유저ID 삽입 금지), 툴 목록 결정적 직렬화, 가변 내용은 맨 뒤**라는 프롬프트 조립 규칙이 캐싱 실효성의 90%를 결정.

### 4.2 모델 티어링

**[사실]** 라우팅 레이어로 40–85% 비용 절감 보고. RouteLLM(ICLR 2025)은 강한 모델 호출 14%만으로 GPT-4 품질 95% 달성 ([Digital Applied](https://www.digitalapplied.com/blog/llm-model-routing-2026-cost-quality-optimization-engineering-guide)).

**[해석]** 학습형 라우터는 소규모 팀에 과함. **인텐트 분류·쿼리 재작성·가드레일 체크 = Haiku 4.5 또는 GPT-5.4 Nano, 최종 응답 = Sonnet 5 또는 GPT-5.4급**의 고정 2티어가 최적. 비용 지배 항은 "대형 모델에 들어가는 RAG 컨텍스트 입력 토큰" — 티어링 다음 레버는 컨텍스트 길이 절제와 캐싱.

### 4.3 Semantic caching의 실효성 논란

**[사실]** 코사인 임계값 방식은 정밀도 83–85%일 때 히트율 6–17%에 그치고, 히트율 80%로 올리면 정밀도 55%까지 하락 ([arXiv: Why Agent Caching Fails](https://arxiv.org/html/2602.18922v2)). 잘 튜닝된 오탐률 ~0.8%는 FAQ에 허용되나 안전 도메인엔 부적합.

**[해석]** "비슷해 보이지만 다른 질문"(예: "우유 없는 빵" vs "우유식빵")에 틀린 캐시를 주는 위험. MVP 권고: **의미 캐시 도입하지 말 것**. (1) 제공자 프롬프트 캐싱, (2) **정확 일치 + 정규화 기반 큐레이션 FAQ 캐시**(상위 N개 질문 → 승인된 답변, TTL)로 시작.

### 4.4 Batch API 활용

**[사실]** 양사 배치 50% 할인, 대부분 1시간 내 처리.

**[해석]** 실시간 경로엔 못 쓰지만 컬리 원칙("반복 작업은 배치")에 정확히 맞는 워크로드: ① **오프라인 평가(LLM-as-judge 채점) — 평가 비용 절반**, ② 인덱싱 전처리(요약·메타데이터 생성), ③ 합성 평가셋 생성.

### 4.5 월간 비용 산정 방법론

**[사실]** 표준 산식 ([SumatoSoft](https://sumatosoft.com/blog/ai-token-cost-calculation-framework-for-forecasting-llm-spend)):

```
월 비용 ≈ (DAU × 세션/일 × 턴/세션)
        × (입력토큰 × 입력단가 + 출력토큰 × 출력단가)
        × 에이전트 배수 − 캐시 절감 + 재시도분
```
- 출력 단가 ≈ 입력의 5×, 에이전트 워크플로는 단순 RAG의 3–10× 토큰. **75퍼센타일 토큰 수** 기준 + **1.7–2.0× 예산 배수**.

**[해석 — MVP 예시 계산]** (가정: 챗봇 DAU 1,000명, 1세션, 4턴. 턴당 라우팅 Haiku 입력 800/출력 100, 응답 Sonnet 5 입력 6,000/출력 400, 그중 4,000토큰 캐시 히트. 2026-08 정가)
- 라우팅 ≈ $5.2/일, 응답(캐시 적용) ≈ $53/일 → **합계 ≈ $58/일, 월 ≈ $1,700–1,800**, 1.7× 배수 시 **월 ~$3,000 상한**. 인트로 가격·GPT-5.4 Mini 채택 시 절반 이하 가능. — 이 산정 틀(변수 6개+배수) 스프레드시트가 "비용 통제 가능 구조" 입증의 첫 산출물.

---

## 5. 관측성 (Observability)

**[사실]** ([Morph 비교 2026](https://www.morphllm.com/comparisons/langfuse-vs-langsmith))
- 월 1M 이벤트: Langfuse Cloud Core ≈ **$101/월** vs LangSmith Plus ≈ **$2,514/월**. Langfuse 무료 50k units/월.
- Langfuse는 MIT OSS 셀프호스팅 1급 지원, OTLP로 OTel 스팬 수집(백엔드 교체 가능). LangSmith 셀프호스트는 Enterprise 전용.

**[해석 — 권장]** **Langfuse Cloud 무료 티어 시작 → 볼륨 증가 시 셀프호스트 전환**. 트레이싱·프롬프트 관리·judge 평가·피드백 수집·비용 대시보드가 한 도구에 있어 소규모 팀 도구 수 최소화. OTel 호환으로 락인 회피.

---

## 6. 컬리 챗봇 평가·비용 설계 권고 (MVP 최소 구성)

### A. MVP에서 반드시 갖출 것 (구축 순서대로)

1. **트레이싱 먼저** — Langfuse 연동. 라우팅 결정·검색 결과·툴 호출·토큰·비용이 기록되지 않으면 이후 어떤 논의도 불가능.
2. **골든셋 v0: 50–100문항** — 실제 로그 추출 + RAGAS 합성 보강, 전량 사람 검수. 인텐트 라벨, 정답 문서, 기대 답변 요지, **거절해야 하는 질문 10~20%** 포함.
3. **4단 분해 오프라인 평가** — ① 라우팅 정확도(결정적) ② recall@k(결정적) ③ tool call 일치율 ④ faithfulness+correctness(judge, **Batch API로 50% 절감**). DeepEval을 pytest에 물려 회귀 게이트. judge는 다른 모델 계열 + 초기 50건 인간 상관 측정.
4. **비용 구조 3종** — (a) 2티어 모델링, (b) 프롬프트 캐싱(시스템 프롬프트 동결 + cache_read 검증), (c) 정확 일치 FAQ 캐시. **의미 캐시는 MVP 제외.**
5. **월 예산 스프레드시트** — 4.5절 산식으로 상한 선언 → Langfuse 실측으로 매주 갱신. "예측→실측→오차 축소" 루프가 통제 가능성 입증 자료.
6. **👍/👎 + 가드레일 카운터** — 👎 트레이스 주 1회 리뷰해 골든셋 승격. 위반(알레르기/효능/재고·가격 오답)은 별도 카운터.

### B. 트래픽 확보 후

7. **GrowthBook A/B** — 사내 선례(50:50, ATC/ARPU)와 동일 플랫폼·메트릭 재사용. Goal=세션 후 ATC/전환, Guardrail=이탈률·CS 문의·p95·위반율. 저검정력 실험은 하지 말 것.
8. 골든셋 200–500문항 확장, 세그먼트 리포트 자동화.
9. 오탐 모니터링 체계가 생긴 후에만 의미 캐시 검토.

### C. 비전공 팀원 대상 성과 입증 프레임

- **오프라인**: "골든셋 N문항 중 라우팅 정확도 x%, 근거 적중 y%, 충실도 z% — 지난 버전 대비 Δ" (추이로).
- **온라인**: 사내 선례와 같은 언어인 **ATC/전환 A/B 결과**로 최종 입증.
- **비용**: "질문 1건당 원가 ₩__, 월 상한 $__, 절감 __%" — 턴당 원가 단일 숫자가 가장 전달력 높음.
