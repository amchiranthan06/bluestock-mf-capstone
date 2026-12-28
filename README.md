# Bluestock Fintech — Mutual Fund Analytics Platform

End-to-End Data Engineering, ETL Pipeline, Quantitative Risk Analytics & Interactive Dashboard built as the **Bluestock Fintech Internship Capstone Project**.

---

## Project Overview
- **Scope:** 40 real Indian mutual fund schemes across 10 AMCs, 46,000 daily NAV rows (`2022-01-03` to `2026-05-29`), 32,778 investor transactions, 8,050 benchmark index rows, and live NAV feeds via `mfapi.in`.
- **Tech Stack:** Python (`Pandas`, `NumPy`, `SciPy`, `Matplotlib`, `Seaborn`, `Plotly`, `SQLAlchemy`, `ReportLab`, `Streamlit`), SQLite Star Schema, Jupyter Notebooks, Power BI.

---

## Repository Structure
```text
bluestock_mf_capstone/
├── data/
│   ├── raw/                  # 10 canonical raw CSVs + 6 live mfapi.in NAV CSVs
│   └── processed/            # 10 cleaned CSVs + scorecard, alpha_beta, VaR, cohorts, HHI
├── db/
│   └── bluestock_mf.db       # Local SQLite database (gitignored; built via load_sqlite.py)
├── notebooks/
│   ├── EDA_Analysis.ipynb            # 16 charts + 10 key EDA findings
│   ├── Performance_Analytics.ipynb   # CAGR, Sharpe, Sortino, Alpha/Beta, Max DD, Scorecard
│   └── Advanced_Analytics.ipynb      # VaR/CVaR, Rolling Sharpe, Cohorts, SIP Continuity, HHI
├── scripts/
│   ├── etl_pipeline.py               # Master single-command pipeline runner
│   ├── data_ingestion.py             # Raw CSV staging & AMFI code validation
│   ├── live_nav_fetch.py             # Live NAV fetcher from api.mfapi.in
│   ├── data_cleaning.py              # Cleaning, ffill holidays, enum standardisation
│   ├── load_sqlite.py                # Builds 11-table SQLite star schema & verifies counts
│   ├── run_queries.py                # Executes 10 analytical SQL queries
│   ├── compute_metrics.py            # Performance, risk & 0-100 composite scorecard
│   ├── advanced_analytics.py         # VaR/CVaR, rolling Sharpe, cohorts, continuity, HHI
│   ├── recommender.py                # Risk-based Top 3 fund recommender CLI
│   └── generate_dashboard_exports.py # 4 branded dashboard PNGs + Dashboard.pdf
├── sql/
│   ├── schema.sql                    # 11-table star schema DDL + indexes
│   └── queries.sql                   # 10 analytical SQL queries
├── dashboard/
│   ├── app.py                        # Interactive 4-page Streamlit dashboard
│   ├── bluestock_theme.json          # Bluestock Fintech Power BI theme
│   ├── POWERBI_BUILD_GUIDE.md        # Step-by-step .pbix build instructions
│   ├── Dashboard.pdf                 # 4-page dashboard PDF export
│   └── page_*.png                    # 4 dashboard page screenshots
├── reports/
│   ├── Final_Report.pdf              # Comprehensive final project report
│   ├── Presentation.pptx             # 12-slide executive presentation deck
│   └── eda_charts/                   # 16 exported EDA PNG charts
├── data_dictionary.md                # Full column & schema documentation
└── requirements.txt
```

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Full End-to-End Pipeline
Builds `data/processed/`, `db/bluestock_mf.db`, metrics, charts, and dashboard exports in one command:
```bash
python scripts/etl_pipeline.py
```

### 3. Optional: Fetch Live NAVs & Run Recommender
```bash
python scripts/live_nav_fetch.py
python scripts/recommender.py --risk Moderate --top 3
```

### 4. Launch the Interactive Dashboard (Streamlit)
```bash
streamlit run dashboard/app.py
```
To build the Power BI `.pbix` file, follow [dashboard/POWERBI_BUILD_GUIDE.md](dashboard/POWERBI_BUILD_GUIDE.md).

---

## Bonus Challenges Completed (B1–B5)
- **B1 — Scheduled Weekday 8 PM ETL:** [.github/workflows/daily_nav_etl.yml](.github/workflows/daily_nav_etl.yml) + `python scripts/schedule_etl.py --print-cron` (or `--run-now`)
- **B2 — Interactive Streamlit Web App:** `streamlit run dashboard/app.py`
- **B3 — 5-Year Monte Carlo NAV Simulation:** `python scripts/monte_carlo_sim.py` → `data/processed/monte_carlo_5yr.csv` & `reports/monte_carlo_5yr.png`
- **B4 — Markowitz Efficient Frontier (5 Funds):** `python scripts/markowitz_frontier.py` → `data/processed/markowitz_optimal_weights.csv` & `reports/efficient_frontier.png`
- **B5 — Automated Weekly HTML Email Report:** `python scripts/weekly_email_report.py` → `reports/weekly_performance_report.html` (pass `--send` with `SMTP_*` env vars to email)
