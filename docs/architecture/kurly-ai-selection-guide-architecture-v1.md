# 컬리 AI 셀렉션 가이드 — 전체 설계안 v1

> 상태: **퍼스널 푸드 큐레이터에 재사용하는 구조 가설** (2026-08-14)
>
> 기준 제품 문서: `docs/product/kurly-ai-selection-guide.md`
>
> v1의 변화: `컬리 자료를 RAG로 연결한 챗봇`이 아니라, **컬리의 큐레이션을 고객별 선택
> 기준으로 전환하고 그 결정 과정을 학습하는 시스템**으로 중심을 재정의했다.
>
> 후속 기획에서 `Selection Schema / Evidence Profile / Decision Event / provenance`를
> `Personal Food Profile`과 결합해 [컬리 퍼스널 푸드 큐레이터](../product/kurly-personal-food-curator.md)에
> 재사용한다. 이 문서의 고객 의사결정 코어는 여전히 유효하지만 현재 제품 범위의 정본은 아니다.

## 한 줄 피치

> 우리는 **상품 선택에 확신이 없는 컬리 고객**의 **비교 부담**을,
> **컬리의 큐레이션을 개인별 선택 기준으로 바꾸는 AI 셀렉션 가이드**로 해결한다.

## 1. 핵심 제안

이 제품의 핵심은 컬리 PDP를 찾아 요약하는 RAG 챗봇이 아니다.

> **컬리가 선별한 상품을 카테고리별 선택 기준으로 구조화하고, 고객의 상황에 따라 비교·배제·
> 선택하며, 그 결정 과정을 다시 축적하는 `큐레이션 의사결정 시스템`이다.**

RAG는 이 시스템이 답변 근거를 찾는 하부 기능이다. LLM도 자유롭게 상품을 추천하는 주체가 아니라
고객의 자연어를 선택 조건으로 바꾸고, 검증된 판단 결과를 대화로 설명하는 역할을 맡는다.

이렇게 설계해야 PDP·비교 화면·추천 카드·챗봇 등 여러 진입점이 같은 선택 기준을 재사용하고,
사용량이 늘수록 고객의 선택 맥락과 상품 설명의 빈틈이 데이터로 남는다.

## 2. 무엇이 차별화이고 무엇이 아닌가

### 2.1 차별화라고 주장하지 않을 것

- PostgreSQL과 pgvector를 사용한다는 사실
- PDP와 리뷰를 RAG로 검색한다는 사실
- 상용 LLM이 자연스러운 문장으로 답한다는 사실
- `AgenticRAG`라는 기술 명칭
- 공개 PDP를 실제 내부 MD 선정 이유처럼 말하는 것

이 요소는 필요한 구현 수단일 수 있지만, 다른 커머스가 비교적 쉽게 복제할 수 있다.

### 2.2 차별화 구조

| 층위 | 만드는 것 | 방어력 | 이번 프로젝트에서 증명할 범위 |
|---|---|---:|---|
| 1. 컬리 상품 자산 | 선별된 상품군, 공개 PDP, 공식 정보, 식품 맥락 리뷰 | 낮음~중간 | 공개 자료만 사용 |
| 2. 선택 기준 | 카테고리별로 고객이 실제 비교하는 기준과 질문 순서 | 중간 | 골드셋으로 직접 구축 |
| 3. 의사결정 | 상황에 맞는 비교·배제·trade-off·대안 판단 | 중간~높음 | Generic RAG와 비교 검증 |
| 4. 결정 데이터 | 어떤 조건을 묻고 바꾸고 어떤 이유로 선택·거절했는지 | 사용량과 함께 증가 | MVP부터 event 수집 |
| 5. 큐레이션 개선 순환 | 결정 데이터를 PDP·추천·상품기획 개선에 다시 활용 | 장기적 | 이번에는 분석 출력까지만 설계 |

공개 PDP만으로 시작하는 MVP가 처음부터 강한 데이터 해자를 갖는다고 주장하지 않는다. MVP가
증명할 것은 **같은 공개 자료라도 상품 요약이 아니라 선택 기준과 trade-off로 구조화하면 고객의
결정이 더 쉬워지는가**다. 장기적인 차별화는 4·5단계가 실제 운영과 연결될 때 생긴다.

## 3. 제품 작동 원리

셀렉션 가이드는 네 단계를 거쳐 답한다.

1. **선택 기준을 이해한다.** 질문에서 용도·취향·예산·실패 비용·제외 조건을 파악한다.
2. **카테고리의 판단 축에 연결한다.** 치즈와 올리브오일처럼 상품군마다 다른 비교 기준을 쓴다.
3. **후보를 비교·배제한다.** 장점만 요약하지 않고 맞지 않는 이유와 포기할 조건을 함께 계산한다.
4. **근거와 함께 결정한다.** 하나를 우선하거나 정보가 부족하면 질문·보류하고, 대안 조건을 말한다.

### 예시 — 일반 RAG와의 차이

고객 질문: `집들이에 내놓을 치즈인데 냄새가 너무 강하지 않았으면 좋겠어.`

| 일반 PDP RAG | 큐레이션 의사결정 시스템 |
|---|---|
| 관련 치즈의 PDP 내용을 검색해 특징을 요약 | `집들이`, `낮은 향 강도`, `초심자 접근성`, `바로 내기 쉬움`을 선택 기준으로 구조화 |
| 각 상품의 장점을 차례로 설명 | 후보를 같은 기준으로 비교하고 조건에 맞지 않는 상품을 제외 |
| “부드럽고 맛있다”는 설명으로 끝날 수 있음 | A를 우선하고, 진한 숙성향을 원하면 B가 낫다는 trade-off까지 설명 |
| 답변이 달라진 이유를 추적하기 어려움 | 사용 기준·근거·제외 이유·최종 선택을 구조화해 저장 |

## 4. 제품과 기능의 경계

### 4.1 ①·②·③ 책임

| 기능 | 소유하는 책임 | ②와 연결되는 지점 |
|---|---|---|
| ① AI 상품 추천 | 카탈로그에서 후보 생성, 추천 랭킹, 레시피·상품 카드, 장바구니 실행 | 후보 상품 ID와 추천 reason code를 ②에 전달 |
| ② AI 셀렉션 가이드 | 질문 이해, 선택 기준, 비교·배제·적합성·trade-off, 근거 설명, 조건 수정 | 필요하면 ①의 후보 API를 호출하고 결과를 고객 선택으로 번역 |
| ③ 스마트 구독 | 재구매 주기, 구독 일정, 자동 배송 | 향후 구독 제안 이유 설명과 일정 변경 대화 |

②는 다음 두 경우에만 상품을 판단한다.

- PDP나 비교 화면에서 이미 주어진 상품
- ① 추천 API 또는 MVP mock이 반환한 후보 상품

②가 카탈로그 전체 후보 생성·랭킹·장바구니 구성을 별도로 구현하지 않는다. 반대로 ①이 반환한
후보를 고객 상황과 연결해 설명하고 조건 변경을 대화로 처리하는 것은 ②의 책임이다.

### 4.2 공개 자료의 한계

현재는 내부 MD 노트나 입점 심사 자료를 받을 수 없다. 따라서:

- 사용할 표현: `컬리 상품 설명이 강조하는 포인트`, `공식 상품정보에 따르면`
- 사용하지 않을 표현: `MD가 이 상품을 고른 이유`, `입점 심사에서 높게 평가한 점`
- 내부 자료 adapter는 미래 확장점으로만 두고 MVP 의존성에서 제외

컬리의 큐레이션은 제품 방향의 출발점이지만, 현재 구현이 직접 다룰 수 있는 것은 **공개 콘텐츠에
드러난 큐레이션 관점을 선택 기준으로 변환하는 것**이다.

## 5. 전체 논리 아키텍처

```mermaid
flowchart TB
    subgraph ENTRY[고객 진입점]
        PDP[PDP]
        COMPARE[상품 비교]
        SEARCH[카테고리·검색]
        CHAT[통합 채팅창]
        CARD[① 추천 카드]
    end

    subgraph EXPERIENCE[② 대화·경험 계층]
        CONTEXT[선택 맥락 구성]
        ROUTER[질문·복잡도 라우팅]
        DIRECT[고정 Selection Workflow]
        AGENT["대화 오케스트레이터<br/>AgenticRAG 후보"]
        RENDER[근거 기반 답변·UI 계약]
    end

    subgraph DECISION[큐레이션 의사결정 코어]
        SCHEMA[카테고리별 Selection Schema]
        PROFILE[상품 Decision Profile]
        ENGINE[비교·적합성·배제·선택]
        POLICY[근거·보류·안전 Policy]
    end

    subgraph EVIDENCE[근거와 외부 기능]
        SOURCE[공식 정보·공개 PDP·리뷰]
        RETRIEVAL[RAG 검색·근거 span]
        REC[① 추천 mock → 실제 API]
        ACTION[장바구니 handoff]
    end

    subgraph LEARNING[결정 관측과 개선]
        EVENT[Decision Event]
        ANALYTICS[질문·거절·정보 공백 분석]
        IMPROVE[Schema·Profile·콘텐츠 개선 후보]
    end

    ENTRY --> CONTEXT --> ROUTER
    ROUTER -->|단순 질문| DIRECT
    ROUTER -->|복합·멀티턴·도구 선택| AGENT
    DIRECT --> ENGINE
    AGENT --> ENGINE
    SCHEMA --> ENGINE
    PROFILE --> ENGINE
    SOURCE --> RETRIEVAL --> PROFILE
    REC -->|후보 상품 ID| ENGINE
    ENGINE --> POLICY --> RENDER --> ENTRY
    RENDER -->|명시적 동의| ACTION
    CONTEXT -.-> EVENT
    ENGINE -.-> EVENT
    ENTRY -. 고객 행동 .-> EVENT
    EVENT --> ANALYTICS --> IMPROVE
    IMPROVE -. 사람 검토 후 .-> SCHEMA
    IMPROVE -. 사람 검토 후 .-> PROFILE
```

이 구조의 중심은 RAG나 Agent가 아니라 `Selection Schema + Product Decision Profile + Decision
Engine`이다. RAG는 근거를 공급하고, Agent는 복합 요청일 때 이 기능을 조율한다.

## 6. 큐레이션 의사결정 코어

### 6.1 Category Selection Schema

상품 정보를 담는 schema가 아니라 **고객이 그 카테고리를 고를 때 사용하는 판단 체계**다.

```yaml
category: cheese
criteria:
  - aroma_intensity
  - flavor_familiarity
  - texture
  - serving_method
  - preparation_effort
  - occasion_fit
  - price_tradeoff
question_priority:
  housewarming:
    - aroma_intensity
    - flavor_familiarity
    - preparation_effort
evidence_priority:
  - official_product_info
  - kurly_public_editorial
  - aggregated_review_signal
```

Schema에는 다음이 포함된다.

- 무엇을 비교해야 하는가
- 어떤 고객 상황에서 어느 기준이 중요해지는가
- 결과를 바꿀 정보가 빠졌을 때 무엇을 먼저 물을 것인가
- 어떤 기준끼리 trade-off가 생기는가
- 각 판단에는 어떤 등급의 근거가 필요한가
- 근거가 부족하면 언제 보류할 것인가

초기 schema는 공개 자료와 고객 문제 인터뷰를 바탕으로 사람이 검토해 만든다. LLM이 자동으로
만든 기준을 곧바로 서비스의 정답으로 사용하지 않는다.

### 6.2 Product Decision Profile

PDP 요약문이 아니라 상품을 Selection Schema의 각 기준에서 비교할 수 있게 만든 구조다.

```json
{
  "product_id": "sku-a",
  "category": "cheese",
  "criteria": {
    "aroma_intensity": {
      "value": "low",
      "evidence_ids": ["ev-101"],
      "confidence": "verified"
    },
    "preparation_effort": {
      "value": "serve_directly",
      "evidence_ids": ["ev-102"],
      "confidence": "verified"
    }
  },
  "curation_points": ["cp-11"],
  "tradeoffs": ["tr-21"],
  "unknown_fields": ["flavor_familiarity"]
}
```

모든 값은 원문 근거, 출처 유형, 수집 시점과 연결한다. 원문에 없는 값은 추론해 채우지 않고
`unknown`으로 남긴다.

### 6.3 Selection Context

고객이 현재 중요하게 여기는 선택 조건이다.

```json
{
  "entry_point": "comparison",
  "category": "cheese",
  "candidate_product_ids": ["sku-a", "sku-b"],
  "occasion": "housewarming",
  "criteria_preferences": {
    "aroma_intensity": "low",
    "flavor_familiarity": "high"
  },
  "budget": {"max_krw": 30000},
  "exclusions": [],
  "confirmed_preferences": []
}
```

고객이 직접 말한 조건과 시스템이 추정한 조건을 구분한다. 구매 이력에서 추정한 취향은 확인
질문의 단서로만 쓰고 고객 확인 전에는 결정 조건으로 확정하지 않는다.

### 6.4 Decision Engine

Decision Engine은 후보마다 선택 기준의 충족·충돌·미확인을 비교해 구조화된 판단을 만든다.

```text
Selection Schema
  + Product Decision Profiles
  + Selection Context
  + Evidence Policy
→ Selection Decision
```

기본 동작은 다음과 같다.

1. 현재 상황에서 중요한 기준을 선택한다.
2. 결과를 바꿀 핵심 기준이 비어 있으면 확인 질문 하나를 만든다.
3. 각 후보가 기준을 충족하는지 근거와 함께 비교한다.
4. 명시 조건을 위반하는 후보를 제외하고 이유를 남긴다.
5. 하나를 우선하되, 반대 조건에서 더 나은 대안을 함께 반환한다.
6. 근거가 부족하거나 차이가 미미하면 선택을 강요하지 않는다.

초기에는 규칙과 구조화된 LLM 판단을 결합한다. 후보 제한·수치 비교·금지 조건·근거 유무는 코드로
검증하고, 자유 문장의 기준 매핑과 설명 생성은 LLM이 맡는다.

### 6.5 Selection Decision

```json
{
  "decision": "recommend_one",
  "recommended_product_id": "sku-a",
  "criteria_used": ["aroma_intensity", "flavor_familiarity"],
  "reasons": [
    {"criterion": "aroma_intensity", "claim": "향이 비교적 순합니다.", "evidence_id": "ev-101"}
  ],
  "excluded": [
    {"product_id": "sku-b", "reason": "요청한 향 강도보다 높습니다.", "evidence_id": "ev-201"}
  ],
  "tradeoffs": [
    {"claim": "진한 숙성 풍미를 원한다면 A는 약할 수 있습니다.", "evidence_id": "ev-102"}
  ],
  "alternatives": [
    {"product_id": "sku-b", "better_when": "진한 숙성향이 우선일 때"}
  ],
  "missing_information": [],
  "next_actions": ["change_conditions", "view_product"]
}
```

결론·선택 기준·제외 이유·trade-off·대안이 답변 문장과 분리되어 있으므로 여러 UI에서 동일하게
사용하고 평가할 수 있다.

### 6.6 여러 진입점이 공유할 기능 계약

```text
explain_product(product_id, selection_context)
compare_candidates(product_ids, selection_context)
choose_from_candidates(product_ids, selection_context)
revise_decision(previous_decision_id, changed_context)
record_decision_event(selection_decision, user_action)
```

PDP·비교 화면·챗봇·① 추천 카드가 이 기능을 직접 또는 오케스트레이터를 통해 사용한다. 따라서
특정 UI가 바뀌더라도 선택 기준과 판단 결과를 다시 만들 필요가 없다. 카탈로그 전체에서 후보를
찾는 기능은 이 계약에 넣지 않고 ① 추천 adapter로 유지한다.

## 7. RAG·LLM·Agent의 실제 역할

| 구성요소 | 담당 | 담당하지 않음 |
|---|---|---|
| RAG | 현재 질문과 기준에 필요한 원문 근거 검색 | 상품 적합성 자체를 결정 |
| LLM 추출 | 원문을 Decision Profile 후보 값으로 변환 | 근거 없는 필드 채우기, 자동 승인 |
| LLM 대화 | 자유 문장을 기준으로 매핑, 확인 질문, 판단 결과 설명 | 후보 상품 창작, 가격·재고·알레르기 추론 |
| 고정 workflow | 한 상품 설명, 기준이 정해진 두 상품 비교 | 복잡한 멀티턴 도구 조율 |
| AgenticRAG 후보 | 조건 수정, 복합 질문, ① 호출과 재호출 순서 결정 | 시스템 전체의 비즈니스 판단을 독점 |
| Validator | 후보 범위, 근거 연결, 금지 표현, 안전·행동 확인 | 고객 취향을 임의로 추정 |

AgenticRAG는 기술 목표가 아니다. 같은 질문에서 고정 workflow보다 품질 향상이 비용·지연 증가를
정당화할 때만 채택한다.

## 8. Decision Event와 학습 순환

장기 차별화를 위해 답변 로그가 아니라 **선택 과정**을 구조화해 남긴다.

```text
event_id, anonymous_session_id, entry_point,
candidate_product_ids, criteria_presented,
clarifying_question, confirmed_criteria,
recommended_product_id, excluded_product_ids,
condition_changes, accepted_or_rejected,
final_product_action, evidence_ids,
answer_strategy, tokens, latency, cost
```

초기에는 이 데이터를 온라인 자동 학습에 바로 사용하지 않는다. 표본이 작고 편향될 수 있으므로
사람이 다음 분석에 사용한다.

- 고객이 반복해서 묻지만 PDP에 답이 없는 기준
- 설명했지만 선택에 영향을 주지 않는 기준
- 조건 변경이 가장 많이 발생하는 기준
- 추천 거절을 일으키는 trade-off
- 비슷한 상품을 구분하지 못하는 profile 필드
- 답변 품질 대비 토큰 비용이 큰 질문 경로

향후 실제 컬리 조직과 연결할 수 있다면 이 결과는 다음 개선의 입력이 된다.

```text
고객 선택 과정
→ 선택 기준·정보 공백 분석
→ PDP 콘텐츠 / 상품 profile / 추천 reason code 개선
→ 더 나은 선택 경험
→ 새로운 결정 데이터
```

이 순환이 실제로 작동할 때 셀렉션 가이드는 일회성 챗봇이 아니라 컬리의 큐레이션 역량을
지속적으로 강화하는 인터페이스가 된다.

## 9. 데이터 준비와 저장

### 9.1 데이터 흐름

```text
공개 PDP·공식 상품정보·공개 리뷰
→ 원문 snapshot과 출처 저장
→ 카테고리 Selection Schema 정의
→ 사람 검수 골드 Profile / LLM-only Profile 병렬 생성
→ 필드별 근거·정확도 검증
→ Product Decision Profile 저장
→ 검색용 chunk·embedding 생성
→ 의사결정 코어에서 사용
```

구조화 결과보다 원문 snapshot을 먼저 보존한다. schema나 모델이 바뀌어도 동일한 원문으로 다시
실험할 수 있어야 한다.

### 9.2 최소 논리 데이터 모델

PostgreSQL과 pgvector 한 종류로 시작한다.

| 논리 테이블 | 역할 |
|---|---|
| `products` | 상품 단위(SKU)의 식별·카테고리·공개 상태 |
| `source_documents` | PDP·공식 정보·리뷰 원문 snapshot과 수집 시점 |
| `evidence_spans` | 판단에 사용할 원문 구간, 출처 등급, 허용 주장 범위, embedding |
| `selection_schemas` | 카테고리별 기준·질문 우선순위·trade-off·근거 정책 |
| `product_decision_profiles` | 상품별 기준 값, 근거, confidence, unknown 필드 |
| `selection_sessions` | 고객이 확인한 조건과 대화 상태 |
| `selection_decisions` | 결론·기준·제외·trade-off·대안과 근거 |
| `decision_events` | 질문·조건 수정·수락·거절·최종 행동 |
| `model_traces` | 모델·prompt·도구·토큰·지연·비용·검증 결과 |
| `evaluation_cases/runs` | 골든 시나리오와 실험 결과 |

## 10. 대표 사용자 흐름

### 흐름 A — PDP에서 적합성 확인

```text
현재 상품 ID 전달
→ 고객 질문을 카테고리 선택 기준에 매핑
→ Product Decision Profile과 원문 근거 조회
→ 적합성·trade-off 판단
→ 큐레이션 포인트가 고객에게 의미하는 점 설명
→ 비교 또는 조건 변경으로 연결
```

### 흐름 B — 유사상품 비교

```text
상품 A·B와 사용 목적 전달
→ 목적에 중요한 기준을 Selection Schema에서 선택
→ 결과를 바꿀 조건이 없으면 한 가지만 확인
→ 같은 기준으로 A·B 비교
→ 한 상품 우선 + 제외 이유 + 반대 조건의 대안 반환
→ 고객의 조건 수정과 최종 선택을 Decision Event로 기록
```

### 흐름 C — 상황에서 후보 선택

```text
“집들이용으로 호불호 적은 치즈가 필요해”
→ 상황을 선택 기준으로 구조화
→ ① 추천 mock에 조건 전달
→ ①이 후보 상품 ID와 rank 반환
→ 의사결정 코어가 후보의 적합성·배제·trade-off 판단
→ 고객이 조건을 바꾸면 ①을 다시 호출
→ 담기는 명시적 동의 후 handoff
```

## 11. 사실성·안전·행동 통제

| 위험 | 통제 방식 |
|---|---|
| 공개 PDP를 실제 MD 선정 이유로 표현 | 내부 B등급 근거가 없으면 해당 표현 차단 |
| 리뷰를 객관적 사실로 표현 | 리뷰는 D등급 신호로 분리하고 공식 사실 판단에 사용 금지 |
| 근거 없는 선택 기준·trade-off | Evidence ID가 없는 주요 판단은 제거하거나 보류 |
| 없는 상품·가격·재고 생성 | 현재 상품과 ① 반환 후보 범위로 제한; 실시간 값은 authoritative API 재검증 |
| 알레르기·효능·의료 판단 | 공식 표시 사실만 전달하고 생성형 해석·추천 제한 |
| 행동 데이터의 과도한 개인화 | 명시적 취향과 추정 신호 분리, 동의 없는 장기 preference 저장 금지 |
| 자동 학습으로 오류 증폭 | Decision Event는 초기 분석용; schema/profile 반영 전 사람 검토 |
| 고객 몰래 담기·결제 | 명시적 확인 후 외부 action adapter로 handoff |

## 12. 비용과 관측

모든 실험과 요청에 아래 trace를 남긴다.

```text
request_id, experiment_variant, decision_schema_version,
answer_strategy, model, model_version, prompt_version,
retrieved_evidence_ids, tool_calls, retries, cache_hit,
input_tokens, output_tokens, cached_tokens,
retrieval_ms, decision_ms, generation_ms, total_ms,
price_snapshot_date, estimated_cost,
validator_result, abstained, user_action
```

보고할 비용은 다음처럼 분리한다.

- 상품 1개 Profile 구조화 비용과 사람 검수시간
- Selection Schema 1개를 만드는 사람 작업시간
- 임베딩·인덱싱 일회성 비용
- 질문 1건당 온라인 토큰·비용·p50/p95 지연
- 평가용 질문 생성과 judge 비용
- 1천/1만/10만 질문 시나리오의 오프라인 비용 상각
- 품질 1점 개선에 추가로 든 토큰·시간·비용

## 13. 검증 설계

차별화 가설과 기술 가설을 분리해 평가한다.

### 평가 A — 데이터 신뢰성

| 비교 | 확인할 것 |
|---|---|
| 사람 검수 골드 Profile vs LLM-only Profile | 필드 정확도, 누락, 근거 일치, unsupported 추출, 상품당 비용 |
| 골드 기반 최종 답변 vs LLM-only 기반 최종 답변 | 사실성, 선택 일치, 제외 이유, trade-off, 보류, 질문당 비용 |

### 평가 B — 차별화 메커니즘

같은 공개 원문·모델·질문을 사용한다.

1. **Generic RAG:** 관련 PDP 구간을 검색해 자유롭게 답변
2. **Decision-guided Workflow:** Selection Schema와 Product Profile로 비교·배제·선택 후 설명

주요 지표는 단순 문장 품질이 아니다.

- 고객 상황에 중요한 선택 기준을 골랐는가
- 같은 기준으로 후보를 비교했는가
- 추천하지 않은 상품의 제외 이유가 타당한가
- 조건이 반대로 바뀌면 선택도 일관되게 바뀌는가
- trade-off와 대안을 근거로 제시했는가
- 정보가 부족할 때 올바르게 질문하거나 보류했는가
- 사용자가 선택을 완료하는 데 실제 도움이 되었는가
- 추가 품질이 토큰·지연·비용을 정당화하는가

이 비교에서 유의미한 차이가 없다면 `큐레이션 의사결정 코어`가 과설계라는 뜻이므로 범위를
줄인다.

### 평가 C — 오케스트레이션 구조

Decision-guided 방식 안에서 다시 비교한다.

1. 고정 workflow
2. AgenticRAG

한 상품 설명과 기준이 정해진 비교에서는 고정 workflow를 기본으로 한다. AgenticRAG는 복합
질문, 조건 수정, ① 재호출에서 tool 정확도와 멀티턴 성공률이 비용 증가를 정당화할 때만 채택한다.

### 평가 D — 고객 가치

1. 기존 PDP
2. 정적 `컬리가 짚은 선택 기준` 카드
3. 대화형 AI 셀렉션 가이드

사용자 과제에서 선택 시간, 선택 완료율, 확신도, 근거 회상, 만족도를 비교한다. 대화형 가이드가
정적 카드보다 추가 가치를 만들지 못하면 챗봇 범위를 줄이고 공통 의사결정 코어를 정적 UI에서
재사용하는 선택도 허용한다.

## 14. 단계별 구현안

### 단계 0 — 멘토링으로 중심 가설 검토

- `RAG 챗봇`이 아니라 `큐레이션 의사결정 시스템`이라는 정의 검토
- 공개 자료만으로 Selection Schema를 만드는 것이 타당한지 검토
- ①·② 책임 경계와 Decision Event의 실제 활용 가능성 검토

**완료 조건:** 차별화 구조와 가장 먼저 반증할 가설을 합의한다.

### 단계 1 — 한 카테고리의 세로형 검증

- 올리브오일 또는 치즈 중 하나를 첫 카테고리로 선택
- 5~10개 상품의 Selection Schema와 골드 Product Profile 구축
- Generic RAG baseline과 Decision-guided workflow 구현
- 동일 질문으로 품질·비용 비교

**완료 조건:** 공개 자료만으로도 의사결정 코어가 Generic RAG보다 나은 선택을 만드는지 확인한다.

### 단계 2 — 데이터 자동화와 두 번째 카테고리

- LLM-only Profile 추출을 골드와 비교
- 자동화할 필드와 사람 검수 필드를 분리
- 두 번째 카테고리까지 총 10~20개 상품으로 확장
- schema가 카테고리마다 무엇이 같고 다른지 확인

**완료 조건:** 새로운 카테고리 확장 비용과 사람 검수 범위를 추정할 수 있다.

### 단계 3 — 대화와 ① mock 연결

- Selection Context와 멀티턴 조건 수정 구현
- ① 실제 계약과 같은 추천 mock adapter 연결
- 고정 workflow와 AgenticRAG 비교
- Decision Event·토큰·지연·비용 trace 구현

**완료 조건:** Agent가 필요한 질문과 필요하지 않은 질문을 측정값으로 구분한다.

### 단계 4 — 진입점과 고객 가치 검증

- PDP 망설임·유사상품 비교·카테고리 과부하·추천 수정·선택 후 활용 storyboard 인터뷰
- 우선 가설인 PDP+유사상품 비교 저해상도 prototype
- 기존 PDP·정적 카드·대화형 가이드 사용자 과제 비교

**완료 조건:** 첫 진입점과 대표 고객 과제를 실제 관찰로 선택한다.

### 단계 5 — 확장과 개선 순환

- 검증된 필드부터 자동 추출해 40~60개 상품 단위(SKU)로 확장
- ① mock을 실제 API adapter로 교체
- 반복 질문·거절·정보 공백 분석 리포트 구현
- 실제 협업이 가능할 때만 PDP·추천·큐레이션 개선 절차와 연결

## 15. 현재 확정·가설·보류

| 상태 | 내용 |
|---|---|
| 확정 | ②의 기본 방향은 컬리 AI 셀렉션 가이드 |
| 확정 | 공개 PDP·공식 상품정보·공개 리뷰만 사용하고 실제 MD 선정 이유를 추측하지 않음 |
| 확정 | ① 추천은 동일 계약의 mock으로 시작해 실제 API로 교체 |
| 확정 | 골드와 LLM-only 데이터, 품질과 비용을 함께 비교 |
| 설계 가설 | 핵심 기반은 RAG가 아니라 카테고리별 Selection Schema와 의사결정 코어 |
| 차별화 가설 | Generic RAG보다 비교·배제·trade-off·조건 변경에서 유의미하게 낫다 |
| 축적 가설 | Decision Event가 상품 설명·추천·큐레이션의 정보 공백을 찾는 자산이 된다 |
| 제품 가설 | 첫 진입은 PDP, 대표 과제는 유사상품 비교가 적합하다 |
| 기술 가설 | AgenticRAG는 복합·멀티턴·① 연동에서만 추가 가치가 있다 |
| 보류 | 실제 LLM·embedding 모델, agent framework, prompt, 운영 인프라 |
| 보류 | 내부 MD 자료·구매 행동·실제 추천 API에 접근 가능한 시점 |

## 16. 멘토링에서 받고 싶은 피드백

1. **차별화:** `Selection Schema → 비교·배제·선택 → Decision Event`가 일반적인 RAG 챗봇과
   구분되는 충분한 제품 메커니즘인가?
2. **공개 자료 한계:** 내부 MD 자료 없이 공개 PDP만으로 이 메커니즘을 증명할 수 있는가?
   증명 가능한 주장과 줄여야 할 주장은 무엇인가?
3. **Schema 구축:** 카테고리별 선택 기준을 사람이 먼저 정의하는 방식이 타당한가? 초기 기준을
   검증하기 위해 누구의 검토가 필요한가?
4. **①·② 경계:** ②가 주어진 후보에서 선택을 판단하고 ①이 카탈로그 후보를 생성하는 경계가
   실제 팀 개발에서 충돌하지 않는가?
5. **학습 순환:** Decision Event 중 실제로 향후 상품·콘텐츠·추천 개선에 쓸 수 있는 신호는
   무엇이며, 현재 설계에서 불필요하게 수집하는 값은 무엇인가?
6. **검증 순서:** Generic RAG와 의사결정 코어의 차이를 먼저 검증하고, 그 후 AgenticRAG를
   비교하는 순서가 적절한가?
7. **MVP 깊이:** 두 카테고리를 얕게 구현하는 것보다 한 카테고리를 먼저 깊게 검증하는 접근이
   프로젝트 일정과 멘토링 목적에 맞는가?
8. **중단 기준:** 어떤 결과가 나오면 이 방향을 축소하거나 중단해야 하는가?

## 17. 멘토링 직후 확정할 산출물

1. 첫 카테고리의 `Category Selection Schema`
2. `Product Decision Profile / Selection Context / Selection Decision / Decision Event` 상세 schema
3. Generic RAG vs Decision-guided 비교 평가표와 골든 질문
4. ① 추천 mock API 계약

이 네 가지를 확정한 뒤에만 팀 repository의 구현 구조를 결정한다.
