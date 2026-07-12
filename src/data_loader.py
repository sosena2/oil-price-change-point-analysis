"""Data loading utilities with validation and error handling."""
import os
import pandas as pd


REQUIRED_PRICE_COLUMNS = {"Date", "Price"}
REQUIRED_EVENT_COLUMNS = {"event_id", "date", "event_name", "category", "description"}


def load_price_data(filepath: str) -> pd.DataFrame:
    """Load and validate the Brent oil price series.

    Raises:
        FileNotFoundError: if filepath does not exist.
        ValueError: if required columns are missing or the file is empty.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Price data file not found at: {filepath}")

    df = pd.read_csv(filepath)

    if df.empty:
        raise ValueError(f"Price data file at {filepath} is empty.")

    missing = REQUIRED_PRICE_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Price data missing required columns: {missing}")

    df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=False, errors="coerce")

    bad_rows = df["Date"].isna().sum()
    if bad_rows > 0:
        raise ValueError(
            f"{bad_rows} row(s) had unparseable dates. Inspect df[df['Date'].isna()] before proceeding."
        )

    df = df.sort_values("Date").reset_index(drop=True)
    df = df.rename(columns={"Price": "price"})
    return df


def load_events_data(filepath: str) -> pd.DataFrame:
    """Load and validate the structured events dataset.

    Raises:
        FileNotFoundError: if filepath does not exist.
        ValueError: if required columns are missing, file is empty, or fewer
            than 10 events are present (per assignment minimum).
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Events file not found at: {filepath}")

    events = pd.read_csv(filepath)

    if events.empty:
        raise ValueError(f"Events file at {filepath} is empty.")

    missing = REQUIRED_EVENT_COLUMNS - set(events.columns)
    if missing:
        raise ValueError(f"Events file missing required columns: {missing}")

    if len(events) < 10:
        raise ValueError(f"Events file has only {len(events)} rows; minimum 10 required.")

    events["date"] = pd.to_datetime(events["date"], errors="coerce")
    bad_rows = events["date"].isna().sum()
    if bad_rows > 0:
        raise ValueError(f"{bad_rows} event row(s) had unparseable dates.")

    return events.sort_values("date").reset_index(drop=True)