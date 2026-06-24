"""
SCR Scan Compare API
- 두 점검 결과의 summary JSON을 비교하여 신규 위반/해결/유지 항목 반환
"""
import json
import boto3

s3 = boto3.client('s3', region_name='ap-northeast-2')
BUCKET = 'dev-scr-results-saltware'

def lambda_handler(event, context):
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,Authorization',
        'Access-Control-Allow-Methods': 'POST,OPTIONS'
    }

    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': headers, 'body': '{}'}

    try:
        body = json.loads(event.get('body', '{}'))
        job_old = body.get('jobIdOld', '')
        job_new = body.get('jobIdNew', '')

        if not job_old or not job_new:
            return {'statusCode': 400, 'headers': headers, 'body': json.dumps({'error': 'jobIdOld and jobIdNew required'})}

        # S3에서 summary JSON 로드
        old_data = load_summary(job_old)
        new_data = load_summary(job_new)

        if not old_data or not new_data:
            return {'statusCode': 404, 'headers': headers, 'body': json.dumps({'error': 'Summary file not found'})}

        # 비교
        result = compare(old_data, new_data, job_old, job_new)

        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(result, ensure_ascii=False)
        }

    except Exception as e:
        print(f"Error: {e}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}


def load_summary(job_id):
    key = f"jobs/{job_id}/prowler-summary-{job_id}.json"
    try:
        resp = s3.get_object(Bucket=BUCKET, Key=key)
        return json.loads(resp['Body'].read())
    except Exception:
        # jobs/ 삭제 후 fallback: reports/{accountId}/{jobId}/ 에서 조회
        account_id = ''
        for p in job_id.split('-'):
            if len(p) == 12 and p.isdigit():
                account_id = p
                break
        try:
            key2 = f"reports/{account_id}/{job_id}/prowler-summary-{job_id}.json"
            resp = s3.get_object(Bucket=BUCKET, Key=key2)
            return json.loads(resp['Body'].read())
        except Exception:
            # 하위 호환: 기존 경로
            try:
                key3 = f"reports/{job_id}/prowler-summary-{job_id}.json"
                resp = s3.get_object(Bucket=BUCKET, Key=key3)
                return json.loads(resp['Body'].read())
            except Exception as e:
                print(f"Failed to load summary for {job_id}: {e}")
                return None


def compare(old_data, new_data, job_old, job_new):
    old_checks = old_data.get('checks', {})
    new_checks = new_data.get('checks', {})
    old_summary = old_data.get('summary', {})
    new_summary = new_data.get('summary', {})

    # 각 check의 상태 (PASS/FAIL) 추출
    old_status = {cid: c.get('status', 'PASS') for cid, c in old_checks.items()}
    new_status = {cid: c.get('status', 'PASS') for cid, c in new_checks.items()}

    all_checks = set(old_status.keys()) | set(new_status.keys())

    new_violations = []    # 이전 PASS → 현재 FAIL (실제 악화)
    resolved = []          # 이전 FAIL → 현재 PASS (실제 개선)
    exception_resolved = []  # 이전 FAIL → 현재 PASS (예외 처리로 전환)
    unchanged_fail = []    # 이전 FAIL → 현재 FAIL
    new_checks_added = []  # 이전에 없던 항목이 FAIL (신규 평가 대상 - 위반)
    new_passes = []        # 이전에 없던 항목이 PASS (신규 평가 대상 - 준수)
    removed_fails = []     # 이전 FAIL → 현재 없음 (평가 대상 제외 - 위반)
    removed_passes = []    # 이전 PASS → 현재 없음 (평가 대상 제외 - 준수)

    for cid in all_checks:
        o = old_status.get(cid)
        n = new_status.get(cid)
        check_info = new_checks.get(cid) or old_checks.get(cid, {})
        # 현재 점검에서 이 체크에 예외가 적용되었는지
        new_check = new_checks.get(cid, {})
        exc_count = new_check.get('exception_count', 0)
        item = {
            'checkId': cid,
            'title': check_info.get('title', ''),
            'titleKr': check_info.get('title_kr', ''),
            'severity': check_info.get('severity', ''),
            'service': check_info.get('service', ''),
            'exceptionCount': exc_count,
        }

        if o is None and n == 'FAIL':
            new_checks_added.append(item)
        elif o is None and n == 'PASS':
            new_passes.append(item)
        elif o == 'PASS' and n == 'FAIL':
            new_violations.append(item)
        elif o == 'FAIL' and n == 'PASS':
            # FAIL → PASS: 예외 처리로 전환된 것인지, 실제 개선인지 구분
            # 현재 체크의 failed_count가 0이고 exception_count > 0이면 예외로 전환
            if exc_count > 0 and new_check.get('failed_count', 0) == 0:
                exception_resolved.append(item)
            else:
                resolved.append(item)
        elif o == 'FAIL' and n == 'FAIL':
            unchanged_fail.append(item)
        elif o == 'FAIL' and n is None:
            removed_fails.append(item)
        elif o == 'PASS' and n is None:
            removed_passes.append(item)

    # 심각도 순 정렬
    sev_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
    sort_key = lambda x: sev_order.get((x.get('severity') or '').lower(), 9)
    new_violations.sort(key=sort_key)
    new_checks_added.sort(key=sort_key)
    new_passes.sort(key=sort_key)
    resolved.sort(key=sort_key)
    exception_resolved.sort(key=sort_key)
    unchanged_fail.sort(key=sort_key)
    removed_fails.sort(key=sort_key)
    removed_passes.sort(key=sort_key)

    # 준수율 변동 중 예외 영향 계산
    old_rate = float(old_summary.get('pass_rate', 0) or 0)
    new_rate = float(new_summary.get('pass_rate', 0) or 0)
    total = new_summary.get('total_checks', 0) or 1
    # 예외로 전환된 체크 수만큼 준수율이 올라간 영향분(%p)
    exception_rate_impact = round(len(exception_resolved) / total * 100, 1)
    rate_delta = round(new_rate - old_rate, 1)
    actual_improvement = round(rate_delta - exception_rate_impact, 1)

    return {
        'jobIdOld': job_old,
        'jobIdNew': job_new,
        'oldSummary': {
            'totalChecks': old_summary.get('total_checks', 0),
            'passedChecks': old_summary.get('passed_checks', 0),
            'failedChecks': old_summary.get('failed_checks', 0),
            'passRate': old_summary.get('pass_rate', 0),
        },
        'newSummary': {
            'totalChecks': new_summary.get('total_checks', 0),
            'passedChecks': new_summary.get('passed_checks', 0),
            'failedChecks': new_summary.get('failed_checks', 0),
            'passRate': new_summary.get('pass_rate', 0),
        },
        'newViolations': new_violations,         # PASS → FAIL
        'newChecksAdded': new_checks_added,      # 없음 → FAIL
        'newPasses': new_passes,                 # 없음 → PASS
        'resolved': resolved,                    # FAIL → PASS (실제 개선)
        'exceptionResolved': exception_resolved, # FAIL → PASS (예외 처리)
        'removedFails': removed_fails,           # FAIL → 없음
        'removedPasses': removed_passes,         # PASS → 없음
        'unchangedFail': len(unchanged_fail),
        'rateDelta': rate_delta,                 # 전체 준수율 변동(%p)
        'exceptionRateImpact': exception_rate_impact,  # 예외 처리 영향분(%p)
        'actualImprovement': actual_improvement, # 실제 개선분(%p)
    }
