# SCR 2단계(Tier) Task 실행 — 저사양 우선 + 고사양 자동 재시도

> 동시 실행 병목(운영 vCPU 쿼터 30 → 4vCPU 기준 7개) 완화를 위해,
> 점검을 **저사양(2vCPU) Task로 먼저 실행**하고 **실패/보고서 미생성 시 고사양(4vCPU)으로 자동 재시도**하는 구성.
> 작성일: 2026-06-22 / 기준: 개발(REDACTED_ACCOUNT_ID)·운영(REDACTED_ACCOUNT_ID) **모두 적용·검증 완료**

---

## 1. 배경

| 환경 | Fargate On-Demand vCPU 쿼터 | 4vCPU 기준 동시 실행 | 2vCPU 기준 동시 실행 |
|---|---|---|---|
| 운영 `REDACTED_ACCOUNT_ID` | **30** | 7개 (병목) | **15개** |
| 개발 `REDACTED_ACCOUNT_ID` | 4000 | (소프트캡 `MAX_VCPU`로 제한) | 〃 |

- 운영은 vCPU 쿼터 30이 실제 병목. 저사양(2vCPU)로 실행하면 동시 실행이 7 → 15로 **2배**.
- 메모리는 저/고사양 모두 16GB 유지 → OOM 위험 동일, vCPU 비용만 절감.
- 대부분의 계정은 2vCPU로 정상 완료. 드물게 실패하는 무거운/느린 계정만 4vCPU로 재시도.

---

## 2. 구성 요소

| 구성 | 개발 | 운영(반영 시) |
|---|---|---|
| 저사양 Task 정의 | `dev-scr-fargate-task-low` (2vCPU/16GB) | `scr-fargate-task-low` |
| 고사양 Task 정의(기존) | `dev-scr-fargate-task` (4vCPU/16GB) | `scr-fargate-task` |
| Poller(개편) | `dev-scr-queue-poller` | `scr-queue-poller` |
| 재시도 디스패처(신규) | `dev-scr-scan-retry-dispatcher` | `scr-scan-retry-dispatcher` |
| EventBridge 규칙(신규) | `dev-scr-task-stopped` | `scr-task-stopped` |
| Lambda 실행 역할 | `dev-scr-ecs-lambda-role` (재사용) | 운영 동등 역할 |

---

## 3. 동작 흐름

```
[enqueue] start-fargate / scheduled-scan / request 승인 → SQS (tier 미지정 → 기본 low)
   │
   ▼
[Poller] vCPU 예산(MAX_VCPU=30) 내에서 큐 비움
   - tier=low  → dev-scr-fargate-task-low  (2vCPU 소비)
   - tier=high → dev-scr-fargate-task       (4vCPU 소비)
   - 시작 시 status.json(tier 포함) + scan_request.json(원본요청) 기록
   │
   ▼
[Fargate Task] 점검 수행 → 성공 시 status=COMPLETED
   │ (실패/OOM/보고서 미생성 → COMPLETED 미기록 후 STOPPED)
   ▼
[EventBridge] ECS Task State Change (lastStatus=STOPPED, dev 클러스터)
   │
   ▼
[재시도 디스패처]
   - taskDefinitionArn으로 tier 판별 (status.json은 entrypoint가 덮어써 신뢰 불가)
   - status=COMPLETED/Terminated/QUEUED → 무시
   - tier=low  & 미완료 → scan_request.json 읽어 tier=high로 SQS 재투입 + status=QUEUED + Poller 즉시 호출
   - tier=high & 미완료 → 최종 FAILED 확정 (재시도 종료, 무한루프 없음)
```

핵심 설계
- **tier 판별은 정지한 Task의 `taskDefinitionArn`** 으로 함 (entrypoint가 status.json의 tier를 덮어쓰므로 거기 의존 안 함).
- **재시도는 low→high 1회만**. high 실패는 최종 FAILED.
- OOM 강제 종료(컨테이너 kill)도 status가 COMPLETED가 아니므로 동일하게 재시도됨.
- 중복 STOPPED 이벤트 방어: 재투입 직후 status=QUEUED로 바꾸고, QUEUED면 디스패처가 무시.

---

## 4. Poller 동시성 회계 (vCPU 기반)

- 기존: Task **개수** 캡(`MAX_CONCURRENT_TASKS=7`).
- 변경: **vCPU 예산**(`MAX_VCPU=30`). 실행 중 SCR Task들의 `cpu` 합으로 사용량 계산 → 여유 vCPU만큼만 신규 실행.
  - low(2vCPU) 위주면 최대 15개, high(4vCPU)면 최대 7개, 혼합도 vCPU 합 ≤ 30 보장.
- `ENABLE_TIERED=false`면 기존(단일 Task 정의 + 개수 캡) 동작으로 즉시 롤백.

### Poller 환경변수 (개발)
```
ENABLE_TIERED=true
MAX_VCPU=30
TASK_DEFINITION_LOW=dev-scr-fargate-task-low
TASK_DEFINITION_HIGH=dev-scr-fargate-task
TASK_VCPU_LOW=2
TASK_VCPU_HIGH=4
# (레거시 호환) MAX_CONCURRENT_TASKS=7, TASK_DEFINITION=dev-scr-fargate-task, TASK_VCPU=4
```

---

## 5. 검증 결과 (개발, 2026-06-22)

더미 계정(`REDACTED_ACCOUNT_ID`, Role 없음)으로 전체 루프 검증:
1. Poller가 `dev-scr-fargate-task-low`(cpu=2048)로 실행 ✓
2. 인증 실패로 종료 → STOPPED 이벤트 → 디스패처가 tier=high로 재투입 ✓
3. Poller가 `dev-scr-fargate-task`(4vCPU)로 재실행 (status tier=high, "4vCPU") ✓
4. 고사양도 실패 → 최종 FAILED, 추가 재시도 없음 ✓

---

## 6. 운영 반영 결과 (2026-06-22 완료)

1. [x] 저사양 Task 정의 `scr-fargate-task-low:1` 등록 (2vCPU/16GB, `scr-fargate-task` 복제)
2. [x] `scr-queue-poller` 코드 배포 + tier 환경변수 추가 (timeout 120s)
   - `ENABLE_TIERED=true`, `MAX_VCPU=30`, `TASK_DEFINITION_LOW=scr-fargate-task-low`, `TASK_DEFINITION_HIGH=scr-fargate-task`, `TASK_VCPU_LOW=2`, `TASK_VCPU_HIGH=4`
3. [x] `scr-scan-retry-dispatcher` Lambda 생성 (역할 `scr-ecs-lambda-role` 재사용)
4. [x] EventBridge 규칙 `scr-task-stopped` 생성 + 디스패처 타깃 + invoke 권한
5. [x] 권한 확인: `ecs:*`(와일드카드), `iam:PassRole`(`ProwlerOnDemandEC2Policy`에서 `*`), S3(`ProwlerS3AccessPolicy`), SQS(`scr-sqs-access`). 신규 인라인 `scr-retry-invoke-poller`(lambda invoke) 추가
6. [x] 더미 계정 재시도 루프 검증: 2vCPU 기동 → 실패 → 4vCPU 재투입 → 최종 FAILED 확인 후 정리

> **운영/개발 환경 차이**: 운영 Poller의 `run_task` 오버라이드는 9개 변수만 전달하고
> `SASYSTEM_ROLE_ARN`/`PAYER_ROLE_ARN`/`REPORT_LAMBDA`/`DDB_TABLE`는 Task 정의에 내장.
> (개발은 오버라이드로 전달). 따라서 Poller 소스가 환경별로 분리됨:
> 운영 `lambda-functions/scr-queue-poller/`, 개발 `dev-deploy/lambda-functions/dev-scr-queue-poller/`.

> 롤백: Poller `ENABLE_TIERED=false`로 즉시 기존 동작 복귀. EventBridge 규칙 비활성화 시 자동 재시도만 중단(점검 자체는 영향 없음).

---

## 7. 관련 문서
- `docs/sqs-queue-architecture-plan.md` — SQS 큐 기반 동시성 제어(본 구성의 토대)
- `docs/billing-portal-integration.md` — 계약 기반 대량 스케줄 등록(본 구성으로 동시성 흡수)
