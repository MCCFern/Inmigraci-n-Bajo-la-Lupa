"""Generate bilingual (EN/ES) Phase 2 editorial figures (fig06-fig11) on Labor, Sectors, Capital, & Wages.

Outputs (in both `report/en/figures/` and `report/es/figures/` as `.png` and `.svg`):
- `fig06_lfs_participation_and_precarity`
- `fig07_occupational_ladder_and_education`
- `fig08_sectoral_shift_share_wave1_vs_wave2`
- `fig09_capital_dilution_and_housing_investment`
- `fig10_price_of_labor_macro_and_sectoral`
- `fig11_wage_distribution_composition_and_selection`
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from src.config import EU_COUNTERFACTUAL_PEERS, PROCESSED_DIR
from src.viz.theme import PALETTE, Lang, render_bilingual_figure


def _add_source_footer(fig: plt.Figure, text: str, y: float = -0.03) -> None:
    fig.text(0.01, y, text, fontsize=8.4, color="#52606D", style="italic", ha="left", va="top")


def plot_fig06_lfs_participation_and_precarity(lang: Lang) -> plt.Figure:
    """Fig 6 (H3): 15-64 Activity & Employment rates by birthplace (2025) & Temporary contract collapse (2005-2025)."""
    lfs = pd.read_csv(PROCESSED_DIR / "summary_lfs_cob_15_64.csv")

    peers_order = ["DE", "FR", "EU27_2020", "IT", "ES", "PT"]
    act25 = (
        lfs[(lfs["year"] == 2025) & (lfs["indicator"] == "ACTIVITY_RATE_PCT") & (lfs["geo_code"].isin(peers_order))]
        .set_index("geo_code")
        .loc[peers_order]
    )
    emp25 = (
        lfs[(lfs["year"] == 2025) & (lfs["indicator"] == "EMPLOYMENT_RATE_PCT") & (lfs["geo_code"].isin(peers_order))]
        .set_index("geo_code")
        .loc[peers_order]
    )

    tmp_es = lfs[(lfs["geo_code"] == "ES") & (lfs["indicator"] == "TEMP_EMPLOYEE_SHARE_PCT")].sort_values("year")
    tmp_eu = lfs[(lfs["geo_code"] == "EU27_2020") & (lfs["indicator"] == "TEMP_EMPLOYEE_SHARE_PCT")].sort_values("year")

    labels = {
        "en": {
            "suptitle": "High Participation, Falling Precarity: Foreign-Born Integration in Spain's Labor Market",
            "t_a": "A. Activity & Employment Rates Aged 15–64 by Birthplace (2025, %)",
            "t_b": "B. Temporary-Contract Share of Employees by Birthplace (2005–2025, %)",
            "xlab_a": "Share of resident population aged 15–64 (%)",
            "ylab_b": "Temporary employees (% of total salaried employees)",
            "nat_emp": "Native-born: Employed %",
            "for_emp": "Foreign-born: Employed %",
            "nat_act": "Native-born: Active %",
            "for_act": "Foreign-born: Active %",
            "es_for": "Spain — Foreign-born",
            "es_nat": "Spain — Spanish-born",
            "eu_for": "EU-27 — Foreign-born",
            "eu_nat": "EU-27 — Native-born",
            "note_a": (
                "Age-Sex Standardization (Spain 2025, 20 cells):\n"
                "• Unadjusted 15–64: Act +3.3 pp | Emp −0.5 pp.\n"
                "• Direct 5-yr age × sex std.: Act −1.3 pp | Emp −4.9 pp\n"
                "  (still narrower than DE −13.0 & FR −12.8 pp).\n"
                "• Prime-age 25–54 (unstd.): Emp −9.1 pp."
            ),
            "note_b": "2022 Labor Reform & Reclassification:\nFOR temp. share: 36.0% ('19) → 18.0% ('25);\n86.7% of the drop occurred post-2021.\nSee Fig. 12B for fijos discontinuos.",
            "footer": (
                "Source: Eurostat EU-LFS (lfsa_argacob, lfsa_ergacob, lfsa_etpgacob, population aged 15–64, country-of-birth basis). "
                "Official break flags ('b' in 2005, 2021 EU-LFS redesign) preserved in underlying parquet."
            ),
        },
        "es": {
            "suptitle": "Alta actividad y desplome de la temporalidad: inserción laboral por lugar de nacimiento",
            "t_a": "A. Tasas de actividad y empleo (15–64 años) por lugar de nacimiento (2025, %)",
            "t_b": "B. Porcentaje de asalariados con contrato temporal por lugar de nacimiento (2005–2025, %)",
            "xlab_a": "Porcentaje de la población residente de 15–64 años (%)",
            "ylab_b": "Asalariados temporales (% sobre total de asalariados)",
            "nat_emp": "Nacidos en el país: Tasa empleo",
            "for_emp": "Nacidos fuera: Tasa empleo",
            "nat_act": "Nacidos en el país: Tasa actividad",
            "for_act": "Nacidos fuera: Tasa actividad",
            "es_for": "España — Nacidos en el extranjero",
            "es_nat": "España — Nacidos en España",
            "eu_for": "UE-27 — Nacidos en el extranjero",
            "eu_nat": "UE-27 — Nacidos en el país",
            "note_a": (
                "Estandarización edad-sexo (España 2025, 20 celdas):\n"
                "• Bruto 15–64: Act +3,3 pp | Emp −0,5 pp.\n"
                "• Estand. directa 5a × sexo: Act −1,3 pp | Emp −4,9 pp\n"
                "  (menor que DE −13,0 y FR −12,8 pp).\n"
                "• Edad central 25–54 (sin est.): Emp −9,1 pp."
            ),
            "note_b": "Reforma 2022 y reclasificación:\nTemporalidad FOR: 36,0% ('19) → 18,0% ('25);\nel 86,7% de la caída ocurrió tras 2021.\nVer Fig. 12B (fijos discontinuos).",
            "footer": (
                "Fuente: Eurostat EU-LFS / EPA armonizada (lfsa_argacob, lfsa_ergacob, lfsa_etpgacob, 15–64 años, criterio país de nacimiento). "
                "Rupturas metodológicas EU-LFS ('b' en 2021) preservadas en los ficheros procesados."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 6.0), gridspec_kw={"width_ratios": [1.05, 1.05]})

    # Panel A: Paired horizontal dot-range plot (Employment filled markers, Activity hollow markers)
    y_pos = np.arange(len(peers_order))
    off = 0.16
    for i, g in enumerate(peers_order):
        ax1.plot([emp25.loc[g, "NAT"], act25.loc[g, "NAT"]], [i - off, i - off], color=PALETTE["eu"], lw=1.8, alpha=0.6)
        ax1.plot([emp25.loc[g, "FOR"], act25.loc[g, "FOR"]], [i + off, i + off], color=PALETTE["spain"], lw=2.0, alpha=0.7)

    ax1.scatter(emp25["NAT"], y_pos - off, color=PALETTE["eu"], marker="o", s=58, zorder=5, label=labels["nat_emp"])
    ax1.scatter(act25["NAT"], y_pos - off, facecolors="white", edgecolors=PALETTE["eu"], linewidths=1.9, marker="o", s=55, zorder=5, label=labels["nat_act"])
    ax1.scatter(emp25["FOR"], y_pos + off, color=PALETTE["spain"], marker="s", s=58, zorder=6, label=labels["for_emp"])
    ax1.scatter(act25["FOR"], y_pos + off, facecolors="white", edgecolors=PALETTE["spain"], linewidths=1.9, marker="s", s=55, zorder=6, label=labels["for_act"])

    for i, g in enumerate(peers_order):
        gap_e = float(emp25.loc[g, "FOR"] - emp25.loc[g, "NAT"])
        gap_a = float(act25.loc[g, "FOR"] - act25.loc[g, "NAT"])
        x_max = max(float(act25.loc[g, "NAT"]), float(act25.loc[g, "FOR"]))
        ax1.text(
            x_max + 0.8,
            i,
            f"Emp {gap_e:+.1f} | Act {gap_a:+.1f} pp",
            va="center",
            ha="left",
            fontsize=8.1,
            fontweight="bold" if g == "ES" else "normal",
            color=PALETTE["spain"] if g == "ES" else "#334E68",
        )

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([EU_COUNTERFACTUAL_PEERS[g][lang] for g in peers_order])
    for tick, code in zip(ax1.get_yticklabels(), peers_order, strict=False):
        if code == "ES":
            tick.set_fontweight("bold")
            tick.set_color(PALETTE["spain"])
    ax1.set_xlim(54, 98.5)
    ax1.set_ylim(-2.15, len(peers_order) + 0.55)
    ax1.set_xlabel(labels["xlab_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="upper left", ncol=2, fontsize=8.1, frameon=True, facecolor="white")
    ax1.text(
        0.98,
        0.03,
        labels["note_a"],
        transform=ax1.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.1,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFF5F5", "edgecolor": PALETTE["spain"], "lw": 0.8},
    )

    # Panel B: Temporary contract share trajectory
    ax2.axvline(2022, color="#B45309", lw=1.1, ls=":")
    ax2.plot(tmp_es["year"], tmp_es["FOR"], color=PALETTE["spain"], lw=2.7, label=labels["es_for"])
    ax2.plot(tmp_es["year"], tmp_es["NAT"], color=PALETTE["eu"], lw=2.3, label=labels["es_nat"])
    ax2.fill_between(tmp_es["year"], tmp_es["NAT"], tmp_es["FOR"], color=PALETTE["spain"], alpha=0.12)
    ax2.plot(tmp_eu["year"], tmp_eu["FOR"], color="#D97706", lw=1.6, ls="--", label=labels["eu_for"])
    ax2.plot(tmp_eu["year"], tmp_eu["NAT"], color="#64748B", lw=1.5, ls="--", label=labels["eu_nat"])

    ax2.annotate(
        labels["note_b"],
        xy=(2023.2, 21.8),
        xytext=(2011.5, 47.0),
        fontsize=8.4,
        color="#7C2D12",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
        arrowprops={"arrowstyle": "->", "color": "#B45309", "lw": 1.0},
    )
    ax2.set_xlim(2005, 2025.6)
    ax2.set_ylim(8, 62)
    ax2.xaxis.set_major_locator(mticker.MultipleLocator(5))
    ax2.set_ylabel(labels["ylab_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)
    ax2.legend(loc="upper right", fontsize=8.3, frameon=True, facecolor="white")

    fig.suptitle(labels["suptitle"], fontsize=13.6, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig07_occupational_ladder_and_education(lang: Lang) -> plt.Figure:
    """Fig 7 (H4): CNO-11 net employment shift by origin (2019-Q3 to 2026-Q3) & Education attainment (2025)."""
    occ = pd.read_csv(PROCESSED_DIR / "summary_cno11_occupational_shifts.csv")
    occ19 = occ[(occ["window"] == "2019-Q3->2026-Q3") & (~occ["cno_code"].isin(["TOTAL", "CNO0_Military"]))].copy()
    # Order from CNO 9 (bottom) up to CNO 1 (top)
    cno_order = [
        "CNO9_Elementary",
        "CNO8_Plant_Operators",
        "CNO7_Craft_Constr",
        "CNO6_Skilled_Agri",
        "CNO5_Service_Sales",
        "CNO4_Clerical",
        "CNO3_Technicians",
        "CNO2_Professionals",
        "CNO1_Managers",
    ]
    occ19 = occ19.set_index("cno_code").loc[cno_order].reset_index()

    edu = pd.read_csv(PROCESSED_DIR / "summary_education_25_64_cob.csv")
    edu25 = edu[(edu["year"] == 2025) & (edu["origin_code"].isin(["NAT", "FOR"]))].copy()

    cno_labels = {
        "en": {
            "CNO1_Managers": "1. Directors & Managers",
            "CNO2_Professionals": "2. Scientific & Intell. Profs.",
            "CNO3_Technicians": "3. Technicians & Assoc. Profs.",
            "CNO4_Clerical": "4. Clerical & Office Support",
            "CNO5_Service_Sales": "5. Hospitality, Personal & Sales",
            "CNO6_Skilled_Agri": "6. Skilled Agriculture/Fishery",
            "CNO7_Craft_Constr": "7. Craft, Industry & Construction",
            "CNO8_Plant_Operators": "8. Plant & Machine Operators",
            "CNO9_Elementary": "9. Elementary Occupations",
        },
        "es": {
            "CNO1_Managers": "1. Directores y gerentes",
            "CNO2_Professionals": "2. Técnicos y prof. científicos",
            "CNO3_Technicians": "3. Técnicos y prof. de apoyo",
            "CNO4_Clerical": "4. Empleados administrativos",
            "CNO5_Service_Sales": "5. Restauración, serv. y ventas",
            "CNO6_Skilled_Agri": "6. Cualificados sector agrario",
            "CNO7_Craft_Constr": "7. Artesanos, ind. y construcción",
            "CNO8_Plant_Operators": "8. Operadores de maquinaria",
            "CNO9_Elementary": "9. Ocupaciones elementales",
        },
    }[lang]

    labels = {
        "en": {
            "suptitle": "Occupational Upgrading & Educational Mix: Where Native and Migrant Workers Grew",
            "t_a": "A. Spain Employment Change by CNO-11 Occupation (2019-Q3 → 2026-Q3, Thousands)",
            "t_b": "B. Tertiary Education Share Aged 25–64 by Birthplace (2025, ISCED 5–8, %)",
            "xlab_a": "Net change in employed persons (thousands, matched Q3 quarters)",
            "xlab_b": "Share of population aged 25–64 with tertiary education (%)",
            "b_es": "Sole Spanish citizenship",
            "b_dual": "Dual citizenship (ES + other)",
            "b_lat": "Foreign: Latin America",
            "b_fo": "Foreign: EU & Rest of World",
            "nat_b": "Native-born (25–64)",
            "for_b": "Foreign-born (25–64)",
            "note_a": (
                "Descriptive redistribution (2019-Q3 → 2026-Q3, +2.98M):\n"
                "• Sole-Spanish: +1,143k CNO 1–3 | −379k CNO 5–9\n"
                "  (2019–25 annual avg: +1,081k | −297k).\n"
                "• Dual + Foreign: +2,210k (+556k in CNO 1–3).\n"
                "Note: Cohort retirement can explain this without causality."
            ),
            "footer": (
                "Source: Panel A: INE EPA (Table 65137, 2019-Q3 vs. 2026-Q3 to eliminate seasonal distortion; origin classified by citizenship incl. dual). "
                "Panel B: Eurostat EU-LFS (edat_lfs_9912, 2025, country-of-birth basis)."
            ),
        },
        "es": {
            "suptitle": "Escala ocupacional y perfil formativo: dónde crece el empleo nativo y migrante",
            "t_a": "A. Cambio de ocupados en España por grupo CNO-11 (2019-T3 → 2026-T3, miles)",
            "t_b": "B. Población de 25–64 años con educación superior por lugar de nacimiento (2025, %)",
            "xlab_a": "Variación neta de ocupados (miles de personas, trimestres T3 homogéneos)",
            "xlab_b": "Porcentaje con educación terciaria / superior (CINE 5–8, %)",
            "b_es": "Nacionalidad española única",
            "b_dual": "Doble nacionalidad",
            "b_lat": "Extranjera: América Latina",
            "b_fo": "Extranjera: UE y resto del mundo",
            "nat_b": "Nacidos en el país (25–64)",
            "for_b": "Nacidos en el extranjero (25–64)",
            "note_a": (
                "Redistribución descriptiva (2019-T3 → 2026-T3, +2,98 M):\n"
                "• Española única: +1.143 mil CNO 1–3 | −379 mil CNO 5–9\n"
                "  (media anual 2019–25: +1.081 mil | −297 mil).\n"
                "• Doble nac. + extr.: +2.210 mil (+556 mil en CNO 1–3).\n"
                "Nota: El relevo generacional explica esto sin causalidad."
            ),
            "footer": (
                "Fuente: Panel A: INE EPA (Tabla 65137, 2019-T3 vs. 2026-T3 para evitar sesgo estacional; clasificación por nacionalidad incl. doble). "
                "Panel B: Eurostat EU-LFS (edat_lfs_9912, 2025, criterio país de nacimiento)."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 6.2), gridspec_kw={"width_ratios": [1.32, 0.95]})

    # Panel A: Stacked horizontal bars across CNO 1-9
    y_pos = np.arange(len(occ19))
    occ19["delta_foreign_nonlatam"] = occ19["delta_foreign_total_ths"] - occ19["delta_foreign_latam_ths"]

    pos_left = np.zeros(len(occ19))
    neg_left = np.zeros(len(occ19))
    series_a = [
        ("delta_es_sole_ths", PALETTE["eu"], labels["b_es"]),
        ("delta_dual_citizen_ths", PALETTE["accent_amber"], labels["b_dual"]),
        ("delta_foreign_latam_ths", PALETTE["spain"], labels["b_lat"]),
        ("delta_foreign_nonlatam", "#008080", labels["b_fo"]),
    ]
    ax1.axvline(0, color="#334E68", lw=1.0)
    ax1.axhline(5.5, color="#94A3B8", lw=0.9, ls="--")  # Divider between High-Skill CNO 1-3 and CNO 4-9

    for col, color, lbl in series_a:
        vals = occ19[col].to_numpy()
        p_v = np.where(vals >= 0, vals, 0.0)
        n_v = np.where(vals < 0, vals, 0.0)
        ax1.barh(y_pos, p_v, left=pos_left, height=0.60, color=color, alpha=0.86, label=lbl)
        ax1.barh(y_pos, n_v, left=neg_left, height=0.60, color=color, alpha=0.86)
        pos_left += p_v
        neg_left += n_v

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([cno_labels[c] for c in occ19["cno_code"]])
    ax1.set_xlim(-220, 1280)
    ax1.set_xlabel(labels["xlab_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="lower right", bbox_to_anchor=(0.99, 0.28), fontsize=8.2, frameon=True, facecolor="white")
    ax1.text(
        0.99,
        0.02,
        labels["note_a"],
        transform=ax1.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.0,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )

    # Panel B: Tertiary attainment 2025 (Native-born vs Foreign-born, sorted by native-born share)
    p_order = ["IT", "PT", "DE", "EU27_2020", "FR", "ES"]
    e_nat = edu25[edu25["origin_code"] == "NAT"].set_index("geo_code").loc[p_order]
    e_for = edu25[edu25["origin_code"] == "FOR"].set_index("geo_code").loc[p_order]
    yp_b = np.arange(len(p_order))
    h_b = 0.34

    bar_for = ax2.barh(yp_b + h_b / 2, e_for["ED5-8"], height=h_b, color=PALETTE["spain"], alpha=0.85, label=labels["for_b"])
    bar_nat = ax2.barh(yp_b - h_b / 2, e_nat["ED5-8"], height=h_b, color=PALETTE["eu"], alpha=0.85, label=labels["nat_b"])

    for i, g in enumerate(p_order):
        vn = float(e_nat.loc[g, "ED5-8"])
        vf = float(e_for.loc[g, "ED5-8"])
        ax2.text(vn + 0.7, i - h_b / 2, f"{vn:.1f}%", va="center", fontsize=8.0, color=PALETTE["eu"])
        ax2.text(vf + 0.7, i + h_b / 2, f"{vf:.1f}%", va="center", fontsize=8.0, fontweight="bold" if g == "ES" else "normal", color=PALETTE["spain"])

    ax2.set_yticks(yp_b)
    ax2.set_yticklabels([EU_COUNTERFACTUAL_PEERS[g][lang] for g in p_order])
    for tick, code in zip(ax2.get_yticklabels(), p_order, strict=False):
        if code == "ES":
            tick.set_fontweight("bold")
            tick.set_color(PALETTE["spain"])
    ax2.set_xlim(0, 56)
    ax2.set_xlabel(labels["xlab_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)
    ax2.legend(handles=[bar_for, bar_nat], loc="lower right", fontsize=8.4, frameon=True, facecolor="white")

    fig.suptitle(labels["suptitle"], fontsize=13.6, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig08_sectoral_shift_share_wave1_vs_wave2(lang: Lang) -> plt.Figure:
    """Fig 8 (H5): NACE A*10 Shift-Share productivity decomposition (ES vs EA20) & Sectoral hours shifts."""
    ss = pd.read_csv(PROCESSED_DIR / "summary_nace_shift_share.csv")
    sec = pd.read_csv(PROCESSED_DIR / "summary_spain_sectoral_wages_and_shifts.csv")

    nace_names = {
        "en": {
            "A": "Agriculture (A)",
            "B-E": "Industry & Energy (B–E)",
            "F": "Construction (F)",
            "G-I": "Trade, Transp. & Hosp. (G–I)",
            "J": "Info & Comm. / Tech (J)",
            "K": "Finance & Insurance (K)",
            "L": "Real Estate (L)",
            "M_N": "Prof., Tech & Admin (M–N)",
            "O-Q": "Public, Health & Educ. (O–Q)",
            "R-U": "Arts & Household Serv. (R–U)",
        },
        "es": {
            "A": "Agricultura (A)",
            "B-E": "Industria y energía (B–E)",
            "F": "Construcción (F)",
            "G-I": "Comercio, transp. y host. (G–I)",
            "J": "Información y comunic. (J)",
            "K": "Act. financieras (K)",
            "L": "Act. inmobiliarias (L)",
            "M_N": "Prof., científ. y aux. (M–N)",
            "O-Q": "Adm. públ., sanidad y ed. (O–Q)",
            "R-U": "Artísticas y serv. hogar (R–U)",
        },
    }[lang]

    labels = {
        "en": {
            "suptitle": "Spain Escaped Wave 1's Stagnation, Though 69% of Euro-Area Catch-Up Reflects Peer Deceleration",
            "t_a": "A. Ex-Real-Estate (A*10 ex-L) Hourly Productivity Shift-Share (%/yr)",
            "t_b": "B. Change in Share of Total Hours Worked in Spain: Wave 1 vs. Wave 2 (pp)",
            "ylab_a": "Annualized contribution to non-RE GVA/hour growth (pp / yr)",
            "xlab_b": "Change in sector's share of total economy hours worked (percentage points)",
            "c_within": "Within-sector productivity growth (ex-L)",
            "c_static": "Static between-sector shift (ex-L)",
            "c_inter": "Dynamic interaction (Baumol covariance)",
            "m_tot": "Constructed non-real-estate B1G/hour growth",
            "w1_bar": "Wave 1 Boom (1998–2007)",
            "w2_bar": "Wave 2 Clean Base (2019–2025)",
            "x_bars": [
                "ES\n1998–07",
                "EA20\n1998–07",
                "ES\n2016–25",
                "EA20\n2016–25",
                "ES\n2019–25",
                "EA20\n2019–25",
            ],
            "note_a": (
                "Ex-Real-Estate sensitivity (endpoint method):\n"
                "• 69.4% of ES–EA20 catch-up (1998–07 → 2019–25)\n"
                "  reflects EA20 slowdown (+1.27% → +0.41%/yr).\n"
                "• Constr. was 29% of Wave 1's dynamic drag (Ind. 27%).\n"
                "• Annual PYP chain 2019–25: +0.30 within / +0.08 realloc."
            ),
            "footer": (
                "Source: Eurostat ESA 2010 sectoral accounts (nama_10_a10 B1G CLV20_MEUR & nama_10_a10_e EMP_DC THS_HW). Ex-L removes market real estate "
                "plus imputed rents (€151.7B CLV20 in 2025). Constructed CLV20 sums are non-additive; see text for symmetric & annual PYP-chain checks."
            ),
        },
        "es": {
            "suptitle": "España superó el estancamiento de la 1.ª Ola, pero el 69% del acercamiento refleja el freno europeo",
            "t_a": "A. Shift-Share del VAB/hora sin Inmobiliarias (A*10 ex-L, %/año)",
            "t_b": "B. Cambio en la cuota de horas totales en España: 1.ª vs. 2.ª Ola (pp)",
            "ylab_a": "Contribución anualizada al VAB/hora sin inmobiliarias (pp / año)",
            "xlab_b": "Cambio en el peso del sector sobre el total de horas trabajadas (puntos porcentuales)",
            "c_within": "Productividad intrasectorial (ex-L)",
            "c_static": "Reasignación estática entre ramas (ex-L)",
            "c_inter": "Interacción dinámica (covarianza)",
            "m_tot": "Crecimiento VAB/hora construido sin inmob.",
            "w1_bar": "1.ª Ola / Boom (1998–2007)",
            "w2_bar": "2.ª Ola base limpia (2019–2025)",
            "x_bars": [
                "ES\n1998–07",
                "EA20\n1998–07",
                "ES\n2016–25",
                "EA20\n2016–25",
                "ES\n2019–25",
                "EA20\n2019–25",
            ],
            "note_a": (
                "Sensibilidad sin Inmobiliarias (extremos):\n"
                "• El 69,4% del cierre ES–EA20 (1998–07 → 2019–25)\n"
                "  refleja el freno de EA20 (+1,27% → +0,41%/año).\n"
                "• Constr.: 29% del lastre dinámico 1.ª Ola (Ind. 27%).\n"
                "• Cadena anual PYP 2019–25: +0,30 int. / +0,08 reasig."
            ),
            "footer": (
                "Fuente: Eurostat Cuentas Nacionales SEC 2010 (nama_10_a10 B1G CLV20_MEUR y nama_10_a10_e EMP_DC THS_HW). Ex-L retira inmobiliarias de "
                "mercado y rentas imputadas (151,7 mil M€ CLV20 en 2025). Suma CLV20 no aditiva; ver texto para sensibilidad simétrica y PYP anual."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.1), gridspec_kw={"width_ratios": [1.05, 1.15]})

    # Panel A: Shift-share stacked bars (EX_REAL_ESTATE_L)
    bar_keys = [
        ("1998-2007 (Wave 1)", "ES"),
        ("1998-2007 (Wave 1)", "EA20"),
        ("2016-2025 (Wave 2 Full)", "ES"),
        ("2016-2025 (Wave 2 Full)", "EA20"),
        ("2019-2025 (Wave 2 Clean Base)", "ES"),
        ("2019-2025 (Wave 2 Clean Base)", "EA20"),
    ]
    sub_ss = ss[ss["scope"] == "EX_REAL_ESTATE_L"].set_index(["window", "geo_code"]).loc[bar_keys].reset_index()
    x_a = np.arange(len(sub_ss))
    pos_b = np.zeros(len(sub_ss))
    neg_b = np.zeros(len(sub_ss))

    ax1.axhline(0, color="#334E68", lw=1.0)
    for col, color, lbl in [
        ("ann_within_sector_pct", PALETTE["eu"], labels["c_within"]),
        ("ann_static_reallocation_pct", PALETTE["accent_teal"], labels["c_static"]),
        ("ann_dynamic_interaction_pct", PALETTE["spain"], labels["c_inter"]),
    ]:
        vals = sub_ss[col].to_numpy()
        pv = np.where(vals >= 0, vals, 0.0)
        nv = np.where(vals < 0, vals, 0.0)
        ax1.bar(x_a, pv, bottom=pos_b, width=0.55, color=color, alpha=0.86, label=lbl)
        ax1.bar(x_a, nv, bottom=neg_b, width=0.55, color=color, alpha=0.86)
        pos_b += pv
        neg_b += nv

    ax1.scatter(x_a, sub_ss["ann_official_b1g_prod_pct"], color=PALETTE["neutral_dark"], marker="D", s=58, zorder=6, label=labels["m_tot"])
    for i, r in sub_ss.iterrows():
        top_y = max(pos_b[i], float(r["ann_official_b1g_prod_pct"]))
        ax1.text(
            i,
            top_y + 0.06,
            f"{r['ann_official_b1g_prod_pct']:+.2f}%",
            ha="center",
            va="bottom",
            fontsize=8.3,
            fontweight="bold" if r["geo_code"] == "ES" else "normal",
            color=PALETTE["spain"] if r["geo_code"] == "ES" else PALETTE["neutral_dark"],
        )

    ax1.set_xticks(x_a)
    ax1.set_xticklabels(labels["x_bars"])
    ax1.set_ylim(-1.35, 1.88)
    ax1.set_ylabel(labels["ylab_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor="white")
    ax1.text(
        0.98,
        0.025,
        labels["note_a"],
        transform=ax1.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.0,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )

    # Panel B: Paired horizontal bars of hours-share change (1998-2007 vs 2019-2025) across 10 NACE sectors
    s_w1 = sec[(sec["window"] == "1998-2007") & (sec["nace_r2"] != "TOTAL")].set_index("nace_r2")
    s_w2 = sec[(sec["window"] == "2019-2025") & (sec["nace_r2"] != "TOTAL")].set_index("nace_r2")
    sec_order = s_w2.sort_values("delta_hours_share_pp", ascending=True).index.tolist()

    yb = np.arange(len(sec_order))
    hb = 0.35
    ax2.axvline(0, color="#334E68", lw=1.0)
    ax2.barh(yb - hb / 2, s_w1.loc[sec_order, "delta_hours_share_pp"], height=hb, color="#94A3B8", alpha=0.85, label=labels["w1_bar"])
    ax2.barh(yb + hb / 2, s_w2.loc[sec_order, "delta_hours_share_pp"], height=hb, color=PALETTE["spain"], alpha=0.86, label=labels["w2_bar"])

    for i, code in enumerate(sec_order):
        v2 = float(s_w2.loc[code, "delta_hours_share_pp"])
        p25 = float(s_w2.loc[code, "prod_end_clv20_eur_hr"])
        xt = v2 + 0.12 if v2 >= 0 else v2 - 0.12
        ha = "left" if v2 >= 0 else "right"
        eur_lbl = f"€{p25:.0f}/h" if lang == "en" else f"{p25:.0f} €/h"
        ax2.text(xt, i + hb / 2, f"{v2:+.2f} pp ({eur_lbl})", va="center", ha=ha, fontsize=7.8, fontweight="bold", color=PALETTE["spain"])

    ax2.set_yticks(yb)
    ax2.set_yticklabels([nace_names[c] for c in sec_order])
    ax2.set_xlim(-6.2, 6.7)
    ax2.set_xlabel(labels["xlab_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)
    ax2.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="white")

    fig.suptitle(labels["suptitle"], fontsize=13.4, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig09_capital_dilution_and_housing_investment(lang: Lang) -> plt.Figure:
    """Fig 9 (H6): Productive net capital per hour worked (1998-2024) & Real dwelling GFCF per resident (1998-2025)."""
    es = pd.read_csv(PROCESSED_DIR / "summary_spain_capital_and_housing_intensity.csv")
    es98 = es[es["year"] >= 1998].copy()

    labels = {
        "en": {
            "suptitle": "Capital Dilution & Housing Bottleneck: Labor Scaled Faster Than Physical Capital and Homebuilding",
            "t_a": "A. Real Productive Net Capital per Hour Worked in Spain (Index 2019 = 100, 1998–2024)",
            "t_b": "B. Real Annual Dwelling Investment vs. Net Housing Stock per Resident (1998–2025)",
            "ylab_a": "Chain-linked volume per hour worked (Index 2019 = 100)",
            "ylab_b1": "Annual Dwelling GFCF per resident (CLV20 EUR, bars)",
            "ylab_b2": "Net Dwelling Capital Stock per resident (CLV20 k EUR, line)",
            "l_prod": "Non-residential productive net capital / hour (−2.3% in 19–24)",
            "l_mach": "Machinery & equipment net capital / hour (−1.8% in 19–24)",
            "l_ipp": "Intellectual property & software / hour (+18.8% in 19–24)",
            "b_gfcf": "Annual real dwelling investment / resident (GFCF N111G)",
            "l_hstk": "Net dwelling stock / resident (N111N, right axis)",
            "note_a": (
                "Numerator vs. denominator (non-res. net stock / hours):\n"
                "• 2007–13: stock +10.9%, hours −16.3% → +32.4%/hr.\n"
                "• 2019–24: stock +3.3%, hours +5.8% → −2.3%/hr\n"
                "  (−2.4% exact INE PYP chain; DE mach/hr +3.3%)."
            ),
            "note_b": (
                "Dwelling GFCF / resident (incl. renovations):\n"
                "• 2016–25: +40.3% (+49.2% agg.) | 2019–25: +1.2%.\n"
                "• 2022–25: +2.2% (€1,530 vs. €2,010 2007 peak).\n"
                "Note: Completions & rents are deferred to Phase 3."
            ),
            "footer": (
                "Source: Eurostat ESA 2010 Balance Sheets & GFCF (nama_10_nfa_st CLV20_MEUR net capital stocks 1998–2024; nama_10_an6 CLV20_MEUR "
                "annual GFCF 1998–2025; nama_10_a10_e THS_HW; nama_10_pe POP_NC). Matches INE Table 69074 within 0.05 MEUR (<0.00001% relative diff)."
            ),
        },
        "es": {
            "suptitle": "Dilución de capital físico y cuello residencial: el empleo creció más rápido que la inversión",
            "t_a": "A. Capital productivo neto real por hora (2019 = 100, 1998–2024)",
            "t_b": "B. Inversión anual y stock neto en vivienda por hab. (1998–2025)",
            "ylab_a": "Volumen encadenado por hora trabajada (Índice 2019 = 100)",
            "ylab_b1": "FBCF anual en vivienda por habitante (EUR CLV20, barras)",
            "ylab_b2": "Stock neto de vivienda por habitante (miles EUR CLV20, línea)",
            "l_prod": "Capital neto productivo no residencial / hora (−2,3% en 19–24)",
            "l_mach": "Maquinaria y bienes de equipo / hora (−1,8% en 19–24)",
            "l_ipp": "Propiedad intelectual y software / hora (+18,8% en 19–24)",
            "b_gfcf": "Inversión real anual en vivienda / hab. (FBCF N111G)",
            "l_hstk": "Stock neto residencial / hab. (N111N, eje dcho.)",
            "note_a": (
                "Numerador vs. denominador (capital no res. / horas):\n"
                "• 2007–13: stock +10,9%, horas −16,3% → +32,4%/h.\n"
                "• 2019–24: stock +3,3%, horas +5,8% → −2,3%/h\n"
                "  (−2,4% cadena exacta INE PYP; DE maq/h +3,3%)."
            ),
            "note_b": (
                "FBCF vivienda / habitante (incluye rehabilitación):\n"
                "• 2016–25: +40,3% (+49,2% total) | 2019–25: +1,2%.\n"
                "• 2022–25: +2,2% (1.530 € vs. pico 2.010 € en 2007).\n"
                "Nota: Viviendas terminadas y alquileres en Fase 3."
            ),
            "footer": (
                "Fuente: Eurostat Cuentas Patrimoniales y FBCF SEC 2010 (nama_10_nfa_st stocks netos CLV20_MEUR 1998–2024; nama_10_an6 FBCF anual "
                "CLV20_MEUR 1998–2025; nama_10_a10_e THS_HW; nama_10_pe POP_NC). Coincide con INE Tabla 69074 con margen <0,05 M€ (<0,00001% relativo)."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.0))

    # Panel A: Productive capital per hour (2019=100)
    es24 = es98.dropna(subset=["idx_2019_prod_cap_hr"])
    ax1.axhline(100, color="#334E68", lw=0.9, ls=":")
    ax1.axvline(2019, color="#CBD2D9", lw=0.9)
    ax1.plot(es24["year"], es24["idx_2019_prod_cap_hr"], color=PALETTE["spain"], lw=2.7, label=labels["l_prod"])
    ax1.plot(es24["year"], es24["idx_2019_mach_cap_hr"], color=PALETTE["eu"], lw=2.2, ls="--", label=labels["l_mach"])
    ax1.plot(es24["year"], es24["idx_2019_ipp_cap_hr"], color=PALETTE["accent_teal"], lw=2.2, label=labels["l_ipp"])

    ax1.text(
        1998.6,
        118.5,
        labels["note_a"],
        fontsize=8.1,
        va="top",
        ha="left",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFF5F5", "edgecolor": PALETTE["spain"], "lw": 0.8},
    )
    ax1.set_xlim(1998, 2024.8)
    ax1.set_ylim(35, 123)
    ax1.set_ylabel(labels["ylab_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="lower right", fontsize=8.3, frameon=True, facecolor="white")

    # Panel B: Dwelling GFCF per resident (bars) + Net dwelling stock per resident (right axis line)
    ax2_r = ax2.twinx()
    ax2_r.grid(False)
    ax2_r.spines["top"].set_visible(False)

    bar_cols = np.where(es98["year"] >= 2019, PALETTE["accent_amber"], "#94A3B8")
    b1 = ax2.bar(es98["year"], es98["dwelling_gfcf_per_res_eur"], width=0.68, color=bar_cols, alpha=0.78, label=labels["b_gfcf"])
    l1, = ax2_r.plot(
        es24["year"],
        es24["dwellings_net_cap_per_res_eur"] / 1000.0,
        color=PALETTE["spain"],
        lw=2.6,
        label=labels["l_hstk"],
    )

    ax2.text(
        2007.2,
        2335,
        labels["note_b"],
        fontsize=8.0,
        va="top",
        ha="left",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )
    ax2.set_xlim(1997.4, 2025.8)
    ax2.set_ylim(0, 2440)
    ax2_r.set_ylim(20, 46)
    ax2.set_ylabel(labels["ylab_b1"])
    ax2_r.set_ylabel(labels["ylab_b2"], color=PALETTE["spain"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)
    ax2.legend(handles=[b1, l1], loc="lower right", fontsize=8.2, frameon=True, facecolor="white")

    fig.suptitle(labels["suptitle"], fontsize=13.5, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig10_price_of_labor_macro_and_sectoral(lang: Lang) -> plt.Figure:
    """Fig 10 (H7-Part 1): Did labor-supply expansion deflate the macro & sectoral real price of labor?"""
    eu_comp = pd.read_csv(PROCESSED_DIR / "summary_eu_hourly_comp_and_prod.csv")
    es_c = eu_comp[(eu_comp["geo_code"] == "ES") & (eu_comp["year"] >= 1998)].sort_values("year").copy()
    ea_c = eu_comp[(eu_comp["geo_code"] == "EA20") & (eu_comp["year"] >= 1998)].sort_values("year").copy()

    for df_c in (es_c, ea_c):
        b19 = df_c[df_c["year"] == 2019].iloc[0]
        df_c["idx_prod"] = (df_c["prod_clv20_eur_per_hr"] / float(b19["prod_clv20_eur_per_hr"])) * 100.0
        df_c["idx_hicp_comp"] = (
            df_c["comp_real_hicp25_eur_per_sal_hr"] / float(b19["comp_real_hicp25_eur_per_sal_hr"])
        ) * 100.0
        df_c["idx_hicp_d11"] = (
            df_c["wages_d11_real_hicp25_eur_per_sal_hr"] / float(b19["wages_d11_real_hicp25_eur_per_sal_hr"])
        ) * 100.0

    sec_w = pd.read_csv(PROCESSED_DIR / "summary_spain_sectoral_wages_and_shifts.csv")
    s19 = sec_w[(sec_w["window"] == "2019-2025") & (sec_w["nace_r2"] != "TOTAL")].copy()
    ols_tbl = pd.read_csv(PROCESSED_DIR / "summary_sectoral_hours_wage_ols.csv").set_index("spec")
    ols_unw = ols_tbl.loc["ALL_10_UNWEIGHTED"]
    ols_w19 = ols_tbl.loc["WEIGHTED_2019_HOURS"]

    nace_short = {
        "en": {
            "A": "Agri (A)",
            "B-E": "Industry (B–E)",
            "F": "Construction (F)",
            "G-I": "Trade/Transp/Hosp (G–I)",
            "J": "Info & Tech (J)",
            "K": "Finance (K)",
            "L": "Real Estate (L)",
            "M_N": "Prof/Tech/Admin (M–N)",
            "O-Q": "Public/Health/Ed (O–Q)",
            "R-U": "Personal/Househ. (R–U)",
        },
        "es": {
            "A": "Agricultura (A)",
            "B-E": "Industria (B–E)",
            "F": "Construcción (F)",
            "G-I": "Comercio/Transp./Host. (G–I)",
            "J": "Info. y TIC (J)",
            "K": "Finanzas (K)",
            "L": "Inmobiliarias (L)",
            "M_N": "Prof./Cient./Aux. (M–N)",
            "O-Q": "Adm. Públ./San./Ed. (O–Q)",
            "R-U": "Hogar/Personales (R–U)",
        },
    }[lang]

    labels = {
        "en": {
            "suptitle": "Testing Labor-Price Deflation (Part 1): Real Hourly Compensation Outpaced Productivity After 2019",
            "t_a": "A. Real Hourly Output vs. Real HICP Hourly Compensation (Index 2019 = 100, 1998–2025)",
            "t_b": "B. Spain 2019–2025 Sectoral Hours Growth (%) vs. Real HICP Hourly Wage Growth (%/yr)",
            "ylab_a": "Index (2019 = 100)",
            "xlab_b": "Cumulative growth in total hours worked, 2019–2025 (%)",
            "ylab_b": "Annualized real HICP compensation / employee hour (% log / yr)",
            "es_w": "Spain: Real HICP comp. D1/hour (€25.35 → €26.69)",
            "es_d11": "Spain: Real HICP wages D11/hour (ex-employer SSC, +5.7%)",
            "es_p": "Spain: Real GVA/hour (+2.4% vs. 2019)",
            "ea_w": "Euro Area: Real HICP comp. D1/hour",
            "ea_p": "Euro Area: Real GVA/hour",
            "note_a": (
                "2019–2025 (Spain):\n"
                "• Real HICP D1/hr: +0.85%/yr (+5.3%)\n"
                "• Real HICP D11/hr (ex-SSC): +0.92%/yr (+5.7%)\n"
                "• Real hourly GVA: +0.40%/yr (+2.4%)\n"
                "→ Observed rise does not identify counterfactual."
            ),
            "note_b": (
                "Across 10 industries, hours growth and real hourly\n"
                "compensation growth show a negative but imprecise\n"
                f"association (OLS β = {ols_unw['slope']:.3f}, r = {ols_unw['pearson_r']:.2f}, p = {ols_unw['p_value']:.3f};\n"
                f"2019-hours-weighted β = {ols_w19['slope']:.3f}).\n"
                "Demand & composition prevent causal interpretation."
            ),
            "ols_lbl": f"Unweighted OLS fit (n = 10, β = {ols_unw['slope']:.3f})",
            "footer": (
                "Source: Eurostat National Accounts & HICP (nama_10_a10 D1, D11 & B1G; nama_10_a10_e SAL_DC & EMP_DC THS_HW; prc_hicp_aind). "
                "D11 excludes employer social contributions (D12). Total hours growth reflects equilibrium demand and supply, not an exogenous shock."
            ),
        },
        "es": {
            "suptitle": "Test de deflación salarial (Parte 1): la remuneración real por hora superó a la productividad tras 2019",
            "t_a": "A. VAB real por hora vs. remuneración real HICP por hora (Índice 2019 = 100, 1998–2025)",
            "t_b": "B. España 2019–2025: crecimiento de horas (%) vs. remuneración real por hora (%/año)",
            "ylab_a": "Índice (2019 = 100)",
            "xlab_b": "Crecimiento acumulado de horas totales trabajadas, 2019–2025 (%)",
            "ylab_b": "Crecimiento anualizado remuneración real HICP / hora asalariada (% log/año)",
            "es_w": "España: Remuneración real HICP D1/hora (25,35 → 26,69 €)",
            "es_d11": "España: Salarios reales D11/hora (sin cotiz. emp., +5,7%)",
            "es_p": "España: VAB real/hora (+2,4% vs. 2019)",
            "ea_w": "Eurozona: Remuneración real HICP D1/hora",
            "ea_p": "Eurozona: VAB real/hora",
            "note_a": (
                "2019–2025 (España):\n"
                "• D1 real HICP/h: +0,85%/año (+5,3%)\n"
                "• D11 real HICP/h (sin cotiz. emp.): +0,92%/año (+5,7%)\n"
                "• VAB real/hora: +0,40%/año (+2,4%)\n"
                "→ El alza observada no identifica el contrafactual."
            ),
            "note_b": (
                "Entre las 10 ramas, horas y remuneración real/hora\n"
                "muestran una relación negativa pero imprecisa\n"
                f"(MCO β = {ols_unw['slope']:.3f}, r = {ols_unw['pearson_r']:.2f}, p = {ols_unw['p_value']:.3f};\n"
                f"ponderada horas 2019 β = {ols_w19['slope']:.3f}).\n"
                "Demanda y composición impiden inferencia causal."
            ),
            "ols_lbl": f"Ajuste MCO no ponderado (n = 10, β = {ols_unw['slope']:.3f})",
            "footer": (
                "Fuente: Eurostat Cuentas Nacionales e HICP (nama_10_a10 D1, D11 y B1G; nama_10_a10_e SAL_DC y EMP_DC THS_HW; prc_hicp_aind). "
                "D11 excluye cotizaciones sociales a cargo del empleador (D12). Las horas reflejan equilibrio de oferta y demanda, no un shock exógeno."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.0))

    # Panel A: Trajectory 1998-2025
    ax1.axhline(100, color="#334E68", lw=0.9, ls=":")
    ax1.axvline(2019, color="#CBD2D9", lw=0.9)
    ax1.plot(es_c["year"], es_c["idx_hicp_comp"], color=PALETTE["spain"], lw=2.8, label=labels["es_w"])
    ax1.plot(es_c["year"], es_c["idx_hicp_d11"], color=PALETTE["accent_amber"], lw=1.9, ls=":", label=labels["es_d11"])
    ax1.plot(es_c["year"], es_c["idx_prod"], color=PALETTE["accent_teal"], lw=2.2, label=labels["es_p"])
    ax1.plot(ea_c["year"], ea_c["idx_hicp_comp"], color=PALETTE["eu"], lw=1.8, ls="--", label=labels["ea_w"])
    ax1.plot(ea_c["year"], ea_c["idx_prod"], color="#64748B", lw=1.6, ls="-.", label=labels["ea_p"])

    ax1.text(
        1998.6,
        107.6,
        labels["note_a"],
        fontsize=8.1,
        va="top",
        ha="left",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFF5F5", "edgecolor": PALETTE["spain"], "lw": 0.8},
    )
    ax1.set_xlim(1998, 2025.6)
    ax1.set_ylim(78.5, 109.5)
    ax1.set_ylabel(labels["ylab_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="lower right", fontsize=8.1, frameon=True, facecolor="white")

    # Panel B: Sectoral scatter (x = cumulative hours growth %, y = annualized real HICP wage growth %, size = hours share)
    ax2.axhline(0, color="#334E68", lw=0.9, ls=":")
    ax2.axvline(7.90, color="#94A3B8", lw=0.9, ls="--")  # Economy-wide hours growth +7.9%
    vline_lbl = "Total economy hours (+7.9%)" if lang == "en" else "Horas totales economía (+7,9%)"
    ax2.text(7.3, 3.68, vline_lbl, fontsize=7.5, color="#52606D", style="italic", ha="right", va="top")
    # Panel B: Uniform bubble palette (no unsupported 5-sector migrant tag) + unweighted OLS line
    sizes_b = s19["hours_share_end_pct"].to_numpy() * 22.0 + 55.0
    x_grid = np.linspace(-9.5, 37.0, 50)
    y_fit = float(ols_unw["intercept"]) + float(ols_unw["slope"]) * x_grid
    ax2.plot(x_grid, y_fit, color=PALETTE["spain"], lw=2.0, ls="--", alpha=0.85, zorder=3, label=labels["ols_lbl"])

    ax2.scatter(
        s19["cum_hours_growth_pct"],
        s19["ann_real_hicp_comp_hr_log_pct"],
        s=sizes_b,
        c=PALETTE["eu"],
        alpha=0.80,
        edgecolors="white",
        linewidth=1.2,
        zorder=5,
    )

    offsets = {
        "A": (1.0, 0.14),
        "F": (1.0, -0.22),
        "M_N": (1.1, 0.12),
        "R-U": (0.9, 0.24),
        "G-I": (-1.3, -0.28),
        "L": (-1.0, 0.16),
        "B-E": (1.0, -0.18),
        "K": (1.0, -0.18),
        "J": (-1.2, -0.26),
        "O-Q": (1.1, 0.22),
    }
    for _, r in s19.iterrows():
        code = r["nace_r2"]
        dx, dy = offsets.get(code, (0.8, 0.1))
        ha = "left" if dx >= 0 else "right"
        ax2.text(
            float(r["cum_hours_growth_pct"]) + dx,
            float(r["ann_real_hicp_comp_hr_log_pct"]) + dy,
            nace_short[code],
            fontsize=8.1,
            ha=ha,
            fontweight="normal",
            color="#243B53",
        )

    ax2.legend(loc="lower left", fontsize=8.0, frameon=True, facecolor="white")

    ax2.text(
        0.98,
        0.97,
        labels["note_b"],
        transform=ax2.transAxes,
        ha="right",
        va="top",
        fontsize=8.0,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )
    ax2.set_xlim(-11, 39)
    ax2.set_ylim(-1.15, 3.85)
    ax2.set_xlabel(labels["xlab_b"])
    ax2.set_ylabel(labels["ylab_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)

    fig.suptitle(labels["suptitle"], fontsize=13.3, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig11_wage_distribution_composition_and_selection(lang: Lang) -> plt.Figure:
    """Fig 11 (H7-Part 2): Decile concentration, median stagnation, Kitagawa batting-average drag, & selection bias."""
    dec = pd.read_csv(PROCESSED_DIR / "summary_wage_deciles_snapshots.csv")
    d25 = dec[(dec["year"] == 2025) & (dec["metric_type"] == "PCT_WITHIN_ORIGIN")].copy()
    d_nat = d25[d25["origin_group"] == "NATIVE_BORN"].sort_values("decile_num")
    d_for = d25[d25["origin_group"] == "FOREIGN_BORN"].sort_values("decile_num")

    kit = pd.read_csv(PROCESSED_DIR / "summary_kitagawa_real_wage_decomposition.csv")
    eaes = pd.read_csv(PROCESSED_DIR / "summary_eaes_real_wage_percentiles.csv")

    labels = {
        "en": {
            "suptitle": "Testing Labor-Price Deflation (Part 2): Compositional Drag, Median Compression, and Selection Bias",
            "t_a": "A. Employee Distribution Across Wage Deciles by Birthplace (2025, %)",
            "t_b": "B. Kitagawa Decomposition of Real Monthly Wage Change (Constant 2025 EUR)",
            "xlab_a": "National monthly wage decile (D1 = lowest 10%, D10 = highest 10%)",
            "ylab_a": "Share of group's salaried employees (%)",
            "ylab_b": "Contribution to mean real monthly wage change (2025 EUR / month)",
            "nat_d": "Spanish-born employees",
            "for_d": "Foreign-born employees (55.6% in D1–D4*)",
            "k_wn": "Within Spanish-born real wage change",
            "k_wf": "Within foreign-born real wage change",
            "k_comp": "Migrant-share composition ('batting-average' drag)",
            "k_net": "Observed headline mean real wage change",
            "k_wins": ["2006–09\nEnd Wave 1", "2009–14\nEuro Crisis", "2014–19\nRecovery", "2019–25\nWave 2", "2006–25\nFull 19y"],
            "note_a": (
                "Aligned 2019–2024 SMI vs. EAES (real 2025 EUR):\n"
                "• Statutory SMI: +26.0% nom. | +6.5% real HICP.\n"
                "• EAES P10: +13.6% | P25: +3.4% | P50: +1.8%\n"
                "  (vs. 2008: P50 +0.6%, P50/P10 2.05 → 2.04).\n"
                "Note: EAES excludes agriculture & domestic work."
            ),
            "note_b": (
                "Aggregate compositional accounting (2019–2025):\n"
                "• Within-group rose: NAT +3.8% | FOR +13.6%.\n"
                "• Rising FOR share (18.0→23.8%) shifts mean −€38/mo\n"
                "  (−€41 FT); this is NOT an individual wage cut.\n"
                "• Excl. dual citizens widens 2025 FT gap (−23.0 vs −20.6%)."
            ),
            "footer": (
                "Source: INE EPA Wage Subsample (Tables 82335, 82369, 82366, 2006–2025; *82335 pools full- & part-time monthly wages; FT-only "
                "2019–25 Kitagawa drag is −€41/mo) & INE EAES (Table 28191, 2008–2024), deflated with Eurostat HICP (constant 2025 EUR)."
            ),
        },
        "es": {
            "suptitle": "Test de deflación salarial (Parte 2): efecto composición, compresión mediana y sesgo de nacionalización",
            "t_a": "A. Distribución de asalariados por decil salarial según lugar de nacimiento (2025, %)",
            "t_b": "B. Descomposición Kitagawa del salario medio mensual real (EUR constantes 2025)",
            "xlab_a": "Decil salarial mensual nacional (D1 = 10% inferior, D10 = 10% superior)",
            "ylab_a": "Porcentaje de los asalariados de cada grupo (%)",
            "ylab_b": "Contribución al cambio del salario mensual real medio (EUR 2025 / mes)",
            "nat_d": "Asalariados nacidos en España",
            "for_d": "Nacidos en el extranjero (55,6% en D1–D4*)",
            "k_wn": "Mejora real interna: nacidos en España",
            "k_wf": "Mejora real interna: nacidos en el extranjero",
            "k_comp": "Efecto composición por peso migrante ('batting-average')",
            "k_net": "Cambio observado del salario real medio total",
            "k_wins": ["2006–09\nFin 1.ª Ola", "2009–14\nCrisis Euro", "2014–19\nRecuperac.", "2019–25\n2.ª Ola", "2006–25\nCiclo 19a"],
            "note_a": (
                "SMI vs. EAES alineados 2019–2024 (EUR reales 2025):\n"
                "• SMI legal: +26,0% nom. | +6,5% real HICP.\n"
                "• EAES P10: +13,6% | P25: +3,4% | P50: +1,8%\n"
                "  (vs. 2008: P50 +0,6%, P50/P10 2,05 → 2,04).\n"
                "Nota: EAES excluye agricultura y servicio doméstico."
            ),
            "note_b": (
                "Contabilidad de composición agregada (2019–2025):\n"
                "• Subida interna: NAT +3,8% | FOR +13,6%.\n"
                "• Mayor cuota FOR (18,0→23,8%) resta −38 €/mes a la media\n"
                "  (−41 € TC); NO equivale a recorte individual.\n"
                "• Excluir doble nac. amplía brecha TC (−23,0 vs −20,6%)."
            ),
            "footer": (
                "Fuente: INE EPA Salarios (Tablas 82335, 82369, 82366, 2006–2025; *82335 agrupa jornada completa y parcial; en tiempo completo el "
                "efecto composición 2019–25 es −41 €/mes) e INE EAES (Tabla 28191, 2008–2024), deflactados con HICP Eurostat (EUR constantes 2025)."
            ),
        },
    }[lang]

    _ = eaes  # verified in note_a metrics
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 6.1), gridspec_kw={"width_ratios": [1.0, 1.12]})

    # Panel A: Grouped bar chart across D1-D10
    xd = np.arange(1, 11)
    w_bar = 0.36
    ax1.axhline(10.0, color="#94A3B8", lw=0.9, ls=":")
    ax1.bar(xd - w_bar / 2, d_nat["value"], width=w_bar, color=PALETTE["eu"], alpha=0.86, label=labels["nat_d"])
    ax1.bar(xd + w_bar / 2, d_for["value"], width=w_bar, color=PALETTE["spain"], alpha=0.86, label=labels["for_d"])

    ax1.text(
        0.98,
        0.97,
        labels["note_a"],
        transform=ax1.transAxes,
        ha="right",
        va="top",
        fontsize=8.0,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )
    ax1.set_xticks(xd)
    ax1.set_xticklabels([f"D{i}" for i in xd])
    ax1.set_ylim(0, 23.8)
    ax1.set_xlabel(labels["xlab_a"])
    ax1.set_ylabel(labels["ylab_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="upper left", bbox_to_anchor=(0.01, 0.98), fontsize=8.0, frameon=True, facecolor="white")

    # Panel B: Kitagawa stacked bars
    xk = np.arange(len(kit))
    pos_k = np.zeros(len(kit))
    neg_k = np.zeros(len(kit))
    ax2.axhline(0, color="#334E68", lw=1.0)

    for col, color, lbl in [
        ("within_native_contrib_eur25", PALETTE["eu"], labels["k_wn"]),
        ("within_foreign_contrib_eur25", PALETTE["accent_teal"], labels["k_wf"]),
        ("composition_batting_avg_eur25", PALETTE["spain"], labels["k_comp"]),
    ]:
        vals = kit[col].to_numpy()
        pv = np.where(vals >= 0, vals, 0.0)
        nv = np.where(vals < 0, vals, 0.0)
        ax2.bar(xk, pv, bottom=pos_k, width=0.52, color=color, alpha=0.86, label=lbl)
        ax2.bar(xk, nv, bottom=neg_k, width=0.52, color=color, alpha=0.86)
        pos_k += pv
        neg_k += nv

    ax2.scatter(xk, kit["delta_total_real_wage_eur25"], color=PALETTE["neutral_dark"], marker="D", s=58, zorder=6, label=labels["k_net"])
    for i, r in kit.iterrows():
        net_v = float(r["delta_total_real_wage_eur25"])
        yt = pos_k[i] + 7.0 if net_v >= 0 else neg_k[i] - 16.0
        lbl_eur = f"{net_v:+.0f} €" if lang == "es" else (f"+€{abs(net_v):.0f}" if net_v >= 0 else f"−€{abs(net_v):.0f}")
        ax2.text(i, yt, lbl_eur, ha="center", fontsize=8.4, fontweight="bold", color=PALETTE["neutral_dark"])

    ax2.set_xticks(xk)
    ax2.set_xticklabels(labels["k_wins"])
    ax2.set_ylim(-230, 355)
    ax2.set_ylabel(labels["ylab_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)
    ax2.legend(loc="upper left", fontsize=7.9, frameon=True, facecolor="white")
    ax2.text(
        0.98,
        0.025,
        labels["note_b"],
        transform=ax2.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.9,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFF5F5", "edgecolor": PALETTE["spain"], "lw": 0.8},
    )

    fig.suptitle(labels["suptitle"], fontsize=13.2, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig12_age_sex_std_overqual_and_discontinuous(lang: Lang) -> plt.Figure:
    """Fig 12 (H3 & H4 Referee Diagnostics): 20-cell age-sex standardization, fijos discontinuos, & overqualification."""
    std = pd.read_csv(PROCESSED_DIR / "summary_lfs_age_sex_standardized.csv")
    std_emp = std[(std["year"] == 2025) & (std["indicator"] == "EMPLOYMENT_RATE_PCT")].copy()
    p_order_a = ["DE", "FR", "EU27_2020", "ES", "IT", "PT"]
    std_emp = std_emp.set_index("geo_code").loc[p_order_a].reset_index()

    fd = pd.read_csv(PROCESSED_DIR / "summary_epa_fijos_discontinuos.csv")
    fd_q = fd[(fd["period_type"] == "QUARTERLY") & (fd["unit"] == "PCT")].copy()
    fd_q["q_idx"] = fd_q["year"] + (fd_q["quarter"] - 1) * 0.25
    fd_tmp = fd_q[fd_q["contract_type_code"] == "TEMPORARY_TOTAL"].sort_values("q_idx")
    fd_disc = fd_q[fd_q["contract_type_code"] == "INDEFINITE_DISCONTINUOUS"].sort_values("q_idx")
    fd_perm = fd_q[fd_q["contract_type_code"] == "INDEFINITE_PERMANENT"].sort_values("q_idx")

    eoq = pd.read_csv(PROCESSED_DIR / "summary_overqualification_by_cob.csv")
    eoq25 = eoq[(eoq["age"] == "Y25-64") & (eoq["year"] == 2025)].copy()
    p_order_c = ["IT", "ES", "DE", "EU27_2020", "PT", "FR"]
    eoq25 = eoq25.set_index("geo_code").loc[p_order_c].reset_index()

    labels = {
        "en": {
            "suptitle": "Direct Diagnostics: Age-Sex Standardized Gaps, Contract Reclassification, and Tertiary Overqualification",
            "t_a": "A. FOR − NAT Employment Gap (2025, pp)",
            "t_b": "B. Spain Contract Subtypes (INE 65194, %)",
            "t_c": "C. Tertiary Overqualification (2025, 25–64, %)",
            "xlab_a": "Foreign-born minus native-born (pp)",
            "ylab_b": "Share of salaried employees (%)",
            "xlab_c": "Employed ISCED 5–8 in ISCO 4–9 (%)",
            "unadj": "Unadjusted 15–64",
            "std20": "Direct 5-yr age × sex std.",
            "l_tmp": "Temporary total",
            "l_disc": "Permanent discontinuous (fijo disc.)",
            "l_perm": "Permanent continuous (right axis)",
            "nat_c": "Native-born",
            "for_c": "Foreign-born (all)",
            "neu_c": "Non-EU-born",
            "footer": (
                "Source: Panel A: Eurostat EU-LFS (lfsa_ergacob) & migr_pop3ctb (10 five-year age bands × 2 sexes, 2025; PT covers 18 cells / 92.4% weight). "
                "Panel B: INE EPA Table 65194 (2019-Q1–2026-Q3; total salaried, not split by birthplace). Panel C: Eurostat lfsa_eoqgac (2025, ages 25–64)."
            ),
        },
        "es": {
            "suptitle": "Diagnósticos directos: estandarización edad-sexo, fijos discontinuos y sobrecualificación",
            "t_a": "A. Brecha empleo FOR − NAT (2025, pp)",
            "t_b": "B. Subtipos contractuales España (INE 65194, %)",
            "t_c": "C. Sobrecualificación terciaria (2025, 25–64, %)",
            "xlab_a": "Nacidos fuera menos nativos (pp)",
            "ylab_b": "Porcentaje de asalariados (%)",
            "xlab_c": "Ocupados CINE 5–8 en CNO 4–9 (%)",
            "unadj": "Bruto 15–64",
            "std20": "Estand. directa 5a × sexo",
            "l_tmp": "Temporal total",
            "l_disc": "Fijo discontinuo",
            "l_perm": "Indefinido permanente (eje dcho.)",
            "nat_c": "Nacidos en el país",
            "for_c": "Nacidos en el extranjero",
            "neu_c": "Nacidos fuera de la UE",
            "footer": (
                "Fuente: Panel A: Eurostat EU-LFS (lfsa_ergacob) y migr_pop3ctb (10 tramos quinquenales × 2 sexos, 2025; PT cubre 18 celdas / 92,4% peso). "
                "Panel B: INE EPA Tabla 65194 (2019-T1–2026-T3; total asalariados, sin desglose por nacimiento). Panel C: Eurostat lfsa_eoqgac (2025, 25–64 años)."
            ),
        },
    }[lang]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.4, 5.5), gridspec_kw={"width_ratios": [1.05, 1.15, 1.05]})

    # Panel A: Unadjusted 15-64 vs Direct 20-cell Age-Sex Standardized FOR - NAT employment gap
    ya = np.arange(len(p_order_a))
    ha = 0.34
    ax1.axvline(0, color="#334E68", lw=1.0)
    ax1.barh(ya + ha / 2, std_emp["published_unadj_gap_pp"], height=ha, color="#94A3B8", alpha=0.88, label=labels["unadj"])
    ax1.barh(ya - ha / 2, std_emp["std_for_minus_nat_pp"], height=ha, color=PALETTE["spain"], alpha=0.88, label=labels["std20"])
    for i, r in std_emp.iterrows():
        vs = float(r["std_for_minus_nat_pp"])
        xt = vs - 0.35 if vs < 0 else vs + 0.35
        ax1.text(xt, i - ha / 2, f"{vs:+.1f}", va="center", ha="right" if vs < 0 else "left", fontsize=7.9, fontweight="bold", color=PALETTE["spain"])
    ax1.set_yticks(ya)
    ax1.set_yticklabels([EU_COUNTERFACTUAL_PEERS[g][lang] + ("*" if g == "PT" else "") for g in p_order_a])
    for tick, code in zip(ax1.get_yticklabels(), p_order_a, strict=False):
        if code == "ES":
            tick.set_fontweight("bold")
            tick.set_color(PALETTE["spain"])
    ax1.set_xlim(-17.8, 6.2)
    ax1.set_ylim(-1.35, len(p_order_a) - 0.35)
    ax1.set_xlabel(labels["xlab_a"])
    ax1.set_title(labels["t_a"], fontsize=10.6, loc="left", pad=10)
    ax1.legend(loc="lower left", fontsize=7.8, frameon=True, facecolor="white")

    # Panel B: INE EPA 65194 Contract subtypes (2019-Q1 to 2026-Q3)
    ax2_r = ax2.twinx()
    ax2_r.grid(False)
    ax2_r.spines["top"].set_visible(False)
    ax2.axvline(2022.0, color="#B45309", lw=1.0, ls=":")
    l1, = ax2.plot(fd_tmp["q_idx"], fd_tmp["value"], color=PALETTE["spain"], lw=2.3, label=labels["l_tmp"])
    l2, = ax2.plot(fd_disc["q_idx"], fd_disc["value"], color=PALETTE["accent_amber"], lw=2.4, label=labels["l_disc"])
    l3, = ax2_r.plot(fd_perm["q_idx"], fd_perm["value"], color=PALETTE["eu"], lw=2.0, ls="--", label=labels["l_perm"])
    ax2.text(
        2022.15,
        25.8,
        "2022\nReform" if lang == "en" else "Reforma\n2022",
        fontsize=7.6,
        color="#92400E",
        va="top",
    )
    ax2.text(
        2022.4,
        6.5,
        "Fijos disc.: 2.2% ('19)\n→ 3.6% ('25, +303k)" if lang == "en" else "Fijos disc.: 2,2% ('19)\n→ 3,6% ('25, +303 mil)",
        fontsize=7.6,
        color="#7C2D12",
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.7},
    )
    ax2.set_xlim(2019, 2026.7)
    ax2.set_ylim(0, 30)
    ax2_r.set_ylim(68, 86)
    ax2.xaxis.set_major_locator(mticker.MultipleLocator(2))
    ax2.set_ylabel(labels["ylab_b"])
    ax2_r.set_ylabel("%", color=PALETTE["eu"])
    ax2.set_title(labels["t_b"], fontsize=10.6, loc="left", pad=10)
    ax2.legend(handles=[l1, l2, l3], loc="center left", bbox_to_anchor=(0.01, 0.56), fontsize=7.6, frameon=True, facecolor="white")

    # Panel C: Tertiary overqualification by country of birth (2025, 25-64)
    yc = np.arange(len(p_order_c))
    hc = 0.34
    ax3.barh(yc - hc / 2, eoq25["NAT"], height=hc, color=PALETTE["eu"], alpha=0.86, label=labels["nat_c"])
    ax3.barh(yc + hc / 2, eoq25["FOR"], height=hc, color=PALETTE["spain"], alpha=0.86, label=labels["for_c"])
    ax3.scatter(eoq25["NEU27_2020_FOR"], yc + hc / 2, color="#111827", marker="D", s=28, zorder=6, label=labels["neu_c"])
    for i, r in eoq25.iterrows():
        vf = float(r["FOR"])
        vn = float(r["NAT"])
        vneu = float(r["NEU27_2020_FOR"])
        ax3.text(max(vf, vneu) + 1.0, i + hc / 2, f"{vf:.1f}%", va="center", fontsize=7.8, fontweight="bold" if r["geo_code"] == "ES" else "normal", color=PALETTE["spain"])
        ax3.text(vn + 1.0, i - hc / 2, f"{vn:.1f}%", va="center", fontsize=7.6, color=PALETTE["eu"])
    ax3.set_yticks(yc)
    ax3.set_yticklabels([EU_COUNTERFACTUAL_PEERS[g][lang] for g in p_order_c])
    for tick, code in zip(ax3.get_yticklabels(), p_order_c, strict=False):
        if code == "ES":
            tick.set_fontweight("bold")
            tick.set_color(PALETTE["spain"])
    ax3.set_xlim(0, 62)
    ax3.set_xlabel(labels["xlab_c"])
    ax3.set_title(labels["t_c"], fontsize=10.6, loc="left", pad=10)
    ax3.legend(loc="upper right", fontsize=7.7, frameon=True, facecolor="white")

    fig.suptitle(labels["suptitle"], fontsize=13.0, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"])
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def main() -> None:
    specs = [
        ("fig06_lfs_participation_and_precarity", plot_fig06_lfs_participation_and_precarity),
        ("fig07_occupational_ladder_and_education", plot_fig07_occupational_ladder_and_education),
        ("fig08_sectoral_shift_share_wave1_vs_wave2", plot_fig08_sectoral_shift_share_wave1_vs_wave2),
        ("fig09_capital_dilution_and_housing_investment", plot_fig09_capital_dilution_and_housing_investment),
        ("fig10_price_of_labor_macro_and_sectoral", plot_fig10_price_of_labor_macro_and_sectoral),
        ("fig11_wage_distribution_composition_and_selection", plot_fig11_wage_distribution_composition_and_selection),
        ("fig12_age_sex_std_overqual_and_discontinuous", plot_fig12_age_sex_std_overqual_and_discontinuous),
    ]
    for stem, fn in specs:
        saved = render_bilingual_figure(stem, fn)
        print(f"[Viz Phase 2] Rendered {stem} -> EN: {len(saved['en'])} files, ES: {len(saved['es'])} files")


if __name__ == "__main__":
    main()
