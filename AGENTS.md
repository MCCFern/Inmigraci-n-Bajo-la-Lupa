# Project: Spain Migration & Economic Growth (Inmigración Bajo la Lupa)

## Objective
Empirical, long-horizon analysis and bilingual visual storytelling examining the relationship between immigration, demographic dynamics, and economic growth in Spain—contrasting aggregate vs. per-capita metrics, labor productivity, sectoral composition, and EU counterfactuals.

## Language Policy
- **Internal codebase (`src/`, `AGENTS.md`, `.agents/`, docstrings, comments, logs, metadata):** Strictly **English**.
- **Public deliverables (`report/en/`, `report/es/`, and all exported charts):** **Bilingual (English and Spanish)**. Every publication-ready chart script in `src/viz/` must render both an English version (`report/en/figures/`) and a Spanish version (`report/es/figures/`) from shared processed data and localized label dictionaries.

## Architecture & Directory Boundaries
- `data/raw/` — Immutable source files downloaded from INE, Eurostat, or official ministries + fetch metadata sidecars (`*_meta.json`). **Never modify files here.**
- `data/processed/` — Clean, tidy, long-format `.parquet` or `.csv` tables generated strictly by scripts in `src/ingest/`.
- `src/config.py` — Canonical paths, official NUTS-2 / Autonomous Community mappings, and historical structural-break markers.
- `src/ingest/` — Data fetching, schema normalization, and validation scripts (including `validation.py`).
- `src/analysis/` — Exploratory analysis, long-horizon regime comparisons, statistical modeling, counterfactual checks, and summary tables.
- `src/viz/` — Standalone chart-generation scripts (plus shared `theme.py`) outputting bilingual publication-ready figures to `report/en/figures/` and `report/es/figures/`.
- `report/` — Bilingual narrative write-ups (`report/en/` and `report/es/`) structured so the project can later be published as an interactive GitHub Pages site.

## Core Invariants
1. **Script-first workflow:** Write all ingestion, transformation, analysis, and visualization logic in modular `.py` scripts (no raw `.ipynb` notebooks).
2. **Reproducible fetches:** Every script that downloads external data must save a sidecar `*_meta.json` in `data/raw/` recording the exact source URL, table/dataset code, query parameters, SHA-256 checksum, and pull timestamp (UTC ISO-8601).
3. **No silent data loss:** Never drop rows, impute missing values, or filter outliers silently. Every filtering or coercion operation must log exact record counts and reasons to stdout.
4. **Preserve official flags:** Do not strip Eurostat/INE statistical flags (`p` provisional, `e` estimated, `b` break in time series, `u` low reliability). Store them in an explicit `flag` column.
5. **Explicit environment:** Use Python 3.13+ managed via **`uv`** (`pyproject.toml` + `uv.lock`). Core stack: `pandas` + `pyarrow` for data wrangling, `matplotlib` + `seaborn` for editorial static visualizations. Run scripts via `uv run python -m ...` or `uv run python ...`.

## Collaboration Protocol
- Always propose a brief Implementation Plan before writing new ingestion pipelines or refactoring across multiple directories.
- Respect folder boundaries when working in parallel: ingestion tasks stay in `src/ingest/`, analysis in `src/analysis/`, and plotting in `src/viz/`.
- Cite exact dataset codes (e.g., INE table ID or Eurostat dataset code) in script docstrings and figure footnotes.
- Prefer long historical horizons whenever official series allow so structural lags and regime shifts (e.g., Spain's 1998–2008 wave vs. 2016–2025 wave) are visible rather than cherry-picked.
