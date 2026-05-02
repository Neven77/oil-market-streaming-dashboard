"""
charts.py
---------
All Plotly chart-building functions used by the Streamlit dashboard.

Each function receives a pandas DataFrame (and optional parameters) and
returns a plotly.graph_objects.Figure that can be rendered with
``st.plotly_chart(fig, use_container_width=True)``.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


# ---------------------------------------------------------------------------
# Colour palette – consistent look across all charts
# ---------------------------------------------------------------------------

OIL_COLOUR = "#E8A838"          # amber / gold for the oil-price line
STOCK_COLOURS = [               # distinct colours for stock lines
    "#2E86AB",   # steel blue   – XOM
    "#A23B72",   # raspberry    – CVX
    "#F18F01",   # orange       – SHEL
    "#C73E1D",   # brick red    – OXY
]


def build_price_chart(
    df: pd.DataFrame,
    oil_col: str,
    title: str = "Price History",
    normalised: bool = False,
) -> go.Figure:
    """
    Render all series in *df* as overlapping line charts.

    Parameters
    ----------
    df : pd.DataFrame
        Columns are ticker symbols; index is a DatetimeIndex.
    oil_col : str
        Column name for the oil-price series (drawn with a distinct colour).
    title : str
        Chart title.
    normalised : bool
        If True, append ' (Normalised, base = 100)' to the title and y-label.

    Returns
    -------
    go.Figure
    """
    fig = go.Figure()

    y_label = "Index (base 100)" if normalised else "Price (USD)"

    for i, col in enumerate(df.columns):
        is_oil = col == oil_col
        colour = OIL_COLOUR if is_oil else STOCK_COLOURS[i % len(STOCK_COLOURS)]
        width = 2.5 if is_oil else 1.8
        dash = "solid" if is_oil else "solid"

        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df[col],
                name=col,
                line=dict(color=colour, width=width, dash=dash),
                hovertemplate="%{x|%Y-%m-%d}<br>%{y:.2f}<extra>" + col + "</extra>",
            )
        )

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title=y_label,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_dark",
        height=480,
    )
    return fig


def build_correlation_heatmap(
    corr_matrix: pd.DataFrame,
    title: str = "Correlation Matrix",
) -> go.Figure:
    """
    Render a colour-coded heatmap of the correlation matrix.

    Parameters
    ----------
    corr_matrix : pd.DataFrame
        Square correlation matrix (output of pd.DataFrame.corr()).
    title : str
        Chart title.

    Returns
    -------
    go.Figure
    """
    labels = list(corr_matrix.columns)
    values = corr_matrix.values

    fig = go.Figure(
        data=go.Heatmap(
            z=values,
            x=labels,
            y=labels,
            colorscale="RdBu",
            zmid=0,
            zmin=-1,
            zmax=1,
            text=np.round(values, 2),
            texttemplate="%{text}",
            hovertemplate="x: %{x}<br>y: %{y}<br>corr: %{z:.4f}<extra></extra>",
        )
    )

    fig.update_layout(
        title=title,
        template="plotly_dark",
        height=400,
    )
    return fig


def build_rolling_correlation_chart(
    rolling_corr: pd.Series,
    stock_col: str,
    oil_col: str,
    window: int = 30,
) -> go.Figure:
    """
    Plot the rolling correlation between the oil series and one stock.

    Parameters
    ----------
    rolling_corr : pd.Series
        Date-indexed rolling correlation (output of
        :func:`src.analysis.correlation.compute_rolling_correlation`).
    stock_col : str
        Stock ticker name (for the chart title/legend).
    oil_col : str
        Oil ticker name (for the chart title).
    window : int
        Window size used (shown in chart subtitle).

    Returns
    -------
    go.Figure
    """
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=rolling_corr.index,
            y=rolling_corr.values,
            name=f"{stock_col} vs {oil_col}",
            line=dict(color="#2E86AB", width=2),
            fill="tozeroy",
            fillcolor="rgba(46,134,171,0.15)",
            hovertemplate="%{x|%Y-%m-%d}<br>Correlation: %{y:.4f}<extra></extra>",
        )
    )

    # Reference lines at +1, 0, -1
    for level, colour in [(1, "#A8D5BA"), (0, "#888888"), (-1, "#F4A4A4")]:
        fig.add_hline(
            y=level,
            line_dash="dash",
            line_color=colour,
            line_width=1,
            opacity=0.5,
        )

    fig.update_layout(
        title=f"Rolling {window}-day Correlation: {oil_col} vs {stock_col}",
        xaxis_title="Date",
        yaxis_title="Pearson Correlation",
        yaxis=dict(range=[-1.1, 1.1]),
        template="plotly_dark",
        height=380,
    )
    return fig


def build_lag_chart(
    lag_series: pd.Series,
    stock_col: str,
    oil_col: str,
) -> go.Figure:
    """
    Bar chart of correlation vs. lag.

    Parameters
    ----------
    lag_series : pd.Series
        Output of :func:`src.analysis.lag_analysis.compute_lag_correlations`.
    stock_col : str
        Stock ticker name.
    oil_col : str
        Oil ticker name.

    Returns
    -------
    go.Figure
    """
    colours = [
        "#E8A838" if v >= 0 else "#C73E1D"
        for v in lag_series.values
    ]

    fig = go.Figure(
        data=go.Bar(
            x=lag_series.index,
            y=lag_series.values,
            marker_color=colours,
            hovertemplate="Lag: %{x} days<br>Correlation: %{y:.4f}<extra></extra>",
        )
    )

    fig.add_hline(y=0, line_color="#888888", line_width=1)

    fig.update_layout(
        title=f"Lag Analysis: {oil_col} vs {stock_col}",
        xaxis_title="Lag (days) — positive = oil leads stock",
        yaxis_title="Pearson Correlation",
        template="plotly_dark",
        height=380,
    )
    return fig


def build_moving_average_chart(
    price_series: pd.Series,
    ma_df: pd.DataFrame,
    ticker: str,
) -> go.Figure:
    """
    Overlay a price series with its moving averages.

    Parameters
    ----------
    price_series : pd.Series
        Raw closing-price series.
    ma_df : pd.DataFrame
        DataFrame of moving averages (columns named 'MA_7', 'MA_30', etc.),
        output of :func:`src.utils.helpers.compute_moving_averages`.
    ticker : str
        Ticker symbol used for the chart title and legend.

    Returns
    -------
    go.Figure
    """
    ma_colours = ["#F18F01", "#A23B72", "#2E86AB"]

    fig = go.Figure()

    # Raw price
    fig.add_trace(
        go.Scatter(
            x=price_series.index,
            y=price_series.values,
            name=f"{ticker} Close",
            line=dict(color="#CCCCCC", width=1.5),
            opacity=0.7,
            hovertemplate="%{x|%Y-%m-%d}<br>Close: %{y:.2f}<extra></extra>",
        )
    )

    # Moving averages
    for i, col in enumerate(ma_df.columns):
        fig.add_trace(
            go.Scatter(
                x=ma_df.index,
                y=ma_df[col],
                name=col,
                line=dict(color=ma_colours[i % len(ma_colours)], width=2),
                hovertemplate=f"%{{x|%Y-%m-%d}}<br>{col}: %{{y:.2f}}<extra></extra>",
            )
        )

    fig.update_layout(
        title=f"Moving Averages – {ticker}",
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        hovermode="x unified",
        template="plotly_dark",
        height=420,
    )
    return fig


def build_scatter_plot(
    df: pd.DataFrame,
    oil_col: str,
    stock_col: str,
) -> go.Figure:
    """
    Scatter plot of oil-price returns vs. stock-price returns with an OLS
    trend line.

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame.
    oil_col : str
        Column name for the oil-price series.
    stock_col : str
        Column name for the stock-price series.

    Returns
    -------
    go.Figure
    """
    returns = df[[oil_col, stock_col]].pct_change().dropna() * 100

    x = returns[oil_col]
    y = returns[stock_col]

    # OLS regression line
    m, b = np.polyfit(x, y, 1)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = m * x_line + b

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="markers",
            marker=dict(color=OIL_COLOUR, size=5, opacity=0.5),
            name="Daily returns",
            hovertemplate=(
                f"{oil_col}: %{{x:.2f}}%<br>{stock_col}: %{{y:.2f}}%"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=x_line,
            y=y_line,
            mode="lines",
            line=dict(color="#FFFFFF", width=2, dash="dash"),
            name=f"OLS (slope={m:.2f})",
        )
    )

    fig.update_layout(
        title=f"Daily Return Scatter: {oil_col} vs {stock_col}",
        xaxis_title=f"{oil_col} Daily Return (%)",
        yaxis_title=f"{stock_col} Daily Return (%)",
        template="plotly_dark",
        height=420,
    )
    return fig
