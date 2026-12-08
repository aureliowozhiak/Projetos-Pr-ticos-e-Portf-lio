with items as (
    select * from {{ ref('stg_order_items') }}
),
orders as (
    select * from {{ ref('stg_orders') }}
),
products as (
    select * from {{ ref('stg_products') }}
),
customers as (
    select * from {{ ref('stg_customers') }}
)

select
    i.order_item_id,
    i.order_id,
    o.order_date,
    o.order_status,
    o.customer_id,
    c.customer_name,
    c.country_code,
    i.product_id,
    p.product_name,
    p.category,
    i.quantity,
    i.unit_price,
    i.line_amount,
    case when o.order_status = 'completed' then i.line_amount else 0 end as recognized_revenue
from items i
inner join orders o on o.order_id = i.order_id
inner join products p on p.product_id = i.product_id
inner join customers c on c.customer_id = o.customer_id