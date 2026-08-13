# 📖 프로젝트 위키 (Project Wiki)

이 위키는 프로젝트의 상세 사양과 개발 지식을 공유하기 위해 운영됩니다.

### 1. 🚀 시작하기
* [개발 환경 설정](Wiki_Setup)
* [빌드 및 배포 가이드](Wiki_Deployment)

### 2. 🏗️ 설계 및 아키텍처
* [시스템 구조도](Wiki_Architecture)
* [데이터베이스 ERD](Wiki_Database)
* [API 명세서](Wiki_API)
* [Architecture Decision Record](Wiki_ADR)


### 3. 🛠️ 개발 가이드
* [코딩 컨벤션](Wiki_Convention)
* [Git 브랜치 전략](Wiki_GitStrategy)
* [Git 커밋 메시지 전략](Wiki_Commit)
* [UV 모노리포 전략](Wiki_uv_MONOREPO)

### 4. 📚 기타
* [자주 묻는 질문(FAQ)](Wiki_FAQ)
* [트러블슈팅(TroubleShooting)](Wiki_TroubleShooting)

### 5. 📖 사용하는 기술 스택 기본 개념 정리하기

#### 공통

Git, Github, Macbook terminal, ai coding tool (생략)

파이썬 패키지 관리 시스템 uv와 ruff 등 린터, 포맷터는 프로젝트 설정 방법 [개발 환경 설정](Wiki_Setup) 참조

#### 프론트엔드
* [HTML, CSS, JS, npm project, pnpm](Wiki_FE_BASIC)
* [React](Wiki_React)
* [Tailwindcss](Wiki_Tailwindcss)
* [Vite](Wiki_Vite)
* [Zustand](Wiki_Zustand)
* [Tanstack_Query](Wiki_Tanstack_Query)

#### 백엔드
* [HTTP, DB, API](Wiki_BE_BASIC)
* [OS, Network, DataStructure, Computer Architecture](Wiki_BE_BASIC_OS)
* [Nginx](Wiki_BE_Nginx)
* [Fastapi](Wiki_BE_Fastapi)
* [Postgresql](Wiki_BE_Postgresql)
* [Alembic](Wiki_BE_Alembic)
* [Prometheus, Grafana](Wiki_BE_Monitoring)
* [부하테스트 Locust](Wiki_BE_Locust)

#### 앱
* [Android_IOS](Wiki_Android_IOS)

#### 인프라와 CI/CD
* [Github Action](Wiki_githubaction)
* [AWS와 클라우드](Wiki_AWS)

#### 클라우드 네이티브
* [가상화, 컨테이너, Docker](Wiki_Docker)
* [쿠버네티스 k8s](Wiki_Kubernetes)

#### 모델 훈련
기본: python, numpy, pandas, Seaborn 등 기본 데이터분석 라이브러리 생략
* [Pytorch, HuggingFace](Wiki_Model_Training_Pytorch_HuggingFace)

#### 모델 배포 (GPU 서버 서빙 포함?)
* [HuggingFace InferenceClient, Endpoint, Langsmith 모니터링](Wiki_MODEL_Deploy_Huggingface)
* [LLM 서빙 추론 엔진](Wiki_MODEL_Inference_Engine)

#### RAG 및 agent 프레임워크
* [RAG 및 Langchain 등 구현 가이드](Wiki_RAG_Langchain)