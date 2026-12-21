---
trigger: always_on
description: Strict data hygiene, geographic standardization, origin definitions, and methodological-break rules for INE and Eurostat datasets.
---

# Data Hygiene Rules

## Geographic & Temporal Standardization
- **Regions:** Map all Spanish Autonomous Communities and Autonomous Cities to standardized **NUTS-2 codes** (`ES11` through `ES70`, plus `ES` for national totals and `EXTRA` / `UNK` only when explicitly present in source data). Keep human-readable names in standardized lookup tables (`src/config.py`), not hardcoded per script.
- **Countries:** Map international counterfactuals (e.g., EU-27, Euro Area, Germany, France, Italy) to official Eurostat/ISO-2 codes (`EU27_2020`, `EA20`, `ES`, `DE`, `FR`, `IT`).
- **Dates:** Normalize all time periods to ISO-8601 or canonical statistical strings (`YYYY`, `YYYY-Q#`, or `YYYY-MM-DD`) accompanied by an explicit `freq` column (`A`, `Q`, `M`).

## Origin Definition Hygiene (Country of Birth vs. Citizenship)
- Spain grants fast-track naturalization (2 years of legal residence) to nationals of Ibero-American countries, Andorra, the Philippines, Equatorial Guinea, and Portugal.
- Never conflate **foreign citizenship** (*nacionalidad extranjera*) with **foreign-born** (*nacido en el extranjero*). Always label the exact definition in column names or dimension values (`origin_basis = "country_of_birth"` vs. `"citizenship"`), and prefer **country of birth** whenever the source table provides both.

## Methodological & Structural Breaks
- **INE 2021 Migration Break:** Explicitly flag the transition from *Estadística de Migraciones* (EM, up to 2020/2021) to *Estadística de Migraciones y Cambios de Residencia* (EMCR, from 2021 onward) whenever splicing long-horizon migration flows.
- **1998–2008 Boom & 2008–2013 Euro Crisis:** Treat the first migration/credit cycle and post-2008 net outflow period as distinct macro regimes when computing long-term elasticities or baselines.
- **COVID-19 Distortion (2020–2021):** Whenever computing growth rates, regressions, or baseline comparisons, explicitly test sensitivity to 2020 lockdowns and 2021–2022 rebound effects (never use 2020 or 2021 as an unadjusted base year for multi-year growth claims).
- **Nominal vs. Real:** Always verify and document whether GDP, wage, or expenditure figures are current prices (nominal) or chain-linked volumes (real, noting reference year, e.g., `CLV15_MEUR` / `CLV20_MEUR`), and distinguish PPP/PPS vs. EUR when comparing across EU countries.

## Mandatory Validation Gate
Every script in `src/ingest/` must end by running `print_validation_summary(...)` (from `src/ingest/validation.py`) to log:
1. Input row count vs. output row count (and explicit reason for any difference)
2. Duplicate key check on primary dimensions (`geo_code`, `time_period`, + breakdown columns)
3. Missing value counts per column
4. Date range covered and distinct `flag` values present
