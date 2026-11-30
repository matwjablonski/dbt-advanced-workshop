select
    o.order_id,
    o.customer_id,
    o.ordered_at,
    o.order_status,
    o.total_amount,
    i.items_total
from {{ ref('stg_orders') }} as o
left join {{ ref('int_order_item_totals_inline') }} as i
    on o.order_id = i.order_id