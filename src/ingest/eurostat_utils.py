"""Shared deterministic downloader and parser for Eurostat SDMX 2.1 TSV payloads."""

from __future__ import annotations

import io
import itertools
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from src.config import RAW_DIR
from src.ingest.validation import write_fetch_metadata

EUROSTAT_SDMX_BASE = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data"
EUROSTAT_JSONSTAT_BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
_CELL_RE = re.compile(r"^([+-]?\d+(?:\.\d+)?|:)(?:\s+([a-zA-Z0-9@]+(?:\s+[a-zA-Z0-9@]+)*))?$")


def fetch_eurostat_tsv(
    dataset_code: str,
    sdmx_key: str,
    *,
    raw_filename: str | None = None,
    notes: str = "",
    timeout: int = 60,
) -> Path:
    """Download an immutable Eurostat SDMX 2.1 TSV slice to `data/raw/` with a `*_meta.json` sidecar."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    url = f"{EUROSTAT_SDMX_BASE}/{dataset_code}/{sdmx_key}"
    params = {"format": "TSV", "compressed": "false"}

    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()

    out_name = raw_filename or f"eurostat_{dataset_code}.tsv"
    raw_path = RAW_DIR / out_name
    raw_path.write_bytes(response.content)

    write_fetch_metadata(
        raw_path,
        source_org="Eurostat",
        dataset_code=dataset_code,
        url=response.url,
        query_params={"sdmx_key": sdmx_key, **params},
        notes=notes,
    )
    print(f"[Eurostat fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")
    return raw_path


def parse_eurostat_tsv(raw_path: Path) -> tuple[pd.DataFrame, int]:
    """Parse a Eurostat SDMX 2.1 TSV file into tidy long format preserving all official flags.

    Returns:
        tuple[pd.DataFrame, int]: (tidy_dataframe, wide_input_row_count)
    """
    text = raw_path.read_text(encoding="utf-8")
    wide_df = pd.read_csv(io.StringIO(text), sep="\t", dtype=str, keep_default_na=False)
    input_wide_rows = len(wide_df)

    first_col = wide_df.columns[0]
    if "\\" not in first_col:
        raise ValueError(f"Expected Eurostat dimension header containing '\\', got: {first_col!r}")

    dim_part = first_col.split("\\", maxsplit=1)[0]
    dim_cols = [c.strip() for c in dim_part.split(",")]

    # Split concatenated left-hand dimension key into atomic columns
    dim_split = wide_df[first_col].str.split(",", expand=True)
    if dim_split.shape[1] != len(dim_cols):
        raise ValueError(
            f"Dimension count mismatch in {raw_path.name}: header={dim_cols}, got {dim_split.shape[1]} parts"
        )
    dim_split.columns = dim_cols

    period_cols = list(wide_df.columns[1:])
    clean_period_map = {col: col.strip() for col in period_cols}
    values_wide = wide_df[period_cols].rename(columns=clean_period_map)

    combined = pd.concat([dim_split, values_wide], axis=1)
    long_df = combined.melt(
        id_vars=dim_cols,
        value_vars=list(clean_period_map.values()),
        var_name="time_period",
        value_name="raw_cell",
    )

    stripped = long_df["raw_cell"].str.strip()
    extracted = stripped.str.extract(_CELL_RE)
    unmatched_mask = extracted[0].isna()
    if unmatched_mask.any():
        offending = stripped[unmatched_mask].value_counts().head(20).to_dict()
        raise ValueError(
            f"[{raw_path.name}] Unrecognized Eurostat cell format in {int(unmatched_mask.sum())} cells: {offending}"
        )

    colon_mask = extracted[0] == ":"
    n_missing = int(colon_mask.sum())
    print(
        f"[Eurostat parse] {raw_path.name}: {input_wide_rows:,} series x {len(period_cols)} periods "
        f"= {len(long_df):,} cells ({n_missing:,} explicit ':' missing markers preserved as NaN)"
    )

    numeric_vals = pd.Series(np.nan, index=long_df.index, dtype="float64")
    valid_mask = ~colon_mask
    numeric_vals.loc[valid_mask] = extracted.loc[valid_mask, 0].astype("float64")

    long_df["value"] = numeric_vals
    long_df["flag"] = extracted[1].fillna("")
    long_df = long_df.drop(columns=["raw_cell"])

    if "geo" in long_df.columns:
        long_df = long_df.rename(columns={"geo": "geo_code"})

    return long_df, input_wide_rows


def fetch_eurostat_jsonstat(
    dataset_code: str,
    query_params: list[tuple[str, str]],
    *,
    raw_filename: str | None = None,
    notes: str = "",
    timeout: int = 60,
) -> Path:
    """Download an immutable Eurostat JSON-stat 1.0 slice to `data/raw/` with a `*_meta.json` sidecar."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    url = f"{EUROSTAT_JSONSTAT_BASE}/{dataset_code}"
    response = requests.get(url, params=query_params, timeout=timeout)
    response.raise_for_status()

    out_name = raw_filename or f"eurostat_{dataset_code}.json"
    raw_path = RAW_DIR / out_name
    raw_path.write_bytes(response.content)

    grouped_params: dict[str, list[str]] = {}
    for k, v in query_params:
        grouped_params.setdefault(k, []).append(v)

    write_fetch_metadata(
        raw_path,
        source_org="Eurostat",
        dataset_code=dataset_code,
        url=response.url,
        query_params=grouped_params,
        notes=notes,
    )
    print(f"[Eurostat JSON-stat fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")
    return raw_path


def parse_eurostat_jsonstat(raw_path: Path) -> tuple[pd.DataFrame, int]:
    """Parse a Eurostat JSON-stat 1.0 payload into tidy long format preserving all official flags."""
    payload = json.loads(raw_path.read_text(encoding="utf-8"))
    dim_ids: list[str] = payload["id"]
    sizes: list[int] = payload["size"]
    values_map: dict[str, float] = payload.get("value", {})
    status_map: dict[str, str] = payload.get("status", {})

    ordered_codes_per_dim: list[list[str]] = []
    for dim in dim_ids:
        idx_map: dict[str, int] = payload["dimension"][dim]["category"]["index"]
        codes_sorted = [code for code, _ in sorted(idx_map.items(), key=lambda kv: kv[1])]
        ordered_codes_per_dim.append(codes_sorted)

    total_grid_cells = 1
    for s in sizes:
        total_grid_cells *= s

    rows: list[tuple[object, ...]] = []
    n_missing = 0
    for flat_idx, coord_codes in enumerate(itertools.product(*ordered_codes_per_dim)):
        key = str(flat_idx)
        raw_val = values_map.get(key)
        raw_flag = status_map.get(key, "")
        if raw_val is None:
            val = np.nan
            n_missing += 1
        else:
            val = float(raw_val)
        flag = "" if raw_flag == ":" else str(raw_flag).strip()
        rows.append((*coord_codes, val, flag))

    cols = [*dim_ids, "value", "flag"]
    df = pd.DataFrame(rows, columns=cols)
    df = df.rename(columns={"geo": "geo_code", "time": "time_period"})

    print(
        f"[Eurostat JSON-stat parse] {raw_path.name}: {len(values_map):,} populated cells out of "
        f"{total_grid_cells:,} grid cells ({n_missing:,} explicit missing cells preserved as NaN)"
    )
    return df, len(values_map)

