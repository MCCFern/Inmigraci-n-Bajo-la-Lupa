"""Generate bilingual (EN/ES) Phase 1 editorial figures for Spain Migration & Economic Growth.

Outputs (in both `report/en/figures/` and `report/es/figures/` as `.png` and `.svg`):
- `fig01_demographic_transition_1960_2025`
- `fig02_origin_blindspot_and_working_age`
- `fig03_aggregate_vs_percapita_trajectories`
- `fig04_macro_growth_decomposition_regimes`
- `fig05_robustness_windows_and_dependency`
"""

from __future__ import annotations

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from src.config import EU_COUNTERFACTUAL_PEERS, PROCESSED_DIR
from src.viz.theme import PALETTE, Lang, render_bilingual_figure


def _add_source_footer(fig: plt.Figure, text: str, y: float = -0.02) -> None:
    fig.text(
        0.01,
        y,
        text,
        fontsize=8.5,
        color="#52606D",
        style="italic",
        ha="left",
        va="top",
    )


def plot_fig01_demographic_transition(lang: Lang) -> plt.Figure:
    """Fig 1: 65 years of Spanish demographic balance (1960-2025) — natural change vs net migration."""
    df = pd.read_csv(PROCESSED_DIR / "summary_spain_demo_1960_2025.csv")
    years = df["year"].to_numpy()
    nat_k = df["NATGROW"].to_numpy() / 1_000.0
    mig_k = df["CNMIGRAT"].to_numpy() / 1_000.0
    tot_k = df["GROW"].to_numpy() / 1_000.0

    labels = {
        "en": {
            "suptitle": "Spain's 65-Year Demographic Reversal: From Emigrant Nation to Migration-Driven Growth",
            "subtitle": "Annual population change components in Spain (thousands of persons, 1960–2025)",
            "mig_pos": "Net migration (+ statistical adj.)",
            "nat_line": "Natural balance (births − deaths)",
            "tot_line": "Total population change",
            "ylabel": "Thousands of persons per year",
            "r1": "1960–1975\nBaby boom (+390k/yr)\n& net emigration (−39k/yr)",
            "r2": "Wave 1 (1998–2008)\n+5.37M net migrants\n(+488k/yr)",
            "r3": "2012–2015\nCrisis net outflow (−503k)\n[2009–15 net: −224k]",
            "r4": "2015 & 2017+: Deaths\nsurpass births (−121k/yr in 22–25)",
            "r5": "Wave 2 Surge (2022–2025)\n+2.59M net migrants (+647k/yr)\nvs. −484k natural deficit",
            "footer": (
                "Source: Eurostat (demo_gind, 1960–2025). Note: CNMIGRAT equals net migration plus statistical adjustments "
                "(census/register reconciliations explain 1967/1970 spikes and 1990s smoothing). 2024–2025 carry provisional flags (p)."
            ),
        },
        "es": {
            "suptitle": "El giro demográfico de España en 65 años: de país de emigrantes a motor migratorio",
            "subtitle": "Componentes anuales del cambio poblacional en España (miles de personas, 1960–2025)",
            "mig_pos": "Saldo migratorio neto (+ ajuste estad.)",
            "nat_line": "Saldo vegetativo (nacimientos − defunciones)",
            "tot_line": "Variación poblacional total",
            "ylabel": "Miles de personas al año",
            "r1": "1960–1975\nBaby boom (+390 mil/año)\ny emigración neta (−39 mil/año)",
            "r2": "1.ª Ola (1998–2008)\n+5,37 M saldo migratorio\n(+488 mil/año)",
            "r3": "2012–2015\nSalida neta en crisis (−503 mil)\n[2009–15 neto: −224 mil]",
            "r4": "2015 y 2017+: Defunciones\nsuperan a nacimientos",
            "r5": "2.ª Ola post-COVID (2022–2025)\n+2,59 M saldo migratorio (+647 mil/año)\nfrente a −484 mil de saldo vegetativo",
            "footer": (
                "Fuente: Eurostat (demo_gind, 1960–2025). Nota: CNMIGRAT mide saldo migratorio más ajustes estadísticos "
                "censales/padronales (visibles en 1967/1970 y años 90). 2024–2025 incluyen datos provisionales (flag p)."
            ),
        },
    }[lang]

    fig, ax = plt.subplots(figsize=(12.5, 6.2))

    # Shaded historical wave backdrops
    ax.axvspan(1998, 2008.5, color="#FDE8E8", alpha=0.55, zorder=0)
    ax.axvspan(2021.5, 2025.5, color="#FEF3C7", alpha=0.60, zorder=0)

    ax.axhline(0, color="#334E68", linewidth=1.0, zorder=1)

    bar_colors = np.where(mig_k >= 0, PALETTE["spain"], "#9AA5B1")
    ax.bar(years, mig_k, width=0.72, color=bar_colors, alpha=0.78, zorder=2)

    line_nat, = ax.plot(years, nat_k, color=PALETTE["accent_teal"], linewidth=2.5, label=labels["nat_line"], zorder=4)
    ax.fill_between(
        years,
        0,
        nat_k,
        where=(nat_k < 0),
        interpolate=True,
        color=PALETTE["accent_teal"],
        alpha=0.15,
        zorder=1,
    )
    line_tot, = ax.plot(
        years,
        tot_k,
        color=PALETTE["neutral_dark"],
        linewidth=1.8,
        linestyle="--",
        label=labels["tot_line"],
        zorder=5,
    )

    mig_patch = mpatches.Patch(color=PALETTE["spain"], alpha=0.78, label=labels["mig_pos"])

    # Clean non-overlapping annotations placed in open chart regions
    ax.text(1967.5, 620, labels["r1"], fontsize=8.8, color="#334E68", ha="center", va="top")
    ax.annotate(
        labels["r2"],
        xy=(2003.5, 720),
        xytext=(1991.5, 835),
        fontsize=8.9,
        fontweight="bold",
        color=PALETTE["spain"],
        ha="center",
        va="top",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFF5F5", "edgecolor": PALETTE["spain"], "lw": 0.8},
        arrowprops={"arrowstyle": "->", "color": PALETTE["spain"], "lw": 1.0},
    )
    ax.annotate(
        labels["r3"],
        xy=(2012.5, -145),
        xytext=(2005.5, -245),
        fontsize=8.6,
        color="#334E68",
        ha="center",
        arrowprops={"arrowstyle": "->", "color": "#52606D", "lw": 0.9},
    )
    ax.annotate(
        labels["r4"],
        xy=(2015, -4),
        xytext=(2013.2, 430),
        fontsize=8.5,
        color=PALETTE["accent_teal"],
        fontweight="bold",
        ha="center",
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "edgecolor": PALETTE["accent_teal"], "lw": 0.7},
        arrowprops={"arrowstyle": "->", "color": PALETTE["accent_teal"], "lw": 1.0},
    )
    ax.annotate(
        labels["r5"],
        xy=(2023.0, 680),
        xytext=(2016.5, 935),
        fontsize=8.8,
        fontweight="bold",
        color="#92400E",
        ha="center",
        va="top",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
        arrowprops={"arrowstyle": "->", "color": "#B45309", "lw": 1.0},
    )

    ax.set_xlim(1959, 2026.2)
    ax.set_ylim(-310, 990)
    ax.set_ylabel(labels["ylabel"])
    ax.xaxis.set_major_locator(mticker.MultipleLocator(5))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):+,}" if x != 0 else "0"))
    ax.legend(handles=[mig_patch, line_nat, line_tot], loc="upper left", ncol=3, bbox_to_anchor=(0.0, 1.02))

    fig.suptitle(labels["suptitle"], fontsize=14, fontweight="bold", x=0.01, ha="left", y=0.99)
    ax.set_title(labels["subtitle"], fontsize=10.5, fontweight="normal", color="#52606D", loc="left", pad=22)
    _add_source_footer(fig, labels["footer"], y=-0.03)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig02_origin_blindspot_and_working_age(lang: Lang) -> plt.Figure:
    """Fig 2: Foreign-born vs citizenship naturalization wedge (Panel A) & 15-64 replacement (Panel B)."""
    ecp = pd.read_csv(PROCESSED_DIR / "summary_spain_naturalization_2x2_ecp.csv")
    ecp["date"] = pd.to_datetime(ecp["time_period"])

    wa = pd.read_csv(PROCESSED_DIR / "summary_working_age_counterfactual.csv")
    wa19 = wa[wa["window"] == "2019-2025"].copy()
    wa19["country_label"] = wa19["geo_code"].map(lambda c: EU_COUNTERFACTUAL_PEERS[c][lang])
    wa19 = wa19.sort_values("pct_change_total", ascending=True)

    labels = {
        "en": {
            "suptitle": "Who Counts as an Immigrant—and Observed Working-Age (15–64) Stock Changes",
            "t_a": "A. Spain's Citizenship Gap: Foreign-Born vs. Foreign Passport (2002–2026)",
            "t_b": "B. Working-Age Population (15–64) Stock Change by Birthplace (2019–2025, %)",
            "fb_line": "Foreign-born residents (% of total pop.)",
            "fc_line": "Foreign citizenship (% of total pop.)",
            "wedge_fill": "Net definition gap (% foreign-born − % foreign citizen)",
            "ylabel_a": "Share of resident population (%)",
            "xlabel_b": "Descriptive contribution to 1 Jan 2019–1 Jan 2025 working-age (15–64) change (pp)",
            "nat_bar": "Native-born (15–64) stock change",
            "for_bar": "Foreign-born (15–64) stock change",
            "unk_bar": "Unknown birthplace residual (DE/EU-27)",
            "net_dot": "Net total 15–64 change (%)",
            "callout_a": (
                "Oct 2026 (INE ECP, p):\n"
                "• Foreign-born: 10.43M (20.9%)\n"
                "• Foreign citizen: 7.52M (15.1%)\n"
                "• Net gap: 5.8 pp (2.91M)\n"
                "→ 3.44M ES citizens born abroad*\n"
                "  (−0.52M foreign cit. born in ES)"
            ),
            "footer": (
                "Source: Panel A: INE ECP (Table 79273, 2002-Q1 to 2026-Q4, 2026-Q2..Q4 provisional; *table cross-classifies current citizenship × "
                "birthplace without distinguishing acquisition route). Panel B: Eurostat (migr_pop3ctb, 1 Jan 2019–1 Jan 2025; PT demographic series carries a 2022 break 'b')."
            ),
        },
        "es": {
            "suptitle": "A quién medimos como inmigrante — y cambio observado en población en edad de trabajar (15–64)",
            "t_a": "A. El ángulo muerto de la nacionalidad en España (2002–2026)",
            "t_b": "B. Variación de la población en edad de trabajar (15–64) por lugar de nacimiento (2019–2025, %)",
            "fb_line": "Nacidos en el extranjero (% pob. total)",
            "fc_line": "Nacionalidad extranjera (% pob. total)",
            "wedge_fill": "Brecha neta de definición (% nacidos fuera − % nac. extranjera)",
            "ylabel_a": "Porcentaje de la población residente (%)",
            "xlabel_b": "Contribución descriptiva a la variación 1 ene 2019–1 ene 2025 de la pob. 15–64 (pp)",
            "nat_bar": "Nacidos en el país (15–64): cambio de stock",
            "for_bar": "Nacidos en el extranjero (15–64): cambio de stock",
            "unk_bar": "Lugar nac. desconocido (DE/UE-27)",
            "net_dot": "Variación neta total 15–64 (%)",
            "callout_a": (
                "Oct 2026 (INE ECP, p):\n"
                "• Nacidos fuera: 10,43 M (20,9%)\n"
                "• Nac. extranjera: 7,52 M (15,1%)\n"
                "• Brecha neta: 5,8 pp (2,91 M)\n"
                "→ 3,44 M españoles nac. fuera*\n"
                "  (−0,52 M extr. nacidos en ES)"
            ),
            "footer": (
                "Fuente: Panel A: INE ECP (Tabla 79273, 2002-T1 a 2026-T4, 2026-T2..T4 prov.; *cruza nacionalidad actual × país de nacimiento "
                "sin identificar vía de adquisición). Panel B: Eurostat (migr_pop3ctb, 1 ene 2019–1 ene 2025; la serie demográfica de PT incluye ruptura 'b' en 2022)."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.9), gridspec_kw={"width_ratios": [1.08, 1.0]})

    # Panel A: Naturalization wedge
    ax1.plot(ecp["date"], ecp["pct_foreign_born"], color=PALETTE["spain"], lw=2.5, label=labels["fb_line"])
    ax1.plot(
        ecp["date"],
        ecp["pct_foreign_citizen"],
        color=PALETTE["eu"],
        lw=2.2,
        ls="--",
        label=labels["fc_line"],
    )
    ax1.fill_between(
        ecp["date"],
        ecp["pct_foreign_citizen"],
        ecp["pct_foreign_born"],
        color=PALETTE["accent_amber"],
        alpha=0.22,
        label=labels["wedge_fill"],
    )
    ax1.text(
        pd.Timestamp("2003-03-01"),
        20.8,
        labels["callout_a"],
        fontsize=8.6,
        va="top",
        ha="left",
        bbox={"boxstyle": "round,pad=0.45", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.9},
    )
    ax1.set_ylim(4, 22.5)
    ax1.set_ylabel(labels["ylabel_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="lower right", fontsize=8.6)

    # Panel B: Working-age 15-64 counterfactual stacked bars (exact additive partition NAT + FOR + UNK == TOTAL)
    y_pos = np.arange(len(wa19))
    ax2.axvline(0, color="#334E68", lw=1.0)

    pos_left = np.zeros(len(wa19))
    neg_left = np.zeros(len(wa19))
    for col, color, alpha, lbl in [
        ("contrib_native_pp", "#7A8B99", 0.85, labels["nat_bar"]),
        ("contrib_foreign_pp", PALETTE["spain"], 0.82, labels["for_bar"]),
        ("contrib_unknown_pp", PALETTE["accent_amber"], 0.80, labels["unk_bar"]),
    ]:
        vals = wa19[col].to_numpy()
        pos_v = np.where(vals >= 0, vals, 0.0)
        neg_v = np.where(vals < 0, vals, 0.0)
        ax2.barh(y_pos, pos_v, left=pos_left, height=0.56, color=color, alpha=alpha, label=lbl)
        ax2.barh(y_pos, neg_v, left=neg_left, height=0.56, color=color, alpha=alpha)
        pos_left += pos_v
        neg_left += neg_v

    ax2.scatter(
        wa19["pct_change_total"],
        y_pos,
        color=PALETTE["neutral_dark"],
        s=55,
        zorder=5,
        marker="D",
        label=labels["net_dot"],
    )

    for idx, (_, row) in enumerate(wa19.iterrows()):
        net = row["pct_change_total"]
        x_txt = pos_left[idx] + 0.35 if net >= 0 else neg_left[idx] - 0.35
        ha = "left" if net >= 0 else "right"
        weight = "bold" if row["geo_code"] == "ES" else "normal"
        ax2.text(
            x_txt,
            idx,
            f"{net:+.1f}%",
            va="center",
            ha=ha,
            fontsize=8.8,
            fontweight=weight,
            color=PALETTE["spain"] if row["geo_code"] == "ES" else PALETTE["neutral_dark"],
        )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(wa19["country_label"])
    for tick, code in zip(ax2.get_yticklabels(), wa19["geo_code"], strict=False):
        if code == "ES":
            tick.set_fontweight("bold")
            tick.set_color(PALETTE["spain"])
    ax2.set_xlim(-7.2, 15.2)
    ax2.set_xlabel(labels["xlabel_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)
    ax2.legend(loc="lower right", fontsize=8.5)

    fig.suptitle(labels["suptitle"], fontsize=13.8, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"], y=-0.03)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def plot_fig03_aggregate_vs_percapita_trajectories(lang: Lang) -> plt.Figure:
    """Fig 3: Aggregate real GDP vs Real GDP per capita (2019=100) vs 30-year PPS convergence (EU27=100)."""
    df = pd.read_csv(PROCESSED_DIR / "summary_macro_indexed_series.csv")

    labels = {
        "en": {
            "suptitle": "Aggregate Miracle or Scale Optical Illusion? Headline GDP vs. Per-Capita Reality",
            "t1": "A. Aggregate Real GDP\n(Index 2019 = 100, 2014–2025)",
            "t2": "B. Real GDP per Capita\n(Index 2019 = 100, 2014–2025)",
            "t3": "C. 30-Year Living Standard Convergence\n(GDP per capita in PPS, EU-27 = 100, 1995–2025)",
            "trap_note": "2020 crash (−11.4% per cap;\n−10.9% GDP) makes 2021-base\ngrowth look 3× faster",
            "pps_note": "1995: 91.4  →  2006 peak: 104.9  →  2025: 91.4",
            "footer": (
                "Source: Eurostat National Accounts (nama_10_gdp, nama_10_pe POP_NC, nama_10_pc). Panels A & B use constant-price chain-linked "
                "volumes (2020 ref). Panel C uses current-price spatial PPS (EU27_2020 = 100, reflecting relative price/terms-of-trade shifts)."
            ),
        },
        "es": {
            "suptitle": "¿Milagro macroeconómico o efecto escala? PIB total frente a la realidad per cápita",
            "t1": "A. PIB real agregado\n(Índice 2019 = 100, 2014–2025)",
            "t2": "B. PIB real per cápita\n(Índice 2019 = 100, 2014–2025)",
            "t3": "C. Convergencia en nivel de vida en 30 años\n(PIB per cápita en PPS, UE-27 = 100, 1995–2025)",
            "trap_note": "El desplome de 2020 (−11,4% p.c.;\n−10,9% PIB) hace que medir desde\n2021 multiplique ×3 la tasa anual",
            "pps_note": "1995: 91,4  →  pico 2006: 104,9  →  2025: 91,4",
            "footer": (
                "Fuente: Eurostat Cuentas Nacionales (nama_10_gdp, nama_10_pe POP_NC, nama_10_pc). Paneles A y B en volumen encadenado "
                "(ref. 2020). Panel C en PPS corrientes (UE27_2020 = 100, incorpora variaciones de precios relativos/relación de intercambio)."
            ),
        },
    }[lang]

    style_map = {
        "ES": (PALETTE["spain"], 2.8, "-", 6),
        "EA20": (PALETTE["eu"], 2.1, "--", 5),
        "IT": ("#008080", 1.7, "-", 4),
        "PT": ("#D97706", 1.6, "-", 4),
        "FR": ("#64748B", 1.5, "-", 3),
        "DE": ("#94A3B8", 1.5, "-.", 3),
    }

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.0, 5.6))

    sub_recent = df[df["year"].between(2014, 2025)]
    for geo, (color, lw, ls, z) in style_map.items():
        g = sub_recent[sub_recent["geo_code"] == geo]
        lbl = EU_COUNTERFACTUAL_PEERS[geo][lang]
        ax1.plot(g["year"], g["idx_2019_gdp_real"], color=color, lw=lw, ls=ls, zorder=z, label=lbl)
        ax2.plot(g["year"], g["idx_2019_gdp_pc"], color=color, lw=lw, ls=ls, zorder=z, label=lbl)

    for ax, col in [(ax1, "idx_2019_gdp_real"), (ax2, "idx_2019_gdp_pc")]:
        ax.axhline(100, color="#334E68", lw=0.9, ls=":")
        ax.axvline(2019, color="#CBD2D9", lw=0.9)
        ax.set_xlim(2014, 2026.5)
        ax.set_ylim(85, 114.5)
        # Direct end-of-line labels for key series
        y25 = sub_recent[sub_recent["year"] == 2025].set_index("geo_code")[col]
        # Stagger slightly to prevent collisions
        placed_y: list[float] = []
        for geo in sorted(style_map.keys(), key=lambda k: float(y25.get(k, 0)), reverse=True):
            val = float(y25[geo])
            adj_val = val
            for py in placed_y:
                if abs(adj_val - py) < 1.15:
                    adj_val = py - 1.15
            placed_y.append(adj_val)
            ax.text(
                2025.18,
                adj_val,
                f"{geo} {val:.1f}",
                fontsize=8.0,
                fontweight="bold" if geo in ("ES", "EA20") else "normal",
                color=style_map[geo][0],
                va="center",
            )

    ax2.annotate(
        labels["trap_note"],
        xy=(2020, 88.8),
        xytext=(2014.4, 108.5),
        fontsize=8.1,
        color="#7C2D12",
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FEF3C7", "edgecolor": "#F59E0B", "lw": 0.7},
        arrowprops={"arrowstyle": "->", "color": "#B45309", "lw": 0.9},
    )

    # Panel C: 1995-2025 PPS EU27=100
    ax3.axhline(100, color="#334E68", lw=1.1, ls=":")
    for geo, (color, lw, ls, z) in style_map.items():
        g = df[df["geo_code"] == geo].dropna(subset=["gdp_pc_pps_idx_eu27_100"])
        ax3.plot(g["year"], g["gdp_pc_pps_idx_eu27_100"], color=color, lw=lw, ls=ls, zorder=z)

    y25_pps = df[df["year"] == 2025].set_index("geo_code")["gdp_pc_pps_idx_eu27_100"]
    placed_pps: list[float] = []
    for geo in sorted(style_map.keys(), key=lambda k: float(y25_pps.get(k, 0)), reverse=True):
        val = float(y25_pps[geo])
        adj_val = val
        for py in placed_pps:
            if abs(adj_val - py) < 2.2:
                adj_val = py - 2.2
        placed_pps.append(adj_val)
        ax3.text(
            2025.4,
            adj_val,
            f"{geo} {val:.1f}",
            fontsize=8.0,
            fontweight="bold" if geo in ("ES", "EA20") else "normal",
            color=style_map[geo][0],
            va="center",
        )

    ax3.text(
        1995.8,
        69.2,
        labels["pps_note"],
        fontsize=8.3,
        fontweight="bold",
        color=PALETTE["spain"],
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FDE8E8", "edgecolor": PALETTE["spain"], "lw": 0.7},
    )
    ax3.set_xlim(1995, 2029.2)
    ax3.set_ylim(67, 136)

    ax1.set_title(labels["t1"], fontsize=10.8, loc="left", pad=10)
    ax2.set_title(labels["t2"], fontsize=10.8, loc="left", pad=10)
    ax3.set_title(labels["t3"], fontsize=10.8, loc="left", pad=10)
    ax1.legend(loc="upper left", fontsize=8.2, ncol=2)

    fig.suptitle(labels["suptitle"], fontsize=13.8, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"], y=-0.03)
    fig.tight_layout(rect=(0, 0.02, 1, 0.93))
    return fig


def plot_fig04_macro_growth_decomposition(lang: Lang) -> plt.Figure:
    """Fig 4: Exact 4-factor log-additive decomposition of real GDP growth across Spain regimes & EU peers."""
    decomp = pd.read_csv(PROCESSED_DIR / "summary_macro_decomposition.csv")

    labels = {
        "en": {
            "suptitle": "Accounting Anatomy of Spanish Growth: Population Scale, Jobs per Resident, Hours, and Productivity",
            "t_a": "A. Spain Across Four Macro Regimes (Annualized log %, 1998–2025)",
            "t_b": "B. Post-COVID Cycle Cross-Country Accounting (2019–2025, Annualized log %)",
            "c_pop": "Population scale  Δln(Pop)",
            "c_emp": "Employed per resident  Δln(Emp/Pop)",
            "c_hrs": "Hours per worker  Δln(Hours/Emp)",
            "c_prd": "Hourly productivity  Δln(GDP/Hour)",
            "m_gdp": "Total Real GDP growth",
            "m_pc": "Real GDP per capita growth",
            "ylabel": "Annualized accounting contribution (log percentage points / yr)",
            "reg_map": {
                "1998-2007 (Wave 1 Boom)": "Wave 1 Boom\n(1998–2007)",
                "2007-2013 (Euro Crisis)": "Euro Crisis\n(2007–2013)",
                "2013-2019 (Pre-COVID Recovery)": "Recovery\n(2013–2019)",
                "2019-2025 (Post-COVID Clean Base)": "Post-COVID\n(2019–2025)",
            },
            "note_b": (
                "Accounting share (2019–2025): Δln(Pop) accounts for 49.4% of Spain's\n"
                "+1.59%/yr log GDP growth (not a causal no-immigration counterfactual).\n"
                "Hourly productivity gap vs. EA20 narrowed (+0.01 pp; −0.16 pp in 2016–25)."
            ),
            "footer": (
                "Source: Own calculations from Eurostat ESA 2010 National Accounts (nama_10_gdp CLV20_MEUR, nama_10_pe POP_NC & EMP_DC, "
                "nama_10_a10_e THS_HW). Exact accounting identity: Δln(Y) = Δln(P) + Δln(E/P) + Δln(H/E) + Δln(Y/H); PT per-capita growth is +0.25%/yr under demo_gind AVG."
            ),
        },
        "es": {
            "suptitle": "Anatomía contable del crecimiento español: población, ocupados por habitante, jornada y productividad",
            "t_a": "A. España en cuatro regímenes macroeconómicos (% log anualizado, 1998–2025)",
            "t_b": "B. Contabilidad europea en el ciclo post-COVID (2019–2025, % log anualizado)",
            "c_pop": "Escala demográfica  Δln(Pob)",
            "c_emp": "Ocupados interiores por hab.  Δln(Ocup/Pob)",
            "c_hrs": "Horas por ocupado  Δln(Horas/Ocup)",
            "c_prd": "Productividad por hora  Δln(PIB/Hora)",
            "m_gdp": "Crecimiento PIB real total",
            "m_pc": "Crecimiento PIB real per cápita",
            "ylabel": "Contribución contable anualizada (puntos logarítmicos / año)",
            "reg_map": {
                "1998-2007 (Wave 1 Boom)": "1.ª Ola / Boom\n(1998–2007)",
                "2007-2013 (Euro Crisis)": "Crisis Euro\n(2007–2013)",
                "2013-2019 (Pre-COVID Recovery)": "Recuperación\n(2013–2019)",
                "2019-2025 (Post-COVID Clean Base)": "Ciclo post-COVID\n(2019–2025)",
            },
            "note_b": (
                "Contribución contable (2019–2025): Δln(Pob) representa el 49,4% del\n"
                "crecimiento log del PIB (+1,59%/año; no identifica el PIB sin inmigración).\n"
                "La brecha de prod./hora con EA20 se estrechó (+0,01 pp; −0,16 pp en 2016–25)."
            ),
            "footer": (
                "Fuente: Elaboración propia con Cuentas Nacionales SEC 2010 de Eurostat (nama_10_gdp CLV20_MEUR, nama_10_pe POP_NC y EMP_DC, "
                "nama_10_a10_e THS_HW). Identidad contable: Δln(Y) = Δln(P) + Δln(E/P) + Δln(H/E) + Δln(Y/H); en PT el PIB/cápita es +0,25%/año con demo_gind AVG."
            ),
        },
    }[lang]

    comp_cols = [
        ("ann_pop_scale_log_pct", labels["c_pop"], PALETTE["spain"]),
        ("ann_emp_rate_log_pct", labels["c_emp"], PALETTE["eu"]),
        ("ann_hours_per_worker_log_pct", labels["c_hrs"], "#94A3B8"),
        ("ann_hourly_prod_log_pct", labels["c_prd"], PALETTE["accent_teal"]),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 6.0), gridspec_kw={"width_ratios": [1.0, 1.25]})

    def _draw_stacked_bars(ax: plt.Axes, sub_df: pd.DataFrame, x_labels: list[str], show_legend: bool) -> None:
        x = np.arange(len(sub_df))
        pos_bottom = np.zeros(len(sub_df))
        neg_bottom = np.zeros(len(sub_df))

        ax.axhline(0, color="#334E68", lw=1.0)
        for col, lbl, color in comp_cols:
            vals = sub_df[col].to_numpy()
            pos_vals = np.where(vals >= 0, vals, 0.0)
            neg_vals = np.where(vals < 0, vals, 0.0)
            ax.bar(x, pos_vals, bottom=pos_bottom, width=0.55, color=color, alpha=0.86, label=lbl if show_legend else None)
            ax.bar(x, neg_vals, bottom=neg_bottom, width=0.55, color=color, alpha=0.86)
            pos_bottom += pos_vals
            neg_bottom += neg_vals

        ax.scatter(
            x,
            sub_df["ann_real_gdp_log_pct"],
            color=PALETTE["neutral_dark"],
            marker="D",
            s=58,
            zorder=6,
            label=labels["m_gdp"] if show_legend else None,
        )
        ax.scatter(
            x,
            sub_df["ann_real_gdp_pc_log_pct"],
            facecolors="white",
            edgecolors=PALETTE["accent_amber"],
            linewidths=2.2,
            marker="o",
            s=58,
            zorder=7,
            label=labels["m_pc"] if show_legend else None,
        )
        ax.set_xticks(x)
        ax.set_xticklabels(x_labels)

    # Panel A: Spain across 4 regimes
    reg_order = list(labels["reg_map"].keys())
    es_reg = (
        decomp[(decomp["geo_code"] == "ES") & (decomp["regime"].isin(reg_order))]
        .set_index("regime")
        .loc[reg_order]
        .reset_index()
    )
    _draw_stacked_bars(ax1, es_reg, [labels["reg_map"][r] for r in es_reg["regime"]], show_legend=True)
    for i, row in es_reg.iterrows():
        y_top = max(
            row["ann_real_gdp_log_pct"],
            sum(max(0.0, row[c]) for c, _, _ in comp_cols),
        )
        ax1.text(
            i,
            y_top + 0.14,
            f"{row['ann_real_gdp_log_pct']:+.2f}%",
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="bold",
            color=PALETTE["neutral_dark"],
        )
    ax1.set_ylim(-3.9, 4.9)
    ax1.set_ylabel(labels["ylabel"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    handles, leg_labels = ax1.get_legend_handles_labels()
    fig.legend(
        handles,
        leg_labels,
        loc="upper left",
        bbox_to_anchor=(0.01, 0.945),
        ncol=6,
        fontsize=8.5,
        frameon=False,
    )

    # Panel B: Cross-country 2019-2025
    peers_19_25 = (
        decomp[decomp["regime"] == "2019-2025 (Post-COVID Clean Base)"]
        .sort_values("ann_real_gdp_log_pct", ascending=False)
        .reset_index(drop=True)
    )
    peer_xlabels = [EU_COUNTERFACTUAL_PEERS[g][lang] for g in peers_19_25["geo_code"]]
    _draw_stacked_bars(ax2, peers_19_25, peer_xlabels, show_legend=False)
    for i, row in peers_19_25.iterrows():
        y_top = sum(max(0.0, row[c]) for c, _, _ in comp_cols)
        ax2.text(
            i,
            y_top + 0.08,
            f"{row['ann_real_gdp_log_pct']:+.2f}%\n(pc {row['ann_real_gdp_pc_log_pct']:+.2f}%)",
            ha="center",
            va="bottom",
            fontsize=7.9,
            fontweight="bold" if row["geo_code"] == "ES" else "normal",
            color=PALETTE["spain"] if row["geo_code"] == "ES" else PALETTE["neutral_dark"],
        )
    for tick, code in zip(ax2.get_xticklabels(), peers_19_25["geo_code"], strict=False):
        if code == "ES":
            tick.set_fontweight("bold")
            tick.set_color(PALETTE["spain"])

    ax2.text(
        0.98,
        0.04,
        labels["note_b"],
        transform=ax2.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.4,
        bbox={"boxstyle": "round,pad=0.4", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )
    ax2.set_ylim(-0.9, 2.75)
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)

    fig.suptitle(labels["suptitle"], fontsize=13.6, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"], y=-0.03)
    fig.tight_layout(rect=(0, 0.02, 1, 0.89))
    return fig


def plot_fig05_robustness_windows_and_dependency(lang: Lang) -> plt.Figure:
    """Fig 5: Endpoint sensitivity of Wave 1 vs Wave 2 hourly productivity (Panel A) & Old-age dependency (Panel B)."""
    win_df = pd.read_csv(PROCESSED_DIR / "summary_productivity_window_sensitivity.csv")
    dep_df = pd.read_csv(PROCESSED_DIR / "summary_age_dependency.csv")
    dep_df = dep_df[dep_df["year"].between(2002, 2025)].copy()

    labels = {
        "en": {
            "suptitle": "Robustness & Aging Reality: Productivity Endpoint Sensitivity and Old-Age Dependency",
            "t_a": "A. Hourly Productivity Growth Across Alternative Windows (% log/yr)",
            "t_b": "B. Observed Old-Age Dependency Ratio (Aged 65+ per 100 Aged 15–64, 2002–2025)",
            "xlabel_a": "Annualized real GDP per hour worked growth (log % / yr)",
            "ylabel_b": "Residents aged 65+ per 100 aged 15–64",
            "es_lbl": "Spain (ES)",
            "ea_lbl": "Euro Area (EA20)",
            "eu_lbl": "EU-27",
            "gap_hdr": "ES−EA20 gap:",
            "win_names": {
                "Wave 1 (1998-2007)": "Wave 1: 1998–2007",
                "Wave 1 incl. 2008 (1998-2008)": "Wave 1: 1998–2008",
                "Wave 2 Full Demographic Span (2016-2025)": "Wave 2 full: 2016–2025",
                "Wave 2 Late Pre-COVID Start (2018-2025)": "Wave 2 pre-COVID: 2018–2025",
                "Wave 2 Excl. 2025 Tail (2019-2024)": "Wave 2 excl. '25: 2019–2024",
                "Wave 2 Clean Pre-COVID Base (2019-2025)": "Wave 2 clean base: 2019–2025",
                "Wave 2 Post-Reopening Surge (2022-2025)": "Wave 2 surge: 2022–2025",
            },
            "note_a": (
                "Shortfall vs. EA20 narrowed from −0.83/−0.96 pp/yr in Wave 1\n"
                "to −0.16..+0.09 pp/yr across pre-COVID-anchored Wave 2 windows\n"
                "(matching growth rates preserves existing productivity level gaps)."
            ),
            "note_b": (
                "Spain (1 Jan 2019 → 1 Jan 2025):\n"
                "• Aged 15–64 rose +1.63M (30.98M → 32.61M)\n"
                "• Aged 65+ rose +1.12M (9.06M → 10.18M)\n"
                "→ Dependency still rose 29.2 → 31.2 per 100"
            ),
            "footer": (
                "Source: Panel A: Eurostat ESA 2010 National Accounts (nama_10_gdp CLV20_MEUR / nama_10_a10_e THS_HW). "
                "Panel B: Eurostat demographic stocks (migr_pop3ctb, 1 January stocks; 65+ derived as TOTAL − <15 − 15–64)."
            ),
        },
        "es": {
            "suptitle": "Robustez temporal y envejecimiento: sensibilidad de la productividad y tasa de dependencia",
            "t_a": "A. Productividad real por hora según ventana temporal (% log/año)",
            "t_b": "B. Tasa observada de dependencia senil (65+ por cada 100 de 15–64 años, 2002–2025)",
            "xlabel_a": "Crecimiento anualizado del PIB real por hora trabajada (% log / año)",
            "ylabel_b": "Residentes de 65+ por cada 100 de 15–64 años",
            "es_lbl": "España (ES)",
            "ea_lbl": "Eurozona (EA20)",
            "eu_lbl": "UE-27",
            "gap_hdr": "Brecha ES−EA20:",
            "win_names": {
                "Wave 1 (1998-2007)": "1.ª Ola: 1998–2007",
                "Wave 1 incl. 2008 (1998-2008)": "1.ª Ola: 1998–2008",
                "Wave 2 Full Demographic Span (2016-2025)": "2.ª Ola completa: 2016–2025",
                "Wave 2 Late Pre-COVID Start (2018-2025)": "2.ª Ola pre-COVID: 2018–2025",
                "Wave 2 Excl. 2025 Tail (2019-2024)": "2.ª Ola sin 2025: 2019–2024",
                "Wave 2 Clean Pre-COVID Base (2019-2025)": "2.ª Ola base limpia: 2019–2025",
                "Wave 2 Post-Reopening Surge (2022-2025)": "2.ª Ola post-reapertura: 2022–2025",
            },
            "note_a": (
                "El déficit frente a EA20 pasó de −0,83/−0,96 pp/año en la 1.ª Ola\n"
                "a −0,16..+0,09 pp/año en las ventanas de la 2.ª Ola con base pre-COVID\n"
                "(igualar tasas mantiene la brecha previa en niveles de productividad)."
            ),
            "note_b": (
                "España (1 ene 2019 → 1 ene 2025):\n"
                "• Pob. 15–64 subió +1,63 M (30,98 M → 32,61 M)\n"
                "• Pob. 65+ subió +1,12 M (9,06 M → 10,18 M)\n"
                "→ La dependencia subió de 29,2 a 31,2 por 100"
            ),
            "footer": (
                "Fuente: Panel A: Cuentas Nacionales SEC 2010 de Eurostat (nama_10_gdp CLV20_MEUR / nama_10_a10_e THS_HW). "
                "Panel B: Eurostat stocks demográficos a 1 de enero (migr_pop3ctb; 65+ calculado como TOTAL − <15 − 15–64)."
            ),
        },
    }[lang]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.1), gridspec_kw={"width_ratios": [1.12, 1.0]})

    # Panel A: Dumbbell plot across the 7 windows (top to bottom)
    plot_win = win_df.iloc[::-1].reset_index(drop=True)
    y_pos = np.arange(len(plot_win))

    ax1.axvline(0, color="#334E68", lw=0.9, ls=":")
    ax1.axhline(4.5, color="#94A3B8", lw=1.0, ls="--")  # Separator between Wave 1 (top 2) and Wave 2 (bottom 5)

    for idx, row in plot_win.iterrows():
        es_v = float(row["es_hourly_prod_log_pct"])
        ea_v = float(row["ea20_hourly_prod_log_pct"])
        gap = float(row["es_minus_ea20_gap_pp"])
        conn_color = PALETTE["spain"] if gap < -0.2 else PALETTE["accent_teal"]
        ax1.plot([min(es_v, ea_v), max(es_v, ea_v)], [idx, idx], color=conn_color, lw=2.2, alpha=0.55, zorder=2)

        gap_color = PALETTE["spain"] if gap < -0.2 else "#0F766E"
        ax1.text(
            1.86,
            idx,
            f"{gap:+.2f} pp",
            va="center",
            ha="left",
            fontsize=8.6,
            fontweight="bold",
            color=gap_color,
        )

    ax1.scatter(
        plot_win["eu27_hourly_prod_log_pct"],
        y_pos,
        color="#64748B",
        marker="^",
        s=55,
        zorder=4,
        label=labels["eu_lbl"],
    )
    ax1.scatter(
        plot_win["ea20_hourly_prod_log_pct"],
        y_pos,
        color=PALETTE["eu"],
        marker="s",
        s=58,
        zorder=5,
        label=labels["ea_lbl"],
    )
    ax1.scatter(
        plot_win["es_hourly_prod_log_pct"],
        y_pos,
        color=PALETTE["spain"],
        marker="o",
        s=68,
        zorder=6,
        label=labels["es_lbl"],
    )

    ax1.text(1.86, len(plot_win) - 0.32, labels["gap_hdr"], fontsize=8.3, fontweight="bold", color="#334E68")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([labels["win_names"][w] for w in plot_win["window_label"]])
    ax1.set_xlim(-0.35, 2.48)
    ax1.set_ylim(-2.15, len(plot_win) - 0.1)
    ax1.set_xlabel(labels["xlabel_a"])
    ax1.set_title(labels["t_a"], fontsize=11, loc="left", pad=10)
    ax1.legend(loc="lower right", bbox_to_anchor=(0.74, 0.34), fontsize=8.5, frameon=True, facecolor="white")
    ax1.text(
        0.02,
        0.025,
        labels["note_a"],
        transform=ax1.transAxes,
        fontsize=8.1,
        va="bottom",
        ha="left",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FFFBEB", "edgecolor": "#F59E0B", "lw": 0.8},
    )

    # Panel B: Old-age dependency trajectories (2002-2025)
    style_map = {
        "ES": (PALETTE["spain"], 2.8, "-", 6),
        "EU27_2020": (PALETTE["eu"], 2.1, "--", 5),
        "IT": ("#008080", 1.8, "-", 4),
        "DE": ("#64748B", 1.6, "-.", 4),
        "PT": ("#D97706", 1.6, "-", 3),
        "FR": ("#94A3B8", 1.5, "-", 3),
    }
    ax2.axvline(2019, color="#CBD2D9", lw=0.9, ls=":")
    for geo, (color, lw, ls, z) in style_map.items():
        g = dep_df[dep_df["geo_code"] == geo].sort_values("year")
        if g.empty:
            continue
        ax2.plot(g["year"], g["old_age_dependency_per_100"], color=color, lw=lw, ls=ls, zorder=z)

    y25_dep = dep_df[dep_df["year"] == 2025].set_index("geo_code")["old_age_dependency_per_100"]
    placed_y: list[float] = []
    for geo in sorted(style_map.keys(), key=lambda k: float(y25_dep.get(k, 0)), reverse=True):
        if geo not in y25_dep.index:
            continue
        val = float(y25_dep[geo])
        adj_val = val
        for py in placed_y:
            if abs(adj_val - py) < 0.72:
                adj_val = py - 0.72
        placed_y.append(adj_val)
        lbl_code = "EU27" if geo == "EU27_2020" else geo
        ax2.text(
            2025.3,
            adj_val,
            f"{lbl_code} {val:.1f}",
            fontsize=8.2,
            fontweight="bold" if geo in ("ES", "EU27_2020") else "normal",
            color=style_map[geo][0],
            va="center",
        )

    ax2.text(
        2002.5,
        39.5,
        labels["note_b"],
        fontsize=8.4,
        va="top",
        ha="left",
        bbox={"boxstyle": "round,pad=0.4", "facecolor": "#FFF5F5", "edgecolor": PALETTE["spain"], "lw": 0.8},
    )
    ax2.set_xlim(2001.5, 2028.5)
    ax2.set_ylim(22.5, 40.8)
    ax2.set_ylabel(labels["ylabel_b"])
    ax2.set_title(labels["t_b"], fontsize=11, loc="left", pad=10)

    fig.suptitle(labels["suptitle"], fontsize=13.6, fontweight="bold", x=0.01, ha="left", y=0.99)
    _add_source_footer(fig, labels["footer"], y=-0.03)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    return fig


def main() -> None:
    specs = [
        ("fig01_demographic_transition_1960_2025", plot_fig01_demographic_transition),
        ("fig02_origin_blindspot_and_working_age", plot_fig02_origin_blindspot_and_working_age),
        ("fig03_aggregate_vs_percapita_trajectories", plot_fig03_aggregate_vs_percapita_trajectories),
        ("fig04_macro_growth_decomposition_regimes", plot_fig04_macro_growth_decomposition),
        ("fig05_robustness_windows_and_dependency", plot_fig05_robustness_windows_and_dependency),
    ]
    for stem, fn in specs:
        saved = render_bilingual_figure(stem, fn)
        print(f"[Viz] Rendered {stem} -> EN: {len(saved['en'])} files, ES: {len(saved['es'])} files")


if __name__ == "__main__":
    main()
