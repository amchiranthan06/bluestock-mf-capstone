"""
Day 2: Data Cleaning & Validation Script
Bluestock Fintech - Mutual Fund Analytics Capstone

Cleans all 10 raw CSV datasets from data/raw/ and outputs 10 cleaned CSVs
to data/processed/.
"""

from pathlib import Path
import re
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def clean_fund_master(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    for col in ["fund_house", "scheme_name", "category", "sub_category", "plan", "benchmark", "fund_manager", "risk_category", "sebi_category_code"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    df = df.drop_duplicates(subset=["amfi_code"]).reset_index(drop=True)
    return df


def clean_nav_history(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df = df.dropna(subset=["amfi_code", "date", "nav"])
    df = df[df["nav"] > 0]
    df = df.sort_values(["amfi_code", "date"]).drop_duplicates(subset=["amfi_code", "date"], keep="last")

    # Reindex to full business-day date range per scheme and forward-fill holidays
    full_bdate_range = pd.bdate_range(df["date"].min(), df["date"].max())
    filled_frames = []
    for code, grp in df.groupby("amfi_code", sort=True):
        g = grp.set_index("date").reindex(full_bdate_range)
        g.index.name = "date"
        g["amfi_code"] = code
        g["nav"] = g["nav"].ffill().bfill()
        g = g.reset_index()
        g["daily_return_pct"] = (g["nav"].pct_change() * 100).round(4)
        filled_frames.append(g)

    cleaned = pd.concat(filled_frames, ignore_index=True)
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    return cleaned[["amfi_code", "date", "nav", "daily_return_pct"]]


def clean_aum_by_fund_house(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df["fund_house"] = df["fund_house"].astype(str).str.strip()
    df["aum_lakh_crore"] = pd.to_numeric(df["aum_lakh_crore"], errors="coerce")
    df["aum_crore"] = pd.to_numeric(df["aum_crore"], errors="coerce").astype("Int64")
    df["num_schemes"] = pd.to_numeric(df["num_schemes"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["date", "fund_house"]).drop_duplicates(subset=["date", "fund_house"])
    return df.sort_values(["date", "aum_crore"], ascending=[True, False]).reset_index(drop=True)


def clean_monthly_sip_inflows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["month"] = df["month"].astype(str).str.strip()
    for col in ["sip_inflow_crore", "active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.sort_values("month").drop_duplicates(subset=["month"]).reset_index(drop=True)
    # Recompute YoY growth where missing if 12-month lag exists
    computed_yoy = (df["sip_inflow_crore"].pct_change(12) * 100).round(2)
    df["yoy_growth_pct"] = df["yoy_growth_pct"].fillna(computed_yoy)
    return df


def clean_category_inflows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["month"] = df["month"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()
    df["net_inflow_crore"] = pd.to_numeric(df["net_inflow_crore"], errors="coerce")
    return df.dropna(subset=["month", "category"]).drop_duplicates(subset=["month", "category"]).reset_index(drop=True)


def clean_industry_folio_count(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["month"] = df["month"].astype(str).str.strip()
    for col in ["total_folios_crore", "equity_folios_crore", "debt_folios_crore", "hybrid_folios_crore", "others_folios_crore"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.sort_values("month").drop_duplicates(subset=["month"]).reset_index(drop=True)


def clean_scheme_performance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    numeric_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct", "morningstar_rating",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Flag anomalies: negative Sharpe ratio or expense ratio outside 0.1% - 2.5%
    df["is_negative_sharpe"] = (df["sharpe_ratio"] < 0).astype(int)
    df["is_expense_outlier"] = ((df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)).astype(int)
    df = df.drop_duplicates(subset=["amfi_code"]).reset_index(drop=True)
    return df


def clean_investor_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["investor_id"] = df["investor_id"].astype(str).str.strip()
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")

    # Standardise transaction_type using regex/mapping
    tx_map = {
        "sip": "SIP",
        "systematic": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "redemption": "Redemption",
        "redeem": "Redemption",
    }
    raw_tx = df["transaction_type"].astype(str).str.strip().str.lower().apply(lambda s: re.sub(r"\s+", " ", s))
    df["transaction_type"] = raw_tx.map(tx_map).fillna(df["transaction_type"].astype(str).str.strip())

    # Standardise kyc_status enum values
    kyc_map = {"verified": "Verified", "pending": "Pending"}
    df["kyc_status"] = (
        df["kyc_status"].astype(str).str.strip().str.lower().map(kyc_map).fillna("Pending")
    )

    # Validate amount > 0 and valid dates
    df = df.dropna(subset=["investor_id", "transaction_date", "amfi_code", "amount_inr"])
    df = df[df["amount_inr"] > 0]
    df = df[df["transaction_type"].isin(["SIP", "Lumpsum", "Redemption"])]

    for col in ["state", "city", "city_tier", "age_group", "gender", "payment_mode"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    df["transaction_date"] = df["transaction_date"].dt.strftime("%Y-%m-%d")
    df = df.sort_values(["transaction_date", "investor_id"]).reset_index(drop=True)
    return df


def clean_portfolio_holdings(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    df["portfolio_date"] = pd.to_datetime(df["portfolio_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    for col in ["weight_pct", "market_value_cr", "current_price_inr"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ["stock_symbol", "stock_name", "sector"]:
        df[col] = df[col].astype(str).str.strip()
    return df.dropna(subset=["amfi_code", "stock_symbol", "weight_pct"]).reset_index(drop=True)


def clean_benchmark_indices(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df["index_name"] = df["index_name"].astype(str).str.strip()
    df["close_value"] = pd.to_numeric(df["close_value"], errors="coerce")
    df = df.dropna(subset=["date", "index_name", "close_value"])
    df = df[df["close_value"] > 0]
    return df.sort_values(["index_name", "date"]).drop_duplicates(subset=["index_name", "date"]).reset_index(drop=True)


CLEANERS = {
    "01_fund_master.csv": clean_fund_master,
    "02_nav_history.csv": clean_nav_history,
    "03_aum_by_fund_house.csv": clean_aum_by_fund_house,
    "04_monthly_sip_inflows.csv": clean_monthly_sip_inflows,
    "05_category_inflows.csv": clean_category_inflows,
    "06_industry_folio_count.csv": clean_industry_folio_count,
    "07_scheme_performance.csv": clean_scheme_performance,
    "08_investor_transactions.csv": clean_investor_transactions,
    "09_portfolio_holdings.csv": clean_portfolio_holdings,
    "10_benchmark_indices.csv": clean_benchmark_indices,
}


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Cleaning {len(CLEANERS)} raw CSVs from {RAW_DIR} -> {PROCESSED_DIR}\n")

    for filename, cleaner_fn in CLEANERS.items():
        raw_df = pd.read_csv(RAW_DIR / filename)
        clean_df = cleaner_fn(raw_df)
        out_path = PROCESSED_DIR / filename
        clean_df.to_csv(out_path, index=False)
        print(f"[OK] {filename:<32} raw={len(raw_df):>6} -> clean={len(clean_df):>6} rows | cols={clean_df.shape[1]}")

    print("\nAll 10 cleaned CSVs saved to data/processed/.")


if __name__ == "__main__":
    main()
