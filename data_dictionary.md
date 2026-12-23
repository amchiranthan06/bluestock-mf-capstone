# Data Dictionary — Bluestock Fintech Mutual Fund Analytics Capstone

This document describes all tables, columns, data types, business definitions, and data sources in `db/bluestock_mf.db` and `data/processed/`.

---

## 1. `dim_fund` (`01_fund_master.csv`) — 40 rows
Master dimension table of 40 real Indian mutual fund schemes across 10 AMCs.

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `amfi_code` | TEXT | PK | Unique 6-digit AMFI scheme code | AMFI / mfapi.in |
| `fund_house` | TEXT | | Asset Management Company (AMC) name | AMFI India |
| `scheme_name` | TEXT | | Full official AMFI scheme name | AMFI India |
| `category` | TEXT | | Broad asset class (`Equity`, `Debt`) | AMFI / SEBI |
| `sub_category` | TEXT | | SEBI sub-category (`Large Cap`, `Mid Cap`, `Small Cap`, `ELSS`, `Liquid`, etc.) | SEBI Categorisation |
| `plan` | TEXT | | Plan type (`Direct` or `Regular`) | AMFI India |
| `launch_date` | DATE | | Scheme inception date (`YYYY-MM-DD`) | AMFI India |
| `benchmark` | TEXT | | Official benchmark index (e.g., `NIFTY 100 TRI`) | AMFI India |
| `expense_ratio_pct` | REAL | | Total Expense Ratio (TER) in % | AMFI / mfdata.in |
| `exit_load_pct` | REAL | | Exit load % (`0` for Liquid/Index funds) | AMFI India |
| `min_sip_amount` | INTEGER | | Minimum SIP installment in INR | AMC SID |
| `min_lumpsum_amount` | INTEGER | | Minimum lumpsum investment in INR | AMC SID |
| `fund_manager` | TEXT | | Primary fund manager name | AMC Factsheet |
| `risk_category` | TEXT | | SEBI Riskometer grade (`Low` to `Very High`) | SEBI Riskometer |
| `sebi_category_code` | TEXT | | Internal SEBI category code (`EC01`, `EC03`, `DC01`, etc.) | Internal |

---

## 2. `dim_date` — Calendar Dimension
Date dimension covering all business and transaction dates (`2022-01-03` to `2026-05-29`).

| Column | Type | Key | Description |
|---|---|---|---|
| `date_id` | INTEGER | PK | Surrogate integer key (`YYYYMMDD`) |
| `date` | DATE | UNIQUE | Calendar date (`YYYY-MM-DD`) |
| `year` | INTEGER | | Calendar year |
| `month` | INTEGER | | Month number (`1`–`12`) |
| `year_month` | TEXT | | Year-month string (`YYYY-MM`) |
| `quarter` | INTEGER | | Calendar quarter (`1`–`4`) |
| `day_of_week` | INTEGER | | Day of week (`0`=Monday … `6`=Sunday) |
| `is_weekday` | INTEGER | | `1` if weekday, `0` if weekend |

---

## 3. `fact_nav` (`02_nav_history.csv`) — 46,000 rows
Daily Net Asset Value (NAV) history for all 40 schemes across 1,150 business days (`2022-01-03` to `2026-05-29`).

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `nav_id` | INTEGER | PK | Auto-increment surrogate key | Generated |
| `amfi_code` | TEXT | FK | References `dim_fund(amfi_code)` | AMFI / mfapi.in |
| `date` | DATE | FK | Business date (`YYYY-MM-DD`), references `dim_date(date)` | AMFI / mfapi.in |
| `nav` | REAL | | Daily NAV in INR (`> 0`, forward-filled on holidays) | AMFI / mfapi.in |
| `daily_return_pct` | REAL | | Daily percentage return `((NAV_t / NAV_{t-1}) - 1) * 100` | Computed |

---

## 4. `fact_aum` (`03_aum_by_fund_house.csv`) — 90 rows
Quarterly Assets Under Management (AUM) for the top 10 fund houses (`2022`–`2025`).

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `aum_id` | INTEGER | PK | Auto-increment surrogate key | Generated |
| `date` | DATE | FK | Quarter-end date (`YYYY-MM-DD`), references `dim_date(date)` | AMFI Quarterly |
| `fund_house` | TEXT | | AMC name | AMFI Quarterly |
| `aum_lakh_crore` | REAL | | Average AUM in Rs. lakh crore | AMFI Quarterly |
| `aum_crore` | INTEGER | | Average AUM in Rs. crore | AMFI Quarterly |
| `num_schemes` | INTEGER | | Number of schemes managed by the AMC | AMFI Quarterly |

---

## 5. `fact_sip_industry` (`04_monthly_sip_inflows.csv`) — 48 rows
Monthly industry-wide SIP inflows and account milestones (`2022-01` to `2025-12`).

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `month` | TEXT | PK | Year-month (`YYYY-MM`) | AMFI Monthly Note |
| `sip_inflow_crore` | INTEGER | | Total monthly SIP inflows in Rs. crore | AMFI Monthly Note |
| `active_sip_accounts_crore` | REAL | | Active contributing SIP accounts (in crore) | AMFI Monthly Note |
| `new_sip_accounts_lakh` | REAL | | New SIP registrations in the month (in lakh) | AMFI Monthly Note |
| `sip_aum_lakh_crore` | REAL | | Total SIP AUM in Rs. lakh crore | AMFI Monthly Note |
| `yoy_growth_pct` | REAL | | Year-over-year % growth in `sip_inflow_crore` | Computed / AMFI |

---

## 6. `fact_category_inflows` (`05_category_inflows.csv`) — 144 rows
Monthly net inflows by mutual fund category for FY 2024-25.

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `inflow_id` | INTEGER | PK | Auto-increment surrogate key | Generated |
| `month` | TEXT | | Year-month (`YYYY-MM`) | AMFI Monthly Note |
| `category` | TEXT | | Fund category (`Large Cap`, `Mid Cap`, `Small Cap`, `ELSS`, `Liquid`, etc.) | AMFI Monthly Note |
| `net_inflow_crore` | REAL | | Net inflow (Inflow minus Redemption) in Rs. crore | AMFI Monthly Note |

---

## 7. `fact_folio_count` (`06_industry_folio_count.csv`) — 21 rows
Industry-wide mutual fund folio milestones (in crore) by asset category.

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `month` | TEXT | PK | Year-month (`YYYY-MM`) | AMFI |
| `total_folios_crore` | REAL | | Total investor folios in crore | AMFI |
| `equity_folios_crore` | REAL | | Equity scheme folios in crore | AMFI |
| `debt_folios_crore` | REAL | | Debt scheme folios in crore | AMFI |
| `hybrid_folios_crore` | REAL | | Hybrid scheme folios in crore | AMFI |
| `others_folios_crore` | REAL | | Other scheme folios (Index/ETF/FoF) in crore | AMFI |

---

## 8. `fact_performance` (`07_scheme_performance.csv`) — 40 rows
Scheme-level performance, risk-adjusted metrics, and anomaly flags.

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `amfi_code` | TEXT | PK, FK | References `dim_fund(amfi_code)` | Computed / AMFI |
| `scheme_name` | TEXT | | Official scheme name | AMFI |
| `fund_house` | TEXT | | AMC name | AMFI |
| `category` | TEXT | | Sub-category | AMFI |
| `plan` | TEXT | | `Direct` or `Regular` | AMFI |
| `return_1yr_pct` | REAL | | 1-year absolute return (%) | Computed |
| `return_3yr_pct` | REAL | | 3-year CAGR (%) | Computed |
| `return_5yr_pct` | REAL | | 5-year CAGR (%) | Computed |
| `benchmark_3yr_pct` | REAL | | Benchmark 3-year CAGR (%) | NSE / BSE |
| `alpha` | REAL | | Excess return over benchmark (%) | Computed |
| `beta` | REAL | | Market sensitivity vs benchmark | Computed |
| `sharpe_ratio` | REAL | | Risk-adjusted return `(Rp - Rf) / StdDev` | Computed |
| `sortino_ratio` | REAL | | Downside-risk-adjusted return | Computed |
| `std_dev_ann_pct` | REAL | | Annualised standard deviation (%) | Computed |
| `max_drawdown_pct` | REAL | | Maximum peak-to-trough decline (%) | Computed |
| `aum_crore` | REAL | | Scheme AUM in Rs. crore | AMFI |
| `expense_ratio_pct` | REAL | | Annual expense ratio (%) | AMFI |
| `morningstar_rating` | INTEGER | | 1–5 star rating | Simulated |
| `risk_grade` | TEXT | | SEBI risk grade | SEBI |
| `is_negative_sharpe` | INTEGER | | `1` if `sharpe_ratio < 0`, else `0` | Cleaning Flag |
| `is_expense_outlier` | INTEGER | | `1` if `expense_ratio_pct` outside `0.1%`–`2.5%`, else `0` | Cleaning Flag |

---

## 9. `fact_transactions` (`08_investor_transactions.csv`) — 32,778 rows
Investor-level SIP, Lumpsum, and Redemption transactions with demographics.

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `tx_id` | INTEGER | PK | Auto-increment surrogate key | Generated |
| `investor_id` | TEXT | | Unique investor ID (`INV000001`–`INV005000`) | Synthetic (AMFI-calibrated) |
| `transaction_date` | DATE | FK | Transaction date (`YYYY-MM-DD`), references `dim_date(date)` | Synthetic |
| `amfi_code` | TEXT | FK | References `dim_fund(amfi_code)` | AMFI |
| `transaction_type` | TEXT | | Standardised enum: `SIP`, `Lumpsum`, `Redemption` | Synthetic |
| `amount_inr` | INTEGER | | Transaction value in INR (`> 0`) | Synthetic |
| `state` | TEXT | | Investor state (12 Indian states) | Synthetic |
| `city` | TEXT | | Investor city | Synthetic |
| `city_tier` | TEXT | | AMFI city tier (`T30` or `B30`) | AMFI Classification |
| `age_group` | TEXT | | Age bracket (`18-25`, `26-35`, `36-45`, `46-55`, `56+`) | Synthetic |
| `gender` | TEXT | | `Male` or `Female` | Synthetic |
| `annual_income_lakh` | REAL | | Annual income in Rs. lakh | Synthetic |
| `payment_mode` | TEXT | | `UPI`, `Net Banking`, `Mandate`, `Cheque` | Synthetic |
| `kyc_status` | TEXT | | KYC enum: `Verified` or `Pending` | Synthetic |

---

## 10. `fact_portfolio` (`09_portfolio_holdings.csv`) — 322 rows
Top equity stock holdings for equity mutual fund schemes as of `2025-12-31`.

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `holding_id` | INTEGER | PK | Auto-increment surrogate key | Generated |
| `amfi_code` | TEXT | FK | References `dim_fund(amfi_code)` | AMC Factsheet |
| `stock_symbol` | TEXT | | NSE/BSE ticker symbol | NSE / BSE |
| `stock_name` | TEXT | | Company name | NSE / BSE |
| `sector` | TEXT | | Industry sector | NSE / AMFI |
| `weight_pct` | REAL | | Portfolio weight (%) | AMC Factsheet |
| `market_value_cr` | REAL | | Holding market value in Rs. crore | AMC Factsheet |
| `current_price_inr` | REAL | | Stock price in INR | NSE / BSE |
| `portfolio_date` | DATE | | Portfolio disclosure date (`YYYY-MM-DD`) | AMC Factsheet |

---

## 11. `fact_benchmark_indices` (`10_benchmark_indices.csv`) — 8,050 rows
Daily closing values for benchmark indices (`NIFTY50`, `NIFTY100`, etc.).

| Column | Type | Key | Description | Source |
|---|---|---|---|---|
| `bench_id` | INTEGER | PK | Auto-increment surrogate key | Generated |
| `date` | DATE | FK | Trading date (`YYYY-MM-DD`), references `dim_date(date)` | NSE / BSE / CRISIL |
| `index_name` | TEXT | | Benchmark index identifier | NSE / BSE / CRISIL |
| `close_value` | REAL | | Daily closing index level | NSE / BSE / CRISIL |
