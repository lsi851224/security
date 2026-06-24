#!/usr/bin/env python3
"""
Prowler 5.21.1 소스를 정적 분석하여 체크 ID -> AWS API (서비스:Action) 매핑 생성.

v2 정확도 개선:
1. Prowler service.py에서 boto3 client 이름 추출 (super().__init__("xxx", ...))
   - vpc -> ec2, documentdb -> docdb, neptune -> neptune ...
2. boto3 호출 메서드 추출
3. botocore의 service-2.json에서 정확한 operation 이름(DBCluster vs DbCluster) 매칭
4. AWS 관리형 정책(ReadOnlyAccess, SecurityAudit, ViewOnlyAccess)의 액션 화이트리스트와
   교차 검증하여 IAM에 존재하지 않는 액션 자동 제거 (오탐 방지의 핵심)

오탐 0%를 보장하려면:
- 화이트리스트에 있는 액션만 매핑에 포함
- 화이트리스트는 보수적으로 큰 정책들의 합집합

DocumentDB/Neptune 같이 IAM 평가에서 실제로 RDS API로 평가되는 케이스는
별도 명시 매핑(IAM_ACTION_PREFIX_OVERRIDE)으로 처리.
"""
import os
import re
import json
import sys
import glob

PROWLER_PATH = '/home/ec2-user/.local/lib/python3.9/site-packages/prowler'
AWS_SERVICES_DIR = os.path.join(PROWLER_PATH, 'providers', 'aws', 'services')

# 537 화이트리스트
sys.path.insert(0, '/home/ec2-user/SCR/lambda-functions/scr-result-parser')
from scr_checklist import SCR_CHECK_IDS

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


# botocore data 경로 (boto3 시 service-2.json에서 정확한 operation 이름 추출)
def find_botocore_data():
    candidates = [
        '/home/ec2-user/.local/lib/python3.9/site-packages/botocore/data',
        '/usr/local/lib/python3.11/site-packages/botocore/data',
        '/usr/local/lib/python3.9/site-packages/botocore/data',
    ]
    for c in candidates:
        if os.path.isdir(c):
            return c
    # Fallback: import botocore
    try:
        import botocore
        return os.path.join(os.path.dirname(botocore.__file__), 'data')
    except Exception:
        return None


BOTOCORE_DATA = find_botocore_data()
print(f'[INFO] botocore data: {BOTOCORE_DATA}', file=sys.stderr)


# ===== Prowler 모듈 -> boto3 client name 추출 =====
def extract_boto3_client_name(svc_dir):
    """
    Prowler의 *_service.py 파일에서 boto3 client 이름 추출.
    
    여러 패턴 지원:
    1. super().__init__("xxx", provider)             - 직접 문자열
    2. super().__init__(__class__.__name__, provider) - 클래스명 lower
    3. self.service_name = "xxx"                      - 변수 할당
    
    파일 내 여러 클래스가 다른 client를 쓸 수 있어 모두 수집.
    """
    clients = set()
    for path in glob.glob(os.path.join(svc_dir, '*_service.py')):
        try:
            with open(path) as f:
                content = f.read()
        except Exception:
            continue

        # 1) super().__init__("xxx", ...)
        for m in re.finditer(r'super\(\)\.__init__\(\s*"([^"]+)"\s*,', content):
            clients.add(m.group(1).lower())
        for m in re.finditer(r"super\(\)\.__init__\(\s*'([^']+)'\s*,", content):
            clients.add(m.group(1).lower())

        # 2) super().__init__(__class__.__name__, ...)
        # -> 같은 파일에서 class 정의의 이름을 추출 (AWSService 상속)
        if 'super().__init__(__class__.__name__' in content or \
           'super().__init__( __class__.__name__' in content:
            for m in re.finditer(r'class\s+(\w+)\s*\(\s*AWSService\s*\)', content):
                clients.add(m.group(1).lower())

        # 3) super().__init__(self.service_name, ...) + self.service_name = "xxx"
        for m in re.finditer(r'self\.service_name\s*=\s*"([^"]+)"', content):
            clients.add(m.group(1).lower())
        for m in re.finditer(r"self\.service_name\s*=\s*'([^']+)'", content):
            clients.add(m.group(1).lower())

    return clients


# ===== Prowler service 파일에서 boto3 메서드 호출 추출 =====
def extract_boto3_methods(svc_dir):
    methods = set()
    for path in glob.glob(os.path.join(svc_dir, '*_service.py')):
        try:
            with open(path) as f:
                content = f.read()
        except Exception:
            continue

        # 다양한 호출 패턴
        patterns = [
            r'regional_client\.(\w+)\s*\(',
            r'(?:self\.)?client\.(\w+)\s*\(',
            r'get_paginator\(\s*["\'](\w+)["\']',
            # regional_clients[region].method() 패턴
            r'regional_clients\[[^\]]+\]\.(\w+)\s*\(',
            # threading 콜백에 전달되는 boto3 메서드 이름 (직접 메서드명)
            # self.client.<method>(...) 와 동일 형태가 다른 변수에 잡히는 경우 등은
            # 해당 service.py 내에서 정의된 def _<name>() 함수 본문에서 다시 잡힘
        ]
        for pat in patterns:
            for m in re.finditer(pat, content):
                methods.add(m.group(1))

    # 명백한 비-API 메서드 제거
    exclude = {
        'paginate', 'build_full_result', 'get_paginator', 'can_paginate',
        'extend', 'append', 'update', 'get', 'set', 'pop',
        'split', 'join', 'startswith', 'endswith', 'lower', 'upper',
        'strip', 'replace', 'format', 'encode', 'decode',
        'load', 'loads', 'dump', 'dumps', 'items', 'keys', 'values',
        'meta', 'add_module', 'register', 'create_paginator',
    }
    methods = {m for m in methods if m not in exclude and not m.startswith('_')}
    return methods


# ===== boto3 client name -> botocore service folder 매핑 =====
# botocore data 폴더는 일반적으로 boto3 client name과 동일하지만
# 일부 다른 케이스 존재 (직접 매핑 필요시 추가)
def find_botocore_folder(client_name):
    if not BOTOCORE_DATA:
        return None
    # 1) 직접 매칭
    direct = os.path.join(BOTOCORE_DATA, client_name)
    if os.path.isdir(direct):
        return direct
    # 2) hyphen variants (예: cognito_idp 폴더가 cognito-idp client에 매칭되는 경우)
    alt = os.path.join(BOTOCORE_DATA, client_name.replace('-', '_'))
    if os.path.isdir(alt):
        return alt
    return None


# ===== botocore service-2.json에서 operation 이름 + IAM Action prefix 가져오기 =====
def load_botocore_operations(client_name):
    """
    Returns:
        (iam_prefix, set of operation names)
        예) ec2 -> ('ec2', {'DescribeVpcs', 'DescribeSubnets', ...})
    None if not found.
    """
    folder = find_botocore_folder(client_name)
    if not folder:
        return None

    # 가장 최신 버전 디렉터리 찾기
    versions = sorted([d for d in os.listdir(folder)
                       if os.path.isdir(os.path.join(folder, d)) and d.startswith('20')])
    if not versions:
        return None

    # 압축/비압축 양쪽 시도 (botocore는 .json.gz 사용하기도 함)
    import gzip
    service_data = None
    for v in reversed(versions):
        ver_dir = os.path.join(folder, v)
        for fname in ('service-2.json.gz', 'service-2.json'):
            path = os.path.join(ver_dir, fname)
            if not os.path.exists(path):
                continue
            try:
                if path.endswith('.gz'):
                    with gzip.open(path, 'rt', encoding='utf-8') as f:
                        service_data = json.load(f)
                else:
                    with open(path, encoding='utf-8') as f:
                        service_data = json.load(f)
                break
            except Exception as e:
                print(f'[WARN] failed to load {path}: {e}', file=sys.stderr)
                continue
        if service_data:
            break

    if not service_data:
        return None

    # IAM Action prefix는 metadata.signingName 또는 endpointPrefix 사용
    metadata = service_data.get('metadata', {})
    iam_prefix = metadata.get('signingName') or metadata.get('endpointPrefix') or client_name

    operations = set(service_data.get('operations', {}).keys())
    return (iam_prefix, operations)


# ===== Prowler 모듈 -> 실제 IAM 평가 시 사용되는 service prefix Override =====
# DocumentDB/Neptune은 boto3 client는 docdb/neptune이지만 IAM 정책 평가 시
# RDS와 동일한 namespace 사용하지 않음. 각각 docdb:, neptune: prefix 자체가 IAM 액션
# (ReadOnlyAccess 같은 광범위 정책에는 docdb:Describe* 가 명시되어 있음)
# 확인 결과:
#   - rds:* 권한이 docdb 작업도 허용 (RDS API 공유)
#   - docdb:* 액션은 IAM Reference에 정식 등재됨
# 안전한 선택: 둘 다 시뮬레이트 (어느 한쪽이라도 allowed면 OK)
# 단, 현재는 단순 prefix 매핑이라 alternate prefix는 별도 필드로 처리하지 않음.
# 화이트리스트 검증으로 잘못된 액션 자동 제거.

# ===== 특수 매핑 보정 =====
# Prowler 일부 모듈은 service_name이 boto3 client와 다른 IAM service prefix를 가짐
# 또는 클라이언트는 동일하나 IAM에선 다른 이름 사용
ADDITIONAL_PREFIX_FOR_MODULE = {
    # Prowler vpc 모듈은 ec2 client를 쓰며 IAM에서도 ec2: 사용 (자동 추출 OK)
    # documentdb 모듈은 docdb client + docdb: IAM action (자동 추출 OK)
    # neptune 모듈은 neptune client + neptune: IAM action (자동 추출 OK)
    # 추가 보정이 필요하면 여기 명시
}


# API Gateway / API Gateway V2: HTTP 메서드 기반 IAM Action 사용
# 예: boto3 get_rest_apis -> IAM apigateway:GET (또는 apigateway:GET/restapis)
# 보수적으로 GET/POST/PUT/PATCH/DELETE 액션 전부 매핑
# (어차피 ReadOnlyAccess는 apigateway:GET만 필요한데 시뮬레이터는 GET 액션이 allowed면 PASS)
APIGATEWAY_HTTP_METHOD_OVERRIDE = {
    'apigateway': ['apigateway:GET'],
    'apigatewayv2': ['apigateway:GET'],  # apigatewayv2도 IAM은 apigateway: prefix
}


# ===== AWS 관리형 정책에서 IAM Action 화이트리스트 로드 =====
def load_managed_policy_actions(json_path):
    """관리형 정책 문서에서 모든 Allow Action을 추출 (와일드카드 포함)"""
    actions = set()
    if not os.path.exists(json_path):
        return actions
    try:
        with open(json_path) as f:
            data = json.load(f)
    except Exception:
        return actions

    statements = data.get('Statement', [])
    if isinstance(statements, dict):
        statements = [statements]

    for stmt in statements:
        if stmt.get('Effect') != 'Allow':
            continue
        a = stmt.get('Action', [])
        if isinstance(a, str):
            a = [a]
        for action in a:
            actions.add(action)
    return actions


def expand_whitelist(actions):
    """
    와일드카드를 포함한 액션을 정규식으로 변환하여 매칭 함수 반환.
    예: ec2:Describe* -> 매칭함수가 ec2:DescribeVpcs를 True로 판단
    """
    patterns = []
    explicit = set()
    for action in actions:
        if '*' in action or '?' in action:
            # IAM 와일드카드 -> regex
            regex = '^' + re.escape(action).replace(r'\*', '.*').replace(r'\?', '.') + '$'
            patterns.append(re.compile(regex))
        else:
            explicit.add(action)

    def matches(action):
        if action in explicit:
            return True
        for p in patterns:
            if p.match(action):
                return True
        return False

    return matches


# ===== 메인 =====
def main():
    # 화이트리스트 로드: ReadOnlyAccess + SecurityAudit + ViewOnlyAccess의 합집합
    whitelist_actions = set()
    for fname in ['policy-readonly.json', 'policy-securityaudit.json', 'policy-viewonly.json']:
        path = os.path.join(SCRIPT_DIR, fname)
        if os.path.exists(path):
            actions = load_managed_policy_actions(path)
            print(f'[INFO] {fname}: {len(actions)} actions', file=sys.stderr)
            whitelist_actions |= actions
        else:
            print(f'[WARN] {fname} not found', file=sys.stderr)

    print(f'[INFO] Whitelist (raw): {len(whitelist_actions)} entries', file=sys.stderr)
    is_in_whitelist = expand_whitelist(whitelist_actions)

    # Prowler service 디렉터리 -> (boto3 client names, methods)
    service_data = {}
    for svc in os.listdir(AWS_SERVICES_DIR):
        svc_dir = os.path.join(AWS_SERVICES_DIR, svc)
        if not os.path.isdir(svc_dir):
            continue
        clients = extract_boto3_client_name(svc_dir)
        methods = extract_boto3_methods(svc_dir)
        if clients and methods:
            service_data[svc] = {'clients': clients, 'methods': methods}

    print(f'[INFO] Prowler services parsed: {len(service_data)}', file=sys.stderr)

    # 체크 ID -> 서비스 매핑 (longest prefix match)
    check_to_service = {}
    sorted_svcs = sorted(service_data.keys(), key=len, reverse=True)
    for cid in SCR_CHECK_IDS:
        for svc in sorted_svcs:
            if cid.startswith(svc + '_') or cid == svc:
                check_to_service[cid] = svc
                break

    unmapped = SCR_CHECK_IDS - set(check_to_service.keys())
    print(f'[INFO] Mapped: {len(check_to_service)}, Unmapped: {len(unmapped)}', file=sys.stderr)
    if unmapped:
        print(f'\n[INFO] Unmapped check IDs (first 20):', file=sys.stderr)
        for c in sorted(unmapped)[:20]:
            print(f'  - {c}', file=sys.stderr)

    # 서비스별 정확한 IAM Action 목록 생성
    # 각 boto3 client에 대해 botocore service-2.json에서 operation 추출
    # boto3 메서드(snake_case)를 botocore operation(CamelCase)에 매핑
    service_to_actions = {}  # svc_module -> set of "prefix:Action"

    for svc_module, info in service_data.items():
        actions = set()
        clients = info['clients']
        methods = info['methods']

        # API Gateway 특수 케이스: HTTP 메서드 단일 IAM Action으로 변환
        if svc_module in APIGATEWAY_HTTP_METHOD_OVERRIDE:
            for a in APIGATEWAY_HTTP_METHOD_OVERRIDE[svc_module]:
                actions.add(a)
            service_to_actions[svc_module] = actions
            continue

        for client in clients:
            result = load_botocore_operations(client)
            if not result:
                # botocore 정보 없음 -> 자동 변환 fallback
                iam_prefix = client
                for m in methods:
                    op = ''.join(p.capitalize() for p in m.split('_'))
                    actions.add(f'{iam_prefix}:{op}')
                continue

            iam_prefix, operations = result

            # boto3 method (snake) -> botocore operation (camel) 매핑
            method_to_op = {}
            for op in operations:
                # CamelCase -> snake_case 변환
                snake = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', op)
                snake = re.sub(r'([a-z\d])([A-Z])', r'\1_\2', snake).lower()
                method_to_op[snake] = op

            for m in methods:
                op = method_to_op.get(m)
                if op:
                    actions.add(f'{iam_prefix}:{op}')
                # else: 매칭 실패 - 화이트리스트에서 자동 걸러질 것

        service_to_actions[svc_module] = actions

    # 화이트리스트로 정제 (오탐 방지의 핵심)
    # 화이트리스트에 없는 액션은 IAM에 존재하지 않거나 본 시뮬레이션에서 의미가 없음
    cleaned_service_actions = {}
    for svc, acts in service_to_actions.items():
        before = len(acts)
        kept = sorted(a for a in acts if is_in_whitelist(a))
        cleaned_service_actions[svc] = kept
        removed = before - len(kept)
        if removed > 0:
            print(f'  [{svc}] {before} -> {len(kept)} (removed {removed} non-whitelisted)', file=sys.stderr)

    # 체크 ID -> APIs
    check_to_apis = {}
    for cid, svc in check_to_service.items():
        actions = cleaned_service_actions.get(svc, [])
        if actions:
            check_to_apis[cid] = actions

    print(f'\n[INFO] Final mapping: {len(check_to_apis)} checks', file=sys.stderr)
    if check_to_apis:
        avg = sum(len(v) for v in check_to_apis.values()) / len(check_to_apis)
        print(f'[INFO] Avg APIs per check: {avg:.1f}', file=sys.stderr)

    # JSON 출력
    print(json.dumps(check_to_apis, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
