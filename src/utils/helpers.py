from __future__ import annotations

import pandas as pd


def normalize_to_base_100(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize every column so the first valid value equals 100."""
    normalized = data.copy()
    for column in normalized.columns:
        first_valid_index = normalized[column].first_valid_index()
        if first_valid_index is None:
            continue
        base_value = normalized.at[first_valid_index, column]
        if base_value == 0:
            continue
        normalized[column] = normalized[column] / base_value * 100
    return normalized


def add_moving_averages(
    data: pd.DataFrame,
    column: str,
    windows: tuple[int, ...] = (7, 30),
) -> pd.DataFrame:
    """Return a frame with a source series plus moving average columns."""
    if column not in data.columns:
        raise KeyError(f"Column '{column}' does not exist.")

    output = pd.DataFrame(index=data.index)
    output[column] = data[column]

    for window in windows:
        output[f"{column}_MA_{window}"] = data[column].rolling(window=window).mean()

    return output


def format_signed_lag(lag_value: int) -> str:
    """Format lag values for a user-facing metric card."""
    if lag_value > 0:
        return f"+{lag_value} days (oil leads)"
    if lag_value < 0:
        return f"{lag_value} days (stock leads)"
    return "0 days (synchronous)"
