select distinct o.order_status
from {{ ref('stg_orders') }} as o
left join {{ ref('order_status_labels') }} as l
    on o.order_status = l.status
where l.status is null
