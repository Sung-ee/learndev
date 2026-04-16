# SCP K8s Engine 노드 구성 가이드 (폐쇄망 기준)

초보 실습/운영 전환 모두 고려하면, 노드풀을 역할별로 분리하는 게 가장 안전합니다.

## 권장 노드풀 구성

### 1) system 노드풀
- 용도: CoreDNS, CNI, ingress controller, ArgoCD, 로깅/모니터링 에이전트
- 권장 시작: **2~3노드**
- 권장 스펙(예시): 2 vCPU / 4~8Gi 메모리
- 라벨 예시: `node-role.kubernetes.io/system=true`

### 2) app 노드풀
- 용도: 일반 업무 서비스(hello-api, echo-web 같은 워크로드)
- 권장 시작(학습): **2노드**
- 권장 시작(운영): **3노드 이상**(AZ 분산)
- 라벨 예시: `node-role.kubernetes.io/app=true`

### 3) batch 노드풀 (선택)
- 용도: Job/CronJob, CI 실행성 워크로드
- 권장 시작: 1~2노드
- 라벨 예시: `node-role.kubernetes.io/batch=true`

---

## 폐쇄망에서 특히 중요한 체크포인트

1. **이미지 Pull 경로**
   - 모든 노드가 내부 레지스트리에 라우팅 가능해야 함
2. **내부 DNS/사설 인증서**
   - 노드에서 내부 Git/레지스트리 TLS 신뢰 설정 필요
3. **시간 동기화(NTP)**
   - 인증서/토큰 이슈 방지를 위해 필수
4. **노드 업데이트 정책**
   - 한 번에 전체 노드 교체 금지(롤링)

---

## 라벨/테인트 운영 예시

```bash
# 라벨
kubectl label nodes <node-a> node-role.kubernetes.io/app=true
kubectl label nodes <node-b> node-role.kubernetes.io/system=true

# 테인트(예: system 전용)
kubectl taint nodes <node-b> dedicated=system:NoSchedule
```

- 앱 파드는 `nodeSelector`/`affinity`로 app 노드 우선 배치
- 시스템 파드는 `tolerations`로 system 노드 배치

---

## 이 저장소 매니페스트와 연결 포인트

- `k8s/hello-api.yaml`, `k8s/echo-web.yaml`에
  - app 노드 선호 `nodeAffinity`
  - 노드/존 분산을 위한 `podAntiAffinity`, `topologySpreadConstraints`
  이 들어가 있어, 노드 구성 학습에 바로 사용할 수 있습니다.
