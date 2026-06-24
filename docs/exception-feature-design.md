# SCR 예외처리 기능 설계 및 구현 현황

## 1. 기능 개요

SCR 점검 결과 보고서에서 불필요한 위반 항목(개발/테스트 리소스 등)을 "예외"로 등록하고, 다음 점검 시 해당 항목을 위반 카운트에서 제외하여 보고서의 정확도를 높이는 기능.

---

## 2. 동작 흐름

```
[1차 점검]
  Prowler 스캔 → CSV → parse_csv_to_summary.py
  → 보고서 생성 (예외 없음, 모든 FAIL 표시)
  → 고객에게 HTML 보고서 전달

[고객 예외 요청]
  고객이 HTML 보고서에서:
  → 위반 리소스 체크박스 선택 또는 "항목 전체 예외" 체크
  → 사유 입력
  → [예외 목록 저장] 버튼 → JSON 파일 다운로드
  → 솔트웨어 담당자에게 JSON 파일 전달

[담당자 예외 등록]
  SCR 웹 → Accounts → 해당 계정 → "예외 관리" 섹션
  → JSON 파일 업로드 → DynamoDB에 저장

[2차 점검]
  Prowler 스캔 → CSV → parse_csv_to_summary.py
  → DynamoDB에서 해당 계정의 예외 목록 로드
  → FAIL 리소스 중 예외 매칭 → EXCEPTION으로 재분류
  → 보고서에 위반(FAIL) / 예외(EXCEPTION) 구분 표시
  → 위반 카운트에서 예외 제외
```

---

## 3. 예외 처리 레벨

| 레벨 | type | resourceArn | 동작 | 사용 예시 |
|------|------|-------------|------|----------|
| 평가 항목 전체 | `ALL` | `*` | 해당 체크의 모든 FAIL을 EXCEPTION 처리 | "22번 포트 오픈 금지" 항목 자체를 개발 계정에서 무시 |
| 패턴 매칭 | `PATTERN` | `arn:aws:ecs:*:*:task-definition/dev-*` | ARN 패턴(fnmatch)에 매칭되는 리소스만 EXCEPTION | dev- 접두사 ECS Task 일괄 예외 |
| 개별 리소스 | `RESOURCE` | `arn:aws:ec2:...:sg-REDACTED` | 정확히 해당 리소스만 EXCEPTION | 특정 보안그룹 1개만 예외 |

### 매칭 우선순위
1. `ALL` (항목 전체) → 즉시 EXCEPTION
2. `PATTERN` (패턴) → fnmatch 매칭 시 EXCEPTION
3. `RESOURCE` (개별) → 정확 일치 시 EXCEPTION

---

## 4. 데이터 모델

### DynamoDB 테이블: `dev-scr-exceptions`

| 필드 | 타입 | 설명 |
|------|------|------|
| `accountId` (PK) | String | AWS 계정 ID |
| `exceptionKey` (SK) | String | `{checkId}#{type}#{resourceArn}` |
| `checkId` | String | Prowler 체크 ID |
| `type` | String | ALL / PATTERN / RESOURCE |
| `resourceArn` | String | `*` 또는 패턴 또는 정확한 ARN |
| `reason` | String | 예외 사유 |
| `createdBy` | String | 등록자 username |
| `createdAt` | String | 등록 시간 (ISO 8601) |
| `source` | String | `report-upload` 또는 `manual` |
| `originalMarkedAt` | String | 고객이 보고서에서 체크한 시간 |

---

## 5. 보고서 HTML 예외처리 UI

### 각 위반 체크 항목에 표시되는 UI

```
┌─────────────────────────────────────────────────────────────┐
│ ⚙️ 예외처리 옵션                                           │
│                                                             │
│ ☐ 이 평가 항목 전체 예외처리 (위반 423건 모두 예외)          │
│                                                             │
│ [100건 초과 시만 표시]                                      │
│ 📐 패턴으로 예외: [arn:aws:ecs:*:*:task-definition/dev-*  ] │
│    ARN 패턴으로 대량 리소스를 일괄 예외처리 (* 와일드카드)    │
│                                                             │
│ 예외 사유: [_________________________________________]      │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│ ☐ sg-REDACTED (ap-northeast-2)                              │
│   arn:aws:ec2:ap-northeast-2:...:security-group/sg-REDACTED │
│ ☐ sg-REDACTED (ap-northeast-2)                              │
│   arn:aws:ec2:ap-northeast-2:...:security-group/sg-REDACTED │
│ ...                                                         │
└─────────────────────────────────────────────────────────────┘
```

### 플로팅 내보내기 바 (하단 고정)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ ⚠️ 예외처리: 위반 항목 중 불필요한 항목을 선택 후      [📥 예외 목록 저장]  │
│    저장하여 담당자에게 전달해주세요.                    (3건 선택됨)         │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 동작
- "항목 전체 예외" 체크 시 → 하위 개별 체크박스 모두 선택 + 비활성화
- 항목별 사유 입력란 → 해당 항목의 예외에만 사유 적용
- 패턴 입력 → 100건 초과(truncated) 체크 항목에서만 노출
- [예외 목록 저장] 클릭 → JSON 파일 다운로드

### 내보내기 JSON 형식

```json
{
  "accountId": "REDACTED_ACCOUNT_ID",
  "jobId": "20260609-silim-REDACTED_ACCOUNT_ID-a7f7d56e",
  "exportedAt": "2026-06-09T06:00:00Z",
  "exceptions": [
    {
      "checkId": "ec2_securitygroup_allow_ingress_from_internet_to_any_port",
      "type": "ALL",
      "resourceArn": "*",
      "reason": "개발 계정이라 22번 포트 전체 예외",
      "markedAt": "2026-06-09T06:00:09Z"
    },
    {
      "checkId": "s3_bucket_object_versioning",
      "type": "PATTERN",
      "resourceArn": "arn:aws:s3:::dev-*",
      "reason": "개발용 버킷은 버저닝 불필요",
      "markedAt": "2026-06-09T06:00:15Z"
    },
    {
      "checkId": "ec2_networkacl_allow_ingress_any_port",
      "type": "RESOURCE",
      "resourceArn": "arn:aws:ec2:ap-northeast-2:REDACTED_ACCOUNT_ID:network-acl/acl-03403fbecfbca3d2c",
      "reason": "기본 ACL 예외",
      "markedAt": "2026-06-09T06:00:20Z"
    }
  ]
}
```

---

## 6. 백엔드 처리 (parse_csv_to_summary.py)

### 예외 로드

```python
def load_exceptions(account_id):
    """DynamoDB에서 해당 계정의 예외 목록을 로드"""
    ddb = boto3.resource('dynamodb', region_name=REGION)
    table = ddb.Table('dev-scr-exceptions')  # 환경별 테이블명
    response = table.query(
        KeyConditionExpression=Key('accountId').eq(account_id)
    )
    return response.get('Items', [])
```

### 예외 매칭

```python
def is_exception(check_id, resource_arn, exceptions):
    """리소스가 예외 대상인지 판단"""
    for exc in exceptions:
        if exc['checkId'] != check_id:
            continue
        if exc['type'] == 'ALL' and exc['resourceArn'] == '*':
            return True
        elif exc['type'] == 'PATTERN':
            if fnmatch.fnmatch(resource_arn, exc['resourceArn']):
                return True
        elif exc['type'] == 'RESOURCE':
            if resource_arn == exc['resourceArn']:
                return True
    return False
```

### CSV 파싱 시 적용

```python
# FAIL 분기에서
if exceptions and is_exception(check_id, resource_arn, exceptions):
    checks[check_id]['exception_count'] += 1
    checks[check_id]['exception_resources'].append(resource_info)
else:
    checks[check_id]['failed_count'] += 1
    checks[check_id]['status'] = 'FAIL'
    checks[check_id]['failed_resources'].append(resource_info)
```

---

## 7. API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/exceptions/{accountId}` | 계정별 예외 목록 조회 |
| POST | `/exceptions/{accountId}` | 예외 등록 (단건/배열) |
| POST | `/exceptions/{accountId}/upload` | JSON 파일 업로드 (고객 보고서에서 내보낸 파일) |
| DELETE | `/exceptions/{accountId}` | 예외 삭제 (body에 exceptionKey) |

### Lambda: `dev-scr-exception-management`
- Runtime: Python 3.12
- Role: `dev-scr-ecs-lambda-role` (DynamoDB CRUD 권한 포함)

---

## 8. 프론트엔드 (Accounts 페이지)

### 예외 관리 섹션
- 계정 선택 시 예외 목록 자동 로드
- JSON 파일 업로드 버튼
- 등록된 예외 목록 표시 (type 배지 + checkId + ARN + 사유)
- 개별 삭제 버튼 (×)

---

## 9. 현재 구현 상태 (개발 환경)

| 구성 요소 | 상태 | 비고 |
|-----------|------|------|
| DynamoDB 테이블 (`dev-scr-exceptions`) | ✅ 생성 완료 | PAY_PER_REQUEST |
| Lambda (`dev-scr-exception-management`) | ✅ 배포 완료 | CRUD API |
| API Gateway (`/exceptions/{accountId}`, `/upload`) | ✅ 배포 완료 | |
| Fargate Task Role 권한 | ✅ 추가 완료 | dynamodb:Query, GetItem |
| report-template.html (예외 체크박스 UI) | ✅ 반영 완료 | 항목 전체 + 패턴 + 개별 + 사유 |
| parse_csv_to_summary.py (예외 매칭 로직) | ✅ 반영 완료 | load_exceptions + is_exception |
| ECR 이미지 (개발) | ✅ 푸시 완료 | |
| 프론트엔드 Accounts (업로드/목록/삭제) | ✅ 배포 완료 | |
| guide_links.json (솔트웨어 조치 가이드) | ✅ 추가 완료 | 103개 Notion URL |

---

## 10. 운영 배포 시 필요 작업

| 단계 | 작업 | 예상 소요 |
|------|------|----------|
| 1 | DynamoDB `scr-exceptions` 테이블 생성 | 1분 |
| 2 | Lambda `scr-exception-management` 생성 | 5분 |
| 3 | API Gateway에 `/exceptions` 엔드포인트 추가 | 10분 |
| 4 | `scr-ecs-lambda-role`에 SQS/예외 DynamoDB 권한 추가 | 2분 |
| 5 | Fargate Task Role (`scr-fargate-task-role`)에 예외 DynamoDB Query 권한 추가 | 2분 |
| 6 | ECR 이미지 빌드 & 푸시 (이미 guide_links + 예외 로직 포함) | 5분 |
| 7 | 프론트엔드 빌드 (`VITE_ENV=prod`) & S3 배포 & CloudFront 무효화 | 3분 |

---

## 11. 미구현 / 향후 개선 사항

### 보고서 내 예외 표시
- 현재: 예외된 리소스는 보고서에서 **완전히 제외됨** (FAIL 카운트에서 빠짐)
- 향후: 보고서에 "예외" 섹션을 별도 추가하여 `EXCEPTION` 상태 리소스 목록과 사유를 표시

### Accounts 대시보드 예외 표현
- 방안 A: 스캔 요약에 `준수: 450 | 위반: 80 | 예외: 7` 표시
- 방안 B: 준수율에 `84.9% (예외 7건 제외 시 82.3%)` 주석
- 방안 C: 비교 분석에서 `위반 -5건 (실제 개선 -3, 예외 처리 -2)` 구분

### 예외 만료
- `expiresAt` 필드 추가 → 기간 만료 시 자동으로 예외 해제

### 예외 이력 관리
- 예외 등록/삭제 이력을 별도 로그 테이블에 기록
- 감사(Audit) 추적용

### 비교 분석 시 예외 처리
- 예외로 인한 위반 감소와 실제 조치로 인한 위반 감소를 구분 표시

---

## 12. 롤백 방법

```bash
# 1. 개발 환경 예외 기능 비활성화 (코드 롤백)
cp /home/ec2-user/SCR/.backup-exception-feature/parse_csv_to_summary.py /home/ec2-user/SCR/dev-deploy/
cp /home/ec2-user/SCR/.backup-exception-feature/report-template.html /home/ec2-user/SCR/dev-deploy/

# 2. Docker 이미지 재빌드 & 푸시
docker build -t dev-prowler-fargate:latest /home/ec2-user/SCR/dev-deploy/ -f /home/ec2-user/SCR/dev-deploy/Dockerfile.dev
docker push REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com/dev-prowler-fargate:latest

# 3. DynamoDB 테이블은 유지 (데이터 보존, 기능만 비활성화)
# 또는 완전 삭제:
aws dynamodb delete-table --table-name dev-scr-exceptions --region ap-northeast-2

# 4. Lambda 삭제 (선택)
aws lambda delete-function --function-name dev-scr-exception-management --region ap-northeast-2
```

---

## 13. 테스트 검증 항목

| 테스트 | 방법 | 기대 결과 |
|--------|------|----------|
| 예외 없이 점검 | 예외 0건 상태로 스캔 | 모든 FAIL 그대로 표시 |
| 항목 전체 예외 (ALL) | checkId에 ALL 예외 등록 후 스캔 | 해당 체크의 모든 FAIL → EXCEPTION |
| 개별 리소스 예외 (RESOURCE) | 특정 ARN 예외 등록 후 스캔 | 해당 ARN만 EXCEPTION, 나머지 FAIL 유지 |
| 패턴 예외 (PATTERN) | `arn:aws:s3:::dev-*` 등록 후 스캔 | dev- 접두사 버킷만 EXCEPTION |
| 예외 삭제 후 스캔 | 예외 삭제 → 재스캔 | 다시 FAIL로 복원 |
| JSON 파일 업로드 | 보고서에서 내보낸 JSON 업로드 | DynamoDB에 정상 저장 |
| 보고서 체크박스 | HTML에서 체크 + 저장 | JSON에 정확한 checkId/ARN 포함 |
