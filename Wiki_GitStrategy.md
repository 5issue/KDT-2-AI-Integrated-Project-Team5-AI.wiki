# GitHub Flow 브랜치 전략

## 1. 기본 개념
- **main 브랜치**  
  - 항상 배포 가능한 상태 유지  
  - 모든 변경 사항은 Pull Request(PR)를 통해 main에 병합  

- **feature 브랜치**  
  - 새로운 기능이나 버그 수정을 위한 작업 브랜치  
  - 네이밍 규칙: `feature/기능명`  
  - 작업 완료 후 main 브랜치로 Pull Request
  - 깃허브 브랜치 보호규칙으로 머지 이후 자동 삭제 설정

---

## 2. 브랜치 운영 규칙
- 모든 변경 사항은 **Pull Request(PR)** 를 통해 main에 병합  
- 최소 1~2명 이상의 리뷰어 승인 필요  
- CI/CD 파이프라인은 main 브랜치 기준으로 동작  

---

## 3. 워크플로우
1. **브랜치 생성**  
   - `main` → `feature/기능명` 브랜치 생성  

2. **개발 진행**  
   - 기능 개발 및 커밋  
   - 커밋 메시지 규칙:
     - `feat: 새로운 기능 추가`
     - `fix: 버그 수정`
     - `docs: 문서 수정`
     - `refactor: 코드 리팩토링`
     - `test: 테스트 코드 추가`
     - `chore: 기타 작업`

3. **Pull Request 생성**  
   - 작업 완료 후 `main` 브랜치로 PR 생성  
   - 코드 리뷰 및 테스트 진행  

4. **병합 및 배포**  
   - 리뷰 승인 후 main에 병합  
   - main 브랜치에서 자동 배포 진행 세팅 vs deploy 메인 변경점 수동 배포 CI/CD 실행  

---

## 4. 브랜치 전략 다이어그램

https://devocean.sk.com/blog/techBoardDetail.do?ID=165571&boardType=techBlog

## 5. 참고
- 브랜치 네이밍은 **소문자/하이픈(-) 또는 슬래시(/)** 사용 권장  
- main 브랜치는 항상 **배포 가능한 상태** 유지  
- 단순하고 빠른 배포 사이클을 위해 GitHub Flow를 적용
