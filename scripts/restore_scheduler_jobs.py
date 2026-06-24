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

success = 0
skip = 0
fail = 0

for key in keys:
    try:
        resp = s3.get_object(Bucket=BUCKET, Key=key)
        data = json.loads(resp['Body'].read())
        
        job_id = data.get('jobId', '')
        if not job_id:
            continue
        
        # DynamoDB에 이미 있는지 확인
        existing = table.get_item(Key={'username': 'scheduler', 'jobId': job_id})
        if 'Item' in existing:
            skip += 1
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
            'accountId': data.get('accountId', ''),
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

print(f"\nDone: {success} restored, {skip} already existed, {fail} failed")
