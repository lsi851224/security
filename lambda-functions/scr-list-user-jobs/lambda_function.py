import json
import boto3
import logging
from datetime import datetime, timezone
from decimal import Decimal
from botocore.exceptions import ClientError
from boto3.dynamodb.conditions import Key

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
table = ddb.Table('scr-job-metadata')

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            return int(o) if o == int(o) else float(o)
        return super().default(o)

def lambda_handler(event, context):
    try:
        headers = {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization',
            'Access-Control-Allow-Methods': 'GET,OPTIONS'
        }
        
        if event.get('httpMethod') == 'OPTIONS':
            return {'statusCode': 200, 'headers': headers, 'body': json.dumps({'message': 'OK'})}
        
        query_params = event.get('queryStringParameters') or {}
        days = int(query_params.get('days', 7))
        
        auth_header = event.get('headers', {}).get('Authorization') or event.get('headers', {}).get('authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return {'statusCode': 401, 'headers': headers, 'body': json.dumps({'error': 'Unauthorized'})}
        
        import base64
        try:
            payload_part = auth_header.replace('Bearer ', '').split('.')[1]
            padding = 4 - len(payload_part) % 4
            if padding != 4:
                payload_part += '=' * padding
            payload = json.loads(base64.b64decode(payload_part))
            username = payload.get('cognito:username') or payload.get('email', 'unknown')
            # 이메일 풀: UUID username이면 email의 @ 앞부분 사용
            import re
            if re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-', username):
                email = payload.get('email', '')
                if email and '@' in email:
                    username = email.split('@')[0]
            groups = payload.get('cognito:groups', [])
            if isinstance(groups, str):
                groups = [groups] if groups else []
        except Exception:
            return {'statusCode': 401, 'headers': headers, 'body': json.dumps({'error': 'Invalid token'})}
        
        show_all = query_params.get('all', '').lower() == 'true'
        
        logger.info(f"User: {username}, days: {days}, show_all: {show_all}")
        
        try:
            jobs = query_dynamodb(username, days, show_all)
            logger.info(f"DynamoDB: Found {len(jobs)} jobs")
        except Exception as e:
            logger.error(f"DynamoDB failed, falling back to S3: {e}")
            jobs = query_s3_fallback(username, days, show_all)
            logger.info(f"S3 fallback: Found {len(jobs)} jobs")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({'username': username, 'jobs': jobs, 'count': len(jobs)}, cls=DecimalEncoder)
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def query_dynamodb(username, days, show_all):
    jobs = []
    if show_all:
        # 전체 스캔 (admin)
        resp = table.scan()
        items = resp.get('Items', [])
        while resp.get('LastEvaluatedKey'):
            resp = table.scan(ExclusiveStartKey=resp['LastEvaluatedKey'])
            items.extend(resp.get('Items', []))
    else:
        resp = table.query(KeyConditionExpression=Key('username').eq(username))
        items = resp.get('Items', [])
        while resp.get('LastEvaluatedKey'):
            resp = table.query(KeyConditionExpression=Key('username').eq(username), ExclusiveStartKey=resp['LastEvaluatedKey'])
            items.extend(resp.get('Items', []))
    
    for item in items:
        status = item.get('status', '')
        timestamp = item.get('timestamp', '')
        if status != 'COMPLETED' or (days == 0 or is_recent(timestamp, days)):
            jobs.append({
                'jobId': item.get('jobId', ''),
                'status': status,
                'progress': int(item.get('progress', 0)),
                'message': item.get('message', ''),
                'timestamp': timestamp,
                'startTime': item.get('startTime', ''),
                'accountId': item.get('accountId', ''),
                'framework': item.get('framework') or 'K-ISMS',
                'outputFormat': item.get('outputFormat') or 'html',
                'executionMode': item.get('executionMode') or 'ONDEMAND',
                'username': item.get('username', ''),
                'customerName': item.get('customerName', ''),
                'resultFiles': []
            })
    
    jobs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return jobs

def query_s3_fallback(username, days, show_all):
    """S3 기반 조회 (DynamoDB 실패 시 fallback)"""
    s3 = boto3.client('s3', region_name='ap-northeast-2')
    jobs = []
    paginator = s3.get_paginator('list_objects_v2')
    
    for page in paginator.paginate(Bucket='scr-results-saltware', Prefix='jobs/'):
        for obj in page.get('Contents', []):
            if not obj['Key'].endswith('status.json'):
                continue
            try:
                resp = s3.get_object(Bucket='scr-results-saltware', Key=obj['Key'])
                data = json.loads(resp['Body'].read())
                job_id = data.get('jobId', '')
                parts = job_id.split('-')
                job_username = parts[1] if len(parts) >= 2 else 'unknown'
                
                if not show_all and job_username != username:
                    continue
                
                status = data.get('status', '')
                timestamp = data.get('timestamp', '')
                if status != 'COMPLETED' or (days == 0 or is_recent(timestamp, days)):
                    jobs.append({
                        'jobId': job_id, 'status': status,
                        'progress': data.get('progress', 0), 'message': data.get('message', ''),
                        'timestamp': timestamp, 'startTime': data.get('startTime', ''),
                        'accountId': data.get('accountId', ''), 'framework': data.get('framework', ''),
                        'outputFormat': data.get('outputFormat', ''), 'executionMode': data.get('executionMode', ''),
                        'username': job_username, 'customerName': data.get('customerName', ''),
                        'resultFiles': []
                    })
            except Exception:
                continue
    
    jobs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return jobs

def is_recent(timestamp_str, days=7):
    try:
        if not timestamp_str:
            return False
        timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        return (datetime.now(timezone.utc) - timestamp).total_seconds() < (days * 86400)
    except:
        return False
