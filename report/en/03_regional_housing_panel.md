# Phase 3: Regional Variation (`CCAA`), Physical Housing Supply, Matched Lease Scenarios, and Spatial Panel Identification Audit (2000–2026)

*Part 3 of **Spain Migration & Economic Growth (Inmigración Bajo la Lupa)** — Moving below national aggregates across Spain's 17 Autonomous Communities (`NUTS-2`), testing equal slopes across researcher-defined typologies, isolating the 2020 lockdown illusion in coastal reallocation, incorporating official regional physical housing completions (`ISTAC/MIVAU`), auditing rental-market horse-races and matched `2021–2024` tenant scenarios, and stress-testing shift-share 2SLS with regime weights, leave-one-regime-out checks, matched `TWFE-IV`, Anderson-Rubin weak-IV-robust confidence sets, and Holm-Bonferroni corrections.*

> **Bottom-line scope:** Phase 3's most defensible empirical contribution is the **wide divergence in modeled purchasing-power exposure between new and existing rental contracts over the matched `2021–2024` window (`−3.03 pp` nationally at a `30%` rent weight; `−4.06 pp` at `40%`)**, alongside a **physical housing completions shortfall relative to observed net household formation (`374,573` completions vs. `981,528` net households, `0.382` ratio in `2021–2024/25`)**. By contrast, two headline narratives from an earlier draft **do not survive robustness testing**: (1) the apparent `2019–2024` coastal sectoral reallocation reversal is **dominated by the `2019→2020` lockdown collapse in hospitality/trade hours** (turning negative across all five coastal regions over `2020–2024` and `2022–2024`), and (2) the negative stacked IV productivity coefficient is **`78.0%` driven by Wave 1 (`2002–2007`)** and **flips positive when Wave 1 is excluded**. Neither the tourism-vs-migration rental regression nor the shift-share 2SLS design establishes causal attribution of regional growth, employment, or rent changes to immigration.

---

## Executive Summary

Across Spain's **`17` Autonomous Communities (`ES11`–`ES62`, `ES70`; Autonomous Cities Ceuta `ES63` and Melilla `ES64` retained in descriptive exports)**, harmonized **INE (`ECP`, `EM`/`EMCR`, `EPA`, `CRE`, `EAES`, `IPVA`, `IPC`, `IPV`, `ECV`, `2021 Census`)**, **ISTAC / MIVAU (`E25004A_000001` physical starts & completions)**, **Eurostat (`NUTS-2` ESA 2010, Tourism, & harmonized `Y15-64`/`Y25-54` citizenship LFS rates)**, and **Banco de España (`si_1_5`)** tables yield four revised conclusions (`H8–H11`):

1. **Two-Speed Geography, Undetected Slope Heterogeneity, & the `2020` Coastal Lockdown Illusion (`H8`):**
   - Foreign-born population shares (`Jan 2025`, `INE 79274`) span **`6.0%` (Extremadura) to `28.7%` (Balearics)**, with citizenship-vs-birthplace gaps reaching **`8.3 pp` in Madrid and the Canary Islands** and **`5.8 pp` in Galicia**.
   - Cross-CCAA `2019–2024` ex-real-estate hourly productivity growth shows **no sign reversal between pooled OLS (`β = +0.052`, `p = 0.40`) and typology FE (`β = +0.139`, homoskedastic `p = 0.094`, `HC3 p = 0.113`)**—no Simpson's Paradox. Formal **$F$-tests cannot reject equal slopes** across researcher-defined typologies (`F = 0.232, p = 0.797` ex-L productivity; `F = 0.277, p = 0.763` `GDP/cap`; `F = 2.882, p = 0.099` `2024` level). Replacing Jan-1 population with an **annual-average denominator** slightly weakens the `GDP/cap` slope (`−0.0989, p = 0.056` → `−0.0959, p = 0.066`; following Jan-1: `−0.0928, p = 0.080`).
   - **Lockdown decomposition overturns the coastal reversal claim:** All five coastal/island regions show positive average reallocation over `2019–2024` (`+0.05` to `+0.32 pp/yr`), **yet the `2019→2020` lockdown transition alone contributed `+1.30` to `+2.78 pp`** as `NACE G-I` hours collapsed (`−33.2%` Balearics, `−28.1%` Canarias). Excluding `2020`, reallocation turns **negative in all five coastal regions over both `2020–2024` (`−0.16` to `−0.30 pp/yr`) and `2022–2024` (`−0.01` to `−0.14 pp/yr`)**—even as `2022–2024` total hourly productivity rose `+0.59%` to `+1.69%/yr` via within-sector recovery.
2. **Physical Housing Completions Shortfall, Weak Vacancy Correlation, & Indistinguishable Rent Drivers (`H9`):**
   - Incorporating **official ISTAC/MIVAU physical completions (`E25004A_000001`, reconciling with `BdE SI_1_5.17` national starts to `0.0` dwellings across `2020–2025`)** shows **`374,573` completed dwellings (`2021–2024`) against `981,528` net new households (`Jan 2021–Jan 2025`, `p`)**—a national ratio of **`0.382` completions per net new household** (`0.397` in `2022–2025/26`: `373,495` vs. `939,615`). Lowest `2021–2024/25` completion ratios appear in **Murcia (`0.232`), Valencia (`0.242`), Canary Islands (`0.258`), and Catalonia (`0.286`)**. As a secondary proxy, `INE 6155` new-home *transactions* yield `0.483` nationally (`2022–2025/26`: `0.548`; Extremadura `0.430` ranks fourth lowest, ahead of Madrid `0.444` and Balearics `0.451`). National permits (`BdE si_1_5`) fell to **`85,535` during the `2020` COVID dip** and recovered only to **`106.3k` (`2019`), `127.7k` (`2024`), and `139.0k` (`2025`)** vs. **`865.6k` in `2006`**.
   - Spain's **`3,828,307` zero/minimal-electricity-use dwellings (`14.38%` of `26.62M`, `2021 Census tpx=59531`)** correlate negatively but imprecisely with **actual `2021–2025` net household growth (`r = −0.284, p = 0.270`)** and `2021–2025` foreign-born growth (`r = −0.311, p = 0.224`), and show **near-zero correlation with new-contract rent inflation (`r = +0.016, p = 0.954`)**. Electricity metering cannot verify habitability, legal availability, or proximity to jobs.
   - Across `15` common-regime CCAA (`INE IPVA 59004`, excluding foral Basque Country `ES21` and Navarre `ES22`), **new-contract rents jumped `+19.30%` over `2021–2024` vs. `+7.49%` for existing contracts**. Joint HC3 regressions remain sensitive to single regions (dropping Balearics moves tourism `p` from `0.030` to `0.630`; dropping Canarias to `0.420`; dropping Valencia lowers migration `β` from `+1.99` to `+0.83`), and **Wald tests fail to distinguish the standardized tourism and migration coefficients (`p = 0.690` for new leases; `p = 0.267` for `IPV` house prices)**. Substituting **predetermined `2018` tourist nights/resident (`tour_occ_nin2`)** or **observed `EMCR 69763` net external migration (`2021–2023`)** shifts individual p-values across `0.05` without overturning positive point estimates.
3. **Matched `2021–2024` Modeled Purchasing-Power Scenarios & Incremental Rent Penalty (`H10`):**
   - Comparing **Existing, All, and New contracts over the exact same `2021–2024` window** (`INE 59004`, `30%` stylized rent weight applied to `EAES` workforce median `P50` earnings), Spain's modeled real `P50` change is **`−0.01%` (existing), `−0.43%` (all), and `−3.05%` (new)** versus **`−1.84%` general CPI**—a **`−3.03 pp` new-minus-existing wedge (`−4.06 pp` at `40%` weight)**.
   - Separating the **incremental new-rent exposure penalty (`g_tenant − g_CPI`)** clarifies regional narratives: **Andalusia's `−5.57%` modeled drop combines `−4.80%` general CPI wage erosion with `−0.77 pp` incremental rent exposure**, whereas **Valencia (`−2.80 pp` penalty; `−3.99 pp` new-vs-existing), Balearics (`−2.54 pp`; `−4.08 pp`), and Madrid (`−1.66 pp`; `−3.31 pp`)** face much larger rental-specific wedges. These are **modeled exposure scenarios applied to workforce earnings—not observed incomes of actual new-contract tenants**.
4. **Wave 1 Dominance (`78.0%`), Matched `TWFE-IV`, Anderson-Rubin CIs, & Holm-Bonferroni (`H11`):**
   - The stacked `Period-FE` shift-share IV (`7` harmonized birth regions, `2002` shares, exact leave-one-region-out scaling, `F_eff = 39.2`) draws **`78.04%` of its identifying covariance (`ω_t`) from `2002–2007`** (vs. `18.44%` from `2019–2024`, `2.25%` from `2007–2013`, `1.26%` from `2013–2019`). **Excluding `2002–2007` flips both productivity IV coefficients positive (`Total: −0.564 → +0.413, p = 0.192`; `Ex-L: −0.538 → +0.362, p = 0.184`; `2019–2024` alone: `+0.425 / +0.361, F = 23.3`)**, and annual ex-COVID ex-Wave-1 `Ex-L` productivity disappears (`+0.028, p = 0.908`).
   - Adding **matched `TWFE-IV` (CCAA + period FE)** yields **larger negative stacked productivity (`Total: −0.919, p = 0.034; Ex-L: −1.016, p = 0.055; F = 35.4`)**, **collapses `P10` wages (`+1.932 → +0.059, p = 0.979; weak F = 6.2, AR 95% CI [−8.22, +9.74]`)**, and **flips `IPVA` rents negative (`+0.343 → −0.381, p = 0.637; F = 7.9, AR 95% CI [−6.12, +0.81]`)**. Note `TWFE-IV` draws `63.6%` from `2002–2007` and just `0.7%` from `2019–2024`.
   - Under **Holm-Bonferroni correction across the 8 primary stacked `Period-FE IV` outcomes**, only **`15–64` employment (`p_Holm = 0.0064`) and `EPA` Spanish-citizen employment (`p_Holm = 0.0242`)** remain below `0.05` (while `Total GVA/hr` shifts to `0.2015` and `P10` to `0.2314`; under `TWFE-IV`, **zero** outcomes remain `< 0.05`). Harmonized Eurostat **`Y15-64` and `Y25-54` `NAT` employment models (`lfst_r_lfe2emprtn`)** confirm negative associations (`Y25-54 NAT TWFE-IV: −0.529, p = 0.036, AR [−1.02, +0.03]`), alongside persistent annual post-2007 total employment slopes (`−0.810, p = 0.049`).

---

## 1. Two-Speed Regional Geography & Citizenship Blindspots (`H8`)

![Regional Migration Typology and Citizenship Blindspots](figures/fig13_regional_migration_typology_and_naturalization.png)

For descriptive comparison, the `17` Autonomous Communities are grouped into three **researcher-defined typologies** (`Figure 13A`; `2024` Eurostat regional accounts and `2025` `ECP` carry provisional/definition flags `d,p` — cross-checked against `INE CRE` `45600`/`45599` for `2025`, where Spain posted `−0.02%` real labor productivity growth and `+1.58%` real GDP/capita growth):
- **Metro & Industrial Hubs** (`ES30` Madrid, `ES51` Catalonia, `ES21` Basque Country, `ES22` Navarre, `ES24` Aragon): Highest `2024` real hourly GVA (`€34.7–€41.3 CLV20/hr`). Economically heterogeneous despite sharing a category.
- **Tourism & Agro Coasts / Islands** (`ES53` Balearics, `ES70` Canary Islands, `ES52` Valencia, `ES62` Murcia, `ES61` Andalusia): Extreme tourism intensity (**`60.0k` [`59,951`] tourist nights per 1,000 inhabitants in Balearics [`73.85M` total]; `44.4k` [`44,439`] per 1,000 in Canarias [`99.49M` total]**, vs. `10.4k` per 1,000 in Spain overall) and fast Wave 2 inflows.
- **Aging Interior & Northwest** (`ES11` Galicia, `ES12` Asturias, `ES13` Cantabria, `ES23` La Rioja, `ES41` Castile & León, `ES42` Castilla-La Mancha, `ES43` Extremadura): Smaller foreign-born shares (`6.0%–18.8%`) and older demographic baselines.

**Figure 13B** shows why citizenship-based statistics obscure birthplace dynamics regionally (`Jan 2025`, `INE 79274`): **Madrid (`8.27 pp`: `24.9%` vs. `16.6%`)** and **Canary Islands (`8.28 pp`: `23.5%` vs. `15.2%`)** exhibit the largest gaps, while **Galicia (`5.80 pp`: `12.2%` vs. `6.4%`)** sees nearly half of foreign-born residents holding Spanish citizenship. (As noted in Phase 1, the cross-tabulation cannot distinguish acquisition via residence, descent, or option.)

---

## 2. Equal-Slopes Test, Denominator Sensitivity, & the `2020` Coastal Lockdown Artifact (`H8`)

![Regional Equal Slopes Test and 2020 Coastal Lockdown Reallocation](figures/fig14_regional_simpson_paradox_and_shift_share.png)

Testing formally whether pooled cross-CCAA slopes mask a sign-reversing Simpson's Paradox—or even statistically distinct typology slopes (`summary_regional_simpson_audit.csv`, `N = 17 CCAA`):

| Test (`N = 17 CCAA`) | Pooled OLS (`p`) | Typology FE (`p_OLS` / `p_HC3`) | Equal-Slopes `F` (`p`) | Metros (`n=5`) | Coasts (`n=5`) | Interior (`n=7`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`2024` Level: `FB %` → `GVA/hr` (€)** | `+0.211` (`0.16`) | `+0.280` (`0.058` / `0.225`) | `2.882` (`0.099`) | `−0.179` (`0.58`) | `+0.425` (`0.12`) | `+0.499` (`0.03`) |
| **`2019–24` Δ: Inflow → `GVA ex-L/hr`** | `+0.052` (`0.40`) | `+0.139` (`0.094` / **`0.113`**) | **`0.232`** (`0.797`) | `+0.065` (`0.66`) | `+0.146` (`0.11`) | `+0.214` (`0.34`) |
| **`2019–24` Δ: Inflow → `GDP/cap` (Jan 1)** | `−0.099` (`0.056`) | `−0.074` (`0.287` / `0.333`) | **`0.277`** (`0.763`) | `−0.004` (`0.97`) | `−0.129` (`0.07`) | `−0.063` (`0.73`) |
| **`2019–24` Δ: `GDP/cap` (Ann.-avg pop)** | **`−0.096`** (`0.066`) | `−0.082` (`0.250` / `0.311`) | `0.366` (`0.702`) | — | — | — |
| **`2019–24` Δ: `GDP/cap` (Next Jan 1)** | `−0.093` (`0.080`) | `−0.090` (`0.223` / `0.298`) | `0.460` (`0.643`) | — | — | — |

*Interpretation:* Neither growth outcome reverses sign (no Simpson's Paradox), **and `F`-tests provide little statistical evidence of different growth slopes across typologies** (admittedly underpowered at `N = 17`). Moreover, foreign-born inflow enters the denominator of `GDP/cap` mechanically, so a negative slope during adjustment windows does not imply falling output per incumbent resident.

**Why the `2019–2024` coastal reallocation reversal fails annual decomposition (`Figure 14B`, `summary_regional_shift_share_annual.csv`):**

| Region (`EX_REAL_ESTATE_L`, pp/yr) | `2000–2007` | `2016–2024` | `2019–2024` (Headline) | **`2019→2020` Lockdown Alone** | **`2020–2024` (Ex-2020)** | **`2022–2024` (Post-Reopen)** | `2022–2024` Total GVA/hr | `2020` `G–I` Hrs Δ (`Share Δ`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Balearics (`ES53`)** | `−0.202` | `+0.168` | `+0.320` | **`+2.468`** | **`−0.217`** | **`−0.142`** | `+1.687%/yr` | `−33.2%` (`−7.32 pp`) |
| **Canary Islands (`ES70`)** | `−0.453` | `+0.164` | `+0.317` | **`+2.783`** | **`−0.299`** | **`−0.108`** | `+1.551%/yr` | `−28.1%` (`−6.02 pp`) |
| **Murcia (`ES62`)** | `−0.630` | `+0.074` | `+0.129` | **`+1.297`** | **`−0.162`** | **`−0.102`** | `+0.931%/yr` | `−16.4%` (`−2.41 pp`) |
| **Valencia (`ES52`)** | `−0.391` | `−0.008` | `+0.047` | **`+1.447`** | **`−0.303`** | **`−0.117`** | `+0.595%/yr` | `−18.1%` (`−2.76 pp`) |
| **Andalusia (`ES61`)** | `−0.291` | `+0.024` | `+0.148` | **`+1.783`** | **`−0.261`** | **`−0.009`** | `+0.594%/yr` | `−19.6%` (`−3.38 pp`) |
| **Spain (`ES`)** | `−0.283` | `+0.087` | `+0.127` | **`+1.418`** | **`−0.196`** | `+0.026` | `+0.695%/yr` | `−20.0%` (`−3.22 pp`) |

*Revised conclusion:* All five coastal regions recorded positive average reallocation over `2019–2024`, **but that result is dominated by the exceptional `2020` contraction in labor-intensive hospitality/trade hours (`NACE G–I`)**. Reallocation contributions were **negative across all five regions during both `2020–2024` and `2022–2024`**. Encouragingly, hourly productivity *still grew* in all five coastal regions during `2022–2024` (`+0.59%` to `+1.69%/yr`)—driven by **within-sector** recovery rather than structural movement into higher-productivity industries.

---

## 3. Physical Housing Completions, Vacancy Geography, & Robust Rental Horse-Races (`H9`)

![Physical Housing Completions, Vacancy Geography, and Rent Horse-Race](figures/fig15_housing_bottleneck_vacancies_and_tourist_stock.png)

1. **Physical Completions vs. Net Household Formation (`Figure 15A`, `ISTAC/MIVAU E25004A_000001`):** Replacing the transactions proxy with official regional physical completions (mirroring MIVAU and matching **`BdE SI_1_5.17` national starts to `0.0` dwellings every year `2020–2025`**) confirms a sharp flow gap: Spain physically completed **`374,573` dwellings (`2021–2024`) while adding `981,528` net households (`Jan 2021–Jan 2025`, `p`)—a ratio of `0.382` completions per net new household** (`2022–2025/26`: `373,495 / 939,615 = 0.397`; `2025` ISTAC carry provisional flag `P`). Lowest regional `2021–2024/25` completion ratios appear in **Murcia (`0.232`), Valencia (`0.242`), Canary Islands (`0.258`), Catalonia (`0.286`), and Galicia (`0.299`)**, versus **Asturias (`0.695`) and Navarre (`0.693`)**. As a secondary indicator, `INE 6155` new-home *transactions* yield `0.483` nationally (`2022–2025/26`: `0.548`), with lowest ratios in **Valencia (`0.379`), Catalonia (`0.388`), Murcia (`0.413`), Extremadura (`0.430`), Madrid (`0.444`), and Balearics (`0.451`)**. National permits (`BdE si_1_5`) fell to **`85,535` in `2020` (COVID dip)**, recovering to **`106.3k` (`2019`), `127.7k` (`2024`), and `139.0k` (`2025`)**—still `84%` below **`2006`'s `865.6k`**. *Accounting caveat:* `ΔH_available = Completions − Demolitions + Conversions + Activated Vacancies − Withdrawals`, so `981,528 − 374,573` is **not** an exact physical shortage count. Moreover, observed household formation is **endogenous** to housing costs (expensive rents induce delayed nest-leaving and shared flats, understating latent demand).
2. **Electricity-Defined Vacancies (`Figure 15B`, `2021 Census tpx=59531`):** Spain's **`3,828,307` vacant dwellings (`14.38%` of `26.62M`)** show weak negative correlations with **actual `2021–2025` net household growth (`r = −0.284, p = 0.270`; Spearman `ρ = −0.326, p = 0.202`)**, `2021–2025` foreign-born growth (`r = −0.311, p = 0.224`), and `2019–2025` foreign-born growth (`r = −0.394, p = 0.118`), and **almost zero cross-sectional correlation with subsequent new-contract rent inflation (`r = +0.016, p = 0.954`)**. *Measurement limit:* Electricity metering cannot establish habitability, legal availability, ownership disputes, willingness to rent, second-home use, or municipal proximity to jobs.
3. **Why We Cannot Rank Tourism vs. Migration (`Figure 15C`, `summary_rent_horserace_robustness.csv`):** Over `2021–2024` (`N = 15` common-regime CCAA, excluding foral `ES21`/`ES22`), **new-contract rents (`IPVA 59004`) jumped `+19.30%` vs. `+7.49%` for existing contracts**. However, sensitivity audits prohibit ranking tourism against migration by individual p-values:

| Robustness Check (`IPVA` New Leases `2021–2024`, `N=15` / LOO `N=14`) | Migration std. `β` (`p_HC3`) | Tourism std. `β` (`p_HC3`) | Wald `β_mig = β_tour` `p` | `R²` |
| :--- | :---: | :---: | :---: | :---: |
| **Baseline (`2021` tourist stock share, `N=15`)** | `+1.986` (`0.111`) | `+1.343` (`0.030`) | **`0.690`** | `0.706` |
| **Predetermined `2018` tourist nights/1k (`tour_occ_nin2`)** | `+2.177` (`0.097`) | `+1.080` (`0.131`) | — | `0.664` |
| **Observed `EMCR 69763` net external FB (`2021–2023`)** | `+1.961` (`0.110`) | `+1.318` (`0.065`) | — | `0.678` |
| **Observed `EMCR 69763` net total FB (`2021–2023`)** | `+2.010` (`0.114`) | `+1.287` (`0.048`) | — | `0.707` |
| **LOO excl. Balearics (`ES53`, `N=14`)** | `+1.989` (`0.140`) | **`+0.851` (`0.630`)** | — | `0.603` |
| **LOO excl. Canary Islands (`ES70`, `N=14`)** | `+1.967` (`0.126`) | **`+1.520` (`0.420`)** | — | `0.729` |
| **LOO excl. Valencia (`ES52`, `N=14`)** | **`+0.826` (`0.273`)** | `+1.691` (`0.030`) | — | `0.705` |
| **LOO excl. Madrid (`ES30`, `N=14`)** | `+1.884` (`0.246`) | `+1.411` (`0.088`) | — | `0.706` |
| **LOO excl. Catalonia (`ES51`, `N=14`)** | **`+2.243` (`0.046`)** | `+1.316` (`0.037`) | — | `0.793` |

*Key timing & purchase-price note:* Note that `2021` tourist stock and `2021` Census vacancy are **not pre-treatment** for `2015–2024` or `2019–2024` outcomes; `2018` `tour_occ_nin2` provides a cleaner pre-treatment sensitivity. For `IPV` house purchase prices (`2019–2025`, `N = 17`), baseline `2021` tourism (`+3.16 pp, p = 0.080`) and inflows (`−0.72 pp, p = 0.764`) likewise fail the Wald equality test (`p = 0.267`). Neither outcome establishes a statistically distinguishable ranking between tourism and migration.

---

## 4. Matched `2021–2024` Modeled Purchasing-Power Scenarios (`H10`)

![Matched 2021-2024 Modeled Purchasing-Power Scenarios and Incremental Rent Penalty](figures/fig16_regional_wages_and_rent_adjusted_purchasing_power.png)

Aligning **all contract categories to the exact same `2021–2024` window** (`INE IPVA 59004` + `INE IPC 76137` + `INE EAES 28191`, `30%` stylized constant-basket rent weight; `summary_h10_matched_2021_2024_scenarios.csv`) removes the prior mismatch between `2021–2024` new leases and `2015–2024` total leases—and highlights that the **all-contract `IPVA` includes new leases**:

| Region (`P50`, `2021–2024`) | General CPI | Existing (`30%`) | All (`30%`) | **New (`30%`)** | **New − Existing (`30%` / `40%`)** | **Incremental Penalty `g_new30 − g_CPI`** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Spain (`ES`)** | `−1.84%` | `−0.01%` | `−0.43%` | **`−3.05%`** | **`−3.03 pp` / `−4.06 pp`** | `−1.21 pp` |
| **Balearic Islands (`ES53`)** | `+3.60%` | `+5.14%` | `+4.58%` | `+1.06%` | **`−4.08 pp` / `−5.43 pp`** | **`−2.54 pp`** |
| **Valencia (`ES52`)** | `−1.06%` | `+0.13%` | `−0.53%` | `−3.86%` | **`−3.99 pp` / `−5.30 pp`** | **`−2.80 pp`** |
| **Madrid (`ES30`)** | `+2.26%` | `+3.91%` | `+3.50%` | `+0.60%` | `−3.31 pp` / `−4.42 pp` | `−1.66 pp` |
| **Canary Islands (`ES70`)** | `−1.83%` | `−0.03%` | `−0.53%` | `−3.22%` | `−3.19 pp` / `−4.27 pp` | `−1.39 pp` |
| **Catalonia (`ES51`)** | `−1.39%` | `+0.30%` | `+0.04%` | `−2.21%` | `−2.51 pp` / `−3.36 pp` | `−0.82 pp` |
| **Andalusia (`ES61`)** | **`−4.80%`** | `−2.85%` | `−3.35%` | `−5.57%` | `−2.72 pp` / `−3.65 pp` | **`−0.77 pp`** |

*Separating earnings erosion from rent shock (`Figure 16B`):* **Andalusia** shows the steepest *total* modeled drop (`−5.57%`), but **`−4.80 pp` of that reflects general CPI real-wage erosion** and only `−0.77 pp` reflects incremental new-lease exposure. **Valencia (`−2.80 pp`) and Balearics (`−2.54 pp`)** show the largest incremental rental-specific penalties. At the bottom decile (`P10`, `EAES`, ex-agriculture/domestic), Spain's modeled `30%` change is `+4.14%` (existing) vs. **`+0.98%` (new, `−3.16 pp` wedge)**, turning negative in Andalusia (`−0.40%`, `−0.81 pp` penalty) while remaining positive in Balearics (`+12.14%`, `−2.82 pp` penalty) and Valencia (`+4.26%`, `−3.04 pp` penalty).

*Measurement & regulatory caveats:* These figures are **modeled exposure scenarios** asking what a worker earning the regional `EAES` `P50`/`P10` gross salary would experience under a fixed `30%`/`40%` rental basket—they **do not observe actual new-contract tenants' wages**, household size, or disposable income after housing costs. `IPVA` classifies units by contract timing rather than tracking a fixed tenant cohort. Finally, the compounded `2%/2%/3%` statutory renewal benchmark (`+7.16%` vs. `+7.49%` observed existing-contract `IPVA`) is illustrative only and cannot establish the incidence of renegotiation or regulatory leakage (`RDL 6/2022` depended on renewal timing and landlord type).

---

## 5. Spatial Panel FE, Matched `TWFE-IV`, & Historical Regime-Stability Audit (`H11`)

![Panel FE, Period-FE IV, and Matched TWFE-IV Estimates](figures/fig17_panel_fe_and_shift_share_iv_diagnostics.png)

Comparing `Period-FE 2SLS` (`SPEC4`, no CCAA FE) directly against **matched `TWFE-IV` (`SPEC5`, CCAA + period FE)**, reporting exact closed-form **CR1 Anderson-Rubin (`AR`) 95% confidence sets** and **Holm-Bonferroni adjusted p-values across the 8 pre-specified primary stacked outcomes** (`summary_panel_fe_and_iv_models.csv`):

| Stacked Outcome (per `+1 pp/yr` stock Δ) | `N, G` | **Period-FE 2SLS (`p` / `p_Holm`)** | `F_eff` | Period-FE `AR` 95% CI | **Matched `TWFE-IV` (`p` / `p_Holm`)** | `F_eff` | `TWFE-IV` `AR` 95% CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GVA ex-L / hr` (%/yr)** | `68, 17` | `−0.538` (`0.112` / `0.337`) | `39.2` | `[−1.235, +0.208]` | `−1.016` (`0.055` / `0.386`) | `35.4` | `[−2.164, +0.065]` |
| **`GVA Total / hr` (%/yr)** | `68, 17` | `−0.564` (`0.034` / `0.202`) | `39.2` | `[−1.143, −0.049]` | `−0.919` (`0.034` / `0.271`) | `35.4` | `[−1.873, −0.072]` |
| **`15–64` Emp. Rate (`LFS`, pp/yr)** | `68, 17` | **`−0.372`** (`<0.01` / **`0.006`**) | `39.2` | `[−0.537, −0.121]` | `−0.353` (`0.063` / `0.386`) | `35.4` | `[−0.733, +0.068]` |
| **`ES`-Citizen Emp. (`EPA 16+`, pp/yr)** | `68, 17` | **`−0.254`** (`<0.01` / **`0.024`**) | `39.2` | `[−0.398, −0.060]` | `−0.303` (`0.089` / `0.447`) | `35.4` | `[−0.653, +0.109]` |
| **Real `P50` Wage (`EAES`, %/yr)** | `51, 17` | `+1.442` (`0.061` / `0.244`) | `26.8` | `[+0.096, +3.495]` | `+1.470` (`0.306` / `1.000`) | **`6.2`** | **`[−3.446, +7.973]`** |
| **Real `P10` Wage (`EAES`, %/yr)** | `51, 17` | `+1.932` (`0.046` / `0.231`) | `26.8` | `[−0.195, +3.963]` | **`+0.059`** (`0.979` / `1.000`) | **`6.2`** | **`[−8.218, +9.736]`** |
| **`IPC 04.1` Rents (%/yr)** | `68, 17` | **`+0.250`** (`0.209` / `0.418`) | `39.2` | `[−0.170, +0.691]` | `+0.271` (`0.425` / `1.000`) | `35.4` | `[−0.477, +1.024]` |
| **`IPVA` Total Rents (%/yr)** | `45, 15` | `+0.343` (`0.213` / `0.418`) | `31.1` | `[−0.368, +0.867]` | **`−0.381`** (`0.637` / `1.000`) | **`7.9`** | **`[−6.124, +0.811]`** |

*Corrected factual note:* An earlier draft misprinted `RENT_IPC_041` stacked `2SLS`; the exported and replicated estimate is **`+0.250 (p = 0.209)`**. Also, **`IPVA` stacked regressions contain `45` observations across `15` clusters** (not `15` observations). Higher annual frequency does *not* uniformly raise precision: employment-rate SEs widen from `0.090` (stacked) to `0.171` (annual ex-COVID).

![Wave 1 vs Wave 2 IV Regime Stability and TWFE-IV Identification Audit](figures/fig18_iv_regime_stability_and_twfe_iv.png)

**Why the stacked negative productivity IV result cannot generalize to Wave 2 (`Figure 18`):**
- **Identifying covariance weights (`ω_t`, `Figure 18A`):** In `Period-FE IV`, **`2002–2007` accounts for `78.04%`** of the identifying denominator (`2007–2013`: `2.25%`; `2013–2019`: `1.26%`; `2019–2024`: `18.44%`). In `TWFE-IV`, **`2002–2007` accounts for `63.61%`**, `2013–2019` `22.25%`, `2007–2013` `13.44%`, and **`2019–2024` just `0.70%`**.
- **Leave-One-Regime-Out (`LORO`) sign flip (`Figure 18B`):** Excluding `2002–2007` flips productivity **positive** (`Total GVA/hr: −0.564 → +0.413, p = 0.192`; `Ex-L: −0.538 → +0.362, p = 0.184`). Running **`2019–2024` alone** retains a strong first stage (`F = 23.3`) yet yields **`+0.425 (p = 0.226)` / `+0.361 (p = 0.281)`**. In annual differences excluding COVID **and** Wave 1 (`2007–2024`, `N = 238`), **`Ex-L` productivity vanishes (`+0.028, p = 0.908`)**—whereas **`15–64` employment remains negative (`−0.810, p = 0.049`, `AR [−1.800, −0.000]`)**.
- **Harmonized `15–64` / `25–54` citizenship employment & Kitagawa decomposition (`lfst_r_lfe2emprtn`, `Figure 18C`):** Replacing the `16+` `INE EPA` comparison with Eurostat's harmonized `Y15-64` and `Y25-54` citizenship series eliminates the age-universe mismatch. Negative stacked slopes persist for **`Y15-64 NAT` (`Period-FE IV: −0.369, p = 0.002`; `TWFE-IV: −0.405, p = 0.061`)** and **`Y25-54 NAT` (`Period-FE IV: −0.470, p = 0.001`; `TWFE-IV: −0.529, p = 0.036`)**, while participation (`ACT_RATE_15_64_NAT`) is imprecise (`−0.150, p = 0.232`; `TWFE-IV: −0.074, p = 0.737`). Over `2019–2024`, Spain's observed `15–64` employment rate rose **`+2.80 pp` (`+2.73 pp` within `NAT`, `+0.19 pp` within `FOR`, `−0.11 pp` citizenship composition; `−0.01 pp` residual)**—underscoring that regional cross-sectional regressions and aggregate composition cannot by themselves establish incumbent crowding-out.
- **Shift-share inference & exclusion caveats:** Exact leave-one-region-out scaling removes mechanical own-region shock feedback, **but does not establish the exclusion restriction** against persistent regional characteristics (coastal specialization, metropolitan growth, housing elasticity, agricultural demand). Predicted `2002–2007` and `2019–2024` inflows correlate at **`r = 0.920`** (Jaeger, Ruist & Stuhler 2018), warning that delayed adjustments to Wave 1 may confound Wave 2 estimates. Furthermore, **`17` regional clusters do not capture cross-regional residual correlation induced by `7` shared origin shocks** (**Adão, Kolesár & Morales 2019**).

---

## 6. Dual-Sided Steelman & Remaining Regional Confounders

- **Strongest Housing-Tightness & Labor-Adjustment Argument:** Spain physically completed **`374.6k` dwellings (`2021–2024`) against `981.5k` net new households (`0.382` ratio; `0.232–0.286` in Murcia, Valencia, Canarias, Catalonia)**; permits remain far below `2006`; new-lease rents surged `+19.3%` to `+25.9%` over `2021–2024` (creating a **`−3.03 pp` to `−4.08 pp` modeled purchasing-power wedge vs. existing leases at `30%` weight**, and `−4.06 pp` to `−5.43 pp` at `40%`); and negative **harmonized `15–64` and `25–54` `NAT` employment slopes** survive both `TWFE-IV` (`−0.529, p = 0.036` for `25–54`) and post-2007 annual ex-Wave-1 `IV` (`−0.810, p = 0.049` total `15–64`). *Unproven:* The causal share of rent growth or employment rate shifts attributable to immigration versus subdued construction, Euribor tightening, or tourism demand.
- **Strongest Demographic-Complementarity & Confounder Argument:** Spain's native-born population contracted **`−482k` (`2021–2025`)**; high-inflow hubs are simultaneously booming metropolitan/tourism economies exposed to independent shocks (remote work, foreign second homes, NextGenerationEU). The **negative productivity IV coefficient collapses when Wave 1 (`2002–2007`, `78.0%` weight) is removed**, turning positive in `2019–2024` alone (`+0.425 / +0.361, F = 23.3`). All five coastal regions grew hourly productivity `+0.59%` to `+1.69%/yr` over `2022–2024` via within-sector gains. Neither the rental horse-race (`Wald p = 0.690`) nor `TWFE-IV` (`IPVA: −0.381, p = 0.637`) isolates an immigration-specific rent effect. *Unproven:* Immigration-induced productivity gains, incumbent employment benefits, or fiscal balances.

**Key Limitations & Remaining Confounders:**

| Limitation / Confounder | Impact on Revised Phase 3 Inference |
| :--- | :--- |
| **Stock-accounting gap & endogenous HHs** | `ISTAC/MIVAU` completions resolved the MIVAU `503` gap, yet demolitions, conversions, withdrawals, and rent-suppressed household formation prevent treating `ΔHH − Completions` as an exact deficit. |
| **Provisional (`p` / `P`) `2024–2026` tails** | `INE 60131`, `INE 79274`, `ISTAC 2025` (`P`), and `2024` Eurostat regional accounts (`d,p`) remain subject to revision. |
| **Electricity-meter vacancy limits** | `2021` Census metering cannot distinguish uninhabitable, legally encumbered, seasonal, or job-distant units from rentable stock. |
| **Actual new-tenant incomes unobserved** | `H10` models stylized `30%`/`40%` exposure on `EAES` workforce earnings; actual new-contract tenants differ in age, household size, and income. |
| **`2022–2024` Euribor & licensing shocks** | Higher mortgage rates shifted demand toward new leases, while `RDL 6/2022` renewal rules and municipal VUT freezes created asymmetric market responses. |
| **Sub-regional (municipal) granularity** | CCAA averages blur core urban pressure (Barcelona, Madrid, Málaga, Palma, Valencia) versus rural provinces inside the same region. |
| **Foral tax boundary (`ES21`, `ES22`)** | AEAT-based `INE IPVA` excludes Basque Country and Navarre (`N = 15` common-regime CCAA; `45` stacked obs). |
| **`JRS-2018` & `AKM-2019` IV limits** | `r = 0.920` cross-wave persistence, `78.0%` Wave 1 weight, and `7` shared origin shocks prevent causal exclusion or sharp Wave 2 inference. |
