from __future__ import annotations

import pandas as pd
import requests

WORLD_BANK_BASE_URL = "https://api.worldbank.org/v2"
KENYA_INDICATORS: dict[str, str] = {
    "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)",
    "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "SP.POP.TOTL": "Population, total",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of total labor force)",
    "IT.NET.USER.ZS": "Individuals using the Internet (% of population)",
}
ATTRIBUTION = "World Bank Open Data (CC BY 4.0) — api.worldbank.org/v2"


def parse_world_bank_payload(
    payload: list[object],
    indicator_code: str,
    indicator_label: str,
) -> pd.DataFrame:
    if len(payload) < 2 or not isinstance(payload[1], list):
        return pd.DataFrame(columns=["year", "indicator_code", "indicator", "value"])

    rows: list[dict[str, object]] = []
    for entry in payload[1]:
        if not isinstance(entry, dict):
            continue
        val = entry.get("value")
        if val is None:
            continue
        rows.append(
            {
                "year": int(entry["date"]),
                "indicator_code": indicator_code,
                "indicator": indicator_label,
                "value": float(val),
            }
        )
    if not rows:
        return pd.DataFrame(columns=["year", "indicator_code", "indicator", "value"])
    return pd.DataFrame(rows).sort_values("year").reset_index(drop=True)


def fetch_kenya_indicator(
    indicator_code: str,
    start_year: int = 2010,
    end_year: int = 2025,
    timeout_seconds: float = 15.0,
) -> pd.DataFrame:
    label = KENYA_INDICATORS.get(indicator_code, indicator_code)
    url = f"{WORLD_BANK_BASE_URL}/country/KEN/indicator/{indicator_code}"
    params = {
        "format": "json",
        "per_page": 200,
        "date": f"{start_year}:{end_year}",
    }
    response = requests.get(url, params=params, timeout=timeout_seconds)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise ValueError("Unexpected World Bank API response format.")
    return parse_world_bank_payload(data, indicator_code, label)