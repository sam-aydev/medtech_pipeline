{% macro normalize_currency(price_column, source_column) %}
    case 
        when lower({{ source_column }}) = 'aliexpress' 
            then regexp_replace({{ price_column }}, '[^0-9.]', '')::float / 1500
        when lower({{ source_column }}) = 'ebay' 
            then regexp_replace({{ price_column }}, '[^0-9.]', '')::float
        else 0
    end
{% endmacro %}