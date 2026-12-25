"""P1 Targeted Analytical Extensions addressing `docs/comparative_literature_audit.md`.

Exports three reproducible CSV summaries to `data/processed/`:
1. `summary_p1_h11_cob_vs_cit_iv.csv`:
   Direct head-to-head comparison of H11 native employment/activity shift-share IV using
   **country of birth** (`lfst_r_lfe2emprc`, `lfst_r_lfp2actrc`) vs. **citizenship**
   (`lfst_r_lfe2emprtn`, `lfst_r_lfp2actrtn`) under identical 2002-enclave leave-one-region-out
   Bartik instruments across Spain's 17 CCAA, testing naturalization bias directly.
2. `summary_p1_cno11_task_gender_crosswalk.csv`:
   Explicit CNO-11 -> task-intensity crosswalk by sex (M/F/T) and origin/citizenship group
   (`INE EPA 65137`), referencing Amuedo-Dorantes & de la Rica (2011).
3. `summary_p1_lfso21_credentials_and_downgrading.csv`:
   Cross-EU comparison of foreign credential recognition status (`lfso_21educ03`) and
   post-migration occupational downgrading (`lfso_21educ05`) from the 2021 EU-LFS Ad-Hoc Module.

Run via: `uv run python -m src.analysis.p1_literature_extensions`
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.analysis.regional_panel_simpson import (
    _cluster_2sls_cr1,
    _cluster_ols_cr1,
    build_regional_panel,
)
from src.config import PROCESSED_DIR, SPAIN_17_CCAA_CODES

CNO11_TASK_TIER: dict[str, str] = {
    "1 Directores y gerentes": "ABSTRACT_COGNITIVE_INTERACTIVE",
    "2 Técnicos y profesionales científicos e intelectuales": "ABSTRACT_COGNITIVE_INTERACTIVE",
    "3 Técnicos, profesionales de apoyo": "ABSTRACT_COGNITIVE_INTERACTIVE",
    "4 Empleados contables, administrativos y otros empleados de oficina": "ROUTINE_CLERICAL_ADMIN",
    "5 Trabajadores de los servicios de restauración, personales, protección y vendedores": "INTERACTIVE_PERSONAL_SERVICES",
    "6 Trabajadores cualificados en el sector agrícola, ganadero, forestal y pesquero": "SKILLED_MANUAL_CRAFT_OPERATORS",
    "7 Artesanos y trabajadores cualificados de las industrias manufactureras y la construcción (excepto operadores de instalaciones y maquinaria)": "SKILLED_MANUAL_CRAFT_OPERATORS",
    "8 Operadores de instalaciones y maquinaria, y montadores": "SKILLED_MANUAL_CRAFT_OPERATORS",
    "9 Ocupaciones elementales": "ELEMENTARY_MANUAL",
    "0 Ocupaciones militares": "MILITARY",
    "Total": "TOTAL",
}

TASK_TIER_ORDER: tuple[str, ...] = (
    "ABSTRACT_COGNITIVE_INTERACTIVE",
    "ROUTINE_CLERICAL_ADMIN",
    "INTERACTIVE_PERSONAL_SERVICES",
    "SKILLED_MANUAL_CRAFT_OPERATORS",
    "ELEMENTARY_MANUAL",
    "MILITARY",
)


def analyze_h11_cob_vs_citizenship_iv() -> pd.DataFrame:
    """Compare H11 regional panel OLS/TWFE/2SLS for native-born (CoB) vs. native-citizen (Cit)."""
    panel = build_regional_panel()

    # Merge Eurostat NUTS-2 country-of-birth LFS rates
    cob = pd.read_parquet(PROCESSED_DIR / "eurostat_regional_lfs_cob.parquet")
    cob_sub = cob[cob["origin_code"].isin(["NAT", "FOR"])].copy()
    cob_sub["col_name"] = (
        cob_sub["metric_id"]
        .map({"LFS_EMP_RATE_COB_PCT": "lfs_emp", "LFS_ACT_RATE_COB_PCT": "lfs_act"})
        + "_"
        + cob_sub["age"].map({"Y15-64": "15_64", "Y25-54": "25_54"})
        + "_"
        + cob_sub["origin_code"].str.lower()
        + "_cob"
    )
    cob_piv = cob_sub.pivot_table(
        index=["geo_code", "year"], columns="col_name", values="value", aggfunc="first"
    ).reset_index()
    panel = panel.merge(cob_piv, on=["geo_code", "year"], how="left")

    # Compute regional naturalized stock (Spanish citizen & foreign-born) from INE 2x2 Jan-1
    pop2 = pd.read_parquet(PROCESSED_DIR / "ine_regional_pop_2x2.parquet")
    nat_fb = (
        pop2[
            (pop2["month"] == 1)
            & (pop2["sex"] == "T")
            & (pop2["citizenship_group"] == "NATIVE")
            & (pop2["birth_group"] == "FOREIGN")
        ][["geo_code", "year", "value"]]
        .rename(columns={"value": "pop_naturalized_jan1"})
    )
    panel = panel.merge(nat_fb, on=["geo_code", "year"], how="left")
    panel["naturalized_share_pct"] = panel["pop_naturalized_jan1"] / panel["pop_total_jan1"] * 100.0
    panel["nat_emp2554_cit_minus_cob_pp"] = panel["lfs_emp_25_54_nat"] - panel["lfs_emp_25_54_nat_cob"]

    # Log naturalization wedge diagnostic across 17 CCAA (2002->2024 & 2019->2024)
    p_idx = panel.set_index(["geo_code", "year"])
    print("\n=== P1-A: NATURALIZATION WEDGE DIAGNOSTIC (CITIZENSHIP vs. COUNTRY OF BIRTH, 17 CCAA) ===")
    for t0, t1 in ((2002, 2024), (2019, 2024)):
        d_nat_sh = []
        d_gap = []
        for g in SPAIN_17_CCAA_CODES:
            v0 = float(p_idx.loc[(g, t0), "naturalized_share_pct"])
            v1 = float(p_idx.loc[(g, t1), "naturalized_share_pct"])
            g0 = float(p_idx.loc[(g, t0), "nat_emp2554_cit_minus_cob_pp"])
            g1 = float(p_idx.loc[(g, t1), "nat_emp2554_cit_minus_cob_pp"])
            if np.all(np.isfinite([v0, v1, g0, g1])):
                d_nat_sh.append(v1 - v0)
                d_gap.append(g1 - g0)
        r_val, p_val = stats.pearsonr(d_nat_sh, d_gap) if len(d_nat_sh) >= 4 else (np.nan, np.nan)
        print(
            f"  [{t0}->{t1}] mean Δnaturalized share={np.mean(d_nat_sh):+.2f} pp | "
            f"mean Δ(emp25-54 Cit − CoB)={np.mean(d_gap):+.2f} pp | r={r_val:+.3f} (p={p_val:.3f})"
        )

    # Rebuild exact same 2002-enclave leave-one-region-out Bartik shift-share IV as Phase 3
    orig = pd.read_parquet(PROCESSED_DIR / "ine_regional_origin_groups.parquet")
    part = orig[orig["is_enclave_partition"]].copy()
    part_19 = part[part["geo_code"] != "ES"].copy()
    part_es = part[part["geo_code"] == "ES"].set_index(["origin_code", "year"])["value"]
    p2002 = part_19[part_19["year"] == 2002].copy()
    nat2002 = p2002.groupby("origin_code")["value"].transform("sum")
    p2002["share_2002"] = p2002["value"] / nat2002
    share_tbl = p2002.pivot(index="geo_code", columns="origin_code", values="share_2002").fillna(0.0)
    origin_cols = sorted(share_tbl.columns.tolist())

    pop_piv = panel.pivot(index="geo_code", columns="year", values="pop_total_jan1")
    fb_piv = panel.pivot(index="geo_code", columns="year", values="pop_foreign_born_jan1")
    reg_orig = part_19.pivot_table(index=["geo_code", "origin_code"], columns="year", values="value", aggfunc="first")

    def build_diffs(windows: list[tuple[str, int, int]], y_col: str) -> pd.DataFrame:
        rows: list[dict[str, object]] = []
        for w_label, t0, t1 in windows:
            yrs = t1 - t0
            for g in SPAIN_17_CCAA_CODES:
                p0 = float(pop_piv.loc[g, t0])
                m_obs = ((float(fb_piv.loc[g, t1]) - float(fb_piv.loc[g, t0])) / p0) * 100.0 / yrs
                z_num = 0.0
                for o in origin_cols:
                    s_go = float(share_tbl.loc[g, o])
                    if s_go >= 1.0 - 1e-12:
                        continue
                    nat_shift = float(part_es.loc[(o, t1)] - part_es.loc[(o, t0)])
                    reg_shift = float(reg_orig.loc[(g, o), t1] - reg_orig.loc[(g, o), t0])
                    z_num += (s_go / (1.0 - s_go)) * (nat_shift - reg_shift)
                z_pred = (z_num / p0) * 100.0 / yrs

                v0 = float(p_idx.loc[(g, t0), y_col])
                v1 = float(p_idx.loc[(g, t1), y_col])
                if not (np.isfinite(v0) and np.isfinite(v1)):
                    continue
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

    w4 = [("2002-2007", 2002, 2007), ("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]
    w_exw1 = [("2007-2013", 2007, 2013), ("2013-2019", 2013, 2019), ("2019-2024", 2019, 2024)]
    w_only_w2 = [("2019-2024", 2019, 2024)]
    w_ann_ex_covid = [(f"{y}-{y+1}", y, y + 1) for y in range(2002, 2024) if y not in (2019, 2020, 2021)]

    sample_defs = [
        ("STACKED_REGIMES", w4),
        ("EX_2002_2007", w_exw1),
        ("ONLY_2019_2024", w_only_w2),
        ("ANNUAL_EX_COVID", w_ann_ex_covid),
    ]
    outcome_defs = [
        ("EMP_RATE_15_64_NAT_COB", "lfs_emp_15_64_nat_cob", "country_of_birth"),
        ("EMP_RATE_15_64_NAT_CIT", "lfs_emp_15_64_nat", "citizenship"),
        ("EMP_RATE_25_54_NAT_COB", "lfs_emp_25_54_nat_cob", "country_of_birth"),
        ("EMP_RATE_25_54_NAT_CIT", "lfs_emp_25_54_nat", "citizenship"),
        ("ACT_RATE_15_64_NAT_COB", "lfs_act_15_64_nat_cob", "country_of_birth"),
        ("ACT_RATE_15_64_NAT_CIT", "lfs_act_15_64_nat", "citizenship"),
    ]

    records: list[dict[str, object]] = []
    for sample_tag, wins in sample_defs:
        has_multi_win = len(wins) > 1
        for out_id, y_col, basis in outcome_defs:
            df_s = build_diffs(wins, y_col).dropna(
                subset=["y_ann", "m_obs_pp_yr", "z_bartik_pp_yr", "dtour_log_pp_yr", "dep_start"]
            )
            if df_s.empty:
                continue
            y = df_s["y_ann"].to_numpy(float)
            m = df_s["m_obs_pp_yr"].to_numpy(float)
            z = df_s["z_bartik_pp_yr"].to_numpy(float)
            cl = df_s["geo_code"].to_numpy()
            ctrl = df_s[["dtour_log_pp_yr", "dep_start"]].to_numpy(float)
            const = np.ones((len(y), 1), dtype=float)
            p_dum = pd.get_dummies(df_s["window"], drop_first=True, dtype=float).to_numpy() if has_multi_win else np.empty((len(y), 0))
            g_dum = pd.get_dummies(df_s["geo_code"], drop_first=True, dtype=float).to_numpy()

            # OLS / TWFE specs
            ols_specs: list[tuple[str, np.ndarray]] = [("SPEC1_POOLED_OLS", np.column_stack([m, const, p_dum]))]
            if has_multi_win:
                ols_specs.append(("SPEC2_TWFE", np.column_stack([m, const, p_dum, g_dum])))
                ols_specs.append(("SPEC3_TWFE_CONTROLS", np.column_stack([m, ctrl, const, p_dum, g_dum])))
            for sname, Xmat in ols_specs:
                b, se, pv, df_c = _cluster_ols_cr1(y, Xmat, cl)
                tcrit = float(stats.t.ppf(0.975, df=df_c))
                records.append(
                    {
                        "outcome_id": out_id,
                        "origin_basis": basis,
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
                        "ar_ci_low": np.nan,
                        "ar_ci_high": np.nan,
                        "ar_ci_str": "",
                    }
                )

            # 2SLS specs
            iv_specs: list[tuple[str, np.ndarray]] = [
                ("SPEC4_SHIFT_SHARE_2SLS", np.column_stack([const, p_dum])),
                ("SPEC4B_SS_2SLS_CONTROLS", np.column_stack([ctrl, const, p_dum])),
            ]
            if has_multi_win:
                iv_specs.append(("SPEC5_TWFE_2SLS", np.column_stack([const, p_dum, g_dum])))
                iv_specs.append(("SPEC5B_TWFE_2SLS_CONTROLS", np.column_stack([ctrl, const, p_dum, g_dum])))
            for sname, Wmat in iv_specs:
                res = _cluster_2sls_cr1(y, m, Wmat, z, cl)
                records.append(
                    {
                        "outcome_id": out_id,
                        "origin_basis": basis,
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
                        "ar_ci_low": float(res["ar_ci_low"]),
                        "ar_ci_high": float(res["ar_ci_high"]),
                        "ar_ci_str": str(res["ar_ci_str"]),
                    }
                )

    out_df = pd.DataFrame(records)
    out_path = PROCESSED_DIR / "summary_p1_h11_cob_vs_cit_iv.csv"
    out_df.to_csv(out_path, index=False)

    print("\n=== P1-A HEAD-TO-HEAD: H11 NATIVE EMPLOYMENT/ACTIVITY IV (COUNTRY OF BIRTH vs. CITIZENSHIP) ===")
    show = out_df[
        (out_df["sample"].isin(["STACKED_REGIMES", "ANNUAL_EX_COVID"]))
        & (out_df["spec"].isin(["SPEC2_TWFE", "SPEC4_SHIFT_SHARE_2SLS", "SPEC5_TWFE_2SLS"]))
    ].sort_values(["sample", "spec", "outcome_id"])
    print(
        show[["sample", "spec", "outcome_id", "n_obs", "n_clusters", "beta", "se_cr1", "p_t_cr1", "first_stage_eff_f", "ar_ci_str"]]
        .to_string(index=False)
    )
    print(f"[Export] Wrote {out_path} ({len(out_df)} rows)")
    return out_df


def analyze_cno11_task_gender_crosswalk() -> pd.DataFrame:
    """Build CNO-11 -> task-intensity crosswalk by sex (M/F/T) & origin group (Amuedo-Dorantes & de la Rica 2011)."""
    epa = pd.read_parquet(PROCESSED_DIR / "ine_epa_employed_breakdowns.parquet")
    cno = epa[epa["dimension_type"] == "OCCUPATION_CNO11"].copy()
    cno["task_tier"] = cno["category_raw"].map(CNO11_TASK_TIER)
    if cno["task_tier"].isna().any():
        bad = sorted(cno.loc[cno["task_tier"].isna(), "category_raw"].unique().tolist())
        raise ValueError(f"Unmapped CNO-11 categories: {bad}")

    # Aggregate raw categories into task tiers (preserve TOTAL separately)
    keep_cit = ["TOTAL", "ES_SOLE", "DUAL_CITIZEN", "FOREIGN_TOTAL"]
    sub = cno[cno["citizenship_detail"].isin(keep_cit)].copy()
    agg = (
        sub.groupby(["year", "quarter", "time_period", "sex", "task_tier", "citizenship_detail"], as_index=False)["value"]
        .sum()
    )
    piv = agg.pivot(
        index=["year", "quarter", "time_period", "sex", "task_tier"],
        columns="citizenship_detail",
        values="value",
    ).reset_index()
    piv["DUAL_PLUS_FOREIGN"] = piv["DUAL_CITIZEN"] + piv["FOREIGN_TOTAL"]
    origin_cols = ["TOTAL", "ES_SOLE", "DUAL_CITIZEN", "FOREIGN_TOTAL", "DUAL_PLUS_FOREIGN"]

    long_df = piv.melt(
        id_vars=["year", "quarter", "time_period", "sex", "task_tier"],
        value_vars=origin_cols,
        var_name="origin_group",
        value_name="ths_per",
    )

    latest_q = str(long_df[long_df["quarter"] == 3]["time_period"].max())
    windows_spec = [
        ("2019_ANNUAL->2025_ANNUAL", "ANNUAL", "2019", "2025"),
        (f"2019-Q3->{latest_q}", "Q3", "2019-Q3", latest_q),
    ]

    out_rows: list[dict[str, object]] = []
    for w_label, w_type, t0_key, t1_key in windows_spec:
        if w_type == "ANNUAL":
            q_cnt = long_df.groupby("year")["quarter"].nunique()
            full_yrs = q_cnt[q_cnt == 4].index
            w_df = (
                long_df[long_df["year"].isin([int(t0_key), int(t1_key)]) & long_df["year"].isin(full_yrs)]
                .groupby(["year", "sex", "task_tier", "origin_group"], as_index=False)["ths_per"]
                .mean()
            )
            w_df["t_key"] = w_df["year"].astype(str)
        else:
            w_df = long_df[long_df["time_period"].isin([t0_key, t1_key])].copy()
            w_df["t_key"] = w_df["time_period"]

        wp = w_df.pivot(
            index=["sex", "origin_group", "task_tier"], columns="t_key", values="ths_per"
        ).reset_index()

        # Pull TOTAL denominators for within-group task shares
        tot_map = wp[wp["task_tier"] == "TOTAL"].set_index(["sex", "origin_group"])[[t0_key, t1_key]]

        for _, r in wp.iterrows():
            sx = str(r["sex"])
            og = str(r["origin_group"])
            tier = str(r["task_tier"])
            b_val = float(r[t0_key])
            e_val = float(r[t1_key])
            b_tot = float(tot_map.loc[(sx, og), t0_key])
            e_tot = float(tot_map.loc[(sx, og), t1_key])
            b_sh = (b_val / b_tot) * 100.0 if b_tot > 0 else np.nan
            e_sh = (e_val / e_tot) * 100.0 if e_tot > 0 else np.nan
            out_rows.append(
                {
                    "window": w_label,
                    "sex": sx,
                    "origin_group": og,
                    "task_tier": tier,
                    "base_ths": b_val,
                    "end_ths": e_val,
                    "delta_ths": e_val - b_val,
                    "base_task_share_pct": b_sh,
                    "end_task_share_pct": e_sh,
                    "delta_task_share_pp": e_sh - b_sh,
                }
            )

    out_df = pd.DataFrame(out_rows)
    out_path = PROCESSED_DIR / "summary_p1_cno11_task_gender_crosswalk.csv"
    out_df.to_csv(out_path, index=False)

    print("\n=== P1-B: CNO-11 TASK-INTENSITY CROSSWALK BY GENDER & ORIGIN (2019->2025 ANNUAL AVG, THS) ===")
    show = out_df[
        (out_df["window"] == "2019_ANNUAL->2025_ANNUAL")
        & (out_df["sex"].isin(["M", "F", "T"]))
        & (out_df["origin_group"].isin(["ES_SOLE", "DUAL_PLUS_FOREIGN"]))
        & (out_df["task_tier"].isin([*TASK_TIER_ORDER, "TOTAL"]))
    ].copy()
    print(
        show[["sex", "origin_group", "task_tier", "base_ths", "end_ths", "delta_ths", "base_task_share_pct", "end_task_share_pct", "delta_task_share_pp"]]
        .sort_values(["sex", "origin_group", "task_tier"])
        .to_string(index=False)
    )
    print(f"[Export] Wrote {out_path} ({len(out_df)} rows)")
    return out_df


def analyze_lfso21_credentials_and_downgrading() -> pd.DataFrame:
    """Summarize 2021 EU-LFS Ad-Hoc Module credential recognition & post-migration skill downgrading."""
    rec = pd.read_parquet(PROCESSED_DIR / "eurostat_lfso_21educ_recognition.parquet")
    sk = pd.read_parquet(PROCESSED_DIR / "eurostat_lfso_21educ_skill_change.parquet")

    rows: list[dict[str, object]] = []

    # 1. Credential recognition (lfso_21educ03, age Y15-64)
    rec_sub = rec[rec["age"] == "Y15-64"].copy()
    for (geo, isced, c_ed), grp in rec_sub.groupby(["geo_code", "isced11", "c_educ"]):
        denom = float(grp["value"].dropna().sum())
        for _, r in grp.iterrows():
            val = float(r["value"]) if pd.notna(r["value"]) else np.nan
            pct = (val / denom) * 100.0 if (pd.notna(val) and denom > 0) else np.nan
            rows.append(
                {
                    "module_table": "lfso_21educ03",
                    "metric_group": "RECOGNITION_STATUS",
                    "geo_code": str(geo),
                    "age": "Y15-64",
                    "isced11": str(isced),
                    "origin_group": str(c_ed),
                    "category_code": str(r["effect"]),
                    "ths_per": val,
                    "denom_ths": denom,
                    "share_pct": pct,
                    "share_prior_workers_pct": np.nan,
                    "flag": str(r["flag"]) if pd.notna(r["flag"]) else "",
                }
            )

    # 2. Skill-level change post-migration (lfso_21educ05, ages Y15-64 & Y25-54)
    for (geo, age, isced, orig), grp in sk.groupby(["geo_code", "age", "isced11", "origin_code"]):
        val_map = grp.set_index("change")["value"]
        tot_val = float(val_map.get("TOTAL", np.nan))
        prior_parts = [val_map.get(k, np.nan) for k in ("INCR", "SAME", "DECR")]
        prior_denom = float(np.nansum(prior_parts)) if any(pd.notna(x) for x in prior_parts) else np.nan
        for _, r in grp.iterrows():
            code = str(r["change"])
            val = float(r["value"]) if pd.notna(r["value"]) else np.nan
            pct_tot = (val / tot_val) * 100.0 if (pd.notna(val) and pd.notna(tot_val) and tot_val > 0) else np.nan
            pct_prior = (
                (val / prior_denom) * 100.0
                if (code in ("INCR", "SAME", "DECR") and pd.notna(val) and pd.notna(prior_denom) and prior_denom > 0)
                else np.nan
            )
            rows.append(
                {
                    "module_table": "lfso_21educ05",
                    "metric_group": "SKILL_CHANGE_POST_MIGRATION",
                    "geo_code": str(geo),
                    "age": str(age),
                    "isced11": str(isced),
                    "origin_group": str(orig),
                    "category_code": code,
                    "ths_per": val,
                    "denom_ths": tot_val,
                    "share_pct": pct_tot,
                    "share_prior_workers_pct": pct_prior,
                    "flag": str(r["flag"]) if pd.notna(r["flag"]) else "",
                }
            )

    out_df = pd.DataFrame(rows)
    out_path = PROCESSED_DIR / "summary_p1_lfso21_credentials_and_downgrading.csv"
    out_df.to_csv(out_path, index=False)

    print("\n=== P1-C1: FOREIGN CREDENTIAL RECOGNITION STATUS (lfso_21educ03, Y15-64, TERTIARY ED5-8, %) ===")
    c1 = out_df[
        (out_df["module_table"] == "lfso_21educ03")
        & (out_df["isced11"] == "ED5-8")
        & (out_df["origin_group"] == "TOTAL")
    ].pivot(index="geo_code", columns="category_code", values="share_pct")
    print(c1.round(2).to_string())

    print("\n=== P1-C2: POST-MIGRATION SKILL DOWNGRADING AMONG PRIOR WORKERS (lfso_21educ05, Y15-64, FOR, %) ===")
    c2 = out_df[
        (out_df["module_table"] == "lfso_21educ05")
        & (out_df["age"] == "Y15-64")
        & (out_df["origin_group"] == "FOR")
        & (out_df["category_code"].isin(["INCR", "SAME", "DECR"]))
    ].pivot(index=["geo_code", "isced11"], columns="category_code", values="share_prior_workers_pct")
    print(c2.round(2).to_string())
    print(f"[Export] Wrote {out_path} ({len(out_df)} rows)")
    return out_df


def main() -> None:
    analyze_h11_cob_vs_citizenship_iv()
    analyze_cno11_task_gender_crosswalk()
    analyze_lfso21_credentials_and_downgrading()


if __name__ == "__main__":
    main()
