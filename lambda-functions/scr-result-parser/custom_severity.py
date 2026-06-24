"""
커스텀 프레임워크 심각도 적용 모듈
prowler-result-parser Lambda에서 사용
"""

import json
import logging

logger = logging.getLogger()

def load_custom_severity_overrides(framework_name):
    """
    프레임워크 파일에서 커스텀 심각도 오버라이드 로드
    
    Args:
        framework_name: 프레임워크 이름 (예: kisa_isms_p_2023_korean_custom_aws)
        
    Returns:
        dict: 체크 ID -> 심각도 매핑
    """
    if 'custom' not in framework_name.lower():
        return {}
    
    try:
        # S3에서 프레임워크 파일 다운로드 (또는 로컬 캐시)
        # 여기서는 하드코딩된 매핑 사용
        
        CUSTOM_SEVERITY_OVERRIDES = {
            # IAM
            'iam_password_policy_minimum_length_14': 'medium',
            'iam_password_policy_reuse_24': 'medium',
            'iam_password_policy_lowercase': 'medium',
            'iam_password_policy_uppercase': 'medium',
            'iam_password_policy_number': 'medium',
            'iam_password_policy_symbol': 'medium',
            
            # S3
            's3_bucket_public_access_block': 'medium',
            
            # EC2
            'ec2_instance_imdsv2_enabled': 'low',
            'ec2_instance_public_ip': 'medium',
            
            # CloudTrail
            'cloudtrail_multi_region_enabled': 'high',
            'cloudtrail_log_file_validation_enabled': 'high',
            
            # VPC
            'vpc_flow_logs_enabled': 'medium',
        }
        
        logger.info(f"Loaded {len(CUSTOM_SEVERITY_OVERRIDES)} custom severity overrides")
        return CUSTOM_SEVERITY_OVERRIDES
        
    except Exception as e:
        logger.error(f"Failed to load custom severity overrides: {e}")
        return {}


def apply_custom_severity(findings, framework_name):
    """
    발견 사항에 커스텀 심각도 적용
    
    Args:
        findings: 발견 사항 리스트
        framework_name: 프레임워크 이름
        
    Returns:
        list: 심각도가 적용된 발견 사항
    """
    overrides = load_custom_severity_overrides(framework_name)
    
    if not overrides:
        logger.info("No custom severity overrides to apply")
        return findings
    
    override_count = 0
    
    for finding in findings:
        check_id = finding.get('check_id')
        original_severity = finding.get('severity', 'unknown')
        
        if check_id in overrides:
            custom_severity = overrides[check_id]
            
            # 심각도 변경
            finding['severity'] = custom_severity
            finding['original_severity'] = original_severity
            finding['severity_overridden'] = True
            
            override_count += 1
            logger.debug(f"Severity override: {check_id} {original_severity} -> {custom_severity}")
    
    logger.info(f"Applied custom severity to {override_count} findings")
    
    return findings


# 사용 예시 (prowler-result-parser Lambda에서)
"""
from custom_severity import apply_custom_severity

# OCSF 파싱 후
findings = parse_ocsf_results(ocsf_data)

# 커스텀 프레임워크인 경우 심각도 적용
framework = event.get('framework', '')
if 'custom' in framework.lower():
    findings = apply_custom_severity(findings, framework)

# 요약 생성
summary = generate_summary(findings)
"""
