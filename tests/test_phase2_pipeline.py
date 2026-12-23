"""End-to-end integrity tests for Phase 2 (referee-revised) labor, shift-share, capital, and wage pipelines."""

import numpy as np
import pandas as pd

from src.config import (
    FIGURES_EN_DIR,
    FIGURES_ES_DIR,
    PROCESSED_DIR,
    REPORT_EN_DIR,
    REPORT_ES_DIR,
)


def test_phase2_processed_datasets_exist_and_nonempty() -> None:
    expected_files = [
        "eurostat_lfs_by_cob.parquet",
        "eurostat_lfs_age_sex_strata.parquet",
        "eurostat_overqualification_by_cob.parquet",
        "eurostat_education_by_cob.parquet",
        "eurostat_hicp_annual.parquet",
        "ine_epa_employed_breakdowns.parquet",
        "ine_epa_contract_subtypes.parquet",
        "ine_epa_mean_wages_by_origin.parquet",
        "ine_epa_wage_deciles_by_cob.parquet",
        "ine_eaes_wage_percentiles.parquet",
        "eurostat_nace_a10_sectoral.parquet",
        "eurostat_gfcf_by_asset.parquet",
        "eurostat_net_capital_stocks.parquet",
        "ine_capital_stocks_69074.parquet",
    ]
    for fname in expected_files:
        path = PROCESSED_DIR / fname
        assert path.exists(), f"Missing processed Phase 2 file: {fname}"
        df = pd.read_parquet(path)
        assert len(df) > 100, f"Unexpectedly small dataset {fname}: {len(df)} rows"

    nace = pd.read_parquet(PROCESSED_DIR / "eurostat_nace_a10_sectoral.parquet")
    assert "D11_CP_MEUR" in set(nace["metric_id"].unique()), "Missing D11 wages ex-employer SSC"


def test_age_sex_standardization_and_contracts_exported() -> None:
    std = pd.read_csv(PROCESSED_DIR / "summary_lfs_age_sex_standardized.csv")
    es_emp = std[(std["geo_code"] == "ES") & (std["year"] == 2025) & (std["indicator"] == "EMPLOYMENT_RATE_PCT")].iloc[0]
    es_act = std[(std["geo_code"] == "ES") & (std["year"] == 2025) & (std["indicator"] == "ACTIVITY_RATE_PCT")].iloc[0]
    assert int(es_emp["n_cells_used"]) == 20
    assert np.isclose(es_emp["covered_weight_pct"], 100.0, atol=1e-6)
    assert np.isclose(
        es_emp["recon_unadj_gap_pp"],
        es_emp["age_sex_composition_effect_pp"] + es_emp["within_cell_rate_effect_pp"],
        atol=1e-6,
    )
    assert es_act["published_unadj_gap_pp"] > 0 and es_act["std_for_minus_nat_pp"] < 0
    assert np.isclose(es_emp["std_for_minus_nat_pp"], -4.95, atol=0.1)

    fd = pd.read_csv(PROCESSED_DIR / "summary_epa_fijos_discontinuos.csv")
    ann_disc = fd[
        (fd["period_type"] == "ANNUAL_AVG")
        & (fd["contract_type_code"] == "INDEFINITE_DISCONTINUOUS")
        & (fd["unit"] == "THS_PER")
    ].set_index("year")["value"]
    assert float(ann_disc.loc[2025]) > float(ann_disc.loc[2019]) * 1.7


def test_shift_share_sensitivity_catchup_and_ols_verified() -> None:
    ss = pd.read_csv(PROCESSED_DIR / "summary_nace_shift_share.csv")
    assert set(ss["scope"].unique()) == {"ALL_A10", "EX_REAL_ESTATE_L"}
    all10 = ss[ss["scope"] == "ALL_A10"]
    assert np.allclose(
        all10["ann_official_b1g_prod_pct"],
        all10["ann_within_sector_pct"] + all10["ann_total_reallocation_pct"] + all10["ann_chain_nonadditivity_resid_pct"],
        atol=1e-7,
    )

    sens = pd.read_csv(PROCESSED_DIR / "summary_nace_shift_share_sensitivity.csv")
    assert set(sens["method"].unique()) == {"ENDPOINT_LASPEYRES", "SYMMETRIC_MIDPOINT", "ANNUAL_PYP_CHAIN"}
    es_sens = sens[sens["geo_code"] == "ES"]
    w1_r = es_sens[es_sens["window"].str.startswith("1998-2007")]["ann_reallocation_pp_yr"]
    w2_r = es_sens[es_sens["window"].str.startswith("2019-2025")]["ann_reallocation_pp_yr"]
    assert (w1_r < 0).all() and (w2_r > 0).all()

    catch = pd.read_csv(PROCESSED_DIR / "summary_productivity_catchup_decomposition.csv")
    c19 = catch[catch["compare_window"].str.startswith("2019-2025")].iloc[0]
    assert np.isclose(c19["ea20_decel_share_pct"], 69.36, atol=0.2)
    assert np.isclose(c19["spain_accel_share_pct"] + c19["ea20_decel_share_pct"], 100.0, atol=1e-6)

    ind = pd.read_csv(PROCESSED_DIR / "summary_spain_shift_share_by_industry.csv")
    f_w1 = ind[(ind["window"] == "1998-2007") & (ind["nace_r2"] == "F")].iloc[0]
    be_w1 = ind[(ind["window"] == "1998-2007") & (ind["nace_r2"] == "B-E")].iloc[0]
    assert np.isclose(f_w1["share_of_total_dynamic_pct"], 28.6, atol=0.3)
    assert np.isclose(be_w1["share_of_total_dynamic_pct"], 27.2, atol=0.3)

    ols = pd.read_csv(PROCESSED_DIR / "summary_sectoral_hours_wage_ols.csv").set_index("spec")
    u10 = ols.loc["ALL_10_UNWEIGHTED"]
    assert np.isclose(u10["slope"], -0.0564, atol=0.001)
    assert np.isclose(u10["pearson_r"], -0.496, atol=0.005)
    assert u10["slope"] < 0


def test_capital_chain_validation_kitagawa_and_smi() -> None:
    cap = pd.read_csv(PROCESSED_DIR / "summary_capital_chain_validation.csv")
    c19 = cap[(cap["metric_family"] == "NONRES_NET_CAPITAL_PER_HR") & (cap["window"] == "2019-2024")].iloc[0]
    for col in ("sum_clv20_per_hr_pct", "n11n_minus_n111n_per_hr_pct", "ine_pyp_chained_per_hr_pct"):
        assert -2.5 <= float(c19[col]) <= -2.2, f"Unexpected 2019-24 capital/hr in {col}: {c19[col]}"

    kit = pd.read_csv(PROCESSED_DIR / "summary_kitagawa_real_wage_decomposition.csv")
    assert np.allclose(
        kit["delta_total_real_wage_eur25"],
        kit["within_native_contrib_eur25"] + kit["within_foreign_contrib_eur25"] + kit["composition_batting_avg_eur25"],
        atol=1e-6,
    )
    assert np.allclose(
        kit["ft_delta_total_real_wage_eur25"],
        kit["ft_within_native_contrib_eur25"]
        + kit["ft_within_foreign_contrib_eur25"]
        + kit["ft_composition_batting_avg_eur25"],
        atol=1e-6,
    )

    smi = pd.read_csv(PROCESSED_DIR / "summary_smi_and_eaes_sensitivity.csv").set_index("window")
    assert np.isclose(smi.loc["2019-2024", "smi_nom_pct"], 26.0, atol=0.1)
    assert np.isclose(smi.loc["2019-2024", "smi_real_hicp_pct"], 6.52, atol=0.1)

    w_sex = pd.read_csv(PROCESSED_DIR / "summary_epa_real_wages_by_sex.csv")
    assert {"T", "M", "F"}.issubset(set(w_sex["sex"].unique()))


def test_phase2_bilingual_figures_and_reports_free_of_retracted_claims() -> None:
    stems = [
        "fig06_lfs_participation_and_precarity",
        "fig07_occupational_ladder_and_education",
        "fig08_sectoral_shift_share_wave1_vs_wave2",
        "fig09_capital_dilution_and_housing_investment",
        "fig10_price_of_labor_macro_and_sectoral",
        "fig11_wage_distribution_composition_and_selection",
        "fig12_age_sex_std_overqual_and_discontinuous",
    ]
    for stem in stems:
        for folder in (FIGURES_EN_DIR, FIGURES_ES_DIR):
            for ext in ("png", "svg"):
                p = folder / f"{stem}.{ext}"
                assert p.exists() and p.stat().st_size > 10_000, f"Missing or empty figure: {p}"

    en_txt = (REPORT_EN_DIR / "02_labor_sectors_capital.md").read_text(encoding="utf-8")
    es_txt = (REPORT_ES_DIR / "02_trabajo_sectores_capital.md").read_text(encoding="utf-8")

    for req_en in ("86.7%", "69.4%", "151.723B", "−0.056", "−0.496", "6.52%", "44.0%", "D11", "fig12_"):
        assert req_en in en_txt, f"Missing '{req_en}' in EN Phase 2 report"
    for req_es in ("86,7 %", "69,4 %", "151,723", "−0,056", "−0,496", "6,52 %", "44,0 %", "D11", "fig12_"):
        assert req_es in es_txt, f"Missing '{req_es}' in ES Phase 2 report"

    forbidden_claims = [
        "No negative cross-sector",
        "Sin pendiente negativa",
        "97%",
        "97 %",
        "138.8",
        "138,8",
        "could not legally depress",
        "no puede legalmente hundir",
        "reject the naive claim",
        "refutan la versión simple",
        "Simpson's Paradox",
        "Paradoja de Simpson",
        "after age standardization",
    ]
    for bad in forbidden_claims:
        assert bad not in en_txt and bad not in es_txt, f"Retracted claim '{bad}' still present in Phase 2 report!"
