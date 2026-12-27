# References, Literature Comparison & Official Source Registry

This appendix situates *Inmigración Bajo la Lupa* (`1960–2026`, hypotheses `H0–H11`) within the broader empirical literature on Spain's immigration–growth nexus. It reconciles headline discrepancies against flagship Spanish institutional reports, multilateral assessments, and peer-reviewed academic studies using overlapping official databases (`INE`, `Eurostat`, `EPA`, `CNTR`, `ECP`/`EMCR`, `MIVAU`, `AEAT`, `EAES`, `IPVA`, `EFF`), and documents every primary statistical dataset used across Phases 1–3.

> **Verification Transparency Note:** Institutional and academic entries below are explicitly tagged by primary-source access tier: **`[T1]`** denotes full primary PDF inspected directly; **`[T2]`** denotes official institutional page, press release, or indexed abstract/summary verified without full PDF retrieval. Exact dataset codes and structural-break caveats follow our project data-hygiene protocol.

---

## 1. Institutional & Academic Discrepancy Reconciliation Ledger

Across major studies of Spain's post-2019 migration wave, qualitative findings largely converge: immigration drove virtually all working-age population expansion, supplied roughly two-thirds to three-quarters of net job creation, supported aggregate GDP primarily via labor utilization rather than immediate productivity leaps, and encountered acute physical housing supply bottlenecks. Apparent contradictions in headline numbers almost always trace back to **measurable methodological choices**—base-year selection, origin definition (`country_of_birth` vs. `citizenship`), accounting windows, flow vs. stock measures, or spatial granularity.

| Topic / Hypothesis | External Headline | This Study (`Inmigración Bajo la Lupa`) | Root Cause of Divergence |
| :--- | :--- | :--- | :--- |
| **GDP per capita growth (`H1`)** | BdE *BE 2025/T2 Art. 10*: **`+2.9%/yr`** (`2022–2024`, i.e., `2021→2024`); BdE *IA 2025*: **`+2.7%/yr`** (`2022–2025`, i.e., `2021→2025`); BBVA Research: **`+1.8%/yr`** (`2022–2025`). | Clean **`2019–2025`**: **`+0.81%/yr`** log (`+4.96%` cum.). Matching windows (`CLV20`): `2021→2024` **`+2.98%/yr`**; `2021→2025` **`+2.63%/yr`**; `2022→2025` **`+1.75%`** log / **`+1.77%`** CAGR. | **Base-year reopening rebound.** BdE drops `2020` and `2021`, retaining the single `2021→2022` jump (`58.8%` of `2021→2024` cumulative GDP/cap gain; `50.0%` of `2021→2025`). `CLV15` vs. `CLV20` shifts rates by `<0.01 pp`. Use the presets in the [Interactive Lab](./explorers.html#exp1) to test all four windows live. |
| **GDP share vs. population share (`H1`)** | Funcas (Feb 2026): **`47%`** (`4.2 pp` of cum. `2022–2025` GDP growth); BdE *IA 2025*: **`~1.7 pp/yr`** (`2022–2025`). | **`49.4%`** total-population log accounting share of `2019–2025` GDP (`+0.79% / +1.59%`). | **Different formulas & windows.** Funcas divides immigration's *labor-input GDP contribution* by cumulative `2022–2025` GDP (`4.2 / 0.47 = 8.94%`, vs. our `2022→2025` `+8.87%`). Ours is a mechanical total-population log share over `2019–2025`—not a causal estimate. |
| **Foreign share of net job creation (`H3`)** | OECD `2025` / SEPE: **`45%`** (`2022–2024`, registry); BBVA & BdE *IA 2025*: **`~2/3`**; IMF (`2025–2026`): **`~75%`**. | `INE EPA 65137`: **`67.7%`** dual+foreign (`2019–2025` ann.); **`74.2%`** (`2019-Q3→2026-Q3`). Foreign citizenship alone: **`44.6%`** (`2019–2025` ann.). | **Fast-track naturalization + window.** Spain grants rapid citizenship to Ibero-American nationals; excluding `+565.5k` dual citizens creates a `23.1 pp` wedge between citizenship-only (`44.6%`) and dual+foreign (`67.7%`). |
| **Participation & temp contracts (`H3`)** | OECD `2025`: **`69.3% vs. 57.6%`** (`+11.7 pp`, `2025Q3`); temp share fell **`88%→43%`** (`2021→2023`, SEPE). | `EU-LFS 15–64`: unadj. **`+3.3 pp`** → 20-cell age×sex standardized **`−1.3 pp`** activity (`−4.9 pp` emp.); temp stock **`36.0%→18.0%`** (`2019–2025`; `33.6%` in `2021`). | **Age structure + flow vs. stock.** Unadjusted `16+` rates include Spain's large native `65+` retiree population; SEPE tracks newly signed *contract flows*, whereas `EU-LFS` measures salaried *stock* alongside `+303.3k` *fijos discontinuos* (`INE 65194`; Felgueroso, 2024). |
| **Education: arrivals vs. stock (`H4`)** | BdE *IA 2025* `Gráfico 1.28.a` (`<6 yr` arrivals, `2011→2023`): univ. **`28.4%→37.9%`** and primary **`17.6%→23.3%`**; BdE *BE 2024/T3* (`≤1 yr` arrivals, `2008→2022`): **`20%→43%`**. | `edat_lfs_9912` (`25–64` total foreign-born stock): **`24.3%` (`2007`) → `27.6%` (`2014`) → `29.7%` (`2019`) → `28.8%` (`2025`)**; native tertiary **`30.2%→47.0%`**. | **Inflow cohort vs. total stock + native upgrade.** Recent arrivals upgraded over the decade while polarizing at the bottom (secondary shrank `54.0%→38.7%`), yet total post-2019 foreign-born stock flattened as the native–foreign tertiary gap widened (`5.9→18.2 pp`). |
| **Productivity & capital services (`H5–H7`)** | Funcas / BBVA: negative composition drag (**`−19% to −20%`** foreign hourly prod. gap); BdE *IA 2025* Ch. 3.2: within-sector firm reallocation **~half** of `2013–2024` market TFP, Construction TFP **`−0.19→−0.17 pp/yr`**; Ivie/FBBVA: TFP **`+1.65%` (`2024`) → `+0.6%` (`2025`) → `+0.5%` (`2026 Q3`)**. | `H5` `NACE A10` reallocation: **`+0.07 pp/yr`** ex-`L` (`2019–2025`); Construction prod. **`−1.94%/yr`**; `H6` net wealth stock/hr **`−2.40%`** (`2019–2024`); `H7` FT wage gap **`−20.6%`** (`INE 82369`). | **Between-sector vs. within-sector & wealth vs. services.** `NACE A10` tracks cross-industry mix only, omitting *within-sector* firm and worker-origin composition; `H6` uses net *wealth* stocks rather than Ivie's user-cost-weighted productive *capital services* (which weight IT/IP more heavily). |
| **Housing deficit, vacancy, tenants & mobility (`H9–H10`)** | BdE *IA 2025*: **`750k`** 5-yr gap (`−3.9%` avg. HH); CaixaBank: **`>730k`** (`2021–2025`); `400k` of `3.8M` low-electricity vacant homes (`2021 Census`) in cities `>250k`; `AEAT IRPF`: **`−1.7%/yr`** real renewals vs. **`+1.4%/yr`** new leases (`6.2%→16.6%` premium); `EFF 2022–2024`: **`51.0%`** bottom-40% income, **`53.4%`** foreign-born, **`75%`** credit/liquidity-constrained; IMF `WP/2026/065`: **`+10%`** dest. price → **`−4.0%`** inflow (`63k` deterred movers); BdE `Recuadro 2.4`: **`−0.607%`** internal / **`−0.414%`** intl. inflow per `+1%` real rent. | 4-yr `2021–2024/25`: **`606,955`** (`3.19%` avg. HH, **`0.382x`**). Same committed CSV 5-yr `2021–2025/26`: **`754,237`** (`3.94%` avg. HH, **`0.383x`**). `H10` stylized `30%` `EAES P50` wedge: **`−3.03 pp`**. | **1-year window alignment + conservative tenant floor.** Extending from `2024/25` to `2025/26` closes the gap vs. BdE/CaixaBank exactly (`+147,282` in `2025`). `EFF` confirms actual recent tenants are poorer and more foreign-born than average `EAES P50` earners. Toggle 4-yr vs. 5-yr in [Explorer 3](./explorers.html#exp3). |
| **Shift-share IV & supply regimes (`H11`)** | BdE *IA 2025* `Gráfico 1.28.b` (`50` prov., `1999–2025`, birthplace): native emp. rate **null (`90% CI` spans `0`)**; Sanchis-Guarner (`2017/2023`, `Table 3`): rent elast. **`+0.834**`** (NUTS-2 FE) → **`+0.509` n.s.** (NUTS-3 FE); González & Ortega (`2013`): Wave 1 **`+37%`** construction / **`+52%`** prices. | `17` CCAA `TWFE-IV` `Y25–54`: `CIT` `−0.528` vs. **`COB` `−0.553` (`p = 0.044`)**. **`50` prov. (`NUTS-3`):** emp. `16+` `TWFE-IV` **`−0.192` (`p = 0.101`)**, `2019–24` **`−0.066` (`p = 0.724`)**; **`46`-prov. `IPVA` `+0.629**` (`Period-FE`, `F = 45.7`) → `+0.071` n.s. (`TWFE-IV`)**; `2021–24` new leases **`+1.997***` vs. `+0.856***` existing**. | **Spatial granularity & unit FE (not naturalization).** Direct `COB` rules out fast-track naturalization bias; `50`-province `NUTS-3` pushes emp. toward BdE's null and **replicates Sanchis-Guarner's province-FE rent collapse identically**. |

---

## 2. Institutional & Multilateral Reports

### Primary PDF Verified (`[T1]`)

- **Banco de España (2026).** *Informe Anual 2025* (Ch. 1.4.5, Ch. 2.4.1, Recuadros 2.2–2.4, Ch. 3.2; June 18, 2026). `DOI: 10.53479/43565`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/PublicacionesAnuales/InformesAnuales/25/InfAnual_2025.pdf
- **Carrasco, R. (2024).** *Inmigración y mercado de trabajo en España.* FEDEA *Apuntes* 2024-26. https://documentos.fedea.net/pubs/ap/2024/ap2024-26.pdf
- **Consejo Económico y Social de España — CES (2025).** *Informe 01/2025: La realidad migratoria en España: prioridades para las políticas públicas.* https://www.ces.es/documents/10180/5382476/INF_012025.pdf/37703705-5571-1007-c4bf-80c80d60c30e
- **Cuadrado, P., Gómez, A. L., & Sastre, T. (2024).** *Los flujos recientes de inmigración hacia la economía española.* Banco de España, *Boletín Económico* 2024/T3, Art. 6. `DOI: 10.53479/37372`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/InformesBoletinesRevistas/BoletinEconomico/24/T3/Fich/be2403-art06.pdf
- **Cuadrado, P., & Regil, A. (2025).** *La contribución de la población extranjera al crecimiento económico en España.* Banco de España, *Boletín Económico* 2025/T2, Art. 10. `DOI: 10.53479/40025`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/InformesBoletinesRevistas/BoletinEconomico/25/T2/Fich/be2502-art10.pdf
- **Felgueroso, F. (2024).** *¿Cuántos son los trabajadores fijos discontinuos? Una estimación a partir de la MCVL.* FEDEA *Estudios sobre la Economía Española* (EEE) 2024-10. https://documentos.fedea.net/pubs/eee/2024/eee2024-10.pdf
- **Khametshin, D., López Rodríguez, D., & Pérez García, L. (2024).** *El mercado del alquiler residencial en España: evolución reciente, determinantes y retos.* Banco de España, *Documentos Ocasionales* 2432. `DOI: 10.53479/37872`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/PublicacionesSeriadas/DocumentosOcasionales/24/Fich/do2432.pdf
- **OECD (2025).** *OECD Economic Surveys: Spain 2025* (November 2025). https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/11/oecd-economic-surveys-spain-2025_cd5c7d04/abc5c435-en.pdf

### Official Institutional Pages & Indexed Summaries (`[T2]`)

- **BBVA Research (2025–2026).** *Situación España* and thematic immigration & GDP-per-capita research notes. https://www.bbvaresearch.com/
- **CaixaBank Research (2025–2026).** *Informe Sectorial Inmobiliario* (cumulative housing deficit and price/rent drivers, `2021–2025/2026`). https://www.caixabankresearch.com/
- **Carrasco, R., & Torres, R. (eds., 2026).** *La inmigración en España: retos, impacto y políticas.* Funcas (February 2026). https://www.funcas.es/libro/la-inmigracion-en-espana-retos-impacto-y-politicas/
- **International Monetary Fund — IMF (2025–2026).** *Spain: Article IV Consultation* (`CR 25/121`; `CR 26/102–103`), https://www.elibrary.imf.org/view/journals/002/2026/102/article-A001-en.xml ; and **Nguyen, H., Arulrajhan, S., Pizzinelli, C., & Shibata, I. (2026).** *Housing Costs and Labor Mobility in Spain.* IMF Working Paper `WP/2026/065` (April 2026).
- **Ivie / Fundación BBVA (2024–2026).** *Observatorio de Productividad y Competitividad en España (OPCE) / Rastreador de Productividad* (`2026 Q1–Q3`) and *Capital Stocks* (`1995–2025`). https://www.ivie.es/

---

## 3. Seminal Academic & Econometric Literature

- **Adão, R., Kolesár, M., & Morales, E. (2019).** Shift-share designs: Theory and inference. *Quarterly Journal of Economics*, 134(4), 1949–2010. `DOI: 10.1093/qje/qjz025`.
- **Amuedo-Dorantes, C., & de la Rica, S. (2011).** `[T2]` Complements or substitutes? Task specialization by gender and nativity in Spain. *Labour Economics*, 18(5), 697–707 (IZA DP 4348).
- **Card, D. (2001).** Immigrant inflows, native outflows, and the local labor market impacts of higher immigration. *Journal of Labor Economics*, 19(1), 22–64. `DOI: 10.1086/209979`.
- **Carrasco, R., Jimeno, J. F., & Ortega, A. C. (2008).** `[T1]` The effect of immigration on the labor market performance of native-born workers: Some evidence for Spain. *Journal of Population Economics*, 21(3), 627–648 (FEDEA *DT 2004-17*: https://documentos.fedea.net/pubs/dt/2004/dt-2004-17.pdf ; `DOI: 10.1007/s00148-006-0112-9`).
- **Fernández-Huertas Moraga, J. (2025).** *(Cited in BdE IA 2025, p. 72 fn. 45).* Pull factors and bilateral migration redirection toward Spain. *IZA Discussion Paper* 18185.
- **Goldsmith-Pinkham, P., Sorkin, I., & Swift, H. (2020).** Bartik instruments: What, when, why, and how. *American Economic Review*, 110(8), 2586–2624. `DOI: 10.1257/aer.20181047`.
- **González, L., & Ortega, F. (2011).** `[T1]` How do very open economies adjust to large immigration flows? Evidence from Spanish regions. *Labour Economics*, 18(1), 57–70 (FEDEA *EE 06-2008*: https://documentos.fedea.net/pubs/ee/2008/06-2008.pdf ).
- **González, L., & Ortega, F. (2013).** `[T2]` Immigration and housing booms: Evidence from Spain. *Journal of Regional Science*, 53(1), 37–59 (CReAM CDP 19/09 / IZA DP 4333).
- **Jaeger, D. A., Ruist, J., & Stuhler, J. (2018).** Shift-share instruments and the impact of immigration. *NBER Working Paper* 24285. `DOI: 10.3386/w24285`.
- **Sanchis-Guarner, R. (2023).** `[T1]` Decomposing the impact of immigration on house prices. *Regional Science and Urban Economics*, 100, 103893 (LSE SERC DP 0223, 2017: http://eprints.lse.ac.uk/86571/1/sercdp0223.pdf ).

---

## 4. Official Statistical Databases & Dataset Registry

All quantitative results in this repository are reproduced strictly from official public series preserved with SHA-256 sidecar metadata (`data/raw/*_meta.json`), retaining statistical flags (`p`, `P`, `e`, `b`, `d`) and explicit origin definitions (`country_of_birth` vs. `citizenship`).

| Institution | Dataset / Table Code | Description & Key Role | Phase(s) |
| :--- | :--- | :--- | :---: |
| **Eurostat** | `nama_10_gdp` | Annual GDP, components, chain-linked volumes (`CLV20_MEUR`), population & hours (`1995–2025`) | Phase 1–2 |
| **Eurostat** | `nama_10_a10`, `nama_10_a10_e` | Gross value added, compensation, employment & hours by `NACE Rev. 2 A10` (`1995–2025`) | Phase 2 |
| **Eurostat** | `nama_10_nfa_st` | Net fixed asset stocks by asset type (dwellings, structures, machinery, ICT, IP) | Phase 2 |
| **Eurostat** | `demo_gind` | Demographic balance & indicators (`1960–2025`, Portugal 2022 `b` break sensitivity) | Phase 1 |
| **Eurostat** | `migr_pop3ctb` | Population stock by **country of birth** and **citizenship** (fast-track naturalization wedge) | Phase 1 |
| **Eurostat** | `lfsa_argan`, `lfsa_ergan` | Activity & employment rates by age, sex, and country of birth (20-cell standardization) | Phase 2 |
| **Eurostat** | `lfsa_etpgacob` | Temporary employee share by country of birth (`15–64`, salaried stock) | Phase 2 |
| **Eurostat** | `edat_lfs_9912`, `lfsa_eoqgac` | Educational attainment (`25–64`) and tertiary overqualification by country of birth | Phase 2 |
| **Eurostat** | `lfso_21educ03`, `lfso_21educ05` | `2021` EU-LFS Ad-Hoc Module: foreign credential recognition & post-migration skill change | Phase 2 (`P1`) |
| **Eurostat** | `prc_hicp_aind` | Harmonised Index of Consumer Prices (`HICP`, annual deflator for real compensation) | Phase 2 |
| **Eurostat** | `nama_10r_2gdp`, `nama_10r_3empers` | Regional GDP and employment by `NUTS-2` (`17 CCAA`) and `NACE A10` (`2000–2024`) | Phase 3 |
| **Eurostat** | `nama_10r_3gva`, `nama_10r_3empers` | `NUTS-3` (`59` units → `50` prov. + `2` cities) nominal GVA (`CP_MEUR`) & employment (`2000–2023`) | Phase 3 (`P1`) |
| **Eurostat** | `lfst_r_lfe2emprtn`, `lfst_r_lfp2actrtn` | Regional employment & activity rates by **citizenship** (`NAT`/`FOR`, `15–64` & `25–54`, `17 CCAA`) | Phase 3 |
| **Eurostat** | `lfst_r_lfe2emprc`, `lfst_r_lfp2actrc` | Regional employment & activity rates by **country of birth** (`NAT`/`FOR`, `15–64` & `25–54`, `17 CCAA`) | Phase 3 (`P1`) |
| **INE** | `56934`, `56936` | *Estadística Continua de Población (ECP)* / annual population stocks & age/birthplace breakdowns | Phase 1, 3 |
| **INE** | `ECP` / `EMCR` | *Estadística de Migraciones y Cambios de Residencia* (explicitly flagging the 2021 EM→EMCR break) | Phase 1, 3 |
| **INE** | `65137`, `65194` | *Encuesta de Población Activa (EPA)*: employment by nationality/dual status, `CNO-11`, and *fijos discontinuos* | Phase 2 |
| **INE** | `69074` | Spanish net capital stock cross-check vs. Eurostat `nama_10_nfa_st` | Phase 2 |
| **INE** | `82369`, `EAES` | *Encuesta Anual de Estructura Salarial*: full-time/part-time wages, deciles (`P10`, `P25`, `P50`, `MEAN`) by origin & `CCAA` | Phase 2–3 |
| **INE** | `50902`, `50913` | Regional & national Consumer Price Index (`IPC`, incl. rental sub-index `041`) | Phase 3 |
| **INE** | `59057`, `IPVA` | *Índice de Precios de la Vivienda en Alquiler* (`59056`/`59004` CCAA; `59058`/`59005` `46` prov., `2011–2024`) | Phase 3 (`P1`) |
| **INE** | `56949`, `65349` | Provincial ECP origin enclaves (`2002–2026`, `52` units) & EPA `16+` rates (`2002–2026Q3`) | Phase 3 (`P1`) |
| **INE** | `6155` | Housing transactions (*Transmisiones de derechos de la propiedad*: new vs. second-hand) | Phase 3 |
| **INE** | *Censo de Población y Viviendas 2021* | Stock characteristics, arrival cohorts, and low-electricity vacant homes | Phase 3 |
| **ISTAC / MIVAU** | *Viviendas terminadas por régimen* | Physical housing completions (free-market & protected) and starts by `CCAA` (`2019–2025`, flag `P`) | Phase 3 |
| **BdE / AEAT** | `EFF` (`2002–2024`), `IRPF` | External benchmark citations from BdE *IA 2025* (`Recuadros 2.2–2.3`) for recent tenants and real lease renewals | Ref. |
