with source as (
    select * from {{ source('raw', 'order_items') }}
)

select
    cast(order_item_id as integer) as order_item_id,
    cast(order_id as integer) as order_id,
    cast(product_id as integer) as product_id,
    cast(quantity as integer) as quantity,
    cast(unit_price as double) as unit_price,
    cast(quantity as double) * cast(unit_price as double) as line_amount
from source