"""Reproducible fetch sidecar writer and mandatory ingestion validation gate."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of an immutable raw file."""
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def write_fetch_metadata(
    raw_file_path: Path,
    *,
    source_org: str,
    dataset_code: str,
    url: str,
    query_params: dict[str, Any] | None = None,
    notes: str | None = None,
) -> Path:
    """Write a companion `*_meta.json` sidecar alongside a downloaded file in `data/raw/`."""
    meta_path = raw_file_path.with_name(f"{raw_file_path.stem}_meta.json")
    payload = {
        "raw_file": raw_file_path.name,
        "source_org": source_org,
        "dataset_code": dataset_code,
        "url": url,
        "query_params": query_params or {},
        "pulled_at_utc": datetime.now(UTC).isoformat(),
        "size_bytes": raw_file_path.stat().st_size,
        "sha256": sha256_file(raw_file_path),
        "notes": notes or "",
    }
    meta_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta_path


def print_validation_summary(
    df: pd.DataFrame,
    *,
    dataset_name: str,
    input_row_count: int,
    primary_keys: list[str],
    time_col: str = "time_period",
    flag_col: str = "flag",
    row_delta_reason: str = "Tidy reshape / structural filtering logged above",
) -> None:
    """Run and print the mandatory data-hygiene validation summary for an ingested table."""
    output_row_count = len(df)
    missing_keys = [k for k in primary_keys if k not in df.columns]
    if missing_keys:
        raise ValueError(f"[{dataset_name}] Missing primary key columns: {missing_keys}")

    duplicate_count = int(df.duplicated(subset=primary_keys).sum())
    null_counts = df.isna().sum().to_dict()

    if time_col in df.columns and not df.empty:
        time_min = str(df[time_col].min())
        time_max = str(df[time_col].max())
        distinct_periods = int(df[time_col].nunique())
    else:
        time_min, time_max, distinct_periods = "N/A", "N/A", 0

    if flag_col in df.columns:
        flags_present = sorted(
            str(v) for v in df[flag_col].dropna().unique() if str(v).strip() != ""
        )
    else:
        flags_present = []

    print("=" * 76)
    print(f"VALIDATION SUMMARY :: {dataset_name}")
    print("-" * 76)
    print(f"Input rows        : {input_row_count:,}")
    print(f"Output rows       : {output_row_count:,} (delta: {output_row_count - input_row_count:+,})")
    if output_row_count != input_row_count:
        print(f"Row delta reason  : {row_delta_reason}")
    print(f"Primary keys      : {primary_keys}")
    print(f"Duplicate PK rows : {duplicate_count:,}")
    print(f"Time span         : {time_min} -> {time_max} ({distinct_periods} distinct periods)")
    print(f"Distinct flags    : {flags_present if flags_present else 'None'}")
    print("Missing values per column:")
    for col, n_null in null_counts.items():
        pct = (n_null / output_row_count * 100.0) if output_row_count else 0.0
        print(f"  - {col:<24}: {n_null:>8,} ({pct:5.1f}%)")
    print("=" * 76)

    if duplicate_count > 0:
        raise AssertionError(
            f"[{dataset_name}] Validation failed: {duplicate_count} duplicate rows on {primary_keys}"
        )
