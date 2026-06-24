import json
import boto3
import base64
import logging
from datetime import datetime
from boto3.dynamodb.conditions import Key

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE_NAME = 'dev-scr-exceptions'
ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
table = ddb.Table(TABLE_NAME)

HEADERS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization',
    'Access-Control-Allow-Methods': 'GET,POST,DELETE,OPTIONS'
}


def extract_username(event):
    """JWT 토큰에서 username 추출"""
    try:
        headers = event.get('headers', {})
        auth_header = headers.get('Authorization') or headers.get('authorization', '')
        if not auth_header.startswith('Bearer '):
            return None
        token = auth_header.split(' ')[1]
        payload = token.split('.')[1]
        payload += '=' * (4 - len(payload) % 4)
        decoded = json.loads(base64.b64decode(payload))
        username = decoded.get('cognito:username', '')
        if '@' in username:
            username = username.split('@')[0]
        return username
    except Exception as e:
        logger.error(f"Token decode failed: {e}")
        return None


def lambda_handler(event, context):
    """
    예외 관리 API
    GET    /exceptions/{accountId}         - 계정별 예외 목록 조회
    POST   /exceptions/{accountId}         - 예외 등록 (단건 또는 벌크)
    POST   /exceptions/{accountId}/upload  - JSON 파일 업로드 (고객이 보고서에서 내보낸 파일)
    DELETE /exceptions/{accountId}/{key}   - 예외 삭제
    """
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': HEADERS, 'body': ''}

    username = extract_username(event)
    if not username:
        return {'statusCode': 401, 'headers': HEADERS, 'body': json.dumps({'error': 'Unauthorized'})}

    method = event.get('httpMethod', 'GET')
    path_params = event.get('pathParameters', {}) or {}
    account_id = path_params.get('accountId', '')
    resource = event.get('resource', '')

    try:
        if method == 'GET' and account_id:
            return get_exceptions(account_id)
        elif method == 'POST' and '/upload' in resource:
            return upload_exceptions(event, account_id, username)
        elif method == 'POST' and account_id:
            return create_exceptions(event, account_id, username)
        elif method == 'DELETE' and account_id:
            return delete_exception(event, account_id)
        else:
            return {'statusCode': 400, 'headers': HEADERS, 'body': json.dumps({'error': 'Invalid request'})}
    except Exception as e:
        logger.error(f"Error: {e}")
        return {'statusCode': 500, 'headers': HEADERS, 'body': json.dumps({'error': str(e)})}


def get_exceptions(account_id):
    """계정별 예외 목록 조회"""
    response = table.query(KeyConditionExpression=Key('accountId').eq(account_id))
    items = response.get('Items', [])
    return {
        'statusCode': 200,
        'headers': HEADERS,
        'body': json.dumps({'accountId': account_id, 'exceptions': items, 'count': len(items)}, default=str)
    }


def create_exceptions(event, account_id, username):
    """예외 등록 (단건 또는 배열)"""
    body = json.loads(event.get('body', '{}'))
    exceptions = body if isinstance(body, list) else [body]

    created = 0
    for exc in exceptions:
        check_id = exc.get('checkId', '')
        exc_type = exc.get('type', 'RESOURCE')  # ALL, PATTERN, RESOURCE
        resource_arn = exc.get('resourceArn', '*')
        reason = exc.get('reason', '')
        expires_at = exc.get('expiresAt', '')  # 만료일 (ISO 8601, 빈 값이면 무기한)

        if not check_id:
            continue

        # exceptionKey: checkId#type#resourceArn
        exception_key = f"{check_id}#{exc_type}#{resource_arn}"

        item = {
            'accountId': account_id,
            'exceptionKey': exception_key,
            'checkId': check_id,
            'type': exc_type,
            'resourceArn': resource_arn,
            'reason': reason,
            'createdBy': username,
            'createdAt': datetime.utcnow().isoformat() + 'Z',
        }
        if expires_at:
            item['expiresAt'] = expires_at
        table.put_item(Item=item)
        created += 1

    return {
        'statusCode': 200,
        'headers': HEADERS,
        'body': json.dumps({'message': f'{created}건 예외 등록 완료', 'created': created})
    }


def upload_exceptions(event, account_id, username):
    """고객이 보고서에서 내보낸 JSON 파일 업로드 처리 (계정 검증 포함)"""
    import re as _re
    body = json.loads(event.get('body', '{}'))
    exceptions = body.get('exceptions', [])
    file_account_id = body.get('accountId', '')  # JSON 파일에 기록된 원본 계정 ID

    if not exceptions:
        return {'statusCode': 400, 'headers': HEADERS, 'body': json.dumps({'error': 'No exceptions in uploaded file'})}

    # 검증 1: 파일의 accountId와 업로드 대상 accountId 일치 확인
    if file_account_id and file_account_id != account_id:
        return {
            'statusCode': 400,
            'headers': HEADERS,
            'body': json.dumps({
                'error': 'Account ID mismatch',
                'message': f'업로드한 예외 파일은 계정 {file_account_id}의 것입니다. 현재 대상 계정({account_id})과 일치하지 않아 등록할 수 없습니다.',
                'fileAccountId': file_account_id,
                'targetAccountId': account_id
            })
        }

    created = 0
    skipped = 0
    rejected = []
    for exc in exceptions:
        check_id = exc.get('checkId', '')
        exc_type = exc.get('type', 'RESOURCE')
        resource_arn = exc.get('resourceArn', '*')
        reason = exc.get('reason', '')

        if not check_id:
            skipped += 1
            continue

        # 검증 2: RESOURCE 타입 예외의 ARN에 포함된 계정 ID 검증
        if exc_type == 'RESOURCE' and resource_arn and resource_arn != '*':
            # ARN 형식: arn:aws:service:region:ACCOUNT_ID:resource
            arn_match = _re.match(r'^arn:aws[^:]*:[^:]*:[^:]*:(\d{12}):', resource_arn)
            if arn_match:
                arn_account = arn_match.group(1)
                if arn_account != account_id:
                    rejected.append({'checkId': check_id, 'resourceArn': resource_arn, 'reason': f'ARN 계정({arn_account}) 불일치'})
                    skipped += 1
                    continue

        exception_key = f"{check_id}#{exc_type}#{resource_arn}"

        table.put_item(Item={
            'accountId': account_id,
            'exceptionKey': exception_key,
            'checkId': check_id,
            'type': exc_type,
            'resourceArn': resource_arn,
            'reason': reason,
            'createdBy': username,
            'createdAt': datetime.utcnow().isoformat() + 'Z',
            'source': 'report-upload',
            'originalMarkedAt': exc.get('markedAt', ''),
            **({'expiresAt': exc['expiresAt']} if exc.get('expiresAt') else {}),
        })
        created += 1

    result = {'message': f'{created}건 등록, {skipped}건 스킵', 'created': created, 'skipped': skipped}
    if rejected:
        result['rejected'] = rejected
        result['message'] += f' (계정 불일치 {len(rejected)}건 거부)'

    return {
        'statusCode': 200,
        'headers': HEADERS,
        'body': json.dumps(result, ensure_ascii=False)
    }


def delete_exception(event, account_id):
    """예외 삭제"""
    body = json.loads(event.get('body', '{}'))
    exception_key = body.get('exceptionKey', '')

    if not exception_key:
        return {'statusCode': 400, 'headers': HEADERS, 'body': json.dumps({'error': 'exceptionKey required'})}

    table.delete_item(Key={'accountId': account_id, 'exceptionKey': exception_key})
    return {
        'statusCode': 200,
        'headers': HEADERS,
        'body': json.dumps({'message': '예외 삭제 완료', 'deleted': exception_key})
    }
