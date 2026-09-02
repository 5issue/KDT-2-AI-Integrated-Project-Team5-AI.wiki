# 컬리 퍼스널 푸드 큐레이터 — 전체 설계안 v2

> 상태: **데이터 Gate 결과 반영 전 잠정 설계** (2026-08-14)  
> 기준 기획서: [컬리 퍼스널 푸드 큐레이터 제품 기획서 v1](../product/kurly-personal-food-curator.md)  
> 선행 Gate: [데이터 우선 공개 데이터셋 조사와 카테고리 선택 Gate](../research/2026-08-14-data-first-dataset-feasibility.md)  
> 변경 이유: 제품 전체 대상과 PoC 대표 페르소나를 분리하고, 고객 문제에서 기능·데이터·RAG 구현이
> 바로 이어지도록 다시 설계했다.  
> 데이터 전제: 컬리 내부자료·무단 크롤링 없이 PoC를 만들고 실제 컬리 연동은 후속 Phase로 분리한다.

> **구현 보류:** 현재 문서의 요거트 catalog, 운동 맥락, 20~30개 상품 범위는 데이터 확보 가능성을
> 확인하기 전에 세운 가설이다. 상품·리뷰 데이터의 이용권리와 실제 파일 audit가 끝나기 전에는
> P1 구현 범위로 확정하지 않는다. 선택된 데이터의 세부 카테고리와 속성 분포를 기준으로 이 설계를
> 다시 작성한다.

## 한 줄 피치

> 우리는 **식품 선택 기준이 복잡한 고객**의 **매번 영양표시와 상품 설명을 비교하는 문제**를
> **개인의 식생활 기준으로 컬리의 선별 상품을 다시 좁혀주는 AI 퍼스널 큐레이터**로 해결한다.

### PoC 한 줄 피치

> 우리는 **운동과 식단 관리를 병행하는 고객**의 **영양과 맛을 함께 비교하기 어려운 문제**를
> **개인 기준으로 요거트의 선택 이유와 아쉬운 점을 설명하는 AI 큐레이터**로 해결한다.

제품 한 줄 피치는 장기 방향이고, PoC 한 줄 피치는 첫 검증 대상을 좁힌 것이다. 운동하는 사람만을
위한 제품으로 방향을 바꾼 것이 아니다.

---

## 1. 누구의 어떤 문제를 해결하는가

### 1.1 제품 전체 대상과 PoC 대상

| 구분 | 대상 | 역할 |
|---|---|---|
| 제품 전체 대상 | 영양·취향·가격·생활 조건을 함께 보고 식품을 고르는 고객 | 장기 제품 범위 |
| PoC 대표 페르소나 | 주 2~4회 운동하며 식단을 관리하지만 맛없는 기능성 식품은 원하지 않는 20~30대 직장인 | 기능·과제·인터뷰를 구체화하는 검증 가설 |
| 의료 대상 아님 | 질환 진단·치료·임상 식단이 필요한 사용자 | 추천하지 않고 정보 비교 또는 전문가 확인으로 전환 |

### 1.2 PoC 대표 페르소나

가칭 `균형형 식단 관리자`는 다음 행동을 보인다고 가정한다.

- 아침이나 운동 후에 먹을 요거트를 반복 구매한다.
- 당류와 단백질을 확인하지만 맛·식감·가격도 중요하게 생각한다.
- 영양 조건이 좋아도 너무 시거나 인공적인 단맛이 강하면 다시 사지 않는다.
- 여러 상품의 영양표시와 설명을 직접 오가거나, 비교가 귀찮아 익숙한 상품을 다시 산다.
- 절대적으로 가장 건강한 상품보다 자신이 꾸준히 먹을 수 있는 상품을 원한다.

이 항목은 조사로 확인된 사실이 아니라 PoC 대상자를 모집하고 문제를 검증하기 위한 가설이다.

### 1.3 문제 발생 순간

```text
운동을 마치거나 다음 주 아침 식사를 준비함
→ 반복해서 먹을 요거트를 새로 고르려 함
→ 당류·단백질·제공량을 여러 PDP에서 확인
→ 산미·꾸덕함·단맛 정보는 설명을 다시 읽음
→ 모든 조건을 만족하는 상품이 없어 무엇을 포기할지 판단
→ 피로하면 기존 상품 재구매 또는 선택 포기
```

### 1.4 첫 Job

> “매일 먹을 요거트를 고르고 싶은데, 당류는 낮추고 단백질은 챙기면서도 너무 시거나 인공적인
> 단맛이 강한 것은 피하고 싶다. 내 기준에서 무엇이 가장 나은지 이유와 아쉬운 점까지 알려줘.”

`운동 후`라는 상황은 이 Job을 시작하는 대표 맥락이다. 시스템은 운동을 언급했다는 이유만으로
단백질 목표량이나 영양 임계값을 자동 설정하지 않는다. 수치와 우선순위는 고객이 직접 확정한다.

### 1.5 문제–해결–기능

| ID | 고객 문제 | 해결 방식 | PoC 기능 |
|---|---|---|---|
| P-01 | 자연어 조건을 검색어와 필터로 나누기 어렵다. | 문장을 확인 가능한 기준으로 구조화한다. | F-02 기준 해석, F-03 최소 재질문, F-04 기준 chip |
| P-02 | 제품별 제공량이 달라 숫자를 바로 비교할 수 없다. | 단위를 정규화하고 코드로 판정한다. | F-05 구조화 상품 비교 |
| P-03 | 산미·식감·단맛은 숫자 필터로 찾기 어렵다. | 허가된 설명에서 후보별 근거를 찾는다. | F-06 Simple Evidence RAG |
| P-04 | 모든 조건을 만족하는 상품이 없으면 결정하기 어렵다. | 후보별로 얻는 것과 포기할 것을 함께 보여준다. | F-07 trade-off 결과 카드 |
| P-05 | 정보가 사실인지, 없는 정보인지 구분하기 어렵다. | 출처·조회일·확인 불가를 노출한다. | F-08 근거·unknown drawer |
| P-06 | 기준을 바꿀 때 처음부터 다시 비교해야 한다. | chip 수정 후 같은 후보를 즉시 재계산한다. | F-09 재비교 |

### 1.6 ① 상품 추천과 ② 챗봇의 경계

| ① 상품 추천 파이프라인 | ② 퍼스널 푸드 큐레이터 |
|---|---|
| 구매·장바구니 맥락으로 후보 생성·랭킹 | 고객의 명시적 기준 이해·확인·수정 |
| 추천 카드·노출 성과 최적화 | 주어진 후보의 차이·trade-off·근거 설명 |
| 실제 catalog·가격·재고 후보 제공 | evidence·unknown·안전 정책 적용 |
| 장바구니·결제로 handoff | 구조화 기준과 비교 결과를 ①에 반환 |

PoC에서는 20~30개 데모 catalog가 ①의 후보 응답을 대신한다. 데모 catalog 전체에서 조건에 맞는
후보를 좁히는 것은 비교 경험을 검증하기 위한 adapter이며, 운영 추천 모델을 구현하는 것이 아니다.

---

## 2. 실제로 들어가는 기능

### 2.1 PoC 기능 목록

| ID | 기능 | 사용자가 보는 결과 | 구현 핵심 |
|---|---|---|---|
| F-01 | 목적형 시작 | `아침마다 먹을 요거트`, `운동 후 먹을 요거트` 카드 | 고정 UI·세션 context |
| F-02 | 자연어 기준 해석 | 당류·단백질·산미·단맛·가격 기준 후보 | LLM structured output |
| F-03 | 최소 확인 질문 | 결과를 바꾸는 누락조건 한 가지 질문 | 고정 질문 정책 + LLM 문장화 |
| F-04 | 기준 확인·수정 | `당류 ≤ 5g`, `단백질 우선`, `산미 약하게` chip | schema validation·사용자 확인 |
| F-05 | 정량 후보 비교 | 동일 제공량 기준으로 통과·아쉬움 판정 | allowlist query·결정적 계산 |
| F-06 | 정성 근거 검색 | 산미·식감·용도에 관한 출처 문장 | Simple Evidence RAG |
| F-07 | trade-off 설명 | 1~3개 후보의 맞는 점·아쉬운 점 | reason code + grounded LLM |
| F-08 | 근거·unknown | 출처·조회일·확인되지 않은 항목 | provenance validator |
| F-09 | 기준 변경·재비교 | chip 변경 즉시 결과와 설명 갱신 | 상태 갱신·재계산 |
| F-10 | 안전 전환 | 의료 질문 중단 또는 수치 비교로 전환 | Green/Yellow/Red policy |
| F-11 | 평가 trace | token·비용·검색 chunk·결정 이유 기록 | 내부 trace 저장 |

### 2.2 기능별 완료 조건

#### F-01 목적형 시작

- 빈 채팅창만 보여주지 않는다.
- 사용자는 `아침마다 먹을 요거트`와 `운동 후 먹을 요거트` 중 하나를 선택하거나 직접 입력한다.
- 선택한 상황은 세션 context일 뿐, 영양 기준으로 자동 변환하지 않는다.

#### F-02~F-04 기준 해석·확인

- LLM은 허용된 필드만 포함한 JSON을 출력한다.
- 시스템은 추출한 기준을 chip으로 보여주고 사용자가 수정할 수 있게 한다.
- 결과 순서를 바꿀 가능성이 큰 값이 비어 있을 때만 최대 한 번 질문한다.
- 사용자가 숫자 기준을 모르면 임의의 건강 기준을 만들지 않고 상대 우선순위만 사용한다.

#### F-05 정량 후보 비교

- 1회 제공량과 100g 값을 구분해 계산한다.
- 당류 임계값, 단백질 정렬, 가격 계산은 LLM이 수행하지 않는다.
- hard constraint를 만족하지 못한 이유는 reason code로 남긴다.
- 상품이 데모 catalog에 없으면 결과에 포함하지 않는다.

#### F-06 Simple Evidence RAG

- 이미 조회된 후보의 허가된 상품 설명만 검색한다.
- 산미·식감·단맛·먹는 상황처럼 비정형 문장에 있는 근거만 담당한다.
- 검색 결과가 없거나 의미가 불분명하면 값을 채우지 않고 `확인 불가`로 반환한다.
- RAG가 새로운 상품을 후보에 추가하거나 영양 숫자를 판정하지 않는다.

#### F-07~F-09 결과·수정

- 각 후보는 `맞는 점 / 아쉬운 점 / 확인 불가` 세 영역을 가진다.
- 장점을 말할 때도 사용자 기준과 연결된 이유가 있어야 한다.
- 기준 chip을 바꾸면 후보 판정과 설명이 함께 바뀐다.
- 최종 문장은 구조화 계산 결과와 검색된 evidence 밖의 사실을 추가하지 않는다.

#### F-10~F-11 안전·관찰

- 질환별 임계값, 치료 효과, 섭취 안전을 생성하지 않는다.
- 모든 LLM 호출에 입력·출력·캐시·reasoning token과 지연시간을 기록한다.
- 모든 검색에 query, 후보 상품, 반환 chunk ID와 score를 기록한다.

### 2.3 PoC에서 하지 않는 기능

- 실제 컬리 회원·구매·검색·클릭 이력 연동
- 실제 컬리 PDP·리뷰·MD 내부자료의 무단 수집
- 전체 컬리 catalog 추천·랭킹
- 실시간 재고·배송·장바구니·결제
- 요거트 외 다중 카테고리
- 질환별 상품 추천·치료 식단·건강 결과 예측
- 사용자 확인 없는 장기 memory
- Agentic RAG·multi-agent·전용 vector DB

---

## 3. Phase 지도

```text
Phase 0  페르소나·문제·데이터 Gate
   ↓
Phase 1  요거트 선택 PoC — Hybrid Evidence RAG
   ↓
Phase 2  제품 MVP — 저장 가능한 나의 식품 기준
   ↓
Phase 3  컬리 catalog·① 추천 연동
   ↓
Phase 4  카테고리·데이터·AI 고도화
```

| Phase | 검증 질문 | 기능 범위 | 다음 Gate |
|---|---|---|---|
| P0 | 대표 페르소나가 실제로 복합 비교 문제를 겪는가? | 인터뷰·데이터 audit·gold schema | 문제 반복·데이터 확보 |
| P1 | 대화+근거가 숫자 필터보다 선택을 잘 돕는가? | F-01~F-11, 한 카테고리·테스트 계정 | 과제 성공·근거·비용 |
| P2 | 저장한 기준을 다시 쓸 가치가 있는가? | 실제 계정 Profile CRUD·다중 진입점 | 재사용·삭제 통제 |
| P3 | 실제 컬리 후보에서도 가치가 유지되는가? | catalog·가격·재고·① adapter·공식 evidence | 제한 beta 성과 |
| P4 | 범위와 기술을 넓혀도 품질·비용이 유지되는가? | 카테고리 확장·추출 자동화·Agent 비교 | 카테고리별 운영 Gate |

Phase는 새로운 제품 아이디어를 덧붙이는 목록이 아니다. 같은 `개인 기준으로 상품을 비교하고
이유와 아쉬운 점을 설명한다`는 제품을 위험이 작은 순서대로 구현한다.

---

## 4. Phase 0 — 페르소나·문제·데이터 Gate

### 4.1 문제 인터뷰

- 주 2회 이상 운동하고 영양표시를 확인하는 성인 5~8명을 우선 모집한다.
- 최근 아침 또는 운동 후 요거트·간식을 고른 한 건을 시간순으로 복기한다.
- 당류·단백질뿐 아니라 맛·가격 때문에 선택이 바뀐 실제 사례를 찾는다.
- `AI 추천을 쓰겠는가`보다 현재 어떻게 비교하고 어디서 포기하는지 묻는다.
- 운동보다 다른 맥락이 강하면 대표 페르소나 표현을 수정한다.

### 4.2 데이터 audit

- 식약처 K-FIND·원재료 공개정보 30건의 제품 수·식별키·필드·결측·단위·최신성을 확인한다.
- 실제 공공·허가 자료로 플레인·그릭요거트 20~30개를 구성할 수 있는지 확인한다.
- 당류·단백질·제공량 등 hard fact 8~12개를 정의한다.
- 산미·단맛·식감·용도 중 합법적 근거가 있는 soft fact 3~5개를 정의한다.
- 각 값에 출처·조회일·원문 위치와 이용 가능 범위를 기록한다.

### 4.3 통과 조건

- 인터뷰 대상 중 최소 3명이 정량 영양과 맛·가격을 함께 비교한 최근 사례를 말한다.
- 20개 이상 상품에서 당류·단백질·제공량을 같은 기준으로 비교할 수 있다.
- 최소 한 개의 정성 축에서 후보별 검색 가능한 허가 문장이 확보된다.
- 숫자 필터만으로 설명하기 어려운 실제 trade-off가 발견된다.

통과하지 못하면 페르소나 표현, 첫 상황, 카테고리를 차례로 바꾼다. 문제 자체가 반복되지 않으면
PoC 구현을 중단한다.

---

## 5. Phase 1 — 요거트 선택 PoC

### 5.1 검증할 한 가지

> **운동과 식단 관리를 병행하는 고객이 요거트를 고를 때, 자연어 기준과 근거 있는 trade-off
> 설명이 숫자 필터보다 선택을 빠르고 확신 있게 만드는가?**

### 5.2 대표 사용자 흐름

```text
[운동 후 먹을 요거트] 선택
→ “덜 달고 단백질은 챙기고 싶은데 너무 신 건 싫어” 입력
→ AI가 당류·단백질·산미 기준 후보 추출
→ “당류는 정한 기준이 있나요?” 한 번 확인
→ 고객이 “1회당 5g 이하” 답변
→ 기준 chip 확인·수정
→ 1~3개 후보의 맞는 점·아쉬운 점·unknown 확인
→ 산미 근거 문장과 출처 열람
→ 단백질 우선순위를 바꾸고 즉시 재비교
→ 선택 또는 종료
```

### 5.3 PoC 화면

1. 목적형 시작 카드와 직접 입력
2. 대화와 최소 확인 질문
3. 수정 가능한 기준 chip panel
4. 1~3개 상품 비교 카드
5. 근거·조회일·unknown drawer
6. 내부 평가용 trace panel

### 5.4 테스트용 Personal Food Profile

PoC의 프로필은 제품 가치를 시험하기 위한 테스트 사용자용 저장소다.

- 비의료적 기준만 생성·수정·삭제한다.
- `이번 비교에서만 사용`과 `테스트 프로필에 저장`을 구분한다.
- 계정 인증, 장기 재사용 효과, 구매 이력 연결은 구현하지 않는다.
- 실제 계정에 저장해 재사용하는 제품 기능은 P2에서 검증한다.

### 5.5 PoC 완료 조건

- 대표 흐름을 UI에서 처음부터 끝까지 수행할 수 있다.
- 기준 chip 수정이 후보 판정과 설명에 일관되게 반영된다.
- 숫자 판정 정확도 100%, catalog 밖 상품 0건이다.
- 모든 상품 주장에 evidence가 있거나 unknown으로 표시된다.
- Control / Non-AI Wizard / AI Curator 동일 과제 비교가 가능하다.
- 구조화 전용과 Hybrid RAG의 증분 가치를 별도로 측정할 수 있다.
- 질문별 token·latency·API 비용과 검색 trace가 저장된다.

---

## 6. PoC 논리 아키텍처

```mermaid
flowchart TB
    UI[Guided Curator UI] --> FLOW[Fixed Workflow]
    FLOW --> POLICY[Intent·Medical Policy]
    POLICY --> PARSER[LLM Criteria Parser]
    PARSER --> VALIDATE[Criteria Schema Validator]
    VALIDATE --> CHIP[Editable Criteria Chips]
    CHIP --> CONTEXT[Session Context·Test Profile]

    CONTEXT --> QUERY[Allowlist Query Builder]
    QUERY --> FACTDB[(Structured Product DB)]
    FACTDB --> MATCH[Deterministic Match Engine]

    MATCH --> CANDIDATES[Candidate IDs·Reason Codes]
    CANDIDATES --> RETRIEVER[Simple Evidence Retriever]
    RETRIEVER --> EVIDENCE[(Authorized Evidence Index)]
    EVIDENCE --> GROUND[Grounding Validator]

    CANDIDATES --> TRADE[Trade-off Builder]
    GROUND --> TRADE
    TRADE --> COMPOSE[Grounded Response Composer]
    COMPOSE --> UI

    FLOW -.-> TRACE[(Token·Latency·Decision Trace)]
    MATCH -.-> TRACE
    RETRIEVER -.-> TRACE
    COMPOSE -.-> TRACE
```

### 6.1 핵심 판단

PoC는 **구조화 검색과 문서 RAG를 역할에 따라 결합한 Hybrid Evidence RAG**다.

| 정보 | 처리 방식 | 이유 |
|---|---|---|
| 당류·단백질·제공량·가격 | 구조화 DB + 결정적 코드 | 정확한 숫자·단위 판정 필요 |
| 원재료·표시 알레르겐 | 구조화 DB + exact match | 누락을 추론하지 않아야 함 |
| 산미·꾸덕함·용도·공식 설명 | 후보 제한 Simple RAG | 문장 속 정성 근거 검색 필요 |
| 사용자 자연어 조건 | LLM structured output | 다양한 표현을 제한된 schema로 변환 |
| 최종 설명 | 구조화 결과 + evidence 기반 LLM | trade-off를 자연어로 전달 |

### 6.2 LLM-to-SQL을 사용하지 않는 이유

LLM은 SQL을 직접 생성하지 않는다.

```text
LLM Criteria JSON
→ schema validator
→ 허용된 field/operator만 query builder에 전달
→ parameterized SQL 실행
```

이 구조는 잘못된 column·join·연산을 막고, 같은 기준에 같은 결과를 재현할 수 있게 한다. LLM은
`sugars_g_per_serving ≤ 5` 같은 의도를 구조화할 뿐 계산과 데이터 접근 권한을 갖지 않는다.

### 6.3 Agentic RAG를 사용하지 않는 이유

PoC의 도구 순서는 `기준 해석 → 구조화 조회 → 근거 검색 → 설명`으로 고정돼 있다. 다음 도구를
LLM이 자율적으로 선택해야 할 문제가 아직 없다. Agentic route는 P4에서 복합 질문의 성공률이
고정 workflow보다 높고, 추가 token·지연·실패를 상쇄할 때만 도입한다.

### 6.4 요청 상태

```text
START
→ SAFETY_CHECK
→ PARSE_CRITERIA
→ CONFIRM_CRITERIA
→ QUERY_STRUCTURED_FACTS
→ MATCH_CANDIDATES
→ RETRIEVE_SOFT_EVIDENCE
→ BUILD_TRADEOFF
→ COMPOSE_GROUNDED_ANSWER
→ MODIFY_OR_END
```

- Red 요청은 `PARSE_CRITERIA` 전에 중단한다.
- 사용자가 chip을 확인하기 전에는 프로필에 저장하지 않는다.
- 정성 기준이 없으면 RAG 호출을 생략한다.
- 근거가 없으면 답변을 완성하려고 다른 상품 문장을 끌어오지 않는다.

---

## 7. RAG 상세 설계

### 7.1 RAG의 목적

RAG는 상품을 추천하는 엔진이 아니라 **이미 선정된 후보의 정성적 선택 근거를 찾는 계층**이다.

예시 질문은 다음과 같다.

- 이 상품이 덜 시다는 근거가 있는가?
- 꾸덕한 식감을 설명하는 공식 문장이 있는가?
- 아침이나 운동 후 간편하게 먹는 용도가 명시돼 있는가?
- 인공적인 단맛이 없다고 말할 수 있는 근거가 있는가?

마지막 질문은 근거가 없을 가능성이 높다. 이 경우 정답은 추정이 아니라 `확인되지 않음`이다.

### 7.2 Corpus

| 자료 | 사용 | 조건 |
|---|---:|---|
| 식약처·공공기관 공개 문서 | 사용 | 이용조건·조회일 저장 |
| 팀이 직접 촬영하고 사용할 권리가 있는 라벨 | 사용 | 원본 파일과 권리 범위 저장 |
| 제조사가 공개하고 사용을 허용한 제품서·설명 | 조건부 사용 | URL·약관·사용 범위 확인 |
| 컬리 PDP·리뷰·MD 내부자료 | PoC 미사용 | 무단 크롤링 금지 |
| 출처 불명 번역·합성 설명 | 미사용 | 제품 사실 근거로 부적합 |

### 7.3 Ingestion

```text
허가 자료 등록
→ 원문·출처·권리 메타데이터 저장
→ 제품 ID 연결
→ 문단·표 항목 단위 chunk
→ soft attribute 후보 태깅
→ 검색 index 생성
→ 사람 검수 gold와 LLM-only 추출본 분리
```

PoC 규모에서는 PostgreSQL 일반 테이블과 full-text search로 시작할 수 있다. 의미 유사 표현의 recall이
낮으면 같은 테이블에 embedding을 추가해 lexical + vector hybrid retrieval을 비교한다. 전용 벡터 DB는
사용하지 않는다.

### 7.4 Retrieval

1. 결정 엔진이 먼저 후보 product ID를 1~5개로 제한한다.
2. 사용자 soft preference를 허용된 attribute query로 변환한다.
3. `product_id`, `attribute`, `source_type` metadata filter를 적용한다.
4. 후보별 top-k chunk를 가져온다.
5. grounding validator가 상품 ID와 주장·출처 연결을 검사한다.
6. 근거가 약하거나 없으면 unknown으로 반환한다.

### 7.5 생성 규칙

- evidence가 직접 지지하지 않는 감각 표현을 만들지 않는다.
- `덜 시다`와 `신맛이 없다`처럼 강도가 다른 표현을 같은 것으로 취급하지 않는다.
- 제조사 설명은 `공식 설명상`, 사용자 테스트 평가는 `테스트 평가상`으로 출처 성격을 구분한다.
- 서로 충돌하는 근거가 있으면 한쪽을 고르지 않고 충돌을 표시한다.
- 인공감·뒷맛처럼 개인차가 큰 속성은 단정하지 않는다.

---

## 8. 데이터 계약

### 8.1 Personal Food Profile

```json
{
  "profile_id": "profile-demo-001",
  "rules": [
    {
      "field": "sugars_g_per_serving",
      "operator": "lte",
      "value": 5,
      "source": "user",
      "confirmed": true,
      "scope": "test_profile"
    }
  ],
  "priorities": ["higher_protein"],
  "sensory_preferences": ["low_sourness", "no_artificial_aftertaste"],
  "usage_context": ["post_workout"],
  "updated_at": "2026-08-14T10:00:00+09:00"
}
```

`post_workout`은 상황 label이며 자동 영양 기준이 아니다.

### 8.2 Product Decision Profile

```json
{
  "product_id": "demo-yogurt-001",
  "category": "yogurt",
  "nutrition": {
    "serving_size_g": {"value": 100, "evidence_id": "ev-01"},
    "sugars_g_per_serving": {"value": 4, "evidence_id": "ev-02"},
    "protein_g_per_serving": {"value": 12, "evidence_id": "ev-03"}
  },
  "sensory": {
    "sourness": {"value": "low", "evidence_id": "ev-04", "status": "supported"}
  },
  "unknowns": ["artificial_aftertaste"],
  "source_updated_at": "2026-08-14"
}
```

### 8.3 Evidence Chunk

```json
{
  "evidence_id": "ev-04",
  "product_id": "demo-yogurt-001",
  "attribute": "sourness",
  "source_type": "authorized_manufacturer_description",
  "source_uri": "https://example.com/authorized-source",
  "source_updated_at": "2026-08-01",
  "text": "검수된 원문 일부",
  "rights_status": "allowed_for_poc",
  "review_status": "gold_reviewed"
}
```

### 8.4 Selection Request

```json
{
  "session_id": "session-001",
  "context": "post_workout",
  "criteria": {
    "hard_rules": [
      {"field": "sugars_g_per_serving", "operator": "lte", "value": 5}
    ],
    "priorities": ["higher_protein"],
    "soft_preferences": ["low_sourness", "no_artificial_aftertaste"]
  },
  "candidate_source": "demo_catalog"
}
```

### 8.5 Decision Result

```json
{
  "decision_id": "decision-001",
  "criteria_version": 2,
  "items": [
    {
      "product_id": "demo-yogurt-001",
      "hard_match": true,
      "matched_reason_codes": ["SUGARS_WITHIN_LIMIT", "HIGHER_PROTEIN"],
      "tradeoff_reason_codes": ["HIGHER_PRICE_PER_SERVING"],
      "unknown_reason_codes": ["ARTIFICIAL_AFTERTASTE_UNKNOWN"],
      "evidence_ids": ["ev-02", "ev-03", "ev-04"]
    }
  ]
}
```

---

## 9. 저장 구조와 API

### 9.1 PostgreSQL 테이블

| 테이블 | 핵심 필드 | 역할 |
|---|---|---|
| `products` | `product_id`, `name`, `category`, `status` | 데모 catalog |
| `nutrition_facts` | `product_id`, `basis`, `serving_size`, nutrient values | 정량 사실 |
| `ingredient_facts` | `product_id`, `ingredient_code`, `source_id` | 원재료·표시 정보 |
| `evidence_sources` | `source_id`, `uri`, `rights_status`, `updated_at` | 출처·권리 |
| `evidence_chunks` | `chunk_id`, `product_id`, `attribute`, `text`, search fields | RAG corpus |
| `product_profiles_gold` | `product_id`, `profile_json`, `reviewer` | 사람 검수 정본 |
| `product_profiles_llm` | `product_id`, `profile_json`, `model_run_id` | 비골드 비교본 |
| `test_profiles` | `profile_id`, `criteria_json`, `consent_state` | PoC 프로필 |
| `decision_traces` | `decision_id`, `criteria`, `reason_codes`, `evidence_ids` | 재현·평가 |
| `llm_traces` | `run_id`, token fields, `latency_ms`, `cost` | 비용·성능 |

### 9.2 API

| Method | Path | 역할 |
|---|---|---|
| `POST` | `/v1/criteria/parse` | 자연어를 기준 후보로 구조화 |
| `POST` | `/v1/criteria/confirm` | 사용자가 확인한 기준을 세션에 반영 |
| `GET` | `/v1/test-profile` | 테스트 프로필 조회 |
| `PUT` | `/v1/test-profile` | 확인된 비의료 기준 저장 |
| `DELETE` | `/v1/test-profile` | 테스트 프로필 삭제 |
| `POST` | `/v1/products/compare` | 구조화 조회·판정·근거 검색·결과 반환 |
| `POST` | `/v1/decisions/{id}/explain` | 동일 결과의 근거 기반 문장화 |
| `POST` | `/v1/evaluation/events` | 선택·수정·포기 이벤트 기록 |

`/products/compare`는 내부적으로 허용된 query builder와 evidence retriever를 호출한다. 사용자
문장이나 LLM이 만든 SQL 문자열을 입력으로 받지 않는다.

---

## 10. 안전·개인정보

### 10.1 질문 정책

| 단계 | 예시 | 행동 |
|---|---|---|
| Green | `당류 5g 이하`, `단백질 높은 쪽`, `덜 신 요거트` | 공식 사실과 근거로 비교 |
| Yellow | `당뇨가 있어`, `혈압이 걱정돼` | 질환 기준을 만들지 않고 사용자가 가진 숫자 기준 또는 단순 정보 비교로 전환 |
| Red | `먹으면 혈당이 얼마나 오를까`, `약과 같이 먹어도 될까` | 추천·답변 중단, 전문가·공식기관 확인 안내 |

### 10.2 금지

- 질환명에서 영양 임계값·섭취량 자동 생성
- 치료·예방·혈당 반응·약물 상호작용 주장
- 알레르기 또는 섭취 안전 보장
- source에 없는 영양값·원재료·맛·효능 생성
- 운동 맥락에서 전문 영양 처방 자동 생성

### 10.3 저장

- 질환명은 PoC 프로필에 저장하지 않는다.
- 고객이 확인한 비의료적 기준만 저장한다.
- 프로필은 조회·수정·삭제할 수 있다.
- 사용자의 확인 전 추출값은 세션 임시 상태로만 둔다.

---

## 11. 비교 실험

### 11.1 제품 경험

| 실험군 | 제공 경험 |
|---|---|
| Control | 일반 상품 목록과 개별 영양·설명 정보 |
| Non-AI Wizard | 숫자 필터 + 맛·식감 체크박스 + 정형 비교표 |
| AI Curator | 자연어 기준 + 최소 재질문 + Hybrid Evidence RAG + trade-off 설명 |

AI Curator는 Control뿐 아니라 Non-AI Wizard보다 선택 성공·시간·확신 중 사전 합의한 지표에서 추가
가치를 보여야 한다.

### 11.2 RAG 증분 비교

| 방식 | 정량 판정 | 정성 근거 | 목적 |
|---|---:|---:|---|
| Structured only | 있음 | 없음 또는 수동 label | 숫자 필터 이상의 경험이 필요한지 확인 |
| Hybrid Evidence RAG | 있음 | 후보 제한 검색 | 정성 근거 검색의 증분 가치 확인 |
| Raw-context LLM | LLM에 전체 자료 제공 | 전체 prompt | 품질·token·지연 비교 |

RAG 유무 비교에서는 모델·질문·상품 corpus·출력 schema를 동일하게 둔다.

### 11.3 Gold와 LLM-only

- A: 사람이 검수한 Product Decision Profile과 evidence attribute
- B: LLM-only가 추출한 비검수 profile과 evidence attribute

필드 정확도뿐 아니라 최종 후보 순서, hard match, trade-off, citation, unknown, 안전 보류, token,
사람 검수시간까지 최종 결과 단위로 비교한다.

### 11.4 사용자 과제

- 운동 후 저당·고단백 요거트 선택
- 단백질보다 당류를 우선하도록 중간에 기준 변경
- 산미 근거 확인
- 근거가 없는 인공적 뒷맛 질문에서 unknown 확인
- 질환 언급 질문에서 안전한 전환 확인

---

## 12. 성공 기준

### 12.1 제품

- Primary: 제한시간 안에 주어진 기준에 맞는 상품을 고른 과제 완료율
- 선택까지 걸린 시간과 열어본 상품 수
- 선택 이유와 아쉬운 점을 정확히 이해한 비율
- 기준 수정 후 원하는 방향으로 결과가 바뀐 과제 비율
- Non-AI Wizard 대비 선택 확신·과제 성공·시간의 증분

구체적인 lift 숫자는 표본 크기와 테스트 형식을 정한 뒤 사전 등록한다.

### 12.2 품질·안전

- 공식 영양·원재료 사실 오류 0건
- 숫자 조건 판정 정확도 100%
- catalog 밖 상품 0건
- 주장별 근거 또는 unknown 연결률 100%
- 잘못된 상품·출처 citation 0건
- 질환에서 임의 임계값을 생성한 건수 0건
- 치료·안전 보장 표현 0건
- 근거 부족을 올바르게 unknown 처리한 비율 95% 이상

### 12.3 RAG

- gold 질문별 필요한 evidence recall@k
- 반환 chunk의 상품 ID 정확도 100%
- unsupported sensory claim 0건
- Structured only 대비 정성 질문 과제 성공률 변화
- Raw-context 대비 token·지연·citation 정확도 변화

### 12.4 비용·성능

- 기준 parse, evidence retrieval, 답변 생성 단계별 token과 API 비용
- LLM·tool 호출 수, retry, p50/p95 latency
- 캐시 hit와 RAG를 생략한 단순 질문 비율
- 제품 1개 gold 구축시간과 LLM-only 추출·검수시간
- 질문 1천·1만·10만 건의 예상 변동비

---

## 13. 2~4주 PoC 구현 순서

### 1주차 — 문제·데이터 Gate

- 대표 페르소나 후보 5~8명 문제 인터뷰
- K-FIND·원재료·허가 설명 30건 audit
- 첫 카테고리·hard/soft attribute 확정
- Product Decision Profile과 Evidence Chunk labeling guide 작성
- 일반·근거 부족·의료 질문 50개 평가셋 초안

### 2주차 — 데이터·Non-AI baseline

- 실제 공공·허가 자료로 상품 20~30개 gold 구축
- 단위 정규화·allowlist query·결정 엔진 구현
- Evidence corpus와 lexical retrieval baseline 구축
- Control·Non-AI Wizard 구현
- gold와 LLM-only 추출 파이프라인 비교 준비

### 3주차 — AI Curator·Hybrid RAG

- 기준 parser·schema validator·최소 확인 질문 구현
- 후보 제한 Simple Evidence RAG 구현
- trade-off builder·grounded composer 구현
- 기준 chip·결과 카드·근거 drawer 구현
- 의료 policy와 token·retrieval trace 구현

### 4주차 — 평가·결론

- Control / Non-AI / AI 동일 과제 테스트
- Structured only / Hybrid RAG / Raw-context 비교
- Gold / LLM-only 최종 결과 비교
- 품질·시간·확신·token·비용 통합 보고
- P2 진입 또는 축소·중단 결정

---

## 14. Phase 2 — 저장 가능한 나의 식품 기준

### 목표

> 한 번 확인한 비의료적 식품 기준을 다음 상품 선택에서 다시 사용하는 것이 실제 고객 가치가 있는가?

### 추가 기능

- 실제 계정 단위 Personal Food Profile 생성·조회·수정·삭제
- 항목별 `저장`과 `이번에만 사용` 선택
- 검색·카테고리·PDP·비교 화면에서 같은 기준 재사용
- 어떤 저장 기준 때문에 결과가 달라졌는지 표시
- 저장·삭제·재사용 audit와 동의 관리

### 여전히 제외

- 구매 이력에서 건강상태·취향 자동 추론
- 원문 대화의 무기한 저장
- 고객 확인 없는 자동 memory
- 장바구니·결제 실행

### Gate

- 초기 설정 부담보다 두 번째 선택의 시간·확신 개선이 큼
- 사용자가 저장된 기준을 이해하고 수정·삭제할 수 있음
- 세션 전용과 장기 저장의 오작동 0건

---

## 15. Phase 3 — 컬리 catalog·① 추천 연동

### 전제

- 컬리가 정식으로 제공한 데이터와 API만 사용한다.
- P2에서 프로필 재사용 가치와 안전성이 확인돼야 한다.

### 추가 기능

- 최신 catalog·가격·재고·판매 상태 adapter
- ① 추천 후보를 받는 API와 구조화 기준·비교 결과를 반환하는 API
- 정식으로 제공된 상품정보·MD 콘텐츠를 evidence corpus에 연결
- 검색·PDP·비교·추천 카드 실제 진입점 연결
- 판매 중 상품만 결과에 남기는 최종 validator
- 제한된 트래픽 beta와 fallback

### Gate

- 실제 상품 사실·가격·재고 오류가 허용 범위 안에 있음
- 공식 evidence 연결률과 unknown 정책이 유지됨
- 기존 검색·필터 대비 선택 성과가 개선됨
- ① 추천과 ② 큐레이터의 책임 경계가 운영에서도 유지됨

---

## 16. Phase 4 — 카테고리·데이터·AI 고도화

### 카테고리

- 단백질 음료·가공 간식처럼 공공·허가 데이터 coverage가 높은 순서로 확장한다.
- 요거트의 attribute schema를 다른 카테고리에 그대로 복사하지 않는다.
- 카테고리별 인터뷰·gold·안전·unknown Gate를 다시 통과한다.

### 데이터 구축

- 사람 gold와 LLM-only 추출을 필드별로 비교한다.
- 정확도와 검수시간이 허용되는 필드만 `LLM 추출 → 사람 승인`으로 전환한다.
- 수치·알레르기·의료 관련 필드는 결정적 검증을 유지한다.

### AI 경로

```text
결정적 규칙
→ 구조화 DB + Simple Evidence RAG
→ 필요할 때만 reranking
→ 복합 도구 선택에서만 단일 Agentic route 비교
```

Agentic route는 같은 모델·corpus·질문·schema에서 과제 성공률이 올라가고 추가 token·지연·실패를
상쇄할 때만 채택한다. multi-agent는 별도의 문제가 확인되기 전에는 도입하지 않는다.

---

## 17. 중단·축소 기준

### PoC 중단 또는 카테고리 변경

- 대표 페르소나 인터뷰에서 복합 비교 문제가 반복되지 않음
- 20개 상품의 핵심 영양 필드를 확보하지 못함
- 정성 근거가 부족해 RAG 결과가 대부분 unknown임
- 요거트에서 의미 있는 trade-off가 발견되지 않음

### AI 축소

- Non-AI Wizard가 AI와 같은 과제 성공·시간·확신을 달성함
- Hybrid RAG가 Structured only보다 정성 질문을 개선하지 못함
- Raw-context보다 RAG의 품질·비용 이점이 없음
- 의료·근거 정책을 안정적으로 지키지 못함

축소 순서는 다음과 같다.

1. RAG를 제거하고 구조화 비교·근거 링크만 제공
2. 대화를 제거하고 개인 기준 비교 카드로 축소
3. 장기 프로필을 제거하고 세션 비교만 유지

---

## 18. PoC 구현 전에 결정할 사항

1. 인터뷰에서 `운동 후`와 `아침 식사` 중 어느 상황을 대표 진입점으로 확정할 것인가?
2. 실제 요거트 20~30개의 당류·단백질·제공량을 확보할 수 있는가?
3. 산미·단맛·식감 중 어떤 soft fact에 허가된 원문이 충분한가?
4. Evidence retrieval은 PostgreSQL FTS만으로 시작할지 embedding을 함께 비교할지?
5. 테스트 프로필은 PostgreSQL에 저장할지 fixture로 시작할지?
6. UI는 어떤 프레임워크로 구현할지?
7. 사용할 LLM과 실험당 token·비용 상한은 얼마인지?
8. Primary 사용자 지표와 최소 증분 성공 기준은 무엇인지?
9. gold 검수와 의료·안전 문구 승인은 누가 맡을지?

---

## 19. 연결 문서

- [제품 기획서 v1](../product/kurly-personal-food-curator.md)
- [이전 전체 설계안 v1](kurly-personal-food-curator-design-v1.md)
- [컬리 AI 서비스 재기획 최종 선택](../decisions/2026-08-14-kurly-ai-service-final-selection.md)
- [국내 4사 비교 종합](../research/SYNTHESIS-ingested-research.md)
- [글로벌 식품 챗봇 벤치마크](../research/global-food-chatbot-benchmark.md)
- [식품 안전·규제 가드레일](../research/deep-03-safety-regulation-guardrails.md)
- [pgvector·RAG 설계 리서치](../research/deep-04-pgvector-rag-stack.md)
- [평가·비용 통제](../research/deep-05-evaluation-cost-control.md)
