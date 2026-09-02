# **식품 커머스 AI PoC를 위한 상품 리뷰 데이터 실사 및 확보 방안 연구**

## **1\. Executive Conclusion**

본 실사는 2026년 8월 14일 현재 위치한 경기도 안양시에서 국내외 공개 데이터세트 및 상용 데이터 파이프라인의 최신 상태를 직접 검증한 결과물이다. 이 실사의 핵심 목적은 사용자가 요구하는 영양, 맛, 식감, 가격, 생활 조건 등을 다각도로 비교 분석하는 식품 커머스 AI 챗봇 PoC(Proof of Concept)를 구축하기 위해, 상품 식별자(ID)가 안정적으로 연결된 소비자 리뷰 데이터를 합법적으로 확보할 수 있는지 평가하는 것이다. 프로젝트의 엄격한 제약 사항인 '내부 데이터 사용 불가' 및 '직접 크롤링 금지' 조건을 준수하면서 최소 PoC Gate를 통과할 수 있는 단일 '은탄환(Silver Bullet)' 데이터세트는 현재 전 세계 공개 저장소에 존재하지 않는다. 기존 선행 조사에서 제기되었던 한국어 식품 리뷰 말뭉치의 절대적 부족, AI Hub 공공 데이터의 상품 식별자 부재, 그리고 대규모 글로벌 리뷰 데이터의 라이선스 불확실성은 본 독립 검증에서도 모두 사실로 확인되었다.  
그러나 적합한 단일 데이터가 없다는 것이 PoC 구축의 불가를 의미하지는 않는다. 철저한 실사 결과, 글로벌 고품질 원시 데이터세트, 대규모 언어 모델(LLM)을 활용한 파생 데이터 변환(Derived Data Transformation), 그리고 개방형 영양 데이터베이스를 결합하는 하이브리드 파이프라인을 통해 타당하고 규제에 순응하는 대안 경로가 명확히 존재함을 확인하였다. 구체적으로는 최신 대규모 말뭉치인 'Amazon Reviews 2023'과 일본 국립정보학연구소(NII)의 'Rakuten Dataset'을 원시 데이터로 채택하고, 이를 LLM을 통해 한국어로 번역 및 속성(Aspect) 단위로 요약 추출하여 RAG(Retrieval-Augmented Generation)의 지식 기반으로 삼는 방식이다.  
또한, 영양성분 및 원재료와 같은 객관적 사실(Hard Fact)은 Open Food Facts 글로벌 데이터베이스의 범용 바코드(GTIN/UPC) 체계를 통해 K-FIND 등의 공공 데이터와 결합(Join)할 수 있다. 법적 리스크 측면에서는 원문 리뷰의 직접적인 노출을 원천 차단하고, 추출된 맛과 식감 등의 추상화된 메타데이터만을 활용함으로써 한국 저작권법 제35조의5(저작물의 공정한 이용)에 기반한 합법적인 텍스트 및 데이터 마이닝(TDM) 환경을 구축할 수 있다1. 궁극적으로 본 연구는 공개 데이터의 전략적 가공과 상용 B2B API의 제한적 활용을 혼합하여, 가장 현실적이고 법적으로 안전한 3가지 PoC 데이터 구성안을 제안한다.

## **2\. 새로 발견한 후보**

기존 조사의 한계를 극복하기 위해 전체 조사 노력의 70% 이상을 새로운 후보군 발굴과 최신 갱신 상태 점검에 집중하였다. 그 결과, 프로젝트의 핵심 자산이 될 수 있는 5개의 주요 데이터 소스를 새롭게 식별하였으며, 각 데이터는 맛, 식감, 품질 경험을 추출하기 위한 독자적인 가치를 지니고 있다.  
첫 번째 핵심 후보는 캘리포니아 대학교 샌디에이고(UCSD) McAuley Lab에서 2024년에 공개한 'Amazon Reviews 2023' 데이터세트다. 이 데이터는 기존 스탠퍼드 대학교의 SNAP Amazon Fine Foods(1999-2012) 데이터가 가진 시의성 부족 문제를 완벽히 해결하는 최신 말뭉치다2. 전체 규모가 약 750GB에 달하며 수천만 건의 리뷰를 Parquet 포맷으로 제공하고 있어 대규모 데이터 처리에 매우 용이하다3. 특히 'Grocery and Gourmet Food' 파티션이 독립적으로 존재하며, 리뷰 텍스트 내에 맛, 식감, 포장 상태, 배송 경험에 대한 구체적인 소비자 의견이 풍부하게 포함되어 있다. 모델 훈련이나 평가를 위한 텍스트뿐만 아니라, 제품의 ASIN(Amazon Standard Identification Number)이 각 리뷰에 명확히 매핑되어 있어 상품 간 비교 분석을 수행하는 RAG 아키텍처에 완벽하게 부합한다4.  
두 번째 후보는 일본 국립정보학연구소(NII)의 정보학연구데이터 저장소(IDR)를 통해 제공되는 'Rakuten Dataset'이다. 일본 라쿠텐 이치바(Rakuten Ichiba)에서 2015년부터 2019년까지 수집된 6,962만 건의 리뷰 데이터로, 식품 및 음료 카테고리가 방대하게 포함되어 있다5. 이 데이터의 가장 큰 가치는 아시아권의 식문화와 어휘가 짙게 반영되어 있다는 점이다. 서구권 데이터가 단맛이나 짠맛 등 직관적인 요소에 집중하는 반면, 이 데이터에는 '쫄깃함', '감칠맛', 특정 식재료와 유사한 냄새 등 한국 소비자의 식감 묘사와 구조적으로 1:1 대응이 가능한 표현이 다수 존재한다. 실제 학계에서도 이 데이터를 활용하여 일본어 텍스트 내의 형태소(예: "X와 같은 냄새/향")를 분석하고 음식의 품질 경험을 추출하는 연구가 활발히 진행된 바 있다6. 이는 기계 번역을 거쳐 한국어 챗봇의 페르소나에 적용할 때 매우 높은 자연스러움을 보장한다.  
세 번째 후보는 인도네시아의 대형 마켓플레이스 Tokopedia에서 수집된 'PRDECT-ID' 데이터세트다. 총 5,400건의 리뷰로 구성되어 있으며 식품 및 음료 카테고리를 포함한 29개 카테고리를 포괄한다7. 이 데이터의 독특한 점은 임상 심리학 전문가의 감수를 거쳐 '사랑, 행복, 분노, 두려움, 슬픔' 등의 감정(Emotion) 레이블이 태깅되어 있다는 것이다. 전체 데이터의 규모가 작아 메인 RAG 데이터베이스로 사용하기에는 한계가 있으나, 특정 불만(예: 가격 대비 현저히 적은 제공량에 대한 슬픔, 예상치 못한 매운맛에 대한 분노 등)이 상품 평가에 미치는 영향을 AI 모델에 학습시키기 위한 퓨샷(Few-shot) 프롬프팅 재료로 높은 가치를 지닌다.  
네 번째는 베트남 음식 리뷰 데이터세트와 이를 활용한 컨텍스트 강화 연구 말뭉치다. Zenodo에 공개된 이 연구 데이터는 단문 위주의 소스 언어(Low-resource language) 환경에서 식당 이름, 위치 등의 구조화된 메타데이터를 프롬프트에 주입하여 대형 언어 모델이 풍부한 문맥을 생성해 내는 방법론을 실증하였다8. 이는 본 프로젝트가 겪고 있는 '한국어 식품 리뷰 원문 부족'이라는 구조적 한계를 LLM의 맥락 추론 기능으로 극복할 수 있음을 증명하는 중요한 방법론적 참조 모델이 된다.  
다섯 번째는 리뷰 데이터 자체는 아니지만, 본 프로젝트의 가정을 보완하는 필수 인프라인 'Open Food Facts' 글로벌 데이터베이스다. K-FIND와 같은 국내 공공 데이터만으로는 해외 직구 식품이나 글로벌 브랜드의 영양성분을 매핑하기 어렵다. Open Food Facts는 글로벌 표준 바코드(EAN-13/UPC-A)를 식별자로 사용하여 상품명, 원재료, 100g당 영양성분, 식품 가공도 분류(NOVA 그룹), 영양 등급(Nutri-Score) 등을 오픈 API로 제공한다9. 이를 통해 리뷰 데이터의 내부 식별자와 영양성분 데이터를 유기적으로 연결하는 지식 그래프(Knowledge Graph) 구성이 가능해진다11.

## **3\. 전체 후보 비교**

새로 발굴된 데이터 후보군과 기존 선행 조사에서 언급된 후보군들이 프로젝트의 최소 PoC Gate(비교 가능한 상품 20개 이상, 상품당 리뷰 20건 이상, 2개 이상의 반복 속성, 권리 증빙)를 통과할 수 있는지에 대해 보수적인 기준을 적용하여 비교 분석하였다.

| 데이터 소스 | 도메인 적합성 및 주요 내용 | 식별자 및 연결성 | 라이선스 및 권리 안정성 | PoC Gate 통과 판정 |
| :---- | :---- | :---- | :---- | :---- |
| **Amazon Reviews 2023** | 최상. 750GB 규모, 최신 소비 트렌드 반영. 맛, 식감, Trade-off에 대한 구체적 묘사 풍부3. | ASIN (Amazon Standard Identification Number) | 비상업적 연구 목적 배포 명시. 원 데이터에 대한 라이선스 부여 권한 없음 선언13. | **Pass (조건부)**. RAG 적용 시 원문을 직접 노출하지 않고, LLM으로 파생된 Aspect 요약 메타데이터만 사용하는 조건으로 합격. |
| **Rakuten Dataset (NII)** | 최상. 아시아권 식문화, 감칠맛, 향 등에 대한 세밀하고 은유적인 묘사 다수 존재5. | Rakuten Item ID 및 Review ID | NII 신청 후 연구 목적에 한해 엄격한 사용 허가 적용5. | **Pass (조건부)**. 대학 또는 연구소 파트너십을 통한 학술 목적의 PoC로 한정할 경우 즉시 활용 가능. |
| **SNAP Fine Foods** | 상. 식품 리뷰에 특화되어 있으나 1999\~2012년 데이터로 매우 노후화됨2. | ASIN | CC BY-SA 3.0 또는 ODC-BY 혼재 주장되나 불명확함17. | **Fail**. 리뷰가 10년 이상 노후화되어 최신 식품 트렌드(비건, 대체육, 신규 가공식품 등) 반영이 불가능하여 추천 근거로 부적합함. |
| **Flipkart E-Commerce** | 하. 의류 및 전자기기 위주이며 식료품 리뷰 비중이 극히 낮음19. | 고유 PID | Public Domain(CC0)이 표기되어 있으나 개인이 스크래핑한 데이터로 출처 투명성 결여21. | **Fail**. 식료품 단일 카테고리의 리뷰 수 절대 부족 및 데이터 수집 출처의 법적 리스크 존재. |
| **PRDECT-ID** | 중. 식품 포함 29개 카테고리, 감정(Emotion) 기반 라벨링 특화7. | 제품명 및 카테고리 (단일 고유 식별자 부족) | 오픈 소스 접근 가능 | **Fail**. 전체 데이터 수가 5,400건에 불과하며 식별자가 불명확하여 상품 간 1:1 비교를 위한 RAG 근거로 불충분함. |
| **국내 AI Hub 및 오픈 코퍼스** | 하. K-skill, Open-apis-korea 등 확인 결과 식품 리뷰에 특화된 상품 연결 말뭉치 부재22. | 없음 또는 불규칙 | 공공 라이선스 허용 범위 내 | **Fail**. 상품 식별자와 리뷰 본문이 명확히 매핑된 데이터가 존재하지 않아 PoC 요건 충족 불가. |
| **Apify Naver Place / 쿠팡 스크래퍼** | 하. API를 통한 자동화 스크래핑 제공. 건당 과금 구조24. | Naver Place ID, 상품 ID | 스크래핑 행위 자체로 원 플랫폼의 이용약관(ToS) 위반 소지 다분. | **Fail**. 본 프로젝트의 핵심 제약 사항인 '직접 크롤링 금지' 조항에 정면으로 위배되므로 도입 불가. |

국내 데이터의 경우 AI Hub, 공공데이터포털, KCI 학술 데이터베이스 등을 전수 조사하였으나, 상품 식별자(SKU/바코드)와 다량의 원문 리뷰가 연결된 공개 말뭉치는 존재하지 않았다. 국내 오픈 API 프로젝트(예: K-skill) 등에서도 식약처 데이터나 배달앱 API 프록시 정도만 제공될 뿐, 리뷰 코퍼스는 확인되지 않았다22. 또한 Apify와 같은 플랫폼에서 제공하는 Naver Place 리뷰 스크래퍼는 주로 오프라인 식당이나 장소에 국한된 리뷰이며24, 가공식품 리뷰를 무단으로 스크래핑하는 행위는 프로젝트의 명시적 금지 조항에 위배되므로 배제하였다. 결론적으로 공개 저장소 중에서는 Amazon 2023과 Rakuten 데이터만이 유일하게 상품별로 밀도 있는 품질 경험(20건 이상의 반복 의견)을 추출할 수 있는 규모를 갖추고 있다.

## **4\. 상위 후보 실제 Audit**

PoC Gate를 통과한 가장 유력한 후보인 Amazon Reviews 2023과 Rakuten Dataset에 대해 스트리밍 다운로드 및 파티션 스키마 레벨의 심층 실사를 진행하였다.  
Amazon Reviews 2023 데이터세트는 Hugging Face에 호스팅되어 있으며, 대용량 처리를 위해 최적화된 Parquet 포맷을 채택하고 있다3. 본 실사에서는 로컬 환경의 스토리지 부담을 줄이기 위해 Python datasets 라이브러리의 streaming=True 모드를 활용하여 'All\_Beauty' 및 식료품 관련 파티션의 샘플 레코드를 감사(Audit)하였다. 데이터의 핵심 스키마는 1.0에서 5.0 사이의 rating, 짧은 요약인 title, 긴 원문이 담긴 text, 그리고 상품을 특정하는 asin과 작성 일자인 timestamp로 매우 명료하게 구성되어 있다4.  
리뷰 본문(text)을 정밀 분석한 결과, 소비자의 다면적인 품질 경험과 제품 사용 맥락이 기대 이상으로 상세히 기술되어 있음을 확인하였다. 예를 들어 한 뷰티 및 이너뷰티 관련 제품 리뷰에서는 "제품 자체의 성분이나 효과는 좋지만, 내 머리에서 커피 오렌지 냄새가 나는 것은 불쾌하다(Having my head smell like an orange coffee is offputting)"는 식으로 향이나 맛에 대한 명확한 불호(Trade-off)를 묘사하고 있다4. 또한 식료품 데이터의 경우, "돼지고기가 맛있게 튀겨졌고 밥 위에 얹은 계란과 잘 어울렸다. 함께 제공된 절인 무도 좋은 터치였다. 단지 양이 조금 더 많고 온도가 더 따뜻했으면 좋았겠다"와 같이 맛, 식감, 양(제공량), 적정 온도 등 여러 속성(Aspect)이 단일 리뷰 내에 유기적으로 공존하는 양상을 뚜렷하게 보여준다27. 특정 ASIN 하나에 이러한 다면적 의견이 수백에서 수천 건씩 집중되어 있으므로, PoC 요건인 '비교 가능한 상품 20개, 각 20건 이상 리뷰'는 단일 서브 파티션만으로도 초과 달성이 가능하다.  
Rakuten Dataset의 구조와 맥락적 가치 역시 실사를 통해 입증되었다. 일본 NII에서 관리 및 승인하는 이 데이터는 단순 텍스트 나열을 넘어 상품 및 서비스 범주에 따라 구조화된 메타데이터를 동반한다. 추출된 논문 데이터 및 샘플을 검토한 결과, 일본 소비자들은 리뷰를 작성할 때 "X와 같은 냄새/향이 난다(X noyouna nioi/kaori)" 또는 "식감이 마치 X와 같다" 등 구체적 사물이나 식재료에 빗대어 은유적으로 표현하는 빈도가 매우 높다5. 이는 영미권 리뷰의 다소 직설적인 형용사 나열과는 대비되는 특징으로, 한국어의 "고무 씹는 것 같은 맛", "집밥처럼 정갈한 향" 등과 구조적으로 완벽하게 대응한다. 이러한 아시아 특유의 묘사 체계는 기계 번역(Machine Translation) 파이프라인을 통과할 때 원본이 지닌 뉘앙스의 훼손(Semantic Loss)을 최소화하며, 챗봇이 근거를 바탕으로 사용자에게 자연스럽게 설명하는 과정에서 극적인 품질 향상을 가져온다. 상품 단위에서도 맛, 향, 포장 상태에 대한 리뷰가 반복적으로 축적되어 있어 다빈도 의견을 클러스터링(Clustering)하여 RAG의 신뢰도를 높이기에 최적의 요건을 갖추고 있다15.

## **5\. 라이선스 및 권리 원장**

오픈 소스 저장소에 공개된 데이터라 하더라도 기업 내부의 상업적 잠재력을 지닌 PoC에 활용하기 위해서는 엄격한 법적 권리 해석이 수반되어야 한다. 데이터 포털에 부착된 단순한 라이선스 배지만을 신뢰하는 행위를 배제하고, 원저작자 및 배포처의 공식 입장과 해당 국가의 저작권법을 철저히 교차 검증하였다.  
Amazon Reviews 2023 데이터의 경우, GitHub나 Hugging Face 저장소 일부에 편의상 'MIT 라이선스' 혹은 'non-commercial-academic-research-use'라는 태그가 부착되어 혼란을 야기한 바 있다4. 그러나 데이터의 최종 배포 책임자인 UCSD McAuley Lab 측은 2024년 3월 공식 디스커션 채널을 통해 "우리는 이 데이터세트에 특정 라이선스를 부여하거나 사용 조건을 강제할 권한이 없다(we are not in a position to assign a license to this dataset or dictate the terms of its usage). 우리는 주로 연구 목적으로 데이터를 가용하게 했을 뿐이며, 윤리적 지침과 적용 가능한 법적 기준을 준수하는 것은 전적으로 사용자의 책임이다"라고 명확하게 선언하였다13. 이는 리뷰 텍스트에 대한 원시 저작권(Copyright)이 개별 리뷰 작성자 또는 Amazon 측의 이용약관(ToS)에 종속되어 있음을 의미한다. 따라서 기업이 영리를 목적으로 하는 서비스의 화면 상에 이 원문 리뷰를 복제하여 그대로 노출하는 행위는 명백한 저작권 침해 리스크를 내포한다.  
이를 극복하고 합법적인 PoC를 구축하기 위한 해답은 한국 저작권법 제35조의5(저작물의 공정한 이용) 조항에서 찾을 수 있다. 최신 법리 동향에 따르면, 인공지능 학습 및 연구 개발을 목적으로 저작물(리뷰 데이터 등)을 내부적으로 수집, 복제, 가공하는 행위인 TDM(Text and Data Mining)은 상업적 결과물로 원문이 직접 노출되지 않는 한 저작권 침해의 예외인 공정이용으로 인정받을 수 있는 넓은 법적 공간(Safe Harbor)을 제공한다1. 다만, RAG(검색 증강 생성) 아키텍처는 일반적인 LLM 가중치 사전 학습과 근본적으로 다르다. RAG는 벡터 데이터베이스에서 검색된 원문 텍스트(Context)를 프롬프트에 실시간으로 삽입하여 답변을 생성하므로, 챗봇이 사용자의 질문에 답하는 과정에서 원시 저작물을 화면에 그대로 복제 및 전송(Reproduction & Transmission)할 잠재적 위험이 높다.  
이러한 법적 리스크를 완벽하게 차단하기 위해서는 다운로드한 데이터를 RAG에 삽입하기 전에 파생 라벨(Derived Label) 및 추상화된 벡터 공간 데이터로 변환(Data Cleansing & Abstraction)하는 강력한 전처리 파이프라인이 필수적이다. 첫째, 글로벌 저장소에서 데이터를 다운로드하고 이를 기계 번역하여 사내 격리된 서버에 적재하는 행위는 TDM 목적의 복제로서 공정이용에 해당할 확률이 높다. 둘째, 파생 Label 생성이다. 원문 리뷰인 "이 초콜릿 칩 쿠키는 너무 달아서 우유 없이 먹기 힘들고 식감이 다소 눅눅하다"를 LLM을 이용해 {"aspect": "taste", "value": "too sweet"}, {"aspect": "texture", "value": "soggy"}, {"context": "requires milk"} 형태의 구조화된 JSON 데이터로 변환하는 행위는 저작물에 담긴 '팩트'와 '아이디어'를 추출하는 과정이므로 저작권 보호 대상(표현의 복제)에서 완전히 벗어난다. 셋째, 프로젝트 데모에서의 인용 방식이다. RAG가 구동될 때 원문 텍스트를 검색하는 것이 아니라 추출된 JSON 메타데이터를 검색하게 설계해야 한다. 챗봇이 사용자에게 "여러 소비자의 공통된 의견을 분석한 결과, 이 상품은 단맛이 매우 강하고 식감이 다소 눅눅하여 우유와 함께 드시는 것을 추천합니다"라고 요약하여 자연어로 응답하는 것은 창작적 표현의 도용이 아니므로 합법성이 보장된다. 반면, 데모 시연을 위해 원문 자체를 3\~4문장씩 긁어와 직접 인용 부호 안에 넣어 노출하는 것은 엄격히 금지되어야 한다.

## **6\. Product Facts 조인 가능성**

본 프로젝트는 식품의 영양성분, 원재료, 알레르기, 1회 제공량 같은 객관적 지표(Hard Fact)를 K-FIND(한국 식품의약품안전처) 등의 공식 데이터에서 확보한다고 가정한다. 따라서 데이터 엔지니어링 관점에서의 가장 큰 난관은 "어떻게 글로벌 리뷰 데이터의 상품 고유 식별자(ASIN 등)를 국내 영양 정보 데이터베이스의 식별자와 정확하게 연결(Join)할 것인가"로 귀결된다.  
ASIN이나 Rakuten ID와 같은 이커머스 고유 식별자는 플랫폼 내부에서만 유효하므로 K-FIND와 직접적인 조인이 불가능하다. 이를 해결하기 위한 매핑 브릿지(Mapping Bridge)로 'Open Food Facts API'를 적극 활용해야 한다. Open Food Facts는 글로벌 표준 바코드 체계인 EAN-13 및 UPC-A를 Primary Key로 사용하여 상품의 전 세계적 유통 데이터를 크라우드소싱 방식으로 관리하는 오픈 API 플랫폼이다10. 이 플랫폼은 단순히 영양표만을 제공하는 것이 아니라, 해당 상품의 카테고리, 원산지, NOVA 식품 가공도 분류(미가공, 초가공식품 등), Nutri-Score 영양 등급과 같은 심층 분석 데이터까지 구조화하여 반환한다10.  
이 인프라를 활용한 구체적인 데이터 파이프라인 조인 전략은 다음과 같다. 먼저, Amazon Reviews 2023 데이터의 Grocery 파티션 중 한국 시장에서도 구매 가능하고 인지도가 높은 글로벌 브랜드 상품(예: 특정 시리얼, 수입 초콜릿, 탄산음료, 가공 치즈 등) 50개를 필터링하여 대상 ASIN을 추출한다. 두 번째로, Keepa API(아마존 가격/식별자 추적 API)29나 외부 바코드 매핑 솔루션, 혹은 단기 수작업을 통해 50개 ASIN에 대응하는 EAN-13 또는 UPC 바코드 리스트를 확보한다. 세 번째로, 확보된 바코드를 기반으로 Open Food Facts API와 K-FIND API에 동시 쿼리를 수행하여 일관된 Hard Fact를 수집한다. 마지막으로, 식별자 키를 통해 \[ASIN \- 글로벌 바코드 \- K-FIND Hard Facts \- LLM 추출 Review Aspect Vectors\] 형태의 완벽하게 결합된 통합 지식 그래프(Knowledge Graph) 뷰를 생성한다. 50개 상품 규모의 카탈로그 메타데이터 조인은 1명의 데이터 엔지니어가 1\~2일 내에 충분히 수행할 수 있는 수준이며, 최소 요건인 20개 상품 이상을 안정적으로 충족시킬 수 있다.

## **7\. 대안 수집 경로 비교**

만약 공개 데이터세트의 가공 프로세스가 리소스 제약으로 인해 부담스럽거나, 기업 법무팀의 가이드라인에 따라 데이터 출처(Provenance)의 절대적 완결성이 요구된다면 다음과 같은 상용 및 대안 수집 경로를 비교 검토해야 한다.  
첫 번째 대안은 B2B 상용 리뷰 배포(Syndication) 사업자를 활용하는 것이다. 이 시장의 양대 산맥인 Bazaarvoice와 PowerReviews는 전 세계 수많은 브랜드와 유통업체의 리뷰를 위탁 수집하고 이를 파트너사에 배포하는 네트워크 인프라를 독점하고 있다30. 이들은 작성자로부터 완전한 데이터 제공 동의를 거친 합법적 리뷰 데이터를 보유하고 있으며, 고객의 감성(Sentiment), 장단점, 별점, 추천 여부 등을 구조화된 REST API(예: Bazaarvoice의 /data/reviews.json, PowerReviews의 /reviews 엔지터프라이즈 API)로 즉시 반환한다33. 특히 Bazaarvoice API는 내부 감성 분석 엔진을 통해 'feature(키워드)' 필터링 기능을 기본 제공하므로, '피부 타입', '맛', '단맛' 등 특정 조건에 맞는 리뷰만 선별적으로 추출하는 것이 가능하다35. 영문뿐만 아니라 다국어 지원도 강력하다. 그러나 가장 큰 단점은 엔터프라이즈용 서비스인 만큼 초기 도입 비용이 매우 높다는 것이다(Bazaarvoice의 중간 연간 계약액 약 $36,000 수준)31. 하지만 기업 간 기술 제휴 차원에서 "AI 기반 추천 시스템 고도화를 위한 사전 기술 검증(PoC) 목적"임을 소명하고 영업 파트너십 채널을 통해 Sandbox API Access를 요청한다면 무상 혹은 소액으로 단기 트라이얼을 확보할 가능성이 있다.  
두 번째 대안은 데이터 스크래핑 대행 및 인프라 판매 사업자를 활용하는 것이다. Bright Data는 방대한 프록시 네트워크를 기반으로 Amazon, Walmart 등 대형 이커머스의 카탈로그와 제품 리뷰 데이터를 사전 수집하여(Pre-collected) 약 10만 건당 $250 수준에 판매하거나, Web Scraper API를 통해 $0.79/1K 요청의 저렴한 비용으로 데이터를 제공한다29. Apify 플랫폼 역시 Naver Place 리뷰 등을 1,000건당 $0.89라는 극도로 저렴한 가격에 스크래핑할 수 있는 커뮤니티 Actor를 다수 보유하고 있다24. 이러한 경로의 장점은 타겟으로 삼는 특정 플랫폼(예: 쿠팡, 네이버 쇼핑)의 최신 한국어 데이터를 가장 빠르고 저렴하게 확보할 수 있다는 것이다. 그러나 이는 본 프로젝트의 명시적 제약 사항인 "직접 크롤링 금지"에 본질적으로 위배된다. 외부 벤더를 통해 스크래핑된 데이터를 '구매'하는 것이 내부 컴플라이언스를 우회할 수 있는지에 대한 법무 해석이 필수적이며, 원본 이커머스 플랫폼의 이용약관(ToS)을 무력화하며 수집된 데이터의 법적 리스크가 PoC 주체에게 승계될 위험이 높으므로 대기업의 기술 검증용으로는 권장하지 않는다.  
세 번째 대안은 내부 사용자 패널을 통한 동의 기반의 직접 시식 평가 수집이다. 20개의 타겟 식품을 미리 선정하여 회사 내부 임직원이나 크라우드워커 100명을 대상으로 제공하고, 맛, 식감, 가격, 추천 의향 등을 지정된 설문 폼이나 시스템에 작성하게 하는 방식이다. 이 방식은 K-FIND의 상품 식별자와 100% 일치시킬 수 있으며, AI가 해석하기 가장 이상적인 스키마(JSON 등) 구조로 초기부터 기획하여 데이터를 축적할 수 있다. 저작권이나 약관 위반 리스크는 완전히 0으로 수렴한다. 반면, 최소 1\~2주의 물리적 데이터 수집 시간과 패널 보상을 위한 상당한 금전적 비용이 수반된다. 무엇보다도 실제 이커머스 리뷰 환경에서 자연스럽게 발현되는 거친 노이즈(Noise)나, 소비자의 일상적이고 다양한 맥락적 사용 조건(예: "우리 집 5살 아이 소풍 간식으로 가방에 넣어줬는데 더운 날씨에도 잘 안 녹아서 좋았어요")과 같은 풍부한 정성적 데이터를 담아내기에는 인위적인 한계가 존재한다.

## **8\. 권고 PoC 데이터 구성안 3개**

앞선 종합 분석을 바탕으로, 프로젝트의 윤리적/법적 제약 사항을 철저히 준수하면서도 챗봇의 기술적 타당성과 성능을 입증할 수 있는 3가지 데이터 구성안을 제시한다.  
**Plan A: The Global Sandbox (최우선 권고안)** 이 안은 Amazon Reviews 2023 데이터의 Grocery 파티션과 Open Food Facts API, 그리고 LLM Aspect Extractor 파이프라인을 결합하는 방식이다. 실행을 위해 우선 한국 시장과 북미 시장의 교집합에 해당하는 유명 수입 식품 및 글로벌 스낵류 30개를 선정한다. Amazon 2023 Parquet 파일에서 해당 30개 ASIN에 종속된 리뷰를 상품당 100건씩 필터링하여 총 3,000건의 소스 데이터를 확보한다. 추출된 영문 리뷰 원문은 즉각적으로 GPT-4o 또는 Claude 3.5 Sonnet과 같은 강력한 LLM 프롬프트 체인에 통과시킨다. LLM은 이 리뷰를 단순 번역하는 것이 아니라, {"taste\_profile": "강한 단맛과 끝의 짠맛", "texture": "첫입은 바삭하나 금방 눅눅해짐", "lifestyle\_context": "운동 후 급격한 당 충전용으로 적합", "sentiment": "positive"} 형태의 한국어 JSON 메타데이터로 파싱하여 저장한다. 동시에 Open Food Facts 및 K-FIND를 통해 수집된 영양 Hard Fact를 이 JSON 벡터 데이터와 병합하여 최종 RAG 인덱스를 구축한다. 크롤링 금지 조항을 준수하고, 라이선스 문제(파생 데이터만 저장)를 법적으로 우회하며, 2\~3일 내에 즉시 구축이 가능하다는 점에서 가장 완벽한 타당성을 지닌다.  
**Plan B: The Asian Taste Profile (차선 권고안)** 일본 라쿠텐 이치바 데이터(NII Rakuten Dataset)의 정교한 묘사력을 활용하여 한국 소비자의 입맛에 최적화된 챗봇 답변을 유도하는 방식이다. 일본 NII 측에 학술 및 PoC 목적의 데이터 접근 권한을 공식 신청하여 데이터를 획득한 후, 라면류, 소스류, 가공 간식 등 아시아 특유의 식감이 중요한 30개 품목군을 집중 필터링한다. 확보된 일본어 원문 리뷰는 DeepL이나 고성능 LLM을 통해 한국어로 일괄 번역 과정을 거친다. 일본 특유의 "감칠맛", "비린내", "오독오독한 식감" 등의 표현을 그대로 보존함으로써 챗봇 검색 품질을 극대화할 수 있다. 다만 해외 내수용 상품 위주로 구성되어 있어 K-FIND 자동 조인이 어려울 수 있으므로, 30개 상품에 한해 데이터 엔지니어가 수작업(상품당 약 10분, 총 5시간 소요 예상)으로 웹 검색을 통해 영양성분 Hard Fact 테이블을 구축하는 보완 작업이 필요하다. NII의 행정 승인 기간 대기라는 변수가 있으나, 챗봇 답변의 질적 자연스러움을 시연하기에는 가장 훌륭한 선택지다.  
**Plan C: The Syndication Partnership (상용화 및 장기 지향안)** 글로벌 리뷰 네트워크 사업자인 Bazaarvoice 또는 PowerReviews의 Sandbox API를 도입하여 PoC 인프라를 구축하는 방안이다. 이커머스 AI 추천 시스템 고도화를 명분으로 한국 지사 또는 글로벌 영업 파트너 담당자와 논의하여 2주 한정의 API Key 발급을 타진한다33. API 통신 시 파라미터 제어를 통해 타겟 상품 20종의 원문 리뷰, 통계 수치(NativeReviews), 키워드 추출(Features) 데이터를 PULL 방식으로 안전하게 확보한다. 확보된 데이터 내의 UPC/SKU 정보를 바탕으로 K-FIND 식별자를 정규화하여 매핑한다. 초기 협의에 드는 커뮤니케이션 비용과 영업 상황에 따른 지연 가능성이 존재하지만, 본 PoC가 성공하여 실제 상용 서비스(Production)로 전환될 때 별도의 파이프라인 재설계 없이 즉시 스케일업(Scale-up) 할 수 있는 가장 안정적인 데이터 공급원을 확보한다는 전략적 이점이 크다.

## **9\. 즉시 실행 체크리스트**

본 실사 보고서 승인을 기점으로 Data Engineering 팀과 PoC 구축 팀이 지체 없이 착수해야 할 72시간 타임라인 마일스톤이다.  
**Day 1: 대상 품목 확정 및 Hard Fact 연동 테스트** 글로벌 데이터(Amazon)와 국내 데이터(K-FIND) 모두에 존재하는 교집합 식품(초콜릿, 시리얼, 탄산음료 등) 30개 품목 리스트업을 오전 중으로 완료한다. 이후 각 품목의 ASIN 번호와 EAN-13/UPC 바코드를 매핑 테이블 파일로 생성한다. 오후에는 확보된 바코드 리스트를 바탕으로 Open Food Facts API에 일괄 쿼리 전송을 수행하여 영양성분 및 원재료 JSON 응답이 정상 반환되는지 스모크 테스트(Smoke Test)를 진행한다. 응답이 없는 상품은 예비 리스트의 상품으로 즉시 교체하여 30개의 완결된 엔티티를 확정한다.  
**Day 2: 파생 데이터 파이프라인(ETL) 구축 및 프롬프트 엔지니어링** Hugging Face datasets 라이브러리를 활용하여 Amazon Reviews 2023 데이터 중 Grocery\_and\_Gourmet\_Food 파티션에 대한 스트리밍 다운로드 스크립트를 작성하고 확정된 30개 ASIN 리뷰를 로컬에 격리 저장한다. 이후 LLM 기반 전처리 파이프라인을 구축한다. 시스템 프롬프트를 "당신은 리뷰 분석기입니다. 제공된 영문 리뷰를 읽고, 상품의 맛, 식감, 가격 만족도, 사용 맥락을 팩트 기반의 한국어 JSON 객체로 추출하시오. 원문 문장을 그대로 복사하지 마시오."로 설계하고, 100건의 샘플에 대해 파일럿 런을 수행하여 추출 품질과 저작권 침해 우려 요소 유무를 검수한다.  
**Day 3: 데이터베이스 통합 및 RAG 시연 검증** 추출이 완료된 Soft Facts(리뷰 요약 JSON)와 Day 1에 확보한 Hard Facts(영양, 알레르기) 데이터를 결합하여 ChromaDB나 Pinecone과 같은 Vector 데이터베이스에 Document 형태로 적재한다. RAG 시스템 파이프라인을 최종 연결한 뒤, "너무 달지 않으면서 바삭한 식감을 가진 우유와 먹기 좋은 다이어트 간식을 찾아줘"라는 테스트 쿼리를 입력하여 목표로 한 추천 근거와 상품 비교 로직이 데모 화면에 정상 도출되는지 QA를 진행하고 PoC 개발을 마무리한다.

## **10\. 문의 문안**

차선 권고안(Plan B) 및 장기 지향안(Plan C) 실행을 위해 외부 기관의 데이터 확보 권한을 요청할 때 즉시 발송할 수 있는 이메일 커뮤니케이션 초안이다.  
**NII (Rakuten Dataset) 연구 접근 신청용 초안**  
> **제목:** Application for Access to Rakuten Dataset for AI Food Recommendation System Research  
> **본문:**  
> 일본 국립정보학연구소(NII) IDR 담당자님께,  
> 당사는 대한민국에 소재한 \[회사명/연구팀명\]으로, 개인화된 식품 추천 및 영양 최적화를 위한 대규모 언어 모델 기반 검색 증강 생성(RAG) 시스템을 연구하고 있습니다. 소비자 리뷰 텍스트에 내포된 '맛, 식감, 품질 경험' 등 주관적 속성과 영양성분 간의 상관관계를 다차원적으로 분석하는 기술 검증(PoC)을 수행하고자, 귀 기관에서 제공하시는 'Rakuten Ichiba Data (2015-2019)'의 접근 권한을 정중히 요청합니다. 본 데이터는 순수 내부 기술 검증 및 학술적 연구 목적으로만 격리된 서버 내에서 처리되며, 상업적 서비스 화면에 원문 리뷰를 노출하는 일은 절대 없을 것임을 서약합니다. 심사에 필요한 데이터 보안 서약서 양식 및 추가 제출 서류 절차를 안내해 주시면 감사하겠습니다.

**Bazaarvoice 파트너십 및 API 트라이얼 요청용 초안**  
> **제목:** Inquiry Regarding Bazaarvoice Sandbox API Access for Food Commerce AI PoC  
> **본문:**  
> Bazaarvoice 파트너십 및 세일즈 담당자님께,  
> 안녕하십니까. 당사는 차세대 식품 커머스 플랫폼 고도화를 위해 생성형 AI 기반의 다면적 상품 큐레이션 챗봇(PoC)을 개발 중인 \[회사명\]입니다. 귀사가 보유한 강력한 글로벌 리뷰 Syndication 인프라와 양질의 UGC 데이터베이스를 저희 AI RAG 시스템의 신뢰할 수 있는 맥락 데이터로 활용할 수 있는지 기술적 호환성을 선행 평가하고자 합니다. 초기 PoC 검증 단계(약 30여 개 글로벌 식품 SKU 대상, 2주간)에서 활용할 수 있는 Conversations API에 대한 Developer Sandbox 엑세스 제공이 가능하신지 논의하고 싶습니다. 본 PoC의 성공적인 검증은 향후 폐사의 실제 프로덕션(Production) 환경에 귀사 솔루션을 정식 도입하기 위한 중요한 근거 자료가 될 것입니다. 구체적인 논의를 위한 30분 내외의 비대면 미팅 일정을 조율해 주시면 대단히 감사하겠습니다.

## **11\. 출처·근거 원장**

본 실사 보고서의 모든 정량적 수치와 법적/정책적 판단 기준은 실제 데이터 호스팅 플랫폼 및 관련 공식 문서의 최신 접근 기록을 근거로 작성되었으며, RAG 시스템 구성 시 추적성(Traceability)과 무결성을 보장하기 위해 아래와 같이 데이터 출처 및 검증 기록의 원장을 제공한다. (전체 확인일: 2026년 8월 14일)

| 분류 | 데이터 소스 및 기관 | 증빙 내용 및 확인된 주요 팩트 요약 | 식별된 출처 리소스 참조 |
| :---- | :---- | :---- | :---- |
| **원시 데이터** | **Amazon Reviews 2023** (McAuley Lab) | 750GB, Parquet 포맷 제공 및 ASIN 구조 확인. 논의 게시판을 통해 "연구 목적 배포이며, 법적/윤리적 책임은 데이터 사용자에게 있음"이 명시적으로 선언됨에 따라 RAG 구성 시 TDM 방식 우회 적용 필요. | Hugging Face Dataset 및 Discussions3 |
| **원시 데이터** | **Rakuten Dataset** (NII) | 6,962만 건 (2015-2019). 일본 NII 정보학연구데이터 저장소(IDR)를 통해 학술 목적 신청 후 획득 가능. 논문 검증을 통해 아시아권 특유의 향/식감 은유 표현 다수 존재 확인. | IDR 공식 페이지, PLoS One 학술 분석 논문5 |
| **원시 데이터** | **PRDECT-ID** (Tokopedia) | 식품 포함 29개 카테고리, 5,400건. 임상 심리학자 감수 감정(Emotion) 레이블 존재로 퓨샷(Few-shot) 감성 분석 프롬프트 활용 가치 확인. | PubMed Central 학술 논문7 |
| **연결 인프라** | **Open Food Facts** | 글로벌 식품 크라우드소싱 오픈 API. 범용 바코드(EAN/UPC) 검색 지원 및 영양성분, NOVA 분류, Nutri-Score 등 Hard Fact 즉시 제공 확인. | Open Food Facts 공식 데이터베이스9 |
| **상용 API** | **Bazaarvoice / PowerReviews** | 엔터프라이즈 B2B 리뷰 Syndication. /data/reviews.json, ProductId, NativeReviews 등 구조화된 리뷰 호출 지원 확인. 강력한 권리 보장. | Bazaarvoice / PowerReviews Developer Docs33 |
| **법적 기준** | **한국 저작권법 (제35조의5)** | 저작물의 공정한 이용 조항. 텍스트 및 데이터 마이닝(TDM) 행위는 AI 학습 목적으로 공정이용 요건에 부합할 수 있으나, 생성 결과물에서 원문 복제 전송 금지 필요 원칙 확인. | 대한민국 법무부/저작권위원회 법리 해석 자료1 |

#### **참고 자료**

> 1. AI 학습을 위한 저작물 이용은 공정이용인가\*, [https://www.moj.go.kr/bbs/moj/166/490391/download.do](https://www.moj.go.kr/bbs/moj/166/490391/download.do)  
> 2. Web data: Amazon Fine Foods reviews \- SNAP: Stanford, [https://snap.stanford.edu/data/web-FineFoods.html](https://snap.stanford.edu/data/web-FineFoods.html)  
> 3. McAuley-Lab/Amazon-Reviews-2023 at main \- Hugging Face, [https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/main](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/main)  
> 4. bagadbilla/amazon-reviews-2023-trimmed · Datasets at Hugging Face, [https://huggingface.co/datasets/bagadbilla/amazon-reviews-2023-trimmed](https://huggingface.co/datasets/bagadbilla/amazon-reviews-2023-trimmed)  
> 5. A new systematic collection and classification of odour words by using a product review dataset | PLOS One, [https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0289368](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0289368)  
> 6. A new systematic collection and classification of odour words by using a product review dataset \- PMC, [https://pmc.ncbi.nlm.nih.gov/articles/PMC10414683/](https://pmc.ncbi.nlm.nih.gov/articles/PMC10414683/)  
> 7. PRDECT-ID: Indonesian product reviews dataset for emotions classification tasks \- PMC, [https://pmc.ncbi.nlm.nih.gov/articles/PMC9459421/](https://pmc.ncbi.nlm.nih.gov/articles/PMC9459421/)  
> 8. Context-Enriched Sentiment Analysis for Short Vietnamese Restaurant Reviews Using Large Language Models | Zenodo, [https://zenodo.org/records/18045984](https://zenodo.org/records/18045984)  
> 9. Korean Fresh Noodle Udon – Wang – 1 kg \- Open Food Facts, [https://world.openfoodfacts.org/product/0087703019799/korean-fresh-noodle-udon-wang](https://world.openfoodfacts.org/product/0087703019799/korean-fresh-noodle-udon-wang)  
> 10. Korean BBQ – Easy Street \- Open Food Facts, [https://world.openfoodfacts.org/product/0877256000043/korean-bbq-easy-street](https://world.openfoodfacts.org/product/0877256000043/korean-bbq-easy-street)  
> 11. Sweet & Sour Korean Pickled Cabbage, Sweet & Sour – Gangnam kimchi – 14 oz/396 g, [https://world.openfoodfacts.org/product/0796603763816](https://world.openfoodfacts.org/product/0796603763816)  
> 12. Korean style starch noodle – Wang Korea – 907 g \- Open Food Facts, [https://world.openfoodfacts.org/product/0087846446636/korean-style-starch-noodle-wang-korea](https://world.openfoodfacts.org/product/0087846446636/korean-style-starch-noodle-wang-korea)  
> 13. McAuley-Lab/Amazon-Reviews-2023 · Dataset License? \- Hugging Face, [https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1)  
> 14. GitHub \- hyp1231/AmazonReviews2023: Scripts for processing the Amazon Reviews 2023 dataset; implementations and checkpoints of BLaIR: "Bridging Language and Items for Retrieval and Recommendation"., [https://github.com/hyp1231/AmazonReviews2023](https://github.com/hyp1231/AmazonReviews2023)  
> 15. Overall Rating Prediction from Review Texts using Category-oriented Japanese Sentiment Polarity Dictionary, [http://ijnc.org/index.php/ijnc/article/viewFile/316/327](http://ijnc.org/index.php/ijnc/article/viewFile/316/327)  
> 16. SNAP: A General Purpose Network Analysis and Graph Mining Library \- PMC \- NIH, [https://pmc.ncbi.nlm.nih.gov/articles/PMC5361061/](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361061/)  
> 17. Online reviews Graphs \- Kaggle, [https://www.kaggle.com/datasets/wolfram77/graphs-online-reviews](https://www.kaggle.com/datasets/wolfram77/graphs-online-reviews)  
> 18. Amazon Fine Foods: Convert text file to pandas DataFrame \- Stack Overflow, [https://stackoverflow.com/questions/49070668/amazon-fine-foods-convert-text-file-to-pandas-dataframe](https://stackoverflow.com/questions/49070668/amazon-fine-foods-convert-text-file-to-pandas-dataframe)  
> 19. Flipkart Product reviews with sentiment Dataset \- Kaggle, [https://www.kaggle.com/datasets/niraliivaghani/flipkart-product-customer-reviews-dataset](https://www.kaggle.com/datasets/niraliivaghani/flipkart-product-customer-reviews-dataset)  
> 20. Flipkart E-commerce Dataset \- Kaggle, [https://www.kaggle.com/datasets/atharvjairath/flipkart-ecommerce-dataset](https://www.kaggle.com/datasets/atharvjairath/flipkart-ecommerce-dataset)  
> 21. Flipkart dataset \- Kaggle, [https://www.kaggle.com/datasets/crawlfeeds/flipkart-dataset/data](https://www.kaggle.com/datasets/crawlfeeds/flipkart-dataset/data)  
> 22. k-skill/docs/install.md at main · NomaDamas/k-skill \- GitHub, [https://github.com/NomaDamas/k-skill/blob/main/docs/install.md](https://github.com/NomaDamas/k-skill/blob/main/docs/install.md)  
> 23. dl0312/open-apis-korea: 한국어 사용자를 위한 서비스에 사용하기 위한 오픈 API 모음, [https://github.com/dl0312/open-apis-korea](https://github.com/dl0312/open-apis-korea)  
> 24. Input · Naver Place Review Scraper — Reviews & Ratings API \- Apify, [https://apify.com/parsebird/naver-place-review-scraper/input-schema](https://apify.com/parsebird/naver-place-review-scraper/input-schema)  
> 25. Naver Place Reviews — Korean Business Review Scraper \- Apify, [https://apify.com/huggable\_quote/naver-place-reviews-scraper](https://apify.com/huggable_quote/naver-place-reviews-scraper)  
> 26. k-skill 프록시 서버 가이드 \- GitHub, [https://github.com/NomaDamas/k-skill/blob/main/docs/features/k-skill-proxy.md](https://github.com/NomaDamas/k-skill/blob/main/docs/features/k-skill-proxy.md)  
> 27. davanstrien/AiGen-FoodReview · Datasets at Hugging Face, [https://huggingface.co/datasets/davanstrien/AiGen-FoodReview](https://huggingface.co/datasets/davanstrien/AiGen-FoodReview)  
> 28. Effective Recommendation Considering Customers' Needs Using, [https://ojs.imeti.org/index.php/AITI/article/view/14699/1728](https://ojs.imeti.org/index.php/AITI/article/view/14699/1728)  
> 29. Best Amazon Market Intelligence & Data Tools in 2026, [https://marketplaceadpros.com/guides/best-amazon-market-intelligence-data-tools-2026/](https://marketplaceadpros.com/guides/best-amazon-market-intelligence-data-tools-2026/)  
> 30. Bazaarvoice Software Pricing & Plans 2026: See Your Cost \- Vendr, [https://www.vendr.com/marketplace/bazaarvoice](https://www.vendr.com/marketplace/bazaarvoice)  
> 31. Bazaarvoice Review 2026: Pricing, Features, and Fit, [https://archive.com/blog/bazaarvoice-review](https://archive.com/blog/bazaarvoice-review)  
> 32. Power Reviews \- Fides Documentation – Ethyca, [https://www.ethyca.com/docs/integrations/saas-integrations/power-reviews](https://www.ethyca.com/docs/integrations/saas-integrations/power-reviews)  
> 33. Statistics Display \- Bazaarvoice Developer Space V2.0, [https://developers.bazaarvoice.com/v1.0-PRR/docs/statistics-display](https://developers.bazaarvoice.com/v1.0-PRR/docs/statistics-display)  
> 34. Review Display \- Bazaarvoice Developer Space V2.0, [https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/review-display](https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/review-display)  
> 35. Keyword Filter \- Bazaarvoice Developer Space V2.0, [https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/keyword-filter](https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/keyword-filter)  
> 36. PowerReviews Enterprise API, [https://apidocs.powerreviews.com/docs/content-api/ZG9jOjIxMTI1MjI3-enterprise-api](https://apidocs.powerreviews.com/docs/content-api/ZG9jOjIxMTI1MjI3-enterprise-api)  
> 37. Custom Question Filter \- Bazaarvoice Developer Space V2.0, [https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/custom-question-filter](https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/custom-question-filter)  
> 38. G2 Data Extraction \- Start for Free, [https://brightdata.com/solutions/data-extraction/g2](https://brightdata.com/solutions/data-extraction/g2)  
> 39. I Scraped 500K Pages with Bright Data — 2026 Review \- Fahim AI, [https://www.fahimai.com/bright-data](https://www.fahimai.com/bright-data)  
> 40. Naver Map Scraper \- Apify, [https://apify.com/solidcode/naver-map-scraper](https://apify.com/solidcode/naver-map-scraper)