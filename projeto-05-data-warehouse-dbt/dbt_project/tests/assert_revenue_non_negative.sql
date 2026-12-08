-- Custom singular test: recognized revenue must never be negative
select *
from {{ ref('int_order_lines') }}
where recognized_revenue < 0