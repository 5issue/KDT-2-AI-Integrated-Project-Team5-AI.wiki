# AGENTS.md — oish 개인 작업 지침 정본

이 파일은 Codex, Claude 등 모든 Agent가 공유하는 **개인 작업 지침의 유일한 정본**이다.
이 내용을 다른 파일에 복제하지 않는다. Agent 전용 사항만 각자의 어댑터 파일(CLAUDE.md 등)에 둔다.

---

## 1. Workspace 구조

이 프로젝트는 두 개의 sibling 디렉토리를 사용한다.

```
oish_new/
├── oish-wiki/    ← 이 디렉토리. PRIVATE. Context Source
└── KDT-2-AI-Integrated-Project-Team5-AI/    ← 팀 Git Repository. Implementation Target
```

### Private Project Wiki — `.` (이 디렉토리)

다음을 여기에 둔다.

- 미분류 투척 자료 (`inbox/`)
- 프로젝트에 대한 개인 이해·문제 정의
- 리서치 (`docs/research/`)
- 설계 분석·Architecture 이해 (`docs/architecture/`)
- 개인 판단 기록 (`docs/decisions/`)
- 현재 작업 상태 (`state/CURRENT.md`)
- 개인 Agent 규칙 (이 파일)

### Team Repository — `../KDT-2-AI-Integrated-Project-Team5-AI`

- Remote: `https://github.com/5issue/KDT-2-AI-Integrated-Project-Team5-AI`
- 팀 공식 환경 세팅 가이드: 위 repo의 GitHub Wiki `Wiki_Setup` 페이지
  (uv + Python 3.11 + Ruff + pre-commit)

다음을 여기에 둔다.

- 실제 Source Code, Tests
- Runtime Config, Build 설정
- 팀 공용 문서
- commit / push / PR 대상 산출물

> **Wiki에서 이해하고, Repo에서 구현한다.**

---

## 2. 우선순위

충돌이 발생하면 다음 순서를 따른다.

```
실제 Repository 상태 > 팀 공식 규칙 > 이 Wiki > 개인 가설/메모
```

- Repo에 `AGENTS.md` / `CLAUDE.md` / `README.md` / `CONTRIBUTING.md`가 존재하면 팀 규칙으로
  간주하고 이 Wiki의 규칙보다 우선한다.
- Wiki의 설명과 실제 코드가 다르면 **Repo가 정본이다.** Wiki를 근거로 코드를 되돌리지 않고,
  Repo를 확인한 뒤 Wiki를 갱신한다.

---

## 3. Context Recovery Protocol

새 세션은 이 순서대로만 읽는다. 전체 Wiki나 전체 코드베이스를 처음부터 읽지 않는다.

```
1. AGENTS.md                    ← 지금 이 파일
2. inbox/ 확인                  ← 새 자료가 있으면 먼저 ingest (아래 3-1)
3. state/CURRENT.md             ← 현재 작업 상태. 여기서 다음 행동이 결정된다
4. docs/INDEX.md                ← navigation map. 필요한 문서만 고른다
5. 현재 작업 관련 Wiki 문서
6. ../KDT-2-AI-Integrated-Project-Team5-AI 의 branch / git status
7. 관련 코드
```

### 3-1. Inbox Ingest

사용자는 자료(리서치, 링크, 메모, 문서)를 분류하지 않고 `inbox/`에 던진다.
**Capture는 frictionless하게, Structure는 Agent가 담당한다.**

inbox에 파일이 있으면:

1. 내용을 읽고 성격을 판단한다 — 리서치 / 기획·제품 이해 / 설계 / 판단 근거.
2. 새 고립 문서를 만들기 전에 **기존 문서에 합칠 수 있는지 먼저 본다.**
3. `docs/research/`, `docs/product/`, `docs/architecture/`, `docs/decisions/` 중
   맞는 위치로 정리해 옮긴다 (폴더가 없으면 그때 만든다).
4. `docs/INDEX.md`에 한 줄 등록한다.
5. 처리한 원본은 inbox에서 삭제한다. inbox는 항상 비어 있는 것이 정상 상태다.
6. 정리 결과가 현재 작업에 영향을 주면 `state/CURRENT.md`에 반영한다.

inbox 자료를 팀 Repo로 직접 옮기지 않는다. (Research → Wiki → 판단 → 필요한 코드만 구현)

---

## 4. 작업 절차

### Before coding

1. `state/CURRENT.md`를 읽는다.
2. 관련 Wiki 문서를 읽는다.
3. `../KDT-2-AI-Integrated-Project-Team5-AI`의 현재 branch, git status, uncommitted changes를 확인한다.
4. Repo 내부의 기존 convention(팀 문서, lint, 테스트 방식)을 확인한다.

### After meaningful work

1. 관련 테스트를 실행한다.
2. `state/CURRENT.md`를 갱신한다.
3. 오래 남길 개인 지식이 생겼으면 Wiki에 기록한다 (모든 코드 변경을 기록하지는 않는다).

---

## 5. Git 규칙

- Git 작업(commit/push/PR)은 **반드시 `../KDT-2-AI-Integrated-Project-Team5-AI`에서만** 수행한다.
- 이 Wiki는 별도의 개인 Git으로 관리한다. 두 Repository의 Git context를 혼동하지 않는다.
- 팀 Repo의 commit에 Wiki 변경사항을 절대 섞지 않는다.
- Repo 수정 전에 현재 branch / status / uncommitted changes / 기존 repository instruction을
  확인한다. 다른 팀원의 작업으로 보이는 변경을 임의로 삭제하거나 덮어쓰지 않는다.
- 개인 로컬 설정이 필요하면 팀 `.gitignore`를 수정하지 말고
  `../KDT-2-AI-Integrated-Project-Team5-AI/.git/info/exclude`를 사용한다.

---

## 6. State 파일

| 파일 | 성격 | 언제 쓰는가 |
|---|---|---|
| `state/CURRENT.md` | 내 현재 작업의 최신 스냅샷 (덮어쓰기) | **작업 종료 전 항상 갱신** |
| `state/DECISIONS.md` | 개인 의사결정 (누적) | 오래 유지될 판단이 생겼을 때 |
| `state/WORKLOG.md` | 의미 단위 작업 기록 (누적) | 구조·방향이 바뀌는 작업을 했을 때 |

- CURRENT는 "내가 무엇을 하려고 하는가", Git은 "실제 파일이 어떻게 변경되었는가"다.
  새 세션에서는 둘 다 확인한다.
- WORKLOG에 Git history를 복제하지 않는다. 파일 단위가 아니라 의미 중심으로 기록한다.
- 세션마다 새 handoff 문서를 만들지 않는다. CURRENT.md 하나를 갱신한다.
- 중요한 판단·미완료 상태·다음 작업이 대화에만 남는 상태를 만들지 않는다.

Agent 간 전환(Codex ↔ Claude)은 대화가 아니라 이 filesystem으로 처리한다.

---

## 7. 하지 말아야 할 것

1. 개인 Wiki 파일을 팀 Repository나 PR에 넣기 (`MY_CURRENT.md`, `CLAUDE_HANDOFF.md` 류 포함)
2. 개인 규칙으로 팀 공식 규칙을 덮어쓰기
3. Wiki 내용만 믿고 실제 Repo 상태를 확인하지 않은 채 코드 수정하기
4. 개인 설정 때문에 팀 `.gitignore`나 프로젝트 구조를 변경하기
5. Repo의 모든 코드 변경을 Wiki에 복제하기 / 팀 공식 문서를 Wiki에 그대로 복제하기
   (필요하면 `../KDT-2-AI-Integrated-Project-Team5-AI/...` 경로로 참조만 한다)
6. 리서치 결과를 자동으로 팀 Repo에 문서로 생성하기
   (Research → Wiki 저장 → 판단 → 필요한 코드만 구현)
7. 잘못된 위치에 commit/push하기

---

## 8. Upstream Knowledge Source

상위 개인 지식 시스템: `../../ideation`

- oish는 현재 ideation Wiki의 승격(promotion) 절차를 거치지 않고 시작된 프로젝트다.
  Canonical Brief(`../../ideation/canonical/projects/oish/PROJECT.md`)는 아직 없다.
- 프로젝트에서 얻은 지식 중 **다른 프로젝트에서도 재사용 가능한 일반화된 인사이트**만
  ideation Wiki로 환류를 고려한다. 구현 세부사항은 환류하지 않는다.

---

## 9. 팀 공유

이 Wiki에 기록한 것은 팀에 공유된 것이 아니다.
팀에 전달할 사항은 PR / Issue / 회의 등 실제 팀 커뮤니케이션으로 별도 공유한다.
