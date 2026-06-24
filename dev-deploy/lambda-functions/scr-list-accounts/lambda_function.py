"""
SCR List Accounts (DynamoDB Cache)
- DynamoDB 캐시에서 계정 목록을 조회 (빠른 응답)
- 캐시가 비어있으면 Organizations API로 fallback
"""
import json
import boto3

TABLE_NAME = 'dev-scr-account-cache'

def lambda_handler(event, context):
    try:
        ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
        table = ddb.Table(TABLE_NAME)

        # DynamoDB에서 전체 계정 조회
        response = table.scan()
        items = response.get('Items', [])

        # 페이지네이션 처리
        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))

        if items:
            accounts = [
                {'id': item['accountId'], 'name': item['name'], 'email': item['email']}
                for item in items
            ]
            accounts.sort(key=lambda x: x['name'])
            print(f"DynamoDB cache hit: {len(accounts)} accounts")
        else:
            # 캐시가 비어있으면 Organizations API fallback
            print("DynamoDB cache empty, falling back to Organizations API")
            accounts = fetch_from_organizations()

        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'OPTIONS,GET'
            },
            'body': json.dumps(accounts)
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        # DynamoDB 오류 시에도 Organizations API fallback
        try:
            accounts = fetch_from_organizations()
            return {
                'statusCode': 200,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,GET'
                },
                'body': json.dumps(accounts)
            }
        except Exception as e2:
            return {
                'statusCode': 500,
                'headers': { 'Access-Control-Allow-Origin': '*' },
                'body': json.dumps({'error': str(e2)})
            }


def fetch_from_organizations():
    secrets_client = boto3.client('secretsmanager')
    secret_response = secrets_client.get_secret_value(SecretId='REDACTED_SECRET_NAME')
    secret_data = json.loads(secret_response['SecretString'])

    organizations = boto3.client(
        'organizations',
        aws_access_key_id=secret_data['/access-key/crossaccount'],
        aws_secret_access_key=secret_data['/secret-key/crossaccount']
    )

    all_accounts = []
    paginator = organizations.get_paginator('list_accounts')
    for page in paginator.paginate():
        all_accounts.extend(page['Accounts'])

    return [
        {'id': a['Id'], 'name': a['Name'], 'email': a['Email']}
        for a in all_accounts if a['Status'] == 'ACTIVE'
    ]
