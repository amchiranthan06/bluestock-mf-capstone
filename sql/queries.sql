-- ============================================================================
-- Bluestock Fintech - Mutual Fund Analytics Capstone
-- 10 Analytical SQL Queries (sql/queries.sql)
-- ============================================================================

-- Q1: Top 5 funds by AUM (scheme-level AUM in Rs. crore)
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.sub_category,
    f.plan,
    p.aum_crore,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- Q2: Average NAV per month across all schemes (with year-month ordering)
SELECT
    d.year_month,
    COUNT(DISTINCT n.amfi_code) AS active_schemes,
    ROUND(AVG(n.nav), 2) AS avg_nav,
    ROUND(AVG(n.daily_return_pct), 4) AS avg_daily_return_pct
FROM fact_nav n
JOIN dim_date d ON n.date = d.date
GROUP BY d.year_month
ORDER BY d.year_month;

-- Q3: Monthly SIP inflow and YoY growth %
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM fact_sip_industry
ORDER BY month;

-- Q4: Investor transactions summary by state
SELECT
    state,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- Q5: Funds with expense ratio < 1% (ordered by 3-year return descending)
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    f.plan,
    f.expense_ratio_pct,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC, p.return_3yr_pct DESC;

-- Q6: Top 5 schemes by Sharpe ratio and positive Alpha
SELECT
    f.amfi_code,
    f.scheme_name,
    f.sub_category,
    p.return_3yr_pct,
    p.benchmark_3yr_pct,
    p.alpha,
    p.beta,
    p.sharpe_ratio,
    p.sortino_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE p.alpha > 0
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

-- Q7: T30 vs B30 city tier transaction breakdown
SELECT
    city_tier,
    transaction_type,
    COUNT(*) AS tx_count,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS avg_tx_amount_inr
FROM fact_transactions
GROUP BY city_tier, transaction_type
ORDER BY city_tier, total_amount_inr DESC;

-- Q8: Latest quarterly AUM by fund house (top 10 AMCs)
SELECT
    fund_house,
    date AS quarter_end_date,
    aum_lakh_crore,
    aum_crore,
    num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC;

-- Q9: Top sectors by total portfolio market value across equity funds
SELECT
    sector,
    COUNT(DISTINCT amfi_code) AS schemes_holding,
    COUNT(DISTINCT stock_symbol) AS unique_stocks,
    ROUND(AVG(weight_pct), 2) AS avg_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM fact_portfolio
GROUP BY sector
ORDER BY total_market_value_cr DESC;

-- Q10: Category-wise total net inflows (Rs. crore)
SELECT
    category,
    COUNT(*) AS months_reported,
    ROUND(SUM(net_inflow_crore), 2) AS total_net_inflow_crore,
    ROUND(AVG(net_inflow_crore), 2) AS avg_monthly_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY total_net_inflow_crore DESC;
