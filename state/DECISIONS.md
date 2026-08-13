# Decisions

개인 작업 과정의 오래 유지될 판단만 누적 기록한다. (최신이 위)

---

## 2026-08-13 — Workspace 구조: wiki/repo sibling 분리

- **결정**: `oish/` 아래에 `oish-wiki/`(개인, Context Source)와 `oish-repo/`(팀,
  Implementation Target)를 sibling으로 분리. 각각 독립된 git history를 가진다.
- **이유**: 작업지시서(../작업지시서.md)의 원칙 — 개인 지식과 팀 산출물을 같은
  repository에 섞지 않는다. 팀 commit에 개인 문서가 유입되는 것을 구조적으로 차단.
- **주의**: 팀 repo가 이미 원격에 존재한다면 placeholder `oish-repo`를 clone으로
  교체한다. 그 경우에도 wiki는 그대로 유지된다.

## 2026-08-13 — Agent 규칙은 AGENTS.md 단일 정본

- **결정**: 개인 Agent 규칙은 `AGENTS.md` 하나만 정본으로 두고, `CLAUDE.md`는
  `@AGENTS.md` import + Claude 전용 최소 사항만 둔다.
- **이유**: 상위 ideation Wiki와 동일한 패턴. Codex ↔ Claude 전환 시 규칙 이원화 방지.
