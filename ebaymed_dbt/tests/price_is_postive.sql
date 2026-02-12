SELECT
    listing_id,
    platform,
    price_usd,
    listing_url
FROM {{ ref('silver_ebaymed_listings') }}
WHERE price_usd < 0