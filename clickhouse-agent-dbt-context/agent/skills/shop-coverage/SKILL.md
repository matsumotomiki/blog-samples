---
name: shop-coverage
description: >-
  あるデータ、テーブル、列がウェアハウスにあるかを聞かれたとき、またはデータ辞書に無い
  データの分析を頼まれたときに使う。「無い」と答える前に必ず読み込む。
---

# データがあるかを調べる

データ辞書は、説明が整備されたテーブルだけを載せている。ウェアハウスの全部ではない。

1. system.tables を、名前とコメントの両方で検索する。略語ではなく、説明に使われそうな語で検索する。

```sql
SELECT database, name, comment
FROM system.tables
WHERE database LIKE 'shop_%'
  AND (name ILIKE '%検索語%' OR comment ILIKE '%検索語%')
SETTINGS log_comment = 'shop-agent'
```

2. 見つかったテーブルがデータ辞書に無い場合は、system.columns で列を確認してから答える。回答には「整備済みのテーブルではないので、数値は未検証です」と添える。
3. 何も見つからなければ、そのデータは取り込まれていないと答え、データチームへの依頼を案内する。推測で答えない。
