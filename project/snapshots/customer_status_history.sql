{% snapshot customer_status_history %}
{{ config(
    target_schema='snapshots',
    unique_key='customer_id',
    strategy='timestamp',
    updated_at='updated_at'
) }}

select customer_id, status, updated_at
from {{ source('commerce', 'customers') }}
{% endsnapshot %}