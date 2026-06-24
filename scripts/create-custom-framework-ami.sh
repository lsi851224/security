#!/bin/bash
# AMI에 커스텀 KISA ISMS-P 프레임워크 추가 스크립트
# 실행: EC2 인스턴스에서 실행 후 AMI 생성

set -e

PROWLER_BASE="/opt/prowler-venv/lib/python3.12/site-packages/prowler"
COMPLIANCE_DIR="$PROWLER_BASE/compliance/aws"
ORIGINAL_FILE="$COMPLIANCE_DIR/kisa_isms_p_2023_korean_aws.json"
CUSTOM_FILE="$COMPLIANCE_DIR/kisa_isms_p_2023_korean_custom_aws.json"

echo "=== 커스텀 KISA ISMS-P 프레임워크 생성 ==="

# 1. 원본 파일 확인
if [ ! -f "$ORIGINAL_FILE" ]; then
    echo "ERROR: 원본 프레임워크 파일이 없습니다: $ORIGINAL_FILE"
    exit 1
fi

echo "✓ 원본 파일 확인: $ORIGINAL_FILE"

# 2. 커스텀 프레임워크 생성 (Python)
python3 << 'PYTHON_SCRIPT'
import json
import sys

# 심각도 매핑 정의
SEVERITY_OVERRIDES = {
    # IAM - 패스워드 정책 관련 (High -> Medium)
    'iam_password_policy_minimum_length_14': 'medium',
    'iam_password_policy_reuse_24': 'medium',
    'iam_password_policy_lowercase': 'medium',
    'iam_password_policy_uppercase': 'medium',
    'iam_password_policy_number': 'medium',
    'iam_password_policy_symbol': 'medium',
    
    # S3 - 퍼블릭 액세스 (High -> Medium)
    's3_bucket_public_access_block': 'medium',
    's3_bucket_policy_public_write_access': 'high',  # 유지
    
    # EC2 - IMDSv2 (Medium -> Low)
    'ec2_instance_imdsv2_enabled': 'low',
    'ec2_instance_public_ip': 'medium',
    
    # CloudTrail - 로깅 (Medium -> High)
    'cloudtrail_multi_region_enabled': 'high',
    'cloudtrail_log_file_validation_enabled': 'high',
    
    # VPC - Flow Logs (Low -> Medium)
    'vpc_flow_logs_enabled': 'medium',
    
    # 추가 매핑은 여기에...
}

try:
    # 원본 파일 읽기
    with open('/opt/prowler-venv/lib/python3.12/site-packages/prowler/compliance/aws/kisa_isms_p_2023_korean_aws.json', 'r', encoding='utf-8') as f:
        framework = json.load(f)
    
    # 프레임워크 메타데이터 수정
    framework['Framework'] = 'KISA-ISMS-P-2023-Korean-Custom'
    framework['Version'] = '2023-custom-v1'
    framework['Description'] = '커스텀 심각도가 적용된 KISA ISMS-P 2023 프레임워크'
    
    # 심각도 오버라이드 정보 추가 (메타데이터)
    framework['CustomSeverityOverrides'] = SEVERITY_OVERRIDES
    framework['CustomSeverityCount'] = len(SEVERITY_OVERRIDES)
    
    # 커스텀 파일 저장
    with open('/opt/prowler-venv/lib/python3.12/site-packages/prowler/compliance/aws/kisa_isms_p_2023_korean_custom_aws.json', 'w', encoding='utf-8') as f:
        json.dump(framework, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 커스텀 프레임워크 생성 완료")
    print(f"  - 파일: kisa_isms_p_2023_korean_custom_aws.json")
    print(f"  - 심각도 오버라이드: {len(SEVERITY_OVERRIDES)}개 항목")
    
    # 오버라이드 항목 출력
    print("\n=== 심각도 오버라이드 항목 ===")
    for check_id, severity in sorted(SEVERITY_OVERRIDES.items()):
        print(f"  - {check_id}: {severity}")
    
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    sys.exit(1)

PYTHON_SCRIPT

if [ $? -eq 0 ]; then
    echo ""
    echo "=== 생성 완료 ==="
    echo "파일 위치: $CUSTOM_FILE"
    echo ""
    echo "다음 단계:"
    echo "1. 이 인스턴스로 AMI 생성"
    echo "2. Lambda start-audit에서 프레임워크 선택 가능하도록 수정"
    echo "3. 웹 UI에 'KISA ISMS-P 2023 (커스텀)' 옵션 추가"
else
    echo "ERROR: 커스텀 프레임워크 생성 실패"
    exit 1
fi
