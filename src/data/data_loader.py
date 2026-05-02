from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from typing import Dict

import pandas as pd
import yfinance as yf

OIL_BENCHMARKS: Dict[str, str] = {
    "Brent": "BZ=F",
    "WTI": "CL=F",
}

STOCK_TICKERS: Dict[str, str] = {
    "ExxonMobil": "XOM",
    "Chevron": "CVX",
    "Shell": "SHEL",
    "Occidental Petroleum": "OXY",
}


class BaseDataLoader(ABC):
    """Contract for pluggable market data providers."""

    @abstractmethod
    def fetch_price_series(self, symbol: str, start_date: date, end_date: date) -> pd.Series:
        """Return a daily close-price series for the given market symbol."""


class YahooFinanceDataLoader(BaseDataLoader):
    """Default Yahoo Finance implementation."""

    def fetch_price_series(self, symbol: str, start_date: date, end_date: date) -> pd.Series:
        return fetch_adjusted_close(symbol, start_date, end_date)


def _extract_close_prices(downloaded: pd.DataFrame, symbol: str) -> pd.Series:
    """Extract close prices independent of yfinance return shape."""
    if downloaded.empty:
        raise ValueError(f"No market data returned for symbol '{symbol}'.")

    if isinstance(downloaded.columns, pd.MultiIndex):
        if ("Close", symbol) in downloaded.columns:
            series = downloaded[("Close", symbol)]
        elif "Close" in downloaded.columns.get_level_values(0):
            close_frame = downloaded["Close"]
            if isinstance(close_frame, pd.Series):
                series = close_frame
            else:
                series = close_frame.iloc[:, 0]
        else:
            series = downloaded.iloc[:, 0]
    else:
        series = downloaded.get("Close", downloaded.iloc[:, 0])

    series = pd.to_numeric(series, errors="coerce")
    return series.rename(symbol)


def fetch_adjusted_close(symbol: str, start_date: date, end_date: date) -> pd.Series:
    """Download daily close prices for a symbol."""
    downloaded = yf.download(
        symbol,
        start=start_date,
        end=end_date,
        interval="1d",
        auto_adjust=False,
        progress=False,
        group_by="column",
    )
    prices = _extract_close_prices(downloaded, symbol)
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    return prices


def load_market_data(
    oil_symbol: str,
    selected_stocks: Dict[str, str],
    start_date: date,
    end_date: date,
    loader: BaseDataLoader | None = None,
) -> pd.DataFrame:
    """Load and align oil plus selected stock prices into one table."""
    if not selected_stocks:
        raise ValueError("At least one stock ticker must be selected.")

    data_loader = loader or YahooFinanceDataLoader()
    all_series: list[pd.Series] = [
        data_loader.fetch_price_series(oil_symbol, start_date, end_date).rename("Oil")
    ]

    for display_name, ticker in selected_stocks.items():
        stock_series = data_loader.fetch_price_series(ticker, start_date, end_date).rename(display_name)
        all_series.append(stock_series)

    merged = pd.concat(all_series, axis=1).sort_index()
    merged = merged.ffill().bfill().dropna(how="all")

    if merged.empty:
        raise ValueError("No aligned data available for the selected parameters.")

    return merged
