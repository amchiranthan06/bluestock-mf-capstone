"""
Day 7: Final Report PDF Generator (ReportLab)
Bluestock Fintech - Mutual Fund Analytics Capstone

Generates a multi-page professional PDF report at reports/Final_Report.pdf
embedding actual metrics, tables, EDA charts, performance charts, and
dashboard screenshots.
"""

from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"

NAVY = colors.HexColor("#0A2540")
GOLD = colors.HexColor("#F59E0B")
BLUE = colors.HexColor("#0D6EFD")
LIGHT_BG = colors.HexColor("#F1F5F9")


def add_page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(0.65 * inch, 0.45 * inch, "Bluestock Fintech  |  Mutual Fund Analytics Capstone Project")
    canvas.drawRightString(A4[0] - 0.65 * inch, 0.45 * inch, f"Page {doc.page}")
    canvas.restoreState()


def make_table(data: list[list], col_widths=None) -> Table:
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tbl


def img_flowable(path: Path, width_in: float = 6.6, height_in: float = 3.5) -> Image:
    return Image(str(path), width=width_in * inch, height=height_in * inch, kind="proportional")


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_pdf = REPORTS_DIR / "Final_Report.pdf"

    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv")
    var_df = pd.read_csv(PROCESSED_DIR / "var_cvar_report.csv")
    cohort_df = pd.read_csv(PROCESSED_DIR / "cohort_analysis.csv")
    hhi_df = pd.read_csv(PROCESSED_DIR / "sector_hhi.csv")

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CoverTitle", parent=styles["Title"], fontSize=26, leading=32, textColor=NAVY, spaceAfter=12)
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=16, leading=20, textColor=NAVY, spaceBefore=10, spaceAfter=8)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12.5, leading=16, textColor=BLUE, spaceBefore=8, spaceAfter=5)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10, leading=14.5, spaceAfter=7)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=14, bulletIndent=4)

    doc = SimpleDocTemplate(
        str(out_pdf), pagesize=A4,
        leftMargin=0.65 * inch, rightMargin=0.65 * inch,
        topMargin=0.7 * inch, bottomMargin=0.7 * inch,
    )

    story = []

    # --- COVER PAGE ---
    story.append(Spacer(1, 0.9 * inch))
    story.append(Paragraph("BLUESTOCK FINTECH PVT. LTD.", ParagraphStyle("Brand", fontSize=13, textColor=GOLD, fontName="Helvetica-Bold")))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Mutual Fund Analytics Platform", title_style))
    story.append(Paragraph("End-to-End Data Engineering, Quantitative Risk Analytics & Interactive Dashboard", ParagraphStyle("Sub", fontSize=13, textColor=colors.HexColor("#475569"), leading=18)))
    story.append(Spacer(1, 0.4 * inch))
    meta_rows = [
        ["Project Type", "Individual Internship Capstone Project"],
        ["Prepared By", "A M Chiranthan (Data Analyst Intern)"],
        ["Data Coverage", "40 Schemes | 10 Datasets | 87K+ Rows | Jan 2022 – May 2026"],
        ["Data Sources", "AMFI India, mfapi.in REST API, NSE/BSE Public Indices"],
        ["Tech Stack", "Python (Pandas, NumPy, SciPy), SQLite Star Schema, Plotly, Seaborn, Streamlit / Power BI"],
        ["Repository", "github.com/amchiranthan06/bluestock-mf-capstone"],
    ]
    story.append(make_table([["Attribute", "Details"]] + meta_rows, col_widths=[1.8 * inch, 5.1 * inch]))
    story.append(PageBreak())

    # --- 1. EXECUTIVE SUMMARY ---
    story.append(Paragraph("1. Executive Summary", h1))
    story.append(Paragraph(
        "The Indian mutual fund industry reached Rs. 81 lakh crore in AUM and 26.12 crore investor folios by December 2025, "
        "with monthly SIP inflows hitting an all-time high of Rs. 31,002 crore. Despite rapid retail adoption, investors "
        "and advisors face fragmented AMFI/NSE disclosures and lack unified risk-adjusted comparison tools.", body
    ))
    story.append(Paragraph(
        "This capstone delivers a full-stack Mutual Fund Analytics Platform that ingests 10 public datasets plus live NAV feeds "
        "from mfapi.in, cleans and consolidates 87,000+ rows into an 11-table SQLite star schema, computes institutional-grade "
        "performance and tail-risk metrics (CAGR, Sharpe, Sortino, OLS Alpha/Beta, Max Drawdown, 95% VaR/CVaR, Sector HHI), "
        "and surfaces insights through a 16-chart EDA suite and 4-page interactive dashboard.", body
    ))
    story.append(Paragraph("Key Quantitative Highlights:", h2))
    for item in [
        "Top Composite Scheme: Mirae Asset Large Cap Fund (Regular - Growth) scored 84.75/100 (31.50% 3-yr CAGR, 1.45 Sharpe).",
        "AMC Leadership: SBI Mutual Fund leads the industry at Rs. 12.50 lakh crore AUM (Dec 2025), ahead of ICICI Pru (Rs. 10.74L Cr).",
        "Tail Risk Profile: Small Cap schemes carry the steepest daily 95% VaR (-2.54% to -2.69%), while Liquid funds remain near zero.",
        "Investor Retention Opportunity: 97.8% (1,332 of 1,362) of repeat SIP investors show average installment gaps > 35 days.",
    ]:
        story.append(Paragraph(f"• {item}", bullet))
    story.append(PageBreak())

    # --- 2. DATA SOURCES & ETL ARCHITECTURE ---
    story.append(Paragraph("2. Data Sources, ETL Pipeline & Star Schema", h1))
    story.append(Paragraph(
        "The ETL pipeline (scripts/etl_pipeline.py) executes end-to-end without manual intervention: staging 10 canonical CSVs, "
        "fetching live NAVs from api.mfapi.in, validating 100% AMFI code referential integrity across 40 schemes, forward-filling "
        "holiday gaps across 1,150 business days, and loading an 11-table SQLite star schema (db/bluestock_mf.db).", body
    ))
    schema_rows = [
        ["Table", "Type", "Rows", "Key Columns"],
        ["dim_fund", "Dimension", "40", "amfi_code (PK), fund_house, category, expense_ratio_pct"],
        ["dim_date", "Dimension", "1,297", "date_id (PK), date, year, year_month, quarter, is_weekday"],
        ["fact_nav", "Fact", "46,000", "amfi_code (FK), date (FK), nav, daily_return_pct"],
        ["fact_transactions", "Fact", "32,778", "tx_id (PK), investor_id, amfi_code, transaction_type, amount_inr"],
        ["fact_performance", "Fact", "40", "amfi_code (PK/FK), return_3yr_pct, sharpe_ratio, alpha, max_drawdown_pct"],
        ["fact_aum", "Fact", "90", "date (FK), fund_house, aum_lakh_crore, aum_crore, num_schemes"],
        ["fact_sip_industry", "Fact", "48", "month (PK), sip_inflow_crore, active_sip_accounts_crore"],
        ["fact_portfolio", "Fact", "322", "amfi_code (FK), stock_symbol, sector, weight_pct"],
        ["fact_benchmark_indices", "Fact", "8,050", "date (FK), index_name, close_value"],
    ]
    story.append(make_table(schema_rows, col_widths=[1.6 * inch, 0.9 * inch, 0.7 * inch, 3.7 * inch]))
    story.append(PageBreak())

    # --- 3. EXPLORATORY DATA ANALYSIS (EDA) ---
    story.append(Paragraph("3. Exploratory Data Analysis (16-Chart Suite)", h1))
    story.append(Paragraph("3.1 Industry AUM Growth & Monthly SIP Inflows", h2))
    story.append(img_flowable(EDA_DIR / "02_aum_growth_by_amc.png", 6.6, 3.2))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(EDA_DIR / "03_sip_inflow_trend.png", 6.6, 2.8))
    story.append(PageBreak())

    story.append(Paragraph("3.2 Category Net Inflows & Folio Growth", h2))
    story.append(img_flowable(EDA_DIR / "04_category_inflow_heatmap.png", 6.6, 3.3))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(EDA_DIR / "10_folio_count_growth.png", 6.6, 2.9))
    story.append(PageBreak())

    story.append(Paragraph("3.3 Investor Demographics, Geography & Sector Allocation", h2))
    story.append(img_flowable(EDA_DIR / "08_sip_amount_by_state.png", 6.5, 3.4))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(EDA_DIR / "12_sector_allocation_donut.png", 5.2, 3.6))
    story.append(PageBreak())

    story.append(Paragraph("3.4 Return Correlation & NAV Market Cycles", h2))
    story.append(img_flowable(EDA_DIR / "01_nav_trend_lines.png", 6.6, 3.0))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(EDA_DIR / "11_nav_return_correlation.png", 6.2, 3.8))
    story.append(PageBreak())

    # --- 4. FUND PERFORMANCE ANALYTICS ---
    story.append(Paragraph("4. Fund Performance & Composite Scorecard", h1))
    story.append(Paragraph(
        "Each scheme was evaluated across 1-yr/3-yr/full-period CAGRs (252 trading days/yr), Sharpe & Sortino ratios (Rf = 6.5%), "
        "OLS Alpha & Beta against NIFTY 100, and Maximum Drawdown. The composite 0–100 score weights 3-yr return (30%), Sharpe (25%), "
        "Alpha (20%), inverse Expense Ratio (15%), and inverse Max Drawdown (10%).", body
    ))
    sc_header = [["Rank", "Scheme Name", "Category", "3Y CAGR%", "Sharpe", "Alpha%", "Max DD%", "Score"]]
    sc_rows = [
        [
            int(r["scorecard_rank"]), r["scheme_name"][:34], r["sub_category"],
            f"{r['cagr_3yr_pct']:.2f}", f"{r['sharpe_ratio']:.2f}", f"{r['alpha_pct']:.2f}",
            f"{r['max_drawdown_pct']:.2f}", f"{r['composite_score']:.2f}"
        ]
        for _, r in scorecard.head(10).iterrows()
    ]
    story.append(make_table(sc_header + sc_rows, col_widths=[0.45*inch, 2.35*inch, 0.9*inch, 0.65*inch, 0.55*inch, 0.65*inch, 0.65*inch, 0.6*inch]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(img_flowable(REPORTS_DIR / "benchmark_chart.png", 6.6, 3.4))
    story.append(PageBreak())

    # --- 5. ADVANCED RISK & COHORT ANALYTICS ---
    story.append(Paragraph("5. Advanced Risk, Cohort & Concentration Analytics", h1))
    story.append(Paragraph("5.1 Historical VaR (95%) & Rolling 90-Day Sharpe", h2))
    var_header = [["Scheme Name", "Sub-Category", "95% Daily VaR %", "95% Daily CVaR %", "Worst Day %"]]
    var_rows = [
        [r["scheme_name"][:36], r["sub_category"], f"{r['var_95_daily_pct']:.2f}", f"{r['cvar_95_daily_pct']:.2f}", f"{r['worst_day_pct']:.2f}"]
        for _, r in var_df.head(6).iterrows()
    ]
    story.append(make_table(var_header + var_rows, col_widths=[2.6*inch, 1.1*inch, 1.05*inch, 1.1*inch, 0.95*inch]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(REPORTS_DIR / "rolling_sharpe_chart.png", 6.6, 3.2))
    story.append(PageBreak())

    story.append(Paragraph("5.2 Investor Cohorts, SIP Continuity & Sector HHI Concentration", h2))
    coh_header = [["Cohort", "Investors", "Transactions", "Avg SIP (INR)", "Total Invested (Cr)", "Top Fund Preference"]]
    coh_rows = [
        [int(r["cohort_year"]), int(r["unique_investors"]), int(r["total_transactions"]), f"{r['avg_sip_amount_inr']:,.0f}", f"{r['total_invested_crore']:.2f}", r["top_fund_preference"][:30]]
        for _, r in cohort_df.iterrows()
    ]
    story.append(make_table(coh_header + coh_rows, col_widths=[0.6*inch, 0.8*inch, 0.9*inch, 1.0*inch, 1.2*inch, 2.3*inch]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(REPORTS_DIR / "sector_hhi_chart.png", 6.6, 3.4))
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph(
        f"Note: {len(hhi_df[hhi_df['sector_hhi'] > 2500])} equity schemes exceed the 2,500 HHI high-concentration threshold, led by Axis Bluechip Fund (HHI = {hhi_df.iloc[0]['sector_hhi']:.2f}).",
        body,
    ))
    story.append(PageBreak())

    # --- 6. INTERACTIVE DASHBOARD SHOWCASE ---
    story.append(Paragraph("6. Interactive Dashboard Showcase (4 Pages)", h1))
    story.append(img_flowable(DASH_DIR / "page_1_industry_overview.png", 6.7, 3.7))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(DASH_DIR / "page_2_fund_performance.png", 6.7, 3.7))
    story.append(PageBreak())
    story.append(img_flowable(DASH_DIR / "page_3_investor_analytics.png", 6.7, 3.7))
    story.append(Spacer(1, 0.15 * inch))
    story.append(img_flowable(DASH_DIR / "page_4_sip_market_trends.png", 6.7, 3.7))
    story.append(PageBreak())

    # --- 7. RECOMMENDATIONS & LIMITATIONS ---
    story.append(Paragraph("7. Strategic Recommendations & Limitations", h1))
    story.append(Paragraph("Strategic Recommendations:", h2))
    for rec in [
        "Deploy Automated SIP Continuity Nudges: Target the 97.8% of multi-SIP investors showing >35-day gaps via UPI AutoPay reminders.",
        "Highlight Direct Plan Cost Alpha: Surface expense ratio savings prominently in Bluestock's fund comparison UI.",
        "Expand B30 & Female Investor Outreach: B30 cities contribute ~33.8% of volume while female investors represent 33.5% of transactions.",
        "Integrate VaR & Sector HHI Alerts: Warn investors when a portfolio's sector HHI exceeds 2,500 or daily 95% VaR exceeds -2.5%.",
    ]:
        story.append(Paragraph(f"• {rec}", bullet))

    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Limitations & Future Work:", h2))
    for lim in [
        "Investor transaction data (32,778 rows) is synthetically generated using AMFI-calibrated demographic distributions.",
        "NAV history spans ~4.4 years (Jan 2022 – May 2026); full-period CAGR serves as a proxy for 5-year CAGR.",
        "Future enhancements include scheduled weekday cron NAV ingestion, Monte Carlo 5-year projections, and Markowitz Efficient Frontier optimisation.",
    ]:
        story.append(Paragraph(f"• {lim}", bullet))

    doc.build(story, onFirstPage=add_page_footer, onLaterPages=add_page_footer)
    print(f"[OK] Generated {out_pdf}")


if __name__ == "__main__":
    main()
