import json
import boto3
import logging
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

cognito = boto3.client('cognito-idp')
USER_POOL_ID = 'ap-northeast-2_REDACTED'

def resolve_username(username):
    """표시명(예: nextkong)을 Cognito username(이메일 또는 UUID)으로 변환"""
    if '@' in username:
        return username  # 이미 이메일이면 그대로
    # 이메일이 아니면 list_users로 검색
    try:
        response = cognito.list_users(
            UserPoolId=USER_POOL_ID,
            Filter=f'email ^= "{username}@"',
            Limit=10
        )
        for user in response.get('Users', []):
            attrs = {a['Name']: a['Value'] for a in user.get('Attributes', [])}
            email = attrs.get('email', '')
            if email.split('@')[0] == username:
                return email
    except Exception as e:
        logger.warning(f"resolve_username failed for {username}: {e}")
    return username  # fallback

def lambda_handler(event, context):
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,Authorization',
        'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
    }
    
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({'message': 'OK'})}
    
    try:
        http_method = event.get('httpMethod')
        path = event.get('path', '')
        path_params = event.get('pathParameters') or {}
        
        logger.info(f"Request - Method: {http_method}, Path: {path}, Event: {json.dumps(event)}")
        
        if http_method == 'GET' and path == '/manage-users':
            return list_users(headers)
        elif http_method == 'POST' and path == '/manage-users':
            body = json.loads(event['body'])
            return create_user(body, headers)
        elif http_method == 'PUT' and '/status' in path:
            username = path_params.get('username')
            body = json.loads(event['body'])
            return update_user_status(username, body, headers)
        elif http_method == 'DELETE':
            username = path_params.get('username')
            return delete_user(username, headers)
        elif http_method == 'POST' and '/reset-password' in path:
            username = path_params.get('username')
            return reset_password(username, headers)
        elif http_method == 'POST' and '/set-password' in path:
            username = path_params.get('username')
            body = json.loads(event['body'])
            return set_permanent_password(username, body, headers)
        elif http_method == 'POST' and '/group' in path:
            username = path_params.get('username')
            body = json.loads(event['body'])
            return add_user_to_group(username, body, headers)
        else:
            return {'statusCode': 404, 'headers': headers, 'body': json.dumps({'error': 'Not found'})}
            
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def list_users(headers):
    try:
        response = cognito.list_users(UserPoolId=USER_POOL_ID)
        users = []
        
        for user in response['Users']:
            username = user['Username']
            attributes = {attr['Name']: attr['Value'] for attr in user.get('Attributes', [])}
            
            # 사용자 그룹 조회
            groups_response = cognito.admin_list_groups_for_user(
                UserPoolId=USER_POOL_ID,
                Username=username
            )
            groups = [g['GroupName'] for g in groups_response.get('Groups', [])]
            
            email = attributes.get('email', '')
            display_name = email.split('@')[0] if '@' in email else (email or username)
            users.append({
                'username': display_name,
                'email': email,
                'status': user['UserStatus'],
                'enabled': user['Enabled'],
                'groups': groups,
                'created': user['UserCreateDate'].isoformat(),
                'modified': user.get('UserLastModifiedDate', user['UserCreateDate']).isoformat(),
                'lastLogin': attributes.get('custom:lastLogin', '')
            })
        
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps(users)}
    except Exception as e:
        logger.error(f"List users error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def create_user(body, headers):
    try:
        email = body['email']
        group = body.get('group', 'user')
        
        # 그룹 이름 매핑 (프론트엔드 값 → Cognito 그룹 이름)
        group_mapping = {
            'user': 'user',
            'admin': 'admin'
        }
        cognito_group = group_mapping.get(group, 'user')
        
        # 이메일 로그인 풀: Username을 이메일로 설정
        response = cognito.admin_create_user(
            UserPoolId=USER_POOL_ID,
            Username=email,
            UserAttributes=[
                {'Name': 'email', 'Value': email},
                {'Name': 'email_verified', 'Value': 'true'}
            ],
            DesiredDeliveryMediums=['EMAIL']
        )
        
        # 그룹에 추가
        cognito.admin_add_user_to_group(
            UserPoolId=USER_POOL_ID,
            Username=email,
            GroupName=cognito_group
        )
        
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
            'message': 'User created successfully',
            'username': email
        })}
    except Exception as e:
        logger.error(f"Create user error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def update_user_status(username, body, headers):
    try:
        username = resolve_username(username)
        enabled = body.get('enabled', True)
        
        if enabled:
            cognito.admin_enable_user(UserPoolId=USER_POOL_ID, Username=username)
        else:
            cognito.admin_disable_user(UserPoolId=USER_POOL_ID, Username=username)
        
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
            'message': f"User {username} {'enabled' if enabled else 'disabled'} successfully"
        })}
    except Exception as e:
        logger.error(f"Update user status error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def delete_user(username, headers):
    try:
        username = resolve_username(username)
        cognito.admin_delete_user(UserPoolId=USER_POOL_ID, Username=username)
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
            'message': f"User {username} deleted successfully"
        })}
    except Exception as e:
        logger.error(f"Delete user error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def reset_password(username, headers):
    try:
        username = resolve_username(username)
        # 사용자 상태 확인
        user = cognito.admin_get_user(UserPoolId=USER_POOL_ID, Username=username)
        user_status = user['UserStatus']
        
        if user_status == 'FORCE_CHANGE_PASSWORD':
            # 임시 비밀번호 이메일 재발송
            attrs = {a['Name']: a['Value'] for a in user.get('UserAttributes', [])}
            email = attrs.get('email', username)
            cognito.admin_create_user(
                UserPoolId=USER_POOL_ID,
                Username=email,
                MessageAction='RESEND',
                DesiredDeliveryMediums=['EMAIL']
            )
            return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
                'message': f'임시 비밀번호가 {email}로 재발송되었습니다.'
            })}
        
        cognito.admin_reset_user_password(UserPoolId=USER_POOL_ID, Username=username)
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
            'message': f"Password reset for {username}. Temporary password sent to email."
        })}
    except Exception as e:
        logger.error(f"Reset password error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def add_user_to_group(username, body, headers):
    try:
        username = resolve_username(username)
        group = body.get('group', 'user')
        
        # 그룹 이름 매핑 (프론트엔드 값 → Cognito 그룹 이름)
        group_mapping = {
            'user': 'Users',
            'admin': 'admin'
        }
        cognito_group = group_mapping.get(group, 'Users')
        
        # 기존 그룹에서 제거
        existing_groups = cognito.admin_list_groups_for_user(
            UserPoolId=USER_POOL_ID,
            Username=username
        )
        for g in existing_groups.get('Groups', []):
            cognito.admin_remove_user_from_group(
                UserPoolId=USER_POOL_ID,
                Username=username,
                GroupName=g['GroupName']
            )
        
        # 새 그룹에 추가
        cognito.admin_add_user_to_group(
            UserPoolId=USER_POOL_ID,
            Username=username,
            GroupName=cognito_group
        )
        
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
            'message': f"User {username} added to group {cognito_group}"
        })}
    except Exception as e:
        logger.error(f"Add user to group error: {str(e)}")
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': str(e)})}

def set_permanent_password(username, body, headers):
    try:
        username = resolve_username(username)
        password = body.get('password')
        
        if not password:
            return {'statusCode': 400, 'headers': headers, 'body': json.dumps({
                'error': '비밀번호를 입력해주세요.'
            })}
        
        # 비밀번호 정책 검증 (최소 8자)
        if len(password) < 8:
            return {'statusCode': 400, 'headers': headers, 'body': json.dumps({
                'error': '비밀번호는 최소 8자 이상이어야 합니다.'
            })}
        
        # 영구 비밀번호 설정
        cognito.admin_set_user_password(
            UserPoolId=USER_POOL_ID,
            Username=username,
            Password=password,
            Permanent=True
        )
        
        return {'statusCode': 200, 'headers': headers, 'body': json.dumps({
            'message': f"Password set for {username}. User can now login with the new password."
        })}
    except Exception as e:
        logger.error(f"Set permanent password error: {str(e)}")
        error_message = str(e)
        
        # Cognito 에러 메시지 한글화
        if 'InvalidPasswordException' in error_message:
            error_message = '비밀번호가 정책을 만족하지 않습니다. (최소 8자, 대소문자, 숫자, 특수문자 포함)'
        
        return {'statusCode': 500, 'headers': headers, 'body': json.dumps({'error': error_message})}
