# Current Work

## Current goal

**컬리 AI 푸드 어시스턴트 — ② AI 챗봇(AgenticRAG) 개발** (내 담당 태스크).
현재 단계: 리서치 소화 완료 → 딥리서치 수행 중 → 이후 설계·구현은 사용자와 함께 진행.

## Repository

`../oish-repo` — `https://github.com/openLeeWorld/KDT-2-AI-Integrated-Project-Team5-AI`.
환경 세팅 완료(uv/Python 3.11/pre-commit). `src/`, `tests/` 아직 없음. 챗봇 코드 미착수.

## Current branch

main (clean)

## Working on

- 2026-08-13: inbox 리서치 4건 ingest 완료 → `docs/research/` + SYNTHESIS 노트
- 2026-08-13: AgenticRAG 챗봇 딥리서치 5건 완료 → `docs/research/deep-01~05`,
  종합·권고 아키텍처 v0는 `docs/research/deep-00-SYNTHESIS-chatbot-design.md`
- 2026-08-13: 리서치 에이전트가 추가 산출물 2건 생성 — ① 딥리서치를 "문제→근거 신뢰도→
  AI 해결 방식" 구조로 재구성한 권고안(`docs/decisions/2026-08-13-chatbot-problem-evidence-ai-decision.md`,
  deep-02b의 정리본), ② '완성 장바구니 코파일럿' 제안 초안(`docs/product/basket-copilot-proposal-draft.md`).
  **주의: 둘 다 에이전트 산출물이며 사용자가 작성·확정한 것이 아님.** 최초 저장 시
  "사용자(수범) 작성/제시"로 잘못 표기된 것을 교정했음 — 두 문서 모두 사용자 검토 대기.
- 사용자는 Gemini에서도 별도 리서치를 받을 예정 → 도착하면 inbox로 들어올 것
- **다음 세션 시작점: deep-00-SYNTHESIS의 논의 안건 6개 + decisions 권고안의 "다음 단계"
  3건을 사용자와 검토·결정**

## Relevant repo files

- `../oish-repo/pyproject.toml` — Python 3.11, Ruff, pytest (아직 dependencies 없음)

## Relevant wiki

- `docs/product/kurly-ai-food-assistant-overview.md` — 프로젝트 기술 개요 (담당 범위 정의)
- `docs/research/SYNTHESIS-ingested-research.md` — 소화된 리서치 종합 (먼저 읽기)
- `docs/INDEX.md` — 전체 리서치 목록

## 챗봇 설계의 확정된 제약 (기술 개요 기준)

- AgenticRAG: LLM이 도구(레시피 검색/재고 조회/장바구니 담기)를 상황 판단으로 선택
- 유통기한 알림 = 규칙(날짜 계산), LLM은 문구 다듬기만
- 안전 안내(폐기법·알레르기) = 검증 문서 RAG grounding, 즉흥 생성 금지
- 저장소는 PostgreSQL + pgvector 단일, LLM은 상용 API, 비용은 배치+캐싱으로 통제

## Completed

- 2026-08-13: workspace 구축, 팀 repo clone + 환경 세팅, inbox ingest 체계 도입
- 2026-08-13: 리서치 4건 소화(4사 비교 3건 + 글로벌 챗봇 벤치마크), 충돌 지점 정리

## Next

1. Gemini 리서치 도착 시 inbox ingest → deep-00-SYNTHESIS와 대조·병합
2. **사용자와 함께**: deep-00의 논의 안건 6개 결정(프레임워크/DB 호스팅/임베딩/데이터 확보/
   MVP 범위) → 챗봇 아키텍처 확정 → repo에 구현 시작 (여기부터는 단독 진행 금지,
   사용자가 "다음 작업은 함께 진행하자"고 명시함)

## Open questions

- 폐기법 안내 근거 문서(내부 가이드)를 누가 준비하는지 (팀 확인 필요 사항)
- 챗봇 UI 진입점: 빈 입력창 대신 선제 제안형(알림 카드 → 대화)으로 갈지 — 리서치 권고와
  기술 개요 사이에서 팀 논의 필요
