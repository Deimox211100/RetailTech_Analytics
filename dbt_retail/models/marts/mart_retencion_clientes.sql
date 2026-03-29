-- models/marts/mart_retencion_clientes.sql
with pedidos_por_cliente as (
    select
        cliente_id,
        count(pedido_id) as cant_pedidos
    from {{ ref('stg_pedidos') }}
    where estado in ('completado', 'enviado')
    group by 1
)
select
    case 
        when cant_pedidos = 1 then 'Cliente Frecuencia: 1 Compra'
        when cant_pedidos > 1 and cant_pedidos <= 3 then 'Cliente Ocasional: 2-3 Compras'
        when cant_pedidos > 3 then 'Cliente Frecuente: 4+ Compras'
        else 'Sin compras validas'
    end as grupo_retencion,
    count(cliente_id) as total_clientes
from pedidos_por_cliente
group by 1
order by 2 desc
