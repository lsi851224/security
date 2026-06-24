import json
import boto3
import uuid
import re
import os
from datetime import datetime

FRAMEWORK_CHECKS = {
    'kisa_isms_p_2023_aws': 537,
    'kisa_isms_p_2023_korean_aws': 537,
    'kisa_isms_p_2023_korean_aws_custom': 537,
}

# 환경변수로 큐 사용 여부 및 설정 관리
USE_QUEUE = os.environ.get('USE_QUEUE', 'true').lower() == 'true'
QUEUE_URL = os.environ.get('QUEUE_URL', 'https://sqs.ap-northeast-2.amazonaws.com/REDACTED_ACCOUNT_ID/dev-scr-scan-queue')
POLLER_FUNCTION_NAME = os.environ.get('POLLER_FUNCTION_NAME', 'dev-scr-queue-poller')


def lambda_handler(event, context):
    """
    EventBridge Scheduler에서 호출되는 스케줄 전용 스캔 실행 Lambda
    SQS 큐 기반 동시 실행 제어 적용
    """
    try:
        schedule_id = event.get('scheduleId', '')
        account_id = event.get('accountId', '')
        customer_name = event.get('customerName', 'N/A')
        framework = event.get('framework', 'kisa_isms_p_2023_korean_aws_custom')
        role_name = event.get('roleName', 'SaltwareCrossAccount')
        external_id = event.get('externalId', 'REDACTED_EXTERNAL_ID')
        is_external = event.get('isExternal', False)
        output_format = 'html json-ocsf'
        username = 'scheduler'

        if not re.match(r'^\d{12}$', account_id):
            raise ValueError(f'Invalid account ID: {account_id}')

        current_date = datetime.utcnow().strftime('%Y%m%d')
        random_suffix = str(uuid.uuid4())[:8]
        username_short = username.split("@")[0] if "@" in username else username
        job_id = f"{current_date}-{username_short}-{account_id}-{random_suffix}"

        total_checks = FRAMEWORK_CHECKS.get(framework, 500)
        s3_client = boto3.client('s3', region_name='ap-northeast-2')

        if USE_QUEUE:
            # ========== SQS 큐 방식 ==========
            sqs_client = boto3.client('sqs', region_name='ap-northeast-2')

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
                'executionType': 'SCHEDULED',
                'scheduleId': schedule_id,
                'enqueuedAt': datetime.utcnow().isoformat() + 'Z'
            }

            sqs_client.send_message(
                QueueUrl=QUEUE_URL,
                MessageBody=json.dumps(message_body),
                MessageAttributes={
                    'priority': {
                        'DataType': 'String',
                        'StringValue': 'SCHEDULED'
                    }
                }
            )

            # 초기 상태: QUEUED
            start_time = datetime.utcnow().isoformat() + "Z"
            initial_status = {
                "status": "QUEUED",
                "progress": 2,
                "message": "스케줄 스캔: 대기열에 등록되었습니다.",
                "timestamp": start_time,
                "startTime": start_time,
                "jobId": job_id,
                "executionMode": "SCHEDULED",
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
                    'message': '스케줄 스캔: 대기열에 등록되었습니다.',
                    'timestamp': start_time,
                    'startTime': start_time,
                    'accountId': account_id,
                    'customerName': customer_name,
                    'framework': framework,
                    'outputFormat': output_format,
                    'executionMode': 'SCHEDULED'
                })
            except Exception as ddb_err:
                print(f"DynamoDB write failed (non-fatal): {ddb_err}")

            # 하이브리드: Poller Lambda 즉시 비동기 호출
            try:
                lambda_client = boto3.client('lambda', region_name='ap-northeast-2')
                lambda_client.invoke(
                    FunctionName=POLLER_FUNCTION_NAME,
                    InvocationType='Event',
                    Payload=json.dumps({'source': 'immediate-trigger', 'jobId': job_id})
                )
            except Exception as poller_err:
                print(f"Poller invoke failed (non-fatal): {poller_err}")

            # dev-scr-schedules 테이블 업데이트
            if schedule_id:
                try:
                    ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
                    ddb.Table('dev-scr-schedules').update_item(
                        Key={'scheduleId': schedule_id},
                        UpdateExpression='SET lastExecutionTime = :t, lastExecutionJobId = :j, lastExecutionResult = :r',
                        ExpressionAttributeValues={
                            ':t': start_time,
                            ':j': job_id,
                            ':r': 'QUEUED'
                        }
                    )
                except Exception as e:
                    print(f"dev-scr-schedules update failed (non-fatal): {e}")

            print(f"Scheduled scan queued: {job_id}")
            return {'statusCode': 200, 'jobId': job_id, 'status': 'QUEUED'}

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
                    {'key': 'ExecutionType', 'value': 'SCHEDULED'},
                    {'key': 'aws-apn-id', 'value': 'pc:REDACTED_APN_ID'}
                ]
            )

            task_arn = response['tasks'][0]['taskArn']
            task_id = task_arn.split('/')[-1]
            start_time = datetime.utcnow().isoformat() + "Z"

            initial_status = {
                "status": "STARTING",
                "progress": 5,
                "message": "스케줄 스캔: Fargate 컨테이너 시작 중...",
                "timestamp": start_time,
                "startTime": start_time,
                "jobId": job_id,
                "taskId": task_id,
                "taskArn": task_arn,
                "executionMode": "SCHEDULED",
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
                    'username': username,
                    'jobId': job_id,
                    'status': 'STARTING',
                    'progress': 5,
                    'message': '스케줄 스캔: Fargate 컨테이너 시작 중...',
                    'timestamp': start_time,
                    'startTime': start_time,
                    'accountId': account_id,
                    'customerName': customer_name,
                    'framework': framework,
                    'outputFormat': output_format,
                    'executionMode': 'SCHEDULED'
                })
            except Exception as ddb_err:
                print(f"DynamoDB write failed (non-fatal): {ddb_err}")

            if schedule_id:
                try:
                    ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
                    ddb.Table('dev-scr-schedules').update_item(
                        Key={'scheduleId': schedule_id},
                        UpdateExpression='SET lastExecutionTime = :t, lastExecutionJobId = :j, lastExecutionResult = :r',
                        ExpressionAttributeValues={
                            ':t': start_time,
                            ':j': job_id,
                            ':r': 'RUNNING'
                        }
                    )
                except Exception as e:
                    print(f"dev-scr-schedules update failed (non-fatal): {e}")

            print(f"Scheduled scan started: {job_id}, task: {task_id}")
            return {'statusCode': 200, 'jobId': job_id, 'taskId': task_id}

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        raise e
