# Inmigración Bajo la Lupa — Spain Migration & Economic Growth

Empirical, long-horizon analysis and bilingual (EN/ES) interactive publication examining the relationship between immigration, demographic change, labor markets, housing supply, and economic growth in Spain (**1960–2026**).

---

## Publication Structure (Phases 1–4)

- **Executive Synthesis (`00`):** 12-hypothesis evidence ledger (`H0–H11`) separating reproducible accounting facts, falsified headlines, and unresolved causal questions + master data/break registry ([EN](report/en/00_executive_synthesis.md) · [ES](report/es/00_sintesis_ejecutiva.md)).
- **Phase 1 (`H0–H2`):** 65-year demographic reversal, country-of-birth vs. citizenship gap, EU macro decomposition, endpoint robustness, and HAC/crisis sensitivity ([EN](report/en/01_macro_demography.md) · [ES](report/es/01_macro_demografia.md)).
- **Phase 2 (`H3–H7`):** 20-cell age-sex standardization, contract reclassification, occupational redistribution & overqualification, sectoral shift-share catch-up decomposition, non-residential capital dilution, and real wage dynamics ([EN](report/en/02_labor_sectors_capital.md) · [ES](report/es/02_trabajo_sectores_capital.md)).
- **Phase 3 (`H8–H11`):** Equal-slopes regional test, 2020 coastal lockdown artifact decomposition, official `ISTAC/MIVAU` physical housing completions, matched `2021–2024` lease purchasing-power scenarios, and shift-share `TWFE-IV` regime-stability audit ([EN](report/en/03_regional_housing_panel.md) · [ES](report/es/03_panel_regional_vivienda.md)).
- **Phase 4 (Interactive Bilingual Site):** Pure-Python static site generator (`jinja2` + `markdown-it-py` + client-side ECharts 5 & KaTeX) compiling committed `data/processed/summary_*.csv` into a zero-backend bilingual GitHub Pages publication with 4 interactive explorers and locale auto-detection.

## Project Architecture

```text
.
├── AGENTS.md                        # Global engineering & analytical invariants
├── pyproject.toml                   # Python 3.13+ dependencies managed by uv
├── uv.lock                          # Deterministic lockfile
├── .github/workflows/pages.yml      # Automated GitHub Pages build & deploy
├── .agents/
│   ├── rules/data-hygiene.md        # Geographic, origin, and structural-break rules
│   └── skills/                      # ine-ingest, eda-scout, hostile-reviewer
├── data/
│   ├── raw/                         # Immutable payloads + *_meta.json sidecars (gitignored)
│   └── processed/                   # Tidy .parquet (gitignored) + audited summary_*.csv
├── src/
│   ├── config.py                    # Canonical paths, NUTS-2 lookup, structural breaks
│   ├── ingest/                      # Deterministic INE/Eurostat/ISTAC/BdE fetchers
│   ├── analysis/                    # Statistical decompositions, shift-share, IV audits
│   └── viz/
│       ├── phase{1,2,3}_figures.py  # 18 bilingual editorial figures (PNG + SVG)
│       ├── build_web_site.py        # Pure-Python GitHub Pages compiler
│       └── web/                     # Jinja2 templates, editorial CSS, ES6 app.js
├── report/
│   ├── en/                          # English narratives + figures/
│   └── es/                          # Spanish narratives + figures/
└── tests/                           # End-to-end tests across Phases 1–4
```

## Quickstart (`uv`)

```powershell
# Sync locked environment
uv sync

# Build the bilingual interactive website into site/
uv run python -m src.viz.build_web_site

# Preview locally (auto-detects browser locale with ES/EN toggle)
uv run python -m http.server -d site 8000

# Run lint and tests
uv run ruff check .
uv run pytest -v
```
