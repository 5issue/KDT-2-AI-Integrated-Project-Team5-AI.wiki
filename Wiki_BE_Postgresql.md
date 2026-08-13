<html>
<body>
<!--StartFragment--><html><head></head><body><h1>PostgreSQL 핵심 실무 가이드 (Docker 개발 환경 기준)</h1>
<p>본 문서는 백엔드 개발에 처음 투입되는 개발자를 대상으로, PostgreSQL을 Docker 환경에서 구성하고 실무에 필요한 최소한의 핵심 기능을 익히기 위해 작성되었습니다. PostGIS, pg-vector 등 부가 확장 기능은 다루지 않으며, 실무에서 가장 빈번히 사용되는 기능 위주로 정리합니다.</p>
<hr>
<h2>1. Docker 환경 세팅</h2>
<h3>1-1. docker-compose.yml 작성</h3>
<pre><code class="language-yaml"># docker-compose.yml
services:
  db:
    image: postgres:16
    container_name: pg_dev
    restart: unless-stopped
    environment:
      POSTGRES_USER: appuser
      POSTGRES_PASSWORD: apppass
      POSTGRES_DB: appdb
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U appuser -d appdb"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  pgdata:
</code></pre>
<ul>
<li><code>image: postgres:16</code>: 공식 PostgreSQL 이미지의 16번대 버전을 사용합니다. 프로덕션과 동일한 메이저 버전을 지정하는 것이 좋습니다.</li>
<li><code>volumes</code>: 컨테이너 내부의 데이터 디렉터리를 named volume에 연결합니다. 이 설정이 없으면 컨테이너 삭제 시 데이터가 함께 사라집니다.</li>
<li><code>healthcheck</code>: 컨테이너가 실제로 요청을 받을 준비가 되었는지 확인합니다. 애플리케이션 컨테이너가 DB보다 먼저 뜨는 문제를 방지할 때 활용됩니다.</li>
</ul>
<h3>1-2. 컨테이너 실행 및 관리 명령어</h3>
<pre><code class="language-bash">docker compose up -d        # 백그라운드로 컨테이너 실행
docker compose ps           # 실행 중인 컨테이너 상태 확인
docker compose logs -f db   # 실시간 로그 확인
docker compose stop         # 컨테이너 정지 (데이터 유지)
docker compose down         # 컨테이너 삭제 (volume은 유지됨)
docker compose down -v      # 컨테이너와 volume까지 완전 삭제
</code></pre>
<p><code>down -v</code>는 데이터를 완전히 초기화할 때만 사용해야 하며, 실수로 개발 데이터를 날리는 가장 흔한 원인이므로 주의가 필요합니다.</p>
<hr>
<h2>2. 접속 방법</h2>
<h3>2-1. 컨테이너 내부 psql로 접속</h3>
<pre><code class="language-bash">docker exec -it pg_dev psql -U appuser -d appdb
</code></pre>
<ul>
<li><code>-it</code>: 터미널을 대화형(interactive)으로 컨테이너에 연결합니다.</li>
<li><code>-U</code>: 접속할 사용자명, <code>-d</code>: 접속할 데이터베이스명을 지정합니다.</li>
</ul>
<h3>2-2. 호스트에서 직접 접속 (psql 클라이언트가 설치된 경우)</h3>
<pre><code class="language-bash">psql -h localhost -p 5432 -U appuser -d appdb
</code></pre>
<h3>2-3. 접속 문자열(Connection String) 형식</h3>
<p>애플리케이션 코드(ORM, 드라이버)에서는 아래와 같은 URI 형식을 주로 사용합니다.</p>
<pre><code>postgresql://appuser:apppass@localhost:5432/appdb
</code></pre>
<p>이 형식은 순서대로 사용자명, 비밀번호, 호스트, 포트, 데이터베이스명을 나타냅니다.</p>
<hr>
<h2>3. 데이터베이스 및 스키마 기본 개념</h2>
<pre><code class="language-sql">SELECT current_database();   -- 현재 접속 중인 DB 확인
SELECT current_schema();     -- 현재 기본 스키마 확인 (기본값: public)
</code></pre>
<p>PostgreSQL은 하나의 서버 인스턴스 안에 여러 개의 데이터베이스를 가질 수 있고, 각 데이터베이스 안에는 여러 개의 스키마(schema)가 존재할 수 있습니다. 스키마는 테이블을 논리적으로 묶는 네임스페이스 역할을 하며, 별도로 지정하지 않으면 <code>public</code> 스키마가 사용됩니다.</p>
<hr>
<h2>4. 테이블 생성과 기본 자료형</h2>
<pre><code class="language-sql">CREATE TABLE users (
  id            SERIAL PRIMARY KEY,
  name          TEXT NOT NULL,
  email         TEXT UNIQUE NOT NULL,
  age           INTEGER CHECK (age &gt;= 0),
  balance       NUMERIC(10, 2) DEFAULT 0,
  is_active     BOOLEAN NOT NULL DEFAULT true,
  metadata      JSONB DEFAULT '{}',
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
</code></pre>
<h3>4-1. 주요 자료형 설명</h3>

자료형 | 설명
-- | --
SERIAL | 자동 증가하는 정수. 내부적으로 시퀀스(sequence)와 연결됩니다.
INTEGER / BIGINT | 정수형. 큰 값이 예상되면 BIGINT를 사용합니다.
TEXT | 길이 제한 없는 문자열. 대부분의 경우 VARCHAR(n)보다 TEXT 사용이 권장됩니다.
NUMERIC(p, s) | 정확한 소수 연산이 필요한 금액 등에 사용합니다. FLOAT은 부동소수점 오차가 있어 금액에는 부적합합니다.
BOOLEAN | 참/거짓 값.
TIMESTAMPTZ | 시간대 정보를 포함한 타임스탬프. 서버 시간대와 무관하게 UTC로 저장되므로 실무에서는 TIMESTAMP보다 권장됩니다.
JSONB | 바이너리 형태로 저장되는 JSON. 텍스트 형태인 JSON과 달리 인덱싱과 연산이 가능합니다.


<p>JSONB는 스키마가 자주 변경되거나 비정형 데이터를 다룰 때 유용하지만, 자주 조회하거나 검색 조건으로 사용하는 값이라면 별도의 컬럼으로 정규화하는 것이 장기적으로 더 나은 설계인 경우가 많습니다.</p>
<hr>
<h2>10. 인덱스</h2>
<pre><code class="language-sql">-- 일반 컬럼에 대한 B-tree 인덱스 (기본값)
CREATE INDEX idx_users_email ON users(email);

-- JSONB 컬럼 검색을 위한 GIN 인덱스
CREATE INDEX idx_users_metadata ON users USING GIN(metadata);

-- 인덱스 목록 확인
\di
</code></pre>
<ul>
<li><code>B-tree</code> 인덱스는 <code>=</code>, <code>&lt;</code>, <code>&gt;</code>, <code>ORDER BY</code> 등 일반적인 조건 조회에 사용되는 기본 인덱스 방식입니다.</li>
<li><code>GIN</code> 인덱스는 JSONB, 배열과 같이 하나의 값 안에 여러 요소를 담는 자료형을 검색할 때 사용됩니다.</li>
<li>인덱스는 조회(SELECT) 성능을 높이지만 INSERT/UPDATE 시 추가 갱신 비용이 발생하므로, 실제로 자주 검색 조건에 사용되는 컬럼에만 선별적으로 생성하는 것이 바람직합니다.</li>
</ul>
<hr>
<h2>11. 실행 계획 확인</h2>
<pre><code class="language-sql">EXPLAIN ANALYZE
SELECT * FROM users WHERE email = 'kim@example.com';
</code></pre>
<p><code>EXPLAIN ANALYZE</code>는 쿼리를 실제로 실행하면서 PostgreSQL이 어떤 방식(순차 스캔, 인덱스 스캔 등)으로 데이터를 조회했는지와 소요 시간을 보여줍니다. 쿼리가 느릴 경우 인덱스가 실제로 사용되고 있는지 확인하는 가장 기본적인 방법입니다.</p>
<hr>
<h2>12. 사용자 및 권한 기본</h2>
<pre><code class="language-sql">-- 사용자 생성
CREATE USER readonly_user WITH PASSWORD 'readonlypass';

-- 특정 DB에 대한 조회 권한만 부여
GRANT CONNECT ON DATABASE appdb TO readonly_user;
GRANT USAGE ON SCHEMA public TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
</code></pre>
<p>애플리케이션이나 리포팅 도구에 데이터베이스 접근 권한을 줄 때, 목적에 맞게 필요한 최소한의 권한만 부여하는 것이 보안상 권장됩니다.</p>
<hr>
<h2>13. 백업과 복원</h2>
<pre><code class="language-bash"># 백업 (컨테이너 내부에서 실행 후 결과를 호스트로 저장)
docker exec -t pg_dev pg_dump -U appuser appdb &gt; backup.sql

# 복원 (백업 파일을 컨테이너 내부 psql로 전달)
cat backup.sql | docker exec -i pg_dev psql -U appuser -d appdb
</code></pre>
<p><code>pg_dump</code>는 SQL 형태의 논리적 백업을 생성합니다. 데이터 손실을 방지하기 위해, 스키마 변경 작업이나 대량 데이터 수정 작업 전에는 백업을 먼저 확보하는 것이 안전합니다.</p>
<hr>
<h2>14. 실무 팁 (요약)</h2>
<ul>
<li>비밀번호와 같은 민감 정보는 <code>docker-compose.yml</code>에 직접 작성하지 말고 <code>.env</code> 파일로 분리해 관리하는 것이 안전합니다.</li>
<li><code>TIMESTAMP</code> 대신 <code>TIMESTAMPTZ</code>를 기본으로 사용하면 이후 시간대 관련 버그를 줄일 수 있습니다.</li>
<li>금액과 같이 정확한 값이 필요한 컬럼에는 <code>FLOAT</code>이 아닌 <code>NUMERIC</code>을 사용해야 합니다.</li>
<li>쿼리 성능 문제가 의심될 때는 추측하지 말고 <code>EXPLAIN ANALYZE</code>로 실행 계획을 직접 확인하는 것이 가장 확실한 방법입니다.</li>
</ul></body></html><!--EndFragment-->
</body>
</html>