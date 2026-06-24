# Prowler 보안 점검 자동화 시스템

AWS 계정의 보안 점검을 완전 자동화하고, KISA ISMS-P 프레임워크 기반의 한글 보고서를 자동 생성하는 시스템입니다.

## 📋 주요 특징

- ✅ **완전 자동화**: 스캔 시작부터 보고서 생성까지 사용자 개입 없음
- ✅ **한글화**: 263개 항목 한글 번역 및 한글 보고서 자동 생성
- ✅ **실시간 모니터링**: 10초마다 진행 상태 업데이트 (XXX/546)
- ✅ **자동 종료**: 성공/실패 시 EC2 인스턴스 자동 종료로 비용 절감
- ✅ **상세 보고서**: Chart.js 기반 시각화 및 5개 섹션 보고서
- ✅ **Cross-Account**: 여러 AWS 계정 보안 점검 지원
- ✅ **필터링 기능**: 검색, 심각도, 상태, 위반 개수 필터로 보고서 분석 강화
- ✅ **아코디언 UI**: 상세 점검 결과 섹션 접기/펼치기로 가독성 향상

## 🏗️ 시스템 아키텍처

![전체 아키텍처](documentation/architecture_diagram.png)

*그림 1: 전체 데이터 플로우 (17단계)*

![시스템 구성도](documentation/system_architecture.png)

*그림 2: 시스템 구성도 - 8개 Lambda 함수, 전체 컴포넌트*

![데이터 플로우](documentation/data_flow_diagram.png)

*그림 3: 5단계 데이터 플로우*

**총 소요 시간**: 약 19분 | **점검당 비용**: 약 $0.017 (약 22원)

## 📁 디렉토리 구조

```
prowler-automation/
├── lambda-functions/              # Lambda 함수 소스코드
│   ├── prowler-ondemand-start/   # 스캔 시작 (14KB)
│   ├── prowler-result-parser/    # 결과 파싱 (104KB, 메타데이터 포함)
│   ├── prowler-report-generator/ # 보고서 생성 (17KB) ⭐ 업데이트
│   └── prowler-check-status/     # 상태 조회 (7KB)
├── lambda/                        # 배포용 ZIP 파일
│   ├── check-status/
│   ├── get-results/
│   ├── list-accounts/
│   ├── list-user-jobs/
│   ├── manage-users/
│   ├── start-audit/
│   ├── terminate-scan/
│   └── prowler-report-generator/  # ⭐ 새로 추가
├── documentation/                 # 문서 및 다이어그램
│   ├── ARCHITECTURE_DETAILED.md  # 상세 아키텍처 (62KB) ⭐
│   ├── ARCHITECTURE_DETAILED.html # 상세 아키텍처 HTML (76KB) ⭐
│   ├── CURRENT_AWS_ARCHITECTURE.html # 현재 AWS 아키텍처 (AWS 공식 아이콘) ⭐
│   ├── architecture_diagram.png   # 전체 아키텍처 다이어그램 (204KB) ⭐
│   ├── system_architecture.png    # 시스템 구성도 (248KB) ⭐
│   └── data_flow_diagram.png      # 데이터 플로우 다이어그램 (157KB) ⭐
├── CHANGELOG_20260209.md          # 2026-02-09 변경 이력
├── CHANGELOG_20260210.md          # 2026-02-10 변경 이력 ⭐ 새로 추가
└── README.md                      # 이 파일
```

## 🚀 빠른 시작

### 1. 웹 인터페이스 접속
```
URL: https://scr.salt-test.com
```

### 2. 스캔 시작
1. 로그인 (Cognito 인증)
2. 대상 계정 선택
3. 프레임워크 선택 (KISA ISMS-P)
4. "점검 시작" 버튼 클릭

### 3. 진행 상태 확인
- 실시간 진행률: "150 / 546 체크 완료"
- 5초마다 자동 갱신
- 예상 소요 시간: 약 19분

### 4. 보고서 다운로드
- 스캔 완료 시 다운로드 링크 자동 표시
- HTML 보고서 (171KB, 5개 섹션)

## 📖 상세 문서

### ⭐ 필독: 상세 아키텍처 문서

**[ARCHITECTURE_DETAILED.md](documentation/ARCHITECTURE_DETAILED.md)** (62KB)

전체 시스템의 모든 것을 담은 완벽한 가이드:

1. **시스템 개요**: 목적, 특징, 기술 스택
2. **전체 아키텍처**: 컴포넌트 구성도 및 데이터 플로우
3. **상세 프로세스**: 5단계 프로세스 상세 설명
   - Phase 1: 스캔 시작 (1초)
   - Phase 2: 스캔 실행 (18분)
   - Phase 3: 결과 파싱 (7초)
   - Phase 4: 보고서 생성 (2초)
   - Phase 5: 완료 및 조회
4. **컴포넌트 상세**: Lambda 함수 및 EC2 상세 스펙
5. **데이터 구조**: JSON 구조 및 필드 설명
6. **보안 및 권한**: IAM Role 및 Policy 상세
7. **성능 및 비용**: 처리 시간 및 비용 분석
8. **장애 처리**: 5가지 실패 시나리오 및 처리 방법
9. **문제 해결 가이드**: 자주 발생하는 문제 및 해결 방법

**[ARCHITECTURE_DETAILED.html](documentation/ARCHITECTURE_DETAILED.html)** (76KB)
- 브라우저에서 보기 좋은 HTML 버전
- 목차 및 스타일링 적용

### 다이어그램

**[architecture_diagram.png](documentation/architecture_diagram.png)** (204KB)
- 전체 시스템 아키텍처 다이어그램
- 컴포넌트 간 데이터 플로우
- 17단계 상세 프로세스

**[system_architecture.png](documentation/system_architecture.png)** (248KB) ⭐ NEW
- 완전한 시스템 구성도
- 8개 Lambda 함수 전체
- API Gateway 엔드포인트
- 프론트엔드 및 인증 시스템

**[data_flow_diagram.png](documentation/data_flow_diagram.png)** (157KB)
- 5단계 데이터 플로우
- 각 단계별 소요 시간 및 데이터 크기

## 🔧 Lambda 함수 업데이트

### prowler-result-parser (가장 자주 업데이트)
```bash
cd lambda-functions/prowler-result-parser
zip -r lambda-package.zip lambda_function.py descriptions_kr.py metadata.py
aws lambda update-function-code \
    --function-name prowler-result-parser \
    --zip-file fileb://lambda-package.zip \
    --region ap-northeast-2
```

### 기타 Lambda 함수
```bash
# prowler-ondemand-start
cd lambda-functions/prowler-ondemand-start
zip prowler-ondemand-lambda-improved.zip prowler-ondemand-lambda-improved.py
aws lambda update-function-code --function-name prowler-ondemand-start \
    --zip-file fileb://prowler-ondemand-lambda-improved.zip --region ap-northeast-2

# prowler-report-generator
cd lambda-functions/prowler-report-generator
zip lambda-package.zip lambda_function.py
aws lambda update-function-code --function-name prowler-report-generator \
    --zip-file fileb://lambda-package.zip --region ap-northeast-2

# prowler-check-status
cd lambda-functions/prowler-check-status
zip lambda-package.zip lambda_function.py
aws lambda update-function-code --function-name prowler-check-status \
    --zip-file fileb://lambda-package.zip --region ap-northeast-2
```

## 📊 주요 기능

### 1. 메타데이터 통합 (578개 항목)
- Prowler 공식 소스에서 추출
- 제목, 설명, 권장사항 포함

### 2. 한글 번역 (263개 항목)
- AWS Translate 사용
- AWS 서비스명 공식 한글 명칭 (77개 서비스)

### 3. 리소스 이름 명확화
- "N/A" → "계정 레벨 설정" (ARN 없는 경우)
- "N/A" → "INSTANCE: i-xxxxx" (Name 태그 없는 경우)

### 4. 진행 상태 표시
- 실시간 진행률: "150 / 546 체크 완료"
- KISA 프레임워크 전체 546개 기준
- 10초마다 자동 업데이트

### 5. 자동 종료
- 성공/실패 시 모두 자동 종료
- 5가지 실패 시나리오 처리
- 비용 누수 방지

### 6. 상세 보고서
- Chart.js 기반 시각화
- 5개 섹션 보고서
  1. 종합 평가
  2. 심각도별 현황
  3. 서비스별 현황
  4. 주요 발견 사항 (Critical & High)
  5. 전체 점검 결과 (260개 항목)

## 📈 성능 지표

### 처리 시간
| 단계 | 소요 시간 | 설명 |
|------|-----------|------|
| EC2 부팅 | 30초 | 인스턴스 시작 |
| Prowler 스캔 | 18분 | 260개 항목 실행 |
| 파싱 | 7초 | 14,009개 레코드 → 260개 항목 |
| 보고서 생성 | 2초 | HTML 렌더링 |
| **총 소요 시간** | **약 19분** | |

### 비용 (서울 리전 기준)
- EC2 (t3.medium): $0.0133
- Lambda: $0.0002 (무시 가능)
- S3: $0.0032
- **점검당 총 비용**: 약 $0.017 (약 22원)

### 파일 크기
- OCSF JSON (원본): 124MB
- Summary JSON: 4.7MB
- HTML Report: 171KB

## 🔄 업데이트 이력

### 2026-01-27
- ✅ **스캔 중단 기능 추가**
  - Lambda 함수: prowler-terminate-scan
  - 권한 제어: 스캔 소유자 또는 관리자만 중단 가능
  - EC2 SIGTERM 핸들러 추가
  - 웹 UI: "점검 중단" 버튼 (빨간색, 점검 진행 상태 섹션)

### 2026-01-23
- ✅ 메타데이터 통합 (578개 항목)
- ✅ 한글 번역 완료 (263개 항목)
- ✅ 리소스 이름 명확화
- ✅ 진행 상태 546개 표시
- ✅ 실패 시 인스턴스 자동 종료
- ✅ Report 파일만 다운로드 제공
- ✅ EC2 자동 종료 권한 추가
- ✅ 웹 인터페이스 개선 (상세보기 후 점검 시작 가능)
- ✅ **상세 아키텍처 문서 작성 (62KB)**
- ✅ **아키텍처 다이어그램 생성 (2개, 361KB)**

## 🔧 Lambda 함수 목록

| 함수명 | 설명 | 트리거 |
|--------|------|--------|
| prowler-ondemand-start | Prowler 스캔 시작. EC2 인스턴스 생성 및 User Data 실행 | API Gateway POST /start-audit |
| prowler-check-status | 스캔 진행 상태 조회. S3 status.json 반환 | API Gateway GET /check-status/{jobId} |
| prowler-terminate-scan | 진행 중인 Prowler 스캔을 중단. EC2 인스턴스를 종료하고 S3 status.json을 Terminated 상태로 업데이트. 스캔 소유자 또는 관리자만 중단 가능. | API Gateway POST /terminate-scan |
| prowler-result-parser | OCSF JSON 파싱 및 메타데이터 통합. 14,009개 레코드 → 260개 항목 | S3 Event (output.ocsf.json 생성 시) |
| prowler-report-generator | HTML 보고서 생성. Chart.js 기반 시각화 | S3 Event (summary.json 생성 시) |
| prowler-list-accounts | 점검 가능한 AWS 계정 목록 조회 | API Gateway GET /list-accounts |
| prowler-get-results | 완료된 스캔 결과 조회 (본인 또는 전체) | API Gateway GET /my-jobs, /get-results |
| prowler-user-management | 사용자 관리 (생성, 삭제, 목록 조회) | API Gateway (admin 전용) |
| prowler-list-user-jobs | 사용자별 작업 목록 조회 | API Gateway GET /list-user-jobs |

자세한 내용은 [docs/terminate-scan-feature.md](docs/terminate-scan-feature.md) 참조

## 🔄 업데이트 이력

### 2026-01-23
- ✅ 메타데이터 통합 (578개 항목)
- ✅ 한글 번역 완료 (263개 항목)
- ✅ 리소스 이름 명확화
- ✅ 진행 상태 546개 표시
- ✅ 실패 시 인스턴스 자동 종료
- ✅ Report 파일만 다운로드 제공
- ✅ EC2 자동 종료 권한 추가
- ✅ 웹 인터페이스 개선 (상세보기 후 점검 시작 가능)
- ✅ **상세 아키텍처 문서 작성 (62KB)**
- ✅ **아키텍처 다이어그램 생성 (2개, 361KB)**

## 🛠️ 문제 해결

자주 발생하는 문제는 [ARCHITECTURE_DETAILED.md](documentation/ARCHITECTURE_DETAILED.md)의 "문제 해결 가이드" 섹션을 참조하세요.

**주요 문제**:
- 스캔이 STARTING 상태에서 멈춤
- 인증 실패 오류
- 보고서가 생성되지 않음
- 인스턴스가 종료되지 않음

## 📞 지원

- **상세 문서**: [documentation/ARCHITECTURE_DETAILED.md](documentation/ARCHITECTURE_DETAILED.md)
- **다이어그램**: [documentation/](documentation/)
- **AWS Support**: AWS 콘솔에서 지원 케이스 생성
- **Prowler 공식 문서**: https://docs.prowler.com

---

**버전**: 2.0  
**최종 업데이트**: 2026-01-23  
**작성자**: Kiro AI Assistant

**💡 Tip**: 시스템을 완전히 이해하려면 [ARCHITECTURE_DETAILED.md](documentation/ARCHITECTURE_DETAILED.md)를 꼭 읽어보세요!
