"""
lag_analysis.py
---------------
Analyses how a change in the oil price *leads* or *lags* a change in an
energy stock's price.

The key idea:
  - We compute the Pearson correlation between the oil-return series and the
    *shifted* (lagged) stock-return series for a range of lag values.
  - A positive lag means the oil price moved *before* the stock.
  - A negative lag means the stock moved *before* the oil price.
"""

import pandas as pd
import numpy as np


def compute_lag_correlations(
    df: pd.DataFrame,
    oil_col: str,
    stock_col: str,
    max_lag: int = 20,
) -> pd.Series:
    """
    Compute the Pearson correlation between the daily return of *oil_col* and
    the daily return of *stock_col* shifted by each integer lag in
    [-max_lag, +max_lag].

    A *positive* lag `k` means:
        corr(oil_return[t], stock_return[t - k])
    i.e. we ask "does the oil move today predict the stock k days ago?"
    In practice, analysts read this as "the stock *leads* oil by k days".

    Convention used here (matching the Streamlit slider label):
        lag > 0  → oil leads stock  (oil changed first)
        lag < 0  → stock leads oil  (stock changed first)
        lag = 0  → contemporaneous

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame with at least *oil_col* and *stock_col* columns.
    oil_col : str
        Column name for the oil-price series.
    stock_col : str
        Column name for the stock-price series.
    max_lag : int
        Maximum number of days to shift in either direction (default 20).

    Returns
    -------
    pd.Series
        Index = integer lag values (−max_lag … +max_lag),
        Values = Pearson correlation coefficient at that lag.
    """
    returns = df[[oil_col, stock_col]].pct_change().dropna()
    oil_ret = returns[oil_col]
    stock_ret = returns[stock_col]

    lags = range(-max_lag, max_lag + 1)
    correlations = {}
    for lag in lags:
        # Shift the stock return series; positive lag → stock is shifted back
        shifted_stock = stock_ret.shift(lag)
        # Drop NaNs introduced by the shift before computing correlation
        valid = pd.concat([oil_ret, shifted_stock], axis=1).dropna()
        if len(valid) < 5:  # too few observations
            correlations[lag] = np.nan
        else:
            correlations[lag] = valid.iloc[:, 0].corr(valid.iloc[:, 1])

    return pd.Series(correlations, name=f"lag_corr_{stock_col}")


def find_optimal_lag(lag_series: pd.Series) -> int:
    """
    Return the lag value with the *highest absolute* correlation, i.e. the
    number of days by which one series leads the other most strongly.

    Parameters
    ----------
    lag_series : pd.Series
        Output of :func:`compute_lag_correlations`.

    Returns
    -------
    int
        Lag with the maximum |correlation|.
    """
    return int(lag_series.abs().idxmax())


def build_lag_summary(
    df: pd.DataFrame,
    oil_col: str,
    max_lag: int = 20,
) -> pd.DataFrame:
    """
    Compute the optimal lag for every stock column in *df* and return a
    summary table.

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame.
    oil_col : str
        Column name of the oil-price series.
    max_lag : int
        Maximum lag to test.

    Returns
    -------
    pd.DataFrame
        Columns: 'Asset', 'Optimal Lag (days)', 'Max |Correlation|'
    """
    stock_cols = [c for c in df.columns if c != oil_col]
    rows = []
    for col in stock_cols:
        lag_series = compute_lag_correlations(df, oil_col, col, max_lag)
        opt_lag = find_optimal_lag(lag_series)
        max_corr = round(lag_series.abs().max(), 4)
        rows.append(
            {
                "Asset": col,
                "Optimal Lag (days)": opt_lag,
                "Max |Correlation|": max_corr,
            }
        )

    return pd.DataFrame(rows).set_index("Asset")
