"""Long-horizon demographic transition, origin-definition gap, working-age stocks, and old-age dependency.

Inputs (`data/processed/`):
- `eurostat_demo_balance.parquet` (Eurostat `demo_gind`, 1960-2026)
- `eurostat_population_by_origin.parquet` (Eurostat `migr_pop3ctb` + `migr_pop1ctz`, 1998-2025)
- `ine_ecp_population_2x2.parquet` (INE `79273`, 2002-Q1 to 2026-Q4)
- `ine_migration_flows_2x2.parquet` (INE EM `24293/24301/24309` + EMCR `69688/69703`, 2008-2025)
"""

from __future__ import annotations

import pandas as pd

from src.config import PROCESSED_DIR


def analyze_spain_65yr_transition() -> pd.DataFrame:
    """Audit Spain's 1960-2025 demographic balance across historical regimes (Hypothesis H0)."""
    demo = pd.read_parquet(PROCESSED_DIR / "eurostat_demo_balance.parquet")
    es = demo[(demo["geo_code"] == "ES") & (demo["year"].between(1960, 2025))].copy()

    keep_ind = ["JAN", "AVG", "GBIRTHRT", "GDEATHRT", "LIVE", "DEATH", "NATGROW", "CNMIGRAT", "GROW"]
    piv = (
        es[es["indicator"].isin(keep_ind)]
        .pivot(index="year", columns="indicator", values="value")
        .sort_index()
    )
    piv["nat_rate_per_1k"] = (piv["NATGROW"] / piv["AVG"]) * 1000.0
    piv["mig_rate_per_1k"] = (piv["CNMIGRAT"] / piv["AVG"]) * 1000.0

    # Save annual Spain series for plotting
    piv.reset_index().to_csv(PROCESSED_DIR / "summary_spain_demo_1960_2025.csv", index=False)

    regimes = [
        ("1960-1975 (Baby Boom & Emigration)", 1960, 1975),
        ("1976-1985 (Transition & Return)", 1976, 1985),
        ("1986-1997 (EEC Entry & Inflection)", 1986, 1997),
        ("1998-2008 (Wave 1 Immigration Boom)", 1998, 2008),
        ("2009-2015 (Euro Crisis & Net Outflow)", 2009, 2015),
        ("2016-2019 (Pre-COVID Wave 2 Takeoff)", 2016, 2019),
        ("2020-2021 (COVID-19 Shock)", 2020, 2021),
        ("2022-2025 (Post-COVID Wave 2 Surge)", 2022, 2025),
    ]

    rows = []
    for label, y0, y1 in regimes:
        sub = piv.loc[y0:y1]
        n_yrs = len(sub)
        rows.append(
            {
                "regime": label,
                "start_year": y0,
                "end_year": y1,
                "years": n_yrs,
                "cum_natural_change": float(sub["NATGROW"].sum()),
                "cum_net_migration_plus_adj": float(sub["CNMIGRAT"].sum()),
                "cum_total_pop_growth": float(sub["GROW"].sum()),
                "avg_annual_natural_change": float(sub["NATGROW"].mean()),
                "avg_annual_net_migration_plus_adj": float(sub["CNMIGRAT"].mean()),
                "avg_mig_rate_per_1k": float(sub["mig_rate_per_1k"].mean()),
            }
        )

    reg_df = pd.DataFrame(rows)
    # Keep legacy alias columns as well so downstream consumers remain compatible
    reg_df["cum_net_migration"] = reg_df["cum_net_migration_plus_adj"]
    reg_df["cum_total_growth"] = reg_df["cum_total_pop_growth"]
    reg_df["avg_annual_net_migration"] = reg_df["avg_annual_net_migration_plus_adj"]
    reg_df.to_csv(PROCESSED_DIR / "summary_demographic_regimes.csv", index=False)

    # Explicit 2022-2025 four-quantity reconciliation (EMCR net migration vs CNMIGRAT vs NATGROW vs GROW)
    flows = pd.read_parquet(PROCESSED_DIR / "ine_migration_flows_2x2.parquet")
    emcr_22_25 = float(
        flows[
            (flows["source_survey"] == "EMCR")
            & (flows["year"].between(2022, 2025))
            & (flows["flow_type"] == "NET_MIGRATION")
            & (flows["citizenship_group"] == "TOTAL")
            & (flows["birth_group"] == "TOTAL")
        ]["value"].sum()
    )
    cnmig_22_25 = float(piv.loc[2022:2025, "CNMIGRAT"].sum())
    nat_22_25 = float(piv.loc[2022:2025, "NATGROW"].sum())
    grow_22_25 = float(piv.loc[2022:2025, "GROW"].sum())

    recon_df = pd.DataFrame(
        [
            {"measure_id": "ine_emcr_net_external_migration", "period": "2022-2025", "persons": emcr_22_25},
            {"measure_id": "eurostat_cnmigrat_with_stat_adj", "period": "2022-2025", "persons": cnmig_22_25},
            {"measure_id": "eurostat_natural_change_natgrow", "period": "2022-2025", "persons": nat_22_25},
            {"measure_id": "eurostat_actual_pop_increase_grow", "period": "2022-2025", "persons": grow_22_25},
        ]
    )
    recon_df["pct_of_actual_pop_increase"] = (recon_df["persons"] / grow_22_25) * 100.0
    recon_df.to_csv(PROCESSED_DIR / "summary_spain_2022_2025_reconciliation.csv", index=False)

    sustained_pos_mig_from = int(
        piv.loc[1985:2008][piv.loc[1985:2008, "CNMIGRAT"] > 0].index.min()
    )
    first_neg_nat = int(piv[piv["NATGROW"] < 0].index.min())
    last_pos_nat = int(piv[piv["NATGROW"] >= 0].index.max())
    uninterrupted_neg_nat_from = last_pos_nat + 1
    outflow_2012_2015 = float(piv.loc[2012:2015, "CNMIGRAT"].sum())
    inflow_2009_2011 = float(piv.loc[2009:2011, "CNMIGRAT"].sum())

    print("\n=== H0: SPAIN 65-YEAR DEMOGRAPHIC TRANSITION (1960-2025) ===")
    print(f"Pop 1 Jan 1960: {piv.loc[1960, 'JAN']:,.0f} -> Pop 1 Jan 2025: {piv.loc[2025, 'JAN']:,.0f}")
    print(f"Post-1985 first positive net migration year: {sustained_pos_mig_from}")
    print(
        f"First negative natural balance year: {first_neg_nat} "
        f"(2016={piv.loc[2016, 'NATGROW']:+,.0f}; uninterrupted negative since {uninterrupted_neg_nat_from})"
    )
    print(
        f"2009-2015 sub-periods: 2009-2011={inflow_2009_2011:+,.0f}, "
        f"2012-2015={outflow_2012_2015:+,.0f} (net 2009-2015={inflow_2009_2011 + outflow_2012_2015:+,.0f})"
    )
    print("\n=== 2022-2025 DEMOGRAPHIC QUANTITY RECONCILIATION ===")
    print(recon_df.to_string(index=False))
    return reg_df


def analyze_origin_definition_and_naturalization() -> pd.DataFrame:
    """Quantify the divergence between foreign-born and foreign-citizenship stocks in Spain vs EU peers."""
    ecp = pd.read_parquet(PROCESSED_DIR / "ine_ecp_population_2x2.parquet")
    ecp_t = ecp[ecp["sex"] == "T"].copy()

    piv = ecp_t.pivot_table(
        index=["time_period", "year", "month", "flag"],
        columns=["citizenship_group", "birth_group"],
        values="value",
        aggfunc="first",
    )
    out = pd.DataFrame(index=piv.index)
    out["total_pop"] = piv[("TOTAL", "TOTAL")]
    out["foreign_born"] = piv[("TOTAL", "FOREIGN")]
    out["foreign_citizen"] = piv[("FOREIGN", "TOTAL")]
    out["es_citizen_foreign_born"] = piv[("NATIVE", "FOREIGN")]
    out["naturalized_foreign_born"] = out["es_citizen_foreign_born"]  # alias kept for backwards compatibility
    out["foreign_citizen_born_in_spain"] = piv[("FOREIGN", "NATIVE")]
    out["native_citizen_native_born"] = piv[("NATIVE", "NATIVE")]

    out["pct_foreign_born"] = (out["foreign_born"] / out["total_pop"]) * 100.0
    out["pct_foreign_citizen"] = (out["foreign_citizen"] / out["total_pop"]) * 100.0
    out["pct_gap_born_minus_citizen"] = out["pct_foreign_born"] - out["pct_foreign_citizen"]
    out["share_of_foreign_born_with_es_citizenship_pct"] = (
        out["es_citizen_foreign_born"] / out["foreign_born"]
    ) * 100.0

    out = out.reset_index().dropna(subset=["foreign_born", "foreign_citizen"]).sort_values("time_period")
    out.to_csv(PROCESSED_DIR / "summary_spain_naturalization_2x2_ecp.csv", index=False)

    epop = pd.read_parquet(PROCESSED_DIR / "eurostat_population_by_origin.parquet")
    tot = epop[(epop["age"] == "TOTAL") & (epop["origin_group"].isin(["TOTAL", "FOREIGN"]))].copy()
    epiv = tot.pivot_table(
        index=["geo_code", "year"],
        columns=["origin_basis", "origin_group"],
        values="value",
        aggfunc="first",
    )
    peer_gap = pd.DataFrame(index=epiv.index)
    peer_gap["pop_total"] = epiv[("country_of_birth", "TOTAL")]
    peer_gap["foreign_born"] = epiv[("country_of_birth", "FOREIGN")]
    peer_gap["foreign_citizen"] = epiv[("citizenship", "FOREIGN")]
    peer_gap["pct_foreign_born"] = (peer_gap["foreign_born"] / peer_gap["pop_total"]) * 100.0
    peer_gap["pct_foreign_citizen"] = (peer_gap["foreign_citizen"] / peer_gap["pop_total"]) * 100.0
    peer_gap["gap_pp"] = peer_gap["pct_foreign_born"] - peer_gap["pct_foreign_citizen"]
    peer_gap = peer_gap.reset_index().dropna(subset=["pct_foreign_born", "pct_foreign_citizen"])
    peer_gap.to_csv(PROCESSED_DIR / "summary_eu_origin_gap.csv", index=False)
    return out


def analyze_working_age_decomposition() -> pd.DataFrame:
    """Descriptive decomposition of 15-64 working-age population stock change by birthplace (H2)."""
    epop = pd.read_parquet(PROCESSED_DIR / "eurostat_population_by_origin.parquet")
    wa = epop[
        (epop["origin_basis"] == "country_of_birth")
        & (epop["age"] == "Y15-64")
        & (epop["origin_group"].isin(["TOTAL", "NATIVE", "FOREIGN", "UNKNOWN"]))
    ].copy()

    piv = wa.pivot_table(
        index=["geo_code", "year"],
        columns="origin_group",
        values="value",
        aggfunc="first",
    ).reset_index()

    windows = [(2002, 2009), (2009, 2019), (2019, 2025)]
    records = []
    for y0, y1 in windows:
        s0 = piv[piv["year"] == y0].set_index("geo_code")
        s1 = piv[piv["year"] == y1].set_index("geo_code")
        common = s0.index.intersection(s1.index)
        for g in common:
            if pd.isna(s0.loc[g, "NATIVE"]) or pd.isna(s1.loc[g, "NATIVE"]):
                continue
            tot0 = s0.loc[g, "TOTAL"]
            d_tot = s1.loc[g, "TOTAL"] - tot0
            d_nat = s1.loc[g, "NATIVE"] - s0.loc[g, "NATIVE"]
            d_for = s1.loc[g, "FOREIGN"] - s0.loc[g, "FOREIGN"]
            unk0 = 0.0 if pd.isna(s0.loc[g, "UNKNOWN"]) else float(s0.loc[g, "UNKNOWN"])
            unk1 = 0.0 if pd.isna(s1.loc[g, "UNKNOWN"]) else float(s1.loc[g, "UNKNOWN"])
            d_unk = unk1 - unk0
            records.append(
                {
                    "window": f"{y0}-{y1}",
                    "geo_code": g,
                    "wa_pop_start": float(tot0),
                    "delta_total_15_64": float(d_tot),
                    "delta_native_born_15_64": float(d_nat),
                    "delta_foreign_born_15_64": float(d_for),
                    "delta_unknown_15_64": float(d_unk),
                    "pct_change_total": float((d_tot / tot0) * 100.0),
                    "contrib_native_pp": float((d_nat / tot0) * 100.0),
                    "contrib_foreign_pp": float((d_for / tot0) * 100.0),
                    "contrib_unknown_pp": float((d_unk / tot0) * 100.0),
                }
            )

    res = pd.DataFrame(records)
    res.to_csv(PROCESSED_DIR / "summary_working_age_counterfactual.csv", index=False)
    return res


def analyze_age_dependency_trajectories() -> pd.DataFrame:
    """Compute observed 15-64, 65+, working-age share, and old-age dependency ratio across Spain and EU peers."""
    epop = pd.read_parquet(PROCESSED_DIR / "eurostat_population_by_origin.parquet")
    tot = epop[
        (epop["origin_basis"] == "country_of_birth")
        & (epop["origin_code"] == "TOTAL")
    ].copy()

    piv = tot.pivot_table(
        index=["geo_code", "year"],
        columns="age",
        values="value",
        aggfunc="first",
    ).reset_index()

    piv = piv.dropna(subset=["TOTAL", "Y_LT15", "Y15-64"]).copy()
    piv["pop_65_plus"] = piv["TOTAL"] - piv["Y_LT15"] - piv["Y15-64"]
    piv["working_age_share_pct"] = (piv["Y15-64"] / piv["TOTAL"]) * 100.0
    piv["old_age_dependency_per_100"] = (piv["pop_65_plus"] / piv["Y15-64"]) * 100.0

    out = piv.rename(
        columns={
            "TOTAL": "pop_total_1jan",
            "Y_LT15": "pop_0_14",
            "Y15-64": "pop_15_64",
        }
    ).sort_values(["geo_code", "year"]).reset_index(drop=True)

    out.to_csv(PROCESSED_DIR / "summary_age_dependency.csv", index=False)
    print("\n=== AGE STRUCTURE & OLD-AGE DEPENDENCY (65+ PER 100 AGED 15-64, 2019 vs 2025) ===")
    snap = out[out["year"].isin([2002, 2009, 2019, 2025])].pivot(
        index="geo_code", columns="year", values="old_age_dependency_per_100"
    )
    print(snap.to_string())
    es_19_25 = out[(out["geo_code"] == "ES") & (out["year"].isin([2019, 2025]))]
    print("\nSpain 2019 vs 2025 exact age breakdown:")
    print(es_19_25.to_string(index=False))
    return out


def main() -> None:
    analyze_spain_65yr_transition()
    analyze_origin_definition_and_naturalization()
    analyze_working_age_decomposition()
    analyze_age_dependency_trajectories()


if __name__ == "__main__":
    main()
