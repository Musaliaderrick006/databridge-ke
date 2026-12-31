from __future__ import annotations

from io import BytesIO

import pandas as pd

from src.cleaning import CleaningReport


def build_excel_report(
    clean_df: pd.DataFrame,
    quarantined_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
    top_products_df: pd.DataFrame,
    report: CleaningReport,
) -> bytes:
    summary_df = pd.DataFrame(
        [
            {"metric": "raw_rows", "value": report.raw_rows},
            {"metric": "duplicates_removed", "value": report.duplicates_removed},
            {"metric": "quarantined_rows", "value": report.quarantined_rows},
            {"metric": "clean_rows", "value": report.clean_rows},
            {"metric": "total_revenue_kes", "value": report.total_revenue_kes},
        ]
    )

    export_clean = clean_df.copy()
    if "order_date" in export_clean.columns:
        export_clean["order_date"] = pd.to_datetime(export_clean["order_date"]).dt.strftime("%Y-%m-%d")

    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        monthly_df.to_excel(writer, sheet_name="Monthly_Trends", index=False)
        top_products_df.to_excel(writer, sheet_name="Top_Products", index=False)
        export_clean.to_excel(writer, sheet_name="Clean_Data", index=False)
        quarantined_df.to_excel(writer, sheet_name="Quarantined", index=False)
    buffer.seek(0)
    return buffer.getvalue()
