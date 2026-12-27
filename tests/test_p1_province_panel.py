"""Verification tests for the 50-province (NUTS-3) H11 sensitivity panel."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    EUROSTAT_NUTS3_TO_PROVINCE,
    PROCESSED_DIR,
    RAW_DIR,
    SPAIN_50_PROVINCE_CODES,
    SPAIN_PROVINCE_NAMES,
)


def test_province_mappings_complete() -> None:
    assert len(SPAIN_50_PROVINCE_CODES) == 50
    assert set(SPAIN_PROVINCE_NAMES.keys()) == {"ES", *[f"{i:02d}" for i in range(1, 53)]}
    assert len(EUROSTAT_NUTS3_TO_PROVINCE) == 59
    assert set(EUROSTAT_NUTS3_TO_PROVINCE.values()) == {f"{i:02d}" for i in range(1, 53)}


def test_province_raw_files_and_sidecars_valid() -> None:
    expected = [
        "ine_56949.csv",
        "ine_65349.csv",
        "ine_59058.csv",
        "ine_59005.csv",
        "eurostat_nuts3_nama_10r_3gva.json",
        "eurostat_nuts3_nama_10r_3empers.json",
    ]
    for fname in expected:
        raw_p = RAW_DIR / fname
        meta_p = RAW_DIR / f"{Path(fname).stem}_meta.json"
        assert raw_p.exists() and raw_p.stat().st_size > 1_000, f"Missing raw file {fname}"
        assert meta_p.exists(), f"Missing sidecar {meta_p.name}"
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        assert meta["sha256"] == hashlib.sha256(raw_p.read_bytes()).hexdigest(), f"SHA-256 mismatch for {fname}"


def test_2002_provincial_enclave_shares_sum_to_one() -> None:
    orig = pd.read_parquet(PROCESSED_DIR / "ine_provincial_origin_groups.parquet")
    part = orig[orig["is_enclave_partition"] & (orig["prov_code"] != "ES") & (orig["year"] == 2002)]
    nat = part.groupby("origin_code")["value"].transform("sum")
    part = part.assign(share=part["value"] / nat)
    sums = part.groupby("origin_code")["share"].sum()
    assert len(sums) == 7
    assert np.allclose(sums.to_numpy(), 1.0, atol=1e-8)


def test_province_iv_models_and_diagnostics_valid() -> None:
    mod = pd.read_csv(PROCESSED_DIR / "summary_p1_province_iv_models.csv")
    diag = pd.read_csv(PROCESSED_DIR / "summary_p1_province_iv_diagnostics.csv")

    # Stacked EPA: 50 clusters, 200 obs; Annual ex-COVID EPA: 50 clusters, 950 obs
    emp_st = mod[(mod["outcome_id"] == "EPA_EMP_RATE_16PLUS") & (mod["sample"] == "STACKED_REGIMES") & (mod["spec"] == "SPEC5_TWFE_2SLS")]
    assert len(emp_st) == 1 and int(emp_st["n_clusters"].iloc[0]) == 50 and int(emp_st["n_obs"].iloc[0]) == 200
    emp_ann = mod[(mod["outcome_id"] == "EPA_EMP_RATE_16PLUS") & (mod["sample"] == "ANNUAL_EX_COVID") & (mod["spec"] == "SPEC5_TWFE_2SLS")]
    assert len(emp_ann) == 1 and int(emp_ann["n_clusters"].iloc[0]) == 50 and int(emp_ann["n_obs"].iloc[0]) == 950

    # GVA/worker (NUTS-2 deflated & nominal, 2002-2023): 50 clusters, 200 stacked, 900 annual ex-COVID
    for oid in ("REAL_GVA_PER_WORKER_NUTS2_DEFL", "NOMINAL_GVA_PER_WORKER"):
        g_st = mod[(mod["outcome_id"] == oid) & (mod["sample"] == "STACKED_REGIMES") & (mod["spec"] == "SPEC5_TWFE_2SLS")]
        assert len(g_st) == 1 and int(g_st["n_clusters"].iloc[0]) == 50 and int(g_st["n_obs"].iloc[0]) == 200
        g_ann = mod[(mod["outcome_id"] == oid) & (mod["sample"] == "ANNUAL_EX_COVID") & (mod["spec"] == "SPEC5_TWFE_2SLS")]
        assert len(g_ann) == 1 and int(g_ann["n_clusters"].iloc[0]) == 50 and int(g_ann["n_obs"].iloc[0]) == 900

    # IPVA Total: 46 common-regime provinces, 138 stacked obs
    ipva_st = mod[(mod["outcome_id"] == "RENT_IPVA_TOTAL") & (mod["sample"] == "STACKED_REGIMES") & (mod["spec"] == "SPEC5_TWFE_2SLS")]
    assert len(ipva_st) == 1 and int(ipva_st["n_clusters"].iloc[0]) == 46 and int(ipva_st["n_obs"].iloc[0]) == 138

    iv_rows = mod[mod["spec"].str.contains("2SLS")]
    assert iv_rows["beta"].notna().all()
    assert iv_rows["se_cr1"].notna().all()
    assert iv_rows["first_stage_eff_f"].notna().all()
    assert iv_rows["ar_p_zero"].notna().all()

    for fe_spec in ("PERIOD_FE_IV", "TWFE_IV"):
        w = diag[(diag["record_type"] == "COVARIANCE_WEIGHT") & (diag["fe_spec"] == fe_spec)]
        assert len(w) == 4
        assert np.isclose(w["value"].sum(), 100.0, atol=1e-4)
