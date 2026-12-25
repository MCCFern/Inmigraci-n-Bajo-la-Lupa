# Phase 1: From Emigrant Nation to Demographic Engine — Accounting Decomposition, Endpoint Robustness, and Identification Limits in Spain (1960–2025)

*Part 1 of **Spain Migration & Economic Growth (Inmigración Bajo la Lupa)** — Long-horizon macroeconomic and demographic baseline.*

---

## Executive Summary

Public debate over immigration and economic growth in Spain is routinely polarized between two sweeping claims:
- **The Expansionist Headline:** *"Spain is outgrowing major Eurozone economies thanks to demographic and labor-market dynamism."*
- **The Skeptical Headline:** *"Spain's GDP expansion is merely an aggregate population effect; per-capita output and productivity are stagnant."*

Evaluating 65 years of demographic balances (**1960–2025**) and 30 years of harmonized European National Accounts (**1995–2025**) shows what macroeconomic accounting can—and cannot—establish:

1. **Sixty-Five Years of Demographic Reversal (`H0`):** Spain was a net emigration country during 1960–1975 (`−622k` cumulative migration-plus-adjustment balance alongside `+6.24M` natural increase). Sustained net inflows began in **1991** and concentrated in two major waves: **Wave 1 (1998–2008, `+5.37M` cumulative net migration plus statistical adjustments)** and **Wave 2 (2016–2025)**. Between them, net inflows slowed in 2009–2011 (`+279k`) before **four years of net outflow in 2012–2015 (`−503k`, netting to `−224k` across 2009–2015)**. Total resident deaths first exceeded births in **2015 (`−2.0k`)**, edged slightly positive in 2016 (`+0.5k`), and have remained uninterruptedly negative since **2017**. During **2022–2025**, Spain's resident population increased by **`+2.10 million`** (`GROW`), the net result of **`+2.59 million`** in Eurostat's migration-plus-adjustment balance (`CNMIGRAT`, or `+2.61M` in INE `EMCR` net external migration)—representing **`123.0%` of observed population increase**—offset by **`−484k`** in natural vegetative decline (`−23.0%`).
2. **Origin Definitions & Survey Breaks:** Measuring immigration by *foreign citizenship* rather than *country of birth* omits Spanish citizens born abroad. On **1 October 2026** (`INE ECP Table 79273`, provisional), **`10.43 million` residents (`20.89%` of Spain's `49.94M` population) were born abroad**, compared with **`7.52 million` (`15.06%`) holding foreign citizenship**. The **`5.84 pp` (`2.91M`) net definition gap** reflects **`3.44 million` Spanish citizens born abroad** minus `0.52 million` foreign citizens born in Spain *(INE Table 79273 cross-classifies current citizenship and birthplace without identifying whether Spanish citizenship was acquired via residence naturalization, descent, option, or other routes)*. Separately, INE's 2021 methodological transition (`EM → EMCR`) raised measured 2021 gross inflows by `+67.9%` and gross outflows by `+83.0%` (`+43k` net difference), prohibiting unadjusted splices of gross flow headlines across 2021.
3. **Accounting Decomposition of Post-COVID Growth (`H1`, 2019–2025 Clean Base):**
   - Between **2019 and 2025**, Spain's aggregate real GDP (`CLV20`) grew **`+10.03%` (`+1.59%/yr` annualized log growth)**, ahead of the Euro Area (`+6.82%`, `+1.10%/yr`), France (`+5.67%`), and Germany (`+0.83%`).
   - **Population growth accounts for `49.4%` (`+0.79%/yr`) of Spain's real log GDP growth in this accounting identity. This decomposition does not identify how much the economy would have grown in the absence of immigration**, because labor-demand shocks (such as tourism reopening or fiscal investment) jointly drive output and migration, while migration itself can affect productivity, hours, employment, and capital accumulation.
   - **Real GDP per capita (`CLV20`)** rose **`+4.96%` cumulative (`+0.81%/yr`)**—slightly above the Euro Area (`+0.77%/yr`), France (`+0.53%/yr`), and Germany (`−0.12%/yr`), **but below the EU-27 (`+0.97%/yr`, `+6.02%`) and shrinking-population Italy (`+1.42%/yr`, `+8.88%`)**. *(Portugal records `+1.16%/yr` under official National Accounts population `POP_NC`, vs. `+0.25%/yr` in a sensitivity check using `demo_gind` annual-average population, which carries a `2022` structural-break flag `b`; see Section 3.2.)*
   - **The COVID Base-Year Distortion:** Starting in **2021** inflates Spain's annualized per-capita growth to **`+2.63%/yr`**—over **3×** the 2019–2025 pace—by capturing recovery from Spain's steep 2020 contraction (`−10.9%` aggregate; `−11.4%` per capita).
   - **30-Year Relative Position (`1995–2025`):** Over 1995–2025, Spain's real `CLV20` GDP expanded `+82.7%` (`+47.0%` per capita vs. `+53.1%` in the EU-27), while Eurostat's current-price spatial `PPS` per-capita index (`EU-27 = 100`) stood at `91.4` in 1995, peaked at `104.9` in 2006 (`104.1` in 2007), and stood at `91.4` in 2025.
4. **Narrowing Productivity-Growth Shortfall & Descriptive Working-Age Changes (`H2`):**
   - Across historical periodizations, **Spain's hourly productivity-growth shortfall relative to the Euro Area has narrowed substantially since Wave 1**: from **`−0.96 pp/yr`** (`1998–2007`) or **`−0.83 pp/yr`** (`1998–2008`) to **`−0.16 pp/yr`** over the full Wave 2 span (`2016–2025`), **`−0.06 pp/yr`** (`2018–2025`), **`+0.09 pp/yr`** (`2019–2024`), and **`+0.01 pp/yr`** (`2019–2025`, `+0.33%/yr` vs. `+0.32%/yr`). Near-equal growth rates stabilize—rather than close—pre-existing productivity *level* gaps, and Spain still trailed the wider EU-27 (`−0.43 pp/yr` in `2016–2025`; `−0.23 pp/yr` in `2019–2025`). Meanwhile, because annual hours per worker fell (`−0.46%/yr` in `2019–2025`), Spanish **real GDP per employed person declined `−0.80%` cumulative** even as output per hour rose `+1.97%`.
   - Between 1 January 2019 and 1 January 2025, observed resident stocks aged `15–64` changed by **`−629,719` among the Spanish-born** and **`+2,260,167` among the foreign-born** (`+1,630,448` net, `+5.26%`, whereas working-age stocks contracted `−1.66%` in Germany and `−2.37%` in Italy). Even with this working-age inflow, Spain's **observed old-age demographic dependency ratio (`65+` per 100 aged `15–64`) worsened from `29.24` to `31.22`** as the `65+` population grew by `+1.12M`.

---

## 1. Sixty-Five Years of Demographic Reversal (1960–2025)

![Spain's 65-Year Demographic Reversal](figures/fig01_demographic_transition_1960_2025.png)

Using `Eurostat demo_gind` (`1960–2025`), Table 1 summarizes Spain's demographic regimes:

| Historical Regime | Years | Cumulative Natural Change (`NATGROW`) | Cumulative Net Migration + Adj. (`CNMIGRAT`) | Actual Population Change (`GROW`) | Avg. Annual `CNMIGRAT` | Avg. `CNMIGRAT` Rate (per 1,000) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baby Boom & Emigration** | 1960–1975 | `+6,241,653` | `−622,228` | `+5,619,425` | `−38,889 / yr` | `−1.25` |
| **Democratic Transition & Return** | 1976–1985 | `+2,642,140` | `−57,370` | `+2,584,770` | `−5,737 / yr` | `−0.15` |
| **EEC Entry & Inflection** | 1986–1997 | `+745,843` | `+866,411` | `+1,612,254` | `+72,201 / yr` | `+1.82` |
| **Wave 1 Immigration Boom** | 1998–2008 | `+725,863` | `+5,369,961` | `+6,095,824` | `+488,178 / yr` | `+11.34` |
| **Euro Crisis (Slowdown + 2012–15 Outflow)** | 2009–2015 | `+418,494` | `−223,643` | `+194,851` | `−31,949 / yr` | `−0.68` |
| **Pre-COVID Wave 2 Takeoff** | 2016–2019 | `−141,950` | `+1,041,116` | `+899,166` | `+260,279 / yr` | `+5.55` |
| **COVID-19 Shock** | 2020–2021 | `−264,138` | `+432,931` | `+168,793` | `+216,466 / yr` | `+4.57` |
| **Post-COVID Wave 2 Surge** | 2022–2025 | `−483,990` | `+2,587,246` | `+2,103,256` | `+646,812 / yr` | `+13.33` |

### Reconciling Four Distinct Demographic Quantities (2022–2025)
Observed migration flows, statistically adjusted balances, and total population growth must not be treated as interchangeable. Across **2022–2025**:

| Demographic Quantity | Source & Code | Cumulative Persons (2022–2025) | Share of Actual Population Increase (`GROW`) |
| :--- | :--- | :---: | :---: |
| **Net external migration (observed flows)** | INE `EMCR` (`Tables 69688 − 69703`) | **`+2,608,339`** | `124.0%` |
| **Net migration plus statistical adjustments** | Eurostat `demo_gind` (`CNMIGRAT`) | **`+2,587,246`** | `123.0%` |
| **Natural population change (births − deaths)** | Eurostat `demo_gind` (`NATGROW`) | **`−483,990`** | `−23.0%` |
| **Actual resident population increase** | Eurostat `demo_gind` (`GROW`) | **`+2,103,256`** | **`100.0%`** |

*Data limitation:* Eurostat's `CNMIGRAT` equals `GROW − NATGROW`, incorporating inter-censal and municipal-register statistical adjustments (visible in isolated positive spikes in `1967` and `1970` and the smooth `1992–1999` plateau). Because total natural change was negative (`−484k`), Spain's actual resident population grew by `+2.10M` (`409k` less than net external migration).

---

## 2. Origin Definitions, Working-Age Stocks, and Old-Age Dependency

![Origin Definitions and Working-Age Stock Changes](figures/fig02_origin_blindspot_and_working_age.png)

### 2.1. Country of Birth vs. Citizenship (INE 2×2 Matrix) & The 2021 Break
- **The `5.84 pp` Definition Gap (`INE Table 79273`):** On **1 October 2026** (`p`), Spain had **`49,935,642`** residents, of whom **`10,433,091` (`20.89%`)** were foreign-born and **`7,518,237` (`15.06%`)** held foreign citizenship. The **`5.84 pp` (`2,914,854`) net gap** equals **`3,437,792` Spanish citizens born abroad** (`32.95%` of all foreign-born residents) minus **`522,938` foreign citizens born in Spain**. *Data limitation:* `INE Table 79273` records current citizenship and birthplace only; it cannot distinguish how citizenship was acquired (whether via Spain's 2-year residence naturalization channel for Ibero-American/selected countries, standard residence periods, *jus sanguinis* descent abroad, or option).
- **The 2021 INE `EM → EMCR` Break:** In the 2021 overlap year, `EMCR` recorded `887,960` gross immigrations and `696,866` gross emigrations (`+191,094` net) versus `EM`'s `528,856` and `380,786` (`+148,070` net)—a `+67.9%` jump in gross inflows and `+83.0%` jump in gross outflows (`+43,024` net gap). Gross flow totals cannot be compared directly across the 2021 break.

### 2.2. Observed Working-Age Stocks vs. Old-Age Demographic Dependency
Figure 2B decomposes observed 1 January **2019–2025** changes in resident **working-age population stocks (`15–64`)** by birthplace (`Eurostat migr_pop3ctb`): in Spain, Spanish-born residents aged `15–64` declined by **`−629,719` (`−2.03 pp`)**, foreign-born residents aged `15–64` increased by **`+2,260,167` (`+7.30 pp`)**, and total residents aged `15–64` increased by **`+1,630,448` (`+5.26%`)**—whereas working-age population stocks fell `−1.66%` in Germany and `−2.37%` in Italy.

Crucially, **these stock changes are descriptive observations, not an estimated no-immigration economic or fiscal counterfactual** (they do not model participation, employment, mortality, or endogenous return migration). Reconstructing Spain's full age distribution from `migr_pop3ctb` (Figure 5B and Table 3) reveals that **old-age demographic dependency still worsened between 2019 and 2025**:

| Spain Demographic Stock Metric (`Eurostat migr_pop3ctb`) | 1 January 2019 | 1 January 2025 | Observed Change (2019–2025) |
| :--- | :---: | :---: | :---: |
| **Total resident population** | `46.92 M` (`46,918,951`) | `49.13 M` (`49,128,297`) | `+2.21 M` (`+4.71%`) |
| **Working-age population (`15–64`)** | `30.98 M` (`30,975,161`) | `32.61 M` (`32,605,609`) | `+1.63 M` (`+5.26%`) |
| **Older population (`65+`)** | `9.06 M` (`9,056,923`) | `10.18 M` (`10,178,625`) | `+1.12 M` (`+12.38%`) |
| **Working-age share (`15–64 / Total`)** | `66.02%` | `66.37%` | `+0.35 pp` |
| **Old-age dependency (`65+` per 100 aged `15–64`)** | **`29.24`** | **`31.22`** | **`+1.98` per 100** |

Immigration likely moderated the pace of dependency aging compared with Italy (`35.8 → 39.0`) or Germany (`33.2 → 35.9`), but quantifying that moderation requires an explicit cohort-component demographic and labor-force counterfactual beyond observed stocks.

---

## 3. Macroeconomic Accounting, Endpoint Sensitivity, and Confounders (1995–2025)

![Aggregate vs Per-Capita Trajectories](figures/fig03_aggregate_vs_percapita_trajectories.png)

Using Eurostat ESA 2010 National Accounts (`nama_10_gdp`, `nama_10_pe`, `nama_10_a10_e`, `nama_10_pc`), we partition real chain-linked (`CLV20`) GDP growth into four exact log-additive accounting terms:

$$\Delta \ln(\text{GDP}) = \Delta \ln(\text{Pop}) + \Delta \ln\left(\frac{\text{Emp}}{\text{Pop}}\right) + \Delta \ln\left(\frac{\text{Hours}}{\text{Emp}}\right) + \Delta \ln\left(\frac{\text{GDP}}{\text{Hours}}\right)$$

![Macro Growth Decomposition Across Regimes and Peers](figures/fig04_macro_growth_decomposition_regimes.png)

### 3.1. Exact Accounting Decomposition Table (Annualized Log Percentage Points / Year)

| Window & Economy | Real GDP $\Delta\ln(Y)$ | Pop. Scale $\Delta\ln(P)$ | Real GDP/cap $\Delta\ln(Y/P)$ | Employed / Resident $\Delta\ln(E/P)$ | Hours / Worker $\Delta\ln(H/E)$ | Hourly Prod. $\Delta\ln(Y/H)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Spain: Wave 1 (1998–2007)** | **`+3.65%`** | `+1.31%` | `+2.34%` | `+2.42%` | `−0.37%` | `+0.29%` |
| **Spain: Euro Crisis (2007–2013)** | **`−1.33%`** | `+0.49%` | `−1.82%` | `−3.38%` | `−0.07%` | `+1.63%` |
| **Spain: Recovery (2013–2019)** | **`+2.59%`** | `+0.18%` | `+2.41%` | `+2.05%` | `−0.10%` | `+0.46%` |
| **Spain: Post-COVID Clean Base (2019–2025)** | **`+1.59%`** | **`+0.79%`** | **`+0.81%`** | `+0.94%` | `−0.46%` | **`+0.33%`** |
| *Spain: Distorted COVID Base (2021–2025)* | *`+3.67%`* | *`+1.04%`* | *`+2.63%`* | *`+2.04%`* | *`−0.01%`* | *`+0.60%`* |
| **Euro Area (`EA20`, 2019–2025)** | `+1.10%` | `+0.33%` | `+0.77%` | `+0.61%` | `−0.16%` | `+0.32%` |
| **EU-27 (`EU27_2020`, 2019–2025)** | `+1.22%` | `+0.25%` | `+0.97%` | `+0.58%` | `−0.17%` | `+0.56%` |
| **Portugal (`PT`, 2019–2025, `POP_NC`)** *(see 3.2)* | `+1.86%` | `+0.71%` | `+1.16%` | `+0.63%` | `+0.29%` | `+0.23%` |
| **Italy (`IT`, 2019–2025)** | `+1.19%` | `−0.23%` | `+1.42%` | `+1.15%` | `+0.36%` | `−0.09%` |
| **France (`FR`, 2019–2025)** | `+0.92%` | `+0.39%` | `+0.53%` | `+0.72%` | `−0.05%` | `−0.14%` |
| **Germany (`DE`, 2019–2025)** | `+0.14%` | `+0.26%` | `−0.12%` | `−0.05%` | `−0.44%` | `+0.36%` |
| **Spain: Full 30 Years (1995–2025)** | **`+2.01%`** | `+0.72%` | `+1.28%` | `+0.92%` | `−0.20%` | `+0.57%` |
| **Euro Area (`EA20`, 1995–2025)** | `+1.49%` | `+0.31%` | `+1.18%` | `+0.56%` | `−0.26%` | `+0.88%` |
| **EU-27 (`EU27_2020`, 1995–2025)** | `+1.62%` | `+0.20%` | `+1.42%` | `+0.51%` | `−0.25%` | `+1.16%` |

### 3.2. Endpoint Robustness, Denominator Sensitivity, and Measurement Precision

![Productivity Endpoint Sensitivity and Old-Age Dependency](figures/fig05_robustness_windows_and_dependency.png)

1. **Endpoint Sensitivity of Wave 2 Hourly Productivity (Figure 5A):** Because Section 1 dates Wave 2 demographically from 2016, evaluating hourly productivity only from 2019 tests a sub-period. Table 5 reports annualized log hourly productivity growth across alternative Wave 1 and Wave 2 endpoints:

| Periodization Window | Spain (`ES`) | Euro Area (`EA20`) | `ES − EA20` Gap | EU-27 (`EU27_2020`) | `ES − EU-27` Gap |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Wave 1 (`1998–2007`)** | `+0.29%` | `+1.25%` | **`−0.96 pp`** | `+1.74%` | `−1.45 pp` |
| **Wave 1 incl. 2008 (`1998–2008`)** | `+0.27%` | `+1.10%` | **`−0.83 pp`** | `+1.54%` | `−1.27 pp` |
| **Wave 2 full span (`2016–2025`)** | `+0.32%` | `+0.47%` | **`−0.16 pp`** | `+0.75%` | `−0.43 pp` |
| **Wave 2 pre-COVID (`2018–2025`)** | `+0.31%` | `+0.37%` | **`−0.06 pp`** | `+0.60%` | `−0.28 pp` |
| **Wave 2 excl. 2025 tail (`2019–2024`)** | `+0.27%` | `+0.19%` | **`+0.09 pp`** | `+0.41%` | `−0.14 pp` |
| **Wave 2 clean pre-COVID (`2019–2025`)** | `+0.33%` | `+0.32%` | **`+0.01 pp`** | `+0.56%` | `−0.23 pp` |
| **Wave 2 post-reopening (`2022–2025`)** | `+0.39%` | `−0.14%` | **`+0.53 pp`** | `+0.31%` | `+0.08 pp` |

   The robust finding is that **Spain's relative hourly productivity-growth shortfall vs. the Euro Area narrowed substantially compared with Wave 1**, rather than remaining permanently positive across every Wave 2 start year. Moreover, matching growth rates **preserves an existing productivity level gap** rather than closing it.

   **Institutional Base-Year Reconciliation (`Spain`, `CLV20` vs. Public Benchmarks):** Different headline GDP and GDP-per-capita rates cited across Spanish institutions reflect window choice and the `2021→2022` reopening jump (`+5.25%` log GDP/cap) rather than conflicting underlying accounts:

   | Base Window & Institutional Benchmark | Our `CLV20` GDP (Cum. / Log/yr) | Our `CLV20` GDP/cap (Log/yr) | Published Benchmark & Origin Note |
   | :--- | :---: | :---: | :--- |
   | **`2019–2025` (Clean pre-COVID, this study)** | `+10.03%` / `+1.59%` | **`+0.81%`** | Population log-share = **`49.4%`** (accounting identity, not causal output). |
   | **`2022–2025` (BBVA Research & Funcas)** | **`+8.87%`** / `+2.83%` | **`+1.75%`** (`+1.77%` CAGR) | Matches BBVA (`+1.8%/yr`, `25%–40%` share under `−19%` to `−20%` prod. gap) and Funcas (`47%` / `4.2 pp` of cum. GDP, implied `8.94%`, measuring foreign-labor GDP contribution rather than total population share). |
   | **`2021→2025` (BdE *Informe Anual 2025*, June 2026)** | `+15.80%` / **`+3.67%`** | **`+2.63%`** | Matches BdE (`+2.7%/yr` GDP/cap, `+0.5 pp` imm. contrib.; `+1.7 pp` of GDP); **`50.0%`** of 4-yr GDP/cap gain stems from `2021→2022` alone. |
   | **`2021→2024` (BdE *BE 2025/T2 Art. 10*, Cuadrado & Regil 2025)** | `+12.88%` / `+4.04%` | **`+2.98%`** | Matches BdE (`+2.9%/yr` `CLV15`, **`+0.4 pp` citizenship vs. `+0.7 pp` country of birth**, confirming our `5.84 pp` origin gap; **`−0.1 / −0.2 pp`** hourly prod. contrib.); **`58.8%`** from `2021→2022` alone. |
2. **Portugal Annual-Average Denominator Sensitivity (`+1.16%/yr` vs. `+0.25%/yr`):** Comparing annual-average populations consistently (`2019` vs. `2025`), Spain's National Accounts `POP_NC` (`47.09M → 49.36M`) and demographic `demo_gind AVG` (`47.12M → 49.36M`) differ by just `3,142` persons in 2025 (`+0.81%/yr` vs. `+0.82%/yr` real GDP/capita). For **Portugal**, `POP_NC` (`10,354,450 → 10,804,160`) and `demo_gind AVG` (`10,354,446 → 11,405,627`) matched to 4 persons in 2019 (`−4`) before diverging by **`+601,467` persons in 2025** following a **2022 structural break (`flag = b`)** in `demo_gind`. Deflating Portugal's real GDP by `demo_gind AVG` reduces 2019–2025 annualized real GDP per capita growth from **`+1.16%/yr` (official National Accounts)** to **`+0.25%/yr` (denominator sensitivity)**; Phase 1 reports both without attributing the unbenchmarked break to a single administrative source.
3. **Volume, Spatial Price, and Employment Definitions (`CLV20`, `PPS`, `Emp/Pop`, `Hours/Emp`):**
   - `CLV20` measures chain-linked volumes referenced to `2020 = 100` using annually updated previous-year price weights (not fixed 2020 price structures throughout 1995–2025).
   - `PC_EU27_2020_HAB_MPPS_CP` measures current-price output converted at annual spatial Purchasing Power Parities (`EU-27 = 100`), intended primarily for cross-country spatial comparisons in a given year; the endpoint equality of `91.4` in 1995 and `91.4` in 2025 establishes identical published relative standing at those endpoints without identifying which relative price or terms-of-trade channels offset Spain's `−4.0%` cumulative `CLV20` per-capita volume lag vs. EU-27.
   - `EMP_DC / POP_NC` divides domestic employed persons by resident population of all ages (*employed persons per resident*), distinct from conventional labor-force employment rates (`Employed / 15–64`). Because annual hours per employed person in Spain fell `−0.46%/yr` (`1,678 → 1,633` hours) over 2019–2025, **real GDP per employed person fell `−0.80%` cumulative** even as total hours worked rose `+7.90%` and real output per hour rose `+1.97%` *(the specific contributions of contract composition, part-time shifts, or sickness absence are not tested in Phase 1)*.

### 3.3. Reproducible Lag Inference (`Bartlett HAC` & Financial-Crisis Sensitivity)
To test whether aggregate annual data (`1996–2025`) exhibit robust lagged linear associations between Spain's net migration rate (`CNMIGRAT / AVG`, in %) at $t - k$ ($k \in \{0,1,2,3\}$) and log macro growth at $t$, `src/analysis/macro_decomposition.py` estimates OLS regressions with **calendar-year-spaced Bartlett-kernel HAC standard errors** (`bandwidths L = 1..4`, finite-sample factor $N/(N-2)$, Student-$t_{N-2}$ distribution) and Holm-Bonferroni family-wise error adjustment across the 24 primary tests (`3 outcomes × 4 lags × 2 samples`):

- **Bandwidth & Multiple-Testing Sensitivity:** Excluding the `2020–2022` COVID shock/reopening window ($N = 27$ at $k=0$), contemporaneous hourly productivity growth shows $r = -0.385$ (OLS slope $\hat{\beta} = -0.455$), with unadjusted $p_{\text{iid}} = 0.0474$ and Bartlett-HAC $p$-values of **`0.0461` (`L=1`), `0.0621` (`L=2`), `0.0700` (`L=3`), and `0.0696` (`L=4`)**. Across the 24 exploratory tests, **Holm-Bonferroni adjusted $p = 1.00$** for every outcome and lag.
- **Sensitivity to `2008–2010` Financial-Crisis Years:** At the 3-year lag ($k = 3$), additionally excluding the `2008–2010` recession crash ($N = 25 \to 22$) collapses the apparent positive association with hourly productivity and the negative association with employment:

| Outcome at $t$ vs. Net Migration Rate at $t - 3$ | Excl. COVID `2020–2022` ($N = 25$) | Excl. COVID `2020–2022` & GFC `2008–2010` ($N = 22$) |
| :--- | :---: | :---: |
| **Real hourly productivity growth** | $r = +0.295$ ($p_{\text{iid}} = 0.152$, $p_{\text{HAC},L=2} = 0.222$) | **$r = +0.065$** ($p_{\text{iid}} = 0.775$, $p_{\text{HAC},L=2} = 0.605$) |
| **Employed per resident growth** | $r = -0.340$ ($p_{\text{iid}} = 0.096$, $p_{\text{HAC},L=2} = 0.183$) | **$r = -0.044$** ($p_{\text{iid}} = 0.848$, $p_{\text{HAC},L=2} = 0.726$) |
| **Real GDP per capita growth** | $r = -0.392$ ($p_{\text{iid}} = 0.053$, $p_{\text{HAC},L=2} = 0.078$) | **$r = -0.166$** ($p_{\text{iid}} = 0.461$, $p_{\text{HAC},L=2} = 0.207$) |

*Methodological takeaway:* Pearson correlations and simple OLS slopes are **not** structural elasticities; the `2008–2010` job-destruction productivity spike (`+1.63%/yr`) heavily drives the unadjusted 3-year lag sign flip; and failing to reject $H_0$ in `22–30` annual macro observations reflects **low statistical power and simultaneity**, not evidence that migration has zero economic effect.

### 3.4. Binding Identification Confounders in Phase 1
Aggregate National Accounts cannot separate immigration's causal impact from six simultaneous mechanisms active during `2019–2025`:

| Uncontrolled Confounder | Alternative / Simultaneous Mechanism Constraining Phase 1 |
| :--- | :--- |
| **Tourism reopening** | Post-pandemic non-resident tourism demand raises domestic GDP (`B1GQ`) and attracts service labor without entering resident population (`POP_NC`). |
| **NextGenerationEU fiscal impulse** | EU grants and national deficits (e.g., Italy's construction stimulus) expand output and employment independently of migration. |
| **Energy-shock asymmetry** | Germany's manufacturing exposure to the 2022 gas shock weakens it as an unadjusted macro comparator. |
| **Housing-supply inelasticity** | Inflows concentrate in booming urban labor markets where housing supply is already rigid. |
| **Sectoral reallocation** | Aggregate output per hour shifts mechanically when employment reallocates across high- and low-productivity industries. |
| **Labor formalization** | Administrative regularization and contract changes alter recorded `EMP_DC` and `Hours/Emp` relative to underlying informal output. Empirically, **Banco de España *Informe Anual 2025* (`Gráfico 1.29`, `RD 629/2022` *arraigo*)** documents initial authorizations jumping from `35k/yr` (`2014–2019`) to `~200k/yr` (`2023–2024`), lifting formal Social Security affiliation in construction and hospitality with **no statistically significant change in `EPA`**. |

---

## 4. Dual-Sided Steelman: What the Evidence Supports—and What Remains Unproven

### 4.1. The Strongest Productivity & Capital-Dilution Argument
Between 2019 and 2025, Spain's real GDP expanded `+10.03%`, total hours worked rose `+7.90%`, and real output per hour rose just `+1.97%`—while **real GDP per employed person fell `−0.80%`**. Over thirty years (`1995–2025`), Spanish hourly productivity grew `+0.57%/yr` versus `+1.16%/yr` in the EU-27, and Spain's recent narrowing of its growth shortfall relative to the Euro Area coincides with unusually weak productivity performance across major Eurozone peers (`−0.09%/yr` in Italy, `−0.14%/yr` in France). From this perspective, Spain continues to rely primarily on extensive labor utilization; if productive capital, infrastructure, and urban housing fail to scale proportionally, headline GDP growth can coexist with muted individual wage gains and worsening housing affordability.
- **What remains unproven in Phase 1:** That immigration *caused* capital dilution, depressed native wages, or drove housing-cost increases—establishing those claims requires capital-per-hour, real-wage distribution, and regional housing-affordability series not estimated here.

### 4.2. The Strongest Demographic & Complementarity Argument
Between 2019 and 2025, Spain gained `+1.63 million` working-age (`15–64`) residents despite losing `−630k` Spanish-born residents in that age group; foreign-born working-age additions (`+2.26M`) more than offset the entire observed domestic-born decline. Simultaneously, real GDP per capita rose `+4.96%`, real output per hour rose `+1.97%`, and hours worked per resident increased (`+0.48%/yr`). These observations refute the strong claim that large migration inflows necessarily depress average real output per resident or per hour worked, and the sharp narrowing of Spain's hourly productivity-growth gap relative to Wave 1 (`−0.96 pp/yr` in `1998–2007` vs. `−0.16` to `+0.01 pp/yr` in Wave 2) is consistent with stronger productive absorption and occupational matching.
- **What remains unproven in Phase 1:** Occupational complementarity for native workers, positive lifetime net fiscal contributions, or pension-system sustainability—questions made *more* urgent by the fact that Spain's old-age dependency ratio still rose from `29.24` to `31.22` (`2019–2025`).

---

## 5. Next Step: Phase 2 (EPA Micro/Sectoral Decomposition)

To test sectoral reallocation, educational and occupational matching, and labor-force participation directly by **country of birth**, Phase 2 pairs INE's **EPA (*Encuesta de Población Activa*)** with industry-level National Accounts (`nama_10_a64` / INE Contabilidad Nacional por ramas).
