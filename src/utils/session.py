from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class DatasetRecord:
    dataset_id: str
    name: str
    source: str
    df: pd.DataFrame
    history: list[dict[str, object]] = field(default_factory=list)


def ensure_session_store(state: dict[str, object]) -> None:
    state.setdefault("datasets", {})
    state.setdefault("active_dataset_id", None)


def register_dataset(
    state: dict[str, object],
    dataset_id: str,
    name: str,
    source: str,
    df: pd.DataFrame,
) -> DatasetRecord:
    ensure_session_store(state)
    datasets = state["datasets"]
    assert isinstance(datasets, dict)
    record = DatasetRecord(dataset_id=dataset_id, name=name, source=source, df=df.copy())
    datasets[dataset_id] = record
    state["active_dataset_id"] = dataset_id
    return record