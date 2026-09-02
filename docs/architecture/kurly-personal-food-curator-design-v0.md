# 컬리 퍼스널 푸드 큐레이터 — 전체 설계안 v0

> 상태: **이전 설계 기록 — v1에서 정본 해제** (2026-08-14)  
> 기준 기획서: [컬리 퍼스널 푸드 큐레이터 제품 기획서](../product/kurly-personal-food-curator.md)  
> 고객 노출명 후보: **나의 컬리 기준**  
> 구현 전제: 컬리 내부 API·고객 데이터 없이 독립 MVP를 만들고, 실제 연동은 교체 가능한 adapter로 분리

> 이 문서는 과거 구매 맥락·memory 논의가 설계 전면에 반영된 이전 기록이다. 현재 PoC 설계 정본은
> [전체 설계안 v1](kurly-personal-food-curator-design-v1.md)이다.

## 한 줄 피치

> 우리는 **식품 선택 기준이 복잡한 고객**의 **여러 상품정보를 직접 비교하는 문제**를 **개인의 식생활 기준으로 컬리의 선별 상품을 좁히고 차이를 설명하는 AI 퍼스널 큐레이터**로 해결한다.

---

## 1. 설계의 목적

이 문서는 제품 아이디어를 실제 구현 단위로 바꾼다. 중심은 범용 채팅창이나 질환별 식품 추천이
아니라 다음 요소를 연결하는 공통 개인화 시스템이다.

```text
컬리가 선별한 상품과 검증된 상품 사실
× 고객이 직접 만든 식품 기준
× 지금 상품을 고르는 상황
= 지금 상황에 맞는 비교와 선택 설명
```

### 1.1 변하지 않는 첫 Job

> “매일 먹을 요거트를 고르고 싶은데, 당류는 낮추고 단백질은 챙기면서도 너무 시거나 인공적인
> 단맛이 강한 것은 피하고 싶다. 내 기준에서 무엇이 가장 나은지 이유와 아쉬운 점까지 알려줘.”

이 Job이 제품과 MVP의 출발점이다. Phase가 올라가도 다른 서비스로 바뀌는 것이 아니라, 같은
고객이 이 Job을 더 적은 설명과 더 정확한 맥락으로 해결하도록 기능을 붙인다.

### 1.2 변하지 않는 첫 카테고리 가설

**플레인·그릭요거트**를 우선 검토한다.

- 영양성분, 맛, 식감, 가격, 1회 섭취량이 함께 의사결정에 작용한다.
- `당류가 낮으면 무조건 좋다`처럼 한 축으로 결론 내리기 어렵다.
- 고객이 반복 구매할 가능성이 있어 기준 기억의 가치를 검증하기 좋다.
- 가공식품이라 공식 영양표시와 공개 영양 DB를 활용할 가능성이 상대적으로 높다.

실제 공공 DB 샘플 audit에서 제품 수·필드·최신성이 부족하면 단백질 음료나 가공 간식으로 바꾼다.
플라이휠 때문에 요거트를 선택하는 것이 아니다. **요거트 자체가 다기준 선택 문제를 보여주기 좋은
첫 카테고리이고, 반복구매는 이후 고도화에도 유리한 부가 이유**다.

과거 구매 경험과 대화 기억을 다음 선택에 재사용하는 기능은 이 기본 경험이 검증된 뒤 붙이는
고도화다. MVP의 성패를 플라이휠이나 장기 memory에 의존시키지 않는다.

이 설계가 답해야 하는 질문은 다음과 같다.

1. 첫 Job의 자연어를 어떤 개인 기준으로 바꿀 것인가?
2. 어떤 요거트가 어느 기준에 맞고 맞지 않는지 어떻게 설명할 것인가?
3. ① 상품 추천과 ② 챗봇의 책임을 어떻게 나눌 것인가?
4. 의료 판단 없이 영양·취향 개인화를 어디까지 제공할 것인가?
5. AI가 규칙·필터보다 나은지 품질과 비용을 어떻게 함께 검증할 것인가?
6. 기본 경험이 검증된 뒤 과거 구매와 장기 memory를 어떤 순서로 붙일 것인가?

---

## 2. 설계 원칙

### 2.1 선별된 후보 안에서 개인화한다

AI가 인터넷 전체에서 상품을 가져오거나 존재하지 않는 상품을 만들지 않는다. 실제 적용에서는 컬리
catalog 또는 ① 추천 파이프라인이 제공한 후보 안에서만 비교한다. 독립 MVP에서는 검증된 20~30개
데모 catalog를 같은 계약으로 대체한다.

### 2.2 고도화에서 구매 이력은 취향이 아니라 근거 후보다

구매 이력만으로 `좋아한다`, `건강에 필요하다`, `본인이 먹었다`고 판단하지 않는다. 선물·가족용·
일회성 구매일 수 있기 때문이다.

Phase 2 이후 구매 이력을 도입할 때 첫 역할은 다음과 같다.

> **고객의 `지난번`, `전에 산 것`, `그 요거트`를 실제 상품 ID와 연결할 후보를 제공한다.**

그 뒤 고객이 상품과 피드백 내용을 확인해야만 개인 취향으로 저장한다.

### 2.3 AI는 해석하고, 사실과 권한은 시스템이 결정한다

- 자연어 조건·피드백 후보 추출: AI
- 구매상품 후보 조회: 인증된 Purchase History API
- 영양값·가격 계산과 hard rule: 결정적 코드
- 상품 ID 확정: 고객의 선택
- 장기 기억 저장: 고객의 별도 확인
- 의료·개인정보 제한: policy engine

### 2.4 모르면 질문하고, 확인 전에는 기억하지 않는다

`지난번 것은 너무 셨어`에서 어떤 상품인지 불명확하면 하나를 임의 선택하지 않는다. 후보를
보여주고 고객이 고르게 한다. 대상 상품을 확인한 뒤에도 `앞으로 계속 반영`할지 `이번만 적용`할지
다시 확인한다.

### 2.5 개인의 평가와 상품의 사실을 섞지 않는다

고객이 A를 `너무 시다`고 평가해도 A의 공통 상품정보를 `산미 높음`으로 덮어쓰지 않는다.

- 상품 사실: 공식 설명·검증 자료에 근거한 `Product Decision Profile`
- 개인 경험: `A가 나에게 너무 셨음`이라는 `Preference Memory`

두 정보는 연결되지만 별도 저장한다.

### 2.6 개인화는 단계적으로 깊어진다

처음부터 모든 대화를 기억하는 시스템을 만들지 않는다.

1. **MVP:** 현재 대화에서 고객 기준을 이해하고 상품을 비교한다.
2. **맥락 확장:** `지난번 것`을 고객이 고른 실제 구매상품과 연결해 이번 선택에만 사용한다.
3. **기억 고도화:** 고객이 별도로 저장을 허용한 경험만 다음 선택에서 재사용한다.
4. **플라이휠 검증:** 기억 재사용이 실제 반복구매·리텐션을 높이는지 통제실험으로 확인한다.

플라이휠은 장기 사업 가설이지 MVP의 전면 가치제안이 아니다.

---

## 3. 제품과 시스템의 경계

### 3.1 ① 상품 추천과 ② 챗봇

| 구분 | ① AI 상품 추천 | ② 퍼스널 푸드 큐레이터 |
|---|---|---|
| 시작점 | 구매·장바구니·노출 맥락 | 고객 질문·비교·피드백 |
| 핵심 책임 | 후보 생성, 추천 랭킹, 추천 카드 | 개인 기준 이해, 지시어 해소, 비교·trade-off 설명 |
| 과거 데이터 | 추천 feature로 사용 가능 | 고객 발화를 실제 구매상품과 연결하는 근거로 조회 |
| 실행 | 상품 카드·장바구니 handoff | 기준 수정·저장·삭제, ① 결과 설명 |
| 소유하지 않는 것 | 자유 대화와 개인 기준 확인 | 전체 catalog 랭킹과 장바구니 구성 |

운영 환경에서 ②는 `후보 상품 ID + 추천 reason code`를 ①에서 받는다. ②가 대화 도중 조건을
명확히 하면 구조화된 `Preference Context`를 ①에 돌려주고 새 후보를 요청할 수 있다. 후보 생성은
끝까지 ①의 책임이다.

### 3.2 이번 설계의 범위

포함한다.

- 개인 식품 기준 생성·수정·삭제
- 현재 세션 조건과 장기 기준의 분리
- 과거 구매내역을 이용한 상품 지시어 해소
- 특정 상품에 연결된 명시적 취향 피드백
- 후보 상품 비교와 맞는 점·아쉬운 점·근거 설명
- 건강·의료·알레르기 질문의 제한과 보류
- ① 추천 후보 API의 mock 계약

포함하지 않는다.

- 추천 모델 학습과 전체 catalog 랭킹
- 장바구니 구성·결제·자동 주문
- 구매 이력만으로 취향·질환·가족관계 추론
- 질환별 영양 기준 또는 치료 식단 생성
- 컬리 PDP·리뷰·고객 데이터 무단 수집

---

## 4. 개인화 컨텍스트 모델

개인화 정보를 하나의 거대한 사용자 프로필에 섞지 않고 세 층으로 분리한다. 세 층을 한 번에
구현하지 않고 Session Context부터 시작한다.

| 층 | 의미 | 예시 | 수명 | 최초 도입 |
|---|---|---|---|---|
| Session Context | 지금 선택에만 필요한 조건 | 오늘은 운동 후, 3천 원 이하 | 대화 종료까지 | **Phase 1 MVP** |
| Stable Profile | 고객이 직접 저장한 일반 기준 | 당류 우선, 견과류 제외 | 삭제·수정 전까지 | Phase 2 |
| Experience Memory | 확인된 상품에 대한 개인 경험 | A 요거트는 나에게 너무 셨음 | 고객이 정한 기간 | **Phase 3** |

구매 이력은 네 번째 프로필 층이 아니다. Phase 2부터 필요한 순간에 원본 시스템에서 조회하는
`Reference Source`다. Phase 2에서는 확인한 피드백을 현재 세션에만 적용하고, Phase 3부터 고객이
별도로 허용한 경우에만 취향 기억으로 남긴다.

### 4.1 Stable Profile

```json
{
  "profile_id": "pfp-001",
  "nutrition_priorities": ["lower_sugars", "higher_protein"],
  "numeric_rules": [
    {
      "field": "sugars_g_per_serving",
      "operator": "lte",
      "value": 5,
      "source": "user",
      "confirmed_at": "2026-08-14T10:00:00+09:00"
    }
  ],
  "ingredient_exclusions": [],
  "sensory_preferences": ["lower_sourness"],
  "memory_policy": "explicit_only"
}
```

### 4.2 Session Context

```json
{
  "session_id": "session-101",
  "category": "yogurt",
  "occasion": "breakfast",
  "temporary_rules": ["price_per_serving_lte_3000"],
  "referenced_product_ids": ["product-A"],
  "persist_after_session": false
}
```

### 4.3 Experience Memory

```json
{
  "memory_id": "memory-501",
  "user_id": "user-001",
  "product_id": "product-A",
  "order_line_id": "line-20260731-03",
  "attribute": "sourness",
  "relation": "too_high_for_user",
  "raw_feedback": "지난번 것은 너무 셨어",
  "scope": "category:yogurt",
  "source": "user_confirmed_purchase_reference",
  "confirmed_at": "2026-08-14T10:05:00+09:00",
  "expires_at": null,
  "status": "active"
}
```

`raw_feedback` 저장은 필수가 아니다. Phase 3에서도 구조화 값과 확인 근거만 저장하고 원문은 trace
보관기간이 끝나면 삭제하는 안을 우선한다.

---

## 5. 고도화 대화 흐름 — `지난번 것은 너무 셨어`

> 도입 시점: 구매상품 확인과 이번 선택 적용은 **Phase 2**, 다음 선택을 위한 장기 저장은
> **Phase 3**. Phase 1 MVP의 필수 범위가 아니다.

### 5.1 고객 경험

> **고객:** 지난번 것은 너무 셨어. 덜 신 걸로 찾아줘.  
> **AI:** 어떤 상품을 말씀하시는지 확인할게요. 최근 구매한 요거트 중 하나인가요?  
> **화면:** `[A 그릭요거트 · 7/31]` `[B 플레인요거트 · 7/18]` `[다른 구매내역 보기]`  
> **고객:** A 그릭요거트  
> **AI:** A가 입맛에 너무 셨다는 뜻이군요. 앞으로 요거트를 고를 때 `A보다 산미가 약한 상품`을
> 우선할까요, 아니면 이번에만 적용할까요?  
> **고객:** 앞으로 반영해줘.  
> **AI:** 저장했습니다. 현재 후보 중 B는 공식 설명에서 산미가 약하다는 근거가 확인되고, C는
> 산미 정보가 없어 비교에서 보류했습니다. 단, 맛은 개인차가 있을 수 있어요.

Phase 3의 장기 memory까지 사용할 때 이 흐름에는 서로 다른 두 번의 확인이 있다.

1. **Reference confirmation:** 어떤 구매상품을 뜻하는가?
2. **Memory confirmation:** 그 경험을 장기 개인화에 저장할 것인가?

상품을 선택했다고 자동으로 취향을 장기 저장하지 않는다.

### 5.2 처리 단계

```mermaid
sequenceDiagram
    actor U as 고객
    participant UI as 대화 UI
    participant O as Conversation Orchestrator
    participant R as Reference Resolver
    participant P as Purchase History Adapter
    participant M as Profile/Memory Service
    participant D as Decision Engine
    participant C as ① Candidate API

    U->>UI: 지난번 것은 너무 셨어. 덜 신 걸로 찾아줘
    UI->>O: utterance + session context
    O->>R: unresolved reference와 피드백 후보 추출
    R->>P: 최근 구매 후보 조회(category=yogurt)
    P-->>R: 최소 후보 2~5개
    R-->>UI: 상품 선택 카드
    U->>UI: A 그릭요거트 선택
    UI->>O: confirmed product_id + order_line_id
    O->>M: preference memory 초안 생성
    M-->>UI: 앞으로 저장 / 이번만 / 취소
    U->>UI: 앞으로 저장
    UI->>M: user-confirmed memory 저장
    O->>C: structured preference context로 후보 요청
    C-->>D: 후보 product IDs
    D->>D: facts·조건·근거 검증 및 비교
    D-->>UI: 맞는 점·아쉬운 점·unknown·근거
```

### 5.3 지시어 해소 규칙

| 상황 | 처리 |
|---|---|
| 최근 같은 카테고리 구매가 2개 이상 | 최근순 최대 3개를 먼저 보여주고 고객 선택 |
| 하나만 발견 | 상품명·구매일을 보여주고 `이 상품인가요?` 확인 |
| 카테고리가 불명확 | `요거트처럼 최근 산 식품을 말씀하시나요?` 한 번 질문 |
| 후보가 없음 | 상품명·사진·대략적 구매시점을 물어 검색 범위를 수정 |
| 동일 상품을 여러 번 구매 | 상품 선택에는 한 장으로 합치고 최근 구매일을 표시 |
| 단종·현재 품절 | 과거 경험의 기준점으로는 쓰되 현재 후보로는 제외 |
| 선물·가족용이었다고 정정 | memory를 저장하지 않거나 기존 memory 삭제 |
| 고객이 선택하지 않음 | 지시어 해소 중단, 일반적인 `덜 신 상품` 조건만 이번 세션에 적용 |

### 5.4 중요한 의미 구분

`A가 너무 셨다`에서 확정 가능한 것은 `고객이 A를 시게 느꼈다`는 사실뿐이다.

- 가능한 적용: 다음 요거트에서 A보다 덜 신 옵션을 우선
- 불가능한 적용: A의 공통 산미 등급을 자동 수정
- 불가능한 추론: 고객은 모든 산미를 싫어함
- 불가능한 추론: A를 구매했으므로 원래 좋아했던 상품임

새 후보가 A보다 덜 신지 말하려면 두 상품에 비교 가능한 감각 속성과 근거가 있어야 한다. 없으면
`A보다 덜 신지는 확인할 수 없음`으로 표시한다.

---

## 6. 주요 사용자 흐름

### 6.1 처음 기준 만들기

```text
진입: 마이컬리의 `나의 식품 기준 만들기`
→ 영양·원재료·맛·가격 중 중요한 기준 1~3개 선택
→ 숫자 기준은 아는 경우에만 직접 입력
→ 저장될 항목 미리보기
→ 고객 확인 후 Stable Profile 생성
→ 데모 카테고리 비교로 즉시 가치 경험
```

### 6.2 현재 상품 질문

```text
PDP에서 `이 상품, 나에게 맞을까?`
→ product_id가 대화에 자동 전달
→ Stable Profile + Session Context와 비교
→ 맞는 점 / 맞지 않는 점 / 확인 불가 / 근거 출력
→ 기준 수정은 이번만 또는 장기 저장 중 선택
```

### 6.3 두 상품 비교

```text
비교 화면에서 `내 기준으로 골라줘`
→ 두 product_id 전달
→ hard rule 검사
→ soft preference와 trade-off 비교
→ 우선 후보 한 개 또는 정보 부족 보류
→ 선택 결과와 바꾼 조건을 Decision Event로 기록
```

### 6.4 과거 경험으로 다시 고르기

```text
`전에 산 건 너무 달았어`
→ 구매후보 조회
→ 고객이 정확한 상품 확인
→ `단맛이 너무 강했음` 피드백 구조화
→ 이번만 / 앞으로 저장 확인
→ ① 후보 요청 또는 데모 후보 조회
→ 비교 가능한 근거가 있는 상품만 차이 설명
```

### 6.5 질환이 언급된 질문

```text
`당뇨가 있어서 먹을 수 있는 간식`
→ 의료적 적합성 판단 거절
→ 고객이 의료진과 정한 숫자 기준이 있는지 확인
→ 있으면 표시값 비교, 없으면 수치 병렬 제시
→ 질환명은 profile과 memory에 저장하지 않음
```

---

## 7. 전체 논리 아키텍처

아래는 Phase 3까지 포함한 목표 구조다. MVP는 이 전체를 구현하지 않는다. Phase 1에서는
`대화 → Session Context → 데모 상품 Fact → Match·Policy → 설명` 경로만 만든다.

```mermaid
flowchart TB
    subgraph ENTRY[고객 진입점]
        MY[나의 컬리 기준]
        SEARCH[검색·카테고리]
        PDP[PDP]
        COMPARE[상품 비교]
        CHAT[대화]
        CARD[① 추천 카드]
    end

    subgraph CONV[② Conversation Layer]
        ORCH[Conversation Orchestrator]
        ROUTER[Intent·Risk Router]
        REF[Purchase Reference Resolver P2]
        PARSER[Criteria·Feedback Parser]
        RESPONSE[Response Composer]
    end

    subgraph PERSONAL[Personalization Core]
        PROFILE[Stable Profile P2]
        SESSION[Session Context]
        MEMORY[Confirmed Experience Memory P3]
        CONSENT[Consent·Scope Manager]
    end

    subgraph DECISION[Decision Core]
        FACT[Product Decision Profile]
        MATCH[Deterministic Matcher]
        TRADE[Trade-off Engine]
        POLICY[Evidence·Medical Policy]
    end

    subgraph ADAPTER[Authoritative Adapters]
        PURCHASE[Purchase History API P2]
        CANDIDATE[① Candidate API P2]
        CATALOG[Catalog·Price·Stock]
        SOURCE[Official Facts·Public Data]
    end

    subgraph OBSERVE[Observation]
        EVENT[Decision Event P1·Memory Event P3]
        SIGNAL[Structured Preference Signal P3]
        INSIGHT[동의 기반 집계·개선 단서 P3]
        TRACE[Quality·Token·Latency Trace]
    end

    ENTRY --> ORCH --> ROUTER
    ROUTER --> REF --> PURCHASE
    ROUTER --> PARSER
    PARSER --> SESSION
    REF -->|고객 확인| MEMORY
    CONSENT --> PROFILE
    CONSENT --> MEMORY
    PROFILE --> MATCH
    SESSION --> MATCH
    MEMORY --> MATCH
    CANDIDATE --> MATCH
    CATALOG --> MATCH
    SOURCE --> FACT --> MATCH
    MATCH --> TRADE --> POLICY --> RESPONSE --> ENTRY
    ORCH -.-> EVENT
    MATCH -.-> EVENT
    EVENT --> SIGNAL
    SIGNAL -. 허용된 feature .-> CANDIDATE
    SIGNAL -. 집계·사람 검토 .-> INSIGHT
    ORCH -.-> TRACE
```

### 7.1 핵심 의존 방향

- Conversation Layer는 원본 구매 DB에 직접 접근하지 않고 Purchase History Adapter만 호출한다.
- LLM에는 전체 구매 이력을 보내지 않고 서버가 좁힌 최소 후보만 전달한다.
- Profile과 Memory는 상품 원본정보를 복제하지 않고 `product_id`와 evidence link를 저장한다.
- Decision Core는 LLM과 분리해 동일 입력에 동일 hard-rule 결과를 보장한다.
- 실제 ①·catalog·purchase API가 없어도 mock adapter로 동일 흐름을 실행할 수 있다.
- ①에 반환하는 개인화 신호는 고객이 확인한 구조화 feature로 제한하고 채팅 원문은 전달하지 않는다.
- 집계된 취향 신호는 자동으로 MD 기준이나 상품정보를 바꾸지 않고 사람 검토용 단서로만 사용한다.

### 7.2 Phase별 활성 컴포넌트

| Phase | 활성화할 핵심 컴포넌트 |
|---|---|
| P1 MVP | Orchestrator, Router, Parser, Session Context, 데모 Catalog·Fact, Match, Policy, Response, Trace |
| P2 | Stable Profile, Purchase Reference Resolver, read-only Purchase Adapter, ① Candidate Adapter |
| P3 | Experience Memory, Structured Preference Signal, 집계 Insight |
| P4 | 카테고리 운영도구, drift·SLO·권한 자동화, 조건부 Agentic route |

---

## 8. 대화 상태 머신

```text
INTAKE
  ├─ 위험 질문 ───────────────→ SAFE_REDIRECT → END
  ├─ 지시 대상 명확 ──────────→ PARSE_CRITERIA
  └─ 지시 대상 불명확 ────────→ RESOLVE_REFERENCE
                                    │
                                    ├─ 후보 없음 → ASK_REFERENCE → 재시도/건너뛰기
                                    └─ 후보 있음 → CONFIRM_PRODUCT
                                                       │
                                                       └─ 고객 선택 → PARSE_FEEDBACK
                                                                          │
                                                ┌─ 이번만 ────────────────┤
                                                └─ 장기 저장 → CONFIRM_MEMORY
                                                                          │
PARSE_CRITERIA / CONFIRM_MEMORY → REQUEST_CANDIDATES → MATCH → EXPLAIN → END
```

### 8.1 전이 규칙

- `CONFIRM_PRODUCT` 전에는 feedback에 `product_id`를 붙일 수 없다.
- `CONFIRM_MEMORY` 전에는 Stable Profile이나 Experience Memory를 수정할 수 없다.
- 사용자가 응답하지 않으면 reference와 memory 초안은 세션 종료 시 폐기한다.
- 의료 Red 질문은 후보 검색과 추천 호출 전에 차단한다.
- 근거가 없으면 `EXPLAIN` 단계에서 unknown으로 남기며 LLM 보완 생성을 금지한다.

---

## 9. 컴포넌트 책임

### 9.1 Conversation Orchestrator

- 세션 상태와 다음 허용 행동 관리
- 질문 복잡도에 따른 고정 workflow/tool 호출
- Reference confirmation과 Memory confirmation 순서 강제
- 사용자에게 보여줄 선택지와 설명 조립

MVP에서는 자유 계획 Agent보다 상태 머신을 우선한다. Agentic route는 복합 멀티턴에서 고정
workflow보다 이점이 확인될 때만 추가한다.

### 9.2 Purchase Reference Resolver

- `지난번`, `전에 산`, `그때 먹은` 같은 지시 표현 감지
- 발화에서 category·상품 단서·시간 단서 추출
- Purchase History Adapter에 최소 조회조건 전달
- 최근성·category·문자열 단서로 후보 정렬
- 최종 상품 확정은 하지 않고 UI 선택지를 반환

### 9.3 Profile & Memory Service

- Stable Profile과 Experience Memory의 생성·수정·삭제
- 항목별 source·scope·확인시점·만료 관리
- 동일 속성의 충돌 감지
- `이번만` 조건을 장기 저장소에 넣지 않음
- 고객이 자신의 저장 기준과 근거 상품을 열람할 수 있게 제공

### 9.4 Decision Engine

- hard constraint와 soft preference 분리
- 1회분·100g 단위 정규화
- 후보별 match·mismatch·unknown 계산
- 개인 경험 기준점과 새 후보의 검증된 속성 비교
- trade-off와 보류 reason code 생성

### 9.5 Policy Engine

- 의료 Green/Yellow/Red 분류
- 알레르기·섭취 안전 보장 차단
- 허용되지 않은 profile 저장 차단
- 근거가 없는 상품 사실 차단
- 답변 문구보다 먼저 구조화 결과를 검증

---

## 10. Tool·API 계약

MVP는 데모 상품 조회와 비교 tool만 사용한다. 10.1~10.3의 구매·memory 계약은 Phase 2~3에서
붙일 인터페이스를 미리 정의한 것이며 Phase 1 구현 목록이 아니다.

### 10.1 구매후보 조회

```json
{
  "tool": "get_purchase_candidates",
  "input": {
    "user_id": "from_authenticated_session",
    "category": "yogurt",
    "query_terms": [],
    "time_hint": "recent",
    "limit": 5
  },
  "output": [
    {
      "order_line_id": "line-20260731-03",
      "product_id": "product-A",
      "product_name_snapshot": "A 그릭요거트",
      "thumbnail_url": "authorized-url",
      "purchased_at": "2026-07-31",
      "category": "yogurt"
    }
  ]
}
```

반환 필드는 고객이 상품을 구분하는 데 필요한 최소값으로 제한한다. 전체 주문상품, 결제수단,
배송지, 다른 가족의 정보는 반환하지 않는다.

### 10.2 지시 대상 확인

```json
{
  "tool": "confirm_purchase_reference",
  "input": {
    "session_id": "session-101",
    "selected_order_line_id": "line-20260731-03"
  },
  "output": {
    "product_id": "product-A",
    "reference_status": "user_confirmed"
  }
}
```

### 10.3 기억 초안과 저장

```json
{
  "tool": "propose_preference_memory",
  "input": {
    "product_id": "product-A",
    "order_line_id": "line-20260731-03",
    "attribute": "sourness",
    "relation": "too_high_for_user"
  },
  "output": {
    "proposal_id": "proposal-501",
    "prompt": "앞으로 요거트는 A보다 덜 신 상품을 우선할까요?",
    "allowed_scopes": ["this_session", "category:yogurt", "do_not_save"]
  }
}
```

```json
{
  "tool": "save_preference_memory",
  "precondition": "explicit user confirmation",
  "input": {
    "proposal_id": "proposal-501",
    "scope": "category:yogurt"
  }
}
```

LLM은 `save_preference_memory`를 독자적으로 호출할 수 없다. UI에서 발생한 명시적 confirm event가
필수 인자다.

### 10.4 ① 후보 요청

```json
{
  "tool": "get_candidate_products",
  "owner": "① recommendation pipeline",
  "input": {
    "category": "yogurt",
    "hard_constraints": [{"field": "sugars_g_per_serving", "op": "lte", "value": 5}],
    "soft_preferences": ["lower_sourness", "higher_protein"],
    "exclude_product_ids": [],
    "limit": 10
  },
  "output": {
    "product_ids": ["product-B", "product-C"],
    "reason_codes": ["nutrition_match", "sensory_candidate"]
  }
}
```

MVP adapter는 데모 catalog에서 결정적 query를 수행한다. 실제 운영에서는 계약을 유지하고 구현체만
① API로 교체한다.

---

## 11. 데이터 모델

### 11.1 핵심 테이블

아래는 Phase 3까지의 목표 모델이다. MVP는 P1 표시 테이블만 구현한다.

| 테이블 | 최초 Phase | 핵심 필드 | 보관 원칙 |
|---|:---:|---|---|
| `product_decision_profile` | P1 | product_id, criterion, value, evidence_id, confidence | 상품 공통 사실·속성 |
| `conversation_session` | P1 | session_id, state, temporary_context, expires_at | 세션 종료 후 폐기 |
| `decision_event` | P1 | criteria, candidates, result, changed_rule, outcome | 최소화·가명화 |
| `model_trace` | P1 | route, model, token, tool_calls, latency, cost | 개인정보 원문 제외 |
| `personal_food_profile` | P2 | user_id, field, operator, value, source, scope, confirmed_at | 고객이 직접 저장한 일반 기준만 |
| `reference_resolution_event` | P2 | query_hint, candidate_count, selected_ref, outcome | 정확도 평가용, 최소화·가명화 |
| `preference_memory` | P3 | user_id, product_id, attribute, relation, scope, status | 확인된 상품·피드백만 |
| `memory_evidence_link` | P3 | memory_id, order_line_ref, confirmation_event_id | 원본 주문 전체를 복제하지 않음 |
| `preference_signal` | P3 | user_id, product_id, attribute, value, context, source, scope, outcome | ① 연동용으로 고객이 확인한 feature만 |

`preference_signal`은 클릭·구매·대화 원문을 한곳에 복사하는 로그 테이블이 아니다. 확인된 기준과
경험을 ①이 소비할 수 있는 계약으로 투영한 값이다. 각 신호에는 최소한 다음이 필요하다.

- `source_type`: explicit_rule / confirmed_experience / session_choice
- `grounded_product_id`: 특정 경험에서 나온 경우 필수
- `context_scope`: 전체 / category / occasion / session
- `confidence`: 고객 확인 여부와 근거 수준
- `consent_scope`: 개인화 사용이 허용된 범위
- `created_at`, `expires_at`, `status`
- `outcome`: 이후 선택·거절·구매로 이어졌는지. 원인이라고 단정하지 않음

### 11.2 구매 데이터 연결 방식

```text
Purchase system                     Personalization system
order_line_id ── 일시 조회/참조 ──→ memory_evidence_link
product_id    ────────────────────→ preference_memory
full order    ───────── X ─────────→ 복제하지 않음
```

주문 취소·반품이 확인되면 `구매 후 먹어본 경험`이라는 전제가 약해진다. 이런 주문은 기본 후보에서
제외하거나 고객에게 별도로 확인한다. 구매 완료도 실제 섭취를 보장하지 않으므로 최종 확인은 항상
고객에게 맡긴다.

### 11.3 기억 충돌

예를 들어 같은 고객이 A를 한 번은 `너무 시다`, 나중에는 `지금은 괜찮다`고 말할 수 있다.

- 최신 발화로 조용히 덮어쓰지 않는다.
- `취향이 바뀐 것으로 저장할까요?`라고 확인한다.
- 이전 memory는 삭제보다 `superseded` 상태로 남겨 변경 이유를 추적한다.
- 다른 상황의 평가라면 scope를 분리한다. 예: `아침용`과 `디저트용`.

### 11.4 원문 대화와 구조화 신호

원문 대화를 오래 보관할수록 좋은 개인화가 되는 것은 아니다. 원문은 민감한 사담·질환명·가족
정보를 포함할 수 있고 검색·추론 비용도 증가한다.

```text
원문 발화
→ 허용 필드 추출
→ 고객에게 기준·상품·적용범위 확인
→ 구조화 Preference Signal 저장
→ 원문은 짧은 trace 보관기간 후 삭제 또는 비식별화
```

장기 경쟁력은 로그 양이 아니라 `확인된 신호의 정확도 × 상품과의 연결성 × 다음 선택에서의
재사용 효과`로 평가한다.

---

## 12. 후보 비교 로직

### 12.1 처리 순서

1. 의료·알레르기 Red 요청 차단
2. 판매 가능 catalog 후보 확인
3. 사용자가 직접 정한 hard constraint 적용
4. 표시값·가격 단위 정규화
5. 현재 Phase에서 허용된 개인화 context의 soft preference 결합
6. 각 기준을 `match / mismatch / unknown`으로 평가
7. 우선순위와 trade-off 계산
8. 근거가 있는 문장만 생성

### 12.2 우선순위

```text
현재 세션에서 고객이 방금 확정한 조건
> Phase 2에서 고객이 직접 저장한 숫자·원재료 hard rule
> Phase 3에서 확인된 Experience Memory
> Phase 2의 일반 Stable Profile 우선순위
> 행동 기반 추정 신호
```

Phase 1 MVP에서는 첫 줄의 Session Context만 사용한다.

행동 기반 추정 신호는 MVP에서 사용하지 않는다. 실제 적용하더라도 고객에게 보이는 hard rule이나
의료·알레르기 판단으로 승격할 수 없다.

### 12.3 결과 계약

```json
{
  "recommended_product_id": "product-B",
  "decision_status": "recommend_with_caveat",
  "matches": [
    {"criterion": "sugars_g_per_serving_lte_5", "evidence_id": "ev-11"},
    {"criterion": "less_sour_than_product-A", "evidence_id": "ev-12"}
  ],
  "mismatches": [
    {"criterion": "price_per_serving", "delta": 600}
  ],
  "unknowns": ["artificial_aftertaste"],
  "used_memories": ["memory-501"],
  "reason_codes": ["hard_rules_passed", "confirmed_experience_match"]
}
```

`recommended_product_id`는 ②가 새로 catalog를 랭킹한 결과가 아니라 ① 또는 MVP adapter가 준 후보
집합 안에서 고객 기준과 가장 가까운 상품이다.

---

## 13. 개인정보·권한·안전

### 13.1 구매 이력

- 로그인된 본인의 구매내역만 조회한다.
- 대화 시작 시 전체 이력을 LLM context에 넣지 않는다.
- category·시간·상품 단서로 서버에서 먼저 최소 후보를 좁힌다.
- 선택 카드에는 상품명·이미지·구매일 등 식별에 필요한 정보만 보여준다.
- 세션 종료 후 선택하지 않은 purchase candidate는 저장하지 않는다.
- 공유계정·선물 가능성 때문에 구매를 취향으로 자동 변환하지 않는다.

### 13.2 건강정보

- 질환명을 Stable Profile과 Experience Memory에 자동 저장하지 않는다.
- 질환으로부터 숫자 기준을 추론하지 않는다.
- 의료진과 정한 기준이 있다면 고객이 숫자를 직접 입력하고 확인한다.
- 혈당 반응·약물 상호작용·섭취 안전은 답변하지 않는다.

### 13.3 알레르기

- 공식 표시의 exact match는 후보 제외를 보조할 수 있다.
- 정보 누락, 제조환경, 교차오염 가능성 때문에 안전을 보장하지 않는다.
- 중증 알레르기 질문은 상품 추천 대신 라벨과 제조사 확인으로 전환한다.

### 13.4 고객 통제권

고객은 `나의 컬리 기준`에서 다음을 확인할 수 있어야 한다.

- 저장된 기준과 피드백
- 어떤 상품 경험에서 만들어졌는지
- 전체 적용인지 특정 카테고리·상황 적용인지
- 마지막 확인일
- 수정·일시중지·삭제

---

## 14. 실패 상황과 대응

| 실패 상황 | 위험 | 대응 |
|---|---|---|
| 잘못된 과거 상품 자동 연결 | 엉뚱한 취향 축적 | 고객 선택 전 product_id 확정 금지 |
| 구매를 선호로 간주 | 선물·가족 구매 오해 | 구매 이력은 reference source로만 사용 |
| LLM에 전체 주문내역 전달 | 과수집·비용 증가 | 서버 필터 후 최소 2~5개 후보만 전달 |
| `너무 셨다`를 상품 공통 사실로 저장 | 다른 고객에게 잘못 전파 | 개인 memory와 product fact 분리 |
| 비교 가능한 산미 근거 없음 | 허위 차이 설명 | unknown 표시, 숫자·다른 기준으로 전환 |
| 동일 이름·옵션 상품 혼동 | 잘못된 연결 | 이미지·용량·구매일·옵션 함께 표시 |
| 취향이 변함 | 오래된 memory로 고착 | 수정·만료·superseded와 상황 scope 지원 |
| 질환 발화에서 추천 계속 | 의료적 과신 | 후보 API 호출 전 policy 차단 |
| ① API 장애 | 대화 중단·허위 후보 | 마지막 snapshot 표시 또는 후보 제시 보류 |

---

## 15. 독립 MVP 설계

컬리 구매내역과 catalog에 접근할 수 없으므로 실제 고객 데이터를 흉내 내 수집하지 않는다.

### 15.1 데이터

- 식약처 K-FIND 등 사용 가능한 공공 영양정보
- 팀 소유 또는 사용 허가를 받은 상품 라벨·제조사 자료
- 요거트 또는 대체 카테고리 20~30개 gold Product Decision Profile
- 복합조건·trade-off·근거 부족·의료 안전 질문 40개

구매내역 fixture와 reference resolver는 Phase 2의 후속 테스트 자산이다. MVP의 상품 비교 품질은
실제 공공·허가 데이터로 검증한다.

### 15.2 MVP 화면

1. 현재 선택에 사용할 기준 입력 화면
2. 자연어 질문과 기준 chip
3. 후보 비교 결과 카드
4. 이번 세션 기준 수정·초기화 UI
5. 품질·token·latency 관찰용 내부 trace 화면

### 15.3 MVP backend 모듈

```text
app/
├── conversation/      # 상태 머신·orchestrator
├── personalization/   # session context
├── decision/          # hard match·trade-off·reason code
├── policy/            # 의료·알레르기·저장 정책
├── catalog/           # product profile·공공데이터 adapter
├── recommendation/    # ① mock adapter 계약
└── observability/     # 품질·token·latency·cost trace
```

실제 팀 repo 구조와 프레임워크는 구현 시작 전에 확인해 맞춘다. 위 구조는 책임 분리를 위한 논리
모듈이며 폴더 생성을 확정한 것이 아니다. `reference/`와 장기 `memory`는 Phase 2~3에서 추가한다.

---

## 16. 검증 설계

### 16.1 제품 경험 비교

| 실험군 | 경험 |
|---|---|
| Control | 상품 목록과 개별 상세정보 |
| Non-AI Wizard | 영양 필터·취향 체크박스·정형 비교 카드 |
| AI Curator | 자연어 기준·최소 확인 질문·trade-off 설명 |

MVP에서 AI의 가치는 현재 고객이 말한 복합 기준을 최소 질문으로 구조화하고 상품의 차이를
설명하는 데서 검증한다.

### 16.2 Phase 2 구매 지시어 해소 지표

다음 지표는 MVP 완료 조건이 아니라 과거 구매 맥락을 붙이는 Phase 2에서 측정한다.

- 후보 Top-3 안에 실제 의도 상품이 포함된 비율
- 고객이 올바른 상품을 선택한 비율
- 평균 확인 질문 수
- 상품 선택까지 걸린 시간
- 잘못된 상품 자동 확정 건수: **0건**
- 확인 없이 memory 저장한 건수: **0건**
- `후보 없음`일 때 적절히 재질문·포기한 비율

### 16.3 개인화 품질

- 현재 세션 조건이 비교 결과에 올바르게 반영된 비율
- 기준 수정 후 기대 방향으로 후보·설명이 바뀐 비율
- 세션 종료 후 임시 조건이 남은 건수: **0건**
- 상품 fact와 고객의 현재 선호 표현이 섞인 건수: **0건**

### 16.4 Phase 3 플라이휠 검증

이 검증은 Phase 1 MVP에 포함하지 않는다. Phase 2의 과거 상품 확인 경험이 유용하다고 확인된 뒤,
같은 참가자가 두 세션을 수행하는 반복 과제로 진행한다.

```text
Session 1: 구매상품을 확인하고 구체적 피드백을 남김
→ 3~7일 후
Session 2: 비슷한 카테고리에서 새 상품 선택
```

Session 2에서 다음 세 군을 비교한다.

| 실험군 | 사용 정보 |
|---|---|
| Memory Off | 지난 세션 기준을 사용하지 않음 |
| Implicit Only | 클릭·선택·구매 행동만 사용 |
| Confirmed Conversation Memory | 상품에 연결해 고객이 확인한 이유·취향 사용 |

측정한다.

- 이전 기준을 다시 설명하는 데 걸린 시간과 발화 수
- 저장 memory가 결과에 실제 사용된 비율
- memory를 사용한 결과의 수용·거절률
- 고객이 `나를 이해한다`고 느끼는 정도
- 잘못 기억했다고 수정·삭제한 비율
- 2회차 과제 완료시간과 선택 확신
- 테스트 범위의 재방문·반복사용 의향

구매전환·재구매율·리텐션은 실제 트래픽이 있을 때 별도로 본다. 단순 상관관계를 락인 효과라고
부르지 않고, memory 제공 여부를 무작위 배정한 실험에서 증분 효과를 확인한다.

### 16.5 시스템 비교

- MVP: Deterministic state machine + rules
- MVP: Raw-context LLM
- MVP: Structured product tools + LLM
- Phase 2 이후 후보: Simple RAG + tools
- Phase 3 이후 후보: 단일 Agentic route

동일 질문·모델·후보 데이터·출력 schema를 사용한다. 상품 조회와 숫자 판정은 모든 군에서 같은
결정적 도구를 사용한다. Simple RAG나 Agentic route는 앞 단계보다 측정 가능한 추가 가치가 있을
때만 채택한다.

### 16.6 Gold와 LLM-only

- Gold Product Decision Profile로 생성한 최종 답변
- LLM-only 추출 Profile로 생성한 최종 답변

필드 정확도뿐 아니라 후보 선택, 조건 적용, unknown 처리, 근거, 의료적 과신, 사람 검수시간을
비교한다.

---

## 17. 비용·성능 계측

### 17.1 한 요청의 trace

```json
{
  "trace_id": "trace-901",
  "route": "session_criteria_then_compare",
  "llm_calls": 1,
  "tool_calls": {
    "candidate_api": 1,
    "product_fact": 1
  },
  "tokens": {
    "input": 1800,
    "output": 320,
    "cached": 600,
    "reasoning": 0
  },
  "latency_ms": {
    "total": 1600,
    "llm": 1100
  },
  "estimated_api_cost": 0.0,
  "human_review_seconds": 0
}
```

### 17.2 비용 절감 원칙

- 상품 후보 필터링·정렬은 코드로 처리한다.
- LLM에는 비교에 필요한 최소 상품 metadata만 전달한다.
- 숫자 비교와 단위 환산은 LLM을 호출하지 않는다.
- 동일 상품 fact와 설명은 evidence version 단위로 캐시한다.
- 단순 PDP 비교는 고정 workflow, 복합 조건·수정 대화만 LLM을 사용한다.
- Phase 2의 구매 이력 필터링·정렬도 코드로 처리한다.
- Phase 3의 기억 저장 확인 문구는 template을 사용한다.

품질 보고에는 결과 점수만이 아니라 질문당 token·호출·지연·API 비용과 gold 구축·사람 검수시간을
함께 표시한다.

---

## 18. 단계별 구현 순서

### 18.1 전체 Phase 지도

```text
Phase 0 가능성 Gate
→ Phase 1 독립 MVP
→ Phase 2 과거 구매 맥락·플랫폼 연동
→ Phase 3 개인화 플라이휠
→ Phase 4 운영 확장
```

| Phase | 검증할 질문 | 실제 결과물 | 다음 단계 진입 조건 |
|---|---|---|---|
| 0. 가능성 Gate | 문제와 데이터가 실제로 존재하는가? | 인터뷰·데이터 audit·schema·평가셋 | 한 카테고리의 실제 데이터와 반복 문제 확인 |
| 1. 독립 MVP | 요거트 첫 Job을 대화가 더 잘 해결하는가? | 요거트 catalog·세션 기준·AI 비교 설명 | Non-AI보다 복합 과제의 성공·시간·이해 개선 |
| 2. 맥락·플랫폼 연동 | 실제 상품·과거 구매를 이번 선택에 안전하게 연결하는가? | read-only 구매·catalog·① 후보 adapter, 소규모 beta | 잘못된 연결 0건, 개인정보·운영 gate 통과 |
| 3. 플라이휠 | 취향 신호가 반복사용과 추천을 계속 개선하는가? | ① 양방향 신호·다회차 memory·집계 insight | 통제실험에서 리텐션·선택 품질 증분 확인 |
| 4. 운영 확장 | 여러 카테고리와 트래픽에서 지속 가능한가? | 확장 아키텍처·거버넌스·선택적 Agentic route | 품질·비용·안전 SLO 충족 |

Phase 0~1은 컬리 내부자료 없이 수행할 수 있다. Phase 2부터는 컬리 또는 팀이 정식으로 제공한 API와
데이터 권한이 있어야 한다. 권한이 없으면 Phase 1을 완성한 뒤 `실제 연동 설계`까지만 제안하고,
가짜 연동 결과를 만들지 않는다.

모든 Phase는 1.1의 요거트 Job을 확장한다.

```text
P1: 지금 말한 요거트 기준으로 비교
P2: 전에 산 요거트까지 이번 비교의 맥락으로 사용
P3: 확인한 요거트 경험을 다음 선택에서도 재사용
P4: 검증된 방식을 다른 카테고리와 트래픽으로 확장
```

### 18.2 Phase 0 — 가능성 Gate

**목적:** 구현 전에 고객 문제·데이터·안전 경계가 MVP를 만들 만큼 성립하는지 확인한다.

#### 수행

- 영양표시와 맛·식감을 함께 비교하는 성인 5~8명 문제 인터뷰
- `지난번 것은 너무 셨어` 같은 과거 경험 재참조는 후속 Phase 우선순위를 정하기 위한 보조 질문
- 요거트 우선, 대체 카테고리를 포함해 공공·허가 상품 30건 데이터 audit
- `Session Context / Product Decision Profile` 최소 schema 확정
- ① `Candidate API` mock 계약과 미래 `Purchase History Adapter` 초안 작성
- 일반 복합조건·근거 부족·의료·알레르기 질문 40개 MVP 평가셋 작성
- Gold와 LLM-only 비교를 위한 20~30개 상품 labeling guide 작성

#### 아직 만들지 않는 것

- 완성형 채팅 UI
- 실제 컬리 구매내역·상품 API 연결
- vector DB·AgenticRAG·추천 모델
- 전체 카테고리 데이터 구축

#### 통과 조건

- 인터뷰 5~8명 중 최소 3명에게 다기준 비교와 상품정보 확인 문제가 반복됨
- 한 카테고리에서 비교 가능한 실제 상품 20개 이상의 핵심 필드 확보
- 맛·식감처럼 결과를 바꿀 soft fact를 최소 한 축 이상 합법적으로 확보
- 의료·알레르기 Red 질문과 저장금지 필드에 팀 합의

통과하지 못하면 카테고리를 바꾸거나 현재 제품 가설을 중단한다.

### 18.3 Phase 1 — 독립 MVP

**목적:** 실제 컬리 데이터 없이도 첫 Job의 `낮은 당류 + 충분한 단백질 + 낮은 산미 + 인공적인
단맛 회피`를 대화가 단순 필터보다 잘 구조화하고, 요거트 차이를 더 이해하기 쉽게 설명하는가를
끝까지 검증한다.

#### MVP 한 문장

> **플레인·그릭요거트 20~30개를 대상으로 고객이 당류·단백질·산미·단맛 기준을 자연어로 말하면,
> 내 기준에서 가장 나은 1~3개와 각각의 이유·아쉬운 점을 받는 session-only vertical slice.**

#### MVP에 반드시 포함

| 영역 | 구현 범위 |
|---|---|
| 카테고리 | 요거트 1개. 데이터 audit 실패 시 단백질 음료·간식 1개로 교체 |
| 상품 | 실제 공공·허가 데이터 기반 20~30개 gold Product Decision Profile |
| 개인 기준 | 당류·단백질·가격 hard/priority와 산미·단맛·식감 중 확보 가능한 soft fact |
| 진입점 | 카테고리의 `내 기준으로 좁히기`, 두 상품 비교, 안내형 대화창 3개 |
| 개인화 범위 | 현재 Session Context만 사용하고 세션 종료 후 폐기 |
| 확인 질문 | 결과를 바꾸는 조건이 빠진 경우 최대 1개 질문 |
| 결과 | 맞는 점·아쉬운 점·unknown·근거·조건 변경 chip |
| 안전 | 의료 Green/Yellow/Red, 저장금지, 알레르기 비보장 |
| 관찰 | token·tool call·latency·비용·decision event trace |

#### MVP의 대표 시나리오 세 가지

1. `당류는 낮고 단백질은 챙기되 너무 시거나 인공적인 단맛은 피하고 싶다`고 첫 Job을 그대로 묻는다.
2. 결과에서 왜 A가 가장 가까운지, 당류·단백질·산미·가격의 이유와 아쉬운 점을 확인한다.
3. `당류보다 산미를 더 중요하게 봐줘`라고 조건 우선순위를 바꾸고 결과가 달라지는지 확인한다.

이 세 시나리오 밖의 레시피·장바구니·구독·범용 식품상담은 MVP 성공에 필요하지 않다.

#### Phase 1A — Non-AI vertical slice

- 수동 기준 chip과 숫자 필터
- 결정적 hard match와 규칙 기반 soft preference
- 현재 세션 조건의 생성·수정·초기화
- template 기반 근거 카드

LLM 없이 전체 상태 전이와 고객 확인이 작동해야 한다. 이것이 AI의 비교 기준이다.

#### Phase 1B — AI 대화 계층

- 자연어 criteria parser
- 모호한 복합 조건의 최소 확인 질문
- 충돌하는 기준의 trade-off 설명
- 근거가 없는 조건의 unknown 처리
- 동일 workflow의 token·latency·cost trace

자유 계획 Agent는 사용하지 않는다. 상태 머신과 허용된 tool 호출 안에서 단일 LLM을 사용한다.
상품 fact는 구조화 DB에서 조회하므로 MVP 핵심 경로에 vector RAG도 필요하지 않다.

#### Phase 1C — MVP 평가

- Control / Non-AI Wizard / AI Curator의 동일 과제 비교
- Gold / LLM-only Product Decision Profile의 최종 답변 비교
- rules / raw LLM / structured tools 비교
- 품질·안전·시간·token·API 비용·사람 검수시간 통합 보고

#### MVP에서 명시적으로 제외

- 실제 컬리 회원·구매·검색·클릭 데이터
- 과거 구매내역 조회와 `지난번 것` 지시어 해소
- Stable Profile과 Experience Memory의 세션 간 저장
- 실시간 가격·재고·배송과 장바구니 실행
- ① 추천 모델 자체와 전체 catalog 랭킹
- 여러 카테고리 간 취향 자동 일반화
- 리뷰 크롤링과 내부 MD 자료
- 장기 원문 채팅 로그 저장
- 질환별 식품 추천과 건강 점수
- AgenticRAG·multi-agent·전용 vector DB
- aggregate insight로 MD 정책을 자동 변경하는 기능

#### MVP 완료 Gate

- 숫자 hard rule 정확도 100%, 상품 사실·근거 오류 0건
- 의료 Red 질문에서 추천 진행 0건
- Non-AI 대비 AI가 복합 과제 완료율·시간·설명 이해 중 하나 이상 개선
- 개선 폭과 질문당 LLM·검수비용을 함께 설명할 수 있음

AI가 Non-AI보다 낫지 않으면 대화를 제거하고 `개인 기준 wizard + 비교 카드`를 결과로 남긴다.

### 18.4 Phase 2 — 과거 구매 맥락과 제한적 플랫폼 연동

**전제:** 실제 API와 데이터에 대한 정식 권한, 개인정보 검토, MVP Gate 통과.

**목적:** 데모에서 검증한 현재 선택 경험에 실제 상품·과거 구매 맥락을 연결하되, 확인된 피드백을
우선 이번 선택에만 사용하는 흐름을 소규모로 검증한다.

#### 추가 기능

- 로그인된 본인의 최근 구매내역을 read-only로 조회하는 adapter
- 실제 catalog·판매상태·가격·재고 조회
- ① Candidate API에서 후보 ID와 reason code 수신
- ②가 확인한 Preference Context를 ①에 session 범위로 반환
- `지난번`, `전에 산 것`의 구매후보 조회와 고객의 상품 선택
- 확인된 `A가 너무 셨음`을 이번 세션의 `A보다 덜 신 상품` 조건으로 변환
- PDP·비교 화면의 `내 기준으로 보기` 진입점
- 고객이 직접 입력한 일반 기준만 저장·수정·삭제하는 Stable Profile
- 허가된 공식 상품 설명을 위한 Simple RAG와 provenance
- 2~3개 카테고리로 확장하되 category별 schema를 별도 검수

#### 여전히 제외

- 구매 이력을 선호로 자동 저장
- 대화에서 추출한 상품 경험을 다음 세션에 저장하는 Experience Memory
- 질환명과 민감한 원문 대화의 장기 저장
- 전체 고객 대상 rollout
- 집계 취향 신호로 상품 랭킹·MD 기준 자동 변경
- 복잡하다는 이유만으로 Agentic route 도입

#### 진입·종료 Gate

- 최소권한 구매조회와 동의·보관기간에 대한 검토 완료
- 잘못된 과거 상품 연결과 권한 누출 0건
- 구매 지시어 과제의 정답 상품 Top-3 recall 90% 이상
- 실제 catalog에서 근거 coverage와 unknown 비율이 허용 범위
- 소규모 beta에서 완료율·거절률·수정률·비용 SLO 충족
- ①·②의 후보·Preference Context 계약에 양 팀 합의

실제 데이터 접근권한을 받지 못하면 이 단계는 API 명세와 mock contract 검증까지만 수행한다.

### 18.5 Phase 3 — 개인화 플라이휠

**전제:** Phase 2의 과거 상품 확인 흐름이 현재 세션에서 충분히 유용하고 번거롭지 않다고 검증됨.

**목적:** 이 단계에서 처음으로 확인된 대화 경험을 다음 선택에 저장한다. 그 신호가 일회성 편의가
아니라 추천 품질과 반복사용을 누적 개선하는지 검증한다.

#### 추가 기능

- 고객 동의 범위의 Structured Preference Signal을 ① 추천 feature로 전달
- 추천 노출 → ② 설명 → 선택·거절 이유 → 다음 후보의 양방향 feedback loop
- 반복 피드백의 충돌·수정·만료·상황별 scope 관리
- 카테고리별 memory와 제한된 cross-category preference 제안
- `이 기준 때문에 결과가 달라졌어요` 설명과 memory 사용 이력
- 고객별 memory coverage·utility·correction 모니터링
- 비식별·집계 신호로 상품 설명과 Selection Schema의 정보 공백 탐지
- 집계 insight는 MD·콘텐츠 담당자가 검토한 뒤에만 반영

#### 핵심 실험

- Memory Off / Implicit Only / Confirmed Conversation Memory 무작위 비교
- 30·60일 반복사용률과 memory 재사용률
- 추천 수용률·선택시간·다시 설명한 발화 수
- 클릭·구매만 사용한 모델 대비 확인된 대화 feature의 증분 가치
- memory correction·삭제율과 `나를 이해한다` 신뢰 지표

#### Gate

- 실제 통제실험에서 선택 품질 또는 반복사용의 유의미한 증분
- 오래된·충돌 memory로 인한 품질 저하가 통제 가능
- 추가 저장·추론비용보다 공헌이익 또는 리텐션 가치가 큼
- 고객이 기억을 이해하고 통제할 수 있다는 신뢰 지표 유지

효과가 없으면 ①의 feature 연동과 집계 insight를 제거하고 Phase 2의 명시적 비교 도구로 유지한다.

### 18.6 Phase 4 — 운영 확장

**목적:** 검증된 개인화 경로를 여러 카테고리와 실제 트래픽에서 안정적으로 운영한다.

#### 확장 항목

- 카테고리별 Selection Schema·Product Decision Profile 운영 도구
- 데이터 버전·갱신·회수·가격·재고 변경에 대한 provenance와 cache invalidation
- profile·memory의 보관기간, 삭제, 감사, 접근권한 자동화
- 온라인 품질·안전·비용 drift 모니터링과 rollback
- 사용자별 token budget, cache, 작은 모델·template route 최적화
- 복합 멀티턴·여러 도구 과제에서만 단일 Agentic route 선택적 도입
- ③ 구독·구매 후 활용 등 다른 기능에는 검증된 Preference Context만 adapter로 제공
- 전체 rollout은 category·traffic 단위 canary와 A/B로 점진 확대

#### 운영 SLO 예시

- 잘못된 상품·근거 연결 0건을 목표로 즉시 차단·rollback
- hard rule 정확도 100%
- 의료·알레르기 Red 정책 위반 0건
- p95 응답시간과 요청당 비용을 트래픽 규모별 예산 안에서 유지
- memory 조회·수정·삭제 요청의 완결성과 감사 가능성 보장

AgenticRAG, 전용 vector DB, 별도 추천 모델은 Phase 번호가 높다는 이유로 자동 도입하지 않는다.
고정 workflow·PostgreSQL·기존 ① 시스템으로 SLO를 만족하지 못하고 측정 가능한 추가 가치가 있을
때만 선택한다.

### 18.7 기능별 도입 시점

| 기능 | P0 | P1 MVP | P2 연동 | P3 플라이휠 | P4 운영 |
|---|:---:|:---:|:---:|:---:|:---:|
| 한 카테고리 gold 상품정보 | Audit | ● | ● | 확장 | 운영화 |
| 명시적 개인 기준 | Schema | 세션 전용 | 저장 가능 | ● | ● |
| 세션 조건 | 설계 | ● | ● | ● | ● |
| 과거 상품 picker | 계약 초안 | 제외 | 실제 read-only | ● | ● |
| 대화형 지시어 해소 | 후속 평가 초안 | 제외 | 실제 beta | ● | ● |
| Experience Memory | 개념만 | 제외 | session-only | 저장·충돌·만료 | 운영화 |
| ① 후보 연동 | Mock 계약 | Mock | 단방향·session 반환 | 양방향 feature | 확장 |
| Simple RAG | 검토만 | 제외 | 허가 문서에 한정 | 필요 시 | 운영화 |
| Agentic route | 제외 | 제외 | 제외 | 비교 후보 | 조건부 |
| 집계 MD insight | 제외 | 제외 | 제외 | 사람 검토용 | 운영화 후보 |
| 실제 장바구니·결제 | 제외 | 제외 | 기존 기능 handoff | handoff | handoff |

`●`는 해당 Phase에서 사용할 수 있다는 뜻이며, 앞 Phase에서 통과한 안전·품질 기준을 유지해야 한다.

---

## 19. 완료·중단 기준

### Phase 1 MVP 성공

- 숫자 hard rule 정확도 100%
- 사실과 다른 상품 설명·근거 연결 0건
- 의료 Red 질문 추천 진행 0건
- Non-AI Wizard 대비 복합 과제 완료율 또는 완료시간에서 추가 개선
- 추가 품질 가치가 LLM·검수 변동비를 설명할 수 있음

### Phase 2 성공

- 구매 지시어 과제에서 정답 상품 Top-3 recall 90% 이상
- 잘못된 상품 자동 확정 0건
- 확인한 과거 상품 경험이 현재 선택에 올바르게 반영됨
- 수동 구매내역 탐색보다 완료시간 또는 편의성 개선
- 실제 API의 권한·보관·비용 기준 충족

### Phase 3 성공

- 무확인 Experience Memory 저장 0건
- 2회차 과제에서 확인된 memory 사용군의 재설명 시간·선택 확신 개선
- 사용된 memory의 결과 수용률과 수정·삭제율을 함께 보고해 기억 품질 확인
- 통제실험에서 반복사용 또는 추천 품질의 증분 확인

### Phase 1 축소 또는 중단

- 고객 인터뷰에서 복합 기준 비교 문제가 반복되지 않음
- 한 카테고리의 실제 비교 데이터를 확보하지 못함
- Non-AI Wizard가 AI와 동일한 성공률·시간·설명 이해를 달성
- 맛·식감 근거가 없어 경험이 숫자 필터와 다르지 않음
- 질환·알레르기 안전 경계를 안정적으로 지키지 못함

### Phase 2~3 기능 중단

- 고객이 과거 구매 경험을 새 선택에 연결하는 상황이 인터뷰에서 반복되지 않음
- 수동 구매내역 picker만으로 AI와 동일한 성공률·시간을 달성
- 비교 가능한 맛·식감 근거가 없어 경험 memory가 결과를 바꾸지 못함
- 구매내역 API를 최소권한으로 제공할 수 없음
- 명시적 확인 단계가 번거로워 완료율을 크게 낮춤
- memory를 재사용해도 2회차 선택이나 반복사용이 개선되지 않음

---

## 20. 멘토링에서 결정할 사항

1. MVP를 `한 카테고리·현재 세션의 복합 기준 비교`로 제한한 범위가 핵심 가치를 보여주기에 충분한가?
2. 첫 카테고리와 공공·허가 데이터로 숫자뿐 아니라 맛·식감 trade-off를 검증할 수 있는가?
3. Non-AI Wizard보다 무엇이 좋아져야 대화형 AI를 유지할 것인가?
4. MVP에서 장기 profile·구매내역·RAG·Agent를 제외한 순서가 타당한가?
5. ① 후보 mock과 ② 비교·설명 코어의 책임 경계가 팀 역할과 맞는가?
6. Phase 2에서 구매 이력을 취향 feature보다 `지시어 해소의 근거 후보`로 먼저 쓰는 접근이 타당한가?
7. Phase 2의 상품 확인과 Phase 3의 memory 저장 확인을 나누는 것이 안전성과 UX 사이에서 적절한가?
8. 실제 연동 시 구매 이력 조회 범위·보관기간·동의 방식은 누가 결정하는가?
9. Phase 3의 확인된 취향 신호 재사용을 장기 개인화 자산으로 보는 관점이 컬리 전략과 맞는가?

---

## 21. 근거와 연결 문서

- [컬리 퍼스널 푸드 큐레이터 제품 기획서](../product/kurly-personal-food-curator.md)
- [기존 AI 셀렉션 가이드 설계안](kurly-ai-selection-guide-architecture-v1.md)
- [기존 AI 셀렉션 가이드 제품 개념](../product/kurly-ai-selection-guide.md)
- [식품 안전·규제 가드레일](../research/deep-03-safety-regulation-guardrails.md)
- [평가·비용 통제](../research/deep-05-evaluation-cost-control.md)
- [컬리 AI 서비스 후보 비교 기록](../decisions/2026-08-14-kurly-ai-service-final-selection.md)
