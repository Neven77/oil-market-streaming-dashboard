"""
helpers.py
----------
Utility functions shared across the dashboard.
"""

import pandas as pd
import numpy as np


def normalise_to_base(
    df: pd.DataFrame,
    base: float = 100.0,
) -> pd.DataFrame:
    """
    Normalise each column so that the *first non-NaN value* equals *base*.

    This makes it easy to compare series that have very different absolute
    price levels (e.g. a $90 oil price vs a $600 stock).

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame.
    base : float
        The starting value assigned to the first data point (default 100).

    Returns
    -------
    pd.DataFrame
        Normalised DataFrame of the same shape as *df*.
    """
    def _first_valid(col: pd.Series) -> float:
        """Return the first non-NaN value of *col*, or NaN if all values are NaN."""
        dropped = col.dropna()
        return dropped.iloc[0] if not dropped.empty else float("nan")

    first_valid = df.apply(_first_valid)
    return (df / first_valid) * base


def compute_moving_averages(
    series: pd.Series,
    windows: list[int] = None,
) -> pd.DataFrame:
    """
    Compute one or more simple moving averages for *series*.

    Parameters
    ----------
    series : pd.Series
        Price series.
    windows : list[int]
        Look-back windows in trading days.  Defaults to [7, 30].

    Returns
    -------
    pd.DataFrame
        Columns named 'MA_{window}' for each window; index matches *series*.
    """
    if windows is None:
        windows = [7, 30]

    result = pd.DataFrame(index=series.index)
    for w in windows:
        result[f"MA_{w}"] = series.rolling(window=w, min_periods=1).mean()
    return result


def compute_daily_returns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute percentage daily returns for every column in *df*.

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame.

    Returns
    -------
    pd.DataFrame
        Daily-return DataFrame (first row will be NaN and is dropped).
    """
    return df.pct_change().dropna()


def format_correlation_value(value: float) -> str:
    """
    Return a human-readable strength label for a Pearson correlation.

    Parameters
    ----------
    value : float
        Correlation coefficient in [-1, 1].

    Returns
    -------
    str
        Label such as 'Strong positive', 'Weak negative', etc.
    """
    abs_val = abs(value)
    direction = "positive" if value >= 0 else "negative"

    if abs_val >= 0.8:
        strength = "Very strong"
    elif abs_val >= 0.6:
        strength = "Strong"
    elif abs_val >= 0.4:
        strength = "Moderate"
    elif abs_val >= 0.2:
        strength = "Weak"
    else:
        strength = "Very weak"

    return f"{strength} {direction}"


def get_summary_stats(series: pd.Series) -> dict:
    """
    Return a dictionary of key descriptive statistics for a price series.

    Parameters
    ----------
    series : pd.Series
        Closing-price series.

    Returns
    -------
    dict
        Keys: 'mean', 'std', 'min', 'max', 'total_return_pct'
    """
    if series.empty:
        return {}

    total_return = ((series.iloc[-1] / series.iloc[0]) - 1) * 100

    return {
        "mean": round(series.mean(), 2),
        "std": round(series.std(), 2),
        "min": round(series.min(), 2),
        "max": round(series.max(), 2),
        "total_return_pct": round(total_return, 2),
    }
