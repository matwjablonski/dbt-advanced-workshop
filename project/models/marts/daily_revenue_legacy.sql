{{ config(materialized='table', alias='daily_revenue') }}

select order_date, revenue
from {{ ref('daily_revenue', v=1) }}