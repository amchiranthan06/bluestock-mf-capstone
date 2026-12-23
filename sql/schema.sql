-- ============================================================================
-- Bluestock Fintech - Mutual Fund Analytics Capstone
-- SQLite Star Schema DDL (sql/schema.sql)
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS fact_performance;
DROP TABLE IF EXISTS fact_portfolio;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS fact_sip_industry;
DROP TABLE IF EXISTS fact_category_inflows;
DROP TABLE IF EXISTS fact_folio_count;
DROP TABLE IF EXISTS fact_benchmark_indices;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_fund;

-- 1. Dimension: Fund Master
CREATE TABLE dim_fund (
    amfi_code           TEXT PRIMARY KEY,
    fund_house          TEXT NOT NULL,
    scheme_name         TEXT NOT NULL,
    category            TEXT NOT NULL,
    sub_category        TEXT NOT NULL,
    plan                TEXT NOT NULL,
    launch_date         DATE,
    benchmark           TEXT,
    expense_ratio_pct   REAL,
    exit_load_pct       REAL,
    min_sip_amount      INTEGER,
    min_lumpsum_amount  INTEGER,
    fund_manager        TEXT,
    risk_category       TEXT,
    sebi_category_code  TEXT
);

-- 2. Dimension: Calendar Date
CREATE TABLE dim_date (
    date_id     INTEGER PRIMARY KEY,   -- YYYYMMDD
    date        DATE NOT NULL UNIQUE,  -- YYYY-MM-DD
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    year_month  TEXT NOT NULL,         -- YYYY-MM
    quarter     INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,      -- 0=Mon .. 6=Sun
    is_weekday  INTEGER NOT NULL       -- 1=Weekday, 0=Weekend
);

-- 3. Fact: Daily NAV History
CREATE TABLE fact_nav (
    nav_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code        TEXT NOT NULL,
    date             DATE NOT NULL,
    nav              REAL NOT NULL CHECK (nav > 0),
    daily_return_pct REAL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (date) REFERENCES dim_date(date),
    UNIQUE (amfi_code, date)
);

-- 4. Fact: Investor Transactions
CREATE TABLE fact_transactions (
    tx_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id        TEXT NOT NULL,
    transaction_date   DATE NOT NULL,
    amfi_code          TEXT NOT NULL,
    transaction_type   TEXT NOT NULL CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption')),
    amount_inr         INTEGER NOT NULL CHECK (amount_inr > 0),
    state              TEXT,
    city               TEXT,
    city_tier          TEXT CHECK (city_tier IN ('T30', 'B30')),
    age_group          TEXT,
    gender             TEXT,
    annual_income_lakh REAL,
    payment_mode       TEXT,
    kyc_status         TEXT CHECK (kyc_status IN ('Verified', 'Pending')),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (transaction_date) REFERENCES dim_date(date)
);

-- 5. Fact: Scheme Performance & Risk Metrics
CREATE TABLE fact_performance (
    amfi_code          TEXT PRIMARY KEY,
    scheme_name        TEXT NOT NULL,
    fund_house         TEXT NOT NULL,
    category           TEXT NOT NULL,
    plan               TEXT NOT NULL,
    return_1yr_pct     REAL,
    return_3yr_pct     REAL,
    return_5yr_pct     REAL,
    benchmark_3yr_pct  REAL,
    alpha              REAL,
    beta               REAL,
    sharpe_ratio       REAL,
    sortino_ratio      REAL,
    std_dev_ann_pct    REAL,
    max_drawdown_pct   REAL,
    aum_crore          REAL,
    expense_ratio_pct  REAL,
    morningstar_rating INTEGER,
    risk_grade         TEXT,
    is_negative_sharpe INTEGER DEFAULT 0,
    is_expense_outlier INTEGER DEFAULT 0,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- 6. Fact: Quarterly AUM by Fund House
CREATE TABLE fact_aum (
    aum_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date            DATE NOT NULL,
    fund_house      TEXT NOT NULL,
    aum_lakh_crore  REAL NOT NULL,
    aum_crore       INTEGER NOT NULL,
    num_schemes     INTEGER NOT NULL,
    FOREIGN KEY (date) REFERENCES dim_date(date),
    UNIQUE (date, fund_house)
);

-- 7. Fact: Equity Portfolio Holdings
CREATE TABLE fact_portfolio (
    holding_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code         TEXT NOT NULL,
    stock_symbol      TEXT NOT NULL,
    stock_name        TEXT NOT NULL,
    sector            TEXT NOT NULL,
    weight_pct        REAL NOT NULL,
    market_value_cr   REAL,
    current_price_inr REAL,
    portfolio_date    DATE NOT NULL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- 8. Fact: Industry Monthly SIP Inflows
CREATE TABLE fact_sip_industry (
    month                     TEXT PRIMARY KEY,
    sip_inflow_crore          INTEGER NOT NULL,
    active_sip_accounts_crore REAL NOT NULL,
    new_sip_accounts_lakh     REAL NOT NULL,
    sip_aum_lakh_crore        REAL NOT NULL,
    yoy_growth_pct            REAL
);

-- 9. Fact: Category-wise Net Inflows
CREATE TABLE fact_category_inflows (
    inflow_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    month            TEXT NOT NULL,
    category         TEXT NOT NULL,
    net_inflow_crore REAL NOT NULL,
    UNIQUE (month, category)
);

-- 10. Fact: Industry Folio Count Milestones
CREATE TABLE fact_folio_count (
    month               TEXT PRIMARY KEY,
    total_folios_crore  REAL NOT NULL,
    equity_folios_crore REAL NOT NULL,
    debt_folios_crore   REAL NOT NULL,
    hybrid_folios_crore REAL NOT NULL,
    others_folios_crore REAL NOT NULL
);

-- 11. Fact: Benchmark Index Daily Closes
CREATE TABLE fact_benchmark_indices (
    bench_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    date        DATE NOT NULL,
    index_name  TEXT NOT NULL,
    close_value REAL NOT NULL,
    FOREIGN KEY (date) REFERENCES dim_date(date),
    UNIQUE (date, index_name)
);

-- Indexes for fast analytical queries
CREATE INDEX idx_fact_nav_code_date ON fact_nav(amfi_code, date);
CREATE INDEX idx_fact_tx_code_date ON fact_transactions(amfi_code, transaction_date);
CREATE INDEX idx_fact_tx_state ON fact_transactions(state);
CREATE INDEX idx_fact_aum_house_date ON fact_aum(fund_house, date);
CREATE INDEX idx_fact_bench_name_date ON fact_benchmark_indices(index_name, date);
