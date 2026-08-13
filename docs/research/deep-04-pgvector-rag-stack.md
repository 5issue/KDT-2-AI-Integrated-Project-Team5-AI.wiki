# 딥리서치 4/5 — PostgreSQL + pgvector 단일 DB 기반 RAG 검색 스택 (한국어 커머스, 2025–2026)

> 2026-08-13, Claude 딥리서치 (조사 에이전트 산출물 원문).
> 컬리 AI 푸드 어시스턴트 ② AI 챗봇(AgenticRAG) 설계용.

---

## 1. pgvector 최신 상태 (2025–2026)

### 1.1 버전 현황

- **확인된 사실**: pgvector 최신 안정 버전은 0.8.x 계열이며, 0.8.2에서 병렬 HNSW 인덱스 빌드의 버퍼 오버플로(CVE-2026-3172)가 수정되었다. 운영 배포 시 0.8.2 이상을 사용해야 한다. ([PostgreSQL 공식 공지](https://www.postgresql.org/about/news/pgvector-082-released-3245/), [CHANGELOG](https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md))
- **확인된 사실**: 0.8.0(2024-11)의 핵심 기능은 **반복 인덱스 스캔(iterative index scan)**으로, WHERE 필터와 벡터 검색 결합 시의 고질적 문제(필터 후 결과 부족)를 해결했다. AWS RDS 등 주요 관리형 서비스에서 지원된다. ([pgvector 0.8.0 공지](https://www.postgresql.org/about/news/pgvector-080-released-2952), [AWS RDS 지원](https://aws.amazon.com/about-aws/whats-new/2024/11/amazon-rds-for-postgresql-pgvector-080/))

### 1.2 HNSW vs IVFFlat 성능과 규모 한계

- **확인된 사실**:
  - HNSW는 IVFFlat보다 쿼리 지연이 낮은 대신 인덱스 메모리 사용량이 크고(약 4배) 빌드가 느리다. HNSW 인덱스 오버헤드는 원본 벡터의 약 2–3배. ([Instaclustr 벤치마크](https://www.instaclustr.com/education/vector-database/pgvector-performance-benchmark-results-and-5-ways-to-boost-performance/))
  - HNSW 빌드 시 `maintenance_work_mem`(기본 64MB) 부족하면 디스크 빌드로 전환되어 10–50배 느려진다. 1536차원 500만 벡터 기준 8–16GB 작업 메모리 필요. ([DEV: Scaling pgvector](https://dev.to/philip_mcclarence_2ef9475/scaling-pgvector-memory-quantization-and-index-build-strategies-8m2))
- **실측 규모 사례**:
  - 1,000만 벡터 이하에서는 pgvector 단일 노드가 p95 4–12ms 유지, 1,000만–5,000만은 튜닝하면 버티며, 5,000만 이상에서 단일 노드 한계. ([JusDB](https://www.jusdb.com/blog/embedding-storage-scale-postgresql-redis-vector-db))
  - 이커머스 사례: 상품 임베딩 1,000만 개를 넘기며 지연 50ms → 800ms 악화(인덱스가 메모리에 못 들어간 상태). ([Introl](https://introl.com/blog/embedding-infrastructure-scale-vector-generation-production-guide-2025))
  - 768차원 5,000만 벡터 HNSW 인덱스 메모리 상주에 약 150GB+ RAM 추정. ([ClickHouse 블로그](https://clickhouse.com/resources/engineering/scale-vector-search-postgres))
- **해석**: 컬리 챗봇 검색 대상(수천~수만 SKU + 레시피/가이드 청크 + 이미지 수백 장)은 **최대 수십만 벡터 규모**로 pgvector 안전 구간(1,000만)보다 2자릿수 작다. 전용 벡터DB가 필요 없으며, 인덱스 전체가 shared_buffers에 상주해 밀리초 단위 검색이 무난하다.

### 1.3 확장: pgvectorscale, halfvec

- **확인된 사실**: Timescale pgvectorscale(StreamingDiskANN)은 5,000만 벡터 벤치마크에서 Pinecone s1 대비 p95 28배 감소를 주장하나 **벤더 자체 벤치마크**다. ([Tiger Data](https://www.tigerdata.com/blog/pgvector-is-now-as-fast-as-pinecone-at-75-less-cost))
- **확인된 사실**: `halfvec`(fp16)는 저장 절반, recall 손실 사실상 없음. 1536차원 120만 벡터 실측: 테이블 15GB→6.4GB(-57%), 인덱스 9.2GB→3.1GB(-66%), 쿼리 속도 소폭 개선. 신규 프로젝트는 처음부터 halfvec 권장. ([Neon](https://neon.com/blog/dont-use-vector-use-halvec-instead-and-save-50-of-your-storage-cost), [East Agile 실측](https://www.eastagile.com/blogs/optimizing-vector-storage-in-postgresql-with-pgvector-halfvec))
- **해석**: 컬리 규모에서 pgvectorscale은 불필요. halfvec은 "공짜 최적화"라 처음부터 채택할 가치가 있다.

### 1.4 필터링 + 벡터 검색 결합 패턴

- **확인된 사실**:
  - 0.8.0의 반복 스캔(`hnsw.iterative_scan = strict_order | relaxed_order`)은 WHERE 절 통과 행이 충분히 모일 때까지 인덱스를 계속 탐색(`hnsw.max_scan_tuples` 상한). ([pgEdge: Iterative Index Scans](https://docs.pgedge.com/pgvector/v0-8-0/iterative-index-scans/))
  - 저카디널리티·고정 필터(예: `doc_type = 'recipe'`)에는 **부분 인덱스(partial HNSW index)**가 효과적. ([Crunchy Data: Hybrid Search Patterns](https://www.crunchydata.com/blog/hybrid-vector-search))
  - 필터 결합 벡터 쿼리를 수십 초 → 한 자릿수 ms로 최적화한 상세 사례. ([Clarvo](https://www.clarvo.ai/blog/optimizing-filtered-vector-queries-from-tens-of-seconds-to-single-digit-milliseconds-in-postgresql))
- **해석**: "문서 타입 4종 + 카테고리/알레르겐/유통기한 필터"가 명확한 도메인에서는 (a) 문서 타입별 부분 인덱스, (b) iterative_scan 활성화 조합이 정석.

---

## 2. 하이브리드 검색 (벡터 + 키워드) 과 한국어 처리

### 2.1 RRF 기반 하이브리드 검색 패턴

- **확인된 사실**: 표준 패턴은 ① FTS(tsvector) CTE ② 벡터 검색 CTE ③ FULL OUTER JOIN 후 RRF 점수 `1/(k + rank_fts) + 1/(k + rank_vec)` (k 기본 50~60) 합산. Supabase 공식 문서에 가중치 포함 SQL 함수 구현이 있다. ([Supabase Hybrid Search](https://supabase.com/docs/guides/ai/hybrid-search))
- **확인된 사실 (효과)**: 순수 벡터 정밀도 ~62% → FTS+RRF 결합 ~84% 사례(자체 측정). 일반적으로 하이브리드가 단일 방식 대비 8–15% 개선. ([ParadeDB](https://www.paradedb.com/blog/hybrid-search-in-postgresql-the-missing-manual))
- **확인된 사실**: Anthropic Contextual Retrieval 실험에서 임베딩+BM25 하이브리드가 top-20 검색 실패율 5.7%→2.9%(-49%), 리랭킹 추가 시 1.9%(-67%). ([Anthropic Engineering](https://www.anthropic.com/engineering/contextual-retrieval))
- **해석**: 커머스는 상품명·브랜드명 정확 일치("비비고 왕교자")가 잦아 키워드 검색이 필수. 벡터 단독은 부족하며 RRF 하이브리드가 기본값이어야 한다.

### 2.2 한국어 FTS의 한계와 대안

- **확인된 사실**:
  - PostgreSQL 내장 FTS는 한국어 형태소 분석기 미제공(`simple` 파서는 공백 분리라 조사·어미 처리 불가). ([PostgreSQL FTS 문서](https://www.postgresql.org/docs/current/textsearch.html))
  - **textsearch_ko**: MeCab + mecab-ko-dic을 tsvector 파이프라인에 연결하는 확장. 소스 빌드 필요. ([GitHub i0seph/textsearch_ko](https://github.com/i0seph/textsearch_ko))
  - **pg_trgm(3-gram)**: 3글자 미만 검색어는 인덱스를 못 타 1–2글자 검색이 흔한 한국어에 불리. **pg_bigm(2-gram)**은 CJK와 1–2글자 키워드에서 우수. ([pg_bigm 문서](https://github.com/pgbigm/pg_bigm/blob/master/docs/pg_bigm_en.md))
- **확인된 사실 (한국어 실측)**: "textsearch_ko(MeCab) + BM25 + pgvector HNSW + DB-side RRF" 조합이 한국어 검색 품질에서 Elasticsearch 동급(MIRACL NDCG: PG 0.77 vs ES 0.75), 단일 노드 응답속도 2–5배 우위(1.79ms vs 5.18ms). 핵심 결론: **"토크나이저(형태소 분석기)가 BM25 품질의 대부분을 결정한다"**. ([jaesolshin: Replacing Elasticsearch with PostgreSQL](https://jaesolshin.com/posts/postgresql-replaces-elasticsearch/))
- **해석**: 한국어 키워드 축의 현실적 선택지 3단계:
  1. **pg_bigm**: 설치 간단, 사전 관리 불필요, 상품명 부분 일치에 강함. 랭킹 품질(BM25류)은 없음 — RRF에서 벡터 축이 보완하므로 실용적으로 충분한 경우 많음.
  2. **textsearch_ko(MeCab)**: 품질 최상이지만 관리형 DB(RDS/Cloud SQL/Supabase)에서 설치 불가 — 자체 호스팅/커스텀 이미지 필요. 가장 큰 운영 제약.
  3. **앱 레이어 토크나이즈**: Python에서 kiwipiepy/mecab으로 형태소 분석한 토큰 열을 별도 컬럼에 저장, `to_tsvector('simple', 토큰열)`로 색인 — 관리형 DB에서도 형태소 기반 FTS를 얻는 절충안. (원리에서 도출한 권고이며 단일 출처 실측은 아님)

---

## 3. 한국어 임베딩 모델 선택지 (2026 기준)

### 3.1 텍스트 임베딩

| 모델 | 유형 | 차원 | 한국어 검색 성능 근거 |
|---|---|---|---|
| **KURE-v1** (고려대 NLP&AI랩) | 오픈소스(MIT), bge-m3 파인튜닝 | 1024 | 한국어 검색 벤치마크 8종 평균 최상위: Avg Recall 0.5264 > BGE-m3-ko 0.5236 > BAAI/bge-m3 0.5178 > **OpenAI text-embedding-3-large 0.4488** ([KURE GitHub](https://github.com/nlpai-lab/KURE)) |
| **BGE-M3** (BAAI) | 오픈소스, 멀티링구얼 | 1024, 8192 토큰 | MTEB 한국어 태스크 다국어 모델 중 최상위권, dense+sparse+colbert 동시 출력 ([Sionic AI](https://blog.sionic.ai/bge-m3)) |
| **dragonkue/BGE-m3-ko** | 오픈소스, 한국어 파인튜닝 | 1024 | KURE 벤치마크 2위(0.5236) |
| **Upstage solar-embedding-1-large** | 상용 API (국내) | 4096 | Ko-MIRACL 전작 대비 +7.84점 (벤더 자체 측정) ([Upstage](https://www.upstage.ai/blog/en/solar-embedding-1-large)) |
| **OpenAI text-embedding-3-large/small** | 상용 API | 3072/1536 | 한국어 검색에서 한국어 특화 오픈소스 대비 열세(0.4488) — 운영 편의성·범용성은 최고 |

- **확인된 사실**: 한국어 특화 파인튜닝 모델(KURE, BGE-m3-ko)이 상용 범용 API를 한국어 검색에서 유의미하게 앞선다.
- **주의(해석)**: 커머스/식품 도메인 전용 공개 벤치마크는 없음. 위 수치는 뉴스·위키·QA 중심이므로 **자체 골든셋(쿼리 100~300개)으로 A/B 평가 필수**.

### 3.2 이미지/멀티모달 임베딩 (요리 대표 이미지 수백 장)

- **확인된 사실 (2026 종합)**:
  - 상용 최상위 **Cohere Embed v4**(텍스트+이미지 통합, MTEB-Multimodal 최상위권). 오픈소스 최상위 **SigLIP 2**. 다국어 텍스트 축 필요 시 **JinaCLIP-v2**(89개 언어). ([Spheron 비교](https://www.spheron.network/blog/multimodal-embedding-models-gpu-cloud-siglip2-jinaclip-cohere/))
  - **voyage-multimodal-3**는 문서 스크린샷 검색 특화(벤더 측정). OpenAI는 이미지 임베딩 API 미제공.
- **해석**: 이미지 수백 장 규모이므로 모델 성능 차이보다 운영 단순성이 중요. (a) 한국어 텍스트→이미지 크로스모달 검색까지 원하면 Cohere Embed v4/JinaCLIP-v2, (b) 이미지→이미지 유사도만이면 SigLIP 2 배치 1회로 끝. 벡터 수백 개는 인덱스 없이 순차 스캔으로도 1ms 미만.

---

## 4. 청킹·인덱싱 전략과 관계 데이터 모델링

### 4.1 구조화 문서(레시피·가이드) 청킹

- **확인된 사실**: 고정 크기 청킹보다 **구조 기반(섹션 경계) 청킹 + 메타데이터 부착**이 정확도에서 우월, 부모-자식(parent-context) 청킹이 정밀도/재현율 균형 최상 — 2025년 실무 합의. ([Ailog](https://app.ailog.fr/en/blog/news/chunking-strategies-2025), [Stack Overflow 블로그](https://stackoverflow.blog/2024/12/27/breaking-up-is-hard-to-do-chunking-in-rag-applications/)) 청크 앞에 문서 맥락 요약을 붙이는 **Contextual Retrieval**은 검색 실패율 35–67% 감소. ([Anthropic](https://www.anthropic.com/engineering/contextual-retrieval))
- **해석 (레시피 적용)**: 레시피는 반구조화 데이터이므로 **필드 기반 합성 청킹**:
  - 청크 1 = 제목+요약+재료 목록(검색 주력), 청크 2 = 조리 단계(부모 문서 ID 연결), 각 청크 앞에 `"[레시피: 김치찜 | 난이도: 쉬움 | 30분]"` 식 컨텍스트 프리픽스.
  - 보관법/폐기법 가이드는 "품목 × 주제(보관/해동/폐기)" 단위로 자르고 `item_category`, `guide_type` 메타데이터 부착.
  - 검색은 작은 청크로, LLM 컨텍스트 주입은 부모 문서 전체로(parent retrieval).

### 4.2 메타데이터 필터 설계

- **확인된 사실**: 벡터 검색 전 메타데이터 pre-filtering이 정확도·성능 모두 유리, pgvector에서는 B-tree/GIN 인덱스 + iterative scan 또는 부분 인덱스로 구현. ([Unstructured](https://unstructured.io/insights/how-to-use-metadata-in-rag-for-better-contextual-results))
- **해석**: 필터 후보 — `doc_type`(recipe/storage_guide/product/image), `category`, `allergens`(배열, GIN), `is_active`, `expiry_class`(냉장/냉동/실온). 의도 분류 후 필터 걸고 벡터 검색하는 2단 구조가 정석.

### 4.3 재료–대체재 관계를 일반 테이블로 (그래프DB 없이)

- **확인된 사실**: 관계형 DB의 JOIN + 재귀 CTE로 지식그래프 패턴(노드+엣지 테이블) 구현 가능. ([Towards Data Science: Graph RAG vs SQL RAG](https://towardsdatascience.com/graph-rag-vs-sql-rag/)) 알레르겐 대체재를 "대체 규칙 테이블 + 벡터 유사도" 조합으로 구현한 연구 사례 존재. ([arXiv](https://arxiv.org/pdf/2502.02028))
- **해석 (구현 패턴)**: 대체재 관계는 1~2홉이면 충분해 그래프DB 과잉. `ingredient(id, name, category)` + `ingredient_substitution(from_id, to_id, context, ratio, notes)` 엣지 테이블. RAG 활용 2가지: (a) 검색된 레시피 재료를 JOIN해 대체재를 구조화 컨텍스트로 주입, (b) 대체재 관계를 자연어 문장으로 렌더링("두부는 찌개에서 순두부로 1:1 대체 가능")해 별도 청크로 임베딩하는 이중 등록.

---

## 5. 운영: 임베딩 갱신 파이프라인과 Python 통합

### 5.1 임베딩 갱신

- **확인된 사실**:
  - HNSW는 INSERT는 점진 반영되지만 **삭제/갱신 노드는 tombstone으로 남아** 인덱스가 부풀고 recall이 서서히 저하. dead tuple 10–15% 근접 시 재빌드가 이득. ([ParadeDB: pgvector Limitations](https://www.paradedb.com/learn/postgresql/pgvector-limitations))
  - `REINDEX INDEX CONCURRENTLY`로 무중단 재빌드 가능, 저트래픽 시간대 주기 실행(주 1회 등)이 관행. ([Nerd Level Tech](https://nerdleveltech.com/pgvector-hnsw-postgres-18-production-tuning-tutorial))
- **해석 (파이프라인)**: ① 원본 행에 `content_hash` + `embedded_at` 저장, ② 변경 시 트리거/아웃박스로 큐잉, ③ 배치 워커(Celery/cron)가 해시 변경분만 재임베딩, ④ 야간 주 1회 REINDEX CONCURRENTLY. 수만 벡터 HNSW 재빌드는 분 단위라 비용 문제 없음.

### 5.2 Python 백엔드 통합

- **확인된 사실**: 공식 `pgvector-python`이 Django(VectorField, HnswIndex), SQLAlchemy/SQLModel, psycopg 2/3, asyncpg 모두 지원. ([pgvector-python GitHub](https://github.com/pgvector/pgvector-python)) FastAPI + pgvector RAG 백엔드 사례 다수. ([예시](https://medium.com/@fredyriveraacevedo13/building-a-fastapi-powered-rag-backend-with-postgresql-pgvector-c239f032508a))
- **해석**: RRF·필터·JOIN이 얽힌 검색 쿼리는 ORM보다 **DB 함수(PL/pgSQL) + raw SQL**로 두는 편이 유지보수에 낫다(Supabase 패턴). ORM은 쓰기 경로(CRUD + 임베딩 컬럼 저장)에만 쓰는 분리가 깔끔.

---

## 컬리 챗봇 검색 스택 권고

### 규모 판단 (결론 먼저)

예상 벡터 수: 상품 수만 + 레시피/가이드 청크 수만~십수만 + 이미지 수백 = **최대 ~20만 벡터**. pgvector 안전 구간(1,000만)의 2% 수준. **전용 벡터DB·검색엔진 불필요**라는 설계 원칙은 근거 있는 결정이며 pgvectorscale조차 불필요. 16GB RAM급 인스턴스면 인덱스 전체 메모리 상주.

### 권고 스택

| 축 | 선택 | 근거 |
|---|---|---|
| pgvector | **0.8.2+**, HNSW + `halfvec`, iterative_scan 활성화 | CVE 수정, 저장 절반·recall 무손실, 필터 결합 |
| 텍스트 임베딩 | 1순위 **KURE-v1**(자체 서빙, MIT) 또는 운영 단순화 시 **Upstage solar-embedding** / text-embedding-3-large | 한국어 검색 성능 서열 (§3.1). 자체 골든셋 A/B 필수 |
| 키워드 축 | 자체 호스팅 가능 시 **textsearch_ko(MeCab)**; 관리형 DB면 **앱 레이어 형태소 분석(kiwipiepy) + simple tsvector** + 상품명 보조로 **pg_bigm** | 토크나이저가 품질 결정 (§2.2) |
| 융합 | DB 함수로 **RRF(k=60)**, 가중치 조절 가능 | Supabase 패턴 (§2.1) |
| 이미지 | **SigLIP 2**(이미지↔이미지) 또는 **Cohere Embed v4**(한국어 텍스트→이미지 필요 시) | §3.2 |
| 리랭킹(선택) | BGE-reranker-v2-m3 또는 Cohere Rerank를 top-20에 적용 | 실패율 추가 감소 (§2.1) |

### 스키마·인덱스 예시

```sql
CREATE EXTENSION vector;  -- 0.8.2+

-- 통합 검색 청크 테이블 (문서 타입 불문 단일 진입점)
CREATE TABLE search_chunks (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  doc_type      text NOT NULL CHECK (doc_type IN ('recipe','storage_guide','product','dish_image')),
  source_id     bigint NOT NULL,           -- 원본(products.id / recipes.id ...) FK
  parent_chunk  bigint REFERENCES search_chunks(id),  -- parent retrieval용
  title         text NOT NULL,
  content       text NOT NULL,             -- 컨텍스트 프리픽스 포함 (Contextual Retrieval)
  category      text,                      -- 육류/수산/채소...
  allergens     text[] DEFAULT '{}',
  is_active     boolean NOT NULL DEFAULT true,
  content_hash  text NOT NULL,             -- 재임베딩 트리거 판단
  embedding     halfvec(1024),             -- KURE-v1 / BGE-M3 = 1024차원
  fts           tsvector,                  -- 앱에서 형태소 분석한 토큰으로 생성
  embedded_at   timestamptz
);

-- 벡터: 활성 행만 부분 HNSW 인덱스
CREATE INDEX ON search_chunks USING hnsw (embedding halfvec_cosine_ops)
  WITH (m = 16, ef_construction = 128) WHERE is_active;
-- 키워드/필터
CREATE INDEX ON search_chunks USING gin (fts);
CREATE INDEX ON search_chunks (doc_type, category) WHERE is_active;
CREATE INDEX ON search_chunks USING gin (allergens);

-- 재료-대체재 (그래프DB 없이)
CREATE TABLE ingredient_substitutions (
  from_ingredient bigint REFERENCES ingredients(id),
  to_ingredient   bigint REFERENCES ingredients(id),
  context         text,      -- '찌개', '볶음', '베이킹' 등 사용 맥락
  ratio           text,      -- '1:1'
  notes           text,
  PRIMARY KEY (from_ingredient, to_ingredient, context)
);

-- 이미지 임베딩 (수백 장 → 별도 소형 테이블)
CREATE TABLE dish_images (
  id bigint PRIMARY KEY, recipe_id bigint, url text,
  embedding halfvec(1152)   -- SigLIP2-so400m 기준
);
```

검색 쿼리 골격(세션 설정 + RRF):

```sql
SET hnsw.iterative_scan = relaxed_order;  -- 필터 결합 시 결과 부족 방지
WITH vec AS (
  SELECT id, row_number() OVER (ORDER BY embedding <=> $1) AS r
  FROM search_chunks
  WHERE is_active AND doc_type = ANY($2) AND NOT allergens && $3
  ORDER BY embedding <=> $1 LIMIT 30
), kw AS (
  SELECT id, row_number() OVER (ORDER BY ts_rank_cd(fts, q) DESC) AS r
  FROM search_chunks, to_tsquery('simple', $4) q   -- $4 = 앱에서 형태소 분석된 쿼리
  WHERE is_active AND fts @@ q AND doc_type = ANY($2) LIMIT 30
)
SELECT c.*, coalesce(1.0/(60+vec.r),0) + coalesce(1.0/(60+kw.r),0) AS rrf
FROM vec FULL OUTER JOIN kw USING (id)
JOIN search_chunks c USING (id)
ORDER BY rrf DESC LIMIT 10;
```

### 운영 체크리스트

1. `maintenance_work_mem` 2–4GB 설정 후 인덱스 빌드(디스크 빌드 회피).
2. 상품/레시피 변경 → `content_hash` 비교 → 변경분만 배치 재임베딩(Celery), 임베딩 API는 배치 엔드포인트로 비용 절감.
3. 주 1회 저트래픽 시간 `REINDEX INDEX CONCURRENTLY`.
4. 출시 전 도메인 골든셋(실사용자 예상 쿼리 100–300개 × 정답 문서)으로 임베딩 모델·RRF 가중치·리랭커 유무를 recall@10 기준 A/B — 공개 벤치마크에 식품 커머스 도메인이 없으므로 이 단계가 모델 선택의 최종 근거.

### 주요 리스크

- **관리형 DB 제약**: RDS/Cloud SQL에서는 textsearch_ko·pg_bigm·ParadeDB 설치 불가(pg_trgm은 가능). 관리형을 쓸 계획이면 키워드 축은 "앱 레이어 형태소 분석 + simple tsvector"로 확정해야 한다. **이 결정이 스택 전체에서 가장 먼저 필요하다.**
- **벤더 벤치마크 의존**: pgvectorscale 28x, Upstage KoIR 우위 등은 벤더 자체 측정. 본 권고는 두 수치에 의존하지 않는 규모다.
- **KURE-v1 서빙 부담**: 자체 서빙(약 568M 파라미터)이 부담이면 Upstage API 또는 text-embedding-3-large가 차선.
