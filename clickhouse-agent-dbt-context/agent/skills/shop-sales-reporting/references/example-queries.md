# 売上レポートの例

## 先月の売上（顧客区分別）

```sql
SELECT
    customer__segment,
    sum(net_sales_jpy) AS net_sales_jpy,
    sum(order_count) AS order_count
FROM {{ ref('daily_sales') }}
WHERE order_date >= toStartOfMonth(today()) - INTERVAL 1 MONTH
  AND order_date < toStartOfMonth(today())
GROUP BY customer__segment
ORDER BY net_sales_jpy DESC
SETTINGS log_comment = 'shop-agent'
```

## 先月の購入者数

```sql
SELECT uniqExact(order__customer_key) AS buyer_count
FROM {{ ref('fct_order') }}
WHERE order__status = 'completed'
  AND toDate(order__ordered_at, 'Asia/Tokyo') >= toStartOfMonth(today()) - INTERVAL 1 MONTH
  AND toDate(order__ordered_at, 'Asia/Tokyo') < toStartOfMonth(today())
SETTINGS log_comment = 'shop-agent'
```
