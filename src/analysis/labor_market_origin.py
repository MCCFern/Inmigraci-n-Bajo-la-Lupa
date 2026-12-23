"""Phase 2 Labor Market, Occupation, Education, & Price-of-Labor Micro Decompositions (H3, H4, H7-Micro).

Inputs (`data/processed/`):
- `eurostat_lfs_by_cob.parquet` (EU-LFS activity, employment, unemployment, temp, part-time by country of birth)
- `eurostat_lfs_age_sex_strata.parquet` (20-cell 5-year age x sex EU-LFS rates & `migr_pop3ctb` Jan-1 pop weights)
- `eurostat_overqualification_by_cob.parquet` (`lfsa_eoqgac` tertiary overqualification by country of birth)
- `eurostat_education_by_cob.parquet` (`edat_lfs_9912` ISCED attainment by country of birth)
- `eurostat_hicp_annual.parquet` (`prc_hicp_aind` all-items HICP annual average index)
- `ine_epa_employed_breakdowns.parquet` (INE `65137` CNO-11, `65127` sector, `65114` education by 8-group citizenship)
- `ine_epa_contract_subtypes.parquet` (INE `65194` salaried employees by detailed contract subtype, incl. fijo discontinuo)
- `ine_epa_mean_wages_by_origin.parquet` (INE `82369` wages by birthplace + `82366` wages by citizenship incl. dual)
- `ine_epa_wage_deciles_by_cob.parquet` (INE `82335` D1-D10 wage deciles by birthplace)
- `ine_eaes_wage_percentiles.parquet` (INE `28191` P10/P25/P50/P75/P90 annual earnings, 2008-2024)

Statutory Minimum Wage (SMI, 14 monthly payments, EUR/month) sources:
- 2018: RD 1077/2017 (735.90 EUR)
- 2019: RD 1462/2018, BOE-A-2018-17773 (900.00 EUR)
- 2020: RD 231/2020 (950.00 EUR)
- 2021: RD 817/2021 (965.00 EUR, Sep-Dec 2021; annual statutory floor note applies)
- 2022: RD 152/2022 (1,000.00 EUR)
- 2023: RD 99/2023 (1,080.00 EUR)
- 2024: RD 145/2024, BOE-A-2024-2251 (1,134.00 EUR)
- 2025: RD 87/2025 (1,184.00 EUR)
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import PROCESSED_DIR

# Official BOE statutory monthly SMI (14 payments, EUR/month)
SMI_MONTHLY_14PAY_EUR: dict[int, float] = {
    2018: 735.90,
    2019: 900.00,
    2020: 950.00,
    2021: 965.00,
    2022: 1000.00,
    2023: 1080.00,
    2024: 1134.00,
    2025: 1184.00,
}

CNO11_SKILL_TIER: dict[str, str] = {
    "1 Directores y gerentes": "HIGH_SKILL_CNO1_3",
    "2 Técnicos y profesionales científicos e intelectuales": "HIGH_SKILL_CNO1_3",
    "3 Técnicos, profesionales de apoyo": "HIGH_SKILL_CNO1_3",
    "4 Empleados contables, administrativos y otros empleados de oficina": "MID_SKILL_ADMIN_SERVICE_CNO4_5",
    "5 Trabajadores de los servicios de restauración, personales, protección y vendedores": "MID_SKILL_ADMIN_SERVICE_CNO4_5",
    "6 Trabajadores cualificados en el sector agrícola, ganadero, forestal y pesquero": "MID_SKILL_MANUAL_CRAFT_CNO6_8",
    "7 Artesanos y trabajadores cualificados de las industrias manufactureras y la construcción (excepto operadores de instalaciones y maquinaria)": "MID_SKILL_MANUAL_CRAFT_CNO6_8",
    "8 Operadores de instalaciones y maquinaria, y montadores": "MID_SKILL_MANUAL_CRAFT_CNO6_8",
    "9 Ocupaciones elementales": "ELEMENTARY_CNO9",
    "0 Ocupaciones militares": "MILITARY_CNO0",
}

CNO11_SHORT_CODE: dict[str, str] = {
    "Total": "TOTAL",
    "1 Directores y gerentes": "CNO1_Managers",
    "2 Técnicos y profesionales científicos e intelectuales": "CNO2_Professionals",
    "3 Técnicos, profesionales de apoyo": "CNO3_Technicians",
    "4 Empleados contables, administrativos y otros empleados de oficina": "CNO4_Clerical",
    "5 Trabajadores de los servicios de restauración, personales, protección y vendedores": "CNO5_Service_Sales",
    "6 Trabajadores cualificados en el sector agrícola, ganadero, forestal y pesquero": "CNO6_Skilled_Agri",
    "7 Artesanos y trabajadores cualificados de las industrias manufactureras y la construcción (excepto operadores de instalaciones y maquinaria)": "CNO7_Craft_Constr",
    "8 Operadores de instalaciones y maquinaria, y montadores": "CNO8_Plant_Operators",
    "9 Ocupaciones elementales": "CNO9_Elementary",
    "0 Ocupaciones militares": "CNO0_Military",
}


def analyze_lfs_participation_and_precarity() -> pd.DataFrame:
    """Audit H3: Broad 15-64 vs. prime-age 25-54 labor indicators by country of birth + post-2021 temp arithmetic."""
    lfs = pd.read_parquet(PROCESSED_DIR / "eurostat_lfs_by_cob.parquet")
    sub = lfs[(lfs["age"].isin(["Y15-64", "Y25-54"])) & (lfs["year"].between(2005, 2025))].copy()

    piv = sub.pivot_table(
        index=["geo_code", "age", "year", "indicator"],
        columns="origin_code",
        values="value",
        aggfunc="first",
    ).reset_index()
    piv["foreign_minus_native_pp"] = piv["FOR"] - piv["NAT"]

    # Export both age-specific and legacy 15-64 CSVs
    piv.to_csv(PROCESSED_DIR / "summary_lfs_cob_by_age.csv", index=False)
    piv_15_64 = piv[piv["age"] == "Y15-64"].drop(columns=["age"]).reset_index(drop=True)
    piv_15_64.to_csv(PROCESSED_DIR / "summary_lfs_cob_15_64.csv", index=False)

    print("\n=== H3: 15-64 vs PRIME-AGE 25-54 IN 2025 (UNADJUSTED; SEE 20-CELL STANDARDIZATION BELOW) ===")
    snap25 = piv[
        (piv["year"] == 2025)
        & (piv["indicator"].isin(["ACTIVITY_RATE_PCT", "EMPLOYMENT_RATE_PCT", "UNEMPLOYMENT_RATE_PCT"]))
        & (piv["geo_code"].isin(["ES", "EU27_2020", "DE", "FR", "IT", "PT"]))
    ]
    print(
        snap25[["indicator", "geo_code", "age", "NAT", "FOR", "foreign_minus_native_pp"]]
        .sort_values(["indicator", "geo_code", "age"])
        .to_string(index=False)
    )

    # Exact post-2021 share of Spain's 2019->2025 foreign-born temporary-contract decline
    es_tmp = piv_15_64[
        (piv_15_64["geo_code"] == "ES") & (piv_15_64["indicator"] == "TEMP_EMPLOYEE_SHARE_PCT")
    ].set_index("year")["FOR"]
    t19, t21, t25 = float(es_tmp.loc[2019]), float(es_tmp.loc[2021]), float(es_tmp.loc[2025])
    post21_share = ((t21 - t25) / (t19 - t25)) * 100.0
    print(
        f"\n[H3 Temp Arithmetic] ES FOR temporary share: 2019={t19:.1f}%, 2021={t21:.1f}%, 2025={t25:.1f}% "
        f"-> post-2021 share of 2019-2025 decline = {post21_share:.2f}%"
    )
    return piv


def analyze_age_sex_standardization_and_contracts() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Direct 20-cell (5-year age x sex) standardization of EU-LFS gaps & INE 65194 fijos discontinuos."""
    strata = pd.read_parquet(PROCESSED_DIR / "eurostat_lfs_age_sex_strata.parquet")
    lfs_15_64 = pd.read_csv(PROCESSED_DIR / "summary_lfs_cob_15_64.csv")

    pop_df = strata[strata["indicator"] == "POP_JAN1_NR"].pivot_table(
        index=["geo_code", "year", "age", "sex"],
        columns="origin_code",
        values="value",
        aggfunc="first",
    )

    std_rows = []
    for ind in ("ACTIVITY_RATE_PCT", "EMPLOYMENT_RATE_PCT"):
        rate_df = strata[strata["indicator"] == ind].pivot_table(
            index=["geo_code", "year", "age", "sex"],
            columns="origin_code",
            values="value",
            aggfunc="first",
        )
        for geo in ("ES", "EU27_2020", "DE", "FR", "IT", "PT"):
            for yr in (2019, 2025):
                if (geo, yr) not in rate_df.index or (geo, yr) not in pop_df.index:
                    continue
                r_sub = rate_df.loc[(geo, yr)][["NAT", "FOR"]]
                p_sub = pop_df.loc[(geo, yr)][["TOTAL", "NAT", "FOR"]]
                joined = r_sub.join(p_sub, lsuffix="_rate", rsuffix="_pop", how="inner")

                total_pop_all = float(joined["TOTAL"].sum())
                valid_mask = joined[["NAT_rate", "FOR_rate", "TOTAL", "NAT_pop", "FOR_pop"]].notna().all(axis=1)
                missing_cells = joined.loc[~valid_mask]
                if len(missing_cells) > 0:
                    miss_list = [f"{a}/{s}" for a, s in missing_cells.index.tolist()]
                    miss_wt = (float(missing_cells["TOTAL"].fillna(0.0).sum()) / total_pop_all) * 100.0
                    print(
                        f"[Age-Sex Std] {geo} {yr} {ind}: excluding {len(missing_cells)} missing cells "
                        f"{miss_list} ({miss_wt:.2f}% of 15-64 pop weight)"
                    )

                cov = joined.loc[valid_mask].copy()
                if cov.empty:
                    continue
                covered_weight_pct = (float(cov["TOTAL"].sum()) / total_pop_all) * 100.0

                w_ref = cov["TOTAL"] / cov["TOTAL"].sum()
                w_nat = cov["NAT_pop"] / cov["NAT_pop"].sum()
                w_for = cov["FOR_pop"] / cov["FOR_pop"].sum()
                r_nat = cov["NAT_rate"]
                r_for = cov["FOR_rate"]

                # Reconstructed unadjusted 15-64 rates using Jan-1 pop weights (exact 20-cell Kitagawa)
                unadj_nat = float((w_nat * r_nat).sum())
                unadj_for = float((w_for * r_for).sum())
                unadj_gap = unadj_for - unadj_nat

                # Direct age-sex-standardized rates using common TOTAL resident weights
                std_nat = float((w_ref * r_nat).sum())
                std_for = float((w_ref * r_for).sum())
                std_gap = std_for - std_nat

                # Exact 20-cell Kitagawa decomposition of unadj_gap
                comp_effect = float(((w_for - w_nat) * 0.5 * (r_for + r_nat)).sum())
                rate_effect = float((0.5 * (w_for + w_nat) * (r_for - r_nat)).sum())
                assert abs(unadj_gap - (comp_effect + rate_effect)) < 1e-8

                pub_row = lfs_15_64[
                    (lfs_15_64["geo_code"] == geo)
                    & (lfs_15_64["year"] == yr)
                    & (lfs_15_64["indicator"] == ind)
                ]
                pub_gap = float(pub_row["foreign_minus_native_pp"].iloc[0]) if not pub_row.empty else np.nan
                pub_nat = float(pub_row["NAT"].iloc[0]) if not pub_row.empty else np.nan
                pub_for = float(pub_row["FOR"].iloc[0]) if not pub_row.empty else np.nan

                std_rows.append(
                    {
                        "geo_code": geo,
                        "year": yr,
                        "indicator": ind,
                        "n_cells_used": len(cov),
                        "covered_weight_pct": covered_weight_pct,
                        "published_unadj_nat_pct": pub_nat,
                        "published_unadj_for_pct": pub_for,
                        "published_unadj_gap_pp": pub_gap,
                        "recon_unadj_nat_pct": unadj_nat,
                        "recon_unadj_for_pct": unadj_for,
                        "recon_unadj_gap_pp": unadj_gap,
                        "std_nat_pct": std_nat,
                        "std_for_pct": std_for,
                        "std_for_minus_nat_pp": std_gap,
                        "age_sex_composition_effect_pp": comp_effect,
                        "within_cell_rate_effect_pp": rate_effect,
                    }
                )

    std_df = pd.DataFrame(std_rows)
    std_df.to_csv(PROCESSED_DIR / "summary_lfs_age_sex_standardized.csv", index=False)

    print("\n=== H3-STANDARDIZED: DIRECT 20-CELL (5-YR AGE x SEX) STANDARDIZED RATES (2025) ===")
    print(
        std_df[std_df["year"] == 2025][
            [
                "indicator",
                "geo_code",
                "n_cells_used",
                "covered_weight_pct",
                "published_unadj_gap_pp",
                "std_nat_pct",
                "std_for_pct",
                "std_for_minus_nat_pp",
                "age_sex_composition_effect_pp",
                "within_cell_rate_effect_pp",
            ]
        ].to_string(index=False)
    )

    # INE EPA 65194 — Permanent-discontinuous (fijos discontinuos) vs. permanent vs. temporary
    sub_c = pd.read_parquet(PROCESSED_DIR / "ine_epa_contract_subtypes.parquet")
    keep_codes = (
        "TOTAL",
        "INDEFINITE_TOTAL",
        "INDEFINITE_PERMANENT",
        "INDEFINITE_DISCONTINUOUS",
        "TEMPORARY_TOTAL",
    )
    sc = sub_c[(sub_c["sex"] == "T") & (sub_c["contract_type_code"].isin(keep_codes)) & (sub_c["year"] >= 2019)].copy()

    q_df = sc.copy()
    q_df["period_type"] = "QUARTERLY"

    q3_df = sc[sc["quarter"] == 3].copy()
    q3_df["period_type"] = "Q3_SNAPSHOT"

    q_counts = sc.groupby("year")["quarter"].nunique()
    full_yrs = q_counts[q_counts == 4].index
    ann_df = (
        sc[sc["year"].isin(full_yrs)]
        .groupby(["year", "contract_type_code", "contract_type_raw", "unit"], as_index=False)["value"]
        .mean()
    )
    ann_df["time_period"] = ann_df["year"].astype(str)
    ann_df["quarter"] = 0
    ann_df["freq"] = "A"
    ann_df["geo_code"] = "ES"
    ann_df["table_id"] = "65194"
    ann_df["sex"] = "T"
    ann_df["flag"] = ""
    ann_df["period_type"] = "ANNUAL_AVG"

    cols = [
        "period_type",
        "freq",
        "geo_code",
        "table_id",
        "contract_type_code",
        "contract_type_raw",
        "sex",
        "unit",
        "time_period",
        "year",
        "quarter",
        "value",
        "flag",
    ]
    out_c = pd.concat([q_df[cols], q3_df[cols], ann_df[cols]], ignore_index=True)
    out_c.to_csv(PROCESSED_DIR / "summary_epa_fijos_discontinuos.csv", index=False)

    print("\n=== H3-CONTRACTS: INE EPA 65194 FIJOS DISCONTINUOS & TEMPORARY SHARE (ANNUAL AVG 2019-2025) ===")
    ann_piv = ann_df.pivot_table(
        index=["year", "unit"], columns="contract_type_code", values="value", aggfunc="first"
    ).reset_index()
    print(ann_piv.to_string(index=False))
    return std_df, out_c


def analyze_education_and_occupational_ladder() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Audit H4: Educational attainment by birthplace (Eurostat) & CNO-11 occupational shifts (INE EPA 65137)."""
    edu = pd.read_parquet(PROCESSED_DIR / "eurostat_education_by_cob.parquet")
    edu_25_64 = edu[(edu["age"] == "Y25-64") & (edu["year"].isin([2007, 2014, 2019, 2025]))].copy()
    edu_piv = edu_25_64.pivot_table(
        index=["geo_code", "year", "origin_code"],
        columns="isced11",
        values="value",
        aggfunc="first",
    ).reset_index()
    edu_piv.to_csv(PROCESSED_DIR / "summary_education_25_64_cob.csv", index=False)

    print("\n=== H4-A: EDUCATIONAL ATTAINMENT (AGED 25-64, %) BY COUNTRY OF BIRTH (2019 vs 2025) ===")
    print(
        edu_piv[
            (edu_piv["origin_code"].isin(["NAT", "FOR"]))
            & (edu_piv["year"].isin([2019, 2025]))
        ].to_string(index=False)
    )

    # CNO-11 Occupational shifts across matched Q3 quarters (eliminating summer seasonality distortion)
    epa = pd.read_parquet(PROCESSED_DIR / "ine_epa_employed_breakdowns.parquet")
    cno = epa[(epa["dimension_type"] == "OCCUPATION_CNO11") & (epa["sex"] == "T")].copy()
    cno["cno_code"] = cno["category_raw"].map(CNO11_SHORT_CODE)
    cno["skill_tier"] = cno["category_raw"].map(CNO11_SKILL_TIER).fillna("TOTAL")

    # Save full Q3 trajectory across origin buckets
    cno_q3 = cno[cno["quarter"] == 3].copy()
    cno_q3.to_csv(PROCESSED_DIR / "summary_epa_cno11_q3_series.csv", index=False)

    # Compare 2019-Q3 -> 2026-Q3, 2011-Q3 -> 2026-Q3, AND complete 4-quarter annual averages 2019 -> 2025
    latest_q = str(cno_q3["time_period"].max())
    records = []
    for base_q in ("2011-Q3", "2019-Q3"):
        b_df = cno[cno["time_period"] == base_q].pivot(
            index=["cno_code", "category_raw", "skill_tier"], columns="citizenship_detail", values="value"
        )
        e_df = cno[cno["time_period"] == latest_q].pivot(
            index=["cno_code", "category_raw", "skill_tier"], columns="citizenship_detail", values="value"
        )
        diff = e_df - b_df
        for (c_code, c_raw, tier), d_row in diff.iterrows():
            b_row = b_df.loc[(c_code, c_raw, tier)]
            e_row = e_df.loc[(c_code, c_raw, tier)]
            records.append(
                {
                    "window": f"{base_q}->{latest_q}",
                    "cno_code": c_code,
                    "skill_tier": tier,
                    "category_raw": c_raw,
                    "base_total_ths": float(b_row["TOTAL"]),
                    "end_total_ths": float(e_row["TOTAL"]),
                    "delta_total_ths": float(d_row["TOTAL"]),
                    "delta_es_sole_ths": float(d_row["ES_SOLE"]),
                    "delta_dual_citizen_ths": float(d_row["DUAL_CITIZEN"]),
                    "delta_foreign_total_ths": float(d_row["FOREIGN_TOTAL"]),
                    "delta_foreign_latam_ths": float(d_row["FOREIGN_LATAM"]),
                    "delta_foreign_eu_ths": float(d_row["FOREIGN_EU"]),
                    "delta_foreign_other_ths": float(
                        d_row["FOREIGN_REST_EUROPE"] + d_row["FOREIGN_REST_WORLD"]
                    ),
                    "end_share_migrant_plus_dual_pct": float(
                        ((e_row["TOTAL"] - e_row["ES_SOLE"]) / e_row["TOTAL"]) * 100.0
                    )
                    if e_row["TOTAL"] > 0
                    else 0.0,
                }
            )

    # Complete 4-quarter annual averages (2019 -> 2025)
    cno_q_cnt = cno.groupby("year")["quarter"].nunique()
    cno_full_yrs = cno_q_cnt[cno_q_cnt == 4].index
    if 2019 in cno_full_yrs and 2025 in cno_full_yrs:
        cno_ann = (
            cno[cno["year"].isin([2019, 2025])]
            .groupby(["year", "cno_code", "category_raw", "skill_tier", "citizenship_detail"], as_index=False)["value"]
            .mean()
        )
        b_ann = cno_ann[cno_ann["year"] == 2019].pivot(
            index=["cno_code", "category_raw", "skill_tier"], columns="citizenship_detail", values="value"
        )
        e_ann = cno_ann[cno_ann["year"] == 2025].pivot(
            index=["cno_code", "category_raw", "skill_tier"], columns="citizenship_detail", values="value"
        )
        diff_ann = e_ann - b_ann
        for (c_code, c_raw, tier), d_row in diff_ann.iterrows():
            b_row = b_ann.loc[(c_code, c_raw, tier)]
            e_row = e_ann.loc[(c_code, c_raw, tier)]
            records.append(
                {
                    "window": "2019_ANNUAL->2025_ANNUAL",
                    "cno_code": c_code,
                    "skill_tier": tier,
                    "category_raw": c_raw,
                    "base_total_ths": float(b_row["TOTAL"]),
                    "end_total_ths": float(e_row["TOTAL"]),
                    "delta_total_ths": float(d_row["TOTAL"]),
                    "delta_es_sole_ths": float(d_row["ES_SOLE"]),
                    "delta_dual_citizen_ths": float(d_row["DUAL_CITIZEN"]),
                    "delta_foreign_total_ths": float(d_row["FOREIGN_TOTAL"]),
                    "delta_foreign_latam_ths": float(d_row["FOREIGN_LATAM"]),
                    "delta_foreign_eu_ths": float(d_row["FOREIGN_EU"]),
                    "delta_foreign_other_ths": float(
                        d_row["FOREIGN_REST_EUROPE"] + d_row["FOREIGN_REST_WORLD"]
                    ),
                    "end_share_migrant_plus_dual_pct": float(
                        ((e_row["TOTAL"] - e_row["ES_SOLE"]) / e_row["TOTAL"]) * 100.0
                    )
                    if e_row["TOTAL"] > 0
                    else 0.0,
                }
            )

    occ_shift = pd.DataFrame(records)
    occ_shift.to_csv(PROCESSED_DIR / "summary_cno11_occupational_shifts.csv", index=False)

    print(f"\n=== H4-B: EPA CNO-11 OCCUPATIONAL SHIFTS (2019-Q3 -> {latest_q} & 2019->2025 ANNUAL AVG) ===")
    for win in (f"2019-Q3->{latest_q}", "2019_ANNUAL->2025_ANNUAL"):
        sub_w = occ_shift[occ_shift["window"] == win]
        print(f"\n--- Window: {win} ---")
        print(
            sub_w[
                [
                    "cno_code",
                    "delta_total_ths",
                    "delta_es_sole_ths",
                    "delta_dual_citizen_ths",
                    "delta_foreign_total_ths",
                    "delta_foreign_latam_ths",
                    "end_share_migrant_plus_dual_pct",
                ]
            ].to_string(index=False)
        )
        cno13 = sub_w[sub_w["cno_code"].isin(["CNO1_Managers", "CNO2_Professionals", "CNO3_Technicians"])]
        cno59 = sub_w[sub_w["cno_code"].isin(["CNO5_Service_Sales", "CNO6_Skilled_Agri", "CNO7_Craft_Constr", "CNO8_Plant_Operators", "CNO9_Elementary"])]
        print(
            f"  [Rollup {win}] CNO 1-3: ES_SOLE={cno13['delta_es_sole_ths'].sum():+.1f}k, "
            f"DUAL+FOR={(cno13['delta_dual_citizen_ths'] + cno13['delta_foreign_total_ths']).sum():+.1f}k | "
            f"CNO 5-9: ES_SOLE={cno59['delta_es_sole_ths'].sum():+.1f}k, "
            f"DUAL+FOR={(cno59['delta_dual_citizen_ths'] + cno59['delta_foreign_total_ths']).sum():+.1f}k"
        )

    # Tertiary overqualification by country of birth (Eurostat lfsa_eoqgac)
    eoq = pd.read_parquet(PROCESSED_DIR / "eurostat_overqualification_by_cob.parquet")
    eoq_sub = eoq[(eoq["age"].isin(["Y15-64", "Y25-64"])) & (eoq["year"] >= 2005)].copy()
    eoq_piv = eoq_sub.pivot_table(
        index=["geo_code", "age", "year"],
        columns="origin_code",
        values="value",
        aggfunc="first",
    ).reset_index()
    eoq_piv["for_minus_nat_pp"] = eoq_piv["FOR"] - eoq_piv["NAT"]
    eoq_piv.to_csv(PROCESSED_DIR / "summary_overqualification_by_cob.csv", index=False)
    print("\n=== H4-C: TERTIARY OVERQUALIFICATION BY COUNTRY OF BIRTH (lfsa_eoqgac, Y25-64, 2019 & 2025) ===")
    print(
        eoq_piv[(eoq_piv["age"] == "Y25-64") & (eoq_piv["year"].isin([2019, 2025]))][
            ["geo_code", "year", "NAT", "FOR", "EU27_2020_FOR", "NEU27_2020_FOR", "for_minus_nat_pp"]
        ].to_string(index=False)
    )

    # Export sectoral migrant + dual share from INE 65127 across complete 4-quarter calendar years only
    sec = epa[(epa["dimension_type"] == "MACRO_SECTOR") & (epa["sex"] == "T")].copy()
    q_counts = sec.groupby("year")["quarter"].nunique()
    full_years = q_counts[q_counts == 4].index
    sec_full = sec[sec["year"].isin(full_years)].copy()
    sec_ann = (
        sec_full.groupby(["year", "category_raw", "citizenship_detail"], as_index=False)["value"]
        .mean()
        .pivot(index=["year", "category_raw"], columns="citizenship_detail", values="value")
        .reset_index()
    )
    sec_ann["migrant_plus_dual_share_pct"] = (
        (sec_ann["DUAL_CITIZEN"] + sec_ann["FOREIGN_TOTAL"]) / sec_ann["TOTAL"]
    ) * 100.0
    sec_ann["foreign_only_share_pct"] = (sec_ann["FOREIGN_TOTAL"] / sec_ann["TOTAL"]) * 100.0
    sec_ann.to_csv(PROCESSED_DIR / "summary_epa_macro_sector_shares.csv", index=False)
    return edu_piv, occ_shift


def analyze_real_wages_deciles_and_deflation_hypothesis() -> pd.DataFrame:
    """Audit H7-Micro: Real wages by birthplace vs citizenship, Kitagawa shift-share, deciles, & percentiles."""
    hicp = pd.read_parquet(PROCESSED_DIR / "eurostat_hicp_annual.parquet")
    es_hicp = hicp[hicp["geo_code"] == "ES"].set_index("year")["value"]
    hicp_2025 = float(es_hicp.loc[2025])
    # Deflator factor converting year-t current EUR into constant 2025 consumer-purchasing-power EUR
    deflator_to_2025 = hicp_2025 / es_hicp

    wages_all = pd.read_parquet(PROCESSED_DIR / "ine_epa_mean_wages_by_origin.parquet").copy()
    wages_all["hicp_deflator_to_2025"] = wages_all["year"].map(deflator_to_2025)
    wages_all["real_eur_2025"] = wages_all["value"] * wages_all["hicp_deflator_to_2025"]

    # Export sex-disaggregated real monthly wages (T, M, F) for robustness auditing
    wages_all.to_csv(PROCESSED_DIR / "summary_epa_real_wages_by_sex.csv", index=False)
    print("\n=== H7-MICRO SEX CHECK: 2019->2025 FULL-TIME REAL MONTHLY WAGE GROWTH BY BIRTHPLACE & SEX ===")
    w_sex_ft = wages_all[
        (wages_all["origin_basis"] == "country_of_birth")
        & (wages_all["worktime"] == "FULL_TIME")
        & (wages_all["year"].isin([2019, 2025]))
    ].pivot_table(index=["sex", "origin_group"], columns="year", values="real_eur_2025", aggfunc="first")
    w_sex_ft["pct_change_19_25"] = ((w_sex_ft[2025] / w_sex_ft[2019]) - 1.0) * 100.0
    print(w_sex_ft.to_string())

    # Keep sex=="T" export for backward compatibility
    wages = wages_all[wages_all["sex"] == "T"].copy()
    wages.to_csv(PROCESSED_DIR / "summary_epa_real_wages_by_origin.csv", index=False)

    # 1. Kitagawa-Oaxaca Compositional Decomposition of Total Mean Real Monthly Wage (2006-2025)
    # Using INE 82369 (mean wage by birthplace) + INE 82335 (THS_PER salaried headcount by birthplace)
    dec = pd.read_parquet(PROCESSED_DIR / "ine_epa_wage_deciles_by_cob.parquet")
    emp_weights = (
        dec[(dec["decile"] == "TOTAL") & (dec["metric_type"] == "THS_PER")]
        .pivot(index="year", columns="origin_group", values="value")
    )
    emp_weights["share_foreign_born"] = emp_weights["FOREIGN_BORN"] / emp_weights["TOTAL"]
    emp_weights["share_native_born"] = emp_weights["NATIVE_BORN"] / emp_weights["TOTAL"]

    w_tot_cob = (
        wages[(wages["origin_basis"] == "country_of_birth") & (wages["worktime"] == "TOTAL")]
        .pivot(index="year", columns="origin_group", values="real_eur_2025")
    )
    w_ft_cob = (
        wages[(wages["origin_basis"] == "country_of_birth") & (wages["worktime"] == "FULL_TIME")]
        .pivot(index="year", columns="origin_group", values="real_eur_2025")
    )
    w_pt_cob = (
        wages[(wages["origin_basis"] == "country_of_birth") & (wages["worktime"] == "PART_TIME")]
        .pivot(index="year", columns="origin_group", values="real_eur_2025")
    )
    w_ft_cit = (
        wages[(wages["origin_basis"] == "citizenship_with_dual") & (wages["worktime"] == "FULL_TIME")]
        .pivot(index="year", columns="origin_group", values="real_eur_2025")
    )

    # Implied part-time share within each birthplace group from W_tot = (1 - p)*W_ft + p*W_pt
    pt_share_nat = (w_ft_cob["NATIVE_BORN"] - w_tot_cob["NATIVE_BORN"]) / (
        w_ft_cob["NATIVE_BORN"] - w_pt_cob["NATIVE_BORN"]
    )
    pt_share_for = (w_ft_cob["FOREIGN_BORN"] - w_tot_cob["FOREIGN_BORN"]) / (
        w_ft_cob["FOREIGN_BORN"] - w_pt_cob["FOREIGN_BORN"]
    )
    ft_emp_nat = emp_weights["NATIVE_BORN"] * (1.0 - pt_share_nat)
    ft_emp_for = emp_weights["FOREIGN_BORN"] * (1.0 - pt_share_for)
    ft_share_for = ft_emp_for / (ft_emp_nat + ft_emp_for)
    ft_share_nat = 1.0 - ft_share_for

    kit_rows = []
    for y0, y1 in [(2006, 2009), (2009, 2014), (2014, 2019), (2019, 2025), (2006, 2025)]:
        th_n0, th_n1 = float(emp_weights.loc[y0, "share_native_born"]), float(emp_weights.loc[y1, "share_native_born"])
        th_f0, th_f1 = float(emp_weights.loc[y0, "share_foreign_born"]), float(emp_weights.loc[y1, "share_foreign_born"])
        wn0, wn1 = float(w_tot_cob.loc[y0, "NATIVE_BORN"]), float(w_tot_cob.loc[y1, "NATIVE_BORN"])
        wf0, wf1 = float(w_tot_cob.loc[y0, "FOREIGN_BORN"]), float(w_tot_cob.loc[y1, "FOREIGN_BORN"])
        wt0_rep, wt1_rep = float(w_tot_cob.loc[y0, "TOTAL"]), float(w_tot_cob.loc[y1, "TOTAL"])

        # Reconstructed weighted mean (exact up to INE 1-decimal rounding of THS_PER and EUR)
        wt0 = th_n0 * wn0 + th_f0 * wf0
        wt1 = th_n1 * wn1 + th_f1 * wf1

        within_native = 0.5 * (th_n0 + th_n1) * (wn1 - wn0)
        within_foreign = 0.5 * (th_f0 + th_f1) * (wf1 - wf0)
        between_comp = 0.5 * (wn0 + wn1) * (th_n1 - th_n0) + 0.5 * (wf0 + wf1) * (th_f1 - th_f0)
        total_delta = wt1 - wt0

        # Full-time-only exact Kitagawa sensitivity (eliminating part-time worktime confounding)
        fth_n0, fth_n1 = float(ft_share_nat.loc[y0]), float(ft_share_nat.loc[y1])
        fth_f0, fth_f1 = float(ft_share_for.loc[y0]), float(ft_share_for.loc[y1])
        fwn0, fwn1 = float(w_ft_cob.loc[y0, "NATIVE_BORN"]), float(w_ft_cob.loc[y1, "NATIVE_BORN"])
        fwf0, fwf1 = float(w_ft_cob.loc[y0, "FOREIGN_BORN"]), float(w_ft_cob.loc[y1, "FOREIGN_BORN"])
        ft_wt0 = fth_n0 * fwn0 + fth_f0 * fwf0
        ft_wt1 = fth_n1 * fwn1 + fth_f1 * fwf1
        ft_within_native = 0.5 * (fth_n0 + fth_n1) * (fwn1 - fwn0)
        ft_within_foreign = 0.5 * (fth_f0 + fth_f1) * (fwf1 - fwf0)
        ft_between_comp = 0.5 * (fwn0 + fwn1) * (fth_n1 - fth_n0) + 0.5 * (fwf0 + fwf1) * (fth_f1 - fth_f0)
        ft_total_delta = ft_wt1 - ft_wt0

        kit_rows.append(
            {
                "window": f"{y0}-{y1}",
                "foreign_born_emp_share_start_pct": th_f0 * 100.0,
                "foreign_born_emp_share_end_pct": th_f1 * 100.0,
                "real_wage_total_start_eur25": wt0_rep,
                "real_wage_total_end_eur25": wt1_rep,
                "delta_total_real_wage_eur25": total_delta,
                "within_native_contrib_eur25": within_native,
                "within_foreign_contrib_eur25": within_foreign,
                "composition_batting_avg_eur25": between_comp,
                "pct_change_total_real_wage": ((wt1_rep / wt0_rep) - 1.0) * 100.0,
                "pct_change_native_real_wage": ((wn1 / wn0) - 1.0) * 100.0,
                "pct_change_foreign_real_wage": ((wf1 / wf0) - 1.0) * 100.0,
                "pct_change_native_fulltime_real_wage": ((fwn1 / fwn0) - 1.0) * 100.0,
                "pct_change_foreign_fulltime_real_wage": ((fwf1 / fwf0) - 1.0) * 100.0,
                "ft_foreign_born_emp_share_start_pct": fth_f0 * 100.0,
                "ft_foreign_born_emp_share_end_pct": fth_f1 * 100.0,
                "ft_delta_total_real_wage_eur25": ft_total_delta,
                "ft_within_native_contrib_eur25": ft_within_native,
                "ft_within_foreign_contrib_eur25": ft_within_foreign,
                "ft_composition_batting_avg_eur25": ft_between_comp,
                "native_implied_parttime_end_pct": float(pt_share_nat.loc[y1]) * 100.0,
                "foreign_implied_parttime_end_pct": float(pt_share_for.loc[y1]) * 100.0,
            }
        )

    kit_df = pd.DataFrame(kit_rows)
    kit_df.to_csv(PROCESSED_DIR / "summary_kitagawa_real_wage_decomposition.csv", index=False)

    print("\n=== H7-MICRO: KITAGAWA REAL MONTHLY WAGE DECOMPOSITION (CONSTANT 2025 HICP EUR) ===")
    print(kit_df.to_string(index=False))

    # 2. Citizenship vs. birthplace wage-gap classification sensitivity (2006-2025)
    epa_sec = pd.read_csv(PROCESSED_DIR / "summary_epa_macro_sector_shares.csv")
    es_dual_weights = epa_sec[epa_sec["category_raw"] == "Total"].set_index("year")[["ES_SOLE", "DUAL_CITIZEN"]]

    sel = pd.concat(
        [
            w_ft_cob[["TOTAL", "NATIVE_BORN", "FOREIGN_BORN"]].add_prefix("COB_FT_"),
            w_ft_cit[["ES_SOLE", "DUAL_CITIZEN", "FOREIGN_CITIZEN"]].add_prefix("CIT_FT_"),
        ],
        axis=1,
    ).reset_index()
    sel = sel.merge(es_dual_weights.reset_index(), on="year", how="left")
    sel["CIT_FT_ALL_ES_CITIZEN_EST"] = (
        sel["CIT_FT_ES_SOLE"] * sel["ES_SOLE"] + sel["CIT_FT_DUAL_CITIZEN"] * sel["DUAL_CITIZEN"]
    ) / (sel["ES_SOLE"] + sel["DUAL_CITIZEN"])
    sel["gap_cob_pct"] = ((sel["COB_FT_FOREIGN_BORN"] / sel["COB_FT_NATIVE_BORN"]) - 1.0) * 100.0
    # Note: explicitly excludes DUAL_CITIZEN from both numerator and denominator
    sel["gap_cit_vs_es_sole_pct"] = ((sel["CIT_FT_FOREIGN_CITIZEN"] / sel["CIT_FT_ES_SOLE"]) - 1.0) * 100.0
    sel["gap_cit_pct"] = sel["gap_cit_vs_es_sole_pct"]
    # Alternative pooled-Spanish-citizen benchmark weighted by EPA total employment (2008-2025)
    sel["gap_cit_vs_all_es_citizens_pct"] = (
        (sel["CIT_FT_FOREIGN_CITIZEN"] / sel["CIT_FT_ALL_ES_CITIZEN_EST"]) - 1.0
    ) * 100.0
    sel["dual_vs_foreign_cit_pct"] = ((sel["CIT_FT_DUAL_CITIZEN"] / sel["CIT_FT_FOREIGN_CITIZEN"]) - 1.0) * 100.0
    sel = sel.drop(columns=["ES_SOLE", "DUAL_CITIZEN"])
    sel.to_csv(PROCESSED_DIR / "summary_wage_naturalization_selection.csv", index=False)

    print("\n=== CITIZENSHIP VS. BIRTHPLACE WAGE-GAP SENSITIVITY (FULL-TIME CONSTANT 2025 EUR/MONTH) ===")
    print(sel[sel["year"].isin([2007, 2013, 2019, 2022, 2025])].to_string(index=False))

    # 3. Export decile snapshot (2007, 2013, 2019, 2025) & EAES Real Percentiles (2008-2024)
    dec_snap = dec[
        (dec["decile"] != "TOTAL")
        & (dec["year"].isin([2007, 2013, 2019, 2025]))
        & (dec["origin_group"].isin(["NATIVE_BORN", "FOREIGN_BORN"]))
    ].copy()
    dec_snap["decile_num"] = dec_snap["decile"].astype(int)
    dec_snap = dec_snap.sort_values(["year", "metric_type", "origin_group", "decile_num"])
    dec_snap.to_csv(PROCESSED_DIR / "summary_wage_deciles_snapshots.csv", index=False)

    eaes = pd.read_parquet(PROCESSED_DIR / "ine_eaes_wage_percentiles.parquet")
    eaes_es = eaes[(eaes["geo_code"] == "ES") & (eaes["sex"] == "T")].copy()
    eaes_es["real_eur_2025_annual"] = eaes_es["value"] * eaes_es["year"].map(deflator_to_2025)
    eaes_piv = eaes_es.pivot(index="year", columns="stat_metric", values="real_eur_2025_annual").reset_index()
    eaes_piv["p90_p10_ratio"] = eaes_piv["P90"] / eaes_piv["P10"]
    eaes_piv["p50_p10_ratio"] = eaes_piv["P50"] / eaes_piv["P10"]
    eaes_piv.to_csv(PROCESSED_DIR / "summary_eaes_real_wage_percentiles.csv", index=False)

    print("\n=== H7-DISTRIBUTION: REAL ANNUAL EARNINGS PERCENTILES (INE EAES 28191, CONSTANT 2025 EUR) ===")
    print(eaes_piv[eaes_piv["year"].isin([2008, 2013, 2018, 2019, 2022, 2024])].to_string(index=False))

    # 4. Aligned SMI (2018-2025) & multi-base EAES real-earnings sensitivity to 2024
    smi_rows = []
    eaes_idx = eaes_piv.set_index("year")
    for base_y in (2008, 2013, 2016, 2018, 2019, 2021, 2022):
        if base_y not in eaes_idx.index or 2024 not in eaes_idx.index:
            continue
        row = {
            "window": f"{base_y}-2024",
            "base_year": base_y,
            "end_year": 2024,
            "p50_p10_base": float(eaes_idx.loc[base_y, "p50_p10_ratio"]),
            "p50_p10_2024": float(eaes_idx.loc[2024, "p50_p10_ratio"]),
        }
        for col in ("MEAN", "P10", "P25", "P50", "P75", "P90"):
            row[f"eaes_real_{col.lower()}_pct"] = (
                (float(eaes_idx.loc[2024, col]) / float(eaes_idx.loc[base_y, col])) - 1.0
            ) * 100.0
        if base_y in SMI_MONTHLY_14PAY_EUR:
            smi0_nom = SMI_MONTHLY_14PAY_EUR[base_y]
            smi1_nom = SMI_MONTHLY_14PAY_EUR[2024]
            smi0_real = smi0_nom * float(deflator_to_2025.loc[base_y])
            smi1_real = smi1_nom * float(deflator_to_2025.loc[2024])
            row["smi_nom_base_eur"] = smi0_nom
            row["smi_nom_2024_eur"] = smi1_nom
            row["smi_nom_pct"] = ((smi1_nom / smi0_nom) - 1.0) * 100.0
            row["smi_real_hicp_pct"] = ((smi1_real / smi0_real) - 1.0) * 100.0
        else:
            row["smi_nom_base_eur"] = np.nan
            row["smi_nom_2024_eur"] = np.nan
            row["smi_nom_pct"] = np.nan
            row["smi_real_hicp_pct"] = np.nan
        smi_rows.append(row)

    # Add 2018->2025 nominal & real SMI headline reference row
    smi_rows.append(
        {
            "window": "2018-2025 (SMI only)",
            "base_year": 2018,
            "end_year": 2025,
            "smi_nom_base_eur": SMI_MONTHLY_14PAY_EUR[2018],
            "smi_nom_2024_eur": np.nan,
            "smi_nom_pct": ((SMI_MONTHLY_14PAY_EUR[2025] / SMI_MONTHLY_14PAY_EUR[2018]) - 1.0) * 100.0,
            "smi_real_hicp_pct": (
                (
                    (SMI_MONTHLY_14PAY_EUR[2025] * float(deflator_to_2025.loc[2025]))
                    / (SMI_MONTHLY_14PAY_EUR[2018] * float(deflator_to_2025.loc[2018]))
                )
                - 1.0
            )
            * 100.0,
        }
    )
    smi_df = pd.DataFrame(smi_rows)
    smi_df.to_csv(PROCESSED_DIR / "summary_smi_and_eaes_sensitivity.csv", index=False)
    print("\n=== H7-SMI & MULTI-BASE EAES REAL EARNINGS SENSITIVITY ===")
    print(
        smi_df[
            [
                "window",
                "smi_nom_pct",
                "smi_real_hicp_pct",
                "eaes_real_p10_pct",
                "eaes_real_p25_pct",
                "eaes_real_p50_pct",
                "p50_p10_base",
                "p50_p10_2024",
            ]
        ].to_string(index=False)
    )
    return kit_df


def main() -> None:
    analyze_lfs_participation_and_precarity()
    analyze_age_sex_standardization_and_contracts()
    analyze_education_and_occupational_ladder()
    analyze_real_wages_deciles_and_deflation_hypothesis()


if __name__ == "__main__":
    main()
