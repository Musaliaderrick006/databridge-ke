from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import pandas as pd


@dataclass(frozen=True)
class CleaningHistoryEntry:
    operation: str
    rows_before: int
    rows_after: int
    details: str
    timestamp_utc: str


def trim_whitespace(df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningHistoryEntry]:
    out = df.copy()
    text_cols = out.select_dtypes(include=["object", "string"]).columns
    trimmed_cells = 0
    for col in text_cols:
        before = out[col].astype("string")
        after = before.str.strip()
        trimmed_cells += int((before.fillna("") != after.fillna("")).sum())
        out[col] = after
    entry = CleaningHistoryEntry(
        operation="trim_whitespace",
        rows_before=len(df),
        rows_after=len(out),
        details=f"Trimmed whitespace across {trimmed_cells} text cells.",
        timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    return out, entry


def drop_exact_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningHistoryEntry]:
    out = df.drop_duplicates().reset_index(drop=True)
    removed = len(df) - len(out)
    entry = CleaningHistoryEntry(
        operation="drop_exact_duplicates",
        rows_before=len(df),
        rows_after=len(out),
        details=f"Removed {removed} exact duplicate rows.",
        timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    return out, entry


def standardize_dates(df: pd.DataFrame, column: str) -> tuple[pd.DataFrame, CleaningHistoryEntry]:
    out = df.copy()
    parsed = pd.to_datetime(out[column], errors="coerce", format="mixed")
    valid_count = int(parsed.notna().sum())
    out[column] = parsed.dt.strftime("%Y-%m-%d").where(parsed.notna(), out[column])
    entry = CleaningHistoryEntry(
        operation="standardize_dates",
        rows_before=len(df),
        rows_after=len(out),
        details=f"Standardized {valid_count} dates in '{column}' to YYYY-MM-DD.",
        timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    return out, entry


def drop_missing_numeric(
    df: pd.DataFrame, columns: list[str]
) -> tuple[pd.DataFrame, CleaningHistoryEntry]:
    existing = [c for c in columns if c in df.columns]
    if not existing:
        entry = CleaningHistoryEntry(
            operation="drop_missing_numeric",
            rows_before=len(df),
            rows_after=len(df),
            details="No matching numeric columns found.",
            timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        return df.copy(), entry
    out = df.dropna(subset=existing).reset_index(drop=True)
    removed = len(df) - len(out)
    entry = CleaningHistoryEntry(
        operation="drop_missing_numeric",
        rows_before=len(df),
        rows_after=len(out),
        details=f"Dropped {removed} rows with missing values in {existing}.",
        timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    return out, entry