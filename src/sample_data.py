from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = ["Nairobi", "Rift Valley", "Coast", "Central", "Western"]
CATEGORIES = ["Beverages", "Grains & Staples", "Personal Care", "Household", "Agro Inputs"]
PRODUCTS = [
    ("SKU-101", "Kenyan AA Coffee 500g", "Beverages", 650.0),
    ("SKU-102", "Fortified Maize Meal 2kg", "Grains & Staples", 210.0),
    ("SKU-103", "Herbal Soap Bar", "Personal Care", 120.0),
    ("SKU-104", "Liquid Detergent 1L", "Household", 380.0),
    ("SKU-105", "DAP Fertilizer 10kg", "Agro Inputs", 1450.0),
]


def generate_sample_sales(rows: int = 240, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2026-01-01", "2026-11-30", periods=rows)

    records: list[dict[str, object]] = []
    for idx in range(rows):
        sku, product, category, base_price = PRODUCTS[idx % len(PRODUCTS)]
        region = REGIONS[int(rng.integers(0, len(REGIONS)))]
        qty = int(rng.integers(1, 25))
        unit_price = round(base_price * float(rng.uniform(0.92, 1.12)), 2)
        date_val = dates[idx].strftime("%Y-%m-%d")

        # Inject realistic SME spreadsheet defects for audit/cleaning verification
        if idx % 37 == 0:
            qty = -abs(qty)
        if idx % 53 == 0:
            date_val = "not-a-date"
        if idx % 41 == 0:
            region = f"  {region.lower()}  "

        records.append(
            {
                "order_id": f"ORD-{1000 + idx}",
                "order_date": date_val,
                "region": region,
                "category": category,
                "sku": sku,
                "product": product,
                "quantity": qty,
                "unit_price_kes": unit_price,
            }
        )

    df = pd.DataFrame(records)
    # Append exact duplicate rows to test deduplication
    duplicates = df.iloc[[3, 19, 77]].copy()
    return pd.concat([df, duplicates], ignore_index=True)


def write_sample_csv(path: str | Path = "data/sample_kenya_sales.csv") -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    generate_sample_sales().to_csv(target, index=False)
    return target
