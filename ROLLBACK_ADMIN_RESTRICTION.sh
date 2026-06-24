#!/bin/bash

# 관리자 권한 제한 기능 롤백 스크립트
# 생성일: 2026-03-09
# 백업 디렉토리: backup-admin-restriction-20260309-001805

set -e

BACKUP_DIR="/home/ec2-user/prowler-automation/backup-admin-restriction-20260309-001805"
LAMBDA_FUNCTION="prowler-get-results"
S3_BUCKET="scr.salt-test.com"

echo "=========================================="
echo "관리자 권한 제한 기능 롤백 시작"
echo "=========================================="
echo ""

# 백업 디렉토리 확인
if [ ! -d "$BACKUP_DIR" ]; then
    echo "❌ 백업 디렉토리를 찾을 수 없습니다: $BACKUP_DIR"
    exit 1
fi

echo "✅ 백업 디렉토리 확인: $BACKUP_DIR"
echo ""

# 1. 프론트엔드 롤백
echo "1️⃣ 프론트엔드 롤백 중..."
echo "   - 백업에서 main.js 복원"
cp "$BACKUP_DIR/main.js" /home/ec2-user/prowler-automation/web/js/main.js
echo "   ✅ 로컬 파일 복원 완료"

echo "   - S3에 업로드"
aws s3 cp /home/ec2-user/prowler-automation/web/js/main.js \
    s3://$S3_BUCKET/js/main.js \
    --content-type "application/javascript" \
    --region ap-northeast-2
echo "   ✅ S3 업로드 완료"
echo ""

# 2. 백엔드 롤백
echo "2️⃣ 백엔드 롤백 중..."
echo "   - 백업에서 lambda_function.py 복원"
cp "$BACKUP_DIR/lambda_function.py" /home/ec2-user/prowler-automation/lambda-functions/prowler-get-results/lambda_function.py
echo "   ✅ 로컬 파일 복원 완료"

echo "   - Lambda 배포 패키지 생성"
cd /home/ec2-user/prowler-automation/lambda-functions/prowler-get-results
zip -q -r lambda-package-rollback.zip lambda_function.py
echo "   ✅ 배포 패키지 생성 완료"

echo "   - Lambda 함수 업데이트"
aws lambda update-function-code \
    --function-name $LAMBDA_FUNCTION \
    --zip-file fileb://lambda-package-rollback.zip \
    --region ap-northeast-2 > /dev/null
echo "   ✅ Lambda 함수 업데이트 완료"
echo ""

# 3. 완료
echo "=========================================="
echo "✅ 롤백 완료!"
echo "=========================================="
echo ""
echo "📋 롤백된 내용:"
echo "   - 프론트엔드: 전체 작업 버튼 제한 제거"
echo "   - 백엔드: 관리자 권한 체크 제거"
echo ""
echo "🌐 웹사이트: https://scr.salt-test.com"
echo "   (브라우저에서 Ctrl+Shift+R로 강력 새로고침)"
echo ""
echo "📝 확인 사항:"
echo "   1. 모든 사용자가 전체 작업 탭 볼 수 있는지 확인"
echo "   2. API 직접 호출 시 전체 작업 조회 가능한지 확인"
echo ""
