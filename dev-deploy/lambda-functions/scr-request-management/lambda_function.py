"""
SCR 점검 신청 관리 Lambda (개발)
- POST   /requests                  신청 제출 (fitcloud 등 외부, 인증 없음/테스트)
- GET    /requests                  신청 목록 조회 (admin)
- POST   /requests/{requestId}/approve   승인 → 점검 트리거
- POST   /requests/{requestId}/reject    반려

DynamoDB: dev-scr-requests (PK requestId)
승인 시 dev-scr-ondemand-start-fargate Lambda를 호출해 기존 점검 파이프라인(SQS 큐) 재사용.
"""
import json
import re
import os
import uuid
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource('dynamodb', region_name='ap-northeast-2')
lambda_client = boto3.client('lambda', region_name='ap-northeast-2')

TABLE_NAME = os.environ.get('REQUESTS_TABLE', 'dev-scr-requests')
START_FARGATE_FN = os.environ.get('START_FARGATE_FN', 'dev-scr-ondemand-start-fargate')
DEFAULT_ROLE_NAME = os.environ.get('DEFAULT_ROLE_NAME', 'SaltwareCrossAccount')
DEFAULT_EXTERNAL_ID = os.environ.get('DEFAULT_EXTERNAL_ID', 'REDACTED_EXTERNAL_ID')
FIXED_FRAMEWORK = 'kisa_isms_p_2023_korean_aws_custom'
table = dynamodb.Table(TABLE_NAME)

CORS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization,x-api-key',
    'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
}

def resp(code, body):
    return {'statusCode': code, 'headers': CORS, 'body': json.dumps(body, ensure_ascii=False)}


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def lambda_handler(event, context):
    method = event.get('httpMethod', '')
    if method == 'OPTIONS':
        return resp(200, {})

    path_params = event.get('pathParameters') or {}
    request_id = path_params.get('requestId')
    resource = event.get('resource', '') or event.get('path', '')

    try:
        if method == 'POST' and request_id and resource.endswith('/approve'):
            return approve_request(request_id, event)
        if method == 'POST' and request_id and resource.endswith('/reject'):
            return reject_request(request_id, event)
        if method == 'POST':
            return submit_request(event)
        if method == 'GET':
            return list_requests()
        return resp(405, {'error': 'METHOD_NOT_ALLOWED'})
    except Exception as e:
        print(f"Error: {e}")
        return resp(500, {'error': 'INTERNAL_ERROR', 'message': str(e)})


def submit_request(event):
    body = json.loads(event.get('body') or '{}')

    # 필수 필드 검증 (신청자 정보)
    required = ['customerName', 'customerCompany', 'customerEmail']
    for f in required:
        if not body.get(f):
            return resp(400, {'error': 'INVALID_INPUT', 'message': f'{f}는 필수입니다.', 'field': f})

    email = body.get('customerEmail', '')
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return resp(400, {'error': 'INVALID_INPUT', 'message': '이메일 형식이 올바르지 않습니다.', 'field': 'customerEmail'})

    # 다중 계정 ID 검증 (accountIds 배열, 단일 accountId도 호환)
    account_ids = body.get('accountIds')
    if not account_ids and body.get('accountId'):
        account_ids = [body.get('accountId')]
    if not isinstance(account_ids, list) or len(account_ids) == 0:
        return resp(400, {'error': 'INVALID_INPUT', 'message': '점검 대상 AWS 계정 ID를 1개 이상 입력해주세요.', 'field': 'accountIds'})

    # 정규화 + 검증 + 중복 제거
    seen, clean = set(), []
    for aid in account_ids:
        aid = str(aid).strip()
        if not re.match(r'^\d{12}$', aid):
            return resp(400, {'error': 'INVALID_INPUT', 'message': f'계정 ID는 12자리 숫자여야 합니다: {aid}', 'field': 'accountIds'})
        if aid not in seen:
            seen.add(aid)
            clean.append(aid)

    # 멱등성 키 중복 체크
    idem = body.get('idempotencyKey', '')
    if idem:
        existing = table.scan(
            FilterExpression='idempotencyKey = :k',
            ExpressionAttributeValues={':k': idem}
        ).get('Items', [])
        if existing:
            return resp(409, {'error': 'DUPLICATE_REQUEST', 'requestId': existing[0]['requestId'],
                              'message': '이미 접수된 요청입니다.'})

    request_id = f"req-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:8]}"
    item = {
        'requestId': request_id,
        'status': 'PENDING',
        'source': body.get('source', 'fitcloud'),
        'customerName': body.get('customerName', ''),
        'customerCompany': body.get('customerCompany', ''),
        'customerEmail': email,
        'customerPhone': body.get('customerPhone', ''),
        'accountIds': clean,
        'accessType': 'role',
        'roleName': DEFAULT_ROLE_NAME,
        'externalId': DEFAULT_EXTERNAL_ID,
        'framework': FIXED_FRAMEWORK,
        'memo': body.get('memo', ''),
        'idempotencyKey': idem,
        'submittedAt': now_iso(),
    }
    table.put_item(Item=item)
    return resp(200, {'requestId': request_id, 'status': 'PENDING', 'submittedAt': item['submittedAt'],
                      'accountCount': len(clean),
                      'message': '신청이 접수되었습니다. 관리자 승인 후 점검이 진행됩니다.'})


def list_requests():
    items = table.scan().get('Items', [])
    items.sort(key=lambda x: str(x.get('submittedAt', '')), reverse=True)
    return resp(200, {'requests': items})


def approve_request(request_id, event):
    item = table.get_item(Key={'requestId': request_id}).get('Item')
    if not item:
        return resp(404, {'error': 'NOT_FOUND'})
    if item.get('status') != 'PENDING':
        return resp(409, {'error': 'INVALID_STATE', 'message': f"현재 상태({item.get('status')})에서는 승인할 수 없습니다."})

    account_ids = item.get('accountIds') or ([item['accountId']] if item.get('accountId') else [])
    role_name = item.get('roleName', DEFAULT_ROLE_NAME)
    external_id = item.get('externalId', '') or DEFAULT_EXTERNAL_ID
    framework = item.get('framework', FIXED_FRAMEWORK)
    customer = item.get('customerCompany') or item.get('customerName', 'N/A')

    jobs = []
    for account_id in account_ids:
        payload = {
            'body': json.dumps({
                'accountId': account_id,
                'customerName': customer,
                'framework': framework,
                'isExternal': True,
                'roleName': role_name,
                'externalId': external_id,
                'jobUsername': 'request',
            })
        }
        try:
            invoke_resp = lambda_client.invoke(
                FunctionName=START_FARGATE_FN,
                InvocationType='RequestResponse',
                Payload=json.dumps(payload).encode('utf-8'),
            )
            raw = invoke_resp['Payload'].read().decode('utf-8')
            inner = json.loads(raw)
            inner_body = json.loads(inner.get('body', '{}')) if isinstance(inner.get('body'), str) else inner.get('body', {})
            jobs.append({'accountId': account_id, 'jobId': inner_body.get('jobId', '')})
        except Exception as e:
            print(f"approve: start-fargate failed for {account_id}: {e}")
            jobs.append({'accountId': account_id, 'jobId': '', 'error': str(e)})

    table.update_item(
        Key={'requestId': request_id},
        UpdateExpression='SET #s = :s, approvedAt = :a, jobs = :j',
        ExpressionAttributeNames={'#s': 'status'},
        ExpressionAttributeValues={':s': 'APPROVED', ':a': now_iso(), ':j': jobs},
    )
    return resp(200, {'requestId': request_id, 'status': 'APPROVED', 'jobs': jobs})


def reject_request(request_id, event):
    body = json.loads(event.get('body') or '{}')
    reason = body.get('rejectReason', '')
    item = table.get_item(Key={'requestId': request_id}).get('Item')
    if not item:
        return resp(404, {'error': 'NOT_FOUND'})
    if item.get('status') != 'PENDING':
        return resp(409, {'error': 'INVALID_STATE'})
    table.update_item(
        Key={'requestId': request_id},
        UpdateExpression='SET #s = :s, rejectedAt = :r, rejectReason = :reason',
        ExpressionAttributeNames={'#s': 'status'},
        ExpressionAttributeValues={':s': 'REJECTED', ':r': now_iso(), ':reason': reason},
    )
    return resp(200, {'requestId': request_id, 'status': 'REJECTED'})
