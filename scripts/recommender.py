"""
Day 6: Simple Mutual Fund Recommender
Bluestock Fintech - Mutual Fund Analytics Capstone

Recommends Top N mutual fund schemes by Sharpe ratio matching an investor's
risk appetite (Low / Moderate / High) using data/processed/fund_scorecard.csv.
"""

from pathlib import Path
import argparse
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
SCORECARD_PATH = BASE_DIR / "data" / "processed" / "fund_scorecard.csv"

RISK_APPETITE_MAP = {
    "low": ["Low"],
    "moderate": ["Moderate", "Moderately High"],
    "moderately high": ["Moderately High", "Moderate"],
    "high": ["High", "Very High"],
    "very high": ["Very High", "High"],
}


def recommend_funds(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """Return top_n funds by Sharpe ratio within matching risk_category."""
    key = risk_appetite.strip().lower()
    if key not in RISK_APPETITE_MAP:
        raise ValueError(
            f"Invalid risk_appetite '{risk_appetite}'. Choose from: Low, Moderate, High."
        )

    df = pd.read_csv(SCORECARD_PATH, dtype={"amfi_code": str})
    allowed_grades = RISK_APPETITE_MAP[key]
    filtered = df[df["risk_category"].isin(allowed_grades)].copy()
    filtered = filtered.sort_values("sharpe_ratio", ascending=False).head(top_n)

    cols = [
        "amfi_code", "scheme_name", "fund_house", "sub_category", "plan",
        "risk_category", "sharpe_ratio", "cagr_3yr_pct", "alpha_pct",
        "expense_ratio_pct", "max_drawdown_pct", "composite_score",
    ]
    return filtered[cols].reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recommend mutual funds by risk appetite.")
    parser.add_argument(
        "--risk",
        type=str,
        default=None,
        help="Risk appetite: Low, Moderate, or High (if omitted, prints all three).",
    )
    parser.add_argument("--top", type=int, default=3, help="Number of funds to recommend.")
    args = parser.parse_args()

    profiles = [args.risk] if args.risk else ["Low", "Moderate", "High"]
    for profile in profiles:
        recs = recommend_funds(profile, top_n=args.top)
        print(f"\n{'=' * 90}")
        print(f"TOP {args.top} RECOMMENDED FUNDS — RISK APPETITE: {profile.upper()}")
        print(f"{'=' * 90}")
        print(recs.to_string(index=False))


if __name__ == "__main__":
    main()
