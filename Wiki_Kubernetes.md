# Kubernetes 기초

> 인프라 배포 투입 전 필수 개념 정리. 컨테이너 오케스트레이션의 핵심 구성 요소와 실무 명령어 위주로 설명한다.

---

## 1. Kubernetes란?

**컨테이너(Docker)를 여러 서버에 걸쳐 자동으로 배포·확장·복구**하는 오케스트레이션 플랫폼.

```
Docker만 사용 시:
  서버 1: docker run app:v1  ← 수동 관리
  서버 2: docker run app:v1  ← 컨테이너 죽으면 수동 재시작
  서버 3: docker run app:v1  ← 배포 시 하나씩 수동 교체

Kubernetes 사용 시:
  kubectl apply -f deployment.yaml
  → 자동으로 3대 서버에 배포
  → 컨테이너 죽으면 자동 재시작
  → 롤링 업데이트 자동 처리
  → CPU 부하 시 자동 스케일 아웃
```

---

## 2. 클러스터 구조

```
┌─────────────────────────────────────────────────┐
│                  Kubernetes Cluster              │
│                                                 │
│  ┌─────────────┐     ┌──────────────────────┐  │
│  │ Control     │     │   Worker Node 1       │  │
│  │ Plane       │     │  ┌─────┐ ┌─────┐     │  │
│  │ (Master)    │────▶│  │ Pod │ │ Pod │     │  │
│  │             │     │  └─────┘ └─────┘     │  │
│  │ - API Server│     └──────────────────────┘  │
│  │ - Scheduler │     ┌──────────────────────┐  │
│  │ - etcd      │     │   Worker Node 2       │  │
│  └─────────────┘     │  ┌─────┐ ┌─────┐     │  │
│                      │  │ Pod │ │ Pod │     │  │
│                      │  └─────┘ └─────┘     │  │
│                      └──────────────────────┘  │
└─────────────────────────────────────────────────┘
```

| 구성 요소 | 역할 |
|---------|------|
| **Control Plane** | 클러스터 전체를 관리하는 두뇌. 직접 컨테이너 실행 안 함 |
| **Worker Node** | 실제 컨테이너(Pod)가 실행되는 서버 |
| **API Server** | 모든 kubectl 명령이 전달되는 진입점 |
| **etcd** | 클러스터 상태를 저장하는 분산 key-value 저장소 |
| **Scheduler** | Pod를 어떤 Node에 배치할지 결정 |

---

## 3. 핵심 오브젝트

### 3.1 Pod

**컨테이너를 실행하는 최소 단위**. 1개 이상의 컨테이너를 포함한다.

```yaml
# pod.yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-app-pod
  labels:
    app: my-app        # 이 Pod를 식별하는 레이블 (Service 연결에 사용)
spec:
  containers:
    - name: my-app
      image: my-org/my-app:v1.0    # Docker 이미지
      ports:
        - containerPort: 8000       # 컨테이너가 수신할 포트
      env:
        - name: APP_ENV
          value: "production"
      resources:
        requests:                   # 최소 보장 자원
          cpu: "250m"               # 0.25 CPU core
          memory: "256Mi"
        limits:                     # 최대 사용 자원
          cpu: "500m"
          memory: "512Mi"
```

```bash
kubectl apply -f pod.yaml       # Pod 생성
kubectl get pods                 # Pod 목록 확인
kubectl describe pod my-app-pod  # Pod 상세 정보
kubectl logs my-app-pod          # 컨테이너 로그 확인
kubectl delete pod my-app-pod    # Pod 삭제
```

> **💡 팁**: Pod는 단독으로 사용하지 않는다. Pod가 죽으면 재시작되지 않으므로 실무에서는 반드시 Deployment로 관리한다.

### 3.2 Deployment

**Pod의 복제본 수와 업데이트 방식을 관리**하는 오브젝트. 실무에서 가장 많이 사용한다.

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app-deployment
spec:
  replicas: 3                    # Pod 복제본 수 (항상 3개 유지)
  selector:
    matchLabels:
      app: my-app                # 이 Deployment가 관리할 Pod 레이블
  template:                      # Pod 템플릿 (Pod spec과 동일)
    metadata:
      labels:
        app: my-app
    spec:
      containers:
        - name: my-app
          image: my-org/my-app:v1.0
          ports:
            - containerPort: 8000
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
          # 헬스 체크: 컨테이너 정상 여부 확인
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10   # 기동 후 10초 뒤부터 확인
            periodSeconds: 10          # 10초마다 확인
          readinessProbe:             # 트래픽 수신 준비 여부
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 5
  strategy:
    type: RollingUpdate              # 롤링 업데이트 방식
    rollingUpdate:
      maxUnavailable: 1              # 업데이트 중 최대 중단 Pod 수
      maxSurge: 1                    # 업데이트 중 최대 초과 Pod 수
```

```bash
kubectl apply -f deployment.yaml               # Deployment 생성/업데이트
kubectl get deployments                         # Deployment 목록
kubectl get pods                                # 생성된 Pod 3개 확인
kubectl rollout status deployment/my-app-deployment  # 배포 진행 상태
kubectl rollout history deployment/my-app-deployment # 배포 이력
kubectl rollout undo deployment/my-app-deployment    # 이전 버전으로 롤백
```

### 3.3 Service

**Pod에 안정적인 네트워크 접근점**을 제공하는 오브젝트. Pod IP는 재시작마다 바뀌므로 Service로 고정 접근점을 만든다.

```yaml
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: my-app-service
spec:
  selector:
    app: my-app          # 이 레이블을 가진 Pod에 트래픽 분산
  ports:
    - protocol: TCP
      port: 80           # Service가 수신하는 포트
      targetPort: 8000   # Pod의 실제 포트
  type: ClusterIP        # 클러스터 내부에서만 접근 가능 (기본값)
```

**Service 타입 비교**

| 타입 | 접근 범위 | 주 용도 |
|------|---------|--------|
| `ClusterIP` | 클러스터 내부 전용 | 내부 마이크로서비스 간 통신 |
| `NodePort` | 노드 IP + 포트로 외부 접근 | 개발/테스트 환경 외부 노출 |
| `LoadBalancer` | 클라우드 LB를 통한 외부 접근 | 프로덕션 외부 노출 |

```yaml
# LoadBalancer 타입 (클라우드 환경)
spec:
  type: LoadBalancer
  ports:
    - port: 80
      targetPort: 8000
```

### 3.4 ConfigMap & Secret

**환경변수·설정값을 코드와 분리**하여 관리하는 오브젝트.

```yaml
# configmap.yaml — 일반 설정값
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-app-config
data:
  APP_ENV: "production"
  LOG_LEVEL: "INFO"
  MAX_WORKERS: "4"
```

```yaml
# secret.yaml — 민감 정보 (Base64 인코딩)
apiVersion: v1
kind: Secret
metadata:
  name: my-app-secret
type: Opaque
data:
  # echo -n "mypassword" | base64
  DB_PASSWORD: bXlwYXNzd29yZA==
  API_KEY: c2VjcmV0a2V5MTIz
```

```yaml
# Deployment에서 ConfigMap & Secret 참조
spec:
  containers:
    - name: my-app
      image: my-org/my-app:v1.0
      envFrom:
        - configMapRef:
            name: my-app-config     # ConfigMap 전체를 환경변수로 주입
        - secretRef:
            name: my-app-secret     # Secret 전체를 환경변수로 주입
```

```bash
# Secret 생성 (명령어로 직접 생성, Base64 자동 처리)
kubectl create secret generic my-app-secret \
  --from-literal=DB_PASSWORD=mypassword \
  --from-literal=API_KEY=secretkey123
```

> **💡 팁**: Secret의 값은 Base64 인코딩일 뿐 암호화가 아니다. 실무에서는 AWS Secrets Manager, Vault 등 외부 시크릿 관리 도구와 연동한다.

---

## 4. Ingress (외부 트래픽 라우팅)

**도메인·경로 기반으로 여러 Service에 트래픽을 분배**하는 L7 라우터.

```
외부 요청
  ↓
Ingress (nginx)
  ├── /api/*      → api-service:80
  ├── /admin/*    → admin-service:80
  └── /*          → frontend-service:80
```

```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: my-app-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  ingressClassName: nginx
  rules:
    - host: api.myservice.com           # 도메인 기반 라우팅
      http:
        paths:
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: api-service
                port:
                  number: 80
          - path: /
            pathType: Prefix
            backend:
              service:
                name: frontend-service
                port:
                  number: 80
  tls:
    - hosts:
        - api.myservice.com
      secretName: tls-secret            # SSL 인증서 Secret
```

---

## 5. HPA (Horizontal Pod Autoscaler)

**CPU·메모리 사용률에 따라 Pod 수를 자동으로 조절**하는 오브젝트.

```yaml
# hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: my-app-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: my-app-deployment      # 대상 Deployment
  minReplicas: 2                 # 최소 Pod 수
  maxReplicas: 10                # 최대 Pod 수
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70  # CPU 70% 초과 시 스케일 아웃
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80  # 메모리 80% 초과 시 스케일 아웃
```

```bash
kubectl apply -f hpa.yaml
kubectl get hpa                  # HPA 상태 확인
# NAME          REFERENCE                TARGETS   MINPODS  MAXPODS  REPLICAS
# my-app-hpa    Deployment/my-app        45%/70%   2        10       3
```

> **💡 팁**: HPA가 동작하려면 Deployment의 `resources.requests`가 반드시 설정되어 있어야 한다. requests 없이는 CPU 사용률 계산이 불가능하다.

---

## 6. 핵심 kubectl 명령어

### 6.1 조회

```bash
# 오브젝트 목록 조회
kubectl get pods                          # Pod 목록
kubectl get pods -o wide                  # Node 정보 포함
kubectl get pods -n kube-system           # 특정 네임스페이스
kubectl get all                           # 모든 오브젝트
kubectl get deployments,services,ingress  # 여러 오브젝트 한번에

# 상세 정보 (이벤트·오류 확인에 필수)
kubectl describe pod <pod-name>
kubectl describe deployment my-app-deployment
```

### 6.2 로그 및 디버깅

```bash
# 로그 확인
kubectl logs <pod-name>                  # 현재 로그
kubectl logs <pod-name> -f               # 실시간 로그 스트리밍
kubectl logs <pod-name> --previous       # 이전 컨테이너 로그 (재시작 후)
kubectl logs <pod-name> -c <container>   # 멀티 컨테이너 Pod에서 특정 컨테이너

# Pod 내부 접속 (디버깅용)
kubectl exec -it <pod-name> -- /bin/bash
kubectl exec -it <pod-name> -- /bin/sh   # bash 없을 때

# 포트 포워딩 (로컬에서 Pod 직접 접근)
kubectl port-forward pod/<pod-name> 8080:8000
kubectl port-forward service/my-app-service 8080:80
```

### 6.3 배포 관련

```bash
# 이미지 버전 업데이트 (롤링 업데이트 자동 실행)
kubectl set image deployment/my-app-deployment \
  my-app=my-org/my-app:v2.0

# 배포 상태 확인
kubectl rollout status deployment/my-app-deployment

# 롤백
kubectl rollout undo deployment/my-app-deployment           # 직전 버전
kubectl rollout undo deployment/my-app-deployment --to-revision=2  # 특정 버전

# Pod 수 수동 조절
kubectl scale deployment my-app-deployment --replicas=5
```

### 6.4 리소스 삭제

```bash
kubectl delete pod <pod-name>
kubectl delete -f deployment.yaml         # YAML로 생성한 오브젝트 삭제
kubectl delete deployment my-app-deployment
kubectl delete all -l app=my-app          # 레이블로 일괄 삭제
```

---

## 7. Namespace (네임스페이스)

**클러스터 내 논리적 격리 단위**. 환경(dev/staging/prod)별로 분리하는 데 사용한다.

```bash
# 네임스페이스 생성
kubectl create namespace production
kubectl create namespace staging

# 특정 네임스페이스에 배포
kubectl apply -f deployment.yaml -n production

# 기본 네임스페이스 변경 (매번 -n 옵션 생략 가능)
kubectl config set-context --current --namespace=production

# 네임스페이스 목록
kubectl get namespaces
```

```yaml
# YAML에 네임스페이스 명시
metadata:
  name: my-app-deployment
  namespace: production       # 네임스페이스 지정
```

---

## 참고: 트러블슈팅 체크리스트

```
Pod가 Running이 안 될 때

1. kubectl get pods 로 상태 확인
   - Pending   → Node 자원 부족 또는 스케줄링 실패
   - CrashLoopBackOff → 컨테이너가 반복 종료 (로그 확인)
   - ImagePullBackOff → 이미지 Pull 실패 (이미지명·인증 확인)
   - OOMKilled  → 메모리 한도 초과 → limits.memory 증가

2. kubectl describe pod <name> → Events 섹션 확인
3. kubectl logs <name> --previous → 직전 실행 로그 확인

Service 연결 안 될 때
4. selector 레이블이 Pod 레이블과 일치하는가?
5. targetPort가 컨테이너의 containerPort와 일치하는가?
6. kubectl exec로 Pod 접속 후 curl localhost:8000 직접 확인
```

## 참고: 주요 오브젝트 요약

| 오브젝트 | 역할 | 실무 사용 빈도 |
|---------|------|-------------|
| **Pod** | 컨테이너 실행 단위 | 직접 사용 안 함 (Deployment 사용) |
| **Deployment** | Pod 복제·업데이트 관리 | ★★★★★ |
| **Service** | Pod 네트워크 접근점 | ★★★★★ |
| **Ingress** | 외부 트래픽 L7 라우팅 | ★★★★☆ |
| **ConfigMap** | 일반 설정값 분리 | ★★★★☆ |
| **Secret** | 민감 정보 분리 | ★★★★☆ |
| **HPA** | Pod 자동 스케일 | ★★★☆☆ |
| **Namespace** | 환경별 논리 격리 | ★★★☆☆ |
