from __future__ import annotations

from pathlib import Path

import pandas as pd

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}
MAX_FILE_BYTES = 25 * 1024 * 1024
MAX_ROWS = 250_000
MAX_COLUMNS = 100
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def validate_upload_metadata(filename: str, size_bytes: int) -> tuple[bool, str]:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file type '{ext or 'none'}'. Upload .csv or .xlsx."
    if size_bytes <= 0:
        return False, "Uploaded file is empty."
    if size_bytes > MAX_FILE_BYTES:
        return False, f"File exceeds the {MAX_FILE_BYTES // (1024 * 1024)} MB limit."
    return True, "OK"


def validate_dataframe_shape(df: pd.DataFrame) -> tuple[bool, str]:
    if df.empty or len(df.columns) == 0:
        return False, "File contains no usable rows or columns."
    if len(df) > MAX_ROWS:
        return False, f"Row count ({len(df):,}) exceeds the {MAX_ROWS:,} row limit."
    if len(df.columns) > MAX_COLUMNS:
        return False, f"Column count ({len(df.columns)}) exceeds the {MAX_COLUMNS} column limit."
    return True, "OK"


def sanitize_formula_cell(value: object) -> object:
    if isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
        return f"'{value}"
    return value


def sanitize_dataframe_for_export(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string"]).columns:
        out[col] = out[col].map(sanitize_formula_cell)
    return out