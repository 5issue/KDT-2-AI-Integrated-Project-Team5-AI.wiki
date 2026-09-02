# 식품 상품 리뷰 데이터 — Multi-Agent 리서치 종합

> 작성일: 2026-08-14  
> 입력: 동일한 Deep Research 프롬프트로 생성된 독립 보고서 3건 + 기존 직접 audit  
> 목적: 새 후보를 소화하고, 합의된 사실·충돌·폐기할 주장을 분리해 다음 행동을 결정한다.

## 0. 결론

세 보고서의 공통 결론은 기존 조사와 같다.

> **한국 식품 상품과 정확히 연결되며, 맛·식감 리뷰가 충분하고, 기업교육 PoC의 번역·임베딩·
> 데모 사용권까지 명확한 단일 공개 corpus는 발견되지 않았다.**

새로 확인된 일본 NII 데이터는 규모와 상품 연결성이 좋지만 현재 프로젝트에서는 사용할 수 없다.
NII 공식 안내상 Rakuten, DietCafe, Minhyo 데이터는 대학·공공연구기관의 학술연구용이며 민간기업은
제외되거나 기업 연계 시 사전 협의·승인이 필요하다.

따라서 최신 권고는 유지한다.

1. **실제 상품 답변 근거:** K-FIND와 정확히 연결한 제품의 동의 수집 리뷰
2. **기술 proxy:** 원 UGC 권리까지 서면 확인된 해외 corpus
3. **대규모 Amazon corpus:** 허가 전 다운로드·번역·임베딩·파생 label 생성 모두 보류
4. **대안:** 리뷰를 확보하지 못하면 맛·식감 근거를 제거한 facts-only PoC로 축소

이번 결과로 광범위한 공개 데이터셋 탐색의 추가 기대효용은 낮아졌다. 다음 단계는 더 많은 이름을
찾는 일이 아니라 `허가 확보`와 `동의 수집 가능성`을 검증하는 일이다.

## 1. 입력 자료

| 식별 | 원 inbox 파일 | 주요 방향 | 현재 활용 |
|---|---|---|---|
| Result A | `compass_artifact_...md` | 가장 보수적. 단일 corpus 부재, 동의 수집 우선, Bangladesh 보조 | 후보·권리 판단의 주 근거 |
| Result B | `deep-research-report.md` | Amazon 2018, JD, DietCafe, Minhyo 등 신규 후보 발굴 | 신규 후보 목록으로 활용, 미재현 audit 수치는 보류 |
| Result C | `식품 리뷰 데이터 실사 계획.md` | Amazon·Rakuten 파생 label 기반 PoC 권고 | 후보 발견은 활용, 법적 우회·즉시 사용 결론은 폐기 |

원문은 각각 별도 문서로 보존했다. 아래 종합은 원문을 대체하지 않고, 프로젝트 판단만 정리한다.

## 2. 세 보고서가 합의한 사실

| 합의 | 신뢰도 | 프로젝트 의미 |
|---|---|---|
| 국내에 충분한 `식품 상품 ID/명 + 리뷰 본문` 공개 corpus가 발견되지 않음 | 높음 | 한국 상품 리뷰는 별도 확보 필요 |
| AI Hub 속성기반 감정분석은 식품·안정적 SKU가 없어 핵심 RAG corpus가 아님 | 높음 | 한국어 aspect 평가 보조로만 사용 |
| Amazon은 상품 연결·규모가 뛰어나지만 데이터 라이선스와 원 UGC 권리가 해결되지 않음 | 높음 | 허가 전 반입 금지 |
| 해외 리뷰와 K-FIND 상품을 이름 유사도만으로 정확히 조인할 수 없음 | 높음 | 동일 상품 식별키가 필수 |
| PRDECT-ID는 식품 부분이 너무 작음 | 높음 | 보조 gold/eval 후보 |
| Bangladesh corpus는 현재 가장 현실적인 공개 proxy지만 원 UGC 권리 확인이 필요함 | 높음 | 허가 후 기술 검증에만 사용 |
| 사용자 동의 수집 또는 브랜드·리테일러 계약이 가장 강한 실제 상품 근거 경로 | 높음 | PoC 실행안의 중심 |

## 3. 새 후보를 원출처로 재검증한 결과

### 3.1 Amazon Reviews 2018 — 데이터는 좋지만 새 권리 해결책이 아님

- 공식 수치: Grocery and Gourmet Food 리뷰 5,074,160건, metadata 상품 287,209개
- 공식 제공 페이지의 입장: 제공자는 데이터를 소유하지 않으며 라이선스를 제공하거나 이용을
  통제할 위치에 있지 않고, 연구 목적으로 사용해 달라고 요청
- 일부 미러의 `CC BY-SA` 표기를 원 라이선스로 볼 수 없음
- 판정: **Red — 현재 기업교육 PoC 반입 불가**

Amazon 2023보다 작고 오래된 버전일 뿐 권리 문제가 같으므로 새 대안이 아니다.

### 3.2 NII Rakuten Dataset — 규모는 최고지만 현재 프로젝트 대상 아님

- 공식 수치: 약 2억8,300만 상품, 약 7,000만 상품 리뷰
- 상품·리뷰 연결성과 일본어 감각 표현 측면에서 기술 적합성은 높음
- 공식 대상: 일본 국내 대학·공공연구기관 연구자, 학술연구만 허용
- 민간기업은 이용할 수 없다고 공식 안내하며, 기업 소속 구성원 또는 기업 공동연구는 사전 상담과
  별도 판단 대상
- 연구 결과 공개도 사전 통지·제한·연례 보고 의무가 있음
- 판정: **Red — 현재 프로젝트에서는 사용 불가. 자격 있는 일본 연구기관의 정식 계약이 생길 때만 재검토**

### 3.3 NII Diet Review — 구조는 좋지만 학술전용·의료위험 도메인

- 공식 수치: 약 1만개 다이어트 상품, 약 20만개 리뷰, CSV 약 90MB
- 상품 ID, 상품명, category, 성분, 후기 본문·평점뿐 아니라 성별·나이·체중 변화·사용기간 포함
- 공식 대상: 대학·공공연구기관 연구자, 학술연구만 허용. 민간기업은 이용 불가
- 맛·식감보다 체중 감량·효능 경험이 중심이라 현재 비의료적 식품 선택 범위에도 맞지 않음
- 민감성이 높은 개인 특성 필드까지 있어 개인정보·건강정보 관리 부담이 큼
- 판정: **Red — 권리와 도메인 모두 현재 PoC에 부적합**

### 3.4 NII Minhyo — 학술전용이며 식품 특화가 아님

- 공식 수치: 약 4,700개 상품·서비스, 약 16만개 리뷰
- 상품 ID·명·category와 리뷰 본문·평점이 연결됨
- 공식 대상: 대학·공공연구기관 연구자, 정보학 관련 학술연구만 허용. 민간기업은 이용 불가
- 여러 상품·서비스를 섞은 corpus라 식품 리뷰 밀도도 검증되지 않음
- 판정: **Red — 현재 PoC 부적합**

### 3.5 JD·Flipkart·기타 미러

- 상품 연결이 불완전하거나 식품 범위가 작음
- 공식 원 라이선스가 없고 제3자 UGC를 재배포한 미러 중심
- 실제 파일 audit을 재현할 근거도 부족
- 판정: **Red — 추가 조사 우선순위에서 제외**

### 3.6 감각어 연구

Rakuten 리뷰를 이용한 일본어 향·냄새 표현 연구는 `감칠맛`, `~같은 향`, 식감 비유처럼 한국어
sensory taxonomy를 설계하는 참고문헌으로 가치가 있다. 그러나 논문에서 관찰한 언어 패턴을 참고하는
것과 원 Rakuten 리뷰 corpus를 서비스 데이터로 쓰는 것은 별개다.

## 4. 충돌한 주장과 최종 판정

### 충돌 1 — LLM 파생 label을 만들면 원 데이터 권리가 해결되는가

**Result C 주장:** Amazon 리뷰를 다운로드해 원문을 노출하지 않고 JSON aspect로 바꾸면 공정이용으로
권리 문제가 해결된다.

**최종 판정: 채택하지 않는다.**

- 다운로드, 저장, 번역, LLM 입력 자체가 원 데이터 이용 행위다.
- 파생 결과가 원문 표현을 덜 포함한다고 해서 upstream 이용권한이 자동으로 생기지 않는다.
- 한국 저작권법의 공정이용은 구체적 사정에 따른 판단이지 이 프로젝트의 blanket safe harbor가 아니다.
- 데이터 제공자가 라이선스를 부여할 수 없다고 명시한 상황에서 `요약 후 원문 삭제`를 권리 우회로
  설계하지 않는다.

법률 전문가의 별도 검토와 권리자 허가가 없다면 Amazon 원문은 파생 label 생성용으로도 반입하지 않는다.

### 충돌 2 — Amazon 2018은 CC BY-SA라 사용할 수 있는가

**Result B 주장:** Amazon 2018 Grocery는 CC BY-SA가 명시됐다.

**최종 판정: 반박.** 공식 UCSD 페이지는 제공자가 데이터를 소유하지 않으며 라이선스를 제공할 수
없다고 명시한다. 미러의 badge나 설명을 원 라이선스로 채택하지 않는다.

### 충돌 3 — Rakuten은 학술 PoC 신청 후 바로 쓸 수 있는가

**Result C 주장:** NII에 신청하면 현재 PoC에서 사용할 수 있다.

**최종 판정: 반박.** NII는 일본 국내 대학·공공연구기관의 연구자와 학술연구를 대상으로 하며
민간기업은 이용할 수 없다고 명시한다. 현재 기업교육 프로젝트가 자동으로 이 자격을 얻는다고 볼 수
없다.

### 충돌 4 — 해외 글로벌 상품을 수작업으로 K-FIND와 연결할 수 있는가

**최종 판정: 제한적으로도 매우 신중해야 한다.** 동일 GTIN과 동일 국가·용량·variant·라벨 버전이
확인된 경우에만 동일 상품으로 볼 수 있다. ASIN과 상품명 수작업 매칭만으로 K-FIND facts를 붙이지
않는다. 해외 상품 PoC를 한다면 Open Food Facts나 제조사 공식 라벨처럼 해당 상품과 같은 시장의
facts를 사용한다.

### 충돌 5 — 보고서의 `실제 100건 audit` 수치를 믿을 수 있는가

Result B·C 일부에는 10%, 30% 같은 내용 비율이 있으나 sample ID, 추출 파일, 표본추출 방식과 분류
기준이 함께 제출되지 않았다. 따라서 해당 수치를 재현 가능한 실제 audit으로 인정하지 않는다.
직접 파일과 audit sheet가 남은 Bangladesh 7,947건 계산만 현재 내부 직접 audit로 유지한다.

## 5. 최신 후보 등급

### Green — 실제 근거로 사용 가능

| 데이터 | 역할 | 조건 |
|---|---|---|
| K-FIND | 한국 상품 hard facts | 이용조건·출처·갱신일 준수 |
| Open Food Facts | 해외 상품 hard facts | ODbL 출처·share-alike 범위 설계 |
| 동의받은 실제 상품 평가 | 동일 상품의 맛·식감·용도 근거 | 상품 식별, 이용동의, 익명화, 삭제정책 |

Green 목록에 있는 공개 데이터 중 **상품 리뷰 corpus는 없다.**

### Yellow — 허가 후 보조 가능

| 데이터 | 가능한 역할 | 남은 Gate |
|---|---|---|
| Bangladesh Daraz/Pickaboo 식품 7,947건·69상품 | 번역·필터·aspect·RAG 기술 proxy | 저자의 기업연계 데모·번역·임베딩 서면 확인 + 200건 내용 audit |
| PRDECT-ID Food & Drink 200건 | 인니어 번역·감정 label 소규모 gold | 원 UGC 권리 확인, 규모상 핵심 corpus 불가 |
| AI Hub 속성기반 감정분석 | 한국어 aspect span 평가 | 정확한 이용조건 확인, 식품·상품 근거로 사용 금지 |

### Red — 현재 사용하지 않음

- Amazon Reviews 2023, Amazon Reviews 2018, Amazon Fine Foods
- NII Rakuten, Diet Review, Minhyo
- JD, Flipkart, 라이선스 불명 Kaggle·Hugging Face 미러
- Apify 등으로 새로 수집하는 Naver·Coupang·Amazon review scrape

## 6. 최종 실행안

### Track 1 — 실제 답변용 corpus

- K-FIND와 정확히 조인되는 상품 12~15개
- 상품당 약 20건, 총 240~300건의 실제 평가
- 참여자가 제품을 직접 확인하거나 시식
- 단맛·산미·향·식감·뒷맛·용도·가격 체감 + 자유문
- 저장·분석·embedding·파생 label·비공개 데모 인용 동의를 명시

이는 임의 합성 목데이터가 아니라 프로젝트가 provenance와 이용권리를 직접 확보한 1차 데이터다.

### Track 2 — 기술 검증용 proxy

- Bangladesh 저자에게 서면 문의
- 허가가 오면 식품 리뷰 200건을 층화 audit
- 최소 20개 상품에 product-experience 리뷰 각 20건이 남는지 확인
- 통과할 때만 300~500건 번역·100건 gold 비교

### Track 3 — 실패 시 축소안

동의 수집도 해외 허가도 실패하면 다음 기능만 남긴다.

- K-FIND 기반 영양·원재료·제공량 비교
- 자연어 조건 구조화
- deterministic 조건 match와 trade-off
- 맛·식감·소비자 경험 근거는 제외

그 경우 제품을 `AI 퍼스널 푸드 큐레이터` 전체가 아니라 `개인 기준 식품 facts 비교 PoC`로 표현한다.

## 7. 이제 무엇을 조사해야 하는가

공개 데이터셋을 더 넓게 검색하는 것보다 다음 네 질문에 답해야 한다.

1. 교육과정 참여자·팀원·지인 또는 정식 panel을 통해 240~300건의 실제 평가를 모을 수 있는가?
2. 어떤 category가 12~15개 상품을 구하기 쉽고, 맛·식감 차이가 분명하며, K-FIND 조인이 잘 되는가?
3. Bangladesh 데이터 제공자가 필요한 이용범위를 서면 허용하는가?
4. 리뷰 없이 facts-only로 축소하더라도 AI가 Non-AI Wizard보다 추가 가치를 보일 수 있는가?

이 네 질문 중 1번과 2번이 다음 제품 결정을 좌우한다.

## 8. 원출처

- UCSD — [Amazon Review Data 2018](https://jmcauley.ucsd.edu/data/amazon_v2/index.html)
- McAuley Lab — [Amazon Reviews 2023 license discussion](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1)
- NII IDR — [Rakuten Dataset](https://www.nii.ac.jp/dsc/idr/rakuten/rakuten.html)
- Rakuten — [Rakuten Dataset 이용약관](https://www.nii.ac.jp/dsc/idr/rakuten/documents/rakuten-policy.html)
- NII IDR — [Diet Review Dataset](https://www.nii.ac.jp/dsc/idr/diet-review/)
- DietCafe — [Diet Review 이용약관](https://www.nii.ac.jp/dsc/idr/diet-review/documents/diet-review-policy.html)
- NII IDR — [Minhyo Dataset](https://www.nii.ac.jp/dsc/idr/minhyo/)
- Meister Studio — [Minhyo 이용약관](https://www.nii.ac.jp/dsc/idr/minhyo/documents/minhyo-policy.html)
- Mendeley Data — [Bangladeshi E-commerce Reviews](https://data.mendeley.com/datasets/rzjfg7t9kf/1)
- Mendeley Data — [PRDECT-ID](https://data.mendeley.com/datasets/574v66hf2v/1)
- AI Hub — [속성기반 감정분석 데이터](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603)

## 9. 보존한 원문

- `2026-08-14-food-review-research-result-a.md`
- `2026-08-14-food-review-research-result-b.md`
- `2026-08-14-food-review-research-result-c.md`
