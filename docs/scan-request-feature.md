# SCR 점검 신청(Requests) 기능 구성

> 개발 환경에 구현된 "점검 신청" 기능의 전체 구성 문서.
> 추후 운영 환경에 반영할 때 이 문서를 기준으로 동일하게 프로비저닝한다.
> 작성일: 2026-06-16 / 기준 환경: 개발(REDACTED_ACCOUNT_ID)

---

## 1. 개요

고객(또는 fitcloud 등 외부)이 점검을 **신청**하면 SCR 관리자(admin)가 **승인/반려**하고,
승인 시 기존 점검 파이프라인(SQS 큐 → Fargate)을 그대로 재사용해 점검이 실행되는 기능.

```
[신청] 고객/fitcloud → POST /requests → dev-scr-requests (PENDING)
[관리] SCR admin → 신청 관리 화면에서 목록 확인
[승인] approve → dev-scr-ondemand-start-fargate 호출(계정별) → SQS 큐 → Fargate 점검
[반려] reject → REJECTED
```

핵심 설계 원칙:
- 승인 시 **계정마다 1개 점검 job 생성** (1신청 → N점검), SQS 큐 동시성 제어(최대 7) 자동 적용
- Role/External ID/프레임워크는 **SCR이 고정** (신청자는 입력하지 않음)
- 다중 계정 신청 지원 (`accountIds` 배열)

---

## 2. 구성 요소 (개발 기준 → 운영 매핑)

| 구성 | 개발 | 운영(반영 시) |
|---|---|---|
| DynamoDB 테이블 | `dev-scr-requests` | `scr-requests` |
| 관리 Lambda | `dev-scr-request-management` | `scr-request-management` |
| 점검 시작 Lambda(재사용) | `dev-scr-ondemand-start-fargate` | `scr-ondemand-start-fargate` |
| API Gateway | `REDACTED_APIID` (dev-scr-api) | `REDACTED_APIID` |
| Lambda 실행 역할 | `dev-scr-ecs-lambda-role` | 운영 동등 역할 |
| 프론트 라우트 | `/apply`, `/requests` (IS_DEV 가드) | 가드 해제 후 노출 |

---

## 3. DynamoDB 테이블

- **테이블명**: `dev-scr-requests` (운영: `scr-requests`)
- **PK**: `requestId` (String) — 예: `req-20260616-3bef10a7`
- **빌링**: PAY_PER_REQUEST (온디맨드)

### 아이템 스키마
| 속성 | 타입 | 설명 |
|---|---|---|
| `requestId` | S | PK. `req-{YYYYMMDD}-{8hex}` |
| `status` | S | `PENDING` / `APPROVED` / `REJECTED` (+추후 RUNNING/COMPLETED/FAILED) |
| `source` | S | 신청 출처 (`fitcloud` 등) |
| `customerName` | S | 신청자(담당자) 이름 |
| `customerCompany` | S | 고객사명 |
| `customerEmail` | S | 결과 통보용 이메일 |
| `customerPhone` | S | 연락처(선택) |
| `accountIds` | L(S) | 점검 대상 AWS 계정 ID 배열(각 12자리) |
| `accessType` | S | `role` 고정 |
| `roleName` | S | 고정값 `SaltwareCrossAccount` |
| `externalId` | S | 고정값 `REDACTED_EXTERNAL_ID` |
| `framework` | S | 고정값 `kisa_isms_p_2023_korean_aws_custom` |
| `memo` | S | 요청사항(선택) |
| `idempotencyKey` | S | 중복 제출 방지 키(선택) |
| `submittedAt` | S | 접수 시각(ISO8601) |
| `approvedAt` / `rejectedAt` | S | 승인/반려 시각 |
| `jobs` | L(M) | 승인 시 생성된 `{accountId, jobId}` 목록 |
| `rejectReason` | S | 반려 사유 |

### 생성 명령 (운영)
```bash
aws dynamodb create-table --table-name scr-requests \
  --attribute-definitions AttributeName=requestId,AttributeType=S \
  --key-schema AttributeName=requestId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --profile scr-prod
```

---

## 4. Lambda: 신청 관리

- **함수명**: `dev-scr-request-management` (운영: `scr-request-management`)
- **런타임**: python3.12 / handler `lambda_function.lambda_handler`
- **timeout**: 60s / **memory**: 256MB
- **소스**: `dev-deploy/lambda-functions/scr-request-management/lambda_function.py`
- **환경변수**:
  - `REQUESTS_TABLE` = `dev-scr-requests` (운영: `scr-requests`)
  - `START_FARGATE_FN` = `dev-scr-ondemand-start-fargate` (운영: `scr-ondemand-start-fargate`)
  - `DEFAULT_ROLE_NAME` = `SaltwareCrossAccount`
  - `DEFAULT_EXTERNAL_ID` = `REDACTED_EXTERNAL_ID`

### 처리 라우팅
| 메서드 | 경로 | 동작 | 인증 |
|---|---|---|---|
| POST | `/requests` | 신청 제출 | (개발) 없음 → **운영: API Key 필요** |
| GET | `/requests` | 신청 목록 조회 | Cognito(admin) |
| POST | `/requests/{requestId}/approve` | 승인 → 계정별 점검 시작 | Cognito(admin) |
| POST | `/requests/{requestId}/reject` | 반려 | Cognito(admin) |

### IAM 권한 요구사항 (실행 역할)
- `dynamodb:*` on `scr-requests` (GetItem/PutItem/Scan/UpdateItem)
- `lambda:InvokeFunction` on `scr-ondemand-start-fargate`

### 승인 로직 핵심
- request의 `accountIds`를 순회하며 각 계정에 대해 `START_FARGATE_FN`을 동기 호출
  (body: `accountId`, `customerName`(=고객사), `framework`(고정), `isExternal:true`, `roleName`, `externalId`)
- 생성된 `{accountId, jobId}`를 `jobs`에 저장, status → `APPROVED`
- 멱등성: 동일 `idempotencyKey` 재제출 시 409(DUPLICATE_REQUEST)

---

## 5. API Gateway 라우트

dev `REDACTED_APIID` 기준 생성된 리소스:
- `/requests` — GET(Cognito), POST(NONE), OPTIONS(MOCK/CORS)
- `/requests/{requestId}` — (중간 경로)
- `/requests/{requestId}/approve` — POST(Cognito), OPTIONS
- `/requests/{requestId}/reject` — POST(Cognito), OPTIONS

- 통합: 전부 `AWS_PROXY` → `*-request-management` Lambda
- Lambda invoke 권한 statement: source-arn `arn:aws:execute-api:...:{apiId}/*/*/requests*`
- 배포: `prod` 스테이지

### CORS
- OPTIONS는 MOCK 통합, 응답 헤더:
  - `Access-Control-Allow-Headers: Content-Type,Authorization,x-api-key`
  - `Access-Control-Allow-Methods: GET,POST,OPTIONS`
  - `Access-Control-Allow-Origin: *`

---

## 6. 프론트엔드

| 파일 | 역할 |
|---|---|
| `scr-react/src/pages/ApplyRequest.jsx` | 공개 신청서 페이지 (`/apply`) — fitcloud 시뮬레이션. 다중 계정 칩 입력 |
| `scr-react/src/pages/Requests.jsx` | admin 신청 관리 (`/requests`) — 목록/상세/승인/반려, "승인 대기 N건" KPI |
| `scr-react/src/services/api.js` | `submitRequest`(공개), `listRequests`/`approveRequest`/`rejectRequest`(Cognito) |
| `scr-react/src/services/config.js` | `endpoints.requests = '/requests'` |
| `scr-react/src/App.jsx` | `/apply`, `/requests` 라우트 (**현재 IS_DEV 가드**) |
| `scr-react/src/components/Layout.jsx` | 메뉴 "점검 신청" (adminOnly + **devOnly 가드**) |

### 신청서 입력 항목 (= POST /requests body)
필수: `customerCompany`, `customerName`, `customerEmail`, `accountIds`(배열, 각 `^\d{12}$`)
선택: `customerPhone`, `memo`, `idempotencyKey`
미입력(고정): `framework`, `roleName`, `externalId`, `accessType`

---

## 7. 운영 반영 체크리스트

1. [ ] DynamoDB `scr-requests` 테이블 생성
2. [ ] `scr-request-management` Lambda 생성 (운영 역할, 환경변수 운영값)
3. [ ] 운영 실행 역할에 `scr-requests` DDB 권한 + `scr-ondemand-start-fargate` invoke 권한 추가
4. [ ] API Gateway `REDACTED_APIID`에 `/requests` 계열 리소스/메서드/통합/CORS 생성
5. [ ] Lambda invoke 권한(API Gateway) 추가
6. [ ] **POST /requests에 API Key(x-api-key) 인증 적용** (운영은 공개 금지)
7. [ ] `prod` 스테이지 배포
8. [ ] 프론트 `App.jsx`/`Layout.jsx`의 `IS_DEV`/`devOnly` 가드 해제
9. [ ] 운영 빌드(`VITE_ENV=prod`) → `scr-web-fitcloud` 배포 → CloudFront 무효화

---

## 8. 운영 반영 전 보완 필요 (미구현)

> 개발은 "신청→승인→점검" 동작 검증용. 운영/실서비스 도입 전 아래 보완 권장.

1. **API Key 인증** — 공개 `POST /requests`는 운영 금지. fitcloud는 **백엔드에서 서버-투-서버 + x-api-key**로 호출
2. **계정 소유권 검증** — fitcloud가 payer 조직 멤버 계정 목록 기반으로 보장(SCR은 받은 계정 신뢰)
3. **Role 사전 검증** — 승인 전 `SaltwareCrossAccount` assume 가능 여부 확인(현재는 승인=즉시 실행이라 Role 없으면 실패 job 발생)
4. **결과 통보** — 완료 시 콜백(callbackUrl + HMAC) 또는 이메일로 보고서 전달 (`customerEmail` 활용)
5. **상태 조회 API** — `GET /requests/{id}/status` (고객 폴링용)
6. **request 상태 자동 갱신** — 점검 완료 시 연결 job 기준으로 request를 COMPLETED로 갱신 (현재 APPROVED에 머묾)
7. **진행도 통합 뷰** — 신청/스케줄 점검 진행도를 Dashboard에서 출처 무관 표시 (`my-jobs` + `check-status` 활용)

---

## 9. 관련 문서
- `docs/fitcloud-integration.md` — fitcloud 연동 API 스펙(프레임워크 코드/단일계정 가정은 본 문서 기준으로 갱신 필요)
- `docs/sqs-queue-architecture-plan.md` — 승인 시 재사용하는 SQS 큐 파이프라인
