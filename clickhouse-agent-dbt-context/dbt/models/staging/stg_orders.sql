select
    order_id,
    customer_id,
    ordered_at,
    status,
    amount_jpy
from {{ ref('raw_orders') }}
