import duckdb
import streamlit as st

from src.analytics.studio import (
    compute_correlation_matrix,
    compute_descriptive_stats,
    compute_groupby_summary,
    run_readonly_sql,
)
from src.utils.ui import numeric_columns, render_dataset_picker

st.title("Analytics Studio")
rec = render_dataset_picker()
if rec is not None:
    st.subheader("Descriptive Statistics")
    st.dataframe(compute_descriptive_stats(rec.df), use_container_width=True)

    num_cols = numeric_columns(rec.df)
    group_cols = st.multiselect("Group by", list(rec.df.columns))
    if group_cols and num_cols:
        val_col = st.selectbox("Value column", num_cols)
        agg = st.selectbox("Aggregation", ["sum", "mean", "median", "min", "max", "count"])
        st.dataframe(compute_groupby_summary(rec.df, group_cols, val_col, agg), use_container_width=True)

    corr = compute_correlation_matrix(rec.df)
    if not corr.empty:
        st.subheader("Pearson Correlation")
        st.dataframe(corr, use_container_width=True)

    st.subheader("Read-Only DuckDB SQL")
    sql = st.text_area("Query (table: dataset)", "SELECT * FROM dataset LIMIT 20")
    if st.button("Run SQL"):
        try:
            st.dataframe(run_readonly_sql(rec.df, sql), use_container_width=True)
        except (ValueError, duckdb.Error) as exc:
            st.error(str(exc))