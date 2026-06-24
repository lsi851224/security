"""
SCR Account Cache Sync
- Organizations API에서 계정 목록을 가져와 DynamoDB에 캐시
- EventBridge 스케줄(1시간) 또는 수동 트리거로 실행
"""
import json
import boto3
from datetime import datetime, timezone

TABLE_NAME = 'dev-scr-account-cache'

def lambda_handler(event, context):
    try:
        # Secrets Manager에서 Main Payer 자격증명 조회
        secrets_client = boto3.client('secretsmanager')
        secret_response = secrets_client.get_secret_value(SecretId='REDACTED_SECRET_NAME')
        secret_data = json.loads(secret_response['SecretString'])

        organizations = boto3.client(
            'organizations',
            aws_access_key_id=secret_data['/access-key/crossaccount'],
            aws_secret_access_key=secret_data['/secret-key/crossaccount']
        )

        # 모든 계정 가져오기
        all_accounts = []
        paginator = organizations.get_paginator('list_accounts')
        for page in paginator.paginate():
            all_accounts.extend(page['Accounts'])

        # DynamoDB에 저장
        ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
        table = ddb.Table(TABLE_NAME)
        now = datetime.now(timezone.utc).isoformat()

        active_count = 0
        with table.batch_writer() as batch:
            for account in all_accounts:
                if account['Status'] != 'ACTIVE':
                    continue
                batch.put_item(Item={
                    'accountId': account['Id'],
                    'name': account['Name'],
                    'email': account['Email'],
                    'status': account['Status'],
                    'updatedAt': now
                })
                active_count += 1

        print(f"Synced {active_count} active accounts to DynamoDB")

        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'OPTIONS,POST'
            },
            'body': json.dumps({
                'message': f'{active_count}개 계정 동기화 완료',
                'count': active_count,
                'updatedAt': now
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': { 'Access-Control-Allow-Origin': '*' },
            'body': json.dumps({'error': str(e)})
        }
