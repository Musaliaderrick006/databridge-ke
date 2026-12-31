from __future__ import annotations

from io import BytesIO

import pandas as pd


def list_excel_sheets(data: bytes) -> list[str]:
    with pd.ExcelFile(BytesIO(data), engine="openpyxl") as workbook:
        return list(workbook.sheet_names)


def load_excel_sheet(data: bytes, sheet_name: str) -> pd.DataFrame:
    return pd.read_excel(BytesIO(data), sheet_name=sheet_name, engine="openpyxl")