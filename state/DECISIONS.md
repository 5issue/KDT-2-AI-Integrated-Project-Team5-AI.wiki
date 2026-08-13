# Decisions

개인 작업 과정의 오래 유지될 판단만 누적 기록한다. (최신이 위)

---

## 2026-08-13 — 자료 입력은 inbox 단일 창구

- **결정**: 리서치·메모 등 새 자료는 `oish-wiki/inbox/`에 분류 없이 넣는다.
  Agent가 세션 시작 시 ingest하여 `docs/` 아래로 정리하고 INDEX에 등록한다.
- **이유**: 상위 ideation Wiki와 동일한 패턴. Capture는 frictionless하게,
  Structure는 Agent가 담당. 루트 `oish/`에 두면 wiki git 버전 관리 밖이라 제외.

## 2026-08-13 — 팀 repo는 KDT-2 Team5 AI, 환경은 팀 Wiki_Setup 가이드 준수

- **결정**: placeholder를 버리고 `oish-repo`를
  `https://github.com/openLeeWorld/KDT-2-AI-Integrated-Project-Team5-AI` clone으로 교체.
  환경은 팀 GitHub Wiki `Wiki_Setup` 가이드(uv + Python 3.11 + Ruff + pre-commit)를 따른다.
- **이유**: 팀 공식 규칙 > 개인 구조. repo에 이미 uv.lock 등 스캐폴딩이 있어
  `uv sync` 재현 방식이 정본이다.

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
