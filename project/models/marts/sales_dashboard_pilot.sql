select
    order_date as report_date,
    net_revenue as amount,
    'net_after_completed_returns' as basis
from {{ ref('daily_revenue', v=2) }}