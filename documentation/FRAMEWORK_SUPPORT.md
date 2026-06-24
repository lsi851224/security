# 다른 프레임워크 선택 시 동작 분석

## 현재 상황

**현재 구현**: KISA ISMS-P (kisa_isms_p_2023_aws)
- 정의된 체크: 546개
- 실제 실행: 260개 (리소스 존재 여부에 따라)
- 한글 번역: 263개 항목
- 메타데이터: 578개 항목 (모든 Prowler 체크)

## 다른 프레임워크 선택 시 동작

### 1. CIS Benchmark (예: cis_2.0_aws)

**체크 항목 수**: 약 200개

**동작 예상**:
```
✅ 정상 동작 (100%)
- Prowler 스캔: 정상 실행 (CIS 2.0 체크 200개)
- OCSF JSON 생성: 정상 (다른 check_id 세트)
- 파싱: 정상 (메타데이터 578개에 CIS 체크 포함)
- 한글 번역: 부분 적용 (263개 중 일부만 매칭)
- 보고서 생성: 정상 (CIS 2.0 체크 결과 표시)
```

**차이점**:
- 진행 상태: "150 / 546" → "120 / 200" (CIS 총 체크 수)
- 한글 번역: 일부만 적용 (CIS와 KISA 중복 체크만)
- 보고서 제목: "KISA ISMS-P" → "CIS 2.0"

### 2. PCI DSS (예: pci_4.0_aws)

**체크 항목 수**: 약 150개

**동작 예상**:
```
✅ 정상 동작 (100%)
- Prowler 스캔: 정상 실행 (PCI 4.0 체크 150개)
- OCSF JSON 생성: 정상
- 파싱: 정상 (메타데이터에 PCI 체크 포함)
- 한글 번역: 부분 적용
- 보고서 생성: 정상
```

**차이점**:
- 진행 상태: "100 / 150"
- 한글 번역: 일부만 적용
- 보고서: PCI DSS 요구사항 표시

### 3. HIPAA (hipaa_aws)

**체크 항목 수**: 약 180개

**동작 예상**:
```
✅ 정상 동작 (100%)
- 모든 파이프라인 정상 작동
- 한글 번역: 부분 적용
```

### 4. ISO 27001 (iso27001_2022_aws)

**체크 항목 수**: 약 250개

**동작 예상**:
```
✅ 정상 동작 (100%)
- 모든 파이프라인 정상 작동
- 한글 번역: 부분 적용
```

### 5. NIST 800-53 (nist_800_53_revision_5_aws)

**체크 항목 수**: 약 300개

**동작 예상**:
```
✅ 정상 동작 (100%)
- 모든 파이프라인 정상 작동
- 한글 번역: 부분 적용
```

## 시스템 동작 분석

### Phase 1: 스캔 시작 (변경 없음)
```python
# prowler-ondemand-start Lambda
user_data = f"""
export FRAMEWORK="{framework}"  # 사용자가 선택한 프레임워크
export TOTAL_CHECKS={get_total_checks(framework)}  # 프레임워크별 총 체크 수
"""
```

**문제점**: 
❌ TOTAL_CHECKS가 하드코딩 (546)
✅ 해결 필요: 프레임워크별 총 체크 수 동적 계산

### Phase 2: 스캔 실행 (정상 동작)
```bash
# EC2 User Data
prowler aws \
    --compliance $FRAMEWORK \  # 동적으로 변경됨
    --output-formats json,html,csv
```

**결과**:
✅ 정상 동작 - Prowler가 선택한 프레임워크 체크 실행
✅ OCSF JSON 생성 - 프레임워크별 check_id 포함

### Phase 3: 파싱 (정상 동작)
```python
# prowler-result-parser Lambda
for record in ocsf_json:
    check_id = record['finding']['uid']
    
    # 메타데이터 조회 (578개 전체 포함)
    meta = PROWLER_METADATA.get(check_id, {})
    
    # 한글 번역 조회 (263개만 포함)
    if check_id in DESCRIPTIONS_KR:
        check['description_kr'] = DESCRIPTIONS_KR[check_id]
    else:
        check['description_kr'] = None  # 번역 없음
```

**결과**:
✅ 정상 동작 - 모든 check_id에 대해 메타데이터 조회 가능
⚠️ 한글 번역 - KISA와 중복되는 체크만 번역 적용

### Phase 4: 보고서 생성 (정상 동작)
```python
# prowler-report-generator Lambda
template.render(
    summary=summary,  # 프레임워크별 체크 결과
    framework_name=get_framework_name(framework)
)
```

**결과**:
✅ 정상 동작 - 프레임워크별 결과 표시
⚠️ 한글 번역 - 일부만 적용

## 한글 번역 적용률 예상

### 프레임워크별 중복 체크 분석

**KISA ISMS-P (546개)**: 100% 번역 (263개 / 263개)

**CIS 2.0 (200개)**: 약 60% 번역 예상
- 이유: CIS와 KISA는 기본 보안 체크 많이 중복
- 예: IAM, S3, EC2, VPC 기본 체크

**PCI DSS (150개)**: 약 50% 번역 예상
- 이유: 결제 카드 특화 체크 일부 포함

**HIPAA (180개)**: 약 55% 번역 예상
- 이유: 의료 데이터 특화 체크 일부 포함

**ISO 27001 (250개)**: 약 65% 번역 예상
- 이유: 정보보안 일반 체크 많이 중복

**NIST 800-53 (300개)**: 약 70% 번역 예상
- 이유: 포괄적 보안 프레임워크, 중복 많음

## 문제점 및 해결 방안

### 문제 1: 진행 상태 표시 (TOTAL_CHECKS 하드코딩)

**현재**:
```python
export TOTAL_CHECKS=546  # 하드코딩
```

**해결 방안**:
```python
# prowler-ondemand-start Lambda
FRAMEWORK_CHECKS = {
    'kisa_isms_p_2023_aws': 546,
    'cis_2.0_aws': 200,
    'pci_4.0_aws': 150,
    'hipaa_aws': 180,
    'iso27001_2022_aws': 250,
    'nist_800_53_revision_5_aws': 300,
    # ... 모든 프레임워크
}

total_checks = FRAMEWORK_CHECKS.get(framework, 500)  # 기본값 500
```

### 문제 2: 한글 번역 부족

**현재**: 263개만 번역 (KISA 중심)

**해결 방안 1**: 프레임워크별 번역 확장
```python
DESCRIPTIONS_KR = {
    # KISA 체크 (263개)
    's3_bucket_public_access_block': '...',
    
    # CIS 전용 체크 추가
    'cis_1_1_maintain_current_contact_details': '...',
    
    # PCI 전용 체크 추가
    'pci_dss_requirement_1_1_1': '...',
}
```

**해결 방안 2**: 자동 번역 적용
```python
# 번역 없는 경우 AWS Translate 사용
if check_id not in DESCRIPTIONS_KR:
    translate = boto3.client('translate')
    translated = translate.translate_text(
        Text=check['description'],
        SourceLanguageCode='en',
        TargetLanguageCode='ko'
    )
    check['description_kr'] = translated['TranslatedText']
```

### 문제 3: 프레임워크명 표시

**현재**: 보고서에 프레임워크명 하드코딩

**해결 방안**:
```python
FRAMEWORK_NAMES = {
    'kisa_isms_p_2023_aws': 'KISA ISMS-P 2023',
    'cis_2.0_aws': 'CIS AWS Foundations Benchmark v2.0',
    'pci_4.0_aws': 'PCI DSS v4.0',
    'hipaa_aws': 'HIPAA',
    'iso27001_2022_aws': 'ISO/IEC 27001:2022',
    'nist_800_53_revision_5_aws': 'NIST 800-53 Revision 5',
}

framework_name = FRAMEWORK_NAMES.get(framework, framework)
```

## 결론

### ✅ 정상 동작하는 부분 (100%)
1. Prowler 스캔 실행
2. OCSF JSON 생성
3. 파싱 (메타데이터 조회)
4. 보고서 생성
5. 전체 파이프라인

### ⚠️ 개선 필요한 부분
1. **진행 상태 표시**: TOTAL_CHECKS 동적 계산 필요
2. **한글 번역**: 프레임워크별 번역 확장 또는 자동 번역
3. **프레임워크명**: 보고서에 정확한 프레임워크명 표시

### 📊 프레임워크별 동작 요약

| 프레임워크 | 체크 수 | 스캔 | 파싱 | 보고서 | 한글 번역 |
|-----------|---------|------|------|--------|----------|
| KISA ISMS-P | 546 | ✅ | ✅ | ✅ | 100% |
| CIS 2.0 | 200 | ✅ | ✅ | ✅ | ~60% |
| PCI DSS 4.0 | 150 | ✅ | ✅ | ✅ | ~50% |
| HIPAA | 180 | ✅ | ✅ | ✅ | ~55% |
| ISO 27001 | 250 | ✅ | ✅ | ✅ | ~65% |
| NIST 800-53 | 300 | ✅ | ✅ | ✅ | ~70% |

### 💡 권장 사항

**단기 (즉시 적용 가능)**:
1. TOTAL_CHECKS 동적 계산 구현
2. 프레임워크명 매핑 추가

**중기 (1-2주)**:
1. 주요 프레임워크 한글 번역 확장 (CIS, PCI, ISO)
2. 번역 없는 경우 AWS Translate 자동 적용

**장기 (1개월+)**:
1. 모든 프레임워크 한글 번역 완료
2. 프레임워크별 커스텀 보고서 템플릿
