#!/bin/bash
# 커스텀 KISA ISMS-P 프레임워크 생성 스크립트

# 1. 기존 프레임워크 복사
PROWLER_PATH="/opt/prowler-venv/lib/python3.12/site-packages/prowler/compliance/aws"
ORIGINAL_FILE="$PROWLER_PATH/kisa_isms_p_2023_korean_aws.json"
CUSTOM_FILE="$PROWLER_PATH/kisa_isms_p_2023_korean_custom_aws.json"

# 2. 복사
cp "$ORIGINAL_FILE" "$CUSTOM_FILE"

# 3. 커스텀 수정 (예시: 특정 체크의 심각도 변경)
# Python으로 JSON 수정
python3 << 'EOF'
import json

# 파일 읽기
with open('/opt/prowler-venv/lib/python3.12/site-packages/prowler/compliance/aws/kisa_isms_p_2023_korean_custom_aws.json', 'r', encoding='utf-8') as f:
    framework = json.load(f)

# 프레임워크 이름 변경
framework['Framework'] = 'KISA-ISMS-P-2023-Korean-Custom'

# 심각도 매핑 (체크별로 커스텀 심각도 지정)
severity_overrides = {
    'iam_password_policy_minimum_length_14': 'medium',
    's3_bucket_public_access_block': 'medium',
    'ec2_instance_imdsv2_enabled': 'low',
    # 추가 매핑...
}

# Requirements에 Severity 속성 추가
for req in framework.get('Requirements', []):
    for attr in req.get('Attributes', []):
        # 각 체크에 대한 심각도 오버라이드
        for check in req.get('Checks', []):
            if check in severity_overrides:
                attr['CustomSeverity'] = severity_overrides[check]

# 파일 저장
with open('/opt/prowler-venv/lib/python3.12/site-packages/prowler/compliance/aws/kisa_isms_p_2023_korean_custom_aws.json', 'w', encoding='utf-8') as f:
    json.dump(framework, f, ensure_ascii=False, indent=2)

print("커스텀 프레임워크 생성 완료")
EOF

echo "커스텀 프레임워크: kisa_isms_p_2023_korean_custom_aws"
