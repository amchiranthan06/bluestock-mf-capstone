"""
Day 2: SQLite Star Schema Loader
Bluestock Fintech - Mutual Fund Analytics Capstone

Executes sql/schema.sql against db/bluestock_mf.db, populates dim_date and all
10 cleaned datasets from data/processed/ via SQLAlchemy, and verifies that
loaded SQLite table row counts match the source CSV row counts.
"""

from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, event, text


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"


TABLE_FILE_MAP = [
    ("dim_fund", "01_fund_master.csv"),
    ("fact_nav", "02_nav_history.csv"),
    ("fact_aum", "03_aum_by_fund_house.csv"),
    ("fact_sip_industry", "04_monthly_sip_inflows.csv"),
    ("fact_category_inflows", "05_category_inflows.csv"),
    ("fact_folio_count", "06_industry_folio_count.csv"),
    ("fact_performance", "07_scheme_performance.csv"),
    ("fact_transactions", "08_investor_transactions.csv"),
    ("fact_portfolio", "09_portfolio_holdings.csv"),
    ("fact_benchmark_indices", "10_benchmark_indices.csv"),
]


def build_dim_date() -> pd.DataFrame:
    """Collect all unique dates across fact tables and generate calendar attributes."""
    date_series_list = [
        pd.read_csv(PROCESSED_DIR / "02_nav_history.csv", usecols=["date"])["date"],
        pd.read_csv(PROCESSED_DIR / "03_aum_by_fund_house.csv", usecols=["date"])["date"],
        pd.read_csv(PROCESSED_DIR / "08_investor_transactions.csv", usecols=["transaction_date"])["transaction_date"],
        pd.read_csv(PROCESSED_DIR / "10_benchmark_indices.csv", usecols=["date"])["date"],
    ]
    all_dates = pd.to_datetime(pd.concat(date_series_list, ignore_index=True).dropna().unique())
    all_dates = pd.Series(sorted(all_dates))

    dim_date = pd.DataFrame({
        "date_id": all_dates.dt.strftime("%Y%m%d").astype(int),
        "date": all_dates.dt.strftime("%Y-%m-%d"),
        "year": all_dates.dt.year,
        "month": all_dates.dt.month,
        "year_month": all_dates.dt.strftime("%Y-%m"),
        "quarter": all_dates.dt.quarter,
        "day_of_week": all_dates.dt.dayofweek,
        "is_weekday": (all_dates.dt.dayofweek < 5).astype(int),
    })
    return dim_date


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    engine = create_engine(f"sqlite:///{DB_PATH}")

    @event.listens_for(engine, "connect")
    def _enable_sqlite_fks(dbapi_conn, _connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    # Execute DDL schema
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    raw_conn = engine.raw_connection()
    try:
        raw_conn.executescript(schema_sql)
        raw_conn.commit()
    finally:
        raw_conn.close()

    # Load dim_date first (referenced by fact_nav, fact_transactions, fact_aum, fact_benchmark_indices)
    dim_date_df = build_dim_date()
    dim_date_df.to_sql("dim_date", engine, if_exists="append", index=False)
    print(f"[OK] {'dim_date':<24} loaded {len(dim_date_df):>6} rows")

    # Load all 10 cleaned CSVs (dim_fund is first in TABLE_FILE_MAP)
    mismatches = []
    with engine.connect() as conn:
        for table_name, csv_name in TABLE_FILE_MAP:
            df = pd.read_csv(PROCESSED_DIR / csv_name, dtype={"amfi_code": str})
            df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=5000)

            db_count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar_one()
            csv_count = len(df)
            status = "MATCH" if db_count == csv_count else "MISMATCH"
            print(f"[{status}] {table_name:<24} csv={csv_count:>6} | db={db_count:>6}")
            if db_count != csv_count:
                mismatches.append((table_name, csv_count, db_count))

    if mismatches:
        raise RuntimeError(f"Row count mismatch detected: {mismatches}")

    print(f"\nSQLite database successfully built and verified at: {DB_PATH}")


if __name__ == "__main__":
    main()
