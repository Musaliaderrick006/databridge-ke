from io import BytesIO

from openpyxl import load_workbook

from src.analytics import compute_monthly_metrics, compute_top_products
from src.cleaning import clean_sales_dataframe
from src.reporting import build_excel_report
from src.sample_data import generate_sample_sales


def test_analytics_and_excel_report():
    raw = generate_sample_sales(rows=240, seed=42)
    clean_df, quarantined_df, report = clean_sales_dataframe(raw)

    monthly_df = compute_monthly_metrics(clean_df)
    top_df = compute_top_products(clean_df, limit=3)

    assert not monthly_df.empty
    assert "mom_growth_pct" in monthly_df.columns
    assert "is_anomaly" in monthly_df.columns
    assert len(top_df) == 3

    xlsx_bytes = build_excel_report(clean_df, quarantined_df, monthly_df, top_df, report)
    wb = load_workbook(BytesIO(xlsx_bytes))
    assert {"Summary", "Monthly_Trends", "Top_Products", "Clean_Data", "Quarantined"}.issubset(set(wb.sheetnames))
