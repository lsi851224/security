"""
SCR Post Authentication Trigger
- Cognito 로그인 성공 시 custom:lastLogin 속성에 현재 시간을 기록
- Cognito User Pool의 Post Authentication 트리거로 연결
"""
import boto3
from datetime import datetime, timezone

cognito = boto3.client('cognito-idp')

def lambda_handler(event, context):
    try:
        cognito.admin_update_user_attributes(
            UserPoolId=event['userPoolId'],
            Username=event['userName'],
            UserAttributes=[{
                'Name': 'custom:lastLogin',
                'Value': datetime.now(timezone.utc).isoformat()
            }]
        )
    except Exception as e:
        print(f"Failed to update lastLogin for {event.get('userName')}: {e}")
    
    return event
