import json
import boto3
import logging
import base64
from botocore.exceptions import ClientError

# 로깅 설정
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def extract_user_from_token(event):
    """
    JWT 토큰에서 사용자 정보 추출
    Returns: (username, groups)
    """
    try:
        # Authorization 헤더 추출 (대소문자 구분 없이)
        headers = event.get('headers', {})
        auth_header = headers.get('Authorization') or headers.get('authorization', '')
        
        if not auth_header:
            logger.error("No Authorization header found")
            return None, []
        
        if not auth_header.startswith('Bearer '):
            logger.error(f"Invalid Authorization header format: {auth_header[:20]}...")
            return None, []
        
        token = auth_header.replace('Bearer ', '').strip()
        
        # JWT 토큰 검증 (3개 부분으로 구성)
        token_parts = token.split('.')
        if len(token_parts) != 3:
            logger.error(f"Invalid JWT token format: {len(token_parts)} parts")
            return None, []
        
        # JWT payload is the second part (header.payload.signature)
        payload_encoded = token_parts[1]
        
        # Add padding if needed
        padding = 4 - len(payload_encoded) % 4
        if padding != 4:
            payload_encoded += '=' * padding
        
        payload = json.loads(base64.b64decode(payload_encoded))
        username = payload.get('cognito:username', '')
        if '@' in username:
            username = username.split('@')[0]
        groups = payload.get('cognito:groups', [])
        
        # 그룹 타입 정규화
        if isinstance(groups, str):
            groups = [groups] if groups else []
        elif not isinstance(groups, list):
            groups = []
        
        logger.info(f"Extracted user: {username}, groups: {groups}")
        return username, groups
    except Exception as e:
        logger.error(f"Failed to extract user from token: {e}")
        return None, []

def get_all_jobs(s3_client, headers):
    """
    모든 점검 작업 목록 반환
    """
    try:
        # jobs/ 디렉토리의 모든 폴더 조회
        list_response = s3_client.list_objects_v2(
            Bucket='dev-scr-results-saltware',  # 올바른 버킷 이름
            Prefix='jobs/',
            Delimiter='/'
        )
        
        jobs = []
        
        if 'CommonPrefixes' in list_response:
            for prefix in list_response['CommonPrefixes']:
                job_folder = prefix['Prefix']  # jobs/job-id/
                job_id = job_folder.split('/')[-2]  # job-id 추출
                
                try:
                    # 각 job의 status.json 파일 조회
                    status_response = s3_client.get_object(
                        Bucket='dev-scr-results-saltware',  # 올바른 버킷 이름
                        Key=f'{job_folder}status.json'
                    )
                    
                    status_data = json.loads(status_response['Body'].read().decode('utf-8'))
                    
                    # Job ID에서 사용자명, 계정ID 추출 (YYYYMMDD-username-accountId-uuid 형식)
                    username = 'unknown'
                    account_id = 'unknown'
                    try:
                        parts = job_id.split('-')
                        if len(parts) >= 3:
                            username = parts[1]  # username 부분
                            account_id = parts[2]  # accountId 부분
                    except:
                        pass
                    
                    # 결과 파일 목록 조회 (완료된 작업만)
                    result_files = []
                    if status_data.get('status') == 'COMPLETED':
                        try:
                            files_response = s3_client.list_objects_v2(
                                Bucket='dev-scr-results-saltware',
                                Prefix=job_folder
                            )
                            
                            if 'Contents' in files_response:
                                for obj in files_response['Contents']:
                                    file_key = obj['Key']
                                    file_name = file_key.split('/')[-1]
                                    
                                    # report-*.html 파일만 포함
                                    if (file_name.startswith('scr-report-') and file_name.endswith('.html')) or (file_name.startswith('scr-details-') and file_name.endswith('.zip')):
                                        presigned_url = s3_client.generate_presigned_url(
                                            'get_object',
                                            Params={
                                                'Bucket': 'dev-scr-results-saltware',
                                                'Key': file_key,
                                                'ResponseContentDisposition': f'attachment; filename="{file_name}"'
                                            },
                                            ExpiresIn=86400  # 24시간
                                        )
                                        
                                        result_files.append({
                                            'fileName': file_name,
                                            'url': presigned_url,
                                            'size': obj['Size']
                                        })
                        except Exception as e:
                            logger.warning(f"Failed to get result files for {job_id}: {e}")
                    
                    jobs.append({
                        'jobId': job_id,
                        'accountId': status_data.get('accountId') or account_id,
                        'framework': status_data.get('framework', 'KISA'),
                        'status': status_data.get('status'),
                        'progress': status_data.get('progress', 0),
                        'currentStep': status_data.get('currentStep') or status_data.get('message'),
                        'lastUpdate': status_data.get('lastUpdate') or status_data.get('timestamp'),
                        'startTime': status_data.get('startTime') or status_data.get('timestamp'),
                        'errorMessage': status_data.get('errorMessage'),
                        'username': username,
                        'resultFiles': result_files
                    })
                    
                except ClientError as e:
                    if e.response['Error']['Code'] != 'NoSuchKey':
                        logger.warning(f"Failed to get status for job {job_id}: {e}")
                    continue
        
        # 최신 순으로 정렬 (lastUpdate 기준, None 값 처리)
        jobs.sort(key=lambda x: x.get('lastUpdate') or '', reverse=True)
        
        logger.info(f"Found {len(jobs)} jobs")
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'jobs': jobs,
                'totalJobs': len(jobs)
            })
        }
        
    except Exception as e:
        logger.error(f"Failed to get all jobs: {str(e)}")
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({
                'error': 'Failed to get jobs list',
                'details': str(e)
            })
        }

def lambda_handler(event, context):
    """
    결과 조회 Lambda 함수
    완료된 Job의 결과 파일 Pre-signed URL 목록 반환
    """
    
    try:
        # CORS 헤더
        headers = {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization',
            'Access-Control-Allow-Methods': 'GET,OPTIONS'
        }
        
        # OPTIONS 요청 처리 (CORS preflight)
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({'message': 'OK'})
            }
        
        # JWT 토큰에서 사용자 정보 추출
        username, user_groups = extract_user_from_token(event)
        
        if not username:
            logger.error("Failed to extract user from token")
            return {
                'statusCode': 401,
                'headers': headers,
                'body': json.dumps({
                    'error': 'Unauthorized',
                    'message': '인증 토큰이 유효하지 않습니다.'
                })
            }
        
        logger.info(f"Request from user: {username}, groups: {user_groups}")
        
        # Job ID 추출
        path_parameters = event.get('pathParameters', {})
        job_id = path_parameters.get('jobId') if path_parameters else None
        
        # Job ID가 없으면 전체 점검 목록 반환 (관리자 권한 필요)
        if not job_id:
            # 관리자 권한 확인
            if 'admin' not in user_groups:
                logger.warning(f"User {username} attempted to access all jobs without admin permission")
                return {
                    'statusCode': 403,
                    'headers': headers,
                    'body': json.dumps({
                        'error': 'Forbidden',
                        'message': '전체 작업 조회는 관리자만 가능합니다.',
                        'statusCode': 403
                    })
                }
            
            logger.info(f"Admin user {username} accessing all jobs")
            s3_client = boto3.client('s3', region_name='ap-northeast-2')
            return get_all_jobs(s3_client, headers)
        
        logger.info(f"Getting results for job: {job_id}")
        
        # S3 클라이언트 생성
        s3_client = boto3.client('s3', region_name='ap-northeast-2')
        
        try:
            # 먼저 상태 파일 확인 (jobs/ → reports/ fallback)
            status_data = None
            try:
                status_response = s3_client.get_object(
                    Bucket='dev-scr-results-saltware',
                    Key=f'jobs/{job_id}/status.json'
                )
                status_data = json.loads(status_response['Body'].read().decode('utf-8'))
            except ClientError as e:
                if e.response['Error']['Code'] == 'NoSuchKey':
                    # jobs/ 삭제됨 → reports/{accountId}/{jobId}/status.json에서 조회
                    account_id = ''
                    for p in job_id.split('-'):
                        if len(p) == 12 and p.isdigit():
                            account_id = p
                            break
                    if account_id:
                        try:
                            status_response = s3_client.get_object(
                                Bucket='dev-scr-results-saltware',
                                Key=f'reports/{account_id}/{job_id}/status.json'
                            )
                            status_data = json.loads(status_response['Body'].read().decode('utf-8'))
                        except ClientError:
                            pass
                else:
                    raise
            
            if not status_data:
                return {
                    'statusCode': 404,
                    'headers': headers,
                    'body': json.dumps({'error': f'Job {job_id} not found'})
                }
            
            # 완료되지 않은 작업인 경우
            if status_data.get('status') != 'COMPLETED':
                return {
                    'statusCode': 400,
                    'headers': headers,
                    'body': json.dumps({
                        'error': 'Job not completed',
                        'status': status_data.get('status', 'UNKNOWN')
                    })
                }
            
            # Job 디렉토리의 모든 파일 목록 조회
            list_response = s3_client.list_objects_v2(
                Bucket='dev-scr-results-saltware',
                Prefix=f'jobs/{job_id}/'
            )
            
            result_files = []
            
            # jobs/에 없으면 reports/에서 조회 (수명주기 삭제 후 fallback)
            if 'Contents' not in list_response or len(list_response.get('Contents', [])) <= 1:
                # jobId에서 accountId 추출 (YYYYMMDD-username-accountId-random)
                account_id = ''
                for p in job_id.split('-'):
                    if len(p) == 12 and p.isdigit():
                        account_id = p
                        break
                
                if account_id:
                    list_response = s3_client.list_objects_v2(
                        Bucket='dev-scr-results-saltware',
                        Prefix=f'reports/{account_id}/{job_id}/'
                    )
                
                # 여전히 없으면 기존 경로도 시도 (하위 호환)
                if 'Contents' not in list_response or len(list_response.get('Contents', [])) <= 1:
                    list_response = s3_client.list_objects_v2(
                        Bucket='dev-scr-results-saltware',
                        Prefix=f'reports/{job_id}/'
                    )
            
            if 'Contents' in list_response:
                for obj in list_response['Contents']:
                    file_key = obj['Key']
                    file_name = file_key.split('/')[-1]
                    
                    # status.json 파일은 제외
                    if file_name == 'status.json':
                        continue
                    
                    # Pre-signed URL 생성 (24시간 유효)
                    presigned_url = s3_client.generate_presigned_url(
                        'get_object',
                        Params={'Bucket': 'dev-scr-results-saltware', 'Key': file_key, 'ResponseContentDisposition': f'attachment; filename="{file_name}"'},
                        ExpiresIn=86400  # 24시간
                    )
                    
                    # 파일 정보 추가
                    result_files.append({
                        'fileName': file_name,
                        'fileKey': file_key,
                        'downloadUrl': presigned_url,
                        'size': obj['Size'],
                        'lastModified': obj['LastModified'].isoformat()
                    })
            
            logger.info(f"Found {len(result_files)} result files for job {job_id}")
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({
                    'jobId': job_id,
                    'status': status_data.get('status'),
                    'completedAt': status_data.get('lastUpdate'),
                    'resultFiles': result_files,
                    'totalFiles': len(result_files)
                })
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                return {
                    'statusCode': 404,
                    'headers': headers,
                    'body': json.dumps({'error': f'Job {job_id} not found'})
                }
            else:
                raise
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        logger.error(f"AWS Client Error: {error_code} - {error_message}")
        
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({
                'error': 'Failed to get results',
                'details': f"{error_code}: {error_message}"
            })
        }
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({
                'error': 'Internal server error',
                'details': str(e)
            })
        }
