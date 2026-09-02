# 컬리 그릭요거트 수집 실행 인수인계

> 실행일: 2026-08-18 · 상태: 브라우저 수집 완료, 분석 후속 작업 대기
>
> 이 문서는 다른 에이전트가 같은 workspace에서 수집 결과를 재현·검증하고 분석을
> 이어가기 위한 실행 기록이다. 수집이 가능했다는 사실은 컬리의 이용허가나 리뷰
> 콘텐츠의 재사용 권리를 의미하지 않는다.

## 1. 한눈에 보는 결과

검색어 `그릭요거트`의 렌더링된 검색 결과에서 다음 페이지 버튼을 클릭하는 방식으로
3개 목록 페이지를 순회했다.

| 항목 | 결과 |
|---|---:|
| 검색 결과 원본 상품 수 | 245 |
| 원본 `products` 행 | 245 |
| 원본 `reviews` 행 | 47,484 |
| 분석용 그릭요거트 상품 뷰 | 136 |
| 분석용 그릭요거트 리뷰 뷰 | 32,851 |
| 본문이 비어 있지 않은 리뷰 | 27,147 |
| 리뷰가 있는 상품의 상품별 최소·최대 수 | 1·992 |
| 분석용 그릭요거트 상품의 상품별 최소·최대 수 | 27·992 |
| 원본 상품 중 리뷰 0건 | 11 |
| 중복 `(product_id, review_id)` | 0 |
| 고아 리뷰(상품 미매칭) | 0 |

원본 검색 결과에는 그릭요거트 외에 그릇·유청분리기·토핑·재료 등 연관 상품이 섞여
있다. 따라서 분석에서는 원본 테이블이 아니라 아래 `greek_yogurt_*` 뷰를 우선 사용한다.
필터는 완전한 카테고리 분류기가 아니므로 분석 전에 포함·제외 상품을 수동 audit해야 한다.

## 2. 수집 범위와 방식

- 시작 URL: `https://www.kurly.com/search?sword=%EA%B7%B8%EB%A6%AD%EC%9A%94%EA%B1%B0%ED%8A%B8&page=1`
- 브라우저: Playwright Chromium을 `scrapy-playwright`에서 실행
- 목록 페이지네이션: 화면에 렌더링된 `다음 페이지로 이동하기` 버튼 클릭
- 리뷰 페이지네이션: 상품 상세 화면의 렌더링된 상품 후기 다음 버튼 클릭
- 상품별 리뷰 상한: 최대 1,000건(실제 최댓값 992건)
- 이미지 URL: 수집하지 않음
- 리뷰 작성자 식별정보: 수집하지 않음
- API 직접 호출: 이번 실행의 주 경로로 사용하지 않음
- 상품 ID `1002185024`의 상세 페이지 timeout은 재시도로 완료했다.

실행은 공개 화면을 브라우저로 읽는 탐색용 내부 데이터 수집이다. `robots.txt`의
`Allow: /`는 접근 제한이 전면적이지 않다는 자료일 뿐 라이선스가 아니다. 외부 공개,
상업 이용, 원문 대량 재배포를 전제로 사용하지 말고 최신 이용약관·콘텐츠 이용조건과
리뷰 endpoint 접근 조건을 별도로 확인한다.

## 3. 산출물 위치

위키 기준 팀 저장소는 `../../../KDT-2-AI-Integrated-Project-Team5-AI`이다.

| 산출물 | 경로 |
|---|---|
| 실행 코드 README | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/README.md` |
| 브라우저 스파이더 | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/spiders/kurly_browser.py` |
| DuckDB 파이프라인 | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/pipelines.py` |
| 결과 DB | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/kurly-greek-yogurt.duckdb` |
| 수집 매니페스트 | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/kurly-greek-yogurt-manifest.json` |
| 전체 실행 로그 | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/kurly-greek-yogurt-crawl.log` |
| 재시도 로그 | `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/kurly-greek-yogurt-retry.log` |

현재 DB와 crawler 디렉터리는 로컬 workspace에 있다. Git 커밋이나 원격 push가 된
상태라고 가정하지 않는다.

## 4. DuckDB 구조

### 기본 테이블

`products`의 기본키는 `product_id`이다. 상품명·브랜드·카테고리·가격·할인·품절 여부·
상품별 표시 리뷰 수·배송/보관·판매 단위·용량·알레르기·원산지·판매자·상품 고지·설명
HTML·목록 원본 JSON·source URL·수집시각을 보존한다.

`reviews`의 기본키는 `(product_id, review_id)`이다. 상품 ID, 리뷰 ID, 리뷰 대상 상품명,
옵션 상품 ID/명, 리뷰 유형, 본문 `contents`, 작성일, 좋아요 수, 멤버십 여부, source URL·
수집시각을 보존한다. 이번 실행에서는 작성자 식별정보와 이미지 URL을 기본값으로 비워 두었다.

두 테이블은 다음처럼 조인한다.

```sql
SELECT p.product_id, p.name, p.brand,
       r.review_id, r.contents, r.registered_at
FROM products AS p
JOIN reviews AS r USING (product_id);
```

### 분석용 뷰

DB에 다음 뷰가 이미 생성되어 있다.

```sql
CREATE VIEW greek_yogurt_products AS
SELECT * FROM products
WHERE categories LIKE '["유제품", "요거트/생크림",%'
  AND regexp_matches(lower(name), '그릭|그리스|fage|파예');

CREATE VIEW greek_yogurt_reviews AS
SELECT r.* FROM reviews AS r
JOIN greek_yogurt_products AS p USING (product_id);

CREATE VIEW greek_yogurt_text_reviews AS
SELECT * FROM greek_yogurt_reviews
WHERE contents IS NOT NULL AND trim(contents) <> '';
```

## 5. 재현·조회 방법

```bash
cd /Users/subeomlee/Desktop/workspace/oish_new/KDT-2-AI-Integrated-Project-Team5-AI
uv run python - <<'PY'
import duckdb

con = duckdb.connect("crawler/output/kurly-greek-yogurt.duckdb", read_only=True)
for table in ["products", "reviews", "greek_yogurt_products",
              "greek_yogurt_reviews", "greek_yogurt_text_reviews"]:
    print(table, con.sql(f"select count(*) from {table}").fetchone()[0])
PY
```

처음부터 다시 수집해야 할 때의 명령은 README에 있다. `DUCKDB_RESET=true`는 기존
DB를 삭제하고 다시 만드는 옵션이므로, 재실행 전에 백업과 목적을 확인한다. reset을
생략하면 파이프라인은 상품 ID와 `(product_id, review_id)`를 기준으로 upsert한다.

## 6. Claude가 이어서 할 작업

1. DB를 read-only로 열어 위 수치를 재검증하고 상품별 리뷰 분포(중앙값·p25·p75·최대)를 계산한다.
2. 245개 원본 상품과 136개 분석 상품을 비교해 오탐·누락을 수동 확인하고, 필요하면 별도
   inclusion/exclusion 테이블 또는 CSV를 만든다.
3. 상품 메타데이터와 리뷰를 `product_id`로 결합해 제품별 차별화 후보를 만든다. 우선순위는
   산미·단맛·꾸덕함/질감·물기·단백질/당류·가격·용량·재구매 맥락이다.
4. 텍스트 분석 전 리뷰 본문 중 짧은 문장·배송/포장 전용 리뷰·중복 표현을 별도 플래그하고,
   상품 경험 리뷰 비율을 산출한다. LDA/토픽 모델은 이 품질 audit 뒤에 비교한다.
5. 법적·운영 Gate(최신 약관, 리뷰 접근 조건, 보관·출력 범위)를 확인하기 전에는 원문을
   외부에 공개하거나 공개 데모에 넣지 않는다.
6. 필터·스키마·수치가 바뀌면 이 문서와 `manifest.json`, `crawler/README.md`를 함께 갱신한다.

## 6-1. 후속 작업 — 품목보고번호 OCR 추출 (2026-08-18 완료)

상품 245개의 상세페이지 **법정 표시사항 이미지**에서 `품목보고번호`만 추출했다.
`Kurly product_id → 표시사항 이미지 → 품목보고번호 → 식약처` 조인의 첫 구간이다.

| 항목 | 결과 |
|---|---:|
| 실제 처리 대상 (비식품 41개 제외) | 204 |
| 상품정보 이미지 탐색 성공률 | 100.0% |
| 품목보고번호 확정 | **165 (80.9%)** |
| 라벨에 번호 자체가 없음 | 35 |
| 검수 대기 | 4 |
| 고유 품목보고번호 | 152 |
| 오추출 (사람 대조 56건 기준) | **0** |

핵심 사실 몇 가지.

- `productNotice` 텍스트의 83%가 리터럴 `상품설명 및 상품이미지 참조`이고 PDP HTML
  원문에 `보고번호` 문자열은 0건이다. **OCR 외에 경로가 없다.**
- PDP는 SSR이라 Playwright 없이 `__NEXT_DATA__` 파싱으로 충분하다. 표시사항
  이미지는 `noticeImages` / `legacyPiImages` 전용 필드에 있어 연출컷 배제가
  휴리스틱이 아니라 필드 타입으로 해결된다.
- 라벨 표기가 제각각이다: `품목보고번호`, `품목제조번호`, `품목제조보고번호`,
  띄어쓰기형까지 실물에서 확인됐다. 수입품은 표기가 아예 없다.
- 자릿수는 **14자리가 가장 흔하다**(84건). 12자리 38, 13자리 43.
- 옵션(택1) 상품 21개는 맛마다 번호가 달라 `report_no_candidates`에 전부 보존했다.
  식약처 조회는 이 배열 전체를 대상으로 해야 한다.

산출물은 `../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/reportno/`에 있고 실행 코드는
`../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/oish_crawler/reportno/`, 결과 리포트는
`../../../KDT-2-AI-Integrated-Project-Team5-AI/crawler/output/reportno/REPORT.md`다.

**이 단계는 추출까지다.** 식약처 조회와 제품명·제조사 대조는 아직 하지 않았으며,
추출 성공과 매칭 성공은 별도 상태로 기록해야 한다.

수집을 위해 `상품·리뷰 이미지와 영상을 수집하지 않는다`는 기존 원칙에 표시사항
이미지 한정 예외를 두었다. 근거와 경계는
`../architecture/chatbot-data-collection-license-cleaning-plan.md` §4.1과
`../../state/DECISIONS.md`(2026-08-18)에 기록했다.

## 7. 관련 문서

- `../product/kurly-poc-category-selection-plan.md` — 첫 상품군 후보와 데이터 Gate
- `../architecture/chatbot-data-collection-license-cleaning-plan.md` — 수집·권리·정제 기준
- `../../state/CURRENT.md` — 현재 작업 상태
- `../../state/WORKLOG.md` — 작업 의미 기록
