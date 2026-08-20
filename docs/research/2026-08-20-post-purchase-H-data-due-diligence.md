> **출처**: 사용자가 2026-08-20 inbox에 반입한 외부 딥리서치 원문(생성 도구 미상). 원문 그대로 보존하며,
> 인용 전 개별 출처 확인이 필요하다. 후보 4개(A 페어링·B 활용·C 바스켓 완성·D 맥락 장보기) 검증 리서치 H.
> 3건 비교 종합은 [2026-08-20-post-purchase-candidates-synthesis.md](2026-08-20-post-purchase-candidates-synthesis.md) 참고.

# 컬리 구매 후(Post-purchase) AI Assistant 데이터 실사 및 서비스 검증 보고서

*작성 기준일: 2026년 8월 20일. 모든 데이터소스는 직접 확인한 URL·출처유형 기준. 컬리 내부 자산은 공개 확인 불가하므로 [가정]으로 표기.*

## 1. Executive Summary

**결론 우선:** 네 후보 중 현재 공개 데이터로 신뢰성 있게 구현 가능성이 가장 높고 컬리 자산과 가장 잘 맞는 것은 **C(보유 식품 기반 Basket Completion)**이며, PoC 착수 1순위로 권고한다. **A(페어링)**는 카테고리를 좁히면 강력한 진입/보조 기능으로 유효하나 "맛이 잘 어울린다"의 근거를 과대주장하지 않는 설계가 전제다. **D(생활맥락 장보기)**는 "상황→음식" 직접 생성이 아니라 "상황→constraint 후보→사용자 확인→recipe 검색" 구조로 재정의해야만 성립한다. **B(구매 실패 활용)**는 고객가치는 높지만 근거 기반으로 답할 수 있는 범위가 가장 좁아 독립 기능보다 A/C의 하위 기능으로 두는 것이 안전하다.

- **데이터로 구현 가능성이 높은 것:** C > A > D > B. C·D는 공개 recipe 구조화 데이터(재료·인분·조리시간·meal type)가 실재하고, ingredient→SKU 매핑이라는 컬리가 이미 가진 검색/카탈로그 문제로 환원되기 때문이다.
- **신뢰 가능한 데이터 확보가 가장 어려운 것:** B. "너무 달다→활용법" 같은 답변을 외부에서 grounding할 구조화 데이터가 희소하며, 원인 진단은 사용자의 조리·보관 과정을 모르는 상태에서 환각 위험이 크다.
- **RAG 필요성이 가장 강한 후보:** A와 B. pairing knowledge·serving suggestion·활용법은 비구조 텍스트에서 근거를 인용해야 하므로 RAG가 본질적이다. C·D의 recipe 검색은 구조화 필터가 주력이고 RAG는 보조다.
- **Agent 필요성이 가장 강한 후보:** C와 D. 보유재료 차감→부족분 계산→SKU 매핑→장바구니 구성이라는 다단계 tool 호출·사용자 승인 루프가 필수다.
- **팀 PoC 우선순위:** 1) C를 코어로, 2) A를 진입/보조 기능으로 결합. 카테고리는 컬리 강점인 신선식품 1~2종(예: 부라타·토마토 등 이탈리안 신선, 또는 아침식사 카테고리)로 좁혀 시작한다.

핵심 반론 중 **반론 D("상황과 음식 사이엔 객관적 정답이 없다")는 상당 부분 옳다.** 학술 context-aware food 데이터의 context는 대부분 시간대·요일·동석자 같은 관찰값이거나 연구자가 부여한 값이고, "야근→닭가슴살" 같은 인과 매핑을 담은 ground-truth 데이터셋은 사실상 존재하지 않는다. 따라서 D는 반드시 "constraint 추출 + 사용자 확인" 구조로만 설계해야 한다.

## 2. 서비스 정의 (A/B/C/D)

### A. 페어링 / 보완재 추천
- **고객 문제:** 구매한 상품(예: 부라타)을 "어떻게 더 잘 먹을지" 모른다. 발생 시점: 구매 직후~수령 후.
- **사용자 입력:** 최근 구매 SKU + "이거랑 뭐 먹지?"
- **AI가 해야 할 판단:** canonical food로 정규화 → pairing 후보 category 도출 → 근거 표시 → 현재 판매 SKU 연결.
- **AI가 하면 안 되는 판단:** 근거 없는 "화학적으로 잘 맞는다"는 단정, 단일 출처를 정답처럼 제시.
- **UX/장바구니:** 페어링 category별 대표 SKU 카드 → 담기.

### B. 구매 상품 활용 Assistant
- **고객 문제:** 산 상품이 기대와 달랐다(너무 달다/쓰다/질기다). 버리기 아깝다.
- **AI가 해야 할 판단:** 원인 진단이 아니라 "활용법/조합" 제시. 검증된 조리·serving 가이드에서 근거 인용.
- **AI가 하면 안 되는 판단:** 사용자의 조리과정을 모르는 상태의 원인 단정("오래 구워서 질김"), 영양/건강 단정.
- **UX/장바구니:** 활용법 → 필요 보완재만 최소 제안.

### C. 보유 식품 기반 Basket Completion
- **고객 문제:** 가진 재료로 특정 목적(이번 주 아침 3회)을 채우고 싶다. 무엇을 더 사야 할지 계산이 번거롭다.
- **사용자 입력:** 보유 확인 재료(계란·그릭요거트·닭가슴살) + 명시적 목적.
- **AI가 해야 할 판단:** 조건에 맞는 recipe 검색 → 필요 재료 집계 → 보유분 차감 → 부족분 → SKU 매핑 → cart.
- **AI가 하면 안 되는 판단:** "탄수화물 부족하니 빵 사라" 식의 임의 영양판단, 보유량 추정.

### D. 생활맥락 장보기
- **고객 문제:** 생활 상황(야근·손님·운동)을 장보기로 옮기기 어렵다.
- **AI가 해야 할 판단:** 상황 → constraint 후보(조리시간·끼니수·인분·meal type) 추출 → **사용자 확인** → recipe 검색 → 부족분 → cart.
- **AI가 하면 안 되는 판단:** 상황→특정 음식 직접 단정.

## 3. 서비스별 End-to-End Flow

공통 골격: 사용자 입력 → (보유/구매 상태 확인 UI) → 데이터 retrieval → 판단 → 추천 + 근거 표시 → SKU 검색 → 장바구니 승인.

- **A:** 구매 SKU→normalize→pairing knowledge 검색(RAG+KG)→category→catalog 검색→ranking→카드+근거.
- **B:** 불만 텍스트→의도분류(맛/식감)→활용법/서빙 가이드 검색(RAG)→필요 보완재→catalog→cart. 원인 단정 금지 가드레일.
- **C:** 보유재료 입력→recipe 구조화 검색(filter)→재료 집계→보유 차감→부족분→normalize→catalog→cart.
- **D:** 상황 발화→constraint 추출(LLM)→사용자 확인(slot filling)→확정 constraint→recipe 검색→부족분→cart.

## 4. 데이터 요구사항

| 단계 | 필요 데이터 | 구조/비구조 | 실시간 | Source of truth |
|---|---|---|---|---|
| 구매/보유 상태 | 구매이력, 보유확인값 | 구조화 | 실시간 | 컬리 내부 [가정] |
| 페어링 근거 | recipe co-occurrence, pairing KG, MD콘텐츠, 리뷰 | 혼합 | 배치 | 외부+컬리 |
| 활용법 근거 | 공식 조리가이드, serving suggestion, substitution | 비구조 | 배치 | 공공+제조사 |
| recipe 검색 | 재료·인분·조리시간·meal type·nutrition | 구조화 | 배치 | 공공/상용 recipe |
| ingredient 정규화 | food taxonomy/ontology | 구조화 | 배치 | FoodOn 등 |
| SKU 매핑/가격/재고 | catalog, price, inventory | 구조화 | 실시간 | 컬리 내부 |

## 5. 실제 데이터소스 전수 조사

### 해외 학술/공개
- **RecipeDB (IIIT-Delhi, cosylab):** 원논문(Database, cosylab.iiitd) 기준 "118 171 recipes from cuisines across the globe (6 continents, 26 geocultural regions and 74 countries), cooked using 268 processes ... by blending over 20 262 diverse ingredients"이며 USDA 영양·FlavorDB·DietRx와 연동. AllRecipes·Epicurious·Food Network·TarlaDalal에서 스크랩. 구조화(재료·과정·utensil·영양·flavor 연동). 원 레시피 저작권이 원출처에 있어 재배포·상업이용 불가에 가깝다(연구용). 한국음식 커버리지 낮음. PoC 참고용.
- **Recipe1M / Recipe1M+ (MIT):** 100만+ 레시피, 1,300만 이미지. 라이선스 **CC BY-NC-SA 4.0 + "This dataset was made for research and not for commercial use" 명시**. 상업 불가. Recipe1MSubs(약 5만 substitution 쌍, train 49,044/val 10,729/test 10,747) 파생. PoC 실험/임베딩 학습에는 사용 가능하나 production 배포 불가.
- **FlavorDB2 (IIIT-Delhi, J. Food Science 2024):** flavor molecule 25,595개, 자연 ingredient 936개(34 category), 2,254개 분자가 ingredient와 연결. food pairing(shared compound) 도구. 학술.
- **FlavorGraph (Nature Sci Rep 2020):** ingredient 7,199개, ingredient-ingredient edge 164,531개, NPMI(co-occurrence)+화학결합. 임베딩 생성용.
- **Flavor network (Ahn et al. 2011, Scientific Reports 1:196):** food pairing 가설의 원전. 원문 verbatim — "Western cuisines show a tendency to use ingredient pairs that share many flavor compounds, supporting the so-called food pairing hypothesis. By contrast, East Asian cuisines tend to avoid compound sharing ingredients." **핵심 경고: 한국을 포함한 동아시아·남유럽 요리는 shared-compound를 오히려 회피(negative/anti-pairing)하므로 flavor-compound 기반 pairing은 한국음식에 그대로 적용하면 안 된다.** 후속 연구(India cuisine, arXiv 1505.00890)도 "Korean and Southern European cuisines have been shown to deviate from positive food pairing"이라 명시.
- **FoodOn / FoodOntoMap / FoodKG:** food 엔티티 온톨로지(OBO Foundry, 오픈). ingredient normalization·entity linking에 유효. 다만 "do not capture granular relationships (e.g., quantitative concentration data or exact part-of relationships)" — 정량관계는 없음. FoodKG는 Recipe1M+·USDA·FoodOn을 통합한 지식그래프.
- **MealRec+ (SIGIR 2024):** meal-course affiliation 포함 meal recommendation dataset. 개인화·healthiness 연구용.

### 상용 API
- **Spoonacular:** 공식 문구 "The spoonacular Nutrition, Recipe, and Food API allows you to access over 365,000 recipes and 86,000 food products". REST API, 무료 tier~월 $149(상위)·엔터프라이즈. 상업 라이선스 제공. 캐시 최대 1시간 제한(그 후 삭제·갱신 필요). 영어 전용(번역은 별도 유료 서비스). Korean 커버리지 약함. USDA 라벨 포맷 중심(미국).
- **Edamam:** 웹 레시피 200만+ (Edamam 비소유, 원저작자 attribution·링크백 필수, 조리설명 미제공), 자체 소유 레시피 2만+, 라이선스용 4만+. **무료 tier는 "personal or not-for-profit use" 전용**, 자동수집·저장 금지, 결과는 요청 end-user에게만 표시. production은 유료+제약 많음(캐시 제한, 재판매 금지).

### 국내 공공 (핵심)
- **식약처 조리식품 레시피 DB (COOKRCP01, data.go.kr 15060073):** 공식 총건수 미공표(agency가 공개하지 않음). "~1,000"은 실제 레시피 총량이 아니라 API 1회 호출제한값(ERROR-336: 요청은 한번에 최대 1,000건)이며, 커뮤니티 추정 총량은 **약 1,100개** 수준. 필드 54종(메뉴명·조리방법·요리종류·중량(1인분)·열량·탄단지·나트륨·해시태그·이미지·재료정보·만드는법 20단계+단계이미지 20). **재료는 단일 free-text 필드(RCP_PARTS_DTLS)로 수량이 텍스트에 혼재**(예 "고구마 100g(2/3개), 설탕 2g(1/3작은술)…"), 파싱 필요하며 레시피 간 포맷 불균일. 무료, CCZero/공공누리 1유형 계열로 상업이용 가능(배지 최종확인 권장).
- **농정원(EPIS) 레시피 API (기본 15057205 / 재료 15058981 / 과정):** 총건수 미공표. **재료정보가 per-ingredient 구조화 행(RECIPE_ID·IRDNT_SN·재료명·재료용량·재료타입)**. 단, 용량+단위가 한 필드(IRDNT_CPCTY, 예 "4컵","200g","1/2모")로 혼재. 기본정보에 cuisine(NATION_NM)·dish type(TY_NM)·조리시간·인분(QNT)·난이도(LEVEL_NM)·칼로리·가격대(PC_NM). **라이선스 공공누리 제3유형(출처표시+동일조건변경허락): 상업이용 가능하나 파생물 동일조건 배포 의무(copyleft-style)** → production 임베딩 시 법률검토 필요. (일부 미러가 cc-zero로 표기하나 MAFRA 원출처의 제3유형이 controlling.)
- **농촌진흥청 한식 재료정보, 만개의레시피 무료 레시피 데이터(KADX 농식품 빅데이터 거래소):** 만개의레시피는 회원 등록 레시피 약 18만개 규모(2021년 기준, EZHLD 운영)이나, 원저작권이 개별 작성자·EZHLD에 있어 상업이용은 별도 계약 필요.
- **AI Hub:** "음식 이미지 및 영양정보 텍스트"(400종·84만2천 장·영양 메타), "한국 이미지(음식)"(150종·종별 약 1천장). 이미지 인식용이며 레시피 구조 데이터는 아님. 연구목적 활용동의 필요.

### 저작권 원칙 (한국)
레시피 자체(아이디어)는 저작물성 부정이 통설·판례 취지(대법원 99다10813 관련). 단 사진·영상·요리책 등 "표현"은 보호. → 공개 recipe의 재료·조리단계 사실 자체는 활용 여지가 있으나, 특정 사이트 콘텐츠 대량 복제·재배포는 DB권·부정경쟁·이용약관 위반 소지.

## 6. 데이터 품질·라이선스 (Green/Yellow/Red)

| 데이터 | PoC | Production | 판정 |
|---|---|---|---|
| 식약처 COOKRCP01 | 가능 | 상업이용 가능(무료) | **Green** (단 재료 free-text 파싱 부담) |
| 농정원 EPIS 레시피 | 가능 | 상업 가능하나 share-alike | **Yellow** (copyleft 검토) |
| 만개의레시피 | 데모만 | 계약 필요 | **Yellow/Red** |
| Recipe1M+ | 연구/임베딩 가능 | 상업 불가 | **Red(Production)** |
| RecipeDB | 연구 참고 | 재배포 불가 | **Red(Production)** |
| FlavorDB2/FlavorGraph | 연구 가능 | 학술, 상업 별도확인 | **Yellow** |
| FoodOn/FoodKG | 가능 | 오픈, 가능 | **Green** |
| Spoonacular | 가능 | 상업 계약 시 가능 | **Green(비용)**, 한국커버리지 Yellow |
| Edamam | 비상업만 | 유료+저장제약 | **Yellow/Red** |
| AI Hub 음식이미지 | 연구 가능 | 조건부 | **Yellow** |
| 컬리 내부(구매·리뷰·catalog) | - | 자산 | **Green** [가정] |

## 7. 실제 서비스 레퍼런스 (탐색 15+ / 심층 8)

1. **Instacart Shoppable Recipes / ChatGPT plugin:** 운영 중. 레시피/대화→장바구니. 카탈로그는 약 5억(500 million) 상품 규모, 2,200+ retail banners(2025 자사 발표), 2025년 2,600만+ active customer, 2012년 이후 9억+ 주문·200억+ 아이템·GTV $1,000억 누적. recipe-to-cart의 표준. ChatGPT plugin은 "I have chicken and pasta, what's a kid-friendly meal and what else do I need?" 같은 대화에서 카트 자동 구성 — 대화형 agent에 가장 근접. **참고: ingredient→product 매핑·재고연동·대화형 basket completion.**
2. **Instacart × Samsung 스마트냉장고:** AI Vision Inside 카메라로 보유식품 인식→shoppable. 컬리 C와 유사하나, 컬리 전제(보유는 사용자 확인)와 대비되는 vision 추론 방식(오판 위험을 컬리는 사용자 확인으로 회피).
3. **Samsung Food (구 Whisk):** Samsung 공식 발표(2023.8) "more than 160,000 recipes across eight languages", 104개국 출시(한국어 포함 8개 언어). 2019년 Samsung Next의 Whisk 인수 기반. AI 주간 meal plan, shoppable 리스트, 개인화(비건 변환 등), SmartThings 오븐 연동. **참고: meal planning + recipe personalization UX.**
4. **Northfork:** recipe→cart 매칭 전문 B2B. ingredient→SKU를 가격·수량·재고 기반 near-perfect 매칭. Walmart·Target·Coles·Instacart 파트너. 케이스 "NBC Universal turns inspiration into commerce delivering a 33% CTR from TODAY.com to Target carts". → **C의 ingredient→SKU 엔진 벤치마크(직접 구축 대신 매핑 정확도 목표치 참고).**
5. **Chicory:** 미국 shoppable recipe, 70+ 리테일러 통합. 퍼블리셔 레시피→cart.
6. **Kroger / Walmart market basket & complementary rec:** co-purchase 기반 within-basket 보완재 추천(장바구니 15~30% 증대는 벤더 마케팅 자료 주장이므로 검증 필요). Kroger Precision Marketing은 6,000만 로열티카드 분석. → **A의 co-purchase 신호 참고이나 "맛 어울림"과 반드시 구분.**
7. **Hungryroot:** AI 개인화 grocery+recipe 구독. meal+ingredient 자동 장바구니.
8. **CARE(Constraint-Aware Recipe Engine, Foods 2025) / Market2Dish / F-RLP(학술):** constraint-aware / health-aware / LLM 기반 food rec. CARE v2.0은 RAG+knowledge graph+rule-based verification 결합. → **신뢰성 아키텍처(구조화 검증+RAG) 참고.**

레퍼런스 시사점: **성공 사례의 핵심은 "recipe/ingredient→retailer SKU 매핑"과 "인스피레이션→cart 전환"**이며, 이는 컬리 C·A와 정확히 일치. RAG를 공식 표방한 소비자 서비스는 드물고(대개 매핑+추천 엔진), Instacart ChatGPT plugin·CARE(학술)가 대화형 agent/RAG에 근접. RAG 사용이 공식 확인되지 않은 서비스는 "RAG"로 표기하지 않았다.

## 8. Context → Recipe 데이터 심층 분석 (D의 핵심)

**결론:** "상황(야근·손님)→음식"의 인과를 담은 ground-truth 데이터는 사실상 존재하지 않는다. 학술 context-aware food recommendation의 context는 (a)시간대·요일·날씨·동석자 같은 **관찰 로그값**(대표 예: 630 users×400 foods 평점에 day[weekday/weekend]·time[morning/noon/afternoon/night]·companion[spouse/family/friends/co-workers/alone]·weather 태깅), (b)위치·건강기록·물리적 피로도(CA-GNN), (c)연구자가 부여한 합성값이 대부분이다. 이들은 모두 평점 예측용이지 "상황→메뉴 정답"이 아니다.

따라서 **"상황→constraint→recipe"가 유일하게 현실적인 구조**다. 상황에서 뽑는 constraint(조리시간·끼니수·인분·meal type·dish type·cuisine·cooking method·난이도)는 기존 recipe metadata로 충분히 필터 가능하다:
- 조리시간·인분·meal type·dish type·cuisine·난이도·칼로리: 농정원 기본정보·Spoonacular·Edamam에 존재.
- appliance·leftover suitability·occasion·budget: 커버리지 낮음(일부만). occasion 기반 recipe 데이터는 특히 희소.

**어떤 단계에서 사용자 확인이 필수인가:** "야근→조리시간 짧음·간편·저녁·1인분"의 변환은 데이터가 아니라 가정이므로, HCI/conversational recommendation의 **slot-filling·preference elicitation** 방식대로 "저녁 4끼를 15분 이내로 볼까요?"처럼 **constraint를 제시하고 사용자가 승인**해야 신뢰성이 확보된다. 학술적으로도 CRS의 지배적 패턴은 slot-value 제약(⟨slot, value⟩) 기반 preference elicitation이며, 이는 데이터 문제가 아니라 UX 문제다. 즉 **D의 신뢰성 병목은 데이터가 아니라 "상황→constraint 매핑을 사용자가 확인하는 대화 설계"에 있다.**

## 9. 신뢰성 Architecture (4-Layer + Provenance)

각 추천 카드에 provenance 태그를 부착한다.
- **Layer 1 사용자 사실:** 구매 SKU, "아직 있음/다 먹음", 승인한 조리시간/인분. (최우선 신뢰도)
- **Layer 2 공식 Fact:** 원재료·영양·용량·공식 조리법. (구조화 DB, tool 호출)
- **Layer 3 집단 패턴:** recipe co-occurrence, co-purchase, 리뷰 언급. **"사실"이 아닌 "경향"으로 표기.**
- **Layer 4 AI 추론:** 상황→constraint. **반드시 사용자 확인 후 확정.**

예시 provenance: "토마토를 추천합니다 — 근거: 레시피 상 부라타와 자주 함께 사용됨(Layer3, 출처 recipe DB) + 현재 컬리 판매중(Layer2, catalog tool)." 안전 영역(알레르기·영양·식품안전) 관련 추천은 별도 가드레일로 격리하고, 근거 없는 건강·원인 단정은 시스템 레벨에서 차단.

## 10. RAG / Tool / Agent Architecture

- `get_purchase_history(user_id)` → [SKU, date]
- `get_owned_items(user_id)` → 사용자 확인 보유목록
- `normalize_ingredient(text|SKU)` → canonical food id (FoodOn/사전+임베딩)
- `search_pairing_knowledge(food)` → [pairing category + 근거, provenance] (RAG+KG)
- `search_recipes(constraints)` → [recipe_id, meta] (구조화 필터)
- `get_recipe_metadata(recipe_id)` → 재료·인분·조리시간·nutrition (DB)
- `search_usage_guides(problem, food)` → 활용법/serving (RAG)
- `search_catalog(canonical_food, filters)` → 판매 SKU 후보 (검색)
- `get_inventory_price(sku)` → 재고·가격 (실시간 DB)
- `build_missing_ingredient_list(recipe_ingredients, owned)` → 부족분 (rule)
- `rank_products(candidates, user_pref)` → 노출 순위 (recommender)
- `add_to_cart(skus)` / `save_preference(...)` (agent action, 사용자 승인)

기술 분리 원칙: 영양·재료·인분·가격·재고=구조화 DB; pairing·활용법·serving·MD콘텐츠=RAG; SKU 노출순위=recommender; 의도파악·차감·매핑·cart=agent. **RAG를 남용하지 않는다** — 정량 필드는 반드시 DB tool로(반론 E·F 대응).

## 11. PoC 구현안

- **카테고리:** 컬리 강점 신선식품 1~2종. 옵션1: 이탈리안 신선(부라타·토마토·바질·프로슈토 등)로 A 데모. 옵션2: 아침식사(계란·요거트·닭가슴살·오트밀)로 C 데모.
- **데이터:** 식약처 COOKRCP01(Green) + 농정원 재료 구조화 API(Yellow, PoC 가능) + FoodOn 정규화 + 컬리 catalog 샘플[가정]. pairing 보강용으로 FlavorGraph/RecipeDB는 연구용 참고만(production 배포 금지).
- **recipe 수:** PoC는 카테고리당 100~300 레시피면 충분(정밀 매핑·차감 검증 목적).
- **ingredient mapping:** rule(사전·정규식) + semantic(임베딩 entity linking) 하이브리드. RAG보다 entity linking/search가 적합.
- **Vector DB schema:** {canonical_food, aliases, category, embedding, source, license_tag}; recipe 청크 {recipe_id, title, meal_type, total_time, servings, ingredients[], provenance}.
- **retrieval strategy:** C·D는 구조화 필터 우선 → 임베딩 보조. A·B는 RAG(근거 인용) 우선.
- **Agent flow:** 입력→상태확인→(A:pairing / C:recipe)→차감/매핑→cart 승인.
- **평가셋:** ingredient→SKU 매핑 정확도(top-1/top-3), 부족분 계산 정확도, 근거 인용 적합성(사람 평가), 환각률.
- **성공 기준(제안):** ingredient→SKU top-3 정확도 ≥ 85%, 부족분 계산 정확도 ≥ 90%, 근거 없는 단정(환각) 0건 목표. (Northfork류가 "near-perfect matching"을 표방하는 만큼 매핑 정확도가 서비스 신뢰의 핵심 KPI.)

## 12. 최종 비교표

| 후보 | 핵심 가치 | 데이터 확보 | 신뢰성 | RAG 필요 | Agent 필요 | Cart 연결 | PoC | 확장성 | 최종 판정 |
|---|---|---|---|---|---|---|---|---|---|
| A 페어링 | 구매상품 활용도↑ | 중(공개 co-occurrence·KG, 한국 pairing 약함) | 중(경향으로 표기 시 OK) | **높음** | 중 | 자연스러움 | 가능 | 높음 | **조건부 추천(진입/보조)** |
| B 활용 | 실패 구제·폐기↓ | **낮음** | 낮음(원인단정 위험) | 높음 | 중 | 제한적 | 부분 | 중 | **보조 기능** |
| C Basket Completion | 목적형 장보기 완성 | **높음(구조화 recipe+SKU)** | **높음** | 낮음(보조) | **높음** | 매우 자연스러움 | **가능** | 높음 | **적극 추천** |
| D 맥락 장보기 | 생활→장보기 | 중(constraint metadata 있음, 상황매핑 데이터 없음) | 중(사용자 확인 시 확보) | 낮음 | **높음** | 자연스러움 | 가능 | 높음 | **조건부 추천** |

## 13. 반론 검토 (5점 척도 근거 포함)

- **반론 A(페어링=레시피 추천?):** 부분적으로 옳다. 다만 Product-to-Basket(완성 레시피 없이 보완 category 제안)은 레시피 추천과 구분되는 가치가 있다. 단, "맛 어울림" 근거는 co-occurrence(함께 쓰임)·co-purchase(함께 삼)·flavor compound(향 공유)·전문가 큐레이션이 **서로 다른 주장**이므로 하나로 뭉뚱그리면 안 된다. 특히 flavor-compound 가설은 한국음식에서 성립하지 않는다(anti-pairing) — 이 경우 컬리에는 **한국 recipe co-occurrence + MD 큐레이션 + 리뷰 serving 언급**이 flavor 화학보다 신뢰도 높은 신호다.
- **반론 B(활용=AI가 상식 지어냄?):** 상당 부분 옳다. serving 방식(요거트에 그래놀라 섞어 단맛 희석 등)은 일반 조리상식·공식 가이드로 grounding 가능하나, 원인 진단은 근거 없이는 환각. → 활용법 제시로 범위 한정하고 원인 단정은 금지.
- **반론 C(Basket Completion=레시피 서비스?):** 형식은 유사하나, 핵심은 **보유분 차감 + SKU 매핑 + cart**라는 커머스 실행이며 이는 컬리만이 자사 catalog로 완결 가능. 레시피는 수단이지 목적이 아니다.
- **반론 D(상황↔음식 정답 없음):** 옳다. §8대로 constraint+사용자확인으로 재설계해야만 성립.
- **반론 E(LLM 상식이면 RAG 불필요?):** 정량 필드(영양·가격·재고)는 DB로 충분하고 RAG 불필요. 그러나 pairing 근거·활용법·MD콘텐츠의 "인용 가능한 출처 표시"에는 RAG가 필요. 즉 RAG는 신뢰성·provenance를 위해 필요하지 만능이 아니다.
- **반론 F(검색/필터면 되지 Agentic RAG까지?):** 단순 recipe 검색은 필터로 충분. 그러나 보유차감→부족분→SKU매핑→승인→cart의 **다단계 상태·도구 오케스트레이션**은 agent가 적합. RAG는 그 안의 근거검색 서브모듈일 뿐이다.

## 14. 최종 4문장

1. 페어링 Assistant는 **레시피 ingredient co-occurrence + 전문가/MD 큐레이션 + 리뷰 serving 언급(그리고 서양요리에 한해 flavor compound)**을 근거로 **어떤 category가 함께 쓰이는지**를 판단하고, **canonical food→현재 판매 SKU 매핑**을 통해 장바구니로 연결할 때 가장 신뢰성이 높다.
2. 구매 상품 활용 Assistant는 **검증된 serving·조리 가이드에 기반한 "활용법 제시"까지**는 근거 기반으로 가능하지만, **사용자의 조리·보관 과정을 모른 채 하는 원인 진단(및 영양·건강 단정)**을 AI가 임의로 판단해서는 안 된다.
3. Basket Completion은 **사용자가 확인한 보유 재료 + 명시적 식사 목적 + recipe의 구조화된 재료·인분**을 기준으로 부족한 상품을 계산할 때 신뢰할 수 있으며, 단순히 **현재 냉장고에 무엇이 얼마나 남았는지를 LLM이 추론**하는 방식은 피해야 한다.
4. 생활 맥락 기반 장보기는 "상황→음식"을 직접 생성하는 서비스가 아니라, **상황에서 추출한 constraint 후보(조리시간·끼니수·인분·meal type)**를 사용자와 확인한 뒤 **그 constraint에 맞는 recipe와 부족 재료**를 검색하고 장바구니를 구성하는 서비스로 설계하는 것이 타당하다.

**최종 결론:** 컬리 구매 후 Agentic RAG의 코어는 **C(보유 식품 기반 Basket Completion)**가 가장 적합하다. 고객가치(목적형 장보기 완성)가 명확하고, 데이터 신뢰성(구조화 recipe + 사용자 확인 보유값 + 컬리 catalog)이 네 후보 중 가장 높으며, Agent 필요성(차감·매핑·cart)이 본질적이고, 장바구니 전환이 가장 자연스럽고, PoC 구현이 공개 공공데이터(식약처 COOKRCP01·농정원 EPIS)+컬리 카탈로그로 즉시 가능하기 때문이다. **A는 C의 진입/보조 기능으로 결합**하고(RAG 근거표시의 쇼케이스이자 co-occurrence·MD 신호 검증장), **B는 A/C의 하위 활용 기능, D는 맥락 진입 UX**로 배치하는 단계적 로드맵을 권고한다. 다음 단계 트리거: PoC에서 ingredient→SKU top-3 정확도가 85%를 넘고 환각 0건이 확인되면 카테고리를 전체 신선식품으로 확장하고, 미달 시 카테고리를 더 좁혀 매핑 사전·정규화 품질부터 개선한다.