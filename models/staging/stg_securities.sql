-- stg_securities.sql
-- Staging model: cleans securities reference data.
-- Filters to active securities only, standardises fields.

with source as (
    select * from {{ source('bronze', 'securities_bronze') }}
),

cleaned as (
    select
        security_id,
        security_name,
        upper(asset_class)          as asset_class,
        upper(base_currency)        as base_currency,
        issuer,
        upper(exchange)             as exchange,
        cast(is_active as boolean)  as is_active,
        _ingested_at

    from source
    where is_active = true
)

select * from cleaned
