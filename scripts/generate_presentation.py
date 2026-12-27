"""
Day 7: Designer 12-Slide Executive Presentation Generator (python-pptx)
Bluestock Fintech - Mutual Fund Analytics Capstone

Generates a modern, card-based 12-slide 16:9 PowerPoint deck at
reports/Presentation.pptx with aspect-ratio-safe image placement (zero overlaps).
"""

from pathlib import Path
import pandas as pd
from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"

NAVY = RGBColor(10, 37, 64)       # #0A2540
GOLD = RGBColor(245, 158, 11)     # #F59E0B
BLUE = RGBColor(13, 110, 253)     # #0D6EFD
EMERALD = RGBColor(16, 185, 129)  # #10B981
SLATE = RGBColor(71, 85, 105)     # #475569
LIGHT_BG = RGBColor(241, 245, 249)  # #F1F5F9
ROW_ALT = RGBColor(248, 250, 252)   # #F8FAFC
BORDER = RGBColor(203, 213, 225)    # #CBD5E1
WHITE = RGBColor(255, 255, 255)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()


def add_chrome(slide, title: str, subtitle: str, slide_num: int) -> None:
    set_slide_bg(slide, LIGHT_BG)

    # Top Navy Header
    hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = NAVY
    hdr.line.fill.background()

    # Gold Accent Line
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.05))
    accent.fill.solid()
    accent.fill.fore_color.rgb = GOLD
    accent.line.fill.background()

    # Title & Subtitle
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.10), Inches(11.5), Inches(0.78))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.size = Pt(11)
    p2.font.color.rgb = RGBColor(203, 213, 225)

    # Brand tag top-right
    brand = slide.shapes.add_textbox(Inches(10.6), Inches(0.28), Inches(2.3), Inches(0.4))
    bp = brand.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.RIGHT
    bp.text = "BLUESTOCK FINTECH"
    bp.font.size = Pt(11)
    bp.font.bold = True
    bp.font.color.rgb = GOLD

    # Footer
    ftr = slide.shapes.add_textbox(Inches(0.5), Inches(7.12), Inches(12.333), Inches(0.3))
    fp = ftr.text_frame.paragraphs[0]
    fp.text = f"Bluestock Fintech  |  Mutual Fund Analytics Capstone Project                                                                                                                                      Slide {slide_num} / 12"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = SLATE


def add_card(slide, left: float, top: float, width: float, height: float,
             title: str = "", body_lines: list[str] | None = None,
             accent_color: RGBColor = BLUE, title_size: int = 14, body_size: int = 12) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    # Top accent strip inside card
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent_color
    bar.line.fill.background()

    if title or body_lines:
        tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.14), Inches(width - 0.4), Inches(height - 0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        first = True
        if title:
            p = tf.paragraphs[0]
            p.text = title
            p.font.size = Pt(title_size)
            p.font.bold = True
            p.font.color.rgb = NAVY
            p.space_after = Pt(6)
            first = False
        for line in (body_lines or []):
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = line
            p.font.size = Pt(body_size)
            p.font.color.rgb = SLATE
            p.space_after = Pt(5)


def add_kpi_card(slide, left: float, top: float, width: float, height: float,
                 label: str, value: str, sub: str, accent: RGBColor) -> None:
    add_card(slide, left, top, width, height, accent_color=accent)
    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.16), Inches(width - 0.36), Inches(height - 0.25))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = label.upper()
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = SLATE
    p1 = tf.add_paragraph()
    p1.text = value
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = NAVY
    p2 = tf.add_paragraph()
    p2.text = sub
    p2.font.size = Pt(10)
    p2.font.color.rgb = EMERALD


def fit_picture(slide, img_path: Path, box_left: float, box_top: float, box_width: float, box_height: float) -> None:
    """Scale and center an image strictly inside the given bounding box so it never overflows."""
    with PILImage.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    box_aspect = box_width / box_height

    if aspect > box_aspect:
        w = box_width
        h = box_width / aspect
    else:
        h = box_height
        w = box_height * aspect

    x = box_left + (box_width - w) / 2.0
    y = box_top + (box_height - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- SLIDE 1: TITLE SLIDE ---
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)
    gold_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(1.4), Inches(0.08))
    gold_bar.fill.solid()
    gold_bar.fill.fore_color.rgb = GOLD
    gold_bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.65), Inches(11.6), Inches(2.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "BLUESTOCK FINTECH  |  INTERNSHIP CAPSTONE"
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = GOLD

    p1 = tf.add_paragraph()
    p1.text = "Mutual Fund Analytics Platform"
    p1.font.size = Pt(44)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_after = Pt(10)

    p2 = tf.add_paragraph()
    p2.text = "End-to-End Data Engineering, Quantitative Risk Modeling & Interactive BI Dashboard\nPrepared by: A M Chiranthan  •  Data Analyst Intern"
    p2.font.size = Pt(17)
    p2.font.color.rgb = RGBColor(203, 213, 225)

    kpis = [
        ("Tracked Schemes", "40 Funds", "Across 10 Top AMCs", BLUE),
        ("Industry AUM", "Rs. 81.0L Cr", "SBI MF #1 at 12.50L Cr", GOLD),
        ("Monthly SIP Peak", "Rs. 31,002 Cr", "Dec 2025 All-Time High", EMERALD),
        ("Data Scale", "87K+ Rows", "4.5 Yrs NAV & Transactions", BLUE),
    ]
    for idx, (lbl, val, sub, col) in enumerate(kpis):
        add_kpi_card(s1, 0.8 + idx * 3.0, 5.15, 2.75, 1.45, lbl, val, sub, col)

    # --- SLIDE 2: PROBLEM & OBJECTIVES ---
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "Problem Statement & Project Objectives", "Bridging fragmented AMFI disclosures with institutional-grade retail analytics", 2)
    problems = [
        ("P1: Data Fragmentation", "NAV, AUM, SIP flows, and holdings are scattered across TXT, PDF, and HTML formats.", "Unified 11-table SQLite star schema via automated Python ETL.", BLUE),
        ("P2: Performance Comparison Gap", "Investors struggle to compare schemes on a risk-adjusted basis.", "Computed Sharpe, Sortino, Alpha, Beta, Max DD & 0–100 Scorecard.", GOLD),
        ("P3: No Benchmark Tracking", "Retail investors lack visibility into alpha and tracking error vs indices.", "Regressed fund returns against NIFTY 100 & NIFTY 50 over 3 years.", EMERALD),
        ("P4: Investor Behaviour Blind Spot", "Limited insight into T30/B30 geography, age cohorts & SIP drop-offs.", "Analyzed 32,778 transactions for cohorts & >35-day SIP gap alerts.", NAVY),
    ]
    for i, (t, prob, sol, col) in enumerate(problems):
        r, c = divmod(i, 2)
        add_card(s2, 0.55 + c * 6.25, 1.3 + r * 2.8, 5.95, 2.55, t, [f"Problem: {prob}", f"Solution: {sol}"], col, 15, 12.5)

    # --- SLIDE 3: DATA SOURCES & INVENTORY ---
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "Data Sources & 10-Dataset Inventory", "100% public AMFI, mfapi.in, NSE/BSE & AMFI-calibrated datasets", 3)
    sources = [
        ("Market & NAV Feeds", [
            "• 01_fund_master.csv (40 schemes, TER, risk grade)",
            "• 02_nav_history.csv (46,000 daily NAV rows, 2022–2026)",
            "• 10_benchmark_indices.csv (8,050 rows: NIFTY 50/100/Midcap, BSE SmallCap)",
            "• Live API: api.mfapi.in/mf/{code} (6 key schemes fetched live)",
        ], BLUE),
        ("Industry Macro & Flows", [
            "• 03_aum_by_fund_house.csv (90 quarterly rows across 10 AMCs)",
            "• 04_monthly_sip_inflows.csv (48 months, Jan 2022–Dec 2025)",
            "• 05_category_inflows.csv (144 rows across 12 fund categories)",
            "• 06_industry_folio_count.csv (21 milestones: 13.26 Cr -> 26.12 Cr)",
        ], GOLD),
        ("Performance & Investor Data", [
            "• 07_scheme_performance.csv (40 schemes baseline metrics)",
            "• 08_investor_transactions.csv (32,778 tx across 5,000 investors)",
            "• 09_portfolio_holdings.csv (322 equity stock holdings, Dec 2025)",
            "• 100% AMFI code match & 0 duplicate rows across all 10 files",
        ], EMERALD),
    ]
    for i, (title, lines, col) in enumerate(sources):
        add_card(s3, 0.5 + i * 4.18, 1.35, 3.98, 5.35, title, lines, col, 15, 12)

    # --- SLIDE 4: ARCHITECTURE & STAR SCHEMA ---
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "System Architecture & 11-Table Star Schema", "Single-command pipeline (scripts/etl_pipeline.py) from raw CSVs to BI exports", 4)
    layers = [
        ("1. EXTRACT", ["10 AMFI/NSE CSVs", "+ mfapi.in REST API", "AMFI code validation"], NAVY),
        ("2. TRANSFORM", ["Pandas cleaning", "Holiday ffill()", "Enum standardisation"], BLUE),
        ("3. LOAD (SQLite)", ["11-table star schema", "dim_fund & dim_date", "10 SQL queries verified"], EMERALD),
        ("4. ANALYSE", ["16-chart EDA suite", "Sharpe / Alpha / VaR", "Cohorts & Sector HHI"], GOLD),
        ("5. VISUALISE", ["4-page Streamlit app", "Power BI theme & guide", "PDF & PNG exports"], BLUE),
    ]
    for i, (title, lines, col) in enumerate(layers):
        add_card(s4, 0.45 + i * 2.52, 1.35, 2.35, 2.65, title, lines, col, 14, 12)

    add_card(
        s4, 0.45, 4.3, 12.43, 2.45,
        "Star Schema Design (db/bluestock_mf.db — Indexed on amfi_code & date)",
        [
            "• Dimensions: dim_fund (40 schemes)  |  dim_date (1,297 calendar/business dates)",
            "• Core Facts: fact_nav (46,000)  |  fact_transactions (32,778)  |  fact_performance (40)  |  fact_benchmark_indices (8,050)",
            "• Macro & Holdings: fact_aum (90)  |  fact_sip_industry (48)  |  fact_category_inflows (144)  |  fact_folio_count (21)  |  fact_portfolio (322)",
        ],
        NAVY, 14, 12,
    )

    # --- SLIDE 5: EDA HIGHLIGHTS — AUM & SIP ---
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "EDA Highlights: AMC AUM Dominance & SIP Milestone", "SBI MF leads at Rs. 12.50L Cr while monthly SIP inflows reached Rs. 31,002 Cr in Dec 2025", 5)
    add_card(s5, 0.45, 1.25, 6.05, 5.55, "Year-End AUM by Fund House (2022–2025)", accent_color=NAVY)
    fit_picture(s5, EDA_DIR / "02_aum_growth_by_amc.png", 0.60, 1.80, 5.75, 4.80)

    add_card(s5, 6.80, 1.25, 6.08, 5.55, "Monthly Industry SIP Inflows (Jan 2022 – Dec 2025)", accent_color=BLUE)
    fit_picture(s5, EDA_DIR / "03_sip_inflow_trend.png", 6.95, 1.80, 5.78, 4.80)

    # --- SLIDE 6: EDA HIGHLIGHTS — GEOGRAPHY & SECTORS ---
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "EDA Highlights: Investor Geography & Equity Sector Weights", "Broad participation across 12 states (33.8% B30 volume) with Banking leading equity portfolios", 6)
    add_card(s6, 0.45, 1.25, 6.05, 5.55, "SIP Investment Volume by State", accent_color=EMERALD)
    fit_picture(s6, EDA_DIR / "08_sip_amount_by_state.png", 0.60, 1.80, 5.75, 4.80)

    add_card(s6, 6.80, 1.25, 6.08, 5.55, "Aggregate Equity Portfolio Sector Allocation", accent_color=GOLD)
    fit_picture(s6, EDA_DIR / "12_sector_allocation_donut.png", 6.95, 1.80, 5.78, 4.80)

    # --- SLIDE 7: PERFORMANCE SCORECARD TABLE ---
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "Fund Performance: Top 8 Composite Scorecard (0–100)", "Weighted: 30% 3Y Return + 25% Sharpe + 20% Alpha + 15% Inv. Expense + 10% Inv. Max DD", 7)
    top8 = scorecard.head(8)
    tbl_shape = s7.shapes.add_table(9, 7, Inches(0.5), Inches(1.3), Inches(12.33), Inches(5.4))
    tbl = tbl_shape.table
    col_widths = [Inches(0.75), Inches(4.58), Inches(1.75), Inches(1.30), Inches(1.25), Inches(1.35), Inches(1.35)]
    for j, w in enumerate(col_widths):
        tbl.columns[j].width = w

    headers = ["Rank", "Scheme Name", "Category", "3Y CAGR %", "Sharpe", "Alpha %", "Score"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER if j != 1 else PP_ALIGN.LEFT

    for i, (_, r) in enumerate(top8.iterrows(), start=1):
        vals = [
            str(int(r["scorecard_rank"])), r["scheme_name"][:42], r["sub_category"],
            f"{r['cagr_3yr_pct']:.2f}%", f"{r['sharpe_ratio']:.2f}", f"{r['alpha_pct']:.2f}%", f"{r['composite_score']:.2f}"
        ]
        bg_c = WHITE if i % 2 == 1 else ROW_ALT
        for j, v in enumerate(vals):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = v
            p.font.size = Pt(11.5)
            p.font.bold = (j in (0, 6))
            p.font.color.rgb = NAVY if j != 6 else BLUE
            p.alignment = PP_ALIGN.CENTER if j != 1 else PP_ALIGN.LEFT

    # --- SLIDE 8: BENCHMARK COMPARISON ---
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "3-Year Benchmark Comparison: Top 5 Funds vs NIFTY 50 & NIFTY 100", "Substantial alpha generation over broad market indices across 756 trading days", 8)
    add_card(s8, 0.55, 1.25, 12.23, 5.60, accent_color=BLUE)
    fit_picture(s8, REPORTS_DIR / "benchmark_chart.png", 0.75, 1.40, 11.83, 5.30)

    # --- SLIDE 9: DASHBOARD SHOWCASE 1 & 2 ---
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "Interactive Dashboard: Industry Overview & Fund Performance", "Branded Bluestock Fintech BI views with dynamic slicers & drill-through", 9)
    add_card(s9, 0.45, 1.25, 6.08, 5.55, "Page 1: Industry Overview", accent_color=NAVY)
    fit_picture(s9, DASH_DIR / "page_1_industry_overview.png", 0.58, 1.80, 5.82, 4.80)

    add_card(s9, 6.80, 1.25, 6.08, 5.55, "Page 2: Fund Performance & Scorecard", accent_color=BLUE)
    fit_picture(s9, DASH_DIR / "page_2_fund_performance.png", 6.93, 1.80, 5.82, 4.80)

    # --- SLIDE 10: DASHBOARD SHOWCASE 3 & 4 ---
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "Interactive Dashboard: Investor Analytics & SIP Trends", "Granular demographic slicing and macro SIP vs NIFTY 50 trend tracking", 10)
    add_card(s10, 0.45, 1.25, 6.08, 5.55, "Page 3: Investor Analytics", accent_color=EMERALD)
    fit_picture(s10, DASH_DIR / "page_3_investor_analytics.png", 0.58, 1.80, 5.82, 4.80)

    add_card(s10, 6.80, 1.25, 6.08, 5.55, "Page 4: SIP & Market Trends", accent_color=GOLD)
    fit_picture(s10, DASH_DIR / "page_4_sip_market_trends.png", 6.93, 1.80, 5.82, 4.80)

    # --- SLIDE 11: ADVANCED RISK INSIGHTS & RECOMMENDATIONS ---
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "Advanced Risk Insights & Strategic Recommendations", "VaR/CVaR tail risk, SIP continuity alerts, cohort growth & Sector HHI guardrails", 11)
    insights = [
        ("Tail Risk (95% VaR)", "Small Cap funds carry the steepest daily 95% VaR (-2.54% to -2.69%), led by SBI Small Cap Direct (-2.69% VaR / -3.24% CVaR).", BLUE),
        ("SIP Continuity Alert", "97.8% (1,332 of 1,362) of repeat SIP investors show >35-day gaps — deploy automated UPI AutoPay reminders.", GOLD),
        ("Investor Cohorts", "2024 cohort (4,803 investors) drove Rs. 225.81 Cr inflows; 2025 cohort raised avg SIP ticket by +22.8% to Rs. 13,505.", EMERALD),
        ("Sector HHI & Recommender", "4 equity funds exceed 2,500 HHI (Axis Bluechip at 2,967.69 in IT). Top-3 Sharpe recommender built per risk profile.", NAVY),
    ]
    for i, (t, body, col) in enumerate(insights):
        r, c = divmod(i, 2)
        add_card(s11, 0.55 + c * 6.25, 1.3 + r * 2.8, 5.95, 2.55, t, [body], col, 15, 13)

    # --- SLIDE 12: THANK YOU ---
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, NAVY)
    g12 = s12.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(2.1), Inches(1.4), Inches(0.08))
    g12.fill.solid()
    g12.fill.fore_color.rgb = GOLD
    g12.line.fill.background()

    tb12 = s12.shapes.add_textbox(Inches(0.9), Inches(2.35), Inches(11.5), Inches(3.0))
    tf12 = tb12.text_frame
    tf12.word_wrap = True
    p_ty = tf12.paragraphs[0]
    p_ty.text = "Thank You!"
    p_ty.font.size = Pt(48)
    p_ty.font.bold = True
    p_ty.font.color.rgb = GOLD
    p_ty.space_after = Pt(12)

    p_sub = tf12.add_paragraph()
    p_sub.text = "Bluestock Fintech Internship Capstone — Mutual Fund Analytics Platform\nGitHub: github.com/amchiranthan06/bluestock-mf-capstone  (Release v1.0)\nPrepared by: A M Chiranthan"
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = WHITE

    out_pptx = REPORTS_DIR / "Presentation.pptx"
    prs.save(str(out_pptx))
    print(f"[OK] Generated designer 12-slide presentation at {out_pptx}")


if __name__ == "__main__":
    main()
