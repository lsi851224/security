#!/usr/bin/env python3
"""
로컬 테스트 스크립트
실제 Prowler JSON 파일로 Lambda 함수 테스트
"""
import json
import sys
sys.path.insert(0, '/home/ec2-user/prowler-report-lambda/result-parser')

from lambda_function import parse_prowler_results

def test_local():
    # 샘플 Prowler JSON 로드
    with open('/home/ec2-user/tmp/prowler-sample/sample.json', 'r') as f:
        prowler_data = json.load(f)
    
    print(f"Loaded {len(prowler_data)} records")
    
    # 파싱 실행
    job_id = "20260119-silim-REDACTED_ACCOUNT_ID-25ebd5a8"
    summary = parse_prowler_results(prowler_data, job_id)
    
    # 결과 출력
    print("\n" + "="*80)
    print("파싱 결과 요약")
    print("="*80)
    print(f"총 점검 항목: {summary['summary']['total_checks']}개")
    print(f"적합: {summary['summary']['passed_checks']}개 ({summary['summary']['pass_rate']}%)")
    print(f"부적합: {summary['summary']['failed_checks']}개")
    
    print("\n심각도별 통계:")
    for severity, stats in summary['summary']['by_severity'].items():
        print(f"  {severity:10s}: {stats['failed']:3d}개 부적합 (적합률: {stats['pass_rate']}%)")
    
    print("\n서비스별 부적합 TOP 10:")
    for i, (service, stats) in enumerate(list(summary['summary']['by_service'].items())[:10], 1):
        print(f"  {i:2d}. {service:20s}: {stats['failed']:3d}개 부적합")
    
    # 부적합 항목 샘플 (Critical/High만)
    print("\n부적합 항목 샘플 (Critical/High):")
    count = 0
    for check_id, check in summary['checks'].items():
        if check['status'] == 'FAIL' and check['severity'] in ['Critical', 'High']:
            print(f"\n  [{check['severity']}] {check['title']}")
            print(f"    Check ID: {check_id}")
            print(f"    부적합 리소스: {len(check['failed_resources'])}개")
            if check['failed_resources']:
                print(f"    예시: {check['failed_resources'][0]['name']}")
            count += 1
            if count >= 5:
                break
    
    # 결과 파일 저장
    output_file = '/home/ec2-user/tmp/test-summary-output.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ 테스트 완료! 결과 저장: {output_file}")
    print(f"   파일 크기: {len(json.dumps(summary)) / 1024:.1f} KB")

if __name__ == '__main__':
    test_local()
