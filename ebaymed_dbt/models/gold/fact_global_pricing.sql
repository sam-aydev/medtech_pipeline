SELECT
 
    s.seller_key,
    l.listing_id as product_natural_key,
    

    l.price_usd,
    l.shipping_cost_usd,
    
 
    (l.price_usd + COALESCE(l.shipping_cost_usd, 0)) as total_landed_cost,
    
    l.quantity_sold,
    l.seller_rating_pct,
    
   
    l.scraped_at_utc as observation_date,
    l.platform 

FROM {{ ref('ebay_listing_snapshot') }} l
LEFT JOIN {{ ref('dim_platform_sellers') }} s 
    ON l.platform = s.platform AND l.seller_name = s.seller_name
WHERE l.dbt_valid_to IS NULL 