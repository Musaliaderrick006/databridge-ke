import streamlit as st

from src.cleaning.profiler import profile_dataframe
from src.cleaning.transformations import (
    drop_exact_duplicates,
    drop_missing_numeric,
    standardize_dates,
    trim_whitespace,
)
from src.utils.ui import numeric_columns, render_dataset_picker

st.title("Data Quality & Cleaning")
rec = render_dataset_picker()
if rec is not None:
    st.subheader("Column Profile")
    st.dataframe(profile_dataframe(rec.df), use_container_width=True)

    st.subheader("Opt-In Transformations")
    col1, col2 = st.columns(2)
    if col1.button("Trim Text Whitespace"):
        rec.df, entry = trim_whitespace(rec.df)
        rec.history.append(entry.__dict__)
        st.rerun()
    if col2.button("Drop Exact Duplicates"):
        rec.df, entry = drop_exact_duplicates(rec.df)
        rec.history.append(entry.__dict__)
        st.rerun()

    date_cols = list(rec.df.columns)
    selected_date = st.selectbox("Date column to standardize", date_cols)
    if st.button("Standardize Dates (YYYY-MM-DD)"):
        rec.df, entry = standardize_dates(rec.df, selected_date)
        rec.history.append(entry.__dict__)
        st.rerun()

    num_cols = numeric_columns(rec.df)
    selected_num = st.multiselect("Drop rows missing numeric values in", num_cols)
    if st.button("Drop Missing Numeric Rows") and selected_num:
        rec.df, entry = drop_missing_numeric(rec.df, selected_num)
        rec.history.append(entry.__dict__)
        st.rerun()

    if rec.history:
        st.subheader("Cleaning Audit Log")
        st.dataframe(rec.history, use_container_width=True)