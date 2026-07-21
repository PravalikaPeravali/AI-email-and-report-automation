"""
data_loader.py
--------------
Handles loading and cleaning of sales data from CSV or Excel files.
"""

import os
import pandas as pd


def load_data(filepath: str) -> pd.DataFrame:
    """
    Load a CSV or Excel file into a pandas DataFrame.

    Args:
        filepath: Path to the CSV or Excel file.

    Returns:
        A raw pandas DataFrame.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Data file not found: {filepath}")

    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".csv":
        df = pd.read_csv(filepath)
    elif ext in (".xls", ".xlsx"):
        df = pd.read_excel(filepath)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Use CSV or Excel.")

    print(f"[OK] Data Loaded Successfully  |  Rows: {len(df)}  |  Columns: {list(df.columns)}")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the DataFrame:
      - Remove duplicate rows
      - Drop rows where both Sales and Quantity are missing
      - Fill remaining missing numeric values with column median
      - Parse the Date column to datetime

    Args:
        df: Raw DataFrame from load_data().

    Returns:
        Cleaned DataFrame.
    """
    original_rows = len(df)

    # 1. Remove exact duplicates
    df = df.drop_duplicates()

    # 2. Drop rows where critical columns are all NaN
    df = df.dropna(subset=["Sales", "Quantity"], how="all")

    # 3. Fill remaining numeric NaN values with column median
    numeric_cols = df.select_dtypes(include="number").columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

    # 4. Fill missing Product names with "Unknown"
    if "Product" in df.columns:
        df["Product"] = df["Product"].fillna("Unknown").str.strip()

    # 5. Parse Date column — try explicit formats first to avoid UserWarning
    if "Date" in df.columns:
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y", "%d %b %Y"):
            parsed = pd.to_datetime(df["Date"], format=fmt, errors="coerce")
            if parsed.notna().sum() > 0:
                df["Date"] = parsed
                break
        else:
            # Last resort: infer without triggering warning (suppress it)
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
        df = df.dropna(subset=["Date"])   # remove rows with unparseable dates
        df = df.sort_values("Date").reset_index(drop=True)

    # 6. Ensure Sales and Quantity are numeric
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce").fillna(0)
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)

    cleaned_rows = len(df)
    removed = original_rows - cleaned_rows
    print(f"[OK] Data Cleaned  |  {removed} duplicate/invalid rows removed  |  {cleaned_rows} rows remaining")

    return df


def load_and_clean(filepath: str) -> pd.DataFrame:
    """Convenience wrapper — load then clean in one call."""
    df = load_data(filepath)
    df = clean_data(df)
    return df


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df = load_and_clean(os.path.join(base, "data", "sales.csv"))
    print(df.head(10))
    print(df.dtypes)
