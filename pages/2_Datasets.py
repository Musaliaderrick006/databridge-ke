import pandas as pd
import streamlit as st

from src.ingestion.excel_loader import list_excel_sheets, load_excel_sheet
from src.ingestion.validators import validate_dataframe_shape, validate_upload_metadata
from src.utils.session import register_dataset
from src.utils.ui import init_ui_state, render_dataset_picker

init_ui_state()
st.title("Datasets & Ingestion")

uploaded = st.file_uploader("Upload CSV or XLSX", type=["csv", "xlsx"])
if uploaded is not None:
    raw_bytes = uploaded.getvalue()
    ok, msg = validate_upload_metadata(uploaded.name, len(raw_bytes))
    if not ok:
        st.error(msg)
    else:
        if uploaded.name.lower().endswith(".xlsx"):
            sheets = list_excel_sheets(raw_bytes)
            sheet = st.selectbox("Worksheet", sheets)
            df = load_excel_sheet(raw_bytes, sheet)
            label = f"{uploaded.name} [{sheet}]"
        else:
            df = pd.read_csv(uploaded)
            label = uploaded.name

        shape_ok, shape_msg = validate_dataframe_shape(df)
        if not shape_ok:
            st.error(shape_msg)
        elif st.button("Register Dataset", type="primary"):
            ds_id = f"ds_{len(st.session_state['datasets']) + 1}"
            register_dataset(st.session_state, ds_id, label, "upload", df)
            st.success(f"Registered '{label}' ({len(df):,} rows).")

render_dataset_picker()