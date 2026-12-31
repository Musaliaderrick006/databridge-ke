from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ForecastResult:
    table: pd.DataFrame
    slope: float
    intercept: float
    rmse: float
    warning: str | None


def forecast_linear_trend(
    series: pd.Series,
    periods: list[str] | None = None,
    horizon: int = 3,
    window: int | None = None,
) -> ForecastResult:
    values = pd.to_numeric(series, errors="coerce").dropna().to_numpy(dtype=float)
    if window is not None and window > 0 and len(values) > window:
        values = values[-window:]

    n = len(values)
    if n < 2:
        raise ValueError("At least 2 numeric observations are required to fit a trend.")

    warning: str | None = None
    if n < 6:
        warning = (
            f"Small sample warning: trend fitted on only {n} points; "
            "uncertainty bounds are indicative only."
        )

    x = np.arange(n, dtype=float)
    slope, intercept = np.polyfit(x, values, deg=1)
    fitted = slope * x + intercept
    residuals = values - fitted
    rmse = float(np.sqrt(np.mean(residuals**2)))

    labels = (
        [str(p) for p in periods[-n:]]
        if periods is not None and len(periods) >= n
        else [f"t{i + 1}" for i in range(n)]
    )

    rows: list[dict[str, object]] = []
    for i in range(n):
        rows.append(
            {
                "period": labels[i],
                "kind": "historical",
                "actual": round(float(values[i]), 2),
                "forecast": round(float(fitted[i]), 2),
                "lower_bound": round(float(fitted[i] - 1.96 * rmse), 2),
                "upper_bound": round(float(fitted[i] + 1.96 * rmse), 2),
            }
        )

    for step in range(1, max(horizon, 1) + 1):
        idx = float(n - 1 + step)
        pred = float(slope * idx + intercept)
        margin = 1.96 * rmse * np.sqrt(1.0 + step / max(n, 1))
        rows.append(
            {
                "period": f"forecast_{step}",
                "kind": "forecast",
                "actual": None,
                "forecast": round(pred, 2),
                "lower_bound": round(pred - margin, 2),
                "upper_bound": round(pred + margin, 2),
            }
        )

    return ForecastResult(
        table=pd.DataFrame(rows),
        slope=round(float(slope), 4),
        intercept=round(float(intercept), 4),
        rmse=round(rmse, 2),
        warning=warning,
    )