import json
import boto3
import uuid
import os
from datetime import datetime

FRAMEWORK_CHECKS = {
    'kisa_isms_p_2023_aws': 537,
    'kisa_isms_p_2023_korean_aws': 537,
    'kisa_isms_p_2023_korean_aws_custom': 537,
    'cis_2.0_aws': 200,
    'cis_3.0_aws': 220,
    'cis_4.0_aws': 240,
    'cis_5.0_aws': 260,
    'pci_4.0_aws': 150,
    'pci_3.2.1_aws': 140,
    'hipaa_aws': 180,
    'iso27001_2022_aws': 250,
    'iso27001_2013_aws': 240,
    'nist_800_53_revision_5_aws': 300,
    'nist_800_53_revision_4_aws': 280,
    'nist_800_171_revision_2_aws': 200,
    'nist_csf_2.0_aws': 180,
    'nist_csf_1.1_aws': 170,
    'soc2_aws': 160,
    'gdpr_aws': 140,
    'aws_foundational_security_best_practices_aws': 220,
    'aws_well_architected_framework_security_pillar_aws': 190,
}

# 환경변수로 큐 사용 여부 및 설정 관리
USE_QUEUE = os.environ.get('USE_QUEUE', 'true').lower() == 'true'
QUEUE_URL = os.environ.get('QUEUE_URL', 'https://sqs.ap-northeast-2.amazonaws.com/REDACTED_ACCOUNT_ID/dev-scr-scan-queue')
POLLER_FUNCTION_NAME = os.environ.get('POLLER_FUNCTION_NAME', 'dev-scr-queue-poller')


def lambda_handler(event, context):
    """
    ECS Fargate 기반 Prowler 실행 Lambda 함수
    SQS 큐 기반 동시 실행 제어 적용
    """

    try:
        if 'body' in event:
            body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
        else:
            body = event

        # JWT 토큰에서 username 추출
        username = 'unknown'
        claims = {}

        # 방법 1: Authorizer에서 추출 (Cognito Authorizer 사용 시)
        if 'requestContext' in event and 'authorizer' in event['requestContext']:
            claims = event['requestContext']['authorizer'].get('claims', {})
            username = claims.get('cognito:username', 'unknown')

        # 방법 2: Authorization 헤더에서 직접 추출 (Authorizer 없을 때)
        if username == 'unknown' and 'headers' in event:
            auth_header = event['headers'].get('Authorization') or event['headers'].get('authorization')
            if auth_header and auth_header.startswith('Bearer '):
                try:
                    import base64
                    token = auth_header.split(' ')[1]
                    payload = token.split('.')[1]
                    payload += '=' * (4 - len(payload) % 4)
                    decoded = base64.b64decode(payload).decode('utf-8')
                    import json as json_module
                    claims = json_module.loads(decoded)
                    username = claims.get('cognito:username', 'unknown')
                except Exception as e:
                    print(f"Failed to decode JWT token: {str(e)}")

        # 이메일 로그인 풀인 경우: username이 UUID 형태이면 email의 @ 앞부분 사용
        import re as re_module
        if re_module.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-', username):
            email = claims.get('email', '')
            if email and '@' in email:
                username = email.split('@')[0]
                username = re_module.sub(r'[^a-zA-Z0-9_-]', '', username)[:20]
                if not username:
                    username = 'user'

        account_id = body.get('accountId', '')
        customer_name = body.get('customerName', 'N/A')
        is_external = body.get('isExternal', False)
        framework = body.get('framework', 'kisa_isms_p_2023_korean_aws')
        output_format = body.get('outputFormat', 'html json-ocsf')
        role_name = body.get('roleName', 'SaltwareCrossAccount')
        external_id = body.get('externalId', 'REDACTED_EXTERNAL_ID')

        current_date = datetime.utcnow().strftime('%Y%m%d')
        random_suffix = str(uuid.uuid4())[:8]
        # 시스템 호출(신청 승인 등)이 출처 라벨을 전달하면 username으로 사용 → jobId에 반영
        if body.get('jobUsername'):
            username = body['jobUsername']
        username_short = username.split("@")[0] if "@" in username else username
        job_id = f"{current_date}-{username_short}-{account_id}-{random_suffix}"

        # 계정 ID 검증
        import re
        if not re.match(r'^\d{12}$', account_id):
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
                },
                'body': json.dumps({
                    'error': 'Invalid account ID format',
                    'message': '계정 ID는 12자리 숫자여야 합니다.'
                })
            }

        print(f"Starting Fargate Prowler job: {job_id}")
        print(f"Customer: {customer_name}, Account: {account_id}, Framework: {framework}, Username: {username}")
        print(f"External Account: {is_external}, Role: {role_name}, ExternalId: {external_id}")

        # Role 이름 검증 (shell injection 방지)
        if not re.match(r'^[a-zA-Z0-9+=,.@_-]+$', role_name) or len(role_name) > 64:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
                },
                'body': json.dumps({
                    'error': 'Invalid role name format',
                    'message': 'Role 이름은 영문, 숫자, +=,.@_- 문자만 허용되며 최대 64자입니다.'
                })
            }

        # External ID 검증 (빈 값은 허용)
        if external_id and (not re.match(r'^[a-zA-Z0-9+=,.@/_-]+$', external_id) or len(external_id) > 1224):
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
                },
                'body': json.dumps({
                    'error': 'Invalid external ID format',
                    'message': 'External ID는 영문, 숫자, +=,.@/_- 문자만 허용되며 최대 1224자입니다.'
                })
            }

        total_checks = FRAMEWORK_CHECKS.get(framework, 500)
        s3_client = boto3.client('s3', region_name='ap-northeast-2')

        if USE_QUEUE:
            # ========== SQS 큐 방식 ==========
            sqs_client = boto3.client('sqs', region_name='ap-northeast-2')

            # SQS 메시지 발행
            message_body = {
                'jobId': job_id,
                'accountId': account_id,
                'customerName': customer_name,
                'isExternal': is_external,
                'framework': framework,
                'outputFormat': output_format,
                'roleName': role_name,
                'externalId': external_id,
                'username': username_short,
                'totalChecks': total_checks,
                'executionType': 'FARGATE',
                'enqueuedAt': datetime.utcnow().isoformat() + 'Z'
            }

            sqs_client.send_message(
                QueueUrl=QUEUE_URL,
                MessageBody=json.dumps(message_body),
                MessageAttributes={
                    'priority': {
                        'DataType': 'String',
                        'StringValue': 'ONDEMAND'
                    }
                }
            )

            # 초기 상태: QUEUED
            start_time = datetime.utcnow().isoformat() + "Z"
            initial_status = {
                "status": "QUEUED",
                "progress": 2,
                "message": "대기열에 등록되었습니다. 곧 시작됩니다.",
                "timestamp": start_time,
                "startTime": start_time,
                "jobId": job_id,
                "executionMode": "FARGATE",
                "accountId": account_id,
                "customerName": customer_name,
                "framework": framework,
                "outputFormat": output_format
            }

            s3_client.put_object(
                Bucket='dev-scr-results-saltware',
                Key=f'jobs/{job_id}/status.json',
                Body=json.dumps(initial_status),
                ContentType='application/json'
            )

            s3_client.put_object(
                Bucket='dev-scr-results-saltware',
                Key=f'jobs/{job_id}/customer_info.json',
                Body=json.dumps({"customerName": customer_name}),
                ContentType='application/json'
            )

            # DynamoDB에 QUEUED 상태 저장
            try:
                ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
                ddb.Table('dev-scr-job-metadata').put_item(Item={
                    'username': username_short,
                    'jobId': job_id,
                    'status': 'QUEUED',
                    'progress': 2,
                    'message': '대기열에 등록되었습니다. 곧 시작됩니다.',
                    'timestamp': start_time,
                    'startTime': start_time,
                    'accountId': account_id,
                    'customerName': customer_name,
                    'framework': framework,
                    'outputFormat': output_format,
                    'executionMode': 'FARGATE'
                })
            except Exception as ddb_err:
                print(f"DynamoDB write failed (non-fatal): {ddb_err}")

            # 하이브리드: Poller Lambda 즉시 비동기 호출 (1분 대기 방지)
            try:
                lambda_client = boto3.client('lambda', region_name='ap-northeast-2')
                lambda_client.invoke(
                    FunctionName=POLLER_FUNCTION_NAME,
                    InvocationType='Event',  # 비동기 호출
                    Payload=json.dumps({'source': 'immediate-trigger', 'jobId': job_id})
                )
                print(f"Poller Lambda triggered immediately for job: {job_id}")
            except Exception as poller_err:
                print(f"Poller invoke failed (non-fatal, will be picked up by schedule): {poller_err}")

            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
                },
                'body': json.dumps({
                    'jobId': job_id,
                    'status': 'QUEUED',
                    'message': '스캔 요청이 대기열에 등록되었습니다. 곧 시작됩니다.',
                    'executionMode': 'FARGATE',
                    'estimatedTime': '8분'
                })
            }

        else:
            # ========== 기존 방식 (직접 run_task) - Feature Flag OFF ==========
            ecs_client = boto3.client('ecs', region_name='ap-northeast-2')

            response = ecs_client.run_task(
                cluster='dev-scr-fargate-cluster',
                taskDefinition='dev-scr-fargate-task',
                launchType='FARGATE',
                startedBy=f'scr-{job_id}',
                networkConfiguration={
                    'awsvpcConfiguration': {
                        'subnets': ['subnet-REDACTED', 'subnet-REDACTED'],
                        'securityGroups': ['sg-REDACTED'],
                        'assignPublicIp': 'ENABLED'
                    }
                },
                overrides={
                    'containerOverrides': [{
                        'name': 'dev-scr-container',
                        'environment': [
                            {'name': 'JOB_ID', 'value': job_id},
                            {'name': 'ACCOUNT_ID', 'value': account_id},
                            {'name': 'IS_EXTERNAL', 'value': str(is_external)},
                            {'name': 'FRAMEWORK', 'value': framework},
                            {'name': 'OUTPUT_FORMAT', 'value': output_format},
                            {'name': 'TOTAL_CHECKS', 'value': str(total_checks)},
                            {'name': 'S3_BUCKET', 'value': 'dev-scr-results-saltware'},
                            {'name': 'ROLE_NAME', 'value': role_name},
                            {'name': 'EXTERNAL_ID', 'value': external_id},
                            {'name': 'DDB_TABLE', 'value': 'dev-scr-job-metadata'},
                            {'name': 'REPORT_LAMBDA', 'value': 'dev-scr-report-generator'},
                            {'name': 'SASYSTEM_ROLE_ARN', 'value': 'arn:aws:iam::REDACTED_ACCOUNT_ID:role/dev-SAsystem-crossaccount-Role'},
                            {'name': 'PAYER_ROLE_ARN', 'value': 'arn:aws:iam::REDACTED_ACCOUNT_ID:role/crossaccount'},
                        ]
                    }]
                },
                tags=[
                    {'key': 'JobId', 'value': job_id},
                    {'key': 'AccountId', 'value': account_id},
                    {'key': 'Username', 'value': username},
                    {'key': 'ExecutionType', 'value': 'FARGATE'},
                    {'key': 'aws-apn-id', 'value': 'pc:REDACTED_APN_ID'}
                ]
            )

            task_arn = response['tasks'][0]['taskArn']
            task_id = task_arn.split('/')[-1]

            start_time = datetime.utcnow().isoformat() + "Z"
            initial_status = {
                "status": "STARTING",
                "progress": 5,
                "message": "Fargate 컨테이너 시작 중...",
                "timestamp": start_time,
                "startTime": start_time,
                "jobId": job_id,
                "taskId": task_id,
                "taskArn": task_arn,
                "executionMode": "FARGATE",
                "accountId": account_id,
                "customerName": customer_name,
                "framework": framework,
                "outputFormat": output_format
            }

            s3_client.put_object(
                Bucket='dev-scr-results-saltware',
                Key=f'jobs/{job_id}/status.json',
                Body=json.dumps(initial_status),
                ContentType='application/json'
            )

            s3_client.put_object(
                Bucket='dev-scr-results-saltware',
                Key=f'jobs/{job_id}/customer_info.json',
                Body=json.dumps({"customerName": customer_name}),
                ContentType='application/json'
            )

            try:
                ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
                ddb.Table('dev-scr-job-metadata').put_item(Item={
                    'username': username_short,
                    'jobId': job_id,
                    'status': 'STARTING',
                    'progress': 5,
                    'message': 'Fargate 컨테이너 시작 중...',
                    'timestamp': start_time,
                    'startTime': start_time,
                    'accountId': account_id,
                    'customerName': customer_name,
                    'framework': framework,
                    'outputFormat': output_format,
                    'executionMode': 'FARGATE'
                })
            except Exception as ddb_err:
                print(f"DynamoDB write failed (non-fatal): {ddb_err}")

            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
                },
                'body': json.dumps({
                    'jobId': job_id,
                    'status': 'STARTING',
                    'message': 'Prowler 스캔이 시작되었습니다. (Fargate)',
                    'taskId': task_id,
                    'executionMode': 'FARGATE',
                    'estimatedTime': '8분'
                })
            }

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e),
                'message': 'Prowler 스캔 시작 중 오류가 발생했습니다.'
            })
        }
