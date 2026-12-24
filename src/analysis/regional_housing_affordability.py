"""Phase 3 Analysis (H9 & H10): Physical housing completions (ISTAC/MIVAU), vacancies, tourism vs. migration
horse-race robustness (LOO, Wald equal-beta, 2018 predetermined tourism, EMCR flows), and matched 2021-2024
modeled tenant purchasing-power scenarios.

Exports tidy CSV summaries to `data/processed/`:
- `summary_housing_supply_vs_demographics.csv` (ES + 19 NUTS-2: households vs. ISTAC completions/starts & INE 6155 sales)
- `summary_bde_permits_starts.csv` (BdE `si_1_5` annual national permits, starts, price/income, mortgage effort)
- `summary_census2021_vacancy_mismatch.csv` (ES + 19 NUTS-2 electricity-defined vacancies vs. households, inflows & rents)
- `summary_vacancy_correlations.csv` (Pearson & Spearman correlations across 17 CCAA)
- `summary_rent_drivers_horserace.csv` (Bivariate & standardized horse-race OLS, HC3 SEs)
- `summary_rent_horserace_robustness.csv` (LOO CCAA, Wald equal-beta, 2018 tourism nights, EMCR 69763 flows)
- `summary_regional_real_wages_rent_adjusted.csv` (ES + 17 CCAA: EAES real wages & incremental rent penalties)
- `summary_h10_matched_2021_2024_scenarios.csv` (Matched 2021-2024 Existing vs. All vs. New leases, P50 & P10)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.config import PROCESSED_DIR, REGIONAL_CLUSTER_MAP, SPAIN_17_CCAA_CODES, SPAIN_NUTS2_NAMES

# National ECOICOP 04.1 actual-rental basket weight proxy in general CPI (~3.5%),
# used strictly to back out a stylized non-rent CPI series when constructing
# illustrative 30% and 40% market-tenant rent-adjusted deflators.
SPANISH_CPI_RENT_WEIGHT_PROXY = 0.035


def _ols_hc3_cov(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float, int]:
    """OLS with MacKinnon-White HC3 covariance matrix, SEs, p-values, R^2, and residual df."""
    n, k = X.shape
    df = max(n - k, 1)
    xtx_inv = np.linalg.pinv(X.T @ X)
    beta = xtx_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.diag(X @ xtx_inv @ X.T)
    denom = np.maximum(1.0 - h, 1e-6)
    omega = (resid / denom) ** 2
    cov = xtx_inv @ (X.T * omega @ X) @ xtx_inv
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    t_vals = np.divide(beta, se, out=np.full_like(beta, np.nan), where=se > 0)
    p_vals = 2.0 * (1.0 - stats.t.cdf(np.abs(t_vals), df=df))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(resid**2)) / ss_tot if ss_tot > 0 else np.nan
    return beta, se, p_vals, cov, r2, df


def _ols_hc3(y: np.ndarray, X: np.ndarray, col_names: list[str]) -> list[dict[str, float | str]]:
    """OLS with MacKinnon-White HC3 heteroskedasticity-robust SEs and Student-t(N-K) p-values."""
    beta, se, p_vals, _, r2, df = _ols_hc3_cov(y, X)
    n = X.shape[0]
    out = []
    for name, b, s, pv in zip(col_names, beta, se, p_vals):
        tv = float(b / s) if s > 0 else np.nan
        out.append({"term": name, "coef": float(b), "se_hc3": float(s), "t_stat": tv, "p_hc3": float(pv), "r2": r2, "n": n, "df": df})
    return out


def analyze_housing_supply_and_bde() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compare net household formation vs. official ISTAC/MIVAU physical completions/starts and INE 6155 sales."""
    hh = pd.read_parquet(PROCESSED_DIR / "ine_regional_households.parquet")
    hh_jan = hh[(hh["household_size"] == "TOTAL") & (hh["month"] == 1)].pivot(
        index="geo_code", columns="year", values="value"
    )
    hh_flag = hh[(hh["household_size"] == "TOTAL") & (hh["month"] == 1)].pivot(
        index="geo_code", columns="year", values="flag"
    )
    pop2 = pd.read_parquet(PROCESSED_DIR / "ine_regional_pop_2x2.parquet")
    p_tot = pop2[(pop2["month"] == 1) & (pop2["sex"] == "T") & (pop2["citizenship_group"] == "TOTAL") & (pop2["birth_group"] == "TOTAL")].pivot(
        index="geo_code", columns="year", values="value"
    )
    p_flag = pop2[(pop2["month"] == 1) & (pop2["sex"] == "T") & (pop2["citizenship_group"] == "TOTAL") & (pop2["birth_group"] == "TOTAL")].pivot(
        index="geo_code", columns="year", values="flag"
    )
    p_fb = pop2[(pop2["month"] == 1) & (pop2["sex"] == "T") & (pop2["citizenship_group"] == "TOTAL") & (pop2["birth_group"] == "FOREIGN")].pivot(
        index="geo_code", columns="year", values="value"
    )

    # Official ISTAC / MIVAU physical starts & completions (annual frequency only — never double-count M rows!)
    istac = pd.read_parquet(PROCESSED_DIR / "istac_regional_housing_completions.parquet")
    ist_a = istac[istac["freq"] == "A"].copy()
    comp_tot = ist_a[ist_a["metric_code"] == "COMPLETIONS_TOTAL"].pivot(index="geo_code", columns="year", values="value")
    comp_free = ist_a[ist_a["metric_code"] == "COMPLETIONS_FREE"].pivot(index="geo_code", columns="year", values="value")
    comp_prot = ist_a[ist_a["metric_code"] == "COMPLETIONS_PROTECTED"].pivot(index="geo_code", columns="year", values="value")
    starts_tot = ist_a[ist_a["metric_code"] == "STARTS_TOTAL"].pivot(index="geo_code", columns="year", values="value")
    ist_flag = ist_a[ist_a["metric_code"] == "COMPLETIONS_TOTAL"].pivot(index="geo_code", columns="year", values="flag")

    sup = pd.read_parquet(PROCESSED_DIR / "ine_regional_housing_supply_tourism_tenure.parquet")
    tx_new = sup[(sup["source_table"] == "INE_6155") & (sup["metric_code"] == "TX_NEW")].pivot(
        index="geo_code", columns="year", values="value"
    )
    tx_tot = sup[(sup["source_table"] == "INE_6155") & (sup["metric_code"] == "TX_TOTAL")].pivot(
        index="geo_code", columns="year", values="value"
    )
    c21 = pd.read_parquet(PROCESSED_DIR / "ine_census2021_vacancies_and_era.parquet")
    era = c21[(c21["source_table"] == "INE_TPX_59521") & (c21["sub_type"] == "ALL_DWELLINGS")].pivot(
        index="geo_code", columns="category_code", values="value"
    )

    rows: list[dict[str, object]] = []
    for g in ["ES", *SPAIN_17_CCAA_CODES, "ES63", "ES64"]:
        d_hh_21_25 = float(hh_jan.loc[g, 2025] - hh_jan.loc[g, 2021])
        d_hh_22_26 = float(hh_jan.loc[g, 2026] - hh_jan.loc[g, 2022])
        d_hh_21_26 = float(hh_jan.loc[g, 2026] - hh_jan.loc[g, 2021])
        d_hh_21_25_pct = d_hh_21_25 / float(hh_jan.loc[g, 2021]) * 100.0
        d_pop_21_25 = float(p_tot.loc[g, 2025] - p_tot.loc[g, 2021])
        d_fb_21_25 = float(p_fb.loc[g, 2025] - p_fb.loc[g, 2021])
        d_fb_19_25 = float(p_fb.loc[g, 2025] - p_fb.loc[g, 2019])

        cum_comp_21_24 = float(comp_tot.loc[g, [2021, 2022, 2023, 2024]].sum())
        cum_comp_22_25 = float(comp_tot.loc[g, [2022, 2023, 2024, 2025]].sum())
        cum_comp_21_25 = float(comp_tot.loc[g, [2021, 2022, 2023, 2024, 2025]].sum())
        cum_comp_19_24 = float(comp_tot.loc[g, [2019, 2020, 2021, 2022, 2023, 2024]].sum())
        cum_comp_free_21_24 = float(comp_free.loc[g, [2021, 2022, 2023, 2024]].sum())
        cum_comp_prot_21_24 = float(comp_prot.loc[g, [2021, 2022, 2023, 2024]].sum())
        cum_starts_21_24 = float(starts_tot.loc[g, [2021, 2022, 2023, 2024]].sum())

        new_tx_21_24 = float(tx_new.loc[g, [2021, 2022, 2023, 2024]].sum())  # 4 full years matching Jan21->Jan25
        new_tx_22_25 = float(tx_new.loc[g, [2022, 2023, 2024, 2025]].sum())
        new_tx_21_25 = float(tx_new.loc[g, [2021, 2022, 2023, 2024, 2025]].sum())
        new_tx_19_24 = float(tx_new.loc[g, [2019, 2020, 2021, 2022, 2023, 2024]].sum())
        tot_tx_21_24 = float(tx_tot.loc[g, [2021, 2022, 2023, 2024]].sum())
        post2011_pct = float(era.loc[g, "DE_2011_A_2020"] / era.loc[g, "TOTAL"] * 100.0)
        boom_01_10_pct = float(era.loc[g, "DE_2001_A_2010"] / era.loc[g, "TOTAL"] * 100.0)

        rows.append(
            {
                "geo_code": g,
                "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                "region_name_es": SPAIN_NUTS2_NAMES[g]["es"],
                "in_17_panel": g in SPAIN_17_CCAA_CODES,
                "cluster": REGIONAL_CLUSTER_MAP.get(g, "NATIONAL" if g == "ES" else "AUTON_CITY"),
                "households_2021_jan1": float(hh_jan.loc[g, 2021]),
                "households_2025_jan1": float(hh_jan.loc[g, 2025]),
                "households_2026_jan1": float(hh_jan.loc[g, 2026]),
                "hh_flag_2025": str(hh_flag.loc[g, 2025]),
                "pop_flag_2025": str(p_flag.loc[g, 2025]),
                "istac_flag_2025": str(ist_flag.loc[g, 2025]),
                "delta_hh_2021_2025": d_hh_21_25,
                "delta_hh_21_25_pct": d_hh_21_25_pct,
                "delta_hh_2022_2026": d_hh_22_26,
                "delta_hh_2021_2026": d_hh_21_26,
                "delta_pop_2021_2025": d_pop_21_25,
                "delta_fb_2021_2025": d_fb_21_25,
                "delta_fb_2019_2025": d_fb_19_25,
                "cum_comp_total_2021_2024": cum_comp_21_24,
                "cum_comp_free_2021_2024": cum_comp_free_21_24,
                "cum_comp_prot_2021_2024": cum_comp_prot_21_24,
                "cum_comp_total_2022_2025": cum_comp_22_25,
                "cum_comp_total_2021_2025": cum_comp_21_25,
                "cum_comp_total_2019_2024": cum_comp_19_24,
                "cum_starts_total_2021_2024": cum_starts_21_24,
                "comp_to_delta_hh_21_25": cum_comp_21_24 / d_hh_21_25 if d_hh_21_25 > 0 else np.nan,
                "comp_to_delta_hh_22_26": cum_comp_22_25 / d_hh_22_26 if d_hh_22_26 > 0 else np.nan,
                "comp_to_delta_hh_21_26": cum_comp_21_25 / d_hh_21_26 if d_hh_21_26 > 0 else np.nan,
                "starts_to_delta_hh_21_25": cum_starts_21_24 / d_hh_21_25 if d_hh_21_25 > 0 else np.nan,
                "cum_tx_new_2021_2024": new_tx_21_24,
                "cum_tx_new_2022_2025": new_tx_22_25,
                "cum_tx_new_2021_2025": new_tx_21_25,
                "cum_tx_new_2019_2024": new_tx_19_24,
                "cum_tx_total_2021_2024": tot_tx_21_24,
                "new_tx_to_delta_hh_21_25": new_tx_21_24 / d_hh_21_25 if d_hh_21_25 > 0 else np.nan,
                "new_tx_to_delta_hh_22_26": new_tx_22_25 / d_hh_22_26 if d_hh_22_26 > 0 else np.nan,
                "new_tx_to_delta_hh_21_26": new_tx_21_25 / d_hh_21_26 if d_hh_21_26 > 0 else np.nan,
                "new_tx_per_1k_pop21_21_24": (new_tx_21_24 / float(p_tot.loc[g, 2021])) * 1000.0,
                "census2021_post2011_share_pct": post2011_pct,
                "census2021_2001_2010_share_pct": boom_01_10_pct,
            }
        )

    sup_df = pd.DataFrame(rows)
    sup_df.to_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv", index=False)

    # Summarize BdE si_1_5 annual national permits/starts/affordability
    bde = pd.read_parquet(PROCESSED_DIR / "bde_housing_synthesis.parquet")
    sum_aliases = ["SI_1_5.16", "SI_1_5.17", "SI_1_5.18", "SI_1_5.19", "SI_1_5.21", "SI_1_5.22", "SI_1_5.23"]
    avg_aliases = ["SI_1_5.4", "SI_1_5.7", "SI_1_5.8", "SI_1_5.9", "SI_1_5.43", "SI_1_5.44", "SI_1_5.82"]

    b_sum = (
        bde[(bde["series_alias"].isin(sum_aliases)) & (bde["year"] >= 1995) & (bde["year"] <= 2025)]
        .groupby(["series_alias", "year"], as_index=False)
        .agg(value=("value", "sum"), n_months=("value", "count"))
    )
    b_sum = b_sum[b_sum["n_months"] == 12].drop(columns=["n_months"])
    b_avg = (
        bde[(bde["series_alias"].isin(avg_aliases)) & (bde["year"] >= 1995) & (bde["year"] <= 2025)]
        .groupby(["series_alias", "year"], as_index=False)["value"].mean()
    )
    b_piv = pd.concat([b_sum, b_avg], ignore_index=True).pivot(index="year", columns="series_alias", values="value").reset_index()
    rename_bde = {
        "SI_1_5.16": "permits_new_es",
        "SI_1_5.17": "starts_total_es",
        "SI_1_5.18": "starts_free_es",
        "SI_1_5.19": "starts_protected_es",
        "SI_1_5.21": "starts_madrid",
        "SI_1_5.22": "starts_barcelona",
        "SI_1_5.23": "starts_east_south_islands",
        "SI_1_5.4": "appraised_eur_m2_es",
        "SI_1_5.7": "appraised_eur_m2_madrid",
        "SI_1_5.8": "appraised_eur_m2_barcelona",
        "SI_1_5.9": "appraised_eur_m2_east_south_islands",
        "SI_1_5.43": "price_to_income_years_es",
        "SI_1_5.44": "mortgage_effort_pct_es",
        "SI_1_5.82": "estimated_stock_es",
    }
    b_piv = b_piv.rename(columns=rename_bde)
    b_piv.to_csv(PROCESSED_DIR / "summary_bde_permits_starts.csv", index=False)
    print(f"[Analysis] Exported housing supply ({len(sup_df)} rows) & BdE permits/starts ({len(b_piv)} years)")
    return sup_df, b_piv


def analyze_vacancies_and_rent_horserace() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Spatial vacancy mismatch (2021 Census) and rent-growth horse-race vs. migration & tourist dwellings."""
    c21 = pd.read_parquet(PROCESSED_DIR / "ine_census2021_vacancies_and_era.parquet")
    elec = c21[c21["source_table"] == "INE_TPX_59531"].pivot(index="geo_code", columns="category_code", values="value")

    pop2 = pd.read_parquet(PROCESSED_DIR / "ine_regional_pop_2x2.parquet")
    p_tot = pop2[(pop2["month"] == 1) & (pop2["sex"] == "T") & (pop2["citizenship_group"] == "TOTAL") & (pop2["birth_group"] == "TOTAL")].pivot(
        index="geo_code", columns="year", values="value"
    )
    p_fb = pop2[(pop2["month"] == 1) & (pop2["sex"] == "T") & (pop2["citizenship_group"] == "TOTAL") & (pop2["birth_group"] == "FOREIGN")].pivot(
        index="geo_code", columns="year", values="value"
    )

    ipva = pd.read_parquet(PROCESSED_DIR / "ine_regional_ipva_rents.parquet")
    ipva_tot = ipva[(ipva["source_table"] == "INE_59056") & (ipva["breakdown_code"] == "TOTAL") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipva_new = ipva[(ipva["source_table"] == "INE_59004") & (ipva["breakdown_code"] == "NEW_CONTRACT") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipva_ex = ipva[(ipva["source_table"] == "INE_59004") & (ipva["breakdown_code"] == "EXISTING_CONTRACT") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )

    ci = pd.read_parquet(PROCESSED_DIR / "ine_regional_cpi_and_ipv.parquet")
    ipc_r = ci[(ci["source_table"] == "INE_76137_ANN_AVG") & (ci["metric_code"] == "CPI_RENT_041")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipv = ci[(ci["source_table"] == "INE_80271") & (ci["metric_code"] == "IPV_GENERAL") & (ci["metric_type"] == "INDEX_ANN_AVG")].pivot(
        index="geo_code", columns="year", values="value"
    )

    sup = pd.read_parquet(PROCESSED_DIR / "ine_regional_housing_supply_tourism_tenure.parquet")
    # Harmonize INE 39365 tourist-dwelling snapshot months (M02 & M08 present in both 2021 and 2024!)
    td_raw = sup[(sup["source_table"] == "INE_39365") & (sup["metric_code"] == "TOURIST_DWELLINGS_PCT_STOCK")].copy()
    td_m = td_raw[td_raw["time_period"].str.endswith(("M02", "M08"))]
    td_pct = (
        td_m.groupby(["geo_code", "year"], as_index=False)["value"].mean()
        .pivot(index="geo_code", columns="year", values="value")
    )
    td_cnt_raw = sup[(sup["source_table"] == "INE_39364") & (sup["metric_code"] == "TOURIST_DWELLINGS")].copy()
    td_cnt_m = td_cnt_raw[td_cnt_raw["time_period"].str.endswith(("M02", "M08"))]
    td_cnt = (
        td_cnt_m.groupby(["geo_code", "year"], as_index=False)["value"].mean()
        .pivot(index="geo_code", columns="year", values="value")
    )
    dt = pd.read_parquet(PROCESSED_DIR / "eurostat_regional_demo_tourism.parquet")
    tn = dt[(dt["metric_id"] == "TOUR_NIGHTS_P_THAB") & (dt["sub_dim"] == "TOTAL")].pivot(
        index="geo_code", columns="year", values="value"
    )
    # Actual household growth (INE 60131) & direct observed EMCR 69763 net migration balances (2021-2023)
    hh = pd.read_parquet(PROCESSED_DIR / "ine_regional_households.parquet")
    hh_jan = hh[(hh["household_size"] == "TOTAL") & (hh["month"] == 1)].pivot(
        index="geo_code", columns="year", values="value"
    )
    emcr = pd.read_parquet(PROCESSED_DIR / "ine_regional_migration_flows.parquet")
    emcr_fb_ext = (
        emcr[(emcr["source_survey"] == "EMCR") & (emcr["birth_group"] == "FOREIGN") & (emcr["flow_type"] == "NET_EXTERNAL") & (emcr["year"].isin([2021, 2022, 2023]))]
        .groupby("geo_code")["value"].sum()
    )
    emcr_fb_tot = (
        emcr[(emcr["source_survey"] == "EMCR") & (emcr["birth_group"] == "FOREIGN") & (emcr["flow_type"] == "NET_TOTAL") & (emcr["year"].isin([2021, 2022, 2023]))]
        .groupby("geo_code")["value"].sum()
    )

    vac_rows: list[dict[str, object]] = []
    for g in ["ES", *SPAIN_17_CCAA_CODES, "ES63", "ES64"]:
        tot_dw = float(elec.loc[g, "VIVIENDAS_TOTALES"])
        vac_dw = float(elec.loc[g, "VIVIENDAS_VACIAS"])
        spor_dw = float(elec.loc[g, "VIVIENDAS_DE_USO_ESPORADICO"])
        low_dw = float(elec.loc[g, "VIVIENDAS_CON_BAJO_CONSUMO"])
        med_kwh = float(elec.loc[g, "MEDIANA_CONSUMO_ANUAL"])

        fb_19_25 = (float(p_fb.loc[g, 2025]) - float(p_fb.loc[g, 2019])) / float(p_tot.loc[g, 2019]) * 100.0
        fb_19_24 = (float(p_fb.loc[g, 2024]) - float(p_fb.loc[g, 2019])) / float(p_tot.loc[g, 2019]) * 100.0
        fb_15_24 = (float(p_fb.loc[g, 2024]) - float(p_fb.loc[g, 2015])) / float(p_tot.loc[g, 2015]) * 100.0
        fb_21_24 = (float(p_fb.loc[g, 2024]) - float(p_fb.loc[g, 2021])) / float(p_tot.loc[g, 2021]) * 100.0
        fb_21_25 = (float(p_fb.loc[g, 2025]) - float(p_fb.loc[g, 2021])) / float(p_tot.loc[g, 2021]) * 100.0
        hh_gr_21_25 = (float(hh_jan.loc[g, 2025]) / float(hh_jan.loc[g, 2021]) - 1.0) * 100.0
        ext_21_23_pct = float(emcr_fb_ext.get(g, np.nan)) / float(p_tot.loc[g, 2021]) * 100.0
        tot_21_23_pct = float(emcr_fb_tot.get(g, np.nan)) / float(p_tot.loc[g, 2021]) * 100.0

        def pct(tbl: pd.DataFrame, y0: int, y1: int, geo: str = g) -> float:
            if geo not in tbl.index or y0 not in tbl.columns or y1 not in tbl.columns:
                return np.nan
            v0, v1 = tbl.loc[geo, y0], tbl.loc[geo, y1]
            if not (pd.notna(v0) and pd.notna(v1) and float(v0) > 0):
                return np.nan
            return (float(v1) / float(v0) - 1.0) * 100.0

        vac_rows.append(
            {
                "geo_code": g,
                "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                "region_name_es": SPAIN_NUTS2_NAMES[g]["es"],
                "in_17_panel": g in SPAIN_17_CCAA_CODES,
                "cluster": REGIONAL_CLUSTER_MAP.get(g, "NATIONAL" if g == "ES" else "AUTON_CITY"),
                "dwellings_total_2021": tot_dw,
                "dwellings_vacant_2021": vac_dw,
                "dwellings_sporadic_2021": spor_dw,
                "vacant_share_pct": vac_dw / tot_dw * 100.0,
                "sporadic_share_pct": spor_dw / tot_dw * 100.0,
                "low_consumption_share_pct": low_dw / tot_dw * 100.0,
                "median_annual_kwh": med_kwh,
                "fb_inflow_19_25_pct": fb_19_25,
                "fb_inflow_19_24_pct": fb_19_24,
                "fb_inflow_15_24_pct": fb_15_24,
                "fb_inflow_21_24_pct": fb_21_24,
                "fb_inflow_21_25_pct": fb_21_25,
                "hh_growth_21_25_pct": hh_gr_21_25,
                "emcr_ext_fb_21_23_pct_pop21": ext_21_23_pct,
                "emcr_tot_fb_21_23_pct_pop21": tot_21_23_pct,
                "ipva_total_15_24_pct": pct(ipva_tot, 2015, 2024),
                "ipva_total_19_24_pct": pct(ipva_tot, 2019, 2024),
                "ipva_new_contract_21_24_pct": pct(ipva_new, 2021, 2024),
                "ipva_existing_contract_21_24_pct": pct(ipva_ex, 2021, 2024),
                "ipc_rent_041_19_25_pct": pct(ipc_r, 2019, 2025),
                "ipv_general_19_25_pct": pct(ipv, 2019, 2025),
                "tourist_dw_pct_stock_2024": float(td_pct.loc[g, 2024]) if g in td_pct.index and 2024 in td_pct.columns else np.nan,
                "tourist_dw_pct_stock_2021": float(td_pct.loc[g, 2021]) if g in td_pct.index and 2021 in td_pct.columns else np.nan,
                "tourist_dw_growth_21_24_pct": pct(td_cnt, 2021, 2024),
                "tourist_nights_1k_2018": float(tn.loc[g, 2018]) if g in tn.index and 2018 in tn.columns else np.nan,
                "tourist_nights_1k_2024": float(tn.loc[g, 2024]) if g in tn.index and 2024 in tn.columns else np.nan,
            }
        )

    vac_df = pd.DataFrame(vac_rows)
    vac_df.to_csv(PROCESSED_DIR / "summary_census2021_vacancy_mismatch.csv", index=False)

    # Pearson & Spearman correlations across 17 CCAA
    d17 = vac_df[vac_df["in_17_panel"]].copy()
    corr_pairs = [
        ("vacant_share_pct", "fb_inflow_19_25_pct"),
        ("vacant_share_pct", "fb_inflow_21_25_pct"),
        ("vacant_share_pct", "hh_growth_21_25_pct"),
        ("vacant_share_pct", "ipva_total_19_24_pct"),
        ("vacant_share_pct", "ipva_new_contract_21_24_pct"),
        ("fb_inflow_19_24_pct", "ipva_total_19_24_pct"),
        ("fb_inflow_15_24_pct", "ipva_total_15_24_pct"),
        ("fb_inflow_21_24_pct", "ipva_new_contract_21_24_pct"),
        ("fb_inflow_19_25_pct", "ipv_general_19_25_pct"),
        ("tourist_dw_pct_stock_2021", "ipva_total_19_24_pct"),
        ("tourist_dw_pct_stock_2021", "ipva_new_contract_21_24_pct"),
        ("tourist_dw_pct_stock_2021", "ipv_general_19_25_pct"),
        ("tourist_nights_1k_2018", "ipva_new_contract_21_24_pct"),
        ("tourist_nights_1k_2018", "ipv_general_19_25_pct"),
        ("tourist_dw_pct_stock_2024", "ipva_total_19_24_pct"),
        ("tourist_dw_pct_stock_2024", "ipva_new_contract_21_24_pct"),
        ("tourist_dw_pct_stock_2024", "ipv_general_19_25_pct"),
        ("tourist_dw_growth_21_24_pct", "ipva_new_contract_21_24_pct"),
        ("tourist_nights_1k_2024", "ipva_total_19_24_pct"),
    ]
    c_rows = []
    for xc, yc in corr_pairs:
        sub = d17[[xc, yc]].dropna()
        pr, pp = stats.pearsonr(sub[xc], sub[yc])
        sr, sp = stats.spearmanr(sub[xc], sub[yc])
        c_rows.append({"x_var": xc, "y_var": yc, "n": len(sub), "pearson_r": float(pr), "pearson_p": float(pp), "spearman_rho": float(sr), "spearman_p": float(sp)})
    corr_df = pd.DataFrame(c_rows)
    corr_df.to_csv(PROCESSED_DIR / "summary_vacancy_correlations.csv", index=False)

    # Horse-race OLS (standardized predictors, HC3 SEs)
    hr_rows: list[dict[str, object]] = []
    rob_rows: list[dict[str, object]] = []
    hr_specs = [
        ("IPVA_TOTAL_19_24", "ipva_total_19_24_pct", "fb_inflow_19_24_pct"),
        ("IPVA_TOTAL_15_24", "ipva_total_15_24_pct", "fb_inflow_15_24_pct"),
        ("IPVA_NEW_CONTRACT_21_24", "ipva_new_contract_21_24_pct", "fb_inflow_21_24_pct"),
        ("IPC_RENT_041_19_25", "ipc_rent_041_19_25_pct", "fb_inflow_19_25_pct"),
        ("IPV_GENERAL_19_25", "ipv_general_19_25_pct", "fb_inflow_19_25_pct"),
    ]
    for model_id, ycol, fbcol in hr_specs:
        sub = d17[[ycol, fbcol, "tourist_dw_pct_stock_2021", "tourist_dw_pct_stock_2024", "tourist_nights_1k_2018", "vacant_share_pct", "geo_code"]].dropna()
        y = sub[ycol].to_numpy(float)
        ones = np.ones(len(sub))
        for tag, cols in [
            ("BIV_FB_INFLOW_RAW", [fbcol]),
            ("BIV_TOURIST_DW_2021_RAW", ["tourist_dw_pct_stock_2021"]),
            ("HORSE_RACE_RAW_FB_TOUR21_VAC", [fbcol, "tourist_dw_pct_stock_2021", "vacant_share_pct"]),
            ("HORSE_RACE_SENS_TOUR24_RAW", [fbcol, "tourist_dw_pct_stock_2024", "vacant_share_pct"]),
        ]:
            X = np.column_stack([ones, *[sub[c].to_numpy(float) for c in cols]])
            for res in _ols_hc3(y, X, ["intercept", *cols]):
                hr_rows.append({"outcome_id": model_id, "spec": tag, **res})
        # Primary standardized beta (baseline 2021 tourist share)
        z_cols = [fbcol, "tourist_dw_pct_stock_2021", "vacant_share_pct"]
        Z_mat = np.column_stack([ones, *[(sub[c].to_numpy(float) - sub[c].mean()) / sub[c].std(ddof=1) for c in z_cols]])
        b_z, se_z, p_z, cov_z, r2_z, df_z = _ols_hc3_cov(y, Z_mat)
        for name, bv, sv, pv in zip(["intercept", *[f"z_{c}" for c in z_cols]], b_z, se_z, p_z):
            tv = float(bv / sv) if sv > 0 else np.nan
            hr_rows.append({"outcome_id": model_id, "spec": "HORSE_RACE_STD_BETA_TOUR21", "term": name, "coef": float(bv), "se_hc3": float(sv), "t_stat": tv, "p_hc3": float(pv), "r2": r2_z, "n": len(sub), "df": df_z})
        # Wald test of H0: std_beta_mig == std_beta_tour (full HC3 covariance)
        diff_b = float(b_z[1] - b_z[2])
        se_diff = float(np.sqrt(max(cov_z[1, 1] + cov_z[2, 2] - 2.0 * cov_z[1, 2], 0.0)))
        t_diff = float(diff_b / se_diff) if se_diff > 0 else np.nan
        p_diff = float(2.0 * (1.0 - stats.t.cdf(abs(t_diff), df=df_z))) if np.isfinite(t_diff) else np.nan
        rob_rows.append(
            {
                "check_type": "WALD_EQUAL_STD_BETA",
                "outcome_id": model_id,
                "spec": "MIG_VS_TOUR21",
                "dropped_geo": "",
                "n": len(sub),
                "mig_beta": float(b_z[1]),
                "mig_p_hc3": float(p_z[1]),
                "tour_beta": float(b_z[2]),
                "tour_p_hc3": float(p_z[2]),
                "diff_mig_minus_tour": diff_b,
                "wald_equal_p": p_diff,
                "r2": r2_z,
            }
        )
        # Predetermined 2018 tourist nights per 1k resident sensitivity
        z18_cols = [fbcol, "tourist_nights_1k_2018", "vacant_share_pct"]
        Z18 = np.column_stack([ones, *[(sub[c].to_numpy(float) - sub[c].mean()) / sub[c].std(ddof=1) for c in z18_cols]])
        b18, _, p18, _, r2_18, _ = _ols_hc3_cov(y, Z18)
        rob_rows.append(
            {
                "check_type": "PREDETERMINED_TOUR2018",
                "outcome_id": model_id,
                "spec": "Z_FB_TOURNIGHTS2018_VAC",
                "dropped_geo": "",
                "n": len(sub),
                "mig_beta": float(b18[1]),
                "mig_p_hc3": float(p18[1]),
                "tour_beta": float(b18[2]),
                "tour_p_hc3": float(p18[2]),
                "diff_mig_minus_tour": float(b18[1] - b18[2]),
                "wald_equal_p": np.nan,
                "r2": r2_18,
            }
        )
        # Sensitivity standardized beta (2024 tourist share)
        z_cols_24 = [fbcol, "tourist_dw_pct_stock_2024", "vacant_share_pct"]
        Z_mat_24 = np.column_stack([ones, *[(sub[c].to_numpy(float) - sub[c].mean()) / sub[c].std(ddof=1) for c in z_cols_24]])
        for res in _ols_hc3(y, Z_mat_24, ["intercept", *[f"z_{c}" for c in z_cols_24]]):
            hr_rows.append({"outcome_id": model_id, "spec": "HORSE_RACE_STD_BETA_TOUR24", **res})

    # Leave-one-CCAA-out standardized HC3 horse-race on IPVA_NEW_CONTRACT_21_24 (re-standardized per reduced sample)
    sub_new = d17[["geo_code", "ipva_new_contract_21_24_pct", "fb_inflow_21_24_pct", "tourist_dw_pct_stock_2021", "vacant_share_pct", "emcr_ext_fb_21_23_pct_pop21", "emcr_tot_fb_21_23_pct_pop21"]].dropna().copy()
    for drop_g in sub_new["geo_code"].tolist():
        sl = sub_new[sub_new["geo_code"] != drop_g]
        yl = sl["ipva_new_contract_21_24_pct"].to_numpy(float)
        ones_l = np.ones(len(sl))
        zl_cols = ["fb_inflow_21_24_pct", "tourist_dw_pct_stock_2021", "vacant_share_pct"]
        Zl = np.column_stack([ones_l, *[(sl[c].to_numpy(float) - sl[c].mean()) / sl[c].std(ddof=1) for c in zl_cols]])
        bl, _, pl, _, r2l, _ = _ols_hc3_cov(yl, Zl)
        rob_rows.append(
            {
                "check_type": "LOO_REGION_HORSE_RACE",
                "outcome_id": "IPVA_NEW_CONTRACT_21_24",
                "spec": "Z_FB_TOUR21_VAC",
                "dropped_geo": drop_g,
                "n": len(sl),
                "mig_beta": float(bl[1]),
                "mig_p_hc3": float(pl[1]),
                "tour_beta": float(bl[2]),
                "tour_p_hc3": float(pl[2]),
                "diff_mig_minus_tour": float(bl[1] - bl[2]),
                "wald_equal_p": np.nan,
                "r2": r2l,
            }
        )
    # Direct observed migration balances (INE EMCR 69763, 2021-2023) sensitivity on IPVA_NEW_CONTRACT_21_24
    yn = sub_new["ipva_new_contract_21_24_pct"].to_numpy(float)
    ones_n = np.ones(len(sub_new))
    for em_col, em_tag in [
        ("emcr_ext_fb_21_23_pct_pop21", "EMCR_NET_EXTERNAL_FB_21_23"),
        ("emcr_tot_fb_21_23_pct_pop21", "EMCR_NET_TOTAL_FB_21_23"),
    ]:
        ecols = [em_col, "tourist_dw_pct_stock_2021", "vacant_share_pct"]
        Ze = np.column_stack([ones_n, *[(sub_new[c].to_numpy(float) - sub_new[c].mean()) / sub_new[c].std(ddof=1) for c in ecols]])
        be, _, pe, _, r2e, _ = _ols_hc3_cov(yn, Ze)
        rob_rows.append(
            {
                "check_type": "EMCR_DIRECT_FLOW_SENSITIVITY",
                "outcome_id": "IPVA_NEW_CONTRACT_21_24",
                "spec": em_tag,
                "dropped_geo": "",
                "n": len(sub_new),
                "mig_beta": float(be[1]),
                "mig_p_hc3": float(pe[1]),
                "tour_beta": float(be[2]),
                "tour_p_hc3": float(pe[2]),
                "diff_mig_minus_tour": float(be[1] - be[2]),
                "wald_equal_p": np.nan,
                "r2": r2e,
            }
        )

    hr_df = pd.DataFrame(hr_rows)
    rob_df = pd.DataFrame(rob_rows)
    hr_df.to_csv(PROCESSED_DIR / "summary_rent_drivers_horserace.csv", index=False)
    rob_df.to_csv(PROCESSED_DIR / "summary_rent_horserace_robustness.csv", index=False)
    print(
        f"[Analysis] Exported vacancy mismatch ({len(vac_df)} rows), correlations ({len(corr_df)}), "
        f"horse-race ({len(hr_df)}), robustness ({len(rob_df)})"
    )
    return vac_df, corr_df, hr_df


def analyze_rent_adjusted_wages() -> pd.DataFrame:
    """Compute H10 regional real wage changes under national CPI, regional CPI, and 30%/40% tenant rent weights."""
    eaes = pd.read_parquet(PROCESSED_DIR / "ine_regional_eaes_wages.parquet")
    eaes_t = eaes[(eaes["sex"] == "T") & (eaes["measure_code"].isin(["P10", "P25", "P50", "P90", "MEAN"]))].copy()

    ci = pd.read_parquet(PROCESSED_DIR / "ine_regional_cpi_and_ipv.parquet")
    cpi_g = ci[(ci["source_table"] == "INE_76137_ANN_AVG") & (ci["metric_code"] == "CPI_GENERAL")].pivot(
        index="geo_code", columns="year", values="value"
    )
    cpi_r = ci[(ci["source_table"] == "INE_76137_ANN_AVG") & (ci["metric_code"] == "CPI_RENT_041")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipva = pd.read_parquet(PROCESSED_DIR / "ine_regional_ipva_rents.parquet")
    ipva_tot = ipva[(ipva["source_table"] == "INE_59056") & (ipva["breakdown_code"] == "TOTAL") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipva_all_04 = ipva[(ipva["source_table"] == "INE_59004") & (ipva["breakdown_code"] == "TOTAL") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipva_ex = ipva[(ipva["source_table"] == "INE_59004") & (ipva["breakdown_code"] == "EXISTING_CONTRACT") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )
    ipva_new = ipva[(ipva["source_table"] == "INE_59004") & (ipva["breakdown_code"] == "NEW_CONTRACT") & (ipva["metric_type"] == "INDEX_2015_100")].pivot(
        index="geo_code", columns="year", values="value"
    )
    sup = pd.read_parquet(PROCESSED_DIR / "ine_regional_housing_supply_tourism_tenure.parquet")
    ten_mkt = sup[(sup["source_table"] == "INE_76845") & (sup["metric_code"] == "TENURE_MARKET_RENT")].pivot(
        index="geo_code", columns="year", values="value"
    )

    windows = [
        ("2008-2024", 2008, 2024, "IPC_041"),
        ("2015-2024", 2015, 2024, "IPVA"),
        ("2019-2024", 2019, 2024, "IPVA"),
        ("2021-2024_EXISTING_LEASE", 2021, 2024, "IPVA_EXISTING"),
        ("2021-2024_ALL_LEASES", 2021, 2024, "IPVA_ALL_59004"),
        ("2021-2024_NEW_LEASE", 2021, 2024, "IPVA_NEW"),
    ]
    rows: list[dict[str, object]] = []
    for g in ["ES", *SPAIN_17_CCAA_CODES]:
        for w_label, y0, y1, rent_src in windows:
            nat_cpi_f = float(cpi_g.loc["ES", y1] / cpi_g.loc["ES", y0])
            reg_cpi_f = float(cpi_g.loc[g, y1] / cpi_g.loc[g, y0])
            rent_ipc_f = float(cpi_r.loc[g, y1] / cpi_r.loc[g, y0])
            if rent_src == "IPVA_NEW" and g in ipva_new.index and pd.notna(ipva_new.loc[g, y0]) and pd.notna(ipva_new.loc[g, y1]):
                rent_f = float(ipva_new.loc[g, y1] / ipva_new.loc[g, y0])
                rent_src_used = "IPVA_NEW_CONTRACT"
            elif rent_src == "IPVA_EXISTING" and g in ipva_ex.index and pd.notna(ipva_ex.loc[g, y0]) and pd.notna(ipva_ex.loc[g, y1]):
                rent_f = float(ipva_ex.loc[g, y1] / ipva_ex.loc[g, y0])
                rent_src_used = "IPVA_EXISTING_CONTRACT"
            elif rent_src == "IPVA_ALL_59004" and g in ipva_all_04.index and pd.notna(ipva_all_04.loc[g, y0]) and pd.notna(ipva_all_04.loc[g, y1]):
                rent_f = float(ipva_all_04.loc[g, y1] / ipva_all_04.loc[g, y0])
                rent_src_used = "IPVA_ALL_59004"
            elif rent_src == "IPVA" and g in ipva_tot.index and pd.notna(ipva_tot.loc[g, y0]) and pd.notna(ipva_tot.loc[g, y1]):
                rent_f = float(ipva_tot.loc[g, y1] / ipva_tot.loc[g, y0])
                rent_src_used = "IPVA"
            elif rent_src in ("IPVA", "IPVA_NEW", "IPVA_EXISTING", "IPVA_ALL_59004"):
                # Basque Country (ES21) and Navarre (ES22) are foral tax regimes outside AEAT-based INE IPVA
                rent_f = rent_ipc_f
                rent_src_used = "IPC_041_FORAL_FALLBACK"
            else:
                rent_f = rent_ipc_f
                rent_src_used = "IPC_041"

            # Stylized non-rent CPI ratio backing out national ~3.5% actual-rental basket weight
            w0 = SPANISH_CPI_RENT_WEIGHT_PROXY
            non_rent_f = (reg_cpi_f - w0 * rent_ipc_f) / (1.0 - w0)
            tenant_30_f = 0.70 * non_rent_f + 0.30 * rent_f
            tenant_40_f = 0.60 * non_rent_f + 0.40 * rent_f

            mkt_share_24 = float(ten_mkt.loc[g, 2024]) if g in ten_mkt.index and 2024 in ten_mkt.columns else np.nan
            mkt_share_25 = float(ten_mkt.loc[g, 2025]) if g in ten_mkt.index and 2025 in ten_mkt.columns else np.nan

            for meas in ("P10", "P25", "P50", "P90", "MEAN"):
                sub = eaes_t[(eaes_t["geo_code"] == g) & (eaes_t["measure_code"] == meas)].set_index("year")["value"]
                v0, v1 = float(sub.loc[y0]), float(sub.loc[y1])
                nom_f = v1 / v0
                real_reg_cpi = (nom_f / reg_cpi_f - 1.0) * 100.0
                t30 = (nom_f / tenant_30_f - 1.0) * 100.0
                t40 = (nom_f / tenant_40_f - 1.0) * 100.0
                rows.append(
                    {
                        "geo_code": g,
                        "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                        "region_name_es": SPAIN_NUTS2_NAMES[g]["es"],
                        "cluster": REGIONAL_CLUSTER_MAP.get(g, "NATIONAL"),
                        "window": w_label,
                        "rent_source": rent_src_used,
                        "measure_code": meas,
                        "wage_nom_y0": v0,
                        "wage_nom_y1": v1,
                        "nom_pct": (nom_f - 1.0) * 100.0,
                        "reg_cpi_pct": (reg_cpi_f - 1.0) * 100.0,
                        "rent_idx_pct": (rent_f - 1.0) * 100.0,
                        "real_nat_cpi_pct": (nom_f / nat_cpi_f - 1.0) * 100.0,
                        "real_reg_cpi_pct": real_reg_cpi,
                        "tenant_adj_30_pct": t30,
                        "tenant_adj_40_pct": t40,
                        "rent_penalty_30_pp": t30 - real_reg_cpi,
                        "rent_penalty_40_pp": t40 - real_reg_cpi,
                        "mkt_rent_share_2024_pct": mkt_share_24,
                        "mkt_rent_share_2025_pct": mkt_share_25,
                    }
                )

    out_df = pd.DataFrame(rows)
    out_df.to_csv(PROCESSED_DIR / "summary_regional_real_wages_rent_adjusted.csv", index=False)

    # Compact matched 2021-2024 comparison table (Existing vs. All vs. New leases + incremental penalty)
    m_rows: list[dict[str, object]] = []
    sub_2124 = out_df[
        out_df["window"].isin(["2021-2024_EXISTING_LEASE", "2021-2024_ALL_LEASES", "2021-2024_NEW_LEASE"])
        & (out_df["measure_code"].isin(["P50", "P10"]))
        & (out_df["rent_source"] != "IPC_041_FORAL_FALLBACK")
    ]
    for (g, meas), grp in sub_2124.groupby(["geo_code", "measure_code"]):
        idx = grp.set_index("window")
        if not {"2021-2024_EXISTING_LEASE", "2021-2024_ALL_LEASES", "2021-2024_NEW_LEASE"}.issubset(idx.index):
            continue
        r_ex = idx.loc["2021-2024_EXISTING_LEASE"]
        r_all = idx.loc["2021-2024_ALL_LEASES"]
        r_new = idx.loc["2021-2024_NEW_LEASE"]
        m_rows.append(
            {
                "geo_code": g,
                "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                "region_name_es": SPAIN_NUTS2_NAMES[g]["es"],
                "measure_code": meas,
                "real_reg_cpi_pct": float(r_new["real_reg_cpi_pct"]),
                "rent_existing_pct": float(r_ex["rent_idx_pct"]),
                "rent_all_pct": float(r_all["rent_idx_pct"]),
                "rent_new_pct": float(r_new["rent_idx_pct"]),
                "existing_30_pct": float(r_ex["tenant_adj_30_pct"]),
                "all_30_pct": float(r_all["tenant_adj_30_pct"]),
                "new_30_pct": float(r_new["tenant_adj_30_pct"]),
                "new_minus_existing_30_pp": float(r_new["tenant_adj_30_pct"] - r_ex["tenant_adj_30_pct"]),
                "new_rent_penalty_30_pp": float(r_new["rent_penalty_30_pp"]),
                "existing_40_pct": float(r_ex["tenant_adj_40_pct"]),
                "all_40_pct": float(r_all["tenant_adj_40_pct"]),
                "new_40_pct": float(r_new["tenant_adj_40_pct"]),
                "new_minus_existing_40_pp": float(r_new["tenant_adj_40_pct"] - r_ex["tenant_adj_40_pct"]),
                "new_rent_penalty_40_pp": float(r_new["rent_penalty_40_pp"]),
            }
        )
    matched_df = pd.DataFrame(m_rows).sort_values(["measure_code", "new_30_pct"])
    matched_df.to_csv(PROCESSED_DIR / "summary_h10_matched_2021_2024_scenarios.csv", index=False)
    print(
        f"[Analysis] Exported rent-adjusted regional wages ({len(out_df)} rows) "
        f"& matched 2021-2024 scenarios ({len(matched_df)} rows)"
    )
    return out_df


def main() -> None:
    analyze_housing_supply_and_bde()
    analyze_vacancies_and_rent_horserace()
    analyze_rent_adjusted_wages()


if __name__ == "__main__":
    main()
