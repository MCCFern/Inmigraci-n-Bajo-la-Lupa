"""Phase 3 Analysis (H8 & H11): Regional typology, equal-slopes F-test, lockdown-adjusted PYP shift-share,
matched TWFE-IV + Anderson-Rubin weak-IV-robust CIs, regime weights, LORO IV, and employment decomposition.

Exports tidy CSV summaries to `data/processed/`:
- `summary_regional_panel_annual.csv` (ES + 19 NUTS-2, 2000-2025, incl. ann-avg pop & harmonized LFS cit. rates)
- `summary_regional_typology_2002_2025.csv` (ES + 19 NUTS-2, researcher-defined typologies & metrics)
- `summary_regional_simpson_audit.csv` (Pooled OLS/WLS, cluster FE + HC3 SEs, equal-slopes F-test, pop-denom sensitivity)
- `summary_regional_sectoral_shift_share.csv` (Annual PYP chained shift-share across windows incl. 2019-20, 2020-24, 2022-24)
- `summary_regional_shift_share_annual.csv` (Year-by-year PYP transitions 2001-2024 + NACE G-I hours shock)
- `summary_panel_fe_and_iv_models.csv` (OLS, TWFE, Period-FE 2SLS, matched TWFE-IV, AR 95% CIs, Holm-Bonferroni)
- `summary_panel_jackknife_leave_one_out.csv` (Leave-one-CCAA-out re-estimations across specs)
- `summary_shift_share_iv_diagnostics.csv` (2002 enclave shares, national shift weights, JRS-2018 serial correlation)
- `summary_iv_regime_weights_and_loro.csv` (omega_t covariance weights, LORO IV, 2019-24-only, annual ex-Wave-1 IV)
- `summary_regional_emp_kitagawa_decomp.csv` (Harmonized 15-64 citizenship Kitagawa within vs. composition decomposition)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.config import (
    PROCESSED_DIR,
    REGIONAL_CLUSTER_MAP,
    SPAIN_17_CCAA_CODES,
    SPAIN_NUTS2_NAMES,
)

A10_SECTORS: tuple[str, ...] = ("A", "B-E", "F", "G-I", "J", "K", "L", "M_N", "O-Q", "R-U")
EX_L_SECTORS: tuple[str, ...] = ("A", "B-E", "F", "G-I", "J", "K", "M_N", "O-Q", "R-U")


def _cluster_ols_cr1(
    y: np.ndarray,
    X: np.ndarray,
    clusters: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Closed-form OLS with cluster-robust CR1 standard errors and Student-t(G-1) p-values."""
    n, k = X.shape
    uniq_g = np.unique(clusters)
    g_count = len(uniq_g)
    xtx_inv = np.linalg.pinv(X.T @ X)
    beta = xtx_inv @ (X.T @ y)
    resid = y - X @ beta

    meat = np.zeros((k, k), dtype=float)
    for g in uniq_g:
        idx = clusters == g
        xg_ug = X[idx].T @ resid[idx]
        meat += np.outer(xg_ug, xg_ug)

    dof_scale = (g_count / (g_count - 1.0)) * ((n - 1.0) / max(n - k, 1.0))
    cov = dof_scale * (xtx_inv @ meat @ xtx_inv)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    t_vals = np.divide(beta, se, out=np.full_like(beta, np.nan), where=se > 0)
    df = g_count - 1
    p_vals = 2.0 * (1.0 - stats.t.cdf(np.abs(t_vals), df=df))
    return beta, se, p_vals, df


def _holm_bonferroni(p_values: list[float]) -> list[float]:
    """Step-down Holm-Bonferroni adjusted p-values preserving original order."""
    m = len(p_values)
    if m == 0:
        return []
    order = np.argsort([p if np.isfinite(p) else 1.0 for p in p_values])
    adj = np.empty(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        raw_p = p_values[idx]
        if not np.isfinite(raw_p):
            adj[idx] = np.nan
            continue
        val = min(1.0, (m - rank) * raw_p)
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj.tolist()


def _cluster_2sls_cr1(
    y: np.ndarray,
    endog: np.ndarray,
    W: np.ndarray,
    instr: np.ndarray,
    clusters: np.ndarray,
) -> dict[str, float | bool | str]:
    """Single-endogenous, single-excluded-instrument 2SLS with CR1 SEs, effective F, and exact AR 95% CI."""
    n = len(y)
    uniq_g = np.unique(clusters)
    g_count = len(uniq_g)
    df = g_count - 1
    t_crit = float(stats.t.ppf(0.975, df=df))

    # First stage: endog = pi * instr + gamma * W + v
    Z = np.column_stack([instr, W])
    X = np.column_stack([endog, W])
    k = X.shape[1]

    fs_beta, fs_se, fs_p, _ = _cluster_ols_cr1(endog, Z, clusters)
    endog_hat = Z @ fs_beta
    eff_f = float((fs_beta[0] / fs_se[0]) ** 2) if fs_se[0] > 0 else np.nan

    # Second stage using predicted endog_hat
    X_hat = np.column_stack([endog_hat, W])
    xhxh_inv = np.linalg.pinv(X_hat.T @ X_hat)
    beta = xhxh_inv @ (X_hat.T @ y)

    # Structural residuals computed with ACTUAL X, not X_hat
    resid = y - X @ beta
    meat = np.zeros((k, k), dtype=float)
    for g in uniq_g:
        idx = clusters == g
        xhg_ug = X_hat[idx].T @ resid[idx]
        meat += np.outer(xhg_ug, xhg_ug)

    dof_scale = (g_count / (g_count - 1.0)) * ((n - 1.0) / max(n - k, 1.0))
    cov = dof_scale * (xhxh_inv @ meat @ xhxh_inv)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    t_val = float(beta[0] / se[0]) if se[0] > 0 else np.nan
    p_val = float(2.0 * (1.0 - stats.t.cdf(abs(t_val), df=df))) if np.isfinite(t_val) else np.nan

    # Exact closed-form CR1 Anderson-Rubin (AR) 95% confidence set via FWL residualization
    proj_w = W @ np.linalg.pinv(W.T @ W) @ W.T
    y_t = y - proj_w @ y
    m_t = endog - proj_w @ endog
    z_t = instr - proj_w @ instr
    zz = float(np.dot(z_t, z_t))
    pi_fwl = float(np.dot(z_t, m_t) / zz) if zz > 0 else np.nan
    gamma_y = float(np.dot(z_t, y_t) / zz) if zz > 0 else np.nan
    e_y = y_t - gamma_y * z_t
    e_m = m_t - pi_fwl * z_t

    ar_meat = np.zeros((2, 2), dtype=float)
    for g in uniq_g:
        idx = clusters == g
        sc = np.array([np.dot(z_t[idx], e_y[idx]), np.dot(z_t[idx], e_m[idx])], dtype=float) / zz
        ar_meat += np.outer(sc, sc)
    ar_cov = dof_scale * ar_meat
    v_yy = float(ar_cov[0, 0])
    v_ym = float(ar_cov[0, 1])
    v_mm = float(ar_cov[1, 1])

    ar_p_zero = (
        float(2.0 * (1.0 - stats.t.cdf(abs(gamma_y / np.sqrt(v_yy)), df=df)))
        if (np.isfinite(gamma_y) and v_yy > 0)
        else np.nan
    )
    a_q = pi_fwl**2 - (t_crit**2) * v_mm
    b_q = -2.0 * (gamma_y * pi_fwl - (t_crit**2) * v_ym)
    c_q = gamma_y**2 - (t_crit**2) * v_yy
    disc = b_q**2 - 4.0 * a_q * c_q

    if np.isfinite(a_q) and a_q > 0 and disc >= 0:
        sq = float(np.sqrt(disc))
        r1, r2 = sorted([(-b_q - sq) / (2.0 * a_q), (-b_q + sq) / (2.0 * a_q)])
        ar_low, ar_high, ar_bounded = float(r1), float(r2), True
        ar_str = f"[{r1:.3f}, {r2:.3f}]"
    elif np.isfinite(a_q) and a_q <= 0 and disc >= 0 and abs(a_q) > 1e-12:
        sq = float(np.sqrt(disc))
        r1, r2 = sorted([(-b_q - sq) / (2.0 * a_q), (-b_q + sq) / (2.0 * a_q)])
        ar_low, ar_high, ar_bounded = float(-np.inf), float(np.inf), False
        ar_str = f"(-inf, {r1:.3f}] U [{r2:.3f}, +inf)"
    else:
        ar_low, ar_high, ar_bounded = float(-np.inf), float(np.inf), False
        ar_str = "(-inf, +inf)"

    return {
        "beta": float(beta[0]),
        "se_cr1": float(se[0]),
        "p_t_cr1": p_val,
        "ci95_low": float(beta[0] - t_crit * se[0]),
        "ci95_high": float(beta[0] + t_crit * se[0]),
        "df_clusters": df,
        "first_stage_pi": float(fs_beta[0]),
        "first_stage_se_cr1": float(fs_se[0]),
        "first_stage_p": float(fs_p[0]),
        "first_stage_eff_f": eff_f,
        "ar_p_zero": ar_p_zero,
        "ar_ci_low": ar_low,
        "ar_ci_high": ar_high,
        "ar_is_bounded": ar_bounded,
        "ar_ci_str": ar_str,
    }


def _chain_volume_index(df_sec: pd.DataFrame, sectors: tuple[str, ...], ref_year: int = 2020) -> pd.DataFrame:
    """Chain-link regional real GVA index (ref_year=100) from CP_MEUR & PYP_MEUR across `sectors`."""
    sub = df_sec[df_sec["nace_r2"].isin(sectors)].copy()
    piv = (
        sub.pivot_table(index=["geo_code", "year", "nace_r2"], columns="metric_id", values="value", aggfunc="first")
        .dropna(subset=["B1G_CP_MEUR"])
        .reset_index()
    )
    out_rows: list[dict[str, float | int | str]] = []
    for geo, gdf in piv.groupby("geo_code"):
        ann = gdf.groupby("year").agg(
            cp_sum=("B1G_CP_MEUR", "sum"),
            pyp_sum=("B1G_PYP_MEUR", "sum"),
            n_pyp=("B1G_PYP_MEUR", "count"),
        ).sort_index()
        years = ann.index.tolist()
        if ref_year not in years:
            continue
        idx_map: dict[int, float] = {ref_year: 100.0}
        # Forward chain
        for y in years:
            if y > ref_year and (y - 1) in idx_map and ann.loc[y, "n_pyp"] == len(sectors):
                ratio = ann.loc[y, "pyp_sum"] / ann.loc[y - 1, "cp_sum"]
                idx_map[y] = idx_map[y - 1] * ratio
        # Backward chain
        for y in sorted(years, reverse=True):
            if y <= ref_year and (y - 1) in years and ann.loc[y, "n_pyp"] == len(sectors):
                ratio = ann.loc[y, "pyp_sum"] / ann.loc[y - 1, "cp_sum"]
                idx_map[y - 1] = idx_map[y] / ratio
        ref_cp = float(ann.loc[ref_year, "cp_sum"])
        for y, iv in sorted(idx_map.items()):
            out_rows.append(
                {
                    "geo_code": geo,
                    "year": y,
                    "gva_exl_clv20_meur": ref_cp * (iv / 100.0),
                    "gva_exl_i20": iv,
                }
            )
    return pd.DataFrame(out_rows)


def build_regional_panel() -> pd.DataFrame:
    """Merge regional demography, accounts, tourism, labor, wages, and housing indices (2000-2025)."""
    # 1. Population 2x2 (Jan-1 snapshots)
    pop2 = pd.read_parquet(PROCESSED_DIR / "ine_regional_pop_2x2.parquet")
    p_jan = pop2[(pop2["month"] == 1) & (pop2["sex"] == "T")].copy()
    p_tot = p_jan[(p_jan["citizenship_group"] == "TOTAL") & (p_jan["birth_group"] == "TOTAL")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_total_jan1"})
    p_fb = p_jan[(p_jan["citizenship_group"] == "TOTAL") & (p_jan["birth_group"] == "FOREIGN")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_foreign_born_jan1"})
    p_nb = p_jan[(p_jan["citizenship_group"] == "TOTAL") & (p_jan["birth_group"] == "NATIVE")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_native_born_jan1"})
    p_fc = p_jan[(p_jan["citizenship_group"] == "FOREIGN") & (p_jan["birth_group"] == "TOTAL")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_foreign_cit_jan1"})
    panel = p_tot.merge(p_fb, on=["geo_code", "year"], how="left")
    panel = panel.merge(p_nb, on=["geo_code", "year"], how="left")
    panel = panel.merge(p_fc, on=["geo_code", "year"], how="left")
    panel["foreign_born_pct"] = panel["pop_foreign_born_jan1"] / panel["pop_total_jan1"] * 100.0
    panel["foreign_citizen_pct"] = panel["pop_foreign_cit_jan1"] / panel["pop_total_jan1"] * 100.0
    panel["naturalization_blindspot_pp"] = panel["foreign_born_pct"] - panel["foreign_citizen_pct"]

    # 2. Age x birthplace Jan-1 (working-age 15-64 & 65+)
    age_df = pd.read_parquet(PROCESSED_DIR / "ine_regional_age_cob_jan1.parquet")
    age_t = age_df[(age_df["sex"] == "T") & (age_df["age_band"] != "TOTAL")].copy()
    age_agg = (
        age_t.groupby(["geo_code", "year", "birth_group", "broad_age_group"], as_index=False)["value"].sum()
    )
    wa_nat = age_agg[(age_agg["birth_group"] == "NATIVE") & (age_agg["broad_age_group"] == "Y15-64")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_15_64_native_born"})
    wa_for = age_agg[(age_agg["birth_group"] == "FOREIGN") & (age_agg["broad_age_group"] == "Y15-64")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_15_64_foreign_born"})
    wa_tot = age_agg[(age_agg["birth_group"] == "TOTAL") & (age_agg["broad_age_group"] == "Y15-64")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_15_64_total"})
    p65 = age_agg[(age_agg["birth_group"] == "TOTAL") & (age_agg["broad_age_group"] == "Y_GE65")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "pop_65_plus_total"})
    for sub_df in (wa_nat, wa_for, wa_tot, p65):
        panel = panel.merge(sub_df, on=["geo_code", "year"], how="left")
    panel["old_age_dep_per_100"] = panel["pop_65_plus_total"] / panel["pop_15_64_total"] * 100.0

    # 3. Eurostat regional accounts
    acc = pd.read_parquet(PROCESSED_DIR / "eurostat_regional_accounts.parquet")
    tot_acc = acc[acc["nace_r2"] == "TOTAL"].pivot_table(
        index=["geo_code", "year"], columns="metric_id", values="value", aggfunc="first"
    ).reset_index()

    # Exact CLV20 GDP & GVA scaled from 2020 nominal reference
    ref20 = tot_acc[tot_acc["year"] == 2020][["geo_code", "GDP_MIO_EUR", "B1G_CP_MEUR"]].rename(
        columns={"GDP_MIO_EUR": "gdp_2020_meur", "B1G_CP_MEUR": "gva_2020_meur"}
    )
    tot_acc = tot_acc.merge(ref20, on="geo_code", how="left")
    tot_acc["gdp_real_clv20_meur"] = tot_acc["gdp_2020_meur"] * (tot_acc["B1GQ_I20"] / 100.0)
    tot_acc["gva_real_clv20_meur"] = tot_acc["gva_2020_meur"] * (tot_acc["B1G_I20"] / 100.0)

    # Ex-real-estate (NACE L) real GVA via PYP chaining & hours
    sec_gva = acc[(acc["dataset"] == "nama_10r_3gva") & (acc["nace_r2"].isin(A10_SECTORS))]
    exl_chain = _chain_volume_index(sec_gva, EX_L_SECTORS, ref_year=2020)
    exl_hrs = (
        acc[(acc["metric_id"] == "HOURS_EMP_THS") & (acc["nace_r2"].isin(EX_L_SECTORS))]
        .groupby(["geo_code", "year"], as_index=False)["value"]
        .sum()
        .rename(columns={"value": "hours_exl_emp_ths"})
    )
    exl_emp = (
        acc[(acc["metric_id"] == "EMP_EMP_THS") & (acc["nace_r2"].isin(EX_L_SECTORS))]
        .groupby(["geo_code", "year"], as_index=False)["value"]
        .sum()
        .rename(columns={"value": "emp_exl_ths"})
    )

    keep_acc = [
        "geo_code", "year", "GDP_MIO_EUR", "GDP_PPS_EU27_2020_HAB",
        "gdp_real_clv20_meur", "gva_real_clv20_meur",
        "HOURS_EMP_THS", "HOURS_SAL_THS", "EMP_EMP_THS", "EMP_SAL_THS",
        "D1_CP_MEUR", "HH_B6N_EUR_HAB", "HH_B6N_PPS_EU27_2020_HAB",
    ]
    panel = panel.merge(tot_acc[keep_acc], on=["geo_code", "year"], how="outer")
    panel = panel.merge(exl_chain, on=["geo_code", "year"], how="left")
    panel = panel.merge(exl_hrs, on=["geo_code", "year"], how="left")
    panel = panel.merge(exl_emp, on=["geo_code", "year"], how="left")

    # 4. Eurostat demography & tourism nights
    dt = pd.read_parquet(PROCESSED_DIR / "eurostat_regional_demo_tourism.parquet")
    tour_p = dt[(dt["metric_id"] == "TOUR_NIGHTS_P_THAB") & (dt["sub_dim"] == "TOTAL")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "tourist_nights_per_1k_hab"})
    tour_nr = dt[(dt["metric_id"] == "TOUR_NIGHTS_NR") & (dt["sub_dim"] == "TOTAL")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "tourist_nights_total"})
    gind_jan = dt[(dt["metric_id"] == "DEMO_JAN")][["geo_code", "year", "value"]].rename(
        columns={"value": "eurostat_pop_jan1"}
    )
    for sub_df in (tour_p, tour_nr, gind_jan):
        panel = panel.merge(sub_df, on=["geo_code", "year"], how="left")

    # 5. Regional LFS, EPA nationality, CRE cross-check
    lab = pd.read_parquet(PROCESSED_DIR / "regional_labor_and_cre.parquet")
    lfs_emp = lab[(lab["source_table"] == "lfst_r_lfe2emprt") & (lab["group_dim"] == "Y15-64")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "lfs_emp_rate_15_64"})
    lfs_act = lab[(lab["source_table"] == "lfst_r_lfp2actrt") & (lab["group_dim"] == "Y15-64")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "lfs_act_rate_15_64"})
    # Annual averages of INE EPA 65310 (employment rate, 16+) by citizenship
    epa_tot = (
        lab[(lab["source_table"] == "INE_65310") & (lab["sex"] == "T") & (lab["group_dim"] == "TOTAL")]
        .groupby(["geo_code", "year"], as_index=False)["value"].mean()
        .rename(columns={"value": "epa_emp_rate_total"})
    )
    epa_es = (
        lab[(lab["source_table"] == "INE_65310") & (lab["sex"] == "T") & (lab["group_dim"] == "ES_CITIZEN")]
        .groupby(["geo_code", "year"], as_index=False)["value"].mean()
        .rename(columns={"value": "epa_emp_rate_es_cit"})
    )
    epa_for = (
        lab[(lab["source_table"] == "INE_65310") & (lab["sex"] == "T") & (lab["group_dim"] == "FOREIGN_TOTAL")]
        .groupby(["geo_code", "year"], as_index=False)["value"].mean()
        .rename(columns={"value": "epa_emp_rate_for_cit"})
    )
    # Harmonized Eurostat LFS employment & activity rates by citizenship (Y15-64 & Y25-54)
    cit_frames: list[pd.DataFrame] = []
    for src_tbl, prefix in [
        ("lfst_r_lfe2emprtn", "lfs_emp"),
        ("lfst_r_lfp2actrtn", "lfs_act"),
    ]:
        sub_c = lab[lab["source_table"] == src_tbl].copy()
        if not sub_c.empty:
            piv_c = sub_c.pivot_table(
                index=["geo_code", "year"], columns="group_dim", values="value", aggfunc="first"
            ).reset_index()
            ren_c = {
                "Y15-64__TOTAL": f"{prefix}_15_64_total",
                "Y15-64__NAT": f"{prefix}_15_64_nat",
                "Y15-64__FOR": f"{prefix}_15_64_for",
                "Y25-54__TOTAL": f"{prefix}_25_54_total",
                "Y25-54__NAT": f"{prefix}_25_54_nat",
                "Y25-54__FOR": f"{prefix}_25_54_for",
            }
            piv_c = piv_c.rename(columns=ren_c)
            keep_c = ["geo_code", "year", *[v for v in ren_c.values() if v in piv_c.columns]]
            cit_frames.append(piv_c[keep_c])
    cre_prod = lab[lab["source_table"] == "INE_45600"][["geo_code", "year", "value"]].rename(
        columns={"value": "cre_prod_growth_pct"}
    )
    cre_gdppc = lab[lab["source_table"] == "INE_45599"][["geo_code", "year", "value"]].rename(
        columns={"value": "cre_gdppc_growth_pct"}
    )
    for sub_df in (lfs_emp, lfs_act, epa_tot, epa_es, epa_for, *cit_frames, cre_prod, cre_gdppc):
        panel = panel.merge(sub_df, on=["geo_code", "year"], how="left")

    # 6. Regional CPI, IPV, IPVA
    ci = pd.read_parquet(PROCESSED_DIR / "ine_regional_cpi_and_ipv.parquet")
    cpi_a = ci[(ci["source_table"] == "INE_76137_ANN_AVG")].pivot_table(
        index=["geo_code", "year"], columns="metric_code", values="value", aggfunc="first"
    ).reset_index().rename(columns={"CPI_GENERAL": "cpi_general_idx", "CPI_RENT_041": "cpi_rent_041_idx"})
    ipv_a = ci[(ci["source_table"] == "INE_80271") & (ci["metric_code"] == "IPV_GENERAL") & (ci["metric_type"] == "INDEX_ANN_AVG")][
        ["geo_code", "year", "value"]
    ].rename(columns={"value": "ipv_general_idx"})
    ipva = pd.read_parquet(PROCESSED_DIR / "ine_regional_ipva_rents.parquet")
    ipva_tot = ipva[
        (ipva["source_table"] == "INE_59056")
        & (ipva["breakdown_code"] == "TOTAL")
        & (ipva["metric_type"] == "INDEX_2015_100")
    ][["geo_code", "year", "value"]].rename(columns={"value": "ipva_total_idx"})
    for sub_df in (cpi_a, ipv_a, ipva_tot):
        panel = panel.merge(sub_df, on=["geo_code", "year"], how="left")

    # 7. Regional EAES wages (Both sexes: P10, P50, MEAN)
    eaes = pd.read_parquet(PROCESSED_DIR / "ine_regional_eaes_wages.parquet")
    eaes_t = eaes[(eaes["sex"] == "T") & (eaes["measure_code"].isin(["P10", "P50", "MEAN"]))].pivot_table(
        index=["geo_code", "year"], columns="measure_code", values="value", aggfunc="first"
    ).reset_index().rename(columns={"P10": "eaes_p10_nom", "P50": "eaes_p50_nom", "MEAN": "eaes_mean_nom"})
    panel = panel.merge(eaes_t, on=["geo_code", "year"], how="left")

    # Derived real ratios (Jan-1 baseline + annual-average and following-Jan-1 denominator sensitivity)
    panel = panel.sort_values(["geo_code", "year"]).reset_index(drop=True)
    pop_denom = panel["pop_total_jan1"].combine_first(panel["eurostat_pop_jan1"])
    panel["pop_total_base_jan1"] = pop_denom
    panel["pop_total_next_jan1"] = panel.groupby("geo_code")["pop_total_base_jan1"].shift(-1)
    panel["pop_total_ann_avg"] = 0.5 * (panel["pop_total_base_jan1"] + panel["pop_total_next_jan1"])
    panel["real_gdp_pc_clv20_eur"] = (panel["gdp_real_clv20_meur"] * 1e6) / pop_denom
    panel["real_gdp_pc_ann_avg_clv20_eur"] = (panel["gdp_real_clv20_meur"] * 1e6) / panel["pop_total_ann_avg"]
    panel["real_gdp_pc_next_jan1_clv20_eur"] = (panel["gdp_real_clv20_meur"] * 1e6) / panel["pop_total_next_jan1"]
    panel["real_gva_per_hr_clv20"] = (panel["gva_real_clv20_meur"] * 1e3) / panel["HOURS_EMP_THS"]
    panel["real_gva_exl_per_hr_clv20"] = (panel["gva_exl_clv20_meur"] * 1e3) / panel["hours_exl_emp_ths"]
    panel["d1_per_sal_hr_nom"] = (panel["D1_CP_MEUR"] * 1e3) / panel["HOURS_SAL_THS"]

    # Rebase regional CPI to 2024=100 for intuitive constant-2024-EUR comparisons
    cpi24 = panel[panel["year"] == 2024][["geo_code", "cpi_general_idx"]].rename(
        columns={"cpi_general_idx": "cpi_2024"}
    )
    panel = panel.merge(cpi24, on="geo_code", how="left")
    cpi_factor = panel["cpi_2024"] / panel["cpi_general_idx"]
    panel["real_d1_per_sal_hr_cpi24"] = panel["d1_per_sal_hr_nom"] * cpi_factor
    panel["real_eaes_p50_cpi24"] = panel["eaes_p50_nom"] * cpi_factor
    panel["real_eaes_p10_cpi24"] = panel["eaes_p10_nom"] * cpi_factor
    panel["real_hh_b6n_hab_cpi24"] = panel["HH_B6N_EUR_HAB"] * cpi_factor

    # Aggregate official statistical flags (Rule #4: preserve p/b/d/e flags through analytical exports)
    flag_frames = [
        p_jan[(p_jan["citizenship_group"] == "TOTAL") & (p_jan["birth_group"] == "TOTAL")][["geo_code", "year", "flag"]],
        acc[acc["nace_r2"] == "TOTAL"][["geo_code", "year", "flag"]],
        dt[dt["metric_id"].isin(["DEMO_JAN", "TOUR_NIGHTS_P_THAB"])][["geo_code", "year", "flag"]],
        lab[
            ((lab["source_table"] == "lfst_r_lfe2emprt") & (lab["group_dim"] == "Y15-64"))
            | (lab["source_table"] == "INE_45600")
        ][["geo_code", "year", "flag"]],
    ]
    all_flags = pd.concat(flag_frames, ignore_index=True)
    flag_agg = (
        all_flags.groupby(["geo_code", "year"], as_index=False)["flag"]
        .agg(lambda s: ",".join(sorted({tok.strip() for v in s.dropna() for tok in str(v).split(",") if tok.strip()})))
    )
    panel = panel.merge(flag_agg, on=["geo_code", "year"], how="left")
    panel["flag"] = panel["flag"].fillna("")

    panel = panel[(panel["year"] >= 2000) & (panel["year"] <= 2025)].copy()
    panel["region_name_en"] = panel["geo_code"].map(lambda g: SPAIN_NUTS2_NAMES[g]["en"])
    panel["region_name_es"] = panel["geo_code"].map(lambda g: SPAIN_NUTS2_NAMES[g]["es"])
    panel["in_17_panel"] = panel["geo_code"].isin(SPAIN_17_CCAA_CODES)
    panel["cluster"] = panel["geo_code"].map(REGIONAL_CLUSTER_MAP).fillna("OTHER")
    panel = panel.sort_values(["geo_code", "year"]).reset_index(drop=True)

    out = PROCESSED_DIR / "summary_regional_panel_annual.csv"
    panel.to_csv(out, index=False)
    print(f"[Analysis] Exported {out.name} ({len(panel):,} rows, {panel['geo_code'].nunique()} geos)")
    return panel


def _ann_log_growth(v0: float, v1: float, years: int) -> float:
    if not (np.isfinite(v0) and np.isfinite(v1) and v0 > 0 and v1 > 0 and years > 0):
        return np.nan
    return float((np.log(v1 / v0) / years) * 100.0)


def analyze_typology_and_simpson(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Export H8 cluster typology (2002-2025) and formal aggregation / Simpson's Paradox audit."""
    geos = ["ES", *SPAIN_17_CCAA_CODES, "ES63", "ES64"]
    rows: list[dict[str, object]] = []
    for g in geos:
        sub = panel[panel["geo_code"] == g].set_index("year")
        if 2019 not in sub.index or 2024 not in sub.index:
            continue
        r02 = sub.loc[2002] if 2002 in sub.index else None
        r07 = sub.loc[2007] if 2007 in sub.index else None
        r13 = sub.loc[2013] if 2013 in sub.index else None
        r19 = sub.loc[2019]
        r24 = sub.loc[2024]
        r25 = sub.loc[2025] if 2025 in sub.index else None

        fb_inflow_19_24_pct = (r24["pop_foreign_born_jan1"] - r19["pop_foreign_born_jan1"]) / r19["pop_total_jan1"] * 100.0
        fb_inflow_02_24_pct = (
            (r24["pop_foreign_born_jan1"] - r02["pop_foreign_born_jan1"]) / r02["pop_total_jan1"] * 100.0
            if r02 is not None else np.nan
        )
        fb_inflow_19_25_pct = (
            (r25["pop_foreign_born_jan1"] - r19["pop_foreign_born_jan1"]) / r19["pop_total_jan1"] * 100.0
            if r25 is not None else np.nan
        )

        rows.append(
            {
                "geo_code": g,
                "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                "region_name_es": SPAIN_NUTS2_NAMES[g]["es"],
                "in_17_panel": g in SPAIN_17_CCAA_CODES,
                "cluster": REGIONAL_CLUSTER_MAP.get(g, "NATIONAL" if g == "ES" else "AUTON_CITY"),
                "flag_2024": str(r24["flag"]),
                "flag_2025": str(r25["flag"]) if r25 is not None else "",
                "fb_pct_2002": float(r02["foreign_born_pct"]) if r02 is not None else np.nan,
                "fb_pct_2019": float(r19["foreign_born_pct"]),
                "fb_pct_2024": float(r24["foreign_born_pct"]),
                "fb_pct_2025": float(r25["foreign_born_pct"]) if r25 is not None else np.nan,
                "fcit_pct_2025": float(r25["foreign_citizen_pct"]) if r25 is not None else np.nan,
                "naturalization_blindspot_2025_pp": float(r25["naturalization_blindspot_pp"]) if r25 is not None else np.nan,
                "pop_fb_2025": float(r25["pop_foreign_born_jan1"]) if r25 is not None else np.nan,
                "fb_inflow_19_24_pct_pop19": float(fb_inflow_19_24_pct),
                "fb_inflow_19_25_pct_pop19": float(fb_inflow_19_25_pct),
                "fb_inflow_02_24_pct_pop02": float(fb_inflow_02_24_pct),
                "delta_wa_nat_19_25": float(r25["pop_15_64_native_born"] - r19["pop_15_64_native_born"]) if r25 is not None else np.nan,
                "delta_wa_for_19_25": float(r25["pop_15_64_foreign_born"] - r19["pop_15_64_foreign_born"]) if r25 is not None else np.nan,
                "old_age_dep_2019": float(r19["old_age_dep_per_100"]),
                "old_age_dep_2025": float(r25["old_age_dep_per_100"]) if r25 is not None else np.nan,
                "tourist_nights_1k_2024": float(r24["tourist_nights_per_1k_hab"]),
                "hours_emp_2019_ths": float(r19["HOURS_EMP_THS"]),
                "real_gva_hr_2024_clv20": float(r24["real_gva_per_hr_clv20"]),
                "real_gva_exl_hr_2024_clv20": float(r24["real_gva_exl_per_hr_clv20"]),
                "real_gdp_pc_2024_clv20": float(r24["real_gdp_pc_clv20_eur"]),
                "ann_gva_hr_02_07": _ann_log_growth(r02["real_gva_per_hr_clv20"], r07["real_gva_per_hr_clv20"], 5) if r02 is not None and r07 is not None else np.nan,
                "ann_gva_exl_hr_02_07": _ann_log_growth(r02["real_gva_exl_per_hr_clv20"], r07["real_gva_exl_per_hr_clv20"], 5) if r02 is not None and r07 is not None else np.nan,
                "ann_gva_hr_07_13": _ann_log_growth(r07["real_gva_per_hr_clv20"], r13["real_gva_per_hr_clv20"], 6) if r07 is not None and r13 is not None else np.nan,
                "ann_gva_hr_13_19": _ann_log_growth(r13["real_gva_per_hr_clv20"], r19["real_gva_per_hr_clv20"], 6) if r13 is not None else np.nan,
                "ann_gva_hr_19_24": _ann_log_growth(r19["real_gva_per_hr_clv20"], r24["real_gva_per_hr_clv20"], 5),
                "ann_gva_exl_hr_19_24": _ann_log_growth(r19["real_gva_exl_per_hr_clv20"], r24["real_gva_exl_per_hr_clv20"], 5),
                "ann_gdp_pc_02_07": _ann_log_growth(r02["real_gdp_pc_clv20_eur"], r07["real_gdp_pc_clv20_eur"], 5) if r02 is not None and r07 is not None else np.nan,
                "ann_gdp_pc_19_24": _ann_log_growth(r19["real_gdp_pc_clv20_eur"], r24["real_gdp_pc_clv20_eur"], 5),
                "ann_gdp_pc_ann_avg_19_24": _ann_log_growth(r19["real_gdp_pc_ann_avg_clv20_eur"], r24["real_gdp_pc_ann_avg_clv20_eur"], 5),
                "ann_gdp_pc_next_jan1_19_24": _ann_log_growth(r19["real_gdp_pc_next_jan1_clv20_eur"], r24["real_gdp_pc_next_jan1_clv20_eur"], 5),
                "cre_prod_2025_pct": float(r25["cre_prod_growth_pct"]) if r25 is not None else np.nan,
                "cre_gdppc_2025_pct": float(r25["cre_gdppc_growth_pct"]) if r25 is not None else np.nan,
            }
        )
    typ = pd.DataFrame(rows)
    out_typ = PROCESSED_DIR / "summary_regional_typology_2002_2025.csv"
    typ.to_csv(out_typ, index=False)
    print(f"[Analysis] Exported {out_typ.name} ({len(typ)} rows)")

    # Formal aggregation / Simpson's Paradox audit, equal-slopes F-test, HC3 SEs, and pop-denom sensitivity
    df17 = typ[typ["in_17_panel"]].copy()
    tests = [
        ("LEVEL_2024_FB_PCT_VS_GVA_HR", "fb_pct_2024", "real_gva_hr_2024_clv20"),
        ("CHANGE_19_24_INFLOW_VS_GVA_EXL_HR_GR", "fb_inflow_19_24_pct_pop19", "ann_gva_exl_hr_19_24"),
        ("CHANGE_19_24_INFLOW_VS_GVA_TOT_HR_GR", "fb_inflow_19_24_pct_pop19", "ann_gva_hr_19_24"),
        ("CHANGE_19_24_INFLOW_VS_GDP_PC_GR", "fb_inflow_19_24_pct_pop19", "ann_gdp_pc_19_24"),
        ("CHANGE_19_24_INFLOW_VS_GDP_PC_ANN_AVG_GR", "fb_inflow_19_24_pct_pop19", "ann_gdp_pc_ann_avg_19_24"),
        ("CHANGE_19_24_INFLOW_VS_GDP_PC_NEXT_JAN1_GR", "fb_inflow_19_24_pct_pop19", "ann_gdp_pc_next_jan1_19_24"),
        ("CHANGE_02_24_INFLOW_VS_GVA_EXL_HR_GR", "fb_inflow_02_24_pct_pop02", "ann_gva_exl_hr_19_24"),
    ]
    audit_rows: list[dict[str, object]] = []
    for test_id, xcol, ycol in tests:
        sub = df17[[xcol, ycol, "cluster", "hours_emp_2019_ths", "geo_code"]].dropna()
        x = sub[xcol].to_numpy(float)
        y = sub[ycol].to_numpy(float)
        w = sub["hours_emp_2019_ths"].to_numpy(float)
        lr = stats.linregress(x, y)
        audit_rows.append(
            {
                "test_id": test_id,
                "specification": "POOLED_OLS_17CCAA",
                "n": len(sub),
                "slope": float(lr.slope),
                "intercept": float(lr.intercept),
                "r": float(lr.rvalue),
                "f_stat": np.nan,
                "p_value": float(lr.pvalue),
            }
        )
        # Pooled hours-weighted WLS
        w_norm = w / w.sum()
        xm = np.sum(w_norm * x)
        ym = np.sum(w_norm * y)
        b_wls = float(np.sum(w_norm * (x - xm) * (y - ym)) / np.sum(w_norm * (x - xm) ** 2))
        a_wls = float(ym - b_wls * xm)
        audit_rows.append(
            {
                "test_id": test_id,
                "specification": "POOLED_HOURS_WLS_17CCAA",
                "n": len(sub),
                "slope": b_wls,
                "intercept": a_wls,
                "r": np.nan,
                "f_stat": np.nan,
                "p_value": np.nan,
            }
        )
        # Cluster-demeaned FE slope (baseline clusters) + homoskedastic & HC3 SEs
        cl_dum = pd.get_dummies(sub["cluster"], drop_first=False, dtype=float).to_numpy()
        X_r = np.column_stack([x, cl_dum])
        xtx_inv_r = np.linalg.pinv(X_r.T @ X_r)
        beta_r = xtx_inv_r @ (X_r.T @ y)
        resid_r = y - X_r @ beta_r
        fe_b = float(beta_r[0])
        rss_r = float(np.sum(resid_r**2))
        df_r = len(sub) - X_r.shape[1]
        se_fe = float(np.sqrt((rss_r / df_r) * xtx_inv_r[0, 0]))
        p_fe = float(2.0 * (1.0 - stats.t.cdf(abs(fe_b / se_fe), df=df_r)))
        audit_rows.append(
            {
                "test_id": test_id,
                "specification": "CLUSTER_FE_BASELINE",
                "n": len(sub),
                "slope": fe_b,
                "intercept": np.nan,
                "r": np.nan,
                "f_stat": np.nan,
                "p_value": p_fe,
            }
        )
        # MacKinnon-White HC3 SE on full cluster-FE model
        h_diag = np.diag(X_r @ xtx_inv_r @ X_r.T)
        omega_hc3 = (resid_r / np.maximum(1.0 - h_diag, 1e-6)) ** 2
        cov_hc3 = xtx_inv_r @ (X_r.T * omega_hc3 @ X_r) @ xtx_inv_r
        se_hc3 = float(np.sqrt(max(cov_hc3[0, 0], 0.0)))
        p_hc3 = float(2.0 * (1.0 - stats.t.cdf(abs(fe_b / se_hc3), df=df_r))) if se_hc3 > 0 else np.nan
        audit_rows.append(
            {
                "test_id": test_id,
                "specification": "CLUSTER_FE_BASELINE_HC3",
                "n": len(sub),
                "slope": fe_b,
                "intercept": np.nan,
                "r": np.nan,
                "f_stat": np.nan,
                "p_value": p_hc3,
            }
        )
        # Unrestricted model with cluster-specific slopes -> exact F-test for equal slopes
        X_u = np.column_stack([cl_dum, cl_dum * x[:, None]])
        beta_u = np.linalg.pinv(X_u.T @ X_u) @ (X_u.T @ y)
        rss_u = float(np.sum((y - X_u @ beta_u) ** 2))
        df1 = cl_dum.shape[1] - 1
        df2 = len(sub) - X_u.shape[1]
        f_eq = float(((rss_r - rss_u) / df1) / (rss_u / df2)) if (rss_u > 0 and df2 > 0) else np.nan
        p_eq = float(stats.f.sf(f_eq, df1, df2)) if np.isfinite(f_eq) else np.nan
        audit_rows.append(
            {
                "test_id": test_id,
                "specification": "EQUAL_SLOPES_F_TEST",
                "n": len(sub),
                "slope": np.nan,
                "intercept": np.nan,
                "r": np.nan,
                "f_stat": f_eq,
                "p_value": p_eq,
            }
        )
        # Within-cluster OLS
        for cl in sorted(sub["cluster"].unique()):
            csub = sub[sub["cluster"] == cl]
            clr = stats.linregress(csub[xcol].to_numpy(float), csub[ycol].to_numpy(float))
            audit_rows.append(
                {
                    "test_id": test_id,
                    "specification": f"WITHIN_{cl}",
                    "n": len(csub),
                    "slope": float(clr.slope),
                    "intercept": float(clr.intercept),
                    "r": float(clr.rvalue),
                    "f_stat": np.nan,
                    "p_value": float(clr.pvalue),
                }
            )
        # Sensitivity moving border regions: ES61 (Andalusia -> INTERIOR), ES42 (CLM -> COASTS/METRO)
        alt_cl = sub["cluster"].copy()
        alt_cl.loc[sub["geo_code"] == "ES61"] = "AGING_INTERIOR_NORTHWEST"
        alt_cl.loc[sub["geo_code"] == "ES42"] = "METRO_INDUSTRIAL_HUBS"
        xd2 = x - sub.groupby(alt_cl)[xcol].transform("mean").to_numpy(float)
        yd2 = y - sub.groupby(alt_cl)[ycol].transform("mean").to_numpy(float)
        fe_b2 = float(np.dot(xd2, yd2) / np.dot(xd2, xd2))
        resid2 = yd2 - fe_b2 * xd2
        se_fe2 = float(np.sqrt(np.sum(resid2**2) / (len(sub) - 4) / np.dot(xd2, xd2)))
        p_fe2 = float(2.0 * (1.0 - stats.t.cdf(abs(fe_b2 / se_fe2), df=len(sub) - 4)))
        audit_rows.append(
            {
                "test_id": test_id,
                "specification": "CLUSTER_FE_ALT_BORDER_ES61_ES42",
                "n": len(sub),
                "slope": fe_b2,
                "intercept": np.nan,
                "r": np.nan,
                "f_stat": np.nan,
                "p_value": p_fe2,
            }
        )

    audit = pd.DataFrame(audit_rows)
    out_aud = PROCESSED_DIR / "summary_regional_simpson_audit.csv"
    audit.to_csv(out_aud, index=False)
    print(f"[Analysis] Exported {out_aud.name} ({len(audit)} rows)")
    return typ, audit


def analyze_regional_shift_share() -> pd.DataFrame:
    """Exact annual previous-year-price (PYP) chained sectoral shift-share per region & window."""
    acc = pd.read_parquet(PROCESSED_DIR / "eurostat_regional_accounts.parquet")
    sec_gva = acc[acc["dataset"] == "nama_10r_3gva"][["geo_code", "year", "nace_r2", "metric_id", "value"]].pivot_table(
        index=["geo_code", "year", "nace_r2"], columns="metric_id", values="value", aggfunc="first"
    ).reset_index()
    sec_hrs = acc[acc["metric_id"] == "HOURS_EMP_THS"][["geo_code", "year", "nace_r2", "value"]].rename(
        columns={"value": "hours_ths"}
    )
    m = sec_gva.merge(sec_hrs, on=["geo_code", "year", "nace_r2"], how="inner")

    windows = [
        ("2000-2007", 2000, 2007),
        ("2007-2013", 2007, 2013),
        ("2013-2019", 2013, 2019),
        ("2016-2024", 2016, 2024),
        ("2019-2024", 2019, 2024),
        ("2019-2020_LOCKDOWN", 2019, 2020),
        ("2020-2024_EX_LOCKDOWN", 2020, 2024),
        ("2022-2024_POST_REOPEN", 2022, 2024),
    ]
    geos = ["ES", *SPAIN_17_CCAA_CODES]
    out_rows: list[dict[str, object]] = []
    ann_rows: list[dict[str, object]] = []

    for scope_name, sectors in [("ALL_A10", A10_SECTORS), ("EX_REAL_ESTATE_L", EX_L_SECTORS)]:
        sub_s = m[m["nace_r2"].isin(sectors)].copy()
        gi_idx = list(sectors).index("G-I")
        for g in geos:
            gd = sub_s[sub_s["geo_code"] == g].copy()
            # Precompute annual step decomposition t-1 -> t
            steps: dict[int, tuple[float, float, float]] = {}
            years_avail = sorted(gd["year"].unique())
            for y in years_avail:
                if (y - 1) not in years_avail:
                    continue
                prev = gd[gd["year"] == y - 1].set_index("nace_r2")
                curr = gd[gd["year"] == y].set_index("nace_r2")
                if not (set(sectors).issubset(prev.index) and set(sectors).issubset(curr.index)):
                    continue
                prev = prev.loc[list(sectors)]
                curr = curr.loc[list(sectors)]
                if curr["B1G_PYP_MEUR"].isna().any() or prev["B1G_CP_MEUR"].isna().any():
                    continue
                h0 = prev["hours_ths"].to_numpy(float)
                h1 = curr["hours_ths"].to_numpy(float)
                cp0 = prev["B1G_CP_MEUR"].to_numpy(float)
                pyp1 = curr["B1G_PYP_MEUR"].to_numpy(float)

                s0 = h0 / h0.sum()
                s1 = h1 / h1.sum()
                p0 = cp0 / h0
                p1_tilde = pyp1 / h1
                P0 = float(np.sum(s0 * p0))
                P1_tilde = float(np.sum(s1 * p1_tilde))
                g_tot = (P1_tilde - P0) / P0
                within = float(np.sum(s0 * (p1_tilde - p0)) / P0)
                realloc = float(np.sum((s1 - s0) * p1_tilde) / P0)
                steps[y] = (g_tot * 100.0, within * 100.0, realloc * 100.0)
                gi_hrs_yoy = float((h1[gi_idx] / h0[gi_idx] - 1.0) * 100.0)
                gi_share_dpp = float((s1[gi_idx] - s0[gi_idx]) * 100.0)
                ann_rows.append(
                    {
                        "scope": scope_name,
                        "geo_code": g,
                        "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                        "cluster": REGIONAL_CLUSTER_MAP.get(g, "NATIONAL"),
                        "year_from": y - 1,
                        "year_to": y,
                        "total_pct": g_tot * 100.0,
                        "within_pp": within * 100.0,
                        "realloc_pp": realloc * 100.0,
                        "identity_resid_pp": (g_tot - (within + realloc)) * 100.0,
                        "gi_hours_yoy_pct": gi_hrs_yoy,
                        "gi_hours_share_delta_pp": gi_share_dpp,
                    }
                )

            for w_label, y0, y1 in windows:
                step_yrs = [yr for yr in range(y0 + 1, y1 + 1) if yr in steps]
                if len(step_yrs) != (y1 - y0):
                    continue
                gt_arr = np.array([steps[yr][0] for yr in step_yrs])
                wi_arr = np.array([steps[yr][1] for yr in step_yrs])
                re_arr = np.array([steps[yr][2] for yr in step_yrs])
                out_rows.append(
                    {
                        "scope": scope_name,
                        "geo_code": g,
                        "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                        "cluster": REGIONAL_CLUSTER_MAP.get(g, "NATIONAL"),
                        "window": w_label,
                        "n_steps": len(step_yrs),
                        "mean_ann_total_pct": float(gt_arr.mean()),
                        "mean_ann_within_pp": float(wi_arr.mean()),
                        "mean_ann_realloc_pp": float(re_arr.mean()),
                        "identity_resid_pp": float(gt_arr.mean() - (wi_arr.mean() + re_arr.mean())),
                    }
                )

    ss = pd.DataFrame(out_rows)
    ss_ann = pd.DataFrame(ann_rows)
    out_ss = PROCESSED_DIR / "summary_regional_sectoral_shift_share.csv"
    out_ann = PROCESSED_DIR / "summary_regional_shift_share_annual.csv"
    ss.to_csv(out_ss, index=False)
    ss_ann.to_csv(out_ann, index=False)
    print(
        f"[Analysis] Exported {out_ss.name} ({len(ss)} rows) & {out_ann.name} ({len(ss_ann)} rows) "
        f"| max |resid|={ss['identity_resid_pp'].abs().max():.2e}"
    )
    return ss


def analyze_panel_fe_and_shift_share_iv(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Estimate H11 Pooled OLS, TWFE, TWFE+Controls, and 2002-Enclave Shift-Share 2SLS + diagnostics."""
    orig = pd.read_parquet(PROCESSED_DIR / "ine_regional_origin_groups.parquet")
    part = orig[orig["is_enclave_partition"]].copy()
    part_19 = part[part["geo_code"] != "ES"].copy()
    part_es = part[part["geo_code"] == "ES"].set_index(["origin_code", "year"])["value"]

    # 2002 baseline enclave shares across ALL 19 NUTS-2 (summing exactly to 1.0 per origin)
    p2002 = part_19[part_19["year"] == 2002].copy()
    nat2002 = p2002.groupby("origin_code")["value"].transform("sum")
    p2002["share_2002"] = p2002["value"] / nat2002
    share_tbl = p2002.pivot(index="geo_code", columns="origin_code", values="share_2002").fillna(0.0)
    origin_cols = sorted(share_tbl.columns.tolist())

    # Audit shares sum to 1.0
    max_share_err = float((share_tbl.sum(axis=0) - 1.0).abs().max())
    print(f"[Shift-Share IV] 2002 enclave shares across 19 NUTS-2 x {len(origin_cols)} origins: max |sum-1| = {max_share_err:.2e}")

    # Helper to compute leave-one-region-out predicted inflow Z and observed m (pp/yr of start-of-window total pop)
    pop_piv = panel.pivot(index="geo_code", columns="year", values="pop_total_jan1")
    fb_piv = panel.pivot(index="geo_code", columns="year", values="pop_foreign_born_jan1")
    reg_orig = part_19.pivot_table(index=["geo_code", "origin_code"], columns="year", values="value", aggfunc="first")

    def build_stacked_diffs(
        windows: list[tuple[str, int, int]],
        y_col: str,
        *,
        is_log_pct: bool,
    ) -> pd.DataFrame:
        rows: list[dict[str, object]] = []
        p_idx = panel.set_index(["geo_code", "year"])
        for w_label, t0, t1 in windows:
            yrs = t1 - t0
            for g in SPAIN_17_CCAA_CODES:
                p0 = float(pop_piv.loc[g, t0])
                m_obs = ((float(fb_piv.loc[g, t1]) - float(fb_piv.loc[g, t0])) / p0) * 100.0 / yrs
                # Exact leave-one-region-out Bartik shift-share (Card 2001):
                #   Z_g = sum_o [ s_{g,o,2002} / (1 - s_{g,o,2002}) * (dM_{ES,o} - dM_{g,o}) ] / Pop_{g,t0}
                # Equivalently: sum_o [ M_{g,o,2002} * (dM_{-g,o} / M_{-g,o,2002}) ] / Pop_{g,t0}
                z_num = 0.0
                for o in origin_cols:
                    s_go = float(share_tbl.loc[g, o])
                    if s_go >= 1.0 - 1e-12:
                        continue
                    nat_shift = float(part_es.loc[(o, t1)] - part_es.loc[(o, t0)])
                    reg_shift = float(reg_orig.loc[(g, o), t1] - reg_orig.loc[(g, o), t0])
                    loo_shift = nat_shift - reg_shift
                    z_num += (s_go / (1.0 - s_go)) * loo_shift
                z_pred = (z_num / p0) * 100.0 / yrs

                v0 = float(p_idx.loc[(g, t0), y_col])
                v1 = float(p_idx.loc[(g, t1), y_col])
                if not (np.isfinite(v0) and np.isfinite(v1)):
                    continue
                if is_log_pct:
                    if v0 <= 0 or v1 <= 0:
                        continue
                    dy = (np.log(v1 / v0) / yrs) * 100.0
                else:
                    dy = (v1 - v0) / yrs

                tn0 = float(p_idx.loc[(g, t0), "tourist_nights_per_1k_hab"])
                tn1 = float(p_idx.loc[(g, t1), "tourist_nights_per_1k_hab"])
                dtour = (
                    (np.log(tn1 / tn0) / yrs) * 100.0
                    if (np.isfinite(tn0) and np.isfinite(tn1) and tn0 > 0 and tn1 > 0)
                    else np.nan
                )
                dep0 = float(p_idx.loc[(g, t0), "old_age_dep_per_100"])

                rows.append(
                    {
                        "geo_code": g,
                        "window": w_label,
                        "y_ann": float(dy),
                        "m_obs_pp_yr": float(m_obs),
                        "z_bartik_pp_yr": float(z_pred),
                        "dtour_log_pp_yr": float(dtour),
                        "dep_start": dep0,
                    }
                )
        return pd.DataFrame(rows)

    main8_ids = [
        "PROD_EX_L_CLV20_HR",
        "PROD_TOTAL_CLV20_HR",
        "EMP_RATE_15_64_LFS",
        "EMP_RATE_ES_CIT_EPA",
        "REAL_WAGE_P50_EAES",
        "REAL_WAGE_P10_EAES",
        "RENT_IPC_041",
        "RENT_IPVA_TOTAL",
    ]
    w4 = [("2002-2007", 2002, 2007), ("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]
    outcome_specs = [
        ("PROD_EX_L_CLV20_HR", "real_gva_exl_per_hr_clv20", True, w4),
        ("PROD_TOTAL_CLV20_HR", "real_gva_per_hr_clv20", True, w4),
        ("EMP_RATE_15_64_LFS", "lfs_emp_rate_15_64", False, w4),
        ("EMP_RATE_ES_CIT_EPA", "epa_emp_rate_es_cit", False, w4),
        ("REAL_WAGE_P50_EAES", "real_eaes_p50_cpi24", True, [("2008-2013", 2008, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]),
        ("REAL_WAGE_P10_EAES", "real_eaes_p10_cpi24", True, [("2008-2013", 2008, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]),
        ("RENT_IPC_041", "cpi_rent_041_idx", True, w4),
        ("RENT_IPVA_TOTAL", "ipva_total_idx", True, [("2011-2015", 2011, 2015), ("2015-2019", 2015, 2019), ("2019-2024", 2019, 2024)]),
        # Harmonized Eurostat LFS 15-64 & 25-54 citizenship rates + EPA 16+ TOTAL
        ("EMP_RATE_15_64_NAT_LFS", "lfs_emp_15_64_nat", False, w4),
        ("EMP_RATE_25_54_TOTAL_LFS", "lfs_emp_25_54_total", False, w4),
        ("EMP_RATE_25_54_NAT_LFS", "lfs_emp_25_54_nat", False, w4),
        ("ACT_RATE_15_64_TOTAL_LFS", "lfs_act_15_64_total", False, w4),
        ("ACT_RATE_15_64_NAT_LFS", "lfs_act_15_64_nat", False, w4),
        ("EMP_RATE_16PLUS_TOTAL_EPA", "epa_emp_rate_total", False, w4),
    ]

    model_rows: list[dict[str, object]] = []
    jk_rows: list[dict[str, object]] = []

    def _iv_row(out_id: str, sample_tag: str, spec_name: str, res: dict[str, float | bool | str], n_obs: int) -> dict[str, object]:
        return {
            "outcome_id": out_id,
            "sample": sample_tag,
            "spec": spec_name,
            "n_obs": n_obs,
            "n_clusters": int(res["df_clusters"]) + 1,
            "df_t": int(res["df_clusters"]),
            "beta": float(res["beta"]),
            "se_cr1": float(res["se_cr1"]),
            "p_t_cr1": float(res["p_t_cr1"]),
            "ci95_low": float(res["ci95_low"]),
            "ci95_high": float(res["ci95_high"]),
            "first_stage_pi": float(res["first_stage_pi"]),
            "first_stage_p": float(res["first_stage_p"]),
            "first_stage_eff_f": float(res["first_stage_eff_f"]),
            "ar_p_zero": float(res["ar_p_zero"]),
            "ar_ci_low": float(res["ar_ci_low"]),
            "ar_ci_high": float(res["ar_ci_high"]),
            "ar_is_bounded": bool(res["ar_is_bounded"]),
            "ar_ci_str": str(res["ar_ci_str"]),
        }

    def run_panel_specs(df_s: pd.DataFrame, out_id: str, sample_tag: str, record_jk: bool = False) -> None:
        df_s = df_s.dropna(subset=["y_ann", "m_obs_pp_yr", "z_bartik_pp_yr", "dtour_log_pp_yr", "dep_start"]).copy()
        present_geos = sorted(df_s["geo_code"].unique().tolist())
        y = df_s["y_ann"].to_numpy(float)
        m = df_s["m_obs_pp_yr"].to_numpy(float)
        z = df_s["z_bartik_pp_yr"].to_numpy(float)
        cl = df_s["geo_code"].to_numpy()
        p_dum = pd.get_dummies(df_s["window"], drop_first=True, dtype=float).to_numpy()
        g_dum = pd.get_dummies(df_s["geo_code"], drop_first=True, dtype=float).to_numpy()
        ctrl = df_s[["dtour_log_pp_yr", "dep_start"]].to_numpy(float)
        const = np.ones((len(y), 1), dtype=float)

        specs = [
            ("SPEC1_POOLED_OLS", np.column_stack([m, const, p_dum])),
            ("SPEC2_TWFE", np.column_stack([m, const, p_dum, g_dum])),
            ("SPEC3_TWFE_CONTROLS", np.column_stack([m, ctrl, const, p_dum, g_dum])),
        ]
        for sname, Xmat in specs:
            b, se, pv, df_c = _cluster_ols_cr1(y, Xmat, cl)
            tcrit = float(stats.t.ppf(0.975, df=df_c))
            model_rows.append(
                {
                    "outcome_id": out_id,
                    "sample": sample_tag,
                    "spec": sname,
                    "n_obs": len(y),
                    "n_clusters": df_c + 1,
                    "df_t": df_c,
                    "beta": float(b[0]),
                    "se_cr1": float(se[0]),
                    "p_t_cr1": float(pv[0]),
                    "ci95_low": float(b[0] - tcrit * se[0]),
                    "ci95_high": float(b[0] + tcrit * se[0]),
                    "first_stage_pi": np.nan,
                    "first_stage_p": np.nan,
                    "first_stage_eff_f": np.nan,
                    "ar_p_zero": np.nan,
                    "ar_ci_low": np.nan,
                    "ar_ci_high": np.nan,
                    "ar_is_bounded": np.nan,
                    "ar_ci_str": "",
                }
            )
            if record_jk:
                for drop_g in present_geos:
                    keep = df_s["geo_code"] != drop_g
                    sub_df = df_s[keep].copy()
                    yk = sub_df["y_ann"].to_numpy(float)
                    mk = sub_df["m_obs_pp_yr"].to_numpy(float)
                    clk = sub_df["geo_code"].to_numpy()
                    pk = pd.get_dummies(sub_df["window"], drop_first=True, dtype=float).to_numpy()
                    gk = pd.get_dummies(sub_df["geo_code"], drop_first=True, dtype=float).to_numpy()
                    ck = sub_df[["dtour_log_pp_yr", "dep_start"]].to_numpy(float)
                    ok = np.ones((len(yk), 1), dtype=float)
                    Xk = np.column_stack([mk, ok, pk]) if sname == "SPEC1_POOLED_OLS" else (
                        np.column_stack([mk, ok, pk, gk]) if sname == "SPEC2_TWFE" else np.column_stack([mk, ck, ok, pk, gk])
                    )
                    bk, _, _, _ = _cluster_ols_cr1(yk, Xk, clk)
                    jk_rows.append({"outcome_id": out_id, "spec": sname, "dropped_geo": drop_g, "beta_loo": float(bk[0])})

        # SPEC4 / SPEC4B: Period-FE Shift-Share 2SLS (no regional FE)
        W_iv = np.column_stack([const, p_dum])
        iv_res = _cluster_2sls_cr1(y, m, W_iv, z, cl)
        model_rows.append(_iv_row(out_id, sample_tag, "SPEC4_SHIFT_SHARE_2SLS", iv_res, len(y)))

        W_ivc = np.column_stack([ctrl, const, p_dum])
        ivc_res = _cluster_2sls_cr1(y, m, W_ivc, z, cl)
        model_rows.append(_iv_row(out_id, sample_tag, "SPEC4B_SS_2SLS_CONTROLS", ivc_res, len(y)))

        # SPEC5 / SPEC5B: Matched TWFE-IV (Regional FE + Period FE, directly comparable to SPEC2/SPEC3!)
        W_twfe = np.column_stack([const, p_dum, g_dum])
        twiv_res = _cluster_2sls_cr1(y, m, W_twfe, z, cl)
        model_rows.append(_iv_row(out_id, sample_tag, "SPEC5_TWFE_2SLS", twiv_res, len(y)))

        W_twfec = np.column_stack([ctrl, const, p_dum, g_dum])
        twivc_res = _cluster_2sls_cr1(y, m, W_twfec, z, cl)
        model_rows.append(_iv_row(out_id, sample_tag, "SPEC5B_TWFE_2SLS_CONTROLS", twivc_res, len(y)))

        if record_jk:
            for drop_g in present_geos:
                keep = df_s["geo_code"] != drop_g
                sub_df = df_s[keep].copy()
                yk = sub_df["y_ann"].to_numpy(float)
                mk = sub_df["m_obs_pp_yr"].to_numpy(float)
                zk = sub_df["z_bartik_pp_yr"].to_numpy(float)
                clk = sub_df["geo_code"].to_numpy()
                pk = pd.get_dummies(sub_df["window"], drop_first=True, dtype=float).to_numpy()
                gk = pd.get_dummies(sub_df["geo_code"], drop_first=True, dtype=float).to_numpy()
                ok = np.ones((len(yk), 1), dtype=float)
                ivk = _cluster_2sls_cr1(yk, mk, np.column_stack([ok, pk]), zk, clk)
                jk_rows.append({"outcome_id": out_id, "spec": "SPEC4_SHIFT_SHARE_2SLS", "dropped_geo": drop_g, "beta_loo": float(ivk["beta"])})
                twivk = _cluster_2sls_cr1(yk, mk, np.column_stack([ok, pk, gk]), zk, clk)
                jk_rows.append({"outcome_id": out_id, "spec": "SPEC5_TWFE_2SLS", "dropped_geo": drop_g, "beta_loo": float(twivk["beta"])})

    # Stacked macro-regime differences
    for out_id, y_col, is_log, wins in outcome_specs:
        df_s = build_stacked_diffs(wins, y_col, is_log_pct=is_log)
        run_panel_specs(df_s, out_id, "STACKED_REGIMES", record_jk=(out_id in main8_ids))

    # Annual-difference sensitivity excluding 2020-2021 COVID years
    ann_wins = [(f"{y}-{y+1}", y, y + 1) for y in range(2002, 2024) if y not in (2019, 2020, 2021)]
    for out_id, y_col, is_log in [
        ("PROD_EX_L_CLV20_HR", "real_gva_exl_per_hr_clv20", True),
        ("PROD_TOTAL_CLV20_HR", "real_gva_per_hr_clv20", True),
        ("EMP_RATE_15_64_LFS", "lfs_emp_rate_15_64", False),
        ("EMP_RATE_15_64_NAT_LFS", "lfs_emp_15_64_nat", False),
        ("RENT_IPC_041", "cpi_rent_041_idx", True),
    ]:
        df_a = build_stacked_diffs(ann_wins, y_col, is_log_pct=is_log)
        run_panel_specs(df_a, out_id, "ANNUAL_DIFF_EX_COVID", record_jk=False)

    models_df = pd.DataFrame(model_rows)
    # Apply Holm-Bonferroni multiple-testing correction across the 8 pre-specified primary stacked outcomes
    models_df["p_holm_main8"] = np.nan
    for sp_tag in ("SPEC4_SHIFT_SHARE_2SLS", "SPEC5_TWFE_2SLS"):
        mask = (models_df["sample"] == "STACKED_REGIMES") & (models_df["spec"] == sp_tag) & (models_df["outcome_id"].isin(main8_ids))
        sub_idx = models_df.index[mask].tolist()
        p_raw = models_df.loc[sub_idx, "p_t_cr1"].to_numpy(float).tolist()
        models_df.loc[sub_idx, "p_holm_main8"] = _holm_bonferroni(p_raw)

    jk_df = pd.DataFrame(jk_rows)

    # Regime identifying covariance weights omega_t & Leave-One-Regime-Out (LORO) IV stability
    loro_rows: list[dict[str, object]] = []
    df_w = build_stacked_diffs(w4, "real_gva_per_hr_clv20", is_log_pct=True).dropna(
        subset=["y_ann", "m_obs_pp_yr", "z_bartik_pp_yr", "dtour_log_pp_yr", "dep_start"]
    )
    m_w = df_w["m_obs_pp_yr"].to_numpy(float)
    z_w = df_w["z_bartik_pp_yr"].to_numpy(float)
    c_w = np.ones((len(df_w), 1), dtype=float)
    pd_w = pd.get_dummies(df_w["window"], drop_first=True, dtype=float).to_numpy()
    gd_w = pd.get_dummies(df_w["geo_code"], drop_first=True, dtype=float).to_numpy()
    for fe_tag, W_mat in [("PERIOD_FE_IV", np.column_stack([c_w, pd_w])), ("TWFE_IV", np.column_stack([c_w, pd_w, gd_w]))]:
        P_w = W_mat @ np.linalg.pinv(W_mat.T @ W_mat) @ W_mat.T
        mt = m_w - P_w @ m_w
        zt = z_w - P_w @ z_w
        denom_cov = float(np.dot(zt, mt))
        for wl, _, _ in w4:
            idx = (df_w["window"] == wl).to_numpy()
            num_t = float(np.dot(zt[idx], mt[idx]))
            loro_rows.append(
                {
                    "record_type": "COVARIANCE_WEIGHT",
                    "fe_spec": fe_tag,
                    "outcome_id": "STACKED_4_REGIMES",
                    "regime_subset": wl,
                    "n_obs": int(idx.sum()),
                    "n_clusters": int(df_w.loc[idx, "geo_code"].nunique()),
                    "omega_weight_pct": (num_t / denom_cov) * 100.0 if denom_cov != 0 else np.nan,
                    "beta": np.nan,
                    "se_cr1": np.nan,
                    "p_t_cr1": np.nan,
                    "ci95_low": np.nan,
                    "ci95_high": np.nan,
                    "first_stage_eff_f": np.nan,
                    "ar_ci_str": "",
                }
            )

    loro_outcomes = [
        ("PROD_TOTAL_CLV20_HR", "real_gva_per_hr_clv20", True),
        ("PROD_EX_L_CLV20_HR", "real_gva_exl_per_hr_clv20", True),
        ("EMP_RATE_15_64_LFS", "lfs_emp_rate_15_64", False),
        ("EMP_RATE_15_64_NAT_LFS", "lfs_emp_15_64_nat", False),
        ("EMP_RATE_25_54_NAT_LFS", "lfs_emp_25_54_nat", False),
        ("RENT_IPC_041", "cpi_rent_041_idx", True),
    ]
    subsets = [
        ("FULL_STACKED", w4),
        ("EX_2002_2007", [w for w in w4 if w[0] != "2002-2007"]),
        ("EX_2007_2013", [w for w in w4 if w[0] != "2007-2013"]),
        ("EX_2013_2019", [w for w in w4 if w[0] != "2013-2019"]),
        ("EX_2019_2024", [w for w in w4 if w[0] != "2019-2024"]),
        ("ONLY_2019_2024", [("2019-2024", 2019, 2024)]),
        ("ANNUAL_EX_COVID", ann_wins),
        ("ANNUAL_EX_COVID_EX_WAVE1", [(f"{y}-{y+1}", y, y + 1) for y in range(2007, 2024) if y not in (2019, 2020, 2021)]),
    ]
    for out_id, y_col, is_log in loro_outcomes:
        for sub_tag, sub_wins in subsets:
            ds = build_stacked_diffs(sub_wins, y_col, is_log_pct=is_log).dropna(
                subset=["y_ann", "m_obs_pp_yr", "z_bartik_pp_yr", "dtour_log_pp_yr", "dep_start"]
            )
            if ds.empty:
                continue
            ys = ds["y_ann"].to_numpy(float)
            ms = ds["m_obs_pp_yr"].to_numpy(float)
            zs = ds["z_bartik_pp_yr"].to_numpy(float)
            cls = ds["geo_code"].to_numpy()
            cs = np.ones((len(ys), 1), dtype=float)
            if ds["window"].nunique() > 1:
                ps = pd.get_dummies(ds["window"], drop_first=True, dtype=float).to_numpy()
                Ws = np.column_stack([cs, ps])
            else:
                Ws = cs
            res_l = _cluster_2sls_cr1(ys, ms, Ws, zs, cls)
            loro_rows.append(
                {
                    "record_type": "LORO_2SLS",
                    "fe_spec": "PERIOD_FE_IV",
                    "outcome_id": out_id,
                    "regime_subset": sub_tag,
                    "n_obs": len(ys),
                    "n_clusters": int(res_l["df_clusters"]) + 1,
                    "omega_weight_pct": np.nan,
                    "beta": float(res_l["beta"]),
                    "se_cr1": float(res_l["se_cr1"]),
                    "p_t_cr1": float(res_l["p_t_cr1"]),
                    "ci95_low": float(res_l["ci95_low"]),
                    "ci95_high": float(res_l["ci95_high"]),
                    "first_stage_eff_f": float(res_l["first_stage_eff_f"]),
                    "ar_ci_str": str(res_l["ar_ci_str"]),
                }
            )
    loro_df = pd.DataFrame(loro_rows)

    # Kitagawa within-vs-composition decomposition for harmonized 15-64 employment rate (2019-2024 & 2007-2024)
    kit_rows: list[dict[str, object]] = []
    for w_lbl, y0, y1 in [("2019-2024", 2019, 2024), ("2007-2024", 2007, 2024)]:
        for g in ["ES", *SPAIN_17_CCAA_CODES]:
            sub_g = panel[panel["geo_code"] == g].set_index("year")
            if y0 not in sub_g.index or y1 not in sub_g.index:
                continue
            r0, r1 = sub_g.loc[y0], sub_g.loc[y1]
            e_t0, e_t1 = float(r0["lfs_emp_15_64_total"]), float(r1["lfs_emp_15_64_total"])
            e_n0, e_n1 = float(r0["lfs_emp_15_64_nat"]), float(r1["lfs_emp_15_64_nat"])
            e_f0, e_f1 = float(r0["lfs_emp_15_64_for"]), float(r1["lfs_emp_15_64_for"])
            s_f0 = float(r0["foreign_citizen_pct"]) / 100.0
            s_f1 = float(r1["foreign_citizen_pct"]) / 100.0
            if not all(np.isfinite(v) for v in (e_t0, e_t1, e_n0, e_n1, e_f0, e_f1, s_f0, s_f1)):
                continue
            s_n0, s_n1 = 1.0 - s_f0, 1.0 - s_f1
            s_n_bar, s_f_bar = 0.5 * (s_n0 + s_n1), 0.5 * (s_f0 + s_f1)
            e_n_bar, e_f_bar = 0.5 * (e_n0 + e_n1), 0.5 * (e_f0 + e_f1)
            within_nat = s_n_bar * (e_n1 - e_n0)
            within_for = s_f_bar * (e_f1 - e_f0)
            comp_eff = e_n_bar * (s_n1 - s_n0) + e_f_bar * (s_f1 - s_f0)
            de_obs = e_t1 - e_t0
            kit_rows.append(
                {
                    "geo_code": g,
                    "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
                    "window": w_lbl,
                    "emp_15_64_total_y0": e_t0,
                    "emp_15_64_total_y1": e_t1,
                    "delta_e_total_obs_pp": de_obs,
                    "within_nat_pp": within_nat,
                    "within_for_pp": within_for,
                    "composition_pp": comp_eff,
                    "age_share_residual_pp": de_obs - (within_nat + within_for + comp_eff),
                    "delta_e_25_54_nat_pp": float(r1["lfs_emp_25_54_nat"] - r0["lfs_emp_25_54_nat"]),
                    "delta_act_15_64_nat_pp": float(r1["lfs_act_15_64_nat"] - r0["lfs_act_15_64_nat"]),
                    "fcit_share_y0_pct": s_f0 * 100.0,
                    "fcit_share_y1_pct": s_f1 * 100.0,
                }
            )
    kit_df = pd.DataFrame(kit_rows)

    # Diagnostics: 2002 enclave shares + Wave 1 vs Wave 2 predicted instrument & Jaeger-Ruist-Stuhler (2018) serial corr
    df_jrs = build_stacked_diffs([("2002-2007", 2002, 2007), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)], "real_gva_exl_per_hr_clv20", is_log_pct=True)
    zp = df_jrs.pivot(index="geo_code", columns="window", values="z_bartik_pp_yr")
    mp = df_jrs.pivot(index="geo_code", columns="window", values="m_obs_pp_yr")
    r_jrs_w1_w2, p_jrs_w1_w2 = stats.pearsonr(zp["2002-2007"], zp["2019-2024"])
    r_jrs_rec_w2, p_jrs_rec_w2 = stats.pearsonr(zp["2013-2019"], zp["2019-2024"])

    diag_rows: list[dict[str, object]] = []
    for g in SPAIN_17_CCAA_CODES:
        row: dict[str, object] = {
            "geo_code": g,
            "region_name_en": SPAIN_NUTS2_NAMES[g]["en"],
            "m_obs_2002_2007": float(mp.loc[g, "2002-2007"]),
            "z_pred_2002_2007": float(zp.loc[g, "2002-2007"]),
            "m_obs_2013_2019": float(mp.loc[g, "2013-2019"]),
            "z_pred_2013_2019": float(zp.loc[g, "2013-2019"]),
            "m_obs_2019_2024": float(mp.loc[g, "2019-2024"]),
            "z_pred_2019_2024": float(zp.loc[g, "2019-2024"]),
            "jrs_corr_z_w1_w2": float(r_jrs_w1_w2),
            "jrs_p_z_w1_w2": float(p_jrs_w1_w2),
            "jrs_corr_z_rec_w2": float(r_jrs_rec_w2),
            "jrs_p_z_rec_w2": float(p_jrs_rec_w2),
        }
        for o in origin_cols:
            row[f"share2002_{o}"] = float(share_tbl.loc[g, o])
        diag_rows.append(row)
    diag_df = pd.DataFrame(diag_rows)

    models_df.to_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv", index=False)
    jk_df.to_csv(PROCESSED_DIR / "summary_panel_jackknife_leave_one_out.csv", index=False)
    diag_df.to_csv(PROCESSED_DIR / "summary_shift_share_iv_diagnostics.csv", index=False)
    loro_df.to_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv", index=False)
    kit_df.to_csv(PROCESSED_DIR / "summary_regional_emp_kitagawa_decomp.csv", index=False)
    print(
        f"[Analysis] Exported FE/IV models ({len(models_df)} rows), jackknife ({len(jk_df)}), "
        f"diagnostics ({len(diag_df)}), LORO/weights ({len(loro_df)}), Kitagawa ({len(kit_df)}) "
        f"| JRS-2018 corr(Z_02-07, Z_19-24) = {r_jrs_w1_w2:.3f} (p={p_jrs_w1_w2:.4f})"
    )
    return models_df, jk_df, diag_df


def main() -> None:
    panel = build_regional_panel()
    analyze_typology_and_simpson(panel)
    analyze_regional_shift_share()
    analyze_panel_fe_and_shift_share_iv(panel)


if __name__ == "__main__":
    main()
