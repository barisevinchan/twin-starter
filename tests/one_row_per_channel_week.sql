select week, channel, count(*) as n
from {{ ref('fct_channel_week') }}
group by 1, 2
having count(*) > 1
