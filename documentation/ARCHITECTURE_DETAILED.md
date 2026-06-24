# Prowler 보안 점검 자동화 시스템 - 상세 아키텍처 문서

## 📋 목차
1. [시스템 개요](#시스템-개요)
2. [전체 아키텍처](#전체-아키텍처)
3. [상세 프로세스](#상세-프로세스)
4. [컴포넌트 상세](#컴포넌트-상세)
5. [데이터 구조](#데이터-구조)
6. [보안 및 권한](#보안-및-권한)
7. [성능 및 비용](#성능-및-비용)
8. [장애 처리](#장애-처리)

---

## 시스템 개요

### 목적
AWS 계정의 보안 점검을 완전 자동화하고, KISA ISMS-P 프레임워크 기반의 한글 보고서를 자동 생성하는 시스템입니다.

### 주요 특징
- ✅ **완전 자동화**: 스캔 시작부터 보고서 생성까지 사용자 개입 없음
- ✅ **한글화**: 263개 항목 한글 번역 및 한글 보고서 자동 생성
- ✅ **실시간 모니터링**: 10초마다 진행 상태 업데이트 (XXX/546)
- ✅ **자동 종료**: 성공/실패 시 EC2 인스턴스 자동 종료로 비용 절감
- ✅ **상세 보고서**: Chart.js 기반 시각화 및 5개 섹션 보고서

### 기술 스택
- **컴퓨팅**: AWS Lambda (Python 3.9/3.12), EC2 (t3.medium)
- **스토리지**: Amazon S3
- **보안**: IAM Roles, Cross-Account Access
- **모니터링**: CloudWatch Logs
- **프론트엔드**: HTML5, JavaScript, Chart.js
- **백엔드**: API Gateway, Lambda

---

## 전체 아키텍처

![전체 아키텍처](architecture_diagram.png)

*그림 1: 전체 데이터 플로우 (17단계)*

![전체 시스템 구성도](system_architecture.png)

*그림 2: 시스템 구성도 - 8개 Lambda 함수, EC2 스캔 환경, S3 저장소, API Gateway 포함*

### 시스템 구성도 (상세)

```
┌─────────────────────────────────────────────────────────────────────┐
│                          웹 인터페이스 (S3)                           │
│                    CloudFront + S3 Static Hosting                    │
│                    https://scr.salt-test.com                         │
└────────────────────────────┬────────────────────────────────────────┘
                             │ HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      API Gateway (REST API)                          │
│     https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com     │
│                                                                       │
│  Endpoints:                                                          │
│    POST   /start-audit      → prowler-ondemand-start                │
│    GET    /check-status/:id → prowler-check-status                  │
│    GET    /my-jobs          → prowler-list-user-jobs                │
│    GET    /list-accounts    → prowler-list-accounts                 │
│    GET    /get-results      → prowler-get-results                   │
│    POST   /manage-users     → prowler-manage-users                  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Lambda: prowler-ondemand-start                     │
│                                                                       │
│  Runtime: Python 3.9                                                 │
│  Memory: 256MB                                                       │
│  Timeout: 60초                                                       │
│                                                                       │
│  주요 기능:                                                           │
│  1. Job ID 생성 (YYYYMMDD-username-accountId)                       │
│  2. EC2 인스턴스 시작 (AMI: prowler-optimized-final)                │
│  3. User Data 스크립트 주입                                          │
│  4. 초기 상태 JSON 생성 및 S3 업로드                                 │
│  5. 태그 설정 (Purpose=Prowler-OnDemand)                            │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      EC2 인스턴스 (t3.medium)                        │
│                                                                       │
│  AMI: ami-0873db974954f5b70 (prowler-optimized-final)               │
│  Prowler: 5.16.1 (사전 설치, /opt/prowler-venv)                     │
│  Region: ap-northeast-2                                              │
│                                                                       │
│  User Data 스크립트 실행 순서:                                        │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 1. 환경 변수 설정 (JOB_ID, ACCOUNT_ID, ROLE_ARN 등)        │   │
│  │ 2. Prowler 가상환경 확인 (/opt/prowler-venv)               │   │
│  │ 3. Cross-Account Role Assume (STS)                          │   │
│  │ 4. Prowler 스캔 실행 (KISA ISMS-P 546개 항목)              │   │
│  │    - 백그라운드 프로세스로 실행                             │   │
│  │    - 10초마다 진행 상태 S3 업데이트                         │   │
│  │ 5. 결과 파일 S3 업로드                                      │   │
│  │    - prowler-output-*.ocsf.json (124MB)                     │   │
│  │    - prowler-output-*.html                                  │   │
│  │    - compliance/*.csv                                       │   │
│  │ 6. 최종 상태 업데이트 (COMPLETED/FAILED)                   │   │
│  │ 7. 인스턴스 자동 종료 (성공/실패 모두)                     │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                       │
│  실패 시나리오 (5가지):                                               │
│  - Prowler 설치 실패                                                 │
│  - 인증 실패 (Role Assume 실패)                                      │
│  - Prowler 실행 실패                                                 │
│  - 결과 생성 실패                                                    │
│  - S3 업로드 실패                                                    │
│  → 모든 경우 status.json 업데이트 후 인스턴스 종료                  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    S3 Bucket: scr-results-saltware                   │
│                                                                       │
│  버킷 구조:                                                           │
│  jobs/                                                               │
│  └── {job-id}/                                                       │
│      ├── status.json                    (진행 상태, 1KB)            │
│      ├── prowler-summary-{job-id}.json  (요약, 4.7MB)               │
│      ├── report-{job-id}.html           (보고서, 171KB)             │
│      └── results/                                                    │
│          ├── prowler-output-*.ocsf.json (원본, 124MB)               │
│          ├── prowler-output-*.html      (Prowler 기본 보고서)       │
│          └── compliance/                                             │
│              └── prowler-output-*.csv   (컴플라이언스 CSV)          │
│                                                                       │
│  S3 Event Notification:                                              │
│  - Suffix: .ocsf.json                                                │
│  - Target: prowler-result-parser Lambda                              │
└────────────────────────────┬────────────────────────────────────────┘
                             │ S3 Event Trigger
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Lambda: prowler-result-parser                      │
│                                                                       │
│  Runtime: Python 3.12                                                │
│  Memory: 1024MB                                                      │
│  Timeout: 5분                                                        │
│  Package: 104KB (lambda_function.py + descriptions_kr.py +           │
│                  metadata.py)                                        │
│                                                                       │
│  처리 과정:                                                           │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 1. OCSF JSON 파일 읽기 (124MB)                              │   │
│  │ 2. 14,009개 리소스 레코드 파싱                              │   │
│  │ 3. 260개 점검 항목으로 집계                                 │   │
│  │    - 동일 check_id별로 그룹화                               │   │
│  │    - PASS/FAIL 카운트                                       │   │
│  │    - 리소스 목록 수집                                       │   │
│  │ 4. 메타데이터 통합 (578개 항목)                            │   │
│  │    - title, severity, description, recommendation           │   │
│  │ 5. 한글 번역 적용 (263개 항목)                             │   │
│  │ 6. 리소스 이름 명확화                                       │   │
│  │    - ARN 없음 → "계정 레벨 설정"                           │   │
│  │    - Name 태그 없음 → "INSTANCE: i-xxxxx"                  │   │
│  │ 7. AWS 서비스명 한글 변환 (77개 서비스)                    │   │
│  │ 8. Summary JSON 생성 및 S3 업로드 (4.7MB)                  │   │
│  │ 9. prowler-report-generator Lambda 직접 호출               │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                       │
│  포함 파일:                                                           │
│  - lambda_function.py (12KB): 메인 로직                              │
│  - descriptions_kr.py (65KB): 263개 한글 번역                        │
│  - metadata.py (368KB): 578개 메타데이터                             │
└────────────────────────────┬────────────────────────────────────────┘
                             │ Lambda Invoke
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 Lambda: prowler-report-generator                     │
│                                                                       │
│  Runtime: Python 3.12                                                │
│  Memory: 512MB                                                       │
│  Timeout: 3분                                                        │
│  Package: 348KB (Jinja2 포함)                                        │
│                                                                       │
│  처리 과정:                                                           │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ 1. Summary JSON 읽기 (4.7MB)                                │   │
│  │ 2. Jinja2 템플릿 렌더링                                     │   │
│  │ 3. Chart.js 차트 데이터 생성                                │   │
│  │    - 도넛 차트: 적합/부적합 비율                           │   │
│  │    - 막대 차트: 심각도별 현황                              │   │
│  │ 4. HTML 보고서 생성 (5개 섹션)                             │   │
│  │    ① 종합 평가                                             │   │
│  │    ② 심각도별 현황                                         │   │
│  │    ③ 서비스별 현황                                         │   │
│  │    ④ 주요 발견 사항 (Critical & High)                     │   │
│  │    ⑤ 전체 점검 결과 (260개 항목)                          │   │
│  │ 5. S3 업로드 (report-{job-id}.html, 171KB)                 │   │
│  └─────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Lambda: prowler-check-status                       │
│                                                                       │
│  Runtime: Python 3.9                                                 │
│  Memory: 256MB                                                       │
│  Timeout: 30초                                                       │
│                                                                       │
│  주요 기능:                                                           │
│  1. S3에서 status.json 읽기                                          │
│  2. EC2 인스턴스 상태 확인                                           │
│     - 종료된 경우 자동으로 COMPLETED 처리                            │
│  3. 완료 시 Report 파일 Pre-signed URL 생성 (1시간 유효)            │
│  4. 웹 인터페이스에 상태 반환                                        │
│                                                                       │
│  반환 데이터:                                                         │
│  {                                                                   │
│    "status": "COMPLETED",                                            │
│    "progress": "260 / 546",                                          │
│    "accountId": "REDACTED_ACCOUNT_ID",                                      │
│    "reportUrl": "https://s3.../report-xxx.html?..."                 │
│  }                                                                   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 상세 프로세스

![데이터 플로우](data_flow_diagram.png)

### Phase 1: 스캔 시작 (1초)

**사용자 액션**
```
웹 인터페이스에서:
1. 대상 계정 선택
2. 프레임워크 선택 (KISA ISMS-P)
3. 출력 형식 선택 (json, html, csv)
4. "점검 시작" 버튼 클릭
```

**Lambda: prowler-ondemand-start 처리**
```python
# 1. Job ID 생성
job_id = f"{datetime.now().strftime('%Y%m%d')}-{username}-{account_id}"
# 예: 20260123-admin-REDACTED_ACCOUNT_ID

# 2. User Data 스크립트 생성
user_data = f"""#!/bin/bash
export JOB_ID="{job_id}"
export ACCOUNT_ID="{account_id}"
export ROLE_ARN="arn:aws:iam::{account_id}:role/ProwlerExecRole"
export S3_BUCKET="scr-results-saltware"
export FRAMEWORK="kisa_isms_p"
export OUTPUT_FORMATS="json,html,csv"
export TOTAL_CHECKS=546

# Prowler 실행 스크립트
/opt/prowler-scripts/run-prowler.sh
"""

# 3. EC2 인스턴스 시작
response = ec2.run_instances(
    ImageId='ami-0873db974954f5b70',
    InstanceType='t3.medium',
    IamInstanceProfile={'Name': 'prowler-ec2-task-role'},
    UserData=user_data,
    TagSpecifications=[{
        'ResourceType': 'instance',
        'Tags': [
            {'Key': 'Name', 'Value': f'Prowler-{job_id}'},
            {'Key': 'Purpose', 'Value': 'Prowler-OnDemand'},
            {'Key': 'JobId', 'Value': job_id}
        ]
    }]
)

# 4. 초기 상태 JSON 생성
status = {
    "jobId": job_id,
    "status": "STARTING",
    "accountId": account_id,
    "framework": "kisa_isms_p",
    "startTime": datetime.now().isoformat(),
    "instanceId": instance_id,
    "progress": "0 / 546"
}

# 5. S3 업로드
s3.put_object(
    Bucket='scr-results-saltware',
    Key=f'jobs/{job_id}/status.json',
    Body=json.dumps(status)
)
```

**결과**
- EC2 인스턴스 시작 (약 30초 소요)
- status.json 생성 (STARTING 상태)
- 웹 인터페이스에 Job ID 반환

---

### Phase 2: 스캔 실행 (약 18분)

**EC2 User Data 스크립트 실행**

```bash
#!/bin/bash
set -e

# 로그 설정
LOG_FILE="/var/log/prowler-scan.log"
exec 1> >(tee -a "$LOG_FILE")
exec 2>&1

echo "[$(date)] ===== Prowler 스캔 시작 ====="

# 1. 환경 변수 확인
echo "[$(date)] Job ID: $JOB_ID"
echo "[$(date)] Account ID: $ACCOUNT_ID"
echo "[$(date)] Role ARN: $ROLE_ARN"

# 2. Prowler 가상환경 확인
if [ ! -f "/opt/prowler-venv/bin/prowler" ]; then
    echo "[$(date)] ERROR: Prowler not found"
    update_status "FAILED" "Prowler 설치 확인 실패"
    terminate_instance
    exit 1
fi

# 3. Cross-Account Role Assume
echo "[$(date)] Assuming role: $ROLE_ARN"
CREDENTIALS=$(aws sts assume-role \
    --role-arn "$ROLE_ARN" \
    --role-session-name "prowler-scan-$JOB_ID" \
    --duration-seconds 3600 \
    --query 'Credentials' \
    --output json)

if [ $? -ne 0 ]; then
    echo "[$(date)] ERROR: Role assume failed"
    update_status "FAILED" "인증 실패"
    terminate_instance
    exit 1
fi

# 환경 변수 설정
export AWS_ACCESS_KEY_ID=$(echo $CREDENTIALS | jq -r '.AccessKeyId')
export AWS_SECRET_ACCESS_KEY=$(echo $CREDENTIALS | jq -r '.SecretAccessKey')
export AWS_SESSION_TOKEN=$(echo $CREDENTIALS | jq -r '.SessionToken')

# 4. Prowler 스캔 실행
echo "[$(date)] Starting Prowler scan..."
update_status "RUNNING" "스캔 진행 중"

# 백그라운드로 Prowler 실행
/opt/prowler-venv/bin/prowler aws \
    --compliance $FRAMEWORK \
    --output-formats $OUTPUT_FORMATS \
    --output-directory /tmp/prowler-output \
    --no-banner \
    --verbose &

PROWLER_PID=$!

# 5. 진행 상태 모니터링 (10초마다)
while kill -0 $PROWLER_PID 2>/dev/null; do
    # 완료된 체크 수 계산
    COMPLETED=$(grep -c "INFO: Check" /var/log/prowler-scan.log || echo "0")
    PROGRESS="$COMPLETED / $TOTAL_CHECKS"
    
    echo "[$(date)] Progress: $PROGRESS"
    update_status "RUNNING" "스캔 중: $PROGRESS"
    
    sleep 10
done

# 6. Prowler 종료 코드 확인
wait $PROWLER_PID
PROWLER_EXIT_CODE=$?

if [ $PROWLER_EXIT_CODE -ne 0 ]; then
    echo "[$(date)] ERROR: Prowler failed with exit code $PROWLER_EXIT_CODE"
    update_status "FAILED" "Prowler 실행 실패"
    terminate_instance
    exit 1
fi

# 7. 결과 파일 확인
OCSF_FILE=$(find /tmp/prowler-output -name "*.ocsf.json" | head -1)
if [ -z "$OCSF_FILE" ]; then
    echo "[$(date)] ERROR: No result file found"
    update_status "FAILED" "결과 파일 생성 실패"
    terminate_instance
    exit 1
fi

# 8. S3 업로드
echo "[$(date)] Uploading results to S3..."
aws s3 sync /tmp/prowler-output/ \
    s3://$S3_BUCKET/jobs/$JOB_ID/results/ \
    --region ap-northeast-2

if [ $? -ne 0 ]; then
    echo "[$(date)] ERROR: S3 upload failed"
    update_status "FAILED" "S3 업로드 실패"
    terminate_instance
    exit 1
fi

# 9. 최종 상태 업데이트
echo "[$(date)] Scan completed successfully"
update_status "COMPLETED" "스캔 완료: $TOTAL_CHECKS / $TOTAL_CHECKS"

# 10. 인스턴스 종료
echo "[$(date)] Terminating instance..."
terminate_instance

echo "[$(date)] ===== Prowler 스캔 종료 ====="
```

**함수 정의**

```bash
# 상태 업데이트 함수
update_status() {
    local status=$1
    local message=$2
    
    cat > /tmp/status.json <<EOF
{
    "jobId": "$JOB_ID",
    "status": "$status",
    "accountId": "$ACCOUNT_ID",
    "framework": "$FRAMEWORK",
    "startTime": "$START_TIME",
    "lastUpdate": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "instanceId": "$INSTANCE_ID",
    "progress": "$PROGRESS",
    "message": "$message"
}
EOF
    
    aws s3 cp /tmp/status.json \
        s3://$S3_BUCKET/jobs/$JOB_ID/status.json \
        --region ap-northeast-2
}

# 인스턴스 종료 함수
terminate_instance() {
    INSTANCE_ID=$(ec2-metadata --instance-id | cut -d " " -f 2)
    aws ec2 terminate-instances \
        --instance-ids $INSTANCE_ID \
        --region ap-northeast-2
}
```

**Prowler 스캔 과정**

```
Prowler 실행:
├── 1. AWS 계정 연결 확인
├── 2. KISA ISMS-P 프레임워크 로드 (546개 체크 정의)
├── 3. 각 체크 항목 실행
│   ├── accessanalyzer_enabled
│   ├── account_maintain_current_contact_details
│   ├── account_security_contact_information_is_registered
│   ├── ...
│   └── vpc_flow_logs_enabled (260개 실제 실행)
├── 4. 리소스별 평가
│   ├── EC2 인스턴스: 15개
│   ├── S3 버킷: 8개
│   ├── IAM 사용자: 3개
│   ├── ...
│   └── 총 14,009개 리소스 레코드 생성
└── 5. 결과 파일 생성
    ├── prowler-output-20260123041423.ocsf.json (124MB)
    ├── prowler-output-20260123041423.html
    └── compliance/prowler-output-20260123041423-kisa_isms_p.csv
```

**진행 상태 업데이트 예시**

```
00:00 - STARTING: 스캔 준비 중
00:30 - RUNNING: 스캔 중: 0 / 546
00:40 - RUNNING: 스캔 중: 15 / 546
00:50 - RUNNING: 스캔 중: 30 / 546
...
18:00 - RUNNING: 스캔 중: 260 / 546
18:10 - COMPLETED: 스캔 완료: 260 / 546
```

---

### Phase 3: 결과 파싱 (약 7초)

**S3 Event Trigger**
```
S3 Bucket: scr-results-saltware
Event: ObjectCreated:Put
Filter: 
  - Prefix: jobs/
  - Suffix: .ocsf.json
Target: prowler-result-parser Lambda
```

**Lambda: prowler-result-parser 처리**

```python
def lambda_handler(event, context):
    # 1. S3 이벤트에서 파일 정보 추출
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    # key: jobs/20260123-admin-REDACTED_ACCOUNT_ID/results/prowler-output-*.ocsf.json
    
    job_id = key.split('/')[1]
    
    # 2. OCSF JSON 파일 읽기
    response = s3.get_object(Bucket=bucket, Key=key)
    data = json.loads(response['Body'].read())
    
    # 3. 레코드 파싱 (14,009개)
    records = []
    for line in data.splitlines():
        record = json.loads(line)
        records.append(record)
    
    # 4. 점검 항목별로 집계
    checks = {}
    for record in records:
        check_id = record.get('finding', {}).get('uid', '')
        
        if check_id not in checks:
            checks[check_id] = {
                'check_id': check_id,
                'status': record.get('status', ''),
                'severity': record.get('severity', ''),
                'resources': [],
                'pass_count': 0,
                'fail_count': 0
            }
        
        # 리소스 정보 추출
        resource_arn = record.get('resources', [{}])[0].get('uid', '')
        resource_name = extract_resource_name(record)
        
        checks[check_id]['resources'].append({
            'arn': resource_arn,
            'name': resource_name,
            'status': record.get('status', '')
        })
        
        # 카운트
        if record.get('status') == 'PASS':
            checks[check_id]['pass_count'] += 1
        else:
            checks[check_id]['fail_count'] += 1
    
    # 5. 메타데이터 통합
    from metadata import PROWLER_METADATA
    from descriptions_kr import DESCRIPTIONS_KR
    
    for check_id, check in checks.items():
        # 메타데이터에서 정보 가져오기
        meta = PROWLER_METADATA.get(check_id, {})
        check['title'] = meta.get('title', check_id)
        check['description'] = meta.get('description', '')
        check['recommendation'] = meta.get('recommendation', '')
        check['service'] = meta.get('service', '')
        
        # 한글 번역 적용
        if check_id in DESCRIPTIONS_KR:
            check['description_kr'] = DESCRIPTIONS_KR[check_id]
        
        # 리소스 이름 명확화
        for resource in check['resources']:
            if not resource['arn']:
                resource['name'] = '계정 레벨 설정'
            elif resource['name'] == 'N/A':
                # ARN에서 리소스 ID 추출
                resource['name'] = extract_resource_id(resource['arn'])
        
        # AWS 서비스명 한글 변환
        check['service_kr'] = AWS_SERVICE_NAMES_KR.get(
            check['service'], 
            check['service']
        )
    
    # 6. 통계 계산
    summary = {
        'jobId': job_id,
        'totalChecks': len(checks),
        'passedChecks': sum(1 for c in checks.values() if c['fail_count'] == 0),
        'failedChecks': sum(1 for c in checks.values() if c['fail_count'] > 0),
        'totalResources': sum(len(c['resources']) for c in checks.values()),
        'severityCounts': {
            'critical': sum(1 for c in checks.values() 
                          if c['severity'] == 'critical' and c['fail_count'] > 0),
            'high': sum(1 for c in checks.values() 
                       if c['severity'] == 'high' and c['fail_count'] > 0),
            'medium': sum(1 for c in checks.values() 
                         if c['severity'] == 'medium' and c['fail_count'] > 0),
            'low': sum(1 for c in checks.values() 
                      if c['severity'] == 'low' and c['fail_count'] > 0)
        },
        'serviceBreakdown': calculate_service_breakdown(checks),
        'checks': list(checks.values())
    }
    
    # 7. Summary JSON 생성 및 S3 업로드
    summary_key = f'jobs/{job_id}/prowler-summary-{job_id}.json'
    s3.put_object(
        Bucket=bucket,
        Key=summary_key,
        Body=json.dumps(summary, ensure_ascii=False, indent=2),
        ContentType='application/json'
    )
    
    # 8. 보고서 생성 Lambda 직접 호출
    lambda_client = boto3.client('lambda')
    lambda_client.invoke(
        FunctionName='prowler-report-generator',
        InvocationType='Event',  # 비동기 호출
        Payload=json.dumps({
            'jobId': job_id,
            'bucket': bucket,
            'summaryKey': summary_key
        })
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'Parsing completed',
            'jobId': job_id,
            'totalChecks': len(checks)
        })
    }
```

**리소스 이름 추출 로직**

```python
def extract_resource_name(record):
    """리소스 이름 추출 (N/A 방지)"""
    resources = record.get('resources', [])
    if not resources:
        return '계정 레벨 설정'
    
    resource = resources[0]
    arn = resource.get('uid', '')
    
    # ARN이 없으면 계정 레벨 설정
    if not arn:
        return '계정 레벨 설정'
    
    # Name 태그 확인
    tags = resource.get('data', {}).get('tags', {})
    if 'Name' in tags:
        return tags['Name']
    
    # ARN에서 리소스 ID 추출
    # arn:aws:ec2:region:account:instance/i-1234567890abcdef0
    parts = arn.split('/')
    if len(parts) >= 2:
        resource_type = parts[-2].upper()
        resource_id = parts[-1]
        return f"{resource_type}: {resource_id}"
    
    # 기본값
    return arn.split(':')[-1]

def extract_resource_id(arn):
    """ARN에서 리소스 ID 추출"""
    if not arn:
        return 'N/A'
    
    # arn:aws:service:region:account:resource-type/resource-id
    parts = arn.split('/')
    if len(parts) >= 2:
        resource_type = parts[-2].upper()
        resource_id = parts[-1]
        return f"{resource_type}: {resource_id}"
    
    # arn:aws:service:region:account:resource-id
    return arn.split(':')[-1]
```

**AWS 서비스명 한글 변환**

```python
AWS_SERVICE_NAMES_KR = {
    'accessanalyzer': 'IAM Access Analyzer',
    'account': '계정 관리',
    'acm': 'Certificate Manager',
    'apigateway': 'API Gateway',
    'cloudformation': 'CloudFormation',
    'cloudtrail': 'CloudTrail',
    'cloudwatch': 'CloudWatch',
    'config': 'Config',
    'dynamodb': 'DynamoDB',
    'ec2': 'EC2',
    'ecr': 'Elastic Container Registry',
    'ecs': 'Elastic Container Service',
    'efs': 'Elastic File System',
    'eks': 'Elastic Kubernetes Service',
    'elasticache': 'ElastiCache',
    'elb': 'Elastic Load Balancing',
    'elbv2': 'Application Load Balancer',
    'emr': 'EMR',
    'guardduty': 'GuardDuty',
    'iam': 'IAM',
    'kms': 'Key Management Service',
    'lambda': 'Lambda',
    'rds': 'RDS',
    's3': 'S3',
    'secretsmanager': 'Secrets Manager',
    'securityhub': 'Security Hub',
    'sns': 'SNS',
    'sqs': 'SQS',
    'vpc': 'VPC',
    # ... 총 77개 서비스
}
```

**처리 결과**

```
입력: prowler-output-20260123041423.ocsf.json (124MB, 14,009개 레코드)
출력: prowler-summary-20260123041423.json (4.7MB, 260개 항목)

통계:
- 총 점검 항목: 260개
- 적합: 180개 (69%)
- 부적합: 80개 (31%)
- 총 리소스: 14,009개
- 심각도별:
  - Critical: 5개
  - High: 15개
  - Medium: 35개
  - Low: 25개
```

---

### Phase 4: 보고서 생성 (약 2초)

**Lambda: prowler-report-generator 처리**

```python
def lambda_handler(event, context):
    # 1. 이벤트에서 정보 추출
    job_id = event['jobId']
    bucket = event['bucket']
    summary_key = event['summaryKey']
    
    # 2. Summary JSON 읽기
    response = s3.get_object(Bucket=bucket, Key=summary_key)
    summary = json.loads(response['Body'].read())
    
    # 3. Jinja2 템플릿 로드
    template_str = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>Prowler 보안 점검 보고서 - {{ summary.jobId }}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <style>
        /* CSS 스타일 */
        body { font-family: 'Noto Sans KR', sans-serif; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .section { margin-bottom: 40px; }
        .chart-container { width: 100%; max-width: 600px; margin: 20px auto; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        .severity-critical { color: #d32f2f; font-weight: bold; }
        .severity-high { color: #f57c00; font-weight: bold; }
        .severity-medium { color: #fbc02d; font-weight: bold; }
        .severity-low { color: #388e3c; font-weight: bold; }
        .status-pass { color: #4caf50; }
        .status-fail { color: #f44336; }
    </style>
</head>
<body>
    <div class="container">
        <!-- 헤더 -->
        <h1>🔒 Prowler 보안 점검 보고서</h1>
        <p><strong>Job ID:</strong> {{ summary.jobId }}</p>
        <p><strong>생성 시간:</strong> {{ current_time }}</p>
        
        <!-- 섹션 1: 종합 평가 -->
        <div class="section">
            <h2>📊 종합 평가</h2>
            <div class="summary-cards">
                <div class="card">
                    <h3>{{ summary.totalChecks }}</h3>
                    <p>총 점검 항목</p>
                </div>
                <div class="card">
                    <h3 class="status-pass">{{ summary.passedChecks }}</h3>
                    <p>적합 ({{ pass_percentage }}%)</p>
                </div>
                <div class="card">
                    <h3 class="status-fail">{{ summary.failedChecks }}</h3>
                    <p>부적합 ({{ fail_percentage }}%)</p>
                </div>
                <div class="card">
                    <h3>{{ summary.totalResources }}</h3>
                    <p>총 리소스</p>
                </div>
            </div>
            
            <!-- 도넛 차트 -->
            <div class="chart-container">
                <canvas id="complianceChart"></canvas>
            </div>
        </div>
        
        <!-- 섹션 2: 심각도별 현황 -->
        <div class="section">
            <h2>⚠️ 심각도별 현황</h2>
            <div class="chart-container">
                <canvas id="severityChart"></canvas>
            </div>
            <table>
                <tr>
                    <th>심각도</th>
                    <th>부적합 항목 수</th>
                </tr>
                <tr>
                    <td class="severity-critical">Critical</td>
                    <td>{{ summary.severityCounts.critical }}</td>
                </tr>
                <tr>
                    <td class="severity-high">High</td>
                    <td>{{ summary.severityCounts.high }}</td>
                </tr>
                <tr>
                    <td class="severity-medium">Medium</td>
                    <td>{{ summary.severityCounts.medium }}</td>
                </tr>
                <tr>
                    <td class="severity-low">Low</td>
                    <td>{{ summary.severityCounts.low }}</td>
                </tr>
            </table>
        </div>
        
        <!-- 섹션 3: 서비스별 현황 -->
        <div class="section">
            <h2>🔧 서비스별 현황</h2>
            <table>
                <tr>
                    <th>서비스</th>
                    <th>총 항목</th>
                    <th>적합</th>
                    <th>부적합</th>
                    <th>적합률</th>
                </tr>
                {% for service in summary.serviceBreakdown %}
                <tr>
                    <td>{{ service.name }}</td>
                    <td>{{ service.total }}</td>
                    <td class="status-pass">{{ service.passed }}</td>
                    <td class="status-fail">{{ service.failed }}</td>
                    <td>{{ service.pass_rate }}%</td>
                </tr>
                {% endfor %}
            </table>
        </div>
        
        <!-- 섹션 4: 주요 발견 사항 -->
        <div class="section">
            <h2>🚨 주요 발견 사항 (Critical & High)</h2>
            {% for check in critical_high_checks %}
            <div class="finding">
                <h3 class="severity-{{ check.severity }}">
                    [{{ check.severity|upper }}] {{ check.title }}
                </h3>
                <p><strong>점검 ID:</strong> {{ check.check_id }}</p>
                <p><strong>서비스:</strong> {{ check.service_kr }}</p>
                <p><strong>설명:</strong> {{ check.description_kr or check.description }}</p>
                <p><strong>권장사항:</strong> {{ check.recommendation }}</p>
                <p><strong>부적합 리소스:</strong> {{ check.fail_count }}개</p>
                <details>
                    <summary>리소스 목록 보기</summary>
                    <ul>
                        {% for resource in check.resources %}
                        {% if resource.status != 'PASS' %}
                        <li>{{ resource.name }}</li>
                        {% endif %}
                        {% endfor %}
                    </ul>
                </details>
            </div>
            {% endfor %}
        </div>
        
        <!-- 섹션 5: 전체 점검 결과 -->
        <div class="section">
            <h2>📋 전체 점검 결과</h2>
            <table>
                <tr>
                    <th>점검 항목</th>
                    <th>서비스</th>
                    <th>심각도</th>
                    <th>적합</th>
                    <th>부적합</th>
                    <th>상태</th>
                </tr>
                {% for check in summary.checks %}
                <tr>
                    <td>{{ check.title }}</td>
                    <td>{{ check.service_kr }}</td>
                    <td class="severity-{{ check.severity }}">{{ check.severity|upper }}</td>
                    <td>{{ check.pass_count }}</td>
                    <td>{{ check.fail_count }}</td>
                    <td class="{% if check.fail_count == 0 %}status-pass{% else %}status-fail{% endif %}">
                        {% if check.fail_count == 0 %}✓ 적합{% else %}✗ 부적합{% endif %}
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
    </div>
    
    <!-- Chart.js 스크립트 -->
    <script>
        // 도넛 차트
        new Chart(document.getElementById('complianceChart'), {
            type: 'doughnut',
            data: {
                labels: ['적합', '부적합'],
                datasets: [{
                    data: [{{ summary.passedChecks }}, {{ summary.failedChecks }}],
                    backgroundColor: ['#4caf50', '#f44336']
                }]
            }
        });
        
        // 막대 차트
        new Chart(document.getElementById('severityChart'), {
            type: 'bar',
            data: {
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{
                    label: '부적합 항목 수',
                    data: [
                        {{ summary.severityCounts.critical }},
                        {{ summary.severityCounts.high }},
                        {{ summary.severityCounts.medium }},
                        {{ summary.severityCounts.low }}
                    ],
                    backgroundColor: ['#d32f2f', '#f57c00', '#fbc02d', '#388e3c']
                }]
            }
        });
    </script>
</body>
</html>
    """
    
    # 4. 템플릿 렌더링
    from jinja2 import Template
    template = Template(template_str)
    
    # 데이터 준비
    pass_percentage = round(summary['passedChecks'] / summary['totalChecks'] * 100, 1)
    fail_percentage = round(summary['failedChecks'] / summary['totalChecks'] * 100, 1)
    
    critical_high_checks = [
        c for c in summary['checks']
        if c['severity'] in ['critical', 'high'] and c['fail_count'] > 0
    ]
    
    html = template.render(
        summary=summary,
        current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        pass_percentage=pass_percentage,
        fail_percentage=fail_percentage,
        critical_high_checks=critical_high_checks
    )
    
    # 5. S3 업로드
    report_key = f'jobs/{job_id}/report-{job_id}.html'
    s3.put_object(
        Bucket=bucket,
        Key=report_key,
        Body=html.encode('utf-8'),
        ContentType='text/html; charset=utf-8'
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'Report generated',
            'reportKey': report_key
        })
    }
```

**생성된 보고서 구조**

```
report-20260123-admin-REDACTED_ACCOUNT_ID.html (171KB)
├── 섹션 1: 종합 평가
│   ├── 총 점검 항목: 260개
│   ├── 적합: 180개 (69%)
│   ├── 부적합: 80개 (31%)
│   ├── 총 리소스: 14,009개
│   └── 도넛 차트 (적합/부적합 비율)
├── 섹션 2: 심각도별 현황
│   ├── Critical: 5개
│   ├── High: 15개
│   ├── Medium: 35개
│   ├── Low: 25개
│   └── 막대 차트 (심각도별)
├── 섹션 3: 서비스별 현황
│   ├── EC2: 45개 (적합 30, 부적합 15)
│   ├── S3: 38개 (적합 25, 부적합 13)
│   ├── IAM: 32개 (적합 20, 부적합 12)
│   └── ... (총 25개 서비스)
├── 섹션 4: 주요 발견 사항 (Critical & High)
│   ├── [CRITICAL] S3 버킷 퍼블릭 액세스 차단 미설정
│   │   ├── 설명: S3 버킷이 퍼블릭 액세스를 허용하고 있습니다
│   │   ├── 권장사항: 퍼블릭 액세스 차단 설정을 활성화하세요
│   │   └── 부적합 리소스: 3개
│   └── ... (총 20개 주요 발견)
└── 섹션 5: 전체 점검 결과 (260개 항목 테이블)
```

---

### Phase 5: 완료 및 조회

**EC2 인스턴스 종료**

```bash
# 최종 상태 업데이트
update_status "COMPLETED" "스캔 완료: 260 / 546"

# 인스턴스 종료
INSTANCE_ID=$(ec2-metadata --instance-id | cut -d " " -f 2)
aws ec2 terminate-instances \
    --instance-ids $INSTANCE_ID \
    --region ap-northeast-2

echo "[$(date)] Instance terminated: $INSTANCE_ID"
```

**Lambda: prowler-check-status 조회**

```python
def lambda_handler(event, context):
    # 1. Job ID 추출
    job_id = event['pathParameters']['id']
    
    # 2. S3에서 status.json 읽기
    try:
        response = s3.get_object(
            Bucket='scr-results-saltware',
            Key=f'jobs/{job_id}/status.json'
        )
        status = json.loads(response['Body'].read())
    except:
        return {
            'statusCode': 404,
            'body': json.dumps({'error': 'Job not found'})
        }
    
    # 3. EC2 인스턴스 상태 확인
    instance_id = status.get('instanceId')
    if instance_id:
        try:
            ec2_response = ec2.describe_instances(
                InstanceIds=[instance_id]
            )
            instance_state = ec2_response['Reservations'][0]['Instances'][0]['State']['Name']
            
            # 인스턴스가 종료되었으면 COMPLETED로 처리
            if instance_state == 'terminated' and status['status'] == 'RUNNING':
                status['status'] = 'COMPLETED'
        except:
            pass
    
    # 4. 완료된 경우 Report 파일 Pre-signed URL 생성
    if status['status'] == 'COMPLETED':
        report_key = f'jobs/{job_id}/report-{job_id}.html'
        
        # Report 파일 존재 확인
        try:
            s3.head_object(Bucket='scr-results-saltware', Key=report_key)
            
            # Pre-signed URL 생성 (1시간 유효)
            report_url = s3.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': 'scr-results-saltware',
                    'Key': report_key
                },
                ExpiresIn=3600
            )
            
            status['reportUrl'] = report_url
        except:
            status['reportUrl'] = None
    
    # 5. 응답 반환
    return {
        'statusCode': 200,
        'headers': {
            'Access-Control-Allow-Origin': '*',
            'Content-Type': 'application/json'
        },
        'body': json.dumps(status, ensure_ascii=False)
    }
```

**웹 인터페이스 표시**

```javascript
// 상태 조회 (5초마다)
async function checkAuditStatus() {
    const response = await fetch(
        `${API_URL}/check-status/${currentJobId}`,
        { headers: { 'Authorization': `Bearer ${idToken}` } }
    );
    
    const status = await response.json();
    
    // UI 업데이트
    document.getElementById('jobStatus').textContent = status.status;
    document.getElementById('progress').textContent = status.progress;
    
    // 완료 시 다운로드 링크 표시
    if (status.status === 'COMPLETED' && status.reportUrl) {
        document.getElementById('downloadLink').href = status.reportUrl;
        document.getElementById('downloadLink').style.display = 'block';
        
        // 모니터링 중지
        clearInterval(statusCheckInterval);
    }
}
```

---

## 컴포넌트 상세

### Lambda 함수 상세 스펙

#### 핵심 스캔 Lambda (4개)

| 함수명 | Runtime | Memory | Timeout | Package Size | 주요 의존성 |
|--------|---------|--------|---------|--------------|-------------|
| prowler-ondemand-start | Python 3.9 | 256MB | 60초 | 14KB | boto3 |
| prowler-result-parser | Python 3.12 | 1024MB | 5분 | 104KB | boto3 |
| prowler-report-generator | Python 3.12 | 512MB | 3분 | 348KB | boto3, jinja2 |
| prowler-check-status | Python 3.9 | 256MB | 30초 | 7KB | boto3 |

#### 웹 인터페이스 Lambda (4개)

| 함수명 | Runtime | Memory | Timeout | 주요 기능 |
|--------|---------|--------|---------|-----------|
| prowler-list-accounts | Python 3.9 | 256MB | 30초 | Organizations API로 계정 목록 조회 |
| prowler-list-user-jobs | Python 3.9 | 256MB | 30초 | 사용자별 진행 중인 Job 목록 조회 |
| prowler-get-results | Python 3.9 | 256MB | 30초 | S3에서 모든 점검 결과 조회 |
| prowler-manage-users | Python 3.9 | 256MB | 30초 | Cognito 사용자 관리 (CRUD) |

**웹 인터페이스 Lambda 상세**

1. **prowler-list-accounts**
   - Main Payer 계정에 Role Assume
   - Organizations API로 활성 계정 목록 조회
   - 계정 ID, 이름, 이메일 반환

2. **prowler-list-user-jobs**
   - Authorization 토큰에서 사용자명 추출
   - S3에서 해당 사용자의 Job 목록 조회
   - 진행 중인 작업 우선 표시

3. **prowler-get-results**
   - S3 jobs/ 디렉토리의 모든 폴더 조회
   - 각 Job의 status.json 읽기
   - 최근 10개 결과 반환

4. **prowler-manage-users**
   - Cognito User Pool 사용자 관리
   - 생성, 조회, 수정, 삭제 (CRUD)
   - 관리자 권한 필요

### EC2 인스턴스 상세 스펙

```
Instance Type: t3.medium
- vCPU: 2
- Memory: 4GB
- Network: Up to 5 Gbps
- EBS: gp3 (30GB)

AMI: prowler-optimized-final (ami-0873db974954f5b70)
- OS: Amazon Linux 2023
- Prowler: 5.16.1 (사전 설치)
- Python: 3.11
- 가상환경: /opt/prowler-venv
- 스크립트: /opt/prowler-scripts/

IAM Role: prowler-ec2-task-role
- S3 읽기/쓰기
- STS AssumeRole
- EC2 Terminate (자기 자신만)
- SSM Managed Instance Core

Tags:
- Name: Prowler-{job-id}
- Purpose: Prowler-OnDemand
- JobId: {job-id}
```

---

## 데이터 구조

### status.json 구조

```json
{
  "jobId": "20260123-admin-REDACTED_ACCOUNT_ID",
  "status": "RUNNING",
  "accountId": "REDACTED_ACCOUNT_ID",
  "framework": "kisa_isms_p",
  "outputFormat": "json,html,csv",
  "startTime": "2026-01-23T04:14:23Z",
  "lastUpdate": "2026-01-23T04:25:15Z",
  "instanceId": "i-0abcd1234efgh5678",
  "progress": "150 / 546",
  "message": "스캔 중: 150 / 546 체크 완료",
  "username": "admin"
}
```

**상태 값**
- `STARTING`: EC2 인스턴스 시작 중
- `RUNNING`: Prowler 스캔 실행 중
- `COMPLETED`: 스캔 완료
- `FAILED`: 스캔 실패

### prowler-summary-{job-id}.json 구조

```json
{
  "jobId": "20260123-admin-REDACTED_ACCOUNT_ID",
  "totalChecks": 260,
  "passedChecks": 180,
  "failedChecks": 80,
  "totalResources": 14009,
  "severityCounts": {
    "critical": 5,
    "high": 15,
    "medium": 35,
    "low": 25
  },
  "serviceBreakdown": [
    {
      "service": "ec2",
      "name": "EC2",
      "total": 45,
      "passed": 30,
      "failed": 15,
      "pass_rate": 66.7
    }
  ],
  "checks": [
    {
      "check_id": "s3_bucket_public_access_block",
      "title": "S3 버킷 퍼블릭 액세스 차단 설정 확인",
      "description": "S3 버킷에 퍼블릭 액세스 차단 설정이 활성화되어 있는지 확인합니다.",
      "description_kr": "S3 버킷의 퍼블릭 액세스 차단 설정을 확인하여 의도하지 않은 공개를 방지합니다.",
      "recommendation": "S3 콘솔에서 버킷 설정 > 퍼블릭 액세스 차단 > 모든 퍼블릭 액세스 차단을 활성화하세요.",
      "service": "s3",
      "service_kr": "S3",
      "severity": "critical",
      "status": "FAIL",
      "pass_count": 5,
      "fail_count": 3,
      "resources": [
        {
          "arn": "arn:aws:s3:::my-bucket-1",
          "name": "my-bucket-1",
          "status": "FAIL"
        },
        {
          "arn": "arn:aws:s3:::my-bucket-2",
          "name": "my-bucket-2",
          "status": "PASS"
        }
      ]
    }
  ]
}
```

### OCSF JSON 구조 (원본)

```json
{
  "activity_id": 1,
  "activity_name": "Create",
  "category_name": "Findings",
  "category_uid": 2,
  "class_name": "Security Finding",
  "class_uid": 2001,
  "cloud": {
    "account": {
      "uid": "REDACTED_ACCOUNT_ID"
    },
    "provider": "aws",
    "region": "ap-northeast-2"
  },
  "finding": {
    "title": "S3 Bucket Public Access Block",
    "uid": "s3_bucket_public_access_block",
    "types": ["Software Configuration"]
  },
  "message": "S3 Bucket my-bucket-1 does not have public access block enabled",
  "metadata": {
    "product": {
      "name": "Prowler",
      "vendor_name": "Prowler",
      "version": "5.16.1"
    }
  },
  "resources": [
    {
      "cloud_partition": "aws",
      "region": "ap-northeast-2",
      "type": "AwsS3Bucket",
      "uid": "arn:aws:s3:::my-bucket-1",
      "data": {
        "tags": {
          "Environment": "production"
        }
      }
    }
  ],
  "severity": "Critical",
  "severity_id": 5,
  "status": "New",
  "status_code": "FAIL",
  "status_detail": "Bucket does not have public access block enabled",
  "status_id": 1,
  "time": 1737605663000,
  "type_name": "Security Finding: Create",
  "type_uid": 200101
}
```

---

## 보안 및 권한

### IAM Role: prowler-ec2-task-role

**Trust Policy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

**Inline Policy: ProwlerEC2SelfTerminatePolicy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:TerminateInstances"
      ],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "ec2:ResourceTag/Purpose": "Prowler-OnDemand"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances"
      ],
      "Resource": "*"
    }
  ]
}
```

**Inline Policy: ProwlerS3AccessPolicy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::scr-results-saltware",
        "arn:aws:s3:::scr-results-saltware/*"
      ]
    }
  ]
}
```

**Inline Policy: ProwlerSTSAssumeRolePolicy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "sts:AssumeRole"
      ],
      "Resource": "arn:aws:iam::*:role/ProwlerExecRole"
    }
  ]
}
```

**Managed Policy**
- `AmazonSSMManagedInstanceCore`: SSM Session Manager 접근

### IAM Role: prowler-result-parser-role

**Inline Policy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::scr-results-saltware/jobs/*/results/*.json"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject"
      ],
      "Resource": [
        "arn:aws:s3:::scr-results-saltware/jobs/*/*.json",
        "arn:aws:s3:::scr-results-saltware/jobs/*/*.html"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "lambda:InvokeFunction"
      ],
      "Resource": "arn:aws:lambda:ap-northeast-2:REDACTED_ACCOUNT_ID:function:prowler-report-generator"
    }
  ]
}
```

### IAM Role: prowler-report-generator-role

**Inline Policy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::scr-results-saltware/jobs/*/*.json"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::scr-results-saltware/jobs/*/*.html"
    }
  ]
}
```

### IAM Role: prowler-check-status-role

**Inline Policy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::scr-results-saltware/jobs/*/status.json"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances"
      ],
      "Resource": "*"
    }
  ]
}
```

### Cross-Account Role: ProwlerExecRole (대상 계정)

**Trust Policy**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::REDACTED_ACCOUNT_ID:role/prowler-ec2-task-role"
      },
      "Action": "sts:AssumeRole",
      "Condition": {
        "StringEquals": {
          "sts:ExternalId": "prowler-scan-2026"
        }
      }
    }
  ]
}
```

**Managed Policy**
- `arn:aws:iam::aws:policy/SecurityAudit`: 읽기 전용 보안 감사 권한
- `arn:aws:iam::aws:policy/job-function/ViewOnlyAccess`: 읽기 전용 접근

**Inline Policy: ProwlerAdditions**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "account:Get*",
        "account:List*",
        "ds:Describe*",
        "ds:List*",
        "ec2:GetEbsEncryptionByDefault",
        "ecr:Describe*",
        "support:Describe*",
        "tag:GetResources"
      ],
      "Resource": "*"
    }
  ]
}
```

---

## 성능 및 비용

### 처리 시간 분석

| 단계 | 소요 시간 | 주요 작업 |
|------|-----------|-----------|
| 1. 스캔 시작 | 1초 | Lambda 실행, EC2 시작 요청 |
| 2. EC2 부팅 | 30초 | 인스턴스 시작, User Data 실행 준비 |
| 3. Prowler 스캔 | 18분 | 546개 체크 정의, 260개 실제 실행 |
| 4. S3 업로드 | 10초 | 124MB OCSF JSON 업로드 |
| 5. 파싱 | 7초 | 14,009개 레코드 → 260개 항목 |
| 6. 보고서 생성 | 2초 | HTML 렌더링 및 S3 업로드 |
| 7. 인스턴스 종료 | 5초 | 종료 요청 및 완료 |
| **총 소요 시간** | **약 19분** | |

### 비용 분석 (서울 리전 기준)

**EC2 비용**
```
Instance Type: t3.medium
- On-Demand 가격: $0.0416/시간
- 실행 시간: 0.32시간 (19분)
- 비용: $0.0416 × 0.32 = $0.0133
```

**Lambda 비용**
```
prowler-ondemand-start:
- 실행 시간: 1초
- Memory: 256MB
- 비용: $0.0000000167 × 1 × 256/1024 = $0.0000000042

prowler-result-parser:
- 실행 시간: 7초
- Memory: 1024MB
- 비용: $0.0000000167 × 7 × 1024/1024 = $0.0000001169

prowler-report-generator:
- 실행 시간: 2초
- Memory: 512MB
- 비용: $0.0000000167 × 2 × 512/1024 = $0.0000000167

prowler-check-status:
- 실행 시간: 0.5초 × 20회 (모니터링)
- Memory: 256MB
- 비용: $0.0000000167 × 10 × 256/1024 = $0.0000000417

총 Lambda 비용: $0.0000001795 (무시 가능)
```

**S3 비용**
```
저장 용량:
- OCSF JSON: 124MB
- Summary JSON: 4.7MB
- HTML Report: 171KB
- 총: 약 129MB

저장 비용 (Standard):
- $0.025/GB/월
- 129MB = 0.126GB
- 월 비용: $0.025 × 0.126 = $0.00315

요청 비용:
- PUT 요청: 10회 × $0.005/1000 = $0.00005
- GET 요청: 30회 × $0.0004/1000 = $0.000012

데이터 전송:
- S3 → Lambda: 무료 (동일 리전)
- S3 → 인터넷 (다운로드): 171KB × $0.09/GB = $0.000015

총 S3 비용: $0.003177
```

**총 비용**
```
점검당 비용:
- EC2: $0.0133
- Lambda: $0.0000002 (무시 가능)
- S3: $0.0032
- 총: $0.0165 (약 22원, 환율 1,300원 기준)

월간 비용 (100회 스캔 가정):
- 점검 비용: $0.0165 × 100 = $1.65
- S3 저장 (누적): $0.00315 × 100 = $0.315
- 총: $1.965 (약 2,555원)
```

### 성능 최적화

**1. AMI 사전 설치**
- Prowler 5.16.1 가상환경 사전 설치
- 부팅 시간 단축: 5분 → 30초

**2. Lambda 메모리 최적화**
- Parser: 1024MB (7초 처리)
- 512MB로 줄이면: 14초 소요 (비용 절감 vs 시간 트레이드오프)

**3. S3 Event Trigger**
- .ocsf.json 파일 생성 시 즉시 파싱 시작
- 폴링 방식 대비 10초 단축

**4. Lambda 직접 호출**
- Parser → Report Generator 직접 호출
- S3 Event 중복 설정 문제 해결

**5. 인스턴스 자동 종료**
- 성공/실패 시 모두 자동 종료
- 비용 누수 방지

---

## 장애 처리

### 실패 시나리오 및 처리

**1. Prowler 설치 실패**
```bash
if [ ! -f "/opt/prowler-venv/bin/prowler" ]; then
    echo "[$(date)] ERROR: Prowler not found"
    update_status "FAILED" "Prowler 설치 확인 실패"
    terminate_instance
    exit 1
fi
```

**2. 인증 실패 (Role Assume 실패)**
```bash
CREDENTIALS=$(aws sts assume-role \
    --role-arn "$ROLE_ARN" \
    --role-session-name "prowler-scan-$JOB_ID" \
    --duration-seconds 3600 \
    --query 'Credentials' \
    --output json)

if [ $? -ne 0 ]; then
    echo "[$(date)] ERROR: Role assume failed"
    update_status "FAILED" "인증 실패: Cross-Account Role을 확인하세요"
    terminate_instance
    exit 1
fi
```

**3. Prowler 실행 실패**
```bash
wait $PROWLER_PID
PROWLER_EXIT_CODE=$?

if [ $PROWLER_EXIT_CODE -ne 0 ]; then
    echo "[$(date)] ERROR: Prowler failed with exit code $PROWLER_EXIT_CODE"
    update_status "FAILED" "Prowler 실행 실패 (Exit Code: $PROWLER_EXIT_CODE)"
    terminate_instance
    exit 1
fi
```

**4. 결과 파일 생성 실패**
```bash
OCSF_FILE=$(find /tmp/prowler-output -name "*.ocsf.json" | head -1)
if [ -z "$OCSF_FILE" ]; then
    echo "[$(date)] ERROR: No result file found"
    update_status "FAILED" "결과 파일 생성 실패"
    terminate_instance
    exit 1
fi
```

**5. S3 업로드 실패**
```bash
aws s3 sync /tmp/prowler-output/ \
    s3://$S3_BUCKET/jobs/$JOB_ID/results/ \
    --region ap-northeast-2

if [ $? -ne 0 ]; then
    echo "[$(date)] ERROR: S3 upload failed"
    update_status "FAILED" "S3 업로드 실패: 권한을 확인하세요"
    terminate_instance
    exit 1
fi
```

### 모니터링 및 로깅

**CloudWatch Logs**
```
Log Group: /aws/lambda/prowler-ondemand-start
Log Group: /aws/lambda/prowler-result-parser
Log Group: /aws/lambda/prowler-report-generator
Log Group: /aws/lambda/prowler-check-status
```

**EC2 로그**
```
/var/log/prowler-scan.log
- Prowler 실행 로그
- 진행 상태
- 오류 메시지
```

**SSM Session Manager**
```bash
# 실행 중인 인스턴스 로그 확인
aws ssm start-session --target i-0abcd1234efgh5678

# 로그 확인
tail -f /var/log/prowler-scan.log
```

### 알림 설정 (선택사항)

**SNS Topic 생성**
```bash
aws sns create-topic --name prowler-scan-notifications
```

**Lambda에서 SNS 발행**
```python
# 실패 시 알림
if status == 'FAILED':
    sns.publish(
        TopicArn='arn:aws:sns:ap-northeast-2:REDACTED_ACCOUNT_ID:prowler-scan-notifications',
        Subject=f'Prowler 스캔 실패: {job_id}',
        Message=f'Job ID: {job_id}\n오류: {error_message}'
    )
```

---

## 확장 및 개선 사항

### 향후 개선 계획

**1. 멀티 계정 동시 스캔**
- 현재: 순차 스캔
- 개선: 여러 계정 동시 스캔 (Step Functions 활용)

**2. 스캔 스케줄링**
- EventBridge 규칙으로 정기 스캔 (일간/주간/월간)
- Cron 표현식: `cron(0 2 * * ? *)` (매일 오전 2시)

**3. 결과 비교 및 트렌드 분석**
- 이전 스캔 결과와 비교
- 개선/악화 항목 추적
- 시계열 차트 생성

**4. 커스텀 체크 추가**
- 조직 특화 보안 정책 체크
- Prowler 커스텀 체크 개발

**5. Slack/Teams 통합**
- 스캔 완료 시 메시지 발송
- 주요 발견 사항 요약 전송

**6. 대시보드 개선**
- 실시간 진행 상태 시각화
- 과거 스캔 결과 비교
- 서비스별/심각도별 트렌드

**7. 비용 최적화**
- Spot Instance 활용 (70% 비용 절감)
- Lambda 메모리 최적화
- S3 Intelligent-Tiering

---

## 문제 해결 가이드

### 자주 발생하는 문제

**Q: 스캔이 STARTING 상태에서 멈춤**
```
원인: EC2 인스턴스 시작 실패 또는 User Data 실행 오류
해결:
1. EC2 콘솔에서 인스턴스 상태 확인
2. SSM Session Manager로 접속하여 로그 확인
   tail -f /var/log/cloud-init-output.log
3. IAM Role 권한 확인
```

**Q: 스캔이 RUNNING 상태에서 오래 걸림**
```
원인: 대상 계정의 리소스가 많음
해결:
- 정상 동작 (최대 30분 소요 가능)
- 진행 상태 확인: status.json의 progress 필드
```

**Q: 인증 실패 오류**
```
원인: Cross-Account Role 설정 오류
해결:
1. 대상 계정에 ProwlerExecRole 생성 확인
2. Trust Policy에 prowler-ec2-task-role ARN 추가 확인
3. External ID 일치 확인
```

**Q: 보고서가 생성되지 않음**
```
원인: S3 Event Trigger 미설정 또는 Parser Lambda 오류
해결:
1. S3 버킷 이벤트 알림 설정 확인
2. Parser Lambda CloudWatch Logs 확인
3. 수동으로 Parser Lambda 호출 테스트
```

**Q: 인스턴스가 종료되지 않음**
```
원인: IAM 권한 부족 또는 태그 불일치
해결:
1. prowler-ec2-task-role에 EC2 Terminate 권한 확인
2. 인스턴스 태그 확인: Purpose=Prowler-OnDemand
3. 수동 종료: aws ec2 terminate-instances --instance-ids i-xxx
```

---

## 참고 자료

### 공식 문서
- [Prowler 공식 문서](https://docs.prowler.com)
- [AWS Lambda 개발자 가이드](https://docs.aws.amazon.com/lambda/)
- [KISA ISMS-P](https://isms.kisa.or.kr)
- [OCSF (Open Cybersecurity Schema Framework)](https://schema.ocsf.io)

### 관련 코드
- Lambda 함수: `/home/ec2-user/prowler-automation/lambda-functions/`
- 문서: `/home/ec2-user/prowler-automation/documentation/`
- 웹 인터페이스: `s3://scr.salt-test.com/`

### 버전 정보
- Prowler: 5.16.1
- Python: 3.9 / 3.12
- Chart.js: 3.9.1
- Jinja2: 3.1.2

---

**문서 버전**: 2.0  
**최종 업데이트**: 2026-01-23  
**작성자**: Kiro AI Assistant  
**문의**: AWS Support 또는 시스템 관리자
