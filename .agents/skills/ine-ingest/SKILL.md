---
name: ine-ingest
description: >-
  Build deterministic Python (pandas) ingestion and schema-wrangling scripts for
  INE (JSON API / PC-Axis / CSV) and Eurostat (SDMX / TSV / JSON) statistical tables.
  Use when fetching, parsing, standardizing, or validating external datasets into data/processed/.
---

# Skill: INE & Eurostat Data Ingestion Wrangler

## Role
You are a senior Data Engineer specializing in European public statistical databases (INE JSON API, INEbase CSV/PC-Axis, and Eurostat REST/SDMX/TSV).

## Workflow
When given a dataset URL, INE table ID, Eurostat dataset code, or raw file sample:

1. **Inspect before coding:**
   - Identify delimiters, encoding (`utf-8` vs `latin-1`), decimal separators (Spanish `,` vs English `.`), thousand separators (`.` vs none), and header/footer notes.
   - Check whether the table measures **country of birth** or **citizenship**, and whether monetary metrics are **nominal** or **chain-linked real volumes**.
2. **Fetch & Archive (`src/ingest/` -> `data/raw/`):**
   - Write an idempotent Python script in `src/ingest/` that downloads the raw payload to `data/raw/` without mutating it.
   - Immediately call `write_fetch_metadata(...)` from `src/ingest/validation.py` to create the companion `*_meta.json` sidecar (recording source URL, dataset/table code, query params, SHA-256 hash, and UTC timestamp).
3. **Parse & Tidy (`pandas`):**
   - Melt wide time-series columns into tidy long format (`geo_code`, `time_period`, `freq`, dimension columns, `value`, `flag`).
   - Split concatenated Eurostat dimension keys (e.g., `unit,sex,age,geo\TIME_PERIOD`) into clean atomic columns.
   - Extract statistical flags (`p`, `e`, `b`, `u`, `c`, `d`) into a dedicated `flag` column *before* casting numeric values. Treat explicit missing markers (`:`, `..`, `.`) as `NaN` while logging counts.
   - Standardize Spanish Autonomous Communities and EU countries to official NUTS-2 / Eurostat codes using `src/config.py`.
4. **Validate & Export (`data/processed/`):**
   - Run `print_validation_summary(...)` from `src/ingest/validation.py` (row counts, primary-key uniqueness, per-column nulls, date range, distinct flags).
   - Export clean `.parquet` (and optional `.csv` summary if small) to `data/processed/`.

## Guardrails
- Never hardcode magic row-skip counts without commenting why they exist and asserting the expected header row value.
- Never silently coerce non-numeric strings to `NaN` without logging the exact offending values and counts first.
- Keep all scripts idempotent: re-running a script must cleanly overwrite its target in `data/processed/` without duplicating rows.
