-- models/marts/mart_volumen_pedidos_estado.sql
select
    cast(fecha_pedido as date) as fecha,
    estado,
    count(pedido_id) as cantidad_pedidos
from {{ ref('stg_pedidos') }}
group by 1, 2
order by 1 desc, 3 desc
