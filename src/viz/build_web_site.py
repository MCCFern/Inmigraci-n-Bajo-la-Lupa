"""Pure-Python static site generator for Inmigración Bajo la Lupa (GitHub Pages).

Reads strictly from committed `data/processed/summary_*.csv`, `report/{en,es}/*.md`,
and `report/{en,es}/figures/*` (no `.parquet` or `data/raw/` dependencies) so GitHub
Actions CI builds deterministically on a fresh checkout.

Usage:
    uv run python -m src.viz.build_web_site
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import unicodedata
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown_it import MarkdownIt

from src.config import PROCESSED_DIR, PROJECT_ROOT, REPORT_EN_DIR, REPORT_ES_DIR

WEB_ROOT = Path(__file__).resolve().parent / "web"
TEMPLATES_DIR = WEB_ROOT / "templates"
STATIC_DIR = WEB_ROOT / "static"
DEFAULT_OUT_DIR = PROJECT_ROOT / "site"

CHAPTER_DEFS: list[dict[str, Any]] = [
    {
        "key": "index",
        "file": "index.html",
        "md": {"en": "00_executive_synthesis.md", "es": "00_sintesis_ejecutiva.md"},
        "badge": {"en": "Cross-Phase Synthesis", "es": "Síntesis Transversal"},
    },
    {
        "key": "phase1",
        "file": "phase1.html",
        "md": {"en": "01_macro_demography.md", "es": "01_macro_demografia.md"},
        "badge": {"en": "Phase 1 · Macro & Demography (H0–H2)", "es": "Fase 1 · Macro y Demografía (H0–H2)"},
    },
    {
        "key": "phase2",
        "file": "phase2.html",
        "md": {"en": "02_labor_sectors_capital.md", "es": "02_trabajo_sectores_capital.md"},
        "badge": {"en": "Phase 2 · Labor, Sectors, Capital & Wages (H3–H7)", "es": "Fase 2 · Empleo, Sectores, Capital y Salarios (H3–H7)"},
    },
    {
        "key": "phase3",
        "file": "phase3.html",
        "md": {"en": "03_regional_housing_panel.md", "es": "03_panel_regional_vivienda.md"},
        "badge": {"en": "Phase 3 · Regions, Housing & Panel IV (H8–H11)", "es": "Fase 3 · Regiones, Vivienda y Panel MC2E (H8–H11)"},
    },
    {
        "key": "references",
        "file": "references.html",
        "md": {"en": "04_references_literature.md", "es": "04_referencias_literatura.md"},
        "badge": {"en": "Appendix · Literature & Official Sources", "es": "Apéndice · Literatura y Fuentes Oficiales"},
    },
]

UI_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "brand": "Spain Migration & Growth",
        "meta_desc": "Empirical long-horizon bilingual analysis of immigration, demographics, wages, housing, and economic growth in Spain (1960–2026).",
        "nav_label": "Primary navigation",
        "nav_synthesis": "Synthesis",
        "nav_explorers": "Interactive Lab",
        "nav_p1": "Phase 1",
        "nav_p2": "Phase 2",
        "nav_p3": "Phase 3",
        "nav_refs": "References",
        "c4_title": "References & Literature",
        "toc_title": "On This Page",
        "prev_label": "Previous",
        "next_label": "Next",
        "hero_eyebrow": "Empirical Long-Horizon Research · 1960–2026",
        "hero_title": "Spain Migration & Economic Growth",
        "hero_subtitle": "Separating reproducible accounting facts, falsified media claims, and unresolved causal questions across 65 years of demographic change, labor markets, sectoral productivity, and regional housing pressure.",
        "hero_cta_lab": "Open Interactive Lab",
        "hero_cta_read": "Read Phase 1",
        "read_chapter": "Read chapter",
        "open_lab": "Launch 4 explorers",
        "c1_tag": "Phase 1 · H0–H2",
        "c1_title": "Macro & Demography",
        "c1_desc": "65-year demographic reversal, country-of-birth vs. citizenship gap, EU counterfactuals, and endpoint robustness.",
        "c2_tag": "Phase 2 · H3–H7",
        "c2_title": "Labor, Sectors & Wages",
        "c2_desc": "20-cell age-sex standardization, occupational shifts, catch-up vs. Euro Area deceleration, capital dilution, and real pay.",
        "c3_tag": "Phase 3 · H8–H11",
        "c3_title": "Regions, Housing & Panel IV",
        "c3_desc": "2020 coastal lockdown illusion, ISTAC/MIVAU physical completions, matched lease scenarios, and TWFE-IV regime audit.",
        "lab_tag": "Interactive · 4 Tools",
        "lab_title": "Interactive Data Lab",
        "lab_desc": "Change base years, toggle shift-share estimators, slide tenant rent weights, and drop regions or Wave 1 from 2SLS live.",
        "lab_eyebrow": "Zero-Drift Interactive Explorers · Built from Audited CSVs",
        "lab_page_title": "Interactive Data Lab",
        "lab_page_sub": "Stress-test every major sensitivity from Phases 1–3 directly in your browser using the exact processed datasets published in this repository.",
        "e1_short": "1. Macro & EU",
        "e2_short": "2. Shift-Share",
        "e3_short": "3. Housing & Leases",
        "e4_short": "4. IV & Horse-Race",
        "e1_title": "Periodization & EU Counterfactual Explorer",
        "e1_desc": "Pick any start and end year (1995–2025) to inspect the exact 4-term log GDP decomposition or indexed trajectories against European peers.",
        "start_year": "Start year",
        "end_year": "End year",
        "view_mode": "View",
        "mode_decomp": "4-Term Log Decomposition",
        "mode_index": "Indexed Trajectories (Start=100)",
        "metric": "Metric",
        "m_gdp_pc": "Real GDP per capita (CLV20)",
        "m_gdp_real": "Total Real GDP (CLV20)",
        "m_gdp_hour": "Real GDP per hour worked",
        "m_pop": "Total population (National Accounts)",
        "pt_demo_toggle": "Use demo_gind AVG sensitivity for Portugal (2022 break b)",
        "covid_warn": "COVID-19 base-year warning: Starting in 2020 or 2021 captures post-lockdown rebound and inflates annualized growth rates substantially. Prefer 2019 as clean pre-pandemic baseline.",
        "e1_presets_label": "Benchmark windows:",
        "e1_p_clean": "Clean Pre-COVID (2019–25)",
        "e1_p_bbva": "BBVA / Funcas (2022–25)",
        "e1_p_bde25": "BdE IA 2025 (2021–25)",
        "e1_p_bde24": "BdE BE 2502 (2021–24)",
        "e2_title": "Sectoral Shift-Share & Euro-Area Catch-Up Explorer",
        "e2_desc": "Compare Spain vs. Euro Area (ex-real-estate NACE L) across three shift-share conventions, alongside industry-level Wave 1 drag and Wave 2 productivity.",
        "estimator": "Estimator",
        "est_pyp": "Annual PYP Chain",
        "est_lasp": "Endpoint Laspeyres",
        "est_sym": "Symmetric Midpoint",
        "window": "Window",
        "e2_left_title": "Within-Sector vs. Reallocation (ES vs. EA20, pp/yr)",
        "e2_right_title": "Spain Industry Detail (Wave 1 Drag vs. Wave 2 Prod.)",
        "e3_title": "Regional Housing, Coastal Lockdown & Modeled Lease Calculator",
        "e3_desc": "Drag the stylized rent-weight slider (15%–50%) to model 2021–2024 purchasing power across Existing, All, and New leases vs. general CPI—not observed new-tenant incomes.",
        "rent_weight": "Stylized rent weight",
        "earnings_pct": "EAES earnings tier",
        "median": "Median",
        "bottom10": "Bottom decile",
        "mean": "Mean",
        "sort_by": "Sort by",
        "sort_new": "New-lease modeled change",
        "sort_penalty": "Incremental rent penalty",
        "supply_metric": "Supply measure",
        "sup_comp": "ISTAC/MIVAU Physical Completions",
        "sup_tx": "INE 6155 New-Home Sales",
        "supply_window": "Accounting window",
        "sup_w4": "4-yr (2021–24/25 · 607k gap)",
        "sup_w5": "5-yr (2021–25/26 · 754k vs. BdE 750k)",
        "e3_eff_note": "Recent-tenant benchmark (BdE Informe Anual 2025, Recuadro 2.3 / EFF 2022–2024): 51.0% of households signing a lease in the prior 3 years sit in the bottom 40% of household income, 53.4% are foreign-born, and 75% of renter households cite liquidity/credit barriers to buying—indicating that this stylized EAES P50 scenario is a conservative floor for actual recent tenants.",
        "coastal_window": "Reallocation window",
        "cw_headline": "Headline 2019–2024 (incl. 2020)",
        "cw_lock": "2019→2020 Lockdown Alone",
        "cw_post": "Post-Reopening 2022–2024",
        "e3_sup_title": "Net Households vs. Supply (Top 9 CCAA, thousands)",
        "e3_coast_title": "Ex-L Reallocation (pp/yr) Across Windows",
        "e4_title": "Econometric Robustness & Leave-One-Out Stress-Tester",
        "e4_desc": "Toggle Period-FE vs. matched TWFE-IV, remove Wave 1 (2002–2007), inspect identifying covariance weights (ωₜ), and drop individual CCAA from the rental horse-race.",
        "e4_left_title": "Shift-Share 2SLS & Covariance Weights (ωₜ)",
        "e4_right_title": "H9 New-Lease Rental Horse-Race (Std. β, HC3)",
        "iv_spec": "Specification",
        "iv_pfe": "Period-FE 2SLS (no CCAA FE)",
        "iv_twfe": "Matched TWFE-IV (CCAA + t)",
        "iv_regime": "Regime subset (LORO)",
        "r_full": "Full stacked (4 regimes)",
        "r_exw1": "Excl. 2002–2007 (Wave 1)",
        "r_w2": "2019–2024 only",
        "r_ex07": "Excl. 2007–2013",
        "r_ex13": "Excl. 2013–2019",
        "r_ex19": "Excl. 2019–2024",
        "r_ann": "Annual ex-COVID (N=323)",
        "r_ann_exw1": "Annual ex-W1 & COVID (N=238)",
        "hr_spec": "Model / Leave-one-CCAA-out",
        "footer_sub": "Reproducible bilingual empirical analysis (Python / uv).",
        "footer_sources": "Official sources: INE, Eurostat, ISTAC / MIVAU, Banco de España. Structural breaks & provisional flags preserved.",
        "footer_repo": "GitHub Repo",
        "footer_manifest": "Data Manifest",
        "download_png": "Download PNG",
    },
    "es": {
        "brand": "Inmigración Bajo la Lupa",
        "meta_desc": "Análisis empírico bilingüe de largo plazo sobre inmigración, demografía, salarios, vivienda y crecimiento económico en España (1960–2026).",
        "nav_label": "Navegación principal",
        "nav_synthesis": "Síntesis",
        "nav_explorers": "Laboratorio",
        "nav_p1": "Fase 1",
        "nav_p2": "Fase 2",
        "nav_p3": "Fase 3",
        "nav_refs": "Referencias",
        "c4_title": "Referencias y Literatura",
        "toc_title": "En esta página",
        "prev_label": "Anterior",
        "next_label": "Siguiente",
        "hero_eyebrow": "Investigación Empírica de Largo Plazo · 1960–2026",
        "hero_title": "Inmigración Bajo la Lupa",
        "hero_subtitle": "Separamos hechos contables reproducibles, afirmaciones refutadas y preguntas causales abiertas a lo largo de 65 años de cambio demográfico, empleo, productividad sectorial y vivienda regional.",
        "hero_cta_lab": "Abrir Laboratorio",
        "hero_cta_read": "Leer Fase 1",
        "read_chapter": "Leer capítulo",
        "open_lab": "Abrir 4 exploradores",
        "c1_tag": "Fase 1 · H0–H2",
        "c1_title": "Macro y Demografía",
        "c1_desc": "Giro demográfico de 65 años, brecha nacimiento vs. nacionalidad, contrafactuales UE y robustez de periodos.",
        "c2_tag": "Fase 2 · H3–H7",
        "c2_title": "Empleo, Sectores y Salarios",
        "c2_desc": "Estandarización edad×sexo (20 celdas), relevo ocupacional, convergencia europea, dilución de capital y salarios reales.",
        "c3_tag": "Fase 3 · H8–H11",
        "c3_title": "Regiones, Vivienda y Panel MC2E",
        "c3_desc": "Espejismo de 2020 en la costa, vivienda terminada ISTAC/MIVAU, escenarios de alquiler y auditoría MC2E-EF dobles.",
        "lab_tag": "Interactivo · 4 Herramientas",
        "lab_title": "Laboratorio Interactivo",
        "lab_desc": "Cambia años base, alterna estimadores shift-share, desliza el peso del alquiler y excluye regiones o la Ola 1 en vivo.",
        "lab_eyebrow": "Exploradores sin deriva · Generados desde los CSV auditados",
        "lab_page_title": "Laboratorio Interactivo",
        "lab_page_sub": "Pon a prueba las principales sensibilidades de las Fases 1–3 directamente en el navegador sobre las mismas tablas procesadas del repositorio.",
        "e1_short": "1. Macro y UE",
        "e2_short": "2. Shift-Share",
        "e3_short": "3. Vivienda y Alquiler",
        "e4_short": "4. MC2E y Cruce",
        "e1_title": "Explorador de Periodos y Contrafactuales UE",
        "e1_desc": "Elige cualquier año inicial y final (1995–2025) para inspeccionar la descomposición logarítmica exacta o trayectorias indexadas frente a socios europeos.",
        "start_year": "Año inicial",
        "end_year": "Año final",
        "view_mode": "Vista",
        "mode_decomp": "Descomposición Logarítmica (4 términos)",
        "mode_index": "Trayectorias Indexadas (Inicio=100)",
        "metric": "Métrica",
        "m_gdp_pc": "PIB real per cápita (CLV20)",
        "m_gdp_real": "PIB real total (CLV20)",
        "m_gdp_hour": "PIB real por hora trabajada",
        "m_pop": "Población total (Contabilidad Nacional)",
        "pt_demo_toggle": "Usar sensibilidad demo_gind media en Portugal (ruptura 2022 b)",
        "covid_warn": "Aviso de año base COVID-19: Empezar en 2020 o 2021 captura el rebote tras el confinamiento e infla artificialmente las tasas anualizadas. Usa 2019 como base limpia.",
        "e1_presets_label": "Ventanas de referencia:",
        "e1_p_clean": "Pre-COVID limpia (2019–25)",
        "e1_p_bbva": "BBVA / Funcas (2022–25)",
        "e1_p_bde25": "BdE IA 2025 (2021–25)",
        "e1_p_bde24": "BdE BE 2502 (2021–24)",
        "e2_title": "Explorador Shift-Share Sectorial y Convergencia UE",
        "e2_desc": "Compara España frente a la Eurozona (sin inmobiliarias NACE L) bajo tres estimadores, junto al arrastre de la Ola 1 y la productividad reciente por sector.",
        "estimator": "Estimador",
        "est_pyp": "Cadena Anual PYP",
        "est_lasp": "Laspeyres en Extremos",
        "est_sym": "Punto Medio Simétrico",
        "window": "Periodo",
        "e2_left_title": "Intrasectorial vs. Reasignación (ES vs. EA20, pp/año)",
        "e2_right_title": "Detalle Sectorial España (Ola 1 vs. Prod. Ola 2)",
        "e3_title": "Vivienda Regional, Confinamiento 2020 y Calculadora de Alquiler",
        "e3_desc": "Desliza el peso estilizado del alquiler (15%–50%) para modelizar el poder adquisitivo 2021–2024 en contratos existentes, todos y nuevos —no ingresos observados de nuevos inquilinos.",
        "rent_weight": "Peso estilizado del alquiler",
        "earnings_pct": "Tramo salarial EAES",
        "median": "Mediana",
        "bottom10": "Decil inferior",
        "mean": "Media",
        "sort_by": "Ordenar por",
        "sort_new": "Cambio modelizado (nuevos)",
        "sort_penalty": "Penalización adicional de alquiler",
        "supply_metric": "Indicador de oferta",
        "sup_comp": "Viviendas terminadas ISTAC/MIVAU",
        "sup_tx": "Compraventas nueva INE 6155",
        "supply_window": "Ventana contable",
        "sup_w4": "4 años (2021–24/25 · 607k)",
        "sup_w5": "5 años (2021–25/26 · 754k vs. BdE 750k)",
        "e3_eff_note": "Referencia de inquilinos recientes (BdE Informe Anual 2025, Recuadro 2.3 / EFF 2022–2024): el 51,0% de los hogares que firmaron un alquiler en los 3 años previos se sitúa en el 40% inferior de renta, el 53,4% es nacido en el extranjero y el 75% de los inquilinos cita barreras financieras para comprar; el escenario estilizado sobre la EAES P50 constituye así un suelo conservador para los inquilinos recientes reales.",
        "coastal_window": "Ventana de reasignación",
        "cw_headline": "Titular 2019–2024 (incl. 2020)",
        "cw_lock": "Solo confinamiento 2019→2020",
        "cw_post": "Posreapertura 2022–2024",
        "e3_sup_title": "Nuevos hogares vs. oferta (9 mayores CCAA, miles)",
        "e3_coast_title": "Reasignación sin L (pp/año) por ventana",
        "e4_title": "Robustez Econométrica y Prueba Leave-One-Out",
        "e4_desc": "Alterna entre EF de periodo y MC2E-EF dobles, excluye la Ola 1 (2002–2007), revisa los pesos ωₜ y retira CCAA una a una del cruce de nuevos alquileres.",
        "e4_left_title": "MC2E Shift-Share y Pesos en Covarianza (ωₜ)",
        "e4_right_title": "Cruce de Nuevos Alquileres H9 (β est., HC3)",
        "iv_spec": "Especificación",
        "iv_pfe": "MC2E solo EF t (sin EF CCAA)",
        "iv_twfe": "MC2E-EF dobles (CCAA + t)",
        "iv_regime": "Subconjunto de regímenes (LORO)",
        "r_full": "Panel completo (4 regímenes)",
        "r_exw1": "Sin 2002–2007 (Ola 1)",
        "r_w2": "Solo 2019–2024",
        "r_ex07": "Sin 2007–2013",
        "r_ex13": "Sin 2013–2019",
        "r_ex19": "Sin 2019–2024",
        "r_ann": "Anual sin COVID (N=323)",
        "r_ann_exw1": "Anual sin O1 ni COVID (N=238)",
        "hr_spec": "Modelo / Excluir 1 CCAA",
        "footer_sub": "Análisis empírico bilingüe reproducible (Python / uv).",
        "footer_sources": "Fuentes oficiales: INE, Eurostat, ISTAC / MIVAU, Banco de España. Se conservan rupturas y cifras provisionales.",
        "footer_repo": "Repo GitHub",
        "footer_manifest": "Manifiesto de datos",
        "download_png": "Descargar PNG",
    },
}


def _clean_json(obj: Any) -> Any:
    """Recursively replace NaN/Inf floats with None for strict RFC-8259 JSON."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {str(k): _clean_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_clean_json(v) for v in obj]
    if pd.isna(obj) if not isinstance(obj, (str, bytes)) else False:
        return None
    if hasattr(obj, "item"):
        val = obj.item()
        return _clean_json(val)
    return obj


def _slugify(text: str) -> str:
    plain = re.sub(r"<[^>]+>", "", text)
    plain = unicodedata.normalize("NFKD", plain).encode("ascii", "ignore").decode("ascii")
    plain = re.sub(r"[^a-zA-Z0-9]+", "-", plain.lower()).strip("-")
    return plain or "section"


def render_markdown_with_math(md_text: str, lang: str) -> tuple[str, list[dict[str, Any]]]:
    """Render Markdown to HTML while protecting LaTeX math, wrapping tables, and upgrading figures to SVG."""
    math_blocks: list[str] = []
    math_inlines: list[str] = []

    def _stash_block(m: re.Match[str]) -> str:
        idx = len(math_blocks)
        math_blocks.append(m.group(0))
        return f"@@MATHBLOCK{idx}@@"

    def _stash_inline(m: re.Match[str]) -> str:
        idx = len(math_inlines)
        math_inlines.append(m.group(0))
        return f"@@MATHINLINE{idx}@@"

    protected = re.sub(r"\$\$([\s\S]+?)\$\$", _stash_block, md_text)
    # Match balanced inline $...$ excluding escaped \$ and multiline spans
    protected = re.sub(r"(?<!\\)\$(?!\s)([^\$\n]+?)(?<!\s)(?<!\\)\$", _stash_inline, protected)

    md = MarkdownIt("commonmark", {"html": True, "typographer": False}).enable(["table", "strikethrough"])
    html = md.render(protected)

    # Restore math spans verbatim
    for i, raw in enumerate(math_blocks):
        html = html.replace(f"@@MATHBLOCK{i}@@", raw)
    for i, raw in enumerate(math_inlines):
        html = html.replace(f"@@MATHINLINE{i}@@", raw)

    # Wrap tables for horizontal mobile scroll
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")

    # Upgrade embedded PNG figure paragraphs to responsive SVG figures with PNG download link
    dl_lbl = UI_STRINGS[lang]["download_png"]

    def _upgrade_fig_src_first(m: re.Match[str]) -> str:
        png_src = m.group(1)
        alt = m.group(2)
        svg_src = re.sub(r"\.png$", ".svg", png_src)
        return (
            f'<figure class="web-figure">'
            f'<a href="{svg_src}" target="_blank" rel="noopener"><img src="{svg_src}" alt="{alt}" loading="lazy" /></a>'
            f'<figcaption><span>{alt}</span>'
            f'<a class="fig-dl" href="{png_src}" download>{dl_lbl}</a></figcaption>'
            f"</figure>"
        )

    def _upgrade_fig_alt_first(m: re.Match[str]) -> str:
        alt = m.group(1)
        png_src = m.group(2)
        svg_src = re.sub(r"\.png$", ".svg", png_src)
        return (
            f'<figure class="web-figure">'
            f'<a href="{svg_src}" target="_blank" rel="noopener"><img src="{svg_src}" alt="{alt}" loading="lazy" /></a>'
            f'<figcaption><span>{alt}</span>'
            f'<a class="fig-dl" href="{png_src}" download>{dl_lbl}</a></figcaption>'
            f"</figure>"
        )

    html = re.sub(r'<p><img src="(figures/[^"]+\.png)" alt="([^"]*)"\s*/?></p>', _upgrade_fig_src_first, html)
    html = re.sub(r'<p><img alt="([^"]*)" src="(figures/[^"]+\.png)"\s*/?></p>', _upgrade_fig_alt_first, html)

    # Generate heading IDs & TOC (h2 & h3)
    toc: list[dict[str, Any]] = []
    seen_ids: dict[str, int] = {}

    def _add_heading_id(m: re.Match[str]) -> str:
        lvl = int(m.group(1))
        inner = m.group(2)
        plain = re.sub(r"<[^>]+>", "", inner).strip()
        base = _slugify(plain)
        cnt = seen_ids.get(base, 0)
        seen_ids[base] = cnt + 1
        hid = base if cnt == 0 else f"{base}-{cnt}"
        if lvl in (2, 3):
            toc.append({"level": lvl, "id": hid, "text": plain})
        return f'<h{lvl} id="{hid}">{inner}</h{lvl}>'

    html = re.sub(r"<h([23])>([\s\S]*?)</h\1>", _add_heading_id, html)
    return html, toc


def build_web_bundle() -> tuple[dict[str, Any], dict[str, str]]:
    """Compile compact RFC-8259 JSON bundle strictly from committed `data/processed/summary_*.csv`."""
    source_files = [
        "summary_macro_indexed_series.csv",
        "summary_denominator_sensitivity.csv",
        "summary_nace_shift_share_sensitivity.csv",
        "summary_productivity_catchup_decomposition.csv",
        "summary_spain_shift_share_by_industry.csv",
        "summary_spain_sectoral_wages_and_shifts.csv",
        "summary_regional_real_wages_rent_adjusted.csv",
        "summary_h10_matched_2021_2024_scenarios.csv",
        "summary_housing_supply_vs_demographics.csv",
        "summary_regional_sectoral_shift_share.csv",
        "summary_panel_fe_and_iv_models.csv",
        "summary_iv_regime_weights_and_loro.csv",
        "summary_rent_horserace_robustness.csv",
        "summary_macro_decomposition.csv",
        "summary_age_dependency.csv",
    ]
    hashes: dict[str, str] = {}
    for fname in source_files:
        p = PROCESSED_DIR / fname
        hashes[fname] = hashlib.sha256(p.read_bytes()).hexdigest()

    # 1. Explorer 1: Macro series (1995-2025, 7 geos) + Portugal demo_gind AVG sensitivity
    mi = pd.read_csv(PROCESSED_DIR / "summary_macro_indexed_series.csv")
    macro_series: dict[str, list[dict[str, Any]]] = {}
    for geo, grp in mi.groupby("geo_code"):
        macro_series[str(geo)] = [
            {
                "year": int(r["year"]),
                "gdp_real": r["gdp_real_clv20_meur"],
                "pop": r["pop_ths_per"],
                "emp": r["emp_dc_ths_per"],
                "hours": r["hours_emp_dc_ths_hw"],
                "gdp_pc": r["gdp_pc_clv20_eur"],
                "gdp_hour": r["gdp_per_hour_clv20_eur"],
                "flag": str(r["flag"]) if pd.notna(r["flag"]) else "",
            }
            for _, r in grp.sort_values("year").iterrows()
        ]
    ds = pd.read_csv(PROCESSED_DIR / "summary_denominator_sensitivity.csv").set_index("geo_code")
    pt_sens = {
        "pop_nc_2019": float(ds.loc["PT", "pop_nc_2019"]),
        "pop_nc_2025": float(ds.loc["PT", "pop_nc_2025"]),
        "demo_avg_2019": float(ds.loc["PT", "demo_avg_2019"]),
        "demo_avg_2025": float(ds.loc["PT", "demo_avg_2025"]),
        "ann_gdp_pc_nc": float(ds.loc["PT", "ann_gdp_pc_official_pop_nc_pct"]),
        "ann_gdp_pc_demo_avg": float(ds.loc["PT", "ann_gdp_pc_demo_avg_sensitivity_pct"]),
    }

    # 2. Explorer 2: Shift-share sensitivity + catch-up + industry detail
    nss = pd.read_csv(PROCESSED_DIR / "summary_nace_shift_share_sensitivity.csv")
    nss_recs = nss[nss["geo_code"].isin(["ES", "EA20"])].to_dict(orient="records")
    catchup = pd.read_csv(PROCESSED_DIR / "summary_productivity_catchup_decomposition.csv").to_dict(orient="records")
    ind_w1 = pd.read_csv(PROCESSED_DIR / "summary_spain_shift_share_by_industry.csv")
    ind_w1 = ind_w1[ind_w1["window"] == "1998-2007"][["nace_r2", "sector_en", "dynamic_pp_yr", "share_of_total_dynamic_pct"]]
    ind_w2 = pd.read_csv(PROCESSED_DIR / "summary_spain_sectoral_wages_and_shifts.csv")
    ind_w2 = ind_w2[(ind_w2["window"] == "2019-2025") & (ind_w2["nace_r2"] != "TOTAL")][["nace_r2", "ann_prod_log_pct", "ann_real_hicp_comp_hr_log_pct"]]
    ind_merged = ind_w1.merge(ind_w2, on="nace_r2", how="left").to_dict(orient="records")

    # 3. Explorer 3: Exact algebraic factors for live 2021-2024 rent-weight slider (no parquet needed!)
    rw = pd.read_csv(PROCESSED_DIR / "summary_regional_real_wages_rent_adjusted.csv")
    sub_2124 = rw[
        rw["window"].isin(["2021-2024_EXISTING_LEASE", "2021-2024_ALL_LEASES", "2021-2024_NEW_LEASE"])
        & (rw["rent_source"] != "IPC_041_FORAL_FALLBACK")
        & (rw["measure_code"].isin(["P50", "P10", "P25", "MEAN"]))
    ].copy()
    lease_rows: list[dict[str, Any]] = []
    for (g, meas), grp in sub_2124.groupby(["geo_code", "measure_code"]):
        idx = grp.set_index("window")
        if not {"2021-2024_EXISTING_LEASE", "2021-2024_ALL_LEASES", "2021-2024_NEW_LEASE"}.issubset(idx.index):
            continue
        r_ex = idx.loc["2021-2024_EXISTING_LEASE"]
        r_all = idx.loc["2021-2024_ALL_LEASES"]
        r_new = idx.loc["2021-2024_NEW_LEASE"]
        nom_f = 1.0 + float(r_new["nom_pct"]) / 100.0
        reg_cpi_f = 1.0 + float(r_new["reg_cpi_pct"]) / 100.0
        rent_ex_f = 1.0 + float(r_ex["rent_idx_pct"]) / 100.0
        rent_all_f = 1.0 + float(r_all["rent_idx_pct"]) / 100.0
        rent_new_f = 1.0 + float(r_new["rent_idx_pct"]) / 100.0
        # Exact back-out: tenant_30_f = 0.70 * non_rent_f + 0.30 * rent_new_f
        t30_new_f = nom_f / (1.0 + float(r_new["tenant_adj_30_pct"]) / 100.0)
        non_rent_f = (t30_new_f - 0.30 * rent_new_f) / 0.70
        lease_rows.append(
            {
                "geo_code": str(g),
                "name_en": str(r_new["region_name_en"]),
                "name_es": str(r_new["region_name_es"]),
                "measure": str(meas),
                "nom_f": nom_f,
                "reg_cpi_f": reg_cpi_f,
                "non_rent_f": non_rent_f,
                "rent_ex_f": rent_ex_f,
                "rent_all_f": rent_all_f,
                "rent_new_f": rent_new_f,
            }
        )

    sup = pd.read_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv")
    sup_top = (
        sup[sup["in_17_panel"]]
        .sort_values("delta_hh_2021_2025", ascending=False)
        .head(9)[
            [
                "geo_code", "region_name_en", "region_name_es",
                "delta_hh_2021_2025", "cum_comp_total_2021_2024", "comp_to_delta_hh_21_25",
                "cum_tx_new_2021_2024", "new_tx_to_delta_hh_21_25",
                "delta_hh_2021_2026", "cum_comp_total_2021_2025", "comp_to_delta_hh_21_26",
                "cum_tx_new_2021_2025", "new_tx_to_delta_hh_21_26",
            ]
        ]
        .to_dict(orient="records")
    )
    es_sup = sup[sup["geo_code"] == "ES"].iloc[0]
    hh_21 = float(es_sup["households_2021_jan1"])
    hh_25 = float(es_sup["households_2025_jan1"])
    hh_26 = float(es_sup["households_2026_jan1"])
    d_hh_w4 = float(es_sup["delta_hh_2021_2025"])
    comp_w4 = float(es_sup["cum_comp_total_2021_2024"])
    tx_w4 = float(es_sup["cum_tx_new_2021_2024"])
    d_hh_w5 = float(es_sup["delta_hh_2021_2026"])
    comp_w5 = float(es_sup["cum_comp_total_2021_2025"])
    tx_w5 = float(es_sup["cum_tx_new_2021_2025"])
    supply_es_benchmark = {
        "w4": {
            "delta_hh": d_hh_w4,
            "comp": comp_w4,
            "gap_comp": d_hh_w4 - comp_w4,
            "ratio_comp": float(es_sup["comp_to_delta_hh_21_25"]),
            "gap_pct_avg_hh": ((d_hh_w4 - comp_w4) / ((hh_21 + hh_25) / 2.0)) * 100.0,
            "tx_new": tx_w4,
            "gap_tx": d_hh_w4 - tx_w4,
            "ratio_tx": float(es_sup["new_tx_to_delta_hh_21_25"]),
        },
        "w5": {
            "delta_hh": d_hh_w5,
            "comp": comp_w5,
            "gap_comp": d_hh_w5 - comp_w5,
            "ratio_comp": float(es_sup["comp_to_delta_hh_21_26"]),
            "gap_pct_avg_hh": ((d_hh_w5 - comp_w5) / ((hh_21 + hh_26) / 2.0)) * 100.0,
            "tx_new": tx_w5,
            "gap_tx": d_hh_w5 - tx_w5,
            "ratio_tx": float(es_sup["new_tx_to_delta_hh_21_26"]),
        },
    }
    ss_reg = pd.read_csv(PROCESSED_DIR / "summary_regional_sectoral_shift_share.csv")
    coastal_geos = ["ES53", "ES70", "ES52", "ES62", "ES61", "ES"]
    coastal_ss = ss_reg[
        (ss_reg["scope"] == "EX_REAL_ESTATE_L")
        & (ss_reg["geo_code"].isin(coastal_geos))
        & (ss_reg["window"].isin(["2019-2024", "2019-2020_LOCKDOWN", "2022-2024_POST_REOPEN", "2000-2007"]))
    ][["geo_code", "region_name_en", "window", "mean_ann_realloc_pp", "mean_ann_total_pct"]].to_dict(orient="records")

    # 4. Explorer 4: IV models, weights, LORO, and H9 horse-race robustness
    mod = pd.read_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv")
    iv_stacked = mod[
        (mod["sample"] == "STACKED_REGIMES")
        & (mod["spec"].isin(["SPEC4_SHIFT_SHARE_2SLS", "SPEC5_TWFE_2SLS"]))
        & (mod["outcome_id"].isin(["PROD_TOTAL_CLV20_HR", "PROD_EX_L_CLV20_HR", "EMP_RATE_15_64_LFS", "EMP_RATE_15_64_NAT_LFS", "EMP_RATE_25_54_NAT_LFS", "REAL_WAGE_P50_EAES", "REAL_WAGE_P10_EAES", "RENT_IPC_041", "RENT_IPVA_TOTAL"]))
    ].to_dict(orient="records")
    loro = pd.read_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv")
    iv_weights = loro[loro["record_type"] == "COVARIANCE_WEIGHT"].to_dict(orient="records")
    iv_loro = loro[loro["record_type"] == "LORO_2SLS"].to_dict(orient="records")
    hr_rob = pd.read_csv(PROCESSED_DIR / "summary_rent_horserace_robustness.csv")
    hr_new = hr_rob[hr_rob["outcome_id"] == "IPVA_NEW_CONTRACT_21_24"].to_dict(orient="records")

    bundle = {
        "macro_series": macro_series,
        "pt_sensitivity": pt_sens,
        "shift_share_sensitivity": nss_recs,
        "catchup": catchup,
        "industries": ind_merged,
        "lease_factors": lease_rows,
        "supply_top9": sup_top,
        "supply_es_benchmark": supply_es_benchmark,
        "coastal_ss": coastal_ss,
        "iv_stacked": iv_stacked,
        "iv_weights": iv_weights,
        "iv_loro": iv_loro,
        "hr_new": hr_new,
    }
    return _clean_json(bundle), hashes


def _build_kpis(lang: str) -> list[dict[str, str]]:
    md = pd.read_csv(PROCESSED_DIR / "summary_macro_decomposition.csv")
    es19 = md[(md["geo_code"] == "ES") & (md["start_year"] == 2019) & (md["end_year"] == 2025)].iloc[0]
    sup = pd.read_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv").set_index("geo_code")
    comp_r = float(sup.loc["ES", "comp_to_delta_hh_21_25"])
    m10 = pd.read_csv(PROCESSED_DIR / "summary_h10_matched_2021_2024_scenarios.csv")
    w30 = float(m10[(m10["geo_code"] == "ES") & (m10["measure_code"] == "P50")]["new_minus_existing_30_pp"].iloc[0])
    loro = pd.read_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv")
    w1_wt = float(loro[(loro["record_type"] == "COVARIANCE_WEIGHT") & (loro["fe_spec"] == "PERIOD_FE_IV") & (loro["regime_subset"] == "2002-2007")]["omega_weight_pct"].iloc[0])
    pop_sh = float(es19["pop_accounting_share_of_gdp_pct"])

    if lang == "es":
        return [
            {"tone": "eu", "value": f"{pop_sh:.1f}%".replace(".", ","), "label": "Peso contable poblacional (2019–25)", "sub": "No causal · PIB/hab. +4,96% acum."},
            {"tone": "spain", "value": f"{comp_r:.2f}x".replace(".", ","), "label": "Vivienda terminada / Δ hogares", "sub": "374,6k vs. 981,5k (ISTAC/MIVAU, p)"},
            {"tone": "amber", "value": f"{w30:.2f} pp".replace("-", "−").replace(".", ","), "label": "Brecha nuevos vs. vigentes (P50)", "sub": "2021–24 modelizado (peso 30% alq.)"},
            {"tone": "teal", "value": f"{w1_wt:.1f}%".replace(".", ","), "label": "Peso Ola 1 en covarianza MC2E", "sub": "Sin 2002–07 la prod. gira a positivo"},
        ]
    return [
        {"tone": "eu", "value": f"{pop_sh:.1f}%", "label": "Pop. accounting share (2019–25)", "sub": "Not causal · GDP/cap +4.96% cum."},
        {"tone": "spain", "value": f"{comp_r:.2f}x", "label": "Completions per net household", "sub": "374.6k vs. 981.5k (ISTAC/MIVAU, p)"},
        {"tone": "amber", "value": f"{w30:.2f} pp".replace("-", "−"), "label": "New vs. existing lease wedge (P50)", "sub": "2021–24 modeled (30% rent weight)"},
        {"tone": "teal", "value": f"{w1_wt:.1f}%", "label": "Wave 1 share of IV covariance", "sub": "Excl. 2002–07 flips prod. positive"},
    ]


def build_site(out_dir: Path = DEFAULT_OUT_DIR) -> Path:
    """Build the complete bilingual static website into `out_dir`."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "assets").mkdir(parents=True, exist_ok=True)
    (out_dir / "data").mkdir(parents=True, exist_ok=True)

    # Copy static assets
    for src_file in STATIC_DIR.iterdir():
        if src_file.is_file():
            shutil.copy2(src_file, out_dir / "assets" / src_file.name)

    # Compile JSON data bundle & provenance manifest
    bundle, hashes = build_web_bundle()
    bundle_json = json.dumps(bundle, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    bundle_path = out_dir / "data" / "web_bundle.json"
    bundle_path.write_text(bundle_json, encoding="utf-8")

    manifest = {
        "project": "Inmigración Bajo la Lupa",
        "built_at_utc": datetime.now(UTC).isoformat(),
        "bundle_sha256": hashlib.sha256(bundle_json.encode("utf-8")).hexdigest(),
        "bundle_bytes": len(bundle_json.encode("utf-8")),
        "source_csv_sha256": hashes,
    }
    (out_dir / "data" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Setup Jinja2 environment
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )

    # Root auto-detect router
    (out_dir / "index.html").write_text(env.get_template("router.html").render(), encoding="utf-8")

    # Build EN and ES pages + copy figures
    report_dirs = {"en": REPORT_EN_DIR, "es": REPORT_ES_DIR}
    for lang in ("en", "es"):
        lang_dir = out_dir / lang
        fig_out = lang_dir / "figures"
        fig_out.mkdir(parents=True, exist_ok=True)
        fig_src = report_dirs[lang] / "figures"
        for fpath in fig_src.iterdir():
            if fpath.is_file() and fpath.suffix.lower() in (".svg", ".png"):
                shutil.copy2(fpath, fig_out / fpath.name)

        ui = UI_STRINGS[lang]
        # Render synthesis + chapters
        for idx, ch in enumerate(CHAPTER_DEFS):
            md_path = report_dirs[lang] / ch["md"][lang]
            body_html, toc = render_markdown_with_math(md_path.read_text(encoding="utf-8"), lang)
            prev_ch = CHAPTER_DEFS[idx - 1] if idx > 0 else None
            next_ch = CHAPTER_DEFS[idx + 1] if idx + 1 < len(CHAPTER_DEFS) else None

            if ch["key"] == "index":
                html = env.get_template("home.html").render(
                    lang=lang,
                    page_key="index",
                    page_file="index.html",
                    page_title=ui["nav_synthesis"],
                    ui=ui,
                    kpis=_build_kpis(lang),
                    body_html=body_html,
                )
            else:
                ch_titles = {
                    "phase1": ui["c1_title"],
                    "phase2": ui["c2_title"],
                    "phase3": ui["c3_title"],
                    "references": ui["c4_title"],
                    "index": ui["nav_synthesis"],
                }
                html = env.get_template("chapter.html").render(
                    lang=lang,
                    page_key=ch["key"],
                    page_file=ch["file"],
                    page_title=ch_titles[ch["key"]],
                    chapter_badge=ch["badge"][lang],
                    ui=ui,
                    body_html=body_html,
                    toc=toc,
                    prev_link={"file": prev_ch["file"], "title": ch_titles[prev_ch["key"]]} if prev_ch else None,
                    next_link={"file": next_ch["file"], "title": ch_titles[next_ch["key"]]} if next_ch else None,
                )
            (lang_dir / ch["file"]).write_text(html, encoding="utf-8")

        # Interactive explorers page
        exp_html = env.get_template("explorers.html").render(
            lang=lang,
            page_key="explorers",
            page_file="explorers.html",
            page_title=ui["nav_explorers"],
            ui=ui,
        )
        (lang_dir / "explorers.html").write_text(exp_html, encoding="utf-8")

    total_pages = 1 + 2 * (len(CHAPTER_DEFS) + 1)
    print(
        f"[Web] Built bilingual site at {out_dir} | bundle={manifest['bundle_bytes']:,} bytes | "
        f"pages={total_pages} | source CSVs={len(hashes)}"
    )
    return out_dir


def main() -> None:
    build_site()


if __name__ == "__main__":
    main()
