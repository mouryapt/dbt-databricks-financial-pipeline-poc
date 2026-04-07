"""
ingest_trading_data.py — Ingests raw CSV trading data, applies Pandas/NumPy cleansing
and normalisation, then writes clean Delta-ready Parquet files to the output directory.

In production this script writes directly to Databricks Delta Lake via spark.write.format("delta").
For local POC, it outputs Parquet files that mirror the Delta schema.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "bronze"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INGESTION_LOG = DATA_DIR / "ingestion_log.json"


def load_raw_trades(path: Path) -> pd.DataFrame:
    """Load raw CSV trade data."""
    df = pd.read_csv(path, parse_dates=["trade_date"])
    print(f"Loaded {len(df)} raw trade records from {path.name}")
    return df


def cleanse_trades(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Apply Pandas/NumPy cleansing rules:
    - Drop records with null status
    - Remove FAILED trades
    - Normalise string fields
    - Compute GBP-normalised notional using NumPy vectorised ops
    - Add ingestion metadata
    """
    stats = {"raw_count": len(df)}

    # Drop null status rows
    null_mask = df["status"].isna()
    df = df[~null_mask].copy()
    stats["dropped_null_status"] = int(null_mask.sum())

    # Remove FAILED trades
    failed_mask = df["status"] == "FAILED"
    df = df[~failed_mask].copy()
    stats["dropped_failed"] = int(failed_mask.sum())

    # Normalise string fields
    for col in ["direction", "status", "book", "settlement_currency"]:
        df[col] = df[col].str.upper().str.strip()

    # NumPy vectorised: compute normalised GBP notional
    # For non-GBP trades, convert using fx_rate
    is_non_gbp = df["settlement_currency"] != "GBP"
    df["notional_gbp_normalised"] = np.where(
        is_non_gbp,
        np.round(df["notional_gbp"].to_numpy() / df["fx_rate"].to_numpy(), 2),
        df["notional_gbp"]
    )

    # NumPy: compute signed notional (negative for SELL)
    df["signed_notional_gbp"] = np.where(
        df["direction"] == "SELL",
        -df["notional_gbp_normalised"],
        df["notional_gbp_normalised"]
    )

    # Add ingestion metadata
    df["_ingested_at"] = datetime.utcnow().isoformat()
    df["_source"] = "raw_trades.csv"

    stats["clean_count"] = len(df)
    stats["rejection_rate_pct"] = round(
        (stats["raw_count"] - stats["clean_count"]) / stats["raw_count"] * 100, 2
    )
    return df, stats


def cleanse_securities(path: Path) -> pd.DataFrame:
    """Load and cleanse securities reference data."""
    df = pd.read_csv(path)
    df["is_active"] = df["is_active"].astype(bool)
    df["_ingested_at"] = datetime.utcnow().isoformat()
    print(f"Loaded {len(df)} securities reference records")
    return df


def write_to_bronze(df: pd.DataFrame, table_name: str) -> Path:
    """Write clean DataFrame to Parquet (Delta schema-compatible)."""
    out_path = OUTPUT_DIR / f"{table_name}.parquet"
    df.to_parquet(out_path, index=False, engine="pyarrow")
    print(f"Written {len(df)} records → {out_path}")
    return out_path


def log_ingestion(stats: dict, table: str):
    """Append ingestion run to log file."""
    logs = []
    if INGESTION_LOG.exists():
        with open(INGESTION_LOG) as f:
            logs = json.load(f)
    logs.append({"table": table, "timestamp": datetime.utcnow().isoformat(), **stats})
    with open(INGESTION_LOG, "w") as f:
        json.dump(logs, f, indent=2)


if __name__ == "__main__":
    print("=== Trading Data Ingestion Pipeline ===\n")

    # Ingest trades
    raw_trades = load_raw_trades(DATA_DIR / "raw_trades.csv")
    clean_trades, trade_stats = cleanse_trades(raw_trades)
    write_to_bronze(clean_trades, "trades_bronze")
    log_ingestion(trade_stats, "trades")

    # Ingest securities reference
    clean_securities = cleanse_securities(DATA_DIR / "securities_reference.csv")
    write_to_bronze(clean_securities, "securities_bronze")

    print(f"\n=== Ingestion Complete ===")
    print(f"  Raw records:    {trade_stats['raw_count']:,}")
    print(f"  Clean records:  {trade_stats['clean_count']:,}")
    print(f"  Rejected:       {trade_stats['raw_count'] - trade_stats['clean_count']:,} ({trade_stats['rejection_rate_pct']}%)")
    print(f"  Output:         {OUTPUT_DIR}")
