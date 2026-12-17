
from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="PharmaPulse AI | Commercial Intelligence",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = DATA_DIR / "PharmaPulse.db"

# ---------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------
@st.cache_data
def load_csv(filename):
    path = DATA_DIR / filename
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


@st.cache_data
def load_market_data():
    if not DB_PATH.exists():
        return pd.DataFrame()

    try:
        with sqlite3.connect(DB_PATH) as conn:
            return pd.read_sql_query("""
                SELECT
                    market,
                    SUM(revenue_inr) AS revenue_inr,
                    SUM(units_sold) AS units_sold,
                    SUM(trx_count) AS trx_count
                FROM sales
                GROUP BY market
                ORDER BY revenue_inr DESC
            """, conn)
    except Exception:
        return pd.DataFrame()


monthly = load_csv("monthly_sales.csv")
forecast = load_csv("six_month_sales_forecast.csv")
roi = load_csv("promotional_roi_analysis.csv")
physicians = load_csv("physician_segments.csv")
markets = load_market_data()


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
def find_col(df, possibilities):
    """Find a column using a list of possible names."""
    if df.empty:
        return None

    lookup = {str(c).lower().strip(): c for c in df.columns}

    for name in possibilities:
        if name.lower() in lookup:
            return lookup[name.lower()]

    for col in df.columns:
        normalized = str(col).lower().replace(" ", "_")
        for name in possibilities:
            if name.lower() in normalized:
                return col

    return None


def money_cr(value):
    return f"₹{value / 10_000_000:,.2f} Cr"


def money_lakh(value):
    return f"₹{value / 100_000:,.1f} L"


def section_heading(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def metric_card(label, value, note, icon):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-top">
                <span class="metric-label">{label}</span>
                <span class="metric-icon">{icon}</span>
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, height=350):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#AAB6D3", family="Inter, sans-serif"),
        margin=dict(l=10, r=10, t=35, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hoverlabel=dict(
            bgcolor="#111C35",
            bordercolor="#33466F",
            font_color="#FFFFFF"
        )
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#253451"
    )
    fig.update_yaxes(
        gridcolor="rgba(130,150,190,0.12)",
        zeroline=False
    )
    return fig


def empty_message(message):
    st.info(message)


# ---------------------------------------------------------
# CUSTOM DESIGN SYSTEM
# ---------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --background: #080D1A;
    --panel: #101A2E;
    --panel-light: #14213A;
    --border: rgba(139, 164, 213, 0.15);
    --text: #F3F6FF;
    --muted: #8E9BB8;
    --blue: #579BFF;
    --purple: #9B7BFF;
    --cyan: #54D6E8;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(58, 100, 190, 0.16), transparent 34%),
        radial-gradient(ellipse at 90% 10%, rgba(129, 75, 220, 0.12), transparent 30%),
        #080D1A;
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stToolbar"] {
    right: 1rem;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D172A 0%, #0A1120 100%);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #AAB6D3;
}

[data-testid="stSidebar"] .stRadio label {
    color: #C6D0E5 !important;
    font-weight: 500;
}

[data-testid="stSidebar"] .stRadio > div {
    gap: 0.55rem;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,0.025);
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 9px 12px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(87,155,255,0.10);
    border-color: rgba(87,155,255,0.25);
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #F4F7FF !important;
}

.hero {
    padding: 28px 30px;
    border: 1px solid rgba(119,151,220,0.20);
    border-radius: 20px;
    background:
        radial-gradient(circle at 85% 20%, rgba(125,95,255,0.24), transparent 30%),
        linear-gradient(115deg, #142544 0%, #101B32 55%, #171A39 100%);
    margin-bottom: 26px;
    box-shadow: 0 18px 55px rgba(0,0,0,0.20);
}

.hero-eyebrow {
    color: #8FB9FF;
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 800;
    margin-bottom: 10px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(27px, 3vw, 38px);
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -1.3px;
    margin-bottom: 8px;
}

.hero-description {
    color: #AAB9D6;
    font-size: 14px;
    max-width: 700px;
    line-height: 1.7;
}

.status-pill {
    display: inline-block;
    padding: 6px 11px;
    border-radius: 30px;
    background: rgba(76,211,165,0.10);
    border: 1px solid rgba(76,211,165,0.25);
    color: #72E2B9;
    font-size: 11px;
    font-weight: 700;
    margin-top: 14px;
}

.section-title {
    font-family: 'Space Grotesk', sans-serif;
    color: #F0F4FF;
    font-size: 21px;
    font-weight: 700;
    margin: 28px 0 4px 0;
}

.section-subtitle {
    color: #8291B0;
    font-size: 12px;
    margin-bottom: 17px;
}

.metric-card {
    background: linear-gradient(145deg, rgba(22,36,62,0.96), rgba(14,24,43,0.96));
    border: 1px solid rgba(139,164,213,0.16);
    border-radius: 16px;
    padding: 19px 20px;
    min-height: 132px;
    box-shadow: 0 12px 30px rgba(0,0,0,0.13);
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.metric-card:hover {
    transform: translateY(-3px);
    border-color: rgba(87,155,255,0.48);
}

.metric-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.metric-label {
    color: #9BAAC8;
    font-size: 12px;
    font-weight: 600;
}

.metric-icon {
    background: rgba(87,155,255,0.13);
    border-radius: 10px;
    padding: 7px 9px;
    font-size: 16px;
}

.metric-value {
    color: #F5F7FF;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    margin-top: 12px;
    letter-spacing: -0.7px;
}

.metric-note {
    color: #7E8EAD;
    font-size: 11px;
    margin-top: 4px;
}

.insight-card {
    background: linear-gradient(110deg, rgba(49,89,160,0.20), rgba(114,79,194,0.13));
    border: 1px solid rgba(117,147,225,0.23);
    border-radius: 15px;
    padding: 17px 20px;
    color: #D9E4FF;
    line-height: 1.65;
    font-size: 13px;
    margin: 10px 0 18px 0;
}

.insight-label {
    color: #91B9FF;
    font-weight: 800;
    font-size: 10px;
    letter-spacing: 1.5px;
    margin-bottom: 7px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

.stSelectbox label, .stMultiSelect label {
    color: #AAB6D3 !important;
}

hr {
    border-color: rgba(139,164,213,0.13);
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .hero {
        padding: 22px;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="padding: 4px 5px 22px 5px;">
        <div style="font-size:11px;letter-spacing:2px;color:#7FAEFF;font-weight:800;">
            MEDICAL COMMERCIAL INTELLIGENCE
        </div>
        <div style="font-family:Space Grotesk;font-size:25px;font-weight:700;color:#F4F7FF;margin-top:8px;">
            💊 PharmaPulse
        </div>
        <div style="font-size:11px;color:#8291B0;margin-top:4px;">
            AI-powered analytics platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**WORKSPACE**")

    page = st.radio(
        "Navigation",
        [
            "Executive Overview",
            "Brand Intelligence",
            "Market Analytics",
            "Physician Insights",
            "Marketing Intelligence",
            "Sales Forecasting"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("""
    <div style="font-size:10px;color:#71819F;line-height:1.8;">
        <b style="color:#AAB8D4;">PROJECT ENVIRONMENT</b><br>
        MediCore Pharmaceuticals<br>
        Synthetic demonstration data<br>
        <span style="color:#5DDBAD;">●</span> Analytics workspace active
    </div>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
page_descriptions = {
    "Executive Overview": "A consolidated view of commercial performance, brand trends and forward-looking indicators.",
    "Brand Intelligence": "Explore product-level revenue performance and compare brand contribution.",
    "Market Analytics": "Understand how commercial performance varies across geographic markets.",
    "Physician Insights": "Explore physician segments and prescription behaviour.",
    "Marketing Intelligence": "Evaluate promotional investment patterns and modelled revenue associations.",
    "Sales Forecasting": "Review historical trends, forecast outputs and baseline model performance."
}

st.markdown(
    f"""
    <div class="hero">
        <div class="hero-eyebrow">MEDICORE PHARMACEUTICALS · ANALYTICS SUITE</div>
        <div class="hero-title">{page}</div>
        <div class="hero-description">{page_descriptions[page]}</div>
        <div class="status-pill">● LIVE ANALYTICS WORKSPACE</div>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# EXECUTIVE OVERVIEW
# ---------------------------------------------------------
if page == "Executive Overview":

    revenue_col = find_col(monthly, ["revenue_inr", "revenue", "total_revenue"])
    brand_col = find_col(monthly, ["brand_name", "brand"])
    month_col = find_col(monthly, ["month", "date", "month_start"])

    forecast_col = find_col(
        forecast,
        ["forecast_revenue_inr", "forecast_revenue", "predicted_revenue", "revenue_inr"]
    )

    total_revenue = monthly[revenue_col].sum() if revenue_col else 0
    forecast_total = forecast[forecast_col].sum() if forecast_col else 0
    brand_count = monthly[brand_col].nunique() if brand_col else 0
    month_count = monthly[month_col].nunique() if month_col else 0

    section_heading("Commercial performance", "Key indicators across the simulated portfolio.")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        metric_card("Historical revenue", money_cr(total_revenue), "Across available sales history", "₹")
    with k2:
        metric_card("Forecast revenue", money_cr(forecast_total), "Six-month forecast output", "↗")
    with k3:
        metric_card("Active brands", str(brand_count), "Brands represented in the dataset", "◈")
    with k4:
        metric_card("Historical periods", str(month_count), "Monthly observations", "◷")

    st.markdown("")
    left, right = st.columns([1.65, 1])


    with left:
        section_heading(
            "Brand growth comparison",
            "Indexed revenue performance · First month = 100"
        )

        if not monthly.empty and revenue_col and month_col and brand_col:
            chart_df = monthly.copy()

            chart_df[month_col] = pd.to_datetime(
                chart_df[month_col], errors="coerce"
            )
            chart_df[revenue_col] = pd.to_numeric(
                chart_df[revenue_col], errors="coerce"
            )

            chart_df = chart_df.dropna(
                subset=[month_col, revenue_col, brand_col]
            )

            chart_df = chart_df.sort_values([brand_col, month_col])

            chart_df["Revenue Index"] = (
                chart_df[revenue_col]
                / chart_df.groupby(brand_col)[revenue_col].transform("first")
            ) * 100

            fig = px.line(
                chart_df,
                x=month_col,
                y="Revenue Index",
                color=brand_col,
                markers=True,
                color_discrete_sequence=[
                    "#579BFF",
                    "#A58AFF",
                    "#54D6E8",
                    "#F3B86B",
                    "#68D6A8"
                ],
                hover_data={
                    "Revenue Index": ":.1f",
                    month_col: True
                }
            )

            fig.update_traces(
                line=dict(width=2.8),
                marker=dict(size=5)
            )

            fig.add_hline(
                y=100,
                line_dash="dot",
                line_color="#71819F",
                opacity=0.6,
                annotation_text="Baseline",
                annotation_position="bottom right"
            )

            fig = style_chart(fig, 380)

            fig.update_layout(
                xaxis_title="",
                yaxis_title="Revenue Index",
                hovermode="x unified",
                legend_title_text="Brand"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            empty_message("Brand growth data is unavailable.")

        if not monthly.empty and revenue_col and month_col:
            chart_df = monthly.copy()
            chart_df[month_col] = pd.to_datetime(chart_df[month_col], errors="coerce")
            chart_df = chart_df.dropna(subset=[month_col])

            if brand_col:
                fig = px.line(
                    chart_df.sort_values(month_col),
                    x=month_col,
                    y=revenue_col,
                    color=brand_col,
                    markers=False,
                    color_discrete_sequence=["#579BFF", "#A58AFF", "#54D6E8", "#F3B86B", "#68D6A8"]
                )
            else:
                trend = chart_df.groupby(month_col, as_index=False)[revenue_col].sum()
                fig = px.area(trend, x=month_col, y=revenue_col)

            fig.update_traces(line=dict(width=2.5))
            fig = style_chart(fig, 380)
            fig.update_layout(yaxis_title="Revenue (INR)", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_message("Monthly sales data is unavailable or missing expected columns.")


    with right:
        section_heading(
            "Portfolio contribution",
            "Share of historical revenue by brand."
        )

        if not monthly.empty and revenue_col and brand_col:
            contribution = (
                monthly.groupby(brand_col, as_index=False)[revenue_col]
                .sum()
                .sort_values(revenue_col, ascending=False)
            )

            contribution["Share"] = (
                contribution[revenue_col]
                / contribution[revenue_col].sum()
                * 100
            )

            fig = px.pie(
                contribution,
                names=brand_col,
                values=revenue_col,
                hole=0.76,
                color_discrete_sequence=[
                    "#579BFF",
                    "#A58AFF",
                    "#54D6E8",
                    "#F3B86B",
                    "#68D6A8"
                ],
                custom_data=["Share"]
            )

            fig.update_traces(
                textinfo="none",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Revenue: ₹%{value:,.0f}<br>"
                    "Portfolio share: %{customdata[0]:.1f}%"
                    "<extra></extra>"
                ),
                marker=dict(
                    line=dict(color="#101A2E", width=3)
                )
            )

            fig.add_annotation(
                text=(
                    "<b>5</b><br>"
                    "<span style='font-size:11px;color:#8E9BB8'>BRANDS</span>"
                ),
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=25, color="#F4F7FF")
            )

            fig = style_chart(fig, 340)

            fig.update_layout(
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.15,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=10),
                    title_text=""
                ),
                margin=dict(l=10, r=10, t=15, b=55)
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            empty_message("Brand contribution data is unavailable.")

    st.markdown("""
    <div class="insight-card">
        <div class="insight-label">ANALYTICS NOTE</div>
        This workspace combines historical sales, physician segmentation, promotional
        analysis and baseline forecasting. All company and market data in this
        demonstration are synthetic.
    </div>
    """, unsafe_allow_html=True)


    # ---------------------------------------------------------
    # COMMERCIAL INTELLIGENCE BRIEFING
    # ---------------------------------------------------------
    section_heading(
        "AI Commercial Intelligence",
        "Automatically generated observations from the available analytics."
    )

    insights = []

    # 1. Leading brand by historical revenue
    if not monthly.empty and revenue_col and brand_col:
        brand_totals = monthly.groupby(brand_col)[revenue_col].sum()
        leading_brand = brand_totals.idxmax()
        leading_revenue = brand_totals.max()

        insights.append((
            "🏆",
            "Leading brand",
            f"{leading_brand} leads the portfolio with {money_cr(leading_revenue)} in historical revenue."
        ))

        # 2. Relative growth leader
        if month_col:
            growth_data = monthly.copy()
            growth_data[month_col] = pd.to_datetime(
                growth_data[month_col], errors="coerce"
            )
            growth_data = growth_data.dropna(subset=[month_col])
            growth_data = growth_data.sort_values(month_col)

            growth_data = growth_data.groupby(brand_col).agg(
                first_revenue=(revenue_col, "first"),
                latest_revenue=(revenue_col, "last")
            )

            growth_data = growth_data[
                growth_data["first_revenue"] > 0
            ]

            if not growth_data.empty:
                growth_data["growth_pct"] = (
                    (growth_data["latest_revenue"] /
                     growth_data["first_revenue"]) - 1
                ) * 100

                growth_brand = growth_data["growth_pct"].idxmax()
                growth_value = growth_data.loc[growth_brand, "growth_pct"]

                insights.append((
                    "📈",
                    "Relative growth leader",
                    f"{growth_brand} recorded the strongest first-to-last-month revenue change ({growth_value:+.1f}%)."
                ))

    # 3. Top-performing market
    if not markets.empty:
        market_revenue_col = find_col(
            markets, ["revenue_inr", "revenue"]
        )
        market_name_col = find_col(
            markets, ["market", "city", "region"]
        )

        if market_revenue_col and market_name_col:
            top_market = markets.loc[
                markets[market_revenue_col].idxmax()
            ]

            insights.append((
                "📍",
                "Top-performing market",
                f"{top_market[market_name_col]} has the highest recorded market revenue at {money_cr(top_market[market_revenue_col])}."
            ))

    # 4. Marketing channel signal
    if not roi.empty:
        channel_col = find_col(
            roi, ["channel", "marketing_channel"]
        )
        association_col = find_col(
            roi,
            ["estimated_revenue_association_inr",
             "revenue_association_inr", "estimated_revenue"]
        )

        if channel_col and association_col:
            best_channel = roi.loc[
                roi[association_col].idxmax()
            ]

            insights.append((
                "📣",
                "Marketing model signal",
                f"{best_channel[channel_col]} has the highest estimated revenue association ({money_cr(best_channel[association_col])}) in the current model."
            ))

    # Display insight cards
    if insights:
        for icon, title, description in insights:
            st.markdown(
                f"""
                <div class="insight-card">
                    <div class="insight-label">{icon} &nbsp; {title.upper()}</div>
                    {description}
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        empty_message("Not enough data to generate commercial insights.")


    section_heading("Brand performance snapshot")
    if not monthly.empty and revenue_col and brand_col:
        summary = monthly.groupby(brand_col, as_index=False)[revenue_col].sum()
        summary = summary.sort_values(revenue_col, ascending=False)
        summary["Revenue (INR Cr)"] = (summary[revenue_col] / 10_000_000).round(2)
        st.dataframe(
            summary[[brand_col, "Revenue (INR Cr)"]].rename(columns={brand_col: "Brand"}),
            use_container_width=True,
            hide_index=True
        )


# ---------------------------------------------------------
# BRAND INTELLIGENCE
# ---------------------------------------------------------
elif page == "Brand Intelligence":

    revenue_col = find_col(monthly, ["revenue_inr", "revenue", "total_revenue"])
    brand_col = find_col(monthly, ["brand_name", "brand"])
    month_col = find_col(monthly, ["month", "date", "month_start"])

    if not monthly.empty and revenue_col and brand_col:

        # BRAND PORTFOLIO COMPARISON
        portfolio = (
            monthly.groupby(brand_col, as_index=False)[revenue_col]
            .sum()
            .sort_values(revenue_col, ascending=False)
        )

        portfolio["Revenue Share (%)"] = (
            portfolio[revenue_col] / portfolio[revenue_col].sum() * 100
        )

        portfolio["Revenue (INR Cr)"] = (
            portfolio[revenue_col] / 10_000_000
        ).round(2)

        section_heading(
            "Portfolio performance",
            "Revenue ranking and contribution across all five brands."
        )

        p1, p2, p3 = st.columns(3)

        with p1:
            metric_card(
                "Leading brand",
                str(portfolio.iloc[0][brand_col]),
                "Highest historical revenue",
                "🏆"
            )

        with p2:
            metric_card(
                "Portfolio brands",
                str(len(portfolio)),
                "Brands in the dataset",
                "◈"
            )

        with p3:
            metric_card(
                "Top brand contribution",
                f"{portfolio.iloc[0]['Revenue Share (%)']:.1f}%",
                "Share of total portfolio revenue",
                "↗"
            )

        left_chart, right_chart = st.columns([1.5, 1])

        with left_chart:
            fig = px.bar(
                portfolio.sort_values(revenue_col),
                x="Revenue (INR Cr)",
                y=brand_col,
                orientation="h",
                text="Revenue (INR Cr)",
                color="Revenue (INR Cr)",
                color_continuous_scale=["#263D67", "#579BFF", "#A58AFF"]
            )

            fig.update_traces(
                texttemplate="₹%{text:.2f} Cr",
                textposition="inside",
                insidetextanchor="end",
                textfont=dict(color="white", size=12),
                cliponaxis=False
            )

            fig = style_chart(fig, 350)
            fig.update_layout(
                title="Brand revenue ranking",
                xaxis_title="Revenue (INR Cr)",
                yaxis_title="",
                coloraxis_showscale=False
            )

            st.plotly_chart(fig, use_container_width=True)


        with right_chart:
            st.markdown(
                '<div class="chart-heading">Revenue contribution</div>',
                unsafe_allow_html=True
            )

            fig = px.pie(
                portfolio,
                names=brand_col,
                values="Revenue Share (%)",
                hole=0.68,
                color_discrete_sequence=[
                    "#579BFF",
                    "#A58AFF",
                    "#54D6E8",
                    "#F3B86B",
                    "#68D6A8"
                ]
            )

            fig.update_traces(
                textinfo="percent",
                textposition="outside",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Portfolio share: %{value:.1f}%"
                    "<extra></extra>"
                ),
                marker=dict(
                    line=dict(color="#101A2E", width=3)
                )
            )

            fig = style_chart(fig, 350)

            fig.update_layout(
                showlegend=True,
                title=None,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.22,
                    xanchor="center",
                    x=0.5,
                    title_text="",
                    font=dict(size=11)
                ),
                margin=dict(l=20, r=20, t=20, b=75)
            )

            st.plotly_chart(fig, width="stretch")


        st.dataframe(
            portfolio[[brand_col, "Revenue (INR Cr)", "Revenue Share (%)"]]
            .rename(columns={brand_col: "Brand"}),
            use_container_width=True,
            hide_index=True
        )

        section_heading("Brand portfolio", "Compare revenue contribution across products.")

        brand_summary = monthly.groupby(brand_col, as_index=False)[revenue_col].sum()
        brand_summary = brand_summary.sort_values(revenue_col, ascending=False)

        selected_brand = st.selectbox("Select a brand", brand_summary[brand_col].tolist())
        brand_data = monthly[monthly[brand_col] == selected_brand].copy()


        # DYNAMIC BRAND PERFORMANCE INSIGHTS
        brand_revenue = brand_data[revenue_col].sum()
        portfolio_revenue = monthly[revenue_col].sum()

        brand_share = (
            brand_revenue / portfolio_revenue * 100
            if portfolio_revenue > 0 else 0
        )

        monthly_average = brand_data[revenue_col].mean()

        brand_data = brand_data.sort_values(month_col)

        first_revenue = brand_data[revenue_col].iloc[0]
        latest_revenue = brand_data[revenue_col].iloc[-1]

        revenue_change = (
            (latest_revenue / first_revenue - 1) * 100
            if first_revenue > 0 else 0
        )

        portfolio_average = (
            monthly.groupby([month_col, brand_col])[revenue_col]
            .sum()
            .mean()
        )

        section_heading(
            f"{selected_brand} | Performance intelligence",
            "A dynamic commercial performance summary for the selected brand."
        )

        i1, i2, i3, i4 = st.columns(4)

        with i1:
            metric_card(
                "Portfolio contribution",
                f"{brand_share:.1f}%",
                "Share of historical revenue",
                "◈"
            )

        with i2:
            metric_card(
                "Monthly average",
                money_lakh(monthly_average),
                "Average monthly revenue",
                "₹"
            )

        with i3:
            metric_card(
                "Revenue change",
                f"{revenue_change:+.1f}%",
                "First month to latest month",
                "↗"
            )

        with i4:
            metric_card(
                "Latest revenue",
                money_cr(latest_revenue),
                "Most recent recorded month",
                "◷"
            )

        if monthly_average >= portfolio_average:
            st.success(
                f"{selected_brand} is performing at or above the average "
                "monthly revenue of the overall brand portfolio."
            )
        else:
            st.info(
                f"{selected_brand} is currently below the portfolio's "
                "average monthly revenue. Consider reviewing its market "
                "and promotional performance."
            )

        if month_col:
            brand_data[month_col] = pd.to_datetime(brand_data[month_col], errors="coerce")
            fig = px.area(
                brand_data.sort_values(month_col),
                x=month_col,
                y=revenue_col,
                color_discrete_sequence=["#579BFF"]
            )
            fig.update_traces(line=dict(width=2.5), fill="tozeroy")
            fig = style_chart(fig, 400)
            fig.update_layout(title=f"{selected_brand} · Monthly revenue", xaxis_title="", yaxis_title="Revenue (INR)")
            st.plotly_chart(fig, use_container_width=True)

        section_heading("Brand ranking")
        brand_summary["Revenue (INR Cr)"] = (brand_summary[revenue_col] / 10_000_000).round(2)
        st.dataframe(
            brand_summary[[brand_col, "Revenue (INR Cr)"]].rename(columns={brand_col: "Brand"}),
            use_container_width=True,
            hide_index=True
        )
    else:
        empty_message("Brand analytics needs monthly sales data with brand and revenue columns.")


# ---------------------------------------------------------
# MARKET ANALYTICS
# ---------------------------------------------------------
elif page == "Market Analytics":

    section_heading("Geographic performance", "Compare revenue across the simulated markets.")

    if not markets.empty:
        market_revenue = find_col(markets, ["revenue_inr", "revenue"])
        market_name = find_col(markets, ["market", "city", "region"])

        if market_revenue and market_name:
            top_market = markets.iloc[0]
            total_market_revenue = markets[market_revenue].sum()

            a, b, c = st.columns(3)
            with a:
                metric_card("Markets analysed", str(len(markets)), "Geographic coverage", "◎")
            with b:
                metric_card("Top market", str(top_market[market_name]), "Highest historical revenue", "⌖")
            with c:
                metric_card("Total market revenue", money_cr(total_market_revenue), "Across all markets", "₹")

            market_chart = markets.sort_values(
                market_revenue, ascending=True
            ).copy()

            market_chart["revenue_cr"] = (
                    market_chart[market_revenue] / 10_000_000
            )

            fig = px.bar(
                market_chart,
                x=market_revenue,
                y=market_name,
                orientation="h",
                color=market_revenue,
                color_continuous_scale=[
                    "#263D67",
                    "#579BFF",
                    "#A58AFF"
                ],
                custom_data=["revenue_cr"]
            )

            fig.update_traces(
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Revenue: ₹%{customdata[0]:.2f} Cr"
                    "<extra></extra>"
                ),
                marker_line_width=0
            )

            fig = style_chart(fig, 470)

            fig.update_layout(
                title="Revenue by market",
                xaxis_title="Revenue (INR)",
                yaxis_title="",
                coloraxis_showscale=False
            )

            st.plotly_chart(fig, width="stretch")


            # INDIVIDUAL MARKET INTELLIGENCE
            section_heading(
                "Individual market intelligence",
                "Select a geography to explore its commercial performance."
            )

            selected_market = st.selectbox(
                "Select a market",
                sorted(markets[market_name].dropna().unique()),
                key="market_intelligence_selector"
            )

            selected_market_data = markets[
                markets[market_name] == selected_market
            ].iloc[0]

            selected_revenue = selected_market_data[market_revenue]
            selected_share = (
                selected_revenue / total_market_revenue * 100
                if total_market_revenue > 0 else 0
            )

            selected_units = selected_market_data.get("units_sold", 0)
            selected_trx = selected_market_data.get("trx_count", 0)

            market_rank = (
                markets[market_revenue]
                .rank(ascending=False, method="min")
                .loc[selected_market_data.name]
            )

            m1, m2, m3, m4 = st.columns(4)

            with m1:
                metric_card(
                    "Market revenue",
                    money_cr(selected_revenue),
                    "Total historical revenue",
                    "₹"
                )

            with m2:
                metric_card(
                    "Revenue contribution",
                    f"{selected_share:.2f}%",
                    "Share across all markets",
                    "◈"
                )

            with m3:
                metric_card(
                    "Units sold",
                    f"{selected_units:,.0f}",
                    "Total units",
                    "▦"
                )

            with m4:
                metric_card(
                    "Prescriptions",
                    f"{selected_trx:,.0f}",
                    "Total prescriptions (TRx)",
                    "✚"
                )

            st.info(
                f"{selected_market} ranks #{int(market_rank)} "
                f"out of {len(markets)} markets by historical revenue."
            )


            # MONTHLY MARKET REVENUE TREND
            section_heading(
                "Monthly revenue trend",
                f"Track {selected_market}'s revenue performance over 24 months."
            )

            market_trends_path = (
                BASE_DIR / "data" / "processed" / "market_monthly_revenue.csv"
            )

            if market_trends_path.exists():
                monthly_markets = pd.read_csv(market_trends_path)

                monthly_markets["month"] = pd.to_datetime(
                    monthly_markets["month"], errors="coerce"
                )

                selected_trend = monthly_markets[
                    monthly_markets["market"] == selected_market
                ].copy()

                selected_trend = selected_trend.dropna(
                    subset=["month", "revenue_inr"]
                ).sort_values("month")

                if not selected_trend.empty:
                    fig = px.area(
                        selected_trend,
                        x="month",
                        y="revenue_inr",
                        markers=True,
                        color_discrete_sequence=["#579BFF"]
                    )

                    fig.update_traces(
                        line=dict(width=3),
                        fill="tozeroy",
                        hovertemplate=(
                            "<b>%{x|%b %Y}</b><br>"
                            "Revenue: ₹%{y:,.0f}"
                            "<extra></extra>"
                        )
                    )

                    fig = style_chart(fig, height=390)

                    fig.update_layout(
                        title=f"{selected_market} | Monthly revenue",
                        xaxis_title="Month",
                        yaxis_title="Revenue (INR)",
                        showlegend=False
                    )

                    st.plotly_chart(fig, width="stretch")

                else:
                    empty_message(
                        "No monthly revenue records found for this market."
                    )
            else:
                empty_message(
                    "Monthly market revenue dataset could not be found."
                )


            # CLEAN MARKET PERFORMANCE TABLE
            display = markets[[market_name, market_revenue]].copy()

            display["Revenue (₹ Cr)"] = (
                    display[market_revenue] / 10_000_000
            ).map(lambda x: f"₹{x:,.2f} Cr")

            display["Revenue Share (%)"] = (
                    display[market_revenue] / total_market_revenue * 100
            ).map(lambda x: f"{x:.2f}%")

            if "units_sold" in markets.columns:
                display["Units Sold"] = markets["units_sold"].map(
                    lambda x: f"{x:,.0f}"
                )

            if "trx_count" in markets.columns:
                display["Prescriptions"] = markets["trx_count"].map(
                    lambda x: f"{x:,.0f}"
                )

            display = display.drop(columns=[market_revenue])

            display = display.rename(
                columns={market_name: "Market"}
            )

            st.dataframe(
                display,
                width="stretch",
                hide_index=True
            )

        else:
            empty_message("Market data was found, but expected columns were not available.")
    else:
        empty_message("Market data could not be loaded from the SQLite database. Check that PharmaPulse.db exists and contains the sales table.")


# ---------------------------------------------------------
# PHYSICIAN INSIGHTS
# ---------------------------------------------------------

elif page == "Physician Insights":

    section_heading(
        "Physician intelligence",
        "Understand physician segments, prescription behaviour and commercial opportunities."
    )

    if not physicians.empty:

        cluster_col = find_col(
            physicians,
            ["cluster", "segment", "cluster_label"]
        )

        if cluster_col:

            physician_data = physicians.copy()

            # Identify useful analytical columns
            trx_col = find_col(
                physician_data,
                ["avg_monthly_trx", "total_prescriptions", "trx_count"]
            )

            nrx_col = find_col(
                physician_data,
                ["avg_monthly_nrx", "total_new_prescriptions", "nrx_count"]
            )

            experience_col = find_col(
                physician_data,
                ["experience_years"]
            )

            # Create meaningful segment labels based on prescription volume
            if trx_col:
                segment_order = (
                    physician_data.groupby(cluster_col)[trx_col]
                    .mean()
                    .sort_values()
                    .index.tolist()
                )
            else:
                segment_order = sorted(
                    physician_data[cluster_col].dropna().unique(),
                    key=str
                )

            segment_names = {}

            if len(segment_order) == 2:
                segment_names[segment_order[0]] = "Developing Prescribers"
                segment_names[segment_order[1]] = "High-Volume Prescribers"
            else:
                for i, segment in enumerate(segment_order):
                    segment_names[segment] = f"Physician Segment {i + 1}"

            physician_data["Segment Name"] = (
                physician_data[cluster_col].map(segment_names)
            )

            # Segment counts
            cluster_counts = (
                physician_data["Segment Name"]
                .value_counts()
                .rename_axis("Segment")
                .reset_index(name="Physicians")
            )

            total_physicians = len(physician_data)
            number_segments = physician_data["Segment Name"].nunique()

            largest_segment = cluster_counts.iloc[0]

            # KPI cards
            a, b, c = st.columns(3)

            with a:
                metric_card(
                    "Physicians analysed",
                    f"{total_physicians:,}",
                    "Synthetic physician records",
                    "♙"
                )

            with b:
                metric_card(
                    "Segments identified",
                    str(number_segments),
                    "K-Means clustering output",
                    "◉"
                )

            with c:
                metric_card(
                    "Largest segment",
                    largest_segment["Segment"],
                    f'{largest_segment["Physicians"]:,} physicians',
                    "✦"
                )

            # Segment distribution charts
            left, right = st.columns(2)

            with left:
                fig = px.pie(
                    cluster_counts,
                    names="Segment",
                    values="Physicians",
                    hole=0.68,
                    color_discrete_sequence=[
                        "#579BFF",
                        "#A58AFF",
                        "#54D6E8",
                        "#F3B86B"
                    ]
                )

                fig = style_chart(fig, 370)
                fig.update_layout(
                    title="Physician segment distribution"
                )

                st.plotly_chart(fig, width="stretch")

            with right:
                fig = px.bar(
                    cluster_counts,
                    x="Segment",
                    y="Physicians",
                    color="Segment",
                    text="Physicians",
                    color_discrete_sequence=[
                        "#579BFF",
                        "#A58AFF",
                        "#54D6E8"
                    ]
                )

                fig = style_chart(fig, 370)
                fig.update_layout(
                    title="Physician population by segment",
                    showlegend=False
                )

                st.plotly_chart(fig, width="stretch")

            # Segment profile
            section_heading(
                "Segment performance profile",
                "Compare prescription behaviour and physician characteristics."
            )

            profile_columns = [
                col for col in [
                    trx_col,
                    nrx_col,
                    "nrx_percentage",
                    experience_col,
                    "active_months"
                ]
                if col and col in physician_data.columns
            ]

            if profile_columns:

                profile = (
                    physician_data
                    .groupby("Segment Name")[profile_columns]
                    .mean()
                    .round(2)
                    .reset_index()
                )

                profile = profile.rename(columns={
                    trx_col: "Average Monthly TRx",
                    nrx_col: "Average Monthly NRx",
                    "nrx_percentage": "New Prescription %",
                    experience_col: "Experience (Years)",
                    "active_months": "Active Months"
                })

                st.dataframe(
                    profile,
                    width="stretch",
                    hide_index=True
                )

            # Business interpretation
            section_heading("Commercial insights")

            if len(segment_order) == 2 and trx_col:

                low_cluster = segment_order[0]
                high_cluster = segment_order[1]

                low_data = physician_data[
                    physician_data[cluster_col] == low_cluster
                ]

                high_data = physician_data[
                    physician_data[cluster_col] == high_cluster
                ]

                low_avg = low_data[trx_col].mean()
                high_avg = high_data[trx_col].mean()

                st.info(
                    f"High-Volume Prescribers generate an average of "
                    f"{high_avg:.2f} monthly prescriptions, compared with "
                    f"{low_avg:.2f} for Developing Prescribers."
                )

                insight_left, insight_right = st.columns(2)

                with insight_left:
                    st.markdown("**Developing Prescribers**")
                    st.write(
                        f"Population: {len(low_data):,} physicians"
                    )
                    st.write(
                        "Opportunity: Strengthen product awareness "
                        "and educational engagement."
                    )

                with insight_right:
                    st.markdown("**High-Volume Prescribers**")
                    st.write(
                        f"Population: {len(high_data):,} physicians"
                    )
                    st.write(
                        "Opportunity: Prioritise relationship management "
                        "and understand their prescription preferences."
                    )

            st.caption(
                "Segmentation is based on synthetic physician data. "
                "These labels describe prescription volume, not clinical quality."
            )

        else:
            empty_message(
                "The physician dataset does not contain a recognised cluster column."
            )

    else:
        empty_message(
            "Physician segmentation data is not available. "
            "Check physician_segments.csv."
        )





# ---------------------------------------------------------
# MARKETING INTELLIGENCE
# ---------------------------------------------------------
elif page == "Marketing Intelligence":

    section_heading(
        "Marketing intelligence",
        "Evaluate promotional investment, channel-level performance and modelled revenue associations."
    )

    if not roi.empty:

        channel_col = find_col(
            roi,
            ["channel", "marketing_channel"]
        )

        spend_col = find_col(
            roi,
            ["total_spend_inr", "spend_inr", "total_spend"]
        )

        association_col = find_col(
            roi,
            [
                "estimated_revenue_association_inr",
                "revenue_association_inr",
                "estimated_revenue"
            ]
        )

        coefficient_col = find_col(
            roi,
            ["coefficient", "model_coefficient", "channel_coefficient"]
        )

        spend_share_col = find_col(
            roi,
            ["spend_share_pct", "spend_share", "spend_percentage"]
        )

        if channel_col:

            marketing_data = roi.copy()

            # Ensure numerical values are usable
            for col in [spend_col, association_col, coefficient_col, spend_share_col]:
                if col:
                    marketing_data[col] = pd.to_numeric(
                        marketing_data[col],
                        errors="coerce"
                    ).fillna(0)

            # Calculate spend contribution if not already available
            if spend_col:
                total_spend = marketing_data[spend_col].sum()

                if spend_share_col:
                    marketing_data["Spend Share (%)"] = marketing_data[spend_share_col]
                else:
                    marketing_data["Spend Share (%)"] = (
                        marketing_data[spend_col] / total_spend * 100
                        if total_spend > 0 else 0
                    )

            # Calculate total modelled association
            total_association = (
                marketing_data[association_col].sum()
                if association_col else 0
            )

            # KPI CARDS
            kpi_columns = st.columns(3)

            with kpi_columns[0]:
                metric_card(
                    "Total promotional spend",
                    money_cr(total_spend) if spend_col else "N/A",
                    "Investment across all channels",
                    "₹"
                )

            with kpi_columns[1]:
                metric_card(
                    "Modelled revenue association",
                    money_cr(total_association) if association_col else "N/A",
                    "Descriptive model estimate",
                    "↗"
                )

            with kpi_columns[2]:
                metric_card(
                    "Channels analysed",
                    str(marketing_data[channel_col].nunique()),
                    "Promotional channels",
                    "◉"
                )

            # CHANNEL INVESTMENT ANALYSIS
            section_heading(
                "Channel investment analysis",
                "Understand how promotional spending is distributed across channels."
            )

            left, right = st.columns(2)

            with left:

                if spend_col:

                    spend_ranking = marketing_data.sort_values(
                        spend_col,
                        ascending=False
                    )

                    fig = px.bar(
                        spend_ranking,
                        x=channel_col,
                        y=spend_col,
                        color=channel_col,
                        text=spend_col,
                        color_discrete_sequence=[
                            "#579BFF",
                            "#A58AFF",
                            "#54D6E8",
                            "#F3B86B"
                        ]
                    )

                    fig = style_chart(fig, 370)

                    fig.update_layout(
                        title="Promotional spend by channel",
                        xaxis_title="",
                        yaxis_title="Spend (INR)",
                        showlegend=False
                    )

                    fig.update_traces(
                        texttemplate="₹%{y:,.0f}",
                        textposition="outside"
                    )

                    st.plotly_chart(fig, width="stretch")

                else:
                    empty_message("Promotional spend data is unavailable.")

            with right:

                if spend_col:

                    fig = px.pie(
                        marketing_data,
                        names=channel_col,
                        values=spend_col,
                        hole=0.68,
                        color_discrete_sequence=[
                            "#579BFF",
                            "#A58AFF",
                            "#54D6E8",
                            "#F3B86B"
                        ]
                    )

                    fig = style_chart(fig, 370)

                    fig.update_layout(
                        title="Channel investment contribution"
                    )

                    fig.update_traces(
                        textposition="inside",
                        textinfo="percent+label"
                    )

                    st.plotly_chart(fig, width="stretch")

                else:
                    empty_message("Channel investment contribution is unavailable.")

            # MODELLED REVENUE ASSOCIATION
            section_heading(
                "Channel effectiveness analysis",
                "Compare estimated revenue associations from the promotional model."
            )

            if association_col:

                association_ranking = marketing_data.sort_values(
                    association_col,
                    ascending=False
                )

                fig = px.bar(
                    association_ranking,
                    x=channel_col,
                    y=association_col,
                    color=channel_col,
                    text=association_col,
                    color_discrete_sequence=[
                        "#A58AFF",
                        "#579BFF",
                        "#54D6E8",
                        "#F3B86B"
                    ]
                )

                fig = style_chart(fig, 400)

                fig.update_layout(
                    title="Estimated revenue association by channel",
                    xaxis_title="",
                    yaxis_title="Estimated association (INR)",
                    showlegend=False
                )

                fig.update_traces(
                    texttemplate="₹%{y:,.0f}",
                    textposition="outside"
                )

                st.plotly_chart(fig, width="stretch")

                # TOP CHANNEL
                top_channel = association_ranking.iloc[0]

                st.success(
                    f"**Highest modelled association:** {top_channel[channel_col]} "
                    f"with an estimated association of "
                    f"{money_cr(top_channel[association_col])}."
                )

            else:
                empty_message("Revenue association data is unavailable.")

            # DETAILED CHANNEL PERFORMANCE TABLE
            section_heading(
                "Channel performance scorecard",
                "Review promotional investment and model estimates side by side."
            )

            display = pd.DataFrame()

            display["Channel"] = marketing_data[channel_col]

            if spend_col:
                display["Promotional Spend (₹ Cr)"] = (
                    marketing_data[spend_col] / 10_000_000
                ).round(2)

            if spend_share_col or spend_col:
                display["Spend Share (%)"] = (
                    marketing_data["Spend Share (%)"].round(2)
                )

            if coefficient_col:
                display["Model Coefficient"] = (
                    marketing_data[coefficient_col].round(4)
                )

            if association_col:
                display["Estimated Association (₹ Cr)"] = (
                    marketing_data[association_col] / 10_000_000
                ).round(2)

            if association_col:
                display = display.sort_values(
                    "Estimated Association (₹ Cr)",
                    ascending=False
                )

            display.insert(
                0,
                "Rank",
                range(1, len(display) + 1)
            )

            st.dataframe(
                display,
                width="stretch",
                hide_index=True
            )

            # BUSINESS INSIGHTS
            section_heading(
                "Commercial recommendations",
                "Analytical observations to support further promotional planning."
            )

            if association_col and spend_col:

                top_spend = marketing_data.loc[
                    marketing_data[spend_col].idxmax()
                ]

                top_association = marketing_data.loc[
                    marketing_data[association_col].idxmax()
                ]

                insight_left, insight_right = st.columns(2)

                with insight_left:

                    st.markdown(
                        f"""
                        <div class="insight-card">
                            <div class="insight-label">HIGHEST INVESTMENT</div>
                            <h3>{top_spend[channel_col]}</h3>
                            Promotional spend:
                            <b>{money_cr(top_spend[spend_col])}</b>
                            <br><br>
                            Investment share:
                            <b>{top_spend['Spend Share (%)']:.2f}%</b>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with insight_right:

                    st.markdown(
                        f"""
                        <div class="insight-card">
                            <div class="insight-label">HIGHEST MODELLED ASSOCIATION</div>
                            <h3>{top_association[channel_col]}</h3>
                            Estimated association:
                            <b>{money_cr(top_association[association_col])}</b>
                            <br><br>
                            This channel has the highest estimated association
                            in the current model.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            # MODEL INTERPRETATION
            st.markdown(
                """
                <div class="insight-card">
                    <div class="insight-label">MODEL INTERPRETATION & LIMITATIONS</div>
                    <br>
                    These estimates are derived from a statistical model
                    using simulated pharmaceutical commercial data.
                    <br><br>
                    Revenue associations represent descriptive model-based
                    estimates. They do not establish causal incremental
                    revenue, actual return on investment, or profitability.
                    <br><br>
                    Promotional allocation decisions should be supported
                    by additional validation, controlled experiments and
                    business context.
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            empty_message(
                "The promotional analysis file does not contain a recognised channel column."
            )

    else:
        empty_message(
            "Promotional analysis data is not available. "
            "Check promotional_roi_analysis.csv."
        )




# ---------------------------------------------------------
# SALES FORECASTING
# ---------------------------------------------------------
elif page == "Sales Forecasting":

    section_heading(
        "Sales outlook",
        "Explore projected pharmaceutical revenue across the next six months."
    )

    forecast_brand = find_col(forecast, ["brand_name", "brand"])
    forecast_month = find_col(forecast, ["month", "forecast_month", "date"])
    forecast_value = find_col(
        forecast,
        ["forecast_revenue_inr", "forecast_revenue", "predicted_revenue", "revenue_inr"]
    )

    if not forecast.empty and forecast_value:

        forecast_data = forecast.copy()

        if forecast_brand and forecast_month:

            # BRAND FILTER
            available_brands = sorted(
                forecast_data[forecast_brand].dropna().unique().tolist()
            )

            selected_brand = st.selectbox(
                "Select brand",
                ["All Brands"] + available_brands,
                key="forecast_brand_selector"
            )

            if selected_brand != "All Brands":
                forecast_data = forecast_data[
                    forecast_data[forecast_brand] == selected_brand
                ]

        # KPI CALCULATIONS
        total_forecast = forecast_data[forecast_value].sum()

        brand_count = (
            forecast_data[forecast_brand].nunique()
            if forecast_brand else 0
        )

        period_count = (
            forecast_data[forecast_month].nunique()
            if forecast_month else len(forecast_data)
        )

        average_monthly = (
            total_forecast / period_count
            if period_count else 0
        )

        a, b, c, d = st.columns(4)

        with a:
            metric_card(
                "Forecast revenue",
                money_cr(total_forecast),
                "Selected forecast horizon",
                "↗"
            )

        with b:
            metric_card(
                "Brands covered",
                str(brand_count),
                "Product coverage",
                "◈"
            )

        with c:
            metric_card(
                "Forecast periods",
                str(period_count),
                "Future monthly periods",
                "◷"
            )

        with d:
            metric_card(
                "Monthly average",
                money_cr(average_monthly),
                "Average projected revenue",
                "₹"
            )

        # MONTHLY FORECAST CHART
        if forecast_brand and forecast_month:

            section_heading(
                "Revenue projection",
                "Track the expected monthly revenue trajectory."
            )

            forecast_data[forecast_month] = (
                forecast_data[forecast_month].astype(str)
            )

            forecast_data = forecast_data.sort_values(forecast_month)

            fig = px.line(
                forecast_data,
                x=forecast_month,
                y=forecast_value,
                color=forecast_brand,
                markers=True,
                color_discrete_sequence=[
                    "#579BFF",
                    "#A58AFF",
                    "#54D6E8",
                    "#F3B86B",
                    "#68D6A8"
                ]
            )

            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=8)
            )

            fig = style_chart(fig, 430)

            fig.update_layout(
                title="Monthly revenue forecast",
                xaxis_title="Forecast month",
                yaxis_title="Revenue (INR)",
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)

        # BRAND RANKING
        if forecast_brand:

            brand_forecast = (
                forecast_data
                .groupby(forecast_brand, as_index=False)[forecast_value]
                .sum()
                .sort_values(forecast_value, ascending=False)
            )

            brand_forecast["Forecast (INR Cr)"] = (
                brand_forecast[forecast_value] / 10_000_000
            ).round(2)

            brand_forecast.insert(
                0,
                "Rank",
                range(1, len(brand_forecast) + 1)
            )

            section_heading(
                "Brand forecast ranking",
                "Compare projected revenue contribution across products."
            )

            st.dataframe(
                brand_forecast[
                    ["Rank", forecast_brand, "Forecast (INR Cr)"]
                ].rename(columns={
                    forecast_brand: "Brand"
                }),
                use_container_width=True,
                hide_index=True
            )


        # FORECAST MODEL EVALUATION
        section_heading(
            "Forecast model evaluation",
            "Compare Simple Moving Average and Weighted Moving Average performance."
        )

        comparison_path = DATA_DIR / "sales_forecast_comparison.csv"

        if comparison_path.exists():

            comparison = pd.read_csv(comparison_path)

            required_cols = [
                "brand_name", "SMA_MAE", "WMA_MAE",
                "SMA_RMSE", "WMA_RMSE"
            ]

            if all(col in comparison.columns for col in required_cols):

                # Calculate overall model performance
                avg_sma_mae = comparison["SMA_MAE"].mean()
                avg_wma_mae = comparison["WMA_MAE"].mean()

                avg_sma_rmse = comparison["SMA_RMSE"].mean()
                avg_wma_rmse = comparison["WMA_RMSE"].mean()

                mae_improvement = (
                    (avg_sma_mae - avg_wma_mae) / avg_sma_mae * 100
                    if avg_sma_mae > 0 else 0
                )

                a, b, c = st.columns(3)

                with a:
                    metric_card(
                        "SMA average MAE",
                        f"₹{avg_sma_mae / 100000:.2f} L",
                        "Baseline model error",
                        "◈"
                    )

                with b:
                    metric_card(
                        "WMA average MAE",
                        f"₹{avg_wma_mae / 100000:.2f} L",
                        "Weighted model error",
                        "↗"
                    )

                with c:
                    metric_card(
                        "MAE improvement",
                        f"{mae_improvement:.1f}%",
                        "Reduction compared with SMA",
                        "✓"
                    )

                # MAE COMPARISON CHART
                comparison_chart = comparison[
                    ["brand_name", "SMA_MAE", "WMA_MAE"]
                ].melt(
                    id_vars="brand_name",
                    var_name="Model",
                    value_name="MAE"
                )

                comparison_chart["Model"] = (
                    comparison_chart["Model"]
                    .replace({
                        "SMA_MAE": "Simple Moving Average",
                        "WMA_MAE": "Weighted Moving Average"
                    })
                )

                comparison_chart["MAE (INR Lakh)"] = (
                    comparison_chart["MAE"] / 100000
                )

                fig = px.bar(
                    comparison_chart,
                    x="brand_name",
                    y="MAE (INR Lakh)",
                    color="Model",
                    barmode="group",
                    color_discrete_sequence=["#A58AFF", "#579BFF"],
                    labels={
                        "brand_name": "Brand",
                        "MAE (INR Lakh)": "Mean Absolute Error (₹ Lakh)"
                    }
                )

                fig = style_chart(fig, 400)

                fig.update_layout(
                    title="Forecast error comparison by brand",
                    xaxis_title="",
                    yaxis_title="MAE (₹ Lakh)"
                )

                st.plotly_chart(fig, use_container_width=True)

                # DETAILED MODEL COMPARISON
                comparison_display = comparison.copy()

                for col in [
                    "SMA_MAE", "WMA_MAE",
                    "SMA_RMSE", "WMA_RMSE"
                ]:
                    comparison_display[col] = (
                        comparison_display[col] / 100000
                    ).round(2)

                comparison_display = comparison_display.rename(
                    columns={
                        "brand_name": "Brand",
                        "SMA_MAE": "SMA MAE (₹ Lakh)",
                        "WMA_MAE": "WMA MAE (₹ Lakh)",
                        "SMA_RMSE": "SMA RMSE (₹ Lakh)",
                        "WMA_RMSE": "WMA RMSE (₹ Lakh)",
                        "better_model": "Better Model"
                    }
                )

                st.dataframe(
                    comparison_display,
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("""
                <div class="insight-card">
                    <div class="insight-label">MODEL SELECTION INSIGHT</div>
                    Weighted Moving Average achieved lower MAE and RMSE
                    across all five brands in the evaluation dataset.
                    It was therefore selected as the baseline forecasting
                    approach for this demonstration.

                    These results are based on synthetic data and a
                    historical evaluation period. They do not guarantee
                    future forecasting accuracy.
                </div>
                """, unsafe_allow_html=True)

            else:
                st.warning("The model comparison file has unexpected columns.")

        else:
            st.warning("sales_forecast_comparison.csv was not found.")


        # MONTHLY FORECAST DETAILS

        # HISTORICAL VS FORECAST REVENUE
        section_heading(
            "Historical vs forecast revenue",
            "Compare actual performance with projected revenue."
        )

        historical_path = DATA_DIR / "monthly_sales.csv"

        if historical_path.exists():

            historical = pd.read_csv(historical_path)

            historical = historical.rename(
                columns={
                    "monthly_revenue": "revenue",
                    "brand_name": "brand",
                    "month": "month"
                }
            )

            historical["month"] = pd.to_datetime(
                historical["month"]
            )

            projected = forecast_data.rename(
                columns={
                    forecast_brand: "brand",
                    forecast_month: "month",
                    forecast_value: "revenue"
                }
            ).copy()

            projected["month"] = pd.to_datetime(
                projected["month"]
            )

            historical["Period"] = "Actual"
            projected["Period"] = "Forecast"

            combined = pd.concat(
                [
                    historical[["brand", "month", "revenue", "Period"]],
                    projected[["brand", "month", "revenue", "Period"]]
                ],
                ignore_index=True
            )

            fig = px.line(
                combined,
                x="month",
                y="revenue",
                color="brand",
                line_dash="Period",
                markers=True,
                color_discrete_sequence=[
                    "#579BFF",
                    "#A58AFF",
                    "#54D6E8",
                    "#F3B86B",
                    "#68D6A8"
                ],
                labels={
                    "month": "Month",
                    "revenue": "Revenue (INR)",
                    "brand": "Brand",
                    "Period": "Data type"
                }
            )

            fig = style_chart(fig, 480)

            fig.update_layout(
                title=dict(
                    text="Actual Revenue vs Projected Revenue",
                    x=0.02,
                    y=0.98,
                    xanchor="left",
                    yanchor="top"
                ),
                xaxis_title="Month",
                yaxis_title="Revenue (INR)",
                hovermode="x unified",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.12,
                    xanchor="center",
                    x=0.5
                ),
                margin=dict(t=125, b=60),
                height=540
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.warning("Historical monthly sales data was not found.")

        section_heading(
            "Monthly forecast details",
            "Review the projected revenue values for each period."
        )

        display_forecast = forecast_data.copy()

        if forecast_value:
            display_forecast[forecast_value] = (
                display_forecast[forecast_value].round(2)
            )

        st.dataframe(
            display_forecast,
            use_container_width=True,
            hide_index=True
        )

        # METHODOLOGY AND LIMITATIONS
        st.markdown("""
        <div class="insight-card">
            <div class="insight-label">FORECASTING METHODOLOGY</div>
            <b>Model:</b> Weighted Moving Average (WMA)<br><br>
            The forecast uses weighted historical monthly revenue, giving
            greater importance to more recent observations.<br><br>
            <b>Important limitations:</b> These are baseline projections
            generated using synthetic data. Recursive forecasts may flatten
            over time and should not be treated as guaranteed business outcomes.
            Further validation against alternative forecasting models is recommended.
        </div>
        """, unsafe_allow_html=True)

    else:
        empty_message(
            "Forecast data is missing or does not contain a recognised forecast revenue column."
        )



# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div style="text-align:center;color:#637391;font-size:10px;padding:10px 0;">
        PHARMAPULSE AI · COMMERCIAL INTELLIGENCE PLATFORM<br>
        Educational demonstration · Synthetic data · Not for clinical or commercial decision-making
    </div>
    """,
    unsafe_allow_html=True
)
