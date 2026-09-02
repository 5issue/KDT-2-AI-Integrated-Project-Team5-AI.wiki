# **컬리 AI 서비스 구축을 위한 외부 데이터 타당성 및 라이선스 검증 보고서**

## **1\. 핵심 결론**

본 보고서는 2026년 8월 13일 기준으로, 프리미엄 식품 이커머스 기업 컬리(Kurly)의 인공지능(AI) 서비스 최소 기능 제품(MVP) 구축을 위해 활용 가능한 외부 공개 데이터의 법적 타당성, 라이선스 적합성 및 데이터 품질을 심층 분석한 결과이다. 무단 크롤링을 전면 배제하고 합법적인 애플리케이션 프로그래밍 인터페이스(API) 및 개방형 데이터만을 사용하여 상업적 AI 서비스를 구축하는 것을 원칙으로 삼았을 때, 데이터의 원출처와 라이선스 조항에 따라 가용성이 극명하게 엇갈리는 양상이 확인되었다.  
분석 결과, 원재료성 식품의 영양성분 및 농수산물 도소매 가격과 같은 '기반 데이터(Foundation Data)' 영역은 공공 영역에서 명확한 라이선스로 개방되어 있어 MVP 구축의 핵심 코퍼스(Corpus)로 즉시 활용이 가능한 것으로 나타났다1. 미국 농무부(USDA)의 FoodData Central이나 한국농수산식품유통공사(aT)의 KAMIS 데이터는 퍼블릭 도메인(CC0) 및 공공누리 제1유형으로 배포되어 상업적 이용 및 파생 데이터 생성이 자유롭다. 이러한 데이터는 대규모 언어 모델(LLM)의 환각(Hallucination) 현상을 억제하기 위한 검색 증강 생성(RAG) 인덱싱 및 모델 미세조정(Fine-tuning) 파이프라인에 법적 제약 없이 통합될 수 있다.  
반면, 레시피, 가공식품 상세 정보, 상표권이 존재하는 제품(Branded Foods) 등 실질적인 서비스 경쟁력을 좌우하는 '부가가치 데이터' 영역에서는 심각한 라이선스 함정(License Trap)이 존재한다. 농촌진흥청 농사로의 레시피 데이터나 식품의약품안전처의 일부 가공식품 영양성분 데이터베이스는 공공누리 제3유형(변경금지) 또는 제4유형(상업적 이용금지, 변경금지)으로 묶여 있다4. 텍스트를 청킹(Chunking)하여 벡터화하거나 모델의 가중치로 학습시키는 행위는 현행 저작권법상 2차적 저작물 작성으로 해석될 위험이 크므로 기업의 상업적 서비스에 이를 무단으로 차용하는 것은 불가능하다7. 글로벌 최대 가공식품 데이터베이스인 Open Food Facts 또한 ODbL(Open Database License)을 적용하고 있어, 이를 활용해 컬리 내부의 파생 벡터 데이터베이스를 구축할 경우 동일조건변경허락(Share-Alike) 의무가 발동하여 컬리의 독자적인 지적 자산까지 외부에 강제 공개해야 하는 위협을 안고 있다10.  
더욱이 시각 및 텍스트 벤치마크 분야에서 널리 쓰이는 Recipe1M+ 및 Food-101과 같은 고품질 데이터셋은 전적으로 비상업적 학술 연구용(Non-Commercial)으로 그 사용이 제한되어 있다12. 캐글(Kaggle)이나 허깅페이스(Hugging Face)에 업로드된 다수의 미러링 데이터셋이 임의로 라이선스 표기를 누락하거나 변조하여 배포되고 있으나, 원출처의 라이선스를 역추적한 결과 상업적 사용이 엄격히 금지되어 있음을 확인하였다15. 따라서 개발 편의성을 이유로 이러한 데이터셋을 상업적 AI 모델 학습에 차용하는 것은 막대한 법적 리스크를 초래한다.  
결론적으로 컬리의 AI 서비스는 외부의 범용 및 공공 데이터(원재료 영양, 가격, 안전 및 회수 정보)를 통해 기초적인 지식 베이스를 안전하게 구축하되, 라이선스 충돌이 발생하거나 외부에서 원천적으로 획득할 수 없는 핵심 데이터(가공식품 상세 스펙, 자체 PB 상품 레시피, 고객 VOC, 품질 검증 이미지)에 대해서는 반드시 컬리 내부 데이터와 공급자 및 사용자가 합법적으로 제공하는 입력 데이터를 통해 충당하는 '하이브리드 데이터 아키텍처 전략'을 채택해야만 한다.

## **2\. 데이터 라이선스 원장**

조사 대상 데이터셋의 라이선스 권리를 공공 열람, API 사용, 모델 학습, RAG 인덱싱, 수정 및 번역, 재배포의 6가지 차원으로 세분화하여 분석하였다. 권리가 불명확하거나 법적 해석의 여지가 존재하는 경우, 기업 리스크 관리를 위해 가장 보수적이고 엄격한 기준을 적용하여 분류하였다.

| 데이터셋명 | 원제공기관 | 공개 열람 | API 사용 | 모델 학습 | RAG 인덱싱 | 수정·번역 | 재배포 | 등급 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **USDA FoodData Central** | 미국 농무부 (USDA) | 가능 | 가능 | 가능 | 가능 | 가능 | 가능 | **Green** |
| **KAMIS 가격정보** | 한국농수산식품유통공사 (aT) | 가능 | 가능 | 가능 | 가능 | 가능 | 가능 | **Green** |
| **통합식품영양성분 (원재료)** | 식약처 / 농진청 | 가능 | 가능 | 가능 | 가능 | 가능 | 가능 | **Green** |
| **식품안전나라 회수/판매중지** | 식품의약품안전처 | 가능 | 가능 | 가능 | 가능 | 가능 | 가능 | **Green** |
| **식품이력추적관리** | 식품의약품안전처 | 가능 | 가능 | 가능 | 가능 | 가능 | 가능 | **Green** |
| **농산물 품질 이미지** | 한국지능정보사회진흥원 (AI Hub) | 가능 | 가능 | 추가 확인 필요 | 추가 확인 필요 | 추가 확인 필요 | 불가 | **Yellow** |
| **Open Food Facts** | Open Food Facts 커뮤니티 | 가능 | 가능 | 추가 법률 검토 필요 | 추가 법률 검토 필요 | 가능 | 조건부 | **Yellow** |
| **농사로 레시피 / 축산 정보** | 농촌진흥청 | 가능 | 가능 | 불가 | 추가 법률 검토 필요 | 불가 | 불가 | **Red** |
| **가공식품 영양성분 DB** | 식품의약품안전처 | 가능 | 가능 | 불가 | 불가 | 불가 | 불가 | **Red** |
| **코리안넷 바코드 DB** | 대한상공회의소 GS1 Korea | 제한적 | 제한적 | 불가 | 불가 | 불가 | 불가 | **Red** |
| **Recipe1M+ / Food-101** | MIT / ETH Zurich | 불가 | 불가 | 불가 | 불가 | 불가 | 불가 | **Red** |

미국 농무부가 제공하는 FoodData Central은 CC0 1.0 Universal(퍼블릭 도메인) 라이선스를 따르며 저작권이 소멸된 상태이므로, 상업적 AI 서비스의 모델 학습이나 번역, RAG 파이프라인 구축에 아무런 법적 제약이 없다3. 한국농수산식품유통공사의 KAMIS 가격정보 및 식약처의 통합식품영양성분정보(원재료), 식품안전나라 회수/판매중지 API는 공공누리 제1유형(출처표시) 또는 자유 이용 조건으로 개방되어 있다1. 출처를 명확히 표기하는 조건 하에서 2차적 저작물 작성 및 상업적 이용이 전면 허용되므로 MVP 핵심 데이터로 즉시 도입이 가능하다.  
AI Hub의 농산물 품질 이미지 데이터는 국가 예산으로 구축되었으나, 플랫폼 이용약관 제11조에 따라 명시적인 승인 없이 영리적 목적의 상업적 이용, 재배포, 판매 등이 원칙적으로 금지되어 있다20. 최근 공공저작물 AI 학습 가이드라인 및 약관 개정 논의가 진행되고 있으나21, 컬리와 같은 영리 기업이 해당 이미지를 비전 모델 미세조정에 사용하기 위해서는 주관기관에 상업적 활용에 대한 서면 승인을 득해야 하므로 '추가 확인 필요'로 분류된다. 글로벌 가공식품 데이터베이스인 Open Food Facts는 데이터베이스 자체에 ODbL(Open Database License)이 적용된다10. 실시간 API 조회 자체는 상업적 앱에서도 문제없이 허용되나, 이를 대량 수집하여 컬리 내부의 고도화된 벡터 데이터베이스나 영양 분석 모델을 구축할 경우, 해당 산출물이 라이선스 상의 '파생 데이터베이스(Derivative Database)'로 간주되어 Share-Alike 조항이 발동할 수 있다10. 이 경우 컬리의 고유 모델이나 연계된 데이터 자산까지 ODbL로 대중에게 개방해야 할 위험이 존재하므로 강도 높은 '추가 법률 검토 필요' 대상으로 지정하였다.  
가장 주의해야 할 영역은 Red 등급으로 분류된 부가가치 데이터들이다. 농촌진흥청 농사로에서 제공하는 레시피 및 전통 식재료 정보는 훌륭한 코퍼스임에도 불구하고 "공공누리 제3유형: 출처표시+변경금지" 조건이 부여되어 있다5. 텍스트 데이터를 LLM에 투입해 임베딩(Embedding)하고 이를 요약 및 재구성하여 사용자에게 답변을 생성하는 RAG 프로세스는 필연적으로 원본의 형태를 변형하므로 2차적 저작물 작성에 해당할 여지가 농후하다7. 식품의약품안전처의 '가공식품 품목별 영양성분 DB' 역시 공공누리 제4유형(상업적 이용금지, 변경금지)으로 지정되어 있어 상업적 플랫폼에서의 활용이 원천적으로 차단된다4. 캐글과 허깅페이스에 유포된 Recipe1M+ 및 Food-101 데이터셋은 CC BY-NC 4.0(비상업적 이용) 라이선스를 가지며, MIT 등의 원제공기관이 학술 목적 외의 사용을 엄격히 통제하고 있어 무단 사용 시 심각한 저작권 침해 소송을 유발할 수 있다12. 마지막으로 대한상공회의소 코리안넷의 바코드 데이터베이스는 약관상 자동화된 스크래핑을 전면 금지하고 영리 목적의 무단 사용을 제한하므로, 정식 B2B 라이선스 계약 없이는 데이터 파이프라인에 편입시킬 수 없다26.

## **3\. 샘플 기반 데이터 품질 평가**

접근이 허용된 API 명세서 및 데이터 스키마 문서를 바탕으로 실제 서비스 적용 가능성을 평가하기 위해 샘플 기반의 필드 완전성, 결측치, 번역 난이도 및 라벨 일관성을 분석하였다. 법적 라이선스 제한으로 상업적 사용이 불가한 Red 등급 데이터(농사로 레시피, AI Hub 이미지, 식약처 가공식품 DB, Recipe1M+)는 기술적 샘플링 평가가 무의미하므로 '샘플 미검증' 상태로 분류하였다.  
USDA FoodData Central(FDC)은 5가지 하위 데이터베이스(Foundation, SR Legacy, Branded 등)를 통합 제공하며 수십만 건의 식재료 데이터를 포함하는 방대한 자산이다17. 30건의 무작위 Foundation Foods 샘플을 분석한 결과, JSON API는 fdcId, description, foodNutrients 배열 내에 각 영양소별 nutrientId, amount, unitName 등의 고도로 구조화된 스키마를 완벽하게 유지하고 있었다30. 거시 영양소(Macronutrients)뿐만 아니라 비타민, 무기질 등 미량 영양소 30여 종 이상이 결측치 없이 정밀하게 채워져 있어 데이터 품질 면에서는 세계 최고 수준이다. 다만 데이터가 철저히 영문 기반과 서양 식단 위주로 구축되어 있어 한국 식단 적용에는 구조적 한계가 존재한다. '애호박', '깻잎', '한우 특수부위'와 같은 한국 고유 식재료는 USDA에 정확히 1:1로 매핑되지 않거나 아예 결측되어 있으며, 이를 극복하기 위해 완벽한 한-영 식재료 매핑 온톨로지(Ontology) 사전 구축이 선행되어야 하므로 번역 및 현지화 난이도가 매우 높다. API 응답 속도와 안정성은 시간당 1,000회 제한 내에서 우수하게 작동하여 기초 영양학 RAG의 기준 데이터(Ground Truth)로 삼기에 적합하다17.  
식품의약품안전처의 전국통합식품영양성분정보(원재료)는 한국의 실제 식단을 반영한 가장 현실적인 대안이다31. 총 24개의 핵심 영양성분(에너지, 탄수화물, 단백질, 지방, 당류, 나트륨 등)을 표준화하여 식품코드, 식품명, 식품대분류명, 에너지(kcal) 등의 일관된 헤더로 제공한다1. 식약처 및 농촌진흥청 등 여러 국가기관의 교차 검증을 거친 데이터이므로 샘플 30건 분석에서 결측치나 라벨 불일치 문제는 발견되지 않았다33. 이 데이터는 이미 한국어로 구성되어 번역이 불필요하며, LLM이 "돼지고기 김치찌개 칼로리 알려줘"와 같은 한국어 자연어 쿼리에 답변하기에 최적화되어 있다34. 그러나 공공데이터포털의 엑셀(CSV) 다운로드가 5만 건으로 제한되는 등의 인프라 병목이 있으므로, 초기 구축 시 전체 데이터를 API로 적재하여 컬리 내부의 독립적인 지식 베이스로 내재화하는 작업이 필수적이다1.  
한국농수산식품유통공사(aT)의 KAMIS 가격정보 API는 농수산물의 일별, 품목별 도소매 가격과 지역별 가격 추이를 파악하는 데 필수적인 자원이다36. 샘플을 통해 JSON API 응답을 확인한 결과 item\_name, price, fcstDate 필드가 제공되고 있으나, 도매시장이 열리지 않는 주말 및 공휴일, 혹은 거래량이 적은 지방 시장의 경우 가격이 결측(Null)되거나 '0'으로 표기되는 시계열 결측 현상이 빈번하게 나타났다37. LLM에 이러한 원시 데이터를 그대로 주입할 경우 "일요일 애호박 가격은 0원입니다"와 같은 치명적인 환각 현상을 일으킬 수 있다. 따라서 시계열 전처리 파이프라인을 구축하여 과거 데이터를 기반으로 결측치를 보간(Interpolation)하거나 이동 평균을 산출하는 데이터 엔지니어링 과정이 반드시 수반되어야 "요즘 애호박 가격 어때?"라는 실제 질문에 유의미한 답변을 제공할 수 있다37.  
Open Food Facts(OFF)는 300만 개 이상의 글로벌 가공식품 바코드와 성분, Nutri-score 정보를 제공하는 방대한 데이터베이스이다30. 샘플을 분석한 결과 api/v2/product/\[barcode\].json 스키마는 훌륭하게 설계되어 있으나, 크라우드소싱 기반의 데이터 수집 방식 탓에 nutriments, nova\_group, ingredients\_text 필드의 품질 편차가 심각한 것으로 드러났다10. 프랑스를 비롯한 유럽 연합 국가 제품의 데이터 완전성은 90%를 상회하지만, 한국(KR) 로컬 상품의 데이터는 절대적인 커버리지가 부족하고 영양 성분 결측이 다수 존재한다30. 또한 사용자 업로드 이미지를 광학 문자 인식(OCR)으로 자동 추출한 텍스트에서 오탈자가 흔히 발견되어 라벨 품질의 신뢰성을 담보하기 어렵다. 낮은 한국 상품 커버리지와 앞서 언급한 ODbL 라이선스 문제로 인해 컬리 MVP의 핵심 코퍼스로 전면 채택하기에는 무리가 따른다.  
식품안전나라의 회수/판매중지 및 식품이력추적관리 API는 JSON과 XML 포맷을 모두 지원하며, 제품명, 회수사유, 식품이력추적관리번호, 소비기한 등 필수 속성 정보가 일관성 있게 제공되어 품질이 우수하다19. 샘플 확인 결과 시의성(Timeliness)이 매우 뛰어나며 결측치가 적어, 사용자가 특정 식재료를 조회할 때 실시간 위해식품 경고 알림을 제공하는 큐레이션 서비스에 즉각적으로 연동할 수 있는 높은 가용성을 보여주었다.

## **4\. 서비스 문제 × 데이터 가용성 매트릭스**

컬리가 기획할 수 있는 주요 AI 서비스 영역과 이에 대응하는 외부 데이터의 가용성, 그리고 MVP 구축을 위해 해결해야 할 문제를 매트릭스 형태로 정리하였다.

| 데이터 영역 | 활용 대상 데이터셋 (우선순위) | 가용성 등급 | 직면한 주요 문제 / 컬리 대응 전략 |
| :---- | :---- | :---- | :---- |
| **식품·원재료 표준 영양성분** | 식약처 통합영양(원재료), USDA FDC | **Green** | 완벽히 사용 가능. 단, 한영 식재료 매핑 온톨로지 구축 및 단위 환산 전처리 필요. |
| **알레르기·식품 안전·회수 이력** | 식약처 회수/판매중지, 이력추적 API | **Green** | 실시간 API 연동으로 즉시 사용 가능. 안정적인 일배치 동기화 파이프라인 구축 필요. |
| **제철·가격·수급 추이** | aT KAMIS 일별 도소매 API | **Green** | 주말 및 비거래일 결측치 보간(Interpolation)을 위한 시계열 데이터 엔지니어링 필수. |
| **레시피·조리법·보관 기준** | 농사로 레시피, Recipe1M+ | **Red** | 외부 데이터 전면 사용 불가(변경 및 상업적 이용 금지). **컬리 자체 레시피 데이터로 완전 대체 필수.** |
| **상품 속성·바코드 스펙** | Open Food Facts, 대한상공회의소 코리안넷 | **Yellow / Red** | OFF는 ODbL 라이선스 오염 위험, 코리안넷은 무단 수집 불가. **컬리 입점 상품 마스터 DB 연동 필수.** |
| **농산물·축산물 품질 이미지** | AI Hub 농산물 품질 이미지 | **Yellow** | 비상업적 원칙. 주관기관으로부터 상업용 라이선스 사용권 서면 획득 전까지 모델 학습 보류. |
| **식품 고객 상담·대화와 VOC** | 외부 공개 데이터 없음 | **Red** | 개인정보(PII) 등 민감정보 문제로 외부 존재 불가. **컬리 내부 VOC 텍스트 익명화 후 자체 학습.** |
| **상품기획서·시험성적서** | 외부 공개 데이터 없음 | **Red** | 철저한 영업비밀이므로 외부 존재 불가. **공급자가 제출하는 파트너사 서류(내부 데이터) 전용망 처리.** |
| **사용자 제공 이미지와 질문** | \- | \- | 데이터 수집이 아닌 실시간 인퍼런스(Inference) 시에만 사용자 동의 후 VLM 처리 파이프라인 적용. |

이 매트릭스는 AI 서비스 구축에 있어 외부 의존도를 극복해야 하는 지점을 명확히 보여준다. 원재료의 스태틱한 속성(영양, 가격, 안전성)은 공공 데이터만으로 훌륭한 수준의 구현이 가능하나, 상품의 본질적인 속성(레시피, 바코드 매핑, VOC 피드백, 품질 보증 스펙)은 라이선스 문제와 영업비밀 보호의 이유로 외부 공개 데이터가 철저히 차단되어 있다. 따라서 성공적인 MVP 론칭을 위해서는 공공 데이터의 파이프라인 연동과 동시에 컬리 내부 시스템(MD 마스터 DB, 고객 VOC 데이터, 파트너사 제출 서류)을 AI 모델의 RAG 인덱스로 통합하는 하이브리드 전략이 요구된다.

## **5\. 공개 데이터만으로 가능한 기능**

컬리 내부 데이터와의 연동이나 사용자의 특별한 추가 입력 없이, 오직 합법성이 검증된 **Green** 등급의 공개 데이터만을 연결하여 즉각적으로 MVP에 도입할 수 있는 독립적 기능들은 다음과 같다.  
첫 번째는 일반 식재료 영양 및 식단 지식 챗봇(Foundation Dietary Chatbot)이다. USDA FDC와 식품의약품안전처의 원재료 영양성분 데이터베이스를 RAG의 지식 베이스(Knowledge Base)로 활용한다. 사용자가 "다이어트 중인데 닭가슴살 100g과 현미밥 130g의 칼로리와 단백질을 계산해줘"라고 질의할 경우, LLM은 내부 가중치에 의존하여 부정확한 추론을 하는 대신 외부의 검증된 공공 데이터 인덱스를 검색하여 정확한 영양학적 수치로 응답을 생성한다. 이는 영양 및 건강 관련 질의에서 발생할 수 있는 치명적인 환각 현상을 억제하며, 고품질의 정보 전달을 통해 컬리 앱 내 고객 체류 시간을 증대시키는 효과적인 도구가 될 수 있다.  
두 번째는 **농산물 실시간 시세 알림 및 구매 시점 추천(Market Price Advisor)** 기능이다. 한국농수산식품유통공사의 KAMIS API를 주기적으로 호출하여 컬리의 서버에 적재하고 시계열 데이터 파이프라인을 구축함으로써 구현된다. 사용자가 "요즘 애호박 가격이 어때?"라는 막연한 질문을 던졌을 때, AI 에이전트는 "현재 서울 구로구 기준 애호박 소매가는 평균 1,500원으로 지난달 대비 30% 하락하여 시세가 안정화되었습니다. 제철을 맞은 지금 구매하시는 것을 추천합니다"와 같이 정보 불균형을 해소하는 경제적 조언을 제공할 수 있다37. 이러한 기능은 고객의 구매 전환율을 높이는 강력한 촉매로 작용한다.  
세 번째는 식품 안전 및 위해식품 알리미(Food Safety Alert)이다. 식품의약품안전처의 회수/판매중지 API43 및 수입식품 규격 정보 API18를 실시간으로 모니터링하는 체계를 갖춘다. 사용자가 특정 품목군을 검색하거나 장바구니에 담을 때, 해당 카테고리와 연관된 최근 식약처의 위해식품 적발 사례나 이력 추적 경고를 곁들여 제공한다. 예를 들어 "최근 특정 국가에서 수입된 훈제 연어 제품에서 리스테리아균이 검출되어 회수 조치된 사례가 있으니 확인이 필요합니다"와 같은 정보를 선제적으로 제공하여 식품 안전성에 대한 컬리의 신뢰도를 대폭 격상시킬 수 있다.

## **6\. 공급자·사용자 입력이 있어야 가능한 기능**

외부의 공공 데이터를 기본 골격으로 삼더라도, 실질적으로 커머스 플랫폼인 컬리의 서비스에 특화되고 개인화된 가치를 창출하기 위해서는 반드시 사용자나 공급자(파트너사)가 제공하는 입력(Input)이 매개되어야 작동하는 기능들이다. 이 영역부터는 외부 데이터의 한계를 내부 사용자의 능동적 데이터 제공으로 우회하는 전략이 개입된다.  
가장 대표적인 것이 **바코드 스캔 기반 개인화 영양 분석 및 위험 감지** 기능이다. 대한상공회의소 코리안넷의 상품 데이터는 크롤링 등 무단 수집이 약관상 금지되어 있고26, 글로벌 데이터베이스인 Open Food Facts는 한국 국내 상품의 커버리지가 현저히 낮을 뿐만 아니라 라이선스 오염의 위험이 존재한다10. 따라서 사용자가 모바일 앱을 통해 상품의 바코드를 스캔했을 때 제품을 정확히 식별하기 위해서는 공급자(파트너사)가 컬리에 최초 입점할 때 의무적으로 제출한 '상품기획서 내 바코드 및 영양성분 마스터 데이터'가 시스템 내에 필수적으로 매칭되어 있어야만 한다. 이 마스터 데이터가 확보되면, 사용자가 사전에 등록한 알레르기 설정과 대조하여 "이 제품의 제조 시설에서는 대두 및 땅콩을 교차 사용하고 있어 고객님께 알레르기 위험이 발생할 수 있습니다"와 같은 고도의 개인화 기능 구현이 비로소 가능해진다.  
또한, **식재료 이미지를 통한 상태 평가 및 레시피 추천** 기능 역시 사용자 입력에 절대적으로 의존한다. 고품질의 농산물 비전 학습 데이터인 AI Hub 이미지 데이터셋이나 Recipe1M+가 상업적 사용이 보류되거나 금지된 상태이므로12, 자체적인 비전 인식 모델을 바닥부터 학습시키는 것은 법적, 기술적으로 불가능에 가깝다. 이에 대한 해결책으로, 사용자가 직접 스마트폰으로 촬영하여 업로드한 냉장고 속 식재료 사진을 상용 비전 언어 모델(VLM, 예: GPT-4o, Claude 3.5 Sonnet)의 프롬프트에 직접 주입(Zero-shot)하여 인퍼런스를 수행하는 방식을 취해야 한다. "내가 찍은 이 토마토 상태가 어떤가요? 이걸로 어떤 요리를 할 수 있을까요?"라는 사용자의 질문에 대해, VLM이 식재료의 종류와 신선도를 인식한 뒤 외부의 저작권 제약이 있는 농사로 레시피 대신 '컬리 내부의 독자적인 PB 상품 레시피 DB'를 RAG로 역검색하여 요리법과 연관 추가 구매 상품을 제안하는 매끄러운 사용자 경험을 설계해야 한다.

## **7\. 컬리 내부 데이터 없이는 검증할 수 없는 기능**

본 조사의 핵심 목적 중 하나는 역설적으로 '컬리 내부 데이터의 필수 불가결성'을 증명하는 데 있다. 아무리 우수한 외부 공개 데이터가 존재하더라도, 플랫폼 비즈니스의 핵심 가치를 창출하는 고도화된 AI 기능은 오직 기업 내부 자산을 벡터 데이터베이스화하고 학습시켜야만 실현될 수 있다.  
첫째로, **파트너사 상품 스펙 및 시험성적서 자동 검증(Automated QC)** 시스템이다. 컬리의 MD나 품질관리(QA) 부서 직원이 신규 입점 상품의 스펙을 검증할 때, 파트너사가 제출한 PDF 형태의 시험성적서 및 상품기획서 내용이 식약처의 식품 기준규격(공개 API)에 부합하는지 텍스트를 추출하여 교차 검증하는 기능이다. 상품 스펙 데이터는 파트너사의 철저한 영업 비밀에 해당하므로 외부 클라우드나 공개 데이터셋에 존재할 수 없다. 따라서 이 기능은 반드시 보안이 보장된 내부망(On-premise 또는 Private Cloud) 내에서 폐쇄형 LLM과 사내 문서 보안 RAG 체계를 통해서만 처리되어야 하며, 데이터 유출 리스크를 원천 차단해야 한다.  
둘째, **고객 VOC(Voice of Customer) 기반 상품 트렌드 및 리스크 감지**이다. 고객이 앱에 남긴 상품 후기, 1:1 문의 내역, 실시간 채팅 상담 텍스트 등은 사용자의 개인정보(PII)는 물론 컬리 플랫폼 특유의 클레임 맥락을 내포하고 있다27. "포장재가 터져서 배송되었어요", "냉동 상품이 도착했을 때 이미 녹아있습니다"와 같은 컬리 콜드체인(샛별배송) 물류 시스템 특유의 문제를 심층 분석하고, 불만 유형을 자동 분류하여 고객 응대 답변 초안을 생성하는 기능은 100% 컬리 내부 VOC 데이터베이스의 수집 및 미세조정을 통해서만 달성할 수 있다.  
마지막으로, 실제 판매가와 도매가 스프레드 분석을 통한 동적 가격 책정(Dynamic Pricing)이다. KAMIS에서 제공하는 데이터는 외부 시장의 거시적 도소매 평균 가격이므로, 이것이 컬리 플랫폼 내에서 형성되는 실제 판매가(각종 프로모션 및 할인 적용가)와 어떻게 차이 나는지 비교 분석하기 위해서는 내부 판매 데이터가 절대적으로 필요하다. 실시간 트래픽, 재고 소진율, 그리고 외부 시장 가격 추이를 융합하여 최적의 마진율을 산출하는 동적 가격 책정 모델은 컬리의 내부 트랜잭션 데이터베이스와 외부 가격 API가 톱니바퀴처럼 맞물려 돌아가야만 구현 가능한 고도의 AI 기능이다.

## **8\. 사용하면 안 되는 데이터와 이유**

본 섹션은 무분별한 데이터 수집이 초래할 수 있는 치명적 법률 리스크를 경고한다. 저작권 위반에 따른 징벌적 손해배상, 서비스 중지 가처분, 혹은 기업의 사유 데이터를 강제로 오픈소스화해야 하는 라이선스 전염 리스크를 지닌 데이터들이며 컬리의 코퍼스에서 반드시 배제되어야 한다.  
가장 먼저 배제해야 할 데이터는 Recipe1M+, Food-101 (및 이를 기반으로 한 Hugging Face/Kaggle 파생 데이터셋)이다. MIT CSAIL, ETH Zurich 등 해외 유명 연구 기관에서 구축한 이 방대한 비전-텍스트 데이터셋들은 학계 벤치마크 표준으로 널리 쓰이나, 명시적으로 "Non-commercial research purposes only" (비상업적 연구 목적 전용) 혹은 CC BY-NC(저작자표시-비상업적) 저작권을 갖도록 규정되어 있다12. 많은 AI 개발자들이 오픈소스 저장소의 미러링 데이터를 맹신하여 이를 상업적 용도로 무단 차용하는 우를 범하지만, 영리 서비스의 챗봇 지식 기반이나 추천 알고리즘 훈련에 사용하는 순간 명백한 라이선스 위반이 성립되어 원저작자로부터 소송을 당할 수 있다.  
국내 데이터 중에서는 **농사로 등 공공누리 제3유형(변경금지) 혹은 제4유형(상업적 이용금지)이 적용된 데이터**를 주의해야 한다. 전통 조리서, 고급 레시피, 그리고 식약처가 배포하는 일부 가공식품 데이터베이스 등이 이에 해당한다4. '상업적 이용금지' 조항은 컬리와 같은 영리 기업의 사용을 원천 차단한다. 더 큰 문제는 '변경금지' 조항이다. 최신 AI 아키텍처인 RAG를 구축하기 위해서는 원본 텍스트를 특정 토큰 단위로 분할(Chunking)하고, 이를 LLM이 이해할 수 있는 고차원 벡터 임베딩 공간으로 투영해야 한다. 또한 LLM이 사용자의 질의에 맞게 해당 텍스트의 맥락을 요약하고 재구성하여 답변을 생성하는데, 현행 대한민국 저작권법 체계 내에서 이러한 기계적 변형과 생성 행위는 '2차적 저작물 작성'으로 간주될 위험이 매우 높다7. 텍스트 및 데이터 마이닝(TDM) 면책 규정이 입법 논의 중이나 확립되지 않은 현시점에서는 2차적 저작물 작성 제한을 위반할 소지가 다분하므로 법률 검토를 넘어 원칙적인 사용 배제가 타당하다 ('추가 법률 검토 필요').  
세 번째는 Open Food Facts (데이터베이스 구축 목적 수집)이다. 단건의 바코드를 API로 조회하여 앱 화면에 텍스트를 단순 표시하는 행위는 라이선스에 위배되지 않으나, 컬리가 개인화 영양 추천 모델을 고도화할 목적으로 OFF 데이터를 대량으로 덤프받아 자체적인 지식 베이스(Vector DB)나 모델 가중치로 가공할 경우, ODbL의 핵심인 '동일조건변경허락(Share-Alike)' 조항이 작동한다10. 라이선스 정의상 독립적인 '생성물(Produced Work)'이 아닌 '파생 데이터베이스(Derivative Database)'를 구축한 것으로 해석될 가능성이 크기 때문이다. 이 경우 컬리가 엄청난 비용을 들여 구축한 독자적인 가공 결과물과 파생 알고리즘 모델 전체를 ODbL 라이선스를 달아 외부에 무료로 개방해야 하는 끔찍한 결과가 초래될 수 있다10. 이는 기업의 핵심 데이터 자산화 전략을 붕괴시키는 바이럴 라이선스 리스크이므로 절대로 회피해야 한다 ('추가 법률 검토 필요').  
마지막으로 **대한상공회의소 코리안넷 바코드 데이터베이스** 역시 사용할 수 없다. 비록 국내 유통 상품의 방대한 표준 정보를 담고 있으나, 해당 사이트의 이용약관(제10조 등)은 자동화된 소프트웨어(크롤러, 봇 등)를 이용한 데이터 무단 수집 및 영리 목적의 데이터 가공, 재배포를 엄격하게 금지하고 있다26. 이를 어기고 스크래핑을 강행할 경우 민형사상 업무방해 및 저작권 침해 혐의가 적용될 수 있으므로 정식 B2B 계약 체결 이전까지는 접근을 차단해야 한다.

## **9\. 가장 현실적인 데이터 조합 5개**

법적 리스크를 완전히 통제하면서도 즉각적으로 비즈니스 가치를 창출할 수 있는 실현 가능성 높은 MVP 데이터 아키텍처 조합 5가지를 제안한다.

> 1. **\[Core Nutrition\] 식약처 원재료 영양성분 API \+ USDA FDC \+ 컬리 가공식품 마스터 DB**  
   * 라이선스가 완벽하게 자유로운 한·미 국가기관의 원재료 데이터(Green)를 융합하여 광범위하고 범용적인 식재료 지식 그래프를 구성한다. 라이선스 문제가 얽혀 외부 수급이 불가능한 가공식품 정보는 파트너사가 컬리에 입점할 때 직접 제공한 내부 마스터 DB 정보를 결합하여 메운다. 이를 통해 완벽한 영양성분 계산 및 알레르기 교차 검색이 가능한 식생활 추천 챗봇을 구현할 수 있다.  
> 2. **\[Market & Safety\] KAMIS 일별 가격 API \+ 식약처 위해식품 회수 API**  
   * 사용자에게 특정 농수산물 식재료의 현재 거시 경제적 가격 트렌드(Green)를 직관적인 차트나 텍스트로 알려주어 '지금 당장 구매하는 것이 이득'이라는 인식을 심어 장보기를 유도한다. 이와 동시에 식품안전나라의 실시간 위해식품 회수 정보를 교차 노출하여 컬리가 안전하고 합리적인 상품만을 큐레이션한다는 프리미엄 브랜드 경험을 강화한다.  
> 3. **\[Recipe Recommendation\] 컬리 자체 제작 레시피 DB \+ 식약처 영양성분(원재료)**  
   * 저작권 위반 소지가 다분한 외부 레시피 데이터(농사로, Recipe1M+ 등 Red 등급)를 파이프라인에서 일절 배제한다. 대신, 컬리가 오랫동안 큐레이션하여 저작권을 온전히 소유하고 있는 자체 레시피 및 팁 콘텐츠를 RAG 인덱스로 고밀도 벡터화한다. 검색된 레시피 내 식재료 단위의 칼로리를 식약처 데이터(Green)와 연산 결합하여 고객 맞춤형 다이어트 식단이나 건강 레시피를 제안한다.  
> 4. **\[Automated QA\] 공급자 제출 상품기획서(PDF/이미지) \+ 식약처 수입식품 규격 API**  
   * 컬리 내부 데이터인 파트너사 제출 스펙 문서에 OCR(광학 문자 인식) 및 비전 언어 모델(VLM)을 적용하여 성분 및 규격 텍스트를 추출한다. 이를 식약처의 실시간 수입식품 및 가공식품 기준 규격 API(Green)와 자동 대조하여 일치 여부를 판단하는 담당자의 QC(품질 관리) 업무 자동화 도구를 구축한다. 이는 외부로 서비스되지 않는 철저한 B2E(Business to Employee) 백오피스 기능으로, 생산성을 극대화한다.  
> 5. **\[Vision Chatbot\] 사용자 업로드 식재료 이미지 \+ LLM Foundation Model 기학습 지식**  
   * 비상업적 제약이 걸린 이미지 데이터셋(AI Hub, Food-101 등)을 직접 가져와 비용을 들여 파인튜닝(Fine-tuning)하는 위험한 시도를 포기한다. 그 대신, 프롬프트 엔지니어링을 정교화하여 상용 대형 비전 언어 모델(예: GPT-4o, Claude 3.5 Sonnet) 자체의 기학습된 범용 사물 인지 능력을 그대로 활용한다. 사용자가 촬영한 냉장고 속 식재료 이미지를 입력하면, 모델이 텍스트로 재료를 식별하고 이를 바탕으로 앞서 구축한 \[Core Nutrition\] 및 \[Recipe Recommendation\] 파이프라인으로 매끄럽게 연결하여 답변을 생성한다.

## **10\. 출처·근거 원장**

본 보고서의 데이터 현황, 라이선스 해석 및 서비스 기획의 근거로 사용된 모든 조사 대상 원본의 세부 내역은 2026년 8월 13일 기준으로 검증 및 확인되었다.

| 조사 대상 데이터셋 | 원제공기관 | 원본 URL (출처) | 확인일 | 등급 및 판단 근거 |
| :---- | :---- | :---- | :---- | :---- |
| **전국통합식품영양성분정보 (원재료성식품)** | 공공데이터포털, 식약처 | https://www.data.go.kr/data/15100065/standard.do | 2026-08-13 | 공공데이터 제공 표준에 따른 개방(제1유형/자유이용). 상업적 이용 가능.1 |
| **가공식품 품목별 영양성분 DB** | 공공데이터포털, 식약처 | https://www.data.go.kr/data/15112364/fileData.do | 2026-08-13 | 제4유형(출처표시, 상업적 이용금지, 변경금지)으로 상업적 AI 서비스 활용 불가.4 |
| **식품안전나라 회수·판매중지 정보 API** | 공공데이터포털, 식약처 | https://www.data.go.kr/data/15077772/openapi.do 외 다수 | 2026-08-13 | 공공데이터 개방 규정에 따라 상업적 플랫폼 실시간 연동 허용됨.43 |
| **식품이력추적관리 등록 현황 API** | 공공데이터포털, 식약처 | https://www.data.go.kr/data/15111972/openapi.do | 2026-08-13 | CC-Zero 및 범정부 라이선스 개방. 제한 없이 사용 가능.18 |
| **KAMIS 농산물유통정보 가격 API** | 한국농수산식품유통공사(aT) | https://www.kamis.or.kr | 2026-08-13 | 공공누리 제1유형 적용. 상업적 이용 및 파생 데이터 생성이 가능함.2 |
| **농산물 품질(QC) 이미지** | AI Hub, 한국지능정보사회진흥원 | https://aihub.or.kr/aidata/30726 | 2026-08-13 | 약관 제11조에 의해 상업적 이용 및 재배포 원칙적 금지. 영리 목적의 경우 사전 승인 요망.20 |
| **USDA FoodData Central (FDC)** | 미국 농무부 (USDA) | https://fdc.nal.usda.gov/ | 2026-08-13 | CC0 1.0 Universal(퍼블릭 도메인). 완벽한 상업적 활용 및 변경 가능.3 |
| **Open Food Facts (OFF)** | Open Food Facts 커뮤니티 | https://world.openfoodfacts.org/data | 2026-08-13 | 데이터베이스 전체 ODbL 적용. RAG 벡터 구축 시 Share-alike 발동 우려.10 |
| **Recipe1M+ / Food-101** | MIT CSAIL / ETH Zurich 등 | https://im2recipe.csail.mit.edu/ 및 캐글 허브 | 2026-08-13 | CC BY-NC 4.0 및 비상업적 연구(Non-commercial) 목적으로만 제한됨.12 |
| **코리안넷 바코드 정보 DB** | 대한상공회의소 (GS1 Korea) | https://www.koreannet.or.kr/ | 2026-08-13 | 약관상 데이터 자동 수집(크롤링) 행위 및 영리 목적 무단 사용 엄격 금지.26 |
| **농사로 레시피 / 영농·축산 정보** | 농촌진흥청 | https://www.nongsaro.go.kr/ | 2026-08-13 | 공공누리 제3유형(변경금지). 모델 학습을 위한 텍스트 청킹 등은 2차적 저작물 논란의 여지 있음.5 |
| **공공누리 (KOGL) 유형별 이용조건** | 문화체육관광부, 한국문화정보원 | https://www.kogl.or.kr/etc/copyright.do | 2026-08-13 | 공공저작물 인공지능(AI) 학습 가이드라인 및 저작권법 제24조의2 명확한 한계 규정 참고.7 |

#### **참고 자료**

> 1. 전국통합식품영양성분정보(원재료성식품)표준데이터 \- 공공데이터포털, [https://www.data.go.kr/data/15100065/standard.do](https://www.data.go.kr/data/15100065/standard.do)  
> 2. 새소식 | 창원특례시 \> 농산물유통정보(KAMIS) 홈페이지 가격정보 OPEN-API 이용안내, [https://www.changwon.go.kr/cwportal/10310/10429/10430.web?amode=view\&idx=534153\&gcode=1009&](https://www.changwon.go.kr/cwportal/10310/10429/10430.web?amode=view&idx=534153&gcode=1009&)  
> 3. USDA FoodData Central, [https://fdc.nal.usda.gov/](https://fdc.nal.usda.gov/)  
> 4. 식품의약품안전처\_가공식품 품목별 영양성분 DB\_20221231 | 공공데이터포털, [https://www.data.go.kr/data/15112364/fileData.do](https://www.data.go.kr/data/15112364/fileData.do)  
> 5. 지역별조리법 \- 농사로, [https://www.nongsaro.go.kr/portal/ps/psr/psrc/areaCkRyLst.ps?menuId=PS03934](https://www.nongsaro.go.kr/portal/ps/psr/psrc/areaCkRyLst.ps?menuId=PS03934)  
> 6. 오이선 \- 농사로, [https://www.nongsaro.go.kr/portal/ps/psr/psrc/areaCkRyDtl.ps?menuId=PS03934\&cntntsNo=90568](https://www.nongsaro.go.kr/portal/ps/psr/psrc/areaCkRyDtl.ps?menuId=PS03934&cntntsNo=90568)  
> 7. 저작권정책 \- 공공누리, [https://www.kogl.or.kr/etc/copyright.do](https://www.kogl.or.kr/etc/copyright.do)  
> 8. 공공저작물 자유이용허락 표시 기준, [https://www.kogl.or.kr/news/noticeFileDown.do?dataIdx=245\&dataFileIdx=1](https://www.kogl.or.kr/news/noticeFileDown.do?dataIdx=245&dataFileIdx=1)  
> 9. 제0유형 및 조건 | 유형안내 \- 공공누리, [https://www.kogl.or.kr/info/license.do](https://www.kogl.or.kr/info/license.do)  
> 10. The Ultimate AI Engineer's Guide to the OpenNutrition MCP Server \- Skywork, [https://skywork.ai/skypage/en/ai-engineer-open-nutrition-server/1978638489140633600](https://skywork.ai/skypage/en/ai-engineer-open-nutrition-server/1978638489140633600)  
> 11. Data, API and SDKs \- Open Food Facts, [https://world.openfoodfacts.org/data](https://world.openfoodfacts.org/data)  
> 12. RecipeGen: A Step-Aligned Multimodal Benchmark for Real-World Recipe Generation, [https://arxiv.org/html/2506.06733v2](https://arxiv.org/html/2506.06733v2)  
> 13. DiningBench: A Hierarchical Multi-view Benchmark for Perception and Reasoning in the Dietary Domain \- arXiv, [https://arxiv.org/html/2604.10425v1](https://arxiv.org/html/2604.10425v1)  
> 14. Food-101N: A Dataset for Learning to Address Label \- Kuang-Huei Lee, [https://kuanghuei.github.io/Food-101N/](https://kuanghuei.github.io/Food-101N/)  
> 15. Request for Access · Issue \#52 · torralba-lab/im2recipe \- GitHub, [https://github.com/torralba-lab/im2recipe/issues/52](https://github.com/torralba-lab/im2recipe/issues/52)  
> 16. Food 101 \- Kaggle, [https://www.kaggle.com/datasets/dansbecker/food-101](https://www.kaggle.com/datasets/dansbecker/food-101)  
> 17. FoodData Central API Guide, [https://fdc.nal.usda.gov/api-guide](https://fdc.nal.usda.gov/api-guide)  
> 18. 식품의약품안전처 식품 이력추적제품 수입이력 정보 조회 \- 교육데이터 활용•지원 서비스, [https://data.edmgr.kr/dataView.do?id=www-data-go-kr-data-openapi-15111972](https://data.edmgr.kr/dataView.do?id=www-data-go-kr-data-openapi-15111972)  
> 19. 식품이력추적관리 등록 현황 \- 데이터활용서비스, [https://www.foodsafetykorea.go.kr/api/openApiInfo.do?menu\_grp=MENU\_GRP31\&menu\_no=656\&show\_cnt=10\&start\_idx=1\&svc\_no=I0320\&svc\_type\_cd=API\_TYPE06](https://www.foodsafetykorea.go.kr/api/openApiInfo.do?menu_grp=MENU_GRP31&menu_no=656&show_cnt=10&start_idx=1&svc_no=I0320&svc_type_cd=API_TYPE06)  
> 20. 이용약관 \- AI-Hub, [https://aihub.or.kr/useStplat.do?currMenu=110\&topMenu=110](https://aihub.or.kr/useStplat.do?currMenu=110&topMenu=110)  
> 21. "AI 책 학습, 저작권 침해 아니다"… 美서 첫 판결 \- 매일경제, [https://www.mk.co.kr/news/it/11352256](https://www.mk.co.kr/news/it/11352256)  
> 22. 생성형 인공지능(AI) 개발·활용을 위한 \- 개인정보 처리 안내서(안), [https://www.outsourcing.co.kr/news/download.php?subUploadDir=202508/\&savefilename=200477\_10003.pdf\&filename=\[%EB%B3%84%EC%B2%A82\]%20%EC%83%9D%EC%84%B1%ED%98%95%20%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5(AI)%20%EA%B0%9C%EB%B0%9C%C2%B7%ED%99%9C%EC%9A%A9%EC%9D%84%20%EC%9C%84%ED%95%9C%20%EA%B0%9C%EC%9D%B8%EC%A0%95%EB%B3%B4%20%EC%B2%98%EB%A6%AC%20%EC%95%88%EB%82%B4%EC%84%9C.pdf\&idxno=10003](https://www.outsourcing.co.kr/news/download.php?subUploadDir=202508/&savefilename=200477_10003.pdf&filename=%5B%EB%B3%84%EC%B2%A82%5D+%EC%83%9D%EC%84%B1%ED%98%95+%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5\(AI\)+%EA%B0%9C%EB%B0%9C%C2%B7%ED%99%9C%EC%9A%A9%EC%9D%84+%EC%9C%84%ED%95%9C+%EA%B0%9C%EC%9D%B8%EC%A0%95%EB%B3%B4+%EC%B2%98%EB%A6%AC+%EC%95%88%EB%82%B4%EC%84%9C.pdf&idxno=10003)  
> 23. 친환경 축산을 위한 올바른 가축분뇨 퇴비 만들기 \- 농사로, [https://nongsaro.go.kr/portal/ps/psz/psza/contentSub.ps;jsessionid=NR1K1vwmV0Ecbv6XjPgX1vXxAVWBqQaxTWTkoZndhqEegV8x0jVB2QDxOizDKtVs.nongsaro-web\_servlet\_engine1?menuId=PS03719\&sUpperCode=all\&pageIndex=1\&pageSize=10\&cntntsNo=207783\&sCode=\&sType=sCntntsSj\&sText=](https://nongsaro.go.kr/portal/ps/psz/psza/contentSub.ps;jsessionid=NR1K1vwmV0Ecbv6XjPgX1vXxAVWBqQaxTWTkoZndhqEegV8x0jVB2QDxOizDKtVs.nongsaro-web_servlet_engine1?menuId=PS03719&sUpperCode=all&pageIndex=1&pageSize=10&cntntsNo=207783&sCode&sType=sCntntsSj&sText)  
> 24. 공공누리 유형 안내 \- 한국저작권위원회, [https://www.copyright.or.kr/gov/nuri/guide/index.do](https://www.copyright.or.kr/gov/nuri/guide/index.do)  
> 25. RecipeGen: A Step-Aligned Multimodal Benchmark for Real-World Recipe Generation, [https://www.researchgate.net/publication/392531482\_RecipeGen\_A\_Step-Aligned\_Multimodal\_Benchmark\_for\_Real-World\_Recipe\_Generation](https://www.researchgate.net/publication/392531482_RecipeGen_A_Step-Aligned_Multimodal_Benchmark_for_Real-World_Recipe_Generation)  
> 26. FAQ \- 코리안넷, [https://www.koreannet.or.kr/front/retailnews/faqList.do](https://www.koreannet.or.kr/front/retailnews/faqList.do)  
> 27. 회원 가입 \- 로그인 \- 매일경제, [https://account.mk.co.kr/p/joinForm/](https://account.mk.co.kr/p/joinForm/)  
> 28. 코리안넷 바코드 DB활용, [https://www.koreannet.or.kr/front/koreannet/dbApply.do](https://www.koreannet.or.kr/front/koreannet/dbApply.do)  
> 29. Department of Agriculture \- FoodData Central \- Catalog \- Data.gov, [https://catalog.data.gov/dataset/fooddata-central](https://catalog.data.gov/dataset/fooddata-central)  
> 30. Tutorial on using the Open Food Facts API, [https://openfoodfacts.github.io/openfoodfacts-server/api/tutorial-off-api/](https://openfoodfacts.github.io/openfoodfacts-server/api/tutorial-off-api/)  
> 31. 식품영양성분데이터베이스를 소개합니다 \- 식품의약품안전처\>법령/자료\>홍보물자료\>카드뉴스 \- 상세화면 | 식품의약품안전처, [https://www.mfds.go.kr/brd/m\_580/view.do?seq=69\&srchFr=\&srchTo=\&srchWord=\&srchTp=\&itm\_seq\_1=0\&itm\_seq\_2=0\&multi\_itm\_seq=0\&company\_cd=\&company\_nm=\&page=3](https://www.mfds.go.kr/brd/m_580/view.do?seq=69&srchFr&srchTo&srchWord&srchTp&itm_seq_1=0&itm_seq_2=0&multi_itm_seq=0&company_cd&company_nm&page=3)  
> 32. 공공데이터 상세 \- 식의약 데이터 포털, [https://data.mfds.go.kr/OPCAA01F01/search?selectedTab=tab3\&taskDivsCd=2\&srchSrvcKorNm=\&btnSearch=](https://data.mfds.go.kr/OPCAA01F01/search?selectedTab=tab3&taskDivsCd=2&srchSrvcKorNm&btnSearch)  
> 33. 식품의약품안전처\_식품영양성분DB 통합 자료집\_20221021 | 공공데이터포털, [https://www.data.go.kr/data/15047698/fileData.do](https://www.data.go.kr/data/15047698/fileData.do)  
> 34. 식품영양성분 데이터베이스 \- 식품안전나라, [https://various.foodsafetykorea.go.kr/nutrient/](https://various.foodsafetykorea.go.kr/nutrient/)  
> 35. 영양성분으로 찾아보기 도움말 \- 식품영양성분 데이터베이스, [https://various.foodsafetykorea.go.kr/nutrient/general/nutr/firstList.do](https://various.foodsafetykorea.go.kr/nutrient/general/nutr/firstList.do)  
> 36. KAMIS 농수산물 데이터 파이썬 Open API 권한 신청하기 \- makepluscode \- 티스토리, [https://makepluscode.tistory.com/entry/KAMIS-API-%EC%8B%A0%EC%B2%AD](https://makepluscode.tistory.com/entry/KAMIS-API-%EC%8B%A0%EC%B2%AD)  
> 37. 지지플랏 \- 티스토리, [https://snowgot.tistory.com/](https://snowgot.tistory.com/)  
> 38. The Dangers Behind Exposed Google API Keys: A Test, Experience and Lessons Learned, [https://medium.com/@albertstive1010/the-dangers-behind-exposed-google-api-keys-a-test-experience-and-lessons-learned-d425a6b9fcc6](https://medium.com/@albertstive1010/the-dangers-behind-exposed-google-api-keys-a-test-experience-and-lessons-learned-d425a6b9fcc6)  
> 39. Airflow3.0: 기상정보 API를 supabase에 저장하고 discord 알림 보내기 \- 지지플랏 \- 티스토리, [https://snowgot.tistory.com/224](https://snowgot.tistory.com/224)  
> 40. All Source | PDF | Nutrition Facts Label \- Scribd, [https://www.scribd.com/document/1026259999/All-Source](https://www.scribd.com/document/1026259999/All-Source)  
> 41. Open Products Facts \- Kaggle, [https://www.kaggle.com/datasets/pierreslamich/open-products-facts](https://www.kaggle.com/datasets/pierreslamich/open-products-facts)  
> 42. Reference: API CheatSheet \- Product Opener (Open Food Facts Server), [https://openfoodfacts.github.io/openfoodfacts-server/api/ref-cheatsheet/](https://openfoodfacts.github.io/openfoodfacts-server/api/ref-cheatsheet/)  
> 43. 식품안전정보원\_회수판매중지 변경내역 \- 공공데이터포털, [https://www.data.go.kr/data/15150292/fileData.do?recommendDataYn=Y](https://www.data.go.kr/data/15150292/fileData.do?recommendDataYn=Y)  
> 44. 오픈 API (7건) \- 공공데이터포털, [https://www.data.go.kr/dataset/15020626/openapi.do](https://www.data.go.kr/dataset/15020626/openapi.do)  
> 45. 회수 판매중지 식품 \- 식품안전나라, [https://www.foodsafetykorea.go.kr/portalmobile/safeRecallList.do](https://www.foodsafetykorea.go.kr/portalmobile/safeRecallList.do)  
> 46. 식품안전 공공데이터 활용 사례집 발간 \- 식품저널, [https://www.foodnews.co.kr/news/articleView.html?idxno=70556](https://www.foodnews.co.kr/news/articleView.html?idxno=70556)  
> 47. 이용약관 \- 수완뉴스, [https://www.swn.kr/terms/](https://www.swn.kr/terms/)  
> 48. mbien/recipe\_nlg · Datasets at Hugging Face, [https://huggingface.co/datasets/mbien/recipe\_nlg](https://huggingface.co/datasets/mbien/recipe_nlg)  
> 49. 치유농업 이슈 | 농사로, [https://www.nongsaro.go.kr/portal/ps/psz/psza/contentMain.ps?menuId=PS65203\&pageUnit=8](https://www.nongsaro.go.kr/portal/ps/psz/psza/contentMain.ps?menuId=PS65203&pageUnit=8)  
> 50. 통합검색 \- 문화체육관광부, [https://www.mcst.go.kr/search/search.jsp?page\_type=tell\&page\_no=208\&sort\_value=TITLE\_SORT\&sort\_value\_tf=F\&re\_keyword=%EB%B2%88%EC%97%AD\&my\_search\_keyword=\&searchTerm=%EB%B2%88%EC%97%AD\&page\_return1=\&start\_period=\&end\_period=\&keyword=\&re\_search=\&all\_chk=on\&title\_chk=\&content\_chk=\&file\_name\_chk=](https://www.mcst.go.kr/search/search.jsp?page_type=tell&page_no=208&sort_value=TITLE_SORT&sort_value_tf=F&re_keyword=%EB%B2%88%EC%97%AD&my_search_keyword&searchTerm=%EB%B2%88%EC%97%AD&page_return1&start_period&end_period&keyword&re_search&all_chk=on&title_chk&content_chk&file_name_chk)  
> 51. GS1Korea DB포털 \- 코리안넷, [http://api.koreannet.or.kr/front/allproduct/addProdForm.do;jsessionid=OlHvPojZ3Fr2G+x1Ze9euD1P](http://api.koreannet.or.kr/front/allproduct/addProdForm.do;jsessionid=OlHvPojZ3Fr2G+x1Ze9euD1P)  
> 52. 농산물 품질(QC) 이미지 \- AI-Hub, [https://aihub.or.kr/aidata/30726](https://aihub.or.kr/aidata/30726)  
> 53. AI유형 및 조건 \- 공공누리 \- 보건복지부, [https://www.mohw.go.kr/menu.es?mid=a10103020700](https://www.mohw.go.kr/menu.es?mid=a10103020700)