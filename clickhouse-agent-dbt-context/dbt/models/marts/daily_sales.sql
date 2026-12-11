{{ config(order_by='(order_date, customer__segment)') }}

select
    toDate(o.order__ordered_at, 'Asia/Tokyo') as order_date,
    c.customer__segment as customer__segment,
    count() as order_count,
    uniqExact(o.order__customer_key) as buyer_count,
    sum(o.order__amount_jpy) as net_sales_jpy
from {{ ref('fct_order') }} as o
inner join {{ ref('dim_customer_current') }} as c
    on o.order__customer_key = c.customer__key
where o.order__status = 'completed'
group by order_date, customer__segment
