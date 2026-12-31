from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def recommend_charts(df: pd.DataFrame) -> list[str]:
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    non_numeric_cols = [c for c in df.columns if c not in numeric_cols]
    recommendations: list[str] = []

    if non_numeric_cols and numeric_cols:
        recommendations.extend(["bar", "line", "box"])
    if len(numeric_cols) >= 1:
        recommendations.append("histogram")
    if len(numeric_cols) >= 2:
        recommendations.extend(["scatter", "heatmap"])
    if non_numeric_cols and numeric_cols:
        recommendations.append("pie")
    return recommendations or ["histogram"]


def build_chart(
    df: pd.DataFrame,
    chart_type: str,
    x_col: str | None = None,
    y_col: str | None = None,
    color_col: str | None = None,
    title: str | None = None,
) -> go.Figure:
    chart_key = chart_type.lower().strip()
    chart_title = title or f"{chart_key.title()} Chart"
    color_arg = color_col if color_col and color_col in df.columns else None

    if chart_key == "bar":
        return px.bar(df, x=x_col, y=y_col, color=color_arg, title=chart_title)
    if chart_key == "line":
        return px.line(df, x=x_col, y=y_col, color=color_arg, markers=True, title=chart_title)
    if chart_key == "pie":
        return px.pie(df, names=x_col, values=y_col, title=chart_title)
    if chart_key == "histogram":
        return px.histogram(df, x=x_col or y_col, color=color_arg, title=chart_title)
    if chart_key == "scatter":
        return px.scatter(df, x=x_col, y=y_col, color=color_arg, title=chart_title)
    if chart_key == "box":
        return px.box(df, x=x_col, y=y_col, color=color_arg, title=chart_title)
    if chart_key == "heatmap":
        numeric_df = df.select_dtypes(include=[np.number])
        corr = numeric_df.corr(method="pearson").round(3)
        return px.imshow(corr, text_auto=True, aspect="auto", title=chart_title)

    raise ValueError(f"Unsupported chart type '{chart_type}'.")