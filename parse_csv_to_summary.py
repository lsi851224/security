#!/usr/bin/env python3
"""
Prowler CSV 결과를 스트리밍 파싱하여 SCR 결과 생성.

출력:
  1. prowler-summary-{jobId}.json (경량, ~5MB) - 리소스 체크당 최대 100건
  2. scr-detail-{checkId}.json - 100건 초과 체크만 전체 리소스 별도 파일
  3. scr-report-{jobId}.html - 결과 보고서 (리소스 상위 100건 표시)

메모리 사용: ~10MB 고정 (csv.DictReader 라인 단위 처리)
"""
import csv
import json
import os
import sys
from datetime import datetime, timezone
from collections import defaultdict

import boto3
from botocore.config import Config

csv.field_size_limit(sys.maxsize)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from descriptions_kr import DESCRIPTIONS_KR
from metadata import CHECK_METADATA
from custom_severity_kisa import CUSTOM_SEVERITY_KISA
from recommendations_kr import RECOMMENDATIONS_KR
from titles_kr import TITLES_KR
from scr_checklist import SCR_CHECK_IDS

_TITLES_KR_LOWER = {k.lower(): v for k, v in TITLES_KR.items()}
_DESCRIPTIONS_KR_LOWER = {k.lower(): v for k, v in DESCRIPTIONS_KR.items()}
_RECOMMENDATIONS_KR_LOWER = {k.lower(): v for k, v in RECOMMENDATIONS_KR.items()}
_CUSTOM_SEVERITY_LOWER = {k.lower(): v for k, v in CUSTOM_SEVERITY_KISA.items()}

REGION = os.environ.get('AWS_REGION') or os.environ.get('AWS_DEFAULT_REGION') or 'ap-northeast-2'
MAX_RESOURCES_PER_CHECK = 100

_CHECK_API_MAPPING = {}

_GUIDE_LINKS = {}
_guide_links_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guide_links.json')
try:
    with open(_guide_links_path, 'r', encoding='utf-8') as _f:
        _GUIDE_LINKS = json.load(_f)
except Exception:
    pass
try:
    _mapping_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_api_mapping.json')
    if os.path.exists(_mapping_path):
        with open(_mapping_path, encoding='utf-8') as _f:
            _CHECK_API_MAPPING = json.load(_f)
except Exception as _e:
    print(f'[WARN] check_api_mapping.json load failed: {_e}', file=sys.stderr)


def stderr(msg):
    print(msg, file=sys.stderr, flush=True)


def get_kr(lookup, key):
    if not key:
        return ''
    return lookup.get(key) or lookup.get(key.lower(), '')


SERVICE_NAME_MAP = {
    'accessanalyzer': 'AWS IAM Access Analyzer', 'account': 'AWS Account',
    'acm': 'AWS Certificate Manager', 'apigateway': 'Amazon API Gateway',
    'apigatewayv2': 'Amazon API Gateway V2', 'appstream': 'Amazon AppStream 2.0',
    'athena': 'Amazon Athena', 'autoscaling': 'AWS Auto Scaling',
    'awslambda': 'AWS Lambda', 'backup': 'AWS Backup', 'bedrock': 'Amazon Bedrock',
    'cloudformation': 'AWS CloudFormation', 'cloudfront': 'Amazon CloudFront',
    'cloudtrail': 'AWS CloudTrail', 'cloudwatch': 'Amazon CloudWatch',
    'codeartifact': 'AWS CodeArtifact', 'codebuild': 'AWS CodeBuild',
    'cognito': 'Amazon Cognito', 'config': 'AWS Config',
    'datasync': 'AWS DataSync', 'directconnect': 'AWS Direct Connect',
    'directoryservice': 'AWS Directory Service', 'dlm': 'Amazon Data Lifecycle Manager',
    'dms': 'AWS Database Migration Service', 'documentdb': 'Amazon DocumentDB',
    'drs': 'AWS Elastic Disaster Recovery', 'dynamodb': 'Amazon DynamoDB',
    'ebs': 'Amazon EBS', 'ec2': 'Amazon EC2', 'ecr': 'Amazon ECR',
    'ecs': 'Amazon ECS', 'efs': 'Amazon EFS', 'eks': 'Amazon EKS',
    'elasticache': 'Amazon ElastiCache', 'elasticbeanstalk': 'AWS Elastic Beanstalk',
    'elb': 'Elastic Load Balancing', 'elbv2': 'Elastic Load Balancing V2',
    'emr': 'Amazon EMR', 'eventbridge': 'Amazon EventBridge',
    'fms': 'AWS Firewall Manager', 'fsx': 'Amazon FSx',
    'glacier': 'Amazon S3 Glacier', 'glue': 'AWS Glue',
    'guardduty': 'Amazon GuardDuty', 'iam': 'AWS IAM',
    'inspector2': 'Amazon Inspector', 'kafka': 'Amazon MSK',
    'kinesis': 'Amazon Kinesis', 'kms': 'AWS KMS',
    'lightsail': 'Amazon Lightsail', 'macie': 'Amazon Macie',
    'mq': 'Amazon MQ', 'neptune': 'Amazon Neptune',
    'networkfirewall': 'AWS Network Firewall', 'opensearch': 'Amazon OpenSearch Service',
    'organizations': 'AWS Organizations', 'rds': 'Amazon RDS',
    'redshift': 'Amazon Redshift', 'resourceexplorer2': 'AWS Resource Explorer',
    'route53': 'Amazon Route 53', 's3': 'Amazon S3',
    'sagemaker': 'Amazon SageMaker', 'secretsmanager': 'AWS Secrets Manager',
    'securityhub': 'AWS Security Hub', 'ses': 'Amazon SES',
    'shield': 'AWS Shield', 'sns': 'Amazon SNS', 'sqs': 'Amazon SQS',
    'ssm': 'AWS Systems Manager', 'ssmincidents': 'AWS Systems Manager Incident Manager',
    'storagegateway': 'AWS Storage Gateway', 'transfer': 'AWS Transfer Family',
    'trustedadvisor': 'AWS Trusted Advisor', 'vpc': 'Amazon VPC',
    'waf': 'AWS WAF', 'wafv2': 'AWS WAF V2',
    'wellarchitected': 'AWS Well-Architected Tool', 'workspaces': 'Amazon WorkSpaces',
}


def get_service_display_name(code):
    return SERVICE_NAME_MAP.get((code or '').lower(), (code or '').upper())


def load_status_meta(s3_client, bucket, job_id):
    framework = 'kisa_isms_p_2023_korean_aws'
    account_id = ''
    customer_name = 'N/A'
    try:
        resp = s3_client.get_object(Bucket=bucket, Key=f'jobs/{job_id}/status.json')
        data = json.loads(resp['Body'].read().decode('utf-8'))
        framework = data.get('framework', framework)
        account_id = data.get('accountId', '')
        customer_name = data.get('customerName', 'N/A')
    except Exception as e:
        stderr(f'[WARN] status.json read failed: {e}')
    if customer_name == 'N/A':
        try:
            resp = s3_client.get_object(Bucket=bucket, Key=f'jobs/{job_id}/customer_info.json')
            data = json.loads(resp['Body'].read().decode('utf-8'))
            customer_name = data.get('customerName', 'N/A')
        except Exception:
            pass
    return framework, account_id, customer_name


def load_pre_check_result(path):
    if not path or not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None


def classify_missing_checks(scanned_check_ids, pre_check_result):
    if not pre_check_result or not _CHECK_API_MAPPING:
        return None
    all_missing = SCR_CHECK_IDS - scanned_check_ids
    denied_apis = set(pre_check_result.get('deniedApis', []))
    evaluated = len(scanned_check_ids)
    # pre-check 자체가 실패한 경우(예: 대상 Role에 iam:SimulatePrincipalPolicy 권한조차 없어
    # 권한 시뮬레이션이 불가) → deniedApis 목록을 신뢰할 수 없으므로 커버리지 신뢰 불가.
    pre_failed = (pre_check_result.get('preCheckSucceeded') is False) and bool(pre_check_result.get('errors'))

    base = {
        'totalChecks': 537, 'evaluatedCount': evaluated,
        'deniedApis': sorted(denied_apis),
        'deniedServices': pre_check_result.get('deniedServices', []),
        'preCheckReliable': not pre_failed,
    }

    if pre_failed:
        # 권한 부족으로 점검 자체가 거의 수행되지 못한 상태. 미평가 항목을 '리소스 없음'으로
        # 단정하지 않고 '확인 불가'로 표기하고 저커버리지 경고를 켠다.
        base.update({
            'permissionDeniedCount': 0,
            'noResourcesCount': 0,
            'coverageUnknownCount': len(all_missing),
            'permissionDeniedChecks': [],
            'lowCoverageWarning': True,
        })
        return base

    if not denied_apis:
        base.update({
            'permissionDeniedCount': 0, 'noResourcesCount': len(all_missing),
            'coverageUnknownCount': 0, 'permissionDeniedChecks': [],
            # pre-check는 성공했으나 평가된 항목이 비정상적으로 적으면 경고
            'lowCoverageWarning': evaluated < 10,
        })
        return base

    permission_denied = []
    no_resources = []
    for cid in sorted(all_missing):
        check_apis = set(_CHECK_API_MAPPING.get(cid, []))
        if check_apis & denied_apis:
            permission_denied.append(cid)
        else:
            no_resources.append(cid)
    base.update({
        'permissionDeniedCount': len(permission_denied),
        'noResourcesCount': len(no_resources),
        'coverageUnknownCount': 0,
        'permissionDeniedChecks': permission_denied,
        'lowCoverageWarning': evaluated < 10,
    })
    return base


def extract_resource_info(row, message):
    name = (row.get('RESOURCE_NAME') or '').strip()
    arn = (row.get('RESOURCE_UID') or '').strip() or 'N/A'
    region = (row.get('REGION') or 'N/A').strip() or 'N/A'
    if not name or name == 'N/A':
        if arn == 'N/A':
            name = '계정 레벨 설정'
        elif '/' in arn:
            resource_id = arn.split('/')[-1]
            resource_type = arn.split(':')[-1].split('/')[0]
            name = f'{resource_type.upper()}: {resource_id}'
        elif ':' in arn:
            name = arn.split(':')[-1]
        else:
            name = '리소스 ID 없음'
    return {'name': name, 'arn': arn, 'region': region, 'message': message}


def parse_csv_streaming(csv_path, framework, output_dir, job_id, exceptions=None):
    """
    CSV 스트리밍 파싱. 100건 초과 체크는 detail JSON을 별도 생성.
    예외 목록이 있으면 FAIL → EXCEPTION으로 재분류.
    Returns: parsed dict (summary용, 리소스 100건 제한)
    """
    if exceptions is None:
        exceptions = []
    use_custom_severity = (framework == 'kisa_isms_p_2023_korean_aws_custom')
    checks = defaultdict(lambda: {
        'check_id': '', 'title': '', 'description': '', 'severity': '',
        'service': '', 'status': 'PASS', 'total_resources': 0,
        'passed_resources': [], 'failed_resources': [], 'exception_resources': [],
        'passed_count': 0, 'failed_count': 0, 'exception_count': 0,
        'truncated': False, 'recommendation': '', 'risk': '',
    })
    # detail 파일 핸들 (100건 초과 시 열림)
    detail_handles = {}
    total_findings = 0
    scan_date = ''
    prowler_version = ''

    with open(csv_path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            total_findings += 1
            check_id = (row.get('CHECK_ID') or '').strip()
            if not check_id or check_id not in SCR_CHECK_IDS:
                continue
            if not scan_date:
                scan_date = row.get('TIMESTAMP', '')
                prowler_version = row.get('PROWLER_VERSION', '')

            status = (row.get('STATUS') or '').strip().upper()
            status_extended = (row.get('STATUS_EXTENDED') or '').strip()

            if not checks[check_id]['check_id']:
                service_code = check_id.split('_')[0] if check_id else 'unknown'
                checks[check_id]['check_id'] = check_id
                meta = CHECK_METADATA.get(check_id, {})
                check_title = meta.get('title', row.get('CHECK_TITLE', ''))
                checks[check_id]['title'] = check_title
                checks[check_id]['title_kr'] = get_kr(_TITLES_KR_LOWER, check_title)
                checks[check_id]['description'] = meta.get('description', row.get('DESCRIPTION', ''))
                checks[check_id]['description_kr'] = get_kr(_DESCRIPTIONS_KR_LOWER, check_title)
                csv_severity = (row.get('SEVERITY') or '').strip()
                original_severity = meta.get('severity', csv_severity)
                if use_custom_severity:
                    custom_sev = get_kr(_CUSTOM_SEVERITY_LOWER, check_title)
                    checks[check_id]['severity'] = custom_sev or original_severity
                else:
                    checks[check_id]['severity'] = original_severity
                checks[check_id]['service'] = get_service_display_name(meta.get('service', service_code))
                checks[check_id]['recommendation'] = meta.get('recommendation', '')
                checks[check_id]['recommendation_kr'] = get_kr(_RECOMMENDATIONS_KR_LOWER, check_title)
                checks[check_id]['risk'] = row.get('RISK', '') or meta.get('risk', '')
                # 가이드 링크 추가
                guide_link = _GUIDE_LINKS.get(check_id, '')
                if guide_link and isinstance(guide_link, str) and guide_link.startswith('http'):
                    checks[check_id]['guide_link'] = guide_link

            resource_info = extract_resource_info(row, status_extended)
            checks[check_id]['total_resources'] += 1

            if status == 'PASS':
                checks[check_id]['passed_count'] += 1
                if len(checks[check_id]['passed_resources']) < MAX_RESOURCES_PER_CHECK:
                    checks[check_id]['passed_resources'].append(resource_info)
            elif status == 'FAIL':
                # 예외 매칭 체크
                resource_arn = resource_info.get('arn', '')
                if exceptions and is_exception(check_id, resource_arn, exceptions):
                    checks[check_id]['exception_count'] += 1
                    if len(checks[check_id]['exception_resources']) < MAX_RESOURCES_PER_CHECK:
                        resource_info['exception_reason'] = next(
                            (e.get('reason', '') for e in exceptions
                             if e.get('checkId') == check_id and
                             (e.get('type') == 'ALL' or e.get('resourceArn') == resource_arn or
                              (e.get('type') == 'PATTERN' and __import__('fnmatch').fnmatch(resource_arn, e.get('resourceArn', ''))))),
                            ''
                        )
                        checks[check_id]['exception_resources'].append(resource_info)
                else:
                    checks[check_id]['failed_count'] += 1
                    checks[check_id]['status'] = 'FAIL'
                    if len(checks[check_id]['failed_resources']) < MAX_RESOURCES_PER_CHECK:
                        checks[check_id]['failed_resources'].append(resource_info)
                    else:
                        checks[check_id]['truncated'] = True
                        # detail 파일에 기록
                        if check_id not in detail_handles:
                            detail_path = os.path.join(output_dir, f'scr-detail-{check_id}.json')
                            detail_handles[check_id] = open(detail_path, 'w', encoding='utf-8')
                            # 헤더: 이미 수집된 100건 먼저 기록
                            detail_handles[check_id].write('[\n')
                            for i, r in enumerate(checks[check_id]['failed_resources']):
                                prefix = '' if i == 0 else ','
                                detail_handles[check_id].write(f'{prefix}{json.dumps(r, ensure_ascii=False)}\n')
                        detail_handles[check_id].write(f',{json.dumps(resource_info, ensure_ascii=False)}\n')

    # detail 파일 닫기
    for handle in detail_handles.values():
        handle.write(']\n')
        handle.close()

    detail_checks = list(detail_handles.keys())
    total_exceptions = sum(c['exception_count'] for c in checks.values())
    stderr(f'[INFO] Detail JSON generated for {len(detail_checks)} checks: {detail_checks}')
    stderr(f'[INFO] Exceptions applied: {total_exceptions} resources across checks')

    return {
        'checks': dict(checks),
        'total_findings': total_findings,
        'scan_date': scan_date,
        'prowler_version': prowler_version,
        'detail_checks': detail_checks,
        'exception_count': total_exceptions,
    }


def build_summary(parsed, job_id, framework, account_id, customer_name, pre_check_result):
    checks = parsed['checks']
    metadata = {
        'job_id': job_id, 'scan_date': parsed['scan_date'],
        'prowler_version': parsed['prowler_version'], 'framework': framework,
        'account_id': account_id, 'customer_name': customer_name,
        'total_resources_scanned': parsed['total_findings'],
        'generated_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    }
    total_checks = len(checks)
    passed_checks = sum(1 for c in checks.values() if c['status'] == 'PASS')
    failed_checks = sum(1 for c in checks.values() if c['status'] == 'FAIL')

    severity_stats = defaultdict(lambda: {'total': 0, 'passed': 0, 'failed': 0})
    service_stats = defaultdict(lambda: {'total': 0, 'passed': 0, 'failed': 0, 'display_name': ''})
    for check in checks.values():
        sev = (check.get('severity') or '').lower()
        severity_stats[sev]['total'] += 1
        svc = check['service']
        service_stats[svc]['total'] += 1
        service_stats[svc]['display_name'] = svc
        if check['status'] == 'PASS':
            severity_stats[sev]['passed'] += 1
            service_stats[svc]['passed'] += 1
        else:
            severity_stats[sev]['failed'] += 1
            service_stats[svc]['failed'] += 1

    # 예외 처리 통계
    exception_checks_count = sum(1 for c in checks.values() if c.get('exception_count', 0) > 0)
    total_exception_resources = sum(c.get('exception_count', 0) for c in checks.values())

    summary = {
        'metadata': metadata,
        'summary': {
            'total_checks': total_checks, 'passed_checks': passed_checks,
            'failed_checks': failed_checks,
            'exception_checks': exception_checks_count,
            'total_exception_resources': total_exception_resources,
            'pass_rate': round(passed_checks / total_checks * 100, 1) if total_checks > 0 else 0,
            'by_severity': {
                k: {**v, 'pass_rate': round(v['passed'] / v['total'] * 100, 1) if v['total'] > 0 else 0}
                for k, v in sorted(severity_stats.items(),
                    key=lambda x: {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}.get(x[0], 4))
            },
            'by_service': dict(sorted(service_stats.items(), key=lambda x: x[1]['failed'], reverse=True)[:20]),
        },
        'checks': {k: v for k, v in sorted(checks.items())},
    }
    coverage = classify_missing_checks(set(checks.keys()), pre_check_result)
    if coverage:
        summary['coverage'] = coverage
    return summary


def generate_html_report(summary, job_id, detail_checks):
    """운영 report-generator와 동일한 로직으로 HTML 보고서 생성"""
    from jinja2 import Environment, BaseLoader
    from datetime import timedelta
    import re

    summary_data = summary  # alias

    # UTC → KST 변환
    if 'scan_date' in summary_data['metadata']:
        try:
            scan_date_str = summary_data['metadata']['scan_date']
            if 'T' in scan_date_str:
                utc_time = datetime.fromisoformat(scan_date_str.replace('Z', ''))
            else:
                utc_time = datetime.strptime(scan_date_str, '%Y-%m-%d %H:%M:%S')
            kst_time = utc_time + timedelta(hours=9)
            hour = kst_time.hour
            am_pm = 'AM' if hour < 12 else 'PM'
            display_hour = hour if hour <= 12 else hour - 12
            if display_hour == 0:
                display_hour = 12
            formatted_date = f"{kst_time.year}. {kst_time.month}. {kst_time.day}. {am_pm} {display_hour}:{kst_time.minute:02d}:{kst_time.second:02d}"
            summary_data['metadata']['scan_date_kst'] = formatted_date
        except Exception:
            summary_data['metadata']['scan_date_kst'] = summary_data['metadata']['scan_date']
    else:
        summary_data['metadata']['scan_date_kst'] = 'N/A'

    customer_name = summary_data['metadata'].get('customer_name', 'N/A')
    account_id = summary_data['metadata'].get('account_id', 'N/A')
    generated_at = summary_data['metadata']['scan_date_kst']

    # 템플릿 로드
    template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report-template.html')
    with open(template_path, 'r', encoding='utf-8') as f:
        template_str = f.read()

    # 서비스 데이터 정렬
    services_sorted = sorted(
        summary_data['summary']['by_service'].items(),
        key=lambda x: x[1]['failed'], reverse=True)
    top_services_8 = services_sorted[:8]
    top_services_10 = services_sorted[:10]

    # 부적합 항목 정렬
    severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
    all_failed_checks = [
        (cid, c) for cid, c in summary_data['checks'].items() if c['status'] == 'FAIL']
    all_failed_checks.sort(
        key=lambda x: (severity_order.get(x[1]['severity'].lower(), 4), -x[1].get('failed_count', len(x[1]['failed_resources']))))

    all_checks_sorted = [(cid, c) for cid, c in summary_data['checks'].items()]
    all_checks_sorted.sort(
        key=lambda x: (severity_order.get(x[1]['severity'].lower(), 4), -x[1].get('failed_count', len(x[1]['failed_resources']))))

    # 예외 처리된 체크 목록
    exception_checks_list = [
        (cid, c) for cid, c in summary_data['checks'].items() if c.get('exception_count', 0) > 0]
    exception_checks_list.sort(
        key=lambda x: (severity_order.get(x[1]['severity'].lower(), 4), -x[1].get('exception_count', 0)))

    # Jinja2 렌더링
    def md_to_html(text):
        if not text:
            return ''
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', str(text))
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
        lines = text.split('\n')
        result = []
        in_list = False
        for line in lines:
            s = line.strip()
            if s.startswith('- '):
                if not in_list:
                    result.append('<ul>')
                    in_list = True
                result.append(f'<li>{s[2:]}</li>')
            else:
                if in_list:
                    result.append('</ul>')
                    in_list = False
                if s:
                    result.append(f'{s}<br>')
        if in_list:
            result.append('</ul>')
        return '\n'.join(result)

    env = Environment(loader=BaseLoader())
    env.filters['md_to_html'] = md_to_html
    template = env.from_string(template_str)
    html = template.render(
        customer_name=customer_name,
        account_id=account_id,
        generated_at=generated_at,
        metadata=summary_data['metadata'],
        summary=summary_data['summary'],
        checks=summary_data['checks'],
        top_services_8=top_services_8,
        top_services_10=top_services_10,
        all_failed_checks=all_failed_checks,
        all_checks_sorted=all_checks_sorted,
        exception_checks_list=exception_checks_list,
        framework_total_checks=537,
        coverage=summary_data.get('coverage'),
        detail_checks=detail_checks,
        max_resources=MAX_RESOURCES_PER_CHECK,
        job_id=job_id,
    )
    return html


def upload_results(s3_client, bucket, job_id, summary, html, output_dir, detail_checks):
    """S3에 summary, HTML, detail ZIP 업로드"""
    import zipfile

    # summary JSON (내부 처리용, 다운로드 목록에 미노출)
    summary_key = f'jobs/{job_id}/prowler-summary-{job_id}.json'
    s3_client.put_object(Bucket=bucket, Key=summary_key,
        Body=json.dumps(summary, ensure_ascii=False, indent=2).encode('utf-8'),
        ContentType='application/json')
    stderr(f'[INFO] summary uploaded: s3://{bucket}/{summary_key}')

    # HTML 보고서
    report_key = f'jobs/{job_id}/scr-report-{job_id}.html'
    s3_client.put_object(Bucket=bucket, Key=report_key,
        Body=html.encode('utf-8'), ContentType='text/html; charset=utf-8')
    stderr(f'[INFO] report uploaded: s3://{bucket}/{report_key}')

    # detail JSON → zip 압축 (100건 초과 체크가 있을 때만)
    if detail_checks:
        zip_path = os.path.join(output_dir, f'scr-details-{job_id}.zip')
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for check_id in detail_checks:
                detail_path = os.path.join(output_dir, f'scr-detail-{check_id}.json')
                if os.path.exists(detail_path):
                    zf.write(detail_path, f'scr-detail-{check_id}.json')
        zip_key = f'jobs/{job_id}/scr-details-{job_id}.zip'
        with open(zip_path, 'rb') as f:
            s3_client.put_object(Bucket=bucket, Key=zip_key,
                Body=f.read(), ContentType='application/zip')
        zip_size_kb = os.path.getsize(zip_path) / 1024
        stderr(f'[INFO] details zip uploaded: {zip_key} ({zip_size_kb:.1f} KB, {len(detail_checks)} checks)')

    # 보존용 복사 (reports/{accountId}/{jobId}/)
    account_id = summary['metadata'].get('account_id', 'unknown')
    try:
        preserve_prefix = f'reports/{account_id}/{job_id}/'
        s3_client.copy_object(Bucket=bucket,
            CopySource={'Bucket': bucket, 'Key': report_key},
            Key=f'{preserve_prefix}scr-report-{job_id}.html')
        s3_client.copy_object(Bucket=bucket,
            CopySource={'Bucket': bucket, 'Key': summary_key},
            Key=f'{preserve_prefix}prowler-summary-{job_id}.json')
        if detail_checks:
            zip_key = f'jobs/{job_id}/scr-details-{job_id}.zip'
            s3_client.copy_object(Bucket=bucket,
                CopySource={'Bucket': bucket, 'Key': zip_key},
                Key=f'{preserve_prefix}scr-details-{job_id}.zip')
        stderr(f'[INFO] preserved to: {preserve_prefix}')
    except Exception as e:
        stderr(f'[WARN] preserve copy failed: {e}')


def write_dynamodb_summary(summary, job_id):
    try:
        table_name = os.environ.get('DDB_SCAN_SUMMARY', 'scr-scan-summary')
        ddb = boto3.resource('dynamodb', region_name=REGION)
        table = ddb.Table(table_name)
        table.put_item(Item={
            'accountId': summary['metadata'].get('account_id', '') or 'unknown',
            'jobId': job_id,
            'timestamp': summary['metadata'].get('generated_at', ''),
            'framework': summary['metadata'].get('framework', ''),
            'customerName': summary['metadata'].get('customer_name', ''),
            'totalChecks': summary['summary']['total_checks'],
            'passedChecks': summary['summary']['passed_checks'],
            'failedChecks': summary['summary']['failed_checks'],
            'passRate': str(summary['summary']['pass_rate']),
            'bySeverity': json.dumps(summary['summary']['by_severity'], ensure_ascii=False),
        })
        stderr(f'[INFO] DynamoDB scan-summary written: {job_id}')
    except Exception as e:
        stderr(f'[WARN] DynamoDB write failed (non-fatal): {e}')


def load_exceptions(account_id):
    """DynamoDB에서 해당 계정의 예외 목록을 로드 (만료된 예외 제외)"""
    try:
        ddb_table = os.environ.get('DDB_TABLE', 'scr-job-metadata')
        exceptions_table = ddb_table.replace('job-metadata', 'exceptions')
        ddb = boto3.resource('dynamodb', region_name=REGION)
        table = ddb.Table(exceptions_table)
        response = table.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key('accountId').eq(account_id)
        )
        items = response.get('Items', [])
        # 만료된 예외 필터링 (expiresAt < now)
        now_iso = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        active = []
        expired = 0
        for exc in items:
            exp = exc.get('expiresAt', '')
            if exp and exp < now_iso:
                expired += 1
                continue
            active.append(exc)
        stderr(f'[INFO] Loaded {len(active)} active exceptions for account {account_id} (expired excluded: {expired})')
        return active
    except Exception as e:
        stderr(f'[WARN] Failed to load exceptions: {e}')
        return []


def is_exception(check_id, resource_arn, exceptions):
    """리소스가 예외 대상인지 판단"""
    import fnmatch as _fnmatch
    for exc in exceptions:
        exc_check_id = exc.get('checkId', '')
        if exc_check_id != check_id:
            continue
        exc_type = exc.get('type', 'RESOURCE')
        exc_arn = exc.get('resourceArn', '')
        if exc_type == 'ALL' and exc_arn == '*':
            return True
        elif exc_type == 'PATTERN':
            if _fnmatch.fnmatch(resource_arn, exc_arn):
                return True
        elif exc_type == 'RESOURCE':
            if resource_arn == exc_arn:
                return True
    return False


def main():
    if len(sys.argv) < 4:
        stderr('Usage: parse_csv_to_summary.py <csv_path> <job_id> <bucket> [pre_check_path]')
        sys.exit(2)

    csv_path = sys.argv[1]
    job_id = sys.argv[2]
    bucket = sys.argv[3]
    pre_check_path = sys.argv[4] if len(sys.argv) > 4 else None

    if not os.path.exists(csv_path):
        stderr(f'[ERROR] CSV not found: {csv_path}')
        sys.exit(1)

    output_dir = os.path.dirname(csv_path)
    s3_client = boto3.client('s3', region_name=REGION,
        config=Config(retries={'max_attempts': 5, 'mode': 'standard'}))

    framework, account_id, customer_name = load_status_meta(s3_client, bucket, job_id)
    pre_check_result = load_pre_check_result(pre_check_path)

    # 예외 목록 로드
    exceptions = load_exceptions(account_id)

    stderr(f'[INFO] csv: {csv_path} ({os.path.getsize(csv_path)/1024/1024:.1f} MB)')
    stderr(f'[INFO] framework={framework}, account={account_id}, customer={customer_name}')
    stderr(f'[INFO] exceptions loaded: {len(exceptions)}')

    # 파싱 (summary + detail JSON 동시 생성)
    parsed = parse_csv_streaming(csv_path, framework, output_dir, job_id, exceptions)
    stderr(f'[INFO] parsed: {parsed["total_findings"]} findings, {parsed.get("exception_count", 0)} exceptions applied')

    if parsed['total_findings'] == 0:
        stderr('[ERROR] CSV empty')
        sys.exit(3)

    # summary 생성
    summary = build_summary(parsed, job_id, framework, account_id, customer_name, pre_check_result)
    s = summary['summary']
    stderr(f'[INFO] summary: total={s["total_checks"]}, passed={s["passed_checks"]}, failed={s["failed_checks"]}')

    # SCR 프레임워크에서만 보고서 생성
    if framework == 'kisa_isms_p_2023_korean_aws_custom':
        html = generate_html_report(summary, job_id, parsed['detail_checks'])
        upload_results(s3_client, bucket, job_id, summary, html, output_dir, parsed['detail_checks'])
        write_dynamodb_summary(summary, job_id)
    else:
        stderr(f'[INFO] non-SCR framework ({framework}) - report generation skipped')

    stderr('[INFO] parse_csv_to_summary.py complete')


if __name__ == '__main__':
    main()
