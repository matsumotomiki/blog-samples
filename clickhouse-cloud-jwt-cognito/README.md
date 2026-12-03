# ClickHouse Cloud の JWT 認証を Amazon Cognito で試す

ClickHouse Cloud に、Amazon Cognito が発行した JWT で接続するためのサンプルです。
Cognito のマシン間認証（client credentials）のトークンに、Lambda トリガーで `aud` と `clickhouse:roles` を足します。

![構成図](docs/arch.png)

## ファイル

| ファイル | 内容 |
|---|---|
| `pre_token_generation.py` | トークンの発行前に呼ばれる Lambda 関数 |
| `setup.sh` | IAM ロール、Lambda、Cognito のユーザープール一式を作る |
| `cleanup.sh` | 作ったリソースを消す |

## 使い方

AWS CLI v2、jq、zip が必要です。

```bash
bash setup.sh
```

表示された Issuer、JWKS URL、Audience を、ClickHouse Cloud の JWT プロバイダーに登録します。
クライアント ID とシークレットは `clients.json` に保存されます。

試し終えたら、次のコマンドで片付けます。

```bash
bash cleanup.sh
```

Cognito のマシン間認証は課金の対象です。金額は Cognito の料金ページで確認してください。
