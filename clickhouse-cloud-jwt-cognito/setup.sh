#!/usr/bin/env bash
set -euo pipefail

PREFIX="ch-jwt-demo"          # 作成するリソース名の先頭に付ける文字列
export AWS_REGION="ap-northeast-1"

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# 1. Lambda 実行用の IAM ロール（ログを書く権限だけ）
ROLE_ARN=$(aws iam create-role \
  --role-name "$PREFIX-lambda-role" \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "lambda.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }' \
  --query Role.Arn --output text)
aws iam attach-role-policy \
  --role-name "$PREFIX-lambda-role" \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# 2. Lambda 関数（IAM ロールが使えるようになるまで再試行する）
zip -q function.zip pre_token_generation.py
for i in $(seq 1 10); do
  FUNCTION_ARN=$(aws lambda create-function \
    --function-name "$PREFIX-pre-token-generation" \
    --runtime python3.13 \
    --handler pre_token_generation.handler \
    --role "$ROLE_ARN" \
    --zip-file fileb://function.zip \
    --timeout 5 \
    --query FunctionArn --output text 2>/dev/null) && break
  sleep 5
done
aws lambda wait function-active-v2 --function-name "$PREFIX-pre-token-generation"

# 3. ユーザープール（Essentials プラン、トリガーはバージョン 3）
USER_POOL_ID=$(aws cognito-idp create-user-pool \
  --pool-name "$PREFIX" \
  --user-pool-tier ESSENTIALS \
  --lambda-config "PreTokenGenerationConfig={LambdaVersion=V3_0,LambdaArn=$FUNCTION_ARN}" \
  --query UserPool.Id --output text)

# 4. Cognito が Lambda を呼び出せるようにする
aws lambda add-permission \
  --function-name "$PREFIX-pre-token-generation" \
  --statement-id cognito-pre-token-generation \
  --action lambda:InvokeFunction \
  --principal cognito-idp.amazonaws.com \
  --source-arn "arn:aws:cognito-idp:$AWS_REGION:$ACCOUNT_ID:userpool/$USER_POOL_ID" \
  > /dev/null

# 5. ドメイン（トークンを受け取る URL になる）
DOMAIN="$PREFIX-$(openssl rand -hex 4)"
aws cognito-idp create-user-pool-domain \
  --user-pool-id "$USER_POOL_ID" --domain "$DOMAIN" > /dev/null

# 6. リソースサーバー（スコープ名を ClickHouse のロール名と同じにする）
aws cognito-idp create-resource-server \
  --user-pool-id "$USER_POOL_ID" \
  --identifier clickhouse \
  --name "ClickHouse Cloud" \
  --scopes \
    ScopeName=jwt_reader,ScopeDescription="ClickHouse role jwt_reader" \
    ScopeName=jwt_writer,ScopeDescription="ClickHouse role jwt_writer" \
  > /dev/null

# 7. アプリクライアント（連携システムごとに 1 つ。トークンは 5 分で失効）
create_client() {
  aws cognito-idp create-user-pool-client \
    --user-pool-id "$USER_POOL_ID" \
    --client-name "$1" \
    --generate-secret \
    --allowed-o-auth-flows client_credentials \
    --allowed-o-auth-flows-user-pool-client \
    --allowed-o-auth-scopes "clickhouse/$2" \
    --access-token-validity 5 \
    --token-validity-units AccessToken=minutes \
    --query 'UserPoolClient.{name:ClientName,client_id:ClientId,client_secret:ClientSecret}' \
    --output json
}
(umask 077; jq -s '.' <(create_client bi-reader jwt_reader) <(create_client etl-writer jwt_writer) > clients.json)

ISSUER="https://cognito-idp.$AWS_REGION.amazonaws.com/$USER_POOL_ID"
cat <<EOF

--- ClickHouse Cloud に登録する値 ---
Issuer   : $ISSUER
JWKS URL : $ISSUER/.well-known/jwks.json
EOF
jq -r '.[] | "Audience : \(.client_id)  (\(.name))"' clients.json
cat <<EOF

--- トークンの取得先 ---
https://$DOMAIN.auth.$AWS_REGION.amazoncognito.com/oauth2/token

クライアント ID とシークレットは clients.json に保存しました。
EOF
