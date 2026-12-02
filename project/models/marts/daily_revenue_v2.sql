select
    cast(ordered_at as date) as order_date,
    cast(sum(net_amount) as decimal(18, 2)) as net_revenue
from {{ ref('net_orders') }}
group by 1