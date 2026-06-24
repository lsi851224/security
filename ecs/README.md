# ecs/ — Fargate 인프라 설정 (코드 아님)

이 폴더는 **Fargate/ECS 인프라 설정 파일만** 보관합니다.
컨테이너 빌드용 코드(entrypoint.sh, parse_csv_to_summary.py, report-template.html 등)는
여기에 두지 않습니다. 아래 빌드 소스 단일화 규칙을 따릅니다.

## 빌드 소스 (단일화 기준)

| 환경 | 빌드 컨텍스트 | Dockerfile | ECR |
|------|----------------|-----------|-----|
| 운영(prod) | `/home/ec2-user/SCR/` (루트) | `SCR/Dockerfile` | `REDACTED_ACCOUNT_ID.../prowler-fargate:latest` |
| 개발(dev)  | `/home/ec2-user/SCR/dev-deploy/` | `dev-deploy/Dockerfile.dev` | `REDACTED_ACCOUNT_ID.../dev-prowler-fargate:latest` |

운영 빌드 예시:
```
docker build -t prowler-fargate:latest /home/ec2-user/SCR/
docker tag prowler-fargate:latest REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com/prowler-fargate:latest
docker push REDACTED_ACCOUNT_ID.dkr.ecr.ap-northeast-2.amazonaws.com/prowler-fargate:latest
```

> 컨테이너 코드(entrypoint.sh, parse_csv_to_summary.py, report-template.html, guide_links.json,
> metadata.py, titles_kr.py 등)는 **루트(운영)** 와 **dev-deploy/(개발)** 에만 존재합니다.
> 과거 이 폴더(ecs/)에 중복 보관되던 구버전 코드는 2026-06-12에 제거했습니다.

## 이 폴더에 남는 파일 (인프라 설정)

- `task-definition.json` — Fargate Task 정의
- `cluster.json` — ECS 클러스터 설정
- `scr-fargate-task-policy-v4.json` — Task IAM 정책
- `s3-notification-new.json` — S3 이벤트 알림 설정
