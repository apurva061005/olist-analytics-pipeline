"""
QUICKSTART VERSION - answers the core business questions using plain pandas
and SQLite. No warehouse, no dbt needed for this first pass.

Run this AFTER build_database.py, from inside the quickstart/ folder:
    python analyze.py
"""

import sqlite3
import pandas as pd

conn = sqlite3.connect("olist.db")

print("=" * 60)
print("Q1: Revenue by product category (top 10)")
print("=" * 60)
q1 = """
select
    coalesce(t.product_category_name_english, p.product_category_name) as category,
    round(sum(oi.price), 2) as total_revenue,
    count(*) as items_sold
from order_items oi
join products p on oi.product_id = p.product_id
left join category_translation t on p.product_category_name = t.product_category_name
group by category
order by total_revenue desc
limit 10;
"""
print(pd.read_sql(q1, conn))

print("\n" + "=" * 60)
print("Q2: Average delivery days by customer state (top 10 slowest)")
print("=" * 60)
q2 = """
select
    c.customer_state,
    round(avg(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)), 1) as avg_delivery_days,
    count(*) as num_orders
from orders o
join customers c on o.customer_id = c.customer_id
where o.order_delivered_customer_date is not null
group by c.customer_state
order by avg_delivery_days desc
limit 10;
"""
print(pd.read_sql(q2, conn))

print("\n" + "=" * 60)
print("Q3: Monthly revenue trend")
print("=" * 60)
q3 = """
select
    strftime('%Y-%m', order_purchase_timestamp) as month,
    round(sum(oi.price), 2) as monthly_revenue
from orders o
join order_items oi on o.order_id = oi.order_id
group by month
order by month;
"""
print(pd.read_sql(q3, conn))

print("\nDone. Try changing these queries or adding your own — this is the")
print("core of your 'analytics' story for interviews.")

conn.close()
