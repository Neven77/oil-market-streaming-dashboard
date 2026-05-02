"""
app.py
------
Main entry point for the Oil Market Streaming Dashboard.

Run with:
    streamlit run app.py

The dashboard analyses the relationship between crude-oil benchmark prices
(Brent or WTI) and the share prices of major energy companies.
"""

import datetime

import pandas as pd
import streamlit as st

# ── Internal modules ──────────────────────────────────────────────────────────
from src.data.data_loader import (
    ENERGY_STOCKS,
    OIL_TICKERS,
    load_all_data,
)
from src.analysis.correlation import (
    compute_correlation_matrix,
    compute_rolling_correlation,
    summarise_correlations,
)
from src.analysis.lag_analysis import compute_lag_correlations, build_lag_summary
from src.visualization.charts import (
    build_price_chart,
    build_correlation_heatmap,
    build_rolling_correlation_chart,
    build_lag_chart,
    build_moving_average_chart,
    build_scatter_plot,
)
from src.utils.helpers import (
    normalise_to_base,
    compute_moving_averages,
    get_summary_stats,
    format_correlation_value,
)

# ── Page configuration ────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Oil Market Dashboard",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
        /* Slightly tighten the header spacing */
        h1 { margin-bottom: 0.25rem !important; }
        /* Metric card subtle border */
        div[data-testid="stMetric"] {
            background: #1E2130;
            border: 1px solid #2E3250;
            border-radius: 8px;
            padding: 0.75rem 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# SIDEBAR
# =============================================================================

with st.sidebar:
    st.title("⚙️ Settings")
    st.markdown("---")

    # ── Date range ────────────────────────────────────────────────────────────
    st.subheader("📅 Date Range")
    today = datetime.date.today()
    default_start = today - datetime.timedelta(days=3 * 365)  # ~3 years

    start_date = st.date_input("Start date", value=default_start, max_value=today)
    end_date = st.date_input("End date", value=today, max_value=today)

    if start_date >= end_date:
        st.error("Start date must be before end date.")
        st.stop()

    st.markdown("---")

    # ── Oil benchmark ─────────────────────────────────────────────────────────
    st.subheader("🛢️ Oil Benchmark")
    oil_label = st.selectbox("Select benchmark", list(OIL_TICKERS.keys()))
    oil_ticker = OIL_TICKERS[oil_label]

    st.markdown("---")

    # ── Stock selection ───────────────────────────────────────────────────────
    st.subheader("📈 Energy Stocks")
    selected_stock_labels = st.multiselect(
        "Select stocks",
        options=list(ENERGY_STOCKS.keys()),
        default=list(ENERGY_STOCKS.keys()),
    )
    if not selected_stock_labels:
        st.error("Please select at least one stock.")
        st.stop()

    selected_stock_tickers = [ENERGY_STOCKS[lbl] for lbl in selected_stock_labels]

    st.markdown("---")

    # ── Normalisation toggle ──────────────────────────────────────────────────
    st.subheader("🔢 Display Options")
    normalise = st.toggle("Normalise prices (base = 100)", value=True)

    # ── Moving average windows ────────────────────────────────────────────────
    ma_windows = st.multiselect(
        "Moving average windows (days)",
        options=[7, 14, 30, 60, 90],
        default=[7, 30],
    )

    st.markdown("---")

    # ── Lag analysis ─────────────────────────────────────────────────────────
    st.subheader("⏱️ Lag Analysis")
    max_lag = st.slider(
        "Maximum lag (days)",
        min_value=5,
        max_value=60,
        value=20,
        step=5,
        help=(
            "Positive lag = oil price change precedes stock change. "
            "Negative lag = stock change precedes oil price change."
        ),
    )

    # ── Rolling correlation window ────────────────────────────────────────────
    st.markdown("---")
    st.subheader("📊 Rolling Correlation")
    rolling_window = st.slider(
        "Rolling window (days)",
        min_value=10,
        max_value=120,
        value=30,
        step=10,
    )

# =============================================================================
# MAIN CONTENT
# =============================================================================

st.title("🛢️ Oil Market Dashboard")
st.markdown(
    "Analyse the relationship between **crude-oil prices** and **energy-sector equities**."
)

# ── Data loading ──────────────────────────────────────────────────────────────

@st.cache_data(ttl=3600, show_spinner=False)
def load_data(
    oil_ticker: str,
    stock_tickers: list,
    start: str,
    end: str,
) -> pd.DataFrame:
    """Cached wrapper around load_all_data so the download runs only once."""
    return load_all_data(oil_ticker, stock_tickers, start, end)


with st.spinner("⏳ Downloading market data…"):
    df_raw = load_data(
        oil_ticker,
        selected_stock_tickers,
        start_date.strftime("%Y-%m-%d"),
        end_date.strftime("%Y-%m-%d"),
    )

if df_raw.empty:
    st.error(
        "No data could be retrieved for the selected parameters. "
        "Please adjust the date range or ticker selection and try again."
    )
    st.stop()

# Ensure oil column is present (it may be missing if the futures ticker failed)
if oil_ticker not in df_raw.columns:
    st.error(
        f"Oil price data for **{oil_label}** ({oil_ticker}) could not be loaded. "
        "Please try a different benchmark."
    )
    st.stop()

# ── Normalisation ─────────────────────────────────────────────────────────────

df_display = normalise_to_base(df_raw) if normalise else df_raw.copy()

# =============================================================================
# TAB LAYOUT
# =============================================================================

tab_price, tab_corr, tab_lag, tab_ma, tab_scatter = st.tabs(
    [
        "📈 Price History",
        "🔗 Correlation",
        "⏱️ Lag Analysis",
        "📉 Moving Averages",
        "🔵 Scatter / Regression",
    ]
)

# ── Tab 1: Price History ──────────────────────────────────────────────────────

with tab_price:
    st.subheader("Price History" + (" (Normalised, base = 100)" if normalise else ""))

    fig_price = build_price_chart(
        df_display,
        oil_col=oil_ticker,
        title=f"{oil_label} vs Energy Stocks",
        normalised=normalise,
    )
    st.plotly_chart(fig_price, use_container_width=True)

    # Key metrics
    st.markdown("### 📋 Key Metrics")
    metric_cols = st.columns(len(df_raw.columns))
    for i, col in enumerate(df_raw.columns):
        stats = get_summary_stats(df_raw[col])
        label = oil_label if col == oil_ticker else col
        with metric_cols[i]:
            st.metric(
                label=label,
                value=f"${stats.get('mean', 0):.2f}",
                delta=f"{stats.get('total_return_pct', 0):.1f}% total return",
            )

# ── Tab 2: Correlation ────────────────────────────────────────────────────────

with tab_corr:
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Correlation Matrix (Price Levels)")
        corr_matrix = compute_correlation_matrix(df_raw)
        fig_heatmap = build_correlation_heatmap(
            corr_matrix, title="Pearson Correlation – Price Levels"
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)

    with col_right:
        st.subheader("Correlation Summary")
        summary = summarise_correlations(df_raw, oil_ticker)
        # Add a human-readable label column
        summary["Return Corr. Strength"] = summary["Return Correlation"].apply(
            format_correlation_value
        )
        st.dataframe(summary, use_container_width=True)

    st.markdown("---")
    st.subheader(f"Rolling {rolling_window}-day Correlation")

    for stock_ticker in selected_stock_tickers:
        if stock_ticker not in df_raw.columns:
            continue
        rolling_corr = compute_rolling_correlation(
            df_raw, oil_ticker, stock_ticker, window=rolling_window
        )
        fig_rolling = build_rolling_correlation_chart(
            rolling_corr,
            stock_col=stock_ticker,
            oil_col=oil_ticker,
            window=rolling_window,
        )
        st.plotly_chart(fig_rolling, use_container_width=True)

# ── Tab 3: Lag Analysis ───────────────────────────────────────────────────────

with tab_lag:
    st.subheader("Lag Analysis")
    st.markdown(
        """
        A **positive lag** means the oil price change *precedes* the stock
        price change (oil leads).  
        A **negative lag** means the stock price change *precedes* the oil
        price change (stock leads).
        """
    )

    lag_summary = build_lag_summary(df_raw, oil_ticker, max_lag=max_lag)
    st.markdown("#### Optimal Lag per Stock")
    st.dataframe(lag_summary, use_container_width=True)

    st.markdown("#### Lag Correlation Charts")
    for stock_ticker in selected_stock_tickers:
        if stock_ticker not in df_raw.columns:
            continue
        lag_series = compute_lag_correlations(
            df_raw, oil_ticker, stock_ticker, max_lag=max_lag
        )
        fig_lag = build_lag_chart(lag_series, stock_col=stock_ticker, oil_col=oil_ticker)
        st.plotly_chart(fig_lag, use_container_width=True)

# ── Tab 4: Moving Averages ────────────────────────────────────────────────────

with tab_ma:
    st.subheader("Moving Averages")

    if not ma_windows:
        st.info("Select at least one moving-average window in the sidebar.")
    else:
        for col in df_raw.columns:
            label = oil_label if col == oil_ticker else col
            ma_df = compute_moving_averages(df_raw[col], windows=sorted(ma_windows))
            fig_ma = build_moving_average_chart(df_raw[col], ma_df, ticker=label)
            st.plotly_chart(fig_ma, use_container_width=True)

# ── Tab 5: Scatter / Regression ───────────────────────────────────────────────

with tab_scatter:
    st.subheader("Daily Return Scatter with OLS Regression")
    st.markdown(
        "Each point represents a single trading day.  "
        "The dashed line is the OLS regression line."
    )

    for stock_ticker in selected_stock_tickers:
        if stock_ticker not in df_raw.columns:
            continue
        fig_scatter = build_scatter_plot(df_raw, oil_ticker, stock_ticker)
        st.plotly_chart(fig_scatter, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#888; font-size:0.8rem;'>"
    "Data via <a href='https://finance.yahoo.com' target='_blank'>Yahoo Finance</a> · "
    "Built with Streamlit &amp; Plotly · Portfolio project"
    "</p>",
    unsafe_allow_html=True,
)
