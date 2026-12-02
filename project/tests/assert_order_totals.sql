select order_id, total_amount, items_total
from {{ ref('fct_orders') }}
where items_total is null
   or total_amount <> items_total