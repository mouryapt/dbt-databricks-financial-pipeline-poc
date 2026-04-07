-- mart_trade_summary.sql
-- Daily trade volume and value summary by security.
-- Business-layer mart table consumed by reinsurance operations reporting.

with trades as (
    select * from {{ ref('stg_trades') }}
),

securities as (
    select * from {{ ref('stg_securities') }}
),

daily_summary as (
    select
        t.trade_date,
        t.security_id,
        s.security_name,
        s.asset_class,
        s.issuer,
        s.exchange,

        -- Volume metrics
        count(*)                                                    as trade_count,
        sum(case when t.trade_direction = 'BUY'  then 1 else 0 end) as buy_count,
        sum(case when t.trade_direction = 'SELL' then 1 else 0 end) as sell_count,

        -- Quantity metrics
        sum(t.quantity)                                             as total_quantity,
        sum(case when t.trade_direction = 'BUY'  then t.quantity else 0 end) as buy_quantity,
        sum(case when t.trade_direction = 'SELL' then t.quantity else 0 end) as sell_quantity,

        -- Value metrics (GBP normalised)
        sum(t.notional_gbp_normalised)                              as total_notional_gbp,
        sum(t.signed_notional_gbp)                                  as net_notional_gbp,
        avg(t.price_gbp)                                            as avg_price_gbp,
        min(t.price_gbp)                                            as min_price_gbp,
        max(t.price_gbp)                                            as max_price_gbp,

        -- Books
        count(distinct t.book)                                      as book_count,
        count(distinct t.trader_id)                                 as trader_count

    from trades t
    inner join securities s on t.security_id = s.security_id
    group by 1, 2, 3, 4, 5, 6
)

select * from daily_summary
order by trade_date, security_id
