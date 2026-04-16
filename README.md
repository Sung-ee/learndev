# Kubernetes 연습용 미니 앱 세트 (SCP K8s Engine + DevOps + ArgoCD, 폐쇄망 대응)

좋은 지적입니다. 이 저장소는 **외부 인터넷이 안 되는 폐쇄망** 기준으로 다시 정리했습니다.

핵심 원칙:
- 클러스터에서 쓰는 모든 이미지는 **사내/폐쇄망 레지스트리**에서만 Pull
- ArgoCD 설치 매니페스트도 **사내 Git 또는 파일 서버**에서만 공급
- GitOps 대상 Git 저장소 역시 **내부 Git 서버** 사용

---

## 0) 노드(Worker) 구성부터 먼저

노드 구성 설명이 빠져 있었는데, 실습/운영에서 가장 중요한 부분입니다.

권장 시작 구조(폐쇄망 기준):
- `system` 노드풀: 2~3대 (CNI, CoreDNS, ingress, ArgoCD)
- `app` 노드풀: 2대(학습) / 3대+(운영)
- `batch` 노드풀: 1~2대(선택)

상세 가이드는 아래 문서에 정리했습니다.
- `docs/node-architecture.md`

---

## 1) 앱 구성

### hello-api
- Flask 기반 API
- 엔드포인트
  - `/` : 기본 메시지
  - `/healthz` : 헬스체크
  - `/env` : ConfigMap 값 확인

### echo-web
- Nginx 기반 정적 페이지
- 클러스터 내부 API 주소 예시 표시

---

## 2) 디렉터리 구조

```text
apps/
  hello-api/
  echo-web/
docs/
  node-architecture.md
k8s/
  namespace.yaml
  configmap.yaml
  hello-api.yaml
  echo-web.yaml
  ingress.yaml
  job.yaml
  kustomization.yaml
  overlays/
    dev/
    prod/
gitops/
  argocd/
    project.yaml
    application-dev.yaml
    application-prod.yaml
    kustomization.yaml
third_party/
  argocd/
    README.md  # 폐쇄망용 설치 파일 위치 안내
```

---

## 3) 폐쇄망 사전 준비 (중요)

### 3-1. 내부 레지스트리 준비
아래 이미지는 반드시 내부 레지스트리에 미리 적재하세요.

- `INTERNAL_REGISTRY/hello-api:dev` / `:prod`
- `INTERNAL_REGISTRY/echo-web:dev` / `:prod`
- `INTERNAL_REGISTRY/curl:8.8.0` (Job용)
- ArgoCD 설치에 필요한 컨테이너 이미지들(사내 표준 버전)

### 3-2. 내부 Git 저장소 준비
ArgoCD가 접근 가능한 내부 Git 주소를 사용합니다.

예시:
- `https://git.intra.example/devops/learndev.git`

---

## 4) SCP K8s Engine 배포 (수동 kubectl)

### 4-1. 이미지 빌드 & 내부 레지스트리 푸시

```bash
# hello-api
cd apps/hello-api
docker build -t INTERNAL_REGISTRY/hello-api:dev .
docker push INTERNAL_REGISTRY/hello-api:dev

# echo-web
cd ../echo-web
docker build -t INTERNAL_REGISTRY/echo-web:dev .
docker push INTERNAL_REGISTRY/echo-web:dev
```

### 4-2. Kustomize로 배포

```bash
kubectl apply -k k8s/overlays/dev
```

### 4-3. 점검

```bash
kubectl get all -n k8s-lab
kubectl get ingress -n k8s-lab
kubectl logs deploy/hello-api -n k8s-lab
```

---

## 5) SCP DevOps Service 연계 포인트 (폐쇄망)

권장 구성:
1. **CI 파이프라인 (DevOps Service)**
   - 내부 Git push 트리거
   - 이미지 빌드
   - 내부 레지스트리 푸시
   - (선택) overlay의 태그를 커밋 SHA로 업데이트 후 내부 Git에 반영

2. **CD (ArgoCD)**
   - ArgoCD가 내부 Git 변경을 감지
   - dev 환경 auto-sync
   - prod 환경 수동 승인(sync)

---

## 6) ArgoCD 적용 방법 (폐쇄망)

### 6-1. 설치 파일 준비
외부 URL 설치 금지. 다음 경로에 사내 표준 설치 파일을 준비하세요.

- `third_party/argocd/install.yaml`

(`third_party/argocd/README.md` 참고)

### 6-2. ArgoCD 설치

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f third_party/argocd/install.yaml
```

### 6-3. 프로젝트/앱 등록

```bash
kubectl apply -f gitops/argocd/
```

적용 전 아래 값 교체:
- `gitops/argocd/application-dev.yaml`의 `repoURL`
- `gitops/argocd/application-prod.yaml`의 `repoURL`

---

## 7) 학습 루트 추천

1. `docs/node-architecture.md`로 노드풀/라벨 전략부터 이해
2. 수동 `kubectl apply -k`로 배포 흐름 이해
3. `overlays/dev`, `overlays/prod` 차이 확인
4. ArgoCD로 GitOps 운영 전환
5. 이후 HPA/Secret/Helm 확장

---

## 8) 빠른 실습 명령어

```bash
# dev 배포
kubectl apply -k k8s/overlays/dev

# Job 결과 확인
kubectl get jobs -n k8s-lab
kubectl logs job/api-smoke-test -n k8s-lab

# ArgoCD 상태 확인
kubectl get applications -n argocd
```
