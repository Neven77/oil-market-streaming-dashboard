from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_price_timeseries_chart(price_data: pd.DataFrame, title: str) -> go.Figure:
    """Create an interactive time series line chart."""
    fig = go.Figure()
    for column in price_data.columns:
        fig.add_trace(
            go.Scatter(
                x=price_data.index,
                y=price_data[column],
                mode="lines",
                name=column,
            )
        )

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Price",
        template="plotly_white",
        legend_title="Series",
        hovermode="x unified",
    )
    return fig


def create_correlation_heatmap(correlation_matrix: pd.DataFrame) -> go.Figure:
    """Render a heatmap for return correlations."""
    fig = px.imshow(
        correlation_matrix,
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    fig.update_layout(
        title="Return Correlation Heatmap",
        xaxis_title="Series",
        yaxis_title="Series",
        template="plotly_white",
    )
    return fig


def create_lag_correlation_chart(lag_data: pd.DataFrame, stock_name: str) -> go.Figure:
    """Visualize lag-to-correlation relationship."""
    fig = go.Figure(
        data=[
            go.Scatter(
                x=lag_data["lag_days"],
                y=lag_data["correlation"],
                mode="lines+markers",
                name=f"Oil vs {stock_name}",
            )
        ]
    )

    fig.add_hline(y=0, line_dash="dot", line_color="gray")
    fig.add_vline(x=0, line_dash="dot", line_color="gray")

    fig.update_layout(
        title=f"Lag Analysis: Oil vs {stock_name}",
        xaxis_title="Lag in Days (positive: oil leads)",
        yaxis_title="Correlation",
        template="plotly_white",
    )
    return fig


def create_rolling_correlation_chart(
    rolling_corr: pd.Series,
    stock_name: str,
    window: int,
) -> go.Figure:
    """Visualize rolling return correlation between oil and one stock."""
    fig = go.Figure(
        data=[
            go.Scatter(
                x=rolling_corr.index,
                y=rolling_corr,
                mode="lines",
                name=f"Oil vs {stock_name}",
                line={"width": 2.2},
            )
        ]
    )

    fig.add_hline(y=0, line_dash="dot", line_color="gray")

    fig.update_layout(
        title=f"Rolling Correlation ({window} days): Oil vs {stock_name}",
        xaxis_title="Date",
        yaxis_title="Correlation",
        template="plotly_white",
        hovermode="x unified",
    )
    return fig


def create_moving_average_chart(ma_data: pd.DataFrame, base_column: str) -> go.Figure:
    """Create chart for one series with moving averages."""
    fig = go.Figure()
    for column in ma_data.columns:
        width = 2.6 if column == base_column else 1.8
        fig.add_trace(
            go.Scatter(
                x=ma_data.index,
                y=ma_data[column],
                mode="lines",
                name=column,
                line={"width": width},
            )
        )

    fig.update_layout(
        title=f"Moving Averages for {base_column}",
        xaxis_title="Date",
        yaxis_title="Price",
        template="plotly_white",
        hovermode="x unified",
    )
    return fig


def create_regression_scatter(
    price_data: pd.DataFrame,
    stock_column: str,
    oil_column: str = "Oil",
) -> go.Figure:
    """Create a return scatter with a simple linear trend line."""
    returns = price_data[[oil_column, stock_column]].pct_change().dropna()

    if len(returns) < 2:
        raise ValueError("Not enough return data for regression scatter.")

    x = returns[oil_column]
    y = returns[stock_column]
    slope, intercept = np.polyfit(x, y, deg=1)
    trend = slope * x + intercept

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="markers",
            name="Daily Returns",
            marker={"size": 6, "opacity": 0.55},
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x,
            y=trend,
            mode="lines",
            name="Linear Trend",
            line={"width": 2.5},
        )
    )

    fig.update_layout(
        title=f"Return Regression: Oil vs {stock_column}",
        xaxis_title="Oil Daily Return",
        yaxis_title=f"{stock_column} Daily Return",
        template="plotly_white",
    )
    return fig
