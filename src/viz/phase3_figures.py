"""Generate bilingual (EN/ES) publication-ready Phase 3 figures (`fig13`..`fig18`).

Figures saved to `report/en/figures/` and `report/es/figures/` (300 DPI PNG + SVG):
- `fig13_regional_migration_typology_and_naturalization` (H8)
- `fig14_regional_simpson_paradox_and_shift_share` (H8: equal slopes + 2020 coastal lockdown decomposition)
- `fig15_housing_bottleneck_vacancies_and_tourist_stock` (H9: ISTAC/MIVAU completions + vacancy vs HH + Wald/LOO)
- `fig16_regional_wages_and_rent_adjusted_purchasing_power` (H10: matched 2021-2024 scenarios + incremental rent penalty)
- `fig17_panel_fe_and_shift_share_iv_diagnostics` (H11: OLS/TWFE/Period-FE IV/matched TWFE-IV + first stage)
- `fig18_iv_regime_stability_and_twfe_iv` (H11: omega_t weights, LORO IV sign flip, TWFE-IV & AR weak-IV CIs)
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from src.config import (
    PROCESSED_DIR,
    REGIONAL_CLUSTER_LABELS,
)
from src.viz.theme import PALETTE, Lang, render_bilingual_figure

CLUSTER_COLORS: dict[str, str] = {
    "METRO_INDUSTRIAL_HUBS": PALETTE["eu"],
    "TOURISM_AGRO_COASTS_ISLANDS": PALETTE["accent_amber"],
    "AGING_INTERIOR_NORTHWEST": PALETTE["accent_teal"],
}

SHORT_LABELS: dict[str, dict[str, str]] = {
    "ES": {"en": "Spain", "es": "España"},
    "ES11": {"en": "Galicia", "es": "Galicia"},
    "ES12": {"en": "Asturias", "es": "Asturias"},
    "ES13": {"en": "Cantabria", "es": "Cantabria"},
    "ES21": {"en": "Basque C.", "es": "País Vasco"},
    "ES22": {"en": "Navarre", "es": "Navarra"},
    "ES23": {"en": "La Rioja", "es": "La Rioja"},
    "ES24": {"en": "Aragon", "es": "Aragón"},
    "ES30": {"en": "Madrid", "es": "Madrid"},
    "ES41": {"en": "Castile & León", "es": "Castilla y León"},
    "ES42": {"en": "C.-La Mancha", "es": "C.-La Mancha"},
    "ES43": {"en": "Extremadura", "es": "Extremadura"},
    "ES51": {"en": "Catalonia", "es": "Cataluña"},
    "ES52": {"en": "Valencia", "es": "C. Valenciana"},
    "ES53": {"en": "Balearics", "es": "Illes Balears"},
    "ES61": {"en": "Andalusia", "es": "Andalucía"},
    "ES62": {"en": "Murcia", "es": "Murcia"},
    "ES70": {"en": "Canarias", "es": "Canarias"},
}


def _fmt(val: float, lang: Lang, decimals: int = 1, signed: bool = False) -> str:
    s = f"{val:+.{decimals}f}" if signed else f"{val:.{decimals}f}"
    s = s.replace("-", "−")
    return s.replace(".", ",") if lang == "es" else s


def _add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(0.01, -0.02, text, fontsize=8.0, color="#52606D", ha="left", va="top")


# ---------------------------------------------------------------------------
# Figure 13: Regional migration typology & naturalization blindspots (H8)
# ---------------------------------------------------------------------------
def plot_fig13(lang: Lang) -> plt.Figure:
    typ = pd.read_csv(PROCESSED_DIR / "summary_regional_typology_2002_2025.csv")
    d17 = typ[typ["in_17_panel"]].copy()
    es = typ[typ["geo_code"] == "ES"].iloc[0]

    txt = {
        "en": {
            "suptitle": "Spain's Two-Speed Immigration Geography & Citizenship Blindspots (2024–2025)",
            "pa_title": "A. Foreign-Born Share vs. Real Hourly Productivity",
            "pa_x": "Foreign-born share of population, Jan 2025 (%)",
            "pa_y": "Real GVA per hour worked, 2024 (EUR CLV20/hr)",
            "pa_note": "Bubble size = 2025\nforeign-born residents",
            "pb_title": "B. Foreign-Born vs. Foreign-Citizen Share (2025)",
            "pb_x": "Share of resident population (%)",
            "pb_fb": "Foreign-born (birthplace)",
            "pb_fc": "Foreign citizen (passport)",
            "es_avg": f"Spain avg ({_fmt(es['fb_pct_2025'], 'en', 1)}% / €{_fmt(es['real_gva_hr_2024_clv20'], 'en', 1)})",
            "footer": "Sources: INE ECP Table 79274 (Jan 2025); Eurostat nama_10r_2gvagr & nama_10r_2emhrw (2024). Autonomous cities (Ceuta, Melilla) excluded from 17-CCAA chart.",
        },
        "es": {
            "suptitle": "Geografía migratoria a dos velocidades y brecha de nacionalización en España (2024–2025)",
            "pa_title": "A. Peso nacido en el extranjero frente a productividad/hora",
            "pa_x": "Población nacida en el extranjero, ene. 2025 (%)",
            "pa_y": "VAB real por hora trabajada, 2024 (EUR CLV20/h)",
            "pa_note": "Tamaño = residentes\nnacidos fuera (2025)",
            "pb_title": "B. Nacidos en el extranjero frente a nacionalidad extranjera (2025)",
            "pb_x": "Porcentaje de la población residente (%)",
            "pb_fb": "Nacido en el extranjero",
            "pb_fc": "Nacionalidad extranjera",
            "es_avg": f"Media España ({_fmt(es['fb_pct_2025'], 'es', 1)}% / {_fmt(es['real_gva_hr_2024_clv20'], 'es', 1)} €)",
            "footer": "Fuentes: INE ECP Tabla 79274 (ene. 2025); Eurostat nama_10r_2gvagr y nama_10r_2emhrw (2024). Ciudades autónomas (Ceuta y Melilla) excluidas del gráfico de 17 CCAA.",
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.7), gridspec_kw={"width_ratios": [1.08, 1.0]})
    fig.suptitle(txt["suptitle"], fontsize=14.5, fontweight="bold", y=1.01)

    # Panel A
    ax1.axvline(es["fb_pct_2025"], color="#9AA5B1", linestyle="--", linewidth=1.0, zorder=1)
    ax1.axhline(es["real_gva_hr_2024_clv20"], color="#9AA5B1", linestyle="--", linewidth=1.0, zorder=1)
    offsets_a: dict[str, tuple[float, float, str]] = {
        "ES21": (0.55, 0.25, "left"), "ES30": (-0.65, 1.05, "right"), "ES22": (0.45, 0.35, "left"),
        "ES51": (1.05, -0.05, "left"), "ES53": (0.0, -0.95, "center"), "ES23": (0.45, 0.25, "left"),
        "ES13": (0.45, 0.25, "left"), "ES24": (0.45, -0.55, "left"), "ES11": (-0.15, 0.72, "left"),
        "ES41": (-0.55, -0.15, "right"), "ES12": (-0.35, -0.95, "center"), "ES52": (0.0, -1.05, "center"),
        "ES42": (0.55, -0.35, "left"), "ES70": (0.62, -0.15, "left"), "ES61": (0.65, -0.45, "left"),
        "ES62": (0.55, -0.15, "left"), "ES43": (0.45, 0.05, "left"),
    }
    for _, row in d17.iterrows():
        c = CLUSTER_COLORS[row["cluster"]]
        size = max(45.0, float(row["pop_fb_2025"]) / 2800.0)
        ax1.scatter(row["fb_pct_2025"], row["real_gva_hr_2024_clv20"], s=size, color=c, alpha=0.80, edgecolors="white", linewidth=1.0, zorder=3)
        dx, dy, ha = offsets_a.get(row["geo_code"], (0.4, 0.2, "left"))
        ax1.text(row["fb_pct_2025"] + dx, row["real_gva_hr_2024_clv20"] + dy, SHORT_LABELS[row["geo_code"]][lang], fontsize=8.0, color="#1F2933", ha=ha, va="center", zorder=4)

    ax1.text(29.3, es["real_gva_hr_2024_clv20"] + 0.28, txt["es_avg"], fontsize=7.8, color="#52606D", ha="right")
    ax1.set_title(txt["pa_title"], loc="left", pad=10)
    ax1.set_xlabel(txt["pa_x"])
    ax1.set_ylabel(txt["pa_y"])
    ax1.set_xlim(4.0, 31.2)
    ax1.set_ylim(27.5, 43.2)
    handles_a = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=col, markersize=8.5, label=REGIONAL_CLUSTER_LABELS[k][lang])
        for k, col in CLUSTER_COLORS.items()
    ]
    ax1.legend(handles=handles_a, loc="upper left", fontsize=8.3)
    ax1.text(0.97, 0.05, txt["pa_note"], transform=ax1.transAxes, fontsize=7.6, color="#52606D", ha="right", va="bottom", bbox={"facecolor": "#F8FAFC", "edgecolor": "#D9E2EC", "boxstyle": "round,pad=0.35"})

    # Panel B: Dumbbell sorted by foreign-born %
    d_ord = d17.sort_values("fb_pct_2025", ascending=True).reset_index(drop=True)
    y_pos = np.arange(len(d_ord))
    for i, row in d_ord.iterrows():
        c = CLUSTER_COLORS[row["cluster"]]
        ax2.plot([row["fcit_pct_2025"], row["fb_pct_2025"]], [i, i], color=c, linewidth=2.4, alpha=0.65, zorder=2)
        ax2.scatter(row["fcit_pct_2025"], i, color="white", edgecolors=c, linewidth=1.8, s=55, zorder=3)
        ax2.scatter(row["fb_pct_2025"], i, color=c, s=62, zorder=4)
        gap = row["naturalization_blindspot_2025_pp"]
        ax2.text(row["fb_pct_2025"] + 0.55, i, f"+{_fmt(gap, lang, 1)} pp", fontsize=7.5, color="#3E4C59", va="center")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([SHORT_LABELS[g][lang] for g in d_ord["geo_code"]], fontsize=8.8)
    ax2.set_xlim(2.5, 34.0)
    ax2.set_title(txt["pb_title"], loc="left", pad=10)
    ax2.set_xlabel(txt["pb_x"])
    leg_b = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor="#334E68", markeredgewidth=1.8, markersize=7.5, label=txt["pb_fc"]),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#334E68", markersize=7.5, label=txt["pb_fb"]),
    ]
    ax2.legend(handles=leg_b, loc="lower right", fontsize=8.5)
    ax2.grid(axis="y", visible=False)

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    _add_footer(fig, txt["footer"])
    return fig


# ---------------------------------------------------------------------------
# Figure 14: Equal-slopes test & 2020 coastal lockdown decomposition (H8)
# ---------------------------------------------------------------------------
def plot_fig14(lang: Lang) -> plt.Figure:
    typ = pd.read_csv(PROCESSED_DIR / "summary_regional_typology_2002_2025.csv")
    simp = pd.read_csv(PROCESSED_DIR / "summary_regional_simpson_audit.csv")
    ss = pd.read_csv(PROCESSED_DIR / "summary_regional_sectoral_shift_share.csv")
    d17 = typ[typ["in_17_panel"]].copy()

    pooled = simp[(simp["test_id"] == "CHANGE_19_24_INFLOW_VS_GVA_EXL_HR_GR") & (simp["specification"] == "POOLED_OLS_17CCAA")].iloc[0]
    fe_hc3 = simp[(simp["test_id"] == "CHANGE_19_24_INFLOW_VS_GVA_EXL_HR_GR") & (simp["specification"] == "CLUSTER_FE_BASELINE_HC3")].iloc[0]
    eq_f = simp[(simp["test_id"] == "CHANGE_19_24_INFLOW_VS_GVA_EXL_HR_GR") & (simp["specification"] == "EQUAL_SLOPES_F_TEST")].iloc[0]
    gdp_avg = simp[(simp["test_id"] == "CHANGE_19_24_INFLOW_VS_GDP_PC_ANN_AVG_GR") & (simp["specification"] == "POOLED_OLS_17CCAA")].iloc[0]

    txt = {
        "en": {
            "suptitle": "No Productivity-Growth Simpson's Paradox — and the 2020 Lockdown Illusion in Coastal Reallocation",
            "pa_title": "A. 2019–2024 Inflow vs. Ex-Real-Estate Productivity Growth",
            "pa_x": "Foreign-born inflow, 2019–2024 (% of 2019 pop)",
            "pa_y": "Annualized real GVA ex-L / hour growth (%/yr)",
            "pa_box": (
                f"Pooled OLS: β = {_fmt(pooled['slope'], 'en', 3, True)} (p = {_fmt(pooled['p_value'], 'en', 2)})\n"
                f"Typology FE (HC3): β = {_fmt(fe_hc3['slope'], 'en', 3, True)} (p = {_fmt(fe_hc3['p_value'], 'en', 2)})\n"
                f"Equal-slopes F = {_fmt(eq_f['f_stat'], 'en', 2)} (p = {_fmt(eq_f['p_value'], 'en', 2)})\n"
                f"GDP/cap (ann.-avg pop): β = {_fmt(gdp_avg['slope'], 'en', 3, True)} (p = {_fmt(gdp_avg['p_value'], 'en', 3)})"
            ),
            "pb_title": "B. Coastal Reallocation: 2020 Lockdown Spike vs. 2022–2024",
            "pb_x": "Annualized reallocation contribution to GVA/hr (pp/yr)",
            "w1": "Wave 1 (2000–2007)",
            "w2": "Headline 2019–2024 (incl. 2020)",
            "post": "Post-reopening (2022–2024)",
            "lock_note": "2019→2020 lockdown alone:\nBalearics +2.47 pp | Canarias +2.78 pp\nAndalusia +1.78 | Valencia +1.45 | Murcia +1.30",
            "footer": "Sources: Eurostat nama_10r_3gva (CP/PYP) & nama_10r_2emhrw; INE ECP 79274. Researcher-defined regional typologies. Annual PYP chained decomposition across 9 non-real-estate NACE A*10 sectors.",
        },
        "es": {
            "suptitle": "Sin paradoja de Simpson en productividad — y el espejismo de 2020 en la reasignación costera",
            "pa_title": "A. Flujo 2019–2024 frente a productividad sin inmobiliarias (L)",
            "pa_x": "Aumento nacido en el extranjero, 2019–2024 (% pob. 2019)",
            "pa_y": "Crecimiento anual VAB real sin L / hora (%/año)",
            "pa_box": (
                f"MCO agrupado: β = {_fmt(pooled['slope'], 'es', 3, True)} (p = {_fmt(pooled['p_value'], 'es', 2)})\n"
                f"EF tipología (HC3): β = {_fmt(fe_hc3['slope'], 'es', 3, True)} (p = {_fmt(fe_hc3['p_value'], 'es', 2)})\n"
                f"Test igualdad pend. F = {_fmt(eq_f['f_stat'], 'es', 2)} (p = {_fmt(eq_f['p_value'], 'es', 2)})\n"
                f"PIB/hab. (pob. media): β = {_fmt(gdp_avg['slope'], 'es', 3, True)} (p = {_fmt(gdp_avg['p_value'], 'es', 3)})"
            ),
            "pb_title": "B. Reasignación costera: pico de 2020 frente a 2022–2024",
            "pb_x": "Contribución anualizada de la reasignación (pp/año)",
            "w1": "Ola 1 (2000–2007)",
            "w2": "Titular 2019–2024 (incl. 2020)",
            "post": "Posreapertura (2022–2024)",
            "lock_note": "Solo transición 2019→2020:\nBalears +2,47 pp | Canarias +2,78 pp\nAndalucía +1,78 | Valencia +1,45 | Murcia +1,30",
            "footer": "Fuentes: Eurostat nama_10r_3gva (CP/PYP) y nama_10r_2emhrw; INE ECP 79274. Tipologías regionales definidas por el análisis. Descomposición anual PYP en 9 sectores NACE A*10 (sin L).",
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.6), gridspec_kw={"width_ratios": [1.02, 1.08]})
    fig.suptitle(txt["suptitle"], fontsize=13.5, fontweight="bold", y=1.01)

    ax1.axhline(0, color="#9AA5B1", linestyle=":", linewidth=1.0)
    xs = np.linspace(1.0, 7.6, 50)
    ax1.plot(xs, pooled["intercept"] + pooled["slope"] * xs, color="#334E68", linestyle="--", linewidth=1.8, label="OLS" if lang == "en" else "MCO")

    for cl, col in CLUSTER_COLORS.items():
        sub_c = d17[d17["cluster"] == cl]
        fit = simp[(simp["test_id"] == "CHANGE_19_24_INFLOW_VS_GVA_EXL_HR_GR") & (simp["specification"] == f"WITHIN_{cl}")].iloc[0]
        xc = np.linspace(sub_c["fb_inflow_19_24_pct_pop19"].min(), sub_c["fb_inflow_19_24_pct_pop19"].max(), 20)
        ax1.plot(xc, fit["intercept"] + fit["slope"] * xc, color=col, linewidth=1.8, alpha=0.75)
        ax1.scatter(sub_c["fb_inflow_19_24_pct_pop19"], sub_c["ann_gva_exl_hr_19_24"], color=col, s=75, edgecolors="white", linewidth=0.9, zorder=4, label=REGIONAL_CLUSTER_LABELS[cl][lang])

    offsets = {
        "ES11": (0.12, -0.05), "ES23": (0.12, 0.03), "ES53": (-0.12, 0.06), "ES13": (0.12, 0.02),
        "ES52": (0.08, 0.08), "ES21": (0.12, -0.03), "ES41": (0.12, 0.01), "ES62": (0.12, -0.04),
        "ES51": (-0.12, 0.06), "ES30": (-0.12, -0.06), "ES70": (0.12, -0.05), "ES61": (0.12, -0.05),
        "ES42": (0.12, -0.02), "ES12": (-0.12, -0.04), "ES24": (0.12, -0.04), "ES22": (-0.14, 0.0),
        "ES43": (0.12, -0.02),
    }
    for _, row in d17.iterrows():
        dx, dy = offsets.get(row["geo_code"], (0.1, 0.02))
        ha = "right" if dx < 0 else "left"
        ax1.text(row["fb_inflow_19_24_pct_pop19"] + dx, row["ann_gva_exl_hr_19_24"] + dy, SHORT_LABELS[row["geo_code"]][lang], fontsize=7.5, ha=ha, va="center", color="#1F2933")

    ax1.set_title(txt["pa_title"], loc="left", pad=10)
    ax1.set_xlabel(txt["pa_x"])
    ax1.set_ylabel(txt["pa_y"])
    ax1.set_xlim(0.9, 7.9)
    ax1.set_ylim(-0.55, 1.44)
    ax1.legend(loc="upper left", fontsize=7.5)
    ax1.text(0.97, 0.04, txt["pa_box"], transform=ax1.transAxes, fontsize=7.6, ha="right", va="bottom", bbox={"facecolor": "#F8FAFC", "edgecolor": "#CBD2D9", "boxstyle": "round,pad=0.38"})

    # Panel B: 3-period comparison exposing 2020 lockdown illusion across all 5 coastal regions
    focus_geos = ["ES53", "ES70", "ES52", "ES62", "ES61", "ES", "ES30", "ES51", "ES21"]
    ssp = ss[
        (ss["scope"] == "EX_REAL_ESTATE_L")
        & (ss["geo_code"].isin(focus_geos))
        & (ss["window"].isin(["2000-2007", "2019-2024", "2022-2024_POST_REOPEN"]))
    ].pivot(index="geo_code", columns="window", values="mean_ann_realloc_pp").loc[focus_geos[::-1]]

    ypos = np.arange(len(ssp))
    bh = 0.26
    ax2.axvline(0, color="#1F2933", linewidth=1.1)
    ax2.axhline(3.5, color="#CBD2D9", linestyle="--", linewidth=0.9)
    ax2.barh(ypos + bh, ssp["2000-2007"], height=bh, color="#7A8B99", label=txt["w1"])
    ax2.barh(ypos, ssp["2019-2024"], height=bh, color=PALETTE["accent_teal"], label=txt["w2"])
    ax2.barh(ypos - bh, ssp["2022-2024_POST_REOPEN"], height=bh, color=PALETTE["spain"], label=txt["post"])

    # Value labels for 2022-2024 coastal negatives
    for i, (g, row) in enumerate(ssp.iterrows()):
        v_post = row["2022-2024_POST_REOPEN"]
        if g in ("ES53", "ES70", "ES52", "ES62", "ES61"):
            ax2.text(min(v_post, 0.0) - 0.015, i - bh, _fmt(v_post, lang, 2, True), fontsize=7.0, color=PALETTE["spain"], ha="right", va="center", fontweight="bold")

    ax2.set_yticks(ypos)
    ax2.set_yticklabels([SHORT_LABELS[g][lang] for g in ssp.index], fontsize=8.8)
    ax2.set_xlim(-0.78, 0.44)
    ax2.set_title(txt["pb_title"], loc="left", pad=10)
    ax2.set_xlabel(txt["pb_x"])
    ax2.legend(loc="lower left", fontsize=7.9)
    ax2.text(0.98, 0.04, txt["lock_note"], transform=ax2.transAxes, fontsize=7.3, ha="right", va="bottom", bbox={"facecolor": "#FEF2F2", "edgecolor": "#DC2626", "boxstyle": "round,pad=0.36"})
    ax2.grid(axis="y", visible=False)

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    _add_footer(fig, txt["footer"])
    return fig


# ---------------------------------------------------------------------------
# Figure 15: ISTAC physical completions, vacancy vs HH, and rent horse-race (H9)
# ---------------------------------------------------------------------------
def plot_fig15(lang: Lang) -> plt.Figure:
    sup = pd.read_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv")
    vac = pd.read_csv(PROCESSED_DIR / "summary_census2021_vacancy_mismatch.csv")
    cor = pd.read_csv(PROCESSED_DIR / "summary_vacancy_correlations.csv")
    rob = pd.read_csv(PROCESSED_DIR / "summary_rent_horserace_robustness.csv")
    bde = pd.read_csv(PROCESSED_DIR / "summary_bde_permits_starts.csv")

    p06 = round(bde.loc[bde["year"] == 2006, "permits_new_es"].iloc[0] / 1000)
    p20 = round(bde.loc[bde["year"] == 2020, "permits_new_es"].iloc[0] / 1000)
    p25 = round(bde.loc[bde["year"] == 2025, "permits_new_es"].iloc[0] / 1000)
    es_sup = sup[sup["geo_code"] == "ES"].iloc[0]

    r_vac_hh = cor[(cor["x_var"] == "vacant_share_pct") & (cor["y_var"] == "hh_growth_21_25_pct")].iloc[0]
    r_vac_new = cor[(cor["x_var"] == "vacant_share_pct") & (cor["y_var"] == "ipva_new_contract_21_24_pct")].iloc[0]
    wald_new = rob[(rob["check_type"] == "WALD_EQUAL_STD_BETA") & (rob["outcome_id"] == "IPVA_NEW_CONTRACT_21_24")].iloc[0]
    loo_bal = rob[(rob["check_type"] == "LOO_REGION_HORSE_RACE") & (rob["dropped_geo"] == "ES53")].iloc[0]
    loo_can = rob[(rob["check_type"] == "LOO_REGION_HORSE_RACE") & (rob["dropped_geo"] == "ES70")].iloc[0]

    txt = {
        "en": {
            "suptitle": "Physical Housing Completions Deficit, Vacancy Geography & Fragile Rent Horse-Race",
            "pa_title": "A. Net Households vs. Physical Completions (ISTAC/MIVAU)",
            "pa_x": "Thousands (2021–2024/25 cumulative)",
            "pa_hh": "Net households added (Jan 2021–Jan 2025, p)",
            "pa_comp": "Physical completions (2021–2024)",
            "pa_box": (
                f"Spain completions/ΔHH: {_fmt(es_sup['comp_to_delta_hh_21_25'], 'en', 2)}x\n"
                f"(2022–25/26: {_fmt(es_sup['comp_to_delta_hh_22_26'], 'en', 2)}x | sales: 0.48x)\n"
                f"BdE permits: {p06}k (2006) → {p20}k\n"
                f"(2020 COVID) → {p25}k (2025)"
            ),
            "pb_title": "B. 2021 Census Vacancies vs. Actual Household Growth",
            "pb_x": "Zero/minimal electricity share, 2021 (%)",
            "pb_y": "Net household growth, 2021–2025 (%)",
            "pb_box": (
                f"3.83M dwellings (14.4%)\n"
                f"vs ΔHH: r = {_fmt(r_vac_hh['pearson_r'], 'en', 2)} (p = {_fmt(r_vac_hh['pearson_p'], 'en', 2)})\n"
                f"vs New rents: r = {_fmt(r_vac_new['pearson_r'], 'en', 2, True)} (p = {_fmt(r_vac_new['pearson_p'], 'en', 2)})"
            ),
            "pc_title": "C. New-Lease Rents vs. Inflows & 2021 Tourist Stock",
            "pc_x": "Foreign-born inflow, 2021–2024 (% pop. 2021)",
            "pc_y": "New-contract rent growth, 2021–2024 (%)",
            "pc_cb": "Tourist dwellings (% stock, 2021 M02/M08)",
            "pc_box": (
                f"Wald β_mig = β_tour: p = {_fmt(wald_new['wald_equal_p'], 'en', 2)}\n"
                f"(cannot rank mechanisms)\n"
                f"LOO tour p: ex-Bal={_fmt(loo_bal['tour_p_hc3'], 'en', 2)}, ex-Can={_fmt(loo_can['tour_p_hc3'], 'en', 2)}"
            ),
            "footer": "Sources: ISTAC/MIVAU E25004A_000001 (reconciles 0-diff vs BdE SI_1_5.17); INE ECP 60131 & 79274 (p); Census 2021 tpx=59531 (electricity proxy only); IPVA 59004 (N=15, ex-ES21/22); INE 39365.",
        },
        "es": {
            "suptitle": "Déficit de vivienda terminada, geografía de vacías y fragilidad del cruce de alquileres",
            "pa_title": "A. Nuevos hogares frente a vivienda terminada (ISTAC/MIVAU)",
            "pa_x": "Miles (acumulado 2021–2024/25)",
            "pa_hh": "Hogares netos creados (ene. 2021–ene. 2025, p)",
            "pa_comp": "Viviendas terminadas (2021–2024)",
            "pa_box": (
                f"España terminadas/Δhog.: {_fmt(es_sup['comp_to_delta_hh_21_25'], 'es', 2)}x\n"
                f"(2022–25/26: {_fmt(es_sup['comp_to_delta_hh_22_26'], 'es', 2)}x | ventas: 0,48x)\n"
                f"Visados BdE: {p06}k (2006) → {p20}k\n"
                f"(COVID 2020) → {p25}k (2025)"
            ),
            "pb_title": "B. Vacías (Censo 2021) frente a crecimiento real de hogares",
            "pb_x": "Viviendas sin/bajo consumo eléctrico, 2021 (%)",
            "pb_y": "Crecimiento neto de hogares, 2021–2025 (%)",
            "pb_box": (
                f"3,83 M viviendas (14,4%)\n"
                f"vs Δhog.: r = {_fmt(r_vac_hh['pearson_r'], 'es', 2)} (p = {_fmt(r_vac_hh['pearson_p'], 'es', 2)})\n"
                f"vs nuevos alq.: r = {_fmt(r_vac_new['pearson_r'], 'es', 2, True)} (p = {_fmt(r_vac_new['pearson_p'], 'es', 2)})"
            ),
            "pc_title": "C. Nuevos alquileres frente a flujos y viv. turística 2021",
            "pc_x": "Aumento nacido fuera, 2021–2024 (% pob. 2021)",
            "pc_y": "Alquiler en nuevos contratos, 2021–2024 (%)",
            "pc_cb": "Viviendas turísticas (% parque, 2021 M02/M08)",
            "pc_box": (
                f"Wald β_mig = β_tur: p = {_fmt(wald_new['wald_equal_p'], 'es', 2)}\n"
                f"(no permite ordenar factores)\n"
                f"LOO p_tur: sin Bal={_fmt(loo_bal['tour_p_hc3'], 'es', 2)}, sin Can={_fmt(loo_can['tour_p_hc3'], 'es', 2)}"
            ),
            "footer": "Fuentes: ISTAC/MIVAU E25004A_000001 (dif. 0 con BdE SI_1_5.17); INE ECP 60131 y 79274 (p); Censo 2021 tpx=59531 (proxy eléctrico); IPVA 59004 (N=15, sin PV/NA); INE 39365.",
        },
    }[lang]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(17.2, 6.1), gridspec_kw={"width_ratios": [1.06, 1.0, 1.15]})
    fig.suptitle(txt["suptitle"], fontsize=14.0, fontweight="bold", y=1.02)

    # Panel A: top 9 CCAA by delta_hh vs physical completions
    s17 = sup[sup["in_17_panel"]].sort_values("delta_hh_2021_2025", ascending=False).head(9).sort_values("delta_hh_2021_2025", ascending=True)
    y = np.arange(len(s17))
    h = 0.36
    ax1.barh(y + h / 2, s17["delta_hh_2021_2025"] / 1000.0, height=h, color=PALETTE["eu"], label=txt["pa_hh"])
    ax1.barh(y - h / 2, s17["cum_comp_total_2021_2024"] / 1000.0, height=h, color=PALETTE["spain"], label=txt["pa_comp"])
    for i, (_, row) in enumerate(s17.iterrows()):
        ax1.text(row["delta_hh_2021_2025"] / 1000.0 + 3.0, i + h / 2, f"{_fmt(row['comp_to_delta_hh_21_25'], lang, 2)}x", fontsize=7.3, color="#334E68", va="center", fontweight="bold")
    ax1.set_yticks(y)
    ax1.set_yticklabels([SHORT_LABELS[g][lang] for g in s17["geo_code"]], fontsize=8.4)
    ax1.set_xlim(0, 220)
    ax1.set_title(txt["pa_title"], loc="left", pad=10, fontsize=10.6)
    ax1.set_xlabel(txt["pa_x"])
    ax1.legend(loc="lower right", fontsize=7.5)
    ax1.text(0.97, 0.30, txt["pa_box"], transform=ax1.transAxes, fontsize=7.4, ha="right", va="bottom", bbox={"facecolor": "#F8FAFC", "edgecolor": "#CBD2D9", "boxstyle": "round,pad=0.35"})
    ax1.grid(axis="y", visible=False)

    # Panel B: Vacancy vs actual 2021-2025 household growth (%)
    v17 = vac[vac["in_17_panel"]].copy()
    for cl, col in CLUSTER_COLORS.items():
        sc = v17[v17["cluster"] == cl]
        ax2.scatter(sc["vacant_share_pct"], sc["hh_growth_21_25_pct"], color=col, s=68, edgecolors="white", linewidth=0.9, zorder=3)
    m_v, b_v = np.polyfit(v17["vacant_share_pct"], v17["hh_growth_21_25_pct"], 1)
    xv = np.linspace(5.5, 30.0, 40)
    ax2.plot(xv, b_v + m_v * xv, color="#52606D", linestyle="--", linewidth=1.4, zorder=2)
    off_b = {
        "ES30": (0.6, 0.15), "ES21": (0.6, -0.15), "ES51": (0.6, 0.15), "ES52": (0.5, 0.25),
        "ES53": (0.5, 0.15), "ES11": (-0.6, 0.30), "ES42": (0.5, 0.15), "ES41": (0.5, -0.15),
        "ES70": (0.5, 0.18), "ES43": (0.5, -0.15), "ES61": (0.5, -0.22), "ES22": (0.5, 0.20),
        "ES62": (0.5, 0.20), "ES12": (0.5, -0.15),
    }
    for _, row in v17.iterrows():
        if row["geo_code"] in off_b:
            dx, dy = off_b[row["geo_code"]]
            ha = "right" if dx < 0 else "left"
            ax2.text(row["vacant_share_pct"] + dx, row["hh_growth_21_25_pct"] + dy, SHORT_LABELS[row["geo_code"]][lang], fontsize=7.3, ha=ha, va="center", color="#1F2933")
    ax2.set_title(txt["pb_title"], loc="left", pad=10, fontsize=10.6)
    ax2.set_xlabel(txt["pb_x"])
    ax2.set_ylabel(txt["pb_y"])
    ax2.set_xlim(4.8, 31.2)
    ax2.set_ylim(0.5, 9.2)
    ax2.text(0.97, 0.94, txt["pb_box"], transform=ax2.transAxes, fontsize=7.6, ha="right", va="top", bbox={"facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "boxstyle": "round,pad=0.35"})

    # Panel C: New-lease rent growth vs inflows, colored by 2021 tourist-dwelling stock share
    v15 = v17.dropna(subset=["ipva_new_contract_21_24_pct", "fb_inflow_21_24_pct", "tourist_dw_pct_stock_2021"]).copy()
    sc3 = ax3.scatter(
        v15["fb_inflow_21_24_pct"],
        v15["ipva_new_contract_21_24_pct"],
        c=v15["tourist_dw_pct_stock_2021"],
        s=70 + v15["tourist_dw_pct_stock_2021"] * 50,
        cmap="YlOrRd",
        vmin=0.0,
        vmax=5.2,
        edgecolors="#334E68",
        linewidth=0.8,
        zorder=3,
    )
    m_c, b_c = np.polyfit(v15["fb_inflow_21_24_pct"], v15["ipva_new_contract_21_24_pct"], 1)
    xc = np.linspace(0.7, 6.2, 40)
    ax3.plot(xc, b_c + m_c * xc, color="#52606D", linestyle="--", linewidth=1.4, zorder=2)
    off_c = {
        "ES52": (-0.20, -0.82), "ES53": (-0.28, 0.55), "ES70": (0.28, 0.65),
        "ES13": (-0.08, 0.72), "ES11": (-0.18, 0.25), "ES30": (0.16, 0.35),
        "ES51": (0.16, -0.65), "ES41": (0.14, -0.50), "ES43": (0.14, 0.28),
        "ES62": (0.14, -0.45), "ES61": (-0.14, -0.55),
    }
    for _, row in v15.iterrows():
        if row["geo_code"] in off_c:
            dx, dy = off_c[row["geo_code"]]
            ha = "right" if dx < 0 else "left"
            ax3.text(row["fb_inflow_21_24_pct"] + dx, row["ipva_new_contract_21_24_pct"] + dy, SHORT_LABELS[row["geo_code"]][lang], fontsize=7.4, ha=ha, va="center", color="#1F2933")
    cb = fig.colorbar(sc3, ax=ax3, pad=0.02, shrink=0.88)
    cb.set_label(txt["pc_cb"], fontsize=8.2)
    ax3.set_title(txt["pc_title"], loc="left", pad=10, fontsize=10.6)
    ax3.set_xlabel(txt["pc_x"])
    ax3.set_ylabel(txt["pc_y"])
    ax3.set_xlim(0.5, 6.5)
    ax3.set_ylim(13.5, 27.8)
    ax3.text(0.04, 0.94, txt["pc_box"], transform=ax3.transAxes, fontsize=7.4, ha="left", va="top", bbox={"facecolor": "#FEF2F2", "edgecolor": "#DC2626", "boxstyle": "round,pad=0.35"})

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    _add_footer(fig, txt["footer"])
    return fig


# ---------------------------------------------------------------------------
# Figure 16: Matched 2021-2024 modeled purchasing-power scenarios (H10)
# ---------------------------------------------------------------------------
def plot_fig16(lang: Lang) -> plt.Figure:
    m10 = pd.read_csv(PROCESSED_DIR / "summary_h10_matched_2021_2024_scenarios.csv")
    dfp = m10[m10["measure_code"] == "P50"].sort_values("new_30_pct", ascending=True).reset_index(drop=True)
    es = dfp[dfp["geo_code"] == "ES"].iloc[0]

    txt = {
        "en": {
            "suptitle": "Modeled 2021–2024 Purchasing-Power Scenarios: Matched Contract Regimes (Median Earnings P50)",
            "pa_title": "A. Existing vs. All vs. New Contracts (30% Rent Weight)",
            "pa_x": "Modeled real P50 earnings change, 2021–2024 (%)",
            "pb_title": "B. Incremental New-Rent Penalty vs. General CPI",
            "pb_x": "Additional exposure: g(New-lease basket) − g(General CPI) (pp)",
            "cpi": "General regional CPI",
            "ex30": "Existing contracts (30%)",
            "all30": "All contracts (30%)",
            "new30": "New contracts (30%)",
            "p30": "30% rent weight",
            "p40": "40% rent weight",
            "pa_note": f"Spain New − Existing:\n{_fmt(es['new_minus_existing_30_pp'], 'en', 2, True)} pp (30% weight)\n{_fmt(es['new_minus_existing_40_pp'], 'en', 2, True)} pp (40% weight)",
            "pb_note": "Andalusia's −5.57% reflects\n−4.80% CPI wage drop + −0.77 pp\nrent penalty; Valencia & Balearics\nface the largest rent penalties.",
            "footer": "Sources: INE EAES 28191 (workforce P50 gross annual earnings; excludes agriculture & domestic work), IPC 76137, and IPVA 59004 (15 common-regime CCAA; ex-ES21/ES22). Modeled scenarios — not observed new-tenant incomes.",
        },
        "es": {
            "suptitle": "Escenarios modelizados de poder adquisitivo (2021–2024): contratos comparables (Mediana P50)",
            "pa_title": "A. Vigentes frente a todos y nuevos contratos (peso 30%)",
            "pa_x": "Variación real modelizada P50, 2021–2024 (%)",
            "pb_title": "B. Penalización adicional del nuevo alquiler frente al IPC",
            "pb_x": "Exposición adicional: g(cesta nuevos) − g(IPC general) (pp)",
            "cpi": "IPC general regional",
            "ex30": "Contratos existentes (30%)",
            "all30": "Todos los contratos (30%)",
            "new30": "Nuevos contratos (30%)",
            "p30": "Peso alquiler 30%",
            "p40": "Peso alquiler 40%",
            "pa_note": f"España Nuevos − Vigentes:\n{_fmt(es['new_minus_existing_30_pp'], 'es', 2, True)} pp (peso 30%)\n{_fmt(es['new_minus_existing_40_pp'], 'es', 2, True)} pp (peso 40%)",
            "pb_note": "El −5,57% de Andalucía combina\n−4,80% salarial (IPC) y −0,77 pp\nde alquiler; C. Val. y Balears sufren\nla mayor penalización de alquiler.",
            "footer": "Fuentes: INE EAES 28191 (mediana anual bruta; excluye agricultura y hogar), IPC 76137 e IPVA 59004 (15 CCAA régimen común; sin PV/NA). Escenarios modelizados — no ingresos observados de nuevos inquilinos.",
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.9), sharey=True, gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.suptitle(txt["suptitle"], fontsize=13.7, fontweight="bold", y=1.01)
    y = np.arange(len(dfp))

    # Panel A: matched 2021-2024 Existing vs All vs New vs CPI
    ax1.axvline(0, color="#334E68", linewidth=1.0)
    for i, row in dfp.iterrows():
        col_line = PALETTE["spain"] if row["geo_code"] == "ES" else "#9AA5B1"
        ax1.plot([row["new_30_pct"], row["existing_30_pct"]], [i, i], color=col_line, linewidth=2.4, zorder=2)
        ax1.scatter(row["existing_30_pct"], i, color=PALETTE["accent_teal"], s=60, zorder=3)
        ax1.scatter(row["all_30_pct"], i, color="#7A8B99", marker="s", s=38, zorder=3)
        ax1.scatter(row["real_reg_cpi_pct"], i, color=PALETTE["eu"], marker="|", s=110, linewidth=2.0, zorder=4)
        ax1.scatter(row["new_30_pct"], i, color=PALETTE["spain"], s=66, zorder=5)
        if row["geo_code"] in ("ES", "ES52", "ES53", "ES61", "ES30"):
            ax1.text(row["existing_30_pct"] + 0.16, i, f"{_fmt(row['new_minus_existing_30_pp'], lang, 1)} pp", fontsize=7.0, color="#52606D", va="center")
    ax1.set_yticks(y)
    ax1.set_yticklabels([SHORT_LABELS[g][lang] for g in dfp["geo_code"]], fontsize=8.8)
    ax1.set_xlim(-6.2, 6.7)
    ax1.set_title(txt["pa_title"], loc="left", pad=10)
    ax1.set_xlabel(txt["pa_x"])
    ax1.text(0.98, 0.05, txt["pa_note"], transform=ax1.transAxes, fontsize=7.8, ha="right", va="bottom", bbox={"facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "boxstyle": "round,pad=0.38"})
    ax1.grid(axis="y", visible=False)

    # Panel B: Incremental new-rent penalty vs general CPI (30% and 40%)
    ax2.axvline(0, color="#334E68", linewidth=1.0)
    bh = 0.34
    ax2.barh(y + bh / 2, dfp["new_rent_penalty_30_pp"], height=bh, color=PALETTE["accent_amber"], label=txt["p30"])
    ax2.barh(y - bh / 2, dfp["new_rent_penalty_40_pp"], height=bh, color=PALETTE["spain"], label=txt["p40"])
    for i, row in dfp.iterrows():
        if row["geo_code"] in ("ES52", "ES53", "ES30", "ES61", "ES"):
            v30 = row["new_rent_penalty_30_pp"]
            ax2.text(min(v30, 0.0) - 0.06 if v30 < 0 else v30 + 0.06, i + bh / 2, _fmt(v30, lang, 2, True), fontsize=7.0, color="#7C4A03", ha="right" if v30 < 0 else "left", va="center")
    ax2.set_xlim(-4.35, 0.65)
    ax2.set_title(txt["pb_title"], loc="left", pad=10)
    ax2.set_xlabel(txt["pb_x"])
    ax2.legend(loc="lower left", fontsize=8.1)
    ax2.text(0.03, 0.24, txt["pb_note"], transform=ax2.transAxes, fontsize=7.4, ha="left", va="bottom", bbox={"facecolor": "#F8FAFC", "edgecolor": "#CBD2D9", "boxstyle": "round,pad=0.36"})
    ax2.grid(axis="y", visible=False)

    handles_a = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=PALETTE["accent_teal"], markersize=7.2, label=txt["ex30"]),
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#7A8B99", markersize=6.2, label=txt["all30"]),
        Line2D([0], [0], marker="|", color="none", markeredgecolor=PALETTE["eu"], markeredgewidth=2.0, markersize=10, label=txt["cpi"]),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=PALETTE["spain"], markersize=7.5, label=txt["new30"]),
    ]
    fig.legend(handles=handles_a, loc="upper center", bbox_to_anchor=(0.35, 0.96), ncol=4, fontsize=8.2)
    plt.tight_layout(rect=[0, 0.02, 1, 0.92])
    _add_footer(fig, txt["footer"])
    return fig


# ---------------------------------------------------------------------------
# Figure 17: Panel FE, Period-FE IV & Matched TWFE-IV (H11)
# ---------------------------------------------------------------------------
def plot_fig17(lang: Lang) -> plt.Figure:
    mod = pd.read_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv")
    diag = pd.read_csv(PROCESSED_DIR / "summary_shift_share_iv_diagnostics.csv")
    loro = pd.read_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv")

    m_s = mod[mod["sample"] == "STACKED_REGIMES"].copy()
    outcomes = [
        ("PROD_EX_L_CLV20_HR", {"en": "Real GVA ex-L / hr\n(%/yr per +1 pp/yr)", "es": "VAB real sin L / h\n(%/año por +1 pp/año)"}),
        ("EMP_RATE_15_64_LFS", {"en": "15–64 Emp. rate\n(pp/yr per +1 pp/yr)", "es": "Tasa empleo 15–64\n(pp/año por +1 pp/año)"}),
        ("REAL_WAGE_P50_EAES", {"en": "Real P50 wage\n(%/yr per +1 pp/yr)", "es": "Salario real P50\n(%/año por +1 pp/año)"}),
        ("RENT_IPVA_TOTAL", {"en": "IPVA total rents*\n(%/yr per +1 pp/yr)", "es": "Alquiler IPVA total*\n(%/año por +1 pp/año)"}),
    ]
    specs = [
        ("SPEC1_POOLED_OLS", "#7A8B99", {"en": "Pooled OLS (Period FE)", "es": "MCO agrupado (EF t)"}),
        ("SPEC2_TWFE", PALETTE["eu"], {"en": "TWFE (CCAA + Period FE)", "es": "EF dobles (CCAA+t)"}),
        ("SPEC4_SHIFT_SHARE_2SLS", PALETTE["accent_amber"], {"en": "Period-FE 2SLS (no CCAA FE)", "es": "MC2E (solo EF t)"}),
        ("SPEC5_TWFE_2SLS", PALETTE["spain"], {"en": "Matched TWFE-IV (CCAA + t)", "es": "MC2E-EF dobles (CCAA+t)"}),
    ]

    r_jrs = float(diag["jrs_corr_z_w1_w2"].iloc[0])
    w1_wt = float(loro[(loro["record_type"] == "COVARIANCE_WEIGHT") & (loro["fe_spec"] == "PERIOD_FE_IV") & (loro["regime_subset"] == "2002-2007")]["omega_weight_pct"].iloc[0])
    fs_row = m_s[(m_s["outcome_id"] == "PROD_EX_L_CLV20_HR") & (m_s["spec"] == "SPEC4_SHIFT_SHARE_2SLS")].iloc[0]
    fs_twfe = m_s[(m_s["outcome_id"] == "PROD_EX_L_CLV20_HR") & (m_s["spec"] == "SPEC5_TWFE_2SLS")].iloc[0]

    txt = {
        "en": {
            "suptitle": "Spatial Panel Estimates: OLS, TWFE, Period-FE 2SLS & Matched TWFE-IV (Stacked Regimes)",
            "pa_title": "A. Estimated Coefficient per +1 pp/yr Foreign-Born Stock Change (95% $t_{G-1}$ CI)",
            "pa_x": "Estimated coefficient (annualized units per +1 pp/yr stock change)",
            "pa_note": "Weak-IV note: TWFE-IV first-stage\nF = 6.2 (P50) & 7.9 (IPVA) — see Fig. 18\nfor Anderson-Rubin CIs & Holm p.",
            "pb_title": "B. Shift-Share First Stage (Wave 1 vs. Wave 2)",
            "pb_x": "Predicted 2002-enclave Bartik inflow Z (pp/yr)",
            "pb_y": "Observed foreign-born stock change m (pp/yr)",
            "pb_w1": "Wave 1 (2002–2007)",
            "pb_w2": "Wave 2 (2019–2024)",
            "pb_box": (
                f"Period-FE FS (N=68): F = {_fmt(fs_row['first_stage_eff_f'], 'en', 1)}\n"
                f"TWFE-IV FS (N=68): F = {_fmt(fs_twfe['first_stage_eff_f'], 'en', 1)}\n"
                f"Wave 1 weight $\\omega_1$ = {_fmt(w1_wt, 'en', 1)}%\n"
                f"JRS (2018) corr($Z_{{02-07}}$, $Z_{{19-24}}$) = {_fmt(r_jrs, 'en', 3)}"
            ),
            "footer": "Sources: INE 56944 (7 birth regions, 2002 shares, exact LOO), 79274, EAES 28191, IPVA 59056 (*45 obs, 15 clusters, $t_{14}$), Eurostat. CR1 SEs ($t_{16}$ for G=17). Does not prove exclusion restriction.",
        },
        "es": {
            "suptitle": "Estimaciones de panel: MCO, EF dobles, MC2E y MC2E-EF dobles (regímenes apilados)",
            "pa_title": "A. Coeficiente estimado por +1 pp/año de variación del stock (IC 95% $t_{G-1}$)",
            "pa_x": "Coeficiente estimado (unidades anualizadas por +1 pp/año)",
            "pa_note": "Aviso IV débil: 1.ª etapa MC2E-EF\nF = 6,2 (P50) y 7,9 (IPVA) — ver Fig. 18\npara IC Anderson-Rubin y p Holm.",
            "pb_title": "B. Primera etapa Bartik (Ola 1 frente a Ola 2)",
            "pb_x": "Flujo predicho Bartik enclaves 2002, Z (pp/año)",
            "pb_y": "Variación observada stock nacido fuera, m (pp/año)",
            "pb_w1": "Ola 1 (2002–2007)",
            "pb_w2": "Ola 2 (2019–2024)",
            "pb_box": (
                f"1.ª etapa EF t (N=68): F = {_fmt(fs_row['first_stage_eff_f'], 'es', 1)}\n"
                f"1.ª etapa EF dobles: F = {_fmt(fs_twfe['first_stage_eff_f'], 'es', 1)}\n"
                f"Peso Ola 1 $\\omega_1$ = {_fmt(w1_wt, 'es', 1)}%\n"
                f"JRS (2018) corr($Z_{{02-07}}$, $Z_{{19-24}}$) = {_fmt(r_jrs, 'es', 3)}"
            ),
            "footer": "Fuentes: INE 56944 (7 regiones origen, base 2002, LOO exacto), 79274, EAES 28191, IPVA 59056 (*45 obs., 15 clústeres, $t_{14}$), Eurostat. EE CR1 ($t_{16}$ si G=17). No prueba la exclusión.",
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.7), gridspec_kw={"width_ratios": [1.24, 1.0]})
    fig.suptitle(txt["suptitle"], fontsize=13.7, fontweight="bold", y=1.01)

    ax1.axvline(0, color="#334E68", linewidth=1.1, linestyle="--")
    offsets_s = [0.24, 0.08, -0.08, -0.24]
    y_centers = np.arange(len(outcomes))[::-1]
    plot_ids = [o[0] for o in outcomes]
    plot_sp = [s[0] for s in specs]
    sub_lim = m_s[m_s["outcome_id"].isin(plot_ids) & m_s["spec"].isin(plot_sp)]
    x_lo = max(-2.5, float(sub_lim["ci95_low"].min()) - 0.15)
    x_hi = min(4.8, float(sub_lim["ci95_high"].max()) + 0.18)

    for oi, (out_id, _) in enumerate(outcomes):
        yc = y_centers[oi]
        if oi < len(outcomes) - 1:
            ax1.axhline(yc - 0.5, color="#E4E7EB", linewidth=0.9)
        for si, (sp_code, col, _) in enumerate(specs):
            r = m_s[(m_s["outcome_id"] == out_id) & (m_s["spec"] == sp_code)].iloc[0]
            yy = yc + offsets_s[si]
            lo_c = max(float(r["ci95_low"]), x_lo + 0.05)
            hi_c = min(float(r["ci95_high"]), x_hi - 0.05)
            ax1.plot([lo_c, hi_c], [yy, yy], color=col, linewidth=2.0, alpha=0.85, zorder=2)
            ax1.scatter(float(r["beta"]), yy, color=col, s=55, zorder=4)

    ax1.set_yticks(y_centers)
    ax1.set_yticklabels([lbl[lang] for _, lbl in outcomes], fontsize=9.0)
    ax1.set_title(txt["pa_title"], loc="left", pad=10, fontsize=10.5)
    ax1.set_xlabel(txt["pa_x"])
    ax1.set_xlim(x_lo, x_hi)
    leg_a = [Line2D([0], [0], color=col, marker="o", linewidth=2.0, markersize=6.5, label=lbl[lang]) for _, col, lbl in specs]
    ax1.legend(handles=leg_a, loc="lower right", fontsize=7.6)
    ax1.text(0.98, 0.96, txt["pa_note"], transform=ax1.transAxes, fontsize=7.2, color="#7C2D12", ha="right", va="top", bbox={"facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "boxstyle": "round,pad=0.32"})
    ax1.grid(axis="y", visible=False)

    # Panel B: First-stage scatter W1 & W2
    ax2.scatter(diag["z_pred_2002_2007"], diag["m_obs_2002_2007"], color=PALETTE["eu"], s=65, alpha=0.85, label=txt["pb_w1"], edgecolors="white", linewidth=0.8, zorder=3)
    ax2.scatter(diag["z_pred_2019_2024"], diag["m_obs_2019_2024"], color=PALETTE["spain"], s=65, marker="D", alpha=0.85, label=txt["pb_w2"], edgecolors="white", linewidth=0.8, zorder=4)
    max_pt = float(max(diag["z_pred_2002_2007"].max(), diag["m_obs_2002_2007"].max(), diag["z_pred_2019_2024"].max(), diag["m_obs_2019_2024"].max()))
    upper = round(max_pt + 0.25, 1)
    ax2.plot([0.0, upper], [0.0, upper], color="#9AA5B1", linestyle=":", linewidth=1.2, label="45° (m = Z)")
    for _, row in diag.iterrows():
        if row["geo_code"] in ("ES30", "ES51", "ES52", "ES53", "ES70", "ES62", "ES43"):
            dx1, dy1, ha1 = (-0.06, 0.06, "right") if row["geo_code"] in ("ES53", "ES30", "ES70") else (0.04, 0.04, "left")
            if row["geo_code"] == "ES30":
                dx1, dy1, ha1 = (0.0, -0.10, "center")
            ax2.text(row["z_pred_2002_2007"] + dx1, row["m_obs_2002_2007"] + dy1, SHORT_LABELS[row["geo_code"]][lang], fontsize=7.1, color="#1D4E89", ha=ha1)
            dx2, dy2, ha2 = (0.04, -0.05, "left")
            if row["geo_code"] == "ES30":
                dx2, dy2, ha2 = (0.04, 0.04, "left")
            elif row["geo_code"] == "ES52":
                dx2, dy2, ha2 = (-0.04, 0.06, "right")
            elif row["geo_code"] == "ES51":
                dx2, dy2, ha2 = (0.04, 0.06, "left")
            elif row["geo_code"] == "ES53":
                dx2, dy2, ha2 = (0.05, -0.06, "left")
            ax2.text(row["z_pred_2019_2024"] + dx2, row["m_obs_2019_2024"] + dy2, SHORT_LABELS[row["geo_code"]][lang], fontsize=7.1, color="#9B1C1C", ha=ha2)
    ax2.set_title(txt["pb_title"], loc="left", pad=10, fontsize=10.8)
    ax2.set_xlabel(txt["pb_x"])
    ax2.set_ylabel(txt["pb_y"])
    ax2.set_xlim(0.0, upper)
    ax2.set_ylim(0.0, upper)
    ax2.legend(loc="upper left", fontsize=8.0)
    ax2.text(0.97, 0.04, txt["pb_box"], transform=ax2.transAxes, fontsize=7.5, ha="right", va="bottom", bbox={"facecolor": "#FEF2F2", "edgecolor": "#DC2626", "boxstyle": "round,pad=0.38"})

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    _add_footer(fig, txt["footer"])
    return fig


# ---------------------------------------------------------------------------
# Figure 18 (NEW): Wave 1 vs Wave 2 IV Regime-Stability & TWFE-IV Audit (H11)
# ---------------------------------------------------------------------------
def plot_fig18(lang: Lang) -> plt.Figure:
    loro = pd.read_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv")
    mod = pd.read_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv")

    wts = loro[loro["record_type"] == "COVARIANCE_WEIGHT"].copy()
    regimes = ["2002-2007", "2007-2013", "2013-2019", "2019-2024"]
    w_pfe = [float(wts[(wts["fe_spec"] == "PERIOD_FE_IV") & (wts["regime_subset"] == r)]["omega_weight_pct"].iloc[0]) for r in regimes]
    w_twf = [float(wts[(wts["fe_spec"] == "TWFE_IV") & (wts["regime_subset"] == r)]["omega_weight_pct"].iloc[0]) for r in regimes]

    sub_order = [
        ("FULL_STACKED", {"en": "Full stacked (4 reg.)", "es": "Panel 4 regímenes"}),
        ("EX_2007_2013", {"en": "Excl. 2007–2013", "es": "Sin 2007–2013"}),
        ("EX_2013_2019", {"en": "Excl. 2013–2019", "es": "Sin 2013–2019"}),
        ("EX_2019_2024", {"en": "Excl. 2019–2024", "es": "Sin 2019–2024"}),
        ("EX_2002_2007", {"en": "Excl. 2002–2007 [*]", "es": "Sin 2002–2007 [*]"}),
        ("ONLY_2019_2024", {"en": "2019–2024 only [*]", "es": "Solo 2019–2024 [*]"}),
        ("ANNUAL_EX_COVID", {"en": "Annual ex-COVID", "es": "Anual sin COVID"}),
        ("ANNUAL_EX_COVID_EX_WAVE1", {"en": "Annual ex-W1 & COVID", "es": "Anual sin O1 ni COVID"}),
    ]

    ms = mod[mod["sample"] == "STACKED_REGIMES"].copy()
    cmp_outcomes = [
        ("PROD_TOTAL_CLV20_HR", {"en": "Total GVA/hr", "es": "VAB total/h"}),
        ("PROD_EX_L_CLV20_HR", {"en": "Ex-L GVA/hr", "es": "VAB sin L/h"}),
        ("EMP_RATE_15_64_LFS", {"en": "Emp. 15–64 (Tot)", "es": "Empleo 15–64 (Tot)"}),
        ("EMP_RATE_15_64_NAT_LFS", {"en": "Emp. 15–64 (NAT)", "es": "Empleo 15–64 (Nac)"}),
        ("EMP_RATE_25_54_NAT_LFS", {"en": "Emp. 25–54 (NAT)", "es": "Empleo 25–54 (Nac)"}),
        ("REAL_WAGE_P10_EAES", {"en": "Real P10 wage†", "es": "Salario real P10†"}),
        ("RENT_IPVA_TOTAL", {"en": "IPVA rents†", "es": "Alquiler IPVA†"}),
    ]

    txt = {
        "en": {
            "suptitle": "Shift-Share IV Regime-Stability & Matched TWFE-IV Identification Audit (H11)",
            "pa_title": "A. Identifying Covariance Weight $\\omega_t$",
            "pa_x": "Share of stacked IV denominator (%)",
            "pa_pfe": "Period-FE IV",
            "pa_twfe": "TWFE-IV (CCAA+t)",
            "pb_title": "B. Productivity IV: Leave-One-Regime-Out",
            "pb_x": "2SLS coefficient (%/yr per +1 pp/yr)",
            "pb_tot": "Total GVA/hr",
            "pb_exl": "Ex-L GVA/hr",
            "pb_note": "[*] Excluding Wave 1 flips\nsign positive (F=23.3\nin 2019–2024 alone).",
            "pc_title": "C. Period-FE IV vs. Matched TWFE-IV",
            "pc_x": "Estimated coefficient (95% $t_{G-1}$ CI)",
            "pc_note": "† Weak TWFE-IV first stage:\nVery wide AR 95% CIs — P10\n[−8.2, 9.7] (F=6.2), IPVA [−6.1, 0.8] (F=7.9).",
            "footer": "Sources: INE 56944, 79274, EAES 28191, IPVA 59056 (15 CCAA); Eurostat nama_10r_3gva, lfst_r_lfe2emprtn. CR1 clustered SEs; ω_t = Σ(Z̃_it·M̃_it) / Σ(Z̃·M̃). See Adão, Kolesár & Morales (2019).",
        },
        "es": {
            "suptitle": "Estabilidad por regímenes y auditoría MC2E-EF dobles de la variable instrumental (H11)",
            "pa_title": "A. Peso en la covarianza identificadora $\\omega_t$",
            "pa_x": "Cuota del denominador MC2E (%)",
            "pa_pfe": "MC2E (solo EF t)",
            "pa_twfe": "MC2E-EF (CCAA+t)",
            "pb_title": "B. Productividad MC2E sin un régimen",
            "pb_x": "Coeficiente MC2E (%/año por +1 pp/año)",
            "pb_tot": "VAB total/h",
            "pb_exl": "VAB sin L/h",
            "pb_note": "[*] Sin la Ola 1 el signo\npasa a positivo (F=23,3\nsolo en 2019–2024).",
            "pc_title": "C. MC2E (EF t) frente a MC2E-EF dobles",
            "pc_x": "Coeficiente estimado (IC 95% $t_{G-1}$)",
            "pc_note": "† 1.ª etapa MC2E-EF débil:\nIC AR 95% muy anchos — P10\n[−8,2, 9,7] (F=6,2), IPVA [−6,1, 0,8] (F=7,9).",
            "footer": "Fuentes: INE 56944, 79274, EAES 28191, IPVA 59056 (15 CCAA); Eurostat nama_10r_3gva, lfst_r_lfe2emprtn. EE CR1; ω_t = Σ(Z̃_it·M̃_it) / Σ(Z̃·M̃). Véase Adão, Kolesár y Morales (2019).",
        },
    }[lang]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(17.6, 6.4), gridspec_kw={"width_ratios": [0.85, 1.15, 1.25]})
    fig.suptitle(txt["suptitle"], fontsize=14.0, fontweight="bold", y=1.02)

    # Panel A: omega_t covariance weights
    ya = np.arange(len(regimes))[::-1]
    bh = 0.35
    ax1.barh(ya + bh / 2, w_pfe, height=bh, color=PALETTE["accent_amber"], label=txt["pa_pfe"])
    ax1.barh(ya - bh / 2, w_twf, height=bh, color=PALETTE["spain"], label=txt["pa_twfe"])
    for i, (vp, vt) in enumerate(zip(w_pfe, w_twf)):
        ax1.text(max(vp, 0.0) + 1.5, ya[i] + bh / 2, f"{_fmt(vp, lang, 1)}%", fontsize=7.6, va="center", color="#7C4A03", fontweight="bold" if i == 0 else "normal")
        ax1.text(max(vt, 0.0) + 1.5, ya[i] - bh / 2, f"{_fmt(vt, lang, 1)}%", fontsize=7.6, va="center", color="#9B1C1C", fontweight="bold" if i == 0 else "normal")
    ax1.set_yticks(ya)
    ax1.set_yticklabels(regimes, fontsize=9.0)
    ax1.set_xlim(0, 100)
    ax1.set_title(txt["pa_title"], loc="left", pad=10, fontsize=10.6)
    ax1.set_xlabel(txt["pa_x"])
    ax1.legend(loc="lower right", fontsize=7.8)
    ax1.grid(axis="y", visible=False)

    # Panel B: Leave-One-Regime-Out productivity IV
    yb = np.arange(len(sub_order))[::-1]
    ax2.axvline(0, color="#1F2933", linewidth=1.1, linestyle="--")
    for oi, (out_id, col, dy, lbl_k) in enumerate([
        ("PROD_TOTAL_CLV20_HR", PALETTE["eu"], 0.14, "pb_tot"),
        ("PROD_EX_L_CLV20_HR", PALETTE["accent_teal"], -0.14, "pb_exl"),
    ]):
        for i, (stag, _) in enumerate(sub_order):
            row = loro[(loro["record_type"] == "LORO_2SLS") & (loro["outcome_id"] == out_id) & (loro["regime_subset"] == stag)].iloc[0]
            yy = yb[i] + dy
            ax2.plot([row["ci95_low"], row["ci95_high"]], [yy, yy], color=col, linewidth=1.8, alpha=0.85)
            ax2.scatter(row["beta"], yy, color=col, s=48, zorder=4, label=txt[lbl_k] if i == 0 else None)
    ax2.axhline(3.5, color="#DC2626", linestyle=":", linewidth=0.9, alpha=0.7)
    ax2.set_yticks(yb)
    ax2.set_yticklabels([lbl[lang] for _, lbl in sub_order], fontsize=8.4)
    ax2.set_xlim(-1.65, 1.35)
    ax2.set_title(txt["pb_title"], loc="left", pad=10, fontsize=10.6)
    ax2.set_xlabel(txt["pb_x"])
    ax2.legend(loc="lower left", fontsize=7.9)
    ax2.text(0.98, 0.96, txt["pb_note"], transform=ax2.transAxes, fontsize=7.3, ha="right", va="top", bbox={"facecolor": "#FEF2F2", "edgecolor": "#DC2626", "boxstyle": "round,pad=0.35"})
    ax2.grid(axis="y", visible=False)

    # Panel C: Matched TWFE-IV vs Period-FE IV across productivity, harmonized LFS emp, P10, IPVA
    yc = np.arange(len(cmp_outcomes))[::-1]
    ax3.axvline(0, color="#1F2933", linewidth=1.1, linestyle="--")
    c_lo, c_hi = -2.2, 4.3
    for i, (out_id, _) in enumerate(cmp_outcomes):
        if i < len(cmp_outcomes) - 1:
            ax3.axhline(yc[i] - 0.5, color="#E4E7EB", linewidth=0.8)
        for sp_c, col, dy, lkey in [
            ("SPEC4_SHIFT_SHARE_2SLS", PALETTE["accent_amber"], 0.15, "pa_pfe"),
            ("SPEC5_TWFE_2SLS", PALETTE["spain"], -0.15, "pa_twfe"),
        ]:
            r = ms[(ms["outcome_id"] == out_id) & (ms["spec"] == sp_c)].iloc[0]
            yy = yc[i] + dy
            lo_v = max(float(r["ci95_low"]), c_lo + 0.06)
            hi_v = min(float(r["ci95_high"]), c_hi - 0.06)
            ax3.plot([lo_v, hi_v], [yy, yy], color=col, linewidth=1.9, alpha=0.85)
            ax3.scatter(float(r["beta"]), yy, color=col, s=50, zorder=4, label=txt[lkey] if i == 0 else None)
            if sp_c == "SPEC5_TWFE_2SLS" and out_id in ("REAL_WAGE_P10_EAES", "RENT_IPVA_TOTAL"):
                ax3.text(c_hi - 0.14, yy - 0.14, f"F={_fmt(r['first_stage_eff_f'], lang, 1)}", fontsize=6.9, color="#9B1C1C", ha="right", va="top", fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1.0})
    ax3.set_yticks(yc)
    ax3.set_yticklabels([lbl[lang] for _, lbl in cmp_outcomes], fontsize=8.5)
    ax3.set_xlim(c_lo, c_hi)
    ax3.set_title(txt["pc_title"], loc="left", pad=10, fontsize=10.6)
    ax3.set_xlabel(txt["pc_x"])
    ax3.legend(loc="center right", bbox_to_anchor=(0.98, 0.56), fontsize=7.8)
    ax3.text(0.98, 0.96, txt["pc_note"], transform=ax3.transAxes, fontsize=7.2, ha="right", va="top", bbox={"facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "boxstyle": "round,pad=0.35"})
    ax3.grid(axis="y", visible=False)

    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    _add_footer(fig, txt["footer"])
    return fig


def main() -> None:
    specs = [
        ("fig13_regional_migration_typology_and_naturalization", plot_fig13),
        ("fig14_regional_simpson_paradox_and_shift_share", plot_fig14),
        ("fig15_housing_bottleneck_vacancies_and_tourist_stock", plot_fig15),
        ("fig16_regional_wages_and_rent_adjusted_purchasing_power", plot_fig16),
        ("fig17_panel_fe_and_shift_share_iv_diagnostics", plot_fig17),
        ("fig18_iv_regime_stability_and_twfe_iv", plot_fig18),
    ]
    for stem, fn in specs:
        saved = render_bilingual_figure(stem, fn)
        print(f"[Viz] Rendered {stem}: EN={len(saved['en'])} files, ES={len(saved['es'])} files")


if __name__ == "__main__":
    main()
