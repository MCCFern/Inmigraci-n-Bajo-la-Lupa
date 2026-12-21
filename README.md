# Inmigración Bajo la Lupa — Spain Migration & Economic Growth

Empirical, long-horizon analysis and bilingual (EN/ES) visual storytelling examining the relationship between immigration, demographic change, and economic performance in Spain.

---

## Project Architecture

```text
.
├── AGENTS.md                        # Global engineering & analytical invariants
├── pyproject.toml                   # Python 3.13+ dependencies managed by uv
├── uv.lock                          # Deterministic lockfile
├── .agents/
│   ├── rules/
│   │   └── data-hygiene.md          # Always-on geographic, origin, and structural-break rules
│   └── skills/
│       ├── ine-ingest/SKILL.md      # Deterministic INE & Eurostat ingestion workflow
│       ├── eda-scout/SKILL.md       # Long-horizon EDA, confounder & Simpson's Paradox checks
│       └── hostile-reviewer/SKILL.md# Econometric stress-testing & dual-sided steelmanning
├── data/
│   ├── raw/                         # Immutable INE/Eurostat payloads + *_meta.json sidecars (gitignored)
│   └── processed/                   # Tidy, validated .parquet / .csv tables
├── src/
│   ├── config.py                    # Canonical paths, NUTS-2 lookup, structural break years
│   ├── ingest/                      # Fetch, normalize, and validate scripts (validation.py)
│   ├── analysis/                    # Statistical checks, regime comparisons, counterfactuals
│   └── viz/                         # Editorial matplotlib/seaborn scripts + bilingual theme.py
└── report/
    ├── en/figures/                  # English narrative & publication-ready figures
    └── es/figures/                  # Spanish narrative & publication-ready figures
```

## Quickstart (`uv`)

```powershell
# Create/sync the virtual environment (.venv) and install locked dependencies
uv sync

# Run any ingestion, analysis, or visualization module inside the locked environment
uv run python -m src.ingest.<module_name>

# Run linter and tests
uv run ruff check .
uv run pytest
```
