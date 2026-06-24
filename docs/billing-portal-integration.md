# SCR ↔ 빌링포탈 연동 스펙 (계약 서명 → 스케줄 자동 등록)

> 빌링포탈에서 고객이 계약서에 서명(Security Compliance Review 옵션 체크)하면,
> 그 계약 정보를 SCR로 전달해 **SCR 스케줄러에 자동 등록**하기 위한 연동 문서입니다.
> 빌링포탈 백엔드는 다른 개발팀이 담당하며, 본 문서는 SCR이 제공/요구하는 인터페이스 정의입니다.
>
> 상태: **설계 협의용 초안** (구현 전) / 작성일: 2026-06-22

---

## 0. 한눈에 보기

```
[고객]                [빌링포탈 (타 개발팀)]              [SCR]
 계약서 서명   ──▶   계약 이벤트 수신/저장   ──▶   POST /contracts (서버-투-서버)
 (SCR 옵션 체크)      x-api-key + HMAC 서명          ├─ 멱등성 검사(contractId)
                                                     ├─ accountId 검증
                                                     ├─ 스케줄 자동 등록(주기=SCR 기본정책)
                                                     └─ 201 + scheduleIds 반환
 계약 해지     ──▶   해지 이벤트              ──▶   POST /contracts (event=canceled)
                                                     └─ 해당 스케줄 비활성화
```

핵심 원칙
- **호출 주체는 고객 브라우저가 아니라 빌링포탈 백엔드** (서버-투-서버, x-api-key + HMAC)
- SCR은 **Role 이름 / External ID / 프레임워크 / 점검 주기를 고정**한다. 계약 1건당 변하는 값(`accountId`, `customerName`, `contractId`)만 받는다
- `contractId`를 **멱등성·추적·해지 연동의 단일 키**로 사용

---

## 1. Base URL & 인증

```
Base URL : https://api.scr.fitcloud.co.kr        (운영, DNS 작업 후 확정)
           https://api-stg.scr.fitcloud.co.kr    (스테이징, 연동 테스트용)
인증     : REST API Key (x-api-key 헤더) + HMAC 서명 (X-SCR-Signature)
발급     : SCR 관리자가 API Gateway에서 발급 후 빌링포탈팀에 전달
```

모든 요청 공통 헤더

```http
x-api-key: {SCR이 발급한 API_KEY}
X-SCR-Signature: sha256={본문 HMAC-SHA256, 공유 시크릿}
Content-Type: application/json
```

> HMAC은 요청 본문(raw body) 전체를 공유 시크릿으로 HMAC-SHA256 한 값.
> SCR은 `x-api-key`로 1차 인증, `X-SCR-Signature`로 본문 위변조 2차 검증한다.

---

## 2. 제공 API

### 2.1. 계약 등록/해지 — `POST /contracts`

빌링포탈은 계약 **서명** 시점과 **해지** 시점에 동일 엔드포인트를 `event` 값만 바꿔 호출한다.

**Request Body (계약 서명)**

```json
{
  "event": "signed",
  "contractId": "CT-2026-000123",
  "signedAt": "2026-06-22T05:11:30Z",

  "customerName": "ABC 주식회사",
  "customerEmail": "secadmin@abc.co.kr",

  "accountIds": ["REDACTED_ACCOUNT_ID", "REDACTED_ACCOUNT_ID"],

  "payerAccountId": "REDACTED_ACCOUNT_ID",
  "source": "billing-portal"
}
```

**Request Body (계약 해지)**

```json
{
  "event": "canceled",
  "contractId": "CT-2026-000123",
  "canceledAt": "2026-09-30T00:00:00Z",
  "source": "billing-portal"
}
```

**필드 설명**

| 필드 | 필수 | 타입 | 설명 |
|---|:---:|---|---|
| `event` | ✅ | enum | `signed`(서명) / `canceled`(해지) |
| `contractId` | ✅ | string | 계약 고유번호. **멱등성·추적·해지 연동 키** |
| `customerName` | ✅(signed) | string | 고객사명. 보고서/관리화면 표기 |
| `customerEmail` | ▲ | string | 결과 통보 대상. 없으면 통보 경로 없음(권장 필수) |
| `accountIds` | ✅(signed) | string[] | 점검 대상 AWS 계정 ID 배열(각 `^\d{12}$`) |
| `signedAt` | ▲ | ISO8601 | 서명 시각. 점검 시작일 기준점 + 감사 로그 |
| `canceledAt` | ✅(canceled) | ISO8601 | 해지 시각 |
| `payerAccountId` |  | string | 소속 payer 계정. 계정 소유권 신뢰 근거 |
| `source` | ✅ | string | 고정값 `"billing-portal"` |

> SCR이 **받지 않는** 값(SCR이 고정/생성): `roleName`(`SaltwareCrossAccount`),
> `externalId`(`REDACTED_EXTERNAL_ID`), `framework`(`kisa_isms_p_2023_korean_aws_custom`),
> 점검 주기/시작일(SCR 기본 정책).

**Response — 성공 (201, event=signed)**

```json
{
  "contractId": "CT-2026-000123",
  "status": "REGISTERED",
  "schedules": [
    { "accountId": "REDACTED_ACCOUNT_ID", "scheduleId": "sch-a1b2c3d4", "nextRunAt": "2026-06-23T18:00:00Z" },
    { "accountId": "REDACTED_ACCOUNT_ID", "scheduleId": "sch-e5f6a7b8", "nextRunAt": "2026-06-23T18:00:00Z" }
  ],
  "schedulePolicy": { "frequency": "quarterly", "firstRunOffsetDays": 1 },
  "message": "계약이 등록되고 점검 스케줄이 생성되었습니다."
}
```

**Response — 성공 (200, event=canceled)**

```json
{
  "contractId": "CT-2026-000123",
  "status": "CANCELED",
  "deactivatedSchedules": ["sch-a1b2c3d4", "sch-e5f6a7b8"],
  "message": "계약 해지로 점검 스케줄이 비활성화되었습니다."
}
```

**Response — 실패**

```json
// 400 Bad Request
{ "error": "INVALID_INPUT", "message": "accountId는 12자리 숫자여야 합니다.", "field": "accountIds[1]" }

// 401 Unauthorized
{ "error": "INVALID_API_KEY", "message": "API Key가 유효하지 않습니다." }

// 403 Forbidden
{ "error": "INVALID_SIGNATURE", "message": "HMAC 서명 검증에 실패했습니다." }

// 409 Conflict (이미 등록된 계약 - 멱등 처리)
{ "error": "DUPLICATE_CONTRACT", "contractId": "CT-2026-000123", "status": "REGISTERED",
  "message": "이미 등록된 계약입니다." }

// 422 Unprocessable (Role 검증 실패 등)
{ "error": "ROLE_NOT_ASSUMABLE", "accountId": "REDACTED_ACCOUNT_ID",
  "message": "대상 계정에서 SaltwareCrossAccount 역할을 assume할 수 없습니다." }
```

> **멱등성**: 동일 `contractId`로 `signed`가 재전송되면 SCR은 신규 생성 없이
> 기존 등록 결과(또는 409)를 반환한다. 빌링포탈의 재시도가 중복 스케줄을 만들지 않는다.

---

### 2.2. 계약 상태 조회 — `GET /contracts/{contractId}`

```http
GET /contracts/CT-2026-000123
x-api-key: {API_KEY}
```

**Response (200)**

```json
{
  "contractId": "CT-2026-000123",
  "status": "REGISTERED",
  "customerName": "ABC 주식회사",
  "accountIds": ["REDACTED_ACCOUNT_ID", "REDACTED_ACCOUNT_ID"],
  "schedules": [
    { "accountId": "REDACTED_ACCOUNT_ID", "scheduleId": "sch-a1b2c3d4",
      "enabled": true, "lastRunAt": "2026-06-23T18:00:00Z", "lastStatus": "COMPLETED" }
  ],
  "signedAt": "2026-06-22T05:11:30Z"
}
```

| status | 의미 |
|---|---|
| `REGISTERED` | 계약 등록 + 스케줄 생성 완료 |
| `PENDING_ROLE` | 등록됐으나 일부 계정 Role 미검증(점검 시 실패 가능) |
| `CANCELED` | 해지되어 스케줄 비활성화 |

---

## 3. SCR → 빌링포탈 콜백 (선택)

빌링포탈이 콜백 URL을 등록하면, 점검 완료 시점에 SCR이 결과를 POST한다.
(없으면 SCR이 `customerEmail`로 직접 통보)

```http
POST {callbackUrl}
Content-Type: application/json
X-SCR-Signature: sha256=...
X-SCR-Event: scan.completed

{
  "contractId": "CT-2026-000123",
  "accountId": "REDACTED_ACCOUNT_ID",
  "scheduleId": "sch-a1b2c3d4",
  "jobId": "20260623-scheduler-REDACTED_ACCOUNT_ID-a1b2c3d4",
  "status": "COMPLETED",
  "completedAt": "2026-06-23T18:31:20Z",
  "reportUrl": "https://...presigned-24h-url...",
  "summary": { "totalChecks": 294, "passedChecks": 185, "failedChecks": 109, "passRate": 62.9 }
}
```

빌링포탈 측 구현
1. 2XX로 응답 (SCR 3회 재시도, exponential backoff)
2. `contractId + jobId` 기준 멱등 처리
3. `X-SCR-Signature` HMAC 검증(권장)

---

## 4. 합의 필요 항목 (계약서에 정보가 없어 사전 결정 필수)

| # | 항목 | 기본 제안 | 결정 주체 |
|---|---|---|---|
| 1 | **점검 주기/시작일** | 서명 후 1일 내 1회 + 분기 1회 (`schedulePolicy`) | SCR 기본정책 + 빌링포탈 합의 |
| 2 | **Role 생성 보장** | 온보딩 시 `SaltwareCrossAccount` 생성 유도. 미생성 시 `PENDING_ROLE`로 등록 후 통보 | 빌링포탈(온보딩) |
| 3 | **멱등성 키** | `contractId` 단일 키 | 양측 |
| 4 | **해지 연동** | `event=canceled` 수신 시 스케줄 비활성화 | 양측 |
| 5 | **결과 통보 경로** | 콜백 우선, 없으면 `customerEmail` | 양측 |
| 6 | **다중 계정** | 계약 1건 = 계정 N개 → 스케줄 N개 (SQS 동시성 최대 7 고려) | SCR |

---

## 5. 검증 규칙 (양측 공통)

| 필드 | 정규식/규칙 |
|---|---|
| `accountIds[]` | `^\d{12}$` (각 원소) |
| `contractId` | 빌링포탈 채번 규칙(공백/특수문자 제한), 비어있지 않음 |
| `customerEmail` | 표준 이메일 형식 |
| `event` | `signed` \| `canceled` |
| `signedAt` / `canceledAt` | ISO8601 (UTC) |

---

## 6. SCR 측 제공/요구 정리

**SCR이 빌링포탈팀에 전달하는 것**
- Base URL (스테이징 → 운영)
- API Key (x-api-key)
- HMAC 공유 시크릿
- 본 요청 스펙 + OpenAPI 3.0 문서
- `SaltwareCrossAccount` Role 신뢰정책 / CloudFormation 템플릿 URL

**SCR이 빌링포탈팀에서 받아야 하는 것**
- 콜백 수신 URL (등록 시) — WAF 화이트리스트용
- 고정 Outbound IP 범위 (있다면) — API Gateway Resource Policy 제한용
- `contractId` 채번 규칙

---

## 7. 기존 SCR 자산 재사용

본 연동은 신규 인프라를 최소화하고 기존 자산을 재사용한다.

| 기능 | 재사용 대상 |
|---|---|
| 스케줄 등록/관리 | `scr-schedules`(DDB) + EventBridge Scheduler + `scr-schedule-management` |
| 점검 실행 | `scr-ondemand-start-fargate` → SQS 큐 → Fargate |
| 신청 데이터 모델 | `scr-requests` 스키마(`docs/scan-request-feature.md`)와 정합 유지 |

> 즉 `POST /contracts(signed)`는 내부적으로 계정마다
> "스케줄 1건 생성(주기=SCR 기본정책)" → 기존 schedule-management 경로를 호출하는 얇은 어댑터로 구현 가능.

---

## 8. 관련 문서
- `docs/scan-request-feature.md` — 점검 신청(수동 승인) 기능. 본 문서는 그 "자동 승인(계약 기반)" 버전
- `docs/fitcloud-integration.md` — fitcloud 신청서 연동 스펙(프레임워크 코드 등은 본 문서 기준으로 갱신 필요)
- `docs/sqs-queue-architecture-plan.md` — 점검 실행 SQS 파이프라인

---

## 문의
- SCR 담당자: silim@saltware.co.kr
- SCR 웹: https://scr.fitcloud.co.kr
