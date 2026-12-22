# ClickHouse Cloud のクエリ履歴を Materialized View で長期保存する

ClickHouse Cloud の `system.query_log` を、保持期間を自分で決められるテーブルへコピーして残すための SQL です。ClickHouse Cloud 26.8、レプリカ2台のサービスで確認しました。

![各レプリカの system.query_log から、MV でコピー先の query_log_archive へコピーする](docs/flow.png)

## ファイル

| ファイル | 内容 |
|---|---|
| `00_all_replicas.sql` | 全レプリカの `system.query_log` に、いつからの履歴があるかを見る |
| `01_create.sql` | 監査用のデータベース、コピー先のテーブル、Materialized View を作る |
| `02_backfill.sql` | コピー先にまだ無い行を入れる。MV を作る前の履歴と、欠けた期間の埋め直しに使う |
| `03_auditor.sql` | コピー先の SELECT だけを持つロールを作る。`auditor_user` は自分のユーザー名に替える |
| `04_compare.sql` | 直近1時間の行数を、元とコピー先でレプリカごとに比べる |
| `05_refresh.sql` | リフレッシュ型 Materialized View で、1分ごとに追記する別のコピー先を作る |

## 使い方

`clickhouse client` で、番号の順に流します。

```bash
clickhouse client --host xxx.clickhouse.cloud --secure --user default --password 'xxx' --queries-file 01_create.sql </dev/null
```

`xxx` には、ClickHouse Cloud コンソールの Connect に表示されるホスト名とパスワードを入れます。
