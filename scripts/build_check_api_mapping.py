#!/usr/bin/env python3
"""
Prowler 5.21.1 소스를 정적 분석하여
체크 ID -> AWS API (서비스:Action) 매핑 생성

전략:
1. 각 service.py 파일에서 boto3 메서드 호출 패턴 추출
   - regional_client.<method>()
   - client.<method>()
   - get_paginator("<method>")
2. 메서드명을 IAM Action으로 변환 (snake_case -> CamelCase)
3. 체크 디렉터리는 동일 서비스 모듈을 공유하므로
   서비스 단위로 매핑 후 모든 체크에 적용
"""
import os
import re
import json
import sys

PROWLER_PATH = '/home/ec2-user/.local/lib/python3.9/site-packages/prowler'
AWS_SERVICES_DIR = os.path.join(PROWLER_PATH, 'providers', 'aws', 'services')

# 537 화이트리스트 로드
sys.path.insert(0, '/home/ec2-user/SCR/lambda-functions/scr-result-parser')
from scr_checklist import SCR_CHECK_IDS

# Prowler service module name -> AWS service name (for IAM Action prefix)
PROWLER_SVC_TO_IAM_PREFIX = {
    'accessanalyzer': 'access-analyzer',
    'awslambda': 'lambda',
    'cloudwatch': 'logs',  # cloudwatch_log_group_* checks use logs API
    'elbv2': 'elasticloadbalancing',
    'elb': 'elasticloadbalancing',
    'opensearch': 'es',
    'documentdb': 'docdb',
    'emr': 'elasticmapreduce',
    'directoryservice': 'ds',
    'networkfirewall': 'network-firewall',
    'eventbridge': 'events',
    'cognito': 'cognito-idp',
    'efs': 'elasticfilesystem',
    'resourceexplorer2': 'resource-explorer-2',
    'macie': 'macie2',
}


def snake_to_camel(snake_str):
    """list_functions -> ListFunctions"""
    return ''.join(word.capitalize() for word in snake_str.split('_'))


def get_iam_prefix(prowler_svc):
    if prowler_svc in PROWLER_SVC_TO_IAM_PREFIX:
        return PROWLER_SVC_TO_IAM_PREFIX[prowler_svc]
    return prowler_svc


def extract_boto3_methods(service_file):
    methods = set()
    try:
        with open(service_file) as f:
            content = f.read()
    except Exception:
        return methods

    # regional_client.method(
    for match in re.finditer(r'regional_client\.(\w+)\s*\(', content):
        methods.add(match.group(1))
    # self.client.method( 또는 client.method(
    for match in re.finditer(r'(?:self\.)?client\.(\w+)\s*\(', content):
        methods.add(match.group(1))
    # get_paginator("method")
    for match in re.finditer(r'get_paginator\(\s*["\'](\w+)["\']', content):
        methods.add(match.group(1))

    exclude = {'paginate', 'build_full_result', 'get_paginator',
               'extend', 'append', 'update', 'get', 'set', 'pop',
               'split', 'join', 'startswith', 'endswith', 'lower', 'upper',
               'strip', 'replace', 'format', 'encode', 'decode',
               'load', 'loads', 'dump', 'dumps', 'items', 'keys', 'values'}
    methods = {m for m in methods if m not in exclude and not m.startswith('_')}
    return methods


def get_service_module(service_dir):
    name = os.path.basename(service_dir)
    candidate = os.path.join(service_dir, f'{name}_service.py')
    if os.path.exists(candidate):
        return candidate
    for f in os.listdir(service_dir):
        if f.endswith('_service.py'):
            return os.path.join(service_dir, f)
    return None


def main():
    # 1) 서비스 디렉터리 -> boto3 methods
    service_methods = {}
    for svc in os.listdir(AWS_SERVICES_DIR):
        svc_dir = os.path.join(AWS_SERVICES_DIR, svc)
        if not os.path.isdir(svc_dir):
            continue
        svc_file = get_service_module(svc_dir)
        if not svc_file:
            continue
        methods = extract_boto3_methods(svc_file)
        service_methods[svc] = methods

    print(f'Services parsed: {len(service_methods)}', file=sys.stderr)

    # 2) 체크 ID -> 서비스 매핑 (longest prefix match)
    check_to_service = {}
    for cid in SCR_CHECK_IDS:
        best_match = None
        for svc in service_methods:
            if cid.startswith(svc + '_'):
                if best_match is None or len(svc) > len(best_match):
                    best_match = svc
        if best_match:
            check_to_service[cid] = best_match
        else:
            prefix = cid.split('_')[0]
            if prefix in service_methods:
                check_to_service[cid] = prefix

    unmapped = SCR_CHECK_IDS - set(check_to_service.keys())
    print(f'Mapped: {len(check_to_service)}, Unmapped: {len(unmapped)}', file=sys.stderr)
    if unmapped:
        print(f'\nUnmapped check IDs:', file=sys.stderr)
        for c in sorted(unmapped):
            print(f'  - {c}', file=sys.stderr)

    # 3) 체크 ID -> IAM Actions
    check_to_apis = {}
    for cid, svc in check_to_service.items():
        iam_prefix = get_iam_prefix(svc)
        methods = service_methods.get(svc, set())
        if not methods:
            continue
        actions = sorted(f'{iam_prefix}:{snake_to_camel(m)}' for m in methods)
        check_to_apis[cid] = actions

    print(f'\nFinal mapping: {len(check_to_apis)} checks', file=sys.stderr)
    avg = sum(len(v) for v in check_to_apis.values()) / max(len(check_to_apis), 1)
    print(f'Avg APIs per check: {avg:.1f}', file=sys.stderr)

    # 4) JSON 출력
    print(json.dumps(check_to_apis, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
