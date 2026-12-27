# Referencias, Comparativa de Literatura y Registro de Fuentes Oficiales

Este apéndice sitúa *Inmigración Bajo la Lupa* (`1960–2026`, hipótesis `H0–H11`) dentro de la literatura empírica reciente sobre la relación entre inmigración y crecimiento económico en España. Reconcilia las discrepancias de titular frente a los principales informes institucionales españoles, evaluaciones multilaterales y estudios académicos revisados por pares que trabajan con bases oficiales solapadas (`INE`, `Eurostat`, `EPA`, `CNTR`, `ECP`/`EMCR`, `MIVAU`, `AEAT`, `EAES`, `IPVA`, `EFF`), y documenta cada tabla estadística empleada en las Fases 1–3.

> **Nota de transparencia y verificación:** Las referencias institucionales y académicas se etiquetan explícitamente según el nivel de acceso a la fuente primaria: **`[T1]`** indica lectura directa del PDF primario completo; **`[T2]`** indica página institucional oficial, nota de prensa o resumen/extracto indexado sin recuperación completa del PDF. Los códigos de tabla y las cautelas sobre rupturas estructurales siguen el protocolo de higiene de datos del proyecto.

---

## 1. Registro de Reconciliación de Discrepancias Institucionales y Académicas

En los principales estudios sobre la ola migratoria española posterior a 2019 existe un amplio consenso cualitativo: la inmigración impulsó prácticamente todo el crecimiento de la población en edad de trabajar, aportó entre dos tercios y tres cuartos de la creación neta de empleo, sostuvo el PIB agregado principalmente mediante mayor utilización de mano de obra (no mediante saltos inmediatos de productividad) y chocó con graves cuellos de botella físicos en la oferta de vivienda. Las discrepancias aparentes en las cifras de titular casi siempre proceden de **decisiones metodológicas medibles**: elección del año base, definición de origen (`país de nacimiento` frente a `nacionalidad`), ventana contable, flujos frente a stocks o granularidad espacial.

| Tema / Hipótesis | Titular Externo | Este Estudio (`Inmigración Bajo la Lupa`) | Causa Raíz de la Divergencia |
| :--- | :--- | :--- | :--- |
| **Crecimiento del PIB per cápita (`H1`)** | BdE *BE 2025/T2 Art. 10*: **`+2,9%/año`** (`2022–2024`, i.e., `2021→2024`); BdE *IA 2025*: **`+2,7%/año`** (`2022–2025`, i.e., `2021→2025`); BBVA Research: **`+1,8%/año`** (`2022–2025`). | Base limpia **`2019–2025`**: **`+0,81%/año`** log (`+4,96%` acum.). Mismas ventanas (`CLV20`): `2021→2024` **`+2,98%/año`**; `2021→2025` **`+2,63%/año`**; `2022→2025` **`+1,75%`** log / **`+1,77%`** TCAC. | **Rebote posconfinamiento del año base.** El BdE excluye `2020` y `2021`, conservando el salto único `2021→2022` (`58,8%` de la ganancia acumulada `2021→2024`; `50,0%` en `2021→2025`). `CLV15` frente a `CLV20` cambia las tasas en `<0,01 pp`. Usa los atajos del [Laboratorio Interactivo](./explorers.html#exp1) para probar las cuatro ventanas en vivo. |
| **Peso del PIB frente a peso poblacional (`H1`)** | Funcas (feb. 2026): **`47%`** (`4,2 pp` del crecimiento acum. del PIB `2022–2025`); BdE *IA 2025*: **`~1,7 pp/año`** (`2022–2025`). | **`49,4%`**: peso contable logarítmico de la población total sobre el PIB `2019–2025` (`+0,79% / +1,59%`). | **Fórmulas y ventanas distintas.** Funcas divide la contribución del *factor trabajo inmigrante* entre el PIB acumulado `2022–2025` (`4,2 / 0,47 = 8,94%`, frente a nuestro `+8,87%` en `2022→2025`). Nuestra métrica es el peso contable mecánico de la población total en `2019–2025`, sin pretensión causal. |
| **Peso extranjero en la creación neta de empleo (`H3`)** | OCDE `2025` / SEPE: **`45%`** (`2022–2024`, registro); BBVA y BdE *IA 2025*: **`~2/3`**; FMI (`2025–2026`): **`~75%`**. | `INE EPA 65137`: **`67,7%`** doble+extranjera (`2019–2025` anual); **`74,2%`** (`2019-T3→2026-T3`). Solo nacionalidad extranjera: **`44,6%`** (`2019–2025` anual). | **Nacionalización rápida + ventana.** España concede acceso acelerado a la nacionalidad a iberoamericanos; excluir `+565,5k` personas con doble nacionalidad genera una brecha de `23,1 pp` entre extranjería pura (`44,6%`) y doble+extranjera (`67,7%`). |
| **Actividad y contratos temporales (`H3`)** | OCDE `2025`: **`69,3% vs. 57,6%`** (`+11,7 pp`, `2025T3`); temporalidad **`88%→43%`** (`2021→2023`, SEPE). | `EU-LFS 15–64`: sin ajustar **`+3,3 pp`** → estandarizada 20 celdas edad×sexo **`−1,3 pp`** en actividad (`−4,9 pp` en empleo); stock temporal **`36,0%→18,0%`** (`2019–2025`; `33,6%` en `2021`). | **Estructura demográfica + flujo frente a stock.** Las tasas brutas `16+` incluyen a los jubilados nativos `65+`; SEPE contabiliza *contratos firmados* (flujo con fuerte rotación), mientras `EU-LFS` mide el *stock* asalariado junto a `+303,3k` *fijos discontinuos* (`INE 65194`; Felgueroso, 2024). |
| **Educación: recién llegados frente a stock (`H4`)** | BdE *IA 2025* `Gráfico 1.28.a` (llegadas `<6 años`, `2011→2023`): univ. **`28,4%→37,9%`** y primaria **`17,6%→23,3%`**; BdE *BE 2024/T3* (`≤1 año`, `2008→2022`): **`20%→43%`**. | `edat_lfs_9912` (`25–64`, stock total nacido en el extranjero): **`24,3%` (`2007`) → `27,6%` (`2014`) → `29,7%` (`2019`) → `28,8%` (`2025`)**; nativos superiores **`30,2%→47,0%`**. | **Cohorte de entrada frente a stock + avance nativo.** Los recién llegados mejoraron en la década pero se polarizaron por abajo (secundaria cayó `54,0%→38,7%`); mientras tanto, el stock total pos-2019 se estancó y la brecha universitaria nativos–extranjeros creció (`5,9→18,2 pp`). |
| **Productividad y servicios del capital (`H5–H7`)** | Funcas / BBVA: arrastre de composición negativo (**`−19% a −20%`** brecha de prod./hora extranjera); BdE *IA 2025* Cap. 3.2: reasignación *intrasectorial* entre empresas **~mitad** de la PTF de mercado `2013–2024`, PTF Construcción **`−0,19→−0,17 pp/año`**; Ivie/FBBVA: PTF **`+1,65%` (`2024`) → `+0,6%` (`2025`) → `+0,5%` (`2026 T3`)**. | Reasignación `H5` `NACE A10`: **`+0,07 pp/año`** sin `L` (`2019–2025`); prod. Construcción **`−1,94%/año`**; stock neto de riqueza/h `H6`: **`−2,40%`** (`2019–2024`); brecha salarial TC `H7`: **`−20,6%`** (`INE 82369`). | **Entre sectores frente a intrasectorial, y riqueza frente a servicios.** `NACE A10` solo capta mezcla industrial y omite la composición de empresas y origen *dentro* de cada sector; `H6` mide stock neto de *riqueza*, no *servicios productivos* ponderados por coste de uso de Ivie (mayor peso a TIC/PI). |
| **Déficit de vivienda, vacías, inquilinos y movilidad (`H9–H10`)** | BdE *IA 2025*: **`750k`** en 5 años (`−3,9%` hog. medios); CaixaBank: **`>730k`** (`2021–2025`); `400k` de `3,8M` viviendas vacías por bajo consumo eléctrico (`Censo 2021`) en ciudades `>250k`; `AEAT IRPF`: **`−1,7%/año`** renovaciones reales frente a **`+1,4%/año`** nuevos contratos (prima `6,2%→16,6%`); `EFF 2022–2024`: **`51,0%`** en el 40% inferior de renta, **`53,4%`** nacidos en el extranjero, **`75%`** con barreras financieras; FMI `WP/2026/065`: **`+10%`** precio destino → **`−4,0%`** entrada (`63k` desplazamientos disuadidos); BdE `Recuadro 2.4`: **`−0,607%`** interna / **`−0,414%`** intl. por `+1%` de alquiler real. | 4 años `2021–2024/25`: **`606.955`** (`3,19%` hog. medios, **`0,382x`**). Mismo CSV en 5 años `2021–2025/26`: **`754.237`** (`3,94%` hog. medios, **`0,383x`**). Brecha modelizada `H10` (`30%` `EAES P50`): **`−3,03 pp`**. | **Ventana adicional de 1 año + suelo conservador.** Pasar de `2024/25` a `2025/26` alinea exactamente con BdE/CaixaBank (`+147.282` en `2025`). La `EFF` confirma que los inquilinos recientes reales tienen menor renta y mayor peso extranjero que el trabajador medio `EAES P50`. Alterna 4 y 5 años en el [Explorador 3](./explorers.html#exp3). |
| **MC2E shift-share y regímenes de oferta (`H11`)** | BdE *IA 2025* `Gráfico 1.28.b` (`50` prov., `1999–2025`, nacimiento): empleo nativo **nulo (`IC 90%` cruza `0`)**; Sanchis-Guarner (`2017/2023`, `Tabla 3`): elast. alquiler **`+0,834**`** (EF NUTS-2) → **`+0,509` n.s.** (EF NUTS-3); González y Ortega (`2013`): Ola 1 **`+37%`** construcción / **`+52%`** precios. | `17` CCAA `MC2E-EF` `Y25–54`: `CIT` `−0,528` vs. **`COB` `−0,553` (`p = 0,044`)**. **`50` prov. (`NUTS-3`):** emp. `16+` `MC2E-EF` **`−0,192` (`p = 0,101`)**, `2019–24` **`−0,066` (`p = 0,724`)**; **`46`-prov. `IPVA` `+0,629**` (EF t, `F = 45,7`) → `+0,071` n.s. (`MC2E-EF`)**; nuevos `2021–24` **`+1,997***` vs. `+0,856***`**. | **Granularidad espacial y EF de unidad (no nacionalización).** `COB` descarta el sesgo de nacionalización; **`50` prov. acerca el empleo al nulo del BdE y replica exactamente el colapso de alquileres con EF provinciales de Sanchis-Guarner**. |

---

## 2. Informes Institucionales y Multilaterales

### Verificados mediante PDF Primario (`[T1]`)

- **Banco de España (2026).** *Informe Anual 2025* (Cap. 1.4.5, Cap. 2.4.1, Recuadros 2.2–2.4, Cap. 3.2; 18 de junio de 2026). `DOI: 10.53479/43565`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/PublicacionesAnuales/InformesAnuales/25/InfAnual_2025.pdf
- **Carrasco, R. (2024).** *Inmigración y mercado de trabajo en España.* FEDEA *Apuntes* 2024-26. https://documentos.fedea.net/pubs/ap/2024/ap2024-26.pdf
- **Consejo Económico y Social de España — CES (2025).** *Informe 01/2025: La realidad migratoria en España: prioridades para las políticas públicas.* https://www.ces.es/documents/10180/5382476/INF_012025.pdf/37703705-5571-1007-c4bf-80c80d60c30e
- **Cuadrado, P., Gómez, A. L., y Sastre, T. (2024).** *Los flujos recientes de inmigración hacia la economía española.* Banco de España, *Boletín Económico* 2024/T3, Art. 6. `DOI: 10.53479/37372`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/InformesBoletinesRevistas/BoletinEconomico/24/T3/Fich/be2403-art06.pdf
- **Cuadrado, P., y Regil, A. (2025).** *La contribución de la población extranjera al crecimiento económico en España.* Banco de España, *Boletín Económico* 2025/T2, Art. 10. `DOI: 10.53479/40025`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/InformesBoletinesRevistas/BoletinEconomico/25/T2/Fich/be2502-art10.pdf
- **Felgueroso, F. (2024).** *¿Cuántos son los trabajadores fijos discontinuos? Una estimación a partir de la MCVL.* FEDEA *Estudios sobre la Economía Española* (EEE) 2024-10. https://documentos.fedea.net/pubs/eee/2024/eee2024-10.pdf
- **Khametshin, D., López Rodríguez, D., y Pérez García, L. (2024).** *El mercado del alquiler residencial en España: evolución reciente, determinantes y retos.* Banco de España, *Documentos Ocasionales* 2432. `DOI: 10.53479/37872`. https://www.bde.es/f/webbe/SES/Secciones/Publicaciones/PublicacionesSeriadas/DocumentosOcasionales/24/Fich/do2432.pdf
- **OCDE (2025).** *OECD Economic Surveys: Spain 2025* (noviembre de 2025). https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/11/oecd-economic-surveys-spain-2025_cd5c7d04/abc5c435-en.pdf

### Páginas Institucionales Oficiales y Resúmenes Indexados (`[T2]`)

- **BBVA Research (2025–2026).** *Situación España* y notas temáticas sobre inmigración y PIB per cápita. https://www.bbvaresearch.com/
- **CaixaBank Research (2025–2026).** *Informe Sectorial Inmobiliario* (déficit acumulado de vivienda y determinantes de precios y alquileres, `2021–2025/2026`). https://www.caixabankresearch.com/
- **Carrasco, R., y Torres, R. (eds., 2026).** *La inmigración en España: retos, impacto y políticas.* Funcas (febrero de 2026). https://www.funcas.es/libro/la-inmigracion-en-espana-retos-impacto-y-politicas/
- **Fondo Monetario Internacional — FMI (2025–2026).** *Spain: Article IV Consultation* (`CR 25/121`; `CR 26/102–103`), https://www.elibrary.imf.org/view/journals/002/2026/102/article-A001-en.xml ; y **Nguyen, H., Arulrajhan, S., Pizzinelli, C., y Shibata, I. (2026).** *Housing Costs and Labor Mobility in Spain.* IMF Working Paper `WP/2026/065` (abril de 2026).
- **Ivie / Fundación BBVA (2024–2026).** *Observatorio de Productividad y Competitividad en España (OPCE) / Rastreador de Productividad* (`2026 T1–T3`) y *Stocks de Capital* (`1995–2025`). https://www.ivie.es/

---

## 3. Literatura Académica y Econométrica de Referencia

- **Adão, R., Kolesár, M., y Morales, E. (2019).** Shift-share designs: Theory and inference. *Quarterly Journal of Economics*, 134(4), 1949–2010. `DOI: 10.1093/qje/qjz025`.
- **Amuedo-Dorantes, C., y de la Rica, S. (2011).** `[T2]` Complements or substitutes? Task specialization by gender and nativity in Spain. *Labour Economics*, 18(5), 697–707 (IZA DP 4348).
- **Card, D. (2001).** Immigrant inflows, native outflows, and the local labor market impacts of higher immigration. *Journal of Labor Economics*, 19(1), 22–64. `DOI: 10.1086/209979`.
- **Carrasco, R., Jimeno, J. F., y Ortega, A. C. (2008).** `[T1]` The effect of immigration on the labor market performance of native-born workers: Some evidence for Spain. *Journal of Population Economics*, 21(3), 627–648 (FEDEA *DT 2004-17*: https://documentos.fedea.net/pubs/dt/2004/dt-2004-17.pdf ; `DOI: 10.1007/s00148-006-0112-9`).
- **Fernández-Huertas Moraga, J. (2025).** *(Citado en BdE IA 2025, p. 72 n. 45).* Factores de atracción y redirección de flujos bilaterales hacia España. *IZA Discussion Paper* 18185.
- **Goldsmith-Pinkham, P., Sorkin, I., y Swift, H. (2020).** Bartik instruments: What, when, why, and how. *American Economic Review*, 110(8), 2586–2624. `DOI: 10.1257/aer.20181047`.
- **González, L., y Ortega, F. (2011).** `[T1]` How do very open economies adjust to large immigration flows? Evidence from Spanish regions. *Labour Economics*, 18(1), 57–70 (FEDEA *EE 06-2008*: https://documentos.fedea.net/pubs/ee/2008/06-2008.pdf ).
- **González, L., y Ortega, F. (2013).** `[T2]` Immigration and housing booms: Evidence from Spain. *Journal of Regional Science*, 53(1), 37–59 (CReAM CDP 19/09 / IZA DP 4333).
- **Jaeger, D. A., Ruist, J., y Stuhler, J. (2018).** Shift-share instruments and the impact of immigration. *NBER Working Paper* 24285. `DOI: 10.3386/w24285`.
- **Sanchis-Guarner, R. (2023).** `[T1]` Decomposing the impact of immigration on house prices. *Regional Science and Urban Economics*, 100, 103893 (LSE SERC DP 0223, 2017: http://eprints.lse.ac.uk/86571/1/sercdp0223.pdf ).

---

## 4. Bases de Datos Estadísticas Oficiales y Registro de Tablas

Todos los resultados cuantitativos del repositorio se reproducen exclusivamente a partir de series públicas oficiales acompañadas de metadatos y firmas SHA-256 (`data/raw/*_meta.json`), preservando los indicadores estadísticos oficiales (`p`, `P`, `e`, `b`, `d`) y diferenciando explícitamente entre `país de nacimiento` y `nacionalidad`.

| Institución | Código de Tabla / Serie | Descripción y Papel Analítico | Fase(s) |
| :--- | :--- | :--- | :---: |
| **Eurostat** | `nama_10_gdp` | PIB anual, volúmenes encadenados (`CLV20_MEUR`), población y horas (`1995–2025`) | Fase 1–2 |
| **Eurostat** | `nama_10_a10`, `nama_10_a10_e` | VAB, remuneración, empleo y horas por `NACE Rev. 2 A10` (`1995–2025`) | Fase 2 |
| **Eurostat** | `nama_10_nfa_st` | Stock neto de activos fijos por tipo (vivienda, estructuras, maquinaria, TIC, PI) | Fase 2 |
| **Eurostat** | `demo_gind` | Balance e indicadores demográficos (`1960–2025`, sensibilidad de ruptura `b` en Portugal 2022) | Fase 1 |
| **Eurostat** | `migr_pop3ctb` | Población por **país de nacimiento** y **nacionalidad** (brecha de naturalización acelerada) | Fase 1 |
| **Eurostat** | `lfsa_argan`, `lfsa_ergan` | Tasas de actividad y empleo por edad, sexo y país de nacimiento (estandarización 20 celdas) | Fase 2 |
| **Eurostat** | `lfsa_etpgacob` | Tasa de temporalidad por país de nacimiento (`15–64`, stock asalariado) | Fase 2 |
| **Eurostat** | `edat_lfs_9912`, `lfsa_eoqgac` | Nivel educativo (`25–64`) y sobrecualificación superior por país de nacimiento | Fase 2 |
| **Eurostat** | `lfso_21educ03`, `lfso_21educ05` | Módulo Ad-Hoc `EU-LFS 2021`: homologación de títulos extranjeros y cambio de cualificación | Fase 2 (`P1`) |
| **Eurostat** | `prc_hicp_aind` | Índice Armonizado de Precios de Consumo (`IAPC`, deflactor anual de salarios reales) | Fase 2 |
| **Eurostat** | `nama_10r_2gdp`, `nama_10r_3empers` | PIB y empleo regional por `NUTS-2` (`17 CCAA`) y `NACE A10` (`2000–2024`) | Fase 3 |
| **Eurostat** | `nama_10r_3gva`, `nama_10r_3empers` | `NUTS-3` (`59` unidades → `50` prov. + `2` ciudades): VAB nominal (`CP_MEUR`) y empleo (`2000–2023`) | Fase 3 (`P1`) |
| **Eurostat** | `lfst_r_lfe2emprtn`, `lfst_r_lfp2actrtn` | Tasas regionales de empleo y actividad por **nacionalidad** (`NAT`/`FOR`, `15–64` y `25–54`, `17 CCAA`) | Fase 3 |
| **Eurostat** | `lfst_r_lfe2emprc`, `lfst_r_lfp2actrc` | Tasas regionales de empleo y actividad por **país de nacimiento** (`NAT`/`FOR`, `15–64` y `25–54`, `17 CCAA`) | Fase 3 (`P1`) |
| **INE** | `56934`, `56936` | *Estadística Continua de Población (ECP)* / series anuales de población por edad y nacimiento | Fase 1, 3 |
| **INE** | `ECP` / `EMCR` | *Estadística de Migraciones y Cambios de Residencia* (marca explícita de ruptura 2021 EM→EMCR) | Fase 1, 3 |
| **INE** | `65137`, `65194` | *Encuesta de Población Activa (EPA)*: empleo por nacionalidad/doble, `CNO-11` y *fijos discontinuos* | Fase 2 |
| **INE** | `69074` | Stock neto de capital español (contraste frente a Eurostat `nama_10_nfa_st`) | Fase 2 |
| **INE** | `82369`, `EAES` | *Encuesta Anual de Estructura Salarial*: salarios TC/TP y cuantiles (`P10`, `P25`, `P50`, `MEDIA`) por origen y `CCAA` | Fase 2–3 |
| **INE** | `50902`, `50913` | Índice de Precios de Consumo nacional y regional (`IPC`, incl. subgrupo `041` alquiler) | Fase 3 |
| **INE** | `59057`, `IPVA` | *Índice de Precios de la Vivienda en Alquiler* (`59056`/`59004` CCAA; `59058`/`59005` `46` prov., `2011–2024`) | Fase 3 (`P1`) |
| **INE** | `56949`, `65349` | Enclaves provinciales ECP (`2002–2026`, `52` uds.) y tasas EPA `16+` (`2002–2026T3`) | Fase 3 (`P1`) |
| **INE** | `6155` | Compraventas de vivienda (*Transmisiones de derechos de la propiedad*: nueva y usada) | Fase 3 |
| **INE** | *Censo de Población y Viviendas 2021* | Características del parque, cohortes de llegada y viviendas vacías por bajo consumo eléctrico | Fase 3 |
| **ISTAC / MIVAU** | *Viviendas terminadas por régimen* | Viviendas terminadas (libre y protegida) e iniciadas por `CCAA` (`2019–2025`, marca `P`) | Fase 3 |
| **BdE / AEAT** | `EFF` (`2002–2024`), `IRPF` | Referencias externas citadas desde BdE *IA 2025* (`Recuadros 2.2–2.3`) sobre inquilinos recientes y renovaciones reales | Ref. |
