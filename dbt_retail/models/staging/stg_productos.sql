-- models/staging/stg_productos.sql
{{ config(
    materialized='table',
    unique_key='producto_id',
    alias = 'productos'
)}}

select
    *
from read_csv_auto('data/clean/productos_clean.csv')
