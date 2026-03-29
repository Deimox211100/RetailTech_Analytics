-- models/staging/stg_clientes.sql
{{ config(
    materialized='table',
    unique_key='cliente_id',
    alias = 'clientes'
) }}


select
    *
from read_csv_auto('data/clean/clientes_clean.csv')
