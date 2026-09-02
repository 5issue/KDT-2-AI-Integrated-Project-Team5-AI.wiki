# 데이터 우선 공개 데이터셋 조사와 카테고리 선택 Gate

> 상태: **PoC 카테고리 결정 전 데이터 타당성 조사**  
> 확인일: 2026-08-14  
> 범위: 컬리 내부자료·컬리 무단 크롤링 없이 확보 가능한 상품·리뷰·보조 데이터  
> 주의: 데이터셋 페이지의 라이선스 표기와 원문 콘텐츠의 권리까지 같다고 단정하지 않는다. 이 문서는
> 법률 자문이 아니며, 권리가 불명확한 후보는 실제 사용 전에 제공자 확인이나 별도 검토가 필요하다.

## 1. 결론

### 지금 바로 내릴 결정

**요거트를 포함한 상품 카테고리 선택을 잠시 보류한다.** 먼저 아래 두 조건을 함께 만족하는
데이터 조합을 찾고, 그 조합에서 상품 수와 리뷰 밀도가 높은 세부 카테고리를 첫 PoC로 고른다.

1. 상품의 구조화된 사실과 상품별 리뷰를 안정적인 키로 연결할 수 있다.
2. 프로젝트 결과물에 사용할 수 있는 권리와 출처가 설명 가능하다.

조사 결과, `대규모·풍부한 상품정보·상품별 리뷰·명확한 이용권리`를 모두 충족하는 단일
데이터셋은 아직 찾지 못했다.

- **기능 적합성이 가장 높은 식품 후보:** Amazon Reviews 2023의
  `Grocery_and_Gourmet_Food`. 상품 메타데이터와 1,430만 건의 리뷰를 `parent_asin`으로 연결할 수
  있다. 다만 공식 배포 페이지에 데이터 라이선스가 명시되어 있지 않아 **사용 허가 확인 전에는
  채택할 수 없다.**
- **기능 적합성이 가장 높은 뷰티 후보:** Kaggle의 `Sephora Products and Skincare Reviews`.
  8천 개 이상 상품과 2천 개 이상 스킨케어 상품의 약 100만 리뷰가 `product_id`로 연결된다.
  Kaggle에는 CC BY 4.0으로 표시돼 있지만 제3자가 Sephora에서 스크래핑한 데이터이므로, 업로더가
  원문 상품 설명과 사용자 리뷰에 그 라이선스를 부여할 권리가 있는지는 별도 쟁점이다.
- **권리가 가장 명확한 상품 사실 후보:** USDA FoodData Central(CC0), Open Food Facts
  (ODbL/DbCL), HoloSelecta(CC BY 4.0). 그러나 상품별 사용자 리뷰가 없다.
- **한국어 리뷰 처리 보조 후보:** AI Hub 속성기반 감정분석 데이터. 쇼핑 리뷰 약 22.5만 건으로
  한국어 속성·감정 추출 평가에는 좋지만 식품 리뷰가 없고 안정적인 상품 ID 기반 catalog 결합
  corpus가 아니다.

따라서 현실적인 다음 단계는 데이터 후보를 무리하게 합쳐 서비스처럼 보이게 만드는 것이 아니라,
**권리 Gate와 실제 파일 audit를 먼저 통과시키는 것**이다.

## 2. 기능에 필요한 최소 데이터 계약

퍼스널 큐레이터가 숫자 필터보다 더 나은 결과를 내려면 다음 데이터가 필요하다.

| 데이터 층 | 필요한 필드 | 없을 때 생기는 문제 |
|---|---|---|
| 상품 식별 | 안정적인 상품 ID, 상품명, 브랜드, 카테고리 | 상품과 리뷰를 정확히 연결할 수 없음 |
| 정량 사실 | 용량·제공량, 가격, 영양 또는 카테고리별 수치 속성 | 조건 충족과 가격 비교를 코드로 판정할 수 없음 |
| 정성 사실 | 설명, 특징, 원재료·성분, 용도, 제형·맛·식감 | 결과가 단순 숫자 필터와 다르지 않음 |
| 리뷰 | 리뷰 본문·평점·상품 ID, 가능하면 날짜·도움수·구매 확인 | 실제 사용자의 호불호와 trade-off를 찾을 수 없음 |
| 개인 맥락 | 리뷰어가 직접 입력한 피부 타입·사용 상황 등 | 누구에게 어떤 평가가 해당하는지 설명하기 어려움 |
| 근거 관리 | 원문, 출처, 조회일, 라이선스, 원문 위치 | RAG 답변의 provenance를 제시할 수 없음 |

리뷰 수가 크더라도 상품 ID가 없거나, 상품정보가 상품명뿐이면 핵심 corpus가 아니다. 반대로 상품
사실이 풍부해도 리뷰가 없으면 정량 비교 PoC는 가능하지만 `사용 경험까지 반영한 개인화
큐레이션`을 검증할 수 없다.

## 3. 1차 후보 비교

### 판정 기호

- `Green`: 현재 공개된 조건만으로 다음 audit에 투입 가능
- `Yellow`: 기술적으로 가능하지만 권리·신청·결합 조건을 추가 확인해야 함
- `Red`: 현재 조건으로 핵심 corpus에 사용하지 않음

| 후보 | 규모와 핵심 필드 | 상품–리뷰 연결 | 권리·접근 | 현재 판정 | 적합한 역할 |
|---|---|---:|---|---|---|
| Amazon Reviews 2023 Grocery | 리뷰 1,430만, 상품 60.32만; 상품명·브랜드·가격·특징·설명·상세속성·리뷰·도움수 | `parent_asin` | 공식 페이지에 명시적 데이터 라이선스 없음 | **Yellow/보류** | 허가 확보 시 식품 주 corpus 1순위 |
| Sephora Products and Skincare Reviews | 상품 8천+, 스킨케어 리뷰 약 100만/상품 2천+; 성분·가격·특징·피부타입·리뷰 | `product_id` | Kaggle CC BY 4.0 표기, 제3자 scrape 원문 권리는 불명확 | **Yellow/보류** | 권리 검토 통과 시 뷰티 주 corpus 1순위 |
| USDA FoodData Central Branded Foods | 2026-04 JSON 195MB 압축·3.1GB 해제; GTIN/UPC·브랜드·제품명·영양·원재료·제공량 | 리뷰 없음 | 미국 연방정부 데이터, CC0 | **Green** | 식품 hard fact 정본 |
| Open Food Facts | 수백만 상품; barcode·브랜드·카테고리·영양·원재료·알레르겐·라벨·이미지·품질 필드 | 리뷰 없음 | DB ODbL/내용 DbCL/이미지 CC BY-SA, attribution·share-alike 필요 | **Yellow** | 글로벌 식품 facts·품질 보조 |
| 식약처 K-FIND·식품안전나라 | 국내 가공식품 영양·원재료·품목보고 관련 필드, API·다운로드 | 리뷰 없음 | API 키·개별 이용조건과 실제 필드 audit 필요 | **Yellow** | 한국 상품 hard fact 후보 |
| AI Hub 속성기반 감정분석 | 쇼핑 리뷰 22.53만+SNS 2.50만; 속성 span·감정·상품 일반명 | SKU 수준 결합 어려움 | 신청·본인인증·AI Hub 정책 준수 | **Yellow** | 한국어 리뷰 속성 추출 gold/eval |
| HoloSelecta | 109개 포장상품, 10,035개 객체; GTIN·브랜드·가격·영양·이미지 | 사용자 리뷰 없음 | CC BY 4.0 | **Green** | 소규모 권리 명확 상품 facts·CV 보조 |
| PRDECT-ID | 인도네시아어 리뷰 5,400건/29개 카테고리, 식음료 200건; 상품명·가격·판매량·평점 | 상품명 수준 | CC BY 4.0 | **Green/보조** | 번역·감정분석 평가, 규모 부족 |
| B2W Reviews01 | 포르투갈어 13.24만 리뷰; 뷰티 8,962/식음료 702 | `product_id` | CC BY-NC-SA 4.0 | **Red(핵심)** | 비상업 연구용 번역 실험만 |
| Olist Brazilian E-commerce | 주문 약 10만; 상품·주문·리뷰 테이블 | 주문 단위라 다품목 주문에서 모호 | CC BY-NC-SA 4.0 | **Red(핵심)** | 물류·주문 분석용, 큐레이터 corpus 아님 |
| UCI Recipe Reviews | 100개 레시피, 리뷰 18,182건; `recipe_code`·평점·본문·도움수 | 레시피 ID | CC BY 4.0 | **Green/별도 방향** | 레시피 선택으로 피벗할 때만 유효 |

## 4. 핵심 후보 상세

### 4.1 Amazon Reviews 2023 — 데이터는 가장 좋지만 권리가 미해결

[McAuley Lab 공식 배포 페이지](https://amazon-reviews-2023.github.io/main.html)는 전체 5억
7,154만 리뷰와 상품 메타데이터를 제공한다. `Grocery_and_Gourmet_Food`만 보면 다음 규모다.

- 리뷰·평점 14.3M
- 상품 603.2K
- 사용자 7.0M
- 리뷰 필드: `rating`, `title`, `text`, `images`, `asin`, `parent_asin`, `user_id`,
  `timestamp`, `verified_purchase`, `helpful_vote`
- 상품 필드: `title`, `average_rating`, `rating_number`, `features`, `description`, `price`,
  `images`, `store`, `categories`, `details`, `parent_asin`, `bought_together`

실제 공식 파일의 접근과 일부 레코드도 확인했다.

| 파일 | 압축 크기 | 샘플 확인 |
|---|---:|---|
| `meta_Grocery_and_Gourmet_Food.jsonl.gz` | 약 309MB | 커피·과자·통조림 상품의 브랜드·카테고리·상세속성·설명 확인 |
| `Grocery_and_Gourmet_Food.jsonl.gz` | 약 1.52GB | 맛·식감·가격·수량을 말하는 리뷰와 `parent_asin` 확인 |

기능 면에서는 가장 먼저 실제 audit할 가치가 있다. 단, 공식 페이지는 데이터셋 이용 라이선스를
표시하지 않고 연구실 연락처만 제공한다. **다운로드 가능하다는 사실은 사용 허가와 같지 않다.**
McAuley Lab에 교육 프로젝트의 저장·번역·임베딩·데모 공개 범위를 문의해 답변을 보존하기 전에는
실제 PoC corpus로 확정하지 않는다.

### 4.2 Sephora — 개인화에는 가장 풍부하지만 scrape provenance가 문제

[Kaggle 데이터셋 페이지](https://www.kaggle.com/datasets/nadyinky/sephora-products-and-skincare-reviews)는
다음 필드를 한 상품 ID로 연결한다.

- 상품: 이름·브랜드·용량·variation·성분·가격·특징·3단계 카테고리
- 리뷰: 본문·제목·별점·추천 여부·도움수·날짜
- 명시적 개인 맥락: 피부 타입·피부톤·눈·머리 색

사용자 맥락과 정성 평가가 함께 있어 `건성 피부인데 끈적임은 싫다`, `향이 약하고 메이크업 전에
밀리지 않는 보습제` 같은 개인화 과제를 만들기 좋다. 컬리의 뷰티 큐레이션과도 연결할 수 있다.

하지만 데이터 설명 자체가 2023년 3월 Python scraper로 Sephora에서 수집했다고 밝힌다. Kaggle의
CC BY 4.0 표기는 업로더의 선언이며, Sephora 상품 설명과 작성자 리뷰의 원권리까지 해결됐다고
볼 수는 없다. 따라서 **기능 후보 1순위일 뿐, 권리 Gate를 통과한 후보는 아니다.**

### 4.3 USDA FoodData Central — 가장 안전한 식품 사실 정본

[USDA API Guide](https://fdc.nal.usda.gov/api-guide/)와
[다운로드 페이지](https://fdc.nal.usda.gov/download-datasets/)에 따르면 FoodData Central 데이터는
미국 공공영역이며 CC0로 제공된다. Branded Foods는 다음 정보를 제공한다.

- GTIN/UPC/EAN
- 브랜드·상품명
- 영양소·제공량·원재료
- 데이터 날짜와 시장 국가

2026년 4월 Branded JSON은 약 195MB 압축·3.1GB 해제 규모다. 리뷰가 없으므로 단독으로는 정성
취향 개인화가 어렵지만, 다른 리뷰 corpus의 상품 코드가 UPC를 포함한다면 사실 정본으로 결합할
수 있다. 조인율을 실제로 측정하기 전에는 결합 가능하다고 주장하지 않는다.

### 4.4 Open Food Facts — 넓은 상품 facts와 개인화용 속성, 다만 share-alike

[Open Food Facts 문서](https://openfoodfacts.github.io/documentation/)는 barcode·영양·원재료·
알레르겐·라벨·브랜드·카테고리·이미지와 데이터 완성도·품질 경고를 제공한다. 특히
[Product Attributes](https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/explain-product-attributes/)
응답은 요구조건별 `match / known / unknown`을 표준화해 개인화 비교 설계와 잘 맞는다.

단, [이용조건](https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/tutorials/license-be-on-the-legal-side/)은
DB에 ODbL, 개별 내용에 DbCL, 이미지에 CC BY-SA를 적용한다. 출처표시와 share-alike가 필요하고,
다른 데이터베이스와 결합해 공개할 때 결과 DB의 공개 의무가 생길 수 있다. 따라서 USDA·Amazon
등과 한 테이블에 먼저 섞지 말고 source adapter와 provenance를 분리한 채 검토한다.

### 4.5 한국어 리뷰 학습·평가 — AI Hub는 corpus가 아니라 보조 gold

[AI Hub 속성기반 감정분석 데이터](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603)는
쇼핑 리뷰 225,300건과 SNS 25,012건을 제공한다. JSON에는 원문, 도메인·대분류, 일반 상품명,
별점, 속성 span과 속성 감정이 있다.

- 뷰티 관련 약 44,996건
- 생활 관련 약 44,996건
- 패션·가전·IT 리뷰 포함
- 식품 카테고리는 없음

따라서 상품 추천용 RAG corpus로 쓰기보다, 해외 리뷰 번역 후 `향·끈적임·자극·용량·가격` 같은
속성을 한국어로 올바르게 뽑는지 평가하는 gold/eval 보조 데이터로 쓰는 것이 맞다. 다운로드에는
신청 절차가 있고 [AI Hub 이용정책](https://aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105)을
따라야 한다.

## 5. 카테고리는 이렇게 고른다

데이터셋 전체 행 수가 아니라 **서로 비교 가능한 한 세부 카테고리의 밀도**로 결정한다.

### 하드 Gate

다음 중 하나라도 실패하면 해당 카테고리는 PoC에서 제외한다.

1. 데이터셋 라이선스 또는 제공자의 서면 허가가 저장·번역·가공·임베딩·데모 사용 범위를
   설명한다.
2. 상품 facts와 리뷰가 안정적인 상품 ID로 연결된다.
3. 비교 가능한 상품이 최소 30개 있다.
4. 그중 최소 20개 상품에 리뷰가 각 20건 이상 있다.
5. 필수 facts의 완성도가 80% 이상이다.
6. 리뷰에 최소 두 개의 개인화 가능한 정성 축이 반복된다.

30개·20건·80%는 품질 audit용 시작 기준이며 사용자 가치가 검증된 수치가 아니다. 한 번 audit한
뒤 데이터 분포에 맞춰 사전 등록하고 조정한다.

### 점수화

하드 Gate를 통과한 카테고리만 100점으로 비교한다.

| 평가축 | 배점 | 측정 예시 |
|---|---:|---|
| 상품–리뷰 연결 안정성 | 20 | orphan review, 중복 ID, variation 충돌 비율 |
| 상품 facts 완성도 | 20 | 필수 필드 non-null·단위 정규화율 |
| 리뷰 밀도·다양성 | 20 | 상품당 리뷰 중앙값, 별점·시점·길이 분포 |
| 개인화 가능한 정성 정보 | 20 | 맛·식감·향·사용감·상황 속성의 근거 커버리지 |
| 컬리 사업 적합성 | 10 | 선별 이유·trade-off를 설명할 수 있는가 |
| 번역·정제 비용 | 10 | 1천 건당 token·사람 검수시간·실패율 |

## 6. 현재의 카테고리 후보 순서

이 순서는 제품 방향의 확정이 아니라 **다음 audit의 순서**다.

### 경로 A — 식음료 세부 카테고리

- 조건: Amazon Reviews 2023 사용 범위를 서면으로 확인한다.
- audit: Grocery 전체에서 상품정보 완성도와 리뷰 밀도가 높은 세부 카테고리를 데이터로 찾는다.
- 예상 후보: 커피·차, 스낵, 소스·조미료, 단백질 바·음료 등. 지금 단계에서 하나를 먼저 고르지
  않는다.
- facts 보강: Amazon 상세속성의 UPC가 충분하면 USDA 또는 Open Food Facts와 실측 조인한다.
- 장점: 현재 `퍼스널 푸드 큐레이터` 기획을 가장 적게 바꾸면서 리뷰 기반 정성 비교를 검증한다.

### 경로 B — 스킨케어

- 조건: Sephora scrape 데이터의 교육 PoC 사용 범위를 멘토·기관 기준으로 검토한다.
- audit: 2천 개 스킨케어 상품에서 cleanser·moisturizer·sunscreen 등 세부 카테고리별 상품 수,
  리뷰 중앙값, 성분·피부타입·정성 속성 완성도를 계산한다.
- 보조: AI Hub 뷰티 리뷰를 한국어 속성 추출 평가에 사용한다.
- 장점: 현재 발견한 데이터 중 개인 맥락과 상품별 리뷰의 결합이 가장 강하다.
- 변화: 제품명을 `퍼스널 상품 큐레이터`로 넓혀야 하지만 `컬리의 1차 선별 × 개인 기준의 2차
  큐레이션`이라는 핵심은 유지된다.

### 경로 C — 권리 우선 식품 PoC

- 조건: Amazon·Sephora를 사용하지 않는다.
- corpus: USDA 또는 K-FIND의 실제 상품 facts를 사용한다.
- 리뷰: 권리 있는 대규모 상품별 리뷰가 없으므로 기능 범위를 정량 비교로 줄이거나, 실제 상품을
  대상으로 동의받은 소규모 사용평가를 수집한다.
- 의미: 실제 구매·시식 경험, 동의서, 상품 ID와 평가 기준이 남으므로 임의 mock review와 다르다.
- 한계: 데이터 수집 전에 `리뷰를 충분히 쓴 RAG`를 구현했다고 주장할 수 없다.

### 별도 피벗 — 레시피 선택

[UCI Recipe Reviews](https://archive.ics.uci.edu/dataset/911/recipe+reviews+and+user+feedback+dataset)는
CC BY 4.0, 100개 레시피와 18,182건의 연결된 리뷰를 제공한다. 권리와 조인 구조가 명확하지만
상품 선택 서비스가 아니라 레시피 선택·조리 Q&A로 문제 자체가 바뀐다. 위 세 경로가 모두
막힐 때만 별도 제품안으로 평가한다.

## 7. 해외 리뷰 번역과 gold 구축 방식

번역은 데이터 품질을 높일 수 있지만 원 데이터의 이용권리를 새로 만들지는 않는다. 권리 Gate를
통과한 corpus에만 다음 절차를 적용한다.

### 7.1 처음부터 전량 번역하지 않는다

1. 세부 카테고리별 상품 수·리뷰 밀도·필드 완성도를 원문 상태에서 계산한다.
2. 상위 후보 30~100개 상품을 고른다.
3. 상품별 리뷰를 평점, 도움수, 길이, 시점으로 층화한다.
4. 상품당 20~50개의 서로 다른 리뷰를 먼저 번역한다.
5. 기능 평가에 실제로 필요한 속성이 확인된 뒤 범위를 늘린다.

이렇게 하면 수백만 건을 번역한 뒤 쓸 수 있는 정성 정보가 없다는 사실을 발견하는 낭비를 막는다.

### 7.2 원문과 번역을 함께 보존한다

```json
{
  "review_id": "source-review-id",
  "product_id": "source-product-id",
  "source_language": "en",
  "original_text": "...",
  "translated_text_ko": "...",
  "translation_model": "model-version",
  "prompt_version": "translation-v1",
  "translated_at": "2026-08-14",
  "source_dataset": "dataset-name",
  "source_license": "license-or-permission-id"
}
```

### 7.3 golden rule과 gold set

- 숫자·단위·상품명·성분명·부정 표현을 원문과 동일하게 보존한다.
- `too sweet`를 단순히 `달다`로 줄이지 않고 강도와 부정을 보존한다.
- 번역 과정에서 원문에 없는 효능·질환·사용 맥락을 추가하지 않는다.
- 속성 span과 평가 polarity를 별도 JSON으로 추출한다.
- 먼저 300~500건을 자동 번역하고, 층화한 100건 이상을 두 사람이 검수한다.
- 불일치가 큰 속성은 규칙과 prompt를 고친 뒤 재평가한다.
- 자동 번역 corpus와 사람 검수 gold corpus를 분리 보관한다.

평가는 BLEU 같은 문장 유사도보다 서비스 결과에 영향을 주는 다음 항목으로 한다.

- 속성 보존 정확도
- 긍정·부정·강도 보존 정확도
- 숫자·단위·고유명사 오류율
- 번역 전후 검색 결과의 일치율
- 최종 상품 비교 순서의 일치율
- 1천 리뷰당 token 비용과 사람 검수시간

## 8. 바로 실행할 데이터 audit

### Step 1 — 권리 확인

- McAuley Lab에 Amazon Reviews 2023의 교육 프로젝트 사용, 한국어 번역, 임베딩, 데모 공개 범위를
  문의한다.
- Sephora 후보는 Kaggle 표기와 원출처 약관의 충돌 가능성을 멘토·교육기관 기준으로 확인한다.
- K-FIND·AI Hub는 실제 계정으로 다운로드·API 신청 화면의 개별 이용조건을 보존한다.

### Step 2 — 실제 파일 audit

- Amazon 또는 Sephora 후보 중 권리 확인이 먼저 된 하나를 내려받는다.
- schema, 결측률, 중복, orphan review, 상품당 리뷰 수, 언어, 리뷰 길이를 계산한다.
- 세부 카테고리별로 하드 Gate와 100점 점수표를 만든다.
- 제품 30개와 리뷰 1,000~3,000건의 첫 corpus를 확정한다.

### Step 3 — 한국어화 가능성 audit

- 리뷰 300~500건을 저비용 LLM으로 번역한다.
- 100건 이상을 gold로 검수하고 속성·polarity·숫자 보존율을 측정한다.
- 번역 전·후의 RAG 검색 결과와 최종 비교 결과를 같은 질문으로 비교한다.

### Step 4 — 그 뒤에 제품 문서를 고친다

선택된 세부 카테고리의 실제 속성 분포를 본 뒤 페르소나, 첫 Job, 질문 유형과 RAG schema를
확정한다. 지금의 요거트·운동 페르소나는 이 Gate 전까지 구현 전제가 아니라 이전 가설로만 둔다.

## 9. 채택하지 않을 방식

- 라이선스가 명시되지 않은 Hugging Face·Kaggle 미러의 표기만 믿고 원 데이터의 권리를 생략한다.
- 별도 데이터셋의 상품명 유사도만으로 상품과 리뷰를 조인하고 정확하다고 가정한다.
- 해외 리뷰를 전량 번역한 뒤 카테고리와 기능을 고른다.
- 리뷰가 없는 상품 facts에 LLM으로 그럴듯한 사용자 평가를 생성해 채운다.
- 연구용·비상업 데이터로 만든 결과를 기업 적용 가능한 PoC라고 표현한다.
- 누락된 상품 속성을 `없음`이나 `부적합`으로 해석한다.

## 10. 출처

### 상품·리뷰 결합 후보

- [Amazon Reviews 2023 — McAuley Lab](https://amazon-reviews-2023.github.io/main.html)
- [Sephora Products and Skincare Reviews — Kaggle](https://www.kaggle.com/datasets/nadyinky/sephora-products-and-skincare-reviews)
- [B2W Reviews01 — Americanas Tech](https://github.com/americanas-tech/b2w-reviews01)
- [Olist Brazilian E-Commerce Public Dataset — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- [PRDECT-ID — Mendeley Data](https://data.mendeley.com/datasets/574v66hf2v/1)
- [Recipe Reviews and User Feedback — UCI](https://archive.ics.uci.edu/dataset/911/recipe+reviews+and+user+feedback+dataset)

### 상품 facts·보조 후보

- [USDA FoodData Central API Guide](https://fdc.nal.usda.gov/api-guide/)
- [USDA FoodData Central Downloads](https://fdc.nal.usda.gov/download-datasets/)
- [Open Food Facts Documentation](https://openfoodfacts.github.io/documentation/)
- [Open Food Facts licensing](https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/tutorials/license-be-on-the-legal-side/)
- [식약처 K-FIND Open API](https://various.foodsafetykorea.go.kr/nutrient/industry/openApi/info.do)
- [식품안전나라 데이터활용서비스](https://www.foodsafetykorea.go.kr/api/main.do)
- [AI Hub 속성기반 감정분석 데이터](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71603)
- [AI Hub 이용정책](https://aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105)
- [HoloSelecta — Mendeley Data](https://data.mendeley.com/datasets/gz39ggf35n/1)

