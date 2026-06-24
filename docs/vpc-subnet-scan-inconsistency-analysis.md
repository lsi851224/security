# VPC Subnet 점검 결과 불일치 분석 (관측자 효과)

## 1. 현상

동일 계정(`REDACTED_ACCOUNT_ID`)을 인프라 변경 없이 연속 점검했을 때, `vpc_subnet_no_public_ip_by_default` 체크에서 위반 서브넷이 다르게 나옴.

| 점검 | jobId | 평가된 subnet (status) |
|------|-------|----------------------|
| 1차 (02:15) | 016591e8 | `03ca6f...`(PASS), **`0fe03e92ce2de183c`(FAIL)**, `4f7ff224`(FAIL) |
| 2차 (02:30) | 51d81cbc | `03ca6f...`(PASS), **`0e5524d72b202c18d`(FAIL)**, `4f7ff224`(FAIL) |

`0fe03e92ce2de183c`와 `0e5524d72b202c18d`가 서로 교체됨.

## 2. 검증 결과

- 두 CSV의 전체 통계는 **완전히 동일**: FAIL 502, MANUAL 4, PASS 1389
- 체크별 리소스 수도 차이 없음
- `vpc_subnet` 체크에서만 두 서브넷이 교체됨

## 3. 근본 원인: 관측자 효과 (Observer Effect)

`0fe03e92ce2de183c`, `0e5524d72b202c18d`는 **SCR 점검 Fargate Task가 실행되는 서브넷**입니다 (Lambda `networkConfiguration`에 두 개 모두 등록).

- SCR Task는 매 점검마다 두 서브넷 중 하나에 배치됨 (Fargate가 결정, 비결정적)
- `assignPublicIp: ENABLED` 설정으로 Task의 ENI에 public IP가 할당됨
- Prowler가 점검 중 **자기 자신이 실행 중인 서브넷**을 스캔하면서, public IP ENI가 붙은 서브넷을 위반(FAIL)으로 감지
- 1차는 `0fe03e`에 Task가 떠서 그 서브넷이 FAIL, 2차는 `0e5524`에 Task가 떠서 그쪽이 FAIL

즉, **점검 행위 자체가 인프라 상태를 일시적으로 변경**하여 결과에 영향을 주는 현상.

## 4. 영향

- 신뢰도 문제처럼 보이나, 실제 인프라 취약점이 변한 것은 아님
- 점검할 때마다 Task가 뜨는 서브넷이 FAIL로 잡혀 결과가 흔들림
- 예외처리 시에도 어느 서브넷이 FAIL로 잡힐지 예측 불가하여 개별 RESOURCE 예외가 빗나갈 수 있음

## 5. 해결 방안

### 방안 A: 점검 대상에서 SCR 인프라 제외 (권장)
- SCR Task가 뜨는 서브넷/ENI를 점검 결과에서 필터링
- parser 또는 보고서 단계에서 `subnet-REDACTED`, `subnet-REDACTED` 제외

### 방안 B: assignPublicIp DISABLED + NAT
- Task에 public IP를 할당하지 않고 NAT Gateway 경유로 통신
- 점검 대상 서브넷에 public IP ENI가 생기지 않음
- 운영 환경(`scr-fargate`)은 이미 DISABLED, 개발만 ENABLED

### 방안 C: 전용 서브넷 분리
- SCR Task 전용 서브넷을 별도로 만들고, 해당 서브넷은 점검 대상에서 제외

### 방안 D: 예외처리 (임시)
- 두 서브넷을 모두 `vpc_subnet_no_public_ip_by_default`의 RESOURCE 예외로 등록
- 어느 쪽이 FAIL로 잡혀도 예외 처리됨

## 6. 권장 조치

개발 환경: 방안 B (assignPublicIp DISABLED + NAT) 또는 방안 A
운영 환경: 이미 assignPublicIp DISABLED이므로 영향 적음 (단, NAT/VPC 엔드포인트 구성 확인 필요)
