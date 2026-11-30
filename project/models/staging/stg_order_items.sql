select
    item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    quantity * unit_price as item_amount
from {{ source('commerce', 'order_items') }}