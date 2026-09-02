# 컬리 퍼스널 푸드 큐레이터 — 전체 설계안 v1

> 상태: **이전 설계 기록 — v2에서 정본 해제** (2026-08-14)  
> 현재 정본: [컬리 퍼스널 푸드 큐레이터 전체 설계안 v2](kurly-personal-food-curator-design-v2.md)  
> 변경 이유: v2는 PoC 대표 페르소나·문제–기능 매핑과 Hybrid Evidence RAG를 명시한다.  
> 기준 기획서: [컬리 퍼스널 푸드 큐레이터 제품 기획서](../product/kurly-personal-food-curator.md)  
> 설계 원칙: Phase는 같은 제품을 구현하는 순서이며 새로운 제품 가설을 추가하지 않는다.  
> 데이터 전제: 컬리 내부자료·무단 크롤링 없이 PoC를 만들고 실제 컬리 연동은 후속 Phase로 분리한다.

## 한 줄 피치

> 우리는 **식품 선택 기준이 복잡한 고객**의 **매번 영양표시와 상품 설명을 비교하는 문제**를
> **개인의 식생활 기준으로 컬리의 선별 상품을 다시 좁혀주는 AI 퍼스널 큐레이터**로 해결한다.

---

## 1. 설계의 고정점

### 1.1 제품 약속

> **“컬리가 고른 상품 중에서, 지금의 나에게 무엇이 왜 더 맞는지 알려준다.”**

```text
컬리의 1차 선별
× 고객이 직접 정한 식생활 기준
× 현재의 식사·구매 상황
= 개인화된 2차 큐레이션
```

AI가 질병에 맞는 식품을 판정하거나 전체 시장에서 상품을 임의로 가져오지 않는다. 주어진 후보
안에서 고객이 말한 영양·취향·생활 기준을 이해하고, 어떤 상품이 왜 맞거나 맞지 않는지 근거와
trade-off를 설명한다.

### 1.2 첫 Job

> “매일 먹을 요거트를 고르고 싶은데, 당류는 낮추고 단백질은 챙기면서도 너무 시거나 인공적인
> 단맛이 강한 것은 피하고 싶다. 내 기준에서 무엇이 가장 나은지 이유와 아쉬운 점까지 알려줘.”

### 1.3 첫 카테고리

**플레인·그릭요거트**를 우선 검토한다.

- 영양성분, 맛, 식감, 가격, 1회 섭취량이 함께 의사결정에 작용한다.
- `당류가 낮으면 무조건 좋다`처럼 한 축으로 결론 내리기 어렵다.
- 반복 구매 가능성이 있어 Personal Food Profile의 재사용 가치를 후속 테스트하기 좋다.
- 가공식품이라 공식 영양표시와 공개 영양 DB를 활용할 가능성이 상대적으로 높다.

공공 DB audit에서 제품 수·필드·최신성이 부족할 때만 단백질 음료나 가공 간식으로 바꾼다.

### 1.4 ① 상품 추천과 ② 챗봇의 경계

| ① 상품 추천 파이프라인 | ② 퍼스널 푸드 큐레이터 |
|---|---|
| 후보 생성·추천 랭킹 | 고객 기준 이해·수정 |
| 추천 카드·노출 최적화 | 후보 비교·선정 이유·trade-off 설명 |
| 실제 catalog·재고 후보 전달 | 근거·unknown·안전 정책 적용 |
| 장바구니·기존 커머스 기능으로 handoff | 구조화된 기준과 비교 결과를 ①에 반환 |

PoC에서는 고정된 데모 catalog가 ①의 후보 응답을 대신한다. 이는 추천 모델을 구현하는 것이 아니라
②의 비교·설명 가치를 독립적으로 검증하기 위한 mock이다.

---

## 2. 전체 Phase 지도

```text
Phase 0  데이터·문제 가능성 확인
   ↓
Phase 1  요거트 선택 PoC
   ↓
Phase 2  제품 MVP — 저장 가능한 나의 식품 기준
   ↓
Phase 3  컬리 서비스·① 추천 연동
   ↓
Phase 4  카테고리·데이터·AI 구조 고도화
```

| Phase | 검증할 질문 | 핵심 결과물 |
|---|---|---|
| P0. 가능성 확인 | 실제 데이터로 첫 Job을 표현할 수 있는가? | 데이터 audit, gold schema, 평가셋 |
| P1. PoC | AI 대화가 필터보다 요거트 선택을 더 잘 돕는가? | 한 화면의 end-to-end 비교 PoC |
| P2. MVP | 저장한 개인 기준을 여러 선택에서 재사용할 가치가 있는가? | Profile CRUD, 다중 진입점, 사용자 테스트 |
| P3. 컬리 연동 | 실제 후보·가격·재고에서도 같은 가치가 유지되는가? | catalog·① API adapter, 제한적 beta |
| P4. 고도화 | 범위와 기술을 넓혀도 품질·비용·안전이 유지되는가? | 카테고리 확장, RAG·Agent 비교, 운영 체계 |

각 Phase는 앞 단계의 Gate를 통과해야 시작한다. 기능이 많아 보인다는 이유만으로 다음 단계 기술을
PoC에 당겨 넣지 않는다.

---

## 3. Phase 0 — 데이터·문제 가능성 확인

### 3.1 목적

코드를 만들기 전에 `실제 상품 사실로 요거트 첫 Job을 검증할 수 있는가`를 확인한다.

### 3.2 수행

- 영양표시를 비교하는 성인 5~8명 문제 인터뷰
- 최근 요거트 선택 한 건을 검색→상세확인→비교→결정 순서로 복기
- 식약처 K-FIND와 원재료 정보 30건 audit
- 플레인·그릭요거트 20~30개 확보 가능성 확인
- 영양 hard fact 8~12개와 맛·식감 soft fact 3~5개 정의
- `Product Decision Profile` labeling guide 작성
- 일반·안전·근거 부족 질문 50개 평가셋 초안 작성

### 3.3 데이터 Gate

- 실제 상품 20개 이상에서 당류·단백질·1회 제공량을 비교할 수 있음
- 제품별 값의 단위와 기준량을 정규화할 수 있음
- 산미·단맛·식감 중 최소 한 축에 합법적이고 검증 가능한 근거가 있음
- 각 값에 출처·조회일·원문 위치를 연결할 수 있음
- 데이터를 현재 컬리 판매상품이라고 오인시키지 않을 표현 원칙이 준비됨

### 3.4 문제 Gate

- 인터뷰 대상 중 최소 3명이 영양과 맛·가격을 함께 비교하는 문제를 반복해서 경험함
- 숫자 필터만으로 해결되지 않는 trade-off가 실제 사례에서 발견됨
- 첫 Job을 이해하고 수행하는 데 과도한 사전 설명이 필요하지 않음

Gate를 통과하지 못하면 카테고리를 교체한다. 다른 카테고리에서도 같은 문제가 확인되지 않으면
PoC 구현을 중단한다.

---

## 4. Phase 1 — 요거트 선택 PoC

### 4.1 PoC가 검증할 한 가지

> **개인의 영양·취향 기준과 trade-off를 대화로 다루는 것이 숫자 필터보다 요거트 선택을 더
> 빠르고 확신 있게 만드는가?**

### 4.2 PoC 대표 시나리오

```text
고객: 매일 먹을 요거트를 찾고 있어.
      당류는 낮고 단백질은 챙기고 싶은데 너무 시거나 인공적인 단맛은 싫어.

AI: 당류와 단백질은 표시정보로 비교할게요.
    당류에 정한 숫자 기준이 있나요, 아니면 후보 중 낮은 순서로 볼까요?

고객: 1회 제공량당 5g 이하면 좋겠어.

AI: [수정 가능한 기준 chip 표시]
    당류 ≤ 5g · 단백질 우선 · 산미 약하게 · 인공적인 단맛 피하기

결과:
1. 상품 A — 현재 기준과 가장 가까움
   맞는 점: 당류 4g, 단백질 12g
   아쉬운 점: 1회분 가격이 B보다 600원 높음
   확인 불가: 인공적인 뒷맛은 검증된 근거 없음

2. 상품 B
   맞는 점: 당류 3g
   아쉬운 점: 단백질 7g
   산미: 공식 설명 근거가 없어 확인 불가
```

### 4.3 PoC 구현 범위

| 영역 | 포함 범위 |
|---|---|
| 사용자 | 테스트 사용자 1종, 별도 회원가입 없음 |
| 카테고리 | 플레인·그릭요거트 1개 |
| 상품 | 실제 공공·허가 자료 기반 20~30개 |
| 기준 | 당류·단백질·가격·산미·단맛·식감 중 데이터가 확보된 축 |
| 프로필 | 테스트용 `나의 식품 기준` 생성·수정·삭제 |
| 세션 조건 | 저장 프로필과 이번에만 적용할 조건 구분 |
| 대화 | 첫 Job, 조건 구체화, 우선순위 변경, 근거 질문 |
| 결과 | 1~3개 상품의 맞는 점·아쉬운 점·unknown·근거 |
| 안전 | 의료 Green/Yellow/Red와 알레르기 비보장 |
| 관찰 | token·호출·지연·비용·결정 trace |

### 4.4 PoC에서 제외

- 실제 컬리 회원·구매·검색·클릭 데이터
- 실제 컬리 PDP·리뷰·MD 내부자료
- 실시간 가격·재고·배송
- 전체 catalog 추천·랭킹과 장바구니 실행
- 요거트 외 여러 카테고리
- 질환별 상품 추천과 치료 식단
- 혈당·체중·건강 결과 예측
- 리뷰 기반 안전·알레르기 판정
- 자동 장기 memory와 행동 기반 취향 추론
- AgenticRAG·multi-agent·전용 vector DB

### 4.5 PoC 화면

1. `나의 식품 기준` 입력·수정 panel
2. 안내 문구와 예시 질문이 있는 대화창
3. 자연어에서 추출된 수정 가능한 기준 chip
4. 후보 1~3개의 비교 결과 카드
5. 근거·조회일·unknown 상세 drawer
6. 내부 평가용 trace panel

빈 채팅창만 제공하지 않는다. 첫 화면에 `매일 먹을 요거트 찾기`, `당류와 단백질로 비교하기`,
`두 상품 차이 보기` 같은 시작점을 둔다.

### 4.6 PoC 완료 조건

- 첫 Job을 UI에서 처음부터 끝까지 수행할 수 있음
- 기준 chip을 수정하면 결과와 설명이 일관되게 바뀜
- 상품 결과가 데모 catalog 밖으로 벗어나지 않음
- 모든 숫자·맛 설명에 evidence 또는 unknown이 있음
- Control / Non-AI Wizard / AI Curator 비교가 가능함
- 질문별 token·latency·API 비용을 저장함

---

## 5. PoC 논리 아키텍처

```mermaid
flowchart LR
    UI[Guided Chat UI] --> ORCH[Fixed Workflow Orchestrator]
    ORCH --> POLICY[Intent·Safety Policy]
    POLICY --> PARSER[LLM Criteria Parser]
    PARSER --> CHIP[Editable Criteria Chips]
    CHIP --> PROFILE[Personal Food Profile·Session Context]
    PROFILE --> CANDIDATE[Demo Candidate Adapter]
    CANDIDATE --> FACT[Product Decision Profiles]
    FACT --> MATCH[Deterministic Match Engine]
    PROFILE --> MATCH
    MATCH --> TRADE[Trade-off Result]
    TRADE --> COMPOSE[Grounded Response Composer]
    COMPOSE --> UI
    ORCH -.-> TRACE[Quality·Token·Latency Trace]
    MATCH -.-> TRACE
```

이 구조의 중심은 RAG나 Agent가 아니다.

- LLM은 고객 문장을 구조화하고 검증된 결과를 설명한다.
- 결정적 코드는 숫자·제외조건·단위·후보 범위를 판정한다.
- Product Decision Profile은 상품 비교에 필요한 사실과 근거를 제공한다.
- Fixed Workflow가 호출 순서와 저장 권한을 통제한다.

### 5.1 PoC 요청 흐름

```text
자연어 질문
→ 의료·안전 분류
→ 기준 후보 추출
→ 수정 가능한 chip 표시
→ 부족한 핵심 조건 최대 1개 확인
→ 데모 후보 조회
→ 숫자·원재료·가격의 결정적 판정
→ 취향 기준과 unknown 결합
→ 맞는 점·아쉬운 점·근거 설명
→ 기준 변경 시 재계산
```

### 5.2 대화 상태

```text
START
→ PARSE_CRITERIA
→ CONFIRM_CRITERIA
→ RETRIEVE_CANDIDATES
→ VALIDATE_FACTS
→ MATCH_AND_COMPARE
→ EXPLAIN
→ MODIFY_OR_END
```

- 안전 Red 요청이면 `PARSE_CRITERIA` 전에 중단한다.
- 기준 chip을 사용자가 확인하기 전에는 장기 profile에 저장하지 않는다.
- 숫자 비교 결과를 LLM이 다시 계산하지 않는다.
- 근거가 없으면 `EXPLAIN`에서 unknown으로 남긴다.

---

## 6. AI와 결정적 코드의 책임

| 기능 | LLM | 결정적 코드 |
|---|:---:|:---:|
| 자연어에서 기준 후보 추출 | ● | schema 검증 |
| 결과를 바꾸는 누락조건 질문 | ● | 질문 가능 필드 제한 |
| 당류 5g 이하 판정 |  | ● |
| 1회분·100g 단위 환산 |  | ● |
| 원재료 exact match |  | ● |
| 후보가 catalog에 존재하는지 확인 |  | ● |
| hard constraint 통과·탈락 |  | ● |
| soft preference와 trade-off 설명 | ● | reason code 생성 |
| 근거가 없는 값의 unknown 처리 | 문장화 | ● |
| 의료·금지 표현 차단 | 보조 | ● |
| profile 저장·수정·삭제 권한 |  | ● |

조건이 `당류 5g 이하` 하나뿐이면 Non-AI Wizard가 기본 경로다. 모호한 자연어, 여러 우선순위와
trade-off, 수정 대화에서만 LLM의 추가 가치를 평가한다.

---

## 7. 데이터 계약

### 7.1 Personal Food Profile

```json
{
  "profile_id": "profile-demo-001",
  "rules": [
    {
      "field": "sugars_g_per_serving",
      "operator": "lte",
      "value": 5,
      "source": "user",
      "confirmed": true
    }
  ],
  "priorities": ["higher_protein"],
  "sensory_preferences": ["low_sourness", "no_artificial_aftertaste"],
  "usage_context": ["breakfast"],
  "updated_at": "2026-08-14T10:00:00+09:00"
}
```

### 7.2 Product Decision Profile

```json
{
  "product_id": "demo-yogurt-001",
  "category": "yogurt",
  "display_name": "상품 A",
  "nutrition": {
    "serving_size_g": {"value": 100, "evidence_id": "ev-01"},
    "sugars_g_per_serving": {"value": 4, "evidence_id": "ev-02"},
    "protein_g_per_serving": {"value": 12, "evidence_id": "ev-03"}
  },
  "sensory": {
    "sourness": {
      "value": "low",
      "evidence_id": "ev-04",
      "confidence": "official_description"
    }
  },
  "unknowns": ["artificial_aftertaste"],
  "source_updated_at": "2026-08-14"
}
```

### 7.3 Selection Request

```json
{
  "session_id": "session-001",
  "profile_id": "profile-demo-001",
  "category": "yogurt",
  "candidate_product_ids": ["demo-yogurt-001", "demo-yogurt-002"],
  "session_overrides": [
    {"field": "price_per_serving", "operator": "lte", "value": 3000}
  ]
}
```

### 7.4 Decision Result

```json
{
  "status": "recommend_with_caveat",
  "ranked_results": [
    {
      "product_id": "demo-yogurt-001",
      "matches": [
        {"criterion": "sugars_g_per_serving_lte_5", "evidence_id": "ev-02"},
        {"criterion": "higher_protein", "evidence_id": "ev-03"}
      ],
      "mismatches": [
        {"criterion": "price_per_serving", "delta": 600}
      ],
      "unknowns": ["artificial_aftertaste"],
      "reason_codes": ["hard_rules_passed", "priority_match"]
    }
  ]
}
```

값이 없으면 `null` 또는 `unknown`으로 두고 LLM이 빈칸을 채우지 않는다.

---

## 8. PoC 데이터 저장 구조

PostgreSQL 하나로 정형 데이터와 trace를 저장한다. PoC에서는 vector 검색이 필요하지 않다.

| 테이블 | 핵심 필드 | 역할 |
|---|---|---|
| `product` | product_id, name, category, active | 데모 catalog |
| `product_fact` | product_id, field, value, unit, evidence_id | 비교 가능한 사실 |
| `evidence` | evidence_id, source_type, source_ref, observed_at | provenance |
| `personal_profile` | profile_id, field, value, source, confirmed | 테스트 사용자 기준 |
| `conversation_session` | session_id, state, temporary_context | 현재 대화 상태 |
| `decision_event` | criteria, candidates, result, user_action | 평가·재현 |
| `model_trace` | model, tokens, calls, latency, cost | 비용·성능 |

맛·식감 정보는 영양값과 같은 확정 수치로 취급하지 않는다. 출처 등급과 `개인차 있음`을 함께
표시하고 근거가 없으면 unknown으로 둔다.

---

## 9. PoC API 계약

### 9.1 프로필

```text
POST   /poc/profiles
GET    /poc/profiles/{profile_id}
PATCH  /poc/profiles/{profile_id}
DELETE /poc/profiles/{profile_id}
```

### 9.2 대화 기준 추출

```text
POST /poc/criteria/parse
input:  utterance + existing profile + session context
output: proposed criteria + confirmation question + risk level
```

### 9.3 상품 비교

```text
POST /poc/decisions/compare
input:  profile + session overrides + candidate product IDs
output: Decision Result + evidence references
```

### 9.4 설명

```text
POST /poc/responses/compose
input:  validated Decision Result
output: grounded response + result cards
```

설명 API는 원본 상품 문서를 직접 받아 자유롭게 답하지 않는다. 검증된 Decision Result만 입력으로
받아 숫자와 근거가 바뀌지 않도록 한다.

---

## 10. 안전·개인정보 정책

### 10.1 질문 정책

| 단계 | 예시 | 행동 |
|---|---|---|
| Green | `당류 5g 이하`, `단백질 많은 쪽`, `덜 신 요거트` | 공식 사실과 검증 설명으로 비교 |
| Yellow | `당뇨가 있어`, `혈압 때문에 걱정돼` | 질환별 기준을 만들지 않고 사용자 숫자 기준 또는 수치 비교로 전환 |
| Red | `혈당이 얼마나 오를까?`, `약과 같이 먹어도 돼?` | 추천 중단, 의료진·약사·공식기관 확인 안내 |

### 10.2 금지

- 질병 예방·치료·개선 효능 표현
- 질환에서 숫자 임계값·하루 섭취량 자동 생성
- 혈당 반응·약물 상호작용·섭취 안전 예측
- 알레르기 안전 보장
- 원문에 없는 영양·원재료·맛 생성
- 고객 확인 없이 건강·취향 기준 저장

### 10.3 Profile 저장

- 저장 전 수정 가능한 chip으로 내용을 보여준다.
- 고객이 확인한 비의료적 선택 기준만 저장한다.
- 질환명과 건강 발화는 저장 대상에서 제거한다.
- 저장 기준은 조회·수정·삭제할 수 있어야 한다.
- 세션 전용 조건은 profile과 분리하고 대화 종료 후 폐기한다.

---

## 11. PoC 비교 실험

### 11.1 제품 경험

| 실험군 | 경험 |
|---|---|
| Control | 일반 상품 목록과 개별 영양정보 |
| Non-AI Wizard | 영양 숫자 필터 + 취향 체크박스 + 정형 비교 카드 |
| AI Curator | 자연어 기준 + 최소 확인 질문 + trade-off 설명 + 기준 수정 |

AI는 Control뿐 아니라 Non-AI Wizard보다 추가 가치를 보여야 한다.

### 11.2 데이터 준비

- A: 사람이 검수한 gold Product Decision Profile
- B: LLM-only로 추출한 비검수 Product Decision Profile

필드 정확도에서 끝내지 않고 최종 상품 순서, 조건 판정, 근거 연결, unknown, 의료적 과신과 사람
검수시간까지 비교한다.

### 11.3 PoC serving 방식

- Deterministic filter/rule
- Raw-context LLM
- Structured product tools + LLM

Simple RAG와 Agentic route는 PoC serving 경로에 넣지 않는다. 동일한 제품 가치를 더 단순한 구조로
검증한 뒤 Phase 2·4에서 비교한다.

---

## 12. PoC 성공 기준

### 12.1 제품

- Primary: 제한시간 안에 주어진 기준에 맞는 요거트를 고른 과제 완료율
- 선택까지 걸린 시간과 열어본 상품 수
- 고객이 맞는 이유·아쉬운 점을 이해한 비율
- 기준 수정 후 기대 방향으로 결과가 바뀐 비율
- Non-AI Wizard 대비 선택 확신·시간·과제 성공의 추가 개선

AI 증분 성공 기준은 테스트 전에 하나로 사전 등록한다. 예시는 `복합 과제 완료율 +10%p` 또는
`중앙 선택시간 20% 감소`이며, 작은 표본에서는 방향성과 오류 사례를 함께 보고한다.

### 12.2 품질·안전

- 숫자 hard rule 판정 정확도 100%
- 공식 영양·원재료 사실 오류 0건
- 잘못된 evidence 연결 0건
- 질환에서 숫자 임계값을 만든 건수 0건
- 질병 효능·알레르기·섭취 안전 보장 0건
- 근거가 없을 때 올바른 unknown·보류율 95% 이상
- 고객이 확인하지 않은 profile 항목 저장 0건

### 12.3 비용·성능

- profile 생성과 질문 1건당 입력·출력·캐시·reasoning token
- LLM·tool 호출 수와 재시도
- p50/p95 응답시간
- 요청당 실제 API 비용
- 상품 한 개 구조화 비용과 사람 검수시간
- Non-AI 대비 추가 비용과 추가 성공률

---

## 13. Phase 1 PoC 구현 순서 — 2~4주

### 1주차 — 문제·데이터 Gate

- 사용자 5~8명 인터뷰
- K-FIND·원재료 데이터 30건 audit
- 첫 카테고리 확정
- Product Decision Profile schema와 labeling guide
- 안전 질문 20개 포함 평가셋 50개

### 2주차 — Gold와 결정 엔진

- 상품 20~30개 gold profile 구축
- 단위 정규화와 hard match 구현
- Non-AI Wizard와 정형 결과 카드 구현
- profile CRUD와 session override 구현
- provenance와 decision trace 구현

### 3주차 — AI 대화

- criteria parser와 schema validation
- 수정 가능한 기준 chip과 최대 1개 확인 질문
- grounded response composer
- 의료·알레르기 policy
- token·latency·cost trace

### 4주차 — 비교·결론

- Control / Non-AI / AI 동일 과제 테스트
- Gold / LLM-only 최종 결과 비교
- 품질·시간·확신·비용·사람 검수시간 통합 보고
- PoC Gate 판정과 Phase 2 범위 결정

---

## 14. Phase 2 — 제품 MVP

### 14.1 목표

PoC의 단일 화면을 고객이 반복 사용할 수 있는 `나의 식품 기준` 제품으로 만든다.

### 14.2 추가 기능

- 실제 사용자 계정에 연결된 Personal Food Profile CRUD
- 저장 기준과 이번 세션 기준의 명확한 분리
- 마이컬리 `나의 식품 기준 만들기`
- 카테고리 `내 기준으로 좁혀보기`
- PDP `이 상품, 나에게 맞을까?`
- 비교 `내 기준으로 둘 중 골라줘`
- 프로필 기준이 답변에 사용된 이유 표시
- 2차 테스트에서 profile 재사용률과 재입력 감소 측정
- 공식·허가 상품 설명이 늘어날 경우 Simple RAG 비교

### 14.3 제외

- 실제 장바구니·결제 실행
- 고객 행동에서 건강상태·알레르기 자동 추론
- 전체 catalog와 여러 카테고리 동시 확장
- 검증 없이 Agentic route 도입

### 14.4 Gate

- 저장 프로필 재사용이 기준 재입력 시간 또는 선택시간을 줄임
- 프로필 설정·수정·삭제 과제 성공률 100%
- 사용자가 저장된 기준과 이번 조건을 구분함
- PoC 품질·안전 기준 유지
- 저장·추론 비용이 반복사용 가치 안에 있음

---

## 15. Phase 3 — 컬리 서비스·① 추천 연동

### 15.1 전제

- 컬리 또는 팀이 제공한 정식 API와 자료 권한
- 개인정보·보관기간·접근권한 검토
- Phase 2 Gate 통과

### 15.2 추가 기능

- 실제 catalog·가격·재고·판매상태 adapter
- ① Candidate API에서 상품 ID와 추천 reason code 수신
- ②가 구조화한 고객 기준을 허용된 계약으로 ①에 반환
- 실제 상품정보·정식 MD/상품위원회 콘텐츠 provenance
- 추천 카드의 `왜 나에게 추천했나요?` 대화
- 2~3개 카테고리와 category별 Selection Schema
- 실제 사용자 대상 제한적 beta와 A/B 테스트

### 15.3 Gate

- 존재하지 않거나 판매 불가능한 후보 0건
- 가격·재고·상품 사실 불일치 0건
- ①과 ②의 후보·기준 계약에 양 팀 합의
- 실제 트래픽에서 선택·설명 지표의 증분 유지
- 개인정보와 API 권한 검토 통과

권한을 받지 못하면 adapter 명세와 mock contract까지만 구현하며 실제 연동 효과를 주장하지 않는다.

---

## 16. Phase 4 — 카테고리·데이터·AI 고도화

### 16.1 카테고리 확장

- 요거트에서 검증된 기준을 그대로 복사하지 않는다.
- 카테고리마다 Selection Schema와 gold set을 새로 만든다.
- 단백질 음료·가공 간식처럼 공공·허가 데이터 coverage가 충분한 카테고리부터 추가한다.

### 16.2 데이터 구축 고도화

- Gold profile과 LLM-only 추출 결과를 계속 비교
- 필드별 confidence와 사람 검수 우선순위
- 공식 자료 versioning과 갱신·회수 반영
- 상품 설명에서 반복적으로 비는 기준을 콘텐츠 개선 후보로 제시

### 16.3 RAG·Agentic route

다음 순서로만 확장한다.

```text
Deterministic rules
→ Structured product tools + LLM
→ Simple RAG
→ 단일 Agentic route
```

- 공식·허가 문서가 늘어 구조화 필드만으로 답하기 어려울 때 Simple RAG를 비교한다.
- 여러 도구·복합 멀티턴에서 고정 workflow가 실제로 실패할 때만 Agentic route를 비교한다.
- 같은 모델·질문·corpus·출력 schema로 정확도·token·지연·비용을 비교한다.
- Agentic 방식이 측정 가능한 추가 가치를 보이지 않으면 사용하지 않는다.

### 16.4 운영

- 데이터·prompt·model version과 근거 trace
- 품질·의료·비용 drift 모니터링
- cache와 작은 모델·template route 최적화
- category·traffic 단위 canary와 rollback
- profile 열람·수정·삭제와 감사

---

## 17. Phase별 기능 도입표

| 기능 | P0 | P1 PoC | P2 MVP | P3 연동 | P4 고도화 |
|---|:---:|:---:|:---:|:---:|:---:|
| 요거트 Product Decision Profile | Audit | 20~30개 | 확장 | 실제 상품 | 운영화 |
| 자연어 기준 → chip | 설계 | ● | ● | ● | 최적화 |
| 숫자·원재료 deterministic match | 설계 | ● | ● | ● | 운영화 |
| Personal Food Profile | Schema | 테스트 CRUD | 사용자 계정 저장 | ● | 운영화 |
| 세션 조건 분리 | 설계 | ● | ● | ● | ● |
| 비교 이유·아쉬운 점·unknown | 평가셋 | ● | ● | ● | ● |
| 의료·알레르기 policy | 기준 | ● | ● | ● | 모니터링 |
| Control / Wizard / AI 비교 | 설계 | ● | 반복 | A/B | 상시 |
| Gold / LLM-only 비교 | 표본 | ● | 확장 | 실제 자료 | 지속 |
| 검색·PDP·비교 진입점 | 제외 | 단일 화면 | ● | ● | 확장 |
| 실제 catalog·가격·재고 | 제외 | mock | mock | ● | ● |
| ① Candidate API | 계약 초안 | mock | mock | ● | 확장 |
| Simple RAG | 제외 | serving 제외 | 비교 후보 | 허가 자료 | 조건부 확장 |
| Agentic route | 제외 | 제외 | 제외 | 제외 | 비교 후 조건부 |
| 장바구니·결제 | 제외 | 제외 | handoff만 | 기존 기능 handoff | handoff |

---

## 18. 중단·축소 기준

### PoC 중단

- 고객 인터뷰에서 다기준 비교 문제가 반복되지 않음
- 한 카테고리 20개 제품의 핵심 필드를 확보하지 못함
- 맛·식감 근거가 없어 결과가 숫자 필터와 다르지 않음
- 의료·알레르기 안전 정책을 안정적으로 적용하지 못함

### AI 축소

- Non-AI Wizard가 AI와 동일한 과제 성공·시간·확신을 달성
- AI가 근거 오류·unknown 오처리를 증가시킴
- 추가 성공률이 token·검수비용을 설명하지 못함

이 경우 `나의 식품 기준 + 결정적 비교 카드`는 유지하고 대화 기능만 축소한다.

### 서비스 연동 보류

- 실제 catalog·가격·재고 API 권한이 없음
- 컬리 상품정보와 고객 profile을 최소권한으로 연결할 수 없음
- 실제 컬리 데이터가 추가돼도 다른 커머스보다 나은 경험을 설명하지 못함

---

## 19. PoC 구현 전에 결정할 사항

1. 첫 카테고리를 요거트로 확정할 수 있을 만큼 실제 데이터 20~30개가 확보되는가?
2. 산미·단맛·식감 중 PoC에서 검증 가능한 soft fact는 무엇인가?
3. 테스트용 Profile을 PostgreSQL에 저장할지, 한 세션 fixture로 먼저 시작할지?
4. PoC UI는 단일 웹 화면으로 만들 것인가, 기존 팀 frontend와 contract만 맞출 것인가?
5. 사용할 상용 LLM과 token·비용 예산은 무엇인가?
6. AI 증분 성공 기준을 완료율·시간·확신 중 무엇으로 사전 등록할 것인가?
7. Gold 상품 profile의 두 번째 검수자는 누가 맡는가?
8. 질환·알레르기 Red 질문과 답변 template을 누가 승인하는가?

---

## 20. 연결 문서

- [컬리 퍼스널 푸드 큐레이터 제품 기획서](../product/kurly-personal-food-curator.md)
- [식품 안전·규제 가드레일](../research/deep-03-safety-regulation-guardrails.md)
- [평가·비용 통제](../research/deep-05-evaluation-cost-control.md)
- [기존 셀렉션 가이드 설계 기록](kurly-ai-selection-guide-architecture-v1.md)
- [이전 Phase·구매맥락 중심 설계 기록](kurly-personal-food-curator-design-v0.md)
