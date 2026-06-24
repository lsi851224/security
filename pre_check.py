#!/usr/bin/env python3
"""
Pre-check: IAM Policy Simulator를 사용해 점검 시작 전
SCR 537 평가 항목이 사용하는 339개 고유 API의 권한 상태를 사전 검증.

차단된 API 목록을 access-denied-pre-check.json으로 출력.
parser가 누락 체크 분류 시 이 목록을 사용.

전제: 호출 시점에 환경변수 AWS_ACCESS_KEY_ID/SECRET/SESSION_TOKEN이
고객 계정 SaltwareCrossAccount Role assumed 자격증명으로 설정되어 있어야 함.

사용법:
    python3 pre_check.py <output_path> [unique_apis_json]
    
    output_path: access-denied-pre-check.json 저장 경로
    unique_apis_json: (선택) 339개 API 목록 JSON. 미지정 시 인접 디렉터리에서 찾음.
"""
import sys
import json
import os
import time

try:
    import boto3
    from botocore.exceptions import ClientError
except ImportError:
    print('[ERROR] boto3 not installed', file=sys.stderr)
    sys.exit(2)


def stderr(msg):
    print(msg, file=sys.stderr, flush=True)


def chunk(lst, size):
    for i in range(0, len(lst), size):
        yield lst[i:i + size]


def assumed_arn_to_role_arn(assumed_arn):
    """
    arn:aws:sts::REDACTED_ACCOUNT_ID:assumed-role/SaltwareCrossAccount/SessionName
      -> arn:aws:iam::REDACTED_ACCOUNT_ID:role/SaltwareCrossAccount
    """
    parts = assumed_arn.split(':')
    if len(parts) < 6 or parts[2] != 'sts':
        raise ValueError(f'Unexpected ARN format: {assumed_arn}')
    account_id = parts[4]
    # parts[5] = "assumed-role/RoleName/SessionName"
    resource_parts = parts[5].split('/')
    if len(resource_parts) < 2 or resource_parts[0] != 'assumed-role':
        raise ValueError(f'Unexpected resource format: {parts[5]}')
    role_name = resource_parts[1]
    return f'arn:aws:iam::{account_id}:role/{role_name}'


def main():
    if len(sys.argv) < 2:
        stderr('Usage: pre_check.py <output_path> [unique_apis_json]')
        sys.exit(2)
    output_path = sys.argv[1]

    # unique_apis 파일 위치 결정
    if len(sys.argv) >= 3:
        apis_file = sys.argv[2]
    else:
        # 동일 디렉터리에서 찾기
        apis_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unique_apis.json')
        if not os.path.exists(apis_file):
            apis_file = '/opt/scr/unique_apis.json'

    if not os.path.exists(apis_file):
        stderr(f'[ERROR] unique_apis.json not found at {apis_file}')
        sys.exit(2)

    with open(apis_file) as f:
        apis = json.load(f)
    stderr(f'[INFO] Loaded {len(apis)} unique APIs to check')

    # STS로 현재 assumed role ARN 획득
    try:
        sts = boto3.client('sts', region_name='ap-northeast-2')
        identity = sts.get_caller_identity()
        sts_arn = identity['Arn']
        account_id = identity['Account']
        stderr(f'[INFO] Caller identity: {sts_arn}')
    except ClientError as e:
        stderr(f'[ERROR] sts:GetCallerIdentity failed: {e}')
        # 실패해도 빈 결과 파일 생성하고 종료 (Prowler는 진행)
        _write_empty_result(output_path, 'sts_get_caller_identity_failed', str(e))
        sys.exit(0)

    try:
        role_arn = assumed_arn_to_role_arn(sts_arn)
        stderr(f'[INFO] Resolved Role ARN: {role_arn}')
    except ValueError as e:
        stderr(f'[ERROR] ARN conversion failed: {e}')
        _write_empty_result(output_path, 'arn_conversion_failed', str(e))
        sys.exit(0)

    # IAM Policy Simulator 호출 (64개씩 청크)
    iam = boto3.client('iam', region_name='us-east-1')  # IAM은 글로벌, us-east-1 권장

    denied_apis = []
    allowed_apis = []
    errors = []

    chunk_size = 64
    total_chunks = (len(apis) + chunk_size - 1) // chunk_size

    for idx, batch in enumerate(chunk(apis, chunk_size), start=1):
        stderr(f'[INFO] Simulating chunk {idx}/{total_chunks} ({len(batch)} actions)...')
        try:
            response = iam.simulate_principal_policy(
                PolicySourceArn=role_arn,
                ActionNames=batch,
            )
            for result in response.get('EvaluationResults', []):
                action = result.get('EvalActionName')
                decision = result.get('EvalDecision')
                if decision == 'allowed':
                    allowed_apis.append(action)
                else:
                    # explicitDeny, implicitDeny → 평가 불가로 분류
                    denied_apis.append({
                        'action': action,
                        'decision': decision,
                    })
        except ClientError as e:
            err_code = e.response.get('Error', {}).get('Code', '')
            stderr(f'[WARN] simulate chunk {idx} failed: {err_code} {e}')
            errors.append({'chunk': idx, 'error_code': err_code, 'message': str(e)})
            # 호출 자체가 차단된 경우 → 결과 없음으로 진행 (Prowler는 정상 실행)
            if err_code == 'AccessDenied':
                # simulate 권한 자체가 없으면 더 이상 호출 의미 없음
                stderr('[WARN] iam:SimulatePrincipalPolicy 자체가 차단됨. pre-check 중단.')
                break
        # API throttling 방지 짧은 sleep
        time.sleep(0.2)

    # 차단된 API 서비스별 집계
    denied_action_names = sorted({d['action'] for d in denied_apis})
    denied_services = sorted({a.split(':')[0] for a in denied_action_names})

    result = {
        'roleArn': role_arn,
        'accountId': account_id,
        'totalApis': len(apis),
        'allowedCount': len(allowed_apis),
        'deniedCount': len(denied_action_names),
        'deniedApis': denied_action_names,
        'deniedServices': denied_services,
        'errors': errors,
        'preCheckSucceeded': len(errors) == 0 or len(denied_action_names) > 0,
    }

    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    stderr(f'[INFO] Pre-check complete: {len(allowed_apis)} allowed, {len(denied_action_names)} denied')
    stderr(f'[INFO] Result saved to {output_path}')

    return 0


def _write_empty_result(path, reason, msg):
    """오류 발생 시 빈 결과 파일을 쓰고 종료"""
    result = {
        'roleArn': None,
        'totalApis': 0,
        'allowedCount': 0,
        'deniedCount': 0,
        'deniedApis': [],
        'deniedServices': [],
        'errors': [{'reason': reason, 'message': msg}],
        'preCheckSucceeded': False,
    }
    try:
        with open(path, 'w') as f:
            json.dump(result, f, indent=2)
    except Exception:
        pass


if __name__ == '__main__':
    sys.exit(main())
