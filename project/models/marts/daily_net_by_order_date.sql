with returned as (
    select order_id, sum(amount) as returned_amount
    from {{ source('commerce', 'returns') }}
    where status = 'COMPLETED'
    group by order_id
)
select
    cast(o.ordered_at as date) as report_date,
    cast(sum(o.total_amount - coalesce(r.returned_amount, 0)) as decimal(18, 2)) as net_revenue
from {{ ref('fct_orders') }} as o
left join returned as r using (order_id)
group by 1