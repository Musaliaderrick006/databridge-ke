from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "region",
    "category",
    "product",
    "quantity",
    "unit_price_kes",
}


@dataclass(frozen=True)
class CleaningReport:
    raw_rows: int
    duplicates_removed: int
    quarantined_rows: int
    clean_rows: int
    total_revenue_kes: float


def clean_sales_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, CleaningReport]:
    raw_rows = len(df)
    normalized = df.copy()
    normalized.columns = [str(col).strip().lower().replace(" ", "_") for col in normalized.columns]

    missing = REQUIRED_COLUMNS - set(normalized.columns)
    if missing:
        missing_str = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {missing_str}")

    deduped = normalized.drop_duplicates().copy()
    duplicates_removed = raw_rows - len(deduped)

    deduped["order_date_parsed"] = pd.to_datetime(deduped["order_date"], errors="coerce")
    deduped["quantity_num"] = pd.to_numeric(deduped["quantity"], errors="coerce")
    deduped["unit_price_num"] = pd.to_numeric(deduped["unit_price_kes"], errors="coerce")
    deduped["region_clean"] = deduped["region"].astype(str).str.strip().str.title()
    deduped["category_clean"] = deduped["category"].astype(str).str.strip().str.title()
    deduped["product_clean"] = deduped["product"].astype(str).str.strip()

    valid_mask = (
        deduped["order_date_parsed"].notna()
        & deduped["quantity_num"].notna()
        & deduped["unit_price_num"].notna()
        & (deduped["quantity_num"] > 0)
        & (deduped["unit_price_num"] >= 0)
    )

    quarantined = deduped.loc[~valid_mask].drop(
        columns=["order_date_parsed", "quantity_num", "unit_price_num", "region_clean", "category_clean", "product_clean"]
    )

    clean = deduped.loc[valid_mask].copy()
    clean["order_date"] = clean["order_date_parsed"].dt.tz_localize(None)
    clean["quantity"] = clean["quantity_num"].astype(float)
    clean["unit_price_kes"] = clean["unit_price_num"].astype(float)
    clean["region"] = clean["region_clean"]
    clean["category"] = clean["category_clean"]
    clean["product"] = clean["product_clean"]
    clean["revenue_kes"] = clean["quantity"] * clean["unit_price_kes"]
    clean["month"] = clean["order_date"].dt.to_period("M").astype(str)

    keep_cols = [
        "order_id",
        "order_date",
        "month",
        "region",
        "category",
        "product",
        "quantity",
        "unit_price_kes",
        "revenue_kes",
    ]
    if "sku" in clean.columns:
        keep_cols.insert(4, "sku")
    clean = clean[keep_cols].reset_index(drop=True)

    report = CleaningReport(
        raw_rows=raw_rows,
        duplicates_removed=duplicates_removed,
        quarantined_rows=len(quarantined),
        clean_rows=len(clean),
        total_revenue_kes=round(float(clean["revenue_kes"].sum()), 2),
    )
    return clean, quarantined.reset_index(drop=True), report
