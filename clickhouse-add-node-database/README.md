# ClickHouse にノードを追加してもデータベースが作られないことを確かめる

OSS 版の ClickHouse で、クラスタにレプリカやシャードを追加したとき、新しいノードにデータベースが作られないことを Docker で確かめるためのサンプルです。
`ON CLUSTER` で作ったデータベースが、あとから足したノードに無い理由を、Keeper の DDL キューから確認できます。

![Keeper の DDL キューにある宛先と、各ノードの状態](docs/fig-queue.png)

## ファイル

| ファイル | 内容 |
|---|---|
| `docker-compose.yml` | Keeper 1台と ClickHouse 4台。ch3 と ch4 はあとから起動する |
| `config/cluster.xml` | 全ノードが読むクラスタ定義。書き換えると自動で再読み込みされる |
| `cluster-defs/` | 手順ごとのクラスタ定義。`config/cluster.xml` へ上書きして使う |
| `keeper/keeper.xml` | Keeper の設定 |

## 使い方

Docker と Docker Compose が必要です。ClickHouse 26.8 で確認しました。

2台のクラスタを起動し、データベースとテーブルを作ります。

```bash
docker compose up -d
docker compose exec ch1 clickhouse-client -q "CREATE DATABASE shop ON CLUSTER demo"
docker compose exec ch1 clickhouse-client -q "CREATE TABLE shop.orders ON CLUSTER demo (id UInt64, item String, ts DateTime DEFAULT now()) ENGINE = ReplicatedMergeTree('/clickhouse/tables/{shard}/shop/orders', '{replica}') ORDER BY id"
docker compose exec ch1 clickhouse-client -q "CREATE TABLE shop.orders_all ON CLUSTER demo AS shop.orders ENGINE = Distributed(demo, shop, orders, id)"
docker compose exec ch1 clickhouse-client -q "INSERT INTO shop.orders (id, item) SELECT number, concat('item-', toString(number)) FROM numbers(1000)"
```

ch3 を同じシャードのレプリカとして足し、データベースの一覧を見ます。

```bash
cp cluster-defs/2-add-replica.xml config/cluster.xml
docker compose --profile later up -d ch3
docker compose exec ch3 clickhouse-client -q "SHOW DATABASES"
```

ch4 を2つ目のシャードとして足し、Distributed テーブルを読みます。

```bash
cp cluster-defs/3-add-shard.xml config/cluster.xml
docker compose --profile later up -d ch4
docker compose exec ch1 clickhouse-client -q "SELECT count() FROM shop.orders_all"
```

Keeper に残っている `ON CLUSTER` の記録を読みます。

```bash
docker compose exec ch1 clickhouse-client -q "SELECT value FROM system.zookeeper WHERE path = '/clickhouse/task_queue/ddl' AND name = 'query-0000000000' FORMAT Vertical"
```

試し終えたら、次のコマンドで片付けます。

```bash
docker compose --profile later down -v
cp cluster-defs/1-two-replicas.xml config/cluster.xml
```
