#!/usr/bin/env python3
"""
v2 매핑의 오탐 검증 스크립트.

검증 시나리오:
- REDACTED_ACCOUNT_ID 계정의 SaltwareCrossAccount 역할은 SecurityAudit + ViewOnlyAccess 부착
  (deny 없음)
- 이 역할로 매핑된 모든 API를 IAM Policy Simulator로 시뮬레이션
- 모든 API가 allowed로 나와야 오탐 0%
- denied로 나오는 API가 있다면 매핑 오류 (고쳐야 함)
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


def main():
    with open(MAPPING_PATH) as f:
        m = json.load(f)

    all_apis = sorted({a for v in m.values() for a in v})
    print(f'Total APIs to validate: {len(all_apis)}', file=sys.stderr)

    denied = []
    allowed = []
    for i in range(0, len(all_apis), CHUNK):
        batch = all_apis[i:i + CHUNK]
        try:
            resp = iam.simulate_principal_policy(
                PolicySourceArn=ROLE_ARN,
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
        print(f'\n=== Denied APIs (potential false positives) ===')
        # 서비스별 그룹화
        from collections import defaultdict
        by_svc = defaultdict(list)
        for action, decision in denied:
            svc = action.split(':')[0]
            by_svc[svc].append((action, decision))
        for svc in sorted(by_svc):
            print(f'\n[{svc}] ({len(by_svc[svc])} denied)')
            for action, decision in sorted(by_svc[svc])[:10]:
                print(f'  - {action}  ({decision})')


if __name__ == '__main__':
    main()
