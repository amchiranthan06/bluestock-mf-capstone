"""
Day 7: 12-Slide Executive Presentation Generator (python-pptx)
Bluestock Fintech - Mutual Fund Analytics Capstone

Generates a 12-slide 16:9 PowerPoint deck at reports/Presentation.pptx.
"""

from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"

NAVY = RGBColor(10, 37, 64)
GOLD = RGBColor(245, 158, 11)
BLUE = RGBColor(13, 110, 253)
SLATE = RGBColor(71, 85, 105)
WHITE = RGBColor(255, 255, 255)


def add_header_bar(slide, title_text: str):
    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(12.3), Inches(0.6))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE


def add_bullets(slide, items: list[str], left=0.6, top=1.25, width=12.0, height=5.5, font_size=16):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {text}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = NAVY
        p.space_after = Pt(12)


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(3.5))
    tf = tb.text_frame
    p0 = tf.paragraphs[0]
    p0.text = "BLUESTOCK FINTECH  |  CAPSTONE PROJECT"
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = GOLD
    p1 = tf.add_paragraph()
    p1.text = "Mutual Fund Analytics Platform"
    p1.font.size = Pt(42)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "End-to-End Data Engineering, Quantitative Risk Analytics & Interactive Dashboard\nPrepared by: A M Chiranthan  |  Data Analyst Intern"
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(203, 213, 225)

    # Slide 2: Problem & Objectives
    s2 = prs.slides.add_slide(blank)
    add_header_bar(s2, "2. Problem Statement & Project Objectives")
    add_bullets(s2, [
        "Data Fragmentation: AMFI NAVs, AUM reports, SIP flows, and benchmarks live in disconnected formats.",
        "Performance Comparison Gap: Retail investors lack unified Sharpe, Sortino, Alpha, Beta & Drawdown views.",
        "Benchmark Blind Spot: Need rolling Alpha and Tracking Error vs NIFTY 50 & NIFTY 100.",
        "Investor Behaviour: Uncover T30 vs B30, age-group, state, and SIP continuity patterns across 32,778 transactions.",
        "Objective: Automated Python ETL -> 11-Table SQLite Star Schema -> 16-Chart EDA -> 4-Page Interactive Dashboard.",
    ])

    # Slide 3: Data Sources & Inventory
    s3 = prs.slides.add_slide(blank)
    add_header_bar(s3, "3. Data Sources & 10-Dataset Inventory")
    add_bullets(s3, [
        "40 Real Mutual Fund Schemes across 10 Top AMCs (AMFI India & mfapi.in live REST API).",
        "46,000 Daily NAV Rows (Jan 2022 – May 2026) across 1,150 business days with holiday forward-fill.",
        "32,778 Investor Transactions across 5,000 investors, 12 Indian states, T30/B30 tiers & demographics.",
        "8,050 Benchmark Index Rows (NIFTY 50, NIFTY 100, NIFTY Midcap 150, BSE SmallCap, CRISIL Liquid/Gilt).",
        "Industry Macros: 90 quarterly AMC AUM rows, 48 monthly SIP inflow rows, 144 category flow rows, 322 holdings.",
    ])

    # Slide 4: System Architecture & Star Schema
    s4 = prs.slides.add_slide(blank)
    add_header_bar(s4, "4. System Architecture & 11-Table Star Schema")
    add_bullets(s4, [
        "Layer 1 (Extract): 10 AMFI/NSE/BSE CSVs + live JSON feeds from api.mfapi.in (6 schemes).",
        "Layer 2 (Transform): Pandas cleaning, holiday ffill, enum standardisation, 100% AMFI code validation.",
        "Layer 3 (Load): SQLite star schema (dim_fund, dim_date + 9 fact tables) via SQLAlchemy & 10 SQL queries.",
        "Layer 4 (Analyse): Jupyter notebooks for EDA (16 charts), Performance Scorecard, VaR/CVaR, Cohorts & HHI.",
        "Layer 5 (Visualise): 4-page Power BI / Streamlit interactive dashboard + PDF/PNG stakeholder exports.",
    ])

    # Slide 5: EDA Highlights — AUM & SIP
    s5 = prs.slides.add_slide(blank)
    add_header_bar(s5, "5. EDA Highlights: AMC AUM Dominance & SIP Milestone")
    s5.shapes.add_picture(str(EDA_DIR / "02_aum_growth_by_amc.png"), Inches(0.4), Inches(1.2), width=Inches(6.2))
    s5.shapes.add_picture(str(EDA_DIR / "03_sip_inflow_trend.png"), Inches(6.8), Inches(1.2), width=Inches(6.1))
    add_bullets(s5, [
        "SBI MF leads at Rs. 12.50L Cr (Dec 2025); Monthly SIP inflows hit Rs. 31,002 Cr all-time high."
    ], left=0.5, top=6.35, width=12.3, height=0.8, font_size=14)

    # Slide 6: EDA Highlights — Demographics & Sector Allocation
    s6 = prs.slides.add_slide(blank)
    add_header_bar(s6, "6. EDA Highlights: Geography & Equity Sector Allocation")
    s6.shapes.add_picture(str(EDA_DIR / "08_sip_amount_by_state.png"), Inches(0.4), Inches(1.2), width=Inches(6.2))
    s6.shapes.add_picture(str(EDA_DIR / "12_sector_allocation_donut.png"), Inches(7.0), Inches(1.15), width=Inches(5.5))

    # Slide 7: Performance Scorecard Table
    s7 = prs.slides.add_slide(blank)
    add_header_bar(s7, "7. Fund Performance: Top 8 Composite Scorecard (0–100)")
    top8 = scorecard.head(8)
    tbl_shape = s7.shapes.add_table(9, 7, Inches(0.5), Inches(1.3), Inches(12.3), Inches(5.3))
    tbl = tbl_shape.table
    headers = ["Rank", "Scheme Name", "Category", "3Y CAGR %", "Sharpe", "Alpha %", "Score"]
    for j, h in enumerate(headers):
        tbl.cell(0, j).text = h
    for i, (_, r) in enumerate(top8.iterrows(), start=1):
        vals = [
            str(int(r["scorecard_rank"])), r["scheme_name"][:36], r["sub_category"],
            f"{r['cagr_3yr_pct']:.2f}", f"{r['sharpe_ratio']:.2f}", f"{r['alpha_pct']:.2f}", f"{r['composite_score']:.2f}"
        ]
        for j, v in enumerate(vals):
            tbl.cell(i, j).text = v

    # Slide 8: Benchmark Comparison & Risk
    s8 = prs.slides.add_slide(blank)
    add_header_bar(s8, "8. 3-Year Benchmark Comparison vs NIFTY 50 & NIFTY 100")
    s8.shapes.add_picture(str(REPORTS_DIR / "benchmark_chart.png"), Inches(1.2), Inches(1.15), width=Inches(10.8))

    # Slide 9: Dashboard Showcase 1 & 2
    s9 = prs.slides.add_slide(blank)
    add_header_bar(s9, "9. Interactive Dashboard: Industry Overview & Fund Performance")
    s9.shapes.add_picture(str(DASH_DIR / "page_1_industry_overview.png"), Inches(0.35), Inches(1.4), width=Inches(6.2))
    s9.shapes.add_picture(str(DASH_DIR / "page_2_fund_performance.png"), Inches(6.75), Inches(1.4), width=Inches(6.2))

    # Slide 10: Dashboard Showcase 3 & 4
    s10 = prs.slides.add_slide(blank)
    add_header_bar(s10, "10. Interactive Dashboard: Investor Analytics & SIP Trends")
    s10.shapes.add_picture(str(DASH_DIR / "page_3_investor_analytics.png"), Inches(0.35), Inches(1.4), width=Inches(6.2))
    s10.shapes.add_picture(str(DASH_DIR / "page_4_sip_market_trends.png"), Inches(6.75), Inches(1.4), width=Inches(6.2))

    # Slide 11: Advanced Risk Insights & Recommendations
    s11 = prs.slides.add_slide(blank)
    add_header_bar(s11, "11. Advanced Risk Insights & Business Recommendations")
    add_bullets(s11, [
        "Tail Risk (95% VaR): Small Cap funds carry -2.54% to -2.69% daily VaR; Liquid funds remain near zero.",
        "SIP Continuity Alert: 97.8% (1,332/1,362) of 6+ SIP investors have >35-day gaps — automate UPI AutoPay nudges.",
        "Cohort Growth: 2025 cohort averaged Rs. 13,505 SIP (+22.8% higher ticket size than 2024 cohort).",
        "Concentration Guardrails: 4 equity funds exceed 2,500 Sector HHI (Axis Bluechip at 2,967.69 in IT).",
        "Risk-Based Recommender: Top 3 Sharpe-ranked schemes surfaced per Low / Moderate / High risk profile.",
    ])

    # Slide 12: Thank You
    s12 = prs.slides.add_slide(blank)
    bg12 = s12.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg12.fill.solid()
    bg12.fill.fore_color.rgb = NAVY
    bg12.line.fill.background()
    tb12 = s12.shapes.add_textbox(Inches(1.0), Inches(2.5), Inches(11.3), Inches(2.5))
    tf12 = tb12.text_frame
    p_ty = tf12.paragraphs[0]
    p_ty.text = "Thank You!"
    p_ty.font.size = Pt(46)
    p_ty.font.bold = True
    p_ty.font.color.rgb = GOLD
    p_sub = tf12.add_paragraph()
    p_sub.text = "GitHub: github.com/amchiranthan06/bluestock-mf-capstone\nBluestock Fintech Internship Capstone — Mutual Fund Analytics Platform"
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = WHITE

    out_pptx = REPORTS_DIR / "Presentation.pptx"
    prs.save(str(out_pptx))
    print(f"[OK] Generated 12-slide presentation at {out_pptx}")


if __name__ == "__main__":
    main()
