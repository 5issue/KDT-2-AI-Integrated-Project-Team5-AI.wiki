# Current Work

## Current goal

로컬 개발 환경 세팅 완료. 프로젝트 본 작업(구현) 시작 대기.

## Repository

`../oish-repo` — `https://github.com/openLeeWorld/KDT-2-AI-Integrated-Project-Team5-AI` clone.
팀 스캐폴딩 완료 상태 (pyproject.toml, uv.lock, pre-commit, CI 워크플로).

## Current branch

main (origin/main과 동일, clean)

## Working on

(없음 — 환경 세팅 직후)

## Environment

- uv 0.9.10 / Python 3.11.14 (.venv) / `uv sync` 완료 (dev: ruff, pytest, pre-commit 등 19패키지)
- pre-commit 훅 설치 완료, `pre-commit run --all-files` 전체 통과
- `.env`는 `.env.example` 복사본 (API 키 값은 비어 있음 — 필요 시 직접 기입)
- 참고: `src/`, `tests/` 디렉토리는 아직 repo에 없음 (팀이 아직 안 만든 상태)

## Relevant repo files

- `../oish-repo/pyproject.toml` — Python `==3.11.*`, Ruff(E,F,I,N,W / line 88), pytest
- `../oish-repo/.pre-commit-config.yaml`
- `../oish-repo/.github/workflows/` — ci / codeql / security
- `../oish-repo/AGENTS.md`, `CLAUDE.md` — **존재하지만 비어 있음** (팀 규칙 미작성)

## Relevant wiki

- `AGENTS.md` — 개인 작업 지침 정본 (inbox ingest 절차 포함)
- `docs/INDEX.md` — navigation map

## Completed

- 2026-08-13: oish-wiki / oish-repo 분리 구조 구축, 각각 독립 git 초기화
- 2026-08-13: `inbox/` 투척함 + ingest 규칙 추가 (사용자는 분류 없이 던지고 Agent가 소화)
- 2026-08-13: placeholder repo를 실제 팀 repo clone으로 교체, 팀 GitHub Wiki
  `Wiki_Setup` 가이드에 맞춰 환경 세팅 (uv + Python 3.11 + Ruff + pre-commit) 및 검증

## Next

1. oish(팀 프로젝트)가 무엇을 만드는지 정의 확보 → `docs/product/`에 개인 이해 기록
2. 팀이 `src/`, `tests/` 구조를 잡으면 convention 확인
3. `.env`에 필요한 API 키 기입 (사용자 직접)

## Open questions

- "oish"라는 이름과 팀 repo(KDT-2 Team5 AI)의 관계 — 프로젝트 목표·도메인 정의 필요
- `.env.example`의 팀원 메모: 이번엔 모노리포 단일 .env가 아니라 **서브폴더별 .env 관리**
  방향 제안됨 → 구현 시작 시 팀 방침 확인
- push 권한: gh 계정 subeomsp 로그인됨, SSH 키는 미등록 (https + gh 인증으로 push 가능 예상)
