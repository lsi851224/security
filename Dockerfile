FROM python:3.11-slim

# AWS CLI 설치
RUN apt-get update && \
    apt-get install -y curl unzip jq && \
    curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" && \
    unzip awscliv2.zip && \
    ./aws/install && \
    rm -rf aws awscliv2.zip && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Prowler 설치 (boto3 포함) + Jinja2 (HTML 보고서 생성)
RUN pip install --upgrade pip && pip install --no-cache-dir prowler==5.21.1 jinja2

# Prowler AWS Provider 동시성 제한 패치 (Throttling 방지)
# MAX_WORKERS 10 -> 5 로 하향 조정 및 검증
# 대용량 계정(예: REDACTED_ACCOUNT_ID)에서 API Throttling cascade 방지.
# adaptive retry 모드와 시너지로 throttling 빈도 극적 감소 기대.
RUN sed -i 's/^MAX_WORKERS = 10$/MAX_WORKERS = 5/' /usr/local/lib/python3.11/site-packages/prowler/providers/aws/lib/service/service.py && \
    grep -q "^MAX_WORKERS = 5$" /usr/local/lib/python3.11/site-packages/prowler/providers/aws/lib/service/service.py || \
    (echo "ERROR: Failed to patch Prowler MAX_WORKERS" && exit 1)

# Pre-check 스크립트 + API 매핑
COPY pre_check.py /opt/scr/pre_check.py
COPY unique_apis.json /opt/scr/unique_apis.json

# CSV 스트리밍 파서 (Lambda parser 대체) + 의존 모듈
# 3.2GB OCSF JSON 대신 1.5GB CSV를 csv.DictReader로 라인 단위 처리하여 메모리 ~10MB 고정
COPY parse_csv_to_summary.py /opt/scr/parse_csv_to_summary.py
COPY metadata.py /opt/scr/metadata.py
COPY descriptions_kr.py /opt/scr/descriptions_kr.py
COPY recommendations_kr.py /opt/scr/recommendations_kr.py
COPY titles_kr.py /opt/scr/titles_kr.py
COPY custom_severity_kisa.py /opt/scr/custom_severity_kisa.py
COPY scr_checklist.py /opt/scr/scr_checklist.py
COPY check_api_mapping.json /opt/scr/check_api_mapping.json
COPY report-template.html /opt/scr/report-template.html
COPY guide_links.json /opt/scr/guide_links.json

# Entrypoint 스크립트 복사
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh /opt/scr/pre_check.py /opt/scr/parse_csv_to_summary.py

ENTRYPOINT ["/entrypoint.sh"]
