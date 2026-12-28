"""
Bonus B4: Markowitz Efficient Frontier Portfolio Optimisation
Bluestock Fintech - Mutual Fund Analytics Capstone

Optimises portfolio weights across 5 selected mutual fund schemes using
historical daily returns (5,000 random portfolios + SLSQP Max Sharpe & Min Vol).
Exports data/processed/markowitz_optimal_weights.csv and reports/efficient_frontier.png.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

SELECTED_CODES = ["148567", "100033", "119551", "118634", "120507"]
TRADING_DAYS = 252
RF_ANNUAL = 0.065
N_PORTFOLIOS = 5000
SEED = 42


def portfolio_stats(weights: np.ndarray, mean_ret: np.ndarray, cov_mat: np.ndarray) -> tuple[float, float, float]:
    ann_ret = float(np.sum(mean_ret * weights) * TRADING_DAYS)
    ann_vol = float(np.sqrt(weights.T @ (cov_mat * TRADING_DAYS) @ weights))
    sharpe = (ann_ret - RF_ANNUAL) / ann_vol if ann_vol > 0 else 0.0
    return ann_ret, ann_vol, sharpe


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    fund_master = pd.read_csv(PROCESSED_DIR / "01_fund_master.csv", dtype={"amfi_code": str})
    ret_df = pd.read_csv(PROCESSED_DIR / "returns_computed.csv", dtype={"amfi_code": str})

    sub = ret_df[ret_df["amfi_code"].isin(SELECTED_CODES)]
    piv = sub.pivot(index="date", columns="amfi_code", values="daily_return").dropna()
    piv = piv[SELECTED_CODES]

    mean_ret = piv.mean().values
    cov_mat = piv.cov().values
    n_assets = len(SELECTED_CODES)

    # Random portfolios
    rng = np.random.default_rng(SEED)
    rand_rets, rand_vols, rand_sharpes = [], [], []
    for _ in range(N_PORTFOLIOS):
        w = rng.random(n_assets)
        w /= np.sum(w)
        r, v, s = portfolio_stats(w, mean_ret, cov_mat)
        rand_rets.append(r * 100)
        rand_vols.append(v * 100)
        rand_sharpes.append(s)

    bounds = tuple((0.0, 1.0) for _ in range(n_assets))
    constraints = ({"type": "eq", "fun": lambda w: np.sum(w) - 1.0},)
    init_w = np.full(n_assets, 1.0 / n_assets)

    max_sharpe_res = minimize(
        lambda w: -portfolio_stats(w, mean_ret, cov_mat)[2],
        init_w, method="SLSQP", bounds=bounds, constraints=constraints,
    )
    min_vol_res = minimize(
        lambda w: portfolio_stats(w, mean_ret, cov_mat)[1],
        init_w, method="SLSQP", bounds=bounds, constraints=constraints,
    )

    ms_r, ms_v, ms_s = portfolio_stats(max_sharpe_res.x, mean_ret, cov_mat)
    mv_r, mv_v, mv_s = portfolio_stats(min_vol_res.x, mean_ret, cov_mat)

    name_map = dict(zip(fund_master["amfi_code"], fund_master["scheme_name"]))
    weights_df = pd.DataFrame({
        "amfi_code": SELECTED_CODES,
        "scheme_name": [name_map.get(c, c) for c in SELECTED_CODES],
        "max_sharpe_weight_pct": np.round(max_sharpe_res.x * 100, 2),
        "min_vol_weight_pct": np.round(min_vol_res.x * 100, 2),
    })
    out_csv = PROCESSED_DIR / "markowitz_optimal_weights.csv"
    weights_df.to_csv(out_csv, index=False)

    # Plot Efficient Frontier
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    sc = ax.scatter(rand_vols, rand_rets, c=rand_sharpes, cmap="viridis", alpha=0.55, s=14)
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label("Sharpe Ratio")
    ax.scatter(ms_v * 100, ms_r * 100, color="#EF4444", marker="*", s=260, label=f"Max Sharpe ({ms_s:.2f})")
    ax.scatter(mv_v * 100, mv_r * 100, color="#F59E0B", marker="D", s=130, label=f"Min Volatility ({mv_v*100:.2f}% Vol)")
    ax.set_title("Markowitz Efficient Frontier — 5-Fund Portfolio Optimisation", fontsize=13, fontweight="bold")
    ax.set_xlabel("Annualised Volatility (%)")
    ax.set_ylabel("Annualised Expected Return (%)")
    ax.legend(loc="upper left", frameon=True)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    chart_path = REPORTS_DIR / "efficient_frontier.png"
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    print("Optimal Portfolio Weights (%):")
    print(weights_df.to_string(index=False))
    print(f"\nMax Sharpe Portfolio: Return={ms_r*100:.2f}%, Vol={ms_v*100:.2f}%, Sharpe={ms_s:.2f}")
    print(f"Min Vol Portfolio   : Return={mv_r*100:.2f}%, Vol={mv_v*100:.2f}%, Sharpe={mv_s:.2f}")
    print(f"Saved: {out_csv} and {chart_path}")


if __name__ == "__main__":
    main()
