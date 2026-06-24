import json
import boto3
import os

s3_client = boto3.client('s3')

BUCKET_NAME = 'dev-scr-results-saltware'

def lambda_handler(event, context):
    """
    작업 삭제 Lambda 함수
    - S3에서 job 디렉토리 전체 삭제
    """
    try:
        # API Gateway 이벤트 파싱
        if 'body' in event:
            body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
        else:
            body = event
        
        job_id = body.get('jobId', '')
        
        # JWT claims에서 사용자 정보 추출 (API Gateway Cognito Authorizer)
        claims = event.get('requestContext', {}).get('authorizer', {}).get('claims', {})
        username = claims.get('cognito:username', body.get('username', ''))
        if '@' in username:
            username = username.split('@')[0]
        cognito_groups = claims.get('cognito:groups', '')
        # cognito:groups는 문자열("[admin, Users]") 또는 단일 값으로 전달됨
        is_admin = 'admin' in cognito_groups
        
        if not job_id:
            return {
                'statusCode': 400,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'jobId is required'})
            }
        
        print(f"Delete request: jobId={job_id}, username={username}, isAdmin={is_admin}")
        
        # 관리자만 삭제 가능
        if not is_admin:
            return {
                'statusCode': 403,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'Permission denied. Admin only.'})
            }
        
        # S3에서 job 디렉토리 삭제 (jobs/ + reports/ 보존본)
        account_id_for_s3 = ''
        for p in job_id.split('-'):
            if len(p) == 12 and p.isdigit():
                account_id_for_s3 = p
                break
        prefixes = [f"jobs/{job_id}/"]
        if account_id_for_s3:
            prefixes.append(f"reports/{account_id_for_s3}/{job_id}/")
        prefixes.append(f"reports/{job_id}/")  # 하위 호환

        deleted_count = 0
        paginator = s3_client.get_paginator('list_objects_v2')
        for prefix in prefixes:
            print(f"Deleting S3 objects with prefix: {prefix}")
            pages = paginator.paginate(Bucket=BUCKET_NAME, Prefix=prefix)
            for page in pages:
                if 'Contents' in page:
                    objects = [{'Key': obj['Key']} for obj in page['Contents']]
                    if objects:
                        s3_client.delete_objects(
                            Bucket=BUCKET_NAME,
                            Delete={'Objects': objects}
                        )
                        deleted_count += len(objects)
                        print(f"Deleted batch: {len(objects)} objects")

        print(f"Total deleted: {deleted_count} S3 objects for job {job_id}")
        
        # DynamoDB 레코드 삭제
        try:
            parts = job_id.split('-')
            job_username = parts[1] if len(parts) >= 2 else 'unknown'
            ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
            ddb.Table('dev-scr-job-metadata').delete_item(Key={'username': job_username, 'jobId': job_id})
            print(f"Deleted DynamoDB record for job {job_id}")
        except Exception as ddb_err:
            print(f"DynamoDB delete failed (non-fatal): {ddb_err}")

        # scan-summary 레코드 삭제 (accountId + jobId 키)
        try:
            account_id = ''
            for p in job_id.split('-'):
                if len(p) == 12 and p.isdigit():
                    account_id = p
                    break
            if account_id:
                ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
                ddb.Table('dev-scr-scan-summary').delete_item(Key={'accountId': account_id, 'jobId': job_id})
                print(f"Deleted scan-summary record for job {job_id}")
        except Exception as ss_err:
            print(f"scan-summary delete failed (non-fatal): {ss_err}")
        
        return {
            'statusCode': 200,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({
                'message': 'Job deleted successfully',
                'jobId': job_id,
                'deletedFiles': deleted_count
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }
