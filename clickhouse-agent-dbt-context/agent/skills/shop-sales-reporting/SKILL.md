---
name: shop-sales-reporting
description: >-
  売上、注文件数、購入者数、顧客区分別や月別の売上を聞かれたときに使う。
  どの注文を数えるか、どの列を使うか、期間の決め方を示す。
---

# 売上レポート

売上は {{ ref('daily_sales') }} から出す。1 行は 1 日 × 1 顧客区分で、完了した注文だけを集計してある。

1. 指標を指定されなかったら、売上、注文件数、購入者数の 3 つを出す。
2. 売上は net_sales_jpy、注文件数は order_count を合計する。
3. 期間をまたぐ購入者数は buyer_count を足さず、{{ ref('fct_order') }} を order__status = 'completed' で絞って uniqExact(order__customer_key) で数える。
4. 日付は日本時間の order_date を使う。{{ ref('fct_order') }} から数えるときは toDate(order__ordered_at, 'Asia/Tokyo') に変換する。
5. 取消や返品の金額を聞かれたら、{{ ref('fct_order') }} を order__status で絞る。売上には足さない。

月別や顧客区分別の例は、read_file で `skills/shop-sales-reporting/references/example-queries.md` を開く。
