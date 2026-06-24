#!/bin/bash
# Dev API Gateway 엔드포인트 일괄 생성
API_ID=REDACTED_APIID
ROOT_ID=xavyqg2gok
AUTH_ID=3fnuru
REGION=ap-northeast-2
ACCOUNT=REDACTED_ACCOUNT_ID

create_endpoint() {
  local path=$1
  local method=$2
  local lambda=$3
  local auth=${4:-COGNITO_USER_POOLS}
  
  # 리소스 생성 (경로 파싱)
  local parent_id=$ROOT_ID
  IFS='/' read -ra PARTS <<< "$path"
  for part in "${PARTS[@]}"; do
    if [ -z "$part" ]; then continue; fi
    existing=$(aws apigateway get-resources --rest-api-id $API_ID --region $REGION --query "items[?pathPart=='${part}'].id" --output text 2>/dev/null)
    if [ -n "$existing" ] && [ "$existing" != "None" ]; then
      parent_id=$existing
    else
      parent_id=$(aws apigateway create-resource --rest-api-id $API_ID --parent-id $parent_id --path-part "$part" --region $REGION --query 'id' --output text 2>&1)
    fi
  done
  
  # 메서드 생성
  if [ "$auth" = "NONE" ]; then
    aws apigateway put-method --rest-api-id $API_ID --resource-id $parent_id --http-method $method --authorization-type NONE --region $REGION >/dev/null 2>&1
  else
    aws apigateway put-method --rest-api-id $API_ID --resource-id $parent_id --http-method $method --authorization-type COGNITO_USER_POOLS --authorizer-id $AUTH_ID --region $REGION >/dev/null 2>&1
  fi
  
  # Lambda 통합
  LAMBDA_ARN="arn:aws:lambda:${REGION}:${ACCOUNT}:function:${lambda}"
  aws apigateway put-integration --rest-api-id $API_ID --resource-id $parent_id --http-method $method \
    --type AWS_PROXY --integration-http-method POST \
    --uri "arn:aws:apigateway:${REGION}:lambda:path/2015-03-31/functions/${LAMBDA_ARN}/invocations" \
    --region $REGION >/dev/null 2>&1
  
  # Lambda 권한 부여
  aws lambda add-permission --function-name $lambda \
    --statement-id "apigateway-${method}-$(echo $path | tr '/' '-')" \
    --action lambda:InvokeFunction \
    --principal apigateway.amazonaws.com \
    --source-arn "arn:aws:execute-api:${REGION}:${ACCOUNT}:${API_ID}/*/${method}$(echo /$path | sed 's|//|/|g')" \
    --region $REGION >/dev/null 2>&1
  
  echo "  ✓ $method /$path → $lambda"
}

# CORS OPTIONS 메서드 추가
add_cors() {
  local path=$1
  local parent_id=$ROOT_ID
  IFS='/' read -ra PARTS <<< "$path"
  for part in "${PARTS[@]}"; do
    if [ -z "$part" ]; then continue; fi
    existing=$(aws apigateway get-resources --rest-api-id $API_ID --region $REGION --query "items[?pathPart=='${part}'].id" --output text 2>/dev/null)
    if [ -n "$existing" ] && [ "$existing" != "None" ]; then
      parent_id=$existing
    fi
  done
  
  aws apigateway put-method --rest-api-id $API_ID --resource-id $parent_id --http-method OPTIONS --authorization-type NONE --region $REGION >/dev/null 2>&1
  aws apigateway put-integration --rest-api-id $API_ID --resource-id $parent_id --http-method OPTIONS \
    --type MOCK --request-templates '{"application/json":"{\"statusCode\":200}"}' --region $REGION >/dev/null 2>&1
  aws apigateway put-method-response --rest-api-id $API_ID --resource-id $parent_id --http-method OPTIONS --status-code 200 \
    --response-parameters '{"method.response.header.Access-Control-Allow-Headers":false,"method.response.header.Access-Control-Allow-Methods":false,"method.response.header.Access-Control-Allow-Origin":false}' --region $REGION >/dev/null 2>&1
  aws apigateway put-integration-response --rest-api-id $API_ID --resource-id $parent_id --http-method OPTIONS --status-code 200 \
    --response-parameters '{"method.response.header.Access-Control-Allow-Headers":"'"'"'Content-Type,Authorization'"'"'","method.response.header.Access-Control-Allow-Methods":"'"'"'GET,POST,PUT,DELETE,OPTIONS'"'"'","method.response.header.Access-Control-Allow-Origin":"'"'"'*'"'"'"}' --region $REGION >/dev/null 2>&1
}

echo "Creating API endpoints..."

create_endpoint "start-audit-fargate" "POST" "dev-scr-ondemand-start-fargate"
create_endpoint "check-status" "GET" "dev-scr-check-status"
create_endpoint "check-status/{jobId}" "GET" "dev-scr-check-status"
create_endpoint "my-jobs" "GET" "dev-scr-list-user-jobs"
create_endpoint "list-accounts" "GET" "dev-scr-list-accounts"
create_endpoint "get-results" "GET" "dev-scr-get-results"
create_endpoint "get-results/{jobId}" "GET" "dev-scr-get-results"
create_endpoint "manage-users" "GET" "dev-scr-user-management"
create_endpoint "manage-users" "POST" "dev-scr-user-management"
create_endpoint "manage-users/{username}" "GET" "dev-scr-user-management"
create_endpoint "manage-users/{username}" "DELETE" "dev-scr-user-management"
create_endpoint "manage-users/set-password" "POST" "dev-scr-user-management"
create_endpoint "manage-users/reset-password" "POST" "dev-scr-user-management"
create_endpoint "terminate-scan" "POST" "dev-scr-terminate-scan"
create_endpoint "delete-job" "POST" "dev-scr-delete-job"
create_endpoint "delete-job" "DELETE" "dev-scr-delete-job"
create_endpoint "schedules" "GET" "dev-scr-schedule-management"
create_endpoint "schedules" "POST" "dev-scr-schedule-management"
create_endpoint "schedules/{scheduleId}" "PUT" "dev-scr-schedule-management"
create_endpoint "schedules/{scheduleId}" "DELETE" "dev-scr-schedule-management"
create_endpoint "schedules/{scheduleId}/run" "POST" "dev-scr-schedule-management"
create_endpoint "scan-summary" "GET" "dev-scr-scan-summary"
create_endpoint "scan-summary/{accountId}" "GET" "dev-scr-scan-summary"
create_endpoint "scan-compare" "POST" "dev-scr-scan-compare"
create_endpoint "sync-accounts" "POST" "dev-scr-sync-accounts"

echo ""
echo "Adding CORS..."
for p in start-audit-fargate check-status my-jobs list-accounts get-results manage-users terminate-scan delete-job schedules scan-summary scan-compare sync-accounts; do
  add_cors "$p"
done

echo ""
echo "Deploying API..."
aws apigateway create-deployment --rest-api-id $API_ID --stage-name prod --region $REGION --query 'id' --output text 2>&1

echo ""
echo "API URL: https://${API_ID}.execute-api.${REGION}.amazonaws.com/prod"
