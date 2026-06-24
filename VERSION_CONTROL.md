# Prowler Automation 형상 관리

## S3 버킷 정보
- **버킷명**: saltware-scr-automation
- **리전**: ap-northeast-2 (서울)
- **버전 관리**: 활성화됨
- **용도**: 소스 코드 및 설정 파일 백업

## 백업 구조
```
s3://saltware-scr-automation/
└── backup-YYYYMMDD-HHMMSS/
    ├── lambda-functions/
    │   ├── prowler-check-status/
    │   ├── prowler-delete-job/
    │   ├── prowler-get-results/
    │   ├── prowler-list-accounts/
    │   ├── prowler-list-user-jobs/
    │   ├── prowler-ondemand-start/
    │   ├── prowler-ondemand-start-fargate/
    │   ├── prowler-report-generator/
    │   ├── prowler-result-parser/
    │   ├── prowler-terminate-scan/
    │   └── prowler-user-management/
    ├── web/
    │   ├── css/
    │   ├── js/
    │   └── *.html
    ├── scripts/
    ├── docs/
    └── *.md
```

## 최신 백업
- **백업 시간**: 2026-02-27 07:40:44 (KST)
- **백업 경로**: s3://saltware-scr-automation/backup-20260227-074044/
- **파일 수**: 100개
- **총 크기**: 3.8 MiB

## 백업 내용
### Lambda 함수 (11개)
- prowler-check-status
- prowler-delete-job
- prowler-get-results
- prowler-list-accounts
- prowler-list-user-jobs
- prowler-ondemand-start (EC2)
- prowler-ondemand-start-fargate
- prowler-report-generator
- prowler-result-parser
- prowler-terminate-scan
- prowler-user-management

### 웹 파일
- HTML: index.html, login.html, admin.html, error.html, debug.html
- JavaScript: main.js, auth.js, admin.js
- CSS: style.css

### 문서 및 스크립트
- 배포 가이드 (docs/)
- 설정 스크립트 (scripts/)
- 작업 이력 문서 (*.md)
- Excel 파일 (prowler-checks-546_Check.xlsx)

## 복원 방법

### 전체 복원
```bash
aws s3 sync s3://saltware-scr-automation/backup-20260227-074044/ /home/ec2-user/prowler-automation/ --region ap-northeast-2
```

### 특정 Lambda 함수 복원
```bash
aws s3 sync s3://saltware-scr-automation/backup-20260227-074044/lambda-functions/prowler-report-generator/ /home/ec2-user/prowler-automation/lambda-functions/prowler-report-generator/ --region ap-northeast-2
```

### 웹 파일 복원
```bash
aws s3 sync s3://saltware-scr-automation/backup-20260227-074044/web/ /home/ec2-user/prowler-automation/web/ --region ap-northeast-2
```

## 백업 명령어

### 새 백업 생성
```bash
cd /home/ec2-user/prowler-automation
aws s3 sync . s3://saltware-scr-automation/backup-$(date +%Y%m%d-%H%M%S)/ \
  --exclude ".git/*" \
  --exclude "*.pyc" \
  --exclude "__pycache__/*" \
  --exclude "node_modules/*" \
  --region ap-northeast-2
```

### 백업 목록 확인
```bash
aws s3 ls s3://saltware-scr-automation/ --region ap-northeast-2
```

### 특정 백업 내용 확인
```bash
aws s3 ls s3://saltware-scr-automation/backup-20260227-074044/ --recursive --region ap-northeast-2
```

## 버전 관리
- S3 버전 관리 활성화로 파일 변경 이력 추적 가능
- 이전 버전 복원 가능

### 버전 확인
```bash
aws s3api list-object-versions --bucket saltware-scr-automation --prefix backup-20260227-074044/ --region ap-northeast-2
```

## 주의 사항
1. 백업에는 민감한 정보가 포함될 수 있으므로 버킷 접근 권한 관리 필요
2. 정기적인 백업 권장 (주요 변경 전후)
3. 오래된 백업은 수동으로 삭제하여 비용 관리
4. Lambda 배포 전 반드시 백업 수행

## 관련 문서
- 작업 이력: 20260227-ui-improvements.md
- 배포 가이드: docs/
- 보고서 템플릿 업데이트: 20260224-report-template-update.md
