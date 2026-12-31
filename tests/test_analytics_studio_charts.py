import pandas as pd
import pytest

from src.analytics.studio import (
    compute_correlation_matrix,
    compute_descriptive_stats,
    compute_groupby_summary,
    run_readonly_sql,
)
from src.visualisation.charts import build_chart, recommend_charts


def test_analytics_studio_stats_groupby_corr_and_sql_guardrails() -> None:
    df = pd.DataFrame(
        {
            "region": ["Nairobi", "Nairobi", "Kiambu", "Mombasa"],
            "product": ["Sugar", "Rice", "Flour", "Sugar"],
            "quantity": [20, 25, 15, 12],
            "revenue_kes": [3000.0, 4500.0, 2250.0, 1800.0],
        }
    )

    stats = compute_descriptive_stats(df)
    assert set(stats["column"]) == {"quantity", "revenue_kes"}
    rev_mean = float(stats.loc[stats["column"] == "revenue_kes", "mean"].iloc[0])
    assert rev_mean == 2887.5

    grouped = compute_groupby_summary(df, ["region"], "revenue_kes", "sum")
    assert grouped.iloc[0]["region"] == "Nairobi"
    assert float(grouped.iloc[0]["result_value"]) == 7500.0

    corr = compute_correlation_matrix(df)
    assert corr.loc["quantity", "revenue_kes"] > 0.9

    sql_df = run_readonly_sql(df, "SELECT region, SUM(revenue_kes) AS total FROM dataset GROUP BY region")
    assert len(sql_df) == 3

    with pytest.raises(ValueError):
        run_readonly_sql(df, "DROP TABLE dataset")

    with pytest.raises(ValueError):
        run_readonly_sql(df, "SELECT * FROM dataset; DELETE FROM dataset")


def test_chart_recommendations_and_builders() -> None:
    df = pd.DataFrame(
        {
            "month": ["2026-01", "2026-02", "2026-03"],
            "region": ["Nairobi", "Kiambu", "Mombasa"],
            "quantity": [10, 20, 15],
            "revenue_kes": [1500.0, 3200.0, 2400.0],
        }
    )
    recs = recommend_charts(df)
    assert "bar" in recs and "heatmap" in recs

    for chart_type in ["bar", "line", "pie", "histogram", "scatter", "box", "heatmap"]:
        fig = build_chart(df, chart_type, x_col="region", y_col="revenue_kes")
        assert fig is not None