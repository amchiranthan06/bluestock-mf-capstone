"""
Day 4: Fund Performance & Risk Analytics Script
Bluestock Fintech - Mutual Fund Analytics Capstone

Computes:
1. Daily returns for all 40 schemes
2. 1-yr, 3-yr, and full-period (5-yr proxy) CAGR using trading days (252/year)
3. Annualised Sharpe Ratio (Rf = 6.5%) & Sortino Ratio
4. OLS Alpha & Beta vs NIFTY100 (scipy.stats.linregress)
5. Maximum Drawdown & worst peak-to-trough date range
6. Composite Fund Scorecard (0-100)
7. Tracking Error & 3-year Benchmark Comparison Chart (Top 5 vs NIFTY50 & NIFTY100)
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import linregress


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

TRADING_DAYS_PER_YEAR = 252
RISK_FREE_ANNUAL = 0.065
RISK_FREE_DAILY = RISK_FREE_ANNUAL / TRADING_DAYS_PER_YEAR


def compute_cagr_trading_days(nav_series: pd.Series, trading_days: int | None = None) -> float:
    """Compute CAGR = (NAV_end / NAV_start) ^ (252 / n_periods) - 1."""
    if trading_days is not None:
        if len(nav_series) <= trading_days:
            sub = nav_series
        else:
            sub = nav_series.iloc[-(trading_days + 1):]
    else:
        sub = nav_series

    n_periods = len(sub) - 1
    if n_periods <= 0 or sub.iloc[0] <= 0:
        return np.nan
    return float((sub.iloc[-1] / sub.iloc[0]) ** (TRADING_DAYS_PER_YEAR / n_periods) - 1.0)


def compute_max_drawdown(df_scheme: pd.DataFrame) -> tuple[float, str, str]:
    """Return (max_drawdown_decimal, peak_date, trough_date)."""
    nav = df_scheme["nav"].values
    dates = df_scheme["date"].dt.strftime("%Y-%m-%d").values
    running_max = np.maximum.accumulate(nav)
    drawdowns = nav / running_max - 1.0

    trough_idx = int(np.argmin(drawdowns))
    max_dd = float(drawdowns[trough_idx])
    peak_idx = int(np.argmax(nav[: trough_idx + 1]))
    return max_dd, dates[peak_idx], dates[trough_idx]


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    fund_master = pd.read_csv(PROCESSED_DIR / "01_fund_master.csv", dtype={"amfi_code": str})
    nav_df = pd.read_csv(PROCESSED_DIR / "02_nav_history.csv", dtype={"amfi_code": str})
    bench_df = pd.read_csv(PROCESSED_DIR / "10_benchmark_indices.csv")

    nav_df["date"] = pd.to_datetime(nav_df["date"])
    nav_df = nav_df.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    nav_df["daily_return"] = nav_df.groupby("amfi_code")["nav"].pct_change()
    nav_df.to_csv(PROCESSED_DIR / "returns_computed.csv", index=False)

    # Prepare benchmark daily returns
    bench_df["date"] = pd.to_datetime(bench_df["date"])
    bench_pivot = bench_df.pivot(index="date", columns="index_name", values="close_value").sort_index()
    bench_returns = bench_pivot.pct_change()
    nifty100_ret = bench_returns["NIFTY100"].dropna()
    nifty50_ret = bench_returns["NIFTY50"].dropna()

    records = []
    for code, grp in nav_df.groupby("amfi_code", sort=True):
        grp = grp.sort_values("date").reset_index(drop=True)
        r = grp.set_index("date")["daily_return"].dropna()

        # CAGRs (1yr = 252 trading days, 3yr = 756 trading days, full history ~4.56yr as 5yr proxy)
        cagr_1yr = compute_cagr_trading_days(grp["nav"], 252) * 100
        cagr_3yr = compute_cagr_trading_days(grp["nav"], 756) * 100
        cagr_full = compute_cagr_trading_days(grp["nav"], None) * 100

        # Sharpe & Sortino
        excess_daily = r - RISK_FREE_DAILY
        std_daily = float(r.std(ddof=1))
        ann_vol = std_daily * np.sqrt(TRADING_DAYS_PER_YEAR) * 100
        sharpe = float((excess_daily.mean() / std_daily) * np.sqrt(TRADING_DAYS_PER_YEAR)) if std_daily > 0 else np.nan

        neg_returns = r[r < 0]
        downside_std = float(neg_returns.std(ddof=1)) if len(neg_returns) > 1 else np.nan
        sortino = (
            float((excess_daily.mean() / downside_std) * np.sqrt(TRADING_DAYS_PER_YEAR))
            if downside_std and downside_std > 0
            else np.nan
        )

        # OLS Alpha & Beta vs NIFTY100
        aligned = pd.concat([r.rename("fund"), nifty100_ret.rename("bench")], axis=1).dropna()
        reg = linregress(aligned["bench"], aligned["fund"])
        alpha_ann_pct = float(reg.intercept * TRADING_DAYS_PER_YEAR * 100)
        beta = float(reg.slope)
        r_squared = float(reg.rvalue ** 2)

        # Tracking Error vs NIFTY100 & NIFTY50 (over last 3 years = 756 trading days)
        aligned_3yr = pd.concat(
            [r.rename("fund"), nifty100_ret.rename("nifty100"), nifty50_ret.rename("nifty50")],
            axis=1,
        ).dropna().iloc[-756:]
        te_nifty100 = float((aligned_3yr["fund"] - aligned_3yr["nifty100"]).std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR) * 100)
        te_nifty50 = float((aligned_3yr["fund"] - aligned_3yr["nifty50"]).std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR) * 100)

        # Maximum Drawdown
        max_dd, peak_dt, trough_dt = compute_max_drawdown(grp)

        records.append({
            "amfi_code": code,
            "cagr_1yr_pct": round(cagr_1yr, 2),
            "cagr_3yr_pct": round(cagr_3yr, 2),
            "cagr_full_pct": round(cagr_full, 2),
            "ann_volatility_pct": round(ann_vol, 2),
            "sharpe_ratio": round(sharpe, 4),
            "sortino_ratio": round(sortino, 4),
            "alpha_pct": round(alpha_ann_pct, 2),
            "beta": round(beta, 4),
            "r_squared": round(r_squared, 4),
            "tracking_error_nifty100_pct": round(te_nifty100, 2),
            "tracking_error_nifty50_pct": round(te_nifty50, 2),
            "max_drawdown_pct": round(max_dd * 100, 2),
            "dd_peak_date": peak_dt,
            "dd_trough_date": trough_dt,
        })

    metrics_df = pd.DataFrame(records)
    merged = fund_master.merge(metrics_df, on="amfi_code", how="inner")

    # Save alpha_beta.csv and cagr_report.csv
    alpha_beta_cols = [
        "amfi_code", "scheme_name", "fund_house", "sub_category", "plan",
        "alpha_pct", "beta", "r_squared", "tracking_error_nifty100_pct", "tracking_error_nifty50_pct",
    ]
    merged[alpha_beta_cols].sort_values("alpha_pct", ascending=False).to_csv(
        PROCESSED_DIR / "alpha_beta.csv", index=False
    )

    cagr_cols = [
        "amfi_code", "scheme_name", "fund_house", "sub_category", "plan",
        "cagr_1yr_pct", "cagr_3yr_pct", "cagr_full_pct", "ann_volatility_pct",
    ]
    merged[cagr_cols].sort_values("cagr_3yr_pct", ascending=False).to_csv(
        PROCESSED_DIR / "cagr_report.csv", index=False
    )

    # Composite Fund Scorecard (0-100):
    # 30% * 3yr return rank + 25% * Sharpe rank + 20% * Alpha rank
    # + 15% * expense ratio rank (inverse) + 10% * max DD rank (inverse, less negative = better)
    merged["rank_3yr_pct"] = merged["cagr_3yr_pct"].rank(pct=True) * 100
    merged["rank_sharpe_pct"] = merged["sharpe_ratio"].rank(pct=True) * 100
    merged["rank_alpha_pct"] = merged["alpha_pct"].rank(pct=True) * 100
    merged["rank_expense_inv_pct"] = merged["expense_ratio_pct"].rank(ascending=False, pct=True) * 100
    # max_drawdown_pct is negative (e.g. -10% is better than -25%), so higher value = better
    merged["rank_max_dd_inv_pct"] = merged["max_drawdown_pct"].rank(ascending=True, pct=True) * 100

    merged["composite_score"] = (
        0.30 * merged["rank_3yr_pct"]
        + 0.25 * merged["rank_sharpe_pct"]
        + 0.20 * merged["rank_alpha_pct"]
        + 0.15 * merged["rank_expense_inv_pct"]
        + 0.10 * merged["rank_max_dd_inv_pct"]
    ).round(2)

    merged["scorecard_rank"] = merged["composite_score"].rank(ascending=False, method="min").astype(int)
    scorecard = merged.sort_values("composite_score", ascending=False).reset_index(drop=True)
    scorecard.to_csv(PROCESSED_DIR / "fund_scorecard.csv", index=False)

    # Plot Benchmark Comparison Chart: Top 5 funds (by 3yr CAGR) vs NIFTY50 & NIFTY100 over last 3 years
    top5 = scorecard.sort_values("cagr_3yr_pct", ascending=False).head(5)
    last_date = nav_df["date"].max()
    start_3yr = sorted(nav_df["date"].unique())[-757]

    fig, ax = plt.subplots(figsize=(13, 7))
    for _, row in top5.iterrows():
        sub = nav_df[(nav_df["amfi_code"] == row["amfi_code"]) & (nav_df["date"] >= start_3yr)].copy()
        sub["norm"] = (sub["nav"] / sub["nav"].iloc[0]) * 100
        short_name = row["scheme_name"].replace(" - Growth", "").replace(" - Direct Plan", " (Direct)")
        ax.plot(sub["date"], sub["norm"], linewidth=1.8, label=f"{short_name} ({row['cagr_3yr_pct']:.1f}% CAGR)")

    for bench_col, style in [("NIFTY100", "--"), ("NIFTY50", ":")]:
        b_sub = bench_pivot.loc[bench_pivot.index >= start_3yr, bench_col].dropna()
        b_norm = (b_sub / b_sub.iloc[0]) * 100
        b_cagr = compute_cagr_trading_days(b_sub, 756) * 100
        ax.plot(b_norm.index, b_norm.values, linestyle=style, linewidth=2.2, color="black" if bench_col == "NIFTY50" else "dimgray",
                label=f"{bench_col} ({b_cagr:.1f}% CAGR)")

    ax.set_title("3-Year Cumulative Growth: Top 5 Funds vs NIFTY 50 & NIFTY 100 (Base = 100)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Indexed Value (Base 100)")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=8.5, frameon=True)
    fig.tight_layout()
    chart_path = REPORTS_DIR / "benchmark_chart.png"
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    print("Top 10 Funds by Composite Scorecard (0-100):")
    print(scorecard[[
        "scorecard_rank", "amfi_code", "scheme_name", "cagr_3yr_pct",
        "sharpe_ratio", "sortino_ratio", "alpha_pct", "beta", "max_drawdown_pct", "composite_score"
    ]].head(10).to_string(index=False))
    print(f"\nSaved: {PROCESSED_DIR / 'fund_scorecard.csv'}")
    print(f"Saved: {PROCESSED_DIR / 'alpha_beta.csv'}")
    print(f"Saved: {chart_path}")


if __name__ == "__main__":
    main()
