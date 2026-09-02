# 식품 상품 리뷰 데이터 확보 가능성 조사

> 작성일: 2026-08-14  
> 목적: 상품 비교형 AI 챗봇 PoC에 사용할 수 있는 국내·해외 식품 리뷰 데이터의 규모, 상품 연결성,
> 이용조건과 실제 활용 범위를 판단한다.

> **후속 상태:** 동일 프롬프트로 수행한 독립 리서치 3건을 추가 소화했다. 일본 NII와 Amazon 2018
> 후보까지 원출처로 재검증했지만 새로운 Green 리뷰 corpus는 나오지 않았다. 최신 교차검증과 폐기한
> 주장은 [식품 상품 리뷰 데이터 Multi-Agent 종합](2026-08-14-food-review-multi-agent-synthesis.md)을
> 우선한다.

## 0. 결론

현재 공개 데이터 중 다음 네 조건을 모두 만족하는 단일 corpus는 찾지 못했다.

1. 식품 **상품 단위**로 리뷰가 연결된다.
2. 맛·식감·신선도·용도 같은 비교 근거가 충분하다.
3. 한국 식약처 상품 facts와 안정적으로 조인된다.
4. 저장·번역·임베딩·데모 이용 권리가 명확하다.

따라서 PoC는 리뷰를 한 종류로 해결하지 않고 다음 두 트랙으로 나누는 것이 가장 현실적이다.

| 트랙 | 데이터 | 검증하는 것 |
|---|---|---|
| A. 외부 기술 검증용 | 방글라데시 이커머스 식품 리뷰 7,947건·69상품 | 번역, 상품경험 리뷰 필터, 맛·식감 속성 추출, 검색·요약 품질 |
| B. 실제 상품 근거용 | K-FIND와 연결한 12~15개 제품의 동의 수집 리뷰 240~300건 | 같은 상품의 영양 facts와 실제 평가를 함께 사용한 답변 |

외부 리뷰를 이름이 비슷한 국내 상품에 붙이면 안 된다. 트랙 A는 `리뷰 이해 기술 검증`이고,
트랙 B만 `특정 상품에 대한 근거 기반 답변`에 사용할 수 있다.

## 1. 이 조사에서 말하는 `사용 가능`

단순히 다운로드할 수 있다는 뜻이 아니다. 다음을 모두 확인해야 한다.

| 기준 | 통과 조건 |
|---|---|
| 상품 연결 | 리뷰마다 안정적인 상품 ID 또는 정확한 상품명이 있음 |
| 식품 범위 | 포장식품·식재료처럼 현재 챗봇의 비교 대상과 일치 |
| 리뷰 밀도 | 최소 20개 상품에 상품당 유효 리뷰 20건 이상 |
| 내용 품질 | 배송·포장·`좋아요`뿐 아니라 맛·식감·신선도·용도 정보가 반복됨 |
| 권리 | 저장, 가공, 번역, 임베딩, 파생 라벨, 데모 표시 범위를 설명할 수 있음 |
| 출처 추적 | 원출처·수집방식·버전·조회일을 기록할 수 있음 |

공개 저장소의 라이선스 표기는 중요한 근거지만, 제3자 플랫폼에서 수집한 사용자 작성물의 권리까지
항상 해결해 주는 것은 아니다. 특히 `스크래핑한 Amazon/Daraz 리뷰 + 업로더의 CC 표기`는 원문
이용권한을 별도로 확인해야 하는 조건부 데이터로 분류한다.

## 2. 국내 데이터 조사

### 2.1 결론

공개적으로 다운로드할 수 있으면서 `한국 식품 상품명/ID + 리뷰 본문`을 충분한 규모로 제공하는
데이터는 이번 조사에서 찾지 못했다.

| 후보 | 확인 결과 | 판정 |
|---|---|---|
| AI Hub 속성기반 감정분석 | 쇼핑 225,300건을 포함하지만 패션·화장품·가전·IT·생활 중심이며 식품 category가 없음. 한국어 aspect·sentiment 평가에는 유용 | 보조 평가용 |
| `bab2min/corpus` 네이버 쇼핑 | 평점·본문 20만건, 상품 ID·상품명·category가 없어 식품 분리와 상품 facts 조인이 불가능. 저장소는 Public Domain을 선언하지만 원문은 네이버 UGC | 핵심 corpus 제외 |
| 국내 식품 리뷰 관련 논문 | 위해정보 탐지·감성분석 연구는 있으나 재사용 가능한 원문 데이터 파일과 이용조건을 함께 공개한 사례는 확인하지 못함 | 논문 참고만 |

AI Hub는 한국어 리뷰 문장에서 속성과 극성을 뽑는 **평가 세트**로는 쓸 수 있다. 그러나 특정 식품에
대한 답변 근거로 검색하는 RAG corpus는 될 수 없다.

## 3. 해외 후보 우선순위

### 3.1 요약 판정

| 우선순위 | 데이터 | 식품 리뷰 규모·연결 | 라이선스/권리 | 권고 |
|---:|---|---|---|---|
| 1 | Bangladeshi E-commerce Reviews | 식품 7,947건, 상품명 69개 | Mendeley CC BY 4.0. Daraz/Pickaboo에서 수집한 UGC라 원문 권리는 서면 확인 필요 | **조건부 PoC proxy** |
| 2 | PRDECT-ID | 전체 5,400건 중 Food & Drink 200건, 상품명 있음 | CC BY 4.0, Tokopedia 수집 UGC | 번역·gold 소규모 보조 |
| 3 | UCI Recipe Reviews | 18,182건, 레시피 100개 | CC BY 4.0 | 권리는 비교적 명확하지만 상품 리뷰가 아님 |
| 4 | Amazon Fine Foods | 568,454건, 74,258상품 | Stanford 원페이지에 라이선스 없음. Kaggle SNAP 사본은 CC0라고 표기하지만 Amazon UGC 원권리와 충돌 가능 | 허가 전 보류 |
| 5 | Amazon Reviews 2023 Grocery | 약 1,430만 리뷰와 상품 metadata | 공식 HF card에 라이선스 없음. 저자가 라이선스를 부여할 위치에 있지 않다고 답변 | 보류 |
| 6 | BanglishRev | 174만여 작성 리뷰, 12.8만여 상품 | CC BY-NC-SA 4.0, Daraz scrape. 배포 schema에 상품명 없음 | 비상업 언어 연구만 |
| 7 | B2W Reviews01 | 전체 13.2만건, Food & Beverages 702건·394상품 | 원 저장소 CC BY-NC-SA 4.0 | 비상업 평가 보조 |
| 8 | Perekrestok Reviews | 러시아 식료품점 리뷰 약 64만건, 상품명·category·가격 | 라이선스 미표기 | 제외 |
| 9 | Walmart Reviews/CrawlFeeds | 6,760행, 2,521상품이나 리뷰 본문은 3,964건, 상품당 중앙값 2건 | 업로더 CC BY 4.0 표기, Walmart UGC scrape | 밀도·권리 모두 부족 |

`Amazon Fine Foods`는 규모만 보면 가장 매력적이지만, 원 제공 페이지는 라이선스를 제시하지 않는다.
Kaggle 사본의 CC0 표기만으로 사용자 리뷰 원문의 기업 프로젝트 이용까지 안전하다고 단정하지 않는다.

## 4. 최우선 조건부 후보 실제 audit

### 4.1 데이터 개요

`A Multilabel Multiclass Sentiment and Emotion Dataset from Bangladeshi E-Commerce Reviews`는 Daraz와
Pickaboo 리뷰 78,130건을 상품명·category·평점·감정·sentiment와 함께 제공한다. 원 파일에서 식품으로
볼 수 있는 7개 category만 다시 계산한 결과는 다음과 같다.

| 식품 category | 리뷰 수 | 상품명 수 |
|---|---:|---:|
| Fruits, Meat & Frozen | 2,327 | 10 |
| Breakfast | 1,777 | 10 |
| Dairy & Eggs | 1,499 | 8 |
| Snacks & Beverages | 812 | 11 |
| Herbs, Spices & Sauces | 710 | 10 |
| Chocolates & Candy | 417 | 10 |
| Cooking Ingredients | 405 | 10 |
| **합계** | **7,947** | **69** |

### 4.2 내용과 밀도

- 리뷰 본문 결측: 0건
- 상품당 리뷰 수 중앙값: 54건
- 상품당 리뷰 수 75분위: 142건
- 한 상품 최대 리뷰: 1,322건
- 리뷰 단어 수 중앙값: 5단어
- 3단어 이하: 2,794건, 전체 식품 부분의 35.2%
- Bangla 문자 포함: 3,447건
- Latin 문자 포함: 4,682건
- 두 문자권 혼합: 212건

규모와 상품별 밀도는 PoC Gate를 넘을 가능성이 있다. 반면 `good`, `nice` 같은 일반 평가와 배송·포장
언급이 많아 전체 7,947건을 그대로 RAG에 넣어서는 안 된다. 맛, 식감, 신선도, 향, 단맛·산미,
섭취상황처럼 상품 선택에 실제로 쓰이는 문장만 분리해야 한다.

### 4.3 이 데이터로 할 수 있는 것

- Bangla·영어·Banglish 리뷰의 한국어 번역 파이프라인 비교
- `상품 경험 / 배송·포장 / 의미 없는 짧은 평가` 분류
- 맛·식감·신선도·용도 aspect와 polarity 추출
- 상품별 반복 의견과 반대 의견 검색
- Raw-context LLM과 Simple RAG의 근거 회수·요약 비교
- LLM-only 추출과 사람 검수 gold의 품질·비용 비교

### 4.4 이 데이터로 할 수 없는 것

- 해당 리뷰를 K-FIND에 있는 이름이 비슷한 한국 제품의 리뷰라고 사용
- 이 결과를 컬리 고객이나 컬리 상품에 대한 검증이라고 표현
- 라이선스 표기만 보고 기업 데모에서 원문·번역문을 자유롭게 재배포
- sentiment·emotion label을 맛·식감에 대한 정확한 aspect label이라고 간주

### 4.5 반입 전 추가 Gate

1. 저자에게 교육·기업 연계 데모에서의 저장, 한국어 번역, 임베딩, 파생 label, 짧은 원문 표시 허용을
   서면으로 확인한다.
2. 무작위 200건을 사람이 검수해 `상품 경험`, `배송·포장`, `일반 평가`, `판독 불가`로 나눈다.
3. 최소 20개 상품에서 상품 경험 리뷰가 각 20건 이상 남는지 확인한다.
4. 최소 두 개 이상의 감각 속성이 상품별로 반복되는지 확인한다.
5. 조건을 통과하면 300~500건을 층화 번역하고 그중 100건 이상을 사람 gold로 만든다.

## 5. 상품 facts와 리뷰의 조인 문제

K-FIND가 상품 facts를 충분히 제공하더라도, 외국 상품 리뷰는 그 facts와 자동으로 연결되지 않는다.
상품명 유사도는 다음 문제를 해결하지 못한다.

- 국가별 동일 브랜드의 성분·용량·제조공장 차이
- 같은 상품명의 flavor·규격·리뉴얼 차이
- 판매자 묶음상품과 단품의 차이
- UPC/GTIN이 없는 데이터의 오조인

따라서 하나의 답변에서 숫자 영양정보와 맛 평가를 함께 제시하려면 둘이 **동일한 상품**이라는 식별
근거가 필요하다. `K-FIND facts + 무관한 해외 리뷰`를 합치는 대신 다음 둘 중 하나를 선택해야 한다.

1. 해외 데이터의 상품만 대상으로 하고 그 상품의 공식 facts를 별도로 확보한다.
2. K-FIND에 있는 국내 제품을 대상으로 동의받은 리뷰를 직접 수집한다.

현재 프로젝트에는 2번이 더 적합하다.

## 6. 권고: 외부 proxy + 동의 수집 리뷰

### 6.1 실제 상품 리뷰 수집안

`우리가 임의로 만든 목데이터`가 아니라, 테스트 참여자가 실제 제품을 평가하고 정해진 이용범위에
동의하는 controlled consumer data를 만든다.

- 상품: K-FIND와 정확히 연결되는 12~15개 제품
- 목표: 상품당 20건, 총 240~300건
- 조건: 참여자가 라벨·제품을 실제 확인하거나 시식한 뒤 작성
- 구조화 항목: 단맛, 산미, 향, 점도·꾸덕함, 뒷맛, 1회분 만족도, 사용상황, 가격 체감
- 자유문: 좋았던 점, 아쉬운 점, 누구에게 맞을지
- 필수 동의: 저장, 분석, 한국어 정규화, embedding, 파생 label, 프로젝트 데모의 짧은 인용
- 개인정보: 실명 대신 익명 reviewer ID, 불필요한 건강정보 수집 금지

이 정도 규모는 대규모 추천모델 훈련에는 부족하지만, 제한된 상품군의 RAG 근거와 사용자 과제
평가에는 충분한 출발점이 될 수 있다.

### 6.2 역할 분담

```text
외부 공개 리뷰 7,947건
  → 필터·번역·aspect 추출·RAG 방식 검증

동의 수집 리뷰 240~300건 + K-FIND facts
  → 실제 동일 상품 비교 답변·근거 카드·사용자 테스트
```

외부 corpus에서 개발한 분류·정제 규칙을 동의 수집 리뷰에 적용하되, 외부 리뷰의 의견을 국내 상품에
이식하지 않는다.

## 7. 상용·제휴 경로

장기적으로는 데이터 판매업체보다 리뷰 원권리자 또는 리뷰 운영 플랫폼과의 계약이 더 적합하다.

| 경로 | 장점 | 반드시 계약에서 확인할 것 |
|---|---|---|
| Bazaarvoice 등 리뷰 syndication | 브랜드·리테일러의 검증 리뷰와 상품 연결 | 저장, export, 번역, embedding, LLM 입력, 파생 데이터, 표시 범위 |
| Bright Data 등 수집 데이터 | 대규모 상품·리뷰를 빠르게 확보 | UGC 원문 권리, 보증·면책, 삭제 요청, 모델 학습/검색 이용, 재배포 |
| 제조사·브랜드 제휴 | 국내 상품 facts와 리뷰의 정확한 연결 가능 | 고객 동의 원문, 이용 목적, 보유기간, 철회·삭제 절차 |

유료 구매 자체가 사용자 리뷰 저작물의 모든 권리를 이전한다는 뜻은 아니다. 계약서에 필요한 활용
범위가 명시되지 않으면 PoC 핵심 corpus로 채택하지 않는다.

## 8. 즉시 실행 순서

### Step 1 — 외부 데이터 권리 확인

- 방글라데시 데이터 저자에게 사용범위를 문의한다.
- 문의 답변, 저장소 license 화면, DOI, 버전을 Source Register에 보존한다.

### Step 2 — 200건 내용 audit

- category와 상품별로 층화해 200건을 검수한다.
- 상품 경험 리뷰 잔존율과 aspect 반복률을 계산한다.
- Gate 미달이면 PRDECT-ID를 보조 gold로만 사용하고 외부 corpus 채택을 중단한다.

### Step 3 — 국내 동의 수집 설계

- K-FIND에서 같은 category의 후보 12~15개와 정확한 식별키를 확정한다.
- 리뷰 문항, 참여자 안내문, 이용동의 범위, 익명화 방식을 만든다.
- 맛·식감 차이가 데이터에서 실제로 발생하는 category를 고른다.

### Step 4 — PoC corpus 확정

- 외부 proxy의 기술 평가 결과와 동의 수집 데이터의 동일상품 답변 결과를 분리 보고한다.
- 리뷰 수보다 `상품 선택에 쓸 수 있는 리뷰 수`를 핵심 수치로 사용한다.

## 9. 최종 판단

지금 바로 선택할 수 있는 답은 `Amazon 대규모 리뷰를 일단 사용`이 아니다.

> **기술 파이프라인은 권리 확인을 전제로 방글라데시 식품 리뷰 7,947건으로 검증하고, 실제 상품에
> 대한 챗봇 답변은 K-FIND 상품과 정확히 연결되는 동의 수집 리뷰 240~300건으로 검증한다.**

저자 확인이 실패하면 외부 corpus는 반입하지 않고, 동의 수집 데이터만으로 더 작은 PoC를 만든다.
그 경우에도 실제 평가자가 만든 원자료이므로 근거 없는 합성 리뷰보다 결과의 타당성과 설명 가능성이
높다.

## 10. 출처

### 국내

- AI Hub — [속성기반 감정분석 데이터](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603)
- AI Hub — [데이터 이용정책](https://aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105)
- bab2min/corpus — [네이버 쇼핑 리뷰 corpus](https://github.com/bab2min/corpus)
- KCI — [온라인 식품 리뷰 위해정보 탐지 연구](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART003100106)

### 해외 공개 데이터

- Mendeley Data — [Bangladeshi E-commerce Reviews, CC BY 4.0](https://data.mendeley.com/datasets/rzjfg7t9kf/1)
- Data in Brief — [연결 논문](https://pmc.ncbi.nlm.nih.gov/articles/PMC10838682/)
- Mendeley Data — [PRDECT-ID, CC BY 4.0](https://data.mendeley.com/datasets/574v66hf2v/1)
- UCI — [Recipe Reviews and User Feedback, CC BY 4.0](https://archive.ics.uci.edu/dataset/911/recipe+reviews+and+user+feedback+dataset)
- Stanford SNAP — [Amazon Fine Foods Reviews](https://snap.stanford.edu/data/web-FineFoods.html)
- Kaggle SNAP — [Amazon Fine Food Reviews의 CC0 표기 사본](https://www.kaggle.com/datasets/snap/amazon-fine-food-reviews)
- McAuley Lab — [Amazon Reviews 2023 라이선스 문의 답변](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1)
- BanglishRev — [Bangla-English Code-mixed E-commerce Reviews](https://huggingface.co/datasets/BanglishRev/bangla-english-and-code-mixed-ecommerce-review-dataset)
- americanas-tech — [B2W Reviews01](https://github.com/americanas-tech/b2w-reviews01)
- lapki — [Perekrestok Reviews](https://huggingface.co/datasets/lapki/perekrestok-reviews)
- CrawlFeeds — [Walmart Reviews](https://huggingface.co/datasets/crawlfeeds/walmart-reviews-dataset)
- Mendeley Data — [Mendeley Data FAQ](https://data.mendeley.com/faq)

### 상용·제휴 경로

- Bazaarvoice — [Ratings & Reviews](https://www.bazaarvoice.com/products/ratings-and-reviews/)
- Bazaarvoice — [API Terms of Use](https://www.bazaarvoice.com/legal/terms-of-use/api/)
- Bright Data — [Amazon datasets](https://brightdata.com/products/datasets/amazon)
- Bright Data — [Amazon Reviews API](https://docs.brightdata.com/api-reference/scrapers/e-commerce-apis/amazon-reviews-collect-by-url)
