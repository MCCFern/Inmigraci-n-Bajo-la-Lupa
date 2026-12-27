# Inmigración Bajo la Lupa — Spain Migration & Economic Growth

[![Live Site](https://img.shields.io/badge/Live%20Site-GitHub%20Pages%20(EN%20%7C%20ES)-B8292F?style=flat-square)](https://mccfern.github.io/Inmigraci-n-Bajo-la-Lupa/)
[![Python](https://img.shields.io/badge/Python-3.13%2B%20(uv)-1D4E89?style=flat-square)](pyproject.toml)
[![Tests](https://img.shields.io/badge/Tests-34%20passing-0F766E?style=flat-square)](tests/)
[![License](https://img.shields.io/badge/License-MIT%20%2F%20CC%20BY%204.0-334E68?style=flat-square)](LICENSE)

Empirical, long-horizon analysis and bilingual (**EN / ES**) interactive publication examining the relationship between immigration, demographic dynamics, labor markets, housing supply, and economic growth in Spain (**1960–2026**).

**→ Read the live interactive publication (auto-detects EN / ES): [mccfern.github.io/Inmigraci-n-Bajo-la-Lupa](https://mccfern.github.io/Inmigraci-n-Bajo-la-Lupa/)**

*`12` hypotheses (`H0–H11`) · `18` bilingual editorial SVG/PNG figures · `4` live browser explorers · `18` external institutional & academic studies audited · `34` automated reconciliation & integrity tests*

---

## Headline Empirical Takeaways

- **Base-year discipline matters (`H0–H2`):** Across the clean pre-COVID `2019–2025` window, Spain's real GDP per capita (`CLV20`) grew **`+0.81%/yr` (`+4.96%` cum.)**, with total population accounting for **`49.4%`** of log GDP growth (an accounting share, *not* a causal estimate). Headlines quoting `+2.7%`–`+2.9%/yr` start in `2021` and absorb the single `2021→2022` reopening jump (`50.0%`–`58.8%` of window gains)—reproducible in one click inside Interactive Explorer 1.
- **Standardization, task sorting & credential bottlenecks (`H3–H4`):** Direct 20-cell age×sex standardization reverses Spain's unadjusted `15–64` foreign-born activity advantage (`+3.3 pp → −1.3 pp`; employment `−0.5 pp → −4.9 pp`). Over `2019–2025`, sole-Spanish employment grew **`+1,080.9k` in `CNO 1–3`** (led by women: `+601.1k`), while Eurostat's `2021` EU-LFS ad-hoc module shows only **`16.7%`** of foreign-educated graduates held formally recognized degrees (`5.9%` still pending, `2×` EU-27) and **`31.4%`** of prior workers experienced post-migration skill downgrading (`vs. 24.8%` EU-27).
- **Catch-up vs. Euro Area slowdown, capital & real pay (`H5–H7`):** Of Spain's `+1.241 pp/yr` hourly productivity convergence toward `EA20` (ex-real-estate `NACE L`, `1998–2007 → 2019–2025`), **`69.4%` reflects Euro Area deceleration**. Non-residential net capital stock rose `+3.34%` (`2019–2024`), but hours rose faster (`+5.79%`), cutting stock/hour **`−2.40%`**. Over `2019–2025`, real `HICP` hourly compensation (`D1/hr`) rose **`+5.25%`** (`D11/hr +5.67%`).
- **Physical housing shortfall & new-lease squeeze (`H9–H10`):** Physical `ISTAC/MIVAU` completions covered **`38.2%`** of net households in `2021–2024/25` (`607k` gap; **`754k` over 5 years `2021–2025/26`**, `3.94%` of avg. HH, matching Banco de España *Informe Anual 2025*'s `750k`). On the matched `2021–2024` window, modeled `EAES P50` purchasing power faces a **`−3.03 pp` new- vs. existing-lease wedge** (`−4.06 pp` at `40%` rent weight), and `EFF 2022–2024` shows recent tenants are poorer (`51.0%` bottom-40% income) and more foreign-born (`53.4%`) than average `P50` earners.
- **Causal humility, CoB robustness & `50`-province replication (`H11`):** Our `17`-CCAA shift-share IV draws **`78.04%`** of its identifying covariance from Wave 1 (`2002–2007`), and excluding Wave 1 flips productivity positive. Re-estimating using Eurostat **country of birth** (`lfst_r_lfe2emprc`) yields `−0.553 (p = 0.044)` stacked (`−0.685` annual ex-COVID), **ruling out naturalization bias**. Scaling up to **`50` provinces (`NUTS-3`)** weakens total `16+` employment `TWFE-IV` to `−0.192 (p = 0.101)` (`2019–24: −0.066, p = 0.724`) and pushes `46`-province `IPVA` rents to **`+0.629 (p = 0.003)`** (`2021–24` new leases **`+1.997***` vs. `+0.856***` existing**)—while province FE knocks stock rents null (`+0.071`), cleanly replicating Sanchis-Guarner (`2017/2023`).

---

## Visual Preview

| Macro Growth Decomposition Across Regimes (`H1`) | Shift-Share IV Regime Stability & `TWFE-IV` Audit (`H11`) |
| :---: | :---: |
| ![Macro growth decomposition across regimes](report/en/figures/fig04_macro_growth_decomposition_regimes.png) | ![Shift-share IV regime stability and TWFE-IV audit](report/en/figures/fig18_iv_regime_stability_and_twfe_iv.png) |

*All 18 figures are published in both English (`report/en/figures/`) and Spanish (`report/es/figures/`) in PNG and SVG formats from shared processed tables.*

---

## Publication Structure

- **Executive Synthesis (`00`):** 12-hypothesis evidence ledger (`H0–H11`), consolidated steelman, master dataset/break registry, and external benchmark summary ([EN](report/en/00_executive_synthesis.md) · [ES](report/es/00_sintesis_ejecutiva.md)).
- **Phase 1 (`H0–H2`):** 65-year demographic reversal, country-of-birth vs. citizenship gap, EU macro decomposition, endpoint robustness, and HAC/crisis sensitivity ([EN](report/en/01_macro_demography.md) · [ES](report/es/01_macro_demografia.md)).
- **Phase 2 (`H3–H7`):** 20-cell age×sex standardization, contract reclassification, `CNO-11` task×gender crosswalk, `LFSO 2021` credential recognition & downgrading, shift-share catch-up decomposition, capital dilution, and real wage dynamics ([EN](report/en/02_labor_sectors_capital.md) · [ES](report/es/02_trabajo_sectores_capital.md)).
- **Phase 3 (`H8–H11`):** Equal-slopes regional test, `2020` coastal lockdown artifact audit, `ISTAC/MIVAU` completions, matched `2021–2024` lease scenarios, `17`-CCAA CoB vs. citizenship IV, and `50`-province (`NUTS-3`) sensitivity panel ([EN](report/en/03_regional_housing_panel.md) · [ES](report/es/03_panel_regional_vivienda.md)).
- **References & Literature Appendix (`04`):** Discrepancy reconciliation ledger against 18 institutional/academic studies (`[T1]` primary PDF vs. `[T2]` official summary), full bibliography, and official dataset registry ([EN](report/en/04_references_literature.md) · [ES](report/es/04_referencias_literatura.md)).
- **Interactive Data Lab (`site/`):** Pure-Python static site (`jinja2` + `markdown-it-py` + ECharts 5 + KaTeX) compiling committed `data/processed/summary_*.csv` into 13 bilingual pages with 4 client-side explorers (base-year presets, shift-share estimators, live rent-weight slider + `4-yr`/`5-yr` housing toggle, and IV/leave-one-out stress-tester).
- **Comparative Literature Audit:** Internal primary-source discrepancy audit backing the `P0–P2` polish passes ([docs/comparative_literature_audit.md](docs/comparative_literature_audit.md)).

---

## Human Direction, LLM & Agentic Workflow

This project was built using a **human-directed, agent-assisted research workflow**—explicitly designed to harness LLMs and coding agents for speed and thoroughness without sacrificing econometric rigor or reproducibility:

- **Human ownership & oversight ([MCCFern](https://github.com/MCCFern)):** Defined the research questions and falsifiable hypotheses (`H0–H11`), directed every analytical pivot (e.g., questioning base-year windows, rejecting weak IV generalizations, ordering the comparative literature audit, CoB naturalization test, and `50`-province `NUTS-3` panel), reviewed empirical findings and trade-offs, managed version control/publication, and holds full editorial responsibility for the published claims and limitations.
- **LLM & coding-agent assistance:** Used AI coding agents to draft modular Python ingestion, econometrics, plotting, and web-generation scripts; execute structured exploratory checks and literature cross-checks; draft bilingual (`EN`/`ES`) prose; and run adversarial self-audits looking for statistical pitfalls, confounders, and Simpson's Paradox.
- **Guardrails kept in-repo (`AGENTS.md` & `.agents/`):** The project's agent rules and reusable skills are intentionally preserved for transparency:
  - [`AGENTS.md`](AGENTS.md) — language policy, directory boundaries, reproducibility invariants, and script-first workflow (zero raw `.ipynb` notebooks).
  - [`.agents/rules/data-hygiene.md`](.agents/rules/data-hygiene.md) — NUTS-2/NUTS-3 standardization, `country_of_birth` vs. `citizenship` separation, structural-break flags (`p`, `P`, `e`, `b`, `u`), and mandatory validation gates.
  - [`.agents/skills/`](.agents/skills/) — `ine-ingest`, `eda-scout`, and `hostile-reviewer` (adversarial econometric & journalistic review workflow that surfaced and retired multiple overbroad draft claims before publication).
- **Deterministic verification (trust nothing unverified):** Every quantitative output is reproduced solely from official public APIs/files accompanied by SHA-256 metadata sidecars (`data/raw/*_meta.json`), zero silent drops/imputations, strict RFC-8259 JSON bundling, `ruff` linting, and **`34` automated `pytest` tests** checking accounting identities, CSV-to-JSON-to-HTML reconciliation, broken links, and regression guards preventing retracted phrases from re-entering published reports.

---

## Project Architecture

```text
.
├── AGENTS.md                        # Global engineering & analytical invariants
├── LICENSE                          # Dual license: MIT (code) / CC BY 4.0 (editorial)
├── pyproject.toml                   # Python 3.13+ dependencies managed by uv
├── uv.lock                          # Deterministic lockfile
├── .github/workflows/pages.yml      # Automated GitHub Pages build & deploy
├── .agents/
│   ├── rules/data-hygiene.md        # Geographic, origin, and structural-break rules
│   └── skills/                      # ine-ingest, eda-scout, hostile-reviewer
├── docs/
│   └── comparative_literature_audit.md  # Primary-source audit of 18 external studies
├── data/
│   ├── raw/                         # Immutable payloads + *_meta.json sidecars (gitignored)
│   └── processed/                   # Tidy .parquet (gitignored) + audited summary_*.csv
├── src/
│   ├── config.py                    # Canonical paths, NUTS-2/50-province/NUTS-3 mappings
│   ├── ingest/                      # Deterministic INE/Eurostat/ISTAC/BdE fetchers
│   ├── analysis/                    # Decompositions, shift-share, IV & P1 extensions
│   └── viz/
│       ├── phase{1,2,3}_figures.py  # 18 bilingual editorial figures (PNG + SVG)
│       ├── build_web_site.py        # Pure-Python GitHub Pages compiler (13 pages)
│       └── web/                     # Jinja2 templates, editorial CSS, ES6 app.js
├── report/
│   ├── en/                          # English chapters (00–04) + figures/
│   └── es/                          # Spanish chapters (00–04) + figures/
└── tests/                           # 34 end-to-end tests across Phases 1–4 & P1
```

## Quickstart (`uv`)

```powershell
# Sync locked environment
uv sync

# Build the bilingual interactive website into site/
uv run python -m src.viz.build_web_site

# Preview locally (auto-detects browser locale with ES/EN toggle)
uv run python -m http.server -d site 8000

# Run lint and all 34 tests
uv run ruff check .
uv run pytest -v
```

*(Note: `build_web_site` reads strictly from committed `data/processed/summary_*.csv` and `report/{en,es}/`, so CI builds cleanly on a fresh checkout without re-downloading `data/raw/`.)*

---

## How to Cite

> MCCFern (2026). *Inmigración Bajo la Lupa: Empirical Analysis of Immigration, Demographics, and Economic Growth in Spain (1960–2026)*. GitHub Pages & Repository: https://github.com/MCCFern/Inmigraci-n-Bajo-la-Lupa

```bibtex
@misc{mccfern2026inmigracion,
  author       = {MCCFern},
  title        = {Inmigraci{\'o}n Bajo la Lupa: Spain Migration and Economic Growth (1960--2026)},
  year         = {2026},
  howpublished = {\url{https://github.com/MCCFern/Inmigraci-n-Bajo-la-Lupa}},
  note         = {Bilingual interactive publication: https://mccfern.github.io/Inmigraci-n-Bajo-la-Lupa/}
}
```

## License

- **Code, tests, workflows & agent specs:** [MIT License](LICENSE)
- **Reports, figures & documentation:** [CC BY 4.0](LICENSE)
- **Underlying official statistics:** Governed by INE, Eurostat, ISTAC/MIVAU, and Banco de España open-data terms.
