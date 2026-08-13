"""
QUICKSTART VERSION - deeper analysis: RFM customer segmentation +
a delivery-speed vs review-score significance test.

Run this AFTER build_database.py, from inside the quickstart/ folder:
    python deeper_analysis.py

Requires: pip install scipy
"""

import sqlite3
import pandas as pd
from scipy import stats

conn = sqlite3.connect("olist.db")

# ---------------------------------------------------------------
# PART 1: RFM Segmentation
# ---------------------------------------------------------------
print("=" * 60)
print("RFM CUSTOMER SEGMENTATION")
print("=" * 60)

rfm_query = """
select
    c.customer_unique_id,
    max(o.order_purchase_timestamp) as last_order_date,
    count(distinct o.order_id) as frequency,
    sum(oi.price) as monetary
from orders o
join customers c on o.customer_id = c.customer_id
join order_items oi on o.order_id = oi.order_id
group by c.customer_unique_id
"""
rfm = pd.read_sql(rfm_query, conn)
rfm["last_order_date"] = pd.to_datetime(rfm["last_order_date"])

snapshot_date = rfm["last_order_date"].max() + pd.Timedelta(days=1)
rfm["recency"] = (snapshot_date - rfm["last_order_date"]).dt.days

# Score 1 (worst) to 5 (best) using quantiles
rfm["r_score"] = pd.qcut(rfm["recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["m_score"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]


def segment(row):
    if row["rfm_score"] >= 13:
        return "Champions"
    elif row["rfm_score"] >= 10:
        return "Loyal Customers"
    elif row["rfm_score"] >= 7:
        return "At Risk"
    else:
        return "Lost / One-time"


rfm["segment"] = rfm.apply(segment, axis=1)

print(rfm["segment"].value_counts())
print(f"\nNote: Olist is known for a very low repeat-purchase rate.")
print(f"Customers with frequency == 1: {(rfm['frequency'] == 1).sum()} out of {len(rfm)} "
      f"({(rfm['frequency'] == 1).mean() * 100:.1f}%)")

rfm.to_csv("rfm_segments.csv", index=False)
print("\nSaved full RFM table to rfm_segments.csv")

# ---------------------------------------------------------------
# PART 2: Delivery speed vs review score - significance test
# ---------------------------------------------------------------
print("\n" + "=" * 60)
print("DOES FASTER DELIVERY IMPROVE REVIEW SCORES?")
print("=" * 60)

delivery_query = """
select
    o.order_id,
    julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp) as delivery_days,
    r.review_score
from orders o
join order_reviews r on o.order_id = r.order_id
where o.order_delivered_customer_date is not null
"""
df = pd.read_sql(delivery_query, conn)

median_delivery = df["delivery_days"].median()
fast_group = df[df["delivery_days"] <= median_delivery]["review_score"]
slow_group = df[df["delivery_days"] > median_delivery]["review_score"]

t_stat, p_value = stats.ttest_ind(fast_group, slow_group, equal_var=False)

print(f"Median delivery time: {median_delivery:.1f} days")
print(f"Fast group (<= median): n={len(fast_group)}, avg review score={fast_group.mean():.2f}")
print(f"Slow group (> median):  n={len(slow_group)}, avg review score={slow_group.mean():.2f}")
print(f"\nt-statistic: {t_stat:.3f}")
print(f"p-value: {p_value:.6f}")

if p_value < 0.05:
    print("\nResult: statistically significant (p < 0.05).")
    print("Faster delivery is associated with meaningfully higher review scores.")
else:
    print("\nResult: not statistically significant (p >= 0.05).")

print("\nNote: this is an OBSERVATIONAL comparison, not a true randomized A/B test —")
print("customers weren't randomly assigned to fast/slow delivery. In an interview,")
print("be ready to explain this distinction and what a real experiment would need.")

conn.close()