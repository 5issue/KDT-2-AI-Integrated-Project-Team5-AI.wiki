# 국내외 이커머스 AI 도입 사례 확장 리서치 (2026년 8월 기준)

## TL;DR
- **2026년 이커머스 AI의 최전선은 "검색·추천 정확도 개선(Level 1)"을 넘어, 사용자가 자연어로 목적을 말하면 AI가 조건을 해석하고 비교·설명하며 장바구니 구성·결제까지 실행하는 "Shopping Agent(Level 4)"로 이동 중이다.** 다만 실제 자율결제는 여전히 초기이며, 대부분의 성공 사례는 대화형 인터페이스(Level 2)와 의사결정 지원(Level 3)에 몰려 있다.
- **선도 기업의 격차를 만드는 것은 모델이 아니라 ① 구조화된 Product Intelligence(Amazon COSMO, Google Shopping Graph, 네이버 '쇼핑 인텔리전스'), ② 구매·검색·취향 자사 데이터, ③ 결제·물류를 즉시 실물 결과로 잇는 능력이다.** Amazon·Walmart·네이버는 이 세 가지를 모두 통제해 앞서가고, 무신사·쿠팡·컬리는 특정 축에서 추격 중이다.
- **컬리에 가장 참고 가치가 높은 패턴은 Instacart식 "레시피→장바구니 agentic 흐름", 쿠팡식 "묻기 전에 비교를 보여주는 의사결정 지원", 그리고 업계 전반이 비어 있는 "구매 후 활용·재구매 AI"다.** 컬리는 큐레이션 기반의 풍부한 상품 상세 데이터와 콜드체인이라는 두 자산이 있어, 복제가 아니라 Grocery 특성(재구매 주기·신선도·식이·조리맥락)에 맞춘 재설계가 관건이다.

---

## Key Findings

1. **대화형 쇼핑 어시스턴트가 표준 인터페이스로 부상했다.** Amazon Rufus(2024년 출시)는 2025년 3억 명 이상이 사용했고, 2026년 5월 13일 Alexa+와 통합돼 'Alexa for Shopping'으로 재편됐다. Walmart Sparky(2025년 6월), Zalando Assistant(2024년 25개 시장 확대), 네이버 쇼핑 AI 에이전트(2026년 2월 베타→7월 정식)가 뒤따랐다.
2. **키워드 검색이 자연어·의도·맥락 기반 검색으로 전환됐다.** "출근할 때 입을 여름 셔츠", "11월 바르셀로나 아빠 60세 생신에 뭘 입을까" 같은 상황을 상품 조건으로 변환하는 능력이 핵심 경쟁 영역이 됐다.
3. **Product Intelligence Layer가 진짜 해자(moat)다.** 상품을 AI가 이해하도록 구조화한 데이터 계층 — Amazon COSMO(상식 지식그래프), Google Shopping Graph(500억+ 리스팅), 네이버 커머스 특화 LLM — 이 승부를 가른다.
4. **생성형 검색이 상품 비교·의사결정 지원으로 확장됐다.** 쿠팡 '상품 한눈에 보기', Rufus 'Compare with similar items'처럼 단순 추천을 넘어 장단점을 요약·시각화한다.
5. **Agentic Commerce 프로토콜 전쟁이 벌어졌다.** OpenAI·Stripe의 ACP(2025년 9월)와 Google의 UCP(2026년 1월)가 경쟁하고, PayPal이 양쪽에 결제를 연결했다.
6. **외부 AI 플랫폼(ChatGPT·Perplexity·Gemini)이 커머스 유입 채널이 됐고, 리테일러 전략이 갈렸다.** Amazon은 폐쇄형(자사 생태계 유지), Walmart는 개방형(ChatGPT·Gemini 연동)을 택했다.
7. **한국 시장이 빠르게 추격 중이다.** 무신사·네이버·쿠팡·컬리 모두 2025~2026년에 생성형 AI를 커머스 접점에 투입했고, 특히 네이버가 커머스 LLM·멀티에이전트로 선도한다.
8. **구매 후(Post-purchase) AI는 여전히 얇으며, 이는 그 자체로 차별화 기회다.** 재구매·보충 자동화(Walmart, Samsung 냉장고+Instacart)를 빼면 사용법·활용 지원 사례가 드물다.

---

## Details

### 1. E-commerce AI Landscape (Customer Journey Map)

| 단계 | 대표 기능 | 대표 사례 |
|---|---|---|
| **Discovery/Search** | 자연어·의미·이미지·멀티모달 검색 | 무신사 이미지 검색, 지그재그 직잭렌즈, Google AI Mode, 쿠팡 AI 추천 검색어 |
| **Recommendation/Personalization** | 초개인화 피드, 취향·상황 기반 | 무신사 '내 옷장', 에이블리 교차추천, 네이버 'AI 추천공간', 컬리 Collaborative Embedding |
| **Product Understanding** | 속성 추출, 지식그래프, 리뷰 요약 | Amazon COSMO, Google Shopping Graph, 네이버 쇼핑 인텔리전스 |
| **Comparison/Decision** | 상품 비교, 장단점 요약 | 쿠팡 '상품 한눈에 보기', Rufus Compare |
| **Conversational Commerce** | AI 쇼핑 어시스턴트, AI 스타일리스트 | Alexa for Shopping, Zalando Assistant, Walmart Sparky, 네이버 쇼핑 에이전트 |
| **Cart/Basket** | 바스켓 완성, 레시피→장바구니 | Instacart(ChatGPT 앱), Sparky 밀플래닝, 컬리 장바구니 추천 |
| **Purchase/Checkout** | Agentic/Instant Checkout | ChatGPT Instant Checkout, Perplexity Buy with Pro, Google agentic checkout |
| **Post-purchase** | 재구매·보충, 반품, CS | Walmart 개인화 replenishment, Samsung+Instacart, 컬리 AICS |
| **Seller/Merchant** | 상품설명·이미지·광고 생성, 소싱 | Shopify Magic/Sidekick, Alibaba Accio, Walmart Marty, 컬리 크리에이티브 AI |
| **Operations** | 수요예측, 재고, 물류 | 컬리 스마트 물류·오배송 탐지, 쿠팡 물류 AI |

### 2. 국내 주요 사례

| 기업 | 고객 문제 | AI 기능 | 현재 상태 | 핵심 데이터 | 기술 | 특징 |
|---|---|---|---|---|---|---|
| **무신사** | 추천 과잉·피로, 텍스트로 표현 안 되는 스타일 | 초개인화 '내 옷장' 추천, 이미지·스타일링 검색, 무신사 에이전트 데모, 후기 요약 앱 | 추천·이미지검색 GA / 에이전트 데모(2025.11 OpenAI DevDay Seoul) | 1500만 회원 취향·구매·스타일 로그, 8000+ 브랜드 카탈로그 | ML 추천, 컴퓨터비전, LLM 앱 | 패션 특화 스타일·핏, 전사 AI 전환 선언(2025.11) |
| **네이버** | 상품 과다, 모호한 검색어, 비교·타이밍 판단 | 네이버플러스스토어 AI 쇼핑 가이드→'쇼핑 AI 에이전트'(멀티에이전트), AI 추천공간 | 에이전트 베타(2026.2), 2026.7 정식 확대 | 27년 검색+쇼핑 생태계, 가격·배송·속성·선호 | 커머스 특화 LLM '쇼핑 인텔리전스', HyperCLOVA X | 검색→구매→네이버페이 폐루프, 컬리N마트 PB 포함 |
| **쿠팡** | 상품 비교·판단 어려움, 검색어 부족 | '상품 한눈에 보기'(자동 비교·인포그래픽), AI 추천 검색어, 리뷰 요약, RAG 광고 | 상품 비교 GA(2026.8), 검색어 테스트(2025.9-10) | 전 국민 절반 구매·검색 빅데이터, 리뷰 | RAG(Bedrock Knowledge Base), 다중모델 평가 | "챗봇 없이" 묻기 전에 비교 정보 선제 제공 |
| **에이블리** | 취향 맞는 상품 발견, 쇼핑 이상의 재미 | AI 개인화·교차추천, 생성형 AI 스타일 필터(AI 프로필) | GA | 1030 여성 스타일·구매 빅데이터 | 자체 추천 알고리즘, 생성형 이미지 | 교차추천으로 뷰티·라이프 확장 |
| **카카오스타일(지그재그)** | 텍스트로 못 찾는 스타일 | 직잭렌즈(이미지 검색), 개인화 추천 | GA | 1030 여성 쇼핑 빅데이터, 실시간 클릭률 | 컴퓨터비전, 개인화 추천 | 이미지 검색 이용자 급증(디토 소비) |
| **컬리** | 신선식품 탐색·재구매·검색 실패 | LLM/Vertex 검색, Collaborative Embedding 추천, AI 컬렉션 자동생성, AICS, 크리에이티브 AI | 검색·추천 GA/베타, AICS GA, 자체 쇼핑 에이전트 미출시 | 큐레이션 상품 상세(70+ 평가기준), 구매이력, 콜드체인·재고 | RQ-VAE Semantic ID, Transformer+Knowledge Distillation, RAG, Vertex AI Search | 큐레이션 데이터 풍부, 원지랩스 인수(2026.6)로 AI 내재화 |
| **오늘의집** | 인테리어 상상·배치 어려움 | AI 방꾸미기, 3D 인테리어, 유사 이미지 추천 | GA | 인테리어 이미지·콘텐츠, 도면 | 딥러닝 이미지 유사도, 생성형 이미지 | 콘텐츠→커머스, 3D·AI 검색 24배↑ |

### 3. 해외 주요 사례

| 기업 | 고객 문제 | AI 기능 | 현재 상태 | 핵심 데이터 | 기술 | 특징 |
|---|---|---|---|---|---|---|
| **Amazon** | 방대한 선택지, 정보·비교 부담 | Rufus→Alexa for Shopping, COSMO 지식그래프 검색, Compare | Rufus 2024→2026.5 Alexa for Shopping 통합(美 전체) | 25년+ 카탈로그·리뷰·Q&A·구매이력 | 생성형+agentic LLM, COSMO 상식 지식그래프 | 폐쇄형(자사 생태계 유지), 개인화 우위 |
| **Walmart** | 목표 기반 쇼핑(파티·주간 저녁) | Sparky(agentic 밀플래닝·보충·다단계), Marty(셀러) | Sparky 2025.6 출시, GA(웹·앱·매장) | 카탈로그·재고·가격·풀필먼트 | 리테일 특화 LLM, agentic 멀티스텝 | 개방형(ChatGPT/Gemini 연동), 옴니채널 실물 이행 |
| **Zalando** | 영감 부족, 무엇을 살지 판단 | Zalando Assistant(맥락 스타일링), Trend Spotter, Size&Fit AI | GA(25개 시장, 현지어) | 유럽 패션 카탈로그·행동·반품 데이터 | 자체 모델+OpenAI LLM | 맥락(날씨·장소·행사) 이해, 반품 감소 연결 |
| **Instacart** | "저녁 뭐 먹지"→장보기 복잡 | Ask Instacart(생성형 검색), ChatGPT 앱(레시피→장바구니) | GA, ChatGPT 앱 2025.12 | 10억+ 상품, 8만+ 매장(1,500+ 배너) | GPT-4o+자체 모델, GPT-4V(비전) | Grocery agentic 선도 |
| **Alibaba** | B2B 소싱·상품 발굴 복잡 | Accio Agent(소싱 자동화 ~70%), Taobao gen AI CS | Accio Agent 2025.8, Accio Work 2026.3 | 10억 리스팅·5000만 공급자 프로필 | Qwen LLM, agentic 워크플로 | B2B agentic 소싱 선도 |
| **Google** | 검색→구매 결정 여정 | AI Mode 쇼핑, 가상 피팅, agentic checkout | 美 GA, 180개국 확대 | Shopping Graph 500억+ 리스팅 | Gemini + query fan-out + Shopping Graph | 최대 규모 Product Intelligence |
| **Perplexity** | 리서치→구매 단절 | Buy with Pro, 무료 agentic shopping, Snap to Shop | Buy with Pro 2024말~2025, 무료판 2025.11 | 자사 인덱스+머천트 피드(5000+) | 답변 엔진+PayPal 결제 | 검색 정확도→구매, 머천트 수수료 0% |
| **OpenAI(ChatGPT)** | 채팅에서 바로 구매 | Instant Checkout(ACP), 리테일러 앱(Instacart·Target·DoorDash) | 2025.9 출시→2026.3 앱 중심 선회 | 파트너 카탈로그 | ACP(Stripe 공동개발), 앱 SDK | 프로토콜 주도, 직접결제는 축소 |
| **Shopify** | 셀러 운영 부담, AI 채널 노출 | Magic(콘텐츠 생성), Sidekick(운영 어시스턴트), Agentic Storefronts | GA(전 플랜 무료) | 셀러 카탈로그·스토어 데이터 | LLM, UCP(Google 공동개발) | 셀러 AI + AI채널 유통 |

### 4. Deep Dive (핵심 기능 심층 분석)

**4-1. Amazon Rufus → Alexa for Shopping (대화형 쇼핑 + 지식그래프)**
- *Problem*: 상품이 너무 많고, 각 상품이 나에게 맞을지 판단이 어렵다. 검색어로 조건을 표현하기 어렵다.
- *Existing*: 키워드 검색→필터→상품페이지→리뷰 정독→비교.
- *AI Solution*: Rufus는 Amazon 카탈로그·리뷰·커뮤니티 Q&A·웹 정보로 학습된 생성형 어시스턴트로 답변·비교·추천을 수행. 2026년 5월 13일 Alexa+와 통합돼 'Alexa for Shopping'으로 재편(기능·데이터·추천 로직은 동일, 명칭만 변경). 장바구니에서 'Compare with similar items'로 결제 직전 비교 제공.
- *Model/System*: 생성형+agentic LLM. 검색 인프라 하부에 **COSMO** 상식 지식그래프가 상품을 사용자 의도(용도·대상·행사·장소·이유)와 연결.
- *Data*: 25년+ 축적 카탈로그·리뷰·Q&A·개인 구매이력(개인화 핵심).
- *Evaluation(회사 발표)*: Amazon Q4 2025 실적 발표(2026.2, Andy Jassy)에서 Rufus는 2025년 3억+ 명 사용, MAU 전년比 149% 증가, 상호작용 210% 증가, 약 120억 달러 증분 매출을 견인했고, "Rufus를 사용한 고객은 구매 완료 확률이 약 60% 높다"고 밝힘. Jassy는 Rufus를 "the AI agent"로 규정. *회사 자체 보고 수치.*
- *Business Value*: 리서치·구매를 자사 플랫폼에 유지(외부 AI 이탈 방어).
- *Limitations*: 미국 우선, 타 지역 롤아웃 지연. Rufus ads(광고 삽입) 도입 논란.

**4-2. Walmart Sparky (Agentic Commerce의 실물 이행)**
- *Problem*: "쿡아웃 준비", "주간 저녁 계획" 같이 목표는 있으나 상품 리스트 브라우징이 번거롭다.
- *AI Solution*: 목표를 말하면 계획·추론·실행(plan-reason-act)해 카탈로그·재고·가격·풀필먼트를 가로질러 완성된 장바구니를 제공. 개인화 보충(replenishment)·밀플래닝 추가. ChatGPT 연동(2026.3)으로 발견→로열티 연결→즉시 결제.
- *Evaluation(회사 발표)*: Walmart Q4 FY2026 실적콜(2026.2.19)에서 CEO John Furner는 "고객 인게이지먼트가 상승했고, Sparky를 사용하는 고객의 평균 주문금액(AOV)은 비사용자보다 약 35% 높다"고 밝힘. 앱 사용자 절반이 Sparky를 이용했고, 설문에서 81%가 구매 전 상품 가용성·사양 확인에 사용. *회사 자체 보고.*
- *Business Value*: "intent-driven commerce"; AI 인게이지먼트를 빠른 배송·픽업의 "즉각적 물리적 결과"로 전환.
- *Limitations*: agentic commerce 초기, 광고와 추천 혼재 우려.

**4-3. 네이버 쇼핑 AI 에이전트 (멀티에이전트 + 커머스 LLM)**
- *Problem*: 상품 과다, 모호한 검색어, 비교·타이밍 판단 어려움.
- *AI Solution*: 검색창에 키워드 입력 시 탐색 가이드·'AI에게 물어보기' 제안→대화형으로 상품군·리뷰·관련문서 비교·추천. 탐색→비교→추천을 서브에이전트로 분해한 멀티에이전트 구조.
- *Model/System*: 커머스 특화 LLM '쇼핑 인텔리전스'(가격·배송·속성·선호 학습), 자사·외부 모델 중 최적 선택, HyperCLOVA X.
- *Timeline*: 2~3주 사내 테스트 후 2026.2.26 베타 1.0, 2026.7 정식 확대.
- *Data Advantage*: 27년 검색+10여 년 쇼핑 생태계, 네이버페이 결제 인프라로 검색→구매 폐루프.
- *Business Value(회사 발표)*: AI 쇼핑 가이드(2025.3) 6개월 후 상품 클릭 비율 20% 증가; 재구매·단골거래 증가. 컬리N마트 PB 상품이 식품 카테고리에 포함.

**4-4. 쿠팡 '상품 한눈에 보기' (챗봇 없는 의사결정 지원)**
- *Problem*: 상품 설명이 길고, 비교하려면 여러 페이지를 오가야 한다.
- *AI Solution*: 주요 카테고리에서 고객이 묻기 전에 AI가 설명 핵심을 하이라이트하고, 탐색 기록 기반으로 자동 비교 정보·인포그래픽·리뷰 요약을 시각화(2026.8.7 발표). "챗봇 검색을 넘어" 선제적 제공.
- *Model/System*: 생성형 AI. 광고 플랫폼은 RAG(Amazon Bedrock Knowledge Base) 기반, 프롬프트에 정확 수치 응답 원칙 명시, 다중 모델 평가로 할루시네이션 통제.
- *Data*: 전 국민 절반 구매·검색 빅데이터, 탐색기록, 리뷰.
- *특징*: 대화형 UI 대신 "묻기 전에 답을 보여주는" 접근으로 차별화.

**4-5. Zalando Assistant (맥락→구매조건 변환의 모범)**
- *Problem*: "11월 바르셀로나 아빠 60세 생신에 뭘 입지?" 같은 상황을 상품 조건으로 못 옮긴다.
- *AI Solution*: 위치·날씨·행사 맥락을 이해해 아웃핏 제안. Size&Fit AI로 사전 사이즈 선택.
- *Model/System*: 자체 모델 + OpenAI LLM, 25개 시장 현지어.
- *Business Value(회사 발표)*: Fashion Assistant 파일럿에서 고가치 상호작용(좋아요·장바구니 담기) +40%; Size&Fit는 2025년 사이즈 관련 반품을 연 8% 방지, Virtual Fitting Room 파일럿은 최대 40% 반품 감소; AI생성 콘텐츠 비중 1년 만에 90%로 캠페인 제작 6주→며칠, 매칭 정밀도로 장바구니 담기 +13%.
- *특징*: 대화형 AI가 이미 결제 가능(shoppable)으로 진화, 대화형 AI가 가장 많이 추천하는 패션 플랫폼.

**4-6. Instacart (Grocery Agentic — 컬리 최대 참고 사례)**
- *Problem*: "저녁 뭐 먹지"는 예산·식이제한·조리난이도·취향이 얽힌 가장 복잡한 질문.
- *AI Solution*: Ask Instacart(생성형 검색)로 "타코에 좋은 생선?" 같은 질문에 답하고 재료를 장바구니로. GPT-4V로 손글씨 레시피·쇼핑리스트를 디지털 장바구니로 변환. ChatGPT 앱(2025.12)에서 레시피→카트→결제.
- *Data Advantage*: 10억+ 쇼핑 가능 상품, 1,500+ 리테일 배너·85,000 매장 카탈로그.
- *Limitations*: 생성형 레시피가 비현실적·부정확한 사례(404 media 보도: 존재하지 않는 'monito sauce' 등) — Grocery에서 할루시네이션 리스크의 대표 경고.

**4-7. Google AI Mode + Shopping Graph (최대 Product Intelligence)**
- *AI Solution*: Gemini 대화형 + Shopping Graph로 영감→비교→구매. 가상 피팅(사용자 사진), agentic checkout(가격 추적 후 자동 구매).
- *Scale*: Google 공식 블로그(2025.11.13, VP Vidhya Srinivasan)에 따르면 Shopping Graph는 "500억+(more than 50 billion) 상품 리스팅"을 보유하고 "매시간 20억+ 리스팅이 갱신"된다.
- *특징*: query fan-out으로 복잡한 질의를 하위주제로 분해. 사실상 zero-click. 함의: Product Intelligence 규모가 곧 경쟁력.

**4-8. Perplexity Buy with Pro / OpenAI Instant Checkout (Agentic Checkout의 현실)**
- *Perplexity*: 답변에서 바로 원클릭 결제(PayPal), 무료판 agentic shopping(2025.11), Snap to Shop. Pro 사용자는 평균 주문금액이 일반 대비 57% 높다는 분석.
- *OpenAI*: Instant Checkout(2025.9, Etsy→Shopify)은 ACP 기반이나, 2026.3 단일상품·프로모션·세금 미비 등 한계로 직접결제 축소, 리테일러 앱(Target·Instacart·DoorDash) 중심으로 선회.
- *함의*: **Agentic Checkout은 기술보다 운영(세금·다중장바구니·프로모션)이 병목이다.** 자율결제는 2026년에도 소규모.

**4-9. 무신사 (패션 특화 + 에이전트 실험)**
- *Problem*: 추천 과잉·피로, 텍스트로 표현 안 되는 스타일/핏.
- *AI Solution*: '내 옷장' 초개인화 추천(2025.5), 이미지·스타일링 검색(최대 50여 개 유사상품), 후기 요약 앱, 무신사 에이전트 데모(2025.11 OpenAI DevDay Seoul: ChatGPT 채팅환경 상품 추천·후기 요약 앱 + 무신사 에이전트 기반 추천).
- *Data Advantage*: 1500만 회원 취향·구매·스타일 로그, 8000+ 브랜드.
- *Business Value(회사 발표)*: '무신사 스토어 추천판' 고도화 후 구매 고객수 전년比 180%+ 증가, 거래액 4배 확대.
- *현재 상태*: 추천·이미지검색 GA, 에이전트는 데모 단계. 전사 AI 전환·AI 리터러시 선언(2025.11).

**4-10. 컬리 개인화 추천 (Collaborative Embedding)**
- *Problem*: 신선식품 반복구매·취향 반영, 신규상품 콜드스타트.
- *AI Solution*: 사용자 행동을 '언어'로 보는 Collaborative Embedding. RQ-VAE Semantic ID로 풍부한 상품 상세 텍스트를 코드로 압축(콜드스타트 대응). Dual-Head(Generative+Retrieval)+Knowledge Distillation.
- *Evaluation(컬리 tech blog, ~1주 A/B)*: '세일' 지면 ATC(장바구니 전환) +32.2%·ARPU +44.9%; '놓치면 후회할 가격' 지면 ATC +138.7%·ARPU +140.1%; CRM 캠페인 CTR +55.6%. 앞서 장바구니 추천("혹시 구매할 때 되지 않으셨나요?")은 구매전환율 약 10% 상승. *회사 자체 보고, 미감사.*
- *Data Advantage*: 큐레이션 기반 풍부한 상품 상세(스토리·원산지·제조방식), 70+ 상품위원회 평가기준.

### 5. Product Intelligence 사례 (별도 분석)

**Raw Product Data → AI Product Understanding → Structured Product Knowledge → Search/Rec/Assistant** 구조를 구축한 대표 사례:

- **Amazon COSMO**: 기존 이커머스 지식그래프가 상품 속성(isA 등 사실지식)에 머문 반면, COSMO는 대규모 행동로그에서 **사용자 중심 상식(commonsense)**을 LLM으로 추출해 상품을 용도·대상·행사·장소·이유와 연결. 30k 지시문으로 18개 카테고리로 확장, 검색·랭킹·Rufus에 서빙. SIGMOD 2024 논문으로 공개(신뢰도 높음). 셀러는 키워드 매칭만으로는 노출이 줄어드는 구조.
- **Google Shopping Graph**: 500억+ 리스팅, 시간당 20억+ 갱신. Gemini의 추론과 결합해 상품 인텔리전스 제공.
- **네이버 '쇼핑 인텔리전스'**: 가격·배송·상품속성·사용자 선호를 학습한 커머스 특화 LLM.
- **컬리 RQ-VAE Semantic ID**: 상품 상세 텍스트(스토리·원산지·제조·콘셉트)를 코드 시퀀스로 변환, 신규상품도 텍스트만 있으면 즉시 시스템 언어로 편입(콜드스타트 해결). 큐레이션 플랫폼이라 상세정보가 풍부한 것이 전제.
- **Alibaba Accio**: 10억 리스팅·5000만 공급자 프로필 학습(B2B 소싱).

**분석**: Product Intelligence는 산업별로 중요한 축이 다르다. 패션=색상·소재·핏·스타일·occasion, 전자제품=사양·호환성·용도, Grocery=원재료·영양·맛·조리·보관·신선도. Grocery에서는 **재구매 주기·식이제약·조리맥락**이라는 시간·상황 축이 추가된다.

### 6. Conversational / Agentic Commerce 실행 단계 비교

| 기업/서비스 | Search | Reasoning | Recommend | Compare | Cart | Purchase |
|---|---|---|---|---|---|---|
| Amazon Alexa for Shopping | ✅ | ✅ | ✅ | ✅ | ✅ | 진행중(agentic) |
| Walmart Sparky | ✅ | ✅ | ✅ | ✅ | ✅ | ✅(풀필먼트 연결) |
| 네이버 쇼핑 에이전트 | ✅ | ✅ | ✅ | ✅ | 부분 | 네이버페이 연결 |
| Zalando Assistant | ✅ | ✅ | ✅ | 부분 | shoppable | 부분 |
| Instacart(ChatGPT앱) | ✅ | ✅ | ✅ | 부분 | ✅ | ✅(Instant Checkout) |
| Perplexity Buy with Pro | ✅ | ✅ | ✅ | ✅ | 부분 | ✅(원클릭) |
| 쿠팡 상품 한눈에 보기 | ✅ | 부분 | ✅ | ✅ | ✕ | ✕ |
| 무신사 에이전트 | ✅ | ✅ | ✅ | 부분 | 데모 | 데모 |
| 컬리 | ✅ | 부분 | ✅ | ✕ | ✕(추천만) | ✕ |

**성숙도 판정**: Walmart Sparky·Instacart(ChatGPT)가 Level 4에 가장 근접(실제 카트·결제·이행). Amazon·네이버·Perplexity는 Level 3~4 경계. Zalando·무신사·쿠팡은 Level 2~3. 컬리는 Level 1~2(자사 에이전트 미출시, 외부는 네이버 경유).

### 7. Post-purchase AI 사례 (얇음 자체가 결과)

- **재구매/보충(Replenishment)**: Walmart Sparky가 개인화 replenishment 추가; Samsung Bespoke 냉장고+Instacart(AI Vision Inside로 식품 인식→보충 주문, 2025).
- **CS/반품**: 컬리 AICS가 1:1 문의 당일 접수의 약 40% 처리; Alibaba Taobao gen AI로 상담원 진단·해결 보조.
- **활용/사용법 지원**: 뚜렷한 대형 사례가 드묾. 조립·관리·스타일링·유지관리 등 구매 후 활용을 AI로 돕는 사례는 산발적이며, 오늘의집 방꾸미기 등은 대부분 구매 전 시각화다.

**결론(합리적 추론)**: 이커머스 AI는 여전히 구매 전 Conversion 최적화에 편중돼 있다. 구매 후 경험·Retention 확장은 **선도기업만 실험 중이며 명확한 성공사례가 적은 영역**이라 차별화·실험 가치가 높다.

### 8. 국내 vs 해외 차이

- **미국**: agentic commerce·자율결제 실험 최전선(Amazon·Walmart·OpenAI·Perplexity·Google). 프로토콜(ACP/UCP) 주도. 외부 AI 플랫폼이 커머스 채널화.
- **중국**: B2B 소싱 agentic(Alibaba Accio)과 CS 생성형 AI가 강세. 상품·공급자 초대규모 데이터 활용.
- **유럽**: Zalando처럼 '영감·스타일링' 등 브랜드 경험·콘텐츠 중심 + 반품 감소 등 운영 연결.
- **한국**: 2025~2026년 급속 추격. 네이버가 커머스 LLM·멀티에이전트로 선도, 쿠팡은 데이터·물류 기반 선제적 비교, 무신사·에이블리·지그재그는 패션 특화 개인화·이미지·생성형 콘텐츠, 컬리는 Grocery 특화 추천·검색. 다만 자율결제·외부 플랫폼 연동은 미국보다 뒤.

### 9. 안전성과 통제

- **쿠팡**: RAG(Bedrock Knowledge Base) + 프롬프트 정확 수치 원칙 + 다중 모델 평가로 할루시네이션 통제(공개 확인).
- **컬리**: 배송/도메인 지식에 LLM Wiki+RAG 혼합, 검색은 Vertex AI Search로 의미·맥락 보정.
- **원칙(합리적 추론)**: 식품·뷰티·건강처럼 민감정보가 얽힌 Grocery는 LLM 단독 판단 금지, DB·Search·Rule·Tool 경유 구조가 필수. Instacart 비현실 레시피 사례가 반례 교훈.

### 10. 공통 패턴과 시장 변화

- **이미 Commodity**: 개인화 추천, 이미지 검색, 리뷰 요약, 오타·유의어 보정 검색.
- **빠르게 확산 중**: 생성형 자연어 검색, 대화형 쇼핑 어시스턴트, 상품 비교·의사결정 지원, 커머스 특화 LLM/지식그래프.
- **선도기업만 실험 중**: 완전 agentic 카트 구성·자율결제, 외부 AI 플랫폼 연동, 개인화 replenishment.
- **명확한 성공사례가 적음**: 구매 후 활용·관리 지원 AI, agentic checkout의 운영 안정화.

**진화 패턴(조사로 뒷받침됨)**: Search → Conversational Search → Shopping Assistant → Decision Assistant → Shopping Agent. 그리고 Recommendation → Personalization → Context-aware → (초기) Agentic Personalization. 단, 마지막 단계는 아직 초기.

---

## Recommendations (컬리 관점, 단계별)

### 즉시(0~6개월): 이미 검증된 패턴을 Grocery로 이식
1. **생성형 자연어·의도 기반 검색 정식화.** 컬리는 이미 Vertex AI Search로 NR(결과없음)을 개선하고 LLM 검색 베타를 진행 중이므로, 이를 **레시피·식이·상황 맥락 검색**("아이 이유식용 무농약 채소", "손님상 15분 요리")으로 확장. *벤치마크: 검색 결과없음 비율, 검색 후 장바구니 전환율, 검색 이탈률.*
2. **의사결정 지원형 상품 비교/설명 도입(쿠팡 '상품 한눈에 보기' 벤치).** 원산지·등급·보관·조리 차이가 큰 신선식품에서 "묻기 전에 비교를 보여주는" 방식이 유효. LLM은 판단하지 않고 DB·RAG·Rule을 경유해 할루시네이션 통제.

### 중기(6~18개월): 강점 데이터로 차별화
3. **레시피→장바구니 agentic 흐름(Instacart 벤치).** Grocery agentic의 가장 검증된 형태. 컬리 상품 상세·큐레이션과 결합. *벤치마크: 레시피 시작 세션의 장바구니 완성률, AOV.*
4. **큐레이션 데이터 기반 Product Intelligence 심화.** 70+ 상품위원회 평가기준·상세 스토리를 구조화해 "저염·아이 반찬·15분 조리" 같은 복합 조건을 attribute로 해석하는 컬리만의 지식 계층 구축(COSMO·Shopping Graph의 Grocery판).
5. **콜드체인·재고·배송 데이터를 추천/에이전트에 실시간 반영.** 신선도·품절·새벽배송 가능여부를 제안에 반영해 Walmart식 "즉각적 물리적 결과"를 Grocery에서 구현.

### 장기(18개월+): 비어 있는 영역 선점
6. **구매 후 활용·재구매 AI(업계 공백, 최대 실험 가치).** 산 재료로 만들 수 있는 요리, 보관·손질법, 남은 재료 활용, 소비기한 임박 알림+활용 제안. 재구매·보충 자동화(소비 주기 예측 기반 "떨어질 때쯤" 제안).

### 하지 말아야 할 것
- 범용 개인화 추천·이미지 검색·리뷰 요약에 추가 투자 집중: 이미 commodity이고 컬리는 이미 상당 수준 도달(ATC/ARPU 대폭 개선 보고). 
- 자체 범용 쇼핑 에이전트를 처음부터 구축: 외부 노출은 네이버 컬리N마트 경유로 부분 확보됨. **강점 데이터에 특화**가 유리.

### 판단을 바꿀 벤치마크(트리거)
- Agentic checkout의 운영(세금·프로모션·다중장바구니)이 안정화되고 국내 결제 인프라가 표준화되면 → 자체 에이전트·외부 연동 투자 확대.
- 경쟁사(쿠팡·네이버)가 Grocery 구매 후 AI를 선점하는 신호가 보이면 → 6번 우선순위 즉시 상향.

**컬리에서만 가능한 차별화(합리적 추론)**: ① 엄선된 상품에 담긴 **풍부한 상세 콘텐츠**(맛·조리·보관·스토리)를 Product Intelligence로 전환, ② **콜드체인·새벽배송**을 AI 제안의 실물 이행으로 즉시 연결, ③ **식생활 중심의 구매 전·후 폐루프**(무엇을 먹을지→장바구니→배송→활용/재구매). 이는 범용 대형 플랫폼이 그대로 복제하기 어려운 조합이다.

---

## Caveats

- **성과 수치의 상당수는 회사 자체 발표이며 독립 감사를 거치지 않았다.** Rufus(MAU +149%, 상호작용 +210%, 증분매출 ~120억 달러, 구매완료 확률 ~60%↑), Sparky(AOV +35%), Zalando(+40%/+13%/-8%), 무신사(180%/4배), 컬리 tech blog A/B(ATC/ARPU/CTR), 네이버(클릭 20%↑)는 모두 기업 보고 기준이며 측정 기간(대개 ~1주 A/B)과 지면이 제한적이다. Rufus의 인게이지먼트 지표는 발표 시점에 따라 수치가 달라진 사례가 있어(초기 실적콜의 +115%/+400% 등) 최신 Q4 2025 수치를 우선 사용했다.
- **일부 기능은 특정 국가·베타 한정이다.** Alexa for Shopping·Google AI Mode·Perplexity·OpenAI Instant Checkout은 주로 미국 우선, 네이버 쇼핑 에이전트는 2026.2 베타→7월 확대, 무신사 에이전트는 데모 단계.
- **Agentic checkout은 변동성이 크다.** OpenAI Instant Checkout은 2025.9 출시 후 2026.3 직접결제를 축소하고 앱 중심으로 선회했다. 자율결제의 지속 가능성은 아직 불확실하다.
- **컬리 관련 일부 항목은 추가 확인이 필요하다.** Vertex AI Search A/B의 정량 결과와 자체 대화형 쇼핑 에이전트 출시 여부는 공개 확인되지 않았다(2026.8 기준 미출시). 컬리 고객향 리뷰 요약 기능은 확인되지 않았다(쿠팡·네이버는 확인됨).
- **내부 모델·기술 세부는 대부분 비공개**이며, 본 보고서는 확인된 사실 / 회사 발표 수치 / 합리적 추론 / 추가 확인 필요를 구분해 표기했다.