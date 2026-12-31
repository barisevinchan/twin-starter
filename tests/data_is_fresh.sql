select max(week) as son_hafta
from {{ ref('fct_channel_week') }}
having max(week) < 103