import json
import boto3
import os
import logging
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

QUEUE_URL = os.environ.get('QUEUE_URL', 'https://sqs.ap-northeast-2.amazonaws.com/REDACTED_ACCOUNT_ID/dev-scr-scan-queue')
S3_BUCKET = os.environ.get('S3_BUCKET', 'dev-scr-results-saltware')
DDB_TABLE = os.environ.get('DDB_TABLE', 'dev-scr-job-metadata')
POLLER_FUNCTION_NAME = os.environ.get('POLLER_FUNCTION_NAME', 'dev-scr-queue-poller')
LOW_TD_MARKER = os.environ.get('LOW_TD_MARKER', 'fargate-task-low')

s3 = boto3.client('s3', region_name='ap-northeast-2')
sqs = boto3.client('sqs', region_name='ap-northeast-2')
ddb = boto3.resource('dynamodb', region_name='ap-northeast-2')
lambda_client = boto3.client('lambda', region_name='ap-northeast-2')

SUCCESS = ('COMPLETED',)
TERMINAL_SKIP = ('Terminated', 'TERMINATED')


def _read_status(job_id):
    try:
        obj = s3.get_object(Bucket=S3_BUCKET, Key=f'jobs/{job_id}/status.json')
        return json.loads(obj['Body'].read())
    except Exception as e:
        logger.warning(f"no status.json for {job_id}: {e}")
        return None


def _read_scan_request(job_id):
    try:
        obj = s3.get_object(Bucket=S3_BUCKET, Key=f'jobs/{job_id}/scan_request.json')
        return json.loads(obj['Body'].read())
    except Exception as e:
        logger.warning(f"no scan_request.json for {job_id}: {e}")
        return None


def _username_of(job_id):
    # jobId = {date}-{username}-{accountId}-{suffix}
    parts = job_id.split('-')
    return parts[1] if len(parts) >= 2 else 'unknown'


def _set_status(job_id, status, progress, message, extra=None):
    data = _read_status(job_id) or {}
    data.update({
        'status': status,
        'progress': progress,
        'message': message,
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'jobId': job_id,
    })
    if extra:
        data.update(extra)
    s3.put_object(Bucket=S3_BUCKET, Key=f'jobs/{job_id}/status.json',
                  Body=json.dumps(data), ContentType='application/json')
    try:
        ddb.Table(DDB_TABLE).update_item(
            Key={'username': _username_of(job_id), 'jobId': job_id},
            UpdateExpression='SET #s = :s, progress = :p, message = :m, #ts = :t',
            ExpressionAttributeNames={'#s': 'status', '#ts': 'timestamp'},
            ExpressionAttributeValues={
                ':s': status, ':p': progress, ':m': message,
                ':t': datetime.utcnow().isoformat() + 'Z'
            }
        )
    except Exception as e:
        logger.warning(f"DDB update failed (non-fatal): {e}")


def lambda_handler(event, context):
    detail = event.get('detail', {})
    if detail.get('lastStatus') != 'STOPPED':
        return {'skip': 'not STOPPED'}

    started_by = detail.get('startedBy', '')
    if not started_by.startswith('scr-'):
        return {'skip': 'not an SCR task'}

    job_id = started_by[len('scr-'):]
    td_arn = detail.get('taskDefinitionArn', '')
    tier = 'low' if LOW_TD_MARKER in td_arn else 'high'
    stopped_reason = detail.get('stoppedReason', '') or detail.get('stopCode', '')
    logger.info(f"STOPPED job={job_id} tier={tier} reason={stopped_reason}")

    status_data = _read_status(job_id)
    if status_data is None:
        return {'skip': 'no status'}

    status = status_data.get('status', '')

    # 성공 또는 사용자 중단 → 아무것도 안 함
    if status in SUCCESS:
        return {'skip': 'completed'}
    if status in TERMINAL_SKIP:
        return {'skip': 'terminated by user'}
    # 이미 재투입되어 대기열에 올라간 상태(중복 STOPPED 이벤트) → 무시
    if status == 'QUEUED':
        return {'skip': 'already requeued'}

    # 여기 도달 = COMPLETED 못 찍고 종료된 실패(또는 OOM으로 RUNNING에 멈춤)
    if tier == 'low':
        body = _read_scan_request(job_id)
        if not body:
            # 원본 요청 유실 → status_data로 최소 복원 시도
            body = {
                'jobId': job_id,
                'accountId': status_data.get('accountId', ''),
                'customerName': status_data.get('customerName', 'N/A'),
                'framework': status_data.get('framework', 'kisa_isms_p_2023_korean_aws_custom'),
                'outputFormat': status_data.get('outputFormat', 'html json-ocsf'),
                'roleName': 'SaltwareCrossAccount',
                'externalId': 'REDACTED_EXTERNAL_ID',
                'isExternal': True,
                'username': _username_of(job_id),
            }
        body['tier'] = 'high'
        body['retryOf'] = 'low'
        body['enqueuedAt'] = datetime.utcnow().isoformat() + 'Z'

        sqs.send_message(
            QueueUrl=QUEUE_URL,
            MessageBody=json.dumps(body),
            MessageAttributes={'priority': {'DataType': 'String', 'StringValue': 'RETRY'}}
        )
        _set_status(job_id, 'QUEUED', 3,
                    '저사양(2vCPU) 점검이 완료되지 못해 고사양(4vCPU)으로 재시도 중입니다.',
                    extra={'tier': 'high', 'retried': True})
        try:
            lambda_client.invoke(FunctionName=POLLER_FUNCTION_NAME,
                                 InvocationType='Event',
                                 Payload=json.dumps({'source': 'retry-dispatcher', 'jobId': job_id}))
        except Exception as e:
            logger.warning(f"poller invoke failed (non-fatal): {e}")
        logger.info(f"Requeued {job_id} at high tier")
        return {'action': 'requeued-high', 'jobId': job_id}

    # 고사양에서도 실패 → 최종 FAILED 확정
    if status != 'FAILED':
        _set_status(job_id, 'FAILED', 0,
                    f'고사양(4vCPU) 재시도에도 점검이 실패했습니다. ({stopped_reason})')
    return {'action': 'final-failed', 'jobId': job_id}
