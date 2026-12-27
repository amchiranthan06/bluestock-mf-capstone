"""
Day 5: Branded Dashboard Page Screenshots & PDF Exporter
Bluestock Fintech - Mutual Fund Analytics Capstone

Generates 4 high-resolution 16:9 dashboard page PNGs in dashboard/ and
combines them into dashboard/Dashboard.pdf using the Bluestock Fintech theme.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd
from PIL import Image
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DASHBOARD_DIR = BASE_DIR / "dashboard"

NAVY = "#0A2540"
BLUE = "#0D6EFD"
GOLD = "#F59E0B"
EMERALD = "#10B981"
SLATE = "#64748B"
BG = "#F1F5F9"


def add_header(fig: plt.Figure, page_title: str, subtitle: str) -> None:
    fig.patch.set_facecolor(BG)
    header_ax = fig.add_axes([0.0, 0.90, 1.0, 0.10])
    header_ax.set_facecolor(NAVY)
    header_ax.set_xticks([])
    header_ax.set_yticks([])
    for spine in header_ax.spines.values():
        spine.set_visible(False)

    header_ax.text(0.02, 0.55, "BLUESTOCK", color="white", fontsize=16, fontweight="bold", va="center")
    header_ax.text(0.145, 0.55, "FINTECH", color=GOLD, fontsize=16, fontweight="bold", va="center")
    header_ax.text(0.28, 0.58, f"|  {page_title}", color="white", fontsize=14, fontweight="bold", va="center")
    header_ax.text(0.28, 0.22, subtitle, color="#CBD5E1", fontsize=9.5, va="center")
    header_ax.text(0.98, 0.50, "Mutual Fund Analytics Platform", color="#94A3B8", fontsize=9.5, ha="right", va="center")


def draw_kpi_card(ax: plt.Axes, title: str, value: str, sub: str, accent: str = BLUE) -> None:
    ax.set_facecolor("white")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#E2E8F0")
        spine.set_linewidth(1.2)
    ax.axhspan(0.88, 1.0, color=accent, transform=ax.transAxes)
    ax.text(0.08, 0.68, title, fontsize=10, color=SLATE, fontweight="bold", transform=ax.transAxes)
    ax.text(0.08, 0.34, value, fontsize=20, color=NAVY, fontweight="bold", transform=ax.transAxes)
    ax.text(0.08, 0.12, sub, fontsize=8.5, color=EMERALD, fontweight="bold", transform=ax.transAxes)


def build_page_1(aum_df: pd.DataFrame, sip_df: pd.DataFrame, folio_df: pd.DataFrame) -> Path:
    fig = plt.figure(figsize=(16, 9), dpi=140)
    add_header(fig, "Page 1: Industry Overview", "AMFI Industry AUM, Monthly SIP Inflows, Folios & Top 10 AMCs (2022–2025)")

    gs = gridspec.GridSpec(3, 4, figure=fig, left=0.04, right=0.97, top=0.86, bottom=0.06, hspace=0.38, wspace=0.25)

    draw_kpi_card(fig.add_subplot(gs[0, 0]), "Industry AUM (Dec 2025)", "Rs. 81.0L Cr", "AMFI Industry Milestone", NAVY)
    draw_kpi_card(fig.add_subplot(gs[0, 1]), "Monthly SIP Inflow", "Rs. 31,002 Cr", "+17.2% YoY (All-Time High)", BLUE)
    draw_kpi_card(fig.add_subplot(gs[0, 2]), "Total MF Folios", "26.12 Cr", "Up from 13.26 Cr (Jan 2022)", EMERALD)
    draw_kpi_card(fig.add_subplot(gs[0, 3]), "Active Industry Schemes", "1,908", "40 Tracked in Core Platform", GOLD)

    # Line chart: Top 10 AMCs combined AUM trend 2022-2025
    ax_trend = fig.add_subplot(gs[1:, 0:2])
    ax_trend.set_facecolor("white")
    aum_tot = aum_df.groupby("date", as_index=False)["aum_lakh_crore"].sum().sort_values("date")
    ax_trend.plot(aum_tot["date"], aum_tot["aum_lakh_crore"], marker="o", linewidth=2.5, color=BLUE)
    ax_trend.fill_between(aum_tot["date"], aum_tot["aum_lakh_crore"], color=BLUE, alpha=0.10)
    ax_trend.set_title("Top 10 AMCs Combined AUM Trend (2022–2025)", color=NAVY, fontweight="bold", pad=10)
    ax_trend.set_ylabel("AUM (Rs. Lakh Crore)")
    ax_trend.tick_params(axis="x", rotation=25)
    ax_trend.grid(alpha=0.25)

    # Bar chart: Latest AUM by AMC
    ax_bar = fig.add_subplot(gs[1:, 2:4])
    ax_bar.set_facecolor("white")
    latest_dt = aum_df["date"].max()
    latest_aum = aum_df[aum_df["date"] == latest_dt].sort_values("aum_lakh_crore", ascending=True)
    colors = [GOLD if "SBI" in x else NAVY for x in latest_aum["fund_house"]]
    bars = ax_bar.barh(latest_aum["fund_house"], latest_aum["aum_lakh_crore"], color=colors)
    ax_bar.set_title(f"AUM by Fund House ({latest_dt.strftime('%b %Y')}) — SBI Leads at Rs. 12.50L Cr", color=NAVY, fontweight="bold", pad=10)
    ax_bar.set_xlabel("AUM (Rs. Lakh Crore)")
    for bar in bars:
        w = bar.get_width()
        ax_bar.text(w + 0.15, bar.get_y() + bar.get_height() / 2, f"{w:.2f}", va="center", fontsize=8.5, color=NAVY)
    ax_bar.set_xlim(0, 14.3)
    ax_bar.grid(axis="x", alpha=0.25)

    out = DASHBOARD_DIR / "page_1_industry_overview.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def build_page_2(scorecard: pd.DataFrame, nav_df: pd.DataFrame, bench_df: pd.DataFrame) -> Path:
    fig = plt.figure(figsize=(16, 9), dpi=140)
    add_header(fig, "Page 2: Fund Performance & Risk", "Slicers: Fund House | Category | Plan   •   Risk-Return Scatter, Scorecard & Benchmark Comparison")

    gs = gridspec.GridSpec(2, 2, figure=fig, left=0.05, right=0.97, top=0.86, bottom=0.07, hspace=0.35, wspace=0.22)

    # Scatter plot: Return vs Volatility, bubble = AUM
    ax_sc = fig.add_subplot(gs[0, 0])
    ax_sc.set_facecolor("white")
    sc = ax_sc.scatter(
        scorecard["cagr_3yr_pct"], scorecard["ann_volatility_pct"],
        s=scorecard["aum_crore"] / 90, c=scorecard["sharpe_ratio"],
        cmap="viridis", alpha=0.82, edgecolors=NAVY, linewidth=0.7
    )
    cbar = fig.colorbar(sc, ax=ax_sc)
    cbar.set_label("Sharpe Ratio", fontsize=8.5)
    ax_sc.set_title("3-Yr CAGR (%) vs Annualised Volatility (%) — Size = AUM", color=NAVY, fontweight="bold")
    ax_sc.set_xlabel("3-Year CAGR (%)")
    ax_sc.set_ylabel("Annualised Std Dev (%)")
    ax_sc.grid(alpha=0.25)

    # NAV vs Benchmark line chart (Top fund vs NIFTY100)
    ax_nav = fig.add_subplot(gs[0, 1])
    ax_nav.set_facecolor("white")
    top_row = scorecard.iloc[0]
    top_nav = nav_df[nav_df["amfi_code"] == top_row["amfi_code"]].sort_values("date").copy()
    top_nav["norm"] = top_nav["nav"] / top_nav["nav"].iloc[0] * 100
    n100 = bench_df[bench_df["index_name"] == "NIFTY100"].sort_values("date").copy()
    n100["norm"] = n100["close_value"] / n100["close_value"].iloc[0] * 100
    ax_nav.plot(top_nav["date"], top_nav["norm"], color=BLUE, linewidth=2.0, label=top_row["scheme_name"][:28] + "...")
    ax_nav.plot(n100["date"], n100["norm"], color=GOLD, linewidth=2.0, linestyle="--", label="NIFTY 100 Benchmark")
    ax_nav.set_title("Top-Ranked Fund vs NIFTY 100 (Base = 100)", color=NAVY, fontweight="bold")
    ax_nav.set_ylabel("Indexed Value")
    ax_nav.legend(loc="upper left", fontsize=8.5)
    ax_nav.grid(alpha=0.25)

    # Scorecard table (Top 10)
    ax_tbl = fig.add_subplot(gs[1, :])
    ax_tbl.set_facecolor("white")
    ax_tbl.axis("off")
    ax_tbl.set_title("Top 10 Mutual Fund Schemes — Composite Scorecard (0–100)", color=NAVY, fontweight="bold", loc="left", pad=8)

    top10 = scorecard.head(10)[[
        "scorecard_rank", "scheme_name", "fund_house", "sub_category", "plan",
        "cagr_3yr_pct", "sharpe_ratio", "alpha_pct", "max_drawdown_pct", "composite_score"
    ]].copy()
    top10.columns = ["Rank", "Scheme Name", "Fund House", "Category", "Plan", "3Y CAGR %", "Sharpe", "Alpha %", "Max DD %", "Score"]
    table = ax_tbl.table(cellText=top10.values, colLabels=top10.columns, loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1.0, 1.55)
    for (r, c), cell in table.get_celld().items():
        if r == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 0 else "white")
        cell.set_edgecolor("#CBD5E1")

    out = DASHBOARD_DIR / "page_2_fund_performance.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def build_page_3(tx_df: pd.DataFrame) -> Path:
    fig = plt.figure(figsize=(16, 9), dpi=140)
    add_header(fig, "Page 3: Investor Analytics", "Slicers: State | Age Group | City Tier (T30/B30)   •   32,778 Investor Transactions")

    gs = gridspec.GridSpec(2, 2, figure=fig, left=0.06, right=0.97, top=0.86, bottom=0.08, hspace=0.36, wspace=0.24)

    # Bar: Transaction amount by state (Cr)
    ax_st = fig.add_subplot(gs[0, 0])
    ax_st.set_facecolor("white")
    st = tx_df.groupby("state", as_index=False)["amount_inr"].sum().sort_values("amount_inr", ascending=True)
    ax_st.barh(st["state"], st["amount_inr"] / 1e7, color=NAVY)
    ax_st.set_title("Total Transaction Value by State (Rs. Crore)", color=NAVY, fontweight="bold")
    ax_st.set_xlabel("Amount (Rs. Crore)")
    ax_st.grid(axis="x", alpha=0.25)

    # Donut: SIP vs Lumpsum vs Redemption split
    ax_dn = fig.add_subplot(gs[0, 1])
    ax_dn.set_facecolor("white")
    split = tx_df.groupby("transaction_type")["amount_inr"].sum()
    ax_dn.pie(split.values, labels=split.index, autopct="%1.1f%%", startangle=140, pctdistance=0.78, colors=[BLUE, GOLD, EMERALD])
    ax_dn.add_artist(plt.Circle((0, 0), 0.52, fc="white"))
    ax_dn.set_title("Transaction Value Split: SIP vs Lumpsum vs Redemption", color=NAVY, fontweight="bold")

    # Bar: Age group vs avg SIP amount
    ax_age = fig.add_subplot(gs[1, 0])
    ax_age.set_facecolor("white")
    sip_tx = tx_df[tx_df["transaction_type"] == "SIP"]
    age_order = ["18-25", "26-35", "36-45", "46-55", "56+"]
    age_avg = sip_tx.groupby("age_group")["amount_inr"].mean().reindex(age_order)
    ax_age.bar(age_avg.index, age_avg.values, color=EMERALD)
    ax_age.set_title("Average SIP Ticket Size by Age Group (INR)", color=NAVY, fontweight="bold")
    ax_age.set_ylabel("Avg SIP (INR)")
    ax_age.grid(axis="y", alpha=0.25)

    # Line: Monthly transaction volume (Cr)
    ax_mo = fig.add_subplot(gs[1, 1])
    ax_mo.set_facecolor("white")
    tx_df["ym"] = tx_df["transaction_date"].dt.to_period("M").astype(str)
    mo_vol = tx_df.groupby("ym", as_index=False)["amount_inr"].sum().sort_values("ym")
    ax_mo.plot(mo_vol["ym"], mo_vol["amount_inr"] / 1e7, marker="o", linewidth=2, color=BLUE)
    ax_mo.set_title("Monthly Investor Transaction Volume (Rs. Crore)", color=NAVY, fontweight="bold")
    ax_mo.set_ylabel("Volume (Rs. Crore)")
    ax_mo.set_xticks(range(0, len(mo_vol), 3))
    ax_mo.set_xticklabels(mo_vol["ym"].iloc[::3], rotation=30)
    ax_mo.grid(alpha=0.25)

    out = DASHBOARD_DIR / "page_3_investor_analytics.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def build_page_4(sip_df: pd.DataFrame, bench_df: pd.DataFrame, cat_df: pd.DataFrame) -> Path:
    fig = plt.figure(figsize=(16, 9), dpi=140)
    add_header(fig, "Page 4: SIP & Market Trends", "SIP Inflows vs NIFTY 50, Category Net Inflow Heatmap & Top 5 FY25 Categories")

    gs = gridspec.GridSpec(2, 2, figure=fig, left=0.06, right=0.97, top=0.86, bottom=0.08, hspace=0.38, wspace=0.24)

    # Dual-axis: SIP inflow (bar) + NIFTY50 (line) 2022-2025
    ax1 = fig.add_subplot(gs[0, :])
    ax1.set_facecolor("white")
    n50 = bench_df[bench_df["index_name"] == "NIFTY50"].copy()
    n50["month"] = n50["date"].dt.to_period("M").astype(str)
    n50_mo = n50.groupby("month", as_index=False)["close_value"].last()
    merged = sip_df.merge(n50_mo, on="month", how="inner").sort_values("month")

    x = np.arange(len(merged))
    ax1.bar(x, merged["sip_inflow_crore"], color=BLUE, alpha=0.75, label="Monthly SIP Inflow (Rs. Cr)")
    ax2 = ax1.twinx()
    ax2.plot(x, merged["close_value"], color=GOLD, linewidth=2.4, marker="o", markersize=3, label="NIFTY 50 Close")
    ax1.set_title("Monthly Industry SIP Inflows (Bar) vs NIFTY 50 Index (Line) — 2022 to 2025", color=NAVY, fontweight="bold")
    ax1.set_ylabel("SIP Inflow (Rs. Crore)", color=BLUE)
    ax2.set_ylabel("NIFTY 50 Level", color="#B45309")
    ax1.set_xticks(x[::4])
    ax1.set_xticklabels(merged["month"].iloc[::4], rotation=25)
    ax1.grid(alpha=0.2)

    # Heatmap: Category inflows by month
    ax_hm = fig.add_subplot(gs[1, 0])
    heat = cat_df.pivot(index="category", columns="month", values="net_inflow_crore")
    sns.heatmap(heat, cmap="RdYlGn", center=0, ax=ax_hm, cbar_kws={"label": "Rs. Cr"})
    ax_hm.set_title("Category Net Inflows Heatmap (FY 2024–25)", color=NAVY, fontweight="bold")
    ax_hm.set_xlabel("")
    ax_hm.set_ylabel("")
    ax_hm.tick_params(axis="x", rotation=40, labelsize=7.5)
    ax_hm.tick_params(axis="y", labelsize=8)

    # Bar: Top 5 categories by net inflow
    ax_top = fig.add_subplot(gs[1, 1])
    ax_top.set_facecolor("white")
    top5 = cat_df.groupby("category", as_index=False)["net_inflow_crore"].sum().sort_values("net_inflow_crore", ascending=True).tail(5)
    ax_top.barh(top5["category"], top5["net_inflow_crore"] / 1000, color=EMERALD)
    ax_top.set_title("Top 5 Mutual Fund Categories by FY25 Net Inflow (Rs. '000 Cr)", color=NAVY, fontweight="bold")
    ax_top.set_xlabel("Total Net Inflow (Rs. '000 Crore)")
    ax_top.grid(axis="x", alpha=0.25)

    out = DASHBOARD_DIR / "page_4_sip_market_trends.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def main() -> None:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)

    aum_df = pd.read_csv(PROCESSED_DIR / "03_aum_by_fund_house.csv")
    aum_df["date"] = pd.to_datetime(aum_df["date"])
    sip_df = pd.read_csv(PROCESSED_DIR / "04_monthly_sip_inflows.csv")
    folio_df = pd.read_csv(PROCESSED_DIR / "06_industry_folio_count.csv")
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv", dtype={"amfi_code": str})
    perf_aum = pd.read_csv(PROCESSED_DIR / "07_scheme_performance.csv", dtype={"amfi_code": str})[["amfi_code", "aum_crore"]]
    scorecard = scorecard.merge(perf_aum, on="amfi_code", how="left")
    nav_df = pd.read_csv(PROCESSED_DIR / "02_nav_history.csv", dtype={"amfi_code": str})
    nav_df["date"] = pd.to_datetime(nav_df["date"])
    bench_df = pd.read_csv(PROCESSED_DIR / "10_benchmark_indices.csv")
    bench_df["date"] = pd.to_datetime(bench_df["date"])
    tx_df = pd.read_csv(PROCESSED_DIR / "08_investor_transactions.csv", dtype={"amfi_code": str})
    tx_df["transaction_date"] = pd.to_datetime(tx_df["transaction_date"])
    cat_df = pd.read_csv(PROCESSED_DIR / "05_category_inflows.csv")

    pngs = [
        build_page_1(aum_df, sip_df, folio_df),
        build_page_2(scorecard, nav_df, bench_df),
        build_page_3(tx_df),
        build_page_4(sip_df, bench_df, cat_df),
    ]

    # Combine 4 PNGs into Dashboard.pdf
    images = [Image.open(p).convert("RGB") for p in pngs]
    pdf_path = DASHBOARD_DIR / "Dashboard.pdf"
    images[0].save(pdf_path, save_all=True, append_images=images[1:])

    for p in pngs:
        print(f"[OK] Exported {p}")
    print(f"[OK] Exported {pdf_path}")


if __name__ == "__main__":
    main()
