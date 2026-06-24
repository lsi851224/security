#!/bin/bash

ROLE_NAME="${ROLE_NAME:-SaltwareCrossAccount}"
# EXTERNAL_ID가 빈 문자열이면 그대로 빈 값 유지 (기본값 대체 안 함)
if [ -z "${EXTERNAL_ID+x}" ]; then
    EXTERNAL_ID="REDACTED_EXTERNAL_ID"
fi

# External ID 파라미터 구성 (비어있으면 생략)
EXT_ID_PARAM=""
if [ -n "$EXTERNAL_ID" ]; then
    EXT_ID_PARAM="--external-id $EXTERNAL_ID"
fi

echo "=== Prowler Fargate 실행 시작 ==="
echo "Job ID: $JOB_ID"
echo "Account ID: $ACCOUNT_ID"
echo "Framework: $FRAMEWORK"
echo "Role Name: $ROLE_NAME"
echo "External ID: $EXTERNAL_ID"

# 상태 업데이트 함수
update_status() {
    local status=$1
    local progress=$2
    local message=$3
    
    local start_time=""
    local task_arn=""
    local task_id=""
    local old_status=""
    (
        unset AWS_ACCESS_KEY_ID
        unset AWS_SECRET_ACCESS_KEY
        unset AWS_SESSION_TOKEN
        aws s3 cp s3://$S3_BUCKET/jobs/$JOB_ID/status.json /tmp/old_status.json --region ap-northeast-2 2>/dev/null
    )
    
    if [ -f /tmp/old_status.json ]; then
        start_time=$(jq -r '.startTime // empty' /tmp/old_status.json 2>/dev/null)
        task_arn=$(jq -r '.taskArn // empty' /tmp/old_status.json 2>/dev/null)
        task_id=$(jq -r '.taskId // empty' /tmp/old_status.json 2>/dev/null)
        old_status=$(jq -r '.status // empty' /tmp/old_status.json 2>/dev/null)
    fi
    
    # Terminated 상태면 즉시 종료
    if [ "$old_status" = "Terminated" ] || [ "$old_status" = "TERMINATED" ]; then
        echo "[$(date)] 점검이 중지되었습니다 (status: $old_status). 프로세스를 종료합니다."
        exit 0
    fi
    
    if [ -z "$start_time" ]; then
        start_time="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    fi
    
    # taskArn/taskId JSON 필드 (있으면 포함, 없으면 생략)
    local task_fields=""
    if [ -n "$task_arn" ]; then
        task_fields="\"taskArn\": \"$task_arn\", \"taskId\": \"$task_id\","
    fi
    
    cat > /tmp/status.json << EOL
{
    "status": "$status",
    "progress": $progress,
    "message": "$message",
    "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "startTime": "$start_time",
    ${task_fields}
    "jobId": "$JOB_ID",
    "executionMode": "FARGATE",
    "accountId": "$ACCOUNT_ID",
    "framework": "$FRAMEWORK",
    "outputFormat": "$OUTPUT_FORMAT"
}
EOL
    
    # S3 업로드 재시도 (최대 3회)
    local max_retries=3
    local retry_count=0
    
    while [ $retry_count -lt $max_retries ]; do
        (
            unset AWS_ACCESS_KEY_ID
            unset AWS_SECRET_ACCESS_KEY
            unset AWS_SESSION_TOKEN
            aws s3 cp /tmp/status.json s3://$S3_BUCKET/jobs/$JOB_ID/status.json --region ap-northeast-2 2>&1
        )
        
        if [ $? -eq 0 ]; then
            # DynamoDB 업데이트 (상태 변경 시점만: STARTING, COMPLETED, FAILED, Terminated)
            if [ "$status" = "STARTING" ] || [ "$status" = "COMPLETED" ] || [ "$status" = "FAILED" ] || [ "$status" = "Terminated" ]; then
                local job_username=$(echo "$JOB_ID" | cut -d'-' -f2)
                (
                    unset AWS_ACCESS_KEY_ID
                    unset AWS_SECRET_ACCESS_KEY
                    unset AWS_SESSION_TOKEN
                    aws dynamodb update-item \
                        --table-name ${DDB_TABLE:-dev-scr-job-metadata} \
                        --key "{\"username\":{\"S\":\"$job_username\"},\"jobId\":{\"S\":\"$JOB_ID\"}}" \
                        --update-expression "SET #s = :s, progress = :p, message = :m, #ts = :t" \
                        --expression-attribute-names '{"#s":"status","#ts":"timestamp"}' \
                        --expression-attribute-values "{\":s\":{\"S\":\"$status\"},\":p\":{\"N\":\"$progress\"},\":m\":{\"S\":\"$message\"},\":t\":{\"S\":\"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"}}" \
                        --region ap-northeast-2 2>/dev/null
                ) || echo "[WARNING] DynamoDB update failed (non-fatal)"
            fi
            return 0
        fi
        
        retry_count=$((retry_count + 1))
        echo "[WARNING] S3 업로드 실패, 재시도 $retry_count/$max_retries"
        sleep 2
    done
    
    echo "[ERROR] S3 상태 업로드 최종 실패"
    return 1
}

# Prowler 버전 확인
update_status "RUNNING" 10 "Prowler 확인 중..."
prowler -v

# Cross-account 인증
update_status "RUNNING" 12 "Cross-account 인증 중..."
echo "=== Cross-account 인증 시작 ==="
echo "Account ID: $ACCOUNT_ID"
echo "Is External: $IS_EXTERNAL"

# ========== 외부 계정 vs 조직 계정 분기 ==========
if [ "$IS_EXTERNAL" = "True" ]; then
    echo "[INFO] ===== 외부 계정 Role 기반 인증 모드 ====="
    
    # Step 1: Fargate Task Role → SAsystem-crossaccount-Role
    update_status "RUNNING" 13 "SAsystem crossaccount Role 접근 중..."
    echo "[$(date)] Step 1: SAsystem-crossaccount-Role assume 시도..."
    
    SHORT_SESSION="ext-sa-${JOB_ID:0:54}"
    aws sts assume-role \
        --role-arn "${SASYSTEM_ROLE_ARN:-arn:aws:iam::REDACTED_ACCOUNT_ID:role/SAsystem-crossaccount-Role}" \
        --role-session-name "$SHORT_SESSION" \
        --region ap-northeast-2 > /tmp/sasystem_role.json 2>&1
    
    SASYSTEM_EXIT_CODE=$?
    
    if [ $SASYSTEM_EXIT_CODE -ne 0 ]; then
        echo "[ERROR] SAsystem crossaccount Role assume 실패"
        cat /tmp/sasystem_role.json
        update_status "FAILED" 0 "외부 계정 인증 실패: SAsystem Role 접근 불가"
        exit 1
    fi
    
    echo "[$(date)] SAsystem crossaccount Role assume 성공"
    export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/sasystem_role.json)
    export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/sasystem_role.json)
    export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/sasystem_role.json)
    export AWS_DEFAULT_REGION=ap-northeast-2
    
    # Step 2: SAsystem-crossaccount-Role → Main Payer crossaccount Role
    update_status "RUNNING" 13 "Main Payer Role 접근 중..."
    echo "[$(date)] Step 2: Main Payer crossaccount Role assume 시도..."
    
    SHORT_SESSION="ext-main-${JOB_ID:0:53}"
    aws sts assume-role \
        --role-arn "${PAYER_ROLE_ARN:-arn:aws:iam::REDACTED_ACCOUNT_ID:role/crossaccount}" \
        --role-session-name "$SHORT_SESSION" \
        --external-id "REDACTED_EXTERNAL_ID" \
        --region ap-northeast-2 > /tmp/main_role.json 2>&1
    
    MAIN_EXIT_CODE=$?
    
    if [ $MAIN_EXIT_CODE -ne 0 ]; then
        echo "[ERROR] Main Payer crossaccount Role assume 실패"
        cat /tmp/main_role.json
        update_status "FAILED" 0 "외부 계정 인증 실패: Main Payer Role 접근 불가"
        exit 1
    fi
    
    echo "[$(date)] Main Payer crossaccount Role assume 성공"
    export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/main_role.json)
    export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/main_role.json)
    export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/main_role.json)
    export AWS_DEFAULT_REGION=ap-northeast-2
    
    # Step 3: Main Payer crossaccount Role → 외부 계정 $ROLE_NAME Role
    update_status "RUNNING" 14 "외부 계정 Role 접근 중..."
    echo "[$(date)] Step 3: 외부 계정 $ROLE_NAME Role assume 시도 (Role 기반)..."
    
    SHORT_SESSION="ext-${JOB_ID:0:59}"
    aws sts assume-role \
        --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
        --role-session-name "$SHORT_SESSION" \
        $EXT_ID_PARAM \
        --region ap-northeast-2 > /tmp/external_role.json 2>&1
    
    EXTERNAL_EXIT_CODE=$?
    
    if [ $EXTERNAL_EXIT_CODE -eq 0 ]; then
        echo "[$(date)] 외부 계정 Role assume 성공 (3단계 역할 체이닝 완료)"
        
        export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/external_role.json)
        export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/external_role.json)
        export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/external_role.json)
        export AWS_DEFAULT_REGION=ap-northeast-2
        
        update_status "RUNNING" 15 "외부 계정 인증 완료, Prowler 스캔 시작..."
    else
        echo "[$(date)] Role 기반 외부 계정 assume 실패 - User 방식으로 전환"
        cat /tmp/external_role.json
        
        # User 방식 fallback: Secrets Manager에서 User 자격증명으로 assume
        update_status "RUNNING" 14 "외부 계정 User 방식 접근 중..."
        
        # Fargate Task Role로 복원 (Secrets Manager 접근용)
        unset AWS_ACCESS_KEY_ID
        unset AWS_SECRET_ACCESS_KEY
        unset AWS_SESSION_TOKEN
        
        SECRET_VALUE=$(aws secretsmanager get-secret-value --secret-id "REDACTED_SECRET_NAME" --query SecretString --output text --region ap-northeast-2 2>&1)
        
        if [ $? -eq 0 ]; then
            echo "[$(date)] Secrets Manager 조회 성공"
            
            ACCESS_KEY=$(echo $SECRET_VALUE | jq -r '."/access-key/crossaccount"')
            SECRET_KEY=$(echo $SECRET_VALUE | jq -r '."/secret-key/crossaccount"')
            
            export AWS_ACCESS_KEY_ID=$ACCESS_KEY
            export AWS_SECRET_ACCESS_KEY=$SECRET_KEY
            unset AWS_SESSION_TOKEN
            export AWS_DEFAULT_REGION=ap-northeast-2
            
            echo "[$(date)] Main Payer User 자격증명 설정 완료, 외부 계정 Role assume 시도..."
            
            SHORT_SESSION="ext-user-${JOB_ID:0:55}"
            aws sts assume-role \
                --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
                --role-session-name "$SHORT_SESSION" \
                $EXT_ID_PARAM \
                --region ap-northeast-2 > /tmp/external_user_role.json 2>&1
            
            EXT_USER_EXIT_CODE=$?
            
            if [ $EXT_USER_EXIT_CODE -eq 0 ]; then
                echo "[$(date)] User 방식 외부 계정 assume 성공"
                
                export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/external_user_role.json)
                export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/external_user_role.json)
                export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/external_user_role.json)
                export AWS_DEFAULT_REGION=ap-northeast-2
                
                update_status "RUNNING" 15 "외부 계정 User 방식 인증 성공, Prowler 스캔 시작..."
            else
                echo "[ERROR] User 방식 외부 계정 assume 실패"
                cat /tmp/external_user_role.json
                update_status "FAILED" 0 "외부 계정 인증 실패: $ROLE_NAME Role을 찾을 수 없거나 Trust Policy가 올바르지 않습니다"
                exit 1
            fi
        else
            echo "[ERROR] Secrets Manager 조회 실패"
            update_status "FAILED" 0 "외부 계정 인증 실패: Secrets Manager 접근 불가"
            exit 1
        fi
    fi

else
    # ========== 조직 계정 인증 (기존 로직) ==========
    echo "[INFO] ===== 조직 계정 인증 모드 ====="

# 3단계 Role 체이닝
# Step 1: Fargate Task Role → SAsystem-crossaccount-Role
update_status "RUNNING" 13 "SAsystem crossaccount Role 접근 시도 중..."
echo "[$(date)] Step 1: SAsystem-crossaccount-Role assume 시도..."

aws sts assume-role \
    --role-arn "${SASYSTEM_ROLE_ARN:-arn:aws:iam::REDACTED_ACCOUNT_ID:role/SAsystem-crossaccount-Role}" \
    --role-session-name "fg-sa-${JOB_ID:0:58}" \
    --region ap-northeast-2 > /tmp/sasystem_role_result.json 2>&1

SASYSTEM_ROLE_EXIT_CODE=$?

if [ $SASYSTEM_ROLE_EXIT_CODE -eq 0 ]; then
    echo "[$(date)] SAsystem crossaccount Role assume 성공"
    
    # SAsystem crossaccount Role 자격 증명 설정
    export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/sasystem_role_result.json)
    export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/sasystem_role_result.json)
    export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/sasystem_role_result.json)
    export AWS_DEFAULT_REGION=ap-northeast-2
    
    # Step 2: SAsystem crossaccount Role → Main Payer crossaccount Role
    update_status "RUNNING" 13 "Main Payer Role 접근 시도 중..."
    echo "[$(date)] Step 2: Main Payer crossaccount Role assume 시도..."
    
    aws sts assume-role \
        --role-arn "${PAYER_ROLE_ARN:-arn:aws:iam::REDACTED_ACCOUNT_ID:role/crossaccount}" \
        --role-session-name "fg-main-${JOB_ID:0:56}" \
        --external-id "REDACTED_EXTERNAL_ID" \
        --region ap-northeast-2 > /tmp/main_role_result.json 2>&1
    
    MAIN_ROLE_EXIT_CODE=$?
    
    if [ $MAIN_ROLE_EXIT_CODE -eq 0 ]; then
        echo "[$(date)] Main Payer crossaccount Role assume 성공"
        
        # Main Payer Role 자격 증명으로 교체
        export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/main_role_result.json)
        export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/main_role_result.json)
        export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/main_role_result.json)
        export AWS_DEFAULT_REGION=ap-northeast-2
        
        # Step 3: Main Payer Role → 고객 계정 Role
        update_status "RUNNING" 14 "고객 계정 Role 접근 시도 중..."
        echo "[$(date)] Step 3: 고객 계정 Role assume 시도..."
        
        aws sts assume-role \
            --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
            --role-session-name "fg-${JOB_ID:0:61}" \
            $EXT_ID_PARAM \
            --region ap-northeast-2 > /tmp/customer_role_result.json 2>&1
        
        CUSTOMER_ROLE_EXIT_CODE=$?
        
        if [ $CUSTOMER_ROLE_EXIT_CODE -eq 0 ]; then
            echo "[$(date)] 고객 계정 Role assume 성공 (3단계 역할 체이닝 완료)"
            
            # 고객 계정 자격 증명으로 교체
            export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/customer_role_result.json)
            export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/customer_role_result.json)
            export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/customer_role_result.json)
            export AWS_DEFAULT_REGION=ap-northeast-2
            
            update_status "RUNNING" 15 "Role 체이닝 인증 성공, Prowler 스캔 시작..."
        else
            echo "[$(date)] 고객 계정 Role assume 실패 - User 방식으로 전환"
            cat /tmp/customer_role_result.json
            
            # User 방식 fallback
            update_status "RUNNING" 13 "고객 계정 User 방식 접근 중..."
            
            # Fargate Task Role로 복원 (Secrets Manager 접근용)
            unset AWS_ACCESS_KEY_ID
            unset AWS_SECRET_ACCESS_KEY
            unset AWS_SESSION_TOKEN
            
            SECRET_VALUE=$(aws secretsmanager get-secret-value --secret-id "REDACTED_SECRET_NAME" --query SecretString --output text --region ap-northeast-2 2>&1)
            
            if [ $? -eq 0 ]; then
                echo "[$(date)] Secrets Manager 조회 성공"
                
                ACCESS_KEY=$(echo $SECRET_VALUE | jq -r '."/access-key/crossaccount"')
                SECRET_KEY=$(echo $SECRET_VALUE | jq -r '."/secret-key/crossaccount"')
                
                export AWS_ACCESS_KEY_ID=$ACCESS_KEY
                export AWS_SECRET_ACCESS_KEY=$SECRET_KEY
                unset AWS_SESSION_TOKEN
                export AWS_DEFAULT_REGION=ap-northeast-2
                
                echo "[$(date)] Main Payer AccessKey 설정 완료, 고객 계정 Role assume 시도..."
                update_status "RUNNING" 14 "고객 계정 Role assume 중..."
                
                aws sts assume-role \
                    --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
                    --role-session-name "fg-user-${JOB_ID:0:56}" \
                    $EXT_ID_PARAM \
                    --region ap-northeast-2 > /tmp/user_role.json 2>&1
                
                USER_ROLE_EXIT_CODE=$?
                
                if [ $USER_ROLE_EXIT_CODE -eq 0 ]; then
                    echo "[$(date)] User 방식 assume-role 성공"
                    
                    export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/user_role.json)
                    export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/user_role.json)
                    export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/user_role.json)
                    export AWS_DEFAULT_REGION=ap-northeast-2
                    
                    echo "[$(date)] User 방식 인증 성공 (고객 계정 접근)"
                    update_status "RUNNING" 15 "User 방식 인증 성공, Prowler 스캔 시작..."
                else
                    echo "[ERROR] User 방식 assume-role 실패"
                    cat /tmp/user_role.json
                    update_status "FAILED" 0 "인증 실패: 고객 계정 Role assume 실패"
                    exit 1
                fi
            else
                echo "[ERROR] Secrets Manager 조회 실패"
                update_status "FAILED" 0 "인증 실패: Secrets Manager 접근 불가"
                exit 1
            fi
        fi
    else
        echo "[$(date)] Main Payer Role assume 실패 - User 방식으로 전환"
        cat /tmp/main_role_result.json
        
        # User 방식 fallback
        update_status "RUNNING" 13 "고객 계정 User 방식 접근 중..."
        
        # Fargate Task Role로 복원 (Secrets Manager 접근용)
        unset AWS_ACCESS_KEY_ID
        unset AWS_SECRET_ACCESS_KEY
        unset AWS_SESSION_TOKEN
        
        SECRET_VALUE=$(aws secretsmanager get-secret-value --secret-id "REDACTED_SECRET_NAME" --query SecretString --output text --region ap-northeast-2 2>&1)
        
        if [ $? -eq 0 ]; then
            echo "[$(date)] Secrets Manager 조회 성공"
            
            ACCESS_KEY=$(echo $SECRET_VALUE | jq -r '."/access-key/crossaccount"')
            SECRET_KEY=$(echo $SECRET_VALUE | jq -r '."/secret-key/crossaccount"')
            
            export AWS_ACCESS_KEY_ID=$ACCESS_KEY
            export AWS_SECRET_ACCESS_KEY=$SECRET_KEY
            unset AWS_SESSION_TOKEN
            export AWS_DEFAULT_REGION=ap-northeast-2
            
            echo "[$(date)] Main Payer AccessKey 설정 완료, 고객 계정 Role assume 시도..."
            update_status "RUNNING" 14 "고객 계정 Role assume 중..."
            
            aws sts assume-role \
                --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
                --role-session-name "fg-user-${JOB_ID:0:56}" \
                $EXT_ID_PARAM \
                --region ap-northeast-2 > /tmp/user_role.json 2>&1
            
            USER_ROLE_EXIT_CODE=$?
            
            if [ $USER_ROLE_EXIT_CODE -eq 0 ]; then
                echo "[$(date)] User 방식 assume-role 성공"
                
                export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/user_role.json)
                export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/user_role.json)
                export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/user_role.json)
                export AWS_DEFAULT_REGION=ap-northeast-2
                
                echo "[$(date)] User 방식 인증 성공 (고객 계정 접근)"
                update_status "RUNNING" 15 "User 방식 인증 성공, Prowler 스캔 시작..."
            else
                echo "[ERROR] User 방식 assume-role 실패"
                cat /tmp/user_role.json
                update_status "FAILED" 0 "인증 실패: 고객 계정 Role assume 실패"
                exit 1
            fi
        else
            echo "[ERROR] Secrets Manager 조회 실패"
            update_status "FAILED" 0 "인증 실패: Secrets Manager 접근 불가"
            exit 1
        fi
    fi
else
    echo "[$(date)] SAsystem crossaccount Role assume 실패 - User 방식으로 전환"
    cat /tmp/sasystem_role_result.json
    cat /tmp/main_role_result.json
    
    update_status "RUNNING" 13 "고객 계정 User 방식 접근 중..."
    
    SECRET_VALUE=$(aws secretsmanager get-secret-value --secret-id "REDACTED_SECRET_NAME" --query SecretString --output text --region ap-northeast-2 2>&1)
    
    if [ $? -eq 0 ]; then
        echo "[$(date)] Secrets Manager 조회 성공"
        
        ACCESS_KEY=$(echo $SECRET_VALUE | jq -r '."/access-key/crossaccount"')
        SECRET_KEY=$(echo $SECRET_VALUE | jq -r '."/secret-key/crossaccount"')
        
        export AWS_ACCESS_KEY_ID=$ACCESS_KEY
        export AWS_SECRET_ACCESS_KEY=$SECRET_KEY
        unset AWS_SESSION_TOKEN
        export AWS_DEFAULT_REGION=ap-northeast-2
        
        echo "[$(date)] Main Payer AccessKey 설정 완료, 고객 계정 Role assume 시도..."
        update_status "RUNNING" 14 "고객 계정 Role assume 중..."
        
        aws sts assume-role \
            --role-arn "arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME" \
            --role-session-name "fg-user-${JOB_ID:0:56}" \
            $EXT_ID_PARAM \
            --region ap-northeast-2 > /tmp/user_role.json 2>&1
        
        USER_ROLE_EXIT_CODE=$?
        
        if [ $USER_ROLE_EXIT_CODE -eq 0 ]; then
            echo "[$(date)] User 방식 assume-role 성공"
            
            export AWS_ACCESS_KEY_ID=$(jq -r '.Credentials.AccessKeyId' /tmp/user_role.json)
            export AWS_SECRET_ACCESS_KEY=$(jq -r '.Credentials.SecretAccessKey' /tmp/user_role.json)
            export AWS_SESSION_TOKEN=$(jq -r '.Credentials.SessionToken' /tmp/user_role.json)
            export AWS_DEFAULT_REGION=ap-northeast-2
            
            echo "[$(date)] User 방식 인증 성공 (고객 계정 접근)"
            update_status "RUNNING" 15 "User 방식 인증 성공, Prowler 스캔 시작..."
        else
            echo "[ERROR] User 방식 assume-role 실패"
            cat /tmp/user_role.json
            update_status "FAILED" 0 "인증 실패: 고객 계정 Role assume 실패"
            exit 1
        fi
    else
        echo "[ERROR] Secrets Manager 조회 실패"
        update_status "FAILED" 0 "인증 실패: Secrets Manager 접근 불가"
        exit 1
    fi
fi

fi
# ========== 외부 계정 vs 조직 계정 분기 종료 ==========

# ========== Prowler 실행 환경 최적화 ==========
# AWS SDK 재시도 설정 (adaptive 모드):
# - 대규모 계정에서 발생하는 API Throttling 다발 문제 해결.
# - adaptive 모드: 클라이언트 측 토큰 버킷으로 호출 속도 동적 조절.
#   Throttling 받으면 다음 호출 자체를 늦춰 cascade를 방지.
# - AWS_MAX_ATTEMPTS=4: 충분한 재시도 + adaptive backoff
export AWS_RETRY_MODE=adaptive
export AWS_MAX_ATTEMPTS=4
echo "[INFO] AWS SDK 재시도 설정: AWS_RETRY_MODE=$AWS_RETRY_MODE, AWS_MAX_ATTEMPTS=$AWS_MAX_ATTEMPTS"

# Prowler 실행
update_status "RUNNING" 15 "Prowler 스캔 실행 중..."

mkdir -p /tmp/prowler-output

# 커스텀 프레임워크는 기본 프레임워크로 매핑
PROWLER_FRAMEWORK="$FRAMEWORK"
if [ "$FRAMEWORK" = "kisa_isms_p_2023_korean_aws_custom" ]; then
    PROWLER_FRAMEWORK="kisa_isms_p_2023_korean_aws"
    echo "[INFO] Using custom severity - running base framework: $PROWLER_FRAMEWORK"
fi

# ========== Pre-check: IAM Policy Simulator ==========
# 537개 평가 항목이 사용하는 339개 고유 API의 권한 상태를 사전 검증.
# 차단된 API는 access-denied-pre-check.json에 기록되며,
# parser가 누락 체크 분류 시 이 데이터를 사용 (오탐 0%).
echo "[INFO] 사전 권한 검증 (IAM Policy Simulator) 시작..."
update_status "RUNNING" 14 "권한 시뮬레이션 중..."

PRECHECK_OUTPUT=/tmp/prowler-output/access-denied-pre-check.json
mkdir -p /tmp/prowler-output

python3 /opt/scr/pre_check.py "$PRECHECK_OUTPUT" /opt/scr/unique_apis.json 2>&1 | tee /tmp/precheck.log
PRECHECK_EXIT=${PIPESTATUS[0]}

if [ $PRECHECK_EXIT -eq 0 ] && [ -f "$PRECHECK_OUTPUT" ]; then
    PRECHECK_DENIED=$(jq -r '.deniedCount // 0' "$PRECHECK_OUTPUT" 2>/dev/null)
    PRECHECK_ALLOWED=$(jq -r '.allowedCount // 0' "$PRECHECK_OUTPUT" 2>/dev/null)
    echo "[INFO] 사전 권한 검증 완료: ${PRECHECK_ALLOWED} allowed, ${PRECHECK_DENIED} denied"
else
    echo "[WARN] 사전 권한 검증 실패 (Exit: $PRECHECK_EXIT). Prowler 실행은 계속 진행."
fi
# ========== Pre-check 종료 ==========

echo "[INFO] Prowler 명령어 실행 시작..."
# 프레임워크별 출력 형식 분기:
# - SCR 커스텀: json-ocsf + csv 만 (한글 HTML 보고서는 scr-report-generator가 별도 생성)
#   대용량 계정에서 Prowler 내부 HTML 렌더링 메모리 60~70% 회피 목적
# - 그 외 프레임워크 (CIS, KISA ISMS-P 원본, AWS Well-Architected 등):
#   json-ocsf + csv + html (Prowler 자체 HTML 보고서 사용자에게 제공)
if [ "$FRAMEWORK" = "kisa_isms_p_2023_korean_aws_custom" ]; then
    OUTPUT_FORMATS="json-ocsf csv"
else
    OUTPUT_FORMATS="json-ocsf csv html"
fi
echo "[INFO] Output formats: $OUTPUT_FORMATS"

python3 -u $(which prowler) aws \
    --region ap-northeast-2 \
    --compliance $PROWLER_FRAMEWORK \
    --output-formats $OUTPUT_FORMATS \
    --output-directory /tmp/prowler-output \
    --aws-retries-max-attempts 4 \
    --log-level DEBUG 2>&1 | tee /tmp/prowler.log &

PROWLER_PID=$!
echo "[INFO] Prowler PID: $PROWLER_PID"
echo "[INFO] Prowler 로그는 실시간으로 출력됩니다..."

# 프레임워크별 체크 수 설정
if [[ "$FRAMEWORK" == "kisa_isms_p_2023_korean_aws_custom" ]]; then
    # Saltware SCR 프레임워크만 537개 고정 (파싱 대상)
    TOTAL_CHECKS=537
    echo "[INFO] Saltware SCR 프레임워크 체크 수: $TOTAL_CHECKS"
else
    # 다른 모든 프레임워크는 Prowler 출력에서 실제 체크 수 추출
    TOTAL_CHECKS=0
    for i in {1..30}; do
        TOTAL_CHECKS=$(grep -oP "Executing \K[0-9]+" /tmp/prowler.log 2>/dev/null | head -1)
        if [ -n "$TOTAL_CHECKS" ] && [ "$TOTAL_CHECKS" -gt 0 ]; then
            echo "[INFO] 프레임워크 총 체크 수: $TOTAL_CHECKS"
            break
        fi
        sleep 1
    done
    
    if [ -z "$TOTAL_CHECKS" ] || [ "$TOTAL_CHECKS" -eq 0 ]; then
        TOTAL_CHECKS=500  # 기본값
        echo "[WARNING] 체크 수 파싱 실패, 기본값 사용: $TOTAL_CHECKS"
    fi
fi

# 진행률 모니터링
LAST_COMPLETED=0

while kill -0 $PROWLER_PID 2>/dev/null; do
    # DEBUG 로그에서 체크 실행 카운트 (여러 패턴 시도)
    COMPLETED=$(grep -c "Executing check\|Running check\|Check.*started" /tmp/prowler.log 2>/dev/null || echo "0")
    COMPLETED=${COMPLETED:-0}
    
    # 숫자인지 확인
    if ! [[ "$COMPLETED" =~ ^[0-9]+$ ]]; then
        COMPLETED=0
    fi
    
    # 537개 초과 방지
    if [ $COMPLETED -gt $TOTAL_CHECKS ]; then
        COMPLETED=$TOTAL_CHECKS
    fi
    
    if [ $TOTAL_CHECKS -gt 0 ]; then
        PROGRESS=$((15 + COMPLETED * 75 / TOTAL_CHECKS))
        if [ $PROGRESS -gt 90 ]; then
            PROGRESS=90
        fi
        MESSAGE="스캔 중: $COMPLETED / $TOTAL_CHECKS 체크 완료"
    else
        PROGRESS=15
        MESSAGE="스캔 초기화 중..."
    fi
    
    RESULT_COUNT=$(ls /tmp/prowler-output/*.html 2>/dev/null | wc -l)
    if [ $RESULT_COUNT -gt 0 ]; then
        PROGRESS=95
        MESSAGE="결과 파일 생성 완료, 업로드 준비 중..."
    fi
    
    update_status "RUNNING" $PROGRESS "$MESSAGE"
    sleep 10
done

wait $PROWLER_PID
PROWLER_EXIT_CODE=$?

echo "[INFO] Prowler 종료 코드: $PROWLER_EXIT_CODE"

if [ $PROWLER_EXIT_CODE -ne 0 ] && [ $PROWLER_EXIT_CODE -ne 3 ]; then
    echo "[ERROR] Prowler 실행 실패"
    tail -50 /tmp/prowler.log
    update_status "FAILED" 0 "Prowler 실행 실패 (Exit Code: $PROWLER_EXIT_CODE)"
    exit 1
fi

# 결과 파일 확인
if [ ! -d "/tmp/prowler-output" ] || [ -z "$(ls -A /tmp/prowler-output 2>/dev/null)" ]; then
    echo "[ERROR] 결과 파일이 생성되지 않음"
    update_status "FAILED" 0 "결과 파일 생성 실패"
    exit 1
fi

# 결과 업로드 (Task Role로 복원)
update_status "RUNNING" 92 "결과 파일 업로드 중..."

unset AWS_ACCESS_KEY_ID
unset AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN
export AWS_DEFAULT_REGION=ap-northeast-2

aws s3 sync /tmp/prowler-output s3://$S3_BUCKET/jobs/$JOB_ID/results/ --region ap-northeast-2 2>&1

if [ $? -ne 0 ]; then
    echo "[ERROR] S3 업로드 실패"
    update_status "FAILED" 95 "결과 파일 업로드 실패"
    exit 1
fi

# ========== CSV 스트리밍 파서 (Lambda parser 대체) ==========
# 3.2GB OCSF JSON 대신 1.5GB CSV를 csv.DictReader로 라인 단위 처리.
# 메모리 ~10MB 고정으로 Lambda 10GB 한계를 우회.
# Saltware SCR 프레임워크에서만 summary 생성, 다른 프레임워크는 스크립트 내부에서 스킵.
update_status "RUNNING" 94 "CSV 파싱 및 요약 생성 중..."
echo "[INFO] CSV 스트리밍 파싱 시작..."

CSV_FILE=$(ls /tmp/prowler-output/*.csv 2>/dev/null | head -1)
if [ -z "$CSV_FILE" ] || [ ! -f "$CSV_FILE" ]; then
    echo "[ERROR] Prowler CSV 결과 파일을 찾을 수 없음"
    ls -la /tmp/prowler-output/ || true
    update_status "FAILED" 95 "Prowler CSV 결과 파일 누락"
    exit 1
fi

CSV_SIZE_MB=$(du -m "$CSV_FILE" | cut -f1)
echo "[INFO] CSV: $CSV_FILE (${CSV_SIZE_MB} MB)"

PRECHECK_PATH=/tmp/prowler-output/access-denied-pre-check.json
if [ ! -f "$PRECHECK_PATH" ]; then
    PRECHECK_PATH=""
fi

python3 -u /opt/scr/parse_csv_to_summary.py \
    "$CSV_FILE" "$JOB_ID" "$S3_BUCKET" "$PRECHECK_PATH" 2>&1 | tee /tmp/parse_summary.log
PARSER_EXIT=${PIPESTATUS[0]}

if [ $PARSER_EXIT -ne 0 ]; then
    echo "[ERROR] CSV 파싱 실패 (Exit: $PARSER_EXIT)"
    tail -30 /tmp/parse_summary.log || true
    update_status "FAILED" 95 "요약 생성 실패 (Parser Exit: $PARSER_EXIT)"
    exit 1
fi
echo "[INFO] Summary 생성 완료"

# ========== Report Generator Lambda 직접 호출 ==========
# Fargate에서 HTML 보고서를 직접 생성하므로 Lambda 호출 불필요.
# parse_csv_to_summary.py가 summary + HTML + detail JSON을 모두 생성하고 S3에 업로드함.
# ========== CSV 파싱 + 보고서 호출 종료 ==========

# 결과 파일 목록 생성
RESULT_FILES_JSON="["
FIRST=true
for file in /tmp/prowler-output/*; do
    if [ -f "$file" ]; then
        FILENAME=$(basename "$file")
        FILESIZE=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null)
        S3_URL="https://$S3_BUCKET.s3.amazonaws.com/jobs/$JOB_ID/results/$FILENAME"
        
        if [ "$FIRST" = true ]; then
            FIRST=false
        else
            RESULT_FILES_JSON="$RESULT_FILES_JSON,"
        fi
        
        RESULT_FILES_JSON="$RESULT_FILES_JSON{\"fileName\":\"$FILENAME\",\"url\":\"$S3_URL\",\"size\":$FILESIZE}"
    fi
done
RESULT_FILES_JSON="$RESULT_FILES_JSON]"

# 완료 상태 업데이트 (resultFiles 포함)
cat > /tmp/status.json << EOL
{
    "status": "COMPLETED",
    "progress": 100,
    "message": "스캔 완료",
    "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "startTime": "$(jq -r '.startTime // empty' /tmp/old_status.json 2>/dev/null || date -u +%Y-%m-%dT%H:%M:%SZ)",
    "jobId": "$JOB_ID",
    "executionMode": "FARGATE",
    "accountId": "$ACCOUNT_ID",
    "framework": "$FRAMEWORK",
    "outputFormat": "$OUTPUT_FORMAT",
    "resultFiles": $RESULT_FILES_JSON
}
EOL

aws s3 cp /tmp/status.json s3://$S3_BUCKET/jobs/$JOB_ID/status.json --region ap-northeast-2 2>&1

# DynamoDB COMPLETED 상태 업데이트
job_username=$(echo "$JOB_ID" | cut -d'-' -f2)
aws dynamodb update-item \
    --table-name ${DDB_TABLE:-dev-scr-job-metadata} \
    --key "{\"username\":{\"S\":\"$job_username\"},\"jobId\":{\"S\":\"$JOB_ID\"}}" \
    --update-expression "SET #s = :s, progress = :p, message = :m, #ts = :t" \
    --expression-attribute-names '{"#s":"status","#ts":"timestamp"}' \
    --expression-attribute-values "{\":s\":{\"S\":\"COMPLETED\"},\":p\":{\"N\":\"100\"},\":m\":{\"S\":\"스캔 완료\"},\":t\":{\"S\":\"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"}}" \
    --region ap-northeast-2 2>/dev/null || echo "[WARNING] DynamoDB COMPLETED update failed (non-fatal)"

echo "=== Prowler 스캔 완료 ==="
