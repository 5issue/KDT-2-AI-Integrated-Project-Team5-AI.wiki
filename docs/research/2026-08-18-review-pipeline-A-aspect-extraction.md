> **출처·상태**: 리서치 에이전트(Claude, 2026-08-18) 생성 원문. 사용자가 작성·검토한 문서가 아니며, 종합·판단은 [`../architecture/kurly-personal-food-curator-design-v3-review-pipeline.md`](../architecture/kurly-personal-food-curator-design-v3-review-pipeline.md)에 있다. 주제: 리뷰 속성 추출·ABSA 최신 기법. 인용 수치·가격은 조사 시점 기준이며 사용 전 원 출처 재확인 필요.

# 리서치 A — 리뷰에서 상품별 정성 속성(aspect) 추출: 최신 기법 비교와 PoC 권고

- 대상: 컬리 그릭요거트 136종 / 한국어 리뷰 약 27,000건 (상품당 27–992건, 짧은 소비자체 문장, 배송·포장 전용 리뷰 다수)
- 목표: 상품별 정성 속성(산미, 단맛, 꾸덕함/질감, 물기, 뒷맛, 인공적 단맛, 가성비, 용량, 재구매, 아침/운동 후 용도 등) + 극성/강도 + 근거 문장 → 대화형 큐레이터가 인용과 함께 트레이드오프를 설명
- 조사일: 2026-08-18. 가격·모델명은 조사 시점 공식 문서 기준.

---

## 0. 한 줄 결론

LDA는 "단어 가방 → 주제"라 짧은 한 문장 리뷰에서 산미/단맛/질감처럼 서로 얽힌 관능 속성을 분리하지 못하고 극성·근거 문장을 주지 못한다. 2024–2026년의 표준은 **(1) LLM 개방형 추출(opinion unit) → 임베딩 클러스터링 → 사람이 확정하는 소규모 taxonomy**, **(2) 확정 스키마로 LLM 구조화 추출(Batch API, JSON schema, 근거 span 필수)**, **(3) 프로그램적 검증 + 소규모 사람 gold + LLM judge**, **(4) 언급 수 임계치 + Wilson/베이지안 수축으로 상품 프로파일 집계**다. 27k 리뷰 규모에서 총 LLM 비용은 수십 달러 수준(Sonnet 5 Batch 기준 약 $25–45, Haiku 4.5 Batch 약 $11–20)이며, 4–6주 학생 PoC에서 파인튜닝 없이 충분히 가능하다. 파인튜닝/증류는 "반복 실행 비용·지연"이 문제가 될 때만 추가한다.

---

## 1. Aspect 발견 / taxonomy 유도 (unsupervised·semi-supervised)

### 1.1 왜 LDA가 아닌가 (구체적으로)
- **입력 단위 문제**: LDA는 문서 단위 단어 공출현에 의존한다. 평균 60토큰짜리 리뷰는 단어가 너무 적어 문서-토픽 분포 추정이 불안정하고, 여러 비교연구에서 "문서당 단어 수가 적은 데이터셋에서 토픽 수가 늘수록 성능이 급감"한다고 보고된다 (LDA vs BERTopic 비교, PMC 2025).
- **관능 어휘의 공출현**: "산미 적고 꾸덕해서 좋아요"처럼 한 문장에 여러 속성이 붙어 나오는 리뷰에서 LDA는 산미/질감/만족을 하나의 토픽으로 뭉치기 쉽다. BERTopic 계열은 문장 임베딩을 쓰므로 더 세밀한(fine-grained) 클러스터를 만든다는 것이 반복 관찰이다 (Sage 2026 마케팅 리서치 비교: "LDA는 coarse-grained overview, BERTopic은 fine-grained topic landscape").
- **극성·근거 부재**: LDA/BERTopic 모두 "어떤 속성이 언급되었는가"까지만 준다. "어떻게 평가했는가(극성/강도)"와 "어느 문장이 근거인가"는 별도의 ABSA 단계가 필요하다. 즉 토픽 모델은 **taxonomy 유도용**이지 최종 추출기가 아니다.
- **일관성 지표는 데이터 의존**: Belgian Dutch 일기 데이터에서는 LDA c_v 0.543 vs BERTopic 0.341로 LDA가 높았고 (arXiv 2504.14707), Hindi 짧은 텍스트에서는 BERTopic이 평균 19.8% 높았다 (arXiv 2501.03843). "BERTopic이 무조건 낫다"가 아니라 **짧은 리뷰 + 의미 클러스터가 필요하면 BERTopic/LLM 계열**이 정답이라는 것이 2025년 가이드다 (Chamomile AI 개요).

### 1.2 후보 기법 비교

| 기법 | 원리 | 한국어 지원 | 짧은 문장 민감도 | 토크나이저 필요 | 산출물 | 비용/노력 |
|---|---|---|---|---|---|---|
| **LDA** | BoW + Dirichlet | 형태소 분석 필수 | 매우 취약 | kiwi/mecab 필수 | 단어 리스트 토픽 | 낮음 / 해석 노동 큼 |
| **BERTopic** | 문장 임베딩 → UMAP → HDBSCAN → c-TF-IDF | 임베딩 모델만 다국어면 OK. **c-TF-IDF 표현은 CountVectorizer가 공백 분리라 한국어엔 kiwipiepy 명사 추출 토크나이저 주입 필요** (wikidocs 한국어 BERTopic) | 짧은 텍스트에 강한 편이나 HDBSCAN outlier(-1) 비율이 20–40% 나올 수 있음 | 표현 단계만 | 클러스터 + 키워드 (+LLM 라벨) | 낮음. GPU 없이도 27k 임베딩 가능 |
| **Top2Vec** | doc2vec/임베딩 → UMAP → HDBSCAN, centroid 근접 단어 | 동일 | 유사, outlier 없음(전부 배정) | 없음 | 클러스터 + 단어 | 낮음. 후처리(중복 토픽 병합) 부재 |
| **KeyBERT** | 문서 vs 후보 n-gram 임베딩 유사도 | 후보 n-gram 생성에 형태소 분석 필요 | 문서 단위라 리뷰 하나에서 1–3개 키워드 | 필요 | 키워드 | 낮음. taxonomy 유도용으로는 보조 |
| **BERTopic Zero-shot/Guided** | 미리 준 라벨(예: 산미, 단맛)과 임베딩 코사인 임계로 배정 + 나머지는 클러스터링 | 동일 | 라벨 문구가 서술적일수록 좋음 | 표현 단계만 | 사전 라벨 + 신규 토픽 | 낮음. **가설 taxonomy 검증에 적합** |
| **TopicGPT** (NAACL'24) | LLM이 문서 샘플에서 토픽 생성 → 정제 → 배정 | 프롬프트만 한국어면 OK | 강함 (문맥 이해) | 없음 | 자연어 라벨+설명 | 중간. Wikipedia/Bills에서 purity 0.74 vs 최강 베이스라인 0.64 |
| **TnT-LLM** (MS, KDD'24) | 1단계: LLM이 샘플을 요약→반복 정제해 taxonomy 생성. 2단계: LLM이 라벨링해 경량 분류기 학습·배포 | 동일 | 강함 | 없음 | taxonomy + 경량 분류기 | 중간. Bing Copilot 의도 분류에 적용 |
| **QualIT** (Amazon, 2024) | LLM 키프레이즈 추출 → 임베딩 → 2단계 클러스터링(주제/하위주제), 일관성 낮은 문서 필터 | 동일 | 강함 | 없음 | 계층 토픽 | 중간. 20NG에서 coherence 70% vs BERTopic 65%/LDA 57%, diversity 95.5% vs 85%/72% |
| **Opinion-unit 추출 → 클러스터링** (TopicImpact 2025) | LLM이 리뷰를 "발화 단위(발췌+감성)"로 쪼갠 뒤 그 단위를 임베딩·클러스터링 | 동일 | **가장 적합** (한 리뷰의 다속성 분리) | 없음 | 속성 후보 + 극성 동시 | 중간 |

### 1.3 한국어 임베딩 모델 선택
- **KURE-v1** (고려대, bge-m3를 한국어 2M query-doc 쌍으로 파인튜닝, 1024차원, 8192 토큰, MIT): 한국어 retrieval 벤치마크 8종 평균에서 1위(Recall@1 0.526, NDCG 0.606). **bge-m3-ko**(dragonkue) 0.524/0.604, **bge-m3** 0.518/0.598로 근소 차이 (KURE GitHub). MTEB-ko 리더보드에서는 순위가 다르게 집계되기도 하니(KURE 5위, bge-m3 11위 등) 과신하지 말 것.
- 실무적 함의: 세 모델 모두 "충분히 좋다". 클러스터링·유사도 매핑용이라면 KURE-v1 또는 bge-m3 하나를 고정하고, 임베딩 텍스트를 "리뷰 원문"이 아니라 **LLM이 정규화한 opinion unit 문장**("산미가 약해서 좋다")로 바꾸는 편이 클러스터 품질에 더 크게 기여한다 (Soft-prompted semantic normalization 계열 연구가 같은 논리).
- multilingual-e5-large도 무난하나 한국어 특화 파인튜닝 모델이 도메인 텍스트에서 더 견고하다는 보고가 있다 (TWICE, ICLR'25 금융 도메인).

### 1.4 형태소 분석기
- BERTopic/LDA/KeyBERT의 **표현·후보 생성 단계**에만 필요. LLM 추출 경로에는 불필요.
- **kiwipiepy**: 설치가 쉽고(pip), C++ 구현으로 빠르며 웹 텍스트 정확도 ~87%, 격식체 ~94% (Kiwi GitHub). 사용자 사전 등록이 쉬워 "꾸덕", "그릭" 같은 신조어를 명사로 고정 가능.
- **mecab-ko**: 가장 빠르지만 설치·사용자사전 비용(word cost) 조정이 번거로움. PoC에서는 kiwipiepy 권장.

### 1.5 LLM 기반 topic modeling의 알려진 위험
- **granularity 불안정 + near-duplicate 토픽** 남발, **hallucinated topic**(문서에 없는 주제 생성) — 지시문 준수율(Instruction Adherence Rate) 지표와 파인튜닝으로 완화 (arXiv 2405.00611). "카테고리를 지정하면 오히려 factuality가 떨어질 수 있다"는 관찰도 있다 (arXiv 2406.00697).
- 대응: (a) 토픽 생성은 샘플(1–3k)에서만, (b) 생성된 토픽을 **임베딩 유사도로 병합**(threshold 0.85 내외), (c) 최종 taxonomy는 사람이 15–25개로 확정. PoC에서 taxonomy는 목적이 아니라 수단이므로 여기서 완벽을 추구하지 말 것.

---

## 2. ABSA: 리뷰 → (aspect, opinion, polarity, span)

### 2.1 (a) 지도학습 인코더 (KLUE-RoBERTa / KoELECTRA / KcELECTRA, PyABSA, InstructABSA, ACOS/ASQP)
- **AI Hub '속성기반 감정분석 데이터'(dataSetSn=71603)**: 2022 구축, 2023-12 갱신, **250,312건**(쇼핑몰 리뷰 225,300 = 90%, SNS 25,012). 도메인은 **패션, 화장품, 가전, IT기기, 생활용품 5개** — **식품은 없다**. 속성 카테고리 예: 착용감, 디자인, 가격, 기능, 소재, 활용성. span 단위 태깅, JSON/TXT. **내국인만 신청 가능**, AI-Hub 이용약관(연구·비영리 중심, 재배포 제한). → 스키마 참고와 사전학습(pre-fine-tune)에는 쓸 수 있으나 요거트 관능 속성(산미/질감)은 라벨이 없어 **그대로는 못 쓴다**.
- **CARBD-Ko** (2024, arXiv 2402.15046): 한국어 aspect-level 감성 벤치마크, 학습 10,586건, 영화·쇼핑 도메인. 특징: aspect-agnostic 극성 P와 aspect 문맥 극성 P′를 이중 태깅, **-3..+3 7점 강도**. kr-electra/kc-electra 등 Siamese 베이스라인이 P 79.8%, P′ 85.5%, 둘 다 맞추기 74.1%. "언어모델이 문맥에 따라 감성값을 동적으로 조정하는 데 여전히 약하다"는 결론. 연구 목적 공개.
- **영어 벤치마크에서의 파인튜닝 vs LLM**: SemEval-2014 joint ATE+ATSC에서 InstructABSA(T5 200M) F1 79.3; GPT-3.5 zero-shot 64.4, 6-shot 65.7; **GPT-4 zero-shot 57.6, 6-shot 71.3**; **파인튜닝 GPT-3.5 83.8** (Simmering & Huoviala 2023). ASQP 4-tuple에서는 Gemma-3-27B 50-shot+self-consistency F1 51.5 vs 파인튜닝 MVP 60.4 (Rest16); TASD 68.9 vs 72.8 (arXiv 2502.13044, 2025). 즉 **"벤치마크 정답 규칙"에 맞추는 데는 파인튜닝이 앞서고, few-shot LLM은 5–10pt 뒤진다.**
- 그러나 같은 논문의 오류 분석이 중요하다: LLM의 FP 대부분은 "정답셋에 없는 aspect를 뽑음"(GPT-4 752 FP 중 415)이었고, 이는 벤치마크가 명사구만 aspect로 인정하기 때문. "It is extremely fast" → speed/performance를 뽑는 식으로 **실무에서는 오히려 원하는 동작**이다. 진짜 조작(made-up term)은 GPT-4 9건/1,572문장(0.6%), GPT-3.5 34건(2.2%), 파인튜닝 2건.
- 한국어 특화 인코더는 학습 데이터가 있어야만 의미가 있다. 우리 도메인 gold 라벨(수백 건)로는 KcELECTRA 파인튜닝이 불안정하고, 관능 속성 20여 개 × 극성 × span을 모두 학습시키기엔 데이터가 부족하다. **PoC 초기에는 부적합, 3단계(증류)에서 재검토.**

### 2.2 (b) LLM zero/few-shot 구조화 추출 (권장 주경로)
- 근거: 텍스트 분류 전반 비교에서 "zero-shot LLM은 **감성 분류**에서는 잘하지만 다른 과제에선 뒤진다"(arXiv 2502.11830) — 우리 과제는 감성+추출 혼합이라 few-shot + 명시적 스키마 + 근거 span 검증이 필요. 다국어 zero-shot ABSA 평가에서 "단순 zero-shot 프롬프트가 복잡한 CoT/self-debate보다 종종 낫다"는 관찰(IJMLC 2025)도 있어 프롬프트는 단순·명세형으로.
- **출력 스키마 예시** (Claude structured outputs / OpenAI JSON schema, `additionalProperties:false`):
  ```json
  {"review_id":"...", "usable":true,
   "units":[{"aspect":"산미|단맛|질감_꾸덕함|물기_유청|뒷맛|인공적_단맛|가성비|용량|재구매|용도_아침|용도_운동후|기타",
             "aspect_free":"", "polarity":"pos|neg|neu|mixed", "intensity":-2,
             "comparative":false, "evidence":"원문에서 그대로 복사한 부분 문자열"}]}
  ```
  `evidence`가 원문 substring인지 코드로 검증 → 아니면 폐기·재시도(hallucination guard). `intensity`는 -2(매우 부정)…+2(매우 긍정), "덜 시다"는 산미 강도 -1(약함)+극성 pos 같은 식으로 **속성 강도(level)와 만족 극성(polarity)을 분리**할지 초기에 결정(§3).
- **모델·가격 (2026-08 공식 문서)**  
  Claude: Sonnet 5 $2/$10 (표준가로 확정), Sonnet 4.6 $3/$15, Haiku 4.5 $1/$5, Opus 5 $5/$25; **Batch API 50% 할인**; 캐시 읽기 0.1×, 5분 캐시 쓰기 1.25× (platform.claude.com/docs/en/about-claude/pricing). 주의: Claude 4.7 이후 토크나이저는 같은 텍스트에 ~30% 더 많은 토큰(Sonnet 5 포함), 프롬프트 캐시 최소 길이는 Sonnet 5 1,024토큰(Haiku 4.5는 4,096) → **600토큰 지시문은 캐시되지 않는다**. 리뷰를 20개씩 묶어 호출하면 지시문 비용이 자연히 상각된다.  
  OpenAI: gpt-5-nano $0.05/$0.40, gpt-5-mini $0.25/$2.00, gpt-5.4-mini $0.75/$4.50, gpt-5 $1.25/$10; Batch 50% (developers.openai.com/api/docs/pricing).
- **27k 리뷰 비용 추정** (리뷰 60토큰 + 지시문 600토큰, 출력 JSON 평균 150토큰 가정)

  | 설계 | 입력 토큰 | 출력 토큰 | Sonnet 5 | Sonnet 5 Batch | Haiku 4.5 | Haiku Batch | gpt-5-mini | gpt-5-mini Batch | gpt-5-nano Batch |
  |---|---|---|---|---|---|---|---|---|---|
  | 리뷰 1건/호출 | 17.8M | 4.05M | $76 | **$38** | $38 | $19 | $12.6 | $6.3 | $1.3 |
  | 리뷰 20건/호출 (1,350 호출) | 2.4M | 4.05M | $45 | **$23** | $23 | $11 | $9 | $4.5 | $0.9 |

  Sonnet 5는 한국어에서 토큰이 ~30% 늘 수 있어 상한 ×1.3(≈$30–50). 발견 단계 샘플(2k건), 정규화, LLM judge(1k건)까지 합쳐도 **전체 $50–100 이내**. 비용은 병목이 아니고, **품질 검증 설계와 taxonomy 결정이 병목**이다.
- 모델 선택 지침: 관능 표현의 함축("물 많이 생겨요"=유청 분리 부정, "생각보다 안 시어요"=산미 약함·긍정 가능)을 다루려면 Haiku급보다 Sonnet급이 안전. 방법: 300건 gold에서 Haiku 4.5 vs Sonnet 5(또는 gpt-5-mini) A/B → F1 차이가 3pt 이내면 싼 모델로 전량 처리.

### 2.3 (c) 하이브리드: LLM이 시드 라벨링 → 소형 분류기로 증류
- 증거: LLM 해석을 활용해 220M 소형 모델을 학습시키면 zero-shot 세분화 감성에서 F1 +6.0%p, **교사를 넘어서기도** 함 (arXiv 2412.18552). "여러 LLM에서 만든 합성 데이터로 학습한 분류기가 zero-shot 오픈 LLM보다 낫다" (arXiv 2502.11830). TnT-LLM 2단계도 동일 철학. SetFit은 몇 십 개 예시로 문장 분류에 강하지만 **10개 이상 클래스에서 학습이 급격히 무거워진다**는 보고가 있어(2502.11830 각주), 20여 aspect × 극성이면 SetFit보다 KcELECTRA/KLUE-RoBERTa 다중라벨 파인튜닝이 낫다.
- 언제 필요한가: (i) 리뷰가 지속 유입되어 매일 재추출해야 할 때, (ii) 서비스 응답 경로에서 실시간 추출이 필요할 때, (iii) 외부 API 의존을 줄여야 할 때. **PoC 4–6주 안에서는 선택 사항**(주 5–6에 여유 있으면).

### 2.4 (d) 품질 지표
- **사람 gold 세트**: 층화 샘플 300–500 리뷰(상품/길이/평점 층화), 2인 이중 라벨 → 사람-사람 κ 보고. κ 0.6–0.8 substantial, >0.8 strong이 통상 기준 (LLM-as-judge 합의지표 리뷰, arXiv 2606.00093).
- **추출 지표**: unit 단위 P/R/F1(aspect 일치 + 극성 일치), 근거 span의 substring 검증률, **hallucination율**(evidence가 원문에 없거나 aspect가 evidence로 지지되지 않는 비율; 참고치: GPT-4 made-up 0.6%, GPT-3.5 2.2%), 암시적 aspect 재현율(LLM이 특히 약한 지점: opinion term 식별 F1 < 극성 F1 90%+ — 2502.13044).
- **LLM judge**: gold 없는 나머지에 대해 "evidence가 aspect·극성을 지지하는가?" 이진 판정을 상위 모델(Sonnet 5)로 실행하고, gold 300건에서 judge-사람 κ를 먼저 측정(κ<0.6이면 rubric 수정). 한 사례에서 hallucination judge는 recall 92%/precision 80%/κ 0.46이었다 — judge도 캘리브레이션 없이는 못 믿는다.

---

## 3. Aspect 정규화(canonicalization), 강도, 부정, 한국어 관능 어휘

- **2단 스키마**: 추출 시 `aspect`는 **폐쇄 enum + `기타`**, `aspect_free`에 자유 문구. `기타`만 사후 정규화 → (1) KURE-v1 임베딩으로 enum 정의문과 코사인 유사도 ≥ 0.75면 자동 매핑, 0.6–0.75는 LLM에게 "다음 중 하나 또는 NEW"로 재질의, 미만은 주 1회 사람이 클러스터 보고 taxonomy 갱신 (Hybrid embedding-LLM taxonomy 연구, EDC의 정의문 기반 canonicalization과 같은 패턴). 동의어 표는 LLM에게 생성시켜 사람이 승인.
- **강도 vs 극성 분리**: "덜 시다"(산미 level 낮음)와 "안 시다"(산미 거의 없음)는 level 축, "시어서 좋다/싫다"는 polarity 축이다. 큐레이터가 "산미 약한 것 찾으시면 A, 톡 쏘는 걸 원하시면 B"처럼 말하려면 **level(-2..+2)과 polarity를 별도 필드**로 두는 것이 맞다. CARBD-Ko가 aspect-agnostic 극성과 문맥 극성을 분리해 7점 척도로 둔 것도 같은 문제의식이며, "모델이 문맥에 따른 값 조정에 약하다"는 결과는 **LLM 추출에서도 이 두 축을 명시적으로 프롬프트에 정의·예시**해야 함을 시사한다.
- **부정·수식**: 한국어는 형태소 의존 chunk가 부정 범위를 한정하고(별로/안/못/-지 않다/-ㄹ 것 같지 않다), 강도 부사(엄청/좀/살짝/덜/너무)가 극성과 강도를 동시에 바꾼다. 규칙 기반보다 LLM few-shot 예시(부정 8–10개, 비교 표현 5개: "다른 브랜드보다 덜 달아요")를 넣는 것이 현실적. `comparative:true` 플래그로 타사 비교 문장은 집계에서 가중 축소.
- **관능 어휘 사전**: 꾸덕/되직/걸쭉/크리미/부드럽/묵직 (질감), 유청/물/수분/묽 (물기), 시큼/새콤/톡 쏘/산미 (산미), 인공/설탕맛/감미료/뒷맛 (인공적 단맛·뒷맛). 이 사전은 (a) BERTopic seed_words/guided 리스트, (b) 프롬프트 예시, (c) 정규화 동의어 표 세 곳에서 재사용. 초안은 LLM으로 만들고 사람이 20분 검수.

---

## 4. 추출 전 리뷰 품질 필터링

- 컬리 자체 사례: 컬리 기술블로그(2024) "LLM Application 구축 도전기(리뷰)"는 리뷰 요약 전에 LLM으로 **(1) 최신성 (2) 무관 상품 언급 제외 (3) 과도한 부정 제외 (4) '맛있어요' 수준을 넘는 정보 밀도** 4개 게이트를 CoT로 단계 검증하고 판정 근거를 출력하게 했다 — 우리 데이터의 출처가 컬리이므로 동일 프레임을 쓰면 설명이 쉽다 (단, 우리는 부정 리뷰를 **제외하지 않고** 살려야 트레이드오프 설명이 가능하다).
- **규칙(비용 0)**: 길이 < 8자, 이모지/특수문자만, 동일 텍스트 완전중복(해시). 배송·포장 전용은 키워드 사전("배송/포장/아이스팩/새벽/박스/파손/도착") + "맛/식감/산미/단맛…" 관능 키워드 부재 조합으로 1차 분류. 정확도 확인은 200건 수기.
- **near-duplicate**: 27k면 임베딩 전량 코사인(27k×27k 정도는 numpy로 가능) 또는 MinHash. 실무 임계: MinHash Jaccard 0.8, 임베딩 코사인 0.85–0.92 이상은 템플릿/복붙 (SEO·데이터 dedup 실무 가이드). 동일 사용자·동일 문장 반복(체험단 템플릿)도 여기서 걸린다.
- **인센티브/체험단**: 영어권 연구는 짧은 길이, 사진 과다, 평점 균질성, 갑작스러운 유입 급증을 특징으로 잡고 분류기를 만든다 (ICWSM 2025 "Characterizing and Detecting Incentivized Reviews"). 한국어 특화 논문은 찾지 못했다. PoC에서는 "적립금/이벤트/체험단/제공받아" 키워드 + 상품별 일자 급증 규칙 정도로 플래그만 달고, 집계 가중치 0.5로 낮추는 선에서 처리.
- **소형 분류기**: 규칙으로 못 거르는 "정보 없음 리뷰"는 LLM이 `usable`을 함께 출력하게 하고(추가 비용 거의 0), 이후 필요하면 그 라벨로 KcELECTRA 이진 분류기를 증류.

---

## 5. 상품 단위 프로파일로 집계

- **Amazon "Customers say"/review highlights**의 공개된 규칙: 인증 구매 리뷰만 사용, **"여러 고객이 같은 의견을 공유할 때만" 하이라이트 생성**(언급 수 임계치), 속성 칩 클릭 시 **언급 수와 긍/부정 비율, 발췌문**을 보여주고, 초록 체크(우세 긍정)/주황 마이너스(우세 부정)/회색(혼재)로 3단계 표시 (aboutamazon.com 2024). 모델 세부는 비공개. **네이버**는 키워드→테마 분류→짧은/무의미 문장 필터→유사 문장 클러스터링→HyperCLOVA 한 줄 생성→클린봇 검수 4단계(2021, 언론 보도), **쿠팡**은 2025-09 가전 카테고리부터 "가장 많이 언급된 긍/부정 포인트" 요약을 시범 도입(ZDNet). 세 곳 모두 "빈도 임계 + 극성 비율 + 발췌"라는 같은 골격이다.
- **점수 설계**(상품 p, 속성 a):
  - n = 언급 unit 수(가중치: 인센티브 플래그 0.5, comparative 0.7, near-dup 병합 후), pos/neg 수.
  - `net = (pos−neg)/(pos+neg)`, **Wilson 하한**으로 신뢰구간(Evan Miller): p̂=pos/(pos+neg), 95% 하한이 0.5를 넘으면 "우세 긍정" 등 3단계 배지 → Amazon과 동일한 UX.
  - **베이지안 수축**: 리뷰 27건짜리 상품이 상품평 992건짜리와 같은 잣대로 비교되지 않게, 카테고리(그릭요거트 전체) 사전분포 Beta(α,β)=(k·p̄, k·(1−p̄)), k≈10을 두고 사후평균 사용. 표시 최소 언급 수 3(Amazon의 "multiple customers").
  - **강도 프로파일**: level 평균과 표준편차(산미 -2..+2)를 별도로 — 큐레이터가 "산미 약함(−1.3, n=41)"처럼 인용.
  - **최신성**: 지수 감쇠 w=e^{−λt}(반감기 12개월 정도)를 옵션으로. 식품은 레시피 변경이 잦아 유효하나, 언급 수가 적은 상품에서는 감쇠가 신뢰도를 더 깎으므로 n<10이면 감쇠 off.
  - **근거 문장 선택**: 각 (p,a,polarity)마다 evidence 상위 3개를 임베딩 중심성(centroid 근접) + 길이 15–60자 + 중복 제거로 고른다. 큐레이터 답변은 이 3개만 인용.

---

## 6. 4–6주 학생 PoC 권고 파이프라인

### 6.1 단계
1. **W1 데이터 정리·필터** — 규칙 필터, 해시/임베딩 dedup(KURE-v1), 층화 샘플 300건 gold 라벨 가이드 작성(2인). 산출: `reviews_clean.parquet`, 필터 통계.
2. **W1–2 Aspect 발견** — 2,000건 층화 샘플에 Sonnet 5로 **개방형 opinion-unit 추출**(aspect_free, polarity, evidence) → unit 문장 임베딩 → HDBSCAN(min_cluster_size≈15) → 클러스터별 LLM 라벨·정의문 → **사람이 15–25개 taxonomy 확정**(정의, level/polarity 축, 예시 3개). 교차검증으로 BERTopic(kiwipiepy 명사 토크나이저, guided seed = 가설 속성)을 돌려 놓친 속성 확인. 산출: `taxonomy.yaml`.
3. **W2–3 전량 구조화 추출** — 확정 스키마로 Batch API(리뷰 20건/요청, JSON schema, evidence substring 검증, 실패 재시도). 300 gold로 Haiku 4.5 vs Sonnet 5 A/B 후 모델 확정. 산출: `units.parquet` (27k 리뷰 → 예상 4–6만 unit).
4. **W3 정규화** — `기타` 재매핑(임베딩 임계 → LLM 재질의 → 사람 검토), 동의어 표 확정.
5. **W4 집계·평가** — 상품×속성 프로파일(Wilson/베이지안/level), evidence 상위 3 선정. 평가: gold F1·hallucination율·κ, LLM judge 1k건, 상품 10개 프로파일 수기 점검. 산출: `product_profiles.json`, 평가 리포트.
6. **W5–6 (선택)** — 큐레이터 연동(인용 포맷), 증류 실험(KcELECTRA 다중라벨 or SetFit for `usable`), 재실행 자동화.

### 6.2 사람이 개입하는 지점
taxonomy 확정(W2), gold 300건(W1–2), `기타` 클러스터 검토(W3), 상품 프로파일 스팟체크(W4), judge rubric 캘리브레이션(W4).

### 6.3 기법 비교표

| 기법 | 한국어 지원 | 비용(27k) | 품질(우리 과제) | 노력 | 설명가능성(근거 인용) | 판정 |
|---|---|---|---|---|---|---|
| LDA | 형태소 필수 | ~0 | 낮음(짧은 문장, 극성 없음) | 낮음 | 없음 | 제외 |
| BERTopic(+kiwi, guided) | 좋음 | ~0 | 중간(발견용) | 낮음 | 클러스터 예문 | **발견 보조** |
| TopicGPT/TnT-LLM/QualIT류 | 좋음 | $5–15(샘플) | 높음(라벨·정의 제공) | 중간 | 정의문 | **발견 주경로**(opinion-unit 변형) |
| LLM 구조화 추출(Sonnet/Haiku/gpt-5-mini, Batch) | 좋음 | $10–50 | 높음(few-shot F1 영어 71 수준, 실무 FP 대부분은 유용한 확장) | 중간 | **evidence span 필수→최고** | **추출 주경로** |
| 지도 인코더 파인튜닝(KcELECTRA 등) | 좋음(데이터 필요) | GPU 시간 | 라벨 있으면 높음, 없으면 불가 | 높음 | span 있음 | PoC 후반 선택 |
| InstructABSA/PyABSA 사전학습 | 영어 중심 | 낮음 | 한국어 관능 도메인엔 미검증 | 중간 | span | 제외 |
| 하이브리드(LLM 라벨→증류) | 좋음 | LLM 라벨링 비용 + 학습 | 교사 근접/초과 사례 있음 | 중간 | span | 반복 운영 시 |
| 집계(Wilson/베이지안/최신성) | 무관 | 0 | — | 낮음 | 언급 수·비율 노출 | 필수 |

### 6.4 불확실성(정직하게)
- 한국어 **식품 관능 리뷰**에 대한 LLM ABSA F1 공개 수치는 찾지 못했다. 영어 벤치마크(few-shot GPT-4 71 vs 파인튜닝 84)를 그대로 옮길 수 없고, 관능 표현의 함축 때문에 더 낮을 수도, 벤치마크 규칙 제약이 없어 더 높을 수도 있다 → **gold 300건이 필수**다.
- 컬리 리뷰의 배송·포장 비중과 정보 밀도는 실제 데이터를 봐야 안다. 필터 후 유효 unit이 상품당 몇 개 남는지가 프로파일 신뢰도를 좌우한다(리뷰 27건짜리 상품은 프로파일이 거의 비게 될 것).
- Sonnet 5 한국어 토큰 팽창(~30%)과 출력 길이는 실제 100건 파일럿으로 재측정해야 한다.
- 인센티브/체험단 탐지의 한국어 근거 연구는 부재 → 규칙 플래그 수준으로만.
- LLM judge는 사람 κ 측정 없이는 신뢰할 수 없다(사례 κ 0.46).

---

## 출처

- Simmering & Huoviala, "Large language models for aspect-based sentiment analysis" (2023) — https://arxiv.org/abs/2310.18025 (F1: GPT-4 0-shot 57.6 / 6-shot 71.3, ft-GPT-3.5 83.8, InstructABSA 79.3, 오류 분석·비용표)
- "Do we still need Human Annotators? Prompting LLMs for ASQP" (2025) — https://arxiv.org/abs/2502.13044
- Doi et al., "Comprehensive Evaluation of LLMs for Topic Modeling" (2024) — https://arxiv.org/abs/2406.00697
- "Addressing Topic Granularity and Hallucination in LLMs for Topic Modelling" (2024) — https://arxiv.org/abs/2405.00611
- Pham et al., "TopicGPT" (NAACL 2024) — https://aclanthology.org/2024.naacl-long.164/
- Wan et al., "TnT-LLM: Text Mining at Scale with LLMs" (KDD 2024) — https://arxiv.org/abs/2403.12173
- Kapoor et al., "QualIT: LLM Enhanced Topic Modeling" (Amazon, 2024) — https://arxiv.org/abs/2409.15626 / https://www.amazon.science/blog/unlocking-insights-from-qualitative-text-with-llm-enhanced-topic-modeling
- "TopicImpact: Opinion Units for Topic Modeling and Star-Rating Prediction" (2025) — https://arxiv.org/abs/2507.13392
- LDA vs BERTopic (PMC 2025) — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11906279/
- Mishra, "Comparative Analysis of BERTopic Versus LDA in Marketing Research" (Sage 2026) — https://journals.sagepub.com/doi/10.1177/14413582251399667
- "Evaluating BERTopic on Open-Ended Data (Belgian Dutch)" — https://arxiv.org/abs/2504.14707 ; "BERTopic for Hindi Short Texts" — https://arxiv.org/abs/2501.03843
- Chamomile AI, Topic Modeling overview 2025 — https://chamomile.ai/topic-modeling-overview/
- BERTopic docs: Guided — https://maartengr.github.io/BERTopic/getting_started/guided/guided.html ; Zero-shot — https://maartengr.github.io/BERTopic/getting_started/zeroshot/zeroshot.html
- 한국어 BERTopic (kiwipiepy 토크나이저) — https://wikidocs.net/162079 ; Kiwi — https://github.com/bab2min/Kiwi
- KURE 벤치마크 — https://github.com/nlpai-lab/KURE ; Korean MTEB 리더보드 — https://github.com/OnAnd0n/ko-embedding-leaderboard ; TWICE (ICLR 2025) — https://arxiv.org/abs/2502.07131
- AI Hub 속성기반 감정분석 데이터(71603) — https://www.aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&dataSetSn=71603
- CARBD-Ko (2024) — https://arxiv.org/abs/2402.15046
- "Text Classification in the LLM Era — Where do we stand?" (2025) — https://arxiv.org/abs/2502.11830
- "Distilling Fine-grained Sentiment Understanding from LLMs" (2024) — https://arxiv.org/abs/2412.18552
- 다국어 zero-shot ABSA 평가 (IJMLC 2025) — https://link.springer.com/article/10.1007/s13042-025-02711-z
- "From Annotation to Adaptation" (NAACL SRW 2025) — https://arxiv.org/abs/2503.20715
- "Agreement Metrics for LLM-as-Judge Evaluation" (2026) — https://arxiv.org/abs/2606.00093
- Anthropic 가격 — https://platform.claude.com/docs/en/about-claude/pricing ; Structured outputs — https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- OpenAI 가격 — https://developers.openai.com/api/docs/pricing
- Amazon review highlights — https://www.aboutamazon.com/news/retail/amazon-ai-generated-review-highlights ; https://www.aboutamazon.com/news/amazon-ai/amazon-improves-customer-reviews-with-generative-ai
- 네이버 AI 리뷰 요약 4단계 — https://www.bloter.net/news/articleView.html?idxno=40946 ; 쿠팡 AI 리뷰 요약 — https://zdnet.co.kr/view/?no=20250916155712
- 컬리 기술블로그, "LLM Application 구축 도전기 (feat. 리뷰) 1부" (2024) — https://helloworld.kurly.com/blog/2024-review-llm-application/
- Evan Miller, "How Not To Sort By Average Rating" — https://www.evanmiller.org/how-not-to-sort-by-average-rating.html
- 인센티브 리뷰 탐지 (ICWSM 2025) — https://ojs.aaai.org/index.php/ICWSM/article/download/35877/38031/39945
- MinHash/임베딩 near-duplicate 임계 실무 — https://mbrenndoerfer.com/writing/minhash-algorithm-jaccard-similarity-lsh-deduplication ; https://www.72technologies.com/blog/near-duplicate-programmatic-pages-similarity-pipeline
- Top2Vec vs BERTopic — https://www.kdnuggets.com/2023/01/topic-modeling-approaches-top2vec-bertopic.html
- Hybrid embedding-LLM taxonomy induction — https://www.tib-op.org/ojs/index.php/ocp/article/download/2896/2944
