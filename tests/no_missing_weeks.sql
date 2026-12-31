select count(distinct week) as olan_hafta
from {{ ref('fct_channel_week') }}
having count(distinct week) <> max(week) - min(week) + 1