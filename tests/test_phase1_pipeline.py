"""End-to-end integrity tests for Phase 1 processed datasets, identities, HAC inference, and figures."""

import numpy as np
import pandas as pd

from src.config import (
    FIGURES_EN_DIR,
    FIGURES_ES_DIR,
    PROCESSED_DIR,
    RAW_DIR,
    REPORT_EN_DIR,
    REPORT_ES_DIR,
)


def test_raw_files_have_metadata_sidecars() -> None:
    raw_data_files = [
        p
        for p in RAW_DIR.iterdir()
        if p.is_file() and p.name != ".gitkeep" and not p.name.endswith("_meta.json")
    ]
    assert len(raw_data_files) >= 13, f"Expected >=13 raw payloads, found {len(raw_data_files)}"
    for raw_file in raw_data_files:
        meta = raw_file.with_name(f"{raw_file.stem}_meta.json")
        assert meta.exists(), f"Missing metadata sidecar for {raw_file.name}"


def test_macro_log_decomposition_identity_is_exact() -> None:
    decomp = pd.read_csv(PROCESSED_DIR / "summary_macro_decomposition.csv")
    assert not decomp.empty
    reconstructed_gdp = (
        decomp["ann_pop_scale_log_pct"]
        + decomp["ann_emp_rate_log_pct"]
        + decomp["ann_hours_per_worker_log_pct"]
        + decomp["ann_hourly_prod_log_pct"]
    )
    assert np.allclose(decomp["ann_real_gdp_log_pct"], reconstructed_gdp, atol=1e-7)
    reconstructed_pc = decomp["ann_real_gdp_log_pct"] - decomp["ann_pop_scale_log_pct"]
    assert np.allclose(decomp["ann_real_gdp_pc_log_pct"], reconstructed_pc, atol=1e-7)
    reconstructed_worker = decomp["ann_hours_per_worker_log_pct"] + decomp["ann_hourly_prod_log_pct"]
    assert np.allclose(decomp["ann_worker_prod_log_pct"], reconstructed_worker, atol=1e-7)


def test_ine_2021_break_flag_and_2x2_consistency() -> None:
    flows = pd.read_parquet(PROCESSED_DIR / "ine_migration_flows_2x2.parquet")
    emcr_2021 = flows[(flows["source_survey"] == "EMCR") & (flows["year"] == 2021)]
    assert not emcr_2021.empty
    assert (emcr_2021["flag"] == "b").all(), "All 2021 EMCR rows must carry the 'b' methodological break flag"


def test_bilingual_figures_rendered() -> None:
    stems = [
        "fig01_demographic_transition_1960_2025",
        "fig02_origin_blindspot_and_working_age",
        "fig03_aggregate_vs_percapita_trajectories",
        "fig04_macro_growth_decomposition_regimes",
        "fig05_robustness_windows_and_dependency",
    ]
    for stem in stems:
        for folder in (FIGURES_EN_DIR, FIGURES_ES_DIR):
            for ext in ("png", "svg"):
                path = folder / f"{stem}.{ext}"
                assert path.exists() and path.stat().st_size > 10_000, f"Missing or empty figure: {path}"


def test_working_age_partition_is_exact() -> None:
    wa = pd.read_csv(PROCESSED_DIR / "summary_working_age_counterfactual.csv")
    assert not wa.empty
    summed = wa["contrib_native_pp"] + wa["contrib_foreign_pp"] + wa["contrib_unknown_pp"]
    # Individual member states hold to <0.01 pp; EU27_2020 has a 0.0004 pp Eurostat rounding residual
    assert np.allclose(wa["pct_change_total"], summed, atol=1e-2)


def test_hac_inference_and_gfc_sensitivity_exported() -> None:
    lags = pd.read_csv(PROCESSED_DIR / "summary_lag_correlations.csv")
    required_cols = {
        "ols_slope_beta",
        "p_value_iid",
        "p_hac_lag1",
        "p_hac_lag2",
        "p_hac_lag3",
        "p_hac_lag4",
        "p_holm_24tests_iid",
    }
    assert required_cols.issubset(lags.columns)

    # Verify k=0 hourly productivity excluding COVID reproduces Bartlett-HAC bandwidth sensitivity
    row_k0 = lags[
        (lags["sample"] == "1996-2025 (Excl. 2020-2022 COVID)")
        & (lags["lag_years_k"] == 0)
        & (lags["outcome"] == "Real hourly productivity growth")
    ].iloc[0]
    assert np.isclose(row_k0["p_hac_lag1"], 0.0461, atol=1e-3)
    assert np.isclose(row_k0["p_hac_lag3"], 0.0700, atol=1e-3)
    assert np.isclose(row_k0["p_holm_24tests_iid"], 1.0, atol=1e-6)

    # Verify k=3 GFC 2008-2010 exclusion collapses r from +0.295 to +0.065
    row_gfc = lags[
        (lags["sample"] == "1996-2025 (Excl. COVID 2020-22 & GFC 2008-10)")
        & (lags["lag_years_k"] == 3)
        & (lags["outcome"] == "Real hourly productivity growth")
    ].iloc[0]
    assert np.isclose(row_gfc["pearson_r"], 0.0648, atol=1e-3)


def test_demographic_reconciliation_and_dependency_tables() -> None:
    recon = pd.read_csv(PROCESSED_DIR / "summary_spain_2022_2025_reconciliation.csv").set_index("measure_id")
    cnmig = recon.loc["eurostat_cnmigrat_with_stat_adj", "persons"]
    nat = recon.loc["eurostat_natural_change_natgrow", "persons"]
    grow = recon.loc["eurostat_actual_pop_increase_grow", "persons"]
    assert np.isclose(cnmig + nat, grow, atol=1.0)

    dep = pd.read_csv(PROCESSED_DIR / "summary_age_dependency.csv")
    es19 = dep[(dep["geo_code"] == "ES") & (dep["year"] == 2019)].iloc[0]
    es25 = dep[(dep["geo_code"] == "ES") & (dep["year"] == 2025)].iloc[0]
    assert es25["old_age_dependency_per_100"] > es19["old_age_dependency_per_100"]


def test_reports_free_of_removed_unsupported_claims() -> None:
    en_text = (REPORT_EN_DIR / "01_macro_demography.md").read_text(encoding="utf-8")
    es_text = (REPORT_ES_DIR / "01_macro_demografia.md").read_text(encoding="utf-8")
    for forbidden in ("p > 0.15", "p > 0,15", "mayoritariamente", "población en edad activa"):
        assert forbidden not in en_text, f"Found removed claim {forbidden!r} in EN report"
        assert forbidden not in es_text, f"Found removed claim {forbidden!r} in ES report"
