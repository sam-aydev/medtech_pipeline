WITH current_snapshot AS (
    SELECT * FROM {{ ref('ebay_listing_snapshot') }}
    WHERE dbt_valid_to IS NULL  
),

cleaned_data AS (
    SELECT
        
        COALESCE(
            product_id::VARCHAR, 
            MD5(url)::VARCHAR
        ) as listing_id,
         
      
        UPPER(source) as platform,
        TRIM(name) as listing_title,
        
        CASE 
            WHEN {{ normalize_currency('price', 'source') }} <= 0 THEN NULL 
            ELSE {{ normalize_currency('price', 'source') }} 
        END as price_usd,
        
      
        CASE 
            WHEN source = 'ebay' AND (shipping ILIKE '%Free%' OR shipping IS NULL) THEN 0.00
            WHEN source = 'ebay' THEN TRY_CAST(REGEXP_REPLACE(shipping, '[^0-9.]', '') AS NUMERIC(10, 2))
            ELSE NULL 
        END as shipping_cost_usd,
       
        TRY_CAST(REGEXP_SUBSTR(sold_count, '\\d+') AS INTEGER) as quantity_sold,
        
        
        url as listing_url,
        COALESCE(condition, 'New') as item_condition,
        scraped_at_utc

    FROM current_snapshot
)

SELECT * FROM cleaned_data