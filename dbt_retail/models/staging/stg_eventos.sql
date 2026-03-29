-- models/staging/stg_eventos.sql
{{ config(
    materialized='table',
    unique_key='evento_id',
    alias = 'eventos'
) }}

select
    *
from read_csv_auto('data/clean/eventos_clean.csv')
