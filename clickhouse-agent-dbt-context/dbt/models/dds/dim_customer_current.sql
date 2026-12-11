{{ config(order_by='customer__key') }}

select
    cityHash64(customer_id) as customer__key,
    customer_id as customer__id,
    company_name as customer__company_name,
    segment as customer__segment,
    country as customer__country,
    created_at as customer__created_at,
    is_deleted as customer__is_deleted
from {{ ref('stg_customers') }}
