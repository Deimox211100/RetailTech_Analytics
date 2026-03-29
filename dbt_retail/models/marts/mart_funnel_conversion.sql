-- models/marts/mart_funnel_conversion.sql
select
    cast(fecha_evento as date) as fecha,
    sum(case when tipo_evento = 'page_view' then 1 else 0 end) as vistas_pagina,
    sum(case when tipo_evento = 'add_to_cart' then 1 else 0 end) as anadidos_carrito,
    sum(case when tipo_evento = 'purchase' then 1 else 0 end) as compras,
    case 
        when sum(case when tipo_evento = 'page_view' then 1 else 0 end) = 0 then 0 
        else round((sum(case when tipo_evento = 'purchase' then 1 else 0 end) * 100.0) / sum(case when tipo_evento = 'page_view' then 1 else 0 end), 2) 
    end as tasa_conversion_pct
from {{ ref('stg_eventos') }}
group by 1
order by 1 desc
