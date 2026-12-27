"""
Day 6: Advanced Analytics & Risk Metrics Script
Bluestock Fintech - Mutual Fund Analytics Capstone

Computes and exports:
1. Historical VaR (95%) & CVaR for all 40 schemes -> data/processed/var_cvar_report.csv
2. Rolling 90-day Sharpe Ratio for 5 key funds -> reports/rolling_sharpe_chart.png
3. Investor Cohort Analysis (first transaction year) -> data/processed/cohort_analysis.csv
4. SIP Continuity Analysis (6+ SIPs, >35 days gap = at-risk) -> data/processed/sip_continuity.csv
5. Sector HHI Concentration across equity funds -> data/processed/sector_hhi.csv & reports/sector_hhi_chart.png
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

TRADING_DAYS = 252
KEY_ROLLING_FUNDS = ["125498", "119552", "120504", "118634", "119094"]


def compute_var_cvar(nav_df: pd.DataFrame, fund_master: pd.DataFrame) -> pd.DataFrame:
    """Compute Historical VaR (95%, 5th percentile) and CVaR (mean below VaR) per scheme."""
    rows = []
    for code, grp in nav_df.groupby("amfi_code", sort=True):
        r = grp["daily_return"].dropna()
        var_95 = float(np.percentile(r, 5))
        tail = r[r <= var_95]
        cvar_95 = float(tail.mean()) if len(tail) > 0 else var_95
        rows.append({
            "amfi_code": code,
            "var_95_daily_pct": round(var_95 * 100, 4),
            "cvar_95_daily_pct": round(cvar_95 * 100, 4),
            "worst_day_pct": round(float(r.min()) * 100, 4),
            "best_day_pct": round(float(r.max()) * 100, 4),
        })

    out = fund_master[["amfi_code", "scheme_name", "fund_house", "sub_category", "plan", "risk_category"]].merge(
        pd.DataFrame(rows), on="amfi_code", how="inner"
    )
    return out.sort_values("var_95_daily_pct", ascending=True).reset_index(drop=True)


def plot_rolling_sharpe(nav_df: pd.DataFrame, fund_master: pd.DataFrame) -> Path:
    """Plot Rolling 90-day Annualised Sharpe Ratio for 5 key funds."""
    name_map = dict(zip(fund_master["amfi_code"], fund_master["scheme_name"]))
    fig, ax = plt.subplots(figsize=(13, 6))

    for code in KEY_ROLLING_FUNDS:
        sub = nav_df[nav_df["amfi_code"] == code].sort_values("date").copy()
        r = sub["daily_return"]
        rolling_sharpe = (r.rolling(90).mean() / r.rolling(90).std()) * np.sqrt(TRADING_DAYS)
        label = name_map.get(code, code).replace(" - Growth", "").replace(" - Direct Plan", " (Direct)")
        ax.plot(sub["date"], rolling_sharpe, linewidth=1.6, label=label)

    ax.axhline(0, color="black", linestyle="--", linewidth=1, alpha=0.6)
    ax.set_title("Rolling 90-Day Annualised Sharpe Ratio — 5 Key Equity Funds (2022–2026)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rolling 90-Day Sharpe Ratio")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=8.5, frameon=True)
    fig.tight_layout()

    out_path = REPORTS_DIR / "rolling_sharpe_chart.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def compute_cohort_analysis(tx_df: pd.DataFrame, fund_master: pd.DataFrame) -> pd.DataFrame:
    """Group investors by first transaction year and compute cohort metrics."""
    tx = tx_df.merge(fund_master[["amfi_code", "scheme_name", "sub_category"]], on="amfi_code", how="left")
    first_yr = tx.groupby("investor_id")["transaction_date"].min().dt.year.rename("cohort_year")
    tx = tx.merge(first_yr, on="investor_id", how="left")

    rows = []
    for yr, grp in tx.groupby("cohort_year", sort=True):
        sip_grp = grp[grp["transaction_type"] == "SIP"]
        inflow_grp = grp[grp["transaction_type"].isin(["SIP", "Lumpsum"])]
        top_fund = inflow_grp["scheme_name"].value_counts().idxmax()
        top_cat = inflow_grp["sub_category"].value_counts().idxmax()
        rows.append({
            "cohort_year": int(yr),
            "unique_investors": int(grp["investor_id"].nunique()),
            "total_transactions": int(len(grp)),
            "avg_sip_amount_inr": round(float(sip_grp["amount_inr"].mean()), 2),
            "total_invested_inr": int(inflow_grp["amount_inr"].sum()),
            "total_invested_crore": round(float(inflow_grp["amount_inr"].sum()) / 1e7, 2),
            "top_fund_preference": top_fund,
            "top_category_preference": top_cat,
        })
    return pd.DataFrame(rows)


def compute_sip_continuity(tx_df: pd.DataFrame) -> pd.DataFrame:
    """For investors with 6+ SIP transactions, compute avg gap (days) and flag >35 days as at-risk."""
    sip = tx_df[tx_df["transaction_type"] == "SIP"].sort_values(["investor_id", "transaction_date"]).copy()
    sip["gap_days"] = sip.groupby("investor_id")["transaction_date"].diff().dt.days

    agg = sip.groupby("investor_id", as_index=False).agg(
        sip_count=("transaction_date", "count"),
        first_sip_date=("transaction_date", "min"),
        last_sip_date=("transaction_date", "max"),
        avg_gap_days=("gap_days", "mean"),
        avg_sip_inr=("amount_inr", "mean"),
    )
    agg = agg[agg["sip_count"] >= 6].copy()
    agg["avg_gap_days"] = agg["avg_gap_days"].round(2)
    agg["avg_sip_inr"] = agg["avg_sip_inr"].round(2)
    agg["continuity_status"] = np.where(agg["avg_gap_days"] > 35, "at-risk", "healthy")
    agg["first_sip_date"] = agg["first_sip_date"].dt.strftime("%Y-%m-%d")
    agg["last_sip_date"] = agg["last_sip_date"].dt.strftime("%Y-%m-%d")
    return agg.sort_values("avg_gap_days", ascending=False).reset_index(drop=True)


def compute_sector_hhi(holdings_df: pd.DataFrame, fund_master: pd.DataFrame) -> pd.DataFrame:
    """Compute Herfindahl-Hirschman Index (HHI) = sum(sector_weight^2) per equity fund."""
    sector_wt = holdings_df.groupby(["amfi_code", "sector"], as_index=False)["weight_pct"].sum()
    sector_wt["weight_sq"] = sector_wt["weight_pct"] ** 2

    hhi = sector_wt.groupby("amfi_code", as_index=False).agg(
        sector_hhi=("weight_sq", "sum"),
        num_sectors=("sector", "nunique"),
        top_sector_weight_pct=("weight_pct", "max"),
    )
    top_sec = (
        sector_wt.sort_values(["amfi_code", "weight_pct"], ascending=[True, False])
        .groupby("amfi_code", as_index=False)
        .first()[["amfi_code", "sector"]]
        .rename(columns={"sector": "top_sector"})
    )
    hhi = hhi.merge(top_sec, on="amfi_code", how="left").merge(
        fund_master[["amfi_code", "scheme_name", "sub_category"]], on="amfi_code", how="left"
    )
    hhi["sector_hhi"] = hhi["sector_hhi"].round(2)
    hhi["concentration_level"] = pd.cut(
        hhi["sector_hhi"], bins=[0, 1500, 2500, 100000], labels=["Diversified", "Moderate", "Concentrated"]
    )
    hhi = hhi.sort_values("sector_hhi", ascending=False).reset_index(drop=True)

    # Plot top 15 by HHI
    fig, ax = plt.subplots(figsize=(11, 6))
    top15 = hhi.head(15).iloc[::-1]
    sns.barplot(data=top15, x="sector_hhi", y="scheme_name", palette="magma", ax=ax)
    ax.axvline(2500, color="red", linestyle="--", linewidth=1.2, label="High Concentration Threshold (2500)")
    ax.set_title("Top 15 Equity Mutual Funds by Sector HHI Concentration", fontweight="bold")
    ax.set_xlabel("Sector HHI = sum(Sector Weight % ^ 2)")
    ax.set_ylabel("")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "sector_hhi_chart.png", dpi=150)
    plt.close(fig)

    return hhi


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    fund_master = pd.read_csv(PROCESSED_DIR / "01_fund_master.csv", dtype={"amfi_code": str})
    nav_df = pd.read_csv(PROCESSED_DIR / "returns_computed.csv", dtype={"amfi_code": str})
    tx_df = pd.read_csv(PROCESSED_DIR / "08_investor_transactions.csv", dtype={"amfi_code": str})
    holdings_df = pd.read_csv(PROCESSED_DIR / "09_portfolio_holdings.csv", dtype={"amfi_code": str})

    nav_df["date"] = pd.to_datetime(nav_df["date"])
    tx_df["transaction_date"] = pd.to_datetime(tx_df["transaction_date"])

    var_df = compute_var_cvar(nav_df, fund_master)
    var_df.to_csv(PROCESSED_DIR / "var_cvar_report.csv", index=False)

    rolling_path = plot_rolling_sharpe(nav_df, fund_master)

    cohort_df = compute_cohort_analysis(tx_df, fund_master)
    cohort_df.to_csv(PROCESSED_DIR / "cohort_analysis.csv", index=False)

    sip_cont_df = compute_sip_continuity(tx_df)
    sip_cont_df.to_csv(PROCESSED_DIR / "sip_continuity.csv", index=False)

    hhi_df = compute_sector_hhi(holdings_df, fund_master)
    hhi_df.to_csv(PROCESSED_DIR / "sector_hhi.csv", index=False)

    print("=== 1. Highest Tail Risk (Worst Daily 95% VaR / CVaR) ===")
    print(var_df[["scheme_name", "sub_category", "var_95_daily_pct", "cvar_95_daily_pct", "worst_day_pct"]].head(5).to_string(index=False))

    print("\n=== 2. Investor Cohort Analysis ===")
    print(cohort_df.to_string(index=False))

    at_risk_cnt = int((sip_cont_df["continuity_status"] == "at-risk").sum())
    healthy_cnt = int((sip_cont_df["continuity_status"] == "healthy").sum())
    print(f"\n=== 3. SIP Continuity (6+ SIPs: {len(sip_cont_df)} investors) ===")
    print(f"Healthy (<=35d gap): {healthy_cnt} | At-Risk (>35d gap): {at_risk_cnt} ({at_risk_cnt / len(sip_cont_df) * 100:.1f}%)")

    print("\n=== 4. Top 5 Most Concentrated Equity Funds (Sector HHI) ===")
    print(hhi_df[["scheme_name", "sector_hhi", "top_sector", "top_sector_weight_pct", "concentration_level"]].head(5).to_string(index=False))
    print(f"\nSaved rolling Sharpe chart to: {rolling_path}")


if __name__ == "__main__":
    main()
