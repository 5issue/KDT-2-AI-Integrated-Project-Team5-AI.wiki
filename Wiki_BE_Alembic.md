# Alembic 핵심 실무 가이드 (Python 백엔드 DB 마이그레이션)

본 문서는 백엔드 개발에 처음 투입되는 개발자를 대상으로, SQLAlchemy 기반 프로젝트에서 데이터베이스 스키마 변경 이력을 관리하는 Alembic의 핵심 기능을 다룹니다. 가장 기초적이고 실무에서 빈번히 사용되는 명령어와 개념 위주로 정리합니다.

---

## 1. 개발 환경 세팅

### 1-1. 설치

```bash
pip install alembic sqlalchemy psycopg2-binary
```

Alembic은 SQLAlchemy 작성자가 만든 마이그레이션 도구로, 테이블 구조 변경 내역을 코드(마이그레이션 스크립트)로 관리할 수 있게 해줍니다. `psycopg2-binary`는 PostgreSQL 드라이버 예시이며, 실제 사용 중인 DB에 맞는 드라이버로 대체하면 됩니다.

### 1-2. 프로젝트 초기화

```bash
alembic init alembic
```

이 명령을 실행하면 아래와 같은 구조가 생성됩니다.

```
myproject/
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
└── alembic.ini
```

- `alembic.ini`: 데이터베이스 접속 정보 등 전역 설정 파일입니다.
- `alembic/env.py`: 마이그레이션 실행 시 DB에 어떻게 연결할지 정의하는 파이썬 스크립트입니다.
- `alembic/versions/`: 실제 마이그레이션 파일들이 저장되는 디렉터리입니다.

---

## 2. DB 접속 정보 설정

```ini
# alembic.ini
sqlalchemy.url = postgresql+psycopg2://appuser:apppass@localhost:5432/appdb
```

`alembic.ini`에 접속 문자열을 직접 작성할 수도 있지만, 비밀번호 노출을 피하기 위해 실무에서는 아래처럼 `env.py`에서 환경변수를 읽어오는 방식을 더 자주 사용합니다.

```python
# alembic/env.py
import os
from alembic import context

config = context.config
config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
```

---

## 3. SQLAlchemy 모델과 연결하기 (autogenerate 준비)

```python
# alembic/env.py
from myapp.models import Base  # 프로젝트의 SQLAlchemy 모델 Base

target_metadata = Base.metadata
```

- `target_metadata`: Alembic이 현재 DB 상태와 비교할 기준이 되는 "코드상 모델 정의"입니다.
- 이 값을 지정해야 `--autogenerate` 옵션 사용 시, Alembic이 현재 DB 스키마와 SQLAlchemy 모델 코드를 비교하여 차이를 자동으로 감지할 수 있습니다.

---

## 4. 첫 마이그레이션 생성

```bash
alembic revision --autogenerate -m "create users table"
```

- `--autogenerate`: 현재 DB 상태와 `target_metadata`(모델 코드)를 비교하여 변경 사항을 자동으로 감지하고, 그 내용으로 마이그레이션 파일 초안을 생성합니다.
- `-m`: 마이그레이션에 대한 설명 메시지입니다. 이후 `versions/` 디렉터리 안에 파일명 일부로 사용됩니다.

> **주의**: autogenerate는 완벽하지 않습니다. 컬럼 타입 변경이나 이름 변경 등은 감지하지 못하는 경우가 있으므로, 생성된 파일을 반드시 직접 검토해야 합니다.

---

## 5. 생성된 마이그레이션 파일 구조

```python
# alembic/versions/ab12cd34ef56_create_users_table.py
from alembic import op
import sqlalchemy as sa

revision = "ab12cd34ef56"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String, nullable=False, unique=True),
    )


def downgrade() -> None:
    op.drop_table("users")
```

- `revision`: 이 마이그레이션 파일의 고유 식별자입니다.
- `down_revision`: 이 마이그레이션의 바로 이전 버전을 가리킵니다. 이 값들이 체인처럼 연결되어 마이그레이션 순서가 결정됩니다.
- `upgrade()`: DB를 최신 상태로 올릴 때 실행될 작업을 정의합니다.
- `downgrade()`: `upgrade()`의 반대 작업으로, 롤백 시 실행됩니다. `upgrade()`에서 수행한 작업을 정확히 되돌리는 코드를 작성해야 합니다.

---

## 6. 마이그레이션 적용: upgrade

```bash
alembic upgrade head
```

- `head`: 현재 존재하는 마이그레이션 중 가장 최신 버전을 의미합니다.
- 이 명령은 현재 DB 상태부터 `head`까지의 모든 마이그레이션을 순서대로 실행합니다.

```bash
alembic upgrade +1
```

특정 개수만큼만 순차적으로 적용하고 싶을 때는 `+숫자` 형식을 사용합니다.

---

## 7. 마이그레이션 되돌리기: downgrade

```bash
alembic downgrade -1
```

바로 이전 버전으로 한 단계 롤백합니다.

```bash
alembic downgrade base
```

`base`는 마이그레이션이 하나도 적용되지 않은 최초 상태를 의미하며, 전체 롤백 시 사용합니다.

---

## 8. 현재 상태 및 이력 확인

```bash
alembic current
```

현재 DB에 적용되어 있는 마이그레이션의 리비전 번호를 보여줍니다.

```bash
alembic history --verbose
```

지금까지 작성된 모든 마이그레이션의 순서와 설명을 시간순으로 확인할 수 있습니다.

```bash
alembic heads
```

마이그레이션 체인의 가장 끝(head)에 해당하는 리비전을 보여줍니다. 정상적인 프로젝트에서는 보통 head가 하나만 존재합니다.

---

## 9. 컬럼 추가와 같은 수동 마이그레이션 작성

```bash
alembic revision -m "add is_active column to users"
```

`--autogenerate` 없이 빈 마이그레이션 파일만 생성한 뒤, 아래처럼 직접 작성할 수도 있습니다.

```python
def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
    )


def downgrade() -> None:
    op.drop_column("users", "is_active")
```

`nullable=False`인 컬럼을 기존 테이블에 추가할 때는, 이미 존재하는 행들에 채워질 값이 필요하므로 `server_default`를 함께 지정하는 것이 일반적입니다.

---

## 10. 여러 head 충돌과 merge

```bash
alembic heads
```

여러 명이 동시에 각자 마이그레이션을 만들면, `down_revision`이 같은 리비전을 부모로 하는 서로 다른 두 파일이 생겨 head가 두 개 이상 존재하게 될 수 있습니다.

```bash
alembic merge -m "merge heads" head1revision head2revision
```

`merge` 명령은 두 개의 head를 하나로 합치는 새로운 마이그레이션 파일을 생성하여, 마이그레이션 체인을 다시 단일 경로로 만들어줍니다.

---

## 11. SQL 스크립트만 출력하기 (오프라인 모드)

```bash
alembic upgrade head --sql
```

이 옵션을 사용하면 실제로 DB에 실행하지 않고, 적용될 SQL 문만 출력합니다. DBA에게 검토를 요청하거나, 운영 DB에 수동으로 적용해야 하는 조직의 프로세스에서 활용됩니다.

---

## 12. 실무 팁 (요약)

- `--autogenerate`로 생성된 마이그레이션은 반드시 내용을 직접 확인한 뒤 적용하세요.
- 운영 배포 전에는 `downgrade()`가 실제로 정상 동작하는지 로컬에서 한 번 검증하는 것이 안전합니다.
