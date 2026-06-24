# SCR 역할 체이닝 분석 및 커스터마이징 수정 계획

작성일: 2026-03-16

---

## 1. 현재 역할 체이닝 구조

### 1.1 관련 계정 및 역할

| 구분 | 계정 ID | 역할 이름 | 용도 |
|------|---------|----------|------|
| SCR 운영 계정 (Saltware) | REDACTED_ACCOUNT_ID | `scr-fargate-task-role` | ECS Fargate Task에 부여되는 기본 역할 |
| SCR 운영 계정 (Saltware) | REDACTED_ACCOUNT_ID | `scr-fargate-execution-role` | ECS Task 실행 역할 (ECR Pull, CloudWatch Logs) |
| SCR 운영 계정 (Saltware) | REDACTED_ACCOUNT_ID | `SAsystem-crossaccount-Role` | 체이닝 1단계 - 내부 중계 역할 |
| Main Payer 계정 | REDACTED_ACCOUNT_ID | `crossaccount` | 체이닝 2단계 - 조직 관리 계정 중계 역할 |
| 고객 계정 (점검 대상) | 변동 | `SaltwareCrossAccount` | 체이닝 3단계 - 고객 계정 내 점검용 역할 (하드코딩) |

### 1.2 하드코딩된 값 (entrypoint.sh)

| 값 | 위치 | 현재 값 |
|----|------|---------|
| 고객 계정 Role 이름 | entrypoint.sh (3곳) | `SaltwareCrossAccount` |
| External ID | entrypoint.sh (3곳) | `REDACTED_EXTERNAL_ID` |
| SAsystem Role ARN | entrypoint.sh (2곳) | `arn:aws:iam::REDACTED_ACCOUNT_ID:role/SAsystem-crossaccount-Role` |
| Main Payer Role ARN | entrypoint.sh (2곳) | `arn:aws:iam::REDACTED_ACCOUNT_ID:role/crossaccount` |

### 1.3 조직 계정 점검 흐름 (IS_EXTERNAL=False)

```
┌─────────────────────────────────────────────────────────────────────┐
│ 사용자 (Web UI - scr.fitcloud.co.kr)                                │
│   POST /start-audit-fargate                                        │
│   Body: { accountId, framework, isExternal: false, customerName }  │
└──────────────────────────┬──────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│ API Gateway (REDACTED_APIID) → Cognito Authorizer 인증                  │
└──────────────────────────┬──────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│ Lambda: scr-ondemand-start-fargate                                  │
│   - JWT에서 username 추출                                            │
│   - Job ID 생성: YYYYMMDD-username-accountId-uuid                   │
│   - ECS RunTask 호출 (환경변수로 JOB_ID, ACCOUNT_ID 등 전달)          │
│   - S3에 초기 status.json 저장                                       │
└──────────────────────────┬──────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│ ECS Fargate Task (scr-fargate-cluster / scr-fargate-task:1)         │
│ Container: scr-container                                            │
│ Image: REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com/           │
│        prowler-fargate:latest                                       │
│ Task Role: scr-fargate-task-role                                    │
│ CPU: 2048 / Memory: 4096                                            │
└──────────────────────────┬──────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│ entrypoint.sh 실행 - 3단계 역할 체이닝 (주 경로)                      │
│                                                                     │
│ [Step 1] scr-fargate-task-role                                      │
│     │ aws sts assume-role                                           │
│     │ --role-arn arn:aws:iam::REDACTED_ACCOUNT_ID:role/                     │
│     │            SAsystem-crossaccount-Role                         │
│     │ --role-session-name prowler-fargate-sasystem-$JOB_ID          │
│     ▼                                                               │
│ [Step 2] SAsystem-crossaccount-Role (REDACTED_ACCOUNT_ID)                  │
│     │ aws sts assume-role                                           │
│     │ --role-arn arn:aws:iam::REDACTED_ACCOUNT_ID:role/crossaccount        │
│     │ --external-id "REDACTED_EXTERNAL_ID"                                  │
│     │ --role-session-name prowler-fargate-main-$JOB_ID              │
│     ▼                                                               │
│ [Step 3] crossaccount (REDACTED_ACCOUNT_ID - Main Payer)                   │
│     │ aws sts assume-role                                           │
│     │ --role-arn arn:aws:iam::$ACCOUNT_ID:role/SaltwareCrossAccount │
│     │ --external-id "REDACTED_EXTERNAL_ID"                                  │
│     │ --role-session-name prowler-fargate-$JOB_ID                   │
│     ▼                                                               │
│ [완료] SaltwareCrossAccount (고객 계정)                               │
│     → Prowler 스캔 실행                                              │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.4 조직 계정 — Fallback 경로 (Role 체이닝 실패 시)

Step 2 또는 Step 3에서 실패하면 IAM User AccessKey 방식으로 전환:

```
[Step 3 실패 시]
    │
    ▼
Task Role로 복원 (환경변수 unset)
    │
    ▼
Secrets Manager에서 "REDACTED_SECRET_NAME" 시크릿 조회
    │ → AccessKey: ."/access-key/crossaccount"
    │ → SecretKey: ."/secret-key/crossaccount"
    ▼
Main Payer IAM User 자격증명으로 설정
    │
    │ aws sts assume-role
    │ --role-arn arn:aws:iam::$ACCOUNT_ID:role/SaltwareCrossAccount
    │ --external-id "REDACTED_EXTERNAL_ID"
    │ --role-session-name prowler-fargate-user-$JOB_ID
    ▼
SaltwareCrossAccount (고객 계정)
    → Prowler 스캔 실행
```

Step 2(Main Payer Role assume)에서 실패해도 동일한 Fallback 경로를 탑니다.

### 1.5 외부 계정 점검 흐름 (IS_EXTERNAL=True)

조직 계정과 동일한 3단계 체이닝이지만, **Fallback 없이 실패 시 즉시 에러 반환**:

```
[Step 1] scr-fargate-task-role
    → SAsystem-crossaccount-Role (REDACTED_ACCOUNT_ID)

[Step 2] SAsystem-crossaccount-Role
    → crossaccount (REDACTED_ACCOUNT_ID) + ExternalId: REDACTED_EXTERNAL_ID

[Step 3] crossaccount
    → SaltwareCrossAccount (고객 외부 계정) + ExternalId: REDACTED_EXTERNAL_ID

실패 시: "외부 계정에 SaltwareCrossAccount Role이 없거나 Trust Policy가 올바르지 않습니다" 에러
```

### 1.6 S3 상태 업데이트 시 자격증명 처리

`entrypoint.sh`의 `update_status()` 함수에서 S3에 상태를 업로드할 때, 고객 계정 자격증명이 아닌 **Task Role**을 사용하기 위해 환경변수를 임시로 unset합니다:

```bash
(
    unset AWS_ACCESS_KEY_ID
    unset AWS_SECRET_ACCESS_KEY
    unset AWS_SESSION_TOKEN
    aws s3 cp /tmp/status.json s3://$S3_BUCKET/jobs/$JOB_ID/status.json
)
```

서브셸 `()` 안에서 unset하므로 Prowler 실행 중인 고객 계정 자격증명에는 영향 없음.

---

## 2. 커스터마이징 수정 계획 (4개 레이어)

### 목표

사용자가 Web UI에서 점검 시작 시 **고객 계정의 Role 이름**과 **External ID**를 직접 입력할 수 있도록 변경.

### 2.1 레이어 1: Web UI (index.html)

**파일**: `/home/ec2-user/SCR/web/index.html`
**배포**: S3 업로드 (`scr-web-fitcloud`) + CloudFront 무효화 (`REDACTED_CF_DISTID`)

#### 변경 내용

외부 계정 입력 필드 영역 (`#externalAccountGuide` 내부)에 두 개 필드 추가:

```html
<!-- 기존 필드 -->
<div class="form-group">
    <label for="externalAccountId">외부 계정 ID *</label>
    <input type="text" id="externalAccountId" placeholder="REDACTED_ACCOUNT_ID (12자리 숫자)" pattern="[0-9]{12}" maxlength="12">
</div>
<div class="form-group">
    <label for="externalAccountName">고객사 명 (선택사항)</label>
    <input type="text" id="externalAccountName" placeholder="외부고객사">
</div>

<!-- 추가할 필드 -->
<div class="form-group">
    <label for="roleName">Role 이름</label>
    <input type="text" id="roleName" placeholder="SaltwareCrossAccount" value="SaltwareCrossAccount">
    <small>고객 계정에 생성된 IAM Role 이름</small>
</div>
<div class="form-group">
    <label for="externalId">External ID</label>
    <input type="text" id="externalId" placeholder="REDACTED_EXTERNAL_ID" value="REDACTED_EXTERNAL_ID">
    <small>Role Trust Policy에 설정된 External ID</small>
</div>
```

조직 계정 선택 시에도 Role 이름/External ID를 변경할 수 있게 하려면, 외부 계정 섹션 밖에 공통 필드로 배치하거나, 조직 계정에도 동일한 입력 필드를 추가해야 함.

### 2.2 레이어 2: Web UI (main.js)

**파일**: `/home/ec2-user/SCR/web/js/main.js` (S3 배포 버전)
**배포**: S3 업로드 + CloudFront 무효화

#### 변경 내용 A: startAudit() 함수

API 요청 body에 `roleName`과 `externalId` 추가:

```javascript
// 현재
const requestBody = {
    accountId: accountId,
    framework: framework,
    isExternal: isExternal,
    customerName: customerName,
    outputFormat: 'html json-ocsf'
};

// 변경 후
const roleName = document.getElementById('roleName')?.value || 'SaltwareCrossAccount';
const externalId = document.getElementById('externalId')?.value || 'REDACTED_EXTERNAL_ID';

const requestBody = {
    accountId: accountId,
    framework: framework,
    isExternal: isExternal,
    customerName: customerName,
    outputFormat: 'html json-ocsf',
    roleName: roleName,
    externalId: externalId
};
```

#### 변경 내용 B: CloudFormation 템플릿 생성 함수

`main.js` 내에 CloudFormation 템플릿을 생성하는 코드가 있으며, `RoleName: SaltwareCrossAccount`가 하드코딩되어 있음. 사용자가 입력한 Role 이름을 반영하도록 수정:

```javascript
// 현재 (약 line 1930)
RoleName: SaltwareCrossAccount

// 변경 후
const customRoleName = document.getElementById('roleName')?.value || 'SaltwareCrossAccount';
// 템플릿 내 RoleName을 customRoleName으로 동적 치환
```

### 2.3 레이어 3: Lambda (scr-ondemand-start-fargate)

**파일**: `/home/ec2-user/SCR/lambda-functions/scr-ondemand-start-fargate/lambda_function.py`
**배포**: zip 패키징 → `aws lambda update-function-code`

#### 변경 내용

body에서 `roleName`과 `externalId`를 추출하고 ECS 환경변수로 전달:

```python
# 기존 변수 추출 부분에 추가
role_name = body.get('roleName', 'SaltwareCrossAccount')
external_id = body.get('externalId', 'REDACTED_EXTERNAL_ID')

# ECS RunTask의 containerOverrides.environment에 추가
{'name': 'ROLE_NAME', 'value': role_name},
{'name': 'EXTERNAL_ID', 'value': external_id},
```

기본값을 지정하므로 기존 호출(roleName/externalId 미포함)과 하위 호환됨.

### 2.4 레이어 4: ECS 컨테이너 (entrypoint.sh + Docker 이미지)

**파일**: `/home/ec2-user/SCR/ecs/entrypoint.sh`
**배포**: Docker 빌드 → ECR 푸시

#### 변경 내용

스크립트 상단에 환경변수 기본값 설정 추가:

```bash
# 스크립트 상단 (환경변수 기본값)
ROLE_NAME="${ROLE_NAME:-SaltwareCrossAccount}"
EXTERNAL_ID="${EXTERNAL_ID:-REDACTED_EXTERNAL_ID}"

echo "Role Name: $ROLE_NAME"
echo "External ID: $EXTERNAL_ID"
```

하드코딩된 3곳 수정 (외부 계정 경로 1곳 + 조직 계정 경로 2곳):

```bash
# 변경 전 (3곳 모두 동일 패턴)
aws sts assume-role \
    --role-arn "arn:aws:iam::$ACCOUNT_ID:role/SaltwareCrossAccount" \
    --external-id "REDACTED_EXTERNAL_ID" \

# 변경 후
aws sts assume-role \
    --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
    --external-id "$EXTERNAL_ID" \
```

수정 대상 위치 (entrypoint.sh 기준):
1. **외부 계정 Step 3** (약 line 143): `arn:aws:iam::$ACCOUNT_ID:role/SaltwareCrossAccount` + `REDACTED_EXTERNAL_ID`
2. **조직 계정 Step 3** (약 line 218): 동일
3. **조직 계정 Fallback** (약 line 270): 동일

#### Docker 이미지 재빌드 및 배포

```bash
cd /home/ec2-user/SCR/ecs
docker build -t scr-fargate:latest .
docker tag scr-fargate:latest REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com/scr-fargate:latest
aws ecr get-login-password --region ap-northeast-2 | docker login --username AWS --password-stdin REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com
docker push REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com/scr-fargate:latest
```

**참고**: ECS Task Definition은 `prowler-fargate:latest` 태그를 참조하므로, 이미지 푸시 후 별도의 Task Definition 업데이트는 불필요. 다음 RunTask 호출 시 자동으로 최신 이미지를 사용.

---

## 3. 수정하지 않는 항목

아래 역할들은 Saltware 내부 인프라 역할이므로 사용자에게 노출하지 않음:

| 역할 | 이유 |
|------|------|
| `SAsystem-crossaccount-Role` (REDACTED_ACCOUNT_ID) | 내부 중계 역할, 고객이 알 필요 없음 |
| `crossaccount` (REDACTED_ACCOUNT_ID - Main Payer) | 조직 관리 계정 역할, 내부 인프라 |
| Secrets Manager `REDACTED_SECRET_NAME` | Fallback용 IAM User 키, 내부 보안 자산 |

---

## 4. 배포 순서

의존성을 고려한 배포 순서:

```
1. entrypoint.sh 수정 → Docker 빌드 → ECR 푸시 (가장 먼저, 이미지 준비)
2. Lambda 코드 수정 → Lambda 배포 (새 환경변수를 ECS에 전달하도록)
3. index.html + main.js 수정 → S3 업로드 → CloudFront 무효화 (마지막, UI 반영)
```

역순으로 배포하면 UI에서 새 필드를 보내지만 Lambda/ECS가 처리하지 못하는 상황이 발생할 수 있음. 단, Lambda와 entrypoint.sh 모두 기본값을 지정하므로 실제 장애는 발생하지 않음.

---

## 5. 테스트 시나리오

| 시나리오 | roleName | externalId | 예상 동작 |
|---------|----------|-----------|----------|
| 기존 방식 (필드 미입력) | 기본값 SaltwareCrossAccount | 기본값 REDACTED_EXTERNAL_ID | 기존과 동일하게 동작 |
| 커스텀 Role 이름 | CustomAuditRole | REDACTED_EXTERNAL_ID | 고객 계정의 CustomAuditRole로 assume |
| 커스텀 External ID | SaltwareCrossAccount | custom-ext-id | 커스텀 External ID로 assume |
| 둘 다 커스텀 | CustomAuditRole | custom-ext-id | 모두 커스텀 값으로 assume |
| 잘못된 Role 이름 | NonExistentRole | REDACTED_EXTERNAL_ID | Step 3 실패 → Fallback 또는 에러 |

---

## 6. DynamoDB 캐시 구조 개선 (2026-03-17 적용)

### 6.1 개요

기존 `scr-list-user-jobs` Lambda는 S3의 모든 `jobs/*/status.json`을 스캔하여 작업 목록을 반환했음. 작업 수 증가에 따른 응답 지연을 해결하기 위해 DynamoDB를 조회용 캐시로 추가.

- S3 원본은 유지 (Single Source of Truth)
- DynamoDB는 조회 성능 최적화용 캐시
- DynamoDB 실패 시 S3 fallback으로 자동 전환
- 최악의 경우 DynamoDB를 제거하고 원래 S3 방식으로 롤백 가능

### 6.2 DynamoDB 테이블

| 항목 | 값 |
|------|---|
| 테이블명 | `scr-job-metadata` |
| Partition Key | `username` (String) |
| Sort Key | `jobId` (String) |
| 과금 모드 | PAY_PER_REQUEST (On-Demand) |
| 리전 | ap-northeast-2 |

### 6.3 데이터 흐름

```
[스캔 시작]
  Lambda (scr-ondemand-start-fargate)
    → S3: jobs/{jobId}/status.json (STARTING)
    → DynamoDB: put_item (STARTING, progress=5)

[스캔 진행 중]
  entrypoint.sh (update_status 함수)
    → S3: status.json 업데이트 (RUNNING, progress 변동)
    → DynamoDB: 업데이트 안 함 (RUNNING은 빈번하므로 제외)

[스캔 완료]
  entrypoint.sh (직접 S3 업로드 후)
    → S3: status.json (COMPLETED, progress=100, resultFiles 포함)
    → DynamoDB: update_item (COMPLETED, progress=100)

[스캔 실패]
  entrypoint.sh (update_status 함수)
    → S3: status.json (FAILED)
    → DynamoDB: update_item (FAILED)

[스캔 종료 (수동)]
  Lambda (scr-terminate-scan)
    → S3: status.json (Terminated)
    → DynamoDB: update_item (Terminated)

[작업 삭제]
  Lambda (scr-delete-job)
    → S3: jobs/{jobId}/ 전체 삭제
    → DynamoDB: delete_item

[작업 목록 조회]
  Lambda (scr-list-user-jobs)
    → DynamoDB query (username 기준) 또는 scan (admin 전체)
    → 실패 시 S3 fallback
```

### 6.4 IAM 권한 변경

| Role | 추가된 권한 | 대상 리소스 |
|------|-----------|-----------|
| `scr-ecs-lambda-role` | PutItem, UpdateItem, DeleteItem, GetItem, Query | `scr-job-metadata` 테이블 |
| `scr-fargate-task-role` | UpdateItem | `scr-job-metadata` 테이블 |
| `scr-delete-job-role` | DeleteItem, S3 삭제, CloudWatch Logs | `scr-job-metadata` 테이블, `scr-results-saltware` 버킷 |

### 6.5 수정된 파일 목록

| 파일 | 변경 내용 |
|------|----------|
| `lambda-functions/scr-ondemand-start-fargate/lambda_function.py` | DynamoDB 초기 레코드 저장 (put_item) |
| `lambda-functions/scr-list-user-jobs/lambda_function.py` | DynamoDB 조회 + S3 fallback으로 전면 재작성 |
| `lambda-functions/scr-terminate-scan/lambda_function.py` | DynamoDB 상태 업데이트 추가 |
| `lambda-functions/scr-delete-job/lambda_function.py` | DynamoDB 레코드 삭제 추가 |
| `ecs/entrypoint.sh` | COMPLETED/FAILED 시 DynamoDB update-item 추가 |
| `web/js/main.js` | auditHistory 매핑 보완 (timestamp, resultFiles 등), viewJobDetails auditHistory 우선 조회 |

### 6.6 entrypoint.sh DynamoDB 업데이트 조건

`update_status` 함수 내에서 상태 변경 시점만 DynamoDB에 쓰기:

| 상태 | DynamoDB 업데이트 | 경로 |
|------|-----------------|------|
| STARTING | ✅ (Lambda에서 put_item) | scr-ondemand-start-fargate |
| RUNNING | ❌ (빈번한 진행률 업데이트이므로 제외) | update_status 함수 |
| COMPLETED | ✅ (S3 업로드 후 직접 update-item) | entrypoint.sh 마지막 부분 |
| FAILED | ✅ (update_status 함수 내 조건문) | update_status 함수 |
| Terminated | ✅ (Lambda에서 update_item) | scr-terminate-scan |

자격증명 처리: DynamoDB update-item 호출 시 서브셸에서 `unset AWS_*`로 고객 계정 자격증명을 제거하고 Task Role로 복원.

### 6.7 API Gateway 변경

| 리소스 | 변경 내용 |
|--------|----------|
| `/delete-job` | POST 메서드 추가 (기존 DELETE만 있었음). Lambda 프록시 통합 + invoke 권한 추가 |

### 6.8 백업 및 롤백

- 백업 위치: `/home/ec2-user/SCR/backup-20260317-1355/`
- ECR 이전 이미지 태그: `pre-dynamodb` (digest: `sha256:9e9316fb...`)
- IAM 정책 백업: 백업 디렉토리 내 `iam-*.json`
- 롤백 방법: DynamoDB 테이블 삭제 + 백업 파일 복원 + ECR `pre-dynamodb` 태그를 `latest`로 재태깅
