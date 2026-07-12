"""Preprocessing and stationarity utilities."""
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller


def compute_log_returns(df: pd.DataFrame, price_col: str = "price") -> pd.DataFrame:
    """Add log_price and log_return columns; drops the first NaN row.

    Raises:
        ValueError: if price_col is missing or contains non-positive values.
    """
    if price_col not in df.columns:
        raise ValueError(f"Column '{price_col}' not found in dataframe.")

    if (df[price_col] <= 0).any():
        raise ValueError(f"Column '{price_col}' contains non-positive values; log() undefined.")

    out = df.copy()
    out["log_price"] = np.log(out[price_col])
    out["log_return"] = out["log_price"].diff()
    return out.dropna(subset=["log_return"]).reset_index(drop=True)


def run_adf_test(series: pd.Series, label: str = "series") -> dict:
    """Run the Augmented Dickey-Fuller test and return a structured result.

    Raises:
        ValueError: if the series is empty or all-NaN.
    """
    clean = series.dropna()
    if clean.empty:
        raise ValueError(f"Cannot run ADF test on '{label}': series is empty after dropping NaNs.")

    stat, pvalue, *_ = adfuller(clean)
    return {
        "label": label,
        "statistic": stat,
        "p_value": pvalue,
        "is_stationary": pvalue < 0.05,
    }