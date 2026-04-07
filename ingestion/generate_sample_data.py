"""
generate_sample_data.py — Creates sample financial trading data for pipeline testing.
Simulates reinsurance/asset management trading records.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta

OUTPUT_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR.mkdir(exist_ok=True)


def generate_trades(n_records: int = 5000, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic trade records."""
    rng = np.random.default_rng(seed)

    securities = [
        ("SEC001", "FTSE 100 ETF", "EQUITY"),
        ("SEC002", "UK Gilt 2030", "BOND"),
        ("SEC003", "Sterling Corp Bond", "BOND"),
        ("SEC004", "Global Real Estate REIT", "EQUITY"),
        ("SEC005", "USD/GBP FX Forward", "DERIVATIVE"),
        ("SEC006", "Reinsurance Cat Bond A", "BOND"),
        ("SEC007", "Reinsurance Cat Bond B", "BOND"),
        ("SEC008", "MSCI World ETF", "EQUITY"),
    ]
    sec_ids, sec_names, sec_types = zip(*securities)

    base_date = datetime(2024, 1, 1)
    trade_dates = [
        (base_date + timedelta(days=int(d))).strftime("%Y-%m-%d")
        for d in rng.integers(0, 90, n_records)
    ]
    idx = rng.integers(0, len(securities), n_records)

    df = pd.DataFrame({
        "trade_id": [f"TRD{str(i).zfill(6)}" for i in range(1, n_records + 1)],
        "trade_date": trade_dates,
        "security_id": np.array(sec_ids)[idx],
        "security_name": np.array(sec_names)[idx],
        "asset_class": np.array(sec_types)[idx],
        "direction": rng.choice(["BUY", "SELL"], n_records),
        "quantity": rng.integers(100, 50000, n_records),
        "price_gbp": np.round(rng.uniform(10.0, 200.0, n_records), 4),
        "trader_id": [f"TDR{str(i).zfill(3)}" for i in rng.integers(1, 15, n_records)],
        "book": rng.choice(["REINS_ALPHA", "REINS_BETA", "ASSET_MGT_1", "ASSET_MGT_2"], n_records),
        "settlement_currency": rng.choice(["GBP", "USD", "EUR"], n_records, p=[0.7, 0.2, 0.1]),
        "fx_rate": np.round(rng.uniform(0.78, 1.30, n_records), 6),
        # Intentionally inject some data quality issues for testing
        "status": rng.choice(["SETTLED", "PENDING", "FAILED", None], n_records, p=[0.85, 0.10, 0.03, 0.02]),
    })

    # Compute notional value
    df["notional_gbp"] = np.round(df["quantity"] * df["price_gbp"], 2)

    out_path = OUTPUT_DIR / "raw_trades.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} trade records → {out_path}")
    return df


def generate_securities_reference() -> pd.DataFrame:
    """Generate securities reference table."""
    data = [
        ("SEC001", "FTSE 100 ETF", "EQUITY", "GBP", "iShares", "LSE", True),
        ("SEC002", "UK Gilt 2030", "BOND", "GBP", "UK DMO", "LSE", True),
        ("SEC003", "Sterling Corp Bond", "BOND", "GBP", "Barclays", "LSE", True),
        ("SEC004", "Global Real Estate REIT", "EQUITY", "GBP", "Legal & General", "LSE", True),
        ("SEC005", "USD/GBP FX Forward", "DERIVATIVE", "USD", "Internal", "OTC", False),
        ("SEC006", "Reinsurance Cat Bond A", "BOND", "GBP", "Swiss Re", "OTC", True),
        ("SEC007", "Reinsurance Cat Bond B", "BOND", "GBP", "Munich Re", "OTC", True),
        ("SEC008", "MSCI World ETF", "EQUITY", "USD", "Vanguard", "LSE", True),
    ]
    df = pd.DataFrame(data, columns=[
        "security_id", "security_name", "asset_class", "base_currency",
        "issuer", "exchange", "is_active"
    ])
    out_path = OUTPUT_DIR / "securities_reference.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} securities reference records → {out_path}")
    return df


if __name__ == "__main__":
    print("=== Generating Sample Financial Data ===")
    trades = generate_trades(5000)
    securities = generate_securities_reference()
    print(f"\nSummary:")
    print(f"  Trades: {len(trades)} records, {trades['security_id'].nunique()} securities")
    print(f"  Books: {trades['book'].unique().tolist()}")
    print(f"  Date range: {trades['trade_date'].min()} to {trades['trade_date'].max()}")
    print(f"  Total notional: £{trades['notional_gbp'].sum():,.0f}")
