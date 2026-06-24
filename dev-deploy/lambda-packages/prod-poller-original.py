import json
import boto3
import os
import logging
from datetime import datetime, timezone, timedelta

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# 환경변수 (SSM Parameter Store 또는 Lambda 환경변수로 관리)
MAX_CONCURRENT_TASKS = int(os.environ.get('MAX_CONCURRENT_TASKS', '7'))
CLUSTER_NAME = os.environ.get('CLUSTER_NAME', 'scr-fargate-cluster')
QUEUE_URL = os.environ.get('QUEUE_URL', 'https://sqs.ap-northeast-2.amazonaws.com/REDACTED_ACCOUNT_ID/scr-scan-queue')
TASK_DEFINITION = os.environ.get('TASK_DEFINITION', 'scr-fargate-task')
CONTAINER_NAME = os.environ.get('CONTAINER_NAME', 'scr-container')
S3_BUCKET = os.environ.get('S3_BUCKET', 'scr-results-saltware')
DDB_TABLE = os.environ.get('DDB_TABLE', 'scr-job-metadata')
SUBNETS = os.environ.get('SUBNETS', 'subnet-REDACTED,subnet-REDACTED').split(',')
SECURITY_GROUPS = os.environ.get('SECURITY_GROUPS', 'sg-REDACTED').split(',')
ASSIGN_PUBLIC_IP = os.environ.get('ASSIGN_PUBLIC_IP', 'ENABLED')
# 좀비 Task 타임아웃 (분). 이 시간 초과 시 강제 종료
# 좀비 Task 절대 상한 (분). 정상 스캔 최대 시간을 크게 넘긴 경우 강제 종료
ZOMBIE_TASK_TIMEOUT_MIN = int(os.environ.get('ZOMBIE_TASK_TIMEOUT_MIN', '120'))
# 진행률 정체 판단 시간 (분). status.json이 이 시간 이상 갱신 안되면 좀비
ZOMBIE_STALL_MIN = int(os.environ.get('ZOMBIE_STALL_MIN', '15'))
# Task당 vCPU (동적 쿼터 계산용)
TASK_VCPU = float(os.environ.get('TASK_VCPU', '4'))
# vCPU 쿼터 동적 조회 사용 여부
USE_DYNAMIC_QUOTA = os.environ.get('USE_DYNAMIC_QUOTA', 'false').lower() == 'true'

# Fargate On-Demand vCPU Service Quota 코드
FARGATE_VCPU_QUOTA_CODE = 'L-3032A538'


def get_max_concurrent_tasks():
    """vCPU 쿼터를 동적 조회하여 최대 동시 Task 수 계산. 실패 시 환경변수 기본값."""
    if not USE_DYNAMIC_QUOTA:
        return MAX_CONCURRENT_TASKS
    try:
        sq = boto3.client('service-quotas', region_name='ap-northeast-2')
        resp = sq.get_service_quota(ServiceCode='fargate', QuotaCode=FARGATE_VCPU_QUOTA_CODE)
        vcpu_quota = resp['Quota']['Value']
        calculated = int(vcpu_quota // TASK_VCPU)
        logger.info(f"Dynamic quota: {vcpu_quota} vCPU / {TASK_VCPU} = {calculated} tasks")
        return max(calculated, 1)
    except Exception as e:
        logger.warning(f"Failed to fetch dynamic quota, using default {MAX_CONCURRENT_TASKS}: {e}")
        return MAX_CONCURRENT_TASKS


def cleanup_zombie_tasks(ecs_client, task_details):
    """
    좀비 Task를 강제 종료. 종료한 Task 수 반환.
    판단 기준:
      - Task 경과 시간 > ZOMBIE_TASK_TIMEOUT_MIN (절대 상한, 안전장치)
      - 또는 진행률 정체(STALL): status.json의 timestamp가 ZOMBIE_STALL_MIN 이상 갱신 안됨
    대용량 계정은 정상적으로도 오래 걸리므로, 진행률이 갱신되는 한 종료하지 않음.
    """
    now = datetime.now(timezone.utc)
    s3_client = boto3.client('s3', region_name='ap-northeast-2')
    cleaned = 0
    for task in task_details:
        started_by = task.get('startedBy', '')
        if not started_by.startswith('scr-'):
            continue
        started_at = task.get('startedAt') or task.get('createdAt')
        if not started_at:
            continue
        elapsed_min = (now - started_at).total_seconds() / 60
        job_id = started_by[len('scr-'):]

        is_zombie = False
        reason = ''

        if elapsed_min > ZOMBIE_TASK_TIMEOUT_MIN:
            is_zombie = True
            reason = f'exceeded absolute timeout {ZOMBIE_TASK_TIMEOUT_MIN}min (elapsed {elapsed_min:.1f}min)'
        else:
            try:
                obj = s3_client.get_object(Bucket=S3_BUCKET, Key=f'jobs/{job_id}/status.json')
                status_data = json.loads(obj['Body'].read())
                status = status_data.get('status', '')
                last_ts = status_data.get('timestamp', '')
                if status in ('COMPLETED', 'FAILED', 'Terminated', 'TERMINATED'):
                    continue
                if last_ts:
                    try:
                        last_dt = datetime.fromisoformat(last_ts.replace('Z', '+00:00'))
                    except Exception:
                        last_dt = None
                    if last_dt:
                        stall_min = (now - last_dt).total_seconds() / 60
                        if stall_min > ZOMBIE_STALL_MIN:
                            is_zombie = True
                            reason = f'progress stalled {stall_min:.1f}min (no status update, elapsed {elapsed_min:.1f}min)'
            except Exception as e:
                logger.warning(f"Could not read status for {job_id}: {e}")
                continue

        if is_zombie:
            task_arn = task['taskArn']
            task_id = task_arn.split('/')[-1]
            try:
                ecs_client.stop_task(
                    cluster=CLUSTER_NAME,
                    task=task_arn,
                    reason=f'Zombie cleanup: {reason}'
                )
                logger.warning(f"Stopped zombie task {task_id}: {reason}")
                cleaned += 1
            except Exception as e:
                logger.error(f"Failed to stop zombie task {task_id}: {e}")
    return cleaned


def get_running_task_count(ecs_client):
    """현재 RUNNING + PENDING 상태의 SCR Task 수를 반환. 좀비 Task는 정리 후 제외."""
    task_arns = []
    
    for status in ['RUNNING', 'PENDING']:
        paginator = ecs_client.get_paginator('list_tasks')
        for page in paginator.paginate(
            cluster=CLUSTER_NAME,
            desiredStatus=status
        ):
            task_arns.extend(page.get('taskArns', []))
    
    if not task_arns:
        return 0
    
    # describe_tasks로 startedBy 확인하여 SCR Task만 카운트
    scr_tasks = []
    for i in range(0, len(task_arns), 100):
        batch = task_arns[i:i+100]
        response = ecs_client.describe_tasks(cluster=CLUSTER_NAME, tasks=batch)
        for task in response.get('tasks', []):
            started_by = task.get('startedBy', '')
            if started_by.startswith('scr-'):
                scr_tasks.append(task)
    
    # 좀비 Task 정리
    cleaned = cleanup_zombie_tasks(ecs_client, scr_tasks)
    
    # 정리된 Task를 제외한 실제 활성 수
    return max(len(scr_tasks) - cleaned, 0)


def run_fargate_task(ecs_client, message_body):
    """SQS 메시지를 기반으로 Fargate Task를 실행"""
    job_id = message_body['jobId']
    account_id = message_body['accountId']
    framework = message_body.get('framework', 'kisa_isms_p_2023_korean_aws_custom')
    output_format = message_body.get('outputFormat', 'html json-ocsf')
    role_name = message_body.get('roleName', 'SaltwareCrossAccount')
    external_id = message_body.get('externalId', 'REDACTED_EXTERNAL_ID')
    is_external = message_body.get('isExternal', False)
    total_checks = message_body.get('totalChecks', 500)
    username = message_body.get('username', 'unknown')
    execution_type = message_body.get('executionType', 'FARGATE')

    response = ecs_client.run_task(
        cluster=CLUSTER_NAME,
        taskDefinition=TASK_DEFINITION,
        launchType='FARGATE',
        startedBy=f'scr-{job_id}',
        networkConfiguration={
            'awsvpcConfiguration': {
                'subnets': SUBNETS,
                'securityGroups': SECURITY_GROUPS,
                'assignPublicIp': ASSIGN_PUBLIC_IP
            }
        },
        overrides={
            'containerOverrides': [{
                'name': CONTAINER_NAME,
                'environment': [
                    {'name': 'JOB_ID', 'value': job_id},
                    {'name': 'ACCOUNT_ID', 'value': account_id},
                    {'name': 'IS_EXTERNAL', 'value': str(is_external)},
                    {'name': 'FRAMEWORK', 'value': framework},
                    {'name': 'OUTPUT_FORMAT', 'value': output_format},
                    {'name': 'TOTAL_CHECKS', 'value': str(total_checks)},
                    {'name': 'S3_BUCKET', 'value': S3_BUCKET},
                    {'name': 'ROLE_NAME', 'value': role_name},
                    {'name': 'EXTERNAL_ID', 'value': external_id},
                ]
            }]
        },
        tags=[
            {'key': 'JobId', 'value': job_id},
            {'key': 'AccountId', 'value': account_id},
            {'key': 'Username', 'value': username},
            {'key': 'ExecutionType', 'value': execution_type},
            {'key': 'aws-apn-id', 'value': 'pc:REDACTED_APN_ID'}
        ]
    )

    # run_task 실패 체크 (failures 배열이 있으면 실패)
    if response.get('failures'):
        failure_reason = response['failures'][0].get('reason', 'Unknown')
        raise Exception(f"run_task failed: {failure_reason}")

    task_arn = response['tasks'][0]['taskArn']
    task_id = task_arn.split('/')[-1]
    return task_arn, task_id


def update_status_to_starting(s3_client, ddb, message_body, task_arn, task_id):
    """QUEUED → STARTING 상태 업데이트"""
    job_id = message_body['jobId']
    username = message_body.get('username', 'unknown')
    start_time = datetime.utcnow().isoformat() + "Z"

    status_data = {
        "status": "STARTING",
        "progress": 5,
        "message": "Fargate 컨테이너 시작 중...",
        "timestamp": start_time,
        "startTime": start_time,
        "jobId": job_id,
        "taskId": task_id,
        "taskArn": task_arn,
        "executionMode": message_body.get('executionType', 'FARGATE'),
        "accountId": message_body['accountId'],
        "customerName": message_body.get('customerName', 'N/A'),
        "framework": message_body.get('framework', ''),
        "outputFormat": message_body.get('outputFormat', '')
    }

    # S3 상태 업데이트
    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=f'jobs/{job_id}/status.json',
        Body=json.dumps(status_data),
        ContentType='application/json'
    )

    # DynamoDB 상태 업데이트
    try:
        table = ddb.Table(DDB_TABLE)
        table.update_item(
            Key={'username': username, 'jobId': job_id},
            UpdateExpression='SET #s = :s, progress = :p, message = :m, #ts = :t, taskId = :tid, taskArn = :tarn, startTime = :st',
            ExpressionAttributeNames={'#s': 'status', '#ts': 'timestamp'},
            ExpressionAttributeValues={
                ':s': 'STARTING',
                ':p': 5,
                ':m': 'Fargate 컨테이너 시작 중...',
                ':t': start_time,
                ':tid': task_id,
                ':tarn': task_arn,
                ':st': start_time
            }
        )
    except Exception as e:
        logger.warning(f"DynamoDB update failed (non-fatal): {e}")


def lambda_handler(event, context):
    """
    SQS 큐 기반 Fargate Task Poller
    
    EventBridge 1분 주기 또는 즉시 호출(하이브리드)로 트리거됨.
    현재 실행 중인 Task 수를 확인하고 여유 슬롯만큼 큐에서 메시지를 꺼내 실행.
    """
    ecs_client = boto3.client('ecs', region_name='ap-northeast-2')
    sqs_client = boto3.client('sqs', region_name='ap-northeast-2')
    s3_client = boto3.client('s3', region_name='ap-northeast-2')
    ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')

    # 0. 최대 동시 실행 수 결정 (동적 쿼터 또는 환경변수)
    max_tasks = get_max_concurrent_tasks()

    # 1. 현재 실행 중인 Task 수 확인 (좀비 Task 정리 포함)
    current_count = get_running_task_count(ecs_client)
    logger.info(f"Current running/pending tasks: {current_count}, MAX: {max_tasks}")

    # 2. 가용 슬롯 계산
    available_slots = max_tasks - current_count
    if available_slots <= 0:
        logger.info("No available slots. Skipping.")
        return {
            "statusCode": 200,
            "message": "No available slots",
            "running": current_count,
            "maxTasks": max_tasks
        }

    # 3. SQS에서 가용 슬롯 수만큼 메시지 수신 (최대 10개씩 반복)
    launched = 0
    failed = 0
    remaining_slots = available_slots

    while remaining_slots > 0:
        batch_size = min(remaining_slots, 10)  # SQS 최대 10개
        response = sqs_client.receive_message(
            QueueUrl=QUEUE_URL,
            MaxNumberOfMessages=batch_size,
            VisibilityTimeout=900,
            WaitTimeSeconds=0  # Short polling (즉시 반환)
        )

        messages = response.get('Messages', [])
        if not messages:
            break  # 큐에 메시지 없음

        # 4. 각 메시지에 대해 run_task 실행
        for msg in messages:
            try:
                body = json.loads(msg['Body'])
                job_id = body.get('jobId', 'unknown')

                logger.info(f"Launching task for job: {job_id}")
                task_arn, task_id = run_fargate_task(ecs_client, body)

                # 상태 업데이트: QUEUED → STARTING
                update_status_to_starting(s3_client, ddb, body, task_arn, task_id)

                # 메시지 삭제 (성공)
                sqs_client.delete_message(
                    QueueUrl=QUEUE_URL,
                    ReceiptHandle=msg['ReceiptHandle']
                )
                launched += 1
                remaining_slots -= 1
                logger.info(f"Task launched successfully: {job_id} -> {task_id}")

            except Exception as e:
                failed += 1
                remaining_slots -= 1  # 실패해도 슬롯 소비 방지를 위해 카운트
                logger.error(f"Failed to launch task for message: {e}")
                # 메시지는 삭제하지 않음 → Visibility Timeout 후 재처리

    result = {
        "statusCode": 200,
        "launched": launched,
        "failed": failed,
        "running": current_count,
        "availableSlots": available_slots,
        "maxTasks": max_tasks
    }
    logger.info(f"Poller result: {json.dumps(result)}")
    return result
