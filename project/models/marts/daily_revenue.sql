select
    cast(ordered_at as date) as order_date,
    cast(sum(total_amount) as decimal(18, 2)) as revenue
from {{ ref('fct_orders') }}
group by 1