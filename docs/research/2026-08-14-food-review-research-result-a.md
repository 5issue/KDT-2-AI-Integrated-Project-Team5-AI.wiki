# 식품 상품 리뷰 데이터 실사 보고서 (2026-08-14 기준)

## 1. Executive conclusion

**한 문장 결론:** 공개 데이터만으로 "한국 식품 상품 ↔ 리뷰 본문 + K-FIND 조인 + 기업연계 PoC 사용권"을 모두 충족하는 단일 corpus는 2026년 8월 현재 발견되지 않으며(선행 가설 1·8 독립 검증됨), 데이터 규모가 최상급인 해외 corpus(Amazon Reviews 2023 Grocery, 리뷰 14.3M·상품 603.2K)는 권리 측면에서 기업연계 PoC에 부적합(Red)하므로, **동의 기반 소량 자체 수집(Plan A)을 핵심축으로 하고 CC 라이선스 해외 corpus(Plan B)를 보조로 병행**하는 것이 가장 타당하다.

**가장 유력한 후보 (데이터 적합성 vs 권리 명확성의 상충):**
- **Amazon Reviews 2023 – Grocery_and_Gourmet_Food** — 데이터 적합성 최상(리뷰 14.3M건, 상품 603.2K개) [공식 확인]. 그러나 원제공자(McAuley Lab)가 라이선스를 부여할 위치가 아니며("we are not in a position to offer a license") Amazon UGC는 비상업 학술연구 한정 → 기업연계 PoC에 **Red**.
- **PRDECT-ID (인도네시아, Tokopedia)** — 권리 표시 명확(CC BY), Price·Number Sold·Customer Rating 필드 존재. 그러나 식품(Food and Drink) 부분이 소량 → **Yellow**(원 UGC 권리 확인 필요).
- **Bangladesh Daraz/Pickaboo 감정·감성 데이터** — 78,130건·152 카테고리, 저장소 CC BY 4.0, Product Name·Product Category 필드 존재 → **Yellow**.

**지금 당장 실행할 데이터 조합:** ① K-FIND(식품영양성분 DB, 32.7만 건 공개 Open API)를 상품 fact 축으로 확정 → ② 소수(20~40개) 한국 식품 상품에 대해 참여자 동의 기반 리뷰를 직접 수집(Plan A, K-FIND 식품코드 사전 매핑) → ③ 병행하여 aspect·taste·texture 분류기 학습·평가 보조에는 AI Hub 속성기반 감정분석 데이터와 CC 라이선스 해외 corpus를 사용.

## 2. 새로 발견한 후보

기존 선행 조사에 없던 후보 위주.

| 데이터셋 | 국가·언어 | 식품 범위 | 리뷰 수 | 상품 수 | 상품 연결키 | 라이선스 | 원 UGC 권리 | 실제 audit | 판정 |
|---|---|---|---:|---:|---|---|---|---|---|
| Amazon Reviews 2023 – Grocery_and_Gourmet_Food | 미국·영어 | 식료품·gourmet 전체 | 14.3M | 603.2K | parent_asin, ASIN, 일부 UPC(details) | 공식 라이선스 없음(인용 요구) | Amazon ToS: 비상업 학술연구 한정 | 미검증(streaming 필요) | Red(기업 PoC 기준) |
| Rakuten Ichiba Dataset (NII IDR) | 일본·일본어 | 식품 genre 포함 전체 | 약 70M(item review) | 약 283M items | item ID, genre | NII IDR 신청·학술 한정 | 제3자 UGC, 학술 목적 심사 | 미검증(신청 필요) | Red/Yellow |
| Bangladesh Daraz/Pickaboo Sentiment&Emotion (Mendeley 10.17632/rzjfg7t9kf.1) | 방글라데시·벵골어+영어 | 152 카테고리 중 식품 일부 | 78,130 | 상품명 문자열(고유 ID 없음) | 저장소 CC BY 4.0 | 제3자 UGC 권리 확인 필요 | 미검증 | Yellow |
| PRDECT-ID (Mendeley 10.17632/574v66hf2v.1) | 인도네시아·인니어 | 29 카테고리 중 Food and Drink | 5,400(전체) | 상품명·가격·판매량 필드 | CC BY(Mendeley) | 제3자(Tokopedia) UGC 확인 필요 | 미검증 | Yellow |
| JD.com Reviews (Rutgers WISE / Yongfeng Zhang) | 중국·중국어 | 15개 1차 카테고리 중 식품 | 60M+ | 100K+ | product ID | 명시 라이선스 없음(Baidu pan 배포) | 제3자 UGC, 라이선스 부재 | 미검증 | Red |
| Flipkart Product Review (Kaggle) | 인도·영어 | 104종 상품군 중 식품 소량 | ~194K | ~104 product type | ProductName(문자열) | Kaggle 표기 불명확 | 제3자 UGC | 미검증 | Red |
| Open Food Facts (리뷰 아님, facts) | 글로벌·다국어 | 식품 전반 | 리뷰 없음 | 4,000,000+ products | EAN/UPC/GTIN 바코드 | ODbL | 커뮤니티 기여 데이터 | 스키마 확인 | 보조(Green, facts용) |

## 3. 전체 후보 비교 (Green / Yellow / Red)

**Green (현 PoC 범위 설명 가능):**
- **K-FIND 식품영양성분 DB** (facts 전용, 리뷰 아님) — 공공데이터 Open API, 상품 fact 축으로 사용 가능.
- **Open Food Facts** (facts 전용, ODbL) — 해외 상품 fact 조인용. ODbL은 상업·비상업 사용 모두 허용하되 출처 표기와 개선분 공유(share-alike) 조건.
- **동의 기반 자체 수집** (Plan A) — 권리를 프로젝트가 직접 확보.

**Yellow (조건부·비상업·share-alike·제3자 UGC 등 추가 서면 확인 필요):**
- **PRDECT-ID** — CC BY이나 원 Tokopedia UGC 권리 확인 필요, 식품 부분 소량.
- **Bangladesh Daraz/Pickaboo** — 저장소 CC BY 4.0이나 원 Daraz/Pickaboo UGC 권리 확인 필요, 상품 고유 ID 부재.
- **AI Hub 속성기반 감정분석 데이터** — 약 25만 건, 상품명 마스킹·식품 SKU 부재로 aspect 분류 보조용.

**Red (라이선스 부재·원출처 불명·목적 부적합):**
- **Amazon Reviews 2023 / Amazon Fine Foods** — 규모·스키마 최적이나 원권리 미해결, 비상업 학술 한정.
- **Rakuten Ichiba (NII IDR)** — 학술 한정 신청, 기업 PoC 부적합.
- **JD.com / Flipkart Kaggle 미러** — 라이선스 부재·원출처 UGC.

## 4. 상위 후보 실제 audit

### 4-1. Amazon Reviews 2023 – Grocery_and_Gourmet_Food
- **원본 URL:** https://amazon-reviews-2023.github.io/main.html (확인일 2026-08-14) / HF: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023 / 논문 Hou et al. 2024, arXiv:2403.03952 "Bridging Language and Items for Retrieval and Recommendation".
- **파일·스키마:** `review_categories/Grocery_and_Gourmet_Food.jsonl.gz` + `meta_Grocery_and_Gourmet_Food.jsonl.gz`. 리뷰 필드: rating, title, text, parent_asin, timestamp, helpful_vote; 메타 필드: title, average_rating, price, store, categories, details(UPC 등), parent_asin. [공식 확인]
- **전체·식품 부분 수치:** 전체 코퍼스는 "571.54 million reviews spanning from May 1996 to September 2023" 33개 카테고리 [공식 확인]. 식품 부분(카테고리 표): **#User 7.0M, #Item 603.2K, #Rating(리뷰) 14.3M, #R_Token 579.5M, #M_Token 462.8M** [공식 확인, 서브에이전트 재확인].
- **상품별 리뷰 밀도:** 14.3M/603.2K ≈ 상품당 평균 약 24건(단순 평균). 실제 분포는 롱테일로 p25/중앙값은 훨씬 낮을 것으로 추정되나 [미확인] — audit 필요. 5-core benchmark 파일이 제공되어 상품당 리뷰 5건 이상 필터링이 용이함 [공식 확인]. 공식 정의 유의: "We count the number of items based on user reviews rather than item metadata files."
- **내용 audit:** 파일 미다운로드 → **`샘플 미검증`**. 맛·식감·신선도·용도 aspect 실제 비율은 직접 audit로만 확정 가능.
- **PII·번역 위험:** user_id 포함, reviewer 실명 없음. 번역 필요(영→한).
- **가능/불가능 주장:** 데이터 적합성으로는 최소 PoC Gate를 초과 달성 가능. 그러나 **기업연계 PoC 권리는 확보 불가** → 이 데이터로 "한국 상품 후기"를 주장할 수 없고, 상업/기업 맥락 사용 불가.

### 4-2. Amazon Fine Foods (SNAP)
- **원본:** Stanford SNAP(snap.stanford.edu/data/web-FineFoods.html); HF 미러 jhan21/amazon-food-reviews-dataset (확인일 2026-08-14); 논문 McAuley & Leskovec (2013).
- **수치:** **568,454건 리뷰, 74,258 상품, 256,059 사용자** (논문 "This dataset contains 568,454 reviews on 74,258 products", SNAP 페이지 "all ~500,000 reviews up to October 2012") [2차 확인].
- **라이선스 충돌:** HF 카드 본문은 CC BY-SA 4.0 언급, badge는 cc0-1.0 표기 → **충돌**. Stanford 원페이지 명시적 라이선스 없음. 가장 보수적으로 **원 UGC 권리 미해결(Red)** 판정. (선행 가설 5 검증됨: Kaggle/HF의 CC0 표기만으로 Amazon UGC 권리가 해결되지 않음.)

### 4-3. AI Hub 속성기반 감정분석 데이터
- **원본:** https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603 (확인일 2026-08-14).
- **수치·스키마:** 약 25만 건. 필드: RawText, Source(쇼핑몰), Domain(예: 패션), MainCategory(예: 여성의류), ProductName(마스킹, 예 "OO 플**"), ReviewScore, RDate, GeneralPolarity, Aspects[{Aspect, SentimentText, SentimentWord, SentimentPolarity}] [공식 확인, 샘플].
- **판정:** 한국어 aspect·sentiment 스팬 태깅이 우수하나 (1) 상품명 마스킹으로 안정적 SKU 부재, (2) 식품 category·K-FIND 조인 불가. **선행 가설 2 검증됨** — 식품 상품 비교용 핵심 corpus 불가, 한국어 aspect 분류/평가 보조용. 샘플의 aspect는 착용감·디자인·가격 등 범용 aspect 중심으로, taste·texture 전용 taxonomy는 아님(따라서 sentiment label을 맛·식감 aspect label로 치환 해석 금지).

### 4-4. Bangladesh Daraz/Pickaboo
- **원본:** Mendeley 10.17632/rzjfg7t9kf.1; 논문 Rashid, Hasan et al. (2024) Data in Brief 53, 110052 (확인일 2026-08-14).
- **수치·스키마:** "the dataset encompasses 78,130 samples across 152 product categories". 컬럼: Rating, Review text, Product Name, Product Category, annotated Emotion, overall Sentiment, Data Source [공식 확인]. 원출처 daraz.com.bd, pickaboo.com, 수집처 East West University. 상품 고유 ID 없음(상품명 문자열).
- **판정:** 저장소 CC BY 4.0(open access 논문). 원 Daraz/Pickaboo UGC 권리는 별도 확인 필요 → Yellow. 식품 부분만 별도 계산 필요(선행 조사 7,947건·69 상품명 주장은 [미확인] — 직접 audit 필요).

### 4-5. PRDECT-ID (인도네시아 Tokopedia)
- **원본:** Mendeley 10.17632/574v66hf2v.1; 논문 Sutoyo et al. (2022) Data in Brief 44, 108554 (확인일 2026-08-14).
- **수치·스키마:** "The PRDECT-ID dataset contains 5400 product reviews, spread over 29 different product categories" 중 Food and Drink 포함. 추출 속성: Location, Price, Overall Rating, Number Sold, Total Review, Customer Rating + 감정 라벨(love/happiness/anger/fear/sadness) [공식 확인].
- **판정:** CC BY(Mendeley), 원 Tokopedia UGC 권리 확인 필요 → Yellow. 식품 부분 소량으로 단독 Gate 미달 예상(선행 가설 4와 방향 일치, 단 이 데이터는 Tokopedia이며 PRDECT-ID의 Food&Drink 부분 정확 건수는 직접 audit 필요).

## 5. 라이선스·권리 원장

| 후보 | 파일 라이선스 | 원 리뷰 출처 | 연구 | 기업교육 데모 | 번역 | 임베딩/RAG | 파생 label | 일부 표시 | 재배포 | 추가 확인 질문 |
|---|---|---|---|---|---|---|---|---|---|---|
| Amazon Reviews 2023 | 없음(인용 요구) | Amazon UGC | 가능(비상업) | 불가 | 회색 | 회색 | 회색 | 불가 권장 | 불가 | 기업연계 PoC 사용 가부, 발췌 표시 가부 |
| Amazon Fine Foods | CC BY-SA/CC0 충돌 | Amazon UGC | 가능(비상업) | 불가 권장 | 회색 | 회색 | 회색 | 불가 권장 | 불가 권장 | 원 UGC 권리·라이선스 충돌 해소 |
| AI Hub 속성기반 | AI Hub 이용약관 | 쇼핑몰 UGC(마스킹) | 가능 | 조건부 | 해당없음(한국어) | 조건부 | 가능 | 조건부 | 제한 | 기업 프로젝트 활용 범위, 외부 반출 |
| Bangladesh Daraz | CC BY 4.0(저장소) | Daraz/Pickaboo UGC | 가능 | 조건부 | 가능(표시) | 가능 | 가능 | 조건부 | 조건부(BY) | 원 플랫폼 UGC 권리 |
| PRDECT-ID | CC BY(Mendeley) | Tokopedia UGC | 가능 | 조건부 | 가능(표시) | 가능 | 가능 | 조건부 | 조건부(BY) | 원 Tokopedia UGC 권리 |
| Open Food Facts | ODbL | 커뮤니티 | 가능 | 가능(상업 허용) | 가능 | 가능 | 가능 | 가능(표시) | 가능(share-alike) | 없음(facts) |
| K-FIND | 공공데이터 이용약관 | 식약처·관계부처 | 가능 | 가능 | 해당없음 | 가능 | 가능 | 가능 | 조건부 | 없음(facts) |

주: 업로더가 CC BY/CC0를 표시했더라도 원문이 제3자 플랫폼 UGC이면 **`원 UGC 권리 확인 필요`**로 별도 표기했다. 번역이 원 데이터의 라이선스 문제를 해결하지 않는다.

## 6. Product facts 조인 가능성

| 후보 | 리뷰 식별자 | facts 식별자 | 정확 조인 가능 여부 | 예상 오류 | K-FIND와의 관계 |
|---|---|---|---|---|---|
| Amazon Reviews 2023 | parent_asin, 일부 UPC | Open Food Facts EAN/UPC | 부분 가능(UPC 있을 때) | UPC 결측 다수 | K-FIND는 한국 상품 중심, 미국 상품 조인 불가 |
| Bangladesh Daraz | 상품명 문자열 | 없음 | 문자열 매칭만 | 높음 | K-FIND 조인 불가(한국 상품 아님) |
| PRDECT-ID | 상품명 문자열 | 없음 | 문자열 매칭만 | 높음 | K-FIND 조인 불가 |
| 자체 수집(Plan A) | 수집 시 K-FIND 코드 부여 | K-FIND 식품코드·품목제조보고번호 | 가능(설계로 보장) | 낮음 | 직접 조인 설계 |

한국 상품 fact와 다른 나라 리뷰를 합치는 방법은 권고하지 않는다. K-FIND 정확 조인은 자체 수집(Plan A)에서 상품 선택 시 식품코드/품목제조보고번호를 사전 부여할 때만 신뢰 가능하다. K-FIND는 식품코드·품목제조보고번호·업체명·영양성분(130여 종)·원산지 필드를 제공한다.

## 7. 대안 수집 경로 비교

| 경로 | 예상 규모 | 상품 조인 정확도 | 비용 | 소요기간 | 권리 증빙 | 개인정보 | 번역 | PoC 타당성 |
|---|---|---|---|---|---|---|---|---|
| 공개 CC corpus(해외) | 수천~수만 | 낮음(문자열) | 무료 | 즉시 | 저장소 CC + 원 UGC 확인 | 닉네임 위험 | 필요 | 중(해외 상품 유지 시) |
| 동의 기반 자체 수집 | 상품 20~40 × 리뷰 20~50 | 높음(설계) | 참여자 사례비 견적 필요 | 2~4주 | 동의서로 확보 | 동의로 관리 | 불필요 | 높음 |
| 브랜드·리테일러 제휴 | 브랜드별 상이 | 높음 | 견적 필요 | 4주+ | 계약으로 확보 | 계약 관리 | 불필요 | 높음(성사 시) |
| Bazaarvoice syndication | 대규모, GTIN/UPC 매핑 | 높음 | 구현·온보딩 상당 규모(견적 필요) | 수주~ | 계약, 단 UGC 재사용 범위 별도 협의 | 관리 | 경우별 | 중(비용·계약) |
| Bright Data 등 상용 수집 | 대규모(Amazon reviews 41.9M+ 광고) | 중~높음 | $2.50/1,000건, 100K건 $250부터 | 즉시~ | 판매자 약관, 단 원 UGC 권리 미자동해결 | 위험 | 필요 | 중(권리 리스크) |
| 해외 상품 유지 + 해당국 facts | corpus 규모 | 중 | 무료 | 즉시 | corpus 권리 따름 | corpus 따름 | 필요 | 중(한국 상품 아님 명시) |

유료 구매(Bright Data 등)가 제3자 UGC 권리를 자동 해결하지 않는다. Bazaarvoice는 API가 ProductId 단위 조회를 요구하고 syndication 콘텐츠는 별도 계약·public display 조건이 붙는다.

## 8. 권고 PoC 데이터 구성안 3개

### Plan A — 권리·상품 연결 최강 (권장)
- **상품 수:** K-FIND에 존재하는 한국 식품 20~40개(비교군 예: 그릭요거트 5~8종, 단백질바 5~8종, 시리얼 5~8종).
- **리뷰 수:** 상품당 정제 후 product-experience 리뷰 20~50건(참여자 동의 수집).
- **작업:** 상품 선정 → K-FIND 식품코드/품목제조보고번호 사전 매핑 → 동의서 기반 시식·사용 평가 수집(맛·식감·신선도·용도 프롬프트 포함) → aspect 라벨링.
- **검증 기능:** 상품 비교·근거 제시·trade-off 설명 전 기능.
- **포기하는 주장:** 대규모 일반화, 시장 전수 커버리지.

### Plan B — 2~4주 내 현실안
- CC 라이선스 해외 corpus(PRDECT-ID Food&Drink + Bangladesh Daraz 식품 부분)에서 20+ 상품·상품당 20+ 리뷰 확보 가능성을 audit → 통과 시 해당 국가 상품을 PoC 상품으로 채택하고 Open Food Facts로 facts 조인.
- **작업:** 식품 부분 필터링·정제 → 원 UGC 권리 확인 문의 발송(§10) → 번역·임베딩.
- **검증 기능:** 비교·근거·trade-off(단, 외국 상품·외국어 기반).
- **포기하는 주장:** "한국 상품" 후기, K-FIND 조인.

### Plan C — 외부 리뷰 미사용 최소안
- AI Hub 속성기반 감정분석 데이터로 한국어 aspect·sentiment 분류기만 학습/평가 + K-FIND facts로 상품 비교 로직 구성. 리뷰 근거 대신 fact 기반 비교만 시연.
- **포기하는 주장:** 소비자 경험(맛·식감·신선도) 기반 근거 제시.

## 9. 즉시 실행 체크리스트 (5영업일)
1. **K-FIND Open API 신청** 및 식품코드·품목제조보고번호·영양성분 필드 스키마 확정(담당: 데이터). data.go.kr 15127578.
2. **Amazon Reviews 2023 Grocery 5-core 파일 streaming**으로 상품당 리뷰 분포(p25/중앙값/p75/최대) 실제 계산 — 권리와 별개로 데이터 벤치마크 확보(담당: ML).
3. **Bangladesh Daraz·PRDECT-ID 파일 다운로드** 후 식품 부분만 필터링, 상품×리뷰 밀도·product-experience 비율 100~200건 audit(담당: 데이터).
4. **동의 기반 수집 프로토콜**(동의서·프롬프트·개인정보 처리) 초안 작성 및 법무 검토 요청(담당: PM+법무).
5. **상위 데이터 제공자 문의 발송**(McAuley Lab yphou@ucsd.edu, Mendeley Daraz·PRDECT-ID 저자)에 이용범위 문의(§10 문안 사용).

## 10. 문의 문안 (영문)

> **Subject:** License scope inquiry for a company-linked educational PoC
>
> Dear [Provider],
> We are evaluating your dataset [name / DOI / URL] for a **non-public, educational-but-company-linked proof-of-concept** chatbot that compares food products. Could you clarify whether the following uses are permitted, and under what conditions:
> 1) **educational but company-linked PoC** use;
> 2) **local storage and cleaning**;
> 3) **Korean translation** of the review text;
> 4) generating **embeddings and RAG retrieval** indexes;
> 5) using the text as **LLM input**;
> 6) creating **derived aspect/sentiment labels**;
> 7) **display of short original/translated excerpts** in a non-public demo;
> 8) any **retention and deletion requirements** we must follow.
>
> We also ask whether the end-user-generated review content carries any **third-party rights (platform terms)** beyond the repository license, and whom we should contact for written confirmation.
> Thank you for your guidance.

## 11. 출처·근거 원장
- **Amazon Reviews'23 공식 통계** — amazon-reviews-2023.github.io/main.html, 확인 2026-08-14 — 전체 571.54M·Grocery #User 7.0M/#Item 603.2K/#Rating 14.3M/#R_Token 579.5M/#M_Token 462.8M. [공식 확인]
- **McAuley-Lab/Amazon-Reviews-2023** — huggingface.co, 확인 2026-08-14 — 스키마·라이선스 부재 확인. 라이선스 논의 스레드 #1 "Dataset License?"(binga, pinned) 존재 확인(내용 직접 열람 불가). [공식 확인/일부 미확인]
- **McAuley Lab UCSD 배포 페이지** — "we are not in a position to offer a license or control its use, however we request that the data be used for research purposes." [공식 확인]
- **AI Hub 속성기반 감정분석 데이터** — aihub.or.kr dataSetSn=71603, 확인 2026-08-14 — 약 25만 건, 스키마·상품명 마스킹. [공식 확인]
- **Bangladesh Daraz/Pickaboo** — Mendeley 10.17632/rzjfg7t9kf.1, Data in Brief 53:110052 — 78,130건·152 카테고리·CC BY 4.0. [공식 확인]
- **PRDECT-ID** — Mendeley 10.17632/574v66hf2v.1, Data in Brief 44:108554 — 5,400건·29 카테고리(Food and Drink 포함)·CC BY. [공식 확인]
- **Amazon Fine Foods** — SNAP web-FineFoods; McAuley & Leskovec 2013 — 568,454 리뷰·74,258 상품·256,059 사용자. HF 미러 라이선스 badge/본문 충돌. [2차 확인]
- **K-FIND** — foodsafetykorea.go.kr/various, data.go.kr 15127578, e-health.go.kr 보도(2026-07) — 32.7만 건 공개, 식품코드·품목제조보고번호·영양성분 필드. [공식 확인]
- **Open Food Facts** — world.openfoodfacts.org/data — ODbL, 4,000,000+ products, EAN/UPC/GTIN. "Anyone can use it for any purpose - commercial or non-commercial - provided the source ... is attributed and improvements ... are shared." [공식 확인]
- **NII IDR Rakuten Dataset** — nii.ac.jp/dsc/idr/rakuten — 약 70M item review·학술 신청. [공식 확인]
- **Bazaarvoice API Terms** — developers.bazaarvoice.com — ProductId 단위·syndication 별도 계약. [공식 확인]
- **Bright Data Amazon reviews dataset** — brightdata.com/products/datasets/amazon — $2.50/1,000건, 100K건 $250부터, Amazon Reviews 41.9M+ records 광고. [공식 확인]

---

### 선행 가설 검증 요약
1. (한국 공개 corpus 부재) — **지지**: 상품 ID/명+리뷰 본문 규모 corpus 미발견.
2. (AI Hub 속성기반은 식품·SKU 부재, 보조용) — **지지**(샘플 스키마 직접 확인).
3. (Bangladesh 78,130건·CC BY, UGC 권리 별도) — **지지**(수치·컬럼 공식 확인, 식품 7,947건·69 상품명 세부수치는 미검증).
4. (PRDECT-ID Food&Drink 소량) — **방향 일치**(전체 5,400건, 식품 부분 정확수치 audit 필요).
5. (Amazon Fine Foods 라이선스 미해결) — **지지**(CC0/CC BY-SA 충돌 확인).
6. (Amazon Reviews 2023 제공자 라이선스 부여 불가) — **지지**(McAuley Lab 공식 문구 확인).
7. (UCI Recipe Reviews는 레시피 후기) — 본 조사에서 반박 근거 없음, 보조 corpus로만 인정.
8. (단일 충족 corpus 부재) — **지지**.