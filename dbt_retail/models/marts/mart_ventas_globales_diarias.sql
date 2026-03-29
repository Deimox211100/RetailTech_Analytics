-- models/marts/mart_ventas_globales_diarias.sql
select
    cast(fecha_pedido as date) as fecha,
    count(distinct pedido_id) as cantidad_pedidos,
    sum(total) as ingresos_totales
from {{ ref('stg_pedidos') }}
where estado in ('completado', 'enviado')
group by 1
order by 1 desc
