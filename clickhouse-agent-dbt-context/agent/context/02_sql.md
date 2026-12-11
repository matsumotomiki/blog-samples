### SQL の書き方

- テーブルの結合には、名前が `__key` で終わるサロゲートキーを使う。`__id` で結合しない。
- 重複を除いた件数は uniqExact() で数える。
- 日付の切り捨ては toStartOfMonth()、toStartOfWeek() を使う。
