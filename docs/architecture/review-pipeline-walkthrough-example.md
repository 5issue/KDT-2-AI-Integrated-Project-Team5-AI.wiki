# 리뷰 속성 파이프라인 — 입력·처리·출력 예시로 따라가기

> 상태: [설계 v3](kurly-personal-food-curator-design-v3-review-pipeline.md)의 설명용 부록 (2026-08-18).
> 예시 리뷰는 수집 DuckDB(`greek_yogurt_text_reviews`)에서 뽑은 실제 문장이며, 숫자(언급 수·점수·영양값)는
> 구조를 보여주기 위한 **가상 값**이다. 실제 값은 파이프라인 실행 후 채운다.

## 전체 그림

```text
[오프라인 배치]
  DuckDB 리뷰 27,147건 → ① 필터 → ② 속성 발견(taxonomy) → ③ 전량 추출 → ④ 정규화 → ⑤ 상품별 집계
     → PostgreSQL: product_aspect(점수표), evidence(근거 문장)
  식약처 데이터 → product(영양·원재료·알레르겐)   ← 리뷰와 별개의 정형 경로

[온라인 대화]
  발화 → (LLM#1) 기준 JSON → (코드) 하드 필터·소프트 점수·top-5 → (코드) 후보 제한 근거 검색
       → (LLM#2) 인용 강제 답변 → (코드) 인용·수치 검증 → 카드 + 근거 서랍
```

원칙: **리뷰를 읽고 판단하는 일은 오프라인에서 끝내 표로 만들어 두고, 대화 시점의 LLM은 리뷰를 읽지 않고
그 표와 근거 문장만 보고 말한다.**

## ① 필터

입력: 리뷰 행. 처리: 규칙 순차 적용. 출력: `reviews_clean(usable, flags, weight)` + 통계.

| 실제 입력 | 판정 | 이유 |
|---|---|---|
| `40대/건성/웜톤/건조함` | 제거 | 프로필 문자열(크롤러 파싱 오류, 약 1,000건) |
| `맛있어요 오 진짜 맛있어요 간편하고 좋아요` | 통과, `low_info` | 속성 정보 거의 없음. 재구매·만족 집계엔 사용 |
| `배송 빨라서 좋아요` | `delivery_only` | 배송 키워드만, 관능 키워드 없음 |
| 동일 문장 30회 | 1건으로 병합 | 해시 중복 / 임베딩 유사도 ≥ 0.9 |
| `체험단으로 제공받아…` | 통과, weight 0.5 | 인센티브 리뷰 |
| `너무꾸떡한건 목막혀서 싫어하는데, 이건 적당히 크리미하면서 꾸덕해서 술술넘어가요! 신맛없어서…` | 통과 | 정보 풍부 |

## ② 속성 발견 (LDA가 하던 자리)

입력: 층화 샘플 2,000건. 출력: `taxonomy.yaml`(15~25개, **사람이 확정**).

LDA가 주는 것: `토픽 3: [맛있, 꾸덕, 신맛, 그냥, 먹, 좋아요, 블루베리, 아침]` — 단어 뭉치. 꾸덕함이 좋다는지
싫다는지, 신맛이 있다는지 없다는지 모르고, 한 리뷰의 여러 속성이 뭉개진다.

새 방식 1단계 — LLM이 리뷰를 의견 단위(opinion unit)로 분해:

> 너무꾸떡한건 목막혀서 싫어하는데, 이건 적당히 크리미하면서 꾸덕해서 술술넘어가요! 신맛없어서 그냥 먹어도 맛있는데 블루베리랑 그래놀라랑 같이먹으면 든든한 한끼 완성입니다!

```json
[
 {"aspect_free": "질감/꾸덕함 정도", "opinion": "적당히 크리미하고 꾸덕함", "polarity": "pos",
  "evidence": "적당히 크리미하면서 꾸덕해서 술술넘어가요"},
 {"aspect_free": "신맛", "opinion": "신맛이 없음", "polarity": "pos",
  "evidence": "신맛없어서 그냥 먹어도 맛있는데"},
 {"aspect_free": "먹는 방법/용도", "opinion": "토핑과 함께 한 끼", "polarity": "pos",
  "evidence": "블루베리랑 그래놀라랑 같이먹으면 든든한 한끼 완성"}
]
```

2단계 — 의견 단위 문장을 KURE-v1로 임베딩 → HDBSCAN 클러스터링:

```text
클러스터 7  (312): "신맛없어서", "안 시어요", "산미가 강해요", "새콤한 편" …
클러스터 12 (280): "꾸덕해요", "되직", "크림치즈 같음", "묽어요" …
클러스터 19 (95):  "물이 생겨요", "유청 분리", "위에 물 고임" …
클러스터 23 (140): "아침에 먹기 좋아요", "운동 후", "다이어트 중" …
클러스터 31 (40):  "뚜껑 열기 불편", "용기 작아요" …
```

3단계 — 사람이 확정:

```yaml
sourness:   {ko: 산미,        level_scale: "-2 거의 없음 … +2 매우 강함"}
sweetness:  {ko: 단맛,        level_scale: "-2 무가당 … +2 매우 닮"}
artificial: {ko: 인공적 단맛/뒷맛}
thickness:  {ko: 꾸덕함/질감, level_scale: "-2 묽음 … +2 매우 되직"}
whey:       {ko: 물기(유청 분리)}
nutty:      {ko: 고소함}
value:      {ko: 가성비}
package:    {ko: 용량/포장}
usage:      {ko: 용도, values: [아침, 운동후, 다이어트, 토핑, 아이간식]}
repurchase: {ko: 재구매}
digestion:  {ko: 소화감/속 편함}
other:      {ko: 기타}
```

## ③ 전량 추출

입력: `reviews_clean` + `taxonomy.yaml` + few-shot(부정·비교문 포함 10여 개). 처리: Batch API, 리뷰 20건/호출.
출력: `units`(예상 4~6만 행). 비용: 약 1,350회 호출, Haiku 4.5 Batch $11~20.

> 바나나맛궁금해서 사봐ㅛ는데 두번은 안살거같아요 느끼한 맛이에요 요플레는 좀 상쾌해야하는데 먹고나면 속이 부담스러워요

```json
{"review_id": 88213, "usable": true,
 "units": [
   {"aspect": "repurchase", "polarity": "neg", "level": null, "comparative": false, "evidence": "두번은 안살거같아요"},
   {"aspect": "other", "aspect_free": "느끼함", "polarity": "neg", "evidence": "느끼한 맛이에요"},
   {"aspect": "digestion", "polarity": "neg", "evidence": "먹고나면 속이 부담스러워요"}
 ]}
```

level(속성 강도)과 polarity(만족)를 분리하는 이유:

> 신맛은 적고 고소해서 맛있더라구요

```json
{"aspect": "sourness", "level": -1, "polarity": "pos", "evidence": "신맛은 적고"}
{"aspect": "nutty",    "level": 1,  "polarity": "pos", "evidence": "고소해서 맛있더라구요"}
```
"산미 약함(사실)"과 "그래서 좋음(평가)"을 따로 가져야 산미 약한 걸 원하는 사용자와 톡 쏘는 걸 원하는 사용자
모두에게 맞게 말할 수 있다.

코드 검증: `review_text.find(evidence) >= 0`이 아니면 해당 unit 폐기·재시도(hallucination guard).

## ④ 정규화

입력: `aspect = other`의 `aspect_free`. 처리: taxonomy 정의문과 임베딩 유사도 ≥ 0.75 자동 매핑 / 0.6~0.75 LLM 재질의 /
미만 사람 검토. "느끼함" 180건처럼 많이 모이면 새 축 추가를 사람이 결정. 출력: 정리된 `units` + 동의어표
(`꾸덕/되직/걸쭉 → thickness`).

## ⑤ 집계 → 상품 프로파일

입력: 상품 A의 units. 예: `sourness`

```text
언급 41 (인센티브 0.5 가중) · pos 30 / neg 6 / neu 5
level 평균 -1.3 (sd 0.6) → "산미 약한 편"에 리뷰가 대체로 일치
Wilson 95% 하한(긍정 비율) 0.68 > 0.5 → 배지 "우세 긍정"
베이지안 수축: 카테고리 평균 쪽으로 약간 (n=41이면 거의 안 움직임)
```
상품 B(리뷰 27건)의 `whey` 언급 2건 → 최소 언급 3 미달 → **미확인**(점수 없음). 근거 top-3: 중심성·15~60자·중복 제거.

출력 행:

```text
product_aspect: product_id=1002185024, aspect=sourness, mention_cnt=41, pos=30, neg=6, neu=5,
                level_mean=-1.3, level_sd=0.6, badge=우세긍정, confidence=0.82, top_evidence_ids=[e_5512,e_5601,e_6120]
evidence:       evidence_id=e_5512, product_id=1002185024, aspect=sourness, polarity=pos, level=-1,
                text="신맛은 적고 고소해서 맛있더라구요", review_id=…, date=2026-05-02,
                ctx_text="[매일 바이오 그릭 무가당][산미] 신맛은 적고 고소해서 맛있더라구요", embedding=[1024d], fts=…
```
`ctx_text`에 상품명·속성을 앞에 붙여 임베딩하는 것은 짧은 문장의 문맥 부족으로 엉뚱한 상품 문장이 검색되는 것을
줄이기 위해서다.

## 영양·원재료 (별도 정형 경로)

```text
product: product_id=1002185024, name="매일 바이오 그릭 무가당 플레인 400g", serving_g=100,
         protein_100g=9.0, sugar_100g=3.5, kcal_100g=95, ingredients=[탈지유,유크림,유산균], allergens=[우유],
         price_krw=6900, volume_g=400, price_per_100g=1725
```
"당류 5g 이하"는 `WHERE sugar_100g <= 5`. LLM은 수치 비교에 취약하고, 벡터 검색은 범위 조건을 못 다루므로 여기에
RAG를 쓰지 않는다.

## 온라인 — 대화 한 턴

발화: "운동 끝나고 먹을 건데, 덜 달고 단백질 높은 걸로. 근데 너무 신 건 싫어."

1. **기준 파서(LLM#1)** → JSON만 출력. `post_workout`은 세션 태그일 뿐 영양 목표를 만들지 않는다.
   ```json
   {"context": "post_workout", "hard_rules": [],
    "priorities": [{"field": "protein_100g", "direction": "higher"}, {"field": "sugar_100g", "direction": "lower"}],
    "soft_preferences": [{"aspect": "sourness", "level_max": 0, "weight": 1.0}],
    "needs_clarification": [{"field": "sugar_100g", "question": "당류 상한 기준이 있으신가요? (예: 100g당 5g 이하)"}]}
   ```
   칩 `[단백질 높은 순] [당류 낮게] [산미 약하게]` + 질문 1회. "5g 이하" 답변 → `hard_rules`에 `sugar_100g <= 5`.
2. **하드 필터(코드)** `WHERE sugar_100g <= 5 AND NOT (제외 알레르겐)` → 136 → 41.
3. **소프트 점수(코드)** `1.0·norm(protein) + 0.7·(1−norm(sugar)) + 1.0·sourness_fit` — sourness_fit은
   `product_aspect(sourness).level_mean ≤ 0`이고 confidence 충분하면 높음, 미확인이면 0.5(중립)+unknown 기록 → top-5,
   Pareto 비교로 trade-off 문장 재료 생성.
4. **근거 검색(코드)** `WHERE product_id IN (A,B,C) AND aspect='sourness'` → FTS+벡터 RRF → 상품당 3개.
5. **컴포저(LLM#2)** 입력은 id 붙은 JSON만(리뷰 원문 전체 없음):
   ```json
   {"candidates": [{"id": "A", "name": "매일 바이오 그릭 무가당",
     "facts": {"F1": "단백질 9.0g/100g", "F2": "당류 3.5g/100g", "F3": "1,725원/100g"},
     "aspects": {"sourness": {"level_mean": -1.3, "n": 41, "badge": "우세긍정"}},
     "evidence": {"E1": "신맛은 적고 고소해서 맛있더라구요", "E2": "신맛없어서 그냥 먹어도 맛있는데"},
     "tradeoffs": ["가격이 후보 중 가장 높음"], "unknown": []}]}
   ```
   출력:
   ```json
   {"items": [{"id": "A",
     "matched": ["단백질이 100g당 9.0g으로 후보 중 가장 높아요 [F1]", "당류는 3.5g이라 말씀하신 5g 기준 안이에요 [F2]",
                 "산미는 리뷰 41건 기준 '약한 편'이라는 의견이 우세해요 [E1][E2]"],
     "tradeoff": ["다만 100g당 가격이 후보 중 가장 높아요 [F3]"], "unknown": []}]}
   ```
6. **검증·렌더(코드)** citation id 존재·수치 일치 확인 → 카드(맞는 점 / 아쉬운 점 / 확인 불가) + 근거 서랍.

후속 질문 "C는 물기 어때?" → 라우터: 상품×속성 질문 → `product_aspect(C, whey)` 언급 2건 → 미확인 → "물기(유청)에
대한 리뷰 언급이 2건뿐이라 판단하기 어려워요". 미확인은 LLM이 아니라 데이터 규칙이 정한다.

## 만들어야 하는 것

| 산출물 | 주체 | 설명 |
|---|---|---|
| `reviews_clean` | 코드(규칙) | 필터·플래그 붙은 리뷰 |
| `taxonomy.yaml` | LLM+임베딩 후보 → **사람 확정** | 속성 축 15~25 |
| `units` | LLM Batch + 코드 검증 | 의견 단위 4~6만 |
| `product_aspect` | 코드(통계) | 상품×속성 점수표 |
| `evidence` | 코드+임베딩 | 인용용 근거 저장소 |
| `product` | 식약처 데이터 | 영양·원재료·알레르겐 |
| 기준 파서·컴포저 프롬프트 | 사람 | LLM이 쓰이는 두 지점 |
| 쿼리 빌더·점수 함수·인용 검증기 | 코드 | LLM이 못 건드리는 판정 |
| gold 300건 | 사람 2명 | 추출 정확도 정답지 |
