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
    {% if var('backfill_order_id', none) is not none %}
    where order_id = {{ var('backfill_order_id') | int }}
    {% else %}
    where updated_at >= (
        select coalesce(max(updated_at) - interval '2 days', timestamp '1900-01-01')
        from {{ this }}
    )
    {% endif %}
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