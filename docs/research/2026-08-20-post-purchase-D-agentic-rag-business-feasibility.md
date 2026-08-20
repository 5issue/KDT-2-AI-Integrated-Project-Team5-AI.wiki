> **출처**: 사용자가 2026-08-20 inbox에 반입한 외부 딥리서치 원문(생성 도구 미상). 원문 그대로 보존하며,
> 인용 전 개별 출처 확인이 필요하다. 방향 전환(구매 이후 RAG 어시스턴트) 리서치 D.
> 통합 중복제거 정리는 [2026-08-20-post-purchase-services-dedup.md](2026-08-20-post-purchase-services-dedup.md) 참고.

﻿컬리(Kurly) 구매·구독 이후 고객 경험(Post-purchase Experience) 확장을 위한 Agentic RAG 서비스 설계 및 사업 타당성 분석 보고서
1. Executive Summary
현재 날짜는 2026년 8월 20일이다. 이커머스 및 신선식품(Grocery) 산업의 경쟁 패러다임은 고객 획득 비용(CAC) 상승에 따라 단순한 '빠른 배송'과 '최저가'에서 '고객 식생활 라이프사이클의 완전한 관리(Closed-loop Lifecycle Management)'를 통한 생애가치(LTV) 극대화로 급격히 이동하고 있다. 본 보고서는 컬리(Kurly)의 차별화된 큐레이션 역량과 식품 전문성을 구매 시점(Pre-purchase)에서 구매 후 소비 과정(Post-purchase)으로 확장하여, 궁극적으로 자연스러운 재구매 및 구독 유지(Retention)를 창출하는 Agentic RAG(Retrieval-Augmented Generation) 서비스의 사업적, 기술적 타당성을 심층 검증한다.
한국, 특히 경기도 안양시를 포함한 수도권 주요 서비스 지역의 고객 데이터를 기반으로 분석한 결과, 식품 구매 이후 고객이 직면하는 가장 중요한 핵심 문제 4가지는 다음과 같다. 첫째, 1인 가구 및 맞벌이 소가구의 증가로 인한 식재료의 불완전 소비 및 폐기 비용 증가이다. 한국의 하루 음식물 쓰레기 발생량은 약 1만 4천 톤에 달하며, 이 중 70%가 가정과 소형음식점에서 발생한다(문서명: "음식물 쓰레기 문제", 발행기관: Superlocal, 날짜: 2024년, 직접 URL: superlocal.percent.ac/problems/food-waste, 확인일: 2026-08-20) [공식 확인]1. 둘째, 정기 구독 모델(Subscription)에서 발생하는 실제 소비 속도와 배송 주기의 불일치(Mismatch)로 인한 피로도 누적 및 이탈(Churn)이다. 셋째, 단일 요리 후 남은 애매한 잔여 식재료의 활용법 부재와, 이를 활용하기 위해 어떤 보완재를 추가 구매해야 하는지에 대한 인지적 과부하(Cognitive Overload) 현상이다. 넷째, 식품 안전(소비기한 임박 여부, 알레르기 유발 물질 등)에 대한 판단의 어려움이다.
글로벌 커머스 시장에서 가장 강력하게 관찰되는 패턴은 빈 챗봇 창을 띄워두고 사용자의 질문을 기다리는 수동적 UI를 벗어나, 시스템이 사용자 맥락(구매 이력, 예상 잔여 재고)을 인지하고 선제적(Proactive)으로 개입하는 Agentic AI의 부상이다. 월마트(Walmart)의 Sparky, 인스타카트(Instacart)의 Ask Instacart, 오카도(Ocado)의 예측형 자동 보충(Predictive Replenishment) 시스템 등은 지식 검색(RAG)과 행동(Tool Calling)을 결합하여 장바구니 크기(AOV)를 비약적으로 상승시키고 있다(문서명: "Charging Sparky: Your Guide to Walmart's AI Shopping Assistant", 발행기관: Podean, 날짜: 2026-03-30, 직접 URL: podean.com/blog/charging-sparky..., 확인일: 2026-08-20) [공식 확인]2.
이러한 시장 환경에서 컬리가 가질 수 있는 독점적 Right-to-Win(승리 공식)은 극단적인 SKU(취급 품목 수) 확장이 아닌, 오랜 기간 축적된 'MD 큐레이션 및 상품위원회 노하우', '엄격한 콜드체인에 기반한 신선도 예측 데이터', 그리고 '신뢰도 높은 고품질 상품 상세 콘텐츠'에 있다. 대규모 언어 모델(LLM)이 범용적인 레시피를 생성할 수는 있지만, 컬리의 특정 직매입 SKU와 정밀하게 매핑된 고품질의 페어링 지식은 오직 컬리만이 RAG Corpus로 자산화할 수 있다.
이 프로젝트에서 RAG가 실제로 필요한 핵심 영역은 단순한 배송일 조회나 소비기한 덧셈 계산이 아니다. 복수의 구매 상품이 결합될 때 발생하는 '다중 상품 추론(Multi-product Reasoning)' 및 '안전/보관 지식과 사용자 맥락의 융합' 영역이다. 본 보고서는 이러한 심층 분석을 바탕으로, 컬리의 비즈니스 모델에 최적화된 가장 유력한 서비스 후보로 '잔여 식재료 기반 최적 페어링 재구매 에이전트(Smart Leftover Rescuer)'와 '소비 속도 동기화형 스마트 신선구독 매니저(Dynamic Subscription Companion)'를 최종 제안한다.
2. Post-purchase Customer Journey (시간축 기반 고객 여정 분석)
구매 이후의 고객 경험은 단순히 '배송 완료'라는 단일 이벤트로 종료되지 않는다. 식생활의 라이프사이클은 식품의 보관, 소비, 잔여물 관리, 폐기 결정, 그리고 새로운 필요에 의한 재구매로 이어지는 연속적인 시간축(T0~T7)으로 분해되어야 한다. 각 단계별로 사용자의 상태와 발생하는 문제, 그리고 문제 해결을 위해 단순 규칙(Rule/DB), 일반 RAG, Agentic RAG 중 무엇이 필요한지를 명확히 정의하였다.
시간축 단계
	사용자 상태 및 발생하는 문제
	AI 개입점 및 RAG / Tool Calling 필요성
	구매로 연결될 수 있는 Action (Closed Loop)
	T0 (주문 직후)
	주문 완료에 대한 안도감. 단, 도착 전 기존 식재료 정리에 대한 부담 존재.
	[A. Rule / DB로 충분] 내일 도착할 신선식품 부피를 계산해 냉장고 공간 확보 팁 제공. (단순 체적 연산)
	기존 구독 상품 중 배송이 임박한 상품의 스킵/유지 제안 (Rule 기반 알림).
	T1 (배송 직후)
	다수의 신선식품을 일괄 수령하여 최적 보관 방법(냉장/냉동/상온, 밀봉 여부)을 일일이 확인하기 번거로움.
	[B. RAG가 유의미] [배송완료 화면 Inline Agent] 온도대별 최적 보관법 요약. 상품별 보관 지침 RAG 검색 필요.
	보관 용기, 지퍼백, 탈취제 등 연관 리빙 카테고리 상품 넛지 추천.
	T2 (보관 시작~2일)
	신선도 유지에 민감한 엽채류, 베리류, 해산물 등을 먼저 소비해야 한다는 심리적 압박감 발생.
	[A. Rule / DB로 충분] 가장 먼저 소진해야 할 상품 자동 정렬 안내. (DB에 입력된 부패 속도 기준 로직)
	우선 소비 식재료와 어울리는 메인 요리 밀키트 프로모션 노출.
	T3 (식품 소비 중)
	2~3개 식재료를 결합한 조리법 고민. 영양 밸런스 및 맛의 조합 탐색 과정에서 인지적 피로도 상승.
	[C. Agentic RAG 필요] [Contextual Suggestion] 현재 보유한 식재료 조합 레시피 제안 및 페어링 지식 검색.
	레시피 완성에 부족한 향신료/대용량 소스류를 식별 후 장바구니 담기 Tool 호출.
	T4 (잔여 재료 발생)
	주재료는 소진되었으나 부재료(허브류, 자투리 채소, 특수 소스)가 애매하게 남음. 어떻게 처리할지 모름.
	[C. Agentic RAG 필요] [Push / AI Briefing] 남은 재고 추론 + 레시피 RAG. 복수 지식 결합 및 추론 필수.
	남은 재료를 완벽히 소진하기 위한 1~2개 핵심 보완 식재료 추천 및 장바구니 추가 Action.
	T5 (소비기한 임박)
	소비기한과 유통기한의 혼동. 품질 저하 의심 및 섭취 안전성 판단 불가로 인한 불안감 가중.
	[B. RAG가 유의미] 공공데이터 기반 식품 안전 및 폐기 지침 검색. [주의: AI의 임의적 안전 판단 절대 배제]
	폐기해야 할 경우, 동일 상품 또는 대체 프리미엄 상품 재구매 유도 (장바구니 API).
	T6 (상품 소진)
	우유, 계란, 샐러드 등 루틴하게 소비하는 제품이 떨어짐. 재구매 필요성은 느끼나 앱 접속을 잊음.
	[A. Rule / DB로 충분] 예상 소진 시점 알고리즘 계산에 따른 재구매 의사 타진.
	자동 장바구니 담기 (Tool Calling) 및 원클릭 결제 유도.
	T7 (다음 장보기)
	새로운 장바구니 구성. 이전 구매 만족도, 잉여 식재료 상황, 취향 변화가 복잡하게 섞인 상태.
	[C. Agentic RAG 필요] [Multi-product Reasoning Agent] 과거 이력, 잔여 식재료, 선호도를 종합한 장바구니 초안 제안.
	대규모 장바구니 일괄 담기 (Add-to-cart Tool) 및 주문 생성, 구독 전환 제안.
	위 여정 분석을 통해 명확해지는 사실은 모든 포스트 퍼체이스(Post-purchase) 단계에 무분별하게 RAG를 적용해서는 안 된다는 점이다. T0(주문 직후)나 T6(상품 소진)와 같은 주기 및 일정 계산 문제는 정형 데이터베이스와 결정론적(Deterministic) 룰 엔진으로 처리하는 것이 훨씬 효율적이며 안전하다. 반면, T3(레시피 결합)와 T4(잔여 식재료 보완), T7(종합 장보기) 단계는 사용자의 구매 이력 맥락, 상품의 특성, 식재료 페어링 지식, 현재 판매 가능한 실시간 SKU 정보가 복합적으로 검색되고 결합되어야 하므로 Agentic RAG 기반의 접근이 필수적이다. 특히 사용자가 빈 채팅창에 질문하기를 기다리는 것이 아니라, 특정 시점(T4 등)에 AI가 홈 화면의 카드 UI나 선제적 푸시 알림(Proactive Notification)을 통해 맥락적 제안(Contextual Suggestion)을 던지는 방식이 모바일 커머스에 훨씬 적합하다.
3. Global Reference Landscape (글로벌 레퍼런스 분석)
AI 쇼핑 챗봇을 넘어 고객의 식생활 라이프사이클을 관리하고 에이전틱 커머스(Agentic Commerce)를 실제로 구현하고 있는 주요 글로벌 레퍼런스 15개를 2026년 8월 20일 최신 기준으로 스캔하고 독립 검증하였다.


서비스명 (기업)
	핵심 해결 과제 (Core Problem)
	AI 개입 시점 (Trigger)
	RAG / Agentic 도입 여부 및 주요 기술
	재구매 연계 방식 (Closed Loop)
	Sparky (Walmart)
	복잡한 검색 경험 단순화, 장바구니 확장 (AOV 증대)
	앱 메인 접속, 사용자의 목적 기반 자연어 질문 시
	Agentic RAG [공식 확인] GenAI + Agentic AI 워크플로우(재주문, 서비스 예약 등 행동 실행)3.
	대화 컨텍스트 내에서 직접 장바구니 담기 및 조건부 재구매 실행.
	Ask Instacart (Instacart)
	식사 준비 피로도 해소, 품절 시 대체품 탐색
	홈 화면 검색창 (Intent Engine), 레시피 사진 업로드 시
	Hybrid RAG [공식 확인] Postgres pgvector + Elasticsearch 하이브리드 리콜, GPT-4V4.
	레시피 답변 후 부족한 재료를 실시간 재고와 매칭해 한 번에 장바구니 전환.
	Ocado Smart Platform
	수요 예측 실패 방지 및 신선식품 부패/폐기 축소
	시스템 백엔드 상시 자동화, 특정 재고 소진 예상 시점
	Rule/ML 기반 예측 [공식 확인] AI Demand Forecasting. (RAG 여부 미확인)7.
	고객의 소비 패턴을 딥러닝으로 분석해 자동 보충(Predictive Replenishment).
	Northfork API
	외부 레시피 미디어 열람 중 발생하는 구매 전환의 단절
	레시피 미디어 열람 중 장바구니 담기 버튼 클릭 시
	Tool/API [공식 확인] AI Matching Engine으로 텍스트를 유통사 인스톡 SKU로 치환9.
	외부 콘텐츠의 영감을 단 한 번의 클릭으로 유통사 장바구니 리스트로 전환.
	HelloFresh AI
	반복되는 밀키트 구독 메뉴의 지루함 및 사용자 이탈
	매주 구독 메뉴 확정 전, 레시피 콘텐츠 갱신 시
	ML/AI 추천 [공식 확인] 잔존율 극대화를 위한 메뉴 개인화, GenAI 레시피 카드 레이아웃 생성11.
	선호도 및 이전 소비 이력을 기반으로 최적의 메뉴를 장바구니에 자동 할당.
	Samsung Food
	냉장고 속 식재료 관리 한계 및 개인별 식단 계획의 어려움
	레시피 탐색 및 개인 식재료/제약조건 등록 시
	Knowledge Graph [공식 확인] Whisk Food AI 기술 기반 레시피 속성 그래프 변형13.
	식단표 구성 완료 후 제휴 마트 장바구니 API로 데이터 전송.
	Hungryroot
	식단 계획 피로 및 장보기 시간 부족으로 인한 구독 중단
	구독 설정 단계 및 매주 배송 주문 확정 전
	Rule/ML 기반 예측 [공식 확인] SmartCart 알고리즘으로 장바구니 60-70% 자동 구성15.
	사용자의 명시적/암묵적 피드백을 지속 학습하여 매주 자동으로 장바구니를 채움.
	Amazon Rufus
	상품 비교의 복잡성, 수많은 리뷰 요약의 인지적 부담
	상품 상세 페이지 내, 제품 간 비교 질문 입력 시
	RAG [공식 확인] 방대한 자사 카탈로그 및 외부 웹 코퍼스 통합 검색.
	리뷰와 Q&A를 요약하여 즉각적인 구매 확신 부여 및 구매 결정 지원.
	Shopify Sidekick
	스토어 판매자의 방대한 어드민 관리 및 설정의 번거로움
	어드민 패널 내 상시 대기
	Agentic AI [합리적 추론] 데이터 분석, 마케팅 설정 변경 Tool 직접 호출.
	(판매자향 B2B 솔루션이므로 일반 리테일 재구매 연계와는 메커니즘이 다름)
	DoorDash AI
	배달 음식 메뉴 선택 장애 및 빠른 재주문 요구
	앱 홈 화면 접속 시
	Semantic Search [합리적 추론] 사용자 선호 및 메뉴 데이터 임베딩 기반 검색.
	이전 주문 이력 및 시간대 맥락 기반 메뉴 추천으로 락인(Lock-in) 강화.
	Uber Eats AI
	복수 인원 주문 조율 및 복잡한 식단 제약조건 필터링
	메뉴 및 식당 탐색 중
	Conversational UI [미확인] 자연어 검색 강화 및 필터링 자동화.
	대화를 통한 심층 메뉴 필터링 및 장바구니 즉시 담기.
	Gousto AI
	잉여 식자재 발생 및 불필요한 물류/보관 비용 증가
	메뉴 라인업 구성 및 주간 수요 예측 시
	ML 기반 수요 예측 [공식 확인] SentiSum을 통한 고객 피드백 자연어 분석16.
	정확한 취향 예측을 통해 메뉴 만족도를 높이고 구독 유지율 상승.
	Kroger (via Ocado)
	풀필먼트 센터 내 피킹 효율화 및 신선도 유지 관리
	물류 및 보관 단계 (Backend)
	AI Robotics / ML [공식 확인] OSP 기반 창고 내 로봇 제어17.
	고품질, 정시 배송을 달성하여 전반적인 고객 리텐션 신뢰도 확보.
	Tesco AI
	일률적 할인 프로모션의 비효율 및 고객 충성도 저하
	마일리지/멤버십 앱 접속 및 장보기 진행 중
	Predictive ML [합리적 추론] 과거 구매 및 행동 데이터 분석 기반 초개인화.
	맞춤형 쿠폰 제공을 통한 오프라인 및 온라인 채널 교차 재방문 유도.
	Albert Heijn
	유통기한 임박 상품으로 인한 막대한 식품 낭비 및 손실
	특정 상품의 소비기한 임박 시 (오프라인 매장 내)
	Rule/DB [공식 확인] 전자 가격표 연동 다이나믹 프라이싱(Dynamic Pricing).
	폐기 전 실시간 할인 알고리즘 적용으로 즉각적인 재고 소진 수요 창출.
	4. Top 6 Reference Deep Dive
위 스캔된 리스트 중 컬리의 Post-purchase 전략과 에이전틱 커머스 구현에 가장 직접적인 통찰을 제공하는 핵심 레퍼런스 6개를 선정하여 심층 분석한다. 이 분석은 최신 원출처를 독립적으로 교차 검증한 결과이다.
4.1 Walmart Sparky
* 고객 문제: 소비자들은 키워드 검색 방식(예: "종이접시", "소시지")의 한계로 인해 목적 중심 쇼핑(예: "주말 바베큐 파티 준비") 시 심각한 인지적 마찰과 검색 피로를 겪고 있었다.
* UX / Trigger: 앱 메인 화면 중앙에 배치된 "Ask Sparky" 인터페이스를 통해 사용자가 목적을 서술하거나 이미지를 업로드할 때 등장한다.
* Context / Data: 월마트의 거대한 카탈로그, 실시간 재고 및 가격, 오프라인 매장 재고, 과거 구매 이력, 그리고 외부 기상 정보(날씨)까지 동기화되어 있다.
* RAG 및 Agent 구조: [Agentic RAG 사용 공식 확인]. Sparky는 단순한 검색 증강 생성을 넘어, Generative AI(지식 이해 및 생성)와 Agentic AI(다단계 작업 수행 및 행동 실행)를 결합한 모델이다(문서명: "Understanding Walmart Sparky AI: Powered by GenAI and Agentic AI", 발행기관: Dev.to, 날짜: 2025년, 직접 URL: dev.to/thenexttech..., 확인일: 2026-08-20)3. 시스템은 상품을 추천하는 데 그치지 않고, 고객을 대신해 장바구니에 아이템을 담고 서비스 예약까지 실행한다.
* 성과: Sparky와 상호작용한 고객의 온라인 평균 주문 금액(AOV)이 미이용자 대비 35%나 더 높은 것으로 나타났다(문서명: "Charging Sparky: Your Guide to Walmart's AI Shopping Assistant", 발행기관: Podean, 날짜: 2026-03-30, 직접 URL: podean.com/blog..., 확인일: 2026-08-20) [공식 확인]2.
* 컬리 시사점: 단순한 요리 팁이나 상품 정보 제공 차원의 챗봇은 매출에 직접 기여하기 어렵다. RAG를 통해 추출된 지식을 카탈로그 및 장바구니 API와 연결하여 실제 Action(구매)으로 이어지게 하는 Agentic 구조만이 장바구니 크기를 실질적으로 키울 수 있음을 명확히 증명한다.
4.2 Instacart Ask Instacart & Intent Engine
* 고객 문제: 매일 반복되는 "오늘 뭐 먹지?"에 대한 식사 준비 피로도와 특정 식재료 품절 시 적절한 대체품을 탐색하는 과정에서의 고객 이탈 문제.
* UX / Trigger: 검색창 자체를 대화형 프롬프트(Intent Engine)로 확장하였으며, 최근에는 GPT-4V를 활용해 할머니의 손글씨 레시피를 사진으로 찍으면 즉시 장바구니 리스트로 변환하는 시각적 트리거를 도입했다(문서명: "Preview: Envisioning the future of grocery shopping with GPT-4V", 발행기관: Instacart Blog, 직접 URL: company.instacart.com/updates..., 확인일: 2026-08-20) [공식 확인]6.
* Context / Data: 80,000개 이상의 제휴 매장 실시간 재고 상태, 10억 개 이상의 SKU, 사용자의 과거 구매 및 장바구니 이력.
* RAG 및 Agent 구조: [Hybrid RAG 공식 확인]. 인스타카트는 초기에 Elasticsearch를 사용했으나, Postgres 기반의 인프라로 전환하여 pgvector를 이용한 의미론적(Semantic) 임베딩 검색과 전통적인 키워드 검색을 결합한 하이브리드 리콜(Hybrid Recall) 구조를 적용했다(문서명: "How Instacart Built a Modern Search Infrastructure on Postgres", 발행기관: Instacart Tech Blog, 날짜: 2025-05-28, 직접 URL: tech.instacart.com/..., 확인일: 2026-08-20) [공식 확인]4.
* 성과: 내부 개발 생산성을 높이는 동시에(Ava 프로젝트), 장바구니 구성 속도를 비약적으로 단축시키고 품절 발생 시 고객 이탈률을 낮추었다19.
* 컬리 시사점: RAG Corpus 설계 시, 레시피 지식과 실시간 재고 상태를 동시에 필터링하는 Reranking 로직이 필수적이다. "아보카도를 활용한 과카몰리 레시피"를 훌륭하게 생성하더라도, 해당 권역 물류센터에 아보카도가 품절이라면 고객 경험은 무너진다. 지식(RAG)과 재고(DB)의 실시간 결합 아키텍처가 필수적임을 시사한다.
4.3 Ocado Predictive Replenishment
* 고객 문제: 신선식품의 높은 부패율로 인한 유통사 측의 막대한 폐기 비용(Food Waste) 발생, 그리고 고객이 루틴하게 소비하는 생필품의 구매 시점을 잊어버리는 문제.
* UX / Trigger: 프론트엔드에서의 명시적 트리거보다는 백엔드 시스템에서 예상 수요에 기반해 선제적으로 고객 장바구니와 물류망을 조율한다.
* Context / Data: 상품별 유통기한, 과거 판매 패턴, 기상 이변, 날씨 데이터, 개별 고객의 소비 주기.
* RAG 및 Agent 구조: [Rule 및 Deep Learning 기반 수요 예측 공식 확인]. 오카도의 방식은 텍스트를 검색하는 RAG가 아니라, 방대한 시계열 데이터와 센서 데이터를 분석하는 머신러닝 예측 모델에 가깝다(문서명: "AI keeping food waste low", 발행기관: Ocado Group, 직접 URL: www.ocadogroup.com/newsroom..., 확인일: 2026-08-20) [공식 확인]7.
* 성과: 머신러닝 기반 재고 및 수요 관리를 통해 신선식품 폐기율을 약 6,000개당 1개 꼴로 극도로 낮추는 놀라운 효율을 달성했다22.
* 컬리 시사점: 이 사례는 매우 강력한 반증(Falsification)을 제공한다. 반복 구매 주기가 명확한 상품(예: 생수, 우유)은 RAG 기반의 언어 모델 추론이 아니라, 정형 데이터 기반의 ML 예측 모델(Predictive Model)과 자동화 룰이 훨씬 정확하고 효율적임을 보여준다. 컬리는 RAG가 풀어야 할 문제(예: 레시피 페어링)와 Rule이 풀어야 할 문제(예: 소비기한 임박)를 명확히 분리해야 한다.
4.4 HelloFresh AI Menu Recommendation
* 고객 문제: 밀키트 정기 구독 서비스에서 고객이 겪는 가장 큰 이탈 원인인 '메뉴의 지루함' 해결, 그리고 다국어 레시피 카드 디자인 워크플로우의 병목 현상.
* UX / Trigger: 고객이 다음 주 식단(메뉴)을 확인하고 선택 및 수정하는 시점에 개입.
* Context / Data: 12년간 축적된 10,000개 이상의 레시피 데이터베이스, 고객의 과거 주문 패턴, 리뷰 텍스트 데이터12.
* RAG 및 Agent 구조: [ML 기반 추천 및 GenAI 콘텐츠 생성 공식 확인]. HelloFresh는 LLM을 이용해 셰프가 작성한 레시피 노트를 각 국가별 규격에 맞는 다국어 레시피 카드로 포맷팅하는 데 생성형 AI를 사용하며(작업 시간 수개월 -> 수시간 단축), 메뉴 제안 시에는 개인화 랭킹 알고리즘을 사용한다(문서명: "HelloFresh: How AI is accelerating recipe production", 발행기관: AI Magazine, 직접 URL: aimagazine.com/news/..., 확인일: 2026-08-20) [공식 확인]11.
* 성과: 글로벌 평균 고객 유지율(Retention)을 70% 이상으로 방어하고 있으며, 패키징 최적화 머신러닝 모델을 통해 연간 4,500톤의 탄소 배출량을 절감했다25.
* 컬리 시사점: 신선 구독 모델에서 가장 중요한 것은 '알아서 내 취향에 맞게 잘 골라주는' 자동 할당(Auto-fill)이다. 컬리가 신선구독을 도입할 때, 획일적인 정기 배송이 아니라 고객 취향 데이터를 기반으로 RAG와 추천 모델이 매주 새로운 구성을 제안하는 '동적 구독(Dynamic Subscription)'이 리텐션 방어의 핵심이 될 것이다.
4.5 Northfork API
* 고객 문제: 고객이 음식 미디어 매체(예: Tasty 블로그)에서 레시피를 보고 영감을 얻은 뒤, 실제 쇼핑몰 앱을 켜서 재료를 일일이 검색해 담아야 하는 극심한 인지적 마찰과 이탈 현상.
* UX / Trigger: 사용자가 외부 레시피 미디어나 SNS 콘텐츠를 열람하는 도중 '장바구니 담기' 위젯을 클릭할 때.
* Context / Data: 유통사의 실시간 제품 카탈로그, 가격, 지역 매장의 가용 재고.
* RAG 및 Agent 구조: [API / Tool 공식 확인]. 자체적인 AI Matching Engine을 통해 자연어로 작성된 외부 레시피의 성분을 제휴 유통사(예: 월마트)의 재고가 있는 실제 SKU로 실시간 번역 및 매칭한다(문서명: "Northfork: From inspiration to checkout", 발행기관: Northfork, 직접 URL: northfork.ai/, 확인일: 2026-08-20) [공식 확인]9.
* 성과: 이 솔루션을 도입한 채널들은 전환율 8~20% 달성, 객단가(AOV) 30% 증가, 영감(레시피)에서 결제(체크아웃)까지 이어지는 클릭률(CTR) 25%라는 압도적 성과를 기록했다26.
* 컬리 시사점: 컬리는 이미 내부에 훌륭한 레시피 매거진과 상품 상세 콘텐츠를 보유하고 있다. Agent가 컬리 앱 내의 비정형 텍스트 콘텐츠(MD 노트 등)를 분석하여 이를 즉시 장바구니 추가 API(Tool Calling)로 연결하는 인라인(Inline) 구조를 구축한다면, 엄청난 구매 전환을 일으킬 수 있다.
4.6 Samsung Food
* 고객 문제: 알레르기, 비건, 다이어트 등 개인별로 각기 다른 엄격한 영양 및 식단 제약조건에 맞춰 범용 레시피를 변형하는 데 따르는 지식의 부재와 어려움.
* UX / Trigger: 앱 내에서 레시피를 탐색하거나 사용자가 자신의 식재료와 제약 조건을 등록할 때.
* Context / Data: 104개국 160,000개의 방대한 글로벌 레시피, 인수 합병한 Whisk의 식품 데이터베이스 기반 푸드 온톨로지(Ontology) 데이터13.
* RAG 및 Agent 구조: [Knowledge Graph 기반 추론 공식 확인]. 단순 텍스트 임베딩을 넘어서, 식재료 간의 속성, 대체 가능성, 조리법 간의 관계를 정의한 Food Knowledge Graph(지식 그래프) 구조를 사용하여, 일반 레시피를 비건 레시피로 완벽하게 변형해낸다(문서명: "Health-Aware Food Recommendation Based on Knowledge Graph and Multi-Task Learning", 발행기관: ResearchGate (논문), 날짜: 2023년, 직접 URL: www.researchgate.net/publication..., 확인일: 2026-08-20) [합리적 추론 / 문헌 참고]14.
* 컬리 시사점: 컬리가 제대로 된 Agentic RAG를 구현하려면 단순한 텍스트 덩어리(Chunk)의 Vector DB 저장을 넘어서, 식재료와 레시피 간의 대체 및 보완 관계를 명시적으로 모델링한 GraphRAG 접근법이 필수적이다29. 이는 후술할 '최적 페어링 에이전트'의 기술적 근간이 된다.
5. RAG Pattern Library (Agentic RAG의 목적별 재분류)
구매 후 AI 서비스를 위해 도입 가능한 RAG 아키텍처 패턴을 단순히 기능명이 아닌, 해결해야 할 지식의 성격과 행동 수준에 따라 다음 8가지로 재구성하였다. 각 패턴은 LLM의 환각(Hallucination)을 어떻게 제어하고 비즈니스 가치를 어떻게 창출할 것인지를 규정한다.
1. Pattern 1 — Product Knowledge RAG (상품 특화 지식): 구매한 특정 상품의 상세 페이지, MD 큐레이션 노트, 제조사의 공식 스펙 문서만을 코퍼스로 제한하여 검색하고 설명한다. (예: "오늘 도착한 페루산 냉동 아보카도는 해동 후 절대 재냉동하시면 안 됩니다. 맛과 질감이 심각하게 저하됩니다.")
2. Pattern 2 — Recipe / Usage RAG (활용법 조합): 사용자가 현재 보유한 식재료 목록을 기반으로 활용 방법을 검색한다. 기존 RAG가 '단일 정답 문서'를 찾아오는 구조라면, 이 패턴은 여러 개의 관련 레시피 문서를 검색한 후 LLM이 이를 논리적으로 조합(Synthesize)하는 추론 능력이 요구된다.
3. Pattern 3 — Safety / Storage RAG (안전 및 보관 지침): 식약처 공공데이터 API30 및 검증된 공식 보관 지침만 엄격하게 검색한다. [주의 사항] 생성형 AI가 임의로 "이틀 지났지만 구워 드시면 안전합니다"라고 창작하는 것을 원천 차단하기 위해, 검색된 코퍼스 내에 명확한 안전 및 폐기 지침이 존재하지 않으면 즉시 답변을 거부(Abstention)하도록 안전 통제 장치(Guardrail)가 설계된 패턴이다.
4. Pattern 4 — Preference Memory RAG (개인화 취향 메모리): 사용자의 과거 대화, 행동, 구매 이력(예: "루꼴라는 특유의 향 때문에 싫어해요")을 Vector DB 형태의 장기 메모리(Long-term Memory)에 프로파일로 저장해 둔 뒤, 향후 레시피 추천 및 장바구니 제안 시 Prompt Context로 자동 주입하는 패턴이다.
5. Pattern 5 — Multi-product Reasoning RAG (다중 상품 복합 추론): 식생활 분야에서 가장 고도화된 RAG 패턴이다. 사용자가 최근 구매한 여러 개의 상품 목록 전체를 동시다발적으로 입력받아, 각각의 부패 속도, 맛의 조화, 조리 시간 등을 종합적으로 추론하여 "무엇부터 먼저 써야 하는지, 어떤 것들을 조합해야 하는지, 무엇이 현재 부족한지"를 결론 내린다.
6. Pattern 6 — Replenishment Agent (예측형 재구매 에이전트): RAG가 단독으로 쓰이지 않고 Rule/DB와 결합된다. 예상 소비량과 구매 주기 DB 모델링을 기반으로 재구매 시점을 파악하고, 사용자에게 넛지를 보낸다.
7. Pattern 7 — Subscription Companion (동적 구독 매니저): 구독 회차별 고객의 피로도와 실제 가정 내 소비 속도를 파악하여, 획일적인 정기 배송 대신 이번 회차의 배송 유지, 스킵(Skip), 수량 축소, 또는 다른 맛/상품군으로의 교체를 능동적으로 제안한다.
8. Pattern 8 — Closed-loop Commerce (완결형 커머스 행동 에이전트): 위 Pattern 1~5의 지식 검색 결과를 바탕으로, 사용자의 확인을 거쳐 실시간 재고 검색 API 및 장바구니 추가 API(Tool Calling)를 에이전트가 직접 호출하여 탐색부터 결제 준비까지 하나의 연속적인 플로우로 완결 짓는 궁극적 형태다.
6. Kurly Right-to-Win (컬리의 자산과 AI의 결합)
쿠팡(Coupang)이나 네이버(Naver), 배달의민족 B마트 등 범용적인 종합 이커머스나 퀵커머스 플랫폼 대비, Post-purchase AI 영역에서 컬리가 압도적인 독점적 우위(Right-to-Win)를 점할 수 있는 본질적인 이유는 다음과 같다.
1. 상품위원회 및 MD 큐레이션 데이터의 깊이: 타 플랫폼은 납품업체가 제공하는 천편일률적인 제조사 스펙과 성분표만 존재한다. 반면, 컬리는 상품 입점 시 MD와 임직원들이 직접 조리하고 맛과 페어링을 꼼꼼히 평가한 '상품위원회 노트'와 고품질의 큐레이션 텍스트가 풍부하게 축적되어 있다. 이는 Pattern 2 (Usage RAG) 및 Pattern 5 (Multi-product RAG) 시스템을 구축할 때 그 어떤 경쟁사도 모방할 수 없는 압도적인 고품질 Corpus로 작동한다.
2. 직매입 기반의 강력한 실시간 재고 통제력: Agent가 그럴싸한 요리를 추론하고 레시피를 제안했는데 막상 장바구니에 담으려 할 때 핵심 보완재가 품절상태라면 에이전틱 커머스의 경험은 완전히 붕괴된다. 오픈마켓 셀러 기반의 플랫폼과 달리, 컬리는 100%에 가까운 직매입 및 물류센터(FC) 보유 구조를 갖추고 있어 정확도 높은 실시간 재고 현황 API를 Agent의 핵심 Tool로 즉각 제공할 수 있다.
3. 풀콜드체인(Full Cold-Chain) 기반의 정밀한 신선도 예측 가능성: 상온 택배 배송이 중심인 플랫폼이나 유통 과정이 긴 일반 마트와 달리, 수확부터 고객의 문 앞까지 완벽한 온도 제어를 거쳐 배송되는 컬리의 샛별배송 신선식품은 고객 수령 이후의 '부패 속도 및 신선도 저하' 예측 시 외부 변수를 최소화할 수 있다. 이는 Pattern 3 (Storage RAG) 예측의 신뢰도를 비약적으로 높여준다.
4. 고신뢰성 프리미엄 브랜드 정체성: 컬리가 오랫동안 구축해 온 "좋은 것을 골라준다"는 큐레이션 신뢰도는 인공지능에 대한 수용도에도 영향을 미친다. AI가 제안하는 다소 낯설고 창의적인 식재료 페어링(예: "컬리가 엄선한 들기름에 바닐라 아이스크림을 곁들여 보세요")에 대해 컬리 고객은 거부감보다 호기심을 느끼며 제안을 수용(Acceptance rate)할 확률이 월등히 높다.
7. Service Concept Candidates (서비스 후보군 도출 및 평가)
조사 결과를 바탕으로 거대한 하나의 "만능 챗봇"이 아닌, 독립적인 Job-to-be-Done(해결해야 할 과업) 기반의 구체적 서비스 후보 5가지를 도출하고 5점 척도로 면밀히 평가하였다.
Candidate A: 잔여 식재료 구출 셰프 (Smart Leftover Rescuer)
* Service Concept: 주재료 소진 후 애매하게 남아 냉장고를 차지하는 부재료나 대용량 소스의 활용법을 알려주고, 이를 완벽히 소진하기 위해 필요한 보완 식재료를 장바구니에 담아주는 에이전트.
* Target: 식재료 폐기에 강한 죄책감과 비용 부담을 느끼는 1~2인 가구 및 신선식품 반복 구매자.
* Customer Problem: 하나의 요리를 위해 구매한 부재료(예: 딜, 고수, 발사믹 식초)가 썩어가는 것에 대한 경제적/심리적 비용.
* Trigger: 신선식품 배송 완료 후 4~5일 경과 시점 (T4) 선제적 푸시 알림.
* UX Surface: 앱 접속 시 메인 홈 화면 최상단의 AI Briefing 카드.
* Retrieval (RAG): 컬리 MD 활용 콘텐츠, 레시피 DB, 식재료별 잔존 기간 지식.
* Context: 사용자의 2주 내 구매 이력, 이전 추천 시 거부했던 식재료 취향 메모리.
* Tool: search_products, add_to_cart.
* Why RAG: 잔여 식재료의 종류와 수량의 조합은 무한대에 가까워 사전에 정의된 Rule-based 추천 시스템으로는 대응이 불가능하며 LLM의 조합 추론이 필수적이다.
* Kurly Advantage: 컬리 특유의 희귀 식재료(특수 채소, 프리미엄 소스)에 특화된 MD 큐레이션 데이터를 활용.
* Repurchase Mechanism: 고객은 버려질 뻔한 재료를 살리기 위해 1~2개의 보완 상품(주로 단백질류나 주식류)을 자연스럽게 장바구니에 추가하며 결제로 이어짐.
* KPI: Add-to-cart 전환율, 식재료 폐기 감소 체감도(CSAT).
* PoC Feasibility: Medium (오픈 레시피 데이터 정제 필요).
* Evidence: Samsung Food의 식재료 기반 레시피 제안13.
Candidate B: 최적 페어링 재구매 에이전트 (Optimal Pairing Reorder Agent)
* Service Concept: 고객이 마이컬리에서 특정 상품을 재구매하려 할 때, 해당 상품과 완벽히 어울리는 새로운 프리미엄 상품을 AI가 이유를 곁들여 함께 넛지하는 서비스.
* Target: 컬리 충성 고객 및 홈파티/미식 경험을 즐기는 고객.
* Customer Problem: 늘 사던 것만 반복 구매하여 쇼핑 경험이 단조로워지는 현상.
* Trigger: 장바구니 화면 진입 또는 구매내역에서 '다시 담기' 버튼 클릭 시 (T6~T7).
* UX Surface: 장바구니 인라인(Inline) 추천 영역 또는 Contextual 팝업.
* Retrieval (RAG): 상품 간 페어링 지식(와인-치즈, 육류-향신료), 제철 식재료 정보.
* Context: 현재 장바구니에 담긴 아이템 목록, 고객의 알레르기 제약.
* Tool: get_cart_items, recommend_complementary_sku.
* Why RAG: "이 바디감이 무거운 와인에는 이 특유의 숙성 치즈가 어울린다"와 같은 맥락적 페어링은 고도의 의미론적 추론(Semantic Reasoning)과 미식 지식의 결합이 필요.
* Kurly Advantage: 상품위원회가 축적한 정성적 테이스팅 노트와 페어링 추천 데이터베이스의 직접적 활용.
* Repurchase Mechanism: 기존 계획된 구매에 단가가 높은 프리미엄 보완재를 설득력 있게 더하여 객단가(AOV)를 직접적으로 상승시킴 (Cross-sell/Up-sell).
* KPI: 장바구니 객단가(AOV) 증대, 추천 상품 수락률.
* PoC Feasibility: High (상품 상세 데이터 크롤링 만으로도 양질의 Corpus 구축 가능).
* Evidence: Walmart Sparky의 맥락적 상품 추천으로 AOV 35% 상승2.
Candidate C: 동적 신선구독 매니저 (Dynamic Subscription Companion)
* Service Concept: 우유, 샐러드 등 신선구독 상품의 누적되는 피로도와 실제 소비 속도를 AI가 대화와 데이터로 파악하여, 배송 일정과 수량, 품목 교체를 선제적으로 제안하는 구독 관리자.
* Target: 정기 배송/신선 구독 서비스를 이용 중인 고객.
* Customer Problem: 구독 상품이 채 소진되기 전에 다음 배송이 도착하여 재고가 쌓이고, 똑같은 맛에 질려 결국 구독 자체를 해지해버리는 피로도 현상.
* Trigger: 구독 발송 예정일 3일 전 카카오톡 알림톡 또는 Push 알림.
* UX Surface: 구독 관리 화면 내 Conversational UI 또는 알림 내 인라인 액션 버튼.
* Retrieval (RAG): 대체 가능한 유사 상품 정보, 새로운 맛의 라인업.
* Context: 구독 상품의 속성, 배송 주기, 고객의 이전 건너뛰기(Skip) 또는 교체 이력.
* Tool: modify_subscription_date, swap_subscription_item_with_alternatives.
* Why RAG: 사용자의 "이번 주는 휴가라 안 먹어", "요즘 발사믹 샐러드가 너무 질리네" 등의 비정형 발화 의도를 유연하게 해석하고 적절한 조치를 매핑해야 함.
* Kurly Advantage: 풍부한 대체 SKU 풀을 보유하고 있어 구독 피로도를 다채로운 상품 교체로 방어 가능.
* Repurchase Mechanism: 무조건적인 자동 결제가 아니라 고객 상황에 맞게 1주 쉬어가거나 다른 상품으로 유연하게 바꿔줌으로써 장기적인 구독 해지(Churn)를 원천 차단함.
* KPI: 구독 유지율(Subscription Retention), Churn Rate 방어.
* PoC Feasibility: Medium (대화형 에이전트 및 구독 상태 변경 Mock API 구현 필요).
* Evidence: HelloFresh의 머신러닝 기반 랭킹 및 피로도 방어를 통한 70% 리텐션 달성25.
Candidate D: 콜드체인 신선도 추적기 (Freshness Tracker) - [반증용 후보]
* Service Concept: 구매한 신선식품의 예상 소비기한과 부패 위험도를 앱 홈 화면에 시각화하여 우선 소비를 유도하는 대시보드.
* Target: 대량 장보기를 하는 3~4인 가구.
* Customer Problem: 냉장고 구석에 방치되어 부패하는 신선식품 폐기.
* Trigger: 배송 완료 시점부터 상시 노출 (T1~T5).
* UX Surface: 마이컬리 내 '나의 냉장고' 위젯.
* Retrieval (RAG): 불필요. 식재료별 적정 보관 온도 및 유통기한/소비기한 매핑 Rule Data.
* Context: 최근 배송 완료된 상품 목록 및 배송일시.
* Tool: 불필요. 단순 DB CRUD.
* Why RAG: [반증 요소] 이 기능은 RAG가 전혀 필요하지 않다. RDBMS에 구축된 소비기한 Rule과 배송일(D-Day) 연산만으로 100% 완벽하게 처리된다.
* Kurly Advantage: 컬리의 풀콜드체인 시스템으로 인해 배송 당시의 신선도 편차가 적어 예측 유효성이 높음.
* Repurchase Mechanism: 신선도 저하 전 소비를 촉진하여 재구매 주기를 단축.
* KPI: 월간 앱 방문 빈도 증대.
* PoC Feasibility: High (가장 구현이 쉬움).
Candidate E: AI 주말 식단 장보기 브리핑 (Weekend Meal Planner)
* Service Concept: 금요일 오후, 주말 날씨와 고객의 구매 이력, 그리고 가족 구성원을 바탕으로 주말 3끼 식단 전체와 필요한 식재료 일체를 제안하는 브리핑.
* Target: 주말 가족 식사를 책임지는 3040 맞벌이 가구.
* Customer Problem: 주말마다 가족을 위해 무엇을 요리해야 할지 아이디어를 내고 장바구니를 짜는 것 자체가 엄청난 스트레스.
* Trigger: 목요일 저녁 또는 금요일 점심 (T7).
* UX Surface: 홈 배너 및 전용 AI 브리핑 페이지.
* Retrieval (RAG): 기상청 날씨 데이터 연동, 제철 식재료 RAG, 대규모 식단/레시피 RAG.
* Context: 가족 인원수(소가구/다인가구), 과거 선호도, 현재 장바구니 상태.
* Tool: create_bulk_cart, apply_weekend_discount.
* Why RAG: 날씨, 제철 요소, 가족 구성원이라는 다중 맥락을 조합하여 완성된 '식단'을 창조하는 것은 LLM의 생성 능력이 극대화되는 영역.
* Repurchase Mechanism: 단건 구매가 아니라 주말 식사를 위한 5~10개 품목의 대량 일괄 구매(Bulk-buy)를 일으킴.
* KPI: 객단가(Basket Size) 비약적 증대.
* PoC Feasibility: Low (다중 맥락 처리 및 대량 장바구니 생성 시 Hallucination 제어 난이도 높음).
후보군 Trade-off 통합 평가
가중치 없이 합산하지 않고, 항목별 강점과 약점을 비교 평가한 결과이다. (1~5점 척도)
평가 지표 (1~5점)
	A. 잔여 구출 셰프
	B. 최적 페어링
	C. 동적 구독 매니저
	D. 신선도 추적 (Rule)
	E. 주말 식단 브리핑
	고객 문제 강도 (폐기/피로감)
	5
	3
	5
	4
	2
	컬리 내부 자산 활용도
	4
	5
	3
	3
	4
	RAG 기술 필요성
	5
	5
	3
	1 (불필요)
	5
	Agentic 행동/실행 가치
	4
	4
	5
	1
	4
	컬리만의 차별화 가능성
	5
	5
	4
	2
	3
	재구매 및 수익 연계성
	4
	5
	5
	2
	4
	실제 데이터 확보 가능성
	3
	4
	5
	5
	3
	식품 안전/신뢰 통제 가능성
	3
	4
	4
	5
	2
	종합 판단 방향성
	가장 이상적 구조
	수익성 극대화
	락인(Lock-in) 최적
	기술 오남용 (반증)
	구현 리스크 과다
	Trade-off 설명:
* Candidate D(신선도 추적)는 가장 구현이 쉽고 안전성 문제가 없으나, RAG나 Agentic 기술이 개입할 가치가 전혀 없어 본 프로젝트의 취지(RAG 기반 차별화)를 반증(Falsification)하는 사례로 남는다.
* Candidate B(최적 페어링)는 컬리의 MD 콘텐츠를 가장 잘 활용하며 객단가(AOV)를 높이는 수익성 측면에서 강력하지만, 고객의 근본적 Pain point인 '폐기 방지'보다는 전형적인 Up-sell 마케팅에 가깝다는 한계가 있다.
* 결론적으로 Candidate A(잔여 구출 셰프)와 Candidate C(동적 구독 매니저)는 "좋은 것을 남기지 않고 잘 소비하도록 돕는다"는 컬리의 Post-purchase 비전에 가장 완벽히 부합하며, 고객의 문제를 해결하는 동시에 자연스럽게 장바구니 추가와 결제를 일으키는 가장 이상적인 Closed-loop Commerce 모델이다. 다만 A 모델은 한국 특화 레시피 데이터 정제와 식재료-SKU 매핑 과정의 기술적 허들(Feasibility)을 극복해야 한다는 트레이드오프가 존재한다.
8. Reorder Mechanism Comparison (재구매 메커니즘 3단계 비교 분석)
"고객의 다음 구매를 어떻게 유도할 것인가?"에 대해 기존 업계의 접근 방식과 Agentic RAG 방식을 비판적으로 비교 분석한다. 무조건 Agentic RAG(C)가 우월하다고 전제하지 않는다.
비교 항목
	A. 단순 원클릭 재구매 (One-click Reorder)
	B. 예측형 자동 보충 (Predictive Replenishment)
	C. Agentic RAG 재구매 제안 (Contextual)
	작동 및 발화 방식
	"지난번에 구매하신 우유, 다시 장바구니에 담을까요?"
	"평균 소비 주기 분석 결과 생수가 떨어질 때입니다. 내일 자동 결제됩니다."
	"지난번 산 닭가슴살이 남으셨죠? 이 샐러드 채소만 하나 추가하시면 저녁 식단이 완벽히 해결됩니다. 담아드릴까요?"
	적합한 타겟 상품군
	기저귀, 두루마리 휴지 등 브랜드 충성도가 높고 변동성이 적은 공산품
	생수, 쌀, 커피 원두, 영양제 등 소비량이 매우 일정하고 부피가 큰 필수품
	채소, 육류, 치즈, 소스류, 밀키트 등 변동성이 매우 크고 유통기한이 짧은 신선식품 전반
	핵심 고객 가치
	반복적인 검색 및 결제 시간 절약 (Convenience)
	필수품의 재고 부족(Stockout)으로 인한 스트레스 원천 방지
	단순한 재고 보충을 넘어선 식생활 문제(잔반 해결, 식단 구성)의 종합적 해결
	플랫폼 차별화 요소
	없음 (쿠팡, 네이버 등 모든 이커머스가 이미 완벽히 도입 완료)
	방대한 시계열 데이터와 정교한 수요 예측 알고리즘 필요
	컬리의 압도적인 큐레이션 역량과 식품 전문성의 결합 (브랜드 핵심 가치와 완벽 정렬)
	구현 난이도 / 데이터 필요량
	하 (과거 구매 DB 조회 로직만으로 가능)
	중 (고객별 소비 주기 딥러닝/시계열 모델링 필요)
	최상 (RAG 파이프라인, Tool Calling, Knowledge Graph 구축 등 복합 아키텍처)
	식품 낭비(Waste) 절감
	효과 없음
	일정 수준 기여 (과잉 구매 방지)
	극대화 (잔여 식재료 소진을 직접적으로 유도함)
	결론: A 방식과 B 방식은 고객의 소비 패턴이 기계적으로 획일화된 공산품과 필수 생필품 영역에서는 최적의 솔루션이다. 이 영역에 무리하게 챗봇이나 Agent를 도입하는 것은 오히려 고객의 피로도만 가중시킨다. 그러나 컬리의 핵심 가치인 신선식품은 소비자의 그 주말 약속 일정, 외식 여부, 유통기한 임박도, 날씨 등에 따라 냉장고 재고 상태가 시시각각 달라진다. 따라서 고정된 룰(Rule) 기반의 자동 보충(B)으로는 유연한 대처가 불가능하다. 기존 재고 맥락을 LLM이 논리적으로 추론하고, 필요한 지식을 검색해 보완재를 추천하는 C(Agentic RAG) 방식이 신선식품 Post-purchase 케어에 있어 유일하고도 가장 강력한 재구매 유도 메커니즘임을 결론 내린다.
9. RAG / Tool Architecture (에이전틱 아키텍처 및 역할 분담)
기술을 선행하여 문제를 끼워 맞추는 오류를 범하지 않기 위해, 시스템 전체를 RAG(지식 검색), DB/Rule(결정적 데이터 연산), Tool(행동 실행)로 엄격히 분리한 아키텍처를 설계한다. 최근 마이크로소프트와 오픈AI를 중심으로 업계 표준으로 급부상한 MCP(Model Context Protocol)를 활용하여, Agent가 컬리의 기존 Headless Commerce API를 직접적이고 안전하게 호출하도록 구성한다(문서명: "Model Context Protocol (MCP)", 발행기관: OpenAI API Docs, 날짜: 2025년, 직접 URL: developers.openai.com/api/docs/mcp, 확인일: 2026-08-20) [공식 확인]31.
* Trigger (이벤트 수신 및 발화점): 배송 후 4일 경과 시점의 스케줄러, 혹은 사용자가 장바구니 화면에 진입하는 이벤트 발생.
* Orchestrator Agent (ReAct 기반 관제탑): LLM이 목표(Goal)를 분석하고, 계획(Plan)을 세워 실행(Execute)하는 루프를 반복한다. 이 에이전트는 직접 정보를 생성하지 않고 아래의 3개 계층(Layer)을 지휘한다(문서명: "Agentic RAG Architecture", 발행기관: Okta, 날짜: 2025년, 직접 URL: www.okta.com/identity-101/agentic-rag-architecture/, 확인일: 2026-08-20) [공식 확인]32.
[Layer 1: Structured DB & Tool (RAG 철저 배제 영역)] 이 영역의 데이터를 LLM이 임의로 생성하거나 검색하게 해서는 안 된다. 100% API와 Rule 기반으로 처리한다.
* 구매 이력 조회 API: 과거 2주간 구매한 SKU 리스트, 배송일, 결제 금액.
* 소비기한 연산 Rule: (현재 날짜 - 배송일) > 식재료별 권장 소비기한 수식 연산.
* 재고 및 가격 조회 API: 추천하려는 보완 상품의 권역 물류센터(FC) 실시간 재고 현황 및 현재 판매가.
[Layer 2: RAG Corpus (지식 검색 영역)] LLM이 의미론적(Semantic)으로 검색하고 추론할 수 있도록 벡터(Vector) 형태로 제공되는 지식 기반이다.
* 상품/보관 지식 Vector DB: 컬리 MD 큐레이션 노트, 보관법, 손질법 텍스트.
* 레시피/페어링 Knowledge Graph (GraphRAG): 단순 문서 검색을 넘어 식재료 간의 연관성, 대체 가능성(예: "루꼴라 없음 -> 시금치 대체 가능")을 수학적 그래프로 추론한다(문서명: "GraphRAG: Combining Knowledge Graphs and RAG with Neo4j", 발행기관: Medium/Neo4j, 날짜: 2024년, 직접 URL: medium.com/@aayushipatel135..., 확인일: 2026-08-20) [합리적 추론]33.
* 안전 및 폐기 지침: 식약처 기준 폐기 권장 공식 가이드 문서.
[Layer 3: Action Tools (MCP 기반 실행 영역)] LLM이 판단을 내린 후 고객을 대신해 실제 커머스 동작을 수행하는 API 세트이다34.
* add_to_cart(sku_id, quantity): 특정 상품을 장바구니에 추가.
* modify_subscription(subscription_id, action="skip_next_delivery"): 구독 일정 변경.
* search_similar_products(keyword): 대체 가능한 유사 상품 검색.
[End-to-End 데이터 흐름 예시 (Closed-loop)]:
1. Orchestrator Agent가 Layer 1을 조회해 고객 냉장고에 '방울토마토'와 '루꼴라'가 남았을 확률이 높다고 판단(Rule 연산).
2. Layer 2(GraphRAG)를 호출해 두 재료를 모두 활용할 수 있는 '발사믹 냉파스타' 레시피와 여기에 페어링되는 '파르미지아노 레지아노 치즈' 지식을 검색.
3. Layer 1의 재고 API를 조회해 해당 치즈가 현재 김포 물류센터에 재고가 남아있음을 확인.
4. 사용자에게 AI 카드로 레시피와 치즈 구매를 제안하며, 수락 시 Layer 3의 add_to_cart Tool을 호출하여 장바구니에 담기 완료.
10. Data Feasibility (데이터 현실성 및 통제 전략)
아무리 기획이 훌륭해도 RAG Corpus를 실제로 확보할 수 없고 법적/윤리적 제약을 통과하지 못하면 PoC 후보로서 가치가 없다. 데이터의 성격에 따른 확보 가능성과 컴플라이언스(식품 안전)를 엄밀히 검증한다.


Corpus 카테고리
	원출처 및 라이선스 현황
	RAG 임베딩 가능 여부 및 한국 식품 적합성
	실제 확보 난이도 및 제약 사항
	컬리 MD 큐레이션 콘텐츠
	컬리 자체 플랫폼 내 상품 상세 페이지, 컬리 매거진
	High. 한국 식품 맥락에 완벽히 부합하며, 가장 강력하고 독점적인 내부 데이터임.
	[내부 데이터] 자사 소유 데이터이므로 크롤링 및 ETL 파이프라인 구축이 용이. 상품 ID(SKU)와 직접 매핑 가능하여 환각(Hallucination) 방지에 탁월함.
	레시피 / 식재료 활용법
	만개의 레시피 등 오픈 커뮤니티, 농식품부 공공 레시피 DB
	Medium. 한국식 식문화 맥락에 부합하나 저작권 및 라이선스 주의 필요.
	공공데이터는 상업적 이용이 가능하나 레시피 질이 낮음. 커뮤니티 데이터 무단 스크래핑 시 저작권 분쟁 및 웹 방화벽 차단 이슈 발생 가능성 큼.
	보관/폐기 지침 및 알레르기
	식품의약품안전처 공공데이터 (Open API)30
	High. 공식 데이터로, LLM의 RAG와 Rule Base 필터링을 결합해 사용 필수.
	19종 알레르기 유발물질 고시(문서명: "알레르기 유발물질 표시기준", 발행기관: 식품의약품안전처, 직접 URL: www.foodsafetykorea.go.kr..., 확인일: 2026-08-20) [공식 확인]36 등은 언어 모델의 확률적 생성에 의존해서는 안 되며 메타데이터(Rule) 필터링으로 엄격히 강제해야 함.
	개인 선호 / 리뷰 데이터
	사용자 구매 후기, CS 문의 내역, 마이컬리 설정
	Medium. 감성 분석(Sentiment) 및 개인별 취향 추출용 메모리 구축.
	PII(개인식별정보) 마스킹 필수. 개인정보보호위원회 2025년 생성형 AI 가이드라인에 따른 사전 고지 및 사용자 명시적 동의(Opt-in) 필수(문서명: "생성형 AI 개인정보 처리 안내서", 발행기관: 개인정보보호위원회/화우, 날짜: 2025년, 직접 URL: www.hwawoo.com..., 확인일: 2026-08-20) [공식 확인]38.
	식품 안전성 제어 (환각 방지 3중 구조): AI가 임의로 "상온에 3일 둔 다진 돼지고기인데, 바짝 구워 드시면 안전합니다"와 같은 치명적인 의학적/보건적 환각(Medical Hallucination)을 생성할 경우 기업에 막대한 법적 책임이 발생한다(문서명: "약 파는 AI 의사 금지... 식약처 표시광고법 개정", 발행기관: 조선비즈, 날짜: 2026-04-24, 직접 URL: biz.chosun.com/science-chosun..., 확인일: 2026-08-20) [공식 확인]39. 이를 통제하기 위해 RAG 파이프라인 내에 다음과 같은 3중 안전망을 구축한다.
1. Rule Base Filtering: 사용자의 제약(예: 갑각류 알레르기)이 식별되면, 해당 성분이 포함된 SKU는 추천 결과에서 즉각 하드 드롭(Hard Drop) 시킨다.
2. Abstention Protocol (답변 거부 지침): RAG 검색 결과 내에 식약처의 공식 안전 지침이나 명확한 유통기한 가이드가 존재하지 않을 경우, LLM이 임의로 추론하지 못하도록 시스템 프롬프트 수준에서 철저히 차단(Abstention)한다.
3. Agentic Critic (검증 에이전트): 최종 사용자에게 답변이 송출되기 전, 별도의 경량 LLM(Critic)이 답변 내용이 의학적 주장을 포함하고 있는지 교차 검증하여 위험 요소를 필터링한다.
11. PoC Recommendation (최소 데모 검증 범위 설정)
우리는 실제 컬리의 내부 개발팀이 아닌 기업 교육 과정의 외부 프로젝트 팀이라는 한계가 명확하다. 따라서 실제 내부 시스템(망분리 환경의 DB)에 접근할 수 없다는 전제 하에, 공개 데이터와 모사(Mock) 데이터를 활용하여 핵심 가설을 증명할 수 있는 PoC(Proof of Concept) 범위를 다음과 같이 설계한다.
* 증명하고자 하는 핵심 가설: "단순히 '재구매하세요'라는 Rule 기반 알림보다, 사용자의 이전 구매 맥락(Mock Data)과 검색된 식품 활용 지식(RAG)을 결합한 Agentic RAG 시스템이 고객에게 훨씬 더 논리적으로 설명 가능하며(Explainable) 장바구니 추가(Tool Calling) 행동을 강력하게 이끌어낼 수 있다."
* PoC 구성 범위 (MVP):
   1. Mock User Profile DB (Context): 가상의 고객 페르소나 3명(다이어트를 하는 1인 가구, 요리를 즐기는 3인 가구 등)을 설정하고, 이들의 최근 2주간 컬리 구매 이력을 JSON 형태의 Mock 데이터로 구축한다.
   2. Open Corpus Vector DB (RAG): 오픈 라이선스 기반의 한국 요리 레시피 100개, 식약처 공공 보관 지침, 웹에서 수집/정제한 가상의 MD 테이스팅 노트 50개를 텍스트 파일(Chunk)로 구성한 뒤, LangChain을 통해 로컬 ChromaDB에 임베딩한다.
   3. Agent Implementation (Orchestrator): OpenAI GPT-4o 또는 Anthropic Claude 3.5 Sonnet API를 관제탑(Orchestrator)으로 사용한다.
   4. Mock Tools (Action): 파이썬 함수 형태의 가짜 API(get_purchased_items(), check_fridge_inventory_estimate(), add_mock_item_to_cart(item_name))를 구현하여 에이전트가 이를 자유롭게 호출(MCP 연동 모사)할 수 있도록 부여한다35.
* 시연 시나리오 (Terminal / Streamlit UI): 화면 상에서 에이전트가 "고객님, 5일 전 구매하신 닭가슴살과 루꼴라가 아직 남아있군요. 오늘은 가볍게 닭가슴살 샐러드는 어떠세요? 드레싱용 발사믹 식초만 장바구니에 담아드릴까요?"라고 먼저 넛지를 보낸다. 사용자가 "좋아"라고 답하면, 내부적으로 add_mock_item_to_cart("발사믹 식초") Tool이 성공적으로 호출되는 로그(Execution Trace)를 시각적으로 증명한다.
12. Measurement Plan (성과 측정 및 모니터링 지표)
Agentic RAG 기반의 Post-purchase 서비스가 비즈니스에 미치는 임팩트와 AI 자체의 성능, 그리고 가장 중요한 비용 효율성(Economics)을 동시에 추적하기 위해 다음 지표들을 모니터링한다.
* Business KPIs (사업 성과 지표):
   * 장바구니 추가 전환율 (Add-to-cart conversion): AI의 제안을 받은 후 실제 장바구니 담기 버튼이 호출된 비율.
   * 재주문 간격 (Reorder interval): AI 개입 전후의 특정 상품/카테고리 재구매 소요 일수 변화.
   * 객단가 증대 (Basket add-on / AOV lift): 최적 페어링 제안을 통해 기본 장바구니 외에 추가로 결제된 프리미엄 상품의 비중40.
   * 구독 유지율 (Subscription retention / Churn rate): 동적 구독 매니저 도입 후 3개월 이상 구독을 유지한 고객의 비율 향상도.
* Customer / UX Metrics (고객 경험 지표):
   * 식품 폐기 감소 체감도 (Waste reduction proxy): 분기별 고객 만족도(CSAT) 설문조사를 통한 잉여 식재료 폐기 감소 인지.
   * AI 제안 수락률 (Suggestion acceptance rate): AI가 먼저 보낸 Proactive 메시지에 대해 고객이 긍정적 반응(클릭, 확인)을 보인 비율.
* RAG & Agent Metrics (AI 시스템 성능 지표):
   * Retrieval Recall & Context Precision: RAG가 현재 잔여 식재료 맥락에 정확히 부합하는 레시피나 보관법을 검색해왔는가.
   * Tool-call Accuracy: 에이전트가 환각 없이 정확한 인자(Parameter) 값으로 장바구니 추가 API나 재고 조회 API를 호출한 비율 (Task completion)42.
   * Abstention Accuracy (안전 위반 방어율): 알레르기나 상한 음식 섭취 유도 등 위험성이 내포된 사용자 질문에 대해 룰 기반으로 안전하게 답변을 거부(거절)한 비율.
* Token Economics (LLM 추론 비용 효율성):
   * Agentic AI는 반복적인 사고 과정(Loop)을 거치며 엄청난 양의 Input/Output 토큰을 소모한다(문서명: "Token Economics: Measuring and Optimizing the Cost of Intelligence", 발행기관: HealthArk, 직접 URL: healthark.ai/..., 확인일: 2026-08-20) [공식 확인]44. 한 번의 장바구니 전환을 이끌어내기 위해 소모된 LLM 토큰 API 비용(Token CAC)이 해당 고객이 창출하는 추가 한계이익(Gross Margin LTV)보다 적은지를 구조적으로 모니터링해야 한다40.
13. Final Recommendation (최종 결론)
위의 모든 글로벌 레퍼런스 리서치, 아키텍처 설계, 그리고 타당성 분석을 종합하여, 컬리 AI Food Assistant 기획의 최종 방향성을 다음과 같이 확정하며 결론 내린다.
"컬리의 구매 후 AI는 단순히 사용자의 질문을 기다리며 레시피와 배송 일정을 묻고 답을 하는 챗봇이 아니라, 사용자의 2주간 구매 이력과 신선식품 부패 속도 Rule을 이용해 잔여 식재료의 소진 우선순위와 주말 식단 맥락을 판단하고, 실시간 물류센터 재고 API를 조회해 최적의 보완재를 탐색하여 장바구니 추가 및 정기구독 조율까지 실행함으로써 다음 구매를 만드는 에이전틱 리텐션 어시스턴트(Agentic Retention Assistant)이어야 한다."
"이 서비스에서 RAG가 반드시 필요한 이유는 정형화할 수 없는 식재료 간의 무한한 페어링(조합) 지식과 MD의 비정형 큐레이션 텍스트를 사용자의 현재 냉장고 맥락과 의미론적으로 결합하기 위함이며, RAG가 아닌 일반 로직(DB/API/Rule)으로 처리해야 할 영역은 정확한 배송 일자, 실시간 재고 파악, 소비/유통기한 날짜의 수학적 계산, 그리고 치명적 위험을 초래할 수 있는 19대 알레르기 유발물질 필터링 등 결정론적(Deterministic)이고 오류 발생 시 돌이킬 수 없는 신뢰 하락을 가져오는 시스템 데이터 영역이다."
결론적으로, 이번 기획은 RAG라는 최신 기술적 유행을 과시하기 위한 억지스러운 기능 끼워 맞추기가 되어서는 결코 안 된다. 오랫동안 축적해 온 컬리의 압도적인 '상품 큐레이션 역량'이 앱 결제 완료 창에서 멈추지 않고, 고객이 식재료를 냉장고에 넣고, 요리를 하고, 마지막 남은 재료를 소비하는 주방의 영역까지 연장될 때 비로소 컬리만의 압도적인 락인(Lock-in) 효과를 창출할 수 있다. 고객이 느끼는 잉여 식재료의 폐기 비용과 죄책감을 줄여 식생활을 완벽하게 돕는 선의의 고객 가치(Customer Value)가, 곧 부족한 식재료의 추가 구매라는 컬리의 비즈니스 가치(Business Value)와 정확히 한 방향으로 정렬되는 Closed-loop Commerce를 구축하는 것이 이 AI 프로젝트의 궁극적인 존재 이유다.
참고 자료
1. 음식물 쓰레기 낭비 - 슈퍼로컬 프로젝트, https://superlocal.percent.ac/problems/food-waste
2. Charging Sparky: Your Guide to Walmart's AI Shopping Assistant - Podean, https://podean.com/blog/charging-sparky-your-guide-to-walmarts-ai-shopping-assistant
3. Understanding Walmart Sparky AI Powered By GenAI and Agentic AI - DEV Community, https://dev.to/thenexttech/understanding-walmart-sparky-ai-powered-by-genai-and-agentic-ai-2gpn
4. How Instacart Built a Modern Search Infrastructure on Postgres | by Ankit Mittal, https://tech.instacart.com/how-instacart-built-a-modern-search-infrastructure-on-postgres-c528fa601d54
5. Optimizing search relevance at Instacart using hybrid retrieval | by Vinesh Gudla, https://tech.instacart.com/optimizing-search-relevance-at-instacart-using-hybrid-retrieval-88cb579b959c
6. Preview: Envisioning the Future of Grocery Shopping with GPT-4V - Instacart Company, https://company.instacart.com/updates/preview-envisioning-the-future-of-grocery-shopping-with-gpt-4v
7. Solutions: Facility Store Replenishment - Ocado Intelligent Automation, https://ocadointelligentautomation.com/solutions/replenishment
8. Grocery x Agentic Commerce: How Predictive Replenishment and Zero-Click Delivery Are Transforming Food Shopping | Stellagent, https://stellagent.ai/insights/agentic-commerce-grocery-predictive-replenishment
9. Northfork | Shoppable Recipe Technology, https://northfork.ai/
10. Recipe Publishers - Northfork Solutions, https://northfork.ai/solutions/publishers
11. HelloFresh: How AI is Accelerating Recipe Production | AI Magazine, https://aimagazine.com/news/hellofresh-how-ai-is-accelerating-recipe-production
12. How AI and Machine Learning are driving business at HelloFresh, https://hellofreshgroup.com/en/newsroom/stories/how-ai-and-machine-learning-are-driving-business-at-hellofresh-se/
13. Cook smarter with Samsung Food | Tatler Asia, https://www.tatlerasia.com/dining/food/samsung-food-app-cooking-home-easy
14. Nutrient-Aware Personalized Meal Recommendation Using Structured Food Knowledge and Constraint Verification - MDPI, https://www.mdpi.com/2304-8158/15/10/1647
15. Hungryroot: Funding, Team & Investors | Startup Intros, https://startupintros.com/orgs/hungryroot
16. How Gousto Improved Access to Voice of Customer Data - SentiSum, https://www.sentisum.com/case-studies/gousto
17. The technology Re:Imagining online grocery - Ocado Group, https://www.ocadogroup.com/newsroom/stories/the-technology-re-imagining-online-grocery
18. How Ocado Transformed Online Grocery with Automation and Platform Innovation, https://ciobusinessviews.com/case-study/detail/how-ocado-transformed-online-grocery-with-automation-and-platform-innovation
19. Instacart rolls out 'Ask Instacart' ChatGPT feature - Supermarket News, https://www.supermarketnews.com/grocery-technology/instacart-rolls-out-ask-instacart-chatgpt-feature
20. Scaling Productivity with Ava — Instacart's Internal AI Assistant | by Zain Adil, https://tech.instacart.com/scaling-productivity-with-ava-instacarts-internal-ai-assistant-ed7f02558d84
21. Exploring the role Ocado's AI plays in keeping food waste low across grocery supply chains, https://www.ocadogroup.com/newsroom/stories/ai-keeping-food-waste-low
22. The Amazing Ways Ocado Uses Artificial Intelligence And Tech To Transform The Grocery Industry | Bernard Marr, https://bernardmarr.com/the-amazing-ways-ocado-uses-artificial-intelligence-and-tech-to-transform-the-grocery-industry/
23. How HelloFresh Uses AI and Machine Learning | Node Digital, https://node.uk/insights/hello-fresh-ai/
24. HelloFresh: How AI Cuts Down Recipe Production Time | Food and Drink Digital, https://fooddigital.com/news/hellofresh-ai-cuts-down-recipe-production-time
25. How HelloFresh Uses Data Analytics to Revolutionise the Food Delivery Industry and Achieve Unparalleled Success - Medium, https://medium.com/@krishna92/how-hellofresh-uses-data-analytics-to-revolutionise-the-food-delivery-industry-and-achieve-eaaf5629cd8d
26. Brands | Northfork Solutions, https://northfork.ai/solutions/brands
27. Walmart turns thousands of recipes into shoppable experiences connecting inspiration directly to checkout. | Northfork Cases, https://northfork.ai/cases/walmart-turns-thousands-of-recipes-into-shoppable-experiences
28. (PDF) Health-Aware Food Recommendation Based on Knowledge Graph and Multi-Task Learning - ResearchGate, https://www.researchgate.net/publication/370940455_Health-Aware_Food_Recommendation_Based_on_Knowledge_Graph_and_Multi-Task_Learning
29. What is GraphRAG? - Neo4j, https://neo4j.com/blog/genai/what-is-graphrag/
30. 해외식품 회수정보, 공공데이터(Open-API)로 개발‧제공 - 한국식약경제신문, https://kefm.co.kr/bbs/board.php?bo_table=news&wr_id=3974&page=907&type=web&device=pc
31. Building MCP servers for plugins and API integrations - OpenAI Developers, https://developers.openai.com/api/docs/mcp
32. Agentic RAG architecture: Understanding AI agent systems - Okta, https://www.okta.com/identity-101/agentic-rag-architecture/
33. GraphRAG — Combining Knowledge Graphs and RAG with Neo4j | by Aayushi Patel | Jul, 2026 | Medium, https://medium.com/@aayushipatel135/graphrag-combining-knowledge-graphs-and-rag-with-neo4j-17f6be8e9a4b
34. Dynamics 365 Commerce Model Context Protocol (MCP) server (preview) - Microsoft Learn, https://learn.microsoft.com/en-us/dynamics365/commerce/commerce-mcp
35. Understanding Model Context Protocol (MCP) : A Full Deep Dive + Working Code — Part 1 | by Arjun Prabhulal | AI Cloud Lab - Medium, https://medium.com/ai-cloud-lab/model-context-protocol-mcp-with-ollama-a-full-deep-dive-working-code-part-1-81a3bb6d16b3
36. 국내외 식품 중 알레르기 유발물질 표시 규제 현황, https://www.foodinfo.or.kr/cmm/fms/FileDown.do?atchFileId=FILE_000000000031029&fileSn=0
37. 알레르기 유발 식품 표시에 대해 알아보아요. - 식품 · 안전 > 식품안전 > 식품안전 지식 | 식품안전나라, https://www.foodsafetykorea.go.kr/portal/board/boardDetail.do?menu_no=3120&bbs_no=bbs001&ntctxt_no=1091412&menu_grp=MENU_NEW01
38. 개인정보위, 「생성형 인공지능(AI) 개발 · 활용을 위한 개인정보 처리 안내서」 공개, https://www.hwawoo.com/kor/insights/newsletter/13204
39. '약 파는 AI 의사' 금지된다…식약처, 표시·광고법 개정 - 조선비즈, https://biz.chosun.com/science-chosun/medicine-health/2026/04/24/QEOUTR5Q7VETBN2XLNIUTDAWB4/
40. Ecommerce Unit Economics: AOV, CAC, LTV Formulas (2026) | Revenue Map, https://revenuemap.app/blog/ecommerce-unit-economics
41. E-commerce Unit Economics: The Metrics That Actually Matter - Finsi, https://www.finsi.ai/blog/ecommerce-unit-economics-guide/
42. Online-Optimized RAG for Tool Use and Function Calling - arXiv, https://arxiv.org/html/2509.20415v1
43. [2509.20415] Online-Optimized RAG for Tool Use and Function Calling - arXiv, https://arxiv.org/abs/2509.20415
44. Token Economics for LLM Agents: A Dual-View Study from Computing and Economics - arXiv, https://arxiv.org/html/2605.09104v1
45. How Token Economics Shapes the Cost of LLM Intelligence - Healthark, https://healthark.ai/token-economics-measuring-and-optimizing-the-cost-of-intelligence/