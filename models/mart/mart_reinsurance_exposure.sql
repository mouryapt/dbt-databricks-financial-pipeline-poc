-- mart_reinsurance_exposure.sql
-- Aggregates net reinsurance exposure by book and security category.
-- Used by reinsurance operations teams to monitor portfolio-level risk positions.

with trades as (
    select * from {{ ref('stg_trades') }}
),

securities as (
    select * from {{ ref('stg_securities') }}
),

-- Filter to reinsurance books only
reins_trades as (
    select
        t.*,
        s.security_name,
        s.asset_class,
        s.issuer

    from trades t
    inner join securities s on t.security_id = s.security_id
    where t.book like 'REINS_%'
),

-- Aggregate by book + asset class + month
monthly_exposure as (
    select
        date_trunc('month', trade_date)     as exposure_month,
        book,
        asset_class,

        -- Position sizing
        sum(signed_notional_gbp)            as net_exposure_gbp,
        sum(notional_gbp_normalised)        as gross_exposure_gbp,
        sum(quantity)                       as net_quantity,

        -- Risk indicators
        count(distinct security_id)         as unique_securities,
        count(*)                            as trade_count,
        max(notional_gbp_normalised)        as largest_single_trade_gbp,

        -- Long/short split
        sum(case when trade_direction = 'BUY'  then notional_gbp_normalised else 0 end) as long_exposure_gbp,
        sum(case when trade_direction = 'SELL' then notional_gbp_normalised else 0 end) as short_exposure_gbp

    from reins_trades
    group by 1, 2, 3
),

-- Compute long/short ratio as risk metric
final as (
    select
        *,
        case
            when short_exposure_gbp > 0
            then round(long_exposure_gbp / short_exposure_gbp, 4)
            else null
        end as long_short_ratio,

        case
            when gross_exposure_gbp > 0
            then round(abs(net_exposure_gbp) / gross_exposure_gbp * 100, 2)
            else 0
        end as directional_bias_pct

    from monthly_exposure
)

select * from final
order by exposure_month desc, book, asset_class
