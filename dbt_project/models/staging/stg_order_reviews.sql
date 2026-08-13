select
    review_id,
    order_id,
    review_score::int as review_score
from {{ source('raw', 'raw_order_reviews') }}
