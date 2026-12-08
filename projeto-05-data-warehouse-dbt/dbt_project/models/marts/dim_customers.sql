{{ config(materialized='table') }}

with lines as (
    select * from {{ ref('int_order_lines') }}
),
customers as (
    select * from {{ ref('stg_customers') }}
)

select
    c.customer_id,
    c.customer_name,
    c.country_code,
    c.signup_date,
    count(distinct case when l.order_status = 'completed' then l.order_id end) as completed_orders,
    round(coalesce(sum(l.recognized_revenue), 0), 2) as lifetime_revenue,
    min(l.order_date) as first_order_date,
    max(l.order_date) as last_order_date
from customers c
left join lines l on l.customer_id = c.customer_id
group by 1, 2, 3, 4