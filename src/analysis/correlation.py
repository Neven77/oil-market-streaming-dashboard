from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_return_correlations(price_data: pd.DataFrame) -> pd.DataFrame:
    """Calculate correlation matrix based on daily returns."""
    returns = price_data.pct_change().replace([np.inf, -np.inf], np.nan).dropna(how="all")
    return returns.corr()


def calculate_oil_stock_correlations(
    price_data: pd.DataFrame,
    oil_column: str = "Oil",
) -> pd.Series:
    """Calculate oil-vs-stock return correlations."""
    corr_matrix = calculate_return_correlations(price_data)
    if oil_column not in corr_matrix.columns:
        raise KeyError(f"Oil column '{oil_column}' not found in correlation matrix.")

    correlations = corr_matrix.loc[:, oil_column].drop(labels=[oil_column], errors="ignore")
    return correlations.sort_values(ascending=False)


def rolling_correlation(
    price_data: pd.DataFrame,
    stock_column: str,
    oil_column: str = "Oil",
    window: int = 30,
) -> pd.Series:
    """Calculate rolling return correlation between oil and a selected stock."""
    returns = price_data[[oil_column, stock_column]].pct_change().dropna()
    return returns[oil_column].rolling(window=window).corr(returns[stock_column])
