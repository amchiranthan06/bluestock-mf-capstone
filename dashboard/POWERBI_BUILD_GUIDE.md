# Power BI Dashboard Build Guide (`bluestock_mf_dashboard.pbix`)

This guide walks you through assembling `dashboard/bluestock_mf_dashboard.pbix` in **Power BI Desktop** using the cleaned CSVs in `data/processed/` and the Bluestock theme (`dashboard/bluestock_theme.json`).

---

## 1. Load Data & Apply Theme
1. Open **Power BI Desktop** → **View → Themes → Browse for themes** → select `dashboard/bluestock_theme.json`.
2. **Get Data → Text/CSV** (or **ODBC** pointing to `db/bluestock_mf.db`) and load these tables from `data/processed/`:
   - `01_fund_master.csv` (`dim_fund`)
   - `02_nav_history.csv` (`fact_nav`)
   - `03_aum_by_fund_house.csv` (`fact_aum`)
   - `04_monthly_sip_inflows.csv` (`fact_sip_industry`)
   - `05_category_inflows.csv` (`fact_category_inflows`)
   - `06_industry_folio_count.csv` (`fact_folio_count`)
   - `fund_scorecard.csv` (`fact_performance`)
   - `08_investor_transactions.csv` (`fact_transactions`)
   - `10_benchmark_indices.csv` (`fact_benchmark_indices`)
3. Create a **Date Table** in Modeling → New Table:
   ```dax
   dim_date = CALENDAR(DATE(2022,1,1), DATE(2026,6,30))
   ```

## 2. Model Relationships (Star Schema)
* `dim_fund[amfi_code]` (1) → `fact_nav[amfi_code]` (*)
* `dim_fund[amfi_code]` (1) → `fact_transactions[amfi_code]` (*)
* `dim_fund[amfi_code]` (1) → `fact_performance[amfi_code]` (1)
* `dim_date[Date]` (1) → `fact_nav[date]` (*)
* `dim_date[Date]` (1) → `fact_transactions[transaction_date]` (*)
* `dim_date[Date]` (1) → `fact_aum[date]` (*)
* `dim_date[Date]` (1) → `fact_benchmark_indices[date]` (*)

## 3. Core DAX Measures
```dax
Latest Industry AUM (Lakh Cr) =
VAR MaxDt = MAX(fact_aum[date])
RETURN CALCULATE(SUM(fact_aum[aum_lakh_crore]), fact_aum[date] = MaxDt)

Latest Monthly SIP (Cr) =
VAR MaxMo = MAX(fact_sip_industry[month])
RETURN CALCULATE(SUM(fact_sip_industry[sip_inflow_crore]), fact_sip_industry[month] = MaxMo)

Latest Folios (Cr) =
VAR MaxMo = MAX(fact_folio_count[month])
RETURN CALCULATE(SUM(fact_folio_count[total_folios_crore]), fact_folio_count[month] = MaxMo)

Total Transaction Value (Cr) = SUM(fact_transactions[amount_inr]) / 10000000
Avg SIP Ticket (INR) = CALCULATE(AVERAGE(fact_transactions[amount_inr]), fact_transactions[transaction_type] = "SIP")
```

## 4. Build the 4 Report Pages + Drill-Through
1. **Page 1 — Industry Overview:**
   - KPI Cards: Total Industry AUM (**₹81L Cr**), Dec 2025 SIP Inflow (**₹31,002 Cr**), Total Folios (**26.12 Cr**), Active Schemes (**1,908**).
   - Line Chart: Total AMC AUM Trend (`2022–2025`).
   - Clustered Bar Chart: Latest AUM by Fund House (Top 10 AMCs).
2. **Page 2 — Fund Performance:**
   - Slicers: `fund_house`, `sub_category`, `plan`.
   - Scatter Chart: X = `cagr_3yr_pct`, Y = `ann_volatility_pct`, Size = `aum_crore`, Legend = `sub_category`.
   - Table: Sortable Fund Scorecard (`scheme_name`, `cagr_3yr_pct`, `sharpe_ratio`, `alpha_pct`, `max_drawdown_pct`, `composite_score`).
   - Line Chart (or Drill-Through Target Page): `fact_nav[nav]` vs `NIFTY100` over `dim_date[Date]`.
   - Configure **Drill-Through**: Add `dim_fund[scheme_name]` to the Drill-through well on the NAV Detail view.
3. **Page 3 — Investor Analytics:**
   - Slicers: `state`, `age_group`, `city_tier`.
   - Bar Chart: `amount_inr` by `state`.
   - Donut Chart: `amount_inr` by `transaction_type` (`SIP` / `Lumpsum` / `Redemption`).
   - Bar Chart: `age_group` vs `Avg SIP Ticket (INR)`.
   - Line Chart: Monthly Transaction Volume (`Total Transaction Value (Cr)`).
4. **Page 4 — SIP & Market Trends:**
   - Line and Stacked Column Chart: `sip_inflow_crore` (Column) + `NIFTY50` close (Line) (`2022–2025`).
   - Matrix (Conditional Formatting): `category` (Rows) × `month` (Columns), Values = `net_inflow_crore`.
   - Bar Chart: Top 5 Categories by Net Inflow (FY25).

## 5. Export Deliverables
1. **Save:** `File → Save As` → `dashboard/bluestock_mf_dashboard.pbix`
2. **Export PDF:** `File → Export → Export to PDF` → `dashboard/Dashboard.pdf`
3. *(Pre-generated high-res PNGs and `Dashboard.pdf` are already exported in `dashboard/` via `scripts/generate_dashboard_exports.py`.)*
