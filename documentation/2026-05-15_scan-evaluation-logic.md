# SCR 점검 평가 판정 로직

> 작성일: 2026-05-15 (개정)  
> 대상: Saltware SCR 프레임워크 (KISA ISMS-P 2023 Custom)  
> 변경 요약: **권한 부족 시 FAILED 처리 정책 → 보고서 표시 정책으로 전환**

---

## 1. 프레임워크 구분

| 프레임워크 | 코드명 | 파싱 | 보고서 |
|---|---|---|---|
| **솔트웨어 SCR** | `kisa_isms_p_2023_korean_aws_custom` | 537 화이트리스트 필터 + 커스텀 심각도 | SCR 보고서 생성 |
| 일반 KISA ISMS-P | `kisa_isms_p_2023_korean_aws` | 파싱 스킵 | Prowler 원본 파일만 제공 |

- 두 프레임워크 모두 Prowler는 동일한 `kisa_isms_p_2023_korean_aws` 프레임워크로 실행 (546개 체크 호출)
- 차이는 **파싱/보고서 생성 단계**에서 발생

---

## 2. 점검 항목 수 (546 → 537)

전체 546개 중 9건 제외:

| 분류 | 사유 |
|---|---|
| 1건 | DEPRECATED (`account_security_questions_are_registered_in_the_aws_account`) |
| 1건 | Prowler 미구현 (`cloudwatch_log_group_no_critical_pii_in_logs`) |
| 6건 | Shield Advanced 유료 서비스 |
| 1건 | SSM Incidents 유료 서비스 |

→ `scr_checklist.py`에 537개 화이트리스트 관리

---

## 3. 커스텀 심각도

| 심각도 | Prowler 원본 | SCR 조정 후 |
|---|---:|---:|
| Critical | 58 | **103** |
| High | 121 | **158** |
| Medium | 295 | **228** |
| Low | 63 | **48** |
| 합계 | 537 | 537 |

`custom_severity_kisa.py`에 매핑

---

## 4. 점검 성공/실패 판정 (개정)

### 4-1. 새로운 정책: "권한 부족은 FAILED가 아닌 보고서 표시"

이전에는 사전/사후 권한 검증으로 FAILED 처리했으나, 다음 이유로 정책을 변경:

1. **고객마다 적용된 Deny 정책이 다양**하여 사전 검증 항목을 매번 추가하는 것은 비효율적
2. **부분 점검 결과라도 고객에게 가치 있음**: 95% 정상 점검된 결과를 0%로 만드는 것보다 95% + 5% 누락 표시가 합리적
3. **운영 부담 감소**: 새 Deny 정책이 등장해도 코드 수정 없이 자동으로 보고서에 누락 항목 표시

### 4-2. FAILED 판정 기준 (축소)

다음 경우만 FAILED 처리:

| 단계 | FAILED 조건 |
|---|---|
| Cross-account 인증 | Role assume 실패 (3단계 체이닝 모두 실패) |
| Prowler 실행 | 비정상 종료 (Exit Code 0/3 외) |
| 결과 파일 | 결과 파일 자체가 생성되지 않음 |
| 빈 결과 | OCSF JSON에 findings 0건 (Prowler가 아예 실행 못 함) |
| 사용자 중지 | Terminated 상태 |

권한 부족(AccessDenied)은 **FAILED 사유가 아님**.

### 4-3. 점검 시간 단축

광범위 Deny 정책 적용 계정에서 Prowler 점검 시간이 50분+ 소요되는 문제는
`AWS_MAX_ATTEMPTS=2` 환경변수로 boto3 재시도 횟수를 제한하여 해결:

| 설정 | 예상 시간 (Lambda 50개 계정) |
|---|---|
| 기존 (3 attempts, adaptive) | 약 50분 |
| **현재 (AWS_MAX_ATTEMPTS=2, standard)** | **약 25분** |

---

## 5. Prowler 결과 상태 (status_code)

| status_code | 의미 |
|---|---|
| **PASS** | 준수 |
| **FAIL** | 위반 |
| **MANUAL** | 수동 확인 필요 |

**자동 판정 = PASS + FAIL**

---

## 6. 누락 체크 분류 (권한 부족 vs 리소스 없음)

### 분류 정책 (완화)

기존 보수적 정책에서 **완화 정책**으로 변경:

| 항목 | 이전 (보수적) | 현재 (완화) |
|---|---|---|
| permissionDenied 판정 | 서비스 100% 누락 + AccessDenied 발생 | **AccessDenied 발생 서비스의 누락 체크 모두** |
| 효과 | 누락 표시 적음 (오탐 우려) | 누락 표시 많음 (고객에게 명확하게 알림) |

### 데이터 흐름

```
[entrypoint.sh]
  prowler.log에서 AccessDenied 발생 서비스/API 추출
  → access-denied-meta.json 생성 (S3 업로드)

[scr-result-parser Lambda]
  화이트리스트(537) - 보고서 등장 체크 = 누락 체크
  + access-denied-meta.json 로드
  → AccessDenied 서비스의 누락 체크는 모두 permissionDenied로 분류
  → summary JSON에 missingChecks 필드 추가

[scr-report-generator Lambda]
  missingChecks.permissionDenied > 0 이면
  → 보고서 상단에 ⚠️ 권한 부족 알림 박스 표시 (강조 색상, 기본 펼침)
  → 영향 서비스 + 누락 점검 항목 ID 전체 + 차단 API 목록
```

---

## 7. 보고서 표시 (강화)

### 정상 점검 (권한 부족 없음)
- 알림 없음
- 기존 KPI 카드, 차트, 위반 목록 그대로

### 권한 부족 발생 점검
보고서 상단에 **빨간색 강조 박스** 표시:

```
⚠️ 권한 부족으로 평가되지 못한 점검 항목 안내

고객 계정 Role 권한 부족으로 35건의 점검 항목이 평가되지 못했습니다.
해당 항목은 보안 위반 여부를 판정할 수 없으므로 보고서 결과에 포함되지 
않았습니다. 정확한 점검을 위해 SecurityAudit + ViewOnlyAccess 정책 추가
를 권장합니다.

AccessDenied 발생 서비스: lambda  codebuild  logs

▼ 평가되지 못한 점검 항목 전체 목록 (35건)  [기본 펼침]
  • awslambda_function_inside_vpc
  • awslambda_function_invoke_api_operations_cloudtrail_logging_enabled
  • awslambda_function_no_secrets_in_code
  ... (전체 ID 표시)

▶ 차단된 AWS API 목록 (상위 30개)  [기본 접힘]
```

---

## 8. 점검 비교 카테고리

| 카테고리 | 이전 → 현재 | 의미 |
|---|---|---|
| **신규 위반** | PASS → FAIL | 실제 보안 악화 |
| **해결된 위반** | FAIL → PASS | 실제 보안 개선 |
| **변동 없는 위반** | FAIL → FAIL | 미조치 항목 |
| **신규 평가 대상** | 없음 → PASS/FAIL | 신규 리소스 생성 |
| **평가 대상 제외** | PASS/FAIL → 없음 | 리소스 삭제 |
| **권한 부족 정보** | - | 누락 건수 비교 |

---

## 9. 관련 파일

| 파일 | 역할 |
|---|---|
| `SCR/ecs/entrypoint.sh` | Prowler 실행, AccessDenied 메타데이터 추출 (FAILED 로직 제거됨) |
| `SCR/lambda-functions/scr-result-parser/lambda_function.py` | OCSF 파싱, 화이트리스트 필터, 누락 분류 (완화 정책) |
| `SCR/lambda-functions/scr-result-parser/scr_checklist.py` | 537개 Check ID 화이트리스트 |
| `SCR/lambda-functions/scr-report-generator/report-template.html` | 보고서 (권한 부족 알림 강화) |
| `SCR/lambda-functions/scr-scan-compare/lambda_function.py` | 점검 비교 API |

---

## 10. REDACTED_ACCOUNT_ID (saltware_custom_deny) 케이스 동작

`saltware_custom_deny` 정책 4개 Sid 분석:

| Sid | Prowler 영향 | 대상 체크 |
|---|---|---|
| DenyDataContentAccess | ❌ 영향 없음 | (없음) |
| DenySecretsAndCredentials | ⚠️ Glue 일부 | glue_*  |
| **DenyCodeAndArtifactAccess** | 🔴 **주 원인** | awslambda_* (9건), codebuild_* (5건) |
| DenyLogAndExecutionData | ⚠️ CloudWatch | cloudwatch_log_group_no_secrets_in_logs |

### 새 정책 적용 후 동작 흐름

```
1. Cross-account 인증 성공
2. AWS_MAX_ATTEMPTS=2 설정으로 Prowler 실행 (약 25분 소요)
3. Lambda/CodeBuild 등 AccessDenied 다수 발생
4. Prowler 정상 종료 (537 - 약 16개 = 521개 PASS/FAIL 결과)
5. AccessDenied 메타데이터 추출 → access-denied-meta.json 생성
6. parser: missingChecks.permissionDenied = 16개로 분류
7. report-generator: 보고서 상단에 권한 부족 알림 표시
8. 최종 상태: COMPLETED
```

→ **고객은 521개 점검 결과 + 16개 권한 부족 항목 안내를 모두 받음**

---

## 11. 고객 조치 가이드

권한 부족 알림이 보고서에 표시될 경우:

**권장 정책 추가:**
```
arn:aws:iam::aws:policy/SecurityAudit
arn:aws:iam::aws:policy/job-function/ViewOnlyAccess
```

**부분 권한 부족 시:**  
보고서의 "AccessDenied 발생 서비스"와 "차단된 AWS API 목록"을 참고하여
필요한 권한만 추가 가능.
