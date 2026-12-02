with returned as (
    select order_id, sum(amount) as returned_amount
    from {{ source('commerce', 'returns') }}
    where status = 'COMPLETED'
    group by order_id
)
select
    o.order_id,
    o.ordered_at,
    cast(o.total_amount - coalesce(r.returned_amount, 0) as decimal(18, 2)) as net_amount
from {{ ref('fct_orders') }} as o
left join returned as r using (order_id)