"""
SCR Scan Summary API
- 계정별 점검 요약 데이터 조회
"""
import json
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key

ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
table = ddb.Table('dev-scr-scan-summary')

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            return float(o) if o % 1 else int(o)
        return super().default(o)

def lambda_handler(event, context):
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,Authorization',
        'Access-Control-Allow-Methods': 'GET,OPTIONS'
    }

    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': headers, 'body': '{}'}

    try:
        path_params = event.get('pathParameters') or {}
        account_id = path_params.get('accountId', '')

        if not account_id:
            # 전체 계정 요약 (최근 1건씩)
            resp = table.scan()
            items = resp.get('Items', [])
            while resp.get('LastEvaluatedKey'):
                resp = table.scan(ExclusiveStartKey=resp['LastEvaluatedKey'])
                items.extend(resp.get('Items', []))

            # 계정별 최신 1건만
            latest = {}
            for item in items:
                aid = item['accountId']
                if aid not in latest or item.get('timestamp', '') > latest[aid].get('timestamp', ''):
                    latest[aid] = item

            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({'summaries': list(latest.values())}, cls=DecimalEncoder)
            }
        else:
            # 특정 계정의 전체 이력
            resp = table.query(
                KeyConditionExpression=Key('accountId').eq(account_id),
                ScanIndexForward=False  # 정렬키(jobId) 기준이라 시간순 보장 안 됨 → 아래서 재정렬
            )
            items = resp.get('Items', [])
            # jobId 접두 날짜가 같으면 랜덤 해시로 정렬되어 시간 역순이 깨질 수 있으므로
            # timestamp 기준으로 명시적으로 최신순 정렬한다.
            items.sort(key=lambda x: str(x.get('timestamp', '')), reverse=True)

            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({'summaries': items}, cls=DecimalEncoder)
            }

    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }
