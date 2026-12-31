import streamlit as st

from src.utils.ui import get_active_record, init_ui_state

init_ui_state()
st.title("DataBridge KE — Overview")
st.caption("Modular analytics, opt-in cleaning, forecasting, PDF reporting, and Kenya Open Data.")

rec = get_active_record()
if rec is None:
    st.info("Upload a CSV/XLSX on **Datasets** or explore **Kenya Open Data** to begin.")
else:
    c1, c2, c3 = st.columns(3)
    c1.metric("Active Dataset", rec.name)
    c2.metric("Rows", f"{len(rec.df):,}")
    c3.metric("Columns", f"{len(rec.df.columns):,}")
    st.dataframe(rec.df.head(25), use_container_width=True)