WITH ebay_data AS (
    SELECT 
        name,
        price,
        condition,
        url,
        seller_text,
        source,
        shipping,
        seller_location,
        sold_count,
        scraped_at,
        NULL AS rating,
        id AS product_id,
        loaded_at,
        filename
    FROM {{ source('ebay_source', 'RAW_EBAY_MEDICAL') }}
),

ali_data AS (
    SELECT 
        name,
        price,
        'null(aliexpress)' as condition,
        url,
        NULL AS seller_text,
        source,
        NULL AS shipping, 
        'China' AS seller_location,
        sold_count,
        scraped_at,
        rating,           
        id as product_id,       
        loaded_at,
        filename
    FROM {{ source('ali_source', 'RAW_ALIEXPRESS_MEDICAL') }}
)

SELECT * FROM ebay_data
UNION ALL
SELECT * FROM ali_data
where url is not null