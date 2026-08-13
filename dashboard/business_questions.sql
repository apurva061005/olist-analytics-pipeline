-- Run these against the `marts` schema after dbt has built fact_order_items
-- and the dimension tables. Each answers one of the business questions
-- from the README.

-- Q1: Revenue and average review score by product category
select
    p.product_category,
    round(sum(f.price)::numeric, 2) as total_revenue,
    round(avg(f.avg_review_score)::numeric, 2) as avg_review_score,
    count(*) as num_items_sold
from marts.fact_order_items f
join marts.dim_products p on f.product_id = p.product_id
group by p.product_category
order by total_revenue desc
limit 20;


-- Q2: Delivery time vs. review score by customer state
select
    c.customer_state,
    round(avg(f.delivery_days)::numeric, 1) as avg_delivery_days,
    round(avg(f.avg_review_score)::numeric, 2) as avg_review_score,
    count(distinct f.order_id) as num_orders
from marts.fact_order_items f
join marts.dim_customers c on f.customer_id = c.customer_id
group by c.customer_state
order by avg_delivery_days desc;


-- Q3: Monthly revenue trend (seasonality)
select
    date_trunc('month', f.order_date) as month,
    round(sum(f.price)::numeric, 2) as monthly_revenue,
    count(distinct f.order_id) as num_orders
from marts.fact_order_items f
group by 1
order by 1;


-- Q4: RFM inputs - Recency, Frequency, Monetary per customer
-- (build the actual RFM scoring/segmentation in Python/pandas on top of this)
select
    c.customer_unique_id,
    max(f.order_date) as last_order_date,
    count(distinct f.order_id) as frequency,
    round(sum(f.price)::numeric, 2) as monetary
from marts.fact_order_items f
join marts.dim_customers c on f.customer_id = c.customer_id
group by c.customer_unique_id
order by frequency desc, monetary desc;
