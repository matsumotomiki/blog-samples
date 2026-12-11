select
    customer_id,
    company_name,
    segment,
    country,
    created_at,
    is_deleted
from {{ ref('raw_customers') }}
