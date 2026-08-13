-- Generated from the distinct order dates present in the data.
-- (For a fuller date spine you could swap this for dbt_utils.date_spine.)
select distinct
    order_date as date_day,
    extract(year from order_date) as year,
    extract(month from order_date) as month,
    extract(day from order_date) as day,
    extract(dow from order_date) as day_of_week,
    extract(quarter from order_date) as quarter,
    case when extract(dow from order_date) in (0, 6) then true else false end as is_weekend
from {{ ref('stg_orders') }}
