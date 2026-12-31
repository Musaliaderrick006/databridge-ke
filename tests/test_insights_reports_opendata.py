import pandas as pd

from src.insights.forecasting import forecast_linear_trend
from src.open_data.world_bank import KENYA_INDICATORS, parse_world_bank_payload
from src.reports.pdf_report import build_pdf_report


def test_forecasting_small_sample_warning_and_horizon() -> None:
    series = pd.Series([100.0, 120.0, 140.0, 160.0])
    res = forecast_linear_trend(series, horizon=2)
    assert res.warning is not None
    assert len(res.table) == 6
    forecast_rows = res.table[res.table["kind"] == "forecast"]
    assert float(forecast_rows.iloc[0]["forecast"]) == 180.0


def test_pdf_report_generates_valid_bytes() -> None:
    pdf_bytes = build_pdf_report(
        title="DataBridge KE Executive Report",
        dataset_name="sme_sales.csv",
        kpis={"Total Revenue": "KES 120,000", "Rows": "45"},
        quality_notes=["Removed 2 duplicate rows."],
        methodology="DuckDB aggregations + linear trend.",
        caveats=["Sample dataset."],
    )
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 500


def test_world_bank_parser_filters_nulls_and_sorts() -> None:
    payload = [
        {"page": 1},
        [
            {"date": "2023", "value": 5.6},
            {"date": "2022", "value": None},
            {"date": "2021", "value": 7.6},
        ],
    ]
    code = "NY.GDP.MKTP.KD.ZG"
    df = parse_world_bank_payload(payload, code, KENYA_INDICATORS[code])
    assert list(df["year"]) == [2021, 2023]
    assert float(df.iloc[-1]["value"]) == 5.6