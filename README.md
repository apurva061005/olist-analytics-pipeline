# Olist E-Commerce Analytics Pipeline

An end-to-end data engineering + analytics project: ingests raw e-commerce
data and a live exchange rate feed, transforms it into a star schema with
dbt, orchestrates the whole thing with Airflow, and surfaces business
insights through a dashboard.

## Architecture

```
[Olist CSVs]  ----\
                    >--> [raw schema in Postgres] --> [dbt: staging -> marts] --> [dashboard]
[Exchange Rate API]--/              ^
                                     |
                              [Airflow DAG: daily schedule, retries, logging]
```

Two ingestion sources feed the pipeline on purpose:
- **Batch source**: the Olist CSVs (customers, orders, items, payments, reviews, products, sellers)
- **Live source**: a daily BRL→USD exchange rate pulled from a free API

This mirrors a real pipeline where you're rarely combining just one clean
source.

## Star Schema

**Fact table: `fact_order_items`** (grain: one row per order item)
| column | description |
|---|---|
| order_id, order_item_id | identifiers |
| product_id, seller_id, customer_id | foreign keys to dimensions |
| order_date, order_status, delivery_days | order-level attributes |
| price, freight_value, price_usd | money columns (USD uses the live rate) |
| total_payment_value | from payments, summed per order |
| avg_review_score | from reviews, averaged per order |

**Dimensions:**
- `dim_customers` — customer_id, unique_id, city, state, zip prefix
- `dim_products` — product_id, category (English), weight
- `dim_sellers` — seller_id, city, state, zip prefix
- `dim_date` — calendar attributes derived from order dates

## Setup

### 1. Get the data
Download **"Brazilian E-Commerce Public Dataset by Olist"** from Kaggle:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Unzip all CSVs into `./data/raw/`.

### 2. Start the environment
```bash
docker-compose up -d
```
This starts:
- Postgres warehouse on `localhost:5432` (user: `olist_user`, pass: `olist_pass`, db: `olist_warehouse`)
- Airflow on `localhost:8080` (login: `admin` / `admin`)

### 3. Set up dbt
```bash
pip install -r requirements.txt
mkdir -p ~/.dbt
cp dbt_project/profiles_example.yml ~/.dbt/profiles.yml
```

### 4. Run ingestion manually the first time (to sanity-check before trusting Airflow)
```bash
export WAREHOUSE_URL="postgresql://olist_user:olist_pass@localhost:5432/olist_warehouse"
python ingestion/load_raw_olist.py
python ingestion/fetch_exchange_rate.py
```

### 5. Run dbt
```bash
cd dbt_project
dbt run
dbt test
```

### 6. Turn on the Airflow DAG
Open `localhost:8080`, find `olist_pipeline`, and toggle it on. It's
scheduled `@daily` and will re-run ingestion + dbt automatically.

### 7. Connect your dashboard
Point Power BI / Tableau / Streamlit at the Postgres warehouse
(`olist_warehouse`, schema `marts`) and build visuals on `fact_order_items`
joined to the dimension tables.

## Business questions this is designed to answer

1. Which product categories drive the most revenue, and how does that
   correlate with review score?
2. How does delivery time vary by customer state, and does slower delivery
   measurably hurt review scores?
3. What's the month-over-month seasonality in order volume and revenue?
4. **RFM / cohort analysis**: Olist is known for a very low repeat-purchase
   rate — segment customers and quantify this. (This nuance itself is a
   good talking point in interviews.)
5. **A/B test simulation**: design a hypothetical test (e.g. "does faster
   shipping improve review score") using the delivery_days and
   avg_review_score columns, including a sample size and significance
   calculation.

## What to add as you go (see the 8-step build plan)
- [ ] Data quality checks beyond dbt tests (e.g. Great Expectations) for a "strong plus"
- [ ] Dashboard screenshots + findings written up in this README
- [ ] Architecture diagram image
- [ ] Notes on one hard decision you made and why (schema design, executor choice, etc.) — this is what interviewers actually probe
