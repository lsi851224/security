import json
import boto3
from jinja2 import Environment, BaseLoader
import re

s3_client = boto3.client('s3')

def lambda_handler(event, context):
    """
    Prowler 요약 JSON을 읽어 HTML 보고서 생성
    """
    try:
        # S3 이벤트에서 파일 정보 추출
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        print(f"Processing summary file: s3://{bucket}/{key}")
        
        # 파일명 필터링 (prowler-summary-*.json만 처리)
        if not (key.endswith('.json') and 'prowler-summary-' in key):
            print(f"Skipping file: {key}")
            return {'statusCode': 200, 'body': 'File skipped'}
        
        # Job ID 추출
        job_id = key.split('/')[1] if key.startswith('jobs/') else 'unknown'
        
        # status.json에서 framework 확인
        try:
            status_key = f"jobs/{job_id}/status.json"
            status_response = s3_client.get_object(Bucket=bucket, Key=status_key)
            status_data = json.loads(status_response['Body'].read().decode('utf-8'))
            framework = status_data.get('framework', 'kisa_isms_p_2023_korean_aws')
            
            # Saltware SCR 프레임워크가 아니면 리포트 생성 스킵
            if framework != 'kisa_isms_p_2023_korean_aws_custom':
                print(f"Skipping report generation for non-SCR framework: {framework}")
                return {'statusCode': 200, 'body': f'Report generation skipped for framework: {framework}'}
        except Exception as e:
            print(f"Warning: Could not read framework from status.json: {e}")
            # 기본값으로 진행
        
        # 요약 JSON 다운로드
        print(f"Downloading summary JSON from S3...")
        response = s3_client.get_object(Bucket=bucket, Key=key)
        summary_data = json.loads(response['Body'].read().decode('utf-8'))
        
        print(f"Total checks: {summary_data['summary']['total_checks']}")
        
        # HTML 보고서 생성
        html_content = generate_html_report(summary_data)
        
        # HTML을 S3에 저장
        report_key = f"jobs/{job_id}/report-{job_id}.html"
        s3_client.put_object(
            Bucket=bucket,
            Key=report_key,
            Body=html_content.encode('utf-8'),
            ContentType='text/html; charset=utf-8'
        )
        
        print(f"Report saved to: s3://{bucket}/{report_key}")
        
        # 보존용 복사: reports/{accountId}/{jobId}/ 경로에 보고서 + summary 복사 (jobs/는 30일 후 삭제됨)
        try:
            # status.json에서 accountId 추출
            status_key = f"jobs/{job_id}/status.json"
            status_resp = s3_client.get_object(Bucket=bucket, Key=status_key)
            status_data = json.loads(status_resp['Body'].read().decode('utf-8'))
            account_id = status_data.get('accountId', 'unknown')
            
            # 보고서 복사
            reports_key = f"reports/{account_id}/{job_id}/report-{job_id}.html"
            s3_client.put_object(
                Bucket=bucket,
                Key=reports_key,
                Body=html_content.encode('utf-8'),
                ContentType='text/html; charset=utf-8'
            )
            # summary 복사
            summary_src = f"jobs/{job_id}/prowler-summary-{job_id}.json"
            summary_dst = f"reports/{account_id}/{job_id}/prowler-summary-{job_id}.json"
            s3_client.copy_object(
                Bucket=bucket,
                CopySource={'Bucket': bucket, 'Key': summary_src},
                Key=summary_dst
            )
            # status.json 복사
            status_dst = f"reports/{account_id}/{job_id}/status.json"
            s3_client.copy_object(
                Bucket=bucket,
                CopySource={'Bucket': bucket, 'Key': status_key},
                Key=status_dst
            )
            print(f"Reports preserved to: s3://{bucket}/reports/{account_id}/{job_id}/")
        except Exception as copy_err:
            print(f"Warning: Failed to copy to reports/: {copy_err}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Success',
                'report_file': report_key
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        raise e


def generate_html_report(summary_data):
    """
    Jinja2 템플릿을 사용하여 HTML 보고서 생성 (대시보드 스타일)
    """
    from datetime import datetime, timedelta
    from titles_kr import TITLES_KR
    
    # UTC 시간을 한국 시간(KST)으로 변환하고 형식 지정
    if 'scan_date' in summary_data['metadata']:
        try:
            scan_date_str = summary_data['metadata']['scan_date']
            if 'T' in scan_date_str:
                utc_time = datetime.fromisoformat(scan_date_str.replace('Z', ''))
            else:
                utc_time = datetime.strptime(scan_date_str, '%Y-%m-%d %H:%M:%S')
            
            kst_time = utc_time + timedelta(hours=9)
            hour = kst_time.hour
            am_pm = 'AM' if hour < 12 else 'PM'
            display_hour = hour if hour <= 12 else hour - 12
            if display_hour == 0:
                display_hour = 12
            
            formatted_date = f"{kst_time.year}. {kst_time.month}. {kst_time.day}. {am_pm} {display_hour}:{kst_time.minute:02d}:{kst_time.second:02d}"
            summary_data['metadata']['scan_date_kst'] = formatted_date
        except Exception as e:
            print(f"Date parsing error: {e}")
            summary_data['metadata']['scan_date_kst'] = summary_data['metadata']['scan_date']
    else:
        summary_data['metadata']['scan_date_kst'] = 'N/A'
    
    # 헤더 데이터 준비
    customer_name = summary_data['metadata'].get('customer_name', 'N/A')
    account_id = summary_data['metadata'].get('account_id', 'N/A')
    generated_at = summary_data['metadata']['scan_date_kst']
    
    # 점검 항목에 한글 제목 추가
    for check_id, check in summary_data['checks'].items():
        if check_id in TITLES_KR:
            check['title_kr'] = TITLES_KR[check_id]
    
    # Critical 링크 로드
    import os
    critical_links = {}
    links_path = os.path.join(os.path.dirname(__file__), 'critical_links.json')
    try:
        with open(links_path, 'r', encoding='utf-8') as f:
            critical_links = json.load(f)
    except:
        pass
    
    # 조치 가이드 링크 로드
    guide_links = {}
    guide_path = os.path.join(os.path.dirname(__file__), 'guide_links.json')
    try:
        with open(guide_path, 'r', encoding='utf-8') as f:
            guide_links = json.load(f)
    except:
        pass
    
    # HTML 템플릿 로드
    template_path = os.path.join(os.path.dirname(__file__), 'report-template.html')
    with open(template_path, 'r', encoding='utf-8') as f:
        template_str = f.read()

    
    # 서비스 데이터 정렬 및 슬라이싱 (부적합 많은 순)
    services_sorted = sorted(
        summary_data['summary']['by_service'].items(),
        key=lambda x: x[1]['failed'],
        reverse=True
    )
    top_services_8 = services_sorted[:8]
    top_services_10 = services_sorted[:10]
    
    # 모든 부적합 항목 정렬 (Critical > High > Medium > Low, 부적합 리소스 많은 순)
    severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
    all_failed_checks = [
        (check_id, check) for check_id, check in summary_data['checks'].items()
        if check['status'] == 'FAIL'
    ]
    
    # 각 check에 링크 추가
    for check_id, check in all_failed_checks:
        if check_id in critical_links:
            check['saltware_guide_link'] = critical_links[check_id]
        if check_id in guide_links:
            link = guide_links[check_id]
            # "O" 같은 단순 텍스트가 아닌 실제 URL만 추가
            if link and isinstance(link, str) and link.startswith('http'):
                check['guide_link'] = link
    
    all_failed_checks.sort(
        key=lambda x: (severity_order.get(x[1]['severity'].lower(), 4), -len(x[1]['failed_resources']))
    )
    
    # 전체 점검 결과 정렬 (심각도별)
    all_checks_sorted = [
        (check_id, check) for check_id, check in summary_data['checks'].items()
    ]
    all_checks_sorted.sort(
        key=lambda x: (severity_order.get(x[1]['severity'].lower(), 4), -len(x[1]['failed_resources']))
    )
    
    # Jinja2 템플릿 렌더링
    def md_to_html(text):
        if not text:
            return ''
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
        lines = text.split('\n')
        result = []
        in_list = False
        for line in lines:
            s = line.strip()
            if s.startswith('- '):
                if not in_list:
                    result.append('<ul>')
                    in_list = True
                result.append(f'<li>{s[2:]}</li>')
            else:
                if in_list:
                    result.append('</ul>')
                    in_list = False
                if s:
                    result.append(f'{s}<br>')
        if in_list:
            result.append('</ul>')
        return '\n'.join(result)

    env = Environment(loader=BaseLoader())
    env.filters['md_to_html'] = md_to_html
    template = env.from_string(template_str)
    html_content = template.render(
        customer_name=customer_name,
        account_id=account_id,
        generated_at=generated_at,
        metadata=summary_data['metadata'],
        summary=summary_data['summary'],
        checks=summary_data['checks'],
        top_services_8=top_services_8,
        top_services_10=top_services_10,
        all_failed_checks=all_failed_checks,
        all_checks_sorted=all_checks_sorted,
        framework_total_checks=537,
        coverage=summary_data.get('coverage')
    )
    
    return html_content
