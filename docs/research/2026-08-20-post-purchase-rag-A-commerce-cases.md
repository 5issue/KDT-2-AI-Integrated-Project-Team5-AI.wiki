> **출처**: 리서치 에이전트(Claude, 2026-08-20) 생성 원문. 사용자가 작성·검토한 문서가
> 아니며, 인용 전 개별 출처 확인이 필요하다. 프로젝트 방향 전환(구매 이후 RAG 어시스턴트)
> 리서치 3건 중 A. 종합은 별도 제안 문서에서 한다.

# 커머스·푸드 도메인 RAG 챗봇 사례 조사 보고서
**컬리 'AI 푸드 어시스턴트'(구매 이후 식자재 관리 챗봇) 기획 참고용 / 조사일: 2026-08-20**

## 0. 조사 범위와 방법

- 그로서리·커머스 AI 어시스턴트 중 RAG(검색 증강 생성, 답변 생성 전에 지식베이스를 검색해 근거를 주입하는 방식) 또는 grounding을 공개적으로 밝힌 사례를 웹 검색·원문 확인으로 조사했다.
- 확인하지 못한 것은 명시했고, 공개 자료에 없는 부분의 해석은 [추측]으로 표시했다.
- 한계: 검색 도구가 미국 중심이라 쿠팡·SSG의 내부 아키텍처(RAG 여부)는 보도자료 수준까지만 확인 가능했다.

---

## 1. 그로서리/커머스 AI 어시스턴트 — RAG 공개 사례

### 1-1. Amazon Rufus (아마존)

- **기능**: 아마존 앱/웹 내 대화형 쇼핑 어시스턴트. 상품 비교, 용도 질문("러닝화와 트레일화 차이"), 특정 상품 상세 질문, 트렌드 질문까지 처리. 2024년 2월 베타 출시.
- **지식베이스 구성**: 아마존 공식 기술 블로그가 RAG 사용을 명시. 검색 대상은 (1) **상품 카탈로그 전체**, (2) **고객 리뷰**, (3) **커뮤니티 Q&A**, (4) 웹 공개 정보(NYT, Good Housekeeping 등 외부 매체), 그리고 (5) **Stores API 실시간 호출**(가격·재고 같은 구조화 데이터). 원문 표현: "pulls information from sources it knows to be reliable, such as customer reviews, the product catalogue, and community questions and answers, along with calling relevant Stores APIs."
- **질문 → 검색 → 답변 흐름**: "이 텐트 4인 가족에 충분해?" → 해당 상품 상세 페이지의 스펙 + 리뷰 + Q&A 검색 → 근거를 반영한 요약 답변 + 상품 카드 렌더링(스트리밍 중 내부 시스템 조회로 상품 요소를 채워 넣는 "hydration" 구조).
- **성과 근거**: 출시 후 3억 명 이상 사용, 2025년 4분기 실적 발표 기준 연 환산 약 120억 달러의 증분 매출 기여 주장(아마존 발표 인용 보도). 다만 이 수치는 아마존 자체 발표다.
- **실패 근거**: Washington Post·ConsumerAffairs 리뷰(2024.11)에서 "자주 틀린다" 평가 — 스펙 환각, 가격 지어냄, 품절 상품을 구매 가능으로 안내. 셀러 포럼에는 "내 상품에 대해 허위 비방 정보 생성" 민원 다수(2024–2025).
- **출처**: [Amazon Science 기술 블로그 (2024.10)](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus), [aboutamazon.com](https://www.aboutamazon.com/news/retail/amazon-rufus-ai-assistant-personalized-shopping-features), [ConsumerAffairs (2024.11)](https://www.consumeraffairs.com/news/amazons-ai-shopping-assistant-rufus-is-often-wrong-110724.html), [셀러 포럼 사례](https://sellercentral.amazon.com/seller-forums/discussions/t/f4e1dfd6-53d0-4168-bcc3-7108847a8b18)
- **컬리 시사점**: 리뷰+카탈로그+실시간 API를 섞은 RAG도 스펙·가격 환각을 못 막았다 — 가격·기한 같은 수치는 생성이 아니라 구조화 데이터 직접 조회로 처리해야 한다.

### 1-2. Instacart — Ask Instacart → Cart Assistant (인스타카트)

- **기능**: 2023년 5월 발표, 10월 롤아웃된 "Ask Instacart"(검색창 내 AI 질의응답: "구운 치킨에 곁들일 요리는?", "글루텐프리 간식 추천")가 2025~2026년 "Cart Assistant"(리테일러에 화이트라벨 제공되는 AI 쇼핑 어시스턴트)로 발전. 레시피 제안 → 원탭 장바구니 전환이 핵심.
- **지식베이스 구성**: (1) **80,000개 매장·10억+ 상품의 자체 카탈로그 데이터**, (2) **리테일러 자체 레시피 콘텐츠를 우선 검색**("prioritize a retailer's own recipe content when available"), (3) **실시간 재고·로열티 데이터**, (4) 구매 이력 기반 개인화. 생성은 OpenAI GPT + 자체 모델.
- **질문 → 검색 → 답변 흐름**: "30분 안에 되는 저녁 아이디어" → 리테일러 레시피 DB + 해당 지역 매장의 실시간 재고 검색 → 재고에 있는 상품으로 구성된 레시피·장바구니 제안("shoppable, in-stock recommendations").
- **환각 대응**: "Ask Instacart is a highly specialized model designed to only respond to relevant food-related questions" — 음식 관련 질문만 답하도록 주제를 제한하는 가드레일을 공식 명시.
- **성과·실패 근거**: 정량 성과 미공개(확인 못 함). 반면 2024년 2월 404 Media가 **AI 생성 레시피의 환각**을 폭로 — 존재하지 않는 재료("Monito sauce 1컵"), 불가능한 계량("3과 1/5 티스푼"), 물리적으로 불가능한 AI 생성 음식 이미지. Instacart는 문제 이미지·레시피를 조용히 삭제.
- **출처**: [Ask Instacart 공식 발표 (2023)](https://company.instacart.com/updates/bringing-inspirational-ai-powered-search-to-the-instacart-app-with-ask-instacart), [Cart Assistant 발표 (2025–2026)](https://company.instacart.com/enterprise-blog/cart-assistant-from-instacart), [404 Media (2024.02)](https://www.404media.co/instacarts-ai-recipes-look-literally-impossible/), [PC Gamer (2024.02)](https://www.pcgamer.com/grocery-delivery-service-instacart-has-been-using-ai-to-make-up-impossible-recipes-and-generate-images-of-horrifying-and-hilarious-food/)
- **컬리 시사점**: 레시피는 LLM이 자유 생성하게 두면 반드시 사고가 난다 — 검수된 자체 레시피 DB를 검색해 재고와 매칭하는 구조(리테일러 레시피 우선 검색)가 업계 정답으로 수렴했다.

### 1-3. Walmart — Sparky + Wallaby (월마트)

- **기능**: 2024년 1월 생성형 검색 도입("축구 관람 파티 준비물" 같은 목적 기반 검색) → 2025년 6월 앱 내 어시스턴트 "Sparky" 전면 출시. 상품 검색·비교·**리뷰 종합(synthesizing reviews)**·행사 기반 추천. 재주문, 멀티모달 입력은 로드맵.
- **지식베이스 구성**: (1) **Walmart.com 상품 정보(구조화 속성 포함)**, (2) **고객 리뷰**, (3) 카테고리 메타데이터. 기반 모델은 수십 년치 내부 데이터로 학습한 자체 LLM "Wallaby"(2024.10 공개)를 외부 LLM과 조합.
- **질문 → 검색 → 답변 흐름**: "아이 생일파티 준비해줘" → 의도 해석 → 카탈로그·리뷰 검색 → 카테고리별 추천 묶음 + **"이 답변은 Walmart.com 내 정보와 고객 리뷰를 사용했습니다"라는 출처 문구 표시**.
- **성과 근거**: FY26 4분기 실적 콜 기준 앱 사용자의 약 절반이 Sparky 사용 경험, 사용 고객의 평균 주문액이 미사용 고객보다 약 35% 높다고 발표(월마트 자체 발표, 상관관계일 수 있음 [추측]).
- **실패·한계 근거**: 구매 이력 기반 개인화가 실제로는 미작동한다는 분석(2025), 상품 데이터가 부실한 SKU는 재고가 있어도 추천에서 누락. 월마트 AI 총괄이 ChatGPT 경유 판매(Instant Checkout)는 자사 사이트 대비 전환율 3배 낮아 "실망스럽다"고 Wired에 언급.
- **출처**: [Retail Dive — Sparky 출시 (2025.06)](https://www.retaildive.com/news/walmart-launches-generative-ai-assistant-sparky/750300/), [Retail Dive — Wallaby (2024.10)](https://www.retaildive.com/news/walmart-ai-large-language-model-internal-data-personalization/729449/), [Walmart 공식 Sparky 안내](https://www.walmart.com/help/article/sparky/c00bf20f6b154bc6b54837d8a02e3e82), [출처 표시 분석](https://retailmediabreakfastclub.com/walmarts-sparky-ai-assistant-a-late-mover/), [agentic 커머스 한계 분석](https://matthopkins.com/business/agentic-commerce-reality-check-walmart/)
- **컬리 시사점**: 답변 하단에 "무엇을 근거로 했는지" 한 줄 명시하는 것이 쇼핑 어시스턴트 중 Sparky만의 차별점으로 평가받았다 — 저비용·고효과 신뢰 장치.

### 1-4. Kroger — AI Shopping Assistant (크로거)

- **기능**: 2026년 1월 NRF에서 발표. Google Cloud Gemini Enterprise 기반. 주간 식단 계획, 예산 내 장바구니 구성, 손글씨 장보기 목록/레시피 카드 사진·URL 입력 → 상품 매칭·장바구니 자동 구성. 요청을 "쇼핑 가능한 재료 목록이 붙은 가이드 레시피"로 변환.
- **지식베이스 구성**: **크로거 독점 데이터(proprietary data) + 실시간 상품 구색·가격·재고(real-time assortment, pricing and availability)**를 근거로 추천한다고 명시. Instacart Cart Assistant도 병행 도입.
- **질문 → 검색 → 답변 흐름**: "주 예산 80달러로 4인 가족 저녁 5끼" → 레시피·카탈로그·실시간 가격 검색 → 예산 제약을 만족하는 식단 + 장바구니.
- **성과 근거**: 출시 직후라 정량 성과 미확인(확인 못 함).
- **출처**: [Kroger IR 보도자료 (2026)](https://ir.kroger.com/news/news-details/2026/Kroger-Scales-Generative-AI-Strategy-with-Google-Cloud-to-Drive-Digital-Growth-and-Personalization/default.aspx), [Grocery Dive (2026.01)](https://www.grocerydive.com/news/kroger-ai-google-gemini-shopping-assistant-technology-associate-platform-sage-nrf-2026/809435/), [Supermarket News](https://www.supermarketnews.com/grocery-technology/kroger-launches-ai-driven-shopping-agent)
- **컬리 시사점**: "예산"이라는 제약 조건을 대화의 1급 변수로 넣은 점 — 컬리의 "기한 임박 재료"도 같은 방식의 제약 조건형 검색으로 설계 가능하다.

### 1-5. Ocado (오카도, 영국)

- **기능**: 2025년 자사 웹사이트에 **agentic AI 챗봇**(고객 문의 처리)을 사용자 10% 대상 트라이얼 후 확대. AI 검색 개선, ChatGPT/Gemini가 오카도 장바구니를 직접 조작하는 연동, AI 에이전트용 "Personalized LLM API Feed"(식단·지역 기반 쇼핑 에이전트에 구조화 API 제공) 추진.
- **지식베이스 구성**: 공개 자료 기준 고객 서비스 문서·상품 데이터 [추측 — 상세 아키텍처는 미공개]. 별도로 검색 기술사 Empathy.co가 오카도류 그로서리 데이터를 대상으로 한 "Healthy Eating" 생성형 어시스턴트 사례를 문서화(상품 데이터 + 영양 정보 grounding).
- **성과 근거**: 트라이얼 단계로 정량 성과 미확인(확인 못 함).
- **출처**: [The Grocer (2025)](https://www.thegrocer.co.uk/news/ocado-to-ramp-up-use-of-game-changing-ai-to-improve-shopper-experience/715759.article), [Ocado AI 전략 인터뷰](https://www.ocadogroup.com/newsroom/stories/ocados-ai-story), [Empathy.co 사례](https://docs.empathy.co/blog/innovating-in-search-with-ai.html)
- **컬리 시사점**: 챗봇 자체보다 "외부 AI 에이전트가 읽어갈 구조화 API"를 준비하는 방향 — 컬리 지식베이스도 처음부터 API-first로 만들면 챗봇 외 채널에 재사용된다.

### 1-6. Tesco (테스코, 영국)

- **기능**: 앱 내 AI 어시스턴트(OpenAI 계열 컨설팅사 Tomoro AI와 공동 개발). 대화형 식단 계획·레시피 추천 → 재료 장바구니 담기. **"집에 이미 있는 재료를 소진(use up)하고 싶다"고 말하면 그것을 활용한 요리를 제안** — 구매 이후 맥락을 다루는 드문 사례. Clubcard(멤버십) 구매 이력으로 "이미 찬장/냉장고에 있을 법한 것"을 추정.
- **지식베이스 구성**: Clubcard 구매 이력 + 테스코 레시피·상품 데이터 [추측 — RAG 여부를 명시한 원문은 확인 못 함. "Clubcard 정보를 사용해 이미 보유했을 재료를 조언"이라는 공식 설명만 확인].
- **성과 근거**: 2026년 4월 기준 직원 28만 명 대상 선행 테스트 중, 연내 전 고객 출시 예정. 고객 성과는 아직 없음.
- **출처**: [Retail Gazette (2026.04)](https://www.retailgazette.co.uk/blog/2026/04/tesco-trials-ai-shopping-assistant-with-280000-colleagues-ahead-of-customer-rollout/), [Yahoo Finance UK](https://uk.finance.yahoo.com/news/tesco-trials-ai-assistant-help-095539595.html), [Forbes — Tesco agentic AI (2026.08)](https://www.forbes.com/sites/bernardmarr/2026/08/12/tescos-ai-agents-could-soon-do-your-shopping-for-you/)
- **컬리 시사점**: 구매 이력만으로도 "집에 있을 재료"를 추정해 재고 기반 레시피를 제안할 수 있다 — 컬리는 별도 입력 없이 주문 데이터로 냉장고 추정 모델을 시작할 수 있다.

### 1-7. DoorDash — Dasher 지원 RAG 챗봇 (기술적으로 가장 상세한 공개 사례)

- **기능**: 배달원(Dasher) 지원 챗봇. 커머스 상품 추천이 아니라 CS이지만, **그로서리 배달사가 RAG 파이프라인 전체와 환각 수치를 공개한 유일급 사례**라 포함.
- **지식베이스 구성**: 사내 지원 지식베이스 문서(KB articles). 대화 이력을 요약해 검색 쿼리를 만들고, 관련 문서를 검색해 답변 생성.
- **환각 대응 3중 구조**: (1) **LLM Guardrail** — 답변이 검색된 근거에 실제로 기반하는지(groundedness)를 응답마다 실시간 검증, 정책 위반 필터링. "전체 답변을 생성할 때 환각을 일으키는 같은 LLM도, 좁은 단일 질문(이 문장이 이 근거에 있는가)에는 거의 틀리지 않는다"는 설계 원리. (2) **LLM Judge** — 품질 상시 모니터링·평가. (3) 품질 개선 파이프라인(검색 품질·프롬프트 반복 개선).
- **성과 근거**: **환각 90% 감소, 규정 위반 이슈 99% 감소**, 매일 수천 명의 Dasher를 자동 지원(2024, 자사 기술 블로그).
- **출처**: [DoorDash 엔지니어링 블로그 (2024)](https://careersatdoordash.com/blog/large-language-modules-based-dasher-support-automation/), [사례 요약](https://www.zenml.io/llmops-database/rag-based-dasher-support-automation-with-llm-guardrails-and-quality-monitoring)
- **컬리 시사점**: 환각은 프롬프트가 아니라 파이프라인(생성 후 근거 대조 검증 + 상시 평가)으로 잡는다 — 컬리 어시스턴트에 그대로 이식 가능한 청사진.

---

## 2. 한국 커머스 사례

### 2-1. 네이버 — 네이버플러스 스토어 + AI 브리핑

- **기능**: ① 2025년 3월 출시된 AI 쇼핑앱 '네이버플러스 스토어' — HyperCLOVA X 기반으로 상품 데이터 + 사용자 선호·구매 이력·맥락을 결합한 개인화 추천, 'AI 쇼핑가이드'(예: "노트북" 검색 시 용도별 최적 옵션 분류 추천). ② 검색의 'AI 브리핑'(2025년 3월 도입) — 생성 답변에 **근거로 쓴 블로그·카페·외부 웹 출처를 함께 제시**하는 grounding 구조.
- **지식베이스 구성**: 플러스 스토어는 상품 카탈로그 + 행동 데이터. AI 브리핑은 네이버 블로그·카페·외부 웹 문서(분석 결과 인용의 49.3%가 검색 Top10 밖 문서, 자사 플랫폼 우선 경향).
- **성과 근거**: AI 브리핑 인용 수에 따라 창작자에게 활동비를 지급하는 '네이버 메이트' 도입(2026.08 보도) — 근거 콘텐츠 생태계에 직접 투자하는 단계까지 감. 플러스 스토어의 정량 성과는 확인 못 함.
- **출처**: [네이버 공식 보도자료 (2025.03)](https://navercorp.com/media/pressReleasesDetail?seq=32352), [AI타임스](https://www.aitimes.com/news/articleView.html?idxno=168711), [AI 브리핑 인용 분석 (2026)](https://seonews.co.kr/naver-ai-briefing-geo-202605/), [창작자 보상 보도 (2026.08)](https://v.daum.net/v/20260807140448116)
- **컬리 시사점**: RAG의 지속가능성은 "인용될 만한 좋은 근거 문서"의 공급에 달려 있다 — 컬리도 보관법·레시피 원천 콘텐츠 생산 체계를 지식베이스 설계와 함께 기획해야 한다.

### 2-2. 쿠팡

- **기능**: 챗봇형이 아니라 **탐색 동선에 심는 방식**. 2025~2026년 상품 상세 페이지에 AI '상품 한눈에 보기', '상품 하이라이트', 'AI 인포그래픽', '리뷰 요약', 탐색 기록 기반 자동 상품 비교를 적용. 2023년부터 AI 기반 24시간 고객센터(상담 연결·원클릭 문의).
- **지식베이스 구성**: 상품 정보 + 고객 탐색 기록 + 리뷰 [추측 — RAG라는 용어나 아키텍처는 미공개. 생성형 AI를 검색에 도입한다는 보도(2025.10)만 확인].
- **성과 근거**: 정량 성과 미공개(확인 못 함).
- **출처**: [쿠팡 뉴스룸 (2026.08)](https://news.coupang.com/archives/65494/), [뉴스핌 (2026.08)](https://www.newspim.com/news/view/20260807000115), [전자신문 (2025.10)](https://www.etnews.com/20251020000041)
- **컬리 시사점**: "챗봇에 질문하게 만들기"보다 "탐색 중 자동으로 근거 요약을 보여주기"가 국내 1위 사업자의 선택 — 컬리도 챗봇 단일 진입점에 매달리지 말고 상품/주문 페이지에 어시스턴트를 분산 배치할 가치가 있다.

### 2-3. SSG닷컴 (신세계)

- **기능**: 2024년 4월 국내 이커머스 최초 GPT 활용 **리뷰 요약** — 전체 요약 + 만족도·품질·신선도·맛·가격 등 속성별 요약. **식품 상품군 우선 적용, 신선식품은 최근 3개월 리뷰만 사용**(신선도 정보의 시의성 반영).
- **지식베이스 구성**: 고객 리뷰. 자체 자연어 처리로 속성·긍부정 키워드를 먼저 **구조화 추출**한 뒤 GPT가 요약하는 2단계 — 순수 생성이 아니라 "구조화 우선 → 생성" 패턴.
- **성과 근거**: 정량 성과 미공개(확인 못 함). 이후 리뷰 요약이 유통업계 전반으로 확산됐다는 보도(2026).
- **출처**: [신세계그룹 뉴스룸 (2024.04)](https://www.shinsegaegroupnewsroom.com/ssg-dotcom-gpt-review-summary/), [뉴스핌 (2024.04)](https://www.newspim.com/news/view/20240426000956), [디지털투데이 (2026)](https://www.digitaltoday.co.kr/news/articleView.html?idxno=555648)
- **컬리 시사점**: 신선식품 리뷰는 3개월만 쓰는 시간 필터링 — 컬리 지식베이스도 문서마다 유효기간(freshness) 메타데이터가 필수다.

---

## 3. 푸드 도메인 특화 사례

### 3-1. Samsung Food (구 Whisk) + 비스포크 AI 냉장고

- **기능**: 16만+ 레시피의 AI 식단 앱(104개국). Vision AI로 냉장고/팬트리 사진에서 4만+ 식재료 인식 → Food List 자동 등록 → **보유 재료 기반 레시피 검색("Search with Your Food List")** → **기한 임박 재료를 우선 소진하는 식단 생성**. 냉장고 쪽은 'AI 비전 인사이드'(내부 카메라 자동 인식)가 2026년형에서 Google Gemini 결합으로 인식 품목 제한(기존 신선 37종+가공 50종)을 사실상 해제, 용기에 손으로 쓴 라벨까지 인식. 'AI 푸드매니저'가 재고 관리~레시피 추천, 주간 식재료 사용 리포트('푸드노트') 제공.
- **지식베이스 구성**: 자체 레시피 DB + 영양 정보 + 사용자의 Food List(재고). RAG라는 용어는 미사용 [추측 — 레시피 검색+생성 결합 구조로 보이나 아키텍처 미공개].
- **한계(중요)**: **유통기한은 수동 입력**이며, 기한 추적은 유료(Food+ $59.99/년) 기능. 쇼핑 습관에서 학습하거나 기한을 자동 추정하지 않는다는 리뷰 지적(2026).
- **출처**: [삼성 뉴스룸 글로벌 출시 (2023.08)](https://news.samsung.com/uk/samsung-announces-global-launch-of-samsung-food-an-ai-powered-personalised-food-and-recipe-service), [삼성 뉴스룸 — Gemini 탑재 냉장고](https://news.samsung.com/kr/), [한계 리뷰 (2026)](https://mealthinker.com/blog/samsung-food-alternative)
- **컬리 시사점**: 삼성조차 "기한 자동 추적"을 못 풀어 수동 입력+유료화에 머물렀다 — 컬리는 주문 데이터에서 품목·구매일을 이미 아는 유일한 위치라, 기한 추정 자동화가 구조적 차별점이 된다.

### 3-2. BuzzFeed Tasty "Botatouille" (레시피 Q&A 챗봇)

- **기능**: 2023년 5월 출시. Tasty 앱 내 AI 요리 챗봇. "냉장고에 있는 재료로 뭘 만들지", "연어 굽는 시간", "무쇠팬 관리법" 같은 질문에 답변.
- **지식베이스 구성**: **Tasty의 자체 레시피 라이브러리 + 에디터 콘텐츠**를 검색해 추천을 내보내도록 설계("trained to dispatch recommendations from BuzzFeed's own food editorial staff and its library of recipes") + ChatGPT API.
- **성과·실패 근거**: 출시 이후 성과 발표가 없고 현재 상태를 확인할 수 없음(확인 못 함 — 후속 보도 부재 자체가 동력 상실의 정황 [추측]).
- **출처**: [BuzzFeed 보도자료 (2023.05)](https://investors.buzzfeed.com/news-releases/news-release-details/buzzfeeds-tasty-introduces-botatouille-first-its-kind-ai-powered), [Forbes (2023.05)](https://www.forbes.com/sites/johanmoreno/2023/05/30/is-ai-your-new-sous-chef-buzzfeed-now-offers-ai-powered-recipe-chat/)
- **컬리 시사점**: 자체 레시피를 grounding해도 "커머스 전환(장보기)과 연결되지 않는 요리 챗봇"은 지속 동력을 잃는다 — 컬리는 답변이 재구매로 이어지는 고리를 처음부터 설계해야 한다.

### 3-3. 공공 식품안전 안내 — USDA(미국) & 식약처(한국)

- **USDA FoodKeeper + Ask Karen**: FoodKeeper 앱은 **400개+ 식품의 냉장/냉동/실온 보관 기한 구조화 DB**(FDA·코넬대 공동)로, 구매일 기반 캘린더 알림·리콜 정보 연동 제공. "Ask Karen"은 식중독 예방·안전 취급·보관 질문에 답하는 24/7 가상 상담원(2011년부터, 사전 구축 Q&A 기반이며 생성형 아님).
- **식약처 '푸디'**: 식품안전나라의 24시간 챗봇. **민원 질의·응답 사례와 처리 결과를 분석해 구축한 예상 질의·답변 데이터** + FAQ 기반. 유통기한·소비기한 등 식품 안전 상담. 생성형/RAG 전환 여부는 확인 못 함.
- **출처**: [USDA FoodKeeper (2015)](https://www.usda.gov/about-usda/news/blog/new-usda-foodkeeper-app-your-new-tool-smart-food-storage), [리콜 통합 (2017)](https://www.usda.gov/about-usda/news/press-releases/2017/08/29/usda-integrates-recalls-information-foodkeeper-application), [Ask Karen](https://www.infodocket.com/2011/06/14/food-safety-questions-usda-releases-mobile-version-of-ask-karen-virtual-assistant/), [KDI — 푸디 소개](https://eiec.kdi.re.kr/policy/materialView.do?num=231902)
- **컬리 시사점**: 보관 기한·안전 답변의 근거는 생성이 아니라 공공기관의 구조화 DB(FoodKeeper류, 식약처 소비기한 참고값)를 그대로 인용해야 한다 — 식품 안전은 환각이 법적 리스크가 되는 영역.

---

## 4. "구매 이후" 기능(기한 추적·보관법·폐기·재고 레시피) 사례 정리

| 서비스 | 구매 이후 기능 | 답변/기능의 근거 소스 | 성과·실패 |
|---|---|---|---|
| Samsung Food + 비스포크 냉장고 | 재고 리스트, 기한 임박 우선 식단, 재고 기반 레시피 | 자체 레시피 DB + 사용자 수동 입력 재고 + 카메라 인식 | 기한 수동 입력·유료화가 한계로 지적 (위 3-1 출처) |
| USDA FoodKeeper | 품목별 보관 기한, 구매일 기반 알림, 리콜 | 정부 구조화 보관기한 DB | 공공 앱으로 장수(2015~), 정량 성과 미공개 |
| Tesco AI 어시스턴트 | "집에 있는 재료 소진" 레시피 | Clubcard 구매 이력 + 레시피 | 2026년 직원 테스트 중, 미검증 |
| NoWaste / NoWaste.ai | 영수증 스캔 → 디지털 팬트리, 기한 알림 | 영수증 OCR + 품목별 기한 추정치 | 벤더 주장 "첫 달 음식물 쓰레기 30–50% 감소, 영수증 인식 95%+" — 자사 주장이라 [추측] 수준. [nowaste.ai](https://nowaste.ai/), [비교 리뷰](https://recipyapp.com/blog/best-pantry-tracking-apps-2026) |
| Yummly (Whirlpool) | 레시피·식단·팬트리 기반 추천 | 자체 레시피 DB | **실패**: 2024년 4월 전원 해고, 2024년 12월 20일 서비스 종료. 하드웨어(스마트 온도계)까지 벽돌화. [The Spoon](https://thespoon.tech/whirlpool-lays-off-entire-team-for-cooking-and-recipe-app-yummly/), [Plan to Eat (2024.12)](https://www.plantoeat.com/blog/2024/12/yummly-is-closing-discover-the-best-meal-planning-alternative/) |

**패턴 요약**: 구매 이후 영역에서 실제로 작동하는 근거는 전부 **구조화 데이터**(보관기한 DB, 구매 이력, 재고 리스트)이고, 생성형 AI는 그 위의 대화 인터페이스 역할에 머문다. "재고를 누가 입력하느냐"가 모든 서비스의 공통 병목이며, 커머스 주문 데이터로 이를 자동화한 사례는 Tesco(추정 기반)와 컬리가 노릴 위치 정도로, 아직 완성한 곳을 확인하지 못했다.

---

## 5. 환각(잘못된 답변) 대응 — 공개된 설계 패턴

1. **생성 후 근거 대조 검증 (DoorDash)**: 답변 문장이 검색된 문서에 실제로 근거하는지 별도 LLM 호출로 검증 후 통과분만 발송. 환각 90% 감소라는 유일한 공개 정량치. ([출처](https://careersatdoordash.com/blog/large-language-modules-based-dasher-support-automation/))
2. **출처 명시 (Walmart Sparky, 네이버 AI 브리핑)**: Sparky는 "Walmart.com 정보와 고객 리뷰 사용" 문구를, 네이버는 인용 문서 링크를 답변에 표시. ([Sparky 분석](https://retailmediabreakfastclub.com/walmarts-sparky-ai-assistant-a-late-mover/))
3. **신뢰 소스 화이트리스트 + 구조화 API 우선 (Amazon Rufus)**: "신뢰할 수 있다고 아는 소스"만 검색하고, 가격·재고는 Stores API 직접 호출. 그럼에도 스펙 환각은 못 막음 — 화이트리스트만으로는 불충분하다는 반례. ([Amazon Science](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus))
4. **주제 제한형 답변 거부 (Ask Instacart)**: 음식 관련 질문에만 응답하도록 모델을 특화 — 도메인 밖 질문은 거부. ([Instacart](https://company.instacart.com/updates/bringing-inspirational-ai-powered-search-to-the-instacart-app-with-ask-instacart))
5. **구조화 추출 → 생성 2단계 (SSG닷컴)**: NLP로 속성·키워드를 먼저 추출하고 GPT는 추출된 표현만 요약 — 생성 자유도를 원천 축소. ([신세계 뉴스룸](https://www.shinsegaegroupnewsroom.com/ssg-dotcom-gpt-review-summary/))
6. **재고 grounding (Instacart Cart Assistant, Kroger)**: 추천 자체를 "실시간 재고에 존재하는 상품"으로 제한해 존재하지 않는 상품 환각을 구조적으로 차단.
7. **법적 교훈 (Air Canada, 2024.02 판결)**: 챗봇이 자사 정책 페이지와 모순되는 환불 규정을 안내 → 캐나다 재판소가 회사 책임 인정, 배상 명령. "고객이 챗봇 답변을 공식 페이지와 교차 검증할 의무는 없다"고 판시 — 챗봇 답변 = 회사의 공식 안내. ([Forbes](https://www.forbes.com/sites/marisagarcia/2024/02/19/what-air-canada-lost-in-remarkable-lying-ai-chatbot-case/), [판례 분석](https://link.springer.com/article/10.1007/s00146-024-02096-7))

---

## 6. 종합 정리

### 6-1. 커머스 RAG 지식베이스로 가장 많이 쓰이는 소스 순위 (조사 사례 빈도 기준)

1. **상품 카탈로그(구조화 속성 포함)** — Rufus, Instacart, Walmart, Kroger, 네이버, 쿠팡 전부. 사실상 필수 기반.
2. **고객 리뷰** — Rufus, Sparky, SSG, 쿠팡. 요약·비교 답변의 핵심 근거.
3. **실시간 재고·가격 (API 조회)** — Rufus(Stores API), Cart Assistant, Kroger. 환각 차단 장치를 겸함.
4. **자체 레시피 DB(검수 콘텐츠)** — Cart Assistant(리테일러 레시피 우선), Botatouille, Samsung Food, Tesco.
5. **구매 이력·로열티 데이터** — Tesco Clubcard, Cart Assistant, 네이버. 개인화와 "집에 있는 것" 추정의 근거.
6. **커뮤니티 Q&A / FAQ·정책 문서** — Rufus(Q&A), DoorDash·푸디(지원 문서·민원 사례).
7. **외부 공개 웹/매체** — Rufus(NYT 등), 네이버 AI 브리핑. 소수 사례만 사용하며 통제가 어려움.

### 6-2. RAG(또는 생성형 AI)를 썼는데도 실패한 사례와 원인

| 사례 | 무엇이 실패했나 | 원인 진단 |
|---|---|---|
| Amazon Rufus (2024–현재) | 스펙·가격 환각, 품절 상품 추천, 셀러 상품 허위 비방 | 검색 소스는 신뢰해도 **수치·재고를 생성 단계에서 다시 말하게 함** — 생성 후 검증(guardrail) 부재로 보임 [추측]. 눈에 띄는 위치에 배치되어 오류가 증폭 노출 |
| Instacart AI 레시피 (2024.02) | 존재하지 않는 재료·불가능한 계량·기괴한 AI 이미지 공개 게시 | 레시피를 검색이 아닌 **자유 생성**으로 만들고 사람 검수 없이 게시. AI 생성물 미표기로 신뢰 추가 훼손 |
| Air Canada 챗봇 (2024.02 판결) | 자사 정책과 모순된 답변 → 법적 배상 | 정책 문서 grounding 실패 + 답변에 대한 검증·면책 구조 부재. 정책류 질문은 원문 인용이 답 |
| Yummly (2024.12 종료) | 레시피·팬트리 앱 자체의 사업 종료 | AI 품질 문제가 아니라 **단독 앱으로서의 수익 모델 부재**(모회사 구조조정). 커머스 전환 고리 없는 푸드 앱의 전형적 결말 |
| Walmart Instant Checkout via ChatGPT (2025–2026) | 외부 AI 채널 판매 전환율이 자사 대비 1/3 | 어시스턴트 채널이 곧 매출 채널은 아님 — 전환 설계 없는 대화는 성과로 이어지지 않음 |

**교차 원인 3가지**: ① 수치·정책·안전 정보를 구조화 조회가 아닌 생성에 맡김, ② 생성 후 근거 대조 검증 단계 부재(이걸 갖춘 DoorDash만 환각 90% 감소를 입증), ③ 답변→구매/재구매 전환 고리 부재(품질이 좋아도 사업이 죽음).

### 6-3. 컬리 기획에 대한 함의 (한 문단)

컬리의 구조적 우위는 "고객이 무엇을 언제 샀는지"를 이미 아는 것이므로, 지식베이스는 ① 주문 이력(재고·기한 추정의 씨앗), ② 품목별 보관기한 구조화 DB(식약처·USDA FoodKeeper급 공신력 소스 인용), ③ 검수된 자체 레시피 DB, ④ 상품 카탈로그·실시간 재고 4층으로 구성하고 — 기한·보관·안전 답변은 구조화 DB 직접 조회 + 출처 표시, 레시피는 검수 DB 검색 + 판매 재고 매칭, 생성 답변은 DoorDash식 근거 대조 guardrail 통과 후 발송하는 구조가 조사된 성공·실패 사례 전체가 가리키는 설계다.

---
*미확인 항목 요약: 쿠팡·Tesco·Samsung Food의 내부 RAG 아키텍처, Ask Instacart/플러스 스토어/SSG 리뷰 요약의 정량 성과, Botatouille의 현재 운영 여부, 푸디의 생성형 전환 여부 — 모두 공개 자료에서 확인하지 못했다.*
