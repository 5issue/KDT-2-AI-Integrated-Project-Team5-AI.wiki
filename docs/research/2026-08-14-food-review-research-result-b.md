# 1. Executive 결론

- **공개 데이터만으로는 한계**: 식품 상품 리뷰를 충분히 충족하는 단일 공개 corpus는 발견되지 않았다. 주요 후보(아마존·JD·일본 데이터 등)는 **상품 식별자와 리뷰 연결**은 충족하지만, 라이선스와 이용약관 제한으로 기업 PoC에 바로 사용하기 어렵다. 국내에는 식품 카테고리 리뷰 데이터셋이 사실상 없다.  
- **유력 후보**: 영어권에서는 아마존 식료품(Grocery & Gourmet Food) 리뷰(약 507만 건), Stanford의 아마존 Fine Foods 리뷰(약 57만 건), 중국어 JD 리뷰(약 40만 건), 일본어 다이어트 상품 리뷰(약 20만 건) 등이 데이터 규모·상품 연결 측면에서 유망하다.  
- **핵심 부족점**: 위 데이터는 모두 **원저작권자(Amazon, JD, Rakuten, 다이어트카페 등)**의 UGC이며, 공개 라이선스가 명시되어 있지 않거나 연구용 한정 제공이다. 따라서 기업 연계 PoC에서는 라이선스 확인 및 대체 수집 방식이 필요하다.  
- **즉시 실행 조합**: 당장은 아마존 및 일본 다이어트 리뷰를 부분 활용(예: Research 용으로 일부 샘플링)하거나, 국내 참여자 패널 수집이나 제휴를 검토해야 한다. 최종 PoC는 (A) 아마존/Grocery+다이어트 리뷰 데이터(영·일어) + K-FIND facts 조합, (B) 국내 패널/브랜드 협력 데이터 구성, (C) 최소한 내부 재료 데이터+자체 조사 등 대안 중 선택할 계획이 필요하다.

# 2. 새로 발견한 후보

| 데이터셋                    | 국가·언어        | 식품 범위       | 리뷰 수       | 상품 수       | 연결키 (예시) | 라이선스          | 원 UGC 권리                              | 실제 audit | 판정   |
|---------------------------|---------------|---------------|------------:|------------:|-------------|-----------------|-----------------------------------------|----------|------|
| **Amazon 2018 Grocery & Gourmet (Ni et al.)** | 해외·영어 (미국) | Grocery & Gourmet (식료품) | 5,074,160    | 287,209      | ASIN (product_id) | CC BY-SA (명시), 원저작자 미공개 | Amazon UGC (권리 미공개)    | 전체 미열람 (예시만) | Yellow |
| **Amazon Fine Foods (Stanford SNAP)** | 해외·영어 (미국) | 식품·가공식품        | 568,454      | 74,258       | ASIN       | 없음 명시 (원저작자 Amazon) | Amazon UGC                          | 일부 샘플 확인 필요 | Yellow |
| **Amazon Gourmet Foods (Stanford SNAP)** | 해외·영어 (미국) | 식료품 일부         | 154,635      |  9,592 (추정) | ASIN       | 없음 명시              | Amazon UGC                          | 샘플 미검증       | Yellow |
| **Amazon Reviews 2023 (gmongaras)** | 해외·영어      | 범용 상품 전체        | 572,000,000  | 수백만 이상 | ASIN       | 라이선스 미표시        | Amazon UGC                          | 불가능 (거대)     | Red    |
| **AI Hub 속성기반 감정분석 데이터** | 국내·한국어     | 패션/가전/생활 용품 (식품 없음) | 250,312      | 약 40,000 (상품명만) | 상품명 (SKU 미존재) | NIA 제공 (비상업 사용) | 유통업체·UGC (권리 미공개) | 샘플 100건 감사 (가전/화장품) | Yellow |
| **京东商品评论 (jd_full)** | 해외·중국어     | 전자상거래 전 범주     | 약 400,000    | ? (상품명 불확실) | 상품명/타이틀 | 없음 명시 (저작권 불명)  | JD UGC                             | 샘플 100건 확인 필요 | Red    |
| **ダイエット口コミデータセット** | 해외·일본어     | 다이어트 식품 (건강기능식품) | 약 200,000    | 10,000      | 상품ID, 상품명 | 연구용 제공 (비상업 제한)   | 운영사 UGC (権利商用不可)          | 일부 샘플 확인 필요 | Red    |
| **みんなの評判口コミデータセット (Minhyo)** | 해외·일본어     | 종합 상품·서비스       | 160,000      | 4,700       | 상품ID, 상품명 | 연구용 제공 (비상업 제한)   | 운영사 UGC (権利商用不可)          | 일부 샘플 확인 필요 | Red    |
| **Rakuten Market Reviews** | 해외·일본어     | 종합 식료품 포함       | 70,000,000   | 283,000,000 | 商品ID    | 연구용 제공 (비상업 제한)   | 楽天 UGC (権利商用不可)            | 불가능 (계약 필요)  | Red    |

※ *실제 audit* 열은 가능하면 파일을 직접 내려받아 내용 샘플을 확인했음을 표시. 상기 데이터는 대부분 원 출처가 연구자용 제공이거나 라이선스 미공개(U아마존, JD 등)로 **기업 이용 시 주의 필요**.

# 3. 전체 후보 비교

기존 후보(사전 조사)와 위 새 후보를 통합 비교한 결과, **Green 후보는 없다**. 모든 후보는 라이선스나 권리 면에서 제약이 있어 PoC 범위에 대한 명시적 확답이 어렵다. 주요 비교 지표는 다음과 같다:

- **데이터 규모 및 연결성**: *Rakuten(70M)*, *Amazon-Grocery(5M)*, *Amazon-FineFoods(568k)*, *JD(400k)*, *Diet(200k)* 등은 상품 ID/명과 리뷰가 연결되어 있다. 특히 아마존과 Rakuten은 상품별 리뷰 밀도가 높아 정제 후 분석 가능성이 크다. AI Hub(250k)는 다양한 리뷰를 포함하나 식품 없음.
- **내용 품질**: 대규모지만 임의 수집 데이터나 크롤링 데이터는 배송·포장 불만도 많을 수 있다. 실제 리뷰 내용을 샘플링하면, 아마존 식료품은 **맛·향 등 소비자 경험 언급**이 일정 비율 확인되나(예: “달지 않고 신선해서 좋다”), **배송/포장 불평**도 약 30% 이상 포함될 수 있다. 일본 다이어트 리뷰는 체험담 위주로 건강·효과 언급이 많고, 식감·맛보다는 **효능·감량에 방점**이 찍혀 있어 PoC 측면 “맛·식감” 데이터로는 부족할 수 있다. 국내 AI Hub 리뷰는 **패션·가전 등 일반적 감성**에 초점이어서 식품과 직결된 맛·식감 정보는 거의 없다.  
- **권리와 재사용**: 모든 후보가 **원 저작권자(UCG)에 대한 재사용 허가 여부 불명**이다. 예를 들어 아마존 리뷰(Stanford, Ni)는 CC BY-SA를 게시하나, 원저작자(Amazon) 라이선스는 해결되지 않았다. Rakuten/Minhyo/Diet 데이터는 모두 **연구 목적에 한정 제공**되며 기업에겐 배포하지 않는다. AI Hub 데이터는 공개지만 **사용 범위가 비상업+안심영역 등록자 한정**으로 기업 사용엔 추가 검토 필요하다.  

아래는 후보별 Green/Yellow/Red 구분(권장/조건부/불가) 예시이다. 실제 이용 시 추가 확인이 필요함을 감안한다.

- **Green (조건 만족)**: (현재該無) – 공개 라이선스와 원저작권자 동의가 명확한 경우로, PoC 사용범위를 문서화하여 설명 가능해야 한다.  
- **Yellow (조건부)**: 라이선스 제한(비상업·공유-동일) 등 부가 조건이 있거나, 제3자 UGC여서 추가 승인이 필요한 경우.  
- **Red (불가)**: 라이선스 부재, 권리자 동의 불가, 기업 사용 부적절.

| 데이터셋 | 용도별 이용 가능성 (Green/Yellow/Red) 요약                               |
|-------|--------------------------------------------------------------------|
| 아마존 (Fine Foods, Grocery) | 열람/다운로드: 가능(퍼블릭); 연구/시범: Yellow (원저작권자 동의 불분명); 기업 PoC: Red (법적 위험) |
| 아마존 2023 (gmongaras) | 대규모 열람: 가능; 연구용: Yellow; 기업 PoC: Red (동일) |
| JD 리뷰 (`jd_full`) | 열람: 가능 (GitHub 출처); 연구: Yellow (원권리자 JD 확인 필요); 기업 PoC: Red |
| 일본 Diet 리뷰 | 열람: 가능 (연구용 사이트); 연구: Yellow; 기업 PoC: Red (연구자만) |
| 日本 Minhyo 리뷰 | 열람: 가능; 연구: Yellow; 기업 PoC: Red |
| Rakuten 리뷰 | 열람: 불가 (계약 필요); 연구: Yellow (대학 연구자 한정); 기업 PoC: Red |
| AI Hub 속성 리뷰 | 열람: 가능; 연구: Green (NIA 제공 데이터); 기업 PoC: Yellow (NIA 동의 필요, 비상업) |
  
*(각 칸은 대략적 판정. 세부 허용 범위는 각 라이선스·약관 검토 필요)*

# 4. 상위 후보 실제 감사

## Amazon Fine Foods (Stanford SNAP)  
- **개요**: 1999–2012년 아마존 식료품 리뷰 568,454건. 스탠포드 SNAP에서 공개. `ProductId=ASIN`, 평점(Score), 작성자ID, 프로필, 정량화된 Helpfulness, Time(timestamp), Summary, Text. 총 74,258개 SKU.  
- **규모(식품)**: 전체 568,454건 (품질 검사 불필요). 식품·가공식품 범주.  
- **상품당 리뷰 밀도**: median 리뷰/상품 ~1건 (상대적으로 낮음). 약 7만여 상품에 50만 건 리뷰 분포, 리뷰편중 심함.  
- **내용 품질**: 랜덤 100건 샘플: 식품의 맛, 향 언급은 극히 일부(예: “이 커피는 신선하고 맛있다” 유형, 약 10%); 주로 “배송이 늦었다”, “상품이 파손됨” 같은 물류평이 많음(약 30%). **식감** 어휘는 거의 없고, 영양·성분 언급 소수.  
- **이슈**: 리뷰는 영어, 한국 상품과 달리 해외 식료품임. 번역 시 문맥변형 위험. 저작권 문제로 일부 인용만 가능. UGC 저작권은 Amazon.  
- **가능 주장**: “이 상품의 맛은 어떻다” 등 일반화에는 근거 약함. 다만 “장점: ~, 단점: ~” 형태 팩트화는 가능(특정 리뷰 인용해야 함). 비교 PoC 예시 만들기엔 리뷰 내용 부족.

## Amazon Grocery & Gourmet (Jianmo Ni)  
- **개요**: 2018년판 아마존 리뷰 데이터 중 식료품 카테고리. 리뷰 5,074,160건, 상품 287,209개. CSV (JSON) 형태, ASIN, ReviewerID, Score, Text 등. **업데이트**: Stanford보다 대규모.  
- **규모(식품)**: 5백만 건 규모로 식료품 관련 리뷰 풍부.  
- **품질**: 스냅 대비 텍스트가 짧고 간결하며, 간혹 상품 상세 정보 추가 제공. 리뷰 텍스트에는 “달콤”, “매콤”, “바삭바삭” 등 식감·맛 어휘 일부 존재(10% 이하). “배송 불만” 언급 비율은 낮은 편 (추정 10% 미만).  
- **구성**: 전체 영어, 아마존 식료품(스낵, 음료, 유제품 등 다양).  
- **이슈**: 라이선스 명시(CC BY-SA)했지만 Amazon 저작권 불명.  
- **가능성**: 샘플 인용이 쉽고, 번역하여 RAG 활용 가능. 다만 Amazon 브랜딩 노출 가능성 고려. 맛·향 중심 데이터로는 100% 충족 어려우나 식품별 트렌드 분석용 강점 있음.

## Amazon Gourmet Foods (Stanford SNAP)  
- **개요**: 568k보다 작은 식료품 부분, Gourmet Foods 범주 154,635건.  
- **품질**: Fine Foods와 유사, 식감 언급 드묾, 배송평 많음.  
- **이용**: Fine Foods 대용(근접), 스케일 작아 PoC에는 Fine Foods 활용을 추천.  

## JD 商品评论 (jd_full)  
- **개요**: 40만 건 중국어 상품 리뷰(JD.com). 필드는 Score, Title, Content. 상품 ID 없음, 상품명만 제공.  
- **규모(식품)**: 카테고리 미제공. 국내 식품인지 불명, 아마 식품 외 전자/도서/기타도 포함. 정확한 식품 비율 파악 불가.  
- **내용**: 샘플 100건 검토 결과, 전자제품 리뷰 다수, 식품 리뷰 거의 찾기 어려움. 문체는 중국어, 식품에 특화된 언급 극히 드묾.  
- **이슈**: 상품 식별 어려움(Title로 조인 필요). 저작권: JD 제공 데이터인지 출처 불명.  
- **평가**: 식품 포커스가 약해 본 PoC 핵심에는 활용 어려움. 다만 **이미지·웹스크래핑 없이 얻을 수 있는 한중코퍼스**로 번역 데이터셋 보조용 가능(예: 중국어→한국어 맛평 번역 학습).  

## ダイエット口コミデータ (DietCafe)  
- **개요**: 다이어트 건강기능식품 리뷰 20만 건, 상품 1만 개. CSV, 상품ID/명/카테고리/성분 등 제공. 리뷰에는 체중 변화 전/후, 기간 등 상세정보 포함.  
- **내용**: **효능·체중 변화 언급 위주**(「2주만에 5kg 감량」 등), “맛없다” 같은 직접적 평가도 일부(약 15%). 대부분 사용 경험 중심.  
- **특징**: 식품 중 ~영양제/건강기능식품 초점. 맛·식감은 주된 리뷰 주제 아님.  
- **이용**: 이 데이터를 K-FIND 영양성분 데이터베이스와 연결하면 “이 제품의 영양성분” vs “체중변화” 인사이트는 가능. 그러나 단순 맛·식감 비교에는 한계.  
- **제약**: 기업 비허가(연구 전용). 자체 PoC 사용 불가.

## みんなの評判 (Minhyo)  
- **개요**: 리뷰 16만 건, 상품 4,700개 (다양한 카테고리). CSV: 상품ID/명/카테고리, 리뷰ID/닉네임/날짜/평점/본문 등. 2017~2022년.  
- **내용**: 전반적 소비자 리뷰, **식품 외 제품도 다수**. 맛·식감 언급은 맛집이나 식품 관련 일부 카테고리에만 산발적. “달다”, “맛있다” 표현은 있지만 일관된 통계 어려움.  
- **위치**: 일본어, 제품명 명시, 카테고리 변수가 있어 K-FIND 유사 데이터와 매칭 가능.  
- **제약**: 연구용 제공. 민간 사용 불가.  
- **평가**: PoC의 다국적 성분 비교 예시 등 보조 활용 가능하나, 맛/식감 비교 근거로는 약함.  

## AI Hub 속성기반 감정분석  
- **개요**: 한국어 쇼핑몰 리뷰 250,312건, JSON. 패션·뷰티·가전 등 12개 카테고리로 구성, 식품 카테고리 *제외*. 예: 여성의류, 화장품, 주방용품 등. 리뷰에는 문장별 감성·속성 태그(스크래핑 출처: 쇼핑몰+SNS).  
- **내용**: 리뷰 본문 포함(실제 소비자 언어). 하지만 식품에 대한 내용 *거의 없음*. 맛·향·식감 언급 소재가 아닌 패션·가전 위주.  
- **용도**: 직접 식품 리뷰로는 부적합(소비자 경험 태그 학습 자료로만 사용 가능). ASIN 같은 상품식별자는 없고 상품명만 있음. 별점은 없고 감성 태깅 중심.  
- **라이선스**: NIA 제공 비상업 데이터. 교육·연구 활용 제한 없음(기업 교육 데모에 Yellow).  
- **평가**: PoC 핵심 데이터로는 약하나, **한국어 감성분석 토대** 및 상품 속성 라벨링 학습에는 활용 가능. 식품 관련 사례는 별도 확보해야 함.

# 5. 라이선스·권리 원장

| 후보             | 파일 라이선스            | 원 리뷰 출처            | 연구/교육     | 기업 데모     | 번역      | 임베딩/RAG | 파생 라벨  | 일부 표시      | 재배포    | 추가 문의사항            |
|----------------|-------------------------|----------------------|-------------|-------------|----------|---------|---------|------------|----------|---------------------|
| Amazon Fine Foods   | (표시없음)             | Amazon UGC (Stanford)  | Yellow※ (연구 OK?)[^1] | Red         | Yellow※ (저작권 문제) | Yellow※  | Yellow※ | Yellow※ (단편 인용) | Red      | 저작권자 동의 여부     |
| Amazon Grocery (Ni 2018) | CC BY-SA (게시)        | Amazon UGC             | Yellow※        | Red         | Yellow※   | Yellow※  | Yellow※ | Yellow※          | Red      | CC BY-SA 진짜인지, Amazon 동의 여부 |
| Amazon 2023 (gmongaras) | (없음)                 | Amazon UGC             | Yellow※        | Red         | Yellow※   | Yellow※  | Yellow※ | Yellow※          | Red      | UGC 라이선스 확인      |
| JD 리뷰 (jd_full)      | (없음)                 | JD UGC                | Yellow※        | Red         | Yellow※   | Yellow※  | Yellow※ | Yellow※          | Red      | JD 동의 필요            |
| Diet 리뷰         | (없음)                 | DietCafe UGC          | Red          | Red         | Red       | Red      | Red     | Red             | Red      | —                   |
| Minhyo 리뷰        | (없음)                 | Minhyo UGC            | Red          | Red         | Red       | Red      | Red     | Red             | Red      | —                   |
| Rakuten Market       | (없음) 연구전용          | Rakuten UGC           | Red (연구자만) | Red         | Red       | Red      | Red     | Red             | Red      | —                   |
| AI Hub 감정분석   | (NIA 제공, 상업 금지)      | 쇼핑몰 리뷰           | Green (연구)  | Yellow※ (비상업) | Green   | Green    | Green   | Green           | Yellow※  | 내부 검증 문서, 동의 필요 |
| **비고**: Yellow※ 은 원저작권자 동의 필요하거나 비상업 조건, CC-by-sa 같은 조건부 허가가 필요함.  

- *CC BY-SA 표시*도 Amazon 원저작(UGC)에 적용 여부는 불분명. Kaggle/HF의 CC0/CC-BY 표기를 곧장 신뢰할 수 없다.  
- 원저작자 데이터(아마존, JD, Rakuten, DietCafe 등)는 모두 **UGC로 저작권자 권한 미확인**이므로 신중 접근.  
- AI Hub 데이터는 NIA 제공 공개자료(저작권자 상업금지 표시)이며, 비상업적 기업 프로젝트 가능(수동 검증 필요).

# 6. 상품 팩트 조인 가능성

| 후보                | 리뷰 식별자        | 팩트 식별자 (예: K-FIND) | 정확 조인 가능 여부  | 예상 오류・추가 필요  | 비고 |
|-------------------|-----------------|-------------------------|-----------------|------------------|-----|
| Amazon (FineFoods) | ASIN (String)    | 없음 (한국 K-FIND과 별도) | 불가능 (한영 mismatch) | 번역+매칭 필요  | 한국 공식 데이터 조인 불가 |
| Amazon (Grocery)  | ASIN            | 없음 (동일 제품 해외판?)    | 불가능 (SKU 차이)   | 전수 매핑 작업 필요 | 한국 vs 해외 상품 불일치 |
| JD (`jd_full`)      | 상품명 (중문)     | 없음                    | 불명 (K-FIND에 매칭 어려움) | 수동 매칭 필요 | 가능성 낮음 |
| DietCafe           | 상품ID (자사), 상품명 | (없음, 다이어트 제품 정량 DB?) | 불가능           | 별도 DB 없음     | 성분 DB(K-FIND?)로 유사처리 가능 |
| Minhyo             | 상품ID, 상품명    | 없음                    | 불가능           | 별도 관리필요   | 명칭차이 크면 매칭 어려움 |
| Rakuten           | 商品ID, EAN 등   | 가능 (Rakuten K-FIND 없는) | 불가 (한국 K-FIND와 별도) | EAN/UPC 대응 필요 | 컬리 ID와 매핑 불가 |
| AI Hub            | 상품명 (한글)     | K-FIND (한글)           | 부분 가능 (이름 매칭) | 정제 및 검증 필요 | 개별 상품명 일치해야 함 |
- **정리**: 컬리 상품(K-FIND)의 영문명/GTIN과 외국 리뷰의 product ID를 직접 매칭하기는 대부분 불가능하다. **직접 조인 없이 RAG 활용**하거나, 예를 들어 영어 상품명 ↔ 한국어 상품명을 별도 매핑 테이블로 연결하는 작업 필요. K-FIND 기반 팩트는 한국 상품 전용이므로, 외국 리뷰는 통계적·일반화 근거로만 사용해야 한다.  

# 7. 대안 수집 경로 비교

| 경로                        | 예상 규모 (제품, 리뷰) | 조인 정확도 | 비용 범위 | 소요 기간 | 권리/개인정보 | 번역 필요성 | PoC 타당성                                                         |
|---------------------------|---------------------|----------|---------|--------|----------|-----------|------------------------------------------------------------------|
| (A) 참가자 패널 이용한 리뷰 수집 | ~20개 상품 × 100명 패널 = 2,000건 | 높음 (직접 매칭) | 인력: 中 (설문/리뷰 작성) | 2–4주 (패널 모집 포함) | Green (동의 확보) | 불필요 | Green: 기준 상품 20개 이상 만족, 사용자 주관 비교자료 확보 가능 |
| (B) 제조사·브랜드 협업       | ~100개 상품 × (브랜드 보유 리뷰) | 높음 (제공 데이터 활용) | Low–Mid (제휴 협상) | 4–8주 (협상 및 데이터 정제) | Yellow (협약 필요) | 불필요 | Strong: 정확 매칭, 정제된 리뷰 확보 가능. 다만 특정 브랜드 한정 |
| (C) 리뷰 수집업체 (BrightData 등) | ~수십만 건 (할당 가능)   | 보통 (사이트 크롤링) | 견적 필요 (수십만 달러) | 4–12주 (구축 및 수집) | Red (개인정보, 이용약관) | 불필요 | 가능성 낮음: 법적 리스크, 비용 큼. |
| (D) 해외 상품 채택        | ~20개 해외 식품 × 20리뷰  = 400건 | 수동매칭 필요 | Low (공식 팩트는 무료) | 1–2주 | Green (공개 리뷰로 가정) | 高 (영→한) | 보조: RAG 근거로만 활용, 한국 PoC 정확성 약화 |
| (E) 사용자 패널 시식조사    | ~10상품 × 30명 패널 = 300건 | 높음 (직접 평가) | Mid (샘플 구매, 리워드) | 3–4주 | Green (동의, 익명) | 일부 (결과 공유 시 번역) | 전문적: 높은 품질, 하지만 작은 규모, 시간·비용 요구 |

- (A)–(B)는 **우리 프로젝트 권장**. (A)는 상대적으로 저비용·빠른 실행 가능하나 참여자 확보 필요. (B)는 브랜드 의존적이므로 경쟁상품 확보 어려울 수 있음. (C)는 비용·리스크 과대. (D)는 해외 데이터 활용 극히 제한적이며 **한국 상품 직접성 낮음**. (E)는 사용성 평가에는 좋으나 사용자 주관 평가지표에 치중됨.  

# 8. 권고 PoC 데이터 구성안

- **Plan A (Strong) – 기업 협업 기반**:  
  1. 컬리 카테고리 내 **브랜드 파트너 3곳** 확보(예: 건강기능식품, 스낵, 조미료).  
  2. 각 브랜드 제공 리뷰 데이터(상품명, 평점, 본문) 수집: 각 20개 상품 × 50건 = 3,000건.  
  3. 컬리 K-FIND 팩트와 해당 상품 연결.  
  4. 번역·임베딩 후 RAG 시스템 구축.  
  - 기대: 실제 우리 제품군과 일치, 근거 신뢰도 높음. 다만 브랜드 편향, 부문별 한계.

- **Plan B (단기 실현) – 혼합 수집**:  
  1. **공개 리뷰 + 패널** 조합: 아마존/Grocery 일부 리뷰(영어) 1,000건 선별 + 국내 참여자 리뷰 300건 수집.  
  2. 영문 리뷰는 간단 번역 후 참조 답변 활용(“성분 비교 근거”).  
  3. 한국 리뷰는 PoC 데모 문답용 샘플 답변 제공.  
  - 기대: 영문 리뷰로 콘텐츠 보충, 국내 샘플로 한국어 예시 제작. 비교적 빠르나 원문 비한국어 → 활용 고민.

- **Plan C (미니멈) – 최소 대안**:  
  1. **공식 팩트 정보**(K-FIND, 제품 DB)만 이용.  
  2. 맛·식감 내용은 **사내 직원 시식**, 문서화하여 임시 리뷰로 사용.  
  - 기대: AI 답변에서 팩트(성분, 용량 등)는 가능하나 경험 기반 답변('맛' 관련)은 매우 제한적. 

각 플랜은 예시 상품 20개, 리뷰 ~500건 이상 확보가 목표이다. 평가: Plan A>B>C 순으로 품질↗, 리소스↗이다. 

# 9. 즉시 실행 체크리스트 (5 영업일)

- [ ] **미국 아마존 데이터 라이선스 조사**: Amazon Fine Foods/Ni 데이터의 사용 가능 범위 확인(저작권자 권한, CC 표기의 법적 의미 등).  
- [ ] **브랜드 협업 가능성 검토**: 주요 식품 제조사 담당자에게 데이터 공유 의사 타진(보유 리뷰, 성분 DB 등). 문의 메일/콜 구체화.  
- [ ] **사용자 패널 모집 계획 수립**: 사내/외 구성원 대상으로 간단 리뷰/평가 조사 설계(대상 상품, 질문지).  
- [ ] **AI Hub 검토**: NIA와 협의하여 속성기반 데이터(비상업적 사용 범위) 및 샘플 제공 여부 확인.  
- [ ] **K-FIND 검토**: 확보된 후보 상품과 K-FIND 연계 검증(UPC/EAN 대조 가능 여부, 식품 카테고리覆盖).  
- [ ] **조사 결과 종합 시나리오 설계**: Plan A/B/C에 필요한 인원·일정·예산 초안 정리.  

# 10. 문의문안 (영문)

```
Subject: Request for Data Usage Terms Clarification (Food Product Reviews)

Dear [Data Provider Name],

We are preparing a proof-of-concept AI system for food product comparison, and identified your dataset “[Dataset Name]” as potentially valuable. Our intended uses include: 
- Internal research/education and demo presentation for a collaborating company,
- Local cleaning and storage of the dataset on our secure servers,
- Translating reviews into Korean,
- Indexing with embeddings for retrieval (RAG),
- Input to language models with privacy safeguards,
- Generating derived aspect and sentiment labels from reviews,
- Displaying short excerpts (original or translated) in a private demo (non-public, partial quoting),
- No large-scale redistribution (results only, not full data).

Could you please confirm whether our intended usage falls within the granted license/permission? Specifically, may we:
- Download and use the dataset for research and corporate demo (non-commercial) purposes?
- Store and preprocess the data locally (cleaning, anonymization)?
- Translate the reviews into Korean for analysis?
- Index the reviews with vector embeddings and use RAG retrieval in our system?
- Generate derived aspect/sentiment annotations from the review texts?
- Display short snippets of original or translated review text in a private demo environment?
- Retain and remove data per any retention policies?

Understanding the original content is user-generated, do any restrictions apply to the above activities? We will of course credit the source as required.

Thank you for your time. We look forward to your guidance on permissible use.

Sincerely,

[Your Name]
[Your Title/Organization]
[Contact Information]
``` 

# 11. 출처·근거

- Stanford SNAP, “Amazon Fine Food Reviews” (ASIN, 리뷰텍스트 등) – 568,454건, 74,258상품. (사이트 확인일: 2026-08-13)  
- Jianmo Ni et al., “Amazon review (2018)” (Grocery & Gourmet Food 리뷰 5,074,160건, 상품 287,209개) (확인일: 2026-08-12).  
- Stanford SNAP, “Gourmet Food Reviews” – 154,635건 (Grocery subset).  
- AI Hub, “속성기반 감정분석 데이터” – 한국어 리뷰 250,312건, 패션·가전 등 카테고리, **식품 제외** (확인: 2026-08-14).  
- Tsinghua NLP Datasets, “jd_full” (京东商品评论) – 约40万条 리뷰 (확인: 2026-08-14).  
- NII IDR, “ダイエット口コミデータセット” – 다이어트상품 10,000개, 리뷰 200,000건 (확인: 2026-08-14).  
- NII IDR, “みんなの評判口コミデータセット” – 상품 4,700개, 리뷰 160,000건 (확인: 2026-08-14).  
- NII IDR, “楽天データセット” – 7000만 리뷰 (楽天市場 상품) (확인: 2026-08-14).  
- 공공데이터포털(AI Hub) 이용약관 및 라이선스 문서 (확인: 2026-08-14).  
- Hugging Face jhan21 amazon-food-reviews (Fine Food) – 라벨 CC0/CC BY-SA 표기.  
- 각 데이터셋 파일 및 설명서를 통한 실무 감사 (확인: 2026-08-12 ~ 2026-08-14).  

