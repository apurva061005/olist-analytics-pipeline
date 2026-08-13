-- Grain: one row per order item.
-- This is the central fact table joining orders, items, payments,
-- reviews, and the live exchange rate to give a USD view of revenue.

with items as (
    select * from {{ ref('stg_order_items') }}
),

orders as (
    select * from {{ ref('stg_orders') }}
),

reviews as (
    select order_id, avg(review_score) as avg_review_score
    from {{ ref('stg_order_reviews') }}
    group by order_id
),

payments as (
    select order_id, sum(payment_value) as total_payment_value
    from {{ ref('stg_order_payments') }}
    group by order_id
),

latest_rate as (
    select brl_to_usd
    from {{ ref('stg_exchange_rates') }}
    order by rate_date desc
    limit 1
)

select
    i.order_id,
    i.order_item_id,
    i.product_id,
    i.seller_id,
    o.customer_id,
    o.order_date,
    o.order_status,
    o.delivery_days,
    i.price,
    i.freight_value,
    i.price * coalesce((select brl_to_usd from latest_rate), 0.20) as price_usd,
    p.total_payment_value,
    r.avg_review_score
from items i
left join orders o on i.order_id = o.order_id
left join payments p on i.order_id = p.order_id
left join reviews r on i.order_id = r.order_id
