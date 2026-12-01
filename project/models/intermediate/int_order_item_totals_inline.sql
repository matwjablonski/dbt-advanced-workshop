{{ config(materialized='ephemeral') }}

select
    order_id,
    sum(item_amount) as items_total
from {{ ref('stg_order_items') }}
group by order_id