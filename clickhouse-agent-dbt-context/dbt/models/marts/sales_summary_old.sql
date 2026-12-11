{{ config(order_by='order_date') }}

-- 旧レポート用。取消と返品を含む金額を「売上」と呼んでいた。
select
    toDate(order__ordered_at) as order_date,
    count() as orders,
    sum(order__amount_jpy) as sales
from {{ ref('fct_order') }}
group by order_date
