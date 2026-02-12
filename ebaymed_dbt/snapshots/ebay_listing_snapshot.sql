{% snapshot ebay_listing_snapshot %}

{{
    config(
      target_schema='snapshots',
      unique_key='surrogate_id',
      strategy='timestamp',
      updated_at='scraped_at'
    )
}}

with source_data as (
    select * from {{ ref('bronze_layer') }}
),

unique_source as (
    select 

        MD5(NVL(source, '') || NVL(product_id, '')) as surrogate_id,
        *
    from source_data
    qualify row_number() over (
        partition by surrogate_id 
        order by scraped_at desc
    ) = 1
)

select * from unique_source

{% endsnapshot %}  