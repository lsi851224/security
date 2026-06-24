import json
import boto3
import uuid
from datetime import datetime

scheduler = boto3.client('scheduler')
dynamodb = boto3.resource('dynamodb')
lambda_client = boto3.client('lambda')
table = dynamodb.Table('dev-scr-schedules')

SCHEDULER_ROLE_ARN = 'arn:aws:iam::REDACTED_ACCOUNT_ID:role/scr-eventbridge-scheduler-role'
TARGET_LAMBDA_ARN = 'arn:aws:lambda:ap-northeast-2:REDACTED_ACCOUNT_ID:function:dev-scr-scheduled-scan'

HEADERS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization',
    'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
}

def lambda_handler(event, context):
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': HEADERS, 'body': json.dumps({'message': 'OK'})}

    try:
        method = event.get('httpMethod')
        path = event.get('path', '')
        path_params = event.get('pathParameters') or {}

        if method == 'GET' and path == '/schedules':
            return list_schedules()
        elif method == 'POST' and path == '/schedules':
            body = json.loads(event['body'])
            username = _get_username(event)
            return create_schedule(body, username)
        elif method == 'PUT':
            schedule_id = path_params.get('scheduleId')
            body = json.loads(event['body'])
            return update_schedule(schedule_id, body)
        elif method == 'DELETE':
            schedule_id = path_params.get('scheduleId')
            return delete_schedule(schedule_id)
        elif method == 'POST' and '/run' in path:
            schedule_id = path_params.get('scheduleId')
            return run_now(schedule_id)
        else:
            return _resp(404, {'error': 'Not found'})
    except Exception as e:
        print(f"Error: {e}")
        return _resp(500, {'error': str(e)})

def list_schedules():
    result = table.scan()
    items = result.get('Items', [])
    return _resp(200, items)

def create_schedule(body, username):
    schedule_id = f"sch-{str(uuid.uuid4())[:8]}"
    now = datetime.utcnow().isoformat() + 'Z'

    account_id = body['accountId']
    customer_name = body.get('customerName', '')
    cron_expression = body['cronExpression']
    cron_display = body.get('cronDisplayText', '')
    role_name = body.get('roleName', 'SaltwareCrossAccount')
    external_id = body.get('externalId', 'REDACTED_EXTERNAL_ID')
    is_external = body.get('isExternal', False)
    framework = 'kisa_isms_p_2023_korean_aws_custom'

    item = {
        'scheduleId': schedule_id,
        'accountId': account_id,
        'customerName': customer_name,
        'framework': framework,
        'cronExpression': cron_expression,
        'cronDisplayText': cron_display,
        'enabled': True,
        'roleName': role_name,
        'externalId': external_id,
        'isExternal': is_external,
        'createdBy': username,
        'createdAt': now,
        'updatedAt': now,
        'eventBridgeScheduleName': f'scr-schedule-{schedule_id}'
    }
    table.put_item(Item=item)

    scheduler.create_schedule(
        Name=f'scr-schedule-{schedule_id}',
        ScheduleExpression=cron_expression,
        ScheduleExpressionTimezone='Asia/Seoul',
        FlexibleTimeWindow={'Mode': 'OFF'},
        Target={
            'Arn': TARGET_LAMBDA_ARN,
            'RoleArn': SCHEDULER_ROLE_ARN,
            'Input': json.dumps({
                'scheduleId': schedule_id,
                'accountId': account_id,
                'customerName': customer_name,
                'framework': framework,
                'roleName': role_name,
                'externalId': external_id,
                'isExternal': is_external
            })
        },
        State='ENABLED'
    )

    return _resp(200, {'message': 'Schedule created', 'scheduleId': schedule_id})

def update_schedule(schedule_id, body):
    now = datetime.utcnow().isoformat() + 'Z'
    update_expr = 'SET updatedAt = :now'
    expr_values = {':now': now}

    for key in ['accountId', 'customerName', 'cronExpression', 'cronDisplayText', 'roleName', 'externalId', 'isExternal']:
        if key in body:
            update_expr += f', {key} = :{key}'
            expr_values[f':{key}'] = body[key]

    if 'enabled' in body:
        update_expr += ', enabled = :enabled'
        expr_values[':enabled'] = body['enabled']

    table.update_item(
        Key={'scheduleId': schedule_id},
        UpdateExpression=update_expr,
        ExpressionAttributeValues=expr_values
    )

    # EventBridge Scheduler 업데이트
    item = table.get_item(Key={'scheduleId': schedule_id})['Item']
    eb_name = f'scr-schedule-{schedule_id}'
    state = 'ENABLED' if item.get('enabled', True) else 'DISABLED'

    scheduler.update_schedule(
        Name=eb_name,
        ScheduleExpression=item['cronExpression'],
        ScheduleExpressionTimezone='Asia/Seoul',
        FlexibleTimeWindow={'Mode': 'OFF'},
        Target={
            'Arn': TARGET_LAMBDA_ARN,
            'RoleArn': SCHEDULER_ROLE_ARN,
            'Input': json.dumps({
                'scheduleId': schedule_id,
                'accountId': item['accountId'],
                'customerName': item.get('customerName', ''),
                'framework': item.get('framework', 'kisa_isms_p_2023_korean_aws_custom'),
                'roleName': item.get('roleName', 'SaltwareCrossAccount'),
                'externalId': item.get('externalId', 'REDACTED_EXTERNAL_ID'),
                'isExternal': item.get('isExternal', False)
            })
        },
        State=state
    )

    return _resp(200, {'message': 'Schedule updated'})

def delete_schedule(schedule_id):
    eb_name = f'scr-schedule-{schedule_id}'
    try:
        scheduler.delete_schedule(Name=eb_name)
    except Exception as e:
        print(f"EventBridge delete failed (may not exist): {e}")

    table.delete_item(Key={'scheduleId': schedule_id})
    return _resp(200, {'message': 'Schedule deleted'})

def run_now(schedule_id):
    item = table.get_item(Key={'scheduleId': schedule_id}).get('Item')
    if not item:
        return _resp(404, {'error': 'Schedule not found'})

    payload = {
        'scheduleId': schedule_id,
        'accountId': item['accountId'],
        'customerName': item.get('customerName', ''),
        'framework': item.get('framework', 'kisa_isms_p_2023_korean_aws_custom'),
        'roleName': item.get('roleName', 'SaltwareCrossAccount'),
        'externalId': item.get('externalId', 'REDACTED_EXTERNAL_ID'),
        'isExternal': item.get('isExternal', False)
    }

    response = lambda_client.invoke(
        FunctionName='dev-scr-scheduled-scan',
        InvocationType='Event',
        Payload=json.dumps(payload)
    )

    return _resp(200, {'message': 'Scan triggered', 'scheduleId': schedule_id})

def _get_username(event):
    try:
        claims = event['requestContext']['authorizer']['claims']
        return claims.get('cognito:username', 'unknown')
        if '@' in username:
            username = username.split('@')[0]
    except:
        return 'unknown'

def _resp(code, body):
    return {'statusCode': code, 'headers': HEADERS, 'body': json.dumps(body, default=str)}
