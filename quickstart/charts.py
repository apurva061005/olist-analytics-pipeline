"""
QUICKSTART VERSION - generates chart images from your business questions.

Run this AFTER build_database.py, from inside the quickstart/ folder:
    python charts.py

Charts are saved as PNG images in a new 'charts' folder - use these in
your README, resume portfolio, or a LinkedIn post about the project.
"""

import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect("olist.db")
os.makedirs("charts", exist_ok=True)

# Chart 1: Revenue by product category
q1 = """
select
    coalesce(t.product_category_name_english, p.product_category_name) as category,
    round(sum(oi.price), 2) as total_revenue
from order_items oi
join products p on oi.product_id = p.product_id
left join category_translation t on p.product_category_name = t.product_category_name
group by category
order by total_revenue desc
limit 10;
"""
df1 = pd.read_sql(q1, conn)
plt.figure(figsize=(10, 6))
plt.barh(df1["category"], df1["total_revenue"], color="#4C72B0")
plt.xlabel("Total Revenue (BRL)")
plt.title("Top 10 Product Categories by Revenue")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("charts/revenue_by_category.png", dpi=150)
plt.close()
print("Saved charts/revenue_by_category.png")

# Chart 2: Delivery days by state
q2 = """
select
    c.customer_state,
    round(avg(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)), 1) as avg_delivery_days
from orders o
join customers c on o.customer_id = c.customer_id
where o.order_delivered_customer_date is not null
group by c.customer_state
order by avg_delivery_days desc
limit 10;
"""
df2 = pd.read_sql(q2, conn)
plt.figure(figsize=(10, 6))
plt.barh(df2["customer_state"], df2["avg_delivery_days"], color="#DD8452")
plt.xlabel("Average Delivery Days")
plt.title("Top 10 Slowest States by Delivery Time")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("charts/delivery_by_state.png", dpi=150)
plt.close()
print("Saved charts/delivery_by_state.png")

# Chart 3: Monthly revenue trend
q3 = """
select
    strftime('%Y-%m', order_purchase_timestamp) as month,
    round(sum(oi.price), 2) as monthly_revenue
from orders o
join order_items oi on o.order_id = oi.order_id
group by month
order by month;
"""
df3 = pd.read_sql(q3, conn)
plt.figure(figsize=(12, 5))
plt.plot(df3["month"], df3["monthly_revenue"], marker="o", color="#55A868")
plt.xticks(rotation=45, ha="right")
plt.ylabel("Monthly Revenue (BRL)")
plt.title("Monthly Revenue Trend")
plt.tight_layout()
plt.savefig("charts/monthly_revenue_trend.png", dpi=150)
plt.close()
print("Saved charts/monthly_revenue_trend.png")

conn.close()
print("\nAll charts saved in the 'charts' folder — open them from VS Code's Explorer panel.")