{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id'
) }}

with selected_orders as (
    select order_id, customer_id, ordered_at, order_status,
           total_amount, updated_at
    from {{ ref('stg_orders') }}
    {% if is_incremental() %}
    where updated_at >= (
        select coalesce(max(updated_at), timestamp '1900-01-01')
        from {{ this }}
    )
    {% endif %}
)

select
    o.order_id,
    o.customer_id,
    o.ordered_at,
    o.order_status,
    o.total_amount,
    o.updated_at,
    i.items_total
from selected_orders as o
left join {{ ref('int_order_item_totals_inline') }} as i
    on o.order_id = i.order_id