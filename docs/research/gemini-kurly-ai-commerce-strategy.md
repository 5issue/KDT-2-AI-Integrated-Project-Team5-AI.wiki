# **컬리(Kurly) 차세대 AI 커머스 전략: 에이전틱 커머스와 대화형 쇼핑 사례 심층 분석 보고서**

## **1\. Executive Summary**

현재 글로벌 AI 커머스 시장은 단순한 자연어 챗봇(Conversational Commerce)의 단계를 넘어, 인공지능이 고객의 의도를 스스로 추론하고 외부 시스템 도구를 호출하여 직접 행동을 수행하는 에이전틱 커머스(Agentic Commerce)로 급격히 진화하고 있다. 본 연구는 컬리(Kurly)가 이미 보유하고 있는 고유 자산인 MD 큐레이션 역량, 물류 인프라, 추천 인텔리전스를 기반으로 고객 행동을 유도하고 구매 이후의 리텐션 루프(Retention Loop)를 강력하게 구축할 수 있는 전략적 레퍼런스를 심층 분석했다.  
현재 글로벌 AI 커머스에서 챗봇의 진화 방향은 단순한 언어 모델 래퍼(Wrapper)에서 벗어나 행동 주체인 에이전트(Agent)로 나아가는 중이다. 초기의 챗봇들은 사용자 질문에 그럴듯한 텍스트를 생성하는 데 집중했으나, 이는 필연적으로 환각(Hallucination) 현상과 실제 실행 능력의 부재라는 한계에 부딪혔다1. 이에 최상위 리테일 기업들은 모델 컨텍스트 프로토콜(MCP, Model Context Protocol), 범용 커머스 프로토콜(UCP, Universal Commerce Protocol), 에이전틱 커머스 프로토콜(ACP, Agentic Commerce Protocol)과 같은 표준화된 통신 규격을 도입하고 있다2. 이를 통해 AI는 단순한 대화 파트너가 아니라 장바구니 생성, 결제, 실시간 재고 확인 등의 행동(Tool Calling)을 안전하게 수행하는 시스템의 오케스트레이터로 변모하고 있다.  
식품(Grocery) 도메인에서 AI가 실제로 해결하고 있는 핵심 문제는 '단일 상품 탐색'이 아닌 '장바구니 구성(Basket Formation)'의 인지적 부담을 낮추는 것이다. 범용 커머스와 달리 식품 쇼핑은 한 끼 식사나 특정 이벤트를 위해 상호 연관된 다수의 식재료를 동시에 구매해야 하는 특성이 있다. 아마존(Amazon), 인스타카트(Instacart), 월마트(Walmart) 등 선도 기업들은 자연어 검색을 바탕으로 상호배제 및 전체포괄(MECE) 원칙에 부합하는 장바구니를 일괄 구성하는 에이전트를 도입하여 전환율과 객단가(AOV)를 동시에 끌어올리고 있다6.  
또한, 구매 이후 경험(Post-purchase)을 다음 구매로 연결하는 폐쇄형 루프(Closed loop) 사례들이 실재하며, 이들은 새로운 리텐션의 동력으로 작용하고 있다. 식품은 구매로 여정이 끝나는 것이 아니라 보관, 조리, 남은 재료 활용, 폐기, 재구매로 이어지는 긴 사이클을 갖는다. 과거에는 이러한 관리를 위해 사용자가 직접 냉장고 재고를 입력해야 하는 높은 마찰(Friction)이 존재했다. 그러나 노스포크(Northfork)나 삼성푸드(Samsung Food) 같은 레퍼런스들은 사용자의 과거 구매 이력과 장바구니 데이터를 결합하여 '카트 투 레시피(Cart-to-Recipe)' 혹은 '스마트 자동 보충(Smart Replenishment)'과 같이 사용자 입력이 필요 없는 선제적(Proactive) 제안 모델을 성공적으로 구축했다9.  
반면, 리뷰 요약, 단순 상품 비교, 텍스트 기반의 범용 레시피 생성 등은 이미 경쟁이 치열한 위생 요인(Hygiene Factor)으로 전락했다. 오픈소스 대형 언어 모델(LLM)의 발전으로 인해 거대 플랫폼뿐만 아니라 중소형 이커머스 업체들도 이러한 기능들을 쉽게 구현할 수 있게 되었으며, 이는 더 이상 장기적인 차별화 요소로 작용하지 않는다12.  
이러한 상황에서 여전히 비어 있는 차별화 영역(White Space)은 고객의 '잠재적 선호도(Latent Preference)'를 기억하고 이를 교차 세션(Cross-session)에 걸쳐 맥락에 맞게 적용하는 기술이다13. 고객이 명시적으로 조건을 입력하지 않더라도 과거 이력을 추론하여 특정 알레르기가 있는지, 저염식을 선호하는지 등의 이유(Reasoning)를 파악하고, 이를 향후 장바구니 구성에 자동으로 반영하는 개인화 도구 호출(Personalized Tool Calling) 역량이 새로운 경쟁 우위로 부상하고 있다.

## **2\. 컬리 전략 전제 검증**

조사를 본격적으로 전개하기에 앞서, 공개된 자료와 기술 동향을 바탕으로 컬리의 현재 과제와 보유 자산에 대한 전략적 전제를 네 가지 층위(\[확인된 사실\], \[합리적 추론\], \[연구자 제안\], \[공개자료 미확인\])로 나누어 재검증했다.

### **2.1. 컬리의 현재 과제에 대한 가설 검증**

백엔드 AI 역량을 고객이 체감하는 AI 경험으로 전환해야 한다는 가설은 \[합리적 추론\]에 해당한다. 컬리는 이미 'Semantic ID' 모델을 자체 구축하여, 숫자로 이루어진 식별자를 통해 복잡한 상품 체계를 하나의 언어처럼 다루고 있다14. 이는 신규 상품이 등록되더라도 텍스트 정보만으로 즉시 추천 시스템의 언어로 변환되어 후보군에 포함될 수 있음을 의미한다. 본 조사를 통해 에이전틱 커머스의 가장 큰 병목 현상이 상품 메타데이터의 구조화와 기계 해독성(Machine Readability) 확보에 있다는 점이 확인되었다15. 따라서 컬리는 이미 구축된 Semantic ID 자산을 활용할 경우, 타 이커머스 대비 현저히 낮은 비용과 짧은 지연 시간(Latency)으로 고도화된 고객 대면 AI 경험을 구현할 수 있을 것으로 추론된다.  
범용 쇼핑 AI 기능이 빠르게 위생 요인(Hygiene Factor)이 되고 있다는 가설은 \[확인된 사실\]이다. 월마트의 Sparky 어시스턴트나 아마존의 Rufus는 이미 수억 명의 활성 사용자를 대상으로 자연어 기반의 상품 탐색과 리뷰 요약 기능을 기본적으로 제공하고 있다2. 2026년 시점에서 AI 기반의 검색 보완 및 단순 추천은 고객이 이커머스 플랫폼에 기대하는 최소한의 기초 요건이 되었으며, 이를 단순히 복제하는 것만으로는 락인(Lock-in) 효과를 창출할 수 없다18.  
구매 이후 경험까지 연결할 필요성에 대한 가설 역시 \[확인된 사실\]이다. 온라인 식품 판매 채널들의 성패는 반복 구매 리텐션에 달려 있다. 영국의 오카도(Ocado)나 유럽 내 다수 리테일러들은 스마트 자동 보충 시스템을 도입하여 재고 소진 시점을 예측하고 구매를 유도하며, 카트 기반 레시피 제안(Cart-to-Recipe)을 통해 잔여 식재료의 소비를 장려하는 방식으로 폐쇄형 루프를 완성하고 있다10. 사용자 입력 부담이 큰 수동 팬트리(Pantry) 관리 앱들은 시장에서 도태된 반면, 구매 데이터 백엔드와 연동된 선제적 제안 모델들은 괄목할 만한 성과를 보이고 있다.

### **2.2. 컬리 보유 자산의 AI 결합 가치 검증**

컬리의 강력한 'Product / MD Intelligence'가 핵심 차별화 자산이 될 것이라는 가설은 \[합리적 추론\]이다. 아마존은 기존 키워드 기반의 A9 알고리즘 한계를 극복하기 위해 COSMO(Common Sense Knowledge Generation)라는 상식 기반 지식 그래프를 도입했다17. COSMO는 고객의 행동과 의도를 '상품-기능-상황'의 3원칙(Knowledge Triples)으로 연결한다. 컬리의 MD가 직접 작성하고 관리하는 상품의 원산지, 식감, 큐레이션 기준, 생산자 스토리 등의 상세 정보는 이 COSMO가 방대한 연산과 인간의 개입(Human-in-the-loop)을 통해 힘겹게 구축하려는 지식 그래프의 구조화된 데이터와 완벽히 일치한다. 따라서 컬리는 MD 노트 자체가 강력한 AI Grounding(근거 기반 생성)의 원천이 될 수 있다.  
컬리의 'Customer / Behavioral Intelligence' 활용 가설은 최근 학계와 산업계에서 부상하는 잠재 선호도(Latent Preference) 연구와 맥을 같이하므로 \[연구자 제안\] 영역에서 높은 타당성을 지닌다. PRefine과 같은 최신 연구 방법론은 에이전트가 단일 세션이 아닌 교차 세션에 걸친 사용자의 반복적 행동을 분석하여, 표면적인 선택이 아닌 그 기저에 깔린 이유(Budget, Dietary restrictions 등)를 추출해 내는 것을 증명했다13. 컬리의 풍부한 고객 구매 순서, 검색 이력, 함께 구매한 상품 데이터는 이러한 초개인화된 도구 호출(Personalized Tool Calling)을 학습시키는 최적의 토양이다.  
'Existing Recommendation Intelligence'를 LLM이 완전히 대체하는 것이 아니라 역할을 분담해야 한다는 접근은 \[확인된 사실\]이다. 효율적인 도구 사용 LLM 에이전트 연구에 따르면, LLM이 모든 추천을 직접 수행하는 것은 비용과 컨텍스트 창 크기(Context Window) 측면에서 매우 비효율적이다23. 성공적인 기업들은 LLM을 사용자의 모호한 의도를 구조화된 파라미터로 번역하는 의도 파악 계층으로 사용하고, 실제 상품 검색과 개인화 추천은 기존의 추천 모델 API(예: Collaborative Filtering, BERT 기반 모델)를 호출하여 반환받는 하이브리드 형태를 채택하고 있다24.  
'Fulfillment / Inventory Intelligence' 연동은 성공적인 식품 AI의 필수 불가결한 요소임이 \[확인된 사실\]로 드러났다. 식품 커머스에서는 AI가 제안한 레시피나 장바구니 구성이 현실의 픽업(Picking) 및 배송 과정에서 품절로 이어질 경우 고객 신뢰가 치명적으로 훼손된다. 오카도는 OSP(Ocado Smart Platform)를 통해 머신러닝 모델이 실시간 가용성을 업데이트하여 품절 상품에 대한 완벽한 대체재를 제안하도록 설계했다25. 컬리의 샛별배송 및 실시간 재고 관리 역량은 AI의 제안이 허구(Hallucination)에 머물지 않고 100% 실행 가능한 '행동'으로 완결되게 하는 중추적 자산이다.  
마지막으로 'Food-specific Trust' 측면에서 안전 및 통제 장치의 중요성은 \[확인된 사실\]이다. 생성형 AI 에이전트들이 외부 시스템과 연결되면서 'Tool Poisoning' 등 모델 컨텍스트 프로토콜(MCP) 취약점을 노린 공격과 예상치 못한 환각 오류가 다수 보고되었다27. 프리미엄 브랜드 이미지를 지닌 컬리는 무분별한 텍스트 생성을 차단하고, 결정론적(Deterministic) 룰 엔진과 결합된 안전한 샌드박스 환경 내에서만 식품의 영양, 알레르기, 소비기한 정보를 제공해야 한다1.

## **3\. Reference Landscape**

글로벌 식품 및 일반 커머스 분야에서 에이전틱 커머스와 사용자 여정을 재설계한 주요 15개 서비스에 대한 스캐닝 결과는 아래 표와 같다.

| 회사 (서비스) | 산업/도메인 | 주요 문제 해결 | 핵심 AI 경험 / UX 형태 | 타겟 Journey | 상태 | 컬리 관련성 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **Instacart** (Ask Instacart) | Grocery | 복잡한 조건의 상품 탐색 및 장바구니 일괄 담기의 어려움 | 자연어 쿼리 분석, 보완재 및 대체재 인라인 카루셀 추천 | Phase B, D | 정식 운영 | Direct Benchmark |
| **Amazon** (Rufus & COSMO) | General | 기존 키워드 검색의 한계 및 구매 결정 과정에서의 피로도 | 상식 지식 그래프 기반의 의도 추론, 멀티턴 쇼핑 어드바이저 | Phase B, C, E | 정식 운영 | Direct Benchmark |
| **Walmart** (Sparky/Wallaby) | General / Grocery | 다품목 쇼핑 시 상품 간 중복 및 예산 관리의 어려움 | 에이전틱 쇼핑(UCP 연동), 이벤트 기반 MECE 장바구니 일괄 구성 | Phase A, D, E | 정식 운영 | Pattern Benchmark |
| **Northfork** | Grocery / Food | 레시피 발견과 실제 식재료 구매 사이의 극심한 마찰 및 이탈 | Recipe-to-Cart, 자연어 레시피를 실시간 재고 기반 SKU로 매칭 | Phase D, E, F | 정식 운영 | Direct Benchmark |
| **Ocado** | Grocery | 반복 소비되는 생필품의 재고 고갈 방치 및 구매 피로 | 수요 예측 기반 스마트 자동 보충, 품절 예측 및 대체재 자동 교체 | Phase E, G | 정식 운영 | Direct Benchmark |
| **Samsung Food** (Whisk) | Food / Recipe | 남은 식재료 방치 및 쇼핑 리스트 관리의 인지적 부담 | 비전 AI 기반 가상 팬트리 파악 및 유통사 장바구니 통합 연동 | Phase F, G, D | 정식 운영 | Pattern Benchmark |
| **Zalando** (AI Assistant) | Fashion | TPO, 날씨, 장소 등 다중 제약 조건에 부합하는 상품 탐색 불가 | 대화형 큐레이션을 통한 복합 조건(Constraint) 동시 이해 및 제안 | Phase A, B, C | 정식 운영 | Pattern Benchmark |
| **Shopify** (Sidekick & MCP) | B2B Commerce | 방대한 상거래 데이터 기반 의사결정 및 도구 실행의 복잡성 | Storefront MCP를 통한 결정론적 데이터 접근 및 안전한 행동 실행 | 전반 | 정식 운영 | Pattern Benchmark |
| **DoorDash** (Food Discovery) | Food Delivery | "오늘 무엇을 먹을까?"에 대한 막연함과 수동적 탐색 | ChatGPT SDK 연동을 통한 대화형 음식 발견 및 즉각적인 주문 연동 | Phase A, B, E | 정식 운영 | Hygiene Factor |
| **Klarna** (AI Assistant) | FinTech / CS | 높은 고객 서비스(CS) 인건비 및 장시간의 대기 문제 | AI 에이전트를 통한 고객 응대 자동화 및 무인 환불/조회 처리 | Phase F (CS) | 정식 운영 | Low Relevance |
| **Hungryroot** | Meal Kit | 매주 반복되는 식단 구성 및 장보기의 인지적 노동 | 개인 선호도 기반 예측 식단 장바구니 자동 빌더 및 유연한 수정 | Phase D, E, G | 정식 운영 | Pattern Benchmark |
| **Target** | General / Grocery | 수요 예측 실패로 인한 폐기율 증가 및 재고 불균형 | AI 및 예측 분석을 활용한 마이크로 풀필먼트 최적화 | Phase E, G | 정식 운영 | Hygiene Factor |
| **Sephora** | Beauty / Retail | 오프라인의 뷰티 어드바이저 경험을 디지털로 이전하는 문제 | 챗봇 기반 가상 체험(Virtual Try-on) 및 실시간 오프라인 재고 연동 | Phase B, C, E | 정식 운영 | Hygiene Factor |
| **IKEA** | Furniture | 복잡한 가구 조립 및 반품 정책에 대한 고객 문의 폭증 | 룰 엔진과 LLM이 결합된 서비스 챗봇으로 단순 문의 대기 시간 단축 | Phase C, F | 정식 운영 | Low Relevance |
| **H\&M** | Fashion | 급변하는 패션 트렌드 대응 실패 및 과다 재고 보유 | 텍스트 분석을 통한 트렌드 파악 및 수요 예측 기반 챗봇 서비스 | Phase B, C | 정식 운영 | Low Relevance |

*(※ Journey 구분: Phase A. Need Formation, Phase B. Discovery, Phase C. Evaluation, Phase D. Basket Formation, Phase E. Purchase, Phase F. Post-purchase, Phase G. Replenishment)*

## **4\. 핵심 Benchmark 6\~8개 Deep Dive**

컬리의 고유 자산과 가장 강력한 시너지를 낼 수 있는 8개의 핵심 벤치마크를 심층 분석한다. 본 분석은 문제 정의부터 시스템 아키텍처, 성과 및 컬리를 위한 시사점 순으로 전개된다.

### **4.1. Instacart "Ask Instacart" & LLM-enhanced Search**

인스타카트는 광범위한 의도를 지닌 쿼리(예: "단백질")가 입력되었을 때, 고객이 실제로 원하는 상품(예: 단백질 보충제인지 단백질이 풍부한 식재료인지)을 찾기 위해 검색을 수차례 반복해야 하는 문제를 안고 있었다24. 이를 해결하기 위해 단순한 챗봇을 넘어 검색 결과 페이지 자체를 하이브리드 UI로 재설계했다.  
사용자가 일상어로 질문을 던지면, AI는 텍스트로 된 답변뿐만 아니라 해당 목적에 부합하는 '대체재' 및 '보완재' 리스트를 카루셀(Carousel) 형태로 즉시 렌더링한다6. 이 과정에서 사용자는 클릭 한 번에 제안된 다수의 품목을 장바구니에 일괄 추가할 수 있다. 이 시스템의 핵심은 LLM을 실시간 텍스트 생성에만 의존하지 않는다는 점이다. 인스타카트는 쿼리 이해(QU, Query Understanding) 어노테이션 모델을 통해 브랜드, 제품 콘셉트, 속성 등을 식별하고, 특정 쿼리에서 가장 전환율이 높았던 과거 데이터를 LLM의 컨텍스트로 제공하여 문제를 개방형 생성에서 정보에 입각한 선택(Informed Selection)으로 제한했다6.  
안전성 측면에서 LLM이 지닌 일반적인 세계 지식과 특정 도메인 내의 쇼핑 패턴 간의 괴리를 줄이기 위해 오프라인 배치 아키텍처를 도입했다. 자주 등장하는 검색어(Head/Torso queries)에 대한 결과는 미리 배치로 연산하여 키-값 저장소(Key-value store)에 캐싱해 둠으로써 지연 시간을 극복하고 환각의 여지를 차단했다6. 그 결과, 참여도가 높은 쇼핑객을 대상으로 전환율이 10\~30% 상승했고, 객단가는 5\~20% 향상되는 등 실질적인 매출 기여를 입증했다8.  
컬리에게 이 사례는 검색과 탐색 과정에서 LLM을 어떻게 비용 효율적으로 사용할 것인지에 대한 해답을 제시한다. 모든 사용자의 세션마다 LLM을 실시간으로 호출하는 대신, 인스타카트처럼 오프라인 배치 아키텍처를 적극 활용하여 컬리의 상품 지식을 캐싱하고 검색 알고리즘과 결합하는 접근이 요구된다.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 5 | 5 | 5 | 4 | 5 | 3 | 5 | 4 |

### **4.2. Amazon Rufus & COSMO Knowledge Graph**

아마존은 전통적인 A9 검색 알고리즘 하에서 고객이 "임산부를 위한 신발"이나 "잘 녹지 않는 저당 유아용 간식"과 같은 구체적인 맥락을 입력할 경우, 상품 상세 페이지에 해당 키워드가 존재하지 않으면 적합한 상품을 노출하지 못하는 구조적 한계를 인식했다17.  
이를 해결하기 위해 아마존은 2025년 기준 누적 사용자 3억 명을 돌파한 생성형 AI 쇼핑 어시스턴트 'Rufus'를 전면에 내세웠다17. Rufus는 앱 하단에 상시 노출되는 하이브리드 인터페이스를 통해 사용자와 멀티턴(Multi-turn) 대화를 수행하며, 30일 및 90일 단위의 가격 추이를 분석하고 과거 장바구니 내역을 바탕으로 한 재주문을 실행한다32. 이 압도적 성능의 배경에는 COSMO(Common Sense Knowledge Generation)라는 상식 기반 지식 그래프가 존재한다. COSMO는 대규모 언어 모델을 활용하여 고객의 행동(예: 임산부)과 상품의 속성(예: 미끄럼 방지) 사이의 관계(Relation)를 지식 3원칙(Knowledge Triples)으로 구조화한다17.  
다만, 개발 초기에는 결정론적 검증 레이어의 부재로 인해 폭발물 제조법을 안내하는 등의 보안 취약점(Tool Poisoning 및 Contextual Bypass)을 노출하기도 했다1. 이러한 오류를 잡기 위해 아마존은 GraphRAG를 적용하여, AI가 확인된 지식 그래프 내에서만 주장을 펼치도록 통제를 강화하고 있다1. 그 결과 Rufus와 상호작용한 사용자는 일반 검색 대비 전환율이 60% 향상되었으며, 연간 약 120억 달러의 추가 매출을 발생시키는 것으로 분석되었다17.  
이 사례는 컬리의 MD 노트와 큐레이션 역량이 AI 시대에 어떤 역할을 해야 하는지 시사한다. 컬리 MD가 세심하게 작성한 상품의 맛, 용도, 페어링 정보 등은 COSMO가 막대한 자본을 들여 추론해 내는 '상식 지식 그래프'의 정수에 해당한다. 컬리는 이러한 텍스트 데이터를 AI가 이해할 수 있는 관계형 데이터로 구조화(Generative Engine Optimization)함으로써, 맥락 기반 추천의 품질을 획기적으로 끌어올릴 수 있다16.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 5 | 5 | 3 | 4 | 5 | 4 | 3 | 3 |

### **4.3. Walmart Sparky (GenAI Event Planning) & UCP**

월마트 고객들은 발렌타인데이나 유아 샤워 파티 등 이벤트를 위한 쇼핑을 할 때, 초콜릿, 카드, 파티 용품 등을 일일이 개별 검색하여 장바구니에 담아야 하는 극심한 시간 소모와 인지적 피로를 경험하고 있었다7.  
이러한 문제를 타개하기 위해 도입된 Sparky(또는 GenAI Search)는 사용자가 "예산 5만 원으로 유아 샤워 파티를 기획해 줘"라고 입력하면, AI가 상호배제 및 전체포괄(MECE) 원칙에 따라 중복되지 않는 상품 카테고리를 기획하여 일괄적으로 장바구니에 담아주는 에이전트 역할을 수행한다7. 월마트는 자체 개발한 소매 특화 대규모 언어 모델인 Wallaby를 활용하여 예산 할당이라는 다단계 제약 조건(Constraint)을 해결하며, 외부 AI 에이전트와의 호환성을 위해 유니버설 커머스 프로토콜(UCP)을 선도적으로 채택했다4.  
시스템은 월마트의 내부망 API 및 실시간 재고 데이터와 직접 연동되어 있어 환각 없는 결정론적 노출을 보장한다2. 성과 면에서 AI 이벤트 기획 어시스턴트는 고객의 쇼핑 계획 시간을 평균 4.2시간 단축시켰고, 설정된 예산 내에서 최적의 상품 조합을 제시함으로써 고객 만족도와 전환율을 크게 개선했다7.  
컬리에게 이 벤치마크는 단품 검색과 추천을 넘어선 '장바구니 완성(Basket Completion)'의 중요성을 일깨운다. 고객이 주말 캠핑용 식재료나 다이어트 식단을 고민할 때, 컬리의 AI는 "스테이크 고기는 담으셨으니, 어울리는 가니쉬와 와인을 포함해 10만 원 예산에 맞춰 장바구니 초안을 작성해 드릴까요?"와 같이 목적 기반의 완성형 장바구니를 제공하는 코파일럿(Copilot)으로 작동해야 한다.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 4 | 4 | 5 | 3 | 5 | 2 | 4 | 4 |

### **4.4. Northfork (Recipe-to-Cart Platform)**

식품 소비자는 외부 블로그나 소셜 미디어 등에서 매력적인 레시피를 발견하여 요리에 대한 영감을 얻더라도, 이를 실제 이커머스에서 하나하나 검색하여 장바구니에 담는 과정의 마찰이 너무 커서 구매를 포기하는 경우가 빈번하다10.  
스웨덴 기반의 스타트업 노스포크(Northfork)는 외부 미디어 채널이나 인플루언서의 콘텐츠 내에 'One-Click-to-Cart' 기능이 내장된 위젯을 제공함으로써 이 단절을 해결했다34. 소비자가 버튼을 클릭하면, AI 매칭 엔진이 레시피 상의 자연어 재료(예: "다진 양파 한 컵")를 월마트나 세인즈버리(Sainsbury's) 같은 파트너 유통사의 실시간 재고가 있는 구체적인 SKU 단위 상품으로 정밀하게 번역 및 맵핑한다34.  
이 과정에서 생성형 AI는 레시피 자체를 텍스트로 지어내는 것이 아니라, 이미 검증된 레시피의 텍스트를 구조화된 카탈로그 데이터로 치환하는 제한적인 영역에서만 작동하므로 환각의 위험이 거의 없다. 이러한 접근은 영감의 순간을 마찰 없는 즉각적인 결제로 연결시켜 전환율과 객단가를 대폭 증가시켰다10.  
컬리는 자체적인 레시피 큐레이션 및 에피큐어 매거진 콘텐츠를 다수 보유하고 있다. 컬리는 고객이 별도의 검색창이나 챗봇을 열게 만들 것이 아니라, 콘텐츠 페이지 자체에 내장형(Embedded) AI를 배치하여 읽고 있는 레시피의 식재료를 사용자의 선호 브랜드(예: 유기농 선호)에 맞추어 단 한 번의 클릭으로 장바구니에 렌더링하는 전략을 우선적으로 취해야 한다.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 5 | 5 | 5 | 4 | 5 | 4 | 4 | 5 |

### **4.5. Ocado (Auto-replenishment & Smart Fulfillment)**

일반 소비자는 우유, 계란, 화장지와 같은 필수 생필품이 언제 소진될지 정확히 예측하기 어렵기 때문에 구매 시기를 놓치거나 반대로 불필요한 재고를 쌓아두어 식품이 상하게 만드는 문제를 겪는다26.  
영국의 온라인 전용 슈퍼마켓 오카도는 이러한 문제를 근본적으로 해결하기 위해 '스마트 자동 보충(Smart Auto-replenishment)' 시스템을 구축했다. AI는 사용자의 과거 구매 주기, 가구의 크기, 상품별 평균 소비 속도를 분석하여 매주 사용자가 앱을 열 때마다 '이번 주 필수 쇼핑 리스트'를 선제적으로 제안한다26. 사용자는 백지상태에서 쇼핑을 시작하는 것이 아니라, 추천된 리스트에서 불필요한 품목을 제거하거나 일부를 추가하는 행동만으로 장보기를 마칠 수 있다.  
이러한 예측 엔진은 오카도 스마트 플랫폼(OSP)과 그 기반이 되는 로보틱스 풀필먼트 센터(CFC)의 실시간 가용성 데이터와 결합되어 작동한다25. OSP는 50개 항목의 장바구니를 5분 안에 피킹하며, 고객이 배송 슬롯을 선택할 때 머신러닝 모델이 재고를 실시간으로 업데이트하여 품절 방지 및 완벽한 대체재 자동 교체를 수행한다25. 이는 퍼지율(Purge rate)을 0.7% 수준으로 낮추고 배송 정시성을 99%로 유지하여 강력한 고객 리텐션을 확보하는 결과로 이어졌다25.  
식품 영역에서 플랫폼이 창출할 수 있는 가장 강력한 락인(Lock-in) 효과는 바로 '고객의 냉장고와 팬트리 주기를 대신 기억해 주는 것'이다. 챗봇과의 지루한 질의응답 없이도, 컬리 앱 접속 시 "지난번에 구매하신 계란이 다 떨어졌을 텐데, 장바구니에 담아둘까요?"라고 묻는 선제적 제안 모델은 리텐션 방어에 있어 가장 효과적인 장치다.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 5 | 5 | 5 | 5 | 5 | 5 | 3 | 5 |

### **4.6. Samsung Food (Whisk)**

식료품 구매 이후 고객이 겪는 가장 흔한 고충은 냉장고에 남은 다양한 식재료를 어떻게 활용할지 몰라 결국 유통기한을 넘겨 폐기하게 된다는 점이다10.  
삼성푸드(구 Whisk)는 사용자가 온오프라인에서 구매한 영수증 이력 또는 비전 AI를 활용한 스캔 데이터를 기반으로 가상의 팬트리를 구성한다. AI는 이 팬트리에 남아있는 식재료와 그 유통기한을 기반으로 이를 소진할 수 있는 레시피를 선제적으로 역제안(Cart-to-Recipe)한다9. 나아가 해당 레시피를 만들기 위해 팬트리에 부족한 식재료가 있다면, 아마존 프레시나 인스타카트, 월마트 등 서드파티 파트너의 장바구니 시스템과 API로 연동하여 즉각적인 추가 구매를 유도한다9.  
이러한 생태계 확장은 24만 개 이상의 철저히 큐레이션된 검증 레시피 데이터베이스 내에서만 작동하므로 음식과 관련된 잘못된 정보 전달 위험성을 내재적으로 통제한다36. 구체적인 전환율 수치가 공개되지는 않았으나 사용자의 체류 시간 및 플랫폼 의존도를 극대화하는 강력한 리텐션 도구로 작용하고 있음은 분명하다.  
컬리는 자사 앱 내에서 발생한 구매 이력이라는 100% 신뢰할 수 있는 데이터를 쥐고 있으므로, 사용자에게 냉장고 안의 재고를 수동으로 입력하게 하는 마찰을 유도할 필요가 없다. "고객님, 3일 전에 사신 시금치와 냉동 새우가 남아있을 텐데, 오늘 저녁은 시금치 새우 파스타 어떠세요? 파스타 면과 크림소스만 추가로 장바구니에 담으시면 내일 새벽에 도착합니다"와 같은 초개인화된 푸시 알림은 정보 제공을 넘어 직접적인 재구매 매출을 창출할 수 있는 접점이다.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 5 | 4 | 5 | 4 | 4 | 5 | 3 | 4 |

### **4.7. Zalando AI Assistant**

패션 쇼핑객들은 "11월 바르셀로나에서 열리는 아버지 60세 생신 파티용 의상"과 같이 장소, 날씨, 행사의 격식, 연령대라는 복합적인 제약 조건(Constraints)을 충족하는 상품을 일반적인 체크박스 형태의 필터 검색으로는 결코 찾아낼 수 없었다37.  
잘란도(Zalando)는 이 문제를 해결하기 위해 카탈로그 전반에 걸쳐 고객과 멀티턴 대화를 수행하는 AI 어시스턴트를 도입했다. 사용자가 대화창에 장문의 상황을 입력하면, AI는 각각의 조건을 별도의 파라미터로 분해한 뒤 문맥을 잃지 않고 상품을 큐레이션하며 대화를 이끌어 나간다37. 이는 전적으로 자체 구축된 고품질의 PIM(Product Information Management) 데이터를 기반으로 한 RAG(Retrieval-Augmented Generation) 아키텍처에 의해 구동되며, 외부 데이터의 유입을 철저히 차단하여 추천의 무결성을 유지한다38.  
이 대화형 발견 프로세스가 25개국에 도입된 이후, 파일럿 기간 동안 '좋아요' 및 '장바구니 추가' 등 고가치 상호작용 지표가 40% 이상 폭발적으로 증가하는 성과를 거두었다37.  
이 사례가 속한 도메인은 패션이지만, 그 근간이 되는 '복합 제약 조건의 동시 이해' 구조는 식품 커머스에도 완벽히 이식될 수 있다. 예컨대 "당뇨가 있으신 부모님을 모시고 하는 저염식 한식 홈파티용 식재료를 추천해 줘"라는 질의는 질병(당뇨), 성분(저염), 카테고리(한식), 상황(홈파티)이라는 제약을 갖는다. 컬리는 단일 상품을 추천하는 수준을 넘어, 이러한 다중 제약을 모두 만족하는 장바구니 전체를 구성해 내는 기술적 구조를 이 사례에서 벤치마킹해야 한다.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 3 | 4 | 2 | 2 | 4 | 2 | 4 | 4 |

### **4.8. Shopify Sidekick & MCP (Model Context Protocol)**

AI 에이전트가 단지 조언하는 수준을 넘어 사용자 대신 환불을 처리하거나 할인 코드를 생성하고 장바구니 결제를 수행하는 등의 트랜잭션 주체가 되기 위해서는, 권한 통제와 규격화된 시스템 연동이 반드시 선행되어야 한다. 단순 웹 크롤링 기반의 언어 모델은 이러한 행동을 결코 안전하게 수행할 수 없다2.  
쇼피파이(Shopify)는 가맹점(Merchant)들을 돕기 위해 Sidekick이라는 AI 어시스턴트를 도입했다. 핵심은 챗봇의 UI가 아니라 그 기저에서 작동하는 모델 컨텍스트 프로토콜(MCP)과 Storefront MCP 아키텍처다41. 판매자가 자연어로 상점 관리에 관한 명령을 내리면, AI는 MCP 서버를 거쳐 현재 실행 가능한 도구(Tool)의 목록과 권한(Scope)을 확인하고, 샌드박스 격리 환경 내에서 승인된 API만을 호출하여 작업을 완료한다3.  
이러한 규격화된 권한 제어(Just-in-time authorization)는 시스템 내부로 들어오는 쿼리 중에 악성 프롬프트를 섞어 모델을 장악하려는 이른바 '도구 오염(Tool Poisoning)' 공격을 원천적으로 방어한다3. 이러한 강력한 보안 및 호환성 아키텍처를 바탕으로 100만 개 이상의 스토어에서 이 기능이 활성화되었으며, AI가 개입된 주문은 전년 대비 14배 이상 급증했다16.  
컬리가 '말만 하는 AI'가 아니라 '대리 구매 및 장바구니 조작'이 가능한 진정한 에이전틱 커머스를 실현하려면, 프롬프트 엔지니어링에 투자하기 전에 반드시 컬리의 내부 API(검색, 장바구니, 결제, 재고)를 LLM이 안전하고 결정론적으로 호출할 수 있게 해주는 미들웨어 인프라(MCP, UCP, ACP 등)를 우선 구축해야 함을 강하게 시사한다4.

| 고객 문제 적합도 | 컬리 자산 활용도 | 식품 특화 가능성 | 차별화 가능성 | 구매 연결성 | 리텐션 연결성 | 구현 현실성 | 신뢰·안전 통제 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| 4 | 3 | 2 | 4 | 5 | 2 | 2 | 5 |

## **5\. Pattern Library**

앞선 심층 사례 분석을 통해 파편화된 리테일 AI의 경험들을 일정한 패턴으로 범주화했다. 컬리는 '어떤 챗봇을 만들 것인가'를 묻기보다, 고객 여정의 각 단계에 아래의 패턴 중 어떤 것을 적재적소에 배치할 것인지 결정해야 한다.

> 1. **Conversational Discovery (대화형 복합 제약 탐색):** 사용자가 예산, TPO, 알레르기 유무 등 다수의 조건을 한 번에 입력하여 상품 후보군을 좁혀가는 패턴이다. 키워드 검색의 한계를 돌파하며, Zalando의 AI Assistant와 Amazon Rufus가 이를 대표한다.  
> 2. **Basket Copilot (장바구니 구성 지원):** 단일 상품 검색이 아닌, 특정 요리나 이벤트에 필요한 연관 대체재와 보완재를 한 번에 묶어 제안하여 장바구니를 전체 포괄(MECE)적으로 완성시키는 패턴이다. Walmart의 Sparky와 Instacart가 핵심 레퍼런스다.  
> 3. **Recipe-to-Commerce (영감-결제 직결):** 외부 소셜미디어나 레시피 매거진 콘텐츠의 텍스트를 즉시 구매 가능한 구체적인 SKU 데이터로 치환하여 한 번의 클릭으로 장바구니에 담아주는 패턴이다. 노스포크(Northfork)가 선도하고 있다.  
> 4. **Smart Replenishment (스마트 자동 보충):** 방대한 구매 이력과 소비 주기 데이터를 분석하여 고객이 접속하기 전 선제적으로 장바구니 초안을 구성해 주어 필수 생필품의 이탈을 막는 패턴이다. 오카도(Ocado)의 성공 사례가 이를 증명한다.  
> 5. **Post-purchase Companion (구매 후 잔여 식재료 처리):** 이전 구매 데이터를 기반으로 현재 냉장고에 남아있을 법한 식재료와 그 유통기한을 유추하고, 이를 소진할 수 있는 레시피와 추가 필요 상품을 엮어 리텐션을 창출하는 패턴이다. 삼성푸드(Samsung Food)의 핵심 모델이다.  
> 6. **Embedded Agentic UI (내장형 에이전트):** 별도의 채팅창을 열어 고객에게 대화를 강요하지 않고, 검색 결과나 장바구니 페이지 내에서 인라인 버튼이나 카루셀 형태로 AI가 개입하여 적절한 액션을 제안하는 패턴이다.  
> 7. **Latent Preference Memory (잠재 선호도 기억 시스템):** 가장 고도화된 최신 에이전트 패턴으로, 사용자가 과거 여러 세션에 걸쳐 '저염식'이나 '가성비' 상품을 선택했던 기저의 이유(Reasoning)를 AI가 암묵적 제약조건으로 추출하여 메모리에 저장한다. 이후 고객이 명시적으로 요청하지 않더라도, 도구 호출 시(Tool Calling) PRefine 방법론 등을 통해 이 선호도를 파라미터로 자동 반영하여 초개인화를 달성한다13.

## **6\. Kurly Asset × Reference Matrix**

위에서 도출한 패턴들이 컬리가 가진 고유 데이터 자산을 어떻게 레버리지(Leverage) 할 수 있는지 시각적으로 맵핑했다.

| 패턴 (Pattern) | MD 상세 지식 | 리뷰 데이터 | 구매 이력 | 장바구니 조합 | ML 추천 모델 | 재고/물류 API | 식품 전문성 / 신뢰 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **Conversational Discovery** | 강력함 | 강력함 | 보조적 | 미활용 | 보조적 | 미활용 | 보조적 |
| **Basket Copilot** | 보조적 | 보조적 | 강력함 | 강력함 | 강력함 | 보조적 | 강력함 |
| **Recipe-to-Commerce** | 강력함 | 미활용 | 미활용 | 강력함 | 미활용 | 강력함 | 강력함 |
| **Smart Replenishment** | 미활용 | 미활용 | 강력함 | 강력함 | 강력함 | 강력함 | 보조적 |
| **Post-purchase Companion** | 보조적 | 미활용 | 강력함 | 미활용 | 보조적 | 보조적 | 강력함 |
| **Embedded Agentic UI** | 강력함 | 강력함 | 보조적 | 보조적 | 강력함 | 강력함 | 보조적 |
| **Latent Preference Memory** | 보조적 | 보조적 | 강력함 | 강력함 | 강력함 | 미활용 | 강력함 |

\[합리적 추론\] 본 매트릭스가 시사하는 바는 명확하다. 컬리는 탁월한 MD 지식과 식품 큐레이션 전문성을 보유하고 있으므로, 이를 극대화할 수 있는 **Conversational Discovery**, **Recipe-to-Commerce**, **Basket Copilot** 영역에서 경쟁 이커머스와 압도적인 격차를 만들어 낼 수 있다. 반면, 빠르고 정확한 물류 API와 방대한 구매 이력을 바탕으로 한 **Smart Replenishment**와 **Post-purchase Companion**은 단순한 일회성 탐색 경험을 넘어 컬리 플랫폼 내에서의 강력한 락인(Lock-in) 효과와 고객 생애 가치(LTV) 증대를 보장하는 핵심 무기로 작용할 것이다.

## **7\. What NOT to Copy (모방하면 안 되는 사례와 구조)**

컬리가 AI를 도입할 때 반드시 피해야 할 안티 패턴(Anti-pattern)을 식별하고 그 이유를 정의한다.  
첫째, **공감 능력이 배제된 '효율 지상주의' CS 챗봇**이다. 유럽의 핀테크 유니콘 클라르나(Klarna)는 AI 에이전트를 도입하여 고객 문의 처리 시간을 11분에서 2분으로 단축하는 등 압도적인 운영 효율을 달성했다46. 그러나 "영혼 없는 자동화"라는 언론과 고객의 비판에 직면하며 심각한 브랜드 평판 하락을 겪어야 했다. 식품 쇼핑의 특성상 고객이 CS 센터를 찾을 때는 배송 지연, 신선도 불량, 상품 누락 등으로 인해 이미 부정적인 감정 상태인 경우가 대부분이다. 따라서 무조건적인 AI 자동화보다는 감정적 대응이 필요한 지점에서 인간 상담원으로 즉각 전환(Human-in-the-loop)되는 유연한 설계가 필수적이다.  
둘째, 독립된 범용 LLM 래퍼(Wrapper) 기반의 "만능 챗봇"이다. 아마존의 최신 AI 쇼핑 어시스턴트인 Rufus조차 런칭 초기에는 검증 레이어의 부재로 인해 폭발물(화염병) 제조법을 안내하는 치명적인 환각 오류를 범했다1. 실제 구매 가능한 상품 데이터와 실시간 재고망이 연동되지 않은(즉, Grounding과 Tool Calling 아키텍처가 없는) 채 외부 세계 지식(World Knowledge)에만 의존하여 텍스트를 생성하는 챗봇은 이탈만을 유발할 뿐이다. 컬리의 AI는 "그럴듯한 말을 하는 AI"가 아니라, 정확한 재고 상황 속에서 "장바구니에 상품을 담는 행동을 완수하는 AI"여야 한다23.  
셋째, 사용자 입력 비용이 극도로 높은 수동 팬트리 매핑 앱(Manual Pantry Management)이다. 사용자가 냉장고에 어떤 식재료가 있는지 파악하기 위해 일일이 바코드를 스캔하거나 텍스트를 입력하도록 유도하는 서드파티 앱들은 과거 숱하게 등장했으나 모두 실패했다. 초기 호기심에 한두 번 사용할 뿐, 높은 마찰(Friction) 비용으로 인해 지속적인 리텐션 확보가 불가능하기 때문이다. 컬리는 철저히 '컬리 앱 내에서 고객이 결제를 완료한 이력'과 '배송이 완료된 시점'만을 백엔드 데이터로 활용하여 사용자의 물리적 개입 없이 잔여 식재료를 추론하는 Zero-UI 방식을 채택해야 한다.  
넷째, **'도구 오염(Tool Poisoning)'에 취약한 보안 아키텍처의 방치**다. 최근 AI 에이전트들이 외부 시스템과 API로 연결되면서, 해커가 도구 설명(Tool Description)의 메타데이터에 악성 프롬프트를 섞어 넣어 LLM의 의사결정을 장악하는 도구 오염 공격이 확산되고 있다27. 만약 외부의 거대 언어 모델이 컬리의 내부 시스템(API)을 직접 호출하도록 방치할 경우, 악의적 명령에 의해 고객 개인정보가 유출되거나 비정상적인 대규모 할인이 적용될 위험이 존재한다. 컬리는 AI 에이전트와 내부 트랜잭션 API 사이에 모델 컨텍스트 프로토콜(MCP)과 같이 강력한 권한 검증 및 결정론적 샌드박스 층을 반드시 두어 공격 벡터를 차단해야 한다1.

## **8\. 컬리에 대한 시사점**

본 보고서의 분석 결과와 검증된 전략적 전제를 바탕으로, 조사 초기 설정된 핵심 질문들에 대한 최종 시사점을 정리한다.  
**Q1. 컬리가 단순한 “Shopping Chatbot”을 만들 경우 가장 쉽게 Commodity화되는 기능은 무엇인가?** 리뷰 요약, 상품 스펙의 단순 표재 비교, 그리고 범용적인 식단표 및 텍스트 기반 레시피 생성 기능이다12. 오픈소스 모델의 보편화로 인해 네이버나 쿠팡과 같은 거대 트래픽 플랫폼뿐 아니라 중소 업체들도 이를 쉽게 복제할 수 있다47. 고객은 초기 몇 번의 신기함을 겪은 뒤, 챗봇이 텍스트를 한 줄씩 렌더링하는 속도보다 본인이 직접 검색창에 입력하고 필터를 적용하는 것이 훨씬 빠르다고 인지하는 순간 가차 없이 기존 검색 방식으로 회귀할 것이다.  
**Q2. 반대로 컬리의 고유 자산이 있기 때문에 더 강해지는 기능은 무엇인가?** "Grounding(신뢰 근거) 기반의 목적형 장바구니 구성(Basket Builder)"이다. 컬리는 단지 "감자"를 판매하는 플랫폼이 아니라, MD가 큐레이션 한 "포슬포슬한 식감이 뛰어나 매시드 포테이토에 적합한 수미감자"라는 고도의 텍스트 인텔리전스를 보유하고 있다14. 아마존의 COSMO 알고리즘이 천문학적인 비용을 들여 구축하려는 '고객의 목적과 상품 속성 간의 연결 지식'을 컬리는 이미 갖고 있다17. 이러한 인텔리전스를 AI가 해독하여, 특정 요리나 목적에 부합하는 가장 완벽한 구성의 식단 장바구니를 제안하는 기능은 오직 컬리만이 가장 신뢰도 높게 제공할 수 있는 고유 영역이다.  
**Q3. 구매 전 여정을 넘어 구매 이후로 확장된다면 가장 가치 있는 접점은 어디인가?** \[Phase D. Basket Formation(장바구니 구성)\] 단계와 \[Phase F\~G. Post-purchase \~ Replenishment(구매 후 소비 및 보충)\] 단계의 연결 지점이다. 식품 구매의 본질적 어려움은 단일 상품 검색이 아니라 "오늘 무엇을 먹을까?"라는 추상적인 Need를 충족시키기 위해 5\~10가지 식재료의 조화로운 조합을 찾아내는 데 있다7. 나아가, 3일 전에 구매한 시금치가 냉장고에서 시들어갈 즈음에 "시금치 소진을 위해 베이컨 시금치 볶음 어떠세요? 베이컨만 장바구니에 담으시면 샛별배송으로 도착합니다"라고 트리거를 주는 구매 후 리텐션 접점이야말로 재구매 빈도와 고객 생애 가치를 극단적으로 높일 수 있는 노다지(Goldmine)다10.  
**Q4. 사용자가 굳이 챗봇을 열 필요 없이 선제적·Embedded AI로 제공하는 편이 더 좋은 기능은 무엇인가?** Smart Replenishment(스마트 자동 보충) 및 콘텐츠 내 레시피 재료 일괄 치환(Recipe-to-Cart) 기능이다26. 바쁜 현대 소비자는 우유나 휴지를 구매하기 위해 챗봇과 긴 대화를 나누고 싶어 하지 않는다. 고객이 앱을 열었을 때 화면 최상단 밴드나 장바구니 페이지 내 카루셀에 "구매하신 지 2주가 지난 계란과 생수, 지금 보충하시겠어요?"라고 선제적으로 띄워주어 단 한 번의 클릭으로 행동을 완료하게 만드는 Embedded UI가 대화형 UI보다 압도적으로 높은 전환율을 이끌어낸다6.  
**Q5. 기존 ML 추천 시스템과 LLM Agent의 역할은 어떻게 나누는 것이 합리적인가?** LLM은 '의도를 추론하는 오케스트레이터(Orchestrator)' 역할을 맡고, 기존 ML 기반 추천 모델(Collaborative Filtering 등)은 '실행 도구(Tool)'로 분담하는 것이 아키텍처상 가장 합리적이다23. LLM 자체에 컬리의 수만 개에 달하는 SKU와 시시각각 변하는 실시간 재고를 모두 주입하여 학습시키는 것은 불가능하며 환각만 가중시킨다. 대신, "당뇨가 있으신 부모님을 위한 4만 원 이하의 주말 장바구니"라는 쿼리에서 LLM이 '당뇨(성분 제약)', '4만 원(예산 제약)', '주말(배송 시점)'이라는 파라미터를 추출해 낸다. 이후 LLM이 이 파라미터들을 바탕으로 컬리의 기존 검색 알고리즘과 추천 API를 각각 호출(Tool Calling)한 뒤, 반환받은 결과값을 고객 친화적인 언어로 요약하고 엮어주는 구조를 설계해야 한다40.  
**Q6. 구매 이후 기능이 재구매와 리텐션을 만드는 강력한 loop가 되려면 무엇이 추가되어야 하는가?** 잠재적 선호도 모델링(Latent Preference Modeling) 기반의 크로스 세션 기억 능력이 필수적이다13. 단순한 정보성 Q\&A 봇은 질문과 답변이 오가면 그 세션에서 효용이 끝난다. 진정한 리텐션을 창출하려면, AI가 여러 세션에 걸친 고객의 행동을 관찰하고 "이 고객은 지난번 레시피 제안 때 지속적으로 '가성비' 브랜드를 선택했고, '매운맛' 위주의 식재료를 장바구니에 담았다"는 암묵적인 이유(Reasoning)를 기억해야 한다13. 향후 쇼핑 시 고객이 "파스타 재료 담아줘"라고만 입력해도, AI가 스스로 과거의 잠재적 선호를 불러와(Preference Recall/Induction) 컬리 PB 상품인 '페페론치노'와 '가성비 파스타면'을 기본값으로 셋팅해 주는 수준의 초개인화가 달성될 때 비로소 거부할 수 없는 락인(Lock-in) 루프가 완성된다22.  
**Q7. 해외·국내 사례 중 컬리가 직접 벤치마킹해야 할 Top 5와 정확히 가져와야 할 요소**

> 1. **Instacart (Ask Instacart):** 탐색 과정에서 LLM 쿼리 연산 결과를 실시간이 아닌 오프라인 배치로 캐싱하여, 챗봇 창이 아닌 검색 결과 페이지 내에 '인라인 카루셀' 형태로 자연스럽게 섞어(Embedded UI) 지연 시간(Latency) 없이 보완재를 렌더링하는 시스템 아키텍처6.  
> 2. **Northfork:** 영감을 실구매로 직결시키는 AI 매칭 엔진. 컬리 에피큐어나 외부 소셜 미디어와 연동 시, 자연어 레시피 텍스트를 실시간 컬리 재고 및 개인 선호도에 기반한 최적의 SKU로 정교하게 매핑하여 One-click-to-cart를 구현하는 모듈10.  
> 3. **Amazon Rufus (COSMO):** 단순 키워드 텍스트 매칭을 뛰어넘어, '목적-행동-상품'을 잇는 상식 기반 지식 그래프. 컬리 MD의 훌륭한 상품 기술서를 LLM이 의미론적으로 해독할 수 있는 3원칙(Triple) 구조로 변환하여 Generative Engine Optimization 시대를 대비하는 데이터 전처리 및 학습 방식16.  
> 4. **Ocado (Smart Replenishment):** 사용자의 과거 소비 속도 및 가구 규모를 예측 모델링하여 묻기도 전에 장바구니에 '자동 보충' 리스트를 제안하고, 픽업 시 품절 상황이 발생하면 룰 베이스에 따라 완벽한 대체재를 판단해 내는 예측형 풀필먼트 결합 모델25.  
> 5. **Walmart (Sparky/UCP):** '정해진 예산 한도' 및 '특정 이벤트(상황)'라는 복합적인 제약 조건을 부여받았을 때, 이를 모두 만족하는 다수의 식재료 카테고리를 서로 겹침 없이(MECE) 장바구니에 일괄 구성해 주는 다단계 추론(Event Planning) 에이전트 구조 및 보안 프로토콜4.

**Q8. 반대로 “기능은 멋져 보이지만 컬리와 맞지 않는 Top 3”**

> 1. **냉장고 바코드 스캔 및 유통기한 수동 입력 앱 (Manual Pantry Apps):** 사용자의 엄청난 인지적/육체적 노동력을 요하므로 초기 호기심 이후 빠르게 버려진다. 냉장고 데이터는 철저히 컬리의 백엔드 구매 이력과 배송 완료 시점만을 바탕으로 추론되어야 한다.  
> 2. **감정 공감 및 스몰토크 위주의 페르소나 챗봇:** 배송 지연이나 품질 불량 등으로 고객이 불만을 표출하는 상황에서, AI의 불필요한 감정적 대화나 스몰토크는 클라르나(Klarna) 사례처럼 오히려 고객의 분노를 증폭시킨다46. 철저히 '신속한 문제 해결'과 '정확한 상품 큐레이션'에 집중하는 전문가 페르소나가 요구된다.  
> 3. **LLM 단독 기반의 실시간 텍스트 생성 쇼핑 봇 (Wrapper):** 실시간 재고망이나 가격 API 연동(Tool Calling) 없이, LLM이 사전 학습된 웹 크롤링 지식만으로 "컬리에서 연어를 사세요"라고 문장만 생성하는 방식이다. 고객이 클릭했을 때 품절이거나 존재하지 않는 상품(Hallucination)일 경우, 식품 이커머스에서 가장 중요한 가치인 '신뢰'가 즉각적으로 파괴된다1. 따라서 반드시 결정론적 재고/가격 룰(Rule) 엔진이 LLM을 샌드박스 형태로 통제하는 구조를 갖춰야 한다1.

#### **참고 자료**

> 1. Why Amazon's AI Shopping Assistant Failed — And What It Means for You, [https://veriprajna.com/insights/ai-shopping-assistant-failures-retail](https://veriprajna.com/insights/ai-shopping-assistant-failures-retail)  
> 2. Technologies \- Agentic Commerce Index, [https://agenticindex.lovable.app/technologies](https://agenticindex.lovable.app/technologies)  
> 3. Model Context Protocol (MCP) for Retail \- Arcade.dev, [https://www.arcade.dev/blog/enterprise-mcp-guide-for-retail-ecommerce/](https://www.arcade.dev/blog/enterprise-mcp-guide-for-retail-ecommerce/)  
> 4. Under the Hood: Universal Commerce Protocol (UCP) \- Google Developers Blog, [https://developers.googleblog.com/under-the-hood-universal-commerce-protocol-ucp/](https://developers.googleblog.com/under-the-hood-universal-commerce-protocol-ucp/)  
> 5. Agentic Commerce Protocol \- Stripe Documentation, [https://docs.stripe.com/agentic-commerce/acp?locale=en-GB](https://docs.stripe.com/agentic-commerce/acp?locale=en-GB)  
> 6. Instacart: Using LLMs to Enhance Search Discovery and Recommendations \- ZenML, [https://www.zenml.io/llmops-database/using-llms-to-enhance-search-discovery-and-recommendations](https://www.zenml.io/llmops-database/using-llms-to-enhance-search-discovery-and-recommendations)  
> 7. Save Money. Live Better, [https://skywork.ai/slide/en/save-money-live-better-2034274204836704256](https://skywork.ai/slide/en/save-money-live-better-2034274204836704256)  
> 8. Instacart SWOT Analysis – PortersFiveForce.com, [https://portersfiveforce.com/products/instacart-swot-analysis](https://portersfiveforce.com/products/instacart-swot-analysis)  
> 9. 12 Best Cooking Apps for Beginners (2026) \- Free & Paid Options \- Recipe One, [https://www.recipeone.app/blog/cooking-apps-for-beginners](https://www.recipeone.app/blog/cooking-apps-for-beginners)  
> 10. How food retailers can leverage shoppable recipes and digital meal planning services \- EuroShop 2026, [https://www.euroshop-tradefair.com/en/media-news/euroshopmag/retail-technology/from-shoppable-recipes-to-digital-grocery-shopping-carts](https://www.euroshop-tradefair.com/en/media-news/euroshopmag/retail-technology/from-shoppable-recipes-to-digital-grocery-shopping-carts)  
> 11. 2 Inventory Trends to Watch in 2025: AI & Sensor Technology | eTurns, [https://www.eturns.com/resources/blog/2-inventory-trends-to-watch-ai-sensor-technology/](https://www.eturns.com/resources/blog/2-inventory-trends-to-watch-ai-sensor-technology/)  
> 12. What is Generative Engine Optimization (GEO)? A new definition and differentiation, [https://www.kopp-online-marketing.com/what-is-generative-engine-optimization-geo](https://www.kopp-online-marketing.com/what-is-generative-engine-optimization-geo)  
> 13. Latent Preference Modeling for Cross-Session Personalized Tool Calling \- arXiv, [https://arxiv.org/html/2604.17886v1](https://arxiv.org/html/2604.17886v1)  
> 14. 개인화 추천 시스템 1편 \- 유저의 행동은 “언어”일까? : Collaborative Embedding 구축기 (feat. Knowledge Distillation) \- 컬리 기술 블로그, [https://helloworld.kurly.com/blog/personalized-recommendation-v1/](https://helloworld.kurly.com/blog/personalized-recommendation-v1/)  
> 15. AI in eCommerce: How Artificial Intelligence Is Transforming Online Shopping \- CS-Cart, [https://www.cs-cart.com/blog/ai-in-ecommerce/](https://www.cs-cart.com/blog/ai-in-ecommerce/)  
> 16. What Is Generative Engine Optimization (GEO) for Amazon? The Seller's Guide to Getting Cited by AI \- ZonGuru, [https://www.zonguru.com/blog/generative-engine-optimization-amazon](https://www.zonguru.com/blog/generative-engine-optimization-amazon)  
> 17. Understanding Amazon Rufus AI: The 2026 Guide to AI-Powered Shopping (COSMO Era), [https://www.zonguru.com/blog/understanding-amazon-rufus-ai](https://www.zonguru.com/blog/understanding-amazon-rufus-ai)  
> 18. Best 7 Strategies to Master AI Search: The New Operating System for eCommerce Discovery, [https://www.yotpo.com/blog/ai-search-ecommerce-strategies/](https://www.yotpo.com/blog/ai-search-ecommerce-strategies/)  
> 19. How Amazon's COSMO Search Changes SEO for Sellers \- Seller Labs: Amazon Seller Software and Platform, [https://www.sellerlabs.com/knowledge-base/how-amazons-cosmo-search-changes-seo-for-sellers/](https://www.sellerlabs.com/knowledge-base/how-amazons-cosmo-search-changes-seo-for-sellers/)  
> 20. AI-powered Quick Commerce Platform \- Diginyze, [https://www.diginyze.com/quick-commerce/](https://www.diginyze.com/quick-commerce/)  
> 21. Amazon Cosmo: Amazon's Latest AI-Powered Search Algorithm \- Seller Sprite, [https://www.sellersprite.com/en/blog/what-is-amazon-cosmo](https://www.sellersprite.com/en/blog/what-is-amazon-cosmo)  
> 22. Latent Preference Modeling for Cross-Session Personalized Tool Calling \- Hugging Face, [https://huggingface.co/papers/2604.17886](https://huggingface.co/papers/2604.17886)  
> 23. How to Make Tool-Using LLM Agents Efficient? A Survey \- Preprints.org, [https://www.preprints.org/frontend/manuscript/41f181a78cc8906a3befeb67511ab624/download\_pub](https://www.preprints.org/frontend/manuscript/41f181a78cc8906a3befeb67511ab624/download_pub)  
> 24. LLM-Enhanced Search and Discovery for Grocery E-commerce \- ZenML LLMOps Database, [https://www.zenml.io/llmops-database/llm-enhanced-search-and-discovery-for-grocery-e-commerce](https://www.zenml.io/llmops-database/llm-enhanced-search-and-discovery-for-grocery-e-commerce)  
> 25. Grocery Warehouse Automation | Ocado Group, [https://www.ocadogroup.com/our-solutions/online-grocery/fulfilment/customer-fulfilment-centres](https://www.ocadogroup.com/our-solutions/online-grocery/fulfilment/customer-fulfilment-centres)  
> 26. How AI and Automation Are Transforming Online Grocery Retail \- ICO WebTech, [https://icowebsolutions.com/how-ai-and-automation-are-transforming-online-grocery-retail/](https://icowebsolutions.com/how-ai-and-automation-are-transforming-online-grocery-retail/)  
> 27. MCP Tool Poisoning | OWASP Foundation, [https://owasp.org/www-community/attacks/MCP\_Tool\_Poisoning](https://owasp.org/www-community/attacks/MCP_Tool_Poisoning)  
> 28. Model Context Protocol Threat Modeling and Analysis of Vulnerabilities to Prompt Injection with Tool Poisoning \- MDPI, [https://www.mdpi.com/2624-800X/6/3/84](https://www.mdpi.com/2624-800X/6/3/84)  
> 29. Understanding Model Context Protocol Security (MCP) in 2026 | Wiz, [https://www.wiz.io/academy/ai-security/model-context-protocol-security](https://www.wiz.io/academy/ai-security/model-context-protocol-security)  
> 30. 10 AI Personalization Examples for Marketing 2024 \- Ai WarmLeads Blog, [https://blog.aiwarmleads.app/10-ai-personalization-examples-for-marketing-2024/](https://blog.aiwarmleads.app/10-ai-personalization-examples-for-marketing-2024/)  
> 31. Amazon Rufus in 2026: The Enterprise Brand Guide to AI-Assisted Shopping Optimization, [https://genrise.ai/insights/amazon-rufus-ai-2025](https://genrise.ai/insights/amazon-rufus-ai-2025)  
> 32. Amazon Rufus: Amazon's AI shopping assistant gets smarter and more personal, [https://www.aboutamazon.com/news/retail/amazon-rufus-ai-assistant-personalized-shopping-features](https://www.aboutamazon.com/news/retail/amazon-rufus-ai-assistant-personalized-shopping-features)  
> 33. How Walmart Is Evolving Its Supply Chain \- The Conveyor, [https://www.theconveyor.co/p/how-walmart-is-evolving-its-supply-chain](https://www.theconveyor.co/p/how-walmart-is-evolving-its-supply-chain)  
> 34. Northfork | Shoppable Recipe Technology, [https://northfork.ai/](https://northfork.ai/)  
> 35. Sainsbury's transforms its recipe experience creating a ... \- Northfork, [https://northfork.ai/cases/sainsbury%E2%80%99s-transforms-its-recipe-experience-creating-a-seamless-path-from-inspiration-to-checkout.](https://northfork.ai/cases/sainsbury%E2%80%99s-transforms-its-recipe-experience-creating-a-seamless-path-from-inspiration-to-checkout.)  
> 36. How We Cut Our Family Grocery Bill by $200 a Month Using AI Meal, [https://www.nestifyapp.org/blog/cut-family-grocery-bill-ai-meal-planning](https://www.nestifyapp.org/blog/cut-family-grocery-bill-ai-meal-planning)  
> 37. AI reshapes European retail: The ChatGPT shopping revolution arrives \- The Product Bridge, [https://theproductbridge.com/thinking/ai-consumer-shopping-behaviour](https://theproductbridge.com/thinking/ai-consumer-shopping-behaviour)  
> 38. Personal Shopping Assistant AI Market Research Report 2034 \- Dataintelo, [https://dataintelo.com/report/personal-shopping-assistant-ai-market](https://dataintelo.com/report/personal-shopping-assistant-ai-market)  
> 39. Use Cases \- Agentic Commerce Index, [https://agenticindex.lovable.app/use-cases](https://agenticindex.lovable.app/use-cases)  
> 40. The Architectural Foundations of an Agentic Commerce Platform \- Adobe Developers Blog, [https://blog.developer.adobe.com/en/publish/2026/06/the-architectural-foundations-of-an-agentic-commerce-platform](https://blog.developer.adobe.com/en/publish/2026/06/the-architectural-foundations-of-an-agentic-commerce-platform)  
> 41. Shopify AI & Agentic Commerce Agency | SDG, [https://www.sdg.la/shopify-agentic-commerce/](https://www.sdg.la/shopify-agentic-commerce/)  
> 42. Agentic Commerce: Benefits & How To Get Started (2026) \- Shopify Israel, [https://www.shopify.com/il/blog/agentic-commerce](https://www.shopify.com/il/blog/agentic-commerce)  
> 43. How Shopify Built Sidekick, The AI Agent Redefining E-commerce | by Jake Moshel, [https://medium.com/@jakemoshel/how-shopify-built-sidekick-the-ai-agent-redefining-e-commerce-1b946a36df01](https://medium.com/@jakemoshel/how-shopify-built-sidekick-the-ai-agent-redefining-e-commerce-1b946a36df01)  
> 44. Shopify Sidekick vs Commerce GPT: Which AI Assistant Should | Adfinite, [https://adfinite.com/blog/shopify-sidekick-vs-commerce-gpt](https://adfinite.com/blog/shopify-sidekick-vs-commerce-gpt)  
> 45. Agentic AI Is Reshaping Commerce: The Next Frontier of Discovery, Payments, and Trust, [https://news.sap.com/2026/01/agentic-ai-reshaping-commerce-discovery-payments-trust/](https://news.sap.com/2026/01/agentic-ai-reshaping-commerce-discovery-payments-trust/)  
> 46. Is AI and human co-creation a strategic fit for Klarna? | The CASE Journal \- Emerald Insight, [https://www.emerald.com/tcj/article/doi/10.1108/TCJ-08-2025-0283/1341086/Is-AI-and-human-co-creation-a-strategic-fit-for](https://www.emerald.com/tcj/article/doi/10.1108/TCJ-08-2025-0283/1341086/Is-AI-and-human-co-creation-a-strategic-fit-for)  
> 47. Naver to roll out AI shopping agent to boost ecommerce \- Tech in Asia, [https://www.techinasia.com/news/naver-to-roll-out-ai-shopping-agent-to-boost-ecommerce](https://www.techinasia.com/news/naver-to-roll-out-ai-shopping-agent-to-boost-ecommerce)  
> 48. Food & Beverage Ecommerce Strategy: The Complete 2026 Guide for DTC Brands, [https://jetfuel.agency/food-beverage-e-commerce-from-challenges-to-opportunities/](https://jetfuel.agency/food-beverage-e-commerce-from-challenges-to-opportunities/)  
> 49. AI in eCommerce: Transforming Online Retail with Smart Technology | Glance, [https://glance.com/us/blogs/glanceai/shopping/ai-in-ecommerce-transforming-online-retail-with-smart-technology](https://glance.com/us/blogs/glanceai/shopping/ai-in-ecommerce-transforming-online-retail-with-smart-technology)  
> 50. Shopping Companion: Benchmarking and Training LLM Agents for Long-Horizon Preference-Grounded E-Commerce Tasks \- arXiv, [https://arxiv.org/html/2603.14864v3](https://arxiv.org/html/2603.14864v3)  
> 51. (PDF) ChatShopBuddy: Towards Reliable Conversational Shopping Agents via Reinforcement Learning \- ResearchGate, [https://www.researchgate.net/publication/401691293\_ChatShopBuddy\_Towards\_Reliable\_Conversational\_Shopping\_Agents\_via\_Reinforcement\_Learning](https://www.researchgate.net/publication/401691293_ChatShopBuddy_Towards_Reliable_Conversational_Shopping_Agents_via_Reinforcement_Learning)  
> 52. Latent Preference Modeling for Cross-Session Personalized Tool Calling \- arXiv, [https://arxiv.org/abs/2604.17886](https://arxiv.org/abs/2604.17886)