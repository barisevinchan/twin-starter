select *
from {{ ref('fct_channel_week') }}
where spend > 60000