# INDEX — oish Wiki Navigation Map

이 파일은 요약문이 아니라 navigation map이다. 여기서 답이 나오면 멈춘다.

## 구조

| 영역 | 위치 | 상태 |
|---|---|---|
| 미분류 투척함 | `inbox/` | 비어 있음 (정상 상태. 들어오면 Agent가 ingest) |
| 프로젝트 이해·기획 | `docs/product/` | 5건 |
| 리서치 | `docs/research/` | 29건 |
| Architecture 이해·설계 분석 | `docs/architecture/` | 5건 |
| 개인 판단 기록 | `docs/decisions/` | 3건 |
| 리뷰 워크스트림 단계 기록 | `docs/review-workstream/` | 12건 + 참고자료 (1~11 완료) |

폴더는 실제 문서가 생길 때 만든다. 문서를 추가하면 이 INDEX에 한 줄 등록한다.

## Review Workstream (단계별 작업 기록, 실제 리뷰 예시 포함 — private)

- [00-overview.md](review-workstream/00-overview.md) — **먼저 읽을 것.** 목표·용어 정의·
  7단계 진행표와 현재 위치·파일 위치·명령어·데이터 전제
- [01-quality-filters.md](review-workstream/01-quality-filters.md) — 1단계 품질 필터. 10가지 표시의
  정의·건수·실제 리뷰 예시, 배송 얘기만 규칙 오탐 수정 과정, 표본을 나눌 세 기준
- [02-stratified-sample.md](review-workstream/02-stratified-sample.md) — 2단계 표본 뽑기.
  **다른 상품과 비교하는 리뷰 처리 방침(5유형·기록 형식·저장·사용 시점)**, 배분 기준과 이유,
  1차 300·2차 150건 실제 구성표, 읽기 파일 모습
- [03-opinion-units-round1.md](review-workstream/03-opinion-units-round1.md) — 3단계 읽고 쪼개기.
  리뷰 170건에서 의견 단위 376개 추출. 실제 리뷰가 어떻게 쪼개졌는지, 강도와 선호가 반대인 사례,
  다른 상품 후기 3건 발견, 제외 규칙 점검 결과
- [04-taxonomy-draft.md](review-workstream/04-taxonomy-draft.md) — 4단계 **속성 목록 초안(검토 요청)**.
  속성 22개·규칙 12개. 설계 v3 가설과의 차이(꾸덕함은 두 축으로 분리, 인공적 단맛 0건, 가향 신규 18.5%),
  사용자 판단이 필요한 5가지
- [05-taxonomy-v02-comparison.md](review-workstream/05-taxonomy-v02-comparison.md) — 5단계
  **외부 제안(v0.2)과 내 초안 비교(결정 요청)**. 받을 것 3가지(속성·선호 분리 원칙, 결과 층 분리,
  이름 4건)와 받지 않을 것 3가지(풍미강도·기타 삭제, 강도 3단계 축소), 텁텁함 소속 쟁점, v0.3 통합안
  - 원문: [refs/Product_Experience_Taxonomy_v0.2-원문.md](review-workstream/refs/Product_Experience_Taxonomy_v0.2-원문.md)
- [06-taxonomy-v031-applied.md](review-workstream/06-taxonomy-v031-applied.md) — 6단계 **v0.3.1 확정·적용.**
  이름 변경 4건, 정의가 좁아져 다시 판정한 라벨 13건(표시 문구/감각 분리·직접 경험 판정·다의어 재판정),
  세부 값 42건, 가설 축 6개, 규칙 17개
  - 확정 원문: [refs/greek_yogurt_review_taxonomy_v0.3.1-확정본.md](review-workstream/refs/greek_yogurt_review_taxonomy_v0.3.1-확정본.md)
- [07-round2-validation.md](review-workstream/07-round2-validation.md) — 7단계 **2차 표본 검증(결정 요청).**
  처음 보는 리뷰 150건에 확정 목록을 적용해 의견 단위 401개. `기타` 비율 2.0%로 목록 충분성 확인,
  가설 축 6개 중 3개 생존·2개 여전히 1건, 새 속성 후보 3개(담백함·깔끔함·브랜드 신뢰)
- [08-taxonomy-v10-final.md](review-workstream/08-taxonomy-v10-final.md) — 8단계 **속성 목록 1.0 확정.**
  담백함(`mildness`) 신규 축으로 23개, 규칙 18개. 최종 목록 전체표, 가설 축 5개, 남은 일 4가지
  - 확정 원문: [refs/greek_yogurt_review_taxonomy_v0.3.2-확정본.md](review-workstream/refs/greek_yogurt_review_taxonomy_v0.3.2-확정본.md)
- [09-product-facts-layer1.md](review-workstream/09-product-facts-layer1.md) — 9단계 **상품 사실 뽑기(검수 요청).**
  리뷰가 아니라 상품 데이터에서 규칙으로 뽑은 상품 사실. 여러 종 중 택1 상품 33건은 대상에서
  빼고 103건. 맛 유형·당·지방·원료·제형·용량·100단위 가격·알레르기. 사람 확인 10건과 그 이유
- [10-nutrition-join.md](review-workstream/10-nutrition-join.md) — 10단계 **영양성분 붙이기(검수 요청).**
  다른 세션의 식약처 조인 결과를 읽어 당류·단백질·지방·열량 부착(81/103건). `무가당` 표기가
  실제 당류와 어긋나는 문제와 그 대응. 사람 확인 11건
- [11-human-review-round1.md](review-workstream/11-human-review-round1.md) — 11단계 **사람 검수 반영, 층 1 완성.**
  확인값을 파서가 아닌 `overrides.yaml` 에 두는 이유, 매핑이 어긋난 건의 3단계 추적,
  `확인필요` 등급의 규격 차이 걸러내기, 알레르기 값과 근거를 함께 저장하는 이유.
  검수 11건 → **0건**
- [taxonomy-v0.3-전체안.md](review-workstream/taxonomy-v0.3-전체안.md) — v0.3 제안 전체안(이력).
  v0.3.1 확정으로 정본 지위는 위 확정 원문과 저장소의 `taxonomy.yaml` 로 넘어갔다

## Product (프로젝트 이해)

- [kurly-poc-category-selection-plan.md](product/kurly-poc-category-selection-plan.md) —
  **PoC 첫 상품군 의사결정안.** 숙성 치즈·요거트·김치 등 6개 후보의 페르소나·선택 문제·공식
  facts·리뷰 속성·위험을 비교하고, 최대 30개 PDP 센서스와 데이터 Gate로 최종 카테고리를 고르는 절차
- [kurly-personal-food-curator.md](product/kurly-personal-food-curator.md) —
  **데이터 Gate 전 잠정 제품 기획.** `나의 식품 기준`으로 컬리의 선별 상품을 개인화해 다시
  큐레이션하는 고객용 AI. 첫 카테고리·페르소나는 공개 데이터 audit 뒤 재확정
- [kurly-ai-selection-guide.md](product/kurly-ai-selection-guide.md) —
  퍼스널 푸드 큐레이터에 통합된 기반 개념. 컬리의 큐레이션·상품 선별 기준을 대화로 전달하는
  질문 유형, 답변 계약, provenance, MVP·평가 정의
- [kurly-ai-food-assistant-overview.md](product/kurly-ai-food-assistant-overview.md) —
  컬리 AI 푸드 어시스턴트 기술 개요(팀 공유 초안 사본). **내 담당: ② AI 챗봇(AgenticRAG)**
- [basket-copilot-proposal-draft.md](product/basket-copilot-proposal-draft.md) —
  '완성 장바구니 AI 코파일럿' 제안 초안 (**리서치 에이전트 생성, 사용자 검토 대기** —
  사용자 작성 아님)

## Architecture

- [curator-team-design-v1.md](architecture/curator-team-design-v1.md) —
  **팀 공유용 ② 챗봇 설계안(2026-08-18).** 컨셉 가이드 기준으로 전체 구조(데이터 준비→저장소→대화)
  → 6개 구성요소 작동 방식(대화 한 턴 예시) → 데이터 정제(상품 facts·리뷰 속성 5단계·gold) →
  기술 선택 이유·안전·진행 순서·확인 사항. 리뷰 워크스트림 초안(속성 22개)·품목보고번호 165건 반영
- [chatbot-poc-execution-plan-v0.1.md](architecture/chatbot-poc-execution-plan-v0.1.md) —
  ② 챗봇 PoC 실행 계획서 초안(① 추천 PoC 형식). 질문 Q1~Q7·판단 기준, 노트북 7종, 3주 일정,
  조기 경보, 리스크, 확인 필요. 팀 설계안 확정 후 갱신 예정

- [review-pipeline-walkthrough-example.md](architecture/review-pipeline-walkthrough-example.md) —
  v3 설명용 부록. 실제 리뷰 문장으로 ①필터→②발견→③추출→④정규화→⑤집계→온라인 대화 한 턴의
  입력·처리·출력 예시(JSON·테이블 행·카드)

- [kurly-personal-food-curator-design-v3-review-pipeline.md](architecture/kurly-personal-food-curator-design-v3-review-pipeline.md) —
  **리뷰 속성 파이프라인·서빙 구조 권고안(2026-08-18, 사용자와 확정 예정).** LDA 대신
  LLM opinion-unit 추출→클러스터→사람 taxonomy→Batch 구조화 추출→Wilson/베이지안 집계;
  `product_aspect`+`evidence` 이중 저장, facts는 정형 쿼리만, 고정 워크플로 대화, 주차 계획

- [chatbot-data-collection-license-cleaning-plan.md](architecture/chatbot-data-collection-license-cleaning-plan.md) —
  **노션·팀 공유용 프로젝트 산출물.** 챗봇 데이터 계약, 후보 반입조건, 라이선스 Source Register,
  카테고리 Gate, 상품·리뷰 정제, 해외 리뷰 번역, gold set, RAG 반입·품질·비용 기준

- [kurly-personal-food-curator-design-v2.md](architecture/kurly-personal-food-curator-design-v2.md) —
  **데이터 Gate 결과 반영 전 잠정 설계.** 대표 페르소나 → 문제 6개 → 기능 11개와 Hybrid
  Evidence RAG 구조를 보존하되 요거트·운동 맥락·P1 범위는 재확정 예정
- [kurly-personal-food-curator-design-v1.md](architecture/kurly-personal-food-curator-design-v1.md) —
  페르소나와 RAG 역할이 구체화되기 전의 이전 설계 기록. v2에서 정본 해제
- [kurly-personal-food-curator-design-v0.md](architecture/kurly-personal-food-curator-design-v0.md) —
  과거 구매 맥락·memory 논의가 전면에 반영됐던 이전 설계 기록. v1에서 정본 해제
- [kurly-ai-selection-guide-architecture-v1.md](architecture/kurly-ai-selection-guide-architecture-v1.md) —
  현재 설계에 재사용된 Selection Schema, Evidence Profile, Decision Event, provenance의 이전 구조

## Decisions (개인 판단 기록)

- [2026-08-14-kurly-ai-service-final-selection.md](decisions/2026-08-14-kurly-ai-service-final-selection.md) —
  이전 후보 8개의 하드 게이트·점수화 기록. 당시 `입점 상품 근거 검토 코파일럿`을 1순위로
  두었으나 후속 사용자 피드백에서 해제됐으며, 현재 제품은 퍼스널 푸드 큐레이터
- [2026-08-13-kurly-ai-chatbot-strategy-landscape.md](decisions/2026-08-13-kurly-ai-chatbot-strategy-landscape.md) —
  Claude+Gemini 통합 챗봇 전략 후보 6개와 향후 확장 옵션. 당시 기본 방향은 셀렉션 가이드였으나
  2026-08-14 재기획에서 3순위로 보류됨
- [2026-08-13-chatbot-problem-evidence-ai-decision.md](decisions/2026-08-13-chatbot-problem-evidence-ai-decision.md) —
  챗봇 방향 **권고안(사용자 결정 대기)**. 딥리서치를 "문제 → 근거 신뢰도 → AI 해결 방식"으로
  재구성 + 코파일럿 초안 검증 소견 + 다음 단계 3건 (deep-02b의 정리본)

## Research

- [2026-08-20-post-purchase-candidates-synthesis.md](research/2026-08-20-post-purchase-candidates-synthesis.md) —
  **후보 4개(A 페어링·B 활용·C 바스켓 완성·D 맥락 장보기) 검증 리서치 3건(G·H·I) 비교 종합.**
  판정표(G·H는 C 코어, I만 A 우선), 3건 합의 원칙 5개(원인 진단 금지·제약 추출+승인·4계층
  신뢰 모델·역할 분리·재고는 추정 아닌 확인), 한식 anti-pairing 경고, 기존 리서치와 교차검증,
  종합 권고(C+D 코어, A 보조)
- [2026-08-20-ynthesis-codex.md](research/2026-08-20-ynthesis-codex.md) — **[2026-08-20 오후] 후보 검증 라운드 Codex 독립 비교 종합 및 Claude 종합본 대조. A를 ②의 첫 고객 기능, C를 후단 도구로 조건부 권고하고 두 결론의 차이를 ①/② 책임 경계로 진단.**
- [2026-08-20-post-purchase-G-reliability-audit.md](research/2026-08-20-post-purchase-G-reliability-audit.md) —
  사용자 반입 외부 딥리서치 원문 G. 신뢰성 실사: 4계층 데이터 모델, Edamam·FoodOn 실사,
  최종 제안 C+D 통합 파이프라인 + Provenance 아키텍처 4단계
- [2026-08-20-post-purchase-H-data-due-diligence.md](research/2026-08-20-post-purchase-H-data-due-diligence.md) —
  사용자 반입 외부 딥리서치 원문 H. 데이터 실사: COOKRCP01 1,000=호출 제한 발견, 농정원
  공공누리 3유형 copyleft, Ahn 2011 한식 anti-pairing 원전 인용, 반론 6개 검토, C 코어·A 진입
- [2026-08-20-post-purchase-I-candidate-comparison.md](research/2026-08-20-post-purchase-I-candidate-comparison.md) —
  사용자 반입 외부 딥리서치 원문 I. 후보 비교 평가표(8기준), A 페어링 적극 추천, 서비스
  레퍼런스(Walmart 대체 추천 95% 수용률 등), 데이터 소스 전수 표
- [2026-08-20-paper-flavorgraph.md](research/2026-08-20-paper-flavorgraph.md) —
  논문 정리: FlavorGraph(SciRep 2021). 레시피 100만 건 동시등장+향미 화합물 그래프 임베딩으로
  식재료 페어링 추천. T4 잔여 재료 페어링의 기술 후보, 공개 임베딩으로 PoC 즉시 실험 가능,
  영어 재료·SKU 매핑이 선결 과제. 원문 PDF는 refs/
- [2026-08-20-post-purchase-services-dedup.md](research/2026-08-20-post-purchase-services-dedup.md) —
  **리서치 5건(A·B·D·E·F) 통합 중복제거본.** 구매 이후 AI 서비스 37항목을 문제 그룹별로
  병합(탐색·레시피→장바구니·재고/기한·재구매/구독·실패 사례·컬리 현황), 다섯 문서가
  수렴하는 결론 5가지
- [2026-08-20-post-purchase-D-agentic-rag-business-feasibility.md](research/2026-08-20-post-purchase-D-agentic-rag-business-feasibility.md) —
  사용자 반입 외부 딥리서치 원문 D. Post-purchase 고객 여정 T0~T7별 Rule/RAG/Agentic 구분,
  글로벌 15개 사례, 최종 제안: 잔여 식재료 구출 셰프 + 동적 신선구독 매니저
- [2026-08-20-post-purchase-E-rag-vs-rule-boundaries.md](research/2026-08-20-post-purchase-E-rag-vs-rule-boundaries.md) —
  사용자 반입 외부 딥리서치 원문 E. "RAG가 진짜 필요한 곳 vs Rule/구독이 우월한 곳" 구분,
  Chewy·Hungryroot 등 정량 근거, 3단계 실행안(소비 우선순위 코치→자투리 closed-loop→구독 컴패니언)
- [2026-08-20-post-purchase-F-rag-patterns-service-candidates.md](research/2026-08-20-post-purchase-F-rag-patterns-service-candidates.md) —
  사용자 반입 외부 딥리서치 원문 F. 8개 RAG 패턴 라이브러리, 12개 사례 심층, 서비스 후보 5개
  (잔여재료 마법사·식단 플래너·스마트 재구매·레시피 어시스턴트·구독 조정)
- [2026-08-20-post-purchase-rag-A-commerce-cases.md](research/2026-08-20-post-purchase-rag-A-commerce-cases.md) —
  리서치 에이전트 생성. **방향 전환(구매 이후 RAG 어시스턴트) 리서치 A.** Rufus·Instacart·
  Sparky·Kroger·Tesco·DoorDash·네이버·쿠팡·SSG·Samsung Food의 RAG 지식베이스 구성과
  환각 대응 패턴, 구매 이후 기능 사례, 실패 사례(Instacart 레시피 환각·Air Canada 판결·Yummly 종료)
- [2026-08-20-post-purchase-rag-B-kurly-assets.md](research/2026-08-20-post-purchase-rag-B-kurly-assets.md) —
  리서치 에이전트 생성. **방향 전환 리서치 B.** 컬리 자산 실사(에세이형 PDP·보관법 가이드·
  상품위원회 70기준·PB·후기·에피큐어), 경쟁사 비교표, 컬리 AI 현주소(원카이루스·사내 RAG),
  컬리만 가능한 RAG 어시스턴트 후보 5개
- [2026-08-20-post-purchase-rag-C-data-rag-design.md](research/2026-08-20-post-purchase-rag-C-data-rag-design.md) —
  리서치 에이전트 생성. **방향 전환 리서치 C.** 식약처 소비기한 참고값 2,037건(식품유형 키로
  기존 조인과 직결)·보관법/폐기법 공공 문서·레시피 DB(COOKRCP01 1,156건) 라이선스 실사,
  라우팅+하이브리드 검색·수치 템플릿·거부 설계·RAGAS 평가, PoC 되는 것/안 되는 것 표

- [2026-08-18-kurly-mfds-mapping-scope.md](research/2026-08-18-kurly-mfds-mapping-scope.md) —
  **컬리↔식약처 매핑 데이터 범위 정본.** 245개가 어디서 왜 빠지는지 유형 A~I로 확정하고
  각 유형의 복구 가능성·담당을 정리. 식별자 3층 구조(listing/dealProduct/품목보고번호),
  이름+중량 매핑이 안 되는 이유(정확도 44%, 중량 불일치), 리뷰 커버리지 43.8%→86.2% 경로
- [2026-08-18-review-pipeline-A-aspect-extraction.md](research/2026-08-18-review-pipeline-A-aspect-extraction.md) —
  리서치 에이전트 생성. 리뷰 속성 발견(BERTopic/TopicGPT/TnT-LLM/opinion-unit)·ABSA(파인튜닝 vs
  LLM few-shot vs 증류)·정규화·필터·집계 기법 비교, 27k 리뷰 LLM 비용표, 6주 파이프라인 권고
- [2026-08-18-review-pipeline-B-serving-conversational-rec.md](research/2026-08-18-review-pipeline-B-serving-conversational-rec.md) —
  리서치 에이전트 생성. 리뷰 지식 저장 위치(속성 테이블/근거 RAG/요약/KG), 정형 facts vs
  Text-to-SQL vs 쿼리 빌더, 후보 제한 하이브리드 검색, 랭킹·대화 구조·그라운딩, PG 스키마 스케치
- [2026-08-18-review-pipeline-C-korean-nlp-tooling.md](research/2026-08-18-review-pipeline-C-korean-nlp-tooling.md) —
  리서치 에이전트 생성. kiwipiepy·KcELECTRA·KURE-v1·리랭커·추출 LLM 가격·한국어 데이터셋
  (AI Hub 식품 미포함, M-ABSA ko food)·국내 산업 사례 비교와 단계별 선택

- [2026-08-18-kurly-greek-yogurt-crawl-handoff.md](research/2026-08-18-kurly-greek-yogurt-crawl-handoff.md) —
  **그릭요거트 브라우저 수집 실행 인수인계.** 245개 원본 상품·47,484개 리뷰, DuckDB 구조·분석용
  뷰·검증 수치·산출물 경로와 Claude 후속 작업

- [2026-08-14-food-review-multi-agent-synthesis.md](research/2026-08-14-food-review-multi-agent-synthesis.md) —
  **식품 리뷰 데이터 최신 정본.** 독립 리서치 3건을 교차검증해 Amazon 2018·일본 NII 신규 후보를
  재판정하고, `LLM 파생 label은 권리 해결책`이라는 주장을 폐기. 공개 탐색보다 동의 수집·허가
  확보로 넘어갈 것을 권고
- 식품 리뷰 Deep Research 원문 3건 —
  [Result A](research/2026-08-14-food-review-research-result-a.md) ·
  [Result B](research/2026-08-14-food-review-research-result-b.md) ·
  [Result C](research/2026-08-14-food-review-research-result-c.md)
- [2026-08-14-food-review-dataset-deep-research-prompt.md](research/2026-08-14-food-review-dataset-deep-research-prompt.md) —
  여러 리서치 에이전트에 동일하게 전달할 식품 상품 리뷰 데이터 실사 프롬프트. 신규 후보 발굴,
  실제 파일 audit, 상품 조인, 원 UGC 권리, 공개·동의수집·제휴 경로와 3개 PoC안을 요구
- [2026-08-14-food-product-review-data-feasibility.md](research/2026-08-14-food-product-review-data-feasibility.md) —
  **식품 리뷰 후속 Gate 정본.** 국내·해외 상품 연결 리뷰의 규모·권리·내용을 검토하고, 방글라데시
  식품 리뷰 7,947건을 조건부 기술 proxy로, K-FIND 동일상품 동의 수집 리뷰 240~300건을 실제 답변
  근거로 사용하는 이중 트랙을 권고
- [2026-08-14-data-first-dataset-feasibility.md](research/2026-08-14-data-first-dataset-feasibility.md) —
  **현재 선행 Gate.** 상품 카테고리보다 데이터 권리·상품–리뷰 조인·밀도를 먼저 검증한다.
  Amazon Grocery·Sephora·USDA·Open Food Facts·K-FIND·AI Hub 등 후보 비교, 해외 리뷰 번역 gold
  절차, 카테고리 채택·중단 기준

- [kurly-ai-deep-research-prompts.md](research/kurly-ai-deep-research-prompts.md) —
  **AI 서비스 재기획용 Deep Research 프롬프트 6종.** 각 블록을 독립적으로 복사해 실행 가능하며,
  컬리 Company Thesis → 경쟁사 → 데이터 권리 → 문제 맥락 → 후보 생성 → 최종 선택 순으로 구성
- [gemini-kurly-ai-commerce-strategy.md](research/gemini-kurly-ai-commerce-strategy.md) —
  Gemini 심층 리서치 원본. 에이전틱 커머스·대화형 쇼핑 사례, 7개 패턴, 컬리 자산 매핑
- [SYNTHESIS-ingested-research.md](research/SYNTHESIS-ingested-research.md) — **먼저 읽을 것.**
  아래 4건의 교차 요약 + 충돌 지점 + 챗봇 개발 시사점
- [4sa-ai-comparison-1-regulation-focus.md](research/4sa-ai-comparison-1-regulation-focus.md) —
  국내 4사 AI 비교 (규제·거버넌스 상세)
- [4sa-ai-comparison-2-feature-focus.md](research/4sa-ai-comparison-2-feature-focus.md) —
  국내 4사 AI 비교 (기능 인벤토리·모델 구조 상세)
- [4sa-ai-comparison-3-evidence-focus.md](research/4sa-ai-comparison-3-evidence-focus.md) —
  국내 4사 AI 비교 (근거 등급·인과성 검증 엄격)
- [global-food-chatbot-benchmark.md](research/global-food-chatbot-benchmark.md) —
  글로벌 식품 챗봇 벤치마크(DoorDash·Albertsons·Instacart 등) + 패턴 라이브러리

### AI 서비스 재기획 원문 (2026-08-13, Claude·Gemini)

- [2026-08-13-replanning-01-company-thesis-claude.md](research/2026-08-13-replanning-01-company-thesis-claude.md) —
  컬리 Company Thesis. Gemini 01 대응본은 제출되지 않음
- [2026-08-13-replanning-02-competitor-claude.md](research/2026-08-13-replanning-02-competitor-claude.md) —
  Claude의 쿠팡·네이버·배민 구조 비교 원문
- [2026-08-13-replanning-02-competitor-gemini.md](research/2026-08-13-replanning-02-competitor-gemini.md) —
  Gemini의 국내 커머스 AI·서비스 후보 비교 원문
- [2026-08-13-replanning-03-data-feasibility-claude.md](research/2026-08-13-replanning-03-data-feasibility-claude.md) —
  Claude의 공개 데이터·라이선스 타당성 조사 원문
- [2026-08-13-replanning-03-data-feasibility-gemini.md](research/2026-08-13-replanning-03-data-feasibility-gemini.md) —
  Gemini의 공개 데이터·라이선스 타당성 조사 원문
- [2026-08-13-replanning-04-problem-context-claude.md](research/2026-08-13-replanning-04-problem-context-claude.md) —
  Claude의 고객·실무자 문제와 사용 맥락 조사 원문
- [2026-08-13-replanning-04-problem-context-gemini.md](research/2026-08-13-replanning-04-problem-context-gemini.md) —
  Gemini의 고객·실무자 문제와 사용 맥락 조사 원문

### 딥리서치 (2026-08-13, Claude 수행 — 챗봇 설계용)

- [deep-00-SYNTHESIS-chatbot-design.md](research/deep-00-SYNTHESIS-chatbot-design.md) —
  **먼저 읽을 것.** 5개 축 교차 종합 + 통합 권고 아키텍처 v0 + 다음 논의 안건
- [deep-01-agentic-rag-architecture.md](research/deep-01-agentic-rag-architecture.md) —
  Agentic RAG 패턴(단일 에이전트 vs multi-agent), 프레임워크, 라우팅, tool 설계, 메모리
- [deep-02-grocery-chatbot-engineering.md](research/deep-02-grocery-chatbot-engineering.md) —
  DoorDash/Instacart/Uber/Rufus 구현 상세, Recipe-to-Cart, 대체재 추천, 재고 grounding
- [deep-02b-evidence-reliability.md](research/deep-02b-evidence-reliability.md) —
  (부록) 위 근거의 신뢰도 등급 재구성 + 2주 내 기술 검증 제안
- [deep-03-safety-regulation-guardrails.md](research/deep-03-safety-regulation-guardrails.md) —
  식품표시광고법·AI기본법·알레르겐 22종·소비기한, 가드레일 프레임워크, 설계 권고 12항
- [deep-04-pgvector-rag-stack.md](research/deep-04-pgvector-rag-stack.md) —
  pgvector 규모 한계·하이브리드 검색·한국어 임베딩/FTS·스키마 예시
- [deep-05-evaluation-cost-control.md](research/deep-05-evaluation-cost-control.md) —
  평가 프레임워크·LLM-judge 보정·A/B 설계·모델 단가/캐싱·월 비용 산정

## Repository

- Team Repository: `../oish-repo`
  - Remote: `https://github.com/openLeeWorld/KDT-2-AI-Integrated-Project-Team5-AI`
  - 팀 공식 환경 가이드: repo GitHub Wiki의 `Wiki_Setup` 페이지

## Upstream

- Ideation Wiki: `../../ideation` (oish의 Canonical Brief는 아직 없음)
