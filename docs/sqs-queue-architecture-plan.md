# SCR Fargate Task 큐 기반 동시 실행 제어 설계안

## 1. 문제 정의

### 현상
- 운영/개발 환경 모두 Fargate Task 동시 실행이 **7개로 제한**됨
- 8번째 스캔 요청 시 `run_task` API 호출 실패

### 원인
| 환경 | Task vCPU | Fargate On-Demand vCPU 쿼터 | 최대 동시 실행 |
|------|-----------|---------------------------|--------------|
| 운영 (`REDACTED_ACCOUNT_ID`) | 4 vCPU | 30 vCPU | 30 ÷ 4 = **7개** |
| 개발 (`REDACTED_ACCOUNT_ID`) | 4 vCPU | 30 vCPU (추정) | 30 ÷ 4 = **7개** |

> Task Definition: 4 vCPU / 16GB Memory (개발), 4 vCPU / 4GB Memory (운영)

---

## 2. 현재 아키텍처

```
┌──────────┐    API Gateway    ┌─────────────────────────────────┐
│  사용자   │ ──────────────→  │ scr-ondemand-start-fargate      │
│ (React)  │                   │ (Lambda)                         │
└──────────┘                   │                                  │
                               │  1. 입력 검증                     │
┌──────────┐  EventBridge      │  2. ecs:RunTask 즉시 호출         │
│ Scheduler│ ──────────────→   │  3. S3 + DynamoDB 초기 상태 저장   │
└──────────┘                   └──────────────┬──────────────────┘
                                              │
                               ┌──────────────▼──────────────────┐
                               │ ECS Fargate Task                 │
                               │ (scr-fargate-task)               │
                               │                                  │
                               │  - Prowler 실행 (~8분)            │
                               │  - S3 결과 업로드                  │
                               │  - CSV 파싱 + Summary 생성        │
                               │  - Report Generator Lambda 호출   │
                               └──────────────────────────────────┘
```

### 문제점
1. **동시 실행 제한 미확인**: `run_task` 호출 전 현재 실행 중인 Task 수를 확인하지 않음
2. **실패 시 사용자 경험 불량**: vCPU 쿼터 초과 시 500 에러 반환 (재시도 없음)
3. **스케줄 스캔과 수동 스캔 경쟁**: 우선순위 구분 없이 먼저 온 요청이 리소스 선점
4. **확장성 부재**: 쿼터 증가 외 대안 없음

---

## 3. 제안 아키텍처: SQS 큐 기반 동시 실행 제어

```
┌──────────┐    API Gateway    ┌─────────────────────────────────┐
│  사용자   │ ──────────────→  │ scr-ondemand-start-fargate      │
│ (React)  │                   │ (Lambda) [수정]                  │
└──────────┘                   │                                  │
                               │  1. 입력 검증                     │
┌──────────┐  EventBridge      │  2. SQS에 메시지 발행             │
│ Scheduler│ ──────────────→   │  3. S3 + DynamoDB "QUEUED" 저장   │
└──────────┘                   └──────────────┬──────────────────┘
                                              │
                               ┌──────────────▼──────────────────┐
                               │ SQS Queue                        │
                               │ (scr-scan-queue)                 │
                               │                                  │
                               │  - Standard Queue                │
                               │  - Visibility Timeout: 900s      │
                               │  - Message Retention: 24h        │
                               │  - DLQ 연결                      │
                               └──────────────┬──────────────────┘
                                              │
                      ┌───────────────────────▼───────────────────────┐
                      │ scr-queue-poller (Lambda) [신규]               │
                      │                                               │
                      │  Trigger: EventBridge 1분 주기                 │
                      │                                               │
                      │  1. ecs:ListTasks → 현재 RUNNING Task 수 확인   │
                      │  2. 여유 슬롯 계산: MAX_TASKS - running_count   │
                      │  3. 여유분만큼 SQS에서 메시지 수신               │
                      │  4. 각 메시지마다 ecs:RunTask 호출              │
                      │  5. 성공 시 메시지 삭제, 실패 시 큐에 복귀        │
                      └───────────────────────┬───────────────────────┘
                                              │
                               ┌──────────────▼──────────────────┐
                               │ ECS Fargate Task                 │
                               │ (기존과 동일)                     │
                               └──────────────────────────────────┘
```

---

## 4. 상세 설계

### 4.1 SQS Queue 설정

| 설정 항목 | 값 | 이유 |
|-----------|-----|------|
| Queue Type | Standard | 순서 보장 불필요, 높은 처리량 |
| Visibility Timeout | 900초 (15분) | Poller가 run_task 성공 후 삭제할 때까지 재처리 방지 |
| Message Retention | 24시간 | 장시간 대기 허용 |
| Receive Wait Time | 0초 | Poller가 직접 호출하므로 Long Polling 불필요 |
| Max Receive Count | 3 | 3회 실패 시 DLQ로 이동 |
| DLQ Retention | 14일 | 디버깅 용도 |

### 4.2 SQS 메시지 형식

```json
{
  "jobId": "20260609-username-REDACTED_ACCOUNT_ID-a1b2c3d4",
  "accountId": "REDACTED_ACCOUNT_ID",
  "customerName": "고객사A",
  "isExternal": false,
  "framework": "kisa_isms_p_2023_korean_aws_custom",
  "outputFormat": "html json-ocsf",
  "roleName": "SaltwareCrossAccount",
  "externalId": "REDACTED_EXTERNAL_ID",
  "username": "username",
  "totalChecks": 537,
  "priority": "ONDEMAND",
  "enqueuedAt": "2026-06-09T10:00:00Z"
}
```

### 4.3 Poller Lambda 핵심 로직

```python
MAX_CONCURRENT_TASKS = 7  # 환경변수로 관리 (vCPU_quota / task_vCPU)

def lambda_handler(event, context):
    ecs = boto3.client('ecs')
    sqs = boto3.client('sqs')
    
    # 1. 현재 실행 중인 Task 수 확인
    running = ecs.list_tasks(
        cluster=CLUSTER_NAME,
        desiredStatus='RUNNING'
    )
    pending = ecs.list_tasks(
        cluster=CLUSTER_NAME,
        desiredStatus='PENDING'  # PENDING 상태도 vCPU 소비
    )
    current_count = len(running['taskArns']) + len(pending['taskArns'])
    
    # 2. 가용 슬롯 계산
    available_slots = MAX_CONCURRENT_TASKS - current_count
    if available_slots <= 0:
        return {"message": "No available slots", "running": current_count}
    
    # 3. SQS에서 가용 슬롯 수만큼 메시지 수신
    messages = sqs.receive_message(
        QueueUrl=QUEUE_URL,
        MaxNumberOfMessages=min(available_slots, 10),  # SQS 최대 10개
        VisibilityTimeout=900
    )
    
    # 4. 각 메시지에 대해 run_task 실행
    for msg in messages.get('Messages', []):
        body = json.loads(msg['Body'])
        try:
            run_fargate_task(ecs, body)
            update_status(body['jobId'], 'STARTING')
            sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg['ReceiptHandle'])
        except Exception as e:
            # 실패 시 메시지 큐에 복귀 (Visibility Timeout 후 재처리)
            print(f"Failed to start task: {e}")
```

### 4.4 기존 Lambda 수정 사항

**scr-ondemand-start-fargate** 변경점:
- `ecs_client.run_task()` → `sqs_client.send_message()`
- 초기 상태: `"STARTING"` → `"QUEUED"`
- 응답 메시지: `"대기열에 등록되었습니다. 곧 시작됩니다."`

**scr-scheduled-scan** 변경점:
- 동일하게 SQS 발행으로 변경
- `priority: "SCHEDULED"` 태그 추가 (향후 우선순위 분리 대비)

### 4.5 프론트엔드 변경

- 새로운 상태 추가: `QUEUED` (대기 중)
- 상태 표시 UI: "대기 중 (앞에 N건)" → "시작 중" → "스캔 중" → "완료"
- `scr-check-status` Lambda에서 DynamoDB/S3의 `QUEUED` 상태 반환

### 4.6 상태 흐름 변경

```
[기존]  STARTING → RUNNING → COMPLETED/FAILED

[변경]  QUEUED → STARTING → RUNNING → COMPLETED/FAILED
              ↑
         Poller가 run_task 성공 시 전환
```

---

## 5. 환경별 리소스 네이밍

| 리소스 | 운영 | 개발 |
|--------|------|------|
| SQS Queue | `scr-scan-queue` | `dev-scr-scan-queue` |
| DLQ | `scr-scan-queue-dlq` | `dev-scr-scan-queue-dlq` |
| Poller Lambda | `scr-queue-poller` | `dev-scr-queue-poller` |
| EventBridge Rule | `scr-queue-poller-schedule` | `dev-scr-queue-poller-schedule` |
| MAX_CONCURRENT_TASKS | 7 (30 vCPU ÷ 4) | 7 (30 vCPU ÷ 4) |

---

## 6. 장점

| 항목 | 설명 |
|------|------|
| **쿼터 초과 방지** | run_task 전 실행 중 Task 수를 확인하여 실패 제거 |
| **사용자 경험 개선** | 500 에러 대신 "대기 중" 상태 표시 |
| **자동 재시도** | 일시적 실패 시 큐에서 자동 재처리 |
| **확장 용이** | MAX_CONCURRENT_TASKS 환경변수만 변경하면 쿼터 증가에 즉시 대응 |
| **우선순위 분리 가능** | 향후 수동 스캔 / 스케줄 스캔 별도 큐로 분리 가능 |
| **모니터링** | SQS 메트릭 (ApproximateNumberOfMessages)으로 대기열 길이 모니터링 |
| **비용 효율** | SQS 비용 매우 저렴 (월 100만 요청 무료) |
| **DLQ 기반 장애 추적** | 반복 실패한 요청을 별도 추적 가능 |

---

## 7. 단점 / 위험 요소

| 항목 | 설명 | 완화 방안 |
|------|------|----------|
| **지연 증가** | 큐 대기 + Poller 주기(1분)만큼 시작 지연 | Poller 주기를 30초로 단축 가능 |
| **복잡도 증가** | Lambda 1개, SQS 2개, EventBridge 1개 추가 | 각 컴포넌트 단순 구현 |
| **Race Condition** | Poller 실행 중 다른 경로로 Task 시작 가능 | list_tasks 결과 기반으로 보수적 슬롯 계산 |
| **PENDING 상태 지연** | Fargate Task가 PENDING에서 오래 걸릴 수 있음 | PENDING도 카운트에 포함 |
| **Poller 장애** | Poller Lambda 자체 실패 시 큐 적체 | CloudWatch Alarm + DLQ 모니터링 |
| **메시지 중복 처리** | Standard Queue 특성상 드물게 중복 수신 가능 | jobId 기반 멱등성 (DynamoDB 조건부 업데이트) |
| **Visibility Timeout 미스매치** | Poller 처리 시간 > Visibility Timeout | Timeout을 충분히 크게 설정 (900초) |

---

## 8. 고려사항

### 8.1 동시성 제어 정확도
- `list_tasks`는 RUNNING + PENDING 상태를 모두 확인해야 함
- PENDING 상태의 Task도 vCPU 쿼터를 소비하므로 반드시 포함
- `startedBy` 필터로 SCR Task만 카운트 (다른 서비스 Task 제외)

### 8.2 Poller 주기 vs 응답성
| Poller 주기 | 최대 대기 시간 | Lambda 호출 비용 (월) |
|------------|--------------|---------------------|
| 30초 | 30초 | ~87,600회 (무료 티어 내) |
| 1분 | 1분 | ~43,800회 (무료 티어 내) |
| 2분 | 2분 | ~21,900회 |

→ **1분 주기 권장** (비용과 응답성 균형)

### 8.3 FIFO vs Standard Queue
| | Standard | FIFO |
|--|---------|------|
| 처리량 | 무제한 | 초당 300 메시지 |
| 순서 보장 | 없음 | 있음 |
| 중복 | 가능 (드묾) | 불가 |
| 비용 | 더 저렴 | 2배 |

→ **Standard Queue 권장**: 스캔 순서가 엄격히 보장될 필요 없음, 중복은 jobId 멱등성으로 방어

### 8.4 쿼터 증가와의 병행
- SQS 도입과 별개로 **vCPU 쿼터 증가 요청도 병행** 권장
- 쿼터를 60 vCPU로 올리면 MAX_CONCURRENT_TASKS = 15로 설정 가능
- 큐 시스템이 있으면 쿼터 증가 후에도 안정적으로 운영 가능

### 8.5 기존 인프라 영향
- API Gateway, Cognito, S3, DynamoDB: **변경 없음**
- scr-check-status Lambda: `QUEUED` 상태 인식 추가 (minor)
- 프론트엔드: 상태 표시 UI 수정 필요
- entrypoint.sh: **변경 없음** (Fargate Task 내부 로직 그대로)

### 8.6 롤백 전략
- SQS 큐 비활성화 + 기존 Lambda 코드 복원으로 즉시 롤백 가능
- Feature flag 방식으로 큐 사용 여부 전환 가능:
  ```python
  USE_QUEUE = os.environ.get('USE_QUEUE', 'true') == 'true'
  if USE_QUEUE:
      sqs.send_message(...)
  else:
      ecs.run_task(...)  # 기존 방식
  ```

### 8.7 모니터링 / 알람
| 메트릭 | 조건 | 알람 |
|--------|------|------|
| SQS ApproximateNumberOfMessages | > 20 | 큐 적체 경고 |
| SQS ApproximateAgeOfOldestMessage | > 600초 | 장시간 대기 경고 |
| DLQ NumberOfMessagesSent | > 0 | 처리 실패 발생 |
| Poller Lambda Errors | > 0 | Poller 장애 |

---

## 9. 구현 순서 (개발 환경 우선)

| 단계 | 작업 | 예상 소요 |
|------|------|----------|
| 1 | SQS Queue + DLQ 생성 (dev-scr-scan-queue) | 10분 |
| 2 | Poller Lambda 구현 (dev-scr-queue-poller) | 1시간 |
| 3 | EventBridge Rule 생성 (1분 주기) | 10분 |
| 4 | scr-ondemand-start-fargate Lambda 수정 | 30분 |
| 5 | scr-scheduled-scan Lambda 수정 | 30분 |
| 6 | scr-check-status Lambda 수정 (QUEUED 상태) | 15분 |
| 7 | 프론트엔드 QUEUED 상태 UI 추가 | 30분 |
| 8 | 통합 테스트 (동시 10개 요청) | 1시간 |
| 9 | 운영 환경 배포 | 1시간 |

**총 예상 소요: 약 5시간**

---

## 10. 대안 비교

| 방안 | 장점 | 단점 |
|------|------|------|
| **A. SQS 큐 (본안)** | 안정적, 확장 가능, AWS 네이티브 | 컴포넌트 추가 |
| **B. vCPU 쿼터 증가만** | 즉시 적용, 코드 변경 없음 | 근본 해결 아님, 쿼터 상한 존재 |
| **C. Task vCPU 축소 (4→2)** | 동시 실행 2배, 비용 절감 | Prowler 성능 영향 검증 필요 |
| **D. Step Functions** | 워크플로 가시성, 재시도 내장 | 과설계, 비용 높음 |
| **E. Lambda 내 직접 대기** | 구현 단순 | Lambda timeout 제약(15분), 비용 |

→ **권장: A + B 병행** (SQS 큐 + 쿼터 60 vCPU 증가 요청)

---

## 11. 비용 영향

| 항목 | 월 예상 비용 |
|------|-------------|
| SQS (Standard Queue) | $0 (프리 티어: 100만 요청 무료) |
| Poller Lambda (1분 주기, 256MB, 5초) | $0 (프리 티어: 100만 요청 + 400,000 GB-초) |
| EventBridge Rule | $0 (프리 티어 내) |
| CloudWatch Alarms (4개) | ~$0.40/월 |
| **합계** | **~$0.40/월** (프리 티어 적용 시 무료) |

---

## 12. 결론

SQS 큐 도입은 **저비용 + 저위험 + 고효과** 방안입니다. 현재 vCPU 쿼터 30의 제약 내에서 안정적으로 스캔 요청을 처리하며, 향후 쿼터 증가나 Task 스펙 변경에도 유연하게 대응할 수 있습니다.

개발 환경에서 먼저 구현 및 검증 후 운영에 적용하는 것을 권장합니다.
