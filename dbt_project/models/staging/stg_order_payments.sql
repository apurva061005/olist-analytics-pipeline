select
    order_id,
    payment_type,
    payment_installments,
    payment_value::numeric as payment_value
from {{ source('raw', 'raw_order_payments') }}
