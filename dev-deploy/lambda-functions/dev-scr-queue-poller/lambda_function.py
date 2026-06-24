import json
import boto3
import os
import logging
from datetime import datetime, timezone, timedelta

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# ===== 기본/공통 설정 =====
CLUSTER_NAME = os.environ.get('CLUSTER_NAME', 'dev-scr-fargate-cluster')
QUEUE_URL = os.environ.get('QUEUE_URL', 'https://sqs.ap-northeast-2.amazonaws.com/REDACTED_ACCOUNT_ID/dev-scr-scan-queue')
CONTAINER_NAME = os.environ.get('CONTAINER_NAME', 'dev-scr-container')
S3_BUCKET = os.environ.get('S3_BUCKET', 'dev-scr-results-saltware')
DDB_TABLE = os.environ.get('DDB_TABLE', 'dev-scr-job-metadata')
SUBNETS = os.environ.get('SUBNETS', 'subnet-REDACTED,subnet-REDACTED').split(',')
SECURITY_GROUPS = os.environ.get('SECURITY_GROUPS', 'sg-REDACTED').split(',')
ASSIGN_PUBLIC_IP = os.environ.get('ASSIGN_PUBLIC_IP', 'ENABLED')

# ===== 좀비 Task 정리 =====
ZOMBIE_TASK_TIMEOUT_MIN = int(os.environ.get('ZOMBIE_TASK_TIMEOUT_MIN', '120'))
ZOMBIE_STALL_MIN = int(os.environ.get('ZOMBIE_STALL_MIN', '15'))

# ===== 2단계(tier) Task 사양 =====
# ENABLE_TIERED=true이면 저사양(2vCPU) 우선 실행, 실패 시 재시도 디스패처가 고사양(4vCPU)으로 재투입.
# false이면 기존 동작(단일 Task 정의 + Task 개수 기반 캡).
ENABLE_TIERED = os.environ.get('ENABLE_TIERED', 'true').lower() == 'true'
TASK_DEFINITION_LOW = os.environ.get('TASK_DEFINITION_LOW', 'dev-scr-fargate-task-low')
TASK_DEFINITION_HIGH = os.environ.get('TASK_DEFINITION_HIGH', 'dev-scr-fargate-task')
TASK_VCPU_LOW = float(os.environ.get('TASK_VCPU_LOW', '2'))
TASK_VCPU_HIGH = float(os.environ.get('TASK_VCPU_HIGH', '4'))

# vCPU 예산 (동시 실행 상한). 운영 Fargate On-Demand vCPU 쿼터=30 기준.
MAX_VCPU = float(os.environ.get('MAX_VCPU', '30'))

# ===== 비-tier(레거시) 설정 =====
MAX_CONCURRENT_TASKS = int(os.environ.get('MAX_CONCURRENT_TASKS', '7'))
TASK_DEFINITION = os.environ.get('TASK_DEFINITION', TASK_DEFINITION_HIGH)
TASK_VCPU = float(os.environ.get('TASK_VCPU', '4'))


def _td_vcpu(tier):
    return TASK_VCPU_HIGH if tier == 'high' else TASK_VCPU_LOW


def _td_name(tier):
    return TASK_DEFINITION_HIGH if tier == 'high' else TASK_DEFINITION_LOW


def cleanup_zombie_tasks(ecs_client, task_details):
    """좀비 Task를 강제 종료. 종료한 task_arn 집합 반환."""
    now = datetime.now(timezone.utc)
    s3_client = boto3.client('s3', region_name='ap-northeast-2')
    cleaned = set()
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
                    if last_dt is not None:
                        stall_min = (now - last_dt).total_seconds() / 60
                        if stall_min > ZOMBIE_STALL_MIN:
                            is_zombie = True
                            reason = f'progress stalled {stall_min:.1f}min (elapsed {elapsed_min:.1f}min)'
            except Exception as e:
                logger.warning(f"Could not read status for {job_id}: {e}")
                continue

        if is_zombie:
            task_arn = task['taskArn']
            task_id = task_arn.split('/')[-1]
            try:
                ecs_client.stop_task(cluster=CLUSTER_NAME, task=task_arn, reason=f'Zombie cleanup: {reason}')
                logger.warning(f"Stopped zombie task {task_id}: {reason}")
                cleaned.add(task_arn)
            except Exception as e:
                logger.error(f"Failed to stop zombie task {task_id}: {e}")
    return cleaned


def get_active_scr_tasks(ecs_client):
    """RUNNING + PENDING 상태의 SCR Task 목록 반환 (좀비 정리 후, 정리된 것 제외)."""
    task_arns = []
    for status in ['RUNNING', 'PENDING']:
        paginator = ecs_client.get_paginator('list_tasks')
        for page in paginator.paginate(cluster=CLUSTER_NAME, desiredStatus=status):
            task_arns.extend(page.get('taskArns', []))
    if not task_arns:
        return []
    scr_tasks = []
    for i in range(0, len(task_arns), 100):
        batch = task_arns[i:i + 100]
        response = ecs_client.describe_tasks(cluster=CLUSTER_NAME, tasks=batch)
        for task in response.get('tasks', []):
            if task.get('startedBy', '').startswith('scr-'):
                scr_tasks.append(task)
    cleaned = cleanup_zombie_tasks(ecs_client, scr_tasks)
    return [t for t in scr_tasks if t['taskArn'] not in cleaned]


def used_vcpu_of(tasks):
    """활성 Task들이 소비 중인 vCPU 합계."""
    total = 0.0
    for t in tasks:
        cpu_units = t.get('cpu')  # 문자열 CPU 단위 (예: '2048')
        try:
            total += float(cpu_units) / 1024.0
        except (TypeError, ValueError):
            total += TASK_VCPU_HIGH  # 알 수 없으면 보수적으로 4 가정
    return total


def run_fargate_task(ecs_client, message_body, task_definition):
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
        taskDefinition=task_definition,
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
                    {'name': 'DDB_TABLE', 'value': DDB_TABLE},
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
            {'key': 'ExecutionType', 'value': execution_type},
            {'key': 'aws-apn-id', 'value': 'pc:REDACTED_APN_ID'}
        ]
    )
    if response.get('failures'):
        failure_reason = response['failures'][0].get('reason', 'Unknown')
        raise Exception(f"run_task failed: {failure_reason}")
    task_arn = response['tasks'][0]['taskArn']
    return task_arn, task_arn.split('/')[-1]


def persist_scan_request(s3_client, message_body, tier):
    """재시도 디스패처가 고사양 재투입 시 사용할 원본 요청을 S3에 보관."""
    try:
        body = dict(message_body)
        body['tier'] = tier
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=f"jobs/{message_body['jobId']}/scan_request.json",
            Body=json.dumps(body),
            ContentType='application/json'
        )
    except Exception as e:
        logger.warning(f"persist scan_request failed (non-fatal): {e}")


def update_status_to_starting(s3_client, ddb, message_body, task_arn, task_id, tier):
    job_id = message_body['jobId']
    username = message_body.get('username', 'unknown')
    start_time = datetime.utcnow().isoformat() + "Z"
    vcpu = _td_vcpu(tier)
    spec_label = f"{int(vcpu)}vCPU"
    msg = f"Fargate 컨테이너 시작 중... ({spec_label})"

    status_data = {
        "status": "STARTING",
        "progress": 5,
        "message": msg,
        "timestamp": start_time,
        "startTime": start_time,
        "jobId": job_id,
        "taskId": task_id,
        "taskArn": task_arn,
        "tier": tier,
        "executionMode": message_body.get('executionType', 'FARGATE'),
        "accountId": message_body['accountId'],
        "customerName": message_body.get('customerName', 'N/A'),
        "framework": message_body.get('framework', ''),
        "outputFormat": message_body.get('outputFormat', '')
    }
    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=f'jobs/{job_id}/status.json',
        Body=json.dumps(status_data),
        ContentType='application/json'
    )
    try:
        table = ddb.Table(DDB_TABLE)
        table.update_item(
            Key={'username': username, 'jobId': job_id},
            UpdateExpression='SET #s = :s, progress = :p, message = :m, #ts = :t, taskId = :tid, taskArn = :tarn, startTime = :st, tier = :tier',
            ExpressionAttributeNames={'#s': 'status', '#ts': 'timestamp'},
            ExpressionAttributeValues={
                ':s': 'STARTING', ':p': 5, ':m': msg, ':t': start_time,
                ':tid': task_id, ':tarn': task_arn, ':st': start_time, ':tier': tier
            }
        )
    except Exception as e:
        logger.warning(f"DynamoDB update failed (non-fatal): {e}")


def lambda_handler(event, context):
    ecs_client = boto3.client('ecs', region_name='ap-northeast-2')
    sqs_client = boto3.client('sqs', region_name='ap-northeast-2')
    s3_client = boto3.client('s3', region_name='ap-northeast-2')
    ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')

    active_tasks = get_active_scr_tasks(ecs_client)

    if not ENABLE_TIERED:
        # ===== 레거시: Task 개수 기반 캡 =====
        current_count = len(active_tasks)
        available = MAX_CONCURRENT_TASKS - current_count
        logger.info(f"[legacy] running={current_count} max={MAX_CONCURRENT_TASKS} available={available}")
        if available <= 0:
            return {"statusCode": 200, "message": "No available slots", "running": current_count}
        launched, failed = _drain(sqs_client, ecs_client, s3_client, ddb,
                                  budget=available, budget_mode='count')
        return {"statusCode": 200, "launched": launched, "failed": failed,
                "running": current_count, "maxTasks": MAX_CONCURRENT_TASKS}

    # ===== tier 모드: vCPU 예산 기반 =====
    used = used_vcpu_of(active_tasks)
    available_vcpu = MAX_VCPU - used
    logger.info(f"[tiered] tasks={len(active_tasks)} usedVcpu={used} maxVcpu={MAX_VCPU} availVcpu={available_vcpu}")
    if available_vcpu < TASK_VCPU_LOW:
        return {"statusCode": 200, "message": "No vCPU budget", "usedVcpu": used, "maxVcpu": MAX_VCPU}

    launched, failed = _drain(sqs_client, ecs_client, s3_client, ddb,
                              budget=available_vcpu, budget_mode='vcpu')
    return {"statusCode": 200, "launched": launched, "failed": failed,
            "usedVcpu": used, "maxVcpu": MAX_VCPU}


def _drain(sqs_client, ecs_client, s3_client, ddb, budget, budget_mode):
    """budget_mode='vcpu'면 vCPU 예산, 'count'면 Task 개수 예산으로 큐를 비운다."""
    launched = 0
    failed = 0
    remaining = budget

    def can_fit(req_vcpu):
        return remaining >= (req_vcpu if budget_mode == 'vcpu' else 1)

    while True:
        if budget_mode == 'vcpu':
            if remaining < TASK_VCPU_LOW:
                break
            recv_n = min(10, max(1, int(remaining // TASK_VCPU_LOW)))
        else:
            if remaining <= 0:
                break
            recv_n = min(10, int(remaining))

        resp = sqs_client.receive_message(
            QueueUrl=QUEUE_URL,
            MaxNumberOfMessages=recv_n,
            VisibilityTimeout=900,
            WaitTimeSeconds=0,
            MessageAttributeNames=['All']
        )
        messages = resp.get('Messages', [])
        if not messages:
            break

        progress_made = False
        for msg in messages:
            try:
                body = json.loads(msg['Body'])
            except Exception as e:
                logger.error(f"Bad message, deleting: {e}")
                sqs_client.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg['ReceiptHandle'])
                continue

            tier = body.get('tier', 'low') if ENABLE_TIERED else 'high'
            req_vcpu = _td_vcpu(tier)

            if not can_fit(req_vcpu):
                # 이번 사이클에 안 맞으면 짧게 되돌려 다음 폴링에서 재시도 (tight loop 방지)
                try:
                    sqs_client.change_message_visibility(
                        QueueUrl=QUEUE_URL, ReceiptHandle=msg['ReceiptHandle'], VisibilityTimeout=20)
                except Exception:
                    pass
                continue

            job_id = body.get('jobId', 'unknown')
            task_def = _td_name(tier)
            try:
                logger.info(f"Launching {job_id} tier={tier} td={task_def}")
                task_arn, task_id = run_fargate_task(ecs_client, body, task_def)
                persist_scan_request(s3_client, body, tier)
                update_status_to_starting(s3_client, ddb, body, task_arn, task_id, tier)
                sqs_client.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg['ReceiptHandle'])
                launched += 1
                progress_made = True
                remaining -= (req_vcpu if budget_mode == 'vcpu' else 1)
                logger.info(f"Launched {job_id} -> {task_id} (tier={tier})")
            except Exception as e:
                failed += 1
                logger.error(f"Failed to launch {job_id}: {e}")
                # 삭제하지 않음 → Visibility Timeout 후 재처리

        if not progress_made:
            break

    return launched, failed
