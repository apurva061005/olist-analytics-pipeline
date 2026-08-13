select
    date::date as rate_date,
    rate::numeric as brl_to_usd
from {{ source('raw', 'raw_exchange_rates') }}
