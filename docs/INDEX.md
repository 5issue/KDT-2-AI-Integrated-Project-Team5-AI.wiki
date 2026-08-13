# INDEX — oish Wiki Navigation Map

이 파일은 요약문이 아니라 navigation map이다. 여기서 답이 나오면 멈춘다.

## 구조

| 영역 | 위치 | 상태 |
|---|---|---|
| 미분류 투척함 | `inbox/` | 비어 있음 (정상 상태. 들어오면 Agent가 ingest) |
| 프로젝트 이해·기획 | `docs/product/` | 2건 |
| 리서치 | `docs/research/` | 12건 |
| Architecture 이해·설계 분석 | `docs/architecture/` | 없음 (필요 시 생성) |
| 개인 판단 기록 | `docs/decisions/` | 1건 |

폴더는 실제 문서가 생길 때 만든다. 문서를 추가하면 이 INDEX에 한 줄 등록한다.

## Product (프로젝트 이해)

- [kurly-ai-food-assistant-overview.md](product/kurly-ai-food-assistant-overview.md) —
  컬리 AI 푸드 어시스턴트 기술 개요(팀 공유 초안 사본). **내 담당: ② AI 챗봇(AgenticRAG)**
- [basket-copilot-proposal-draft.md](product/basket-copilot-proposal-draft.md) —
  '완성 장바구니 AI 코파일럿' 제안 초안 (**리서치 에이전트 생성, 사용자 검토 대기** —
  사용자 작성 아님)

## Decisions (개인 판단 기록)

- [2026-08-13-chatbot-problem-evidence-ai-decision.md](decisions/2026-08-13-chatbot-problem-evidence-ai-decision.md) —
  챗봇 방향 **권고안(사용자 결정 대기)**. 딥리서치를 "문제 → 근거 신뢰도 → AI 해결 방식"으로
  재구성 + 코파일럿 초안 검증 소견 + 다음 단계 3건 (deep-02b의 정리본)

## Research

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
