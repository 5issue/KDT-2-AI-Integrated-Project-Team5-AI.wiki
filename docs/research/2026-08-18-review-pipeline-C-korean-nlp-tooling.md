> **출처·상태**: 리서치 에이전트(Claude, 2026-08-18) 생성 원문. 사용자가 작성·검토한 문서가 아니며, 종합·판단은 [`../architecture/kurly-personal-food-curator-design-v3-review-pipeline.md`](../architecture/kurly-personal-food-curator-design-v3-review-pipeline.md)에 있다. 주제: 한국어 리뷰 NLP 툴링·모델·데이터·비용. 인용 수치·가격은 조사 시점 기준이며 사용 전 원 출처 재확인 필요.

# 리서치 C — 한국어 리뷰 NLP 툴링·모델·데이터·비용 (2026-08 기준)

대상: 그릭요거트 136개 상품, 짧은 한국어 소비자 리뷰 ~27,000건 PoC.
파이프라인: 저정보 리뷰 필터 → 관능/정성 속성(aspect)+극성+근거 span 추출 → 속성 정규화(canonicalize) → 근거 문장 임베딩(검색/클러스터링) → (선택) 소형 분류기 파인튜닝.
팀 제약: Python 3.11, 학생팀, Mac 노트북(GPU 없음), Colab/클라우드 GPU 단기 대여 가능, Anthropic/OpenAI API 보유.

> 가격·벤치마크 수치는 2026-08 조회 기준. 공식 페이지 URL을 각 항목에 병기했다. 벤치마크는 벤치 구성·시점에 따라 순위가 뒤집히므로 "동일 급"으로 읽는 것이 안전하다.

---

## 0. 한 줄 결론

- **전처리**: `kiwipiepy`(Kiwi) 단일 스택 — 오타 교정·문장 분리·띄어쓰기·이모지 태그가 한 패키지에 있고 Apple Silicon wheel이 제공된다. mecab-ko는 속도만 우위, KoNLPy Okt는 비권장. LLM 추출 단계에는 형태소 분석이 필요 없다(서브워드).
- **추출(ABSA)**: API LLM 배치가 정답. **Claude Haiku 4.5 + Batch API + prompt caching**(추정 $15–20/27k건) 또는 GPT-5-mini/nano·Gemini 2.5 Flash-Lite(추정 $1–7). 로컬 7–8B(Mac)는 하루 이상 걸려 PoC 일정에 부적합; 필요하면 Colab/L4·A100에 vLLM으로 1–3시간.
- **임베딩**: 로컬 무료 `nlpai-lab/KURE-v1`(bge-m3 파인튜닝, MIT, 1024d) 또는 `dragonkue/snowflake-arctic-embed-l-v2.0-ko`(Apache-2.0). API가 편하면 `voyage-3.5`(무료 2억 토큰) 또는 `text-embedding-3-large`($0.13/M).
- **리랭커**: `dragonkue/bge-reranker-v2-m3-ko`(로컬) / Cohere Rerank 3.5($2/1k searches).
- **분류기**: 라벨이 수백 건이면 SetFit + 한국어 ST(KURE/ko-sroberta), 수천 건이면 `beomi/KcELECTRA-base`(댓글체 특화, MIT) 또는 `klue/roberta-base` 파인튜닝. Colab T4에서 30분 내.
- **골드/평가 데이터**: AI Hub 「속성기반 감정분석 데이터」는 **식품 미포함**(패션·화장품·가전·IT·생활용품)이라 직접 활용은 어렵고 스키마 참고용. 식품 도메인 ABSA는 `Multilingual-NLP/M-ABSA`(ko, food/restaurant, Apache-2.0)가 유일한 공개 대안. 골드는 결국 자체 라벨링(200–500 문장)이 필요.

---

## 1. 한국어 텍스트 전처리 (2026)

### 1.1 형태소 분석기 비교

| 도구 | 성격 | 정확도/속도 (출처) | 구어체·오타 | Mac 설치 | 라이선스 | 판단 |
|---|---|---|---|---|---|---|
| **kiwipiepy (Kiwi 0.22.x, CoNg 모델)** | C++ 자체 LM + skip-bigram | 웹텍스트 ~87%, 문어 ~94% 형태소 정확도; 오타교정 켜면 평균 0.89+ ([Kiwi README](https://github.com/bab2min/kiwi)) | 내장 오타 사전(인터넷 어미 변형), `normalize_coda`(ㅋㅋ/ㅠㅠ 처리), `W_EMOJI` 태그(0.18+), 사용자 사전, 방언 | `pip install kiwipiepy` — macOS 11+ arm64 wheel 제공 ([PyPI](https://pypi.org/project/kiwipiepy/)) | LGPL v3 | **1순위** |
| mecab-ko + mecab-ko-dic | 사전 기반, 최고 속도 | 속도 1위(Mecab > Khaiii > Komoran > Okt > Kkma) ([Kiwi 블로그](https://lab.bab2min.pe.kr/kiwi/281)) ; Rust 재구현은 ~680K tok/s 주장 ([hephaex/mecab-ko](https://github.com/hephaex/mecab-ko)) | 오타·신조어에 약함, 띄어쓰기 오류에 취약 | `python-mecab-ko` wheel(macOS arm64) ([docs](https://python-mecab-ko.readthedocs.io/en/latest/install/)) | GPL/LGPL/BSD 3중 | 대량 BM25 토크나이징용 대안 |
| KoNLPy Okt/Kkma/Komoran | JVM 기반 | 느림, Okt는 정규화 기능은 있으나 정확도 낮음 | Okt `norm=True`로 ㅋㅋ 등 정규화 | JDK 필요, arm64에서 종종 문제 | GPL 등 | 비권장 |
| 서브워드(토크나이저 없음) | 인코더/LLM 내장 | — | KcELECTRA·bge-m3·Claude 등이 이모지·구어체를 직접 학습 | 별도 설치 無 | — | **LLM/임베딩 단계엔 이것으로 충분** |

- Kiwi 문서는 x86 SIMD 최적화가 우선이며 Apple Silicon/arm64에서는 상대적으로 느리다고 명시 ([kiwipiepy README](https://github.com/bab2min/kiwipiepy)). 27k 리뷰 규모에서는 무의미(분 단위).
- 오타 교정 옵션은 초기화 +5–10초, 문장당 처리시간 약 2배 ([kiwipiepy 문서](https://bab2min.github.io/kiwipiepy/)) — 27k건이면 여전히 수 분.

### 1.2 문장 분리 / 띄어쓰기 / 맞춤법

- **문장 분리**: Kiwi `split_into_sents`가 blogs/tweets/v_ending(구어 어미) 코퍼스 포함 8개 세트에서 정규화 F1 0.866, 트윗 0.822, 블로그 0.807. KSS(3.4.2)·KoalaNLP·Bareun 대비 빠르고(수십~수백 ms vs KSS 171초+) 정확 ([Kiwi 문장분리 벤치마크](https://github.com/bab2min/kiwipiepy/tree/main/benchmark/sentence_split)). → 리뷰처럼 마침표 없이 어미로 끝나는 텍스트에 특히 유리. **kss 대신 Kiwi 사용 권장.**
- **띄어쓰기**: Kiwi `space()`(내장). PyKoSpacing은 딥러닝 기반이나 TF 의존·유지보수 정체 ([wikidocs 정리](https://wikidocs.net/92961)). 리뷰 데이터는 오히려 "띄어쓰기 없는 원문"을 그대로 LLM/서브워드 모델에 넣는 편이 안전(자동 교정이 오류를 유발).
- **맞춤법**: `py-hanspell`은 네이버 맞춤법 검사기 웹 API를 비공식 호출하는 구조라 자주 깨짐(이슈 다수, passportKey 우회 패치 필요) ([py-hanspell issues](https://github.com/ssut/py-hanspell/issues)). 대안: Kiwi 오타 교정, `symspellpy-ko`(자모 분해 SymSpell) ([symspellpy-ko](https://github.com/HeegyuKim/symspellpy-ko)). **PoC에서는 맞춤법 교정 단계를 두지 않는 것을 권장** — LLM 추출은 오타에 강건하고, 교정이 근거 span 오프셋을 깨뜨린다.
- **이모지/ㅋㅋ/ㅠㅠ**: 정규화는 "ㅋㅋㅋㅋ→ㅋㅋ"(KcELECTRA 학습 시 사용한 방식 ([KcELECTRA 카드](https://huggingface.co/beomi/KcELECTRA-base-v2022)))로 최소화. 감성 신호이므로 삭제하지 말 것.

### 1.3 권고 전처리 파이프라인

1. 원문 보존(raw) + `unicodedata.normalize('NFC')`, 반복 자모/이모지 축약(정규식) → `norm` 컬럼.
2. Kiwi `split_into_sents`로 문장 분리, 문장별 (review_id, sent_id, char_start, char_end) 유지 → 근거 span 앵커.
3. 저정보 필터 1차: 길이<N자, 자모/이모지만, 중복(해시/MinHash), 템플릿("배송 빨라요") 규칙 + Kiwi 명사·형용사 수. 2차는 임베딩 기반 근접 중복 제거 및 LLM 판정.
4. 형태소 분석은 BM25 인덱싱·키워드 통계·정규화 사전 매칭에만 사용.

---

## 2. 파인튜닝용 한국어 인코더

| 모델 | 크기 | 학습 코퍼스 | 라이선스 | NSMC acc | 비고 |
|---|---|---|---|---|---|
| **beomi/KcELECTRA-base(-v2022/v2023)** | ~110M | 네이버 뉴스 댓글 17.3GB, 1.8억 문장(구어·이모지 보존) | MIT | 91.97 (v2022) ([HF](https://huggingface.co/beomi/KcELECTRA-base-v2022)); 91.71 (v1) ([Beomi 벤치](https://github.com/Beomi/KcBERT-Finetune)) | **리뷰 구어체에 최적**. KorNLI 82.1, KorSTS 83.7 |
| klue/roberta-base / -large | 110M / 340M | 모두의말뭉치·위키·뉴스 등 | CC-BY-SA 4.0 (KLUE 프로젝트) ([KLUE](https://github.com/KLUE-benchmark/KLUE)) | 93.38(large, Beomi 벤치 인용) | 정확도 최상, 문어체 중심, 라이선스 SA 주의 |
| monologg/KoELECTRA-base-v3 | 110M | 뉴스·위키·나무위키·모두의말뭉치 | Apache-2.0 | 90.2–90.6 | 균형형 |
| monologg/KoBigBird-base | 110M | 위 + 장문 | Apache-2.0 | — | 4096 토큰; 리뷰엔 불필요 ([논문](https://arxiv.org/pdf/2309.10339)) |
| team-lucid/deberta-v3-base-korean, kakaobank/kf-deberta-base | 180M | 각각 일반/금융 | MIT / kf-deberta 자체 | — | DeBERTa-v3가 동일 데이터에서 ModernBERT보다 샘플효율 우위 ([ACL 2025](https://aclanthology.org/2025.ijcnlp-long.164/)) |
| ModernBERT 계열 | — | 영어 중심; 다국어 커뮤니티판만 존재 ([HF 토론](https://huggingface.co/answerdotai/ModernBERT-base/discussions/60)) | Apache-2.0 | — | 2026-08 현재 공식 한국어 ModernBERT 없음 → 보류 |

- **SetFit**(sentence-transformers 대조학습 + 로지스틱 헤드): 클래스당 8개 라벨로 RoBERTa-Large 풀 파인튜닝에 근접, 다국어 ST 체크포인트면 한국어 적용 가능 ([SetFit](https://github.com/huggingface/setfit)). 백본 후보: `nlpai-lab/KURE-v1`, `jhgan/ko-sroberta-multitask`, `BM-K/KoSimCSE-roberta`. **속성 카테고리(맛/식감/산미/포장/가격…) 다중라벨과 저정보 여부 판정 같은 소량 라벨 태스크에 적합.**
- 실전 권고: (a) LLM으로 27k건 자동 라벨 → (b) 사람 검수 500–1,000문장 → (c) KcELECTRA-base 다중라벨 분류기(문장 단위, Colab T4 15–30분) → LLM 재호출 없이 신규 리뷰 처리. ABSA span 태깅(BIO)은 AI Hub 스키마를 그대로 차용 가능(§5).

---

## 3. 임베딩 / 리랭커

### 3.1 한국어 검색 벤치마크 요약

| 모델 | dim | 라이선스 | KURE 벤치 avg nDCG@10 (7~8 세트) ([KURE](https://github.com/nlpai-lab/KURE)) | Ko-embedding 리더보드 v2 (IR, mean nDCG@5/10) ([OnAnd0n](https://github.com/OnAnd0n/ko-embedding-leaderboard)) | 로컬 실행 | API 가격 |
|---|---|---|---|---|---|---|
| **nlpai-lab/KURE-v1** (bge-m3 FT) | 1024, 8192tok | MIT | **0.7277** (자체표) / 0.68678(초기표) | 80.76 (#5) | 568M, Mac에서 ST로 실행 가능 | 무료 |
| dragonkue/snowflake-arctic-embed-l-v2.0-ko | 1024 | Apache-2.0 | **0.7404** (자체표) ([HF](https://huggingface.co/dragonkue/snowflake-arctic-embed-l-v2.0-ko)) | 82.14 (#2) | 0.6B | 무료 |
| BAAI/bge-m3 | 1024 | MIT | 0.7242 | 79.3 (#8) | 568M | 무료 |
| upskyy/bge-m3-korean 등 bge-m3-ko | 1024 | MIT | ≈KURE (Recall@1 0.5236 vs 0.5264) | — | 568M | 무료 |
| intfloat/multilingual-e5-large(-instruct) | 1024 | MIT | 0.7216 / e5-large 0.658 | 77.27 (#11) | 560M | 무료 |
| Qwen/Qwen3-Embedding-0.6B/4B/8B | 1024/2560/4096 | Apache-2.0 | — | 4B: 81.37 (#4) | 0.6B는 Mac OK, 4B는 무거움 | 무료 |
| Snowflake/snowflake-arctic-embed-l-v2.0 | 1024 | Apache-2.0 | 0.5125(R@1) | — | 0.6B | 무료 |
| jina-embeddings-v3 | 1024 | CC-BY-NC-4.0 | 0.4829(R@1) | — | 570M | Jina API |
| OpenAI text-embedding-3-large | 3072(축소 가능) | 상용 | 0.4488(R@1) — 한국어 검색에서 오픈모델보다 낮음 | — | ✗ | $0.13/M, batch $0.065/M ([OpenAI](https://developers.openai.com/api/docs/pricing)) |
| Voyage voyage-3.5 / 3.5-lite / voyage-4 | 1024(기본) | 상용 | 한국어 공개 벤치 부재 | — | ✗ | $0.06 / $0.02 / $0.06 per M, 첫 2억 토큰 무료 ([Voyage](https://docs.voyageai.com/docs/pricing)) |
| Cohere embed-v4 | 1536 | 상용 | — | — | ✗ | ≈$0.12/M ([정리](https://www.eesel.ai/blog/cohere-ai-pricing)) |
| Gemini Embedding (text) | 3072(MRL) | 상용 | — | — | ✗ | $0.15/M, batch $0.075 ([Gemini](https://ai.google.dev/gemini-api/docs/pricing)) |
| Perplexity pplx-embed-v1-4b, telepix/PIXIE-Rune | — | — | — | 82.79 (#1), 81.57 (#3) | 4B는 무거움 | — |

해석: 한국어 검색에서는 **bge-m3 계열 한국어 파인튜닝(KURE, arctic-l-v2-ko)이 상용 API보다 낫고 무료**다. 짧은 리뷰 문장의 유사도·클러스터링 목적에는 KURE-v1이면 충분(다운로드 월 31만, MIT). 비용: 근거 문장 6만개×30토큰≈2M 토큰 → OpenAI $0.26, Voyage 무료. 로컬 KURE(568M)는 M-시리즈에서 문장 6만개 기준 수십 분 내(배치 64, fp16/MPS).

### 3.2 리랭커
- `BAAI/bge-reranker-v2-m3`(다국어, 568M) 및 한국어 파인튜닝 `dragonkue/bge-reranker-v2-m3-ko`, `Dongjin-kr/ko-reranker`(bge-reranker-large FT) ([HF](https://huggingface.co/dragonkue/bge-reranker-v2-m3-ko), [instructkr 벤치](https://github.com/instructkr/reranker-simple-benchmark)).
- API: Cohere Rerank 3.5 $2/1k searches ([OpenRouter](https://openrouter.ai/cohere/rerank-v3.5)); Voyage rerank-2.5 $0.05/M, lite $0.02/M, 2억 토큰 무료.
- PoC 규모(상품당 수백 근거 문장)에서는 리랭커 없이 임베딩+BM25(Kiwi 토큰) 하이브리드로 충분. "리뷰 근거 검색 데모"에만 bge-reranker-v2-m3-ko를 top-50→top-10에 적용.

---

## 4. 추출용 LLM: API vs 로컬

### 4.1 API 가격 (2026-08, 공식)

| 모델 | 입력 $/M | 출력 $/M | Batch | 캐시 | 출처 |
|---|---|---|---|---|---|
| Claude Haiku 4.5 | 1.00 | 5.00 | 50% 할인 | 캐시 읽기 0.1× | Anthropic pricing (claude-api 스킬 캐시 2026-06) |
| Claude Sonnet 5 | 3.00 (인트로 2.00, ~2026-08-31) | 15.00 (인트로 10.00) | 50% | 0.1× | 동상 |
| Claude Opus 5 | 5.00 | 25.00 | 50% | 0.1× | 동상 |
| GPT-5-mini | 0.25 | 2.00 | 50% | 0.025 | [OpenAI](https://developers.openai.com/api/docs/pricing) |
| GPT-5-nano | 0.05 | 0.40 | 50% | 0.005 | 동상 |
| GPT-5.4-mini / nano | 0.75 / 0.20 | 4.50 / 1.25 | 50% | — | 동상 |
| Gemini 2.5 Flash / Flash-Lite | 0.30 / 0.10 | 2.50 / 0.40 | 50% | — | [Gemini](https://ai.google.dev/gemini-api/docs/pricing) |
| Gemini 3.5 Flash-Lite | 0.30 | 2.50 | 50% | — | 동상 |

### 4.2 27k 리뷰 주석 비용·시간 추정
가정: 시스템 프롬프트(스키마+few-shot) 800토큰(캐시), 리뷰당 입력 ~120토큰, 출력 JSON ~200토큰(속성·극성·근거 span·정규화 후보). 리뷰 10건을 한 요청으로 묶으면 오버헤드 감소.

| 옵션 | 개략 비용 | 시간 | 비고 |
|---|---|---|---|
| Claude Haiku 4.5, Batch+캐시 | ≈ $15–20 | 배치 1시간~24시간 | 구조화 출력(`output_config.format`) 지원, 한국어 품질 안정. 100k 요청/배치 |
| Claude Sonnet 5, Batch (인트로가) | ≈ $30–40 | 동일 | 골드 500건·어려운 케이스 재판정용 |
| GPT-5-mini Batch | ≈ $6 | 24h | 최저가 대비 품질 균형 |
| GPT-5-nano Batch / Gemini 2.5 Flash-Lite Batch | ≈ $1–3 | 24h | 저정보 필터·1차 스크리닝용 |
| 로컬 7–8B (Mac, Ollama/MLX Q4) | $0 | **약 3일**(생성 5.4M 토큰 ÷ 15–30 tok/s ([llmcheck 벤치](https://llmcheck.net/benchmarks))) | 배치 추론 불가·노트북 점유; 부적합 |
| 클라우드 GPU L4/A100 + vLLM 8B | GPU 시간당 $1–4 → 총 $3–10 | 1–3시간(수천 tok/s 집계) | 오픈모델 필요 시 대안 |

### 4.3 한국어 로컬/오픈 모델 옵션과 라이선스

| 모델 | 크기 | 라이선스 | 한국어 근거 | Mac 실행 |
|---|---|---|---|---|
| Qwen3-8B / 4B | 8B/4B | Apache-2.0 | KMMLU-Pro 46.9(8B) ([KMMLU-Pro](https://arxiv.org/html/2507.08924v2)); Kanana-2와 KMMLU 동급 | Q4로 M-시리즈 16GB에서 실행 |
| **skt/A.X-4.0-Light** | 7B | Qwen 라이선스(Apache-2.0 계열, Qwen2.5 기반) | 72B: KMMLU 78.3, CLIcK 83.5; 한국어 토큰 33% 절감 ([HF](https://huggingface.co/skt/A.X-4.0)) | 7B Q4 OK |
| naver HyperCLOVA X SEED (0.5/1.5/3B; Think 14B/32B) | 0.5B–32B | HyperCLOVA X SEED 라이선스: 상업 이용 허용, MAU 1천만 초과 시 별도 허가, 네이버 경쟁 서비스 금지, "Powered by HyperCLOVA X" 표기 ([LicenseDB](https://scancode-licensedb.aboutcode.org/hyperclova-x-seed-2025.html)) | 1.5B: KMMLU-Pro 30.1; Think 32B는 KCSAT 상위 4% ([arXiv](https://arxiv.org/abs/2601.03286)) | 3B OK, 14B는 32GB+ |
| kakao Kanana-2 30B-A3B / Kanana-1.5 (2.1B nano) | 30B(활성 3B) | Kanana License(공개 가중치); nano 계열 일부 CC-BY-NC | KMMLU 62.2, HAE-RAE 88.7 ([HF](https://huggingface.co/kakaocorp/kanana-2-30b-a3b-instruct)) | 30B-A3B는 32GB+ |
| LG EXAONE 4.0 (32B/1.2B) | 32B/1.2B | **연구·교육 전용, 상업 금지**(FriendliAI 유료 API 별도) ([LICENSE](https://huggingface.co/LGAI-EXAONE/EXAONE-4.0-32B/blob/main/LICENSE)) | KMMLU-Redux 72.7(32B) | PoC 실험만 |
| K-EXAONE 2.0 (750B MoE) | 750B | Apache-2.0 ([JoongAng](https://www.koreajoongangdaily.com/business/lg-unveils-kexaone-20-koreas-largest-opensource-ai-model/12802076)) | — | 불가(클라우드) |
| trillionlabs/Trillion-7B | 7B | Apache-2.0 | 한·영 | Q4 OK |

권고: 로컬이 꼭 필요하면 **A.X-4.0-Light(7B) 또는 Qwen3-8B**를 vLLM으로 클라우드 GPU에서 돌리고, Mac에서는 소량 검증만. EXAONE은 라이선스상 학생 PoC라도 "상업 목적 없음"이 분명할 때만.

---

## 5. 한국어 데이터셋 / 어휘 자원

| 자원 | 내용 | 규모 | 라이선스/조건 | 식품 포함? | 활용 |
|---|---|---|---|---|---|
| **AI Hub 「속성기반 감정분석 데이터」(dataSetSn=71603)** | 쇼핑몰(90%)+SNS 리뷰, span 단위 BIO 태깅, 속성 6종(착용감·디자인·가격·기능·소재·활용성), 긍/부정 | 250,312건, 2022 구축(2023-12 갱신) | 내국인만, 신청 승인 후 다운로드; AI Hub 이용정책(연구·상업 가능하나 재배포 제한) ([AI Hub](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603)) | **미포함**(패션·화장품·가전·IT·생활용품) | 스키마·라벨링 가이드·BIO 태깅 코드 참고, 사전학습 보조(도메인 이전) |
| Multilingual-NLP/M-ABSA | 21개 언어×7도메인(food, restaurant 포함) aspect-term/category/polarity 삼중항 | 총 31만 행(train 185k) | Apache-2.0 ([HF](https://huggingface.co/datasets/Multilingual-NLP/M-ABSA)) | **포함(ko-food, ko-restaurant)** — 단 번역 기반 가능성 | 카테고리 체계·few-shot·평가 보조 |
| KPC-cF (Korean ABSA) | 번역 벤치+비라벨 한국어 산업 리뷰 의사라벨 | — | GitHub 공개 ([arXiv](https://arxiv.org/abs/2407.00342)) | 산업 리뷰 | 방법론 참고 |
| bab2min 네이버 쇼핑 리뷰 감성 | 별점 기반 긍/부정 리뷰 | 20만 | GitHub 공개(명시 라이선스 확인 필요) ([corpus](https://github.com/bab2min/corpus/tree/master/sentiment)) | 일부 식품 포함 가능 | 도메인 적응 사전학습·감성 분류 |
| NSMC | 영화 리뷰 감성 | 20만 | CC0 1.0 ([e9t/nsmc](https://github.com/e9t/nsmc)) | ✗ | 베이스라인 |
| KLUE (YNAT/STS/NLI/NER…) | GLUE형 벤치 | — | CC-BY-SA 4.0 ([KLUE](https://huggingface.co/datasets/klue/klue)) | ✗ | 모델 선택 근거 |
| KorNLI/KorSTS | 번역 NLI/STS | — | CC-BY-SA 4.0 | ✗ | 임베딩 검증 |
| KNU 한국어 감성사전 | 14,841 n-gram·관용구·이모티콘 극성 | — | GitHub 공개 ([KnuSentiLex](https://github.com/park1200656/KnuSentiLex)) | 도메인 중립(음식 전용 아님) | 규칙 기반 저정보 필터·극성 보조 |
| 식품안전나라 식품용어사전 | 공공 식품 용어 | — | 공공 | 일반 식품 | 정규화 사전 시드 |
| 관능평가 어휘(학술) | 관능검사 텍스처·풍미 어휘는 논문/보고서 산재, 공개 표준 사전 없음 ([KISTI 보고서](https://scienceon.kisti.re.kr/srch/selectPORSrchReport.do?cn=KAR2012063013)) | — | — | 유제품 관능 용어(산미·꾸덕함·유청 분리·크리미 등) | LLM으로 시드 어휘 생성 후 리뷰 빈도로 검증 |

결론: **요거트 관능 속성 골드는 자체 구축이 필수.** AI Hub 스키마(속성 카테고리+span BIO+극성)를 차용하고, M-ABSA ko-food 삼중항으로 few-shot/평가 형식을 맞추며, 200–500 문장을 2인 교차 라벨링해 Cohen's κ를 보고하는 것이 현실적.

---

## 6. 국내 산업 사례 (리뷰 속성·감성·AI 요약)

| 서비스 | 공개된 내용 | 모델/파이프라인 공개 여부 |
|---|---|---|
| 네이버 쇼핑 AI 리뷰 요약 | HyperCLOVA로 스마트스토어 리뷰를 상품 특성을 대표하는 한 문장으로 요약, 가구·인테리어 440만 상품부터 적용 ([테크M](https://www.techm.kr/news/articleView.html?idxno=86676), [이데일리](https://www.edaily.co.kr/news/read?newsId=01702326629119768)) | 자체 LLM(HyperCLOVA→X); 속성 추출 세부는 비공개 |
| 쿠팡 AI 리뷰 요약 (2026-08) | 여러 리뷰에서 가장 많이 언급된 긍정·부정 포인트 요약, AI 상품 비교와 함께 상세페이지 적용; 수억 개 상품 정보 표준화 병행 ([쿠팡 뉴스룸](https://news.coupang.com/archives/65494/), [뉴스핌](https://www.newspim.com/news/view/20260807000115)) | 모델 비공개 |
| 무신사 「패션 특화 AI 후기 요약」(2026-02) | 2,100만 리뷰 분석; 카테고리별 키워드(바지: 사이즈·핏·신축성 / 아우터: 디자인·보온성·소재), 장단점 요약, 도움돼요/별로예요 피드백 루프 ([이투데이](https://www.etoday.co.kr/news/view/2556252), [한국경제](https://www.hankyung.com/article/202602122755i)) | 모델 비공개; **카테고리별 속성 사전 + 장단점 분리**가 우리 설계와 동일 |
| CJ올리브영 자체 sLLM (2025-09) | 4,000만 리뷰 학습, 리뷰 분류→표현 추출(약 10만 표현)→검증→테마 생성, 리뷰 기반 추천 테마 ([전자신문](https://www.etnews.com/20250915000260)) | 자체 sLLM(베이스 비공개) |
| 배달의민족 메뉴 추천 (2023-10) | GPT-4로 리뷰 맥락 분석("퇴근길", "아이와")→상황별 메뉴 추천, 1억 리뷰 ([전자신문](https://www.etnews.com/20231013000160)) | OpenAI GPT-4 사용 명시 |
| 컬리 | 기술블로그에 리뷰 특화 글은 없음; LLM 도메인 지식 주입(역색인·임베딩·요약임베딩+FTS 비교) 경험 공유 ([컬리 기술블로그](https://helloworld.kurly.com/blog/ai-orchestration-1/)) | — |

공통 패턴: (1) 카테고리별 속성 사전 정의 → (2) LLM으로 표현/장단점 추출 → (3) 빈도 집계·요약 → (4) 사용자 피드백 루프. 세부 모델은 대부분 비공개이므로 "업계 표준 절차"로 인용하고 우리 PoC를 소형 재현으로 위치시키면 된다.

---

## 7. 단계별 권고 표

| 단계 | 옵션 | 한국어 품질 | 비용 | 노력 | 라이선스 | **선택** |
|---|---|---|---|---|---|---|
| 전처리 | kiwipiepy / mecab-ko / Okt / 무토크나이저 | Kiwi 웹텍스트 87%, 문장분리 F1 0.87 / mecab 빠르나 오타 취약 / Okt 낮음 | 모두 무료 | Kiwi pip 한 줄 | LGPL3 / GPL·BSD / GPL | **kiwipiepy**(문장분리·정규화·BM25 토큰) + LLM엔 raw |
| 저정보 필터 | 규칙(길이·중복·자모) / KNU사전 / SetFit / GPT-5-nano·Gemini Flash-Lite | 규칙+SetFit이면 충분 | $0–2 | 낮음 | — | 규칙 → SetFit(KURE 백본, 라벨 200개) → 경계는 nano LLM |
| 추출(ABSA+span) | Claude Haiku 4.5 Batch / Sonnet 5 / GPT-5-mini / Gemini 2.5 Flash / 로컬 8B | Haiku·Sonnet·GPT-5-mini 모두 안정; 로컬 8B는 스키마 준수 편차 | $6–40 / 로컬 GPU $3–10 | API 낮음, 로컬 높음 | 상용 API / Apache | **Haiku 4.5 Batch + 구조화 출력**, 어려운 10%·골드는 Sonnet 5 재판정 |
| 정규화(canonicalize) | 임베딩 클러스터(KURE) + LLM 명명 / 규칙 사전 | 우수 | ~$1 | 중 | MIT | KURE 임베딩 HDBSCAN/agglomerative → 클러스터 라벨은 Sonnet 5 → 사람 검수 |
| 임베딩 | KURE-v1 / arctic-l-v2-ko / bge-m3 / e5 / OpenAI-3-large / Voyage-3.5 | 한국어 오픈모델 > text-embedding-3-large | 무료 / $0.26 / 무료(2억) | 낮음 | MIT·Apache / 상용 | **KURE-v1 로컬**(재현성·비용 0), API 필요 시 Voyage-3.5 |
| 리랭크 | bge-reranker-v2-m3-ko / Cohere 3.5 / Voyage rerank-2.5 | 동급 | 무료 / $2·1k / $0.05·M | 낮음 | Apache / 상용 | 데모 검색에만 bge-reranker-v2-m3-ko |
| 분류기 FT | KcELECTRA-base / klue-roberta-base / KoELECTRA-v3 / SetFit | KcELECTRA 구어 최적(NSMC 92.0), klue-roberta 최고(93.4) | Colab T4 30분 | 중 | MIT / CC-BY-SA / Apache | 라벨 <500: SetFit; ≥1k: **KcELECTRA-base** 다중라벨(속성)+극성 |
| 골드/평가 | 자체 라벨링 / AI Hub 71603 / M-ABSA ko-food | — | 인력 | 높음 | AI Hub 조건부 / Apache | 자체 300–500 문장(κ 보고) + M-ABSA 형식 차용, AI Hub는 스키마 참고 |

리스크: (1) AI Hub 데이터는 내국인 신청·재배포 금지 → 팀 repo에 올리지 말 것. (2) EXAONE·jina-v3(NC) 등 비상업 라이선스 혼입 주의. (3) 벤치 순위는 세트 구성에 민감 → 우리 도메인 소규모 검증(200쌍)으로 임베딩 최종 선택. (4) 맞춤법 교정은 근거 span 오프셋을 깨므로 하지 않는다.

---

## Sources

- kiwipiepy GitHub/README — https://github.com/bab2min/kiwipiepy
- Kiwi 본체 GitHub(정확도·라이선스) — https://github.com/bab2min/kiwi
- Kiwi 문장분리 벤치마크 — https://github.com/bab2min/kiwipiepy/tree/main/benchmark/sentence_split
- kiwipiepy 문서(오타교정 비용) — https://bab2min.github.io/kiwipiepy/
- kiwipiepy PyPI — https://pypi.org/project/kiwipiepy/
- Kiwi 소개(속도 순위·점유율) — https://lab.bab2min.pe.kr/kiwi/281
- python-mecab-ko 설치 — https://python-mecab-ko.readthedocs.io/en/latest/install/
- hephaex/mecab-ko(Rust) — https://github.com/hephaex/mecab-ko
- 한국어 전처리 패키지 정리(PyKoSpacing/hanspell/kss) — https://wikidocs.net/92961
- py-hanspell issues — https://github.com/ssut/py-hanspell/issues
- symspellpy-ko — https://github.com/HeegyuKim/symspellpy-ko
- KcELECTRA-base-v2022 카드 — https://huggingface.co/beomi/KcELECTRA-base-v2022
- Beomi KcBERT/KcELECTRA 벤치 표 — https://github.com/Beomi/KcBERT-Finetune
- KLUE 벤치/데이터셋(CC-BY-SA) — https://github.com/KLUE-benchmark/KLUE , https://huggingface.co/datasets/klue/klue
- klue/roberta-large — https://huggingface.co/klue/roberta-large
- KoBigBird 논문 — https://arxiv.org/pdf/2309.10339
- ModernBERT vs DeBERTaV3 — https://aclanthology.org/2025.ijcnlp-long.164/
- ModernBERT 다국어 토론 — https://huggingface.co/answerdotai/ModernBERT-base/discussions/60
- SetFit — https://github.com/huggingface/setfit , https://arxiv.org/abs/2209.11055
- KURE GitHub — https://github.com/nlpai-lab/KURE
- KURE-v1 HF — https://huggingface.co/nlpai-lab/KURE-v1
- Ko-embedding 리더보드 — https://github.com/OnAnd0n/ko-embedding-leaderboard
- dragonkue/snowflake-arctic-embed-l-v2.0-ko — https://huggingface.co/dragonkue/snowflake-arctic-embed-l-v2.0-ko
- dragonkue/bge-reranker-v2-m3-ko — https://huggingface.co/dragonkue/bge-reranker-v2-m3-ko
- Dongjin-kr/ko-reranker — https://huggingface.co/Dongjin-kr/ko-reranker
- instructkr reranker 벤치 — https://github.com/instructkr/reranker-simple-benchmark
- Qwen3-Embedding — https://github.com/QwenLM/Qwen3-Embedding
- Voyage 가격 — https://docs.voyageai.com/docs/pricing
- OpenAI 가격 — https://developers.openai.com/api/docs/pricing
- Gemini 가격 — https://ai.google.dev/gemini-api/docs/pricing
- Cohere rerank 3.5 — https://openrouter.ai/cohere/rerank-v3.5 , https://www.eesel.ai/blog/cohere-ai-pricing
- Anthropic 가격(claude-api 스킬 캐시, Anthropic pricing 페이지) — https://platform.claude.com/docs/en/pricing
- Apple Silicon LLM 벤치 — https://llmcheck.net/benchmarks
- EXAONE 4.0 라이선스 — https://huggingface.co/LGAI-EXAONE/EXAONE-4.0-32B/blob/main/LICENSE
- EXAONE 4.0 GitHub — https://github.com/LG-AI-EXAONE/EXAONE-4.0
- K-EXAONE 2.0 Apache — https://www.koreajoongangdaily.com/business/lg-unveils-kexaone-20-koreas-largest-opensource-ai-model/12802076
- HyperCLOVA X SEED 라이선스 — https://scancode-licensedb.aboutcode.org/hyperclova-x-seed-2025.html
- HyperCLOVA X SEED 소개 — https://clova.ai/en/tech-blog/sowing-the-seeds-in-the-ai-ecosystem-introducing-hyperclova-x-seed-a-commercial-open-source-ai
- HyperCLOVAX-SEED-Think-32B — https://huggingface.co/naver-hyperclovax/HyperCLOVAX-SEED-Think-32B , https://arxiv.org/abs/2601.03286
- skt/A.X-4.0 — https://huggingface.co/skt/A.X-4.0
- Kanana-2 — https://huggingface.co/kakaocorp/kanana-2-30b-a3b-instruct , https://github.com/kakao/kanana-2/
- Kanana nano(CC-BY-NC) — https://huggingface.co/kakaocorp/kanana-nano-2.1b-instruct
- Trillion-7B — https://huggingface.co/trillionlabs/Trillion-7B-preview-GGUF
- KMMLU-Redux/Pro — https://arxiv.org/html/2507.08924v2
- AI Hub 속성기반 감정분석 데이터 — https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603
- AI Hub 이용정책 — https://www.aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105
- M-ABSA — https://huggingface.co/datasets/Multilingual-NLP/M-ABSA , https://github.com/swaggy66/M-ABSA
- KPC-cF — https://arxiv.org/abs/2407.00342
- bab2min 네이버 쇼핑 리뷰 — https://github.com/bab2min/corpus/tree/master/sentiment
- NSMC — https://github.com/e9t/nsmc
- KNU 감성사전 — https://github.com/park1200656/KnuSentiLex
- 식품안전나라 용어사전 — https://www.foodsafetykorea.go.kr/portal/termdictionary/termList.do
- 관능평가 보고서(KISTI) — https://scienceon.kisti.re.kr/srch/selectPORSrchReport.do?cn=KAR2012063013
- 네이버 AI 리뷰 요약 — https://www.techm.kr/news/articleView.html?idxno=86676 , https://www.edaily.co.kr/news/read?newsId=01702326629119768
- 쿠팡 AI 리뷰 요약 — https://news.coupang.com/archives/65494/ , https://www.newspim.com/news/view/20260807000115
- 무신사 AI 후기 요약 — https://www.etoday.co.kr/news/view/2556252 , https://www.hankyung.com/article/202602122755i
- 올리브영 sLLM — https://www.etnews.com/20250915000260
- 배민 GPT-4 리뷰 분석 — https://www.etnews.com/20231013000160
- 컬리 기술블로그 — https://helloworld.kurly.com/blog/ai-orchestration-1/
