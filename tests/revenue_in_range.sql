select *
from {{ ref('fct_channel_week') }}
where  revenue < 10000 or revenue > 150000