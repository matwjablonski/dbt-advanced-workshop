select
    order_id,
    customer_id,
    created_at as ordered_at,
    {{ normalize_status('status') }} as order_status,
    total_amount,
    updated_at
from {{ source('commerce', 'orders') }}