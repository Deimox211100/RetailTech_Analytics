-- models/marts/mart_categorias_rentables.sql
select
    p.categoria,
    count(distinct dp.producto_id) as productos_unicos_vendidos,
    sum(dp.cantidad) as total_unidades,
    sum(dp.cantidad * dp.precio_unitario) as valor_total_ventas
from {{ ref('stg_detalle_pedidos') }} dp
join {{ ref('stg_productos') }} p on dp.producto_id = p.producto_id
group by 1
order by valor_total_ventas desc
