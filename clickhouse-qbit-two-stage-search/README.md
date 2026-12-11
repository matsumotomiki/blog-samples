# ClickHouse の QBit で粗く絞って並べ直す

ClickHouse の QBit 型で、少ないビット数で候補を絞ってから元の精度で並べ直す 2 段階の検索を試したときの SQL と図です。
日本語 Wikipedia の文章（MIRACL 日本語版の 100 万件から 300 万件）を使い、ClickHouse Cloud 26.8 で測りました。

![読むビット数ごとの応答時間と一致率](docs/qbit-bits.png)

## ファイル

| ファイル | 内容 |
|---|---|
| `embed_miracl.py` | MIRACL 日本語版の文章を ruri-v3 で埋め込み、2 万件ごとに Parquet へ書き出す |
| `load_shards.sh` | 書き出された Parquet を、できた順に ClickHouse Cloud へ投入する |
| `table.sql` | 検証に使ったテーブルの定義 |
| `two-stage.sql` | QBit の 4 ビットで絞って並べ直す検索 |
| `int8-two-stage.sql` | Int8 の QBit の 2 ビットで絞って並べ直す検索 |
