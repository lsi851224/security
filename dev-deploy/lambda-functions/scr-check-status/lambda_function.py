import json
import boto3
import logging
from datetime import datetime
from botocore.exceptions import ClientError

# 로깅 설정
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    """
    점검 상태 조회 Lambda 함수
    S3에서 상태 파일을 읽어서 현재 진행 상황 반환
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
        
        # Job ID 추출
        path_parameters = event.get('pathParameters', {})
        job_id = path_parameters.get('jobId')
        
        if not job_id:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'error': 'Missing jobId parameter'})
            }
        
        logger.info(f"Checking status for job: {job_id}")
        
        # S3 클라이언트 생성
        s3_client = boto3.client('s3', region_name='ap-northeast-2')
        
        try:
            # S3에서 상태 파일 읽기
            response = s3_client.get_object(
                Bucket='dev-scr-results-saltware',
                Key=f'jobs/{job_id}/status.json'
            )
            
            status_data = json.loads(response['Body'].read().decode('utf-8'))
            
            logger.info(f"Status found for job: {job_id}")
            
            # COMPLETED 상태가 아니고 진행률이 100 미만이면 상태 유지
            current_status = status_data.get('status')
            current_progress = status_data.get('progress', 0)
            
            # On-Demand 실행 모드: 인스턴스 상태 확인
            instance_id = status_data.get('instanceId')
            
            if instance_id and current_status in ['RUNNING', 'STARTING']:
                ec2_client = boto3.client('ec2', region_name='ap-northeast-2')
                try:
                    instance_response = ec2_client.describe_instances(InstanceIds=[instance_id])
                    if instance_response['Reservations']:
                        instance_state = instance_response['Reservations'][0]['Instances'][0]['State']['Name']
                        
                        # 인스턴스가 종료되었는데 상태가 COMPLETED가 아니면 확인 필요
                        if instance_state in ['terminated', 'stopped'] and current_status != 'COMPLETED':
                            # 결과 파일 존재 여부로 최종 판단
                            try:
                                results_response = s3_client.list_objects_v2(
                                    Bucket='dev-scr-results-saltware',
                                    Prefix=f'jobs/{job_id}/results/',
                                    MaxKeys=1
                                )
                                
                                if results_response.get('KeyCount', 0) > 0:
                                    # 결과 파일이 있으면 완료로 처리
                                    status_data['status'] = 'COMPLETED'
                                    status_data['progress'] = 100
                                    status_data['message'] = '스캔 완료'
                                    logger.info(f"Job {job_id} marked as COMPLETED (results found, instance {instance_state})")
                            except Exception as s3_error:
                                logger.warning(f"Failed to check results: {str(s3_error)}")
                except Exception as ec2_error:
                    logger.warning(f"Failed to check EC2 instance: {str(ec2_error)}")
            
            # Report 파일만 제공 (완료된 경우)
            if status_data.get('status') == 'COMPLETED':
                framework = status_data.get('framework', '')
                
                # SCR 프레임워크: report 파일 생성 완료 여부 확인
                if framework == 'kisa_isms_p_2023_korean_aws_custom':
                    report_key = f'jobs/{job_id}/scr-report-{job_id}.html'
                    try:
                        s3_client.head_object(Bucket='dev-scr-results-saltware', Key=report_key)
                    except ClientError as e:
                        if e.response['Error']['Code'] == '404':
                            logger.info(f"Report not yet generated for job {job_id}, returning GENERATING_REPORT")
                            status_data['status'] = 'GENERATING_REPORT'
                            status_data['progress'] = 95
                            status_data['message'] = '보고서 생성 중...'
                            return {
                                'statusCode': 200,
                                'headers': headers,
                                'body': json.dumps(status_data)
                            }
                        else:
                            raise
                
                result_files = []
                
                # status.json에 resultFiles가 있으면 presigned URL로 변환
                if 'resultFiles' in status_data and status_data['resultFiles']:
                    for file_info in status_data['resultFiles']:
                        file_name = file_info.get('fileName', '')
                        # results/ 폴더의 파일 경로
                        file_key = f"jobs/{job_id}/results/{file_name}"
                        
                        try:
                            # Pre-signed URL 생성 (1시간 유효)
                            presigned_url = s3_client.generate_presigned_url(
                                'get_object',
                                Params={
                                    'Bucket': 'dev-scr-results-saltware',
                                    'Key': file_key,
                                    'ResponseContentDisposition': f'attachment; filename="{file_name}"'
                                },
                                ExpiresIn=3600
                            )
                            
                            result_files.append({
                                'fileName': file_name,
                                'url': presigned_url,
                                'downloadUrl': presigned_url,
                                'size': file_info.get('size', 0)
                            })
                        except Exception as e:
                            logger.warning(f"Failed to generate presigned URL for {file_name}: {e}")
                    
                    # SCR 프레임워크인 경우 report 파일 추가
                    if framework == 'kisa_isms_p_2023_korean_aws_custom':
                        report_key = f'jobs/{job_id}/scr-report-{job_id}.html'
                        file_name = f'scr-report-{job_id}.html'
                        try:
                            # 파일 존재 확인
                            obj_info = s3_client.head_object(Bucket='dev-scr-results-saltware', Key=report_key)
                            
                            # Pre-signed URL 생성 (1시간 유효)
                            presigned_url = s3_client.generate_presigned_url(
                                'get_object',
                                Params={
                                    'Bucket': 'dev-scr-results-saltware',
                                    'Key': report_key,
                                    'ResponseContentDisposition': f'attachment; filename="{file_name}"'
                                },
                                ExpiresIn=3600
                            )
                            
                            result_files.append({
                                'fileName': file_name,
                                'url': presigned_url,
                                'downloadUrl': presigned_url,
                                'size': obj_info['ContentLength']
                            })
                            logger.info(f"Report file added for SCR framework: {file_name}")
                        except ClientError as e:
                            if e.response['Error']['Code'] != '404':
                                logger.warning(f"Failed to add report file: {e}")
                        
                        # detail zip 파일 추가 (100건 초과 체크가 있을 때만 존재)
                        zip_key = f'jobs/{job_id}/scr-details-{job_id}.zip'
                        zip_name = f'scr-details-{job_id}.zip'
                        try:
                            zip_info = s3_client.head_object(Bucket='dev-scr-results-saltware', Key=zip_key)
                            zip_url = s3_client.generate_presigned_url(
                                'get_object',
                                Params={
                                    'Bucket': 'dev-scr-results-saltware',
                                    'Key': zip_key,
                                    'ResponseContentDisposition': f'attachment; filename="{zip_name}"'
                                },
                                ExpiresIn=3600
                            )
                            result_files.append({
                                'fileName': zip_name,
                                'url': zip_url,
                                'downloadUrl': zip_url,
                                'size': zip_info['ContentLength']
                            })
                            logger.info(f"Details zip added: {zip_name}")
                        except ClientError:
                            pass  # zip이 없으면 무시 (100건 초과 체크 없음)
                    
                    status_data['resultFiles'] = result_files
                else:
                    # 기존 로직: report 파일 찾기 (SCR 프레임워크용)
                    report_key = f'jobs/{job_id}/scr-report-{job_id}.html'
                    file_name = f'scr-report-{job_id}.html'
                    try:
                        # 파일 존재 확인
                        s3_client.head_object(Bucket='dev-scr-results-saltware', Key=report_key)
                        
                        # Pre-signed URL 생성 (1시간 유효)
                        presigned_url = s3_client.generate_presigned_url(
                            'get_object',
                            Params={
                                'Bucket': 'dev-scr-results-saltware',
                                'Key': report_key,
                                'ResponseContentDisposition': f'attachment; filename="{file_name}"'
                            },
                            ExpiresIn=3600
                        )
                        
                        # 파일 크기 가져오기
                        obj_info = s3_client.head_object(Bucket='dev-scr-results-saltware', Key=report_key)
                        
                        result_files.append({
                            'fileName': file_name,
                            'fileType': 'HTML Report',
                            'url': presigned_url,
                            'size': obj_info['ContentLength']
                        })
                        
                        status_data['resultFiles'] = result_files
                        logger.info(f"Report file found for job {job_id}")
                        
                    except ClientError as e:
                        if e.response['Error']['Code'] == '404':
                            logger.warning(f"Report file not found for job {job_id}")
                            status_data['resultFiles'] = []
                        else:
                            raise
            
            logger.info(f"Status retrieved for job {job_id}: {status_data.get('status')}")
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps(status_data)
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
                'error': 'Failed to check status',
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
