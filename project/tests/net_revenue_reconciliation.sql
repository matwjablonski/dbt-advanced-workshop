with actual as (
    select sum(net_revenue) as amount
    from {{ ref('daily_revenue', v=2) }}
), expected as (
    select sum(revenue) - (select coalesce(sum(amount), 0)
        from {{ source('commerce', 'returns') }}
        where status = 'COMPLETED') as amount
    from {{ ref('daily_revenue', v=1) }}
)
select actual.amount as actual_amount, expected.amount as expected_amount
from actual cross join expected
where actual.amount is distinct from expected.amount