-- models/staging/stg_pedidos.sql
{{ config(
    materialized='table',
    unique_key='pedido_id',
    alias = 'pedidos'
) }}

select
    *
from read_csv_auto('data/clean/pedidos_clean.csv')
