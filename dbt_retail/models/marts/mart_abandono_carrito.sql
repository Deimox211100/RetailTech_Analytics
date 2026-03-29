-- models/marts/mart_abandono_carrito.sql
with user_events as (
    select
        cliente_id,
        cast(fecha_evento as date) as fecha,
        sum(case when tipo_evento = 'add_to_cart' then 1 else 0 end) as carritos_anadidos,
        sum(case when tipo_evento = 'purchase' then 1 else 0 end) as compras
    from {{ ref('stg_eventos') }}
    group by 1, 2
)
select
    fecha,
    count(distinct cliente_id) as clientes_con_abandono
from user_events
where carritos_anadidos > 0 and compras = 0
group by 1
order by 1 desc
