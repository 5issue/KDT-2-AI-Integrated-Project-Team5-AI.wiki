# 컬리 퍼스널 푸드 큐레이터 — 설계안 v3: 리뷰 속성 파이프라인과 서빙 구조

> 상태: **권고안 — 사용자와 함께 확정 예정** (2026-08-18)  
> 작성 근거: 리서치 A/B/C(`../research/2026-08-18-review-pipeline-{A,B,C}-*.md`, 리서치 에이전트 생성) +
> 실제 수집 데이터 read-only 관찰. 사용자와의 문답으로 확정된 전제는 §0에 명시한다.  
> 이전 설계: [v2](kurly-personal-food-curator-design-v2.md) — 리뷰 corpus가 없던 시점의 Hybrid Evidence RAG 잠정안.
> v3는 v2의 구조(정형 facts + 후보 제한 근거 검색 + grounded composer)를 유지하면서 **리뷰 파생 지식층**을 추가한다.

## 0. 전제 (사용자 확인 사항과 데이터 사실)

| 항목 | 내용 | 출처 |
|---|---|---|
| 리뷰 속성 1순위 용도 | **근거 인용 + 필터 둘 다** | 사용자 답변 2026-08-18 |
| 추출 방식 선호 | 없음. "요새 방식"을 알고 결정하고 싶음(LDA 우선 발견안은 보류) | 사용자 답변 |
| 예산·자원 | API 수만 원 수준, GPU는 Colab 정도 | 사용자 답변 |
| 상품 facts | 품목보고번호 → 식약처 조인으로 곧 확보 가정 | 사용자 답변, `state/CURRENT.md` |
| 데이터 | 그릭요거트 136상품, 본문 리뷰 27,147건 (DuckDB) | `../research/2026-08-18-kurly-greek-yogurt-crawl-handoff.md` |
| 리뷰 길이 | 중앙값 24자, p25 15 / p75 43 / p95 121자. 15자 미만 5,860건(22%) | DuckDB read-only 관찰 |
| 상품별 본문 리뷰 | p25 75 / 중앙 144 / p75 241건 | 동일 |
| **품질 이슈** | `contents`에 프로필 문자열("40대", "40대/건성/웜톤/건조함")이 든 행 약 1,000건 → 크롤러 파싱 이슈. 필터 필요, 크롤러 담당 세션에 전달 | 동일 |
| PDP 필드 | `allergy`("우유 함유", 동일 제조시설 문구)는 있음. 영양·원재료는 "상품설명 및 상품이미지 참조" → 식약처 조인 필요 | 동일 |
| 권리 범위 | 비상업 교육 PoC 내부 사용, 원문·파생물 외부 공개 금지 (v2 §7.2의 "리뷰 미사용"은 이 Yellow 전제로 갱신) | `state/CURRENT.md` |

## 1. 한 문단 결론

LDA는 중앙값 24자짜리 한 문장 리뷰에서 한 문장에 얽힌 관능 속성(산미+꾸덕함+만족)을 분리하지 못하고 극성·강도·근거 문장을 주지 않는다. 2024–2026의 표준은 **토픽 모델이 아니라 "LLM 구조화 추출 + 임베딩 클러스터링 + 사람이 확정하는 소규모 taxonomy"**다. 감성분석 모델을 따로 만들지 않는다 — 극성·강도는 구조화 추출의 출력이다. 결과는 **속성 점수 테이블(필터·정렬)**과 **근거 문장 저장소(인용·후속 질문)** 두 곳에 저장하고, 영양·원재료·알레르겐은 RAG가 아니라 **정형 테이블 + 결정적 쿼리**로만 다룬다. 대화는 고정 워크플로다. 27k 리뷰 전량 추출 비용은 Haiku 4.5 Batch $11–20, Sonnet 5 Batch $23–75 수준이라 병목은 비용이 아니라 taxonomy 결정과 gold 평가 설계다.

## 2. 오프라인 파이프라인 (리뷰 → 상품 프로파일)

```text
DuckDB reviews
→ ① 규칙·dedup 필터
→ ② 발견: 샘플 2k opinion-unit 추출 → 임베딩 → 클러스터 → 사람 taxonomy 확정(15~25)
→ ③ 전량 구조화 추출 (LLM Batch, JSON schema, evidence substring 검증)
→ ④ 기타(aspect) 정규화
→ ⑤ 집계 (Wilson 하한 · 베이지안 수축 · level 평균 · 근거 top-3)
→ PostgreSQL: product_aspect + evidence(+embedding, FTS) (+ product_summary 캐시)
```

### ① 리뷰 품질 필터
- 규칙(비용 0): 길이 < 8자, 이모지·특수문자만, 완전중복 해시, **프로필 문자열 패턴** `^\d0대(/.*)?$`, 배송·포장 키워드만 있고 관능 키워드 없음.
- near-dup: 임베딩 코사인 0.85–0.92 또는 MinHash 0.8 → 템플릿·복붙 병합.
- 인센티브 플래그: "체험단/제공받아/이벤트" + 상품별 일자 급증 → 집계 가중 0.5(제외하지 않음).
- LLM `usable` bool을 ③의 스키마에 포함(추가 비용 ≈ 0). 컬리 기술블로그(2024)의 4게이트(최신성·관련성·부정·정보밀도)와 같은 프레임이되 **부정 리뷰는 살린다** — trade-off 설명 재료.

### ② 속성 발견 / taxonomy (LDA 대체)
| 기법 | 판정 | 이유 |
|---|---|---|
| LDA | 제외 | 짧은 문장에 취약, 극성·근거 없음 |
| BERTopic(+kiwipiepy 명사 토크나이저, guided seed) | 발견 보조 | outlier 20–40%, 가설 속성 검증용 |
| TopicGPT / TnT-LLM / QualIT | 발견 주경로 계열 | LLM 라벨·정의 제공, granularity 불안정 → 샘플만·사람 확정 |
| **Opinion-unit 추출 → 클러스터링** | **채택** | 한 리뷰의 다속성 분리와 극성을 동시에 얻음 |

- 임베딩: `nlpai-lab/KURE-v1`(MIT, 1024d) 고정. 원문이 아니라 **LLM이 정규화한 unit 문장**을 임베딩.
- 사람 확정 taxonomy 초안 축(가설): 산미 · 단맛 · 인공적 단맛 · 꾸덕함/질감 · 물기(유청) · 뒷맛 · 고소함 · 가성비 · 용량/포장 · 용도(아침·운동후·다이어트·토핑) · 재구매 · 소화감. **W2 클러스터 결과를 보고 사용자와 확정.**

### ③ 전량 구조화 추출
- 주경로: LLM few-shot 구조화 추출(Batch API, JSON schema, `additionalProperties:false`).
- 스키마: `review_id`, `usable`, `units[]{aspect(enum+기타), aspect_free, polarity(pos|neg|neu|mixed), level(-2..+2), comparative, evidence(원문 substring)}`.
  - **level(속성 강도)과 polarity(만족)를 분리** — "덜 시다"=산미 level −1·polarity pos, "안 시다"=level −2.
  - `evidence`가 원문 substring인지 코드로 검증, 실패 시 폐기·재시도(hallucination guard).
- 모델: gold 300건에서 Haiku 4.5 vs Sonnet 5(또는 gpt-5-mini) A/B → F1 차 3pt 이내면 싼 모델로 전량. 관능 함축("물 많이 생겨요"=유청 분리)은 Sonnet급이 안전.
- 지시문(~600토큰)은 캐시 최소 길이 미달 → 리뷰 20건/호출로 묶어 상각.
- 지도 인코더 파인튜닝은 PoC 초기 부적합: AI Hub 속성기반 감정분석(250k)은 패션·화장품·가전·IT·생활용품만(식품 없음), CARBD-Ko도 도메인 불일치. 증류(LLM 라벨 → KcELECTRA 다중라벨)는 반복 실행·실시간 필요 시 W5–6 선택.

### ④ 정규화
- `기타`만 사후 처리: 임베딩 유사도 ≥ 0.75 자동 매핑 / 0.6–0.75 LLM 재질의 / 미만 사람 검토(주 1회) → taxonomy 갱신.
- 부정·강도 부사는 규칙보다 few-shot 예시(부정 8–10, 비교 5). 관능 어휘 사전(꾸덕·되직·크리미 / 유청·묽 / 시큼·새콤·톡쏘 / 인공·감미료·뒷맛)을 seed·프롬프트·동의어표 3곳에 재사용.

### ⑤ 집계 → 상품 프로파일
Amazon "Customers say"·네이버·쿠팡·무신사·올리브영 공통 골격 = "빈도 임계 + 극성 비율 + 발췌".
- 상품×속성: n(인센티브 0.5·비교문 0.7 가중, near-dup 병합 후), pos/neg/neu.
- **Wilson 95% 하한**으로 우세긍정/우세부정/혼재 3단계 배지.
- **베이지안 수축**: 카테고리 사전분포 Beta(k·p̄, k·(1−p̄)), k≈10, 표시 최소 언급 3.
- level 평균·표준편차(산미 −1.3, n=41 식으로 인용).
- 근거 top-3: 임베딩 중심성 + 길이 15–60자 + 중복 제거. 큐레이터는 이 3개만 인용.
- 최신성 감쇠는 n ≥ 10일 때만 옵션.

## 3. 저장 구조 (PostgreSQL 단일 스택)

| 테이블 | 역할 | 비고 |
|---|---|---|
| `product` | 식약처 조인 hard facts: 영양(100g·1회 제공량), `ingredients text[]`, `allergens text[]`(22종 코드), 가격·용량·`price_per_100g` | **정형 쿼리만**. GIN(allergens, ingredients) |
| `product_aspect` | product × aspect → pos/neg/neu/mention_cnt, score, level_mean, confidence, top_evidence_ids, model_version | 필터·정렬·랭킹의 근간 |
| `evidence` | aspect 태그 문장(원문 substring) + `ctx_text`("[상품명][aspect] 문장") + `embedding vector(1024)` + FTS + review_id/offset/date | 인용·후속 질문. `(product_id, aspect)` B-tree 필수, HNSW 선택 |
| `product_summary` | 3–4문장 배치 요약 + evidence_ids | 카드 UI 캐시(선택) |
| `session` | criteria jsonb, candidates jsonb, turn_log | 후속 질문 상태 |
| `decision_traces`, `llm_traces` | v2 §9.1 유지 | 재현·비용 |

- 지식그래프 제외(단일 카테고리 136종). 원재료→카테고리 매핑 사전으로 "인공감미료 있어?"를 정형화.
- 한국어 FTS: PG 기본 파서 미지원 → `pg_bigm` 또는 `PGroonga` (골든 질문 30–50개로 비교 후 결정).
- 스키마 SQL 스케치: 리서치 B §7.1.

## 4. 온라인 요청 흐름

```text
발화
→ [LLM#1] 라우터 + 기준 파서: 이전 criteria JSON 갱신 (strict schema, Pydantic 검증) — 모호하면 확인 칩
→ [코드]  하드 필터(알레르겐·예산·영양 임계; 후보 0이면 덜 중요한 제약부터 완화하고 명시)
→ [코드]  소프트 가중합 Σ w_a·s_a (신뢰도 가중, 부족하면 "미확인") → top-5 → Pareto 비지배로 trade-off
→ [코드]  후보 제한 근거 검색: top-3 × 사용자 aspect → FTS + pgvector RRF → (선택) bge-reranker-v2-m3-ko
→ [LLM#2] 컴포저: id 있는 JSON in → 문장별 [F:]/[E:] citation JSON out
→ [코드]  인용·수치 검증 → 카드(맞는 점 / trade-off / 미확인) + 근거 drawer
후속 질문 → 라우터 → 세션 상태 재사용 → 필요한 단계만 재실행
```

- LLM이 **쓰이지 않는 곳**: 필터·정렬·점수·수치 비교·알레르겐 판정·"미확인" 판정·인용 유효성 검사.
- Text-to-SQL 미사용(v2 §6.2 유지): 좁고 고정된 스키마에서 typed-filter가 실행 안전·설명가능성 모두 우월.
- LLM 랭커는 위치·인기 편향 → 기본 off. top-5 내 뉘앙스 조정+이유 출력만 옵션(A/B로만 켬).
- 고정 워크플로 유지(v2 §6.3). LangGraph는 체크포인터·HITL이 필요해질 때. Claude 사용 시 Citations API 병용 가능.

## 5. 한국어 툴링 선택

| 단계 | 선택 | 대안 |
|---|---|---|
| 전처리·문장분리 | `kiwipiepy` (오타 교정·`normalize_coda`·사용자사전·`split_into_sents`) | mecab-ko(속도만), Okt 비권장. **맞춤법 교정 생략**(span 오프셋 훼손) |
| 임베딩 | `nlpai-lab/KURE-v1` 로컬(6만 문장 수십 분) | `snowflake-arctic-embed-l-v2.0-ko`, API면 Voyage-3.5 |
| 리랭커 | `dragonkue/bge-reranker-v2-m3-ko` | Cohere Rerank 3.5 |
| 추출 LLM | Haiku 4.5 Batch 기본, Sonnet 5 A/B·난이도 높은 케이스 | gpt-5-mini Batch. Mac 로컬 7–8B는 27k건 ~3일로 부적합 |
| 소형 분류기(선택) | `beomi/KcELECTRA-base`(댓글체, MIT), 라벨<500이면 SetFit | `klue/roberta-large` |
| gold/eval | 자체 gold 300–500(2인, κ) + `Multilingual-NLP/M-ABSA` ko food(Apache-2.0) 형식·보조 | AI Hub는 식품 미포함 |

**가격 표기 충돌**: Sonnet 5 — 리서치 A "$2/$10 표준가" vs C "$3/$15(인트로 $2/$10, 8/31까지)". 추정에는 상한 $3/$15 적용. Haiku 4.5 $1/$5는 일치. 착수 전 공식 가격 페이지 재확인.

## 6. 주차 계획 (4–6주, 사용자와 함께)

| 주차 | 작업 | 산출 |
|---|---|---|
| W1 | 규칙·dedup 필터, 프로필 문자열 제거, 층화 샘플 300건 gold 가이드(2인), 100건 파일럿로 토큰·비용 실측 | `reviews_clean`, 필터 통계 |
| W1–2 | 2k 샘플 opinion-unit 추출 → KURE 임베딩 → HDBSCAN(+BERTopic 교차) → **taxonomy 확정(사용자와)** | `taxonomy.yaml` |
| W2–3 | 전량 Batch 추출(20건/호출), Haiku vs Sonnet A/B 후 모델 확정 | `units` (예상 4–6만 unit) |
| W3 | 기타 정규화, 동의어표 | |
| W4 | 집계·평가: gold F1·hallucination율·κ, LLM judge 1k(사람 κ 캘리브레이션), 상품 10개 수기 점검 | `product_aspect`, `evidence`, 평가 리포트 |
| W5–6 | 큐레이터 연동(인용 포맷·후속 질문), 증류 실험(선택), Structured-only vs Hybrid 비교(v2 §11 유지) | |

## 7. 사용자와 결정할 사항
1. taxonomy 확정(W2 클러스터 결과 기반).
2. 추출 모델(gold A/B 결과).
3. FTS 확장(pg_bigm vs PGroonga)·임베딩(KURE 로컬 vs API) — 골든 질문 30–50개 비교.
4. gold 라벨러 2인 확보(κ 측정).
5. 증류(소형 분류기)를 학습 요소로 넣을지.

## 8. 불확실성
- 한국어 식품 관능 리뷰에 대한 LLM ABSA 공개 수치 없음 → gold 300건 필수.
- 필터 후 상품당 유효 unit 수 미지 — 하위 25% 상품(75건 이하)은 프로파일이 얇을 수 있음 → "미확인" 규칙이 품질을 좌우.
- 주관적 임계("너무 신")의 수치 매핑은 기본값+확인 칩으로 시작.
- LLM judge는 사람 κ 없이는 신뢰 불가(사례 κ 0.46).
- 산업 사례(Rufus·네이버·쿠팡)의 내부 랭킹은 비공개.

## 9. 연결 문서
- [입력·처리·출력 예시 부록](review-pipeline-walkthrough-example.md)
- [리서치 A — 속성 추출·ABSA](../research/2026-08-18-review-pipeline-A-aspect-extraction.md)
- [리서치 B — 저장·서빙·대화형 추천](../research/2026-08-18-review-pipeline-B-serving-conversational-rec.md)
- [리서치 C — 한국어 NLP 툴링](../research/2026-08-18-review-pipeline-C-korean-nlp-tooling.md)
- [설계 v2](kurly-personal-food-curator-design-v2.md) · [수집 인수인계](../research/2026-08-18-kurly-greek-yogurt-crawl-handoff.md) · [pgvector 리서치](../research/deep-04-pgvector-rag-stack.md) · [평가·비용](../research/deep-05-evaluation-cost-control.md)
