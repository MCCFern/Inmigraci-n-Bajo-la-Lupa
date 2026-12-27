"""P1 Extension: 50-Province (NUTS-3) H11 Shift-Share IV Sensitivity Panel.

Tests directly whether tripling spatial granularity from 17 CCAA (NUTS-2) to 50 provinces (NUTS-3)
alters our H11 employment, labor productivity, and IPVA rental shift-share IV estimates—bridging
to BdE *Informe Anual 2025* (Gráfico 1.28.b, 50 provinces) and Sanchis-Guarner (2017/2023).

Exports to `data/processed/`:
- `summary_p1_province_panel_annual.csv` (50 provinces, 2002-2025)
- `summary_p1_province_iv_models.csv` (OLS, TWFE, Period-FE 2SLS, TWFE-IV, AR 95% CIs)
- `summary_p1_province_iv_diagnostics.csv` (omega_t covariance weights + JRS-2018 cross-wave r)

Run via: `uv run python -m src.analysis.p1_province_panel_iv`
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.analysis.regional_panel_simpson import _cluster_2sls_cr1, _cluster_ols_cr1
from src.config import PROCESSED_DIR, SPAIN_50_PROVINCE_CODES, SPAIN_PROVINCE_NAMES


def build_province_panel() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Assemble 50-province annual panel (2002-2025) and 2002 enclave share matrix (52 units)."""
    orig = pd.read_parquet(PROCESSED_DIR / "ine_provincial_origin_groups.parquet")

    # Total & Spain-born -> exact foreign-born stock per province-year
    pop_piv = (
        orig[orig["origin_code"].isin(["TOTAL", "SPAIN"])]
        .pivot_table(index=["prov_code", "year"], columns="origin_code", values="value", aggfunc="first")
        .reset_index()
        .rename(columns={"TOTAL": "pop_total_jan1", "SPAIN": "pop_spain_born_jan1"})
    )
    pop_piv["pop_foreign_born_jan1"] = pop_piv["pop_total_jan1"] - pop_piv["pop_spain_born_jan1"]
    pop_piv["foreign_born_pct"] = (pop_piv["pop_foreign_born_jan1"] / pop_piv["pop_total_jan1"]) * 100.0

    # 2002 enclave shares across ALL 52 provinces+cities (summing to 1.0 per origin)
    part = orig[orig["is_enclave_partition"] & (orig["prov_code"] != "ES")].copy()
    p2002 = part[part["year"] == 2002].copy()
    nat2002 = p2002.groupby("origin_code")["value"].transform("sum")
    p2002["share_2002"] = p2002["value"] / nat2002
    share_tbl = p2002.pivot(index="prov_code", columns="origin_code", values="share_2002").fillna(0.0)
    max_err = float((share_tbl.sum(axis=0) - 1.0).abs().max())
    print(f"[50-Prov IV] 2002 enclave shares (52 units x {len(share_tbl.columns)} origins): max |sum-1| = {max_err:.2e}")

    # EPA annual averages
    epa = pd.read_parquet(PROCESSED_DIR / "ine_provincial_epa_rates.parquet")
    epa_ann = (
        epa[epa["freq"] == "A"]
        .pivot_table(index=["prov_code", "year"], columns="metric_id", values="value", aggfunc="first")
        .reset_index()
        .rename(
            columns={
                "EPA_EMP_RATE_PCT": "epa_emp_rate_16p",
                "EPA_ACT_RATE_PCT": "epa_act_rate_16p",
                "EPA_UNEMP_RATE_PCT": "epa_unemp_rate_16p",
            }
        )
    )

    # Eurostat NUTS-3 -> province GVA (parent NUTS-2 deflated + nominal check) & employment (2000-2023)
    ge = pd.read_parquet(PROCESSED_DIR / "eurostat_provincial_gva_emp.parquet")
    ge_keep = ge[
        [
            "prov_code",
            "year",
            "gva_cp_meur",
            "gva_real_nuts2_defl_meur",
            "emp_ths",
            "nominal_gva_per_worker_eur",
            "real_gva_per_worker_nuts2_defl",
        ]
    ].copy()

    # IPVA provincial rents (59058 total 2011-2024; 59005 new/existing 2021-2024)
    ipva = pd.read_parquet(PROCESSED_DIR / "ine_provincial_ipva_rents.parquet")
    ipva_tot = ipva[(ipva["source_table"] == "INE_59058") & (ipva["metric_id"] == "IPVA_TOTAL")][
        ["prov_code", "year", "value"]
    ].rename(columns={"value": "ipva_total_idx"})
    ipva_ten = (
        ipva[(ipva["source_table"] == "INE_59005") & (ipva["metric_id"].isin(["IPVA_NEW_CONTRACT", "IPVA_EXISTING_CONTRACT"]))]
        .pivot_table(index=["prov_code", "year"], columns="metric_id", values="value", aggfunc="first")
        .reset_index()
        .rename(columns={"IPVA_NEW_CONTRACT": "ipva_new_idx", "IPVA_EXISTING_CONTRACT": "ipva_existing_idx"})
    )

    panel = pop_piv[pop_piv["prov_code"].isin(SPAIN_50_PROVINCE_CODES)].copy()
    for df_m in (epa_ann, ge_keep, ipva_tot, ipva_ten):
        panel = panel.merge(df_m, on=["prov_code", "year"], how="left")
    panel["prov_name_es"] = panel["prov_code"].map(lambda c: SPAIN_PROVINCE_NAMES[c]["es"])
    panel["nuts2_code"] = panel["prov_code"].map(lambda c: SPAIN_PROVINCE_NAMES[c]["nuts2"])
    panel = panel.sort_values(["prov_code", "year"]).reset_index(drop=True)

    out_panel = PROCESSED_DIR / "summary_p1_province_panel_annual.csv"
    panel.to_csv(out_panel, index=False)
    print(f"[Export] Wrote {out_panel} ({len(panel)} rows, {panel['prov_code'].nunique()} provinces)")
    return panel, share_tbl, orig


def _compute_cov_weights(df_s: pd.DataFrame) -> list[dict[str, object]]:
    """Compute identifying covariance weights omega_t under Period-FE IV and TWFE-IV."""
    out: list[dict[str, object]] = []
    for fe_spec in ("PERIOD_FE_IV", "TWFE_IV"):
        const = np.ones((len(df_s), 1), dtype=float)
        p_dum = pd.get_dummies(df_s["window"], drop_first=True, dtype=float).to_numpy()
        g_dum = pd.get_dummies(df_s["prov_code"], drop_first=True, dtype=float).to_numpy()
        W = np.column_stack([const, p_dum]) if fe_spec == "PERIOD_FE_IV" else np.column_stack([const, p_dum, g_dum])
        proj = W @ np.linalg.pinv(W.T @ W) @ W.T
        z = df_s["z_bartik_pp_yr"].to_numpy(float)
        m = df_s["m_obs_pp_yr"].to_numpy(float)
        z_t = z - proj @ z
        m_t = m - proj @ m
        denom = float(np.dot(z_t, m_t))
        for w_label in sorted(df_s["window"].unique()):
            mask = (df_s["window"] == w_label).to_numpy()
            cov_t = float(np.dot(z_t[mask], m_t[mask]))
            out.append(
                {
                    "record_type": "COVARIANCE_WEIGHT",
                    "fe_spec": fe_spec,
                    "metric_label": w_label,
                    "value": (cov_t / denom) * 100.0 if abs(denom) > 0 else np.nan,
                    "n_obs": int(mask.sum()),
                    "n_clusters": int(df_s["prov_code"].nunique()),
                }
            )
    return out


def analyze_province_iv() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run 50-province OLS, TWFE, Period-FE 2SLS, TWFE-IV & diagnostics."""
    panel, share_tbl, orig = build_province_panel()
    origin_cols = sorted(share_tbl.columns.tolist())

    part = orig[orig["is_enclave_partition"]].copy()
    part_52 = part[part["prov_code"] != "ES"].copy()
    part_es = part[part["prov_code"] == "ES"].set_index(["origin_code", "year"])["value"]
    reg_orig = part_52.pivot_table(index=["prov_code", "origin_code"], columns="year", values="value", aggfunc="first")

    p_idx = panel.set_index(["prov_code", "year"])
    pop_piv = panel.pivot(index="prov_code", columns="year", values="pop_total_jan1")
    fb_piv = panel.pivot(index="prov_code", columns="year", values="pop_foreign_born_jan1")

    def build_diffs(windows: list[tuple[str, int, int]], y_col: str, *, is_log_pct: bool) -> pd.DataFrame:
        rows: list[dict[str, object]] = []
        for w_label, t0, t1 in windows:
            yrs = t1 - t0
            for p in SPAIN_50_PROVINCE_CODES:
                p0 = float(pop_piv.loc[p, t0])
                m_obs = ((float(fb_piv.loc[p, t1]) - float(fb_piv.loc[p, t0])) / p0) * 100.0 / yrs
                z_num = 0.0
                for o in origin_cols:
                    s_po = float(share_tbl.loc[p, o])
                    if s_po >= 1.0 - 1e-12:
                        continue
                    nat_shift = float(part_es.loc[(o, t1)] - part_es.loc[(o, t0)])
                    prov_shift = float(reg_orig.loc[(p, o), t1] - reg_orig.loc[(p, o), t0])
                    z_num += (s_po / (1.0 - s_po)) * (nat_shift - prov_shift)
                z_pred = (z_num / p0) * 100.0 / yrs

                if (p, t0) not in p_idx.index or (p, t1) not in p_idx.index:
                    continue
                v0 = float(p_idx.loc[(p, t0), y_col])
                v1 = float(p_idx.loc[(p, t1), y_col])
                if not (np.isfinite(v0) and np.isfinite(v1)):
                    continue
                if is_log_pct:
                    if v0 <= 0 or v1 <= 0:
                        continue
                    dy = (np.log(v1 / v0) / yrs) * 100.0
                else:
                    dy = (v1 - v0) / yrs
                rows.append(
                    {
                        "prov_code": p,
                        "window": w_label,
                        "y_ann": float(dy),
                        "m_obs_pp_yr": float(m_obs),
                        "z_bartik_pp_yr": float(z_pred),
                    }
                )
        return pd.DataFrame(rows)

    w4 = [("2002-2007", 2002, 2007), ("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]
    w_exw1 = [("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]
    w_only_w2 = [("2019-2024", 2019, 2024)]
    w_ann_ex_covid = [(f"{y}-{y+1}", y, y + 1) for y in range(2002, 2024) if y not in (2019, 2020, 2021)]
    w_ipva = [("2011-2015", 2011, 2015), ("2015-2019", 2015, 2019), ("2019-2024", 2019, 2024)]
    w_ipva_ten = [("2021-2024", 2021, 2024)]

    # Diagnostics: omega_t weights + JRS-2018 cross-wave Z correlation
    df_diag_base = build_diffs(w4, "epa_emp_rate_16p", is_log_pct=False)
    diag_rows = _compute_cov_weights(df_diag_base)
    z_piv = df_diag_base.pivot(index="prov_code", columns="window", values="z_bartik_pp_yr")
    r_jrs, p_jrs = stats.pearsonr(z_piv["2002-2007"], z_piv["2019-2024"])
    diag_rows.append(
        {
            "record_type": "JRS2018_CROSS_WAVE_R",
            "fe_spec": "ALL",
            "metric_label": "Z_2002_2007_vs_Z_2019_2024",
            "value": float(r_jrs),
            "n_obs": len(z_piv),
            "n_clusters": len(z_piv),
        }
    )
    diag_rows.append(
        {
            "record_type": "JRS2018_CROSS_WAVE_P",
            "fe_spec": "ALL",
            "metric_label": "Z_2002_2007_vs_Z_2019_2024",
            "value": float(p_jrs),
            "n_obs": len(z_piv),
            "n_clusters": len(z_piv),
        }
    )
    diag_df = pd.DataFrame(diag_rows)
    out_diag = PROCESSED_DIR / "summary_p1_province_iv_diagnostics.csv"
    diag_df.to_csv(out_diag, index=False)

    # Check latest available GVA/worker year in NUTS-3 panel (Eurostat publishes 2000-2023 CP_MEUR)
    gva_max_yr = int(panel.loc[panel["real_gva_per_worker_nuts2_defl"].notna(), "year"].max())
    print(f"[50-Prov Data Check] Eurostat NUTS-3 GVA/worker (NUTS-2 deflated) max year={gva_max_yr}")

    gva_end = gva_max_yr
    w4_gva = [("2002-2007", 2002, 2007), ("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), (f"2019-{gva_end}", 2019, gva_end)]
    w_exw1_gva = [("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), (f"2019-{gva_end}", 2019, gva_end)]
    w_w2_gva = [(f"2019-{gva_end}", 2019, gva_end)]
    w_ann_gva = [(f"{y}-{y+1}", y, y + 1) for y in range(2002, gva_end) if y not in (2019, 2020, 2021)]

    model_tasks: list[tuple[str, str, bool, str, list[tuple[str, int, int]]]] = []
    for oid, col in [
        ("EPA_EMP_RATE_16PLUS", "epa_emp_rate_16p"),
        ("EPA_ACT_RATE_16PLUS", "epa_act_rate_16p"),
        ("EPA_UNEMP_RATE_16PLUS", "epa_unemp_rate_16p"),
    ]:
        for stag, wins in [
            ("STACKED_REGIMES", w4),
            ("EX_2002_2007", w_exw1),
            ("ONLY_2019_2024", w_only_w2),
            ("ANNUAL_EX_COVID", w_ann_ex_covid),
        ]:
            model_tasks.append((oid, col, False, stag, wins))

    for oid, col in [
        ("REAL_GVA_PER_WORKER_NUTS2_DEFL", "real_gva_per_worker_nuts2_defl"),
        ("NOMINAL_GVA_PER_WORKER", "nominal_gva_per_worker_eur"),
    ]:
        for stag, wins in [
            ("STACKED_REGIMES", w4_gva),
            ("EX_2002_2007", w_exw1_gva),
            (f"ONLY_2019_{gva_end}", w_w2_gva),
            ("ANNUAL_EX_COVID", w_ann_gva),
        ]:
            model_tasks.append((oid, col, True, stag, wins))

    model_tasks.append(("RENT_IPVA_TOTAL", "ipva_total_idx", True, "STACKED_REGIMES", w_ipva))
    model_tasks.append(("RENT_IPVA_NEW_21_24", "ipva_new_idx", True, "ONLY_2021_2024", w_ipva_ten))
    model_tasks.append(("RENT_IPVA_EXISTING_21_24", "ipva_existing_idx", True, "ONLY_2021_2024", w_ipva_ten))

    records: list[dict[str, object]] = []
    for out_id, y_col, is_log, sample_tag, wins in model_tasks:
        df_s = build_diffs(wins, y_col, is_log_pct=is_log)
        has_multi = len(wins) > 1
        y = df_s["y_ann"].to_numpy(float)
        m = df_s["m_obs_pp_yr"].to_numpy(float)
        z = df_s["z_bartik_pp_yr"].to_numpy(float)
        cl = df_s["prov_code"].to_numpy()
        const = np.ones((len(y), 1), dtype=float)
        p_dum = pd.get_dummies(df_s["window"], drop_first=True, dtype=float).to_numpy() if has_multi else np.empty((len(y), 0))
        g_dum = pd.get_dummies(df_s["prov_code"], drop_first=True, dtype=float).to_numpy()

        ols_specs: list[tuple[str, np.ndarray]] = [("SPEC1_POOLED_OLS", np.column_stack([m, const, p_dum]))]
        if has_multi:
            ols_specs.append(("SPEC2_TWFE", np.column_stack([m, const, p_dum, g_dum])))
        for sname, Xmat in ols_specs:
            b, se, pv, df_c = _cluster_ols_cr1(y, Xmat, cl)
            tcrit = float(stats.t.ppf(0.975, df=df_c))
            records.append(
                {
                    "outcome_id": out_id,
                    "sample": sample_tag,
                    "spec": sname,
                    "n_obs": len(y),
                    "n_clusters": df_c + 1,
                    "beta": float(b[0]),
                    "se_cr1": float(se[0]),
                    "p_t_cr1": float(pv[0]),
                    "ci95_low": float(b[0] - tcrit * se[0]),
                    "ci95_high": float(b[0] + tcrit * se[0]),
                    "first_stage_pi": np.nan,
                    "first_stage_eff_f": np.nan,
                    "ar_p_zero": np.nan,
                    "ar_ci_str": "",
                }
            )

        iv_specs: list[tuple[str, np.ndarray]] = [("SPEC4_SHIFT_SHARE_2SLS", np.column_stack([const, p_dum]))]
        if has_multi:
            iv_specs.append(("SPEC5_TWFE_2SLS", np.column_stack([const, p_dum, g_dum])))
        for sname, Wmat in iv_specs:
            res = _cluster_2sls_cr1(y, m, Wmat, z, cl)
            records.append(
                {
                    "outcome_id": out_id,
                    "sample": sample_tag,
                    "spec": sname,
                    "n_obs": len(y),
                    "n_clusters": int(res["df_clusters"]) + 1,
                    "beta": float(res["beta"]),
                    "se_cr1": float(res["se_cr1"]),
                    "p_t_cr1": float(res["p_t_cr1"]),
                    "ci95_low": float(res["ci95_low"]),
                    "ci95_high": float(res["ci95_high"]),
                    "first_stage_pi": float(res["first_stage_pi"]),
                    "first_stage_eff_f": float(res["first_stage_eff_f"]),
                    "ar_p_zero": float(res["ar_p_zero"]),
                    "ar_ci_str": str(res["ar_ci_str"]),
                }
            )

    mod_df = pd.DataFrame(records)
    out_mod = PROCESSED_DIR / "summary_p1_province_iv_models.csv"
    mod_df.to_csv(out_mod, index=False)

    print("\n=== 50-PROVINCE (NUTS-3) DIAGNOSTICS ===")
    print(diag_df.to_string(index=False))

    print("\n=== 50-PROVINCE (NUTS-3) H11 SHIFT-SHARE IV RESULTS ===")
    show = mod_df[mod_df["spec"].isin(["SPEC2_TWFE", "SPEC4_SHIFT_SHARE_2SLS", "SPEC5_TWFE_2SLS"])]
    print(
        show[["outcome_id", "sample", "spec", "n_obs", "n_clusters", "beta", "se_cr1", "p_t_cr1", "first_stage_eff_f", "ar_ci_str"]]
        .to_string(index=False)
    )
    print(f"[Export] Wrote {out_mod} ({len(mod_df)} rows) & {out_diag} ({len(diag_df)} rows)")
    return mod_df, diag_df


def main() -> None:
    analyze_province_iv()


if __name__ == "__main__":
    main()
