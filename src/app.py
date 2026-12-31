from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import compute_monthly_metrics, compute_top_products
from src.cleaning import clean_sales_dataframe
from src.reporting import build_excel_report
from src.sample_data import generate_sample_sales

st.set_page_config(page_title="DataBridge KE", layout="wide")
st.title("DataBridge KE")
st.caption("SME sales analytics, data-quality auditing, and decision support (KES)")

uploaded = st.file_uploader("Upload CSV or XLSX sales file", type=["csv", "xlsx"])
if uploaded is not None:
    raw_df = pd.read_csv(uploaded) if uploaded.name.lower().endswith(".csv") else pd.read_excel(uploaded)
else:
    st.info("Showing deterministic sample dataset with injected defects. Upload a CSV/XLSX to analyze your own file.")
    raw_df = generate_sample_sales(rows=240, seed=42)

clean_df, quarantined_df, report = clean_sales_dataframe(raw_df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Clean Revenue (KES)", f"{report.total_revenue_kes:,.0f}")
c2.metric("Clean Rows", f"{report.clean_rows:,}")
c3.metric("Duplicates Removed", f"{report.duplicates_removed:,}")
c4.metric("Quarantined Rows", f"{report.quarantined_rows:,}")

regions = sorted(clean_df["region"].dropna().unique().tolist())
categories = sorted(clean_df["category"].dropna().unique().tolist())

f1, f2 = st.columns(2)
selected_regions = f1.multiselect("Regions", regions, default=regions)
selected_categories = f2.multiselect("Categories", categories, default=categories)

filtered_df = clean_df[
    clean_df["region"].isin(selected_regions) & clean_df["category"].isin(selected_categories)
]

if filtered_df.empty:
    st.warning("No rows match the active filters.")
else:
    monthly_df = compute_monthly_metrics(filtered_df)
    top_products_df = compute_top_products(filtered_df, limit=5)

    con = duckdb.connect(":memory:")
    con.register("sales", filtered_df)
    region_df = con.execute(
        """
        SELECT region, SUM(revenue_kes) AS revenue_kes
        FROM sales
        GROUP BY region
        ORDER BY revenue_kes DESC
        """
    ).df()
    con.close()

    g1, g2 = st.columns(2)
    g1.plotly_chart(px.line(monthly_df, x="month", y="revenue_kes", markers=True, title="Monthly Revenue (KES)"), width="stretch")
    g2.plotly_chart(px.bar(region_df, x="region", y="revenue_kes", title="Revenue by Region (KES)"), width="stretch")

    t1, t2 = st.columns(2)
    t1.subheader("Monthly Growth & Anomaly Flags")
    t1.dataframe(monthly_df, width="stretch")
    t2.subheader("Top Products (KES)")
    t2.dataframe(top_products_df, width="stretch")

    d1, d2 = st.columns(2)
    d1.download_button(
        "Download Cleaned CSV",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="databridge_ke_clean_sales.csv",
        mime="text/csv",
    )
    excel_bytes = build_excel_report(filtered_df, quarantined_df, monthly_df, top_products_df, report)
    d2.download_button(
        "Download Executive Excel Report (.xlsx)",
        data=excel_bytes,
        file_name="databridge_ke_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

with st.expander(f"Quarantined Rows ({len(quarantined_df)})"):
    st.dataframe(quarantined_df, width="stretch")