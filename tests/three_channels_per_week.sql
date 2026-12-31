select week, count(distinct channel) as kanal_sayisi
from {{ ref('fct_channel_week') }}
group by week
having count(distinct channel) <> 3