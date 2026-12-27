"""
Bluestock Fintech - Interactive Mutual Fund Analytics Dashboard (Streamlit)
Run locally: streamlit run dashboard/app.py
"""

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="Bluestock Fintech | Mutual Fund Analytics",
    page_icon="📈",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"


@st.cache_data
def load_data():
    aum = pd.read_csv(PROCESSED_DIR / "03_aum_by_fund_house.csv")
    aum["date"] = pd.to_datetime(aum["date"])
    sip = pd.read_csv(PROCESSED_DIR / "04_monthly_sip_inflows.csv")
    cat = pd.read_csv(PROCESSED_DIR / "05_category_inflows.csv")
    folio = pd.read_csv(PROCESSED_DIR / "06_industry_folio_count.csv")
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv", dtype={"amfi_code": str})
    perf_aum = pd.read_csv(PROCESSED_DIR / "07_scheme_performance.csv", dtype={"amfi_code": str})[["amfi_code", "aum_crore"]]
    scorecard = scorecard.merge(perf_aum, on="amfi_code", how="left")
    nav = pd.read_csv(PROCESSED_DIR / "02_nav_history.csv", dtype={"amfi_code": str})
    nav["date"] = pd.to_datetime(nav["date"])
    tx = pd.read_csv(PROCESSED_DIR / "08_investor_transactions.csv", dtype={"amfi_code": str})
    tx["transaction_date"] = pd.to_datetime(tx["transaction_date"])
    bench = pd.read_csv(PROCESSED_DIR / "10_benchmark_indices.csv")
    bench["date"] = pd.to_datetime(bench["date"])
    return aum, sip, cat, folio, scorecard, nav, tx, bench


aum_df, sip_df, cat_df, folio_df, scorecard_df, nav_df, tx_df, bench_df = load_data()

st.sidebar.markdown("## BLUESTOCK FINTECH")
st.sidebar.caption("Mutual Fund Analytics Platform")
page = st.sidebar.radio(
    "Navigate Dashboard",
    [
        "1. Industry Overview",
        "2. Fund Performance",
        "3. Investor Analytics",
        "4. SIP & Market Trends",
    ],
)

if page == "1. Industry Overview":
    st.title("Industry Overview (AMFI 2022–2025)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Industry AUM", "Rs. 81.0L Cr", "Dec 2025")
    c2.metric("Monthly SIP Inflow", "Rs. 31,002 Cr", "+17.2% YoY")
    c3.metric("Total MF Folios", "26.12 Cr", "Up from 13.26 Cr")
    c4.metric("Active Schemes", "1,908", "40 Tracked")

    col1, col2 = st.columns(2)
    with col1:
        aum_tot = aum_df.groupby("date", as_index=False)["aum_lakh_crore"].sum()
        fig = px.line(aum_tot, x="date", y="aum_lakh_crore", markers=True, title="Top 10 AMCs Combined AUM Trend")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        latest_aum = aum_df[aum_df["date"] == aum_df["date"].max()].sort_values("aum_lakh_crore", ascending=True)
        fig = px.bar(latest_aum, x="aum_lakh_crore", y="fund_house", orientation="h", title="Latest AUM by Fund House (Rs. Lakh Cr)")
        st.plotly_chart(fig, use_container_width=True)

elif page == "2. Fund Performance":
    st.title("Fund Performance & Risk Scorecard")
    f1, f2, f3 = st.columns(3)
    houses = f1.multiselect("Fund House", sorted(scorecard_df["fund_house"].unique()), default=sorted(scorecard_df["fund_house"].unique()))
    cats = f2.multiselect("Category", sorted(scorecard_df["sub_category"].unique()), default=sorted(scorecard_df["sub_category"].unique()))
    plans = f3.multiselect("Plan", sorted(scorecard_df["plan"].unique()), default=sorted(scorecard_df["plan"].unique()))

    filtered = scorecard_df[
        scorecard_df["fund_house"].isin(houses)
        & scorecard_df["sub_category"].isin(cats)
        & scorecard_df["plan"].isin(plans)
    ]

    fig_sc = px.scatter(
        filtered, x="cagr_3yr_pct", y="ann_volatility_pct", size="aum_crore",
        color="sub_category", hover_name="scheme_name",
        hover_data=["sharpe_ratio", "alpha_pct", "composite_score"],
        title="Return (3Y CAGR %) vs Risk (Annualised Volatility %)",
    )
    st.plotly_chart(fig_sc, use_container_width=True)

    st.subheader("Sortable Fund Scorecard")
    st.dataframe(
        filtered[[
            "scorecard_rank", "scheme_name", "fund_house", "sub_category", "plan",
            "cagr_3yr_pct", "sharpe_ratio", "alpha_pct", "max_drawdown_pct", "composite_score"
        ]],
        use_container_width=True,
    )

    st.subheader("Drill-Through: Scheme NAV vs NIFTY 100 Benchmark")
    selected_scheme = st.selectbox("Select Scheme", filtered["scheme_name"].tolist())
    sel_code = filtered.loc[filtered["scheme_name"] == selected_scheme, "amfi_code"].iloc[0]
    s_nav = nav_df[nav_df["amfi_code"] == sel_code].sort_values("date").copy()
    s_nav["Indexed"] = s_nav["nav"] / s_nav["nav"].iloc[0] * 100
    n100 = bench_df[bench_df["index_name"] == "NIFTY100"].sort_values("date").copy()
    n100["Indexed"] = n100["close_value"] / n100["close_value"].iloc[0] * 100

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(x=s_nav["date"], y=s_nav["Indexed"], name=selected_scheme))
    fig_line.add_trace(go.Scatter(x=n100["date"], y=n100["Indexed"], name="NIFTY 100", line=dict(dash="dash")))
    fig_line.update_layout(title="Indexed Growth (Base = 100)", yaxis_title="Indexed Value")
    st.plotly_chart(fig_line, use_container_width=True)

elif page == "3. Investor Analytics":
    st.title("Investor Demographics & Transaction Analytics")
    s1, s2, s3 = st.columns(3)
    states = s1.multiselect("State", sorted(tx_df["state"].unique()), default=sorted(tx_df["state"].unique()))
    ages = s2.multiselect("Age Group", ["18-25", "26-35", "36-45", "46-55", "56+"], default=["18-25", "26-35", "36-45", "46-55", "56+"])
    tiers = s3.multiselect("City Tier", ["T30", "B30"], default=["T30", "B30"])

    ftx = tx_df[tx_df["state"].isin(states) & tx_df["age_group"].isin(ages) & tx_df["city_tier"].isin(tiers)].copy()

    c1, c2 = st.columns(2)
    with c1:
        st_amt = ftx.groupby("state", as_index=False)["amount_inr"].sum().sort_values("amount_inr")
        st.plotly_chart(px.bar(st_amt, x="amount_inr", y="state", orientation="h", title="Transaction Amount by State (INR)"), use_container_width=True)
    with c2:
        split = ftx.groupby("transaction_type", as_index=False)["amount_inr"].sum()
        st.plotly_chart(px.pie(split, names="transaction_type", values="amount_inr", hole=0.5, title="SIP vs Lumpsum vs Redemption Split"), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        sip_only = ftx[ftx["transaction_type"] == "SIP"]
        age_avg = sip_only.groupby("age_group", as_index=False)["amount_inr"].mean()
        st.plotly_chart(px.bar(age_avg, x="age_group", y="amount_inr", title="Average SIP Amount by Age Group (INR)"), use_container_width=True)
    with c4:
        ftx["ym"] = ftx["transaction_date"].dt.to_period("M").astype(str)
        mo = ftx.groupby("ym", as_index=False)["amount_inr"].sum().sort_values("ym")
        st.plotly_chart(px.line(mo, x="ym", y="amount_inr", markers=True, title="Monthly Transaction Volume (INR)"), use_container_width=True)

else:
    st.title("SIP & Market Trends")
    n50 = bench_df[bench_df["index_name"] == "NIFTY50"].copy()
    n50["month"] = n50["date"].dt.to_period("M").astype(str)
    n50_mo = n50.groupby("month", as_index=False)["close_value"].last()
    merged = sip_df.merge(n50_mo, on="month", how="inner").sort_values("month")

    fig_dual = go.Figure()
    fig_dual.add_trace(go.Bar(x=merged["month"], y=merged["sip_inflow_crore"], name="SIP Inflow (Rs. Cr)"))
    fig_dual.add_trace(go.Scatter(x=merged["month"], y=merged["close_value"], name="NIFTY 50", yaxis="y2"))
    fig_dual.update_layout(
        title="Monthly SIP Inflows vs NIFTY 50 (2022–2025)",
        yaxis=dict(title="SIP Inflow (Rs. Cr)"),
        yaxis2=dict(title="NIFTY 50", overlaying="y", side="right"),
    )
    st.plotly_chart(fig_dual, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        heat = cat_df.pivot(index="category", columns="month", values="net_inflow_crore")
        st.plotly_chart(px.imshow(heat, color_continuous_scale="RdYlGn", title="Category Net Inflows Heatmap"), use_container_width=True)
    with c2:
        top5 = cat_df.groupby("category", as_index=False)["net_inflow_crore"].sum().sort_values("net_inflow_crore").tail(5)
        st.plotly_chart(px.bar(top5, x="net_inflow_crore", y="category", orientation="h", title="Top 5 Categories by FY25 Net Inflow"), use_container_width=True)
