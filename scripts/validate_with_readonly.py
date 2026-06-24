#!/usr/bin/env python3
"""
v2 매핑을 ReadOnlyAccess + SecurityAudit + ViewOnlyAccess 권한 조합으로 시뮬레이션.
이 조합이 SaltwareCrossAccount의 실제 일반적 권한 (deny 정책 없는 정상 계정).

PolicyInputList로 임시 정책을 시뮬레이트하여 별도 역할 변경 없이 확인.
"""
import json
import os
import sys
import time
import boto3

ROLE_ARN = 'arn:aws:iam::REDACTED_ACCOUNT_ID:role/SaltwareCrossAccount'
MAPPING_PATH = '/home/ec2-user/SCR/scripts/check_api_mapping_v2.json'
CHUNK = 50

session = boto3.Session(profile_name='scr-prod', region_name='ap-northeast-2')
iam = session.client('iam')


def get_managed_policy_doc(arn):
    p = iam.get_policy(PolicyArn=arn)
    v = p['Policy']['DefaultVersionId']
    pv = iam.get_policy_version(PolicyArn=arn, VersionId=v)
    return pv['PolicyVersion']['Document']


def main():
    with open(MAPPING_PATH) as f:
        m = json.load(f)

    all_apis = sorted({a for v in m.values() for a in v})
    print(f'Total APIs to validate: {len(all_apis)}', file=sys.stderr)

    # ReadOnlyAccess + SecurityAudit + ViewOnlyAccess 정책 문서 가져오기
    extra_policies = []
    for arn in [
        'arn:aws:iam::aws:policy/ReadOnlyAccess',
        'arn:aws:iam::aws:policy/SecurityAudit',
        'arn:aws:iam::aws:policy/job-function/ViewOnlyAccess',
    ]:
        doc = get_managed_policy_doc(arn)
        extra_policies.append(json.dumps(doc))

    denied = []
    allowed = []
    for i in range(0, len(all_apis), CHUNK):
        batch = all_apis[i:i + CHUNK]
        try:
            # PolicyInputList: 임시 정책으로 시뮬레이트 (역할 자체는 손대지 않음)
            resp = iam.simulate_custom_policy(
                PolicyInputList=extra_policies,
                ActionNames=batch,
            )
            for r in resp['EvaluationResults']:
                if r['EvalDecision'] != 'allowed':
                    denied.append((r['EvalActionName'], r['EvalDecision']))
                else:
                    allowed.append(r['EvalActionName'])
        except Exception as e:
            print(f'[ERROR] batch {i}: {e}', file=sys.stderr)
        time.sleep(0.2)

    print(f'\nAllowed: {len(allowed)}')
    print(f'Denied:  {len(denied)}')

    if denied:
        print(f'\n=== Still Denied APIs (REAL false positives in mapping) ===')
        from collections import defaultdict
        by_svc = defaultdict(list)
        for action, decision in denied:
            svc = action.split(':')[0]
            by_svc[svc].append((action, decision))
        for svc in sorted(by_svc):
            print(f'\n[{svc}] ({len(by_svc[svc])} denied)')
            for action, decision in sorted(by_svc[svc]):
                print(f'  - {action}  ({decision})')


if __name__ == '__main__':
    main()
