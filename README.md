## DataBridge KE

Data analytics, data-quality auditing, and decision-support platform built in Python to transform raw SME sales spreadsheets into clean datasets, DuckDB-powered KPIs, anomaly flags, and executive Excel reports.

## Key Features
- **CSV/XLSX Upload & Audit:** Normalizes headers, deduplicates exact records, standardizes regions and categories, and quarantines invalid rows.
- **DuckDB Analytics Engine:** Fast in-memory SQL aggregations for monthly revenue, units sold, order counts, and top products (KES).
- **Growth & Anomaly Detection:** Computes month-over-month (MoM) revenue growth and flags abnormal months using population z-score (|z| >= 1.5).
- **Decision-Ready Exports:** Download filtered clean CSVs or a multi-sheet .xlsx executive workbook.
- **CI Quality Gates:** GitHub Actions runs ruff and pytest on every push.

## Tech Stack
Python 3.13, Streamlit, Pandas, NumPy, DuckDB, Plotly, OpenPyXL, Ruff, Pytest.

## Local Setup
1. git clone https://github.com/Musaliaderrick006/databridge-ke.git
2. cd databridge-ke
3. python -m venv .venv && .\.venv\Scripts\Activate.ps1
4. pip install -r requirements.txt
5. streamlit run src\app.py
