{% test valid_hash(model, column_name) %}

    select *
    from {{ model }}
    where {{ column_name }} is not null
      and length(cast({{ column_name }} as varchar)) != 64

{% endtest %}
