-- models/marts/mart_ticket_promedio_mensual.sql
select
    date_trunc('month', cast(fecha_pedido as date)) as mes,
    count(pedido_id) as total_pedidos_mes,
    avg(total) as ticket_promedio
from {{ ref('stg_pedidos') }}
where estado in ('completado', 'enviado')
group by 1
order by 1 desc
