> **출처**: 사용자가 2026-08-20 inbox에 반입한 외부 딥리서치 원문(생성 도구 미상). 원문 그대로 보존하며,
> 인용 전 개별 출처 확인이 필요하다. 후보 4개(A 페어링·B 활용·C 바스켓 완성·D 맥락 장보기) 검증 리서치 G.
> 3건 비교 종합은 [2026-08-20-post-purchase-candidates-synthesis.md](2026-08-20-post-purchase-candidates-synthesis.md) 참고.

﻿컬리 구매 후(Post-purchase) AI Assistant 신뢰성 및 데이터 실사 검증 보고서
1. Executive Summary
본 보고서는 컬리(Kurly)의 구매 이후(Post-purchase) 고객 경험 강화를 위해 제안된 네 가지 AI Assistant 서비스 후보의 기술적, 데이터적 타당성을 검증한 심층 리서치 결과이다. 이번 조사의 핵심 목표는 대형 언어 모델(LLM)의 생성 능력에 무비판적으로 의존하는 환각(Hallucination) 기반의 챗봇을 기획하는 것이 아니라, 검증 가능한 데이터와 명시적인 제약 조건을 바탕으로 신뢰할 수 있는 에이전틱 커머스(Agentic Commerce) 환경을 구축하는 데 있다. 각 서비스가 요구하는 데이터의 실존 여부, 지식재산권(IP) 확보 가능성, 그리고 장바구니 전환으로 이어지는 상용화 가능성을 실사한 결과, 우리는 다음과 같은 결론에 도달했다.
첫째, 네 후보 중 실제 데이터로 구현 가능성이 가장 높은 것은 단연코 보유 식품 기반의 장바구니 완성 서비스인 'Owned-food Basket Completion'이다. 이 서비스는 사용자의 주관적인 불만이나 모호한 상황을 추론하는 대신, 구조화된 레시피 데이터베이스의 필수 식재료 목록에서 사용자가 명시적으로 확인한 보유 재고를 차감하는 결정론적(Deterministic) 집합 연산에 기반한다. Edamam과 같은 상용 API를 통해 구조화된 영양 및 재료 데이터를 확보할 수 있으며1, 식재료를 SKU로 매핑하는 과정 역시 FoodOn과 같은 온톨로지와 컬리의 카탈로그 메타데이터를 연결하여 확정적으로 구현할 수 있다2.
둘째, 신뢰 가능한 데이터 확보가 가장 어려운 영역은 구매 상품 활용 Assistant 내의 '실패 원인 진단' 기능이다. 제품이 지나치게 달거나 고기가 질기다는 사용자의 불만에 대해, AI는 사용자의 보관 상태나 조리 과정을 알 수 없음에도 불구하고 내재된 편향에 따라 원인을 그럴듯하게 꾸며내는 환각 현상을 보일 위험이 극히 높다3. 이는 식품 안전 및 고객 신뢰와 직결되므로, 원인 진단을 철저히 배제하고 대안적 활용법을 제시하는 우회적 접근이 필수적이다.
셋째, 검색 증강 생성(RAG) 기술을 사용해야 할 이유가 가장 강한 후보는 'Pairing / Complementary Product Assistant'와 '구매 상품 활용 Assistant'이다. 이 두 서비스는 단순히 구조화된 수치를 필터링하는 것을 넘어, 컬리 MD의 큐레이션 노트, 공식 조리 가이드, 전문가가 검수한 미식 지식 등 비구조화된 텍스트 리소스에서 '왜 이 조합이 어울리는지', '어떻게 활용해야 하는지'에 대한 의미론적 근거(Semantic Evidence)를 추출하고 이를 자연어로 고객에게 설명해야 하기 때문이다5.
넷째, 자율적 에이전트(Agent)를 사용해야 할 이유가 가장 강한 후보는 'Context-aware Basket Planning'과 'Basket Completion'이다. 사용자의 "야근이 많다"는 모호한 맥락을 '15분 이내 조리 가능', '간편식'이라는 명시적 제약 조건(Constraint)으로 변환하기 위해서는 다턴(Multi-turn) 대화를 통한 의도 파악과 사용자 승인 과정이 필요하다. 또한, 도출된 부족 식재료를 장바구니에 담기 위해 최근 급부상하고 있는 Model Context Protocol (MCP)과 Agentic Commerce Protocol (ACP)을 호출하여 인간의 개입 없이 상거래 액션을 완수하는 툴 콜링(Tool Calling) 역량이 에이전트의 핵심 가치로 작용한다7.
결론적으로, 현재 팀의 PoC(Proof of Concept) 단계에서 우선적으로 구현해야 할 대상은 'Owned-food Basket Completion'을 중심에 두고, 'Context-aware Basket Planning'의 제약 조건 추출 UX를 전처리 과정으로 결합한 통합 모델이다. 이는 데이터 수집의 불확실성을 최소화하면서도 장바구니 전환이라는 커머스 플랫폼의 본원적 목표를 가장 투명하고 측정 가능한 방식으로 달성할 수 있는 아키텍처를 제공한다.
2. 서비스 정의
컬리의 비즈니스 자산과 고객 경험을 고려할 때, 제안된 네 가지 서비스는 각각 명확한 고객 문제를 타기팅해야 하며, AI의 역할과 한계를 엄격히 규정해야 한다.
A. Pairing / Complementary Product Assistant
이 서비스는 사용자가 특정 상품(예: 부라타 치즈, 트러플 오일)을 구매한 직후, 이를 최상의 상태로 즐기기 위해 필요한 보완재를 알지 못하는 정보의 비대칭성을 해결한다. 배송 완료 시점이나 구매 내역 조회 시점에 주로 발생하며, 사용자가 "이 식재료와 어울리는 조합을 추천해 줘"라고 요청하면 AI는 컬리의 MD 콘텐츠나 전문가 검수 지식에 기반하여 상위 카테고리(예: 발사믹 식초, 바질)를 도출한다. 여기서 AI가 절대 해서는 안 되는 판단은, 인터넷 상에 많이 등장한다는 이유(단순 Co-occurrence)만으로 맛의 조화를 단정하는 것이다. 특히 한국 식생활에서는 함께 자주 쓰이는 재료가 반드시 향미적으로 어울리는 것은 아니라는 연구 결과가 존재하므로, 기계적인 동시 출현 빈도 적용은 위험하다10. UX 측면에서는 곁들임 조합을 제안하고 그 근거(예: "컬리뷰/MD 추천")를 노출한 뒤, 해당 카테고리의 현재 판매 중인 베스트 SKU를 추천하여 장바구니로 연결한다. 완성된 레시피가 아닌 '식재료 대 식재료'의 크로스셀링(Cross-selling)을 유도하는 것이 핵심이다.
B. Purchased Product Utilization Assistant
이 서비스는 사용자가 구매한 상품에 대해 실망하거나 취향에 맞지 않아(예: 너무 달거나, 질기거나, 향이 강함) 상품을 방치하고 버리게 되는 페인 포인트를 해결한다. 고객이 리뷰를 작성하거나 불만을 제기하는 시점에 발동된다. 이 시스템에서 가장 엄격하게 통제되어야 할 부분은 AI의 임의적 진단이다. 고객이 "그래놀라가 너무 달다"고 했을 때, "제조 과정에서 당류가 15g 첨가되었기 때문입니다"와 같이 원인을 확정적으로 진단해서는 안 된다. AI는 조리 환경이나 개인의 미각 차이를 알 수 없으므로, 이러한 진단은 환각으로 이어질 가능성이 높기 때문이다3. 대신 AI는 불만을 수용하고 "단맛을 중화할 수 있도록 무가당 그릭 요거트와 조합해 보시는 것은 어떨까요?"라는 식으로 다른 방식의 활용법(Utilization)을 탐색하여 제안해야 한다. 이는 자연스럽게 보완재의 추가 구매로 이어지며, 방어적 고객 응대를 선제적 세일즈 기회로 전환하는 장바구니 연결 방식을 취한다.
C. Owned-food Basket Completion
사용자가 냉장고 파먹기나 특정 식사 목적(예: 주말 아침 식사 3번)을 달성하고자 할 때, 현재 가진 재료와 필요한 재료 사이의 간극을 계산하지 못해 장보기를 포기하거나 불필요한 중복 구매를 하는 문제를 해결한다. 이 서비스는 AI가 사용자의 과거 구매 이력을 보고 냉장고 상태를 임의로 추정하는 것을 전면 배제한다. 대신, 사용자가 UI를 통해 "계란과 우유가 아직 있다"고 명시적으로 확인한 상태값을 입력으로 받아들인다. AI는 주어진 식사 조건에 부합하는 레시피를 검색하고, 해당 레시피의 필수 식재료 목록에서 사용자가 보유한 식재료를 집합적 차감(Set Difference)하여 순수하게 부족한 식재료만을 산출한다. AI는 여기서 "계란이 있으니 빵이 필요할 것이다"라는 식의 모호한 상식적 추론을 하지 않으며, 오직 데이터화된 레시피에 명시된 재료만을 기반으로 결핍을 계산한다12. 도출된 부족 식재료는 컬리의 카탈로그와 맵핑되어 장바구니에 일괄 담기(Add-to-cart) 형태로 연결된다.
D. Context-aware Basket Planning
이 서비스는 "이번 주 야근이 많다", "주말에 손님이 온다"와 같은 비정형적인 생활 상황을 안고 있는 사용자가, 이를 구체적인 식단이나 장바구니 품목으로 치환하는 데 겪는 심각한 인지적 부하(Cognitive load)를 해결한다. 사용자가 상황을 입력하면, AI는 즉각적으로 특정 메뉴(예: "야근이니 닭가슴살을 사세요")를 직접 추천하는 오만을 범해서는 안 된다. 상황과 음식 사이에는 객관적인 정답이 존재하지 않기 때문이다11. 대신 AI는 에이전트로서 대화를 통해 모호한 맥락을 명시적 제약 조건으로 변환한다. "야근이 많으시다면 조리 시간이 15분 이내인 간편식 위주로 구성해 드릴까요?"라는 사용자 확인(Human-in-the-loop) 과정을 거쳐, 승인된 조건(조리시간 < 15m, 난이도=하)을 레시피 검색의 쿼리로 사용한다. 확정된 다수의 레시피는 다시 Basket Completion 서비스와 연동되어 중복이 제거된 최적화된 장바구니로 연결된다.
3. 서비스별 End-to-End Flow
각 서비스는 데이터 파이프라인과 에이전트의 개입 시점을 명확히 분리하여 설계되어야 한다.
Pairing Assistant의 워크플로우는 사용자의 특정 SKU 지정에서 출발한다. 사용자가 페어링을 요청하면, 에이전트는 해당 SKU를 내부 카탈로그에서 Canonical Ingredient ID(예: 컬리 부라타 125g -> BURRATA_CHEESE)로 변환한다. 이후 지식 그래프나 컬리 MD의 큐레이션 텍스트가 담긴 Vector DB에 대한 검색(Retrieval)을 수행하여 어울리는 식재료 카테고리를 도출한다. AI는 이 카테고리에 속하는 재고가 있는 SKU를 검색하고, "MD 컬리뷰에 따르면 토마토와 함께 드시면 좋습니다"라는 명확한 출처 기반의 근거를 표시하며 장바구니에 담을 수 있도록 유도한다.
Utilization Assistant는 사용자의 상태 입력(불만 접수)에서 시작된다. 에이전트는 사용자의 발화를 분석하여 문제의 본질(예: 질감, 염도, 당도)을 파악하되, 원인을 진단하는 판단을 강제로 차단하도록 프롬프트가 설계된다5. 이후 공식 조리 가이드나 대체 활용 레시피가 저장된 문서 기반에서 해결책을 Retrieval 한다. 검색된 결과를 바탕으로 제품을 구제할 수 있는 보완재를 도출하고, 이를 컬리 상품 검색과 연동하여 대안적 활용법을 제시함과 동시에 관련 상품을 장바구니로 연결한다.
Basket Completion Flow는 명시적 상태 확인을 전제로 한다. 사용자가 UI를 통해 보유 재고를 확정하고 특정 식사 목적을 입력하면, 에이전트는 Edamam과 같은 구조화된 레시피 DB에서 식사 조건에 맞는 레시피를 Retrieval 한다1. 이후 치밀한 집합 연산이 이루어진다. 레시피가 요구하는 전체 재료 리스트에서 사용자가 보유한 재료를 차감하여 결핍 목록을 만들고, 이 결핍 목록의 각 엔티티를 정규화하여 컬리의 판매 중인 SKU와 매핑한다. 모든 부족분이 계산되면 Agentic Commerce Protocol (ACP)을 통해 장바구니에 일괄 추가하는 액션이 수행된다8.
Context-aware Shopping Flow는 가장 긴 다턴 대화형 궤적을 그린다. 사용자가 생활 상황을 자연어로 입력하면, 에이전트는 LLM의 추론 능력을 활용하여 이 상황에 부합할 가능성이 높은 식사 조건(Constraint 후보)을 생성한다. AI는 이를 확정하지 않고 사용자에게 질문하여 상태를 확인받는다. 사용자가 조건을 승인하면, 이 확정된 조건(예: 글루텐 프리, 20분 이내)은 지식 그래프나 구조화된 레시피 DB의 하드 필터(Hard Filter)로 작동하여 Retrieval을 수행한다11. 검색된 레시피 목록이 확정되면 이후의 과정은 Basket Completion Flow와 동일하게 전개되어 최종 장바구니를 구성한다.
4. 데이터 요구사항
에이전틱 RAG 시스템이 환각 없이 동작하기 위해서는 신뢰성(Reliability)의 층위를 4단계로 나누고 각 단계에 맞는 서로 다른 성격의 데이터가 실시간으로 조달되어야 한다. 이를 혼합할 경우 치명적인 논리적 오류가 발생한다.
Layer 1: 사용자 사실 (User Facts) 영역은 신뢰도가 가장 높은 층위다. 사용자가 직접 구매한 SKU 영수증 내역, 인터페이스를 통해 "아직 있음"이라고 명시적으로 확인한 상품 상태, 사용자가 직접 설정한 알레르기 정보나 선호 조리 시간이 여기에 해당한다. 이 데이터는 반드시 구조화된 RDBMS 형태로 관리되어야 하며, AI는 이 값을 변경하거나 무시해서는 안 되는 절대적 제약 조건(Source of Truth)으로 삼아야 한다.
Layer 2: 공식 및 구조화된 사실 (Official/Structured Facts) 영역은 제품의 원재료, 식약처나 제조사가 제공하는 공식 영양성분, 중량 및 용량, 그리고 상용 API를 통해 제공되는 레시피의 필수 식재료 목록 및 1인분 조리 시간 등을 포함한다. 이 영역은 확률적 언어 모델이 아닌 결정론적 검색(예: SPARQL, Cypher 쿼리 또는 SQL)을 통해 접근해야 한다14. 예를 들어, 글루텐 프리 여부는 LLM이 텍스트 문맥으로 판단할 것이 아니라 구조화된 메타데이터의 Boolean 값을 신뢰해야 한다.
Layer 3: 관찰된 집단 패턴 (Observed Patterns) 영역은 수많은 소비자들의 리뷰에서 추출한 활용 패턴, 장바구니 동시 구매(Co-purchase) 데이터, 대규모 레시피 텍스트 내 식재료 동시 출현 빈도(Co-occurrence) 등을 의미한다. 이는 특정 조합이 대중적이라는 '경향성'을 보여줄 뿐, 영양학적이나 미식적으로 완벽한 조화(객관적 사실)를 의미하지는 않는다. 따라서 이 데이터는 추천의 랭킹(Ranking)을 조정하거나 후보군을 좁히는 용도로만 사용되어야 하며, 절대적 사실인 양 고객에게 제시되어서는 안 된다.
Layer 4: AI 추론 (AI Inference) 영역은 사용자의 모호한 상황("피곤하다", "다이어트 중이다")을 특정 식사 속성으로 연결하는 메타적 지식이다. 이는 LLM이 사전 학습한 지식에 의존하게 되는데, 편향과 환각의 위험이 가장 높은 계층이다. 따라서 이 층위에서 도출된 결론은 반드시 Layer 1(사용자 확인) 단계로 피드백되어 고객의 승인을 받는 검증 루프(Human-in-the-loop)를 거쳐야만 실제 추천 로직에 투입될 수 있다11.
5. 실제 데이터소스 전수 조사
본 리서치는 각 서비스 모델을 실제 코드 레벨에서 작동시키기 위해 필요한 국내외 핵심 데이터 소스의 규모, 구조화 정도, 접근성 및 라이선스를 전수 조사하였다.
5.1 공공 및 국내 데이터
식약처에서 운영하는 식품안전나라 API 및 농촌진흥청 국가표준식품성분표는 국내 유통 식품의 표준 영양 성분과 가공식품 품목별 데이터를 제공하는 가장 권위 있는 출처이다15. REST API 형식으로 고도로 구조화되어 있어 Layer 2(공식 Fact) 데이터로 활용하기에 완벽하다. 그러나 제공되는 조리법이나 레시피 데이터는 전통적인 한식 메뉴 위주로 편중되어 있어, 간편식이나 서양식 퓨전 요리가 활발히 거래되는 컬리의 커머스 맥락 전체를 커버하기에는 다양성이 현저히 부족하다.
5.2 글로벌 상용 레시피 API
Edamam Recipe Search API는 230만 개 이상의 웹 레시피를 의미론적(Semantic)으로 구조화하여 제공하는 엔터프라이즈급 API이다1. 최대 장점은 단순 텍스트가 아니라 재료의 명칭, 용량, 칼로리, 40여 개의 다이어트 및 알레르기 제약 조건(Vegan, Keto 등)이 모두 독립된 필드로 구조화되어 있다는 점이다1. Basket Completion 서비스(후보 C) 구현을 위한 수학적 차감 연산에 완벽하게 부합한다. 다만 월 9달러의 하위 플랜에서는 레시피 조리 과정 원문이 아닌 출처 URL만 제공하며, 앱 내에서 조리 과정을 직접 렌더링하려면 월 399달러의 Enterprise Plus 라이선스가 필요하다는 제약이 있다1.
Spoonacular API 역시 38만 개 이상의 레시피와 특화된 식재료 대체(Substitution), 페어링 추천 기능을 제공하여 주목받는 상용 솔루션이다17. 그러나 사용량에 따라 토큰(포인트)이 차감되는 종량제 구조를 채택하고 있어, B2C 커머스 플랫폼처럼 트래픽 변동성이 크고 동시다발적인 검색이 일어나는 환경에서는 인프라 비용을 예측하기 어렵다는 치명적인 상용화(Production) 단점이 존재한다17.
5.3 학술 데이터 및 온톨로지
Recipe1M+는 MIT 등에서 구축한 100만 개 이상의 레시피 및 이미지 멀티모달 데이터셋으로, 딥러닝 기반 이미지-레시피 매핑 연구에 널리 쓰인다5. 제료와 조리법이 훌륭하게 JSON 구조화되어 있으나, CC BY-NC-ND 4.0 라이선스가 적용되어 있어 기업의 상업적 커머스 엔진에 통합하는 것은 불가능하며 순수 연구 및 PoC 용도로만 제한된다20.
IIIT Delhi에서 구축한 RecipeDB, FlavorDB, FlavorGraph는 맛을 결정하는 화학적 화합물(Flavor compound)을 분자 단위로 분석하여 식재료 간의 네트워크 그래프를 구축한 방대한 학술 자원이다22. 2.5만 개의 향미 분자와 900여 개의 자연 식재료를 매핑하고 있어 페어링 추천(후보 A)에 강력한 영감을 준다. 그러나 역시 CC BY-NC-SA 3.0(비상업적 이용) 라이선스 문제와 더불어, 인도 및 서구권 식단에 치중되어 있어 한국 음식 페어링에는 데이터적 왜곡이 발생할 수 있다22.
식품 엔티티 링킹을 위한 FoodOn(Food Ontology)은 식품의 생산, 가공, 성분 등을 포괄적으로 분류하는 글로벌 표준 온톨로지이다2. 오픈소스로 제공되어 상업적 이용이 자유로우며, 파편화된 컬리의 SKU 명칭(예: '친환경 대추방울토마토 500g')을 정규화된 엔티티('TOMATO')로 매핑하는 Knowledge Graph 구축의 중추 역할을 수행할 수 있다2.
6. 데이터 품질·라이선스 비교
위 조사 내용을 바탕으로 각 데이터의 규모, 구조화 수준, 한국 시장 적용성, 라이선스를 평가한 결과는 다음과 같다.
필요한 판단 영역
	실제 후보 데이터
	규모
	구조화 정도
	한국 적용성
	권리 (PoC / Prod)
	신뢰도 / 최종 판정
	영양 및 표준 명칭
	식품안전나라 API
	중
	상 (API 기반)
	최상 (국내 표준)
	공공데이터 (Both O)
	팩트 검증용 (Green)
	대규모 레시피 기반
	Recipe1M+ 데이터셋
	최상
	상 (JSON)
	하 (영문, 서구권)
	CC BY-NC-ND (PoC O / Prod X)
	학습 및 분석용 (Yellow)
	화학적 맛의 페어링
	FlavorDB / FlavorGraph
	상
	최상 (그래프)
	하 (서구/인도향)
	CC BY-NC-SA (PoC O / Prod X)
	참고 및 R&D용 (Yellow)
	레시피-재료 차감 연산
	Edamam API
	최상
	최상 (단위/제약)
	중상 (영문 쿼리 번역 필요)
	엔터프라이즈 플랜 (Both O)
	장바구니 완성용 (Green)
	대체 식재료 및 기능성
	Spoonacular API
	상
	상 (기능 단위 API)
	중상 (영문 위주)
	종량제 과금 (PoC O / Prod ∆)
	기능 검증용 (Yellow)
	SKU 엔티티 매핑
	FoodOn (Ontology)
	상
	최상 (계층 구조)
	중 (한국어 매핑 필요)
	오픈소스 (Both O)
	카탈로그 표준화 (Green)
	이 표에서 명백히 드러나듯, 상용화를 목표로 할 때 학술 목적으로 개방된 Recipe1M+나 FlavorGraph를 실제 엔진의 코어 DB로 사용하는 것은 라이선스 침해 리스크가 크다. 반면 Edamam 엔터프라이즈 라이선스나 FoodOn 기반의 사내 지식 그래프 구축은 법적 리스크가 없는 가장 유효한 아키텍처 경로이다.
7. 실제 서비스 레퍼런스 심층 분석
단순한 챗봇을 넘어 실제 커머스와 연동된 에이전틱 리테일 환경의 레퍼런스를 분석함으로써, 컬리 기획에 필요한 통찰을 도출했다.
1. Instacart "Ask Instacart"
[cite: 27, 28, 29]
이 서비스는 ChatGPT 플러그인 아키텍처를 도입하여 사용자의 자연어 질문("글루텐 프리 간식 추천해줘")을 장바구니 담기(Recipe-to-Cart)로 직결시키는 대표적 사례다. 사용자의 모호한 검색 의도를 RAG와 Tool Calling을 통해 정밀한 상품 필터링으로 변환한다. 이 사례는 인지적 마찰을 없애주면 어떻게 고객 탐색 비용이 낮아지는지를 증명하지만, 장바구니 구성이 알고리즘에 전적으로 위임될 때 소비자가 느끼는 신뢰도 저하 문제 역시 안고 있다28.
2. CartConnect
[cite: 12]
레시피 콘텐츠 내 식재료를 실시간 소매업체의 재고와 매핑하는 B2B 솔루션이다. 이들의 핵심 성과는 레시피 주문 시 객단가(AOV)가 4% 상승하고 소비자의 60%가 주 1회 이상 레시피 기능을 사용한다는 데이터에 있다. 여기서 주목해야 할 가장 중요한 교훈은, 장바구니 전환 과정에서 정밀한 단위 환산(Portion scaling)과 포장 단위 최적화(Pack-size optimization)가 사용자 경험과 이탈률을 결정짓는 핵심이라는 점이다.
3. Northfork
[cite: 30, 31]
Walmart 등 대형 유통사와 연동하여 레시피 식재료를 실시간 재고 기반 SKU로 변환한다. Northfork의 구조는 장바구니 전환 시 특정 상품이 품절(Out-of-stock)일 경우, 이를 지능형 대체재(Substitution)로 교체하는 룰 베이스 엔진이 얼마나 중요한지를 시사한다. 컬리 역시 새벽배송의 특성상 실시간 품절 처리가 매우 중요하므로 이 접근법의 벤치마킹이 필수적이다.
4. Whisk (현재 Samsung Food)
[cite: 32]
영국의 Tesco 및 Sainsbury's 등과 연동되어 레시피를 쇼핑 카트로 변환해 주는 플랫폼이다. 단순 '토마토'라는 일반 명사를 'Tesco Finest 토마토'라는 구체적인 SKU로 똑똑하게 연결하는 인텔리전트 바스켓 기능을 갖추고 있어32, Basket Completion 모델 설계 시 Entity-to-SKU 맵핑의 좋은 교보재가 된다.
5. DietQA / CARE Framework
[cite: 5, 11]
의료 및 영양 정보 도메인에서 LLM의 환각을 통제하기 위해 구축된 최신 학술 시스템이다. Knowledge Graph(KG)와 규칙 기반 필터링(Rule engine)을 결합한 Agentic Critic을 도입하여, LLM이 단독으로 추론할 때 발생할 수 있는 식단 제약 위반을 차단한다. 그 결과, 안전한 식단 제약 충족률(CS-Rate, Constraint Satisfaction Rate)을 98.5%까지 끌어올렸다11. 이는 건강과 알레르기 등 민감한 제약이 포함되는 식품 추천 시스템에서 반드시 채택해야 할 검증 아키텍처이다.
8. Context → Recipe 데이터 심층 분석
가장 논쟁적인 서비스인 '생활 맥락 기반 장보기(후보 D)'의 타당성을 입증하기 위해, 우리는 "상황과 음식 사이의 근거"를 다룬 데이터를 집중 분석했다.
결론부터 말해, "야근 -> 닭가슴살"이나 "손님 방문 -> 갈비찜"과 같은 맥락과 특정 메뉴를 1:1로 직접 연결하는 객관적인 Ground Truth 데이터셋은 지구상에 존재하지 않는다. 연구자들이 임의로 생성한 Situational Food Recommendation 데이터나 소셜 미디어 태그 기반의 노이즈가 낀 데이터가 존재할 뿐이다. 이러한 훈련 데이터를 바탕으로 LLM에게 "야근할 때 먹을 음식을 추천해 줘"라고 요청하면, 모델은 내재된 편향이나 스테레오타입에 따라 그럴듯한 환각(Hallucination)을 생성할 위험이 매우 높다3. 식품 추천에서 이러한 임의적 단정은 심각한 신뢰도 하락을 초래한다.
따라서 아키텍처는 Context(상황) -> Constraint(제약 조건) -> Recipe(레시피)라는 2단계 구조로 엄격히 재설계되어야만 한다13. 데이터의 부재 문제를 UX(사용자 경험) 설계로 돌파하는 것이다.
1. 사용자가 "야근이 많다"고 발화하면, LLM은 메뉴를 뱉는 것이 아니라 상황에 내포된 의도를 분석하여 조리시간 < 15분, 난이도 = 최하, 조리 도구 = 전자레인지 등의 잠재적 제약 조건(Slot) 후보를 추출한다.
2. 이후 에이전트는 "바쁘실 텐데 15분 내외로 간단히 조리할 수 있는 메뉴 위주로 볼까요?"라고 질문하여 사용자의 승인을 얻어낸다. 이 확인 과정(Human-in-the-loop)을 거치는 순간, 모호했던 AI의 추론(Layer 4)은 가장 신뢰도 높은 사용자 사실(Layer 1)로 격상된다.
3. 승인된 제약 조건은 벡터 공간의 모호한 검색이 아니라, Edamam이나 구축된 레시피 데이터베이스의 정형 메타데이터(조리시간, 난이도 등)를 대상 필드로 하는 강력한 RDBMS 쿼리 조건으로 작동한다1.
CAREBench-150과 같은 최신 퍼지(Fuzzy) 의도 처리 연구에서도 입증되었듯, 모호한 맥락을 명시적 제약 조건으로 치환하는 구조적 전환만이 시스템의 제약 충족률(CS-Rate)을 99% 수준으로 유지하면서 설명 가능성을 극대화하는 유일한 해법이다11.
9. 신뢰성 Architecture
앞서 분석한 데이터의 특성을 바탕으로, AI의 추천이 어떤 출처에서 기원했는지 투명하게 추적할 수 있는 4단계 증거 기반(Provenance-aware) 아키텍처를 제안한다.
1. State Manager (사용자 팩트 관리): 구매 이력을 바탕으로 팝업된 UI에서 사용자가 직접 "아직 보유 중", "모두 소비함"으로 체크한 식품 상태만을 시스템 메모리(Session state)에 JSON 형태로 확정 저장한다. 이는 환각이 개입할 수 없는 절대적 진실(Ground Truth)로 기능한다.
2. Constraint Extractor (제약 조건 변환기): 대화형 에이전트가 사용자의 발화에서 알레르기 정보, 예산, 조리 시간 등의 요구 사항을 추출한다. 추출된 값은 텍스트 생성을 위한 컨텍스트가 아니라, 백엔드 데이터베이스 검색을 제어하는 확고한 하드 필터(Hard Filter) 조건식으로 변환된다5.
3. Knowledge Engine (FoodKG & Vector Store 기반 하이브리드 검색):
   * 공식 조리 가이드 및 컬리 MD 노트: 텍스트로 구성된 비정형 데이터는 의미론적 검색을 위해 Chunking되어 Qdrant와 같은 Vector DB에 적재된다 (Vector RAG)33.
   * 페어링 지식 및 레시피 구성: 식재료 간의 위계와 레시피 포함 관계는 Food Ontology(FoodOn) 기반의 지식 그래프(Knowledge Graph)에 저장되어 SPARQL이나 Cypher 쿼리를 통해 명확한 관계성을 도출한다 (Graph RAG)2.
4. Explanation Generator (근거 렌더링 엔진): 최종 추천 결과를 UI에 반환할 때, 시스템은 출처를 강제로 태깅한다. 예컨대 "이 조합은 MD 컬리뷰의 추천에 기반했습니다", "선택하신 '15분 조리' 조건에 부합하는 레시피입니다"와 같이 각 클레임(Claim)의 근거(Provenance)를 사용자에게 가시적으로 노출하여 추천의 신뢰도를 완성한다.
특히 주의해야 할 신뢰성 반론: 페어링 추천의 화학적 근거의 함정 2011년 Ahn et al.이 Nature Scientific Reports에 발표한 'Flavor network and the principles of food pairing' 연구에 따르면, 북미 등 서구권 요리는 향미 화합물(Flavor compound)을 널리 공유하는 식재료를 조합하는 이른바 '푸드 페어링 가설'을 잘 따르지만, 동아시아(한국 포함) 요리는 오히려 향미를 공유하는 식재료의 동시 사용을 강하게 회피(Avoid)하는 뚜렷한 대조적 경향을 보인다10. 따라서, 해외의 FlavorDB나 분자 단위 데이터를 기반으로 "화학적으로 맛이 잘 어울린다"고 추천하는 로직을 한국 커머스인 컬리에 그대로 적용하는 것은 치명적인 오류를 낳는다. 페어링의 근거는 화학 데이터가 아니라, 오직 한국 소비자의 기호가 반영된 컬리 MD의 큐레이션 데이터(Layer 2)나 실제 사용자들의 장바구니 동시 구매(Co-purchase) 패턴(Layer 3)에 두어야만 신뢰성을 담보할 수 있다.
10. RAG / Tool / Agent Architecture
본 시스템은 단순한 질의응답을 수행하는 RAG 구조를 초월하여, 사용자 의도를 다루고 실제 상거래 시스템과 연동되는 다중 에이전트 시스템(Multi-Agent System)으로 설계되어야 한다. 이 과정에서 최근 도입되고 있는 Model Context Protocol (MCP)과 Agentic Commerce Protocol (ACP)의 개념적 차용이 필수적이다7. MCP는 에이전트가 외부 카탈로그나 지식 데이터베이스(툴)에 접근하는 표준 통로 역할을 하며, ACP는 사용자, 에이전트, 결제/장바구니 시스템 간의 거래 액션을 처리하는 명세 역할을 한다8.
이러한 프로토콜 기반 위에서 에이전트가 사용할 구체적인 기능(Tool) 모듈은 다음과 같이 정의된다.
* get_owned_items(user_id): 구매 이력 기반 UI를 통해 사용자가 명시적으로 확인한 보유 식재료 리스트를 컬리 세션 DB에서 조회하여 반환한다.
* extract_constraints(user_query): LLM 프롬프트를 통해 사용자의 자연어 발화에서 식이 제한, 알레르기, 선호 조리시간 등을 구조화된 JSON 객체로 파싱한다.
* search_recipes_by_constraints(constraints): 추출된 제약 조건을 인자로 삼아 Edamam API 또는 자체 구축된 레시피 Knowledge Graph에 결정론적 쿼리를 날려 적합한 레시피 후보를 가져온다5.
* search_md_pairing_guidance(canonical_ingredient_id): 특정 식재료 ID에 대해 컬리 MD 텍스트와 상품 상세 설명을 Vector DB에서 RAG 방식으로 검색하여 페어링 추천 근거를 확보한다.
* calculate_missing_ingredients(recipe_ingredients, owned_items): 선택된 레시피의 요구 식재료 배열에서 사용자의 보유 식재료 배열을 차감하는 집합 연산(Set Difference)을 수학적으로 수행한다. 이 때 상이한 용량 단위(g, oz, 개)를 통일하는 정규화 로직이 내부적으로 실행된다.
* map_ingredient_to_sku(ingredient_entity): FoodOn 기반 식품 분류 체계를 바탕으로, 누락된 일반 식재료 엔티티(예: '계란')를 현재 컬리 물류센터에 재고가 존재하는 최적의 판매용 SKU 리스트(예: '컬리 무항생제 대란 20구')로 매핑한다2.
* add_to_cart(sku_ids): 최종적으로 산출된 SKU 리스트를 사용자가 승인하면, 에이전트가 ACP(Agentic Commerce Protocol) 스펙을 따르는 내부 API를 호출하여 장바구니에 아이템들을 일괄 추가하는 부작용(Side-effect) 액션을 수행한다8.
실행 흐름: 사용자의 발화가 접수되면, 의도를 분류하는 최상위 Router Agent가 요청의 성격을 판별(A: 페어링, B: 활용, C: 결핍 계산, D: 상황 추론)한다. 이후 상황에 맞는 하위 Tool들을 순차적으로 호출(Tool Calling)하여 데이터를 수집하고, LLM은 이 데이터를 컨텍스트로 삼아 최종적인 자연어 설명과 함께 장바구니 액션 페이로드를 클라이언트(웹/앱)로 반환한다.
11. PoC 구현안
국비교육 포트폴리오 목적의 비상업 PoC를 성공적으로 완수하고 실제 서비스 적용 가능성을 증명하기 위한 구체적인 구현안은 다음과 같다.
* 타깃 카테고리: 식재료 조합이 명확하고 객단가 상승 폭이 큰 '정육(Meat)' 및 '브런치/샐러드(Brunch/Salad)' 2개 카테고리로 범위를 좁힌다.
* 활용 데이터 셋:
   * 레시피 구조화 데이터: Edamam Recipe Search API (Developer 플랜, 월 1만 건 호출 무료)를 연동하여 재료명, 용량, 영양 성분이 분리된 고품질 JSON 데이터를 실시간으로 확보한다1.
   * 페어링/조리 가이드 데이터: 가상의 컬리 MD 노트 및 식품안전나라의 공식 조리 가이드 텍스트를 수집하여 활용한다15.
* Ingredient Mapping 방식:
   * Edamam에서 반환하는 영문 식재료명을 DeepL API를 통해 국문으로 번역한 뒤, 사전 구축해 둔 500개 규모의 가상 컬리 SKU 카탈로그(JSON)와 비교한다. 단순 텍스트 매칭이 아닌 Embedding 모델 기반 코사인 유사도 검색과 Rule-based 로직(카테고리 필터)을 결합하여 매핑 정확도를 높인다.
* Vector DB (Qdrant/Milvus) Schema:
   * id (고유 식별자), content (텍스트 청크), metadata (sku_id, category, source_type: md_note / official_guide / recipe_review). 메타데이터 필터링을 통해 검색 범위 초점을 명확히 한다.
* 평가 데이터셋 및 성공 기준:
   * 수학적 무결성: Basket Completion 기능 수행 시, 보유 식재료 차감(Set difference) 연산이 100% 정확하게 수행되는지 검증.
   * 제약 충족률 (CS-Rate, Constraint Satisfaction Rate): 사용자가 배제한 알레르기 유발 물질이나 거부 식재료가 최종 추천 결과와 장바구니에 포함되지 않는 비율이 98% 이상을 달성해야 한다11.
   * 데모 시나리오: 에이전트가 장바구니 API(Mock 서버)를 성공적으로 호출하여 SKU가 담기는 최종 트랜잭션을 영상으로 기록하여 포트폴리오 성과물로 삼는다.
12. 최종 비교표 및 평가
앞서 설정한 14가지 평가 기준(고객 문제 명확성, 전환 자연스러움 등)을 5점 척도로 종합 평가하여 각 서비스 후보의 타당성을 비교했다.


평가 항목
	A. Pairing
	B. Utilization
	C. Basket Completion
	D. Context-aware
	핵심 가치 (고객 문제)
	4. 활용도 증대
	4. 버림 방지, 불만 해소
	5. 냉장고 파먹기, 식단 완성
	4. 장보기 인지 부하 감소
	데이터 확보 가능성
	3. 한국형 페어링 데이터 부족10
	2. 불만 원인 진단 데이터 부재
	5. 상용 구조화 API 완비
[cite: 1]
	4. 제약 조건 변환 시 가능
	신뢰성 (환각 통제)
	3. 주관적 미식 영역 개입
	1. 진단 시 환각 위험 극대4
	5. 철저한 수학적 집합 연산
	4. 사용자 승인(Human-in-the-loop) 시
	RAG 필요성
	5. MD 노트/가이드 검색
	5. 대안 활용법 텍스트 검색
	2. 룰과 구조화 DB 중심
	2. 정형 데이터 필터 중심
	Agent 필요성
	2. 단순 검색/추천으로 대체 가능
	2. 단순 검색/추천으로 대체 가능
	5. 상태 유지, 연산, 매핑, 액션
	5. 의도 추출, 다턴 대화, 액션
	Cart 전환 매끄러움
	4. 보완재 크로스셀링
	3. 불만 상황에서의 전환 부담
	5. 목적 지향형 일괄 담기
[cite: 12]
	4. 레시피 확정 후 일괄 담기
	PoC 구현 가능성
	3. 추천 논리 입증 난해
	2. 실패 진단 제외 조건부 가능
	5. 로직 및 성과 측정 명확
	4. 시나리오 구현 용이
	최종 판정
	보조 기능
	조건부 추천 (진단 기능 배제)
	적극 추천
	적극 추천
	13. 특히 검증해야 할 반론 검토
기획에 대해 제기될 수 있는 날카로운 반론들에 대해 실사 데이터를 바탕으로 다음과 같이 논증한다.
* 반론 A: 페어링은 그냥 레시피 추천의 다른 이름 아닌가?
   * 검증 결과: 명확히 다르다. 레시피 추천은 완성된 하나의 식사를 위한 'Recipe-to-Cart' 과정인 반면, 페어링은 주연 상품(예: 스테이크)을 돋보이게 하기 위해 조연 상품(예: 와인, 가니시)을 탐색하는 'Product-to-Basket' 관점이다. 특정 상품의 미식적 가치를 극대화하기 위해 카탈로그 내 연관 상품을 탐색하는 로직은 일반 레시피 추천 검색 엔진과는 구조적으로 구분되어야 한다.
* 반론 B: 구매 실패 해결(활용 Assistant)은 결국 AI가 음식 상식을 지어내는 것 아닌가?
   * 검증 결과: 타당한 지적이다. AI가 고객의 가정 내 보관 상태나 온도, 조리 시간을 모르는 상태에서 "그래놀라가 눅눅해진 원인"을 진단하려 들면, 내재된 편향에 의존해 100% 환각(Hallucination)을 지어내게 된다3. 따라서 진단 기능은 프롬프트 레벨에서 철저히 차단하고, 문제를 회피하면서 "눅눅함을 살릴 수 있는 오븐 가열법이나 팬케이크 반죽 활용법" 등 데이터에 기반한 대안 탐색 기능으로만 서비스를 제한해야 한다.
* 반론 C: Basket Completion도 결국 레시피 서비스일 뿐 아닌가?
   * 검증 결과: 틀렸다. 일반 레시피 서비스는 사용자가 이미 집에 소유한 재료까지 모두 장바구니에 담아버려 중복 구매와 음식 쓰레기를 유발하는 치명적인 마찰(Friction)을 겪는다. Basket Completion의 본질적 가치는 순수한 수학적 집합 연산(레시피 요구 재료 - 사용자 확인 보유 재료 = 결핍 식재료)을 통해 이 마찰을 제거하고, 장바구니 전환율(Cart Conversion)을 비약적으로 상승시키는 커머스 엔진이라는 점에 있다30.
* 반론 D: “야근”, “손님 방문” 같은 상황과 음식 사이에는 객관적인 정답이 없지 않은가?
   * 검증 결과: 매우 정확한 지적이다. 객관적인 정답 데이터(Ground Truth)는 없으며, AI가 직접 메뉴를 매핑하는 것은 위험하다. 이 때문에 시스템은 상황을 직접 요리로 연결하는 대신, 상황을 조리 시간, 인분 수, 난이도라는 객관적인 제약 조건(Constraint) 변수로 해체하고 이를 사용자와 다턴 대화로 확인하는 과정(Human-in-the-loop)을 거치도록 재설계되었다. 이 구조를 통해서만 주관성을 배제하고 신뢰성을 담보할 수 있다11.
* 반론 E: 결국 LLM이 상식적으로 알고 있는 것을 말하는 것뿐이라면 RAG가 왜 필요한가?
   * 검증 결과: LLM의 정적 파라미터 메모리는 컬리의 실시간 재고(품절 상태), 변동하는 가격, 오늘 등록된 MD의 큐레이션, 정확한 식약처의 알레르기 성분 데이터를 결코 알 수 없다. 고객의 건강 제약 조건을 99% 수준으로 충족시키고(CS-Rate 달성)5, 거짓 없는 상품 추천을 수행하려면 지식 그래프나 외부 Vector DB를 실시간으로 참조하는 RAG가 절대적으로 필요하다.
* 반론 F: recipe DB만 있으면 일반 검색/필터로 가능한데 Agentic RAG까지 필요한가?
   * 검증 결과: 일반 검색 환경에서는 사용자가 직접 드롭다운 메뉴를 클릭해 "조리시간 15분 이하", "계란 제외" 필터를 일일이 설정해야 하는 인지적 수고로움이 발생한다. Agent의 본질은 사용자의 자연어 텍스트에서 이러한 제약 조건을 자율적으로 추출하고, 다중 API(레시피 조회 -> 재료 차감 -> 재고 확인 -> 장바구니 추가)를 연쇄적으로 호출(Tool Calling)하여 목표를 완수해 내는 데 있다. 탐색 비용을 극단적으로 낮추는 에이전트의 역할이 커머스 전환의 핵심이다8.
최종 질문에 대한 완성 및 결론
조사 원칙과 방대한 데이터 검증을 바탕으로, 처음에 제시된 가장 중요한 네 가지 질문에 대해 다음과 같이 완성된 답을 제출한다.
페어링 Assistant는 (컬리 MD 큐레이션 콘텐츠 및 실관측된 장바구니 동시 구매 빈도) 데이터를 근거로 (해당 식재료 카테고리의 미식적 곁들임 적합성)을 판단하고, (지식 그래프 온톨로지 기반의 카탈로그 엔티티 링킹 검색)을 통해 장바구니로 연결할 때 가장 신뢰성이 높다.
구매 상품 활용 Assistant는 (공식 조리 가이드와 전문가 검수 레시피 기반의 대안 조리법 제시)까지는 근거 기반으로 가능하지만, (사용자 불만족의 근본적인 환경적 원인이나 취식 방식의 오류)을 AI가 임의로 판단해서는 안 된다.
Basket Completion은 (구조화된 API가 제공하는 레시피 필수 재료 데이터와 사용자가 명시적 UI를 통해 확정한 보유 재고)를 기준으로 부족한 상품을 계산할 때 신뢰할 수 있으며, 단순히 (사용자의 구매 주기 이력을 바탕으로 냉장고 내 현재 재고 수량을) LLM이 추론하는 방식은 피해야 한다.
생활 맥락 기반 장보기는 “상황→음식”을 직접 생성하는 서비스가 아니라, (상황 발화에서 추출된 조리 시간, 난이도, 인원 등 객관적 제약 조건 후보)을 사용자와 대화로 확인한 뒤 (해당 제약 조건을 구조화된 데이터 필터로 적용하여 레시피)를 엄격히 검색하고 장바구니를 구성하는 서비스로 설계하는 것이 타당하다.
최종 판정 결론
이 네 후보 중 현재 컬리 구매 후 Agentic RAG 서비스의 핵심 기능으로 가장 적합한 것은 "보유 식품 기반 Basket Completion(후보 C)"을 중심에 두고 "맥락 기반 제약 조건 추출(후보 D)"을 전처리 UX로 결합한 파이프라인이다.
그 이유는 다음과 같다. 첫째, 데이터 신뢰성 관점에서 Edamam과 같은 상용 API가 제공하는 구조화된 데이터를 기반으로 명확한 수학적 차감 연산(Set Difference)을 수행하므로 환각 통제가 완벽히 가능하다1. 둘째, 고객 가치 관점에서 모호한 맥락을 명시적 제약 조건으로 변환하고 부족한 식재료만을 찾아주는 에이전틱 로직이 고객의 인지 부하와 쇼핑 마찰을 획기적으로 줄여준다11. 셋째, PoC 구현 및 확장성 관점에서 장바구니 일괄 추가라는 명확한 부작용(Side-effect) 액션을 Agentic Commerce Protocol (ACP)을 통해 증명할 수 있어8, 기술 검증 성공률과 장바구니 전환율 상승이라는 커머스 본연의 목표를 가장 즉각적이고 투명하게 달성할 수 있기 때문이다. 반면 페어링(A)과 활용(B) 어시스턴트는 데이터 편향과 진단 환각의 리스크를 안고 있어, 시스템 안정화 이후에 도입하는 보조 기능으로 배치하는 것이 합리적이다.
참고 자료
1. A Recipe API with 2 Mllion Recipes - Recipe Search API - Edamam, https://developer.edamam.com/edamam-recipe-api
2. 14th International Food Data Conference - FAO Knowledge Repository, https://openknowledge.fao.org/server/api/core/bitstreams/ec030bba-5c73-4840-afe7-dac53ad7acd8/content
3. DietGlance: Dietary Monitoring and Personalized Analysis at a Glance with Knowledge-Empowered AI Assistant - arXiv, https://arxiv.org/html/2502.01317v4
4. Introducing the Swiss Food Knowledge Graph: AI for Context-Aware Nutrition Recommendation - arXiv, https://arxiv.org/html/2507.10156v1
5. DietQA: A Comprehensive Framework for Personalized Multi-Diet Recipe Retrieval Using Knowledge Graphs, Retrieval-Augmented Generation, and Large Language Models - MDPI, https://www.mdpi.com/2073-431X/14/10/412
6. FoodKG: A Semantics-Driven Knowledge Graph for Food Recommendation - ResearchGate, https://www.researchgate.net/publication/336599164_FoodKG_A_Semantics-Driven_Knowledge_Graph_for_Food_Recommendation
7. The Agentic Commerce Protocol Stack: UCP, ACP, AP2, MCP, A2A Explained - Hexagon, https://joinhexagon.com/blogs/the-agentic-commerce-protocol-stack-ucp-acp-ap2-mcp-a2a-expl-mmi9c03u-hb1k
8. How the Agentic Commerce Protocol (ACP) Works - Lucidworks, https://lucidworks.com/blog/how-the-agentic-commerce-protocol-works-from-query-to-transaction
9. Agentic Commerce Protocol (ACP) Explained (What to Know) - BigCommerce, https://www.bigcommerce.com/blog/agentic-commerce-protocol/
10. (PDF) Flavor network and the principles of food pairing - ResearchGate, https://www.researchgate.net/publication/51959358_Flavor_network_and_the_principles_of_food_pairing
11. Nutrient-Aware Personalized Meal Recommendation Using Structured Food Knowledge and Constraint Verification - MDPI, https://www.mdpi.com/2304-8158/15/10/1647
12. CartConnect · Own the answer to “what's for dinner?”, https://cartconnect.store/
13. (PDF) Constraint-Based Recommender Systems - ResearchGate, https://www.researchgate.net/publication/275152218_Constraint-Based_Recommender_Systems
14. KG4ESG: The ESG Knowledge Graph Atlas - Preprints.org, https://www.preprints.org/manuscript/202602.1970
15. 공공데이타(OPEN API) | 영양정보 공유·활용하기 |K-FIND 식품영양성분 데이터베이스, https://various.foodsafetykorea.go.kr/nutrient/industry/openApi/info.do
16. Edamam - Food Database API, Nutrition API and Recipe API, https://www.edamam.com/
17. Top 7 Recipe APIs in 2026 (Compared) | YMove, https://ymove.app/recipe-api/top-recipe-apis
18. Amended spoonacular OpenAPI definition to pass validation - GitHub Gist, https://gist.github.com/MikeRalphson/122b301f66b092e1951518034d955bfb
19. Everything robots need to know about cooking actions: creating actionable knowledge graphs to support robotic meal preparation - PMC, https://pmc.ncbi.nlm.nih.gov/articles/PMC12605030/
20. DiningBench: A Hierarchical Multi-view Benchmark for Perception and Reasoning in the Dietary Domain - arXiv, https://arxiv.org/html/2604.10425v1
21. January Food Benchmark (JFB): A Public Benchmark Dataset and Evaluation Suite for Multimodal Food Analysis - arXiv, https://arxiv.org/html/2508.09966v1
22. RecipeDB - cosylab@iiitd - IIIT-Delhi, https://cosylab.iiitd.edu.in/recipedb/FAQ
23. (PDF) FlavorGraph: a large-scale food-chemical graph for generating food representations and recommending food pairings - ResearchGate, https://www.researchgate.net/publication/348462472_FlavorGraph_a_large-scale_food-chemical_graph_for_generating_food_representations_and_recommending_food_pairings
24. RecipeDB: a resource for exploring recipes - ResearchGate, https://www.researchgate.net/publication/347066216_RecipeDB_a_resource_for_exploring_recipes
25. Open Sustainable Technology, https://opensustain.tech/
26. NutriLink: An Ontology for Linking Digital Receipts to Food Nutrition Information and Dietary Recommendations - Semantic Web Journal, https://www.semantic-web-journal.net/system/files/swj3700.pdf
27. From Interface to Behavior: The New UX Engineering | Towards AI, https://towardsai.com/p/machine-learning/from-interface-to-behavior-the-new-ux-engineering
28. AI in eCommerce: How Artificial Intelligence Is Transforming Online Shopping - CS-Cart, https://www.cs-cart.com/blog/ai-in-ecommerce/
29. Custom ChatGPT AI That Thinks Local and Scales Global - Ptolemay, https://www.ptolemay.com/post/global-brands-local-voices-in-apps-breaking-cultural-barriers-with-custom-chatgpt
30. Technologies - Agentic Commerce Index, https://agenticindex.lovable.app/technologies
31. Sweden Demo Day 2017 | PDF | Enterprise Resource Planning - Scribd, https://www.scribd.com/document/366816765/Sweden-Demo-Day-2017
32. 15 Best Family Management Tools in the UK: 2026 Ranked Guide - MomPlans, https://www.momplans.co.uk/blog/family-management-tools-uk
33. RAG Architecture: The Full Pipeline and Where It Fails - AakashX, https://www.aakashx.com/blog/rag-architecture-pipeline-failure-modes/
34. Semantic Reasoning in Medicine: The Role of Knowledge Graphs Across Five Key Domains, https://arxiv.org/html/2606.15155v1
35. Flavor network and the principles of food pairing - PubMed, https://pubmed.ncbi.nlm.nih.gov/22355711/
36. Ingredient-flavor network - Wikipedia, https://en.wikipedia.org/wiki/Ingredient-flavor_network
37. Farmtopia Reusable Software Components - guidelines, https://farmtopia.eu/wp-content/uploads/2024/10/Farmtopia-Reusable-Software-Components-guidelines.pdf
38. Simple illustration of TransD. | Download Scientific Diagram - ResearchGate, https://www.researchgate.net/figure/Simple-illustration-of-TransD_fig3_370940455