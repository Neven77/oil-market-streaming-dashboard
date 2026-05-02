from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from src.analysis.correlation import (
    calculate_oil_stock_correlations,
    calculate_return_correlations,
    rolling_correlation,
)
from src.analysis.lag_analysis import calculate_lag_correlation_series, find_best_lag
from src.data.data_loader import OIL_BENCHMARKS, STOCK_TICKERS, load_market_data
from src.utils.helpers import add_moving_averages, format_signed_lag, normalize_to_base_100
from src.visualization.charts import (
    create_correlation_heatmap,
    create_lag_correlation_chart,
    create_moving_average_chart,
    create_price_timeseries_chart,
    create_regression_scatter,
    create_rolling_correlation_chart,
)

st.set_page_config(
    page_title="Oil vs Energy Stocks Dashboard",
    page_icon="📈",
    layout="wide",
)

st.title("Oil Price and Energy Stocks Dashboard")
st.caption(
    "Portfolio app for analyzing relationships between oil benchmarks and major energy equities."
)


@st.cache_data(ttl=3600, show_spinner=False)
def get_market_data(
    oil_symbol: str,
    selected_stocks: dict[str, str],
    start_date: date,
    end_date: date,
):
    return load_market_data(oil_symbol, selected_stocks, start_date, end_date)


with st.sidebar:
    st.header("Configuration")

    oil_choice = st.selectbox(
        "Oil Benchmark",
        options=list(OIL_BENCHMARKS.keys()),
        index=0,
    )

    default_start = date.today() - timedelta(days=365 * 3)
    default_end = date.today()

    start_date = st.date_input("Start Date", value=default_start)
    end_date = st.date_input("End Date", value=default_end)

    selected_stock_names = st.multiselect(
        "Energy Stocks",
        options=list(STOCK_TICKERS.keys()),
        default=list(STOCK_TICKERS.keys()),
    )

    normalize = st.toggle("Normalize (Base 100)", value=True)
    show_moving_averages = st.toggle("Show moving averages", value=True)
    show_rolling_correlation = st.toggle("Show rolling correlation", value=True)
    enable_regression = st.toggle("Show regression chart", value=True)

    lag_window = st.slider(
        "Lag analysis window (days)",
        min_value=5,
        max_value=60,
        value=30,
        step=1,
        help="Positive lag means oil moves first, stock follows.",
    )

    rolling_window = st.slider(
        "Rolling correlation window (days)",
        min_value=7,
        max_value=90,
        value=30,
        step=1,
    )

if start_date >= end_date:
    st.error("Start date must be earlier than end date.")
    st.stop()

if not selected_stock_names:
    st.warning("Please select at least one stock in the sidebar.")
    st.stop()

selected_tickers = {name: STOCK_TICKERS[name] for name in selected_stock_names}

with st.spinner("Loading market data..."):
    try:
        market_data = get_market_data(
            oil_symbol=OIL_BENCHMARKS[oil_choice],
            selected_stocks=selected_tickers,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception as error:
        st.exception(error)
        st.stop()

analysis_data = normalize_to_base_100(market_data) if normalize else market_data.copy()

left_metric, middle_metric, right_metric = st.columns(3)
left_metric.metric("Observations", f"{len(market_data):,}")
middle_metric.metric("Oil Benchmark", oil_choice)
right_metric.metric("Selected Stocks", str(len(selected_stock_names)))

st.subheader("Key Asset Metrics")
total_return = market_data.iloc[-1] / market_data.iloc[0] - 1
metrics_table = (
    market_data.agg(["mean", "std"])
    .T.rename(columns={"mean": "Average Price", "std": "Std. Deviation"})
)
metrics_table["Total Return (%)"] = total_return * 100
st.dataframe(metrics_table.style.format("{:.2f}"), use_container_width=True)

st.plotly_chart(
    create_price_timeseries_chart(
        analysis_data,
        title="Normalized Price Development" if normalize else "Price Development",
    ),
    use_container_width=True,
)

correlation_matrix = calculate_return_correlations(market_data)
oil_stock_corr = calculate_oil_stock_correlations(market_data)

col_heatmap, col_table = st.columns([1.8, 1])
with col_heatmap:
    st.plotly_chart(create_correlation_heatmap(correlation_matrix), use_container_width=True)
with col_table:
    st.subheader("Oil vs Stock Correlations")
    st.dataframe(
        oil_stock_corr.to_frame(name="Return Correlation").style.format("{:.3f}"),
        use_container_width=True,
    )

st.subheader("Lag Analysis")
lag_target_stock = st.selectbox(
    "Select stock for lag analysis",
    options=selected_stock_names,
    index=0,
)

lag_data = calculate_lag_correlation_series(
    market_data,
    stock_column=lag_target_stock,
    max_lag_days=lag_window,
)
best_lag = find_best_lag(lag_data)

lag_metric, corr_metric = st.columns(2)
lag_metric.metric("Best Lag", format_signed_lag(int(best_lag["lag_days"])))
corr_metric.metric("Correlation at Best Lag", f"{best_lag['correlation']:.3f}")

st.plotly_chart(
    create_lag_correlation_chart(lag_data, stock_name=lag_target_stock),
    use_container_width=True,
)

if show_rolling_correlation:
    st.subheader("Rolling Correlation")
    rolling_target = st.selectbox(
        "Stock for rolling correlation",
        options=selected_stock_names,
        index=0,
        key="rolling_target",
    )
    rolling_corr_series = rolling_correlation(
        market_data,
        stock_column=rolling_target,
        window=rolling_window,
    )
    st.plotly_chart(
        create_rolling_correlation_chart(
            rolling_corr=rolling_corr_series,
            stock_name=rolling_target,
            window=rolling_window,
        ),
        use_container_width=True,
    )

if show_moving_averages:
    st.subheader("Moving Averages")
    ma_source = st.selectbox(
        "Series for moving averages",
        options=list(analysis_data.columns),
        index=0,
    )
    ma_data = add_moving_averages(analysis_data, column=ma_source, windows=(7, 30))
    st.plotly_chart(create_moving_average_chart(ma_data, base_column=ma_source), use_container_width=True)

if enable_regression:
    st.subheader("Trend / Regression View")
    reg_stock = st.selectbox(
        "Stock for regression",
        options=selected_stock_names,
        index=0,
        key="regression_stock",
    )
    try:
        st.plotly_chart(
            create_regression_scatter(market_data, stock_column=reg_stock),
            use_container_width=True,
        )
    except ValueError:
        st.info("Not enough observations for regression in the current date range.")

with st.expander("Data Preview"):
    st.dataframe(market_data.tail(20), use_container_width=True)
