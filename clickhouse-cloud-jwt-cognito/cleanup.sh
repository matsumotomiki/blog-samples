#!/usr/bin/env bash
set -uo pipefail

PREFIX="ch-jwt-demo"
export AWS_REGION="ap-northeast-1"

USER_POOL_ID=$(aws cognito-idp list-user-pools --max-results 60 \
  --query "UserPools[?Name=='$PREFIX'].Id" --output text)
DOMAIN=$(aws cognito-idp describe-user-pool --user-pool-id "$USER_POOL_ID" \
  --query UserPool.Domain --output text)

aws cognito-idp delete-user-pool-domain --user-pool-id "$USER_POOL_ID" --domain "$DOMAIN"
aws cognito-idp delete-user-pool --user-pool-id "$USER_POOL_ID"

aws lambda delete-function --function-name "$PREFIX-pre-token-generation"
aws logs delete-log-group --log-group-name "/aws/lambda/$PREFIX-pre-token-generation"

aws iam detach-role-policy --role-name "$PREFIX-lambda-role" \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name "$PREFIX-lambda-role"
