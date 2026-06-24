# SCR ↔ fitcloud 연동 스펙

> fitcloud 홈페이지에 SCR 신청서 기능을 추가할 때 사용하는 API 연동 문서입니다.
> 작성일: 2026-05-11

---

## 1. Base URL & 인증

```
Base URL : https://api.scr.fitcloud.co.kr   (추후 확정)
인증     : REST API Key (x-api-key 헤더)
발급 방법 : SCR 관리자가 AWS API Gateway에서 발급 후 전달
```

모든 요청 헤더에 다음이 포함되어야 합니다.

```http
x-api-key: {전달받은_API_KEY}
Content-Type: application/json
```

---

## 2. 제공 API

### 2.1. 신청서 제출 — `POST /requests`

**Request Body**

```json
{
  "source": "fitcloud",
  "customerName": "홍길동",
  "customerCompany": "ABC 주식회사",
  "customerEmail": "hong@example.com",
  "customerPhone": "010-1234-5678",

  "accountId": "REDACTED_ACCOUNT_ID",
  "accessType": "role",
  "roleArn": "arn:aws:iam::REDACTED_ACCOUNT_ID:role/SaltwareCrossAccountRole",
  "externalId": "",

  "framework": "cis_2.0_aws_korean",
  "scheduledDate": "2026-05-20T00:00:00Z",

  "callbackUrl": "https://fitcloud.co.kr/api/scr/callback",
  "memo": "분기 보안 점검 요청",

  "idempotencyKey": "fitcloud-20260511-a1b2c3"
}
```

**필드 설명**

| 필드 | 필수 | 타입 | 설명 |
|---|:---:|---|---|
| `source` | ✅ | string | 고정값 `"fitcloud"` |
| `customerName` | ✅ | string | 신청자 이름 |
| `customerCompany` | ✅ | string | 고객사명 |
| `customerEmail` | ✅ | string | 결과 통보 이메일 |
| `customerPhone` |  | string | 연락처 |
| `accountId` | ✅ | string | 점검 대상 AWS 계정 ID (12자리 숫자) |
| `accessType` | ✅ | enum | `"role"` 또는 `"user"` |
| `roleArn` | ▲ | string | `accessType=role`일 때 필수 |
| `externalId` |  | string | 없으면 빈 문자열 전송 |
| `framework` | ✅ | enum | 아래 프레임워크 코드 참조 |
| `scheduledDate` |  | ISO8601 | 희망 점검일시 (없으면 즉시 처리 가능) |
| `callbackUrl` |  | string | 상태 변경 시 콜백 URL (HTTPS only) |
| `memo` |  | string | 관리자 전달용 메모 |
| `idempotencyKey` |  | string | 중복 제출 방지 키 (24시간 유효) |

**Framework 코드**

| 코드 | 표시명 |
|---|---|
| `cis_2.0_aws_korean` | CIS AWS Benchmark 2.0 (한글) |
| `kisa_isms_p_2023_korean_aws_custom` | KISA ISMS-P 2023 (한글) |
| `aws_well_architected_framework_security_pillar_aws` | AWS WA Security |
| `aws_foundational_security_practices_aws` | AWS Foundational Security |
| `nist_800_53_revision_5_aws` | NIST 800-53 Rev.5 |

> 전체 목록은 SCR 웹의 신규 점검 드롭다운과 동일합니다. 최종 확정 시 코드 리스트 업데이트 전달 예정.

**Response — 성공 (200)**

```json
{
  "requestId": "req-20260511-a1b2c3d4",
  "status": "PENDING",
  "submittedAt": "2026-05-11T09:15:32Z",
  "message": "신청이 접수되었습니다. 관리자 승인 후 점검이 진행됩니다."
}
```

**Response — 실패**

```json
// 400 Bad Request
{ "error": "INVALID_INPUT", "message": "accountId는 12자리 숫자여야 합니다.", "field": "accountId" }

// 401 Unauthorized
{ "error": "INVALID_API_KEY", "message": "API Key가 유효하지 않습니다." }

// 409 Conflict (idempotencyKey 중복)
{ "error": "DUPLICATE_REQUEST", "requestId": "req-20260511-xxxx", "message": "이미 접수된 요청입니다." }

// 429 Too Many Requests
{ "error": "RATE_LIMIT_EXCEEDED", "retryAfter": 60 }
```

---

### 2.2. 신청 상태 조회 — `GET /requests/{requestId}/status`

**Request**

```http
GET /requests/req-20260511-a1b2c3d4/status
x-api-key: {API_KEY}
```

**Response — 성공 (200)**

```json
{
  "requestId": "req-20260511-a1b2c3d4",
  "status": "COMPLETED",
  "submittedAt": "2026-05-11T09:15:32Z",
  "approvedAt": "2026-05-11T14:02:18Z",
  "completedAt": "2026-05-11T14:32:44Z",
  "jobId": "20260511-req-REDACTED_ACCOUNT_ID-a1b2c3d4",

  "reportUrl": "https://scr-results-saltware.s3.amazonaws.com/reports/.../report.html?X-Amz-...",
  "reportExpiresAt": "2026-05-12T14:32:44Z",

  "summary": {
    "totalChecks": 294,
    "passedChecks": 185,
    "failedChecks": 109,
    "passRate": 62.9
  }
}
```

**상태 코드**

| status | 의미 |
|---|---|
| `PENDING` | 접수 완료, 관리자 승인 대기 |
| `APPROVED` | 승인됨, 점검 준비 중 |
| `RUNNING` | 점검 실행 중 |
| `COMPLETED` | 점검 완료 (reportUrl 제공) |
| `FAILED` | 점검 실패 (`failureReason` 포함) |
| `REJECTED` | 관리자 반려 (`rejectReason` 포함) |

> 권장 폴링 주기: 60초 이상 (RATE_LIMIT 방지). `callbackUrl` 등록 시 폴링 불필요.

---

## 3. SCR → fitcloud 콜백

`callbackUrl`을 등록한 경우, SCR이 상태 변경 시점에 HTTP POST를 전송합니다.

**SCR이 보내는 콜백 요청**

```http
POST {callbackUrl}
Content-Type: application/json
X-SCR-Signature: sha256=abcdef... (HMAC, 위조 방지)
X-SCR-Event: request.completed

{
  "requestId": "req-20260511-a1b2c3d4",
  "status": "COMPLETED",
  "timestamp": "2026-05-11T14:32:44Z",
  "jobId": "20260511-req-REDACTED_ACCOUNT_ID-a1b2c3d4",
  "reportUrl": "https://...presigned-24h-url...",
  "summary": {
    "totalChecks": 294,
    "passedChecks": 185,
    "failedChecks": 109,
    "passRate": 62.9
  }
}
```

**이벤트 종류** (`X-SCR-Event`)

| Event | 시점 |
|---|---|
| `request.approved` | 관리자가 승인했을 때 |
| `request.rejected` | 관리자가 반려했을 때 (`rejectReason` 포함) |
| `request.completed` | 점검 완료 (`reportUrl` 포함) |
| `request.failed` | 점검 실패 (`failureReason` 포함) |

**fitcloud 측이 구현해야 할 부분**

1. **응답**: 2XX로 응답 (SCR은 3회 재시도, exponential backoff)
2. **멱등성**: 동일 `requestId + status` 중복 수신 시 무시
3. **서명 검증 (선택, 보안 강화)**: `X-SCR-Signature`를 공유 시크릿으로 HMAC-SHA256 검증

---

## 4. fitcloud 신청서 화면 입력 항목

**필수 입력**

- 신청자 이름 · 고객사명 · 이메일
- 점검 대상 AWS 계정 ID (12자리 숫자 검증)
- 점검 프레임워크 (드롭다운)
- 접근 방식 (Role / User)
- Role ARN (Role 선택 시)

**선택 입력**

- 연락처
- External ID (비워두면 미사용)
- 희망 점검일시
- 요청사항 메모

**클라이언트 사이드 검증 권장 정규식**

| 필드 | 정규식 |
|---|---|
| `accountId` | `^\d{12}$` |
| `externalId` | `^[\w+=,.@/_-]{0,1224}$` |
| `roleArn` | `^arn:aws:iam::\d{12}:role/[\w+=,.@/_-]+$` |
| `customerEmail` | 표준 이메일 형식 |

---

## 5. Role 생성 CloudFormation 템플릿

신청서 화면에 "Role 생성 템플릿 다운로드" 버튼을 두면 고객 편의성이 올라갑니다.

```
https://scr-web-fitcloud.s3.ap-northeast-2.amazonaws.com/templates/saltware-scr-role.yaml
```

> 현재 SCR 웹에서 사용 중인 템플릿을 공개 위치에 게시하는 작업이 함께 필요합니다. fitcloud 작업 시점에 맞춰 준비 예정.

---

## 6. 환경별 엔드포인트 (예정)

| 환경 | Base URL | 용도 |
|---|---|---|
| Production | `https://api.scr.fitcloud.co.kr` | 실서비스 |
| Staging | `https://api-stg.scr.fitcloud.co.kr` | 통합 테스트 (별도 신청 테이블·보고서) |

> 개발 단계는 Staging으로 먼저 연동 테스트를 진행하고, 검증 완료 후 Production API Key를 발급합니다.

---

## 7. SCR 측 제공 일정

| 항목 | 상태 |
|---|---|
| DynamoDB `scr-requests` 테이블 | 구현 예정 |
| API Gateway 라우트 + API Key 발급 | 구현 예정 |
| `POST /requests` / `GET /requests/{id}/status` | 구현 예정 |
| 콜백 발송 로직 + HMAC 서명 | 구현 예정 |
| **API Key** | 구현 완료 후 전달 |
| **Base URL** | DNS 작업 후 전달 |
| **CloudFormation 템플릿 URL** | 배치 후 전달 |
| **API 문서 (OpenAPI 3.0)** | SCR 구현 완료 시 전달 |

---

## 8. fitcloud 측 확인 사항

연동 준비 시작 전 아래 2가지만 회신 부탁드립니다.

1. **콜백 수신 엔드포인트 예정 URL** — SCR 측 API Gateway WAF 화이트리스트 등록용
2. **고정 Outbound IP 범위** (있다면) — SCR API Gateway Resource Policy 제한 설정 시 활용

---

## 문의

- SCR 담당자: silim@saltware.co.kr
- SCR 웹: https://scr.fitcloud.co.kr
