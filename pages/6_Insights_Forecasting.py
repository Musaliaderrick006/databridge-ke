import streamlit as st

from src.insights.forecasting import forecast_linear_trend
from src.utils.ui import numeric_columns, render_dataset_picker

st.title("Insights & Forecasting")
rec = render_dataset_picker()
if rec is not None:
    num_cols = numeric_columns(rec.df)
    if not num_cols:
        st.warning("No numeric columns available for forecasting.")
    else:
        col = st.selectbox("Target numeric column", num_cols)
        horizon = st.slider("Forecast horizon (steps)", min_value=1, max_value=12, value=3)
        res = forecast_linear_trend(rec.df[col], horizon=horizon)
        if res.warning:
            st.warning(res.warning)
        c1, c2, c3 = st.columns(3)
        c1.metric("Slope", res.slope)
        c2.metric("Intercept", res.intercept)
        c3.metric("RMSE", res.rmse)
        st.line_chart(res.table.set_index("period")[["actual", "forecast", "lower_bound", "upper_bound"]])
        st.dataframe(res.table, use_container_width=True)