# DataBridge KE

Data analytics, data-quality auditing, and decision-support platform built in Python to transform raw SME sales spreadsheets into clean datasets, DuckDB-powered KPIs, anomaly flags, and executive Excel reports.

## Key Features
- **CSV/XLSX Upload & Audit:** Normalizes headers, deduplicates exact records, standardizes regions and categories, and quarantines invalid rows (not-a-date, negative quantities, missing numeric values).
- **DuckDB Analytics Engine:** Fast in-memory SQL aggregations for monthly revenue, units sold, order counts, and top products (KES).
- **Growth & Anomaly Detection:** Computes month-over-month (MoM) revenue growth and flags abnormal months using population z-score (|z| >= 1.5).
- **Decision-Ready Exports:** Download filtered clean CSVs or a multi-sheet .xlsx executive workbook (Summary, Monthly_Trends, Top_Products, Clean_Data, Quarantined).
- **CI Quality Gates:** GitHub Actions runs ruff check . and pytest on every push and pull request.

## Tech Stack
- **Language:** Python 3.13
- **App / UI:** Streamlit
- **Data & SQL Engine:** Pandas, NumPy, DuckDB
- **Visualization & Reporting:** Plotly, OpenPyXL
- **Quality & CI:** Ruff, Pytest, GitHub Actions

## Local Setup
1. Clone https://github.com/Musaliaderrick006/databridge-ke.git and cd databridge-ke
2. Create and activate .venv (python -m venv .venv then .\.venv\Scripts\Activate.ps1)
3. Install dependencies (pip install -r requirements.txt)
4. Run streamlit run src\app.py

## Testing & Linting
- ruff check .
- pytest

## Roadmap
- Add Kenya public-data connector module
- Add downloadable PDF executive summary
- Deploy live demo on Streamlit Community Cloud
