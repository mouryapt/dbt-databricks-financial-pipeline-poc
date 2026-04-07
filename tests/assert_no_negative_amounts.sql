-- assert_no_negative_amounts.sql
-- Custom DBT test: fails if any settled trade has a negative notional_gbp.
-- Negative notional on a SETTLED trade indicates a bad source data record.
-- (Signed notional for SELL trades is expected to be negative — this test
--  checks the raw notional_gbp field before the sign is applied.)

select
    trade_id,
    trade_date,
    notional_gbp,
    trade_direction,
    trade_status
from {{ ref('stg_trades') }}
where notional_gbp < 0
  and trade_status = 'SETTLED'
