with movements as (
    select cast(ordered_at as date) as report_date, total_amount as amount
    from {{ ref('fct_orders') }}
    union all
    select cast(processed_at as date) as report_date, -amount
    from {{ source('commerce', 'returns') }}
    where status = 'COMPLETED'
)
select report_date, cast(sum(amount) as decimal(18, 2)) as net_revenue
from movements
group by 1