from __future__ import annotations

import pandas as pd


def profile_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    total_rows = max(len(df), 1)
    records: list[dict[str, object]] = []
    for col in df.columns:
        series = df[col]
        missing = int(series.isna().sum())
        row: dict[str, object] = {
            "column": str(col),
            "dtype": str(series.dtype),
            "missing_count": missing,
            "missing_pct": round((missing / total_rows) * 100, 2),
            "unique_count": int(series.nunique(dropna=True)),
        }
        if pd.api.types.is_numeric_dtype(series):
            non_null = series.dropna()
            row["min"] = float(non_null.min()) if not non_null.empty else None
            row["max"] = float(non_null.max()) if not non_null.empty else None
            row["mean"] = round(float(non_null.mean()), 2) if not non_null.empty else None
        else:
            row["min"] = None
            row["max"] = None
            row["mean"] = None
        records.append(row)
    return pd.DataFrame(records)