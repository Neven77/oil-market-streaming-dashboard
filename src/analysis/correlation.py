"""
correlation.py
--------------
Computes correlation statistics between the oil-price series and each
individual stock in the dataset.
"""

import pandas as pd
import numpy as np


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return the pairwise Pearson correlation matrix for all columns in *df*.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame whose columns are price (or return) series.

    Returns
    -------
    pd.DataFrame
        Square correlation matrix with values in [-1, 1].
    """
    return df.corr(method="pearson")


def compute_rolling_correlation(
    df: pd.DataFrame,
    oil_col: str,
    stock_col: str,
    window: int = 30,
) -> pd.Series:
    """
    Compute a rolling Pearson correlation between the oil price series and a
    single stock series over a sliding window.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing at least *oil_col* and *stock_col*.
    oil_col : str
        Column name of the oil-price series.
    stock_col : str
        Column name of the stock-price series.
    window : int
        Look-back window in trading days (default 30).

    Returns
    -------
    pd.Series
        Date-indexed rolling correlation; first (window - 1) values are NaN.
    """
    return df[oil_col].rolling(window).corr(df[stock_col])


def compute_return_correlation(
    df: pd.DataFrame,
    oil_col: str,
) -> pd.DataFrame:
    """
    Compute pairwise Pearson correlations of *daily percentage returns*
    (instead of raw price levels) to remove the unit-root effect.

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame.
    oil_col : str
        Column name of the oil-price series (used only to identify oil in the
        result – the correlation covers all columns).

    Returns
    -------
    pd.DataFrame
        Correlation matrix of daily returns.
    """
    returns = df.pct_change().dropna()
    return returns.corr(method="pearson")


def summarise_correlations(
    df: pd.DataFrame,
    oil_col: str,
) -> pd.DataFrame:
    """
    Build a tidy summary table showing, for each stock, the correlation with
    the oil series – both on price levels and on daily returns.

    Parameters
    ----------
    df : pd.DataFrame
        Raw price DataFrame.
    oil_col : str
        Column name of the oil-price series.

    Returns
    -------
    pd.DataFrame
        Columns: 'Asset', 'Price Correlation', 'Return Correlation'
    """
    price_corr = compute_correlation_matrix(df)[oil_col]
    return_corr = compute_return_correlation(df, oil_col)[oil_col]

    stock_cols = [c for c in df.columns if c != oil_col]
    rows = []
    for col in stock_cols:
        rows.append(
            {
                "Asset": col,
                "Price Correlation": round(price_corr.get(col, np.nan), 4),
                "Return Correlation": round(return_corr.get(col, np.nan), 4),
            }
        )

    return pd.DataFrame(rows).set_index("Asset")
