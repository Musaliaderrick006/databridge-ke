import streamlit as st

from src.ingestion.validators import sanitize_dataframe_for_export
from src.reports.pdf_report import build_pdf_report
from src.utils.ui import render_dataset_picker

st.title("Reports & Exports")
rec = render_dataset_picker()
if rec is not None:
    safe_df = sanitize_dataframe_for_export(rec.df)
    st.download_button(
        "Download Safe CSV",
        data=safe_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{rec.dataset_id}_clean.csv",
        mime="text/csv",
    )

    kpis = {"Rows": f"{len(rec.df):,}", "Columns": f"{len(rec.df.columns):,}", "Steps": str(len(rec.history))}
    notes = [str(h.get("details", "")) for h in rec.history if h.get("details")]
    pdf_bytes = build_pdf_report(
        title="DataBridge KE Executive Report",
        dataset_name=rec.name,
        kpis=kpis,
        quality_notes=notes,
        methodology="Opt-in cleaning, DuckDB analytics studio, and linear trend forecasting.",
        caveats=["Verify source records and small-sample forecast intervals before policy/financial decisions."],
    )
    st.download_button(
        "Download PDF Report",
        data=pdf_bytes,
        file_name=f"{rec.dataset_id}_report.pdf",
        mime="application/pdf",
    )