from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd


def compute_monthly_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["month", "revenue_kes", "units", "orders", "mom_growth_pct", "z_score", "is_anomaly"])

    con = duckdb.connect(":memory:")
    con.register("sales", df)
    monthly = con.execute(
        """
        SELECT
            month,
            SUM(revenue_kes) AS revenue_kes,
            SUM(quantity) AS units,
            COUNT(*) AS orders
        FROM sales
        GROUP BY month
        ORDER BY month
        """
    ).df()
    con.close()

    monthly["revenue_kes"] = monthly["revenue_kes"].astype(float)
    monthly["units"] = monthly["units"].astype(float)
    monthly["orders"] = monthly["orders"].astype(int)
    monthly["mom_growth_pct"] = monthly["revenue_kes"].pct_change().mul(100.0).round(2)

    mean_rev = float(monthly["revenue_kes"].mean())
    std_rev = float(monthly["revenue_kes"].std(ddof=0))
    if std_rev == 0.0 or np.isnan(std_rev):
        monthly["z_score"] = 0.0
    else:
        monthly["z_score"] = ((monthly["revenue_kes"] - mean_rev) / std_rev).round(2)

    monthly["is_anomaly"] = monthly["z_score"].abs() >= 1.5
    return monthly


def compute_top_products(df: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["product", "category", "revenue_kes", "units"])

    con = duckdb.connect(":memory:")
    con.register("sales", df)
    top = con.execute(
        """
        SELECT
            product,
            ANY_VALUE(category) AS category,
            SUM(revenue_kes) AS revenue_kes,
            SUM(quantity) AS units
        FROM sales
        GROUP BY product
        ORDER BY revenue_kes DESC
        LIMIT ?
        """,
        [limit],
    ).df()
    con.close()
    return top
