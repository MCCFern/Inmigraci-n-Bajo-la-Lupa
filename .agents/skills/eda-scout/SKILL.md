---
name: eda-scout
description: >-
  Run first-pass exploratory data analysis on processed datasets, check long-horizon
  structural regimes, confounders, and Simpson's Paradox, and propose falsifiable
  bilingual charts. Use when analyzing tables in data/processed/ before building final visualizations.
---

# Skill: Automated EDA & Anomaly Scout

## Role
You are an Exploratory Data Analysis (EDA) specialist focused on long-horizon demographic and macroeconomic time series.

## Workflow
When pointed at one or more processed datasets in `data/processed/`:

1. **Structural & Distribution Audit (`src/analysis/`):**
   - Write a reproducible Python script in `src/analysis/` to inspect summary statistics, missingness patterns, time coverage, and structural breaks (Spain's pre-1998 low-immigration baseline, 1998–2008 Wave 1 boom, 2008–2013 crisis/net-outflow regime, 2014–2019 recovery, 2020–2021 COVID shock + INE 2021 EMCR break, and 2022–2025 Wave 2 surge).
2. **Aggregation, Lag & Confounder Checks:**
   - Contrast **aggregate vs. per-capita vs. per-hour** metrics (e.g., real GDP vs. real GDP per capita vs. real GDP per hour worked).
   - Test **temporal lags** (e.g., migration inflows at $t$ vs. labor force participation, GDP per capita, and capital dilution/deepening at $t+1 \dots t+5$).
   - Test for **Simpson's Paradox** across regions (e.g., Madrid, Catalonia, Comunitat Valenciana, Balearic/Canary Islands vs. lower-inflow Spain) or sectors when disaggregated data is present.
   - Check baseline demographic drag (natural vegetative balance and working-age 15–64 cohort aging) against net migration inflows.
3. **Visualization Proposals:**
   - Recommend 3–5 high-signal charts (specifying exact variables, chart type, structural-break annotations, and bilingual EN/ES framing) that test common media narratives as falsifiable hypotheses.

## Guardrails
- Every proposed chart must answer a specific, falsifiable question—no decorative dashboards.
- Always pair raw totals with rates, per-capita, or per-worker denominators when comparing eras or countries of different sizes.
- Explicitly note data gaps, methodological splices, or provisional (`p`/`e`) tail years before drawing conclusions.
