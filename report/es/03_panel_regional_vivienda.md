# Fase 3: Variación Regional (`CCAA`), Oferta Física de Vivienda, Escenarios Comparables de Alquiler y Auditoría de Identificación de Panel (2000–2026)

*Parte 3 de **Inmigración Bajo la Lupa** — Descendemos por debajo de los agregados nacionales en las 17 comunidades autónomas (`NUTS-2`), contrastamos la igualdad de pendientes entre tipologías definidas por el análisis, separamos el impacto del confinamiento de 2020 en la reasignación costera, incorporamos las viviendas terminadas oficiales (`ISTAC/MIVAU`), auditamos los cruces de alquileres y los escenarios comparables `2021–2024`, y sometemos la variable instrumental *shift-share* a pesos por régimen, estimaciones sin un régimen, `MC2E-EF dobles`, intervalos robustos de Anderson-Rubin y corrección de Holm-Bonferroni.*

> **Alcance y conclusión central:** La contribución empírica más sólida de la Fase 3 es la **amplia brecha modelizada de poder adquisitivo entre contratos de alquiler nuevos y existentes en el mismo periodo `2021–2024` (`−3,03 pp` en España con peso del `30%`; `−4,06 pp` con el `40%`)**, junto con un **fuerte desfase de viviendas terminadas frente a la creación neta de hogares (`374.573` terminadas frente a `981.528` hogares netos, ratio `0,382` en `2021–2024/25`)**. En cambio, dos conclusiones destacadas del borrador anterior **no resisten pruebas básicas de robustez**: (1) el aparente giro positivo de la reasignación sectorial costera en `2019–2024` está **dominado por el desplome de horas en hostelería y comercio en `2020`** (pasando a negativo en las cinco regiones costeras en `2020–2024` y `2022–2024`), y (2) el coeficiente negativo de productividad en MC2E está **impulsado en un `78,0%` por la Ola 1 (`2002–2007`)** y **cambia a signo positivo al excluirla**. Ni las regresiones de alquiler ni el diseño MC2E permiten atribuir causalmente a la inmigración la evolución regional de la productividad, el empleo o los alquileres.

---

## Resumen Ejecutivo

A partir de tablas armonizadas del **INE (`ECP`, `EM`/`EMCR`, `EPA`, `CRE`, `EAES`, `IPVA`, `IPC`, `IPV`, `ECV`, `Censo 2021`)**, **ISTAC / MIVAU (`E25004A_000001`, viviendas iniciadas y terminadas)**, **Eurostat (`NUTS-2` SEC 2010, turismo y tasas LFS armonizadas `Y15-64`/`Y25-54` por nacionalidad)** y **Banco de España (`si_1_5`)**, la revisión establece cuatro resultados en las **`17` CCAA (`ES11`–`ES62`, `ES70`; Ceuta `ES63` y Melilla `ES64` se conservan en tablas descriptivas)**:

1. **Geografía a dos velocidades, pendientes indistinguibles y espejismo de `2020` en la costa (`H8`):**
   - El peso de nacidos en el extranjero (`ene. 2025`, `INE 79274`) oscila entre el **`6,0%` (Extremadura) y el `28,7%` (Illes Balears)**, con brechas respecto a nacionalidad extranjera de **`8,3 pp` en Madrid y Canarias** y **`5,8 pp` en Galicia**.
   - El crecimiento de la productividad/hora sin inmobiliarias (`2019–2024`) **no invierte el signo entre MCO agrupado (`β = +0,052`, `p = 0,40`) y EF por tipología (`β = +0,139`, `p = 0,094`, `HC3 p = 0,113`)** —no existe paradoja de Simpson—. Los **tests `F` no rechazan igualdad de pendientes** entre tipologías (`F = 0,232, p = 0,797` productividad sin L; `F = 0,277, p = 0,763` `PIB/hab.`; `F = 2,882, p = 0,099` nivel `2024`). Usar **población media anual** atenúa ligeramente la pendiente del `PIB/hab.` (`−0,0989, p = 0,056` → `−0,0959, p = 0,066`; ene. siguiente: `−0,0928, p = 0,080`).
   - **La descomposición anual desmiente el giro estructural costero:** Las cinco regiones costeras e insulares registran medias positivas en `2019–2024` (`+0,05` a `+0,32 pp/año`), **pero la transición `2019→2020` por sí sola aportó entre `+1,30` y `+2,78 pp`** al hundirse las horas en `NACE G–I` (`−33,2%` en Balears, `−28,1%` en Canarias). Sin `2020`, la reasignación es **negativa en las cinco regiones tanto en `2020–2024` (`−0,16` a `−0,30 pp/año`) como en `2022–2024` (`−0,01` a `−0,14 pp/año`)**, aunque la productividad total sí creció entre `+0,59%` y `+1,69%/año` en `2022–2024` gracias a mejoras intrasectoriales.
2. **Déficit físico de viviendas terminadas, correlación débil de vacías y cruce frágil de alquileres (`H9`):**
   - La serie oficial **ISTAC/MIVAU (`E25004A_000001`, que cuadra con `0,0` viviendas de diferencia frente a las iniciadas nacionales de `BdE SI_1_5.17` en `2020–2025`)** registra **`374.573` viviendas terminadas (`2021–2024`) frente a `981.528` nuevos hogares netos (`ene. 2021–ene. 2025`, `p`)**: un ratio nacional de **`0,382`** (`0,397` en `2022–2025/26`: `373.495` frente a `939.615`). Los ratios más bajos (`2021–2024/25`) corresponden a **Murcia (`0,232`), C. Valenciana (`0,242`), Canarias (`0,258`) y Cataluña (`0,286`)**. Como indicador secundario, las *compraventas* de obra nueva (`INE 6155`) dan `0,483` (`2022–2025/26`: `0,548`; Extremadura `0,430` es la cuarta más baja, por delante de Madrid `0,444` y Balears `0,451`). Los visados (`BdE si_1_5`) cayeron a **`85.535` en el bache COVID de `2020`** y solo repuntaron a **`106,3k` (`2019`), `127,7k` (`2024`) y `139,0k` (`2025`)**, frente a **`865,6k` en `2006`**.
   - Las **`3.828.307` viviendas vacías según consumo eléctrico (`14,38%` de `26,62 M`, `Censo 2021 tpx=59531`)** presentan correlaciones negativas pero imprecisas con la **creación real de hogares `2021–2025` (`r = −0,284, p = 0,270`)** y el flujo extranjero `2021–2025` (`r = −0,311, p = 0,224`), y correlación **prácticamente nula con la subida de nuevos alquileres (`r = +0,016, p = 0,954`)**.
   - En las `15` CCAA de régimen común (`IPVA 59004`, sin País Vasco `ES21` ni Navarra `ES22`), los **nuevos contratos subieron un `+19,30%` en `2021–2024` frente al `+7,49%` de los vigentes**. Las regresiones conjuntas HC3 dependen de regiones concretas (excluir Balears eleva `p` turístico de `0,030` a `0,630`; excluir Canarias, a `0,420`; excluir C. Valenciana reduce `β` migratoria de `+1,99` a `+0,83`), y el **test de Wald no distingue estadísticamente ambos coeficientes estandarizados (`p = 0,690` en nuevos alquileres; `p = 0,267` en `IPV`)**.
3. **Escenarios modelizados comparables `2021–2024` y penalización adicional del alquiler (`H10`):**
   - Alineando todos los regímenes contractuales en el **mismo periodo `2021–2024`** (`IPVA 59004`, peso estilizado del `30%` sobre el salario mediano `P50` de `EAES`), la variación real modelizada en España es **`−0,01%` (existentes), `−0,43%` (todos) y `−3,05%` (nuevos)** frente al **`−1,84%` del IPC general**: una brecha de **`−3,03 pp` nuevos menos existentes (`−4,06 pp` con el `40%`)**.
   - Separar la **penalización adicional (`g_inquilino − g_IPC`)** evita confundir caída salarial con choque de alquiler: el **`−5,57%` de Andalucía combina un `−4,80%` por IPC general con solo `−0,77 pp` de alquiler adicional**, mientras **C. Valenciana (`−2,80 pp`), Balears (`−2,54 pp`) y Madrid (`−1,66 pp`)** soportan el mayor recargo específico de nuevos contratos. Son **escenarios modelizados sobre salarios de la población ocupada, no ingresos observados de nuevos inquilinos**.
4. **Dominio de la Ola 1 (`78,0%`), `MC2E-EF dobles`, intervalos Anderson-Rubin y Holm-Bonferroni (`H11`):**
   - La MC2E *shift-share* con solo efectos fijos de periodo (`F_ef = 39,2`) extrae el **`78,04%` de su covarianza identificadora (`ω_t`) de `2002–2007`** (frente al `18,44%` de `2019–2024`, `2,25%` de `2007–2013` y `1,26%` de `2013–2019`). **Excluir `2002–2007` invierte a positivo ambos coeficientes de productividad (`Total: −0,564 → +0,413, p = 0,192`; `sin L: −0,538 → +0,362, p = 0,184`; solo `2019–2024`: `+0,425 / +0,361, F = 23,3`)**, y la serie anual sin COVID ni Ola 1 anula el efecto sin L (`+0,028, p = 0,908`).
   - Al añadir efectos fijos regionales (**`MC2E-EF dobles`**), la productividad negativa apilada se amplía (`Total: −0,919, p = 0,034; sin L: −1,016, p = 0,055; F = 35,4`), pero **`P10` se desploma (`+1,932 → +0,059, p = 0,979; F débil = 6,2, IC AR [−8,22, +9,74]`)** e **`IPVA` invierte signo (`+0,343 → −0,381, p = 0,637; F = 7,9, IC AR [−6,12, +0,81]`)**.
   - Con **corrección de Holm-Bonferroni sobre los 8 resultados principales apilados**, solo **empleo `15–64` (`p_Holm = 0,0064`) y empleo ciudadano español `EPA` (`p_Holm = 0,0242`)** siguen por debajo de `0,05` (`VAB total/h` pasa a `0,2015`; en `MC2E-EF dobles` ninguno queda bajo `0,05`). Los modelos armonizados de Eurostat **`Y15-64` y `Y25-54` `NAT` (`lfst_r_lfe2emprtn`)** confirman pendientes negativas (`Y25-54 NAT MC2E-EF: −0,529, p = 0,036`), junto con la serie anual pos-2007 de empleo total (`−0,810, p = 0,049`).

---

## 1. Geografía regional a dos velocidades y brecha de nacionalización (`H8`)

![Tipología migratoria regional y brecha de nacionalización](figures/fig13_regional_migration_typology_and_naturalization.png)

A efectos descriptivos, las `17` CCAA se agrupan en tres **tipologías definidas por el análisis** (`Figura 13A`; cuentas Eurostat `2024` y `ECP 2025` incluyen marcas provisionales/de definición `d,p`, contrastadas con `INE CRE 45600/45599` para `2025`: `−0,02%` en productividad y `+1,58%` en PIB/hab. para España):
- **Polos Metropolitanos e Industriales** (`ES30` Madrid, `ES51` Cataluña, `ES21` País Vasco, `ES22` Navarra, `ES24` Aragón): Mayor VAB real/hora en `2024` (`34,7–41,3 € CLV20/h`), pero heterogéneos internamente.
- **Costas e Islas Turísticas y Agro** (`ES53` Balears, `ES70` Canarias, `ES52` C. Valenciana, `ES62` Murcia, `ES61` Andalucía): Intensidad turística extrema (**`60,0k` [`59.951`] pernoctaciones/1.000 hab. en Balears [`73,85 M` totales]; `44,4k` [`44.439`] en Canarias [`99,49 M` totales]**, frente a `10,4k` en España).
- **Interior y Noroeste Envejecidos** (`ES11` Galicia, `ES12` Asturias, `ES13` Cantabria, `ES23` La Rioja, `ES41` Castilla y León, `ES42` Castilla-La Mancha, `ES43` Extremadura): Menor peso de nacidos fuera (`6,0%–18,8%`) y mayor envejecimiento.

La **Figura 13B** muestra cómo la nacionalidad oculta parte del peso nacido fuera (`ene. 2025`, `INE 79274`): **Madrid (`8,27 pp`: `24,9%` frente a `16,6%`)** y **Canarias (`8,28 pp`: `23,5%` frente a `15,2%`)** registran las mayores brechas, mientras en **Galicia (`5,80 pp`: `12,2%` frente a `6,4%`)** casi la mitad consta con pasaporte español (sin que esta matriz identifique la vía de adquisición: residencia, opción o ascendencia).

---

## 2. Test de igualdad de pendientes, denominador y espejismo de `2020` en la costa (`H8`)

![Test de igualdad de pendientes y descomposición de 2020 en la costa](figures/fig14_regional_simpson_paradox_and_shift_share.png)

Contraste formal entre pendientes agrupadas, EF por tipología (con errores `HC3`) y test `F` de igualdad de pendientes (`summary_regional_simpson_audit.csv`, `N = 17 CCAA`):

| Contraste (`N = 17 CCAA`) | MCO agrupado (`p`) | EF tipología (`p_MCO` / `p_HC3`) | `F` igualdad pend. (`p`) | Metróp. (`n=5`) | Costas (`n=5`) | Interior (`n=7`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Nivel `2024`: `% nac. fuera` → `VAB/h` (€)** | `+0,211` (`0,16`) | `+0,280` (`0,058` / `0,225`) | `2,882` (`0,099`) | `−0,179` (`0,58`) | `+0,425` (`0,12`) | `+0,499` (`0,03`) |
| **`2019–24` Δ: Flujo → `VAB sin L/h`** | `+0,052` (`0,40`) | `+0,139` (`0,094` / **`0,113`**) | **`0,232`** (`0,797`) | `+0,065` (`0,66`) | `+0,146` (`0,11`) | `+0,214` (`0,34`) |
| **`2019–24` Δ: Flujo → `PIB/hab.` (ene. 1)** | `−0,099` (`0,056`) | `−0,074` (`0,287` / `0,333`) | **`0,277`** (`0,763`) | `−0,004` (`0,97`) | `−0,129` (`0,07`) | `−0,063` (`0,73`) |
| **`2019–24` Δ: `PIB/hab.` (pob. media)** | **`−0,096`** (`0,066`) | `−0,082` (`0,250` / `0,311`) | `0,366` (`0,702`) | — | — | — |
| **`2019–24` Δ: `PIB/hab.` (ene. 1 sig.)** | `−0,093` (`0,080`) | `−0,090` (`0,223` / `0,298`) | `0,460` (`0,643`) | — | — | — |

*Interpretación:* No hay cambio de signo (no es paradoja de Simpson), **y apenas existe evidencia estadística de pendientes distintas entre grupos** (con baja potencia para `N = 17`). Además, el flujo nacido fuera entra directamente en el denominador del `PIB/hab.`, generando una asociación mecánica posible durante fases de ajuste.

**Por qué el giro costero `2019–2024` es un artefacto del confinamiento (`Figura 14B`, `summary_regional_shift_share_annual.csv`):**

| Región (`EX_REAL_ESTATE_L`, pp/año) | `2000–2007` | `2016–2024` | `2019–2024` (Titular) | **`2019→2020` solo** | **`2020–2024` (sin 2020)** | **`2022–2024` (posreapertura)** | `2022–2024` VAB/h total | `2020` Δ horas `G–I` (`Δ cuota`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Illes Balears (`ES53`)** | `−0,202` | `+0,168` | `+0,320` | **`+2,468`** | **`−0,217`** | **`−0,142`** | `+1,687%/año` | `−33,2%` (`−7,32 pp`) |
| **Canarias (`ES70`)** | `−0,453` | `+0,164` | `+0,317` | **`+2,783`** | **`−0,299`** | **`−0,108`** | `+1,551%/año` | `−28,1%` (`−6,02 pp`) |
| **Murcia (`ES62`)** | `−0,630` | `+0,074` | `+0,129` | **`+1,297`** | **`−0,162`** | **`−0,102`** | `+0,931%/año` | `−16,4%` (`−2,41 pp`) |
| **C. Valenciana (`ES52`)** | `−0,391` | `−0,008` | `+0,047` | **`+1,447`** | **`−0,303`** | **`−0,117`** | `+0,595%/año` | `−18,1%` (`−2,76 pp`) |
| **Andalucía (`ES61`)** | `−0,291` | `+0,024` | `+0,148` | **`+1,783`** | **`−0,261`** | **`−0,009`** | `+0,594%/año` | `−19,6%` (`−3,38 pp`) |
| **España (`ES`)** | `−0,283` | `+0,087` | `+0,127` | **`+1,418`** | **`−0,196`** | `+0,026` | `+0,695%/año` | `−20,0%` (`−3,22 pp`) |

*Conclusión revisada:* Todas las regiones costeras muestran medias positivas en `2019–2024`, **pero ese resultado responde al hundimiento excepcional de horas en servicios intensivos en `2020`**. Al excluir ese año, la reasignación es **negativa en las cinco regiones tanto en `2020–2024` como en `2022–2024`**. Pese a ello, la productividad por hora *creció* en las cinco regiones durante `2022–2024` (`+0,59%` a `+1,69%/año`) vía recuperación **intrasectorial**.

---

## 3. Viviendas terminadas, geografía de vacías y fragilidad del cruce de alquileres (`H9`)

![Vivienda terminada, geografía de vacías y cruce de alquileres](figures/fig15_housing_bottleneck_vacancies_and_tourist_stock.png)

1. **Viviendas terminadas frente a nuevos hogares (`Figura 15A`, `ISTAC/MIVAU E25004A_000001`):** Al sustituir las compraventas por las viviendas físicas terminadas oficiales (espejo de MIVAU, con **`0,0` viviendas de diferencia** frente a `BdE SI_1_5.17` en iniciadas `2020–2025`), España terminó **`374.573` viviendas (`2021–2024`) frente a `981.528` nuevos hogares netos (`ene. 2021–ene. 2025`, `p`): brecha bruta de `606.955` y ratio `0,382`** (`2022–2025/26`: `373.495 / 939.615 = 0,397`; `2025` provisional `P`). **Extender un año en nuestro mismo archivo (`summary_housing_supply_vs_demographics.csv`) cuadra con las cifras oficiales de 5 años:** en **`2021–2025/26`**, España terminó **`468.223` viviendas** frente a **`1.222.460` hogares netos** (**brecha bruta `754.237`, `3,94%` de hogares medios, ratio `0,383`**) —en línea con el **Banco de España (*Informe Anual 2025*: `750k`, `−3,9%`, `52,5%` en 6 provincias)** y **CaixaBank Research (`>730k`)** (mientras el dato de **`600k` de *OECD 2025*** citaba la edición anterior `IA 2024`). Esto contrasta con la **oferta elástica de la Ola 1**: en `1998–2008`, la inmigración impulsó el **`+37%` de la obra nueva** junto a `+52%` en precios (**González y Ortega 2013**), sumando **`+4,34 M` de viviendas netas** en `2001–2012` (**Sanchis-Guarner 2017**). Ratios mínimos (`2021–2024/25`) en **Murcia (`0,232`), C. Valenciana (`0,242`), Canarias (`0,258`), Cataluña (`0,286`) y Galicia (`0,299`)**, frente a **Asturias (`0,695`) y Navarra (`0,693`)**. Las compraventas de obra nueva (`INE 6155`, indicador secundario) dan `0,483` (`2022–2025/26`: `0,548`), con Extremadura (`0,430`) cuarta más baja. Los visados nacionales (`BdE si_1_5`) bajaron a **`85.535` en `2020` (COVID)** y alcanzaron **`106,3k` (`2019`), `127,7k` (`2024`) y `139,0k` (`2025`)** frente a **`865,6k` en `2006`**. *Límite contable:* `ΔH_disponible = Terminadas − Demoliciones + Conversiones + Activadas − Retiradas`, y además la formación de hogares es **endógena** al precio de la vivienda.
2. **Vacías según consumo eléctrico y vivienda turística (`Figura 15B`, `Censo 2021 tpx=59531`):** Los **`3.828.307` inmuebles vacíos (`14,38%` de `26,62 M`)** correlacionan débilmente con la **creación real de hogares `2021–2025` (`r = −0,284, p = 0,270`; Spearman `ρ = −0,326, p = 0,202`)**, el flujo nacido fuera `2021–2025` (`r = −0,311, p = 0,224`) y `2019–2025` (`r = −0,394, p = 0,118`), y muestran **correlación casi nula con nuevos alquileres (`r = +0,016, p = 0,954`)**. Confirmando este desajuste espacial, **BdE *IA 2025* (`Cuadro 2.7`, nota 36)** señala que **solo `400.000`** de los `3,8 M` de vacías están en ciudades `>250k` hab. (**OECD 2025, p. 39**: el `33%` está en municipios `<1.000`), y **`≥60%` del alza de `+1,2 M` de usos residenciales en `2021–2025`** ya procedía de parque no principal/segunda residencia. Por separado, BdE (`Cuadro 2.9`, `Gráfico 2.12`) cifra las viviendas turísticas en **`355k` de media en `2025`** (`1,5%` del parque total, pero **`10,8%` del mercado del alquiler**, alcanzando **`44,9%` en Sevilla y `44,6%` en Málaga** en secciones céntricas). El consumo eléctrico no acredita habitabilidad, disponibilidad jurídica ni cercanía al empleo.
3. **Por qué no se puede jerarquizar turismo frente a inmigración (`Figura 15C`, `summary_rent_horserace_robustness.csv`):**

| Prueba de robustez (`IPVA` nuevos `2021–2024`, `N=15` / LOO `N=14`) | `β` est. migración (`p_HC3`) | `β` est. turismo (`p_HC3`) | Wald `β_mig = β_tur` `p` | `R²` |
| :--- | :---: | :---: | :---: | :---: |
| **Base (cuota turística `2021`, `N=15`)** | `+1,986` (`0,111`) | `+1,343` (`0,030`) | **`0,690`** | `0,706` |
| **Pernoctaciones predeterminadas `2018` (`tour_occ_nin2`)** | `+2,177` (`0,097`) | `+1,080` (`0,131`) | — | `0,664` |
| **Saldo exterior neto `EMCR 69763` (`2021–2023`)** | `+1,961` (`0,110`) | `+1,318` (`0,065`) | — | `0,678` |
| **Saldo total neto `EMCR 69763` (`2021–2023`)** | `+2,010` (`0,114`) | `+1,287` (`0,048`) | — | `0,707` |
| **Sin Illes Balears (`ES53`, `N=14`)** | `+1,989` (`0,140`) | **`+0,851` (`0,630`)** | — | `0,603` |
| **Sin Canarias (`ES70`, `N=14`)** | `+1,967` (`0,126`) | **`+1,520` (`0,420`)** | — | `0,729` |
| **Sin C. Valenciana (`ES52`, `N=14`)** | **`+0,826` (`0,273`)** | `+1,691` (`0,030`) | — | `0,705` |
| **Sin Madrid (`ES30`, `N=14`)** | `+1,884` (`0,246`) | `+1,411` (`0,088`) | — | `0,706` |
| **Sin Cataluña (`ES51`, `N=14`)** | **`+2,243` (`0,046`)** | `+1,316` (`0,037`) | — | `0,793` |

Ni en nuevos alquileres (`Wald p = 0,690`) ni en compraventa `IPV 2019–2025` (`Wald p = 0,267`) existe diferencia estadísticamente distinguible entre ambos coeficientes estandarizados.

---

## 4. Escenarios modelizados comparables `2021–2024` (`H10`)

![Escenarios modelizados comparables 2021-2024 y penalización de alquiler](figures/fig16_regional_wages_and_rent_adjusted_purchasing_power.png)

Alineando **todos los contratos en el mismo periodo `2021–2024`** (`IPVA 59004`, `IPC 76137` y `EAES 28191`, peso estilizado del `30%`; `summary_h10_matched_2021_2024_scenarios.csv`):

| Región (`P50`, `2021–2024`) | IPC general | Existentes (`30%`) | Todos (`30%`) | **Nuevos (`30%`)** | **Nuevos − Exist. (`30%` / `40%`)** | **Penalización `g_nuevos30 − g_IPC`** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **España (`ES`)** | `−1,84%` | `−0,01%` | `−0,43%` | **`−3,05%`** | **`−3,03 pp` / `−4,06 pp`** | `−1,21 pp` |
| **Illes Balears (`ES53`)** | `+3,60%` | `+5,14%` | `+4,58%` | `+1,06%` | **`−4,08 pp` / `−5,43 pp`** | **`−2,54 pp`** |
| **C. Valenciana (`ES52`)** | `−1,06%` | `+0,13%` | `−0,53%` | `−3,86%` | **`−3,99 pp` / `−5,30 pp`** | **`−2,80 pp`** |
| **Madrid (`ES30`)** | `+2,26%` | `+3,91%` | `+3,50%` | `+0,60%` | `−3,31 pp` / `−4,42 pp` | `−1,66 pp` |
| **Canarias (`ES70`)** | `−1,83%` | `−0,03%` | `−0,53%` | `−3,22%` | `−3,19 pp` / `−4,27 pp` | `−1,39 pp` |
| **Cataluña (`ES51`)** | `−1,39%` | `+0,30%` | `+0,04%` | `−2,21%` | `−2,51 pp` / `−3,36 pp` | `−0,82 pp` |
| **Andalucía (`ES61`)** | **`−4,80%`** | `−2,85%` | `−3,35%` | `−5,57%` | `−2,72 pp` / `−3,65 pp` | **`−0,77 pp`** |

*Separación del efecto salarial y el de alquiler (`Figura 16B`):* **Andalucía** presenta el mayor deterioro *total* modelizado (`−5,57%`), pero **`−4,80 pp` obedecen a inflación general frente al salario** y solo `−0,77 pp` al alquiler adicional. En cambio, **C. Valenciana (`−2,80 pp`) y Balears (`−2,54 pp`)** registran las mayores penalizaciones específicas por nuevos contratos. En el decil inferior (`P10`, `EAES`), España pasa de `+4,14%` (existentes) a **`+0,98%` (nuevos, `−3,16 pp`)**, cayendo a **`−0,40%` en Andalucía**. Estos cálculos son **escenarios modelizados sobre salarios brutos de toda la población asalariada —no ingresos observados de nuevos inquilinos—**, y el `IPVA` no sigue una cohorte fija de hogares. Además, el tope ilustrativo `2%/2%/3%` (`+7,16%` frente al `+7,49%` observado) no permite medir el grado de renegociación o cumplimiento del `RDL 6/2022`.

*Contexto externo de nuevos inquilinos, datos fiscales y movilidad laboral (`BdE IA 2025` y `FMI 2026`):* Tres referencias microeconómicas refuerzan la lectura de `H10` y conectan la vivienda con la productividad regional (`H8`):
- **Quién firma realmente nuevos alquileres (`BdE IA 2025 Recuadro 2.3`, `EFF 2022–2024`):** Los hogares que iniciaron contrato en los últimos 3 años son **`51,0%` del `40%` con menor renta** (`25,1%` P0–20, `25,9%` P20–40) y **`53,4%` nacidos fuera** (desde `42,5%` en `2002–2008`), y el `75%` de los inquilinos declara barreras de liquidez o crédito para comprar —sugiriendo que nuestro escenario `EAES P50` (`30%`) es un **suelo conservador**.
- **Divergencia en datos fiscales (`BdE IA 2025 Recuadro 2.2`, `AEAT IRPF 2019–2024`):** Las renovaciones vigentes *cayeron* un **`−1,7%/año` real** frente al **`+1,4%/año` real** de nuevos contratos (`+4,6%` en `2024`; **`València +4,5%/año`**, prima `>20%`), elevando la **prima de entrada ajustada del `6,2% → 16,6%` (`2020–2024`)**.
- **La vivienda como freno a la movilidad:** Modelos de gravedad estiman que un **`+10%` en precios de destino frena las entradas internas un `−4,0%`** (**FMI *WP/2026/065***: **`~63.000` personas menos** hacia provincias más productivas en `2017–2023`), mientras un **`+1%` en alquiler real relativo reduce entradas internas un `−0,607%` e internacionales un `−0,414%`** (**BdE *IA 2025 Recuadro 2.4***).

---

## 5. Panel con EF dobles, `MC2E-EF dobles` y auditoría de estabilidad por regímenes (`H11`)

![Panel regional, MC2E y MC2E-EF dobles](figures/fig17_panel_fe_and_shift_share_iv_diagnostics.png)

Comparación directa entre `MC2E` con solo EF de periodo (`SPEC4`) y **`MC2E-EF dobles` (`SPEC5`, CCAA + periodo)**, con **conjuntos de confianza exactos de Anderson-Rubin (`AR`, `95%`)** y **p-valores ajustados de Holm-Bonferroni** sobre los 8 resultados principales (`summary_panel_fe_and_iv_models.csv`):

| Resultado apilado (por `+1 pp/año` stock Δ) | `N, G` | **MC2E solo EF t (`p` / `p_Holm`)** | `F_ef` | IC `AR` 95% (EF t) | **`MC2E-EF dobles` (`p` / `p_Holm`)** | `F_ef` | IC `AR` 95% (EF dobles) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`VAB sin L / h` (%/año)** | `68, 17` | `−0,538` (`0,112` / `0,337`) | `39,2` | `[−1,235, +0,208]` | `−1,016` (`0,055` / `0,386`) | `35,4` | `[−2,164, +0,065]` |
| **`VAB Total / h` (%/año)** | `68, 17` | `−0,564` (`0,034` / `0,202`) | `39,2` | `[−1,143, −0,049]` | `−0,919` (`0,034` / `0,271`) | `35,4` | `[−1,873, −0,072]` |
| **Empleo `15–64` (`LFS`, pp/año)** | `68, 17` | **`−0,372`** (`<0,01` / **`0,006`**) | `39,2` | `[−0,537, −0,121]` | `−0,353` (`0,063` / `0,386`) | `35,4` | `[−0,733, +0,068]` |
| **Empleo `ES` (`EPA 16+`, pp/año)** | `68, 17` | **`−0,254`** (`<0,01` / **`0,024`**) | `39,2` | `[−0,398, −0,060]` | `−0,303` (`0,089` / `0,447`) | `35,4` | `[−0,653, +0,109]` |
| **Salario real `P50` (`EAES`, %/año)** | `51, 17` | `+1,442` (`0,061` / `0,244`) | `26,8` | `[+0,096, +3,495]` | `+1,470` (`0,306` / `1,000`) | **`6,2`** | **`[−3,446, +7,973]`** |
| **Salario real `P10` (`EAES`, %/año)** | `51, 17` | `+1,932` (`0,046` / `0,231`) | `26,8` | `[−0,195, +3,963]` | **`+0,059`** (`0,979` / `1,000`) | **`6,2`** | **`[−8,218, +9,736]`** |
| **Alquiler `IPC 04.1` (%/año)** | `68, 17` | **`+0,250`** (`0,209` / `0,418`) | `39,2` | `[−0,170, +0,691]` | `+0,271` (`0,425` / `1,000`) | `35,4` | `[−0,477, +1,024]` |
| **Alquiler `IPVA` total (%/año)** | `45, 15` | `+0,343` (`0,213` / `0,418`) | `31,1` | `[−0,368, +0,867]` | **`−0,381`** (`0,637` / `1,000`) | **`7,9`** | **`[−6,124, +0,811]`** |

*Correcciones factuales:* Un borrador previo incluyó una errata en `RENT_IPC_041` MC2E apilado; el valor exportado y replicado es **`+0,250 (p = 0,209)`**. La regresión apilada de **`IPVA` cuenta con `45` observaciones y `15` clústeres**. Una mayor frecuencia anual no mejora siempre la precisión: el error estándar del empleo pasa de `0,090` (apilado) a `0,171` (anual).

![Estabilidad por regímenes y auditoría MC2E-EF dobles](figures/fig18_iv_regime_stability_and_twfe_iv.png)

**Por qué el resultado negativo de productividad no puede extenderse a la Ola 2 (`Figura 18`):**
- **Pesos en la covarianza identificadora (`ω_t`, `Figura 18A`):** En `MC2E` solo EF t, **`2002–2007` aporta el `78,04%`** (`2019–2024`: `18,44%`; `2007–2013`: `2,25%`; `2013–2019`: `1,26%`). En **`MC2E-EF dobles`**, `2002–2007` aporta el `63,61%` y **`2019–2024` apenas el `0,70%`**.
- **Inversión de signo sin un régimen (`Figura 18B`):** Al excluir `2002–2007`, la productividad **pasa a positiva (`Total: −0,564 → +0,413, p = 0,192`; `sin L: −0,538 → +0,362, p = 0,184`)**; en **`2019–2024` en solitario** mantiene `F = 23,3` y arroja **`+0,425 / +0,361`**. En diferencias anuales sin COVID **ni Ola 1** (`N = 238`), **`VAB sin L/h` se anula (`+0,028, p = 0,908`)**, mientras el **empleo `15–64` sigue negativo (`−0,810, p = 0,049`)**.
- **Empleo armonizado `15–64` / `25–54` y descomposición Kitagawa (`lfst_r_lfe2emprtn`, `Figura 18C`):** Corrigiendo la disparidad `16+` vs `15–64`, las pendientes negativas se mantienen en **`Y15-64 NAT` (`−0,369, p = 0,002`; `MC2E-EF: −0,405, p = 0,061`)** y **`Y25-54 NAT` (`−0,470, p = 0,001`; `MC2E-EF: −0,529, p = 0,036`)**. En `2019–2024`, la tasa `15–64` de España subió **`+2,80 pp` (`+2,73 pp` dentro de `NAT`, `+0,19 pp` dentro de `FOR`, `−0,11 pp` composición; `−0,01 pp` residuo)**.
- **Auditoría directa de sesgo de nacionalización — País de nacimiento vs. nacionalidad (`lfst_r_lfe2emprc` / `lfst_r_lfp2actrc`, `summary_p1_h11_cob_vs_cit_iv.csv`):** En las `17` CCAA (`2002–2024`), la cuota nacionalizada (ciudadanos españoles nacidos fuera) creció `+4,02 pp` de media (`+1,04 pp` en `2019–2024`), desplazando `emp25-54 (Nac. − Nacimiento)` en `−0,49 pp` (`r = −0,360, p = 0,155`). Sin embargo, reestimar exactamente el mismo instrumento Bartik `2002` con **país de nacimiento** en lugar de **nacionalidad** *no* atenúa las pendientes negativas —las deja prácticamente iguales o algo más profundas:
  - `MC2E-EF dobles` apilado (`N = 68`): `Y15–64` `CIT −0,405 (p = 0,061)` frente a **`COB −0,425 (p = 0,057, IC AR [−0,864, +0,079])`**; `Y25–54` `CIT −0,528 (p = 0,036)` frente a **`COB −0,553 (p = 0,044, IC AR [−1,082, +0,069])`**.
  - `MC2E-EF dobles` anual sin COVID (`N = 323`): `Y15–64` `CIT −0,484 (p = 0,044)` frente a **`COB −0,547 (p = 0,018, IC AR [−1,046, −0,099])`**; `Y25–54` `CIT −0,677 (p = 0,041)` frente a **`COB −0,685 (p = 0,033, IC AR [−1,370, −0,032])`**.
  - `ONLY_2019_2024` solo EF t sigue siendo impreciso en ambos (`Y25–54`: `CIT −0,640, p = 0,201` vs. `COB −0,673, p = 0,190`), y la actividad `ACT_RATE_15_64_NAT` resulta nula en ambos (`MC2E-EF p = 0,64–0,80`).
- **Auditoría de sensibilidad a `50` provincias (`NUTS-3`; `INE 56949, 65349, 59058, 59005`; Eurostat `nama_10r_3gva` / `3empers`; `summary_p1_province_iv_models.csv`):** Triplicar la granularidad espacial refuerza la primera etapa (`F = 74,0–75,4` solo EF t; `40,0–40,5` `MC2E-EF`), pero la Ola 1 (`2002–2007`) sigue concentrando el **`79,4%`** (solo EF t) / **`64,7%`** (`MC2E-EF`) del peso identificador (`2019–2024`: `1,08%`) y la persistencia entre olas sigue en **`r = 0,904`**:
  - *Empleo (`INE 65349`, total `16+`, `50` prov.):* `MC2E-EF` apilado se debilita a **`−0,192 (p = 0,101, IC AR [−0,435, +0,052])`** y `ONLY_2019_2024` es cercano a cero (**`−0,066, p = 0,724`**) —acercándose al nulo de BdE *IA 2025*—, aunque la serie anual sin COVID sigue negativa (`−0,449, p = 0,002`). *(Nótese que `INE 65349` agrupa nativos y extranjeros `16+`.)*
  - *Productividad (`VAB/ocupado` deflactado por `NUTS-2`, `2002–2023`, `50` prov.):* `MC2E-EF` apilado (`−0,758, p = 0,005`) se desploma al excluir la Ola 1 (`−0,134, p = 0,787` solo EF t; `ONLY_2019_2023`: `−0,235, p = 0,673`).
  - *Alquileres `IPVA` (`46` provincias de régimen común):* Solo EF t apilado (`N = 138`) salta de `+0,343` n.s. (`15` CCAA) a **`+0,629 (p = 0,003, F = 45,7, IC AR [+0,182, +1,043])`**, y **`2021–2024` en nuevos contratos (`N = 46`) alcanza `+1,997 (p < 0,0001, F = 27,9, IC AR [+1,070, +3,088])` frente a `+0,856` en existentes**, mientras añadir EF provinciales atenúa el índice `IPVA` apilado a nulo (**`+0,071, p = 0,895, F = 13,4`**) —replicando limpiamente a Sanchis-Guarner (`2017/2023`, `Tabla 3`).
- **Límites de exclusión, referencias externas e inferencia *shift-share*:** La correlación entre flujos predichos `2002–2007` y `2019–2024` (`r = 0,920`, Jaeger, Ruist y Stuhler 2018) advierte de efectos retardados mezclados, y `17` clústeres regionales no capturan la dependencia generada por `7` choques de origen compartidos (**Adão, Kolesár y Morales 2019**). Dos contrastes externos a `50` provincias contextualizan nuestros resultados de `17` CCAA: (i) en alquileres, **Sanchis-Guarner (2017, LSE SERC DP 0223, Tabla 3 cols. 7–8)** muestra que incluso con `N = 550` (`F = 18,1`), añadir EF provinciales reduce la elasticidad ligada al IPC de **`+0,834**`** a no significativa (**`+0,509, EE 0,379`**), en paralelo al desplome de `IPVA MC2E-EF` (`−0,381, F = 7,9`); y (ii) en empleo nativo, **BdE *IA 2025* (`Gráfico 1.28.b`, `50` provincias, `1999–2025`)** estima un efecto estadísticamente nulo (`IC 90%` incluye el cero). Dado que nuestra prueba directa con `lfst_r_lfe2emprc` **descarta el sesgo de nacionalización rápida**, la divergencia restante frente a BdE *IA 2025* apunta a **granularidad espacial e instrumental** (`17` CCAA y `7` regiones amplias frente a `50` provincias y cuotas por país) y a la especificación `1999–2025`.

---

## 6. Doble argumento más fuerte (*Steelman*) y limitaciones

- **Argumento más fuerte de presión residencial y ajuste laboral:** España terminó **`374,6k` viviendas (`2021–2024`) frente a `981,5k` hogares netos (`0,382`; `0,232–0,286` en Murcia, C. Valenciana, Canarias y Cataluña)**; los nuevos alquileres subieron `+19,3%` a `+25,9%` en `2021–2024` (brecha modelizada **`−3,03 pp` a `−4,08 pp` frente a vigentes con peso `30%`, y hasta `−5,43 pp` con `40%`**); y las asociaciones negativas en **empleo nacional armonizado `15–64` y `25–54`** persisten en `MC2E-EF dobles` (`−0,529, p = 0,036` en `25–54`) y en el anual pos-2007 (`−0,810, p = 0,049`). *Sin demostrar:* La cuota causal atribuible a la inmigración frente a la baja edificación, el shock de tipos de interés o el turismo.
- **Argumento más fuerte de dinamismo regional y factores de confusión:** La población nacida en España cayó **`−482k` (`2021–2025`)**; las regiones receptoras son a la vez polos económicos y turísticos expuestos a choques propios (teletrabajo, segunda residencia, NextGenerationEU); **el efecto negativo de productividad en MC2E desaparece al retirar la Ola 1 (`78,0%` del peso)**; la productividad costera creció `+0,59%` a `+1,69%/año` en `2022–2024` vía mejoras intrasectoriales; y ni el cruce de alquileres (`Wald p = 0,690`) ni `MC2E-EF` (`IPVA: −0,381, p = 0,637`) aíslan un encarecimiento causal específico. *Sin demostrar:* Ganancias causales de productividad, mejora neta del empleo nativo o saldo fiscal positivo.

**Limitaciones principales:**

| Limitación / Factor de confusión | Impacto en la inferencia de la Fase 3 |
| :--- | :--- |
| **Contabilidad del parque y endogeneidad** | `ISTAC/MIVAU` resuelve el vacío de MIVAU, pero demoliciones, conversiones, retiradas y formación endógena de hogares impiden tratar `ΔHogares − Terminadas` como déficit exacto. |
| **Colas provisionales (`p` / `P`) `2024–2026`** | `INE 60131`, `INE 79274`, `ISTAC 2025` (`P`) y cuentas Eurostat `2024` (`d,p`) siguen sujetas a revisión. |
| **Límites del proxy eléctrico de vacías** | El `Censo 2021` no distingue viviendas inhabitables, litigiosas, estacionales o alejadas del empleo. |
| **Ingresos reales de nuevos inquilinos** | `H10` aplica cestas estilizadas (`30%`/`40%`) a salarios `EAES` del conjunto de asalariados, no a los ingresos observados de nuevos arrendatarios. |
| **Euríbor y cambios regulatorios (`2022–24`)** | El encarecimiento hipotecario desvió demanda hacia nuevos alquileres; el `RDL 6/2022` y límites municipales a VUT generaron respuestas asimétricas. |
| **Granularidad municipal** | Las medias por CCAA difuminan tensiones extremas en Barcelona, Madrid, Málaga, Palma y Valencia. |
| **Régimen foral (`ES21`, `ES22`)** | `IPVA` excluye País Vasco y Navarra (`N = 15` CCAA de régimen común; `45` obs. apiladas). |
| **Límites `JRS-2018` y `AKM-2019`** | La persistencia `r = 0,920`, el peso del `78,0%` en `2002–2007` y `7` choques de origen compartidos impiden confirmar la exclusión en `MC2E`. |
