-- models/marts/mart_top_productos_vendidos.sql
select
    p.producto_id,
    p.nombre as producto_nombre,
    p.categoria,
    count(distinct dp.pedido_id) as total_pedidos,
    sum(dp.cantidad) as unidades_vendidas,
    sum(dp.cantidad * dp.precio_unitario) as ingresos_generados
from {{ ref('stg_detalle_pedidos') }} dp
join {{ ref('stg_productos') }} p on dp.producto_id = p.producto_id
group by 1, 2, 3
order by ingresos_generados desc
