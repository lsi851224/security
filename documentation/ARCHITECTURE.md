# Prowler 보안 점검 자동화 시스템 아키텍처

## 📋 시스템 개요

AWS 계정의 보안 점검을 자동화하고, KISA ISMS-P 프레임워크 기반의 한글 보고서를 자동 생성하는 완전 자동화 시스템입니다.

## 🏗️ 전체 아키텍처

```
┌─────────────────────────────────────────────────────────────────────┐
│                          웹 인터페이스                                │
│                    (사용자가 스캔 시작)                               │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Lambda: prowler-ondemand-start                     │
│  - EC2 인스턴스 시작                                                  │
│  - User Data 스크립트 주입                                            │
│  - 초기 상태 S3 업로드                                                │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      EC2 인스턴스 (t3.medium)                        │
│  AMI: prowler-optimized-final (Prowler 사전 설치)                   │
│                                                                       │
│  1. Cross-Account Role Assume                                        │
│  2. Prowler 스캔 실행 (KISA ISMS-P 546개 항목)                      │
│  3. 진행 상태 S3 업데이트 (10초마다)                                  │
│  4. 결과 파일 S3 업로드                                               │
│  5. 자동 종료 (성공/실패 모두)                                        │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    S3: scr-results-saltware                          │
│  jobs/{job-id}/                                                      │
│    ├── status.json (진행 상태)                                       │
│    └── results/                                                      │
│        └── prowler-output-*.ocsf.json (원본 결과)                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ S3 Event Trigger (.ocsf.json 생성)
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Lambda: prowler-result-parser                      │
│  - OCSF JSON 파싱 (14,009개 레코드 → 260개 항목)                    │
│  - 메타데이터 통합 (578개 항목 정보)                                 │
│  - 한글 번역 적용 (263개 항목)                                       │
│  - 리소스 이름 명확화 (N/A → 계정 레벨 설정/리소스 ID)              │
│  - Summary JSON 생성                                                 │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ Lambda 직접 호출
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 Lambda: prowler-report-generator                     │
│  - Summary JSON 읽기                                                 │
│  - Jinja2 템플릿 렌더링                                              │
│  - Chart.js 차트 생성                                                │
│  - HTML 보고서 생성                                                  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    S3: scr-results-saltware                          │
│  jobs/{job-id}/                                                      │
│    ├── prowler-summary-{job-id}.json (요약, 4.7MB)                  │
│    └── report-{job-id}.html (보고서, 171KB)                         │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Lambda: prowler-check-status                       │
│  - 웹 인터페이스에서 진행 상태 조회                                  │
│  - 완료 시 Report 다운로드 링크 제공                                 │
└─────────────────────────────────────────────────────────────────────┘
```

## 🔧 주요 컴포넌트

### 1. Lambda: prowler-ondemand-start
**역할**: 스캔 시작 및 EC2 인스턴스 생성

**주요 기능**:
- EC2 인스턴스 시작 (AMI: ami-0873db974954f5b70)
- User Data 스크립트 주입
- 초기 상태 JSON 생성 및 S3 업로드
- Job ID 생성 및 태그 설정

**환경**:
- Runtime: Python 3.9
- Memory: 256MB
- Timeout: 60초

**User Data 스크립트 주요 로직**:
```bash
1. Prowler 가상환경 확인 (/opt/prowler-venv)
2. Cross-Account Role Assume
3. Prowler 스캔 실행
4. 진행 상태 업데이트 (10초마다, XXX/546 표시)
5. 결과 S3 업로드
6. 인스턴스 자동 종료 (성공/실패 모두)
```

### 2. Lambda: prowler-result-parser
**역할**: OCSF JSON 파싱 및 요약 생성

**주요 기능**:
- 14,009개 리소스 레코드를 260개 점검 항목으로 집계
- 메타데이터 통합 (578개 항목 정보)
- 한글 번역 적용 (263개 항목)
- 리소스 이름 명확화
  - N/A → "계정 레벨 설정" (ARN 없는 경우)
  - N/A → "INSTANCE: i-xxxxx" (Name 태그 없는 경우)
- AWS 서비스명 공식 명칭 변환 (77개 서비스)
- Summary JSON 생성 및 S3 업로드
- 보고서 생성 Lambda 직접 호출

**환경**:
- Runtime: Python 3.12
- Memory: 1024MB
- Timeout: 5분
- 패키지 크기: 104KB

**포함 파일**:
- `lambda_function.py`: 메인 로직
- `descriptions_kr.py`: 263개 한글 번역
- `metadata.py`: 578개 메타데이터 (제목, 설명, 권장사항)

### 3. Lambda: prowler-report-generator
**역할**: HTML 보고서 생성

**주요 기능**:
- Summary JSON 읽기
- Jinja2 템플릿 렌더링
- Chart.js 기반 시각화
  - 도넛 차트: 적합/부적합 비율
  - 막대 차트: 심각도별 현황
- 5개 섹션 보고서 생성
  1. 종합 평가
  2. 심각도별 현황
  3. 서비스별 현황
  4. 주요 발견 사항 (Critical & High)
  5. 전체 점검 결과

**환경**:
- Runtime: Python 3.12
- Memory: 512MB
- Timeout: 3분
- 패키지 크기: 348KB (Jinja2 포함)

### 4. Lambda: prowler-check-status
**역할**: 진행 상태 조회 및 결과 제공

**주요 기능**:
- S3에서 status.json 읽기
- 인스턴스 상태 확인 (종료 시 자동 완료 처리)
- 완료 시 Report 파일 Pre-signed URL 생성
- 웹 인터페이스에 상태 반환

**환경**:
- Runtime: Python 3.9
- Memory: 256MB
- Timeout: 30초

### 5. Lambda: prowler-terminate-scan
**역할**: 진행 중인 스캔 중단

**설명**: 진행 중인 Prowler 스캔을 중단. EC2 인스턴스를 종료하고 S3 status.json을 Terminated 상태로 업데이트. 스캔 소유자 또는 관리자만 중단 가능.

**주요 기능**:
- JWT 토큰에서 사용자 정보 추출 (cognito:username, cognito:groups)
- 권한 검증: 스캔 소유자 또는 admin 그룹 멤버만 허용
- EC2 인스턴스 종료 (JobId 태그로 검색)
- S3 status.json을 Terminated 상태로 업데이트
- 인스턴스가 이미 종료된 경우에도 status.json 업데이트

**환경**:
- Runtime: Python 3.12
- Memory: 256MB
- Timeout: 30초

**권한**:
- ec2:DescribeInstances
- ec2:TerminateInstances
- s3:GetObject
- s3:PutObject

**API 엔드포인트**: POST /terminate-scan

자세한 내용은 [../docs/terminate-scan-feature.md](../docs/terminate-scan-feature.md) 참조

## 📊 데이터 플로우

### 1. 스캔 시작
```
웹 → prowler-ondemand-start → EC2 시작 → status.json (STARTING)
```

### 2. 스캔 진행
```
EC2 → Prowler 실행 → status.json 업데이트 (10초마다)
    → "스캔 중: 150 / 546 체크 완료"
```

### 3. 결과 생성
```
EC2 → S3 업로드 (.ocsf.json)
    → S3 Event Trigger
    → prowler-result-parser
    → prowler-summary-{job-id}.json
    → prowler-report-generator (직접 호출)
    → report-{job-id}.html
```

### 4. 완료
```
EC2 → status.json (COMPLETED) → 인스턴스 종료
웹 → prowler-check-status → Report 다운로드 링크 제공
```

## 🔐 IAM 권한

### prowler-ec2-task-role (EC2 인스턴스)
```json
{
  "S3": ["s3:GetObject", "s3:PutObject", "s3:ListBucket"],
  "STS": ["sts:AssumeRole"],
  "EC2": ["ec2:TerminateInstances"],
  "SSM": ["ssm:*"] // AmazonSSMManagedInstanceCore
}
```

**조건**:
- EC2 종료: `ec2:ResourceTag/Purpose = "Prowler-OnDemand"`만 허용

### prowler-result-parser-role
```json
{
  "S3": [
    "s3:GetObject (jobs/*/results/*.json)",
    "s3:PutObject (jobs/*/*.json, jobs/*/*.html)"
  ],
  "Lambda": ["lambda:InvokeFunction (prowler-report-generator)"]
}
```

### prowler-report-generator-role
```json
{
  "S3": [
    "s3:GetObject (jobs/*/*.json)",
    "s3:PutObject (jobs/*/*.html)"
  ]
}
```

## 📈 성능 지표

### 처리 시간
- Prowler 스캔: 약 18분 (260개 항목)
- 파싱: 약 7초 (14,009개 레코드 → 260개 항목)
- 보고서 생성: 약 2초
- **총 소요 시간**: 약 18분 10초

### 비용
- EC2 (t3.medium): $0.0416/시간 × 0.3시간 = $0.0125
- Lambda 실행: $0.0001 미만
- S3 저장: 무시 가능
- **점검당 총 비용**: 약 $0.013

### 파일 크기
- OCSF JSON (원본): 124MB
- Summary JSON: 4.7MB
- HTML Report: 171KB

## 🎯 주요 기능

### 1. 완전 자동화
- 스캔 시작 → 파싱 → 보고서 생성 → 인스턴스 종료
- 사용자 개입 없이 전체 프로세스 자동 실행

### 2. 한글화
- 263개 항목 한글 번역 (AWS Translate 사용)
- AWS 서비스명 공식 한글 명칭 사용
- 한글 보고서 자동 생성

### 3. 리소스 이름 명확화
- "N/A" → "계정 레벨 설정" (계정 설정 항목)
- "N/A" → "INSTANCE: i-xxxxx" (Name 태그 없는 리소스)

### 4. 진행 상태 표시
- 실시간 진행률: "150 / 546 체크 완료"
- KISA 프레임워크 전체 546개 기준

### 5. 실패 처리
- 5가지 실패 시나리오 감지
- 자동 인스턴스 종료
- 상태 업데이트 및 알림

### 6. 보고서 품질
- Chart.js 기반 시각화
- 5개 섹션 상세 보고서
- 주요 발견 사항에 설명 + 권장사항 포함

## 🔄 업데이트 이력

### 2026-01-23
- ✅ 메타데이터 통합 (578개 항목)
- ✅ 한글 번역 완료 (263개 항목)
- ✅ 리소스 이름 명확화
- ✅ 진행 상태 546개 표시
- ✅ 실패 시 인스턴스 자동 종료
- ✅ Report 파일만 다운로드 제공
- ✅ EC2 자동 종료 권한 추가

## 📝 참고 사항

### KISA ISMS-P 프레임워크
- 정의된 체크 항목: 546개
- 실제 스캔 항목: 260개 정도 (리소스 존재 여부에 따라 변동)
- 구현되지 않은 항목: 1개 (`cloudwatch_log_group_no_critical_pii_in_logs`)

### AMI 정보
- AMI ID: ami-0873db974954f5b70
- Name: prowler-optimized-final
- Prowler 버전: 5.16.1 (가상환경 사전 설치)
- 경로: `/opt/prowler-venv/bin/prowler`

### S3 버킷 구조
```
scr-results-saltware/
└── jobs/
    └── {job-id}/
        ├── status.json
        ├── prowler-summary-{job-id}.json
        ├── report-{job-id}.html
        └── results/
            ├── prowler-output-*.ocsf.json
            ├── prowler-output-*.html
            └── compliance/
                └── prowler-output-*.csv
```

## 🔗 관련 문서

- [Prowler 공식 문서](https://docs.prowler.com)
- [KISA ISMS-P](https://isms.kisa.or.kr)
- [AWS Lambda](https://docs.aws.amazon.com/lambda)
- [Chart.js](https://www.chartjs.org)

---
**생성일**: 2026-01-23  
**버전**: 1.0  
**작성자**: Kiro AI Assistant
