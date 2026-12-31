from src.cleaning import clean_sales_dataframe
from src.sample_data import generate_sample_sales


def test_cleaning_quarantines_bad_rows_and_deduplicates():
    raw = generate_sample_sales(rows=120, seed=7)
    clean, quarantined, report = clean_sales_dataframe(raw)

    assert report.raw_rows == 123
    assert report.duplicates_removed == 3
    assert report.quarantined_rows > 0
    assert report.clean_rows + report.quarantined_rows == report.raw_rows - report.duplicates_removed
    assert (clean["revenue_kes"] == clean["quantity"] * clean["unit_price_kes"]).all()
    assert not quarantined.empty
