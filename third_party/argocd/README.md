# ArgoCD 설치 파일 배치 가이드 (폐쇄망)

이 디렉터리는 폐쇄망 환경에서 ArgoCD 설치 매니페스트를 보관하기 위한 자리입니다.

## 사용 방법
1. 사내 표준 경로(예: 보안 검증된 아티팩트 저장소)에서 `install.yaml`을 받아옵니다.
2. 이 디렉터리에 `install.yaml` 파일을 둡니다.
3. 아래 명령으로 설치합니다.

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f third_party/argocd/install.yaml
```

> 참고: 이 저장소에는 외부 인터넷 의존 URL을 기본값으로 넣지 않습니다.
