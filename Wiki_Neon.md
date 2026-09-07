# 🚀 Neon (Cloud Postgres) + Alembic 협업 가이드

우리 팀은 로컬 DB 세팅 번거로움을 줄이고, DDL 변경 충돌을 방지하기 위해 **Neon의 DB 브랜칭(Branching)** 기능과 **Python Alembic**을 조합하여 데이터베이스 스키마를 관리합니다.

---

## 🛠️ 1. 최초 초기화 및 설정 (프로젝트 리더용)

프로젝트에 Alembic을 처음 연동하고 Neon `main` 브랜치에 연결하는 과정입니다.

### 1) 필수 패키지 설치
```bash
pip install sqlalchemy alembic psycopg2-binary
```

### 2) Alembic 초기화
```bash
alembic init alembic
```

### 3) alembic.ini 수정
환경 변수에서 DB 주소를 동적으로 읽어와야 하므로, 기존 `sqlalchemy.url` 라인은 주석 처리합니다.
```ini
# alembic.ini
## sqlalchemy.url = driver://user:pass@localhost/dbname (주석 처리)
```

### 4) alembic/env.py 수정
시스템 환경 변수(`.env`)의 `DATABASE_URL`을 읽어서 Alembic에 주입하고, 프로젝트의 SQLAlchemy Base 모델과 연결합니다.
```python
# alembic/env.py 상단에 추가
import os
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# ⚠️ [수정 필요] 프로젝트의 Base 모델 경로에 맞게 임포트
from my_app.models import Base 

config = context.config

# Neon Connection URL을 환경변수에서 로드
db_url = os.getenv("DATABASE_URL")
if db_url:
    config.set_main_option("sqlalchemy.url", db_url)

# target_metadata를 내 모델의 메타데이터로 지정
target_metadata = Base.metadata
```

---

## 🌿 2. 기능 개발 및 DDL 수정 워크플로우 (팀원용)

새로운 기능을 개발하면서 테이블 구조(Schema)를 변경해야 할 때 진행하는 **표준 워크플로우**입니다.

### Step 1. Git 및 Neon 브랜치 생성
1. 로컬에서 새로운 기능 개발을 위한 Git 브랜치를 생성합니다.
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. **Neon 대시보드**(`console.neon.tech`)에 접속합니다.
3. 좌측 **Branches** 메뉴 ➡️ **New branch** 클릭 후, 부모(Parent)를 `main`으로 지정하여 새 DB 브랜치를 만듭니다. (예: `dev-your-feature`)
4. 발급된 새 **Connection String**을 복사하여 로컬 `.env` 파일의 `DATABASE_URL`에 덮어씁니다.
   *(💡 주의: Neon 연결 시 보안을 위해 주소 끝에 `?sslmode=require`가 들어가 있는지 확인하세요.)*

### Step 2. 파이썬 모델 수정 및 마이그레이션 파일 생성
1. 파이썬 코드(`models.py` 등)에서 SQLAlchemy 모델 구조를 변경합니다.
2. 터미널에서 변경 내역을 자동 감지하여 마이그레이션 스크립트를 생성합니다.
   ```bash
   alembic revision --autogenerate -m "변경내용_요약"
   ```
3. `alembic/versions/` 폴더에 생성된 파이썬 파일이 내 의도대로 만들어졌는지 코드를 최종 검토합니다.

### Step 3. 내 독립 DB 브랜치에 반영 및 테스트
1. 생성한 DDL을 내 Neon 브랜치 DB에 적용합니다.
   ```bash
   alembic upgrade head
   ```
2. 이제 내 독립된 Neon DB에만 스키마가 반영되었습니다. 다른 팀원에게 영향을 주지 않으므로, 마음껏 더미 데이터를 넣고 테스트를 진행합니다.
3. 테스트가 성공하면 마이그레이션 파일을 포함하여 Git에 커밋 후 Push합니다.

---

## 🔄 3. 메인(main) 반영 및 브랜치 삭제

기능 개발이 완료되어 GitHub Pull Request(PR)가 승인되고 `main` 브랜치에 코드가 합쳐진 후 진행하는 마무리 단계입니다.

1. 내 Git 코드가 `main` 브랜치로 Merge 됩니다.
2. 로컬 터미널에서 `main` 브랜치로 이동 후 최신 코드를 당겨옵니다.
   ```bash
   git checkout main
   git pull origin main
   ```
3. 내 로컬 `.env` 파일의 `DATABASE_URL`을 다시 **공용 Neon `main` DB 주소**로 변경합니다.
4. 공용 `main` DB에 최종 마이그레이션을 실행합니다.
   ```bash
   alembic upgrade head
   ```
5. 반영이 끝났다면 Neon 대시보드에서 역할이 끝난 개발용 DB 브랜치를 안전하게 **Delete** 합니다.

---

## ⚠️ 자주 발생하는 이슈 및 해결법

### 1) Multiple heads detected (동시 충돌 에러)
팀원 A와 B가 각자 브랜치에서 동시에 DDL을 수정하고 Git `main`에 코드를 합치면, Alembic이 줄기(Head)를 찾지 못하고 에러를 냅니다.

* **해결법:** 코드 합류 후 Git `main` 브랜치 상태에서 아래 명령어를 실행하여 두 갈래의 DDL 병합 파일을 만들어 준 뒤 다시 `upgrade`를 실행합니다.
  ```bash
  alembic merge -m "merge branch heads" <A_헤드해시주소> <B_헤드해시주소>
  alembic upgrade head
  ```

### 2) 마이그레이션 실행 시 커넥션 오류
Neon은 기본적으로 Connection Pooling 주소(`-pooler`가 포함된 주소)를 제공하지만, DDL 변경 작업을 수행하는 Alembic 명령은 풀러 주소에서 간혹 에러가 발생할 수 있습니다.
* **해결법:** Alembic 스크립트를 실행하는 환경의 `.env`에는 Neon 대시보드에서 `Pooled connection` 체크를 해제한 **Direct Connection 주소**를 등록하여 사용하세요.
