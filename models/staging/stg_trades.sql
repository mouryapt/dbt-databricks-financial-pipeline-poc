-- stg_trades.sql
-- Staging model: cleans and standardises raw trade records from the bronze layer.
-- Casts data types, renames fields to snake_case, and filters out non-settled records.

with source as (
    select * from {{ source('bronze', 'trades_bronze') }}
),

renamed as (
    select
        trade_id,
        cast(trade_date as date)              as trade_date,
        security_id,
        security_name,
        asset_class,
        upper(direction)                      as trade_direction,
        cast(quantity as bigint)              as quantity,
        cast(price_gbp as decimal(18, 4))     as price_gbp,
        trader_id,
        book,
        upper(settlement_currency)            as settlement_currency,
        cast(fx_rate as decimal(18, 6))       as fx_rate,
        upper(status)                         as trade_status,
        cast(notional_gbp as decimal(18, 2))  as notional_gbp,
        cast(notional_gbp_normalised as decimal(18, 2)) as notional_gbp_normalised,
        cast(signed_notional_gbp as decimal(18, 2))     as signed_notional_gbp,
        _ingested_at,
        _source

    from source
    where status = 'SETTLED'
      and quantity > 0
      and price_gbp > 0
)

select * from renamed
