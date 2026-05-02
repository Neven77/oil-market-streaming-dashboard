from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_lag_correlation_series(
    price_data: pd.DataFrame,
    stock_column: str,
    oil_column: str = "Oil",
    max_lag_days: int = 30,
) -> pd.DataFrame:
    """Compute lagged correlation where positive lag means oil leads stock."""
    base = price_data[[oil_column, stock_column]].pct_change().replace([np.inf, -np.inf], np.nan).dropna()
    if base.empty:
        raise ValueError("Not enough data to perform lag analysis.")

    rows = []
    for lag in range(-max_lag_days, max_lag_days + 1):
        shifted_oil = base[oil_column].shift(lag)
        corr_value = shifted_oil.corr(base[stock_column])
        rows.append({"lag_days": lag, "correlation": corr_value})

    result = pd.DataFrame(rows)
    return result.dropna(subset=["correlation"])


def find_best_lag(lag_correlation_data: pd.DataFrame) -> pd.Series:
    """Return lag with strongest absolute correlation."""
    if lag_correlation_data.empty:
        raise ValueError("Lag correlation data is empty.")

    strongest_idx = lag_correlation_data["correlation"].abs().idxmax()
    return lag_correlation_data.loc[strongest_idx]
