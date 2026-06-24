# SCR 점검 평가 판정 로직

> 작성일: 2026-05-14  
> 대상: Saltware SCR 프레임워크 (KISA ISMS-P 2023 Custom)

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

### 전체 546개 중 제외 9건

| # | Check ID | 제외 사유 |
|---|---|---|
| 1 | `account_security_questions_are_registered_in_the_aws_account` | [DEPRECATED] AWS 기능 폐기 |
| 2 | `cloudwatch_log_group_no_critical_pii_in_logs` | Prowler 미구현 (코드 없음) |
| 3~8 | `shield_advanced_protection_in_*` (6건) | Shield Advanced 유료 서비스 |
| 9 | `ssmincidents_enabled_with_plans` | SSM Incidents 유료 서비스 |

### 결과: 537개 점검 항목

- `scr_checklist.py`에 화이트리스트로 관리
- 파싱 시 화이트리스트에 없는 체크는 무시

---

## 3. 커스텀 심각도 (중요도 조정)

엑셀 기준 537개 항목의 심각도 분포:

| 심각도 | Prowler 원본 | **SCR 조정 후** |
|---|---:|---:|
| Critical | 58 | **103** |
| High | 121 | **158** |
| Medium | 295 | **228** |
| Low | 63 | **48** |
| **합계** | 537 | 537 |

- `custom_severity_kisa.py`에 546개 항목의 조정 심각도 매핑
- 대소문자 무시 매칭으로 적용

---

## 4. Prowler 결과 상태 (status_code)

Prowler가 각 체크를 실행한 후 부여하는 상태:

| status_code | 의미 | 설명 |
|---|---|---|
| **PASS** | 준수 | 해당 리소스가 보안 기준을 충족 |
| **FAIL** | 위반 | 해당 리소스가 보안 기준을 미충족 |
| **MANUAL** | 수동 확인 필요 | Prowler가 자동으로 판정할 수 없는 항목 |

### "자동 판정"이란?

```
자동 판정 = PASS 건수 + FAIL 건수
```

Prowler가 스스로 "준수/위반"을 판단한 건수. MANUAL은 제외.

---

## 5. 점검 성공/실패 판정 (COMPLETED vs FAILED)

### 판정 흐름

```
Cross-account 인증 성공
  ↓
사전 권한 검증 (Pre-flight Check) - 7개 핵심 API 호출
  ↓ 3개 이상 실패 → FAILED "고객 계정 Role 권한 부족 (X/7 API 차단)"
  ↓ 통과
  ↓
Prowler 실행 (537개 체크)
  ↓
결과 파일 존재 확인
  ↓ 없으면 → FAILED "결과 파일 생성 실패"
  ↓ 있으면
  ↓
사후 권한 부족 감지 로직 실행
  ↓
[조건 1] findings > 0 AND 자동 판정(PASS+FAIL) == 0
  → FAILED "Prowler가 자동 점검을 수행하지 못했습니다"
  ↓
[조건 2] AccessDenied >= 50 AND 자동 판정 < 30
  → FAILED "권한 부족 오류 다발"
  ↓
두 조건 모두 해당 없음
  → COMPLETED (정상)
```

### 5-1. 사전 권한 검증 (Pre-flight Check)

Prowler 537개 체크를 실행하기 전에 **7개 핵심 API**를 호출하여 권한 상태를 사전 확인.
광범위한 deny 정책(예: `saltware_custom_deny`)이 적용된 계정을 빠르게 탐지하여
50분 이상 실행 후 FAILED가 되는 사례를 방지함.

**검증 대상 API (7개):**

| # | API | 검증 영역 |
|---|---|---|
| 1 | `iam:ListAccountAliases` | IAM 기본 |
| 2 | `ec2:DescribeRegions` | EC2 / 리전 |
| 3 | `cloudtrail:DescribeTrails` | 감사 로깅 |
| 4 | `s3:ListAllMyBuckets` | S3 (Prowler 점검 비중 큼) |
| 5 | `lambda:ListFunctions` | Lambda |
| 6 | `rds:DescribeDBInstances` | RDS |
| 7 | `iam:GetAccountSummary` | IAM 계정 요약 |

**판정 기준: 3개 이상 실패 시 즉시 FAILED**
- 정상 계정 (SecurityAudit/ViewOnlyAccess): 7개 모두 PASS → 통과 (수 초)
- 광범위 deny 정책 적용 계정: 3개 이상 FAIL → 즉시 FAILED 처리 (수 초)

**왜 "3개 이상"인가?**
- 일부 계정은 SecurityAudit/ViewOnlyAccess가 아닌 **부분 권한**으로 운영됨
- 1~2개 API만 실패하는 경우는 정상 운영 가능 (Prowler가 해당 서비스만 누락)
- 3개 이상이 동시 실패 = SCP / deny 정책에 의한 광범위 차단 가능성 높음

**효과:**
- REDACTED_ACCOUNT_ID 케이스: 사전 검증에서 즉시 탐지 → 50분 → 수 초로 단축
- REDACTED_ACCOUNT_ID 케이스: 동일하게 즉시 탐지

### 왜 사후 감지 로직도 필요한가?

사전 검증 7개 API를 통과해도, Prowler 실행 중 **다른 서비스**에서 AccessDenied가
다발할 수 있음 (예: 사전 검증 API만 허용하고 나머지는 deny). 사후 감지 로직이
이러한 케이스를 잡아냄.

**"자동 판정 == 0"이 단독으로 FAILED를 만드는 이유:**
- 정상 계정은 리소스가 0개라도 **계정 수준 체크**(IAM 암호 정책, 루트 MFA, CloudTrail, GuardDuty 등)가 반드시 PASS 또는 FAIL을 반환
- 이런 체크만 해도 최소 30~50건의 자동 판정이 발생
- 자동 판정이 0건이라는 것은 **계정 수준 체크조차 실행 못 함 = 권한 부족**

**"AccessDenied >= 50 AND 자동 판정 < 30" 조건:**
- AccessDenied가 다수 발생했지만 일부 체크는 성공한 경우
- 두 조건이 **동시에** 만족해야 FAILED → 오탐 방지
- 리소스 없는 빈 계정: AccessDenied 0건 + 자동 판정 30~50건 → COMPLETED (정상)

### 오탐 가능성 분석

| 시나리오 | Pre-flight | AccessDenied | 자동 판정 | 결과 |
|---|---|---:|---:|---|
| 정상 계정 (리소스 많음) | 7/7 | 0 | 200~350 | ✅ COMPLETED |
| 정상 계정 (리소스 없음) | 7/7 | 0 | 30~50 | ✅ COMPLETED |
| 일부 서비스 권한 없음 | 6/7 또는 5/7 | 5~30 | 200+ | ✅ COMPLETED |
| 광범위 deny 정책 (REDACTED_ACCOUNT_ID 케이스) | ≤4/7 | - | - | ❌ FAILED (사전 차단, 수 초) |
| 권한 완전 부족 (REDACTED_ACCOUNT_ID 케이스) | 0/7 | - | - | ❌ FAILED (사전 차단, 수 초) |
| 사전 통과 후 다발 발생 | 5/7+ | 50+ | <30 | ❌ FAILED (사후 차단) |

---

## 6. 누락 체크 분류 (권한 부족 vs 리소스 없음)

COMPLETED 처리된 점검에서 537개 중 일부가 보고서에 나타나지 않을 수 있음.

### 누락 원인 2가지

| 원인 | 설명 | 구분 방법 |
|---|---|---|
| **리소스 없음** | 해당 서비스 리소스가 계정에 존재하지 않음 | 정상 (대부분) |
| **권한 부족** | AccessDenied로 해당 서비스 조회 불가 | 비정상 (조치 필요) |

### 분류 기준 (보수적 정책)

"권한 부족"으로 판정하는 조건 (**두 가지 모두 충족 시**):
1. 해당 서비스의 화이트리스트 체크가 **100% 누락** (하나도 보고서에 안 나타남)
2. Prowler 로그에 해당 서비스의 **AccessDenied가 기록됨**

→ 둘 다 만족하지 않으면 "리소스 없음"으로 분류 (오탐 방지)

### 데이터 흐름

```
[entrypoint.sh]
  prowler.log에서 AccessDenied 발생 서비스/API 추출
  → access-denied-meta.json 생성 (S3 업로드)

[scr-result-parser Lambda]
  화이트리스트(537) - 보고서 등장 체크 = 누락 체크
  + access-denied-meta.json 로드
  → 분류: permissionDenied / noResources
  → summary JSON에 missingChecks 필드 추가

[scr-report-generator Lambda]
  missingChecks.permissionDenied > 0 이면
  → 보고서에 ⚠️ 권한 부족 알림 표시 (토글, 기본 접힘)
  → 영향 서비스 및 누락 권한 목록 표시
```

---

## 7. 보고서 표시

### 정상 점검 (권한 부족 없음)

```
총 점검 항목 537 / 점검 대상 294
준수율: 72.4%
```

- 알림 없음

### 일부 권한 부족 있는 점검

```
총 점검 항목 537 / 점검 대상 294

⚠️ 일부 점검 항목 권한 부족
고객 계정 Role 권한 부족으로 35건의 점검 항목이 평가되지 못했습니다.
SecurityAudit + ViewOnlyAccess 정책 추가를 권장합니다.

[영향받은 서비스 및 누락 항목 보기] ▼
  AccessDenied 발생 서비스: waf, wellarchitected, workspaces
  누락된 권한:
    • waf:ListRules
    • waf:ListRuleGroups
    • wellarchitected:ListWorkloads
    • workspaces:DescribeWorkspaces
```

### 점검 비교 UI

비교 결과에 권한 부족 정보 별도 표시:
```
⚠️ 권한 부족으로 누락된 점검 항목
이전 점검: 35건 누락 · 최근 점검: 0건 누락
영향 서비스: waf, wellarchitected
```

---

## 8. 점검 비교 카테고리

두 점검 결과를 비교할 때 다음 카테고리로 분류:

| 카테고리 | 이전 → 현재 | 의미 |
|---|---|---|
| **신규 위반** | PASS → FAIL | 실제 보안 악화 |
| **해결된 위반** | FAIL → PASS | 실제 보안 개선 |
| **변동 없는 위반** | FAIL → FAIL | 미조치 항목 |
| **신규 평가 대상** | 없음 → PASS/FAIL | 신규 리소스 생성 |
| **평가 대상 제외** | PASS/FAIL → 없음 | 리소스 삭제 |
| **권한 부족 정보** | - | 누락 건수 비교 |

- "신규 평가 대상"과 "평가 대상 제외"는 기본 접힘 (토글)
- 권한 부족 정보는 0건이면 미표시

---

## 9. 관련 파일

| 파일 | 역할 |
|---|---|
| `SCR/ecs/entrypoint.sh` | Prowler 실행, 권한 부족 감지, access-denied-meta.json 생성 |
| `SCR/lambda-functions/scr-result-parser/lambda_function.py` | OCSF 파싱, 화이트리스트 필터, 누락 분류 |
| `SCR/lambda-functions/scr-result-parser/scr_checklist.py` | 537개 Check ID 화이트리스트 |
| `SCR/lambda-functions/scr-result-parser/custom_severity_kisa.py` | 커스텀 심각도 매핑 (546건) |
| `SCR/lambda-functions/scr-report-generator/lambda_function.py` | HTML 보고서 생성 |
| `SCR/lambda-functions/scr-report-generator/report-template.html` | 보고서 템플릿 (권한 부족 알림 포함) |
| `SCR/lambda-functions/scr-scan-compare/lambda_function.py` | 점검 비교 API |
| `SCR/scr-react/src/pages/Accounts.jsx` | 비교 UI (권한 부족 표시 포함) |
| `SCR/scr-react/src/pages/Dashboard.jsx` | 대시보드 (FAILED 메시지 표시) |

---

## 10. 고객 조치 가이드

점검이 FAILED 또는 권한 부족 알림이 표시될 경우:

### 권장 정책 추가

고객 계정의 `SaltwareCrossAccount` Role에 다음 AWS 관리형 정책 추가:

```
arn:aws:iam::aws:policy/SecurityAudit
arn:aws:iam::aws:policy/job-function/ViewOnlyAccess
```

### CloudFormation 템플릿

SCR 웹에서 제공하는 CloudFormation 템플릿으로 Role 생성 시 위 정책이 자동 포함됨.

### 부분 권한 부족 시

보고서의 "영향받은 서비스" 목록을 참고하여 해당 서비스 권한만 추가 가능:
- 예: WAF만 누락 → `waf:List*`, `waf:Get*` 권한 추가
