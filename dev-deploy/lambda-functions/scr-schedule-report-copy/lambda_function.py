import json
import boto3
import urllib.parse

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

BUCKET = 'dev-scr-results-saltware'

def lambda_handler(event, context):
    for record in event['Records']:
        source_bucket = record['s3']['bucket']['name']
        source_key = urllib.parse.unquote_plus(record['s3']['object']['key'])

        parts = source_key.split('/')
        if len(parts) < 3 or parts[0] != 'jobs':
            return

        job_id = parts[1]

        if '-scheduler-' not in job_id:
            print(f"Not a scheduled job: {job_id}, skipping")
            return

        # jobId: 20260407-scheduler-REDACTED_ACCOUNT_ID-abcd1234
        job_parts = job_id.split('-')
        date_str = job_parts[0]
        account_id = job_parts[2]
        formatted_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"

        # reports/{accountId}/{jobId}/ 에 보고서 복사
        report_dest = f"reports/{account_id}/{job_id}/scr-report-{job_id}.html"
        s3.copy_object(
            CopySource={'Bucket': source_bucket, 'Key': source_key},
            Bucket=BUCKET,
            Key=report_dest,
            ContentType='text/html'
        )
        print(f"Copied {source_key} -> s3://{BUCKET}/{report_dest}")

        # reports/{accountId}/scheduled/ 에 날짜 형식으로도 복사
        scheduled_dest = f"reports/{account_id}/scheduled/{formatted_date}_report.html"
        s3.copy_object(
            CopySource={'Bucket': source_bucket, 'Key': source_key},
            Bucket=BUCKET,
            Key=scheduled_dest,
            ContentType='text/html'
        )
        print(f"Copied to scheduled: s3://{BUCKET}/{scheduled_dest}")

        # summary 복사
        try:
            summary_src = f"jobs/{job_id}/prowler-summary-{job_id}.json"
            summary_dst = f"reports/{account_id}/{job_id}/prowler-summary-{job_id}.json"
            s3.copy_object(
                CopySource={'Bucket': source_bucket, 'Key': summary_src},
                Bucket=BUCKET,
                Key=summary_dst
            )
            print(f"Summary copied to reports/")
        except Exception as e:
            print(f"Summary copy failed (non-fatal): {e}")

        # status.json 복사
        try:
            status_src = f"jobs/{job_id}/status.json"
            status_dst = f"reports/{account_id}/{job_id}/status.json"
            s3.copy_object(
                CopySource={'Bucket': source_bucket, 'Key': status_src},
                Bucket=BUCKET,
                Key=status_dst
            )
            print(f"Status copied to reports/")
        except Exception as e:
            print(f"Status copy failed (non-fatal): {e}")

        # DynamoDB 스케줄 상태 업데이트
        try:
            table = dynamodb.Table('dev-scr-schedules')
            response = table.scan(
                FilterExpression='accountId = :aid',
                ExpressionAttributeValues={':aid': account_id}
            )
            for item in response.get('Items', []):
                table.update_item(
                    Key={'scheduleId': item['scheduleId']},
                    UpdateExpression='SET lastExecutionResult = :r, lastExecutionTime = :t',
                    ExpressionAttributeValues={
                        ':r': 'COMPLETED',
                        ':t': formatted_date
                    }
                )
        except Exception as e:
            print(f"DynamoDB update failed (non-fatal): {e}")
