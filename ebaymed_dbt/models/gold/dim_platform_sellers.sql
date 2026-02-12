WITH snapshot_data AS (
    SELECT * FROM {{ ref('ebay_listing_snapshot') }}
),

unique_sellers AS (
    SELECT DISTINCT
        platform,
        seller_name,
        FIRST_VALUE(item_location) OVER (PARTITION BY platform, seller_name ORDER BY dbt_updated_at DESC) as seller_country
    FROM snapshot_data
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['platform', 'seller_name']) }} as seller_key,
    platform,
    seller_name,
    COALESCE(seller_country, 'Unknown') as seller_country
FROM unique_sellers