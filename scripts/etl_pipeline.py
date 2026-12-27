"""
Master ETL & Analytics Pipeline Runner
Bluestock Fintech - Mutual Fund Analytics Capstone

Runs the complete end-to-end pipeline without manual steps:
1. Data Ingestion & AMFI validation (scripts/data_ingestion.py)
2. Data Cleaning & Validation (scripts/data_cleaning.py)
3. SQLite Star Schema Build & Load (scripts/load_sqlite.py)
4. Analytical SQL Queries Verification (scripts/run_queries.py)
5. Fund Performance & Risk Metrics (scripts/compute_metrics.py)
6. Advanced Analytics: VaR/CVaR, Cohorts, SIP Continuity, Sector HHI (scripts/advanced_analytics.py)
7. Dashboard PNG & PDF Exports (scripts/generate_dashboard_exports.py)
"""

from pathlib import Path
import subprocess
import sys


BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"

STEPS = [
    ("1/7 Data Ingestion & Quality Check", "data_ingestion.py"),
    ("2/7 Data Cleaning & Standardisation", "data_cleaning.py"),
    ("3/7 SQLite Star Schema Build & Load", "load_sqlite.py"),
    ("4/7 Analytical SQL Queries", "run_queries.py"),
    ("5/7 Fund Performance & Scorecard", "compute_metrics.py"),
    ("6/7 Advanced Risk & Cohort Analytics", "advanced_analytics.py"),
    ("7/7 Dashboard PNG & PDF Exports", "generate_dashboard_exports.py"),
]


def main() -> None:
    print("=" * 72)
    print("BLUESTOCK FINTECH - MUTUAL FUND ANALYTICS MASTER PIPELINE")
    print("=" * 72)

    for label, script_name in STEPS:
        script_path = SCRIPTS_DIR / script_name
        print(f"\n>>> Running {label} ({script_name})...")
        result = subprocess.run([sys.executable, str(script_path)], cwd=str(BASE_DIR))
        if result.returncode != 0:
            raise RuntimeError(f"Pipeline failed at {script_name} (exit code {result.returncode})")

    print("\n" + "=" * 72)
    print("PIPELINE COMPLETE — All processed CSVs, SQLite DB, charts & exports ready.")
    print("=" * 72)


if __name__ == "__main__":
    main()
