"""Exact log-additive macroeconomic GDP decomposition, window sensitivity, denominator audit, and HAC inference.

Accounting Identity (in exact log differences, annualized in log-points % p.a.):
    d ln(GDP_real) = d ln(Pop) + d ln(Emp / Pop) + d ln(Hours / Emp) + d ln(GDP_real / Hours)

Where:
    d ln(GDP_real / Pop) = d ln(Emp / Pop) + d ln(Hours / Emp) + d ln(GDP_real / Hours)

Note: This accounting identity partitions observed real output growth into demographic scale,
employed persons per resident, annual hours per employed person, and output per hour worked.
It does not estimate a causal no-immigration counterfactual.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.config import PROCESSED_DIR


def _compute_window_metrics(panel: pd.DataFrame, label: str, y0: int, y1: int) -> list[dict[str, object]]:
    """Compute exact annualized log-point decomposition and cumulative % changes for a [y0, y1] window."""
    n_years = y1 - y0
    p0 = panel[panel["year"] == y0].set_index("geo_code")
    p1 = panel[panel["year"] == y1].set_index("geo_code")
    common = p0.index.intersection(p1.index)

    rows: list[dict[str, object]] = []
    for geo in common:
        r0, r1 = p0.loc[geo], p1.loc[geo]
        req = ["gdp_real_clv20_meur", "pop_ths_per", "emp_dc_ths_per", "hours_emp_dc_ths_hw"]
        if any(pd.isna(r0[c]) or pd.isna(r1[c]) for c in req):
            continue

        g_gdp = (np.log(r1["gdp_real_clv20_meur"] / r0["gdp_real_clv20_meur"]) / n_years) * 100.0
        g_pop = (np.log(r1["pop_ths_per"] / r0["pop_ths_per"]) / n_years) * 100.0
        g_emp_per_pop = (np.log(r1["emp_to_pop_ratio"] / r0["emp_to_pop_ratio"]) / n_years) * 100.0
        g_hours_per_emp = (np.log(r1["hours_per_worker"] / r0["hours_per_worker"]) / n_years) * 100.0
        g_prod_hour = (
            np.log(r1["gdp_per_hour_clv20_eur"] / r0["gdp_per_hour_clv20_eur"]) / n_years
        ) * 100.0
        g_gdp_pc = g_gdp - g_pop
        g_prod_worker = g_hours_per_emp + g_prod_hour

        identity_residual = g_gdp - (g_pop + g_emp_per_pop + g_hours_per_emp + g_prod_hour)
        assert abs(identity_residual) < 1e-8, f"Identity mismatch: {identity_residual}"

        cum_gdp_pct = ((r1["gdp_real_clv20_meur"] / r0["gdp_real_clv20_meur"]) - 1.0) * 100.0
        cum_gdp_pc_pct = ((r1["gdp_pc_clv20_eur"] / r0["gdp_pc_clv20_eur"]) - 1.0) * 100.0
        cum_hours_pct = ((r1["hours_emp_dc_ths_hw"] / r0["hours_emp_dc_ths_hw"]) - 1.0) * 100.0
        cum_prod_hour_pct = ((r1["gdp_per_hour_clv20_eur"] / r0["gdp_per_hour_clv20_eur"]) - 1.0) * 100.0
        cum_prod_worker_pct = (
            (r1["gdp_per_worker_clv20_eur"] / r0["gdp_per_worker_clv20_eur"]) - 1.0
        ) * 100.0

        rows.append(
            {
                "regime": label,
                "start_year": y0,
                "end_year": y1,
                "geo_code": geo,
                "ann_real_gdp_log_pct": float(g_gdp),
                "ann_pop_scale_log_pct": float(g_pop),
                "ann_emp_rate_log_pct": float(g_emp_per_pop),
                "ann_hours_per_worker_log_pct": float(g_hours_per_emp),
                "ann_hourly_prod_log_pct": float(g_prod_hour),
                "ann_worker_prod_log_pct": float(g_prod_worker),
                "ann_real_gdp_pc_log_pct": float(g_gdp_pc),
                "pop_accounting_share_of_gdp_pct": float((g_pop / g_gdp) * 100.0) if abs(g_gdp) > 1e-6 else np.nan,
                "cum_real_gdp_pct": float(cum_gdp_pct),
                "cum_real_gdp_pc_pct": float(cum_gdp_pc_pct),
                "cum_total_hours_pct": float(cum_hours_pct),
                "cum_hourly_prod_pct": float(cum_prod_hour_pct),
                "cum_worker_prod_pct": float(cum_prod_worker_pct),
            }
        )
    return rows


def compute_regime_decomposition(panel: pd.DataFrame) -> pd.DataFrame:
    """Compute exact annualized log-point decomposition across main historical regimes."""
    regimes = [
        ("1995-2025 (Full 30y Horizon)", 1995, 2025),
        ("1998-2007 (Wave 1 Boom)", 1998, 2007),
        ("2007-2013 (Euro Crisis)", 2007, 2013),
        ("2013-2019 (Pre-COVID Recovery)", 2013, 2019),
        ("2019-2025 (Post-COVID Clean Base)", 2019, 2025),
        ("2021-2025 (COVID-Rebound Distorted Base)", 2021, 2025),
    ]

    records: list[dict[str, object]] = []
    for label, y0, y1 in regimes:
        records.extend(_compute_window_metrics(panel, label, y0, y1))

    decomp = pd.DataFrame(records)
    decomp.to_csv(PROCESSED_DIR / "summary_macro_decomposition.csv", index=False)
    return decomp


def compute_productivity_window_sensitivity(panel: pd.DataFrame) -> pd.DataFrame:
    """Evaluate endpoint sensitivity across alternative Wave 1 and Wave 2 start/end years."""
    windows = [
        ("Wave 1 (1998-2007)", 1998, 2007),
        ("Wave 1 incl. 2008 (1998-2008)", 1998, 2008),
        ("Wave 2 Full Demographic Span (2016-2025)", 2016, 2025),
        ("Wave 2 Late Pre-COVID Start (2018-2025)", 2018, 2025),
        ("Wave 2 Excl. 2025 Tail (2019-2024)", 2019, 2024),
        ("Wave 2 Clean Pre-COVID Base (2019-2025)", 2019, 2025),
        ("Wave 2 Post-Reopening Surge (2022-2025)", 2022, 2025),
    ]

    all_rows: list[dict[str, object]] = []
    for label, y0, y1 in windows:
        all_rows.extend(_compute_window_metrics(panel, label, y0, y1))

    df = pd.DataFrame(all_rows)
    piv = df.pivot(index=["regime", "start_year", "end_year"], columns="geo_code", values="ann_hourly_prod_log_pct")
    # Preserve original window order
    order_idx = [(lbl, y0, y1) for lbl, y0, y1 in windows]
    piv = piv.loc[order_idx].reset_index()

    out = pd.DataFrame(
        {
            "window_label": piv["regime"],
            "start_year": piv["start_year"],
            "end_year": piv["end_year"],
            "es_hourly_prod_log_pct": piv["ES"],
            "ea20_hourly_prod_log_pct": piv["EA20"],
            "eu27_hourly_prod_log_pct": piv["EU27_2020"],
            "es_minus_ea20_gap_pp": piv["ES"] - piv["EA20"],
            "es_minus_eu27_gap_pp": piv["ES"] - piv["EU27_2020"],
        }
    )
    out.to_csv(PROCESSED_DIR / "summary_productivity_window_sensitivity.csv", index=False)
    print("\n=== ENDPOINT SENSITIVITY: HOURLY PRODUCTIVITY GROWTH (ANNUALIZED LOG %) ===")
    print(out.to_string(index=False))
    return out


def compute_denominator_sensitivity(panel: pd.DataFrame) -> pd.DataFrame:
    """Compare National Accounts POP_NC vs demographic annual-average AVG (demo_gind) for 2019-2025."""
    demo = pd.read_parquet(PROCESSED_DIR / "eurostat_demo_balance.parquet")
    avg_demo = demo[(demo["indicator"] == "AVG") & (demo["year"].between(2019, 2025))].copy()

    # Collect any structural-break / provisional flags present inside 2019-2025 on demo_gind AVG
    flag_summary = (
        avg_demo.groupby("geo_code")["flag"]
        .agg(lambda s: ",".join(sorted({f"{yr}:{fl}" for yr, fl in zip(avg_demo.loc[s.index, "year"], s, strict=False) if fl})))
        .to_dict()
    )

    p19 = panel[panel["year"] == 2019].set_index("geo_code")
    p25 = panel[panel["year"] == 2025].set_index("geo_code")
    d19 = avg_demo[avg_demo["year"] == 2019].set_index("geo_code")
    d25 = avg_demo[avg_demo["year"] == 2025].set_index("geo_code")

    rows = []
    for geo in p19.index.intersection(p25.index).intersection(d19.index).intersection(d25.index):
        pop_nc_19 = float(p19.loc[geo, "pop_ths_per"]) * 1000.0
        pop_nc_25 = float(p25.loc[geo, "pop_ths_per"]) * 1000.0
        avg_19 = float(d19.loc[geo, "value"])
        avg_25 = float(d25.loc[geo, "value"])

        gdp_19 = float(p19.loc[geo, "gdp_real_clv20_meur"])
        gdp_25 = float(p25.loc[geo, "gdp_real_clv20_meur"])

        g_gdp = (np.log(gdp_25 / gdp_19) / 6.0) * 100.0
        g_pop_nc = (np.log(pop_nc_25 / pop_nc_19) / 6.0) * 100.0
        g_pop_avg = (np.log(avg_25 / avg_19) / 6.0) * 100.0

        rows.append(
            {
                "geo_code": geo,
                "pop_nc_2019": pop_nc_19,
                "pop_nc_2025": pop_nc_25,
                "demo_avg_2019": avg_19,
                "demo_avg_2025": avg_25,
                "diff_2025_demo_minus_nc": avg_25 - pop_nc_25,
                "ann_gdp_pc_official_pop_nc_pct": g_gdp - g_pop_nc,
                "ann_gdp_pc_demo_avg_sensitivity_pct": g_gdp - g_pop_avg,
                "demo_gind_avg_flags_2019_2025": flag_summary.get(geo, ""),
            }
        )

    out = pd.DataFrame(rows).sort_values("geo_code").reset_index(drop=True)
    out.to_csv(PROCESSED_DIR / "summary_denominator_sensitivity.csv", index=False)
    print("\n=== DENOMINATOR SENSITIVITY: NATIONAL ACCOUNTS POP_NC vs DEMO_GIND AVG (2019-2025) ===")
    print(out.to_string(index=False))
    return out


def export_indexed_trajectories(panel: pd.DataFrame) -> pd.DataFrame:
    """Build 1998=100 and 2019=100 indexed macro trajectories + PPS EU27=100 convergence table."""
    sub = panel[panel["year"].between(1995, 2025)].copy()
    for base_yr in (1998, 2019):
        base = sub[sub["year"] == base_yr].set_index("geo_code")
        for col, short in [
            ("gdp_real_clv20_meur", "gdp_real"),
            ("gdp_pc_clv20_eur", "gdp_pc"),
            ("gdp_per_hour_clv20_eur", "gdp_hour"),
            ("gdp_per_worker_clv20_eur", "gdp_worker"),
            ("pop_ths_per", "pop"),
            ("hours_emp_dc_ths_hw", "hours_total"),
        ]:
            denom = sub["geo_code"].map(base[col])
            sub[f"idx_{base_yr}_{short}"] = (sub[col] / denom) * 100.0

    sub.to_csv(PROCESSED_DIR / "summary_macro_indexed_series.csv", index=False)
    return sub


def _ols_bartlett_hac_calendar(
    years: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    max_lag: int,
) -> tuple[float, float, float]:
    """OLS slope, Bartlett-kernel HAC standard error, and two-sided Student-t(N-2) p-value.

    Autocovariances are matched by exact calendar-year distance `|years[i] - years[j]| == lag`
    so masked/omitted years (e.g., 2020-2022 COVID or 2008-2010 GFC) never collapse non-adjacent
    years into false adjacent lags. Uses finite-sample degrees-of-freedom factor `N / (N - 2)`.
    """
    n = len(y)
    k_params = 2
    design = np.column_stack([np.ones(n), x])
    xtx_inv = np.linalg.inv(design.T @ design)
    beta = xtx_inv @ (design.T @ y)
    resid = y - design @ beta
    scores = design * resid[:, None]

    meat = scores.T @ scores
    for lag in range(1, max_lag + 1):
        weight = 1.0 - (lag / (max_lag + 1.0))
        for i in range(n):
            for j in range(i):
                if int(abs(years[i] - years[j])) == lag:
                    meat += weight * (np.outer(scores[i], scores[j]) + np.outer(scores[j], scores[i]))

    meat *= n / (n - k_params)
    cov = xtx_inv @ meat @ xtx_inv
    se_slope = float(np.sqrt(cov[1, 1]))
    t_stat = float(beta[1] / se_slope)
    p_val = float(2.0 * stats.t.sf(abs(t_stat), df=n - k_params))
    return float(beta[1]), se_slope, p_val


def _holm_bonferroni(p_values: pd.Series) -> pd.Series:
    """Compute Holm-Bonferroni family-wise error rate adjusted p-values."""
    valid = p_values.dropna()
    m = len(valid)
    if m == 0:
        return p_values.copy()
    order = valid.sort_values().index
    adj = pd.Series(np.nan, index=p_values.index, dtype="float64")
    running_max = 0.0
    for rank, idx in enumerate(order):
        raw_adj = float(valid.loc[idx]) * (m - rank)
        running_max = min(1.0, max(running_max, raw_adj))
        adj.loc[idx] = running_max
    return adj


def analyze_migration_macro_lags(panel: pd.DataFrame) -> pd.DataFrame:
    """Evaluate exploratory bivariate lag associations (k=0..3) with calendar-spaced HAC and GFC sensitivity."""
    demo = pd.read_parquet(PROCESSED_DIR / "eurostat_demo_balance.parquet")
    es_demo = (
        demo[(demo["geo_code"] == "ES") & (demo["indicator"].isin(["CNMIGRAT", "AVG"]))]
        .pivot(index="year", columns="indicator", values="value")
        .sort_index()
        .reset_index()
    )
    es_demo["net_mig_rate_pct"] = (es_demo["CNMIGRAT"] / es_demo["AVG"]) * 100.0
    for k in (0, 1, 2, 3):
        es_demo[f"mig_lag_{k}"] = es_demo["net_mig_rate_pct"].shift(k)
        mig_no_covid = es_demo["net_mig_rate_pct"].where(~es_demo["year"].isin([2020, 2021]), np.nan)
        es_demo[f"mig_nocovid_lag_{k}"] = mig_no_covid.shift(k)

    es = panel[(panel["geo_code"] == "ES") & (panel["year"].between(1995, 2025))].sort_values("year").copy()
    es["d_gdp_pc_pct"] = np.log(es["gdp_pc_clv20_eur"] / es["gdp_pc_clv20_eur"].shift(1)) * 100.0
    es["d_emp_rate_pct"] = np.log(es["emp_to_pop_ratio"] / es["emp_to_pop_ratio"].shift(1)) * 100.0
    es["d_prod_hour_pct"] = (
        np.log(es["gdp_per_hour_clv20_eur"] / es["gdp_per_hour_clv20_eur"].shift(1)) * 100.0
    )
    es = es[es["year"] >= 1996].merge(es_demo, on="year", how="left")

    specs = [
        ("1996-2025 (All years)", [], False),
        ("1996-2025 (Excl. 2020-2022 COVID)", [2020, 2021, 2022], True),
        ("1996-2025 (Excl. COVID 2020-22 & GFC 2008-10)", [2008, 2009, 2010, 2020, 2021, 2022], True),
    ]

    rows: list[dict[str, object]] = []
    for sample_label, masked_outcome_years, mask_covid_mig in specs:
        df_s = es.copy()
        if masked_outcome_years:
            df_s.loc[
                df_s["year"].isin(masked_outcome_years),
                ["d_gdp_pc_pct", "d_emp_rate_pct", "d_prod_hour_pct"],
            ] = np.nan

        for lag_k in (0, 1, 2, 3):
            x_col = f"mig_nocovid_lag_{lag_k}" if mask_covid_mig else f"mig_lag_{lag_k}"
            for target_col, target_name in [
                ("d_emp_rate_pct", "Employed/resident growth"),
                ("d_gdp_pc_pct", "Real GDP per capita growth"),
                ("d_prod_hour_pct", "Real hourly productivity growth"),
            ]:
                valid = df_s[["year", x_col, target_col]].dropna().sort_values("year")
                n_obs = len(valid)
                if n_obs >= 6:
                    yrs_arr = valid["year"].to_numpy(dtype=int)
                    x_arr = valid[x_col].to_numpy(dtype=float)
                    y_arr = valid[target_col].to_numpy(dtype=float)
                    r_val, p_iid = stats.pearsonr(x_arr, y_arr)
                    slope, _, p_hac1 = _ols_bartlett_hac_calendar(yrs_arr, x_arr, y_arr, max_lag=1)
                    _, _, p_hac2 = _ols_bartlett_hac_calendar(yrs_arr, x_arr, y_arr, max_lag=2)
                    _, _, p_hac3 = _ols_bartlett_hac_calendar(yrs_arr, x_arr, y_arr, max_lag=3)
                    _, _, p_hac4 = _ols_bartlett_hac_calendar(yrs_arr, x_arr, y_arr, max_lag=4)
                else:
                    r_val = p_iid = slope = p_hac1 = p_hac2 = p_hac3 = p_hac4 = np.nan

                rows.append(
                    {
                        "sample": sample_label,
                        "lag_years_k": lag_k,
                        "outcome": target_name,
                        "n_obs": n_obs,
                        "pearson_r": float(r_val),
                        "ols_slope_beta": float(slope),
                        "p_value_iid": float(p_iid),
                        "p_hac_lag1": float(p_hac1),
                        "p_hac_lag2": float(p_hac2),
                        "p_hac_lag3": float(p_hac3),
                        "p_hac_lag4": float(p_hac4),
                    }
                )

    lag_df = pd.DataFrame(rows)
    # Holm-Bonferroni adjustment across the primary 24-test exploratory grid (All years + Excl. COVID)
    primary_mask = lag_df["sample"].isin(["1996-2025 (All years)", "1996-2025 (Excl. 2020-2022 COVID)"])
    lag_df["p_holm_24tests_iid"] = np.nan
    lag_df["p_holm_24tests_hac2"] = np.nan
    lag_df.loc[primary_mask, "p_holm_24tests_iid"] = _holm_bonferroni(lag_df.loc[primary_mask, "p_value_iid"])
    lag_df.loc[primary_mask, "p_holm_24tests_hac2"] = _holm_bonferroni(lag_df.loc[primary_mask, "p_hac_lag2"])

    lag_df.to_csv(PROCESSED_DIR / "summary_lag_correlations.csv", index=False)
    print("\n=== EXPLORATORY LAG ASSOCIATIONS WITH CALENDAR-SPACED BARTLETT HAC & GFC EXCLUSION ===")
    print(
        lag_df[
            [
                "sample",
                "lag_years_k",
                "outcome",
                "n_obs",
                "pearson_r",
                "ols_slope_beta",
                "p_value_iid",
                "p_hac_lag1",
                "p_hac_lag2",
                "p_hac_lag3",
                "p_hac_lag4",
                "p_holm_24tests_iid",
            ]
        ].to_string(index=False)
    )
    return lag_df


def main() -> None:
    panel = pd.read_parquet(PROCESSED_DIR / "eurostat_macro_panel.parquet")
    compute_regime_decomposition(panel)
    compute_productivity_window_sensitivity(panel)
    compute_denominator_sensitivity(panel)
    export_indexed_trajectories(panel)
    analyze_migration_macro_lags(panel)


if __name__ == "__main__":
    main()
