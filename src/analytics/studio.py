from __future__ import annotations

import re

import duckdb
import numpy as np
import pandas as pd

ALLOWED_AGGS = {"sum", "mean", "median", "min", "max", "count"}
BLOCKED_SQL_PATTERN = re.compile(
    r"\b(DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|COPY|ATTACH|DETACH|PRAGMA|EXPORT|IMPORT|INSTALL|LOAD)\b",
    re.IGNORECASE,
)


def compute_descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    if not numeric_cols:
        return pd.DataFrame(
            columns=["column", "count", "sum", "mean", "median", "std", "min", "max", "q25", "q75"]
        )

    rows: list[dict[str, object]] = []
    for col in numeric_cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if s.empty:
            rows.append(
                {
                    "column": col,
                    "count": 0,
                    "sum": 0.0,
                    "mean": None,
                    "median": None,
                    "std": None,
                    "min": None,
                    "max": None,
                    "q25": None,
                    "q75": None,
                }
            )
            continue
        q25, q75 = np.percentile(s, [25, 75])
        rows.append(
            {
                "column": col,
                "count": int(s.count()),
                "sum": round(float(s.sum()), 2),
                "mean": round(float(s.mean()), 2),
                "median": round(float(s.median()), 2),
                "std": round(float(s.std(ddof=0)), 2),
                "min": round(float(s.min()), 2),
                "max": round(float(s.max()), 2),
                "q25": round(float(q25), 2),
                "q75": round(float(q75), 2),
            }
        )
    return pd.DataFrame(rows)


def compute_groupby_summary(
    df: pd.DataFrame,
    group_by: list[str],
    value_col: str,
    agg: str = "sum",
) -> pd.DataFrame:
    agg_norm = agg.lower().strip()
    if agg_norm not in ALLOWED_AGGS:
        raise ValueError(f"Unsupported aggregation '{agg}'. Allowed: {sorted(ALLOWED_AGGS)}")
    if not group_by:
        raise ValueError("Select at least one group-by column.")
    for col in [*group_by, value_col]:
        if col not in df.columns:
            raise KeyError(f"Column '{col}' not found in dataframe.")

    con = duckdb.connect(":memory:")
    con.register("dataset", df)
    group_sql = ", ".join(f'"{c}"' for c in group_by)
    sql_agg = "COUNT(*)" if agg_norm == "count" else f'{agg_norm.upper()}("{value_col}")'
    query = f"""
        SELECT
            {group_sql},
            {sql_agg} AS result_value
        FROM dataset
        GROUP BY {group_sql}
        ORDER BY result_value DESC
    """
    result = con.execute(query).df()
    con.close()
    return result


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] < 2:
        return pd.DataFrame()
    return numeric_df.corr(method="pearson").round(3)


def run_readonly_sql(df: pd.DataFrame, query: str) -> pd.DataFrame:
    cleaned = query.strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("SQL query cannot be empty.")
    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not allowed.")
    if BLOCKED_SQL_PATTERN.search(cleaned):
        raise ValueError("Only read-only SELECT or WITH queries are permitted.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Query must begin with SELECT or WITH.")

    con = duckdb.connect(":memory:")
    con.register("dataset", df)
    try:
        return con.execute(cleaned).df()
    finally:
        con.close()