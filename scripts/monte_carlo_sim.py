"""
Bonus B3: 5-Year Monte Carlo NAV Projection with Uncertainty Bands
Bluestock Fintech - Mutual Fund Analytics Capstone

Uses Geometric Brownian Motion calibrated on historical daily log-returns
(1,000 simulations x 1,260 trading days = 5 years) for 5 key funds.
Exports data/processed/monte_carlo_5yr.csv and reports/monte_carlo_5yr.png.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

KEY_FUNDS = ["148567", "100033", "119551", "120505", "118634"]
N_SIMS = 1000
N_DAYS = 5 * 252
SEED = 42


def simulate_gbm(nav_series: pd.Series, n_sims: int = N_SIMS, n_days: int = N_DAYS) -> np.ndarray:
    """Simulate future NAV paths using Geometric Brownian Motion."""
    log_ret = np.log(nav_series / nav_series.shift(1)).dropna()
    mu = float(log_ret.mean())
    sigma = float(log_ret.std(ddof=1))

    rng = np.random.default_rng(SEED)
    shocks = rng.normal(loc=(mu - 0.5 * sigma ** 2), scale=sigma, size=(n_days, n_sims))
    cum_paths = np.exp(np.cumsum(shocks, axis=0))
    start_nav = float(nav_series.iloc[-1])
    paths = np.vstack([np.full((1, n_sims), start_nav), start_nav * cum_paths])
    return paths


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    fund_master = pd.read_csv(PROCESSED_DIR / "01_fund_master.csv", dtype={"amfi_code": str})
    nav_df = pd.read_csv(PROCESSED_DIR / "02_nav_history.csv", dtype={"amfi_code": str})
    nav_df["date"] = pd.to_datetime(nav_df["date"])

    name_map = dict(zip(fund_master["amfi_code"], fund_master["scheme_name"]))
    summary_rows = []

    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5))
    axes_flat = axes.flatten()
    years_axis = np.linspace(0, 5, N_DAYS + 1)

    for idx, code in enumerate(KEY_FUNDS):
        sub = nav_df[nav_df["amfi_code"] == code].sort_values("date")
        paths = simulate_gbm(sub["nav"])
        p10 = np.percentile(paths, 10, axis=1)
        p25 = np.percentile(paths, 25, axis=1)
        p50 = np.percentile(paths, 50, axis=1)
        p75 = np.percentile(paths, 75, axis=1)
        p90 = np.percentile(paths, 90, axis=1)

        start_nav = float(sub["nav"].iloc[-1])
        summary_rows.append({
            "amfi_code": code,
            "scheme_name": name_map.get(code, code),
            "current_nav": round(start_nav, 2),
            "proj_5yr_p10": round(float(p10[-1]), 2),
            "proj_5yr_p50_median": round(float(p50[-1]), 2),
            "proj_5yr_p90": round(float(p90[-1]), 2),
            "median_5yr_cagr_pct": round(((p50[-1] / start_nav) ** (1 / 5) - 1) * 100, 2),
        })

        ax = axes_flat[idx]
        ax.fill_between(years_axis, p10, p90, color="#0D6EFD", alpha=0.15, label="P10–P90 Band")
        ax.fill_between(years_axis, p25, p75, color="#0D6EFD", alpha=0.30, label="P25–P75 Band")
        ax.plot(years_axis, p50, color="#0A2540", linewidth=2.0, label="Median (P50)")
        short_title = name_map.get(code, code).replace(" - Growth", "").replace(" - Regular Plan", "")
        ax.set_title(short_title[:36], fontsize=10, fontweight="bold")
        ax.set_xlabel("Years Ahead")
        ax.set_ylabel("Projected NAV (Rs.)")
        ax.grid(alpha=0.25)
        if idx == 0:
            ax.legend(loc="upper left", fontsize=8)

    axes_flat[-1].axis("off")
    fig.suptitle("5-Year Monte Carlo NAV Projections (1,000 GBM Simulations with Uncertainty Bands)", fontsize=14, fontweight="bold")
    fig.tight_layout()
    chart_path = REPORTS_DIR / "monte_carlo_5yr.png"
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    out_df = pd.DataFrame(summary_rows)
    out_csv = PROCESSED_DIR / "monte_carlo_5yr.csv"
    out_df.to_csv(out_csv, index=False)
    print(out_df.to_string(index=False))
    print(f"\nSaved: {out_csv} and {chart_path}")


if __name__ == "__main__":
    main()
