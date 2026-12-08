{{ config(materialized='table') }}

select
    date_trunc('month', order_date)::date as month_start,
    category,
    country_code,
    count(distinct order_id) as orders,
    sum(quantity) as units,
    round(sum(recognized_revenue), 2) as revenue
from {{ ref('int_order_lines') }}
where order_status = 'completed'
group by 1, 2, 3
order by 1, 2, 3