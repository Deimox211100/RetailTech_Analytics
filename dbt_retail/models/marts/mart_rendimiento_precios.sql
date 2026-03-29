-- models/marts/mart_rendimiento_precios.sql
with rangos_precio as (
    select
        dp.producto_id,
        dp.cantidad,
        dp.precio_unitario,
        case
            when dp.precio_unitario < 20 then 'Economico (<20)'
            when dp.precio_unitario >= 20 and dp.precio_unitario < 100 then 'Intermedio (20-100)'
            when dp.precio_unitario >= 100 then 'Premium (100+)'
        end as rango_precio
    from {{ ref('stg_detalle_pedidos') }} dp
)
select
    rango_precio,
    sum(cantidad) as total_unidades_vendidas,
    sum(cantidad * precio_unitario) as ingresos_totales
from rangos_precio
group by 1
order by ingresos_totales desc
