{{ config(order_by='(order__ordered_at, order__id)') }}

select
    order_id as order__id,
    cityHash64(customer_id) as order__customer_key,
    ordered_at as order__ordered_at,
    status as order__status,
    amount_jpy as order__amount_jpy
from {{ ref('stg_orders') }}
