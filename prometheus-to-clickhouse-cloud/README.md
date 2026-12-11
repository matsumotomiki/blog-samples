# prometheus-to-clickhouse-cloud

記事「Prometheus から ClickHouse Cloud へ移行して、同じ PromQL 45 本の結果を比べてみた」で使った設定とスクリプトです。Prometheus のデータを remote write で ClickHouse Cloud（PromQL は private preview）へ送り、Grafana から読んで、同じ PromQL の結果を比べます。

| フォルダ | 内容 |
|---|---|
| `app/` | 計測値を `/metrics` で公開するデモ用のアプリ |
| `cloud/` | Prometheus と Grafana を動かす Docker Compose と、ClickHouse Cloud 向けの設定 |
| `grafana/` | ダッシュボードの定義 |
| `migrate/` | remote write を足す前のデータを ClickHouse Cloud へ入れるスクリプト |
| `verify/` | 同じ PromQL を両方に投げて比べるスクリプト、クエリの一覧、検証時の結果 |
| `docs/` | 記事の図と画面写真 |

## 使い方

1. `cloud/setup.sql` を ClickHouse Cloud の SQL コンソールで実行します。
2. `cloud/.env.cloud.example` を `cloud/.env.cloud` にコピーし、ホスト名とパスワードを入れます。
3. `cloud/gen.sh` で設定を作り、`docker compose -f cloud/docker-compose.yml up -d` で起動します。この時点では Prometheus だけに保存されます。
4. `cloud/gen.sh remote` を実行して Prometheus を再読み込みすると、remote write が始まります。
5. `migrate/backfill_push.py` で、それより前のデータを入れます。
6. `verify/compare.py` で結果を比べます。

5 と 6 は、環境変数 `CH_URL`（`https://<ホスト名>:8443`）、`CH_USER`、`CH_PASSWORD` を指定して実行します。`cloud/.env.cloud` と `cloud/generated/` にはパスワードが入るので、共有しないでください。
