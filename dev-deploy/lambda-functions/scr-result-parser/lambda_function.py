import json
import os
import boto3
from datetime import datetime
from collections import defaultdict
from descriptions_kr import DESCRIPTIONS_KR
from metadata import CHECK_METADATA
from custom_severity_kisa import CUSTOM_SEVERITY_KISA
from recommendations_kr import RECOMMENDATIONS_KR
from titles_kr import TITLES_KR
from scr_checklist import SCR_CHECK_IDS

s3_client = boto3.client('s3')

# 체크 ID -> 사용 API 매핑 로드 (Lambda 패키지 루트에서 로드)
_CHECK_API_MAPPING = {}
try:
    _mapping_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_api_mapping.json')
    with open(_mapping_path, encoding='utf-8') as _f:
        _CHECK_API_MAPPING = json.load(_f)
    print(f'[INIT] check_api_mapping loaded: {len(_CHECK_API_MAPPING)} checks')
except Exception as _e:
    print(f'[WARN] check_api_mapping.json load failed: {_e}')

# 대소문자 무시 매칭용 lookup 딕셔너리 생성
_TITLES_KR_LOWER = {k.lower(): v for k, v in TITLES_KR.items()}
_DESCRIPTIONS_KR_LOWER = {k.lower(): v for k, v in DESCRIPTIONS_KR.items()}
_RECOMMENDATIONS_KR_LOWER = {k.lower(): v for k, v in RECOMMENDATIONS_KR.items()}
_CUSTOM_SEVERITY_LOWER = {k.lower(): v for k, v in CUSTOM_SEVERITY_KISA.items()}

def get_kr(lookup, key):
    """정확 매칭 → 대소문자 무시 매칭 순서로 조회"""
    return lookup.get(key) or lookup.get(key.lower(), '')

# AWS 서비스명 매핑 (공식 명칭)
SERVICE_NAME_MAP = {
    'accessanalyzer': 'AWS IAM Access Analyzer',
    'account': 'AWS Account',
    'acm': 'AWS Certificate Manager',
    'apigateway': 'Amazon API Gateway',
    'apigatewayv2': 'Amazon API Gateway V2',
    'appstream': 'Amazon AppStream 2.0',
    'athena': 'Amazon Athena',
    'autoscaling': 'AWS Auto Scaling',
    'awslambda': 'AWS Lambda',
    'backup': 'AWS Backup',
    'bedrock': 'Amazon Bedrock',
    'cloudformation': 'AWS CloudFormation',
    'cloudfront': 'Amazon CloudFront',
    'cloudtrail': 'AWS CloudTrail',
    'cloudwatch': 'Amazon CloudWatch',
    'codeartifact': 'AWS CodeArtifact',
    'codebuild': 'AWS CodeBuild',
    'cognito': 'Amazon Cognito',
    'config': 'AWS Config',
    'datasync': 'AWS DataSync',
    'directconnect': 'AWS Direct Connect',
    'directoryservice': 'AWS Directory Service',
    'dlm': 'Amazon Data Lifecycle Manager',
    'dms': 'AWS Database Migration Service',
    'documentdb': 'Amazon DocumentDB',
    'drs': 'AWS Elastic Disaster Recovery',
    'dynamodb': 'Amazon DynamoDB',
    'ebs': 'Amazon EBS',
    'ec2': 'Amazon EC2',
    'ecr': 'Amazon ECR',
    'ecs': 'Amazon ECS',
    'efs': 'Amazon EFS',
    'eks': 'Amazon EKS',
    'elasticache': 'Amazon ElastiCache',
    'elasticbeanstalk': 'AWS Elastic Beanstalk',
    'elb': 'Elastic Load Balancing',
    'elbv2': 'Elastic Load Balancing V2',
    'emr': 'Amazon EMR',
    'eventbridge': 'Amazon EventBridge',
    'fms': 'AWS Firewall Manager',
    'fsx': 'Amazon FSx',
    'glacier': 'Amazon S3 Glacier',
    'glue': 'AWS Glue',
    'guardduty': 'Amazon GuardDuty',
    'iam': 'AWS IAM',
    'inspector2': 'Amazon Inspector',
    'kafka': 'Amazon MSK',
    'kinesis': 'Amazon Kinesis',
    'kms': 'AWS KMS',
    'lightsail': 'Amazon Lightsail',
    'macie': 'Amazon Macie',
    'mq': 'Amazon MQ',
    'neptune': 'Amazon Neptune',
    'networkfirewall': 'AWS Network Firewall',
    'opensearch': 'Amazon OpenSearch Service',
    'organizations': 'AWS Organizations',
    'rds': 'Amazon RDS',
    'redshift': 'Amazon Redshift',
    'resourceexplorer2': 'AWS Resource Explorer',
    'route53': 'Amazon Route 53',
    's3': 'Amazon S3',
    'sagemaker': 'Amazon SageMaker',
    'secretsmanager': 'AWS Secrets Manager',
    'securityhub': 'AWS Security Hub',
    'ses': 'Amazon SES',
    'shield': 'AWS Shield',
    'sns': 'Amazon SNS',
    'sqs': 'Amazon SQS',
    'ssm': 'AWS Systems Manager',
    'ssmincidents': 'AWS Systems Manager Incident Manager',
    'storagegateway': 'AWS Storage Gateway',
    'transfer': 'AWS Transfer Family',
    'trustedadvisor': 'AWS Trusted Advisor',
    'vpc': 'Amazon VPC',
    'waf': 'AWS WAF',
    'wafv2': 'AWS WAF V2',
    'wellarchitected': 'AWS Well-Architected Tool',
    'workspaces': 'Amazon WorkSpaces'
}

def get_service_display_name(service_code):
    """서비스 코드를 공식 서비스명으로 변환"""
    return SERVICE_NAME_MAP.get(service_code.lower(), service_code.upper())


def _mark_job_failed(bucket, job_id, reason):
    """status.json과 DynamoDB를 FAILED로 업데이트"""
    from datetime import timezone
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    
    # 1) status.json 업데이트 (기존 값 유지하며 status만 FAILED로)
    status_key = f"jobs/{job_id}/status.json"
    try:
        existing = {}
        try:
            resp = s3_client.get_object(Bucket=bucket, Key=status_key)
            existing = json.loads(resp['Body'].read().decode('utf-8'))
        except Exception:
            pass
        
        existing.update({
            'status': 'FAILED',
            'progress': 0,
            'message': reason,
            'timestamp': now,
        })
        s3_client.put_object(
            Bucket=bucket,
            Key=status_key,
            Body=json.dumps(existing, ensure_ascii=False),
            ContentType='application/json'
        )
    except Exception as e:
        print(f"[WARN] status.json 업데이트 실패: {e}")
    
    # 2) DynamoDB 업데이트 (jobId에서 username 추출: 예 20260512-silim-...)
    try:
        parts = job_id.split('-')
        username = parts[1] if len(parts) >= 2 else ''
        if username:
            ddb = boto3.client('dynamodb', region_name='ap-northeast-2')
            ddb.update_item(
                TableName='dev-scr-job-metadata',
                Key={'username': {'S': username}, 'jobId': {'S': job_id}},
                UpdateExpression='SET #s = :s, progress = :p, message = :m, #ts = :t',
                ExpressionAttributeNames={'#s': 'status', '#ts': 'timestamp'},
                ExpressionAttributeValues={
                    ':s': {'S': 'FAILED'},
                    ':p': {'N': '0'},
                    ':m': {'S': reason},
                    ':t': {'S': now},
                }
            )
    except Exception as e:
        print(f"[WARN] DynamoDB FAILED 업데이트 실패: {e}")


def _load_pre_check_result(bucket, job_id):
    """entrypoint.sh가 생성한 access-denied-pre-check.json 로드"""
    try:
        key = f"jobs/{job_id}/results/access-denied-pre-check.json"
        resp = s3_client.get_object(Bucket=bucket, Key=key)
        return json.loads(resp['Body'].read().decode('utf-8'))
    except Exception as e:
        print(f"[INFO] pre-check 결과 없음 ({e}). 분류 비활성화.")
        return None


def _classify_missing_checks(summary, pre_check_result):
    """
    SCR 537 화이트리스트 - Prowler 결과 = 누락 체크
    누락 체크를 두 종류로 분류:
    - permissionDenied: 매핑된 API 중 1개 이상이 사전 검증에서 denied
    - noResources: 그 외 (리소스 0개로 추정)
    """
    if not pre_check_result or not _CHECK_API_MAPPING:
        return None

    scanned_check_ids = set(summary.get('checks', {}).keys())
    all_missing = SCR_CHECK_IDS - scanned_check_ids

    denied_apis = set(pre_check_result.get('deniedApis', []))
    if not denied_apis:
        # 사전 검증 통과 = 모든 누락은 리소스 없음
        return {
            'totalChecks': 537,
            'evaluatedCount': len(scanned_check_ids),
            'permissionDeniedCount': 0,
            'noResourcesCount': len(all_missing),
            'permissionDeniedChecks': [],
            'deniedApis': [],
            'deniedServices': [],
        }

    permission_denied = []
    no_resources = []

    for cid in sorted(all_missing):
        check_apis = set(_CHECK_API_MAPPING.get(cid, []))
        if check_apis & denied_apis:
            permission_denied.append(cid)
        else:
            no_resources.append(cid)

    return {
        'totalChecks': 537,
        'evaluatedCount': len(scanned_check_ids),
        'permissionDeniedCount': len(permission_denied),
        'noResourcesCount': len(no_resources),
        'permissionDeniedChecks': permission_denied,
        'deniedApis': sorted(denied_apis),
        'deniedServices': pre_check_result.get('deniedServices', []),
    }


def lambda_handler(event, context):
    """
    Prowler OCSF JSON 결과를 파싱하여 점검 항목별 요약 JSON 생성
    """
    try:
        # S3 이벤트에서 파일 정보 추출
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        print(f"Processing file: s3://{bucket}/{key}")
        
        # 파일명 필터링 (prowler-output-*.ocsf.json만 처리)
        if not (key.endswith('.ocsf.json') and 'prowler-output-' in key):
            print(f"Skipping file: {key}")
            return {'statusCode': 200, 'body': 'File skipped'}
        
        # Job ID 추출 (예: jobs/20260119-silim-REDACTED_ACCOUNT_ID-25ebd5a8/...)
        job_id = key.split('/')[1] if key.startswith('jobs/') else 'unknown'
        
        # status.json에서 framework 확인
        try:
            status_key = f"jobs/{job_id}/status.json"
            status_response = s3_client.get_object(Bucket=bucket, Key=status_key)
            status_data = json.loads(status_response['Body'].read().decode('utf-8'))
            framework = status_data.get('framework', 'kisa_isms_p_2023_korean_aws')
            
            # Saltware SCR 프레임워크가 아니면 파싱 스킵
            if framework != 'kisa_isms_p_2023_korean_aws_custom':
                print(f"Skipping parsing for non-SCR framework: {framework}")
                return {'statusCode': 200, 'body': f'Parsing skipped for framework: {framework}'}
        except Exception as e:
            print(f"Warning: Could not read framework from status.json: {e}")
            # 기본값으로 진행
        
        # Prowler JSON 다운로드 및 파싱
        print(f"Downloading JSON from S3...")
        response = s3_client.get_object(Bucket=bucket, Key=key)
        prowler_data = json.loads(response['Body'].read().decode('utf-8'))
        
        print(f"Total records: {len(prowler_data)}")
        
        # 빈 결과만 처리 (Prowler가 결과 자체를 못 만든 경우)
        if len(prowler_data) == 0:
            reason = "Prowler 결과 파일이 비어 있습니다. Prowler 실행 자체가 실패했을 가능성이 있습니다."
            print(f"[WARNING] {reason}")
            _mark_job_failed(bucket, job_id, reason)
            return {
                'statusCode': 200,
                'body': json.dumps({'message': 'Marked as FAILED due to empty results'})
            }
        
        # 요약 데이터 생성
        summary = parse_prowler_results(prowler_data, job_id, bucket)
        
        # ========== 평가 신뢰도 분류 (사전 권한 검증 결과 기반) ==========
        pre_check_result = _load_pre_check_result(bucket, job_id)
        coverage = _classify_missing_checks(summary, pre_check_result)
        if coverage:
            summary['coverage'] = coverage
            print(f"Coverage: evaluated={coverage['evaluatedCount']}, "
                  f"permissionDenied={coverage['permissionDeniedCount']}, "
                  f"noResources={coverage['noResourcesCount']}")
        
        # 요약 JSON을 S3에 저장
        summary_key = f"jobs/{job_id}/prowler-summary-{job_id}.json"
        s3_client.put_object(
            Bucket=bucket,
            Key=summary_key,
            Body=json.dumps(summary, ensure_ascii=False, indent=2),
            ContentType='application/json'
        )
        
        print(f"Summary saved to: s3://{bucket}/{summary_key}")
        
        # DynamoDB에 점검 요약 데이터 저장
        try:
            ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
            summary_table = ddb.Table('dev-scr-scan-summary')
            summary_item = {
                'accountId': summary['metadata'].get('account_id', ''),
                'jobId': job_id,
                'timestamp': summary['metadata'].get('generated_at', ''),
                'framework': summary['metadata'].get('framework', ''),
                'customerName': summary['metadata'].get('customer_name', ''),
                'totalChecks': summary['summary']['total_checks'],
                'passedChecks': summary['summary']['passed_checks'],
                'failedChecks': summary['summary']['failed_checks'],
                'passRate': str(summary['summary']['pass_rate']),
                'bySeverity': json.dumps(summary['summary']['by_severity'], ensure_ascii=False),
            }
            summary_table.put_item(Item=summary_item)
            print(f"Scan summary saved to DynamoDB: {job_id}")
        except Exception as ddb_err:
            print(f"DynamoDB scan summary write failed (non-fatal): {ddb_err}")
        
        # 보고서 생성 Lambda 호출
        lambda_client = boto3.client('lambda')
        report_payload = {
            'Records': [{
                's3': {
                    'bucket': {'name': bucket},
                    'object': {'key': summary_key}
                }
            }]
        }
        
        print(f"Invoking report generator Lambda...")
        lambda_client.invoke(
            FunctionName='dev-scr-report-generator',
            InvocationType='Event',  # 비동기 호출
            Payload=json.dumps(report_payload)
        )
        
        print(f"Report generator invoked successfully")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Success',
                'summary_file': summary_key,
                'total_checks': summary['summary']['total_checks']
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        raise e


def parse_prowler_results(data, job_id, bucket):
    """
    Prowler 결과를 점검 항목별로 집계
    """
    # status.json에서 framework 및 accountId 정보 가져오기
    framework = 'kisa_isms_p_2023_korean_aws'  # 기본값
    use_custom_severity = False
    account_id = ''
    customer_name = 'N/A'
    
    try:
        status_key = f"jobs/{job_id}/status.json"
        status_response = s3_client.get_object(Bucket=bucket, Key=status_key)
        status_data = json.loads(status_response['Body'].read().decode('utf-8'))
        framework = status_data.get('framework', framework)
        account_id = status_data.get('accountId', '')
        customer_name = status_data.get('customerName', 'N/A')
        
        # 커스텀 심각도 프레임워크인지 확인
        if framework == 'kisa_isms_p_2023_korean_aws_custom':
            use_custom_severity = True
            print(f"Using custom severity mapping for framework: {framework}")
        
        print(f"Customer: {customer_name}, Account: {account_id}")
    except Exception as e:
        print(f"Warning: Could not read from status.json: {e}")
    
    # customer_info.json에서 customerName 가져오기 (Fargate가 status.json을 덮어쓰므로)
    if customer_name == 'N/A':
        try:
            customer_info_key = f"jobs/{job_id}/customer_info.json"
            customer_info_response = s3_client.get_object(Bucket=bucket, Key=customer_info_key)
            customer_info_data = json.loads(customer_info_response['Body'].read().decode('utf-8'))
            customer_name = customer_info_data.get('customerName', 'N/A')
            print(f"Customer name loaded from customer_info.json: {customer_name}")
        except Exception as e:
            print(f"Warning: Could not read from customer_info.json: {e}")
    
    # 메타데이터 추출
    first_item = data[0] if data else {}
    metadata = {
        'job_id': job_id,
        'scan_date': first_item.get('finding_info', {}).get('created_time_dt', ''),
        'prowler_version': first_item.get('metadata', {}).get('product', {}).get('version', ''),
        'framework': framework,
        'account_id': account_id,
        'customer_name': customer_name,
        'total_resources_scanned': len(data),
        'generated_at': datetime.utcnow().isoformat() + 'Z'
    }
    
    # 점검 항목별 집계
    checks = defaultdict(lambda: {
        'check_id': '',
        'title': '',
        'description': '',
        'severity': '',
        'service': '',
        'status': 'PASS',
        'total_resources': 0,
        'passed_resources': [],
        'failed_resources': [],
        'recommendation': '',
        'risk': ''
    })
    
    for item in data:
        check_id = item.get('metadata', {}).get('event_code', '')
        if not check_id:
            continue
        
        # SCR 화이트리스트 필터: prowler-checks-546_Check.xlsx 기준 537개 점검 항목만 통과
        # (DEPRECATED 1건, Shield Advanced 6건, 미구현/유료 2건 제외)
        if check_id not in SCR_CHECK_IDS:
            continue
        
        status = item.get('status_code', '')
        
        # 기본 정보 설정 (첫 번째 항목 기준)
        if not checks[check_id]['check_id']:
            service_code = check_id.split('_')[0] if check_id else 'unknown'
            checks[check_id]['check_id'] = check_id
            
            # 메타데이터에서 정보 가져오기
            meta = CHECK_METADATA.get(check_id, {})
            check_title = meta.get('title', item.get('finding_info', {}).get('title', ''))
            
            # 제목 - 한글 우선
            checks[check_id]['title'] = check_title
            checks[check_id]['title_kr'] = get_kr(_TITLES_KR_LOWER, check_title)
            
            # 설명 - 한글 번역 우선
            original_desc = item.get('finding_info', {}).get('desc', '')
            checks[check_id]['description'] = meta.get('description', original_desc)
            checks[check_id]['description_kr'] = get_kr(_DESCRIPTIONS_KR_LOWER, check_title)
            
            # 중요도 설정 - 커스텀 중요도 우선 적용
            original_severity = meta.get('severity', item.get('severity', ''))
            if use_custom_severity:
                # 커스텀 중요도 매핑에서 찾기 (check title 기준)
                custom_sev = get_kr(_CUSTOM_SEVERITY_LOWER, check_title)
                if custom_sev:
                    checks[check_id]['severity'] = custom_sev
                    print(f"Applied custom severity for {check_id}: {original_severity} -> {custom_sev}")
                else:
                    checks[check_id]['severity'] = original_severity
            else:
                checks[check_id]['severity'] = original_severity
            
            checks[check_id]['service'] = get_service_display_name(meta.get('service', service_code))
            
            # 권장 사항 - 한글 번역 우선
            checks[check_id]['recommendation'] = meta.get('recommendation', '')
            checks[check_id]['recommendation_kr'] = get_kr(_RECOMMENDATIONS_KR_LOWER, check_title)
        
        # 리소스 정보 추출
        resource_info = extract_resource_info(item)
        checks[check_id]['total_resources'] += 1
        
        # 적합/부적합 분류
        if status == 'PASS':
            checks[check_id]['passed_resources'].append(resource_info)
        elif status == 'FAIL':
            checks[check_id]['failed_resources'].append(resource_info)
            checks[check_id]['status'] = 'FAIL'
    
    # 통계 계산
    total_checks = len(checks)
    passed_checks = sum(1 for c in checks.values() if c['status'] == 'PASS')
    failed_checks = sum(1 for c in checks.values() if c['status'] == 'FAIL')
    
    # 심각도별 통계
    severity_stats = defaultdict(lambda: {'total': 0, 'passed': 0, 'failed': 0})
    for check in checks.values():
        severity = check['severity'].lower()  # 소문자로 정규화
        severity_stats[severity]['total'] += 1
        if check['status'] == 'PASS':
            severity_stats[severity]['passed'] += 1
        else:
            severity_stats[severity]['failed'] += 1
    
    # 서비스별 통계
    service_stats = defaultdict(lambda: {'total': 0, 'passed': 0, 'failed': 0, 'display_name': ''})
    for check in checks.values():
        service = check['service']
        service_stats[service]['total'] += 1
        service_stats[service]['display_name'] = service
        if check['status'] == 'PASS':
            service_stats[service]['passed'] += 1
        else:
            service_stats[service]['failed'] += 1
    
    # 요약 JSON 구조
    summary = {
        'metadata': metadata,
        'summary': {
            'total_checks': total_checks,
            'passed_checks': passed_checks,
            'failed_checks': failed_checks,
            'pass_rate': round(passed_checks / total_checks * 100, 1) if total_checks > 0 else 0,
            'by_severity': {
                k: {**v, 'pass_rate': round(v['passed'] / v['total'] * 100, 1) if v['total'] > 0 else 0}
                for k, v in sorted(severity_stats.items(), 
                    key=lambda x: {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}.get(x[0], 4))
            },
            'by_service': dict(sorted(service_stats.items(), key=lambda x: x[1]['failed'], reverse=True)[:20])
        },
        'checks': {k: v for k, v in sorted(checks.items())}
    }
    
    return summary


def extract_resource_info(item):
    """
    Prowler 항목에서 리소스 정보 추출
    N/A 대신 명확한 정보 표시
    """
    resources = item.get('resources', [])
    message = item.get('message', '')
    
    # 리소스가 없는 경우 = 계정 레벨 설정
    if not resources:
        return {
            'name': '계정 레벨 설정',
            'arn': 'N/A',
            'region': item.get('region', 'N/A'),
            'message': message
        }
    
    resource = resources[0]
    metadata = resource.get('data', {}).get('metadata', {})
    
    # 리소스 이름 처리
    name = metadata.get('name', '')
    arn = metadata.get('arn', 'N/A')
    region = resource.get('region', 'N/A')
    
    # 이름이 없거나 N/A인 경우
    if not name or name == 'N/A':
        # ARN이 N/A인 경우 = 계정 레벨 설정
        if not arn or arn == 'N/A':
            name = '계정 레벨 설정'
        # ARN이 있는 경우 = 리소스 ID 추출
        else:
            if '/' in arn:
                resource_id = arn.split('/')[-1]
                resource_type = arn.split(':')[-1].split('/')[0]
                name = f"{resource_type.upper()}: {resource_id}"
            elif ':' in arn:
                name = arn.split(':')[-1]
            else:
                name = '리소스 ID 없음'
    
    return {
        'name': name,
        'arn': arn,
        'region': region,
        'message': message
    }
