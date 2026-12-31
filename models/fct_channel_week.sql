select
    week,
    channel,
    spend,
    revenue,
    revenue / nullif(spend, 0) as roas
from {{ source('raw', 'raw_marketing') }}
