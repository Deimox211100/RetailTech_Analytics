-- models/staging/stg_detalle_pedidos.sql
{{ config(
    materialized='table',
    unique_key='detalle_id',
    alias = 'detalle_pedidos'
) }}

select
    *
from read_csv_auto('data/clean/detalle_pedidos_clean.csv')
