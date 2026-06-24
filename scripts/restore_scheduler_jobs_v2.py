import boto3
import json

s3 = boto3.client('s3', region_name='ap-northeast-2')
ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
table = ddb.Table('scr-job-metadata')

BUCKET = 'scr-results-saltware'

# S3에서 scheduler job 목록 가져오기
paginator = s3.get_paginator('list_objects_v2')
keys = []
for page in paginator.paginate(Bucket=BUCKET, Prefix='jobs/'):
    for obj in page.get('Contents', []):
        if 'scheduler' in obj['Key'] and obj['Key'].endswith('status.json'):
            keys.append(obj['Key'])

print(f"Found {len(keys)} scheduler jobs in S3")

# 기존 잘못된 데이터 삭제
print("Deleting existing broken scheduler records...")
resp = table.query(KeyConditionExpression=boto3.dynamodb.conditions.Key('username').eq('scheduler'))
items = resp.get('Items', [])
while resp.get('LastEvaluatedKey'):
    resp = table.query(KeyConditionExpression=boto3.dynamodb.conditions.Key('username').eq('scheduler'), ExclusiveStartKey=resp['LastEvaluatedKey'])
    items.extend(resp.get('Items', []))

deleted = 0
with table.batch_writer() as batch:
    for item in items:
        batch.delete_item(Key={'username': 'scheduler', 'jobId': item['jobId']})
        deleted += 1
print(f"Deleted {deleted} broken records")

# S3에서 다시 복구
success = 0
fail = 0

for key in keys:
    try:
        resp = s3.get_object(Bucket=BUCKET, Key=key)
        data = json.loads(resp['Body'].read())
        
        job_id = data.get('jobId', '')
        account_id = data.get('accountId', '')
        if not job_id or not account_id:
            # jobId에서 accountId 추출 시도
            parts = job_id.split('-')
            if len(parts) >= 3:
                account_id = parts[2]
        
        if not job_id:
            continue
        
        # customer_info.json에서 고객사명 가져오기
        customer_name = data.get('customerName', 'N/A')
        try:
            ci_key = key.replace('status.json', 'customer_info.json')
            ci_resp = s3.get_object(Bucket=BUCKET, Key=ci_key)
            ci_data = json.loads(ci_resp['Body'].read())
            customer_name = ci_data.get('customerName', customer_name)
        except:
            pass
        
        item = {
            'username': 'scheduler',
            'jobId': job_id,
            'status': data.get('status', 'COMPLETED'),
            'progress': int(data.get('progress', 100)),
            'message': data.get('message', ''),
            'timestamp': data.get('timestamp', data.get('startTime', '')),
            'startTime': data.get('startTime', ''),
            'accountId': account_id,
            'customerName': customer_name,
            'framework': data.get('framework', 'kisa_isms_p_2023_korean_aws_custom'),
            'outputFormat': data.get('outputFormat', 'html json-ocsf'),
            'executionMode': 'SCHEDULED'
        }
        
        table.put_item(Item=item)
        success += 1
        
    except Exception as e:
        print(f"Error processing {key}: {e}")
        fail += 1

print(f"\nDone: {success} restored, {fail} failed")
