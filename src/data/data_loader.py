"""
data_loader.py
--------------
Responsible for fetching historical market data from external sources.

Currently uses yfinance as the primary data provider.
The module is structured so that alternative data providers (e.g. Alpha Vantage,
Quandl, proprietary APIs) can be added in the future by implementing additional
loader classes that share the same interface.
"""

import yfinance as yf
import pandas as pd
import requests
from typing import Optional


# ---------------------------------------------------------------------------
# Ticker symbols
# ---------------------------------------------------------------------------

# Crude oil benchmark traded as a futures contract on ICE
BRENT_TICKER = "BZ=F"

# WTI (West Texas Intermediate) crude oil futures on NYMEX
WTI_TICKER = "CL=F"

# Energy-sector stocks covered by this dashboard
ENERGY_STOCKS: dict[str, str] = {
    "ExxonMobil (XOM)": "XOM",
    "Chevron (CVX)": "CVX",
    "Shell (SHEL)": "SHEL",
    "Occidental (OXY)": "OXY",
}

# Human-readable labels mapped to oil-price tickers
OIL_TICKERS: dict[str, str] = {
    "Brent Crude": BRENT_TICKER,
    "WTI Crude": WTI_TICKER,
}


# ---------------------------------------------------------------------------
# Base loader interface
# ---------------------------------------------------------------------------


class BaseDataLoader:
    """
    Abstract-style base class that defines the interface every data loader
    must implement.  Concrete loaders (e.g. YFinanceLoader) inherit from this.
    """

    def fetch_price_series(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
    ) -> pd.Series:
        """Return a daily close-price Series indexed by date."""
        raise NotImplementedError


# ---------------------------------------------------------------------------
# yfinance loader
# ---------------------------------------------------------------------------


class YFinanceLoader(BaseDataLoader):
    """
    Data loader that retrieves historical daily closing prices via yfinance.

    Parameters
    ----------
    None – the class is stateless; all state lives in the method arguments.
    """

    def fetch_price_series(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
    ) -> pd.Series:
        """
        Download the daily adjusted close price for *ticker* between
        *start_date* and *end_date* (both ISO-8601 strings, e.g. '2022-01-01').

        Returns
        -------
        pd.Series
            Date-indexed float series of closing prices.  Returns an empty
            Series if the download fails or produces no data.
        """
        try:
            raw = yf.download(
                ticker,
                start=start_date,
                end=end_date,
                progress=False,
                auto_adjust=True,
            )
        except (requests.exceptions.RequestException, ConnectionError, OSError):
            # Network-level failures: return an empty Series so the caller can
            # handle missing data gracefully.
            return pd.Series(dtype=float, name=ticker)
        except ValueError:
            # yfinance raises ValueError for unrecognised ticker symbols.
            return pd.Series(dtype=float, name=ticker)

        if raw.empty:
            return pd.Series(dtype=float, name=ticker)

        # yfinance may return a MultiIndex column when a single ticker is
        # requested; flatten to a plain Index in that case.
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = raw.columns.droplevel(1)

        series = raw["Close"].squeeze()
        series.name = ticker
        series.index = pd.to_datetime(series.index)
        return series.dropna()


# ---------------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------------


def load_all_data(
    oil_ticker: str,
    stock_tickers: list[str],
    start_date: str,
    end_date: str,
    loader: Optional[BaseDataLoader] = None,
) -> pd.DataFrame:
    """
    Download closing prices for the oil benchmark and all selected stocks
    and return them aligned in a single DataFrame.

    Parameters
    ----------
    oil_ticker : str
        Ticker symbol for the oil-price series (e.g. 'BZ=F').
    stock_tickers : list[str]
        Ticker symbols for the energy stocks to include.
    start_date : str
        Inclusive start date in 'YYYY-MM-DD' format.
    end_date : str
        Exclusive end date in 'YYYY-MM-DD' format.
    loader : BaseDataLoader, optional
        Concrete loader instance to use.  Defaults to YFinanceLoader.

    Returns
    -------
    pd.DataFrame
        Columns are ticker symbols; index is a DatetimeIndex.
        Only rows where *all* columns have non-NaN values are kept
        (inner join on trading dates).
    """
    if loader is None:
        loader = YFinanceLoader()

    all_tickers = [oil_ticker] + list(stock_tickers)
    series_list: list[pd.Series] = []

    for ticker in all_tickers:
        s = loader.fetch_price_series(ticker, start_date, end_date)
        if not s.empty:
            series_list.append(s)

    if not series_list:
        return pd.DataFrame()

    # Align all series on the same date index (inner join → common trading days)
    df = pd.concat(series_list, axis=1, join="inner")
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()

    return df
