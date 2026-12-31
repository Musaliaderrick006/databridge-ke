# Architecture - DataBridge KE

1. **Ingestion (src/app.py, src/sample_data.py):** Accepts CSV/XLSX uploads or falls back to a deterministic Kenyan SME sales generator with injected defects.
2. **Cleaning & Quarantine (src/cleaning.py):** Normalizes columns, deduplicates rows, validates dates/numerics, and splits clean_df, quarantined_df, and CleaningReport.
3. **Analytics (src/analytics.py):** Runs in-memory DuckDB queries for monthly KPIs, MoM growth, z-score anomalies, and top products.
4. **Reporting (src/reporting.py):** Exports Summary, Monthly_Trends, Top_Products, Clean_Data, and Quarantined into an .xlsx workbook via OpenPyXL.
