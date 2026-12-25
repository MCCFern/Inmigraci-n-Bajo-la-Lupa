"""Verification tests for P1 comparative-literature empirical extensions."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import PROCESSED_DIR, RAW_DIR


def test_p1_raw_files_and_sidecars_valid() -> None:
    expected = [
        "eurostat_regional_lfst_r_lfe2emprc.json",
        "eurostat_regional_lfst_r_lfp2actrc.json",
        "eurostat_lfso_21educ03.json",
        "eurostat_lfso_21educ05.json",
    ]
    for fname in expected:
        raw_p = RAW_DIR / fname
        meta_p = RAW_DIR / f"{Path(fname).stem}_meta.json"
        assert raw_p.exists() and raw_p.stat().st_size > 1_000, f"Missing raw file {fname}"
        assert meta_p.exists(), f"Missing sidecar {meta_p.name}"
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        actual_sha = hashlib.sha256(raw_p.read_bytes()).hexdigest()
        assert meta["sha256"] == actual_sha, f"SHA-256 mismatch for {fname}"


def test_p1_processed_parquets_and_summaries_exist() -> None:
    parquets = [
        "eurostat_regional_lfs_cob.parquet",
        "eurostat_lfso_21educ_recognition.parquet",
        "eurostat_lfso_21educ_skill_change.parquet",
    ]
    csvs = [
        "summary_p1_h11_cob_vs_cit_iv.csv",
        "summary_p1_cno11_task_gender_crosswalk.csv",
        "summary_p1_lfso21_credentials_and_downgrading.csv",
    ]
    for f in parquets:
        p = PROCESSED_DIR / f
        assert p.exists() and len(pd.read_parquet(p)) > 50, f"Invalid parquet {f}"
    for f in csvs:
        p = PROCESSED_DIR / f
        assert p.exists() and len(pd.read_csv(p)) > 20, f"Invalid summary CSV {f}"


def test_p1_h11_cob_vs_cit_reconciles_with_phase3() -> None:
    p1 = pd.read_csv(PROCESSED_DIR / "summary_p1_h11_cob_vs_cit_iv.csv")
    p3 = pd.read_csv(PROCESSED_DIR / "summary_panel_fe_and_iv_models.csv")

    assert set(p1["origin_basis"].unique()) == {"country_of_birth", "citizenship"}
    assert {"SPEC1_POOLED_OLS", "SPEC2_TWFE", "SPEC4_SHIFT_SHARE_2SLS", "SPEC5_TWFE_2SLS"}.issubset(
        set(p1["spec"].unique())
    )

    # Reconcile citizenship STACKED_REGIMES estimates identically against Phase 3 table
    for out_id in ("EMP_RATE_15_64_NAT_CIT", "EMP_RATE_25_54_NAT_CIT", "ACT_RATE_15_64_NAT_CIT"):
        p3_id = out_id.replace("_CIT", "_LFS")
        for spec in ("SPEC1_POOLED_OLS", "SPEC2_TWFE", "SPEC4_SHIFT_SHARE_2SLS", "SPEC5_TWFE_2SLS"):
            r1 = p1[(p1["outcome_id"] == out_id) & (p1["sample"] == "STACKED_REGIMES") & (p1["spec"] == spec)]
            r3 = p3[(p3["outcome_id"] == p3_id) & (p3["sample"] == "STACKED_REGIMES") & (p3["spec"] == spec)]
            assert len(r1) == 1 and len(r3) == 1, f"Missing pair for {out_id}/{spec}"
            assert np.isclose(float(r1["beta"].iloc[0]), float(r3["beta"].iloc[0]), atol=1e-6)
            assert np.isclose(float(r1["se_cr1"].iloc[0]), float(r3["se_cr1"].iloc[0]), atol=1e-6)
            if "2SLS" in spec:
                assert np.isclose(
                    float(r1["first_stage_eff_f"].iloc[0]),
                    float(r3["first_stage_eff_f"].iloc[0]),
                    atol=1e-6,
                )


def test_p1_cno11_task_gender_crosswalk_reconciles() -> None:
    df = pd.read_csv(PROCESSED_DIR / "summary_p1_cno11_task_gender_crosswalk.csv")
    tiers = [
        "ABSTRACT_COGNITIVE_INTERACTIVE",
        "ROUTINE_CLERICAL_ADMIN",
        "INTERACTIVE_PERSONAL_SERVICES",
        "SKILLED_MANUAL_CRAFT_OPERATORS",
        "ELEMENTARY_MANUAL",
        "MILITARY",
    ]
    for (win, sx, og), grp in df.groupby(["window", "sex", "origin_group"]):
        tier_sum_end = grp[grp["task_tier"].isin(tiers)]["end_ths"].sum()
        tot_end = float(grp[grp["task_tier"] == "TOTAL"]["end_ths"].iloc[0])
        assert abs(tier_sum_end - tot_end) < 0.5, f"Tier sum mismatch {win}/{sx}/{og}: {tier_sum_end} vs {tot_end}"

    # Check M + F == T within rounding tolerance
    tot_rows = df[df["task_tier"] == "TOTAL"].pivot_table(
        index=["window", "origin_group"], columns="sex", values="end_ths"
    )
    assert ((tot_rows["M"] + tot_rows["F"] - tot_rows["T"]).abs() < 0.5).all()


def test_p1_lfso21_bounds_and_prior_worker_math() -> None:
    df = pd.read_csv(PROCESSED_DIR / "summary_p1_lfso21_credentials_and_downgrading.csv")
    expected_geos = {"ES", "EU27_2020", "DE", "FR", "IT", "PT"}
    assert expected_geos.issubset(set(df["geo_code"].unique()))

    valid_pct = df["share_pct"].dropna()
    assert (valid_pct >= -1e-6).all() and (valid_pct <= 100.0 + 1e-6).all()

    valid_pw = df["share_prior_workers_pct"].dropna()
    assert (valid_pw >= -1e-6).all() and (valid_pw <= 100.0 + 1e-6).all()

    # Check INCR + SAME + DECR == 100% among prior workers whenever all 3 populated
    sk = df[
        (df["module_table"] == "lfso_21educ05")
        & (df["age"] == "Y15-64")
        & (df["origin_group"] == "FOR")
        & (df["category_code"].isin(["INCR", "SAME", "DECR"]))
    ]
    for (geo, isced), grp in sk.groupby(["geo_code", "isced11"]):
        if grp["share_prior_workers_pct"].notna().all():
            assert np.isclose(grp["share_prior_workers_pct"].sum(), 100.0, atol=1e-4), (
                f"Prior worker shares do not sum to 100 for {geo}/{isced}"
            )
