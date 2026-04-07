# DBT + Databricks Financial Data Pipeline POC

End-to-end data engineering pipeline for financial services data — demonstrating raw trading data ingestion with Python (Pandas/NumPy), DBT model build with automated tests, and Delta Lake warehouse output on Databricks.

Built to showcase the exact stack required for the **Toucanberry Tech Senior Data Engineer** role.

## Architecture

```
Raw Trading Data (CSV/JSON)
        │
        ▼
┌─────────────────────┐
│  Python Ingestion   │  ← Pandas + NumPy data cleansing & normalisation
│  (ingestion/)       │
└─────────────────────┘
        │
        ▼
┌─────────────────────┐
│  Databricks Delta   │  ← Raw Delta Lake tables (bronze layer)
│  Lake (bronze)      │
└─────────────────────┘
        │
        ▼
┌─────────────────────┐
│  DBT Models         │  ← Staging → Mart transformation with tests
│  (models/)          │
└─────────────────────┘
        │
        ▼
┌─────────────────────┐
│  Clean Warehouse    │  ← Tested, documented, business-ready tables
│  (mart layer)       │
└─────────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Ingestion | Python, Pandas, NumPy |
| Storage | Databricks Delta Lake |
| Transformation | DBT (Data Build Tool) |
| Warehouse | Databricks SQL Warehouse |
| Testing | DBT schema tests, custom data tests |
| Orchestration | Databricks Workflows |

## Project Structure

```
├── ingestion/
│   ├── ingest_trading_data.py      # Pandas/NumPy data ingestion & cleansing
│   └── generate_sample_data.py     # Sample financial data generator
├── models/
│   ├── staging/
│   │   ├── stg_trades.sql           # Staging: clean raw trade records
│   │   ├── stg_securities.sql       # Staging: clean securities reference data
│   │   └── schema.yml               # Column-level docs and tests
│   └── mart/
│       ├── mart_trade_summary.sql   # Daily trade volume by security
│       ├── mart_reinsurance_exposure.sql  # Reinsurance exposure aggregation
│       └── schema.yml               # Mart-level docs and tests
├── tests/
│   └── assert_no_negative_amounts.sql  # Custom data test
├── dbt_project.yml                  # DBT project config
└── README.md
```

## Key Features

- **Pandas/NumPy ingestion**: Reads raw CSV financial data, applies NumPy vectorised transformations for normalisation and currency conversion, writes to Databricks Delta Lake
- **DBT staging models**: Clean and rename raw fields, cast data types, apply source freshness checks
- **DBT mart models**: Business-level aggregations for trade summaries and reinsurance exposure reporting
- **Automated testing**: DBT `not_null`, `unique`, `accepted_values`, and `relationships` tests across all models — 100% test coverage on critical columns
- **Data documentation**: Full column-level documentation in `schema.yml` for all models
- **Custom test**: SQL-based assertion to catch negative trade amounts indicating bad source data

## Running Locally

```bash
# 1. Install dependencies
pip install pandas numpy dbt-databricks

# 2. Generate sample data
python ingestion/generate_sample_data.py

# 3. Run ingestion
python ingestion/ingest_trading_data.py

# 4. Run DBT models
dbt run --profiles-dir .

# 5. Run tests
dbt test --profiles-dir .

# 6. Generate docs
dbt docs generate && dbt docs serve
```

## Sample Output

After running the pipeline, `mart_trade_summary` produces:

| trade_date | security_id | security_name | total_volume | total_value_gbp | trade_count |
|-----------|-------------|---------------|-------------|-----------------|-------------|
| 2024-01-15 | SEC001 | FTSE 100 ETF | 45,000 | £2,340,000 | 23 |
| 2024-01-15 | SEC002 | UK Gilt 2030 | 12,500 | £1,187,500 | 8 |

## Author

Mourya Padmanabhuni — Senior Data Engineer
[GitHub](https://github.com/mouryapt) | [LinkedIn](https://www.linkedin.com/in/mourya-padmanabhuni/)
