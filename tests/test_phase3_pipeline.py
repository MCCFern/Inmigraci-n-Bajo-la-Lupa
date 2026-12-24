"""End-to-end integrity and CSV-to-report reconciliation tests for revised Phase 3 deliverables."""

import numpy as np
import pandas as pd

from src.config import (
    FIGURES_EN_DIR,
    FIGURES_ES_DIR,
    PROCESSED_DIR,
    RAW_DIR,
    REPORT_EN_DIR,
    REPORT_ES_DIR,
    SPAIN_NUTS2_NAMES,
)


def _fmt_en(val: float, decimals: int = 3) -> str:
    return f"{val:.{decimals}f}".replace("-", "−")


def _fmt_es(val: float, decimals: int = 3) -> str:
    return f"{val:.{decimals}f}".replace("-", "−").replace(".", ",")


def test_phase3_raw_sidecars_and_processed_tables() -> None:
    expected_parquets = [
        "ine_regional_pop_2x2.parquet",
        "ine_regional_age_cob_jan1.parquet",
        "ine_regional_origin_groups.parquet",
        "ine_regional_households.parquet",
        "ine_regional_migration_flows.parquet",
        "eurostat_regional_demo_tourism.parquet",
        "eurostat_regional_accounts.parquet",
        "regional_labor_and_cre.parquet",
        "ine_regional_eaes_wages.parquet",
        "ine_regional_ipva_rents.parquet",
        "ine_regional_cpi_and_ipv.parquet",
        "ine_regional_housing_supply_tourism_tenure.parquet",
        "ine_census2021_vacancies_and_era.parquet",
        "bde_housing_synthesis.parquet",
        "istac_regional_housing_completions.parquet",
    ]
    for fname in expected_parquets:
        p = PROCESSED_DIR / fname
        assert p.exists(), f"Missing processed Phase 3 file: {fname}"
        df = pd.read_parquet(p)
        assert len(df) > 100, f"Unexpectedly small dataset {fname}: {len(df)} rows"
        assert set(df["geo_code"].unique()).issubset(SPAIN_NUTS2_NAMES), f"Unknown geo_code in {fname}"

    raw_data_files = [
        p
        for p in RAW_DIR.iterdir()
        if p.is_file() and p.name != ".gitkeep" and not p.name.endswith("_meta.json")
    ]
    for raw_file in raw_data_files:
        meta = raw_file.with_name(f"{raw_file.stem}_meta.json")
        assert meta.exists(), f"Missing metadata sidecar for {raw_file.name}"


def test_istac_reconciles_bde_and_eurostat_lfs_citizenship_present() -> None:
    ist = pd.read_parquet(PROCESSED_DIR / "istac_regional_housing_completions.parquet")
    assert {"A", "M"}.issubset(set(ist["freq"].unique()))
    assert {"O", "P"}.issubset(set(ist["flag"].unique()))

    bde = pd.read_parquet(PROCESSED_DIR / "bde_housing_synthesis.parquet")
    bde_st = bde[(bde["series_alias"] == "SI_1_5.17") & (bde["year"].between(2020, 2025))].groupby("year")["value"].sum()
    ist_st = (
        ist[
            (ist["freq"] == "A")
            & (ist["geo_code"] == "ES")
            & (ist["metric_code"] == "STARTS_TOTAL")
            & (ist["year"].between(2020, 2025))
        ]
        .set_index("year")["value"]
    )
    assert np.allclose(ist_st.sort_index().to_numpy(), bde_st.sort_index().to_numpy(), atol=1e-6)

    lab = pd.read_parquet(PROCESSED_DIR / "regional_labor_and_cre.parquet")
    for tbl in ("lfst_r_lfe2emprtn", "lfst_r_lfp2actrtn"):
        sub = lab[lab["source_table"] == tbl]
        assert not sub.empty
        assert {"Y15-64__TOTAL", "Y15-64__NAT", "Y15-64__FOR", "Y25-54__NAT"}.issubset(set(sub["group_dim"].unique()))


def test_enclave_partition_iv_weights_loro_and_twfe_iv() -> None:
    orig = pd.read_parquet(PROCESSED_DIR / "ine_regional_origin_groups.parquet")
    part_sum = (
        orig[orig["is_enclave_partition"]]
        .groupby(["geo_code", "year"], as_index=False)["value"]
        .sum()
        .rename(columns={"value": "enclave_sum"})
    )
    for_tot = (
        orig[orig["origin_code"] == "FOREIGN_TOTAL"][["geo_code", "year", "value"]]
        .rename(columns={"value": "foreign_total"})
    )
    chk = part_sum.merge(for_tot, on=["geo_code", "year"], how="inner")
    assert (chk["enclave_sum"] - chk["foreign_total"]).abs().max() <= 5.0

    # Guard against unscaled LOO bug & confirm JRS-2018 serial correlation
    diag = pd.read_csv(PROCESSED_DIR / "summary_shift_share_iv_diagnostics.csv").set_index("geo_code")
    assert diag.loc["ES30", "z_pred_2002_2007"] > 2.30
    assert np.isclose(diag["jrs_corr_z_w1_w2"].iloc[0], 0.920, atol=0.01)

    # Verify omega_t covariance weights & Wave 1 dominance + sign flip when Wave 1 excluded
    loro = pd.read_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv")
    wts = loro[(loro["record_type"] == "COVARIANCE_WEIGHT") & (loro["fe_spec"] == "PERIOD_FE_IV")]
    assert np.isclose(wts["omega_weight_pct"].sum(), 100.0, atol=1e-6)
    w1_pct = float(wts.loc[wts["regime_subset"] == "2002-2007", "omega_weight_pct"].iloc[0])
    assert np.isclose(w1_pct, 78.04, atol=0.1)

    ex_w1_tot = loro[(loro["outcome_id"] == "PROD_TOTAL_CLV20_HR") & (loro["regime_subset"] == "EX_2002_2007")].iloc[0]
    assert ex_w1_tot["beta"] > 0.35

    # Matched TWFE-IV, AR CIs, and Holm-Bonferroni present
    mod = pd.read_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv")
    tw = mod[(mod["sample"] == "STACKED_REGIMES") & (mod["spec"] == "SPEC5_TWFE_2SLS")]
    assert len(tw) >= 8
    assert tw["ar_ci_str"].str.len().gt(5).all()
    assert mod[(mod["sample"] == "STACKED_REGIMES") & (mod["spec"] == "SPEC4_SHIFT_SHARE_2SLS")]["p_holm_main8"].notna().sum() == 8

    # Jackknife covers present CCAA only (15 for IPVA, 17 for others)
    jk = pd.read_csv(PROCESSED_DIR / "summary_panel_jackknife_leave_one_out.csv")
    assert len(jk[(jk["outcome_id"] == "RENT_IPVA_TOTAL") & (jk["spec"] == "SPEC4_SHIFT_SHARE_2SLS")]) == 15
    assert len(jk[(jk["outcome_id"] == "PROD_EX_L_CLV20_HR") & (jk["spec"] == "SPEC5_TWFE_2SLS")]) == 17


def test_annual_shift_share_reconciles_windows_and_lockdown() -> None:
    ss = pd.read_csv(PROCESSED_DIR / "summary_regional_sectoral_shift_share.csv")
    ann = pd.read_csv(PROCESSED_DIR / "summary_regional_shift_share_annual.csv")
    assert np.allclose(ss["mean_ann_total_pct"], ss["mean_ann_within_pp"] + ss["mean_ann_realloc_pp"], atol=1e-7)

    # Reconcile every multi-year window in ss against annual steps for ES & Balearics
    for g in ("ES", "ES53", "ES70", "ES52", "ES62", "ES61"):
        for w_lbl, y0, y1 in [("2000-2007", 2000, 2007), ("2019-2024", 2019, 2024), ("2019-2020_LOCKDOWN", 2019, 2020), ("2022-2024_POST_REOPEN", 2022, 2024)]:
            row_w = ss[(ss["scope"] == "EX_REAL_ESTATE_L") & (ss["geo_code"] == g) & (ss["window"] == w_lbl)].iloc[0]
            steps = ann[(ann["scope"] == "EX_REAL_ESTATE_L") & (ann["geo_code"] == g) & (ann["year_to"].between(y0 + 1, y1))]
            assert len(steps) == (y1 - y0)
            assert np.isclose(row_w["mean_ann_realloc_pp"], steps["realloc_pp"].mean(), atol=1e-7)

    # All 5 coastal regions spike > +1.2 pp in 2019->2020 lockdown and turn < 0 in 2022-2024 post-reopening
    for g in ("ES53", "ES70", "ES62", "ES52", "ES61"):
        lk = float(ss[(ss["scope"] == "EX_REAL_ESTATE_L") & (ss["geo_code"] == g) & (ss["window"] == "2019-2020_LOCKDOWN")]["mean_ann_realloc_pp"].iloc[0])
        pr = float(ss[(ss["scope"] == "EX_REAL_ESTATE_L") & (ss["geo_code"] == g) & (ss["window"] == "2022-2024_POST_REOPEN")]["mean_ann_realloc_pp"].iloc[0])
        assert lk > 1.2
        assert pr < 0.0


def test_h9_h10_robustness_and_matched_scenarios() -> None:
    sup = pd.read_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv").set_index("geo_code")
    assert np.isclose(sup.loc["ES", "comp_to_delta_hh_21_25"], 0.382, atol=0.005)
    assert np.isclose(sup.loc["ES", "new_tx_to_delta_hh_21_25"], 0.483, atol=0.005)
    assert (sup["hh_flag_2025"] == "p").all()

    rob = pd.read_csv(PROCESSED_DIR / "summary_rent_horserace_robustness.csv")
    wald_new = rob[(rob["check_type"] == "WALD_EQUAL_STD_BETA") & (rob["outcome_id"] == "IPVA_NEW_CONTRACT_21_24")].iloc[0]
    assert np.isclose(wald_new["wald_equal_p"], 0.690, atol=0.02)
    assert len(rob[rob["check_type"] == "LOO_REGION_HORSE_RACE"]) == 15

    m10 = pd.read_csv(PROCESSED_DIR / "summary_h10_matched_2021_2024_scenarios.csv")
    es_p50 = m10[(m10["geo_code"] == "ES") & (m10["measure_code"] == "P50")].iloc[0]
    assert np.isclose(es_p50["new_minus_existing_30_pp"], -3.033, atol=0.02)
    assert np.isclose(es_p50["new_minus_existing_40_pp"], -4.061, atol=0.02)


def test_phase3_figures_and_programmatic_report_reconciliation() -> None:
    stems = [
        "fig13_regional_migration_typology_and_naturalization",
        "fig14_regional_simpson_paradox_and_shift_share",
        "fig15_housing_bottleneck_vacancies_and_tourist_stock",
        "fig16_regional_wages_and_rent_adjusted_purchasing_power",
        "fig17_panel_fe_and_shift_share_iv_diagnostics",
        "fig18_iv_regime_stability_and_twfe_iv",
    ]
    for stem in stems:
        for folder in (FIGURES_EN_DIR, FIGURES_ES_DIR):
            for ext in ("png", "svg"):
                p = folder / f"{stem}.{ext}"
                assert p.exists() and p.stat().st_size > 10_000, f"Missing or empty figure: {p}"

    en_txt = (REPORT_EN_DIR / "03_regional_housing_panel.md").read_text(encoding="utf-8")
    es_txt = (REPORT_ES_DIR / "03_panel_regional_vivienda.md").read_text(encoding="utf-8")

    # Dynamically read key values from generated CSVs and verify both reports match!
    mod = pd.read_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv")
    ipc_iv = float(mod[(mod["sample"] == "STACKED_REGIMES") & (mod["outcome_id"] == "RENT_IPC_041") & (mod["spec"] == "SPEC4_SHIFT_SHARE_2SLS")]["beta"].iloc[0])
    sup = pd.read_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv").set_index("geo_code")
    comp_r = float(sup.loc["ES", "comp_to_delta_hh_21_25"])
    m10 = pd.read_csv(PROCESSED_DIR / "summary_h10_matched_2021_2024_scenarios.csv")
    wedge30 = float(m10[(m10["geo_code"] == "ES") & (m10["measure_code"] == "P50")]["new_minus_existing_30_pp"].iloc[0])
    loro = pd.read_csv(PROCESSED_DIR / "summary_iv_regime_weights_and_loro.csv")
    w1_wt = float(loro[(loro["record_type"] == "COVARIANCE_WEIGHT") & (loro["fe_spec"] == "PERIOD_FE_IV") & (loro["regime_subset"] == "2002-2007")]["omega_weight_pct"].iloc[0])

    for tok_en in (_fmt_en(ipc_iv, 3), _fmt_en(comp_r, 3), _fmt_en(wedge30, 2), _fmt_en(w1_wt, 2), "fig18_iv_regime_stability_and_twfe_iv"):
        assert tok_en in en_txt, f"Missing live CSV value '{tok_en}' in EN Phase 3 report"
    for tok_es in (_fmt_es(ipc_iv, 3), _fmt_es(comp_r, 3), _fmt_es(wedge30, 2), _fmt_es(w1_wt, 2), "fig18_iv_regime_stability_and_twfe_iv"):
        assert tok_es in es_txt, f"Missing live CSV value '{tok_es}' in ES Phase 3 report"

    forbidden = [
        "+0.223",
        "+0,223",
        "partially identified",
        "parcialmente identificada",
        "electricity-verified",
        "verificadas por consumo",
        "rent-cap inertia",
        "inercia de rentas",
        "60.0m tourist nights",
        "60,0 m pernoctaciones",
    ]
    for bad in forbidden:
        assert bad not in en_txt.lower() and bad not in es_txt.lower(), f"Found retracted phrase '{bad}' in Phase 3 report!"
