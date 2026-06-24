# SCR 코드 취약점 점검용 패키지 — Redaction 안내

본 패키지는 SCR 시스템의 소스코드를 **취약점 점검 목적**으로 추출한 것입니다.
민감정보는 아래 규칙으로 플레이스홀더 치환했습니다. (코드 로직/구조는 보존)

## 치환된 항목

| 원본 유형 | 치환 플레이스홀더 |
|---|---|
| AWS Access/Secret Key (AKIA/ASIA…) | `REDACTED_AWS_ACCESS_KEY` |
| Cross-Account External ID | `REDACTED_EXTERNAL_ID` |
| AWS 계정 ID (12자리) | `REDACTED_ACCOUNT_ID` |
| AWS Partner(APN) ID | `pc:REDACTED_APN_ID` |
| Secrets Manager 시크릿 이름 | `REDACTED_SECRET_NAME` |
| Cognito User Pool ID | `ap-northeast-2_REDACTED` |
| Cognito App Client ID | `REDACTED_CLIENT_ID` |
| API Gateway ID | `REDACTED_APIID` |
| CloudFront 배포 ID / 도메인 | `REDACTED_CF_DISTID` / `REDACTED.cloudfront.net` |
| VPC Subnet ID | `subnet-REDACTED` |
| Security Group ID | `sg-REDACTED` |

## 제외된 항목 (코드 아님 / 용량)

- `node_modules/`, 빌드 산출물, `*.zip`, `__pycache__`, `*.pyc`
- 벤더링된 서드파티 패키지(jinja2, markupsafe 등)
- 이미지/PDF/바이너리(`*.png/.jpg/.pdf/.so` 등)

## 참고

- 하드코딩된 AWS 자격증명/비밀번호/API Key는 **발견되지 않았습니다**.
  (런타임에 AWS Secrets Manager / STS AssumeRole로 취득하는 구조)
- 13자리 이상 숫자(타임스탬프 등)는 계정 ID가 아니므로 보존되었습니다.
- 작성일: 2026-06-24
