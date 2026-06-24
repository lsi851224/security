import json
import boto3
import os
import base64
from datetime import datetime

ec2 = boto3.client('ec2')
s3 = boto3.client('s3')
ecs = boto3.client('ecs')

BUCKET_NAME = os.environ.get('BUCKET_NAME', 'dev-scr-results-saltware')

def extract_user_from_token(event):
    """Extract username and groups from JWT token"""
    try:
        auth_header = event.get('headers', {}).get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None, []
        
        token = auth_header.replace('Bearer ', '')
        # JWT payload is the second part (header.payload.signature)
        payload_encoded = token.split('.')[1]
        # Add padding if needed
        padding = 4 - len(payload_encoded) % 4
        if padding != 4:
            payload_encoded += '=' * padding
        
        payload = json.loads(base64.b64decode(payload_encoded))
        username = payload.get('cognito:username', '')
        if '@' in username:
            username = username.split('@')[0]
        groups = payload.get('cognito:groups', [])
        
        return username, groups
    except Exception as e:
        print(f"Failed to extract user from token: {e}")
        return None, []

def lambda_handler(event, context):
    # CORS headers
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'POST,OPTIONS'
    }
    
    try:
        # Extract user info from token
        username, groups = extract_user_from_token(event)
        is_admin = 'admin' in groups
        
        if not username:
            return {
                'statusCode': 401,
                'headers': headers,
                'body': json.dumps({'error': 'Unauthorized: Invalid token'})
            }
        
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        job_id = body.get('jobId')
        
        if not job_id:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'error': 'jobId is required'})
            }
        
        # Get job owner from status.json
        status_key = f'jobs/{job_id}/status.json'
        try:
            status_obj = s3.get_object(Bucket=BUCKET_NAME, Key=status_key)
            status_data = json.loads(status_obj['Body'].read())
            job_owner = status_data.get('username', '')
            
            # Check if job_owner is in job_id (format: YYYYMMDD-username-accountid-hash)
            if not job_owner:
                job_parts = job_id.split('-')
                if len(job_parts) >= 2:
                    job_owner = job_parts[1]
        except Exception as e:
            print(f"Failed to get job owner from status.json: {e}")
            # Try to extract from job_id
            job_parts = job_id.split('-')
            if len(job_parts) >= 2:
                job_owner = job_parts[1]
            else:
                job_owner = ''
        
        # Authorization check: owner or admin
        if username != job_owner and not is_admin:
            return {
                'statusCode': 403,
                'headers': headers,
                'body': json.dumps({
                    'error': 'Forbidden: You can only terminate your own scans',
                    'username': username,
                    'jobOwner': job_owner,
                    'isAdmin': is_admin
                })
            }
        
        # Find EC2 instance by JobId tag
        response = ec2.describe_instances(
            Filters=[
                {'Name': 'tag:JobId', 'Values': [job_id]},
                {'Name': 'instance-state-name', 'Values': ['running', 'pending']}
            ]
        )
        
        instance_ids = []
        for reservation in response['Reservations']:
            for instance in reservation['Instances']:
                instance_ids.append(instance['InstanceId'])
        
        # Update status.json in S3 (인스턴스 유무와 관계없이)
        try:
            status_obj = s3.get_object(Bucket=BUCKET_NAME, Key=status_key)
            status_data = json.loads(status_obj['Body'].read())
            
            status_data['status'] = 'Terminated'
            status_data['lastUpdate'] = datetime.utcnow().isoformat() + 'Z'
            status_data['message'] = f'Scan manually terminated by {username}'
            status_data['terminatedBy'] = username
            if 'username' not in status_data:
                status_data['username'] = job_owner
            
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=status_key,
                Body=json.dumps(status_data),
                ContentType='application/json'
            )
            print(f"Updated status.json for job {job_id}")
        except Exception as e:
            error_msg = f"Failed to update status.json: {e}"
            print(error_msg)
        
        # DynamoDB 상태 업데이트
        try:
            ddb = boto3.resource('dynamodb')
            ddb.Table('dev-scr-job-metadata').update_item(
                Key={'username': job_owner, 'jobId': job_id},
                UpdateExpression='SET #s = :s, message = :m, #ts = :t',
                ExpressionAttributeNames={'#s': 'status', '#ts': 'timestamp'},
                ExpressionAttributeValues={
                    ':s': 'Terminated',
                    ':m': f'Scan manually terminated by {username}',
                    ':t': datetime.utcnow().isoformat() + 'Z'
                }
            )
            print(f"Updated DynamoDB for job {job_id}")
        except Exception as ddb_err:
            print(f"DynamoDB update failed (non-fatal): {ddb_err}")
        
        if not instance_ids:
            print(f"No EC2 instances found for job {job_id}")
        else:
            # Terminate EC2 instances
            ec2.terminate_instances(InstanceIds=instance_ids)
            print(f"Terminated EC2 instances: {instance_ids}")
        
        # Fargate Task 중지
        fargate_stopped = False
        task_arn = None
        
        # 방법 A: status.json에서 taskArn 읽기
        try:
            task_arn = status_data.get('taskArn')
        except Exception:
            pass
        
        if task_arn:
            try:
                ecs.stop_task(
                    cluster='dev-scr-fargate-cluster',
                    task=task_arn,
                    reason=f'Manually terminated by {username}'
                )
                fargate_stopped = True
                print(f"Stopped Fargate task via taskArn: {task_arn}")
            except Exception as e:
                print(f"Failed to stop task via taskArn: {e}")
        
        # 방법 B: ListTasks fallback (taskArn이 없거나 실패한 경우)
        if not fargate_stopped:
            try:
                # startedBy 필터로 검색
                list_resp = ecs.list_tasks(
                    cluster='dev-scr-fargate-cluster',
                    startedBy=f'scr-{job_id}',
                    desiredStatus='RUNNING'
                )
                for arn in list_resp.get('taskArns', []):
                    ecs.stop_task(
                        cluster='dev-scr-fargate-cluster',
                        task=arn,
                        reason=f'Manually terminated by {username}'
                    )
                    fargate_stopped = True
                    print(f"Stopped Fargate task via ListTasks: {arn}")
            except Exception as e:
                print(f"Failed to stop task via ListTasks: {e}")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'message': 'Scan terminated successfully',
                'jobId': job_id,
                'instanceIds': instance_ids,
                'fargateTaskStopped': fargate_stopped,
                'terminatedBy': username
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }
