{{ config(materialized='table') }}

select
    order_id,
    customer_id,
    order_date,
    order_status,
    count(*) as line_count,
    sum(quantity) as units,
    round(sum(line_amount), 2) as gross_amount,
    round(sum(recognized_revenue), 2) as revenue_amount
from {{ ref('int_order_lines') }}
group by 1, 2, 3, 4