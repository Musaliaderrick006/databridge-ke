import streamlit as st

from src.utils.ui import numeric_columns, render_dataset_picker
from src.visualisation.charts import build_chart, recommend_charts

st.title("Visualisations")
rec = render_dataset_picker()
if rec is not None:
    recs = recommend_charts(rec.df)
    st.caption(f"Recommended for this schema: {', '.join(recs)}")
    chart_type = st.selectbox("Chart type", ["bar", "line", "pie", "histogram", "scatter", "box", "heatmap"])
    cols = list(rec.df.columns)
    num_cols = numeric_columns(rec.df)
    x_col = st.selectbox("X / Names column", cols)
    y_col = st.selectbox("Y / Values column", num_cols or cols)
    fig = build_chart(rec.df, chart_type, x_col=x_col, y_col=y_col)
    st.plotly_chart(fig, use_container_width=True)