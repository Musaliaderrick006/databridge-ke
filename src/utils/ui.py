from __future__ import annotations

import pandas as pd
import streamlit as st

from src.utils.session import DatasetRecord, ensure_session_store


def init_ui_state() -> None:
    ensure_session_store(st.session_state)


def get_active_record() -> DatasetRecord | None:
    init_ui_state()
    active_id = st.session_state.get("active_dataset_id")
    datasets = st.session_state.get("datasets", {})
    if isinstance(datasets, dict) and active_id in datasets:
        rec = datasets[active_id]
        if isinstance(rec, DatasetRecord):
            return rec
    return None


def render_dataset_picker() -> DatasetRecord | None:
    init_ui_state()
    datasets = st.session_state.get("datasets", {})
    if not isinstance(datasets, dict) or not datasets:
        st.info("No dataset loaded yet. Go to **Datasets** to upload a CSV/XLSX or load sample data.")
        return None
    ids = list(datasets.keys())
    current = st.session_state.get("active_dataset_id")
    idx = ids.index(current) if current in ids else 0
    selected = st.selectbox(
        "Active dataset",
        options=ids,
        index=idx,
        format_func=lambda k: datasets[k].name,
    )
    st.session_state["active_dataset_id"] = selected
    return datasets[selected]


def numeric_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]