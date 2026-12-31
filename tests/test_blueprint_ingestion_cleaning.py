import pandas as pd

from src.cleaning.profiler import profile_dataframe
from src.cleaning.transformations import (
    drop_exact_duplicates,
    drop_missing_numeric,
    standardize_dates,
    trim_whitespace,
)
from src.ingestion.validators import (
    sanitize_dataframe_for_export,
    validate_dataframe_shape,
    validate_upload_metadata,
)
from src.utils.session import register_dataset


def test_upload_validation_and_formula_sanitization() -> None:
    ok, _ = validate_upload_metadata("sales.csv", 1024)
    assert ok is True
    bad_ext, _ = validate_upload_metadata("malware.exe", 1024)
    assert bad_ext is False
    empty, _ = validate_upload_metadata("sales.csv", 0)
    assert empty is False

    df = pd.DataFrame({"product": ["=SUM(A1:A2)", "Sugar"], "revenue": [100.0, 200.0]})
    shape_ok, _ = validate_dataframe_shape(df)
    assert shape_ok is True

    sanitized = sanitize_dataframe_for_export(df)
    assert sanitized.loc[0, "product"] == "'=SUM(A1:A2)"
    assert sanitized.loc[1, "product"] == "Sugar"


def test_profiler_and_opt_in_cleaning_history() -> None:
    raw = pd.DataFrame(
        {
            "order_date": ["2026-01-05", "2026-01-05", "not-a-date"],
            "product": [" Sugar ", " Sugar ", "Flour"],
            "revenue": [3000.0, 3000.0, None],
        }
    )
    profile = profile_dataframe(raw)
    assert int(profile.loc[profile["column"] == "revenue", "missing_count"].iloc[0]) == 1

    step1, h1 = trim_whitespace(raw)
    assert h1.operation == "trim_whitespace"
    step2, h2 = drop_exact_duplicates(step1)
    assert len(step2) == 2
    assert h2.rows_before == 3 and h2.rows_after == 2
    step3, h3 = standardize_dates(step2, "order_date")
    assert step3.loc[0, "order_date"] == "2026-01-05"
    assert h3.operation == "standardize_dates"
    step4, h4 = drop_missing_numeric(step3, ["revenue"])
    assert len(step4) == 1
    assert h4.rows_after == 1

    session: dict[str, object] = {}
    rec = register_dataset(session, "ds_1", "SME Sales", "upload", step4)
    assert session["active_dataset_id"] == "ds_1"
    assert rec.name == "SME Sales"