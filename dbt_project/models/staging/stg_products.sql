select
    p.product_id,
    coalesce(t.product_category_name_english, p.product_category_name) as product_category,
    p.product_weight_g::numeric as product_weight_g
from {{ source('raw', 'raw_products') }} p
left join {{ source('raw', 'raw_category_translation') }} t
    on p.product_category_name = t.product_category_name
