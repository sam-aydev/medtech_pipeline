SELECT DISTINCT
    listing_id as product_natural_key,
    listing_title,
    listing_url,
    item_condition,
    dbt_valid_from,
    dbt_valid_to,
    CASE WHEN dbt_valid_to IS NULL THEN TRUE ELSE FALSE END as is_current_listing
FROM {{ ref('ebay_listing_snapshot') }}