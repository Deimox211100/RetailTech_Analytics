-- models/marts/mart_clientes_vip.sql
select
    c.cliente_id,
    c.email_hash,
    count(distinct p.pedido_id) as pedidos_historicos,
    sum(p.total) as lifetime_value,
    avg(p.total) as ticket_promedio
from {{ ref('stg_clientes') }} c
join {{ ref('stg_pedidos') }} p on c.cliente_id = p.cliente_id
where p.estado in ('completado', 'enviado')
group by 1, 2
having sum(p.total) > 0
order by lifetime_value desc
