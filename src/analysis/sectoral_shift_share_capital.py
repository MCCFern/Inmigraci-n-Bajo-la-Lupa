"""Phase 2 Sectoral Shift-Share Productivity, Chain-Linked Capital Dilution, & Sectoral Wage Analysis (H5, H6, H7).

Inputs (`data/processed/`):
- `eurostat_nace_a10_sectoral.parquet` (NACE A*10 `B1G` CLV20 & CP, `D1` CP, `D11` CP, `EMP_DC` & `SAL_DC` THS_PER & THS_HW)
- `eurostat_macro_panel.parquet` (National Accounts `POP_NC`, `hours_emp_dc_ths_hw`, `gdp_real_clv20_meur`)
- `eurostat_hicp_annual.parquet` (`prc_hicp_aind` annual HICP index)
- `ine_capital_stocks_69074.parquet` (INE `69074` Net Fixed Capital Stock at current & previous-year replacement costs)
- `summary_epa_macro_sector_shares.csv` (EPA `65127` migrant + dual-citizen employment shares by macro-sector)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.config import PROCESSED_DIR
from src.ingest.sectoral_productivity_capital import NACE_A10_PARTITION

NACE_LABELS_EN: dict[str, str] = {
    "A": "Agriculture (A)",
    "B-E": "Industry & Energy (B–E)",
    "F": "Construction (F)",
    "G-I": "Trade, Transport & Hospitality (G–I)",
    "J": "Info & Communication (J)",
    "K": "Finance & Insurance (K)",
    "L": "Real Estate (L)",
    "M_N": "Prof., Tech & Admin Support (M–N)",
    "O-Q": "Public Admin, Health & Educ. (O–Q)",
    "R-U": "Arts, Personal & Household (R–U)",
}


def compute_nace_shift_share_decomposition() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run exact 10-sector NACE Rev. 2 Shift-Share decomposition of hourly labor productivity (H5).

    For an economy between t0 and t1 across the 10 mutually exclusive A*10 industries i:
        s_{i,t} = H_{i,t} / sum_j H_{j,t}      (share of total hours worked)
        P_{i,t} = Y_{i,t} / H_{i,t}            (real GVA CLV20 EUR per hour worked)
        P_agg_sum_t = sum_i s_{i,t} * P_{i,t}  (additive sum of CLV20 sectoral GVA / total hours)

    Exact Fabricant / Olley-Pakes identity on P_agg_sum:
        dP_agg_sum = sum_i s_{i,0} * dP_i           [Within-sector productivity effect]
                   + sum_i P_{i,0} * ds_i           [Static reallocation / shift effect]
                   + sum_i dP_i * ds_i              [Dynamic interaction / covariance effect]

    Chain-linked National Accounts note: Because CLV20_MEUR is non-additive away from the 2020 reference year,
    we also compare `P_agg_sum` growth against official `TOTAL` `B1G_CLV20 / THS_HW` growth and export the exact
    chain-linking non-additivity residual transparently.
    """
    sec = pd.read_parquet(PROCESSED_DIR / "eurostat_nace_a10_sectoral.parquet")
    sub = sec[
        (sec["nace_r2"].isin([*NACE_A10_PARTITION, "TOTAL"]))
        & (
            sec["metric_id"].isin(
                [
                    "B1G_CLV20_MEUR",
                    "B1G_CP_MEUR",
                    "D1_CP_MEUR",
                    "D11_CP_MEUR",
                    "EMP_DC_THS_HW",
                    "SAL_DC_THS_HW",
                    "EMP_DC_THS_PER",
                    "SAL_DC_THS_PER",
                ]
            )
        )
    ].copy()

    piv = sub.pivot_table(
        index=["geo_code", "year", "nace_r2", "is_a10_partition"],
        columns="metric_id",
        values="value",
        aggfunc="first",
    ).reset_index()

    # EUR per hour worked = (MEUR * 10^6) / (THS_HW * 10^3) = (MEUR / THS_HW) * 1000
    piv["prod_clv20_eur_per_hr"] = (piv["B1G_CLV20_MEUR"] / piv["EMP_DC_THS_HW"]) * 1000.0
    piv["comp_nom_eur_per_sal_hr"] = (piv["D1_CP_MEUR"] / piv["SAL_DC_THS_HW"]) * 1000.0
    piv["wages_d11_nom_eur_per_sal_hr"] = (piv["D11_CP_MEUR"] / piv["SAL_DC_THS_HW"]) * 1000.0
    piv["gva_deflator_2020_1"] = piv["B1G_CP_MEUR"] / piv["B1G_CLV20_MEUR"]
    piv["comp_product_clv20_eur_per_sal_hr"] = piv["comp_nom_eur_per_sal_hr"] / piv["gva_deflator_2020_1"]
    # Self-employment-adjusted labor share: (D1 / SAL_HW) / (B1G_CP / EMP_HW)
    piv["nom_gva_eur_per_emp_hr"] = (piv["B1G_CP_MEUR"] / piv["EMP_DC_THS_HW"]) * 1000.0
    piv["adj_labor_share_pct"] = (piv["comp_nom_eur_per_sal_hr"] / piv["nom_gva_eur_per_emp_hr"]) * 100.0

    windows = [
        ("1998-2007 (Wave 1)", 1998, 2007),
        ("2007-2013 (Euro Crisis)", 2007, 2013),
        ("2013-2019 (Recovery)", 2013, 2019),
        ("2016-2025 (Wave 2 Full)", 2016, 2025),
        ("2019-2025 (Wave 2 Clean Base)", 2019, 2025),
    ]

    non_re_codes = [c for c in NACE_A10_PARTITION if c != "L"]
    ss_rows = []
    for scope_id, sector_list in [("ALL_A10", list(NACE_A10_PARTITION)), ("EX_REAL_ESTATE_L", non_re_codes)]:
        for w_label, y0, y1 in windows:
            n_yrs = y1 - y0
            for geo in ["ES", "EA20", "EU27_2020", "DE", "FR", "IT", "PT"]:
                g_part0 = piv[(piv["geo_code"] == geo) & (piv["year"] == y0) & (piv["nace_r2"].isin(sector_list))].set_index("nace_r2")
                g_part1 = piv[(piv["geo_code"] == geo) & (piv["year"] == y1) & (piv["nace_r2"].isin(sector_list))].set_index("nace_r2")
                g_tot0 = piv[(piv["geo_code"] == geo) & (piv["year"] == y0) & (piv["nace_r2"] == "TOTAL")]
                g_tot1 = piv[(piv["geo_code"] == geo) & (piv["year"] == y1) & (piv["nace_r2"] == "TOTAL")]

                if len(g_part0) != len(sector_list) or len(g_part1) != len(sector_list) or g_tot0.empty or g_tot1.empty:
                    continue
                if g_part0[["B1G_CLV20_MEUR", "EMP_DC_THS_HW"]].isna().any().any() or g_part1[["B1G_CLV20_MEUR", "EMP_DC_THS_HW"]].isna().any().any():
                    continue

                h0_sum = float(g_part0["EMP_DC_THS_HW"].sum())
                h1_sum = float(g_part1["EMP_DC_THS_HW"].sum())
                s0 = g_part0["EMP_DC_THS_HW"] / h0_sum
                s1 = g_part1["EMP_DC_THS_HW"] / h1_sum
                p0 = g_part0["prod_clv20_eur_per_hr"]
                p1 = g_part1["prod_clv20_eur_per_hr"]

                p_sum0 = float((s0 * p0).sum())
                p_sum1 = float((s1 * p1).sum())

                dp = p1 - p0
                ds = s1 - s0
                within_eur = float((s0 * dp).sum())
                static_shift_eur = float((p0 * ds).sum())
                dynamic_inter_eur = float((dp * ds).sum())
                total_sum_delta_eur = p_sum1 - p_sum0
                assert abs(total_sum_delta_eur - (within_eur + static_shift_eur + dynamic_inter_eur)) < 1e-7

                if scope_id == "ALL_A10":
                    p_off0 = float(g_tot0["prod_clv20_eur_per_hr"].iloc[0])
                    p_off1 = float(g_tot1["prod_clv20_eur_per_hr"].iloc[0])
                    cum_pct_official = ((p_off1 / p_off0) - 1.0) * 100.0
                else:
                    # For ex-Real Estate (ex-L), the additive 9-sector CLV20 sum is a constructed benchmark
                    # (not an official Eurostat chain-linked aggregate). Do not interpret zero residual as validation.
                    cum_pct_official = (total_sum_delta_eur / p_sum0) * 100.0

                cum_pct_sum = (total_sum_delta_eur / p_sum0) * 100.0
                within_cum_pct = (within_eur / p_sum0) * 100.0
                shift_cum_pct = (static_shift_eur / p_sum0) * 100.0
                inter_cum_pct = (dynamic_inter_eur / p_sum0) * 100.0
                chain_resid_cum_pct = (cum_pct_official - cum_pct_sum) if scope_id == "ALL_A10" else np.nan

                ss_rows.append(
                    {
                        "scope": scope_id,
                        "window": w_label,
                        "start_year": y0,
                        "end_year": y1,
                        "geo_code": geo,
                        "ann_official_b1g_prod_pct": cum_pct_official / n_yrs,
                        "ann_within_sector_pct": within_cum_pct / n_yrs,
                        "ann_static_reallocation_pct": shift_cum_pct / n_yrs,
                        "ann_dynamic_interaction_pct": inter_cum_pct / n_yrs,
                        "ann_total_reallocation_pct": (shift_cum_pct + inter_cum_pct) / n_yrs,
                        "ann_chain_nonadditivity_resid_pct": chain_resid_cum_pct / n_yrs,
                        "cum_official_b1g_prod_pct": cum_pct_official,
                        "cum_within_sector_pct": within_cum_pct,
                        "cum_total_reallocation_pct": shift_cum_pct + inter_cum_pct,
                    }
                )

    ss_df = pd.DataFrame(ss_rows)
    ss_df.to_csv(PROCESSED_DIR / "summary_nace_shift_share.csv", index=False)

    print("\n=== H5: NACE A*10 HOURLY GVA PRODUCTIVITY SHIFT-SHARE DECOMPOSITION (ANNUALIZED % / YR) ===")
    print(ss_df[ss_df["geo_code"].isin(["ES", "EA20", "EU27_2020", "DE", "IT", "FR"])].to_string(index=False))

    # --- 1B. Sensitivity across 3 shift-share specifications on EX_REAL_ESTATE_L ---
    sens_rows = []
    for w_label, y0, y1 in [
        ("1998-2007 (Wave 1)", 1998, 2007),
        ("2016-2025 (Wave 2 Full)", 2016, 2025),
        ("2019-2025 (Wave 2 Clean Base)", 2019, 2025),
    ]:
        n_yrs = y1 - y0
        for geo in ["ES", "EA20", "EU27_2020", "DE", "FR", "IT", "PT"]:
            g0 = piv[(piv["geo_code"] == geo) & (piv["year"] == y0) & (piv["nace_r2"].isin(non_re_codes))].set_index("nace_r2")
            g1 = piv[(piv["geo_code"] == geo) & (piv["year"] == y1) & (piv["nace_r2"].isin(non_re_codes))].set_index("nace_r2")
            if len(g0) != len(non_re_codes) or len(g1) != len(non_re_codes):
                continue
            if g0[["B1G_CLV20_MEUR", "EMP_DC_THS_HW"]].isna().any().any() or g1[["B1G_CLV20_MEUR", "EMP_DC_THS_HW"]].isna().any().any():
                continue

            s0 = g0["EMP_DC_THS_HW"] / g0["EMP_DC_THS_HW"].sum()
            s1 = g1["EMP_DC_THS_HW"] / g1["EMP_DC_THS_HW"].sum()
            p0 = g0["prod_clv20_eur_per_hr"]
            p1 = g1["prod_clv20_eur_per_hr"]
            p_sum0 = float((s0 * p0).sum())
            dp = p1 - p0
            ds = s1 - s0

            # Method 1: Endpoint Laspeyres (dynamic interaction assigned to reallocation)
            w1 = float((s0 * dp).sum()) / p_sum0 * 100.0 / n_yrs
            r1 = float((p0 * ds).sum() + (dp * ds).sum()) / p_sum0 * 100.0 / n_yrs
            sens_rows.append(
                {
                    "method": "ENDPOINT_LASPEYRES",
                    "window": w_label,
                    "geo_code": geo,
                    "ann_total_pp_yr": w1 + r1,
                    "ann_within_pp_yr": w1,
                    "ann_reallocation_pp_yr": r1,
                    "within_share_of_total_pct": (w1 / (w1 + r1) * 100.0) if abs(w1 + r1) > 1e-9 else np.nan,
                }
            )

            # Method 2: Symmetric midpoint (Shapley 50/50 split of dynamic interaction)
            s_bar = 0.5 * (s0 + s1)
            p_bar = 0.5 * (p0 + p1)
            w2 = float((s_bar * dp).sum()) / p_sum0 * 100.0 / n_yrs
            r2 = float((p_bar * ds).sum()) / p_sum0 * 100.0 / n_yrs
            sens_rows.append(
                {
                    "method": "SYMMETRIC_MIDPOINT",
                    "window": w_label,
                    "geo_code": geo,
                    "ann_total_pp_yr": w2 + r2,
                    "ann_within_pp_yr": w2,
                    "ann_reallocation_pp_yr": r2,
                    "within_share_of_total_pct": (w2 / (w2 + r2) * 100.0) if abs(w2 + r2) > 1e-9 else np.nan,
                }
            )

            # Method 3: Annual previous-year-price (PYP) chain shift-share
            ann_w_list = []
            ann_r_list = []
            ann_t_list = []
            chain_ok = True
            for t in range(y0 + 1, y1 + 1):
                gt0 = piv[(piv["geo_code"] == geo) & (piv["year"] == t - 1) & (piv["nace_r2"].isin(non_re_codes))].set_index("nace_r2")
                gt1 = piv[(piv["geo_code"] == geo) & (piv["year"] == t) & (piv["nace_r2"].isin(non_re_codes))].set_index("nace_r2")
                req_cols = ["B1G_CP_MEUR", "B1G_CLV20_MEUR", "EMP_DC_THS_HW"]
                if len(gt0) != len(non_re_codes) or len(gt1) != len(non_re_codes) or gt0[req_cols].isna().any().any() or gt1[req_cols].isna().any().any():
                    chain_ok = False
                    break
                y_cp0 = gt0["B1G_CP_MEUR"]
                vol_ratio = gt1["B1G_CLV20_MEUR"] / gt0["B1G_CLV20_MEUR"]
                y_pyp1 = y_cp0 * vol_ratio

                h0_t = float(gt0["EMP_DC_THS_HW"].sum())
                h1_t = float(gt1["EMP_DC_THS_HW"].sum())
                st0 = gt0["EMP_DC_THS_HW"] / h0_t
                st1 = gt1["EMP_DC_THS_HW"] / h1_t

                pt0_cp = (y_cp0 / gt0["EMP_DC_THS_HW"]) * 1000.0
                pt1_pyp = (y_pyp1 / gt1["EMP_DC_THS_HW"]) * 1000.0
                p_agg0 = (float(y_cp0.sum()) / h0_t) * 1000.0

                st_bar = 0.5 * (st0 + st1)
                pt_bar = 0.5 * (pt0_cp + pt1_pyp)
                wt = float((st_bar * (pt1_pyp - pt0_cp)).sum()) / p_agg0 * 100.0
                rt = float((pt_bar * (st1 - st0)).sum()) / p_agg0 * 100.0
                ann_w_list.append(wt)
                ann_r_list.append(rt)
                ann_t_list.append(wt + rt)

            if chain_ok:
                w3 = float(np.mean(ann_w_list))
                r3 = float(np.mean(ann_r_list))
                t3 = float(np.mean(ann_t_list))
                sens_rows.append(
                    {
                        "method": "ANNUAL_PYP_CHAIN",
                        "window": w_label,
                        "geo_code": geo,
                        "ann_total_pp_yr": t3,
                        "ann_within_pp_yr": w3,
                        "ann_reallocation_pp_yr": r3,
                        "within_share_of_total_pct": (w3 / t3 * 100.0) if abs(t3) > 1e-9 else np.nan,
                    }
                )

    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(PROCESSED_DIR / "summary_nace_shift_share_sensitivity.csv", index=False)
    print("\n=== H5-SENSITIVITY: 3 SHIFT-SHARE ESTIMATORS FOR SPAIN (EX_REAL_ESTATE_L, PP / YR) ===")
    print(sens_df[sens_df["geo_code"] == "ES"].to_string(index=False))

    # --- 1C. Relative productivity catch-up decomposition (Spain vs. Euro Area) ---
    exl = ss_df[ss_df["scope"] == "EX_REAL_ESTATE_L"].set_index(["window", "geo_code"])["ann_official_b1g_prod_pct"]
    catch_rows = []
    for base_w, cmp_w in [
        ("1998-2007 (Wave 1)", "2019-2025 (Wave 2 Clean Base)"),
        ("1998-2007 (Wave 1)", "2016-2025 (Wave 2 Full)"),
    ]:
        es_b, es_c = float(exl.loc[(base_w, "ES")]), float(exl.loc[(cmp_w, "ES")])
        ea_b, ea_c = float(exl.loc[(base_w, "EA20")]), float(exl.loc[(cmp_w, "EA20")])
        gap_b = es_b - ea_b
        gap_c = es_c - ea_c
        d_es = es_c - es_b
        d_ea = ea_c - ea_b
        d_gap = gap_c - gap_b
        catch_rows.append(
            {
                "scope": "EX_REAL_ESTATE_L",
                "base_window": base_w,
                "compare_window": cmp_w,
                "es_base_pct_yr": es_b,
                "es_compare_pct_yr": es_c,
                "es_change_pp": d_es,
                "ea20_base_pct_yr": ea_b,
                "ea20_compare_pct_yr": ea_c,
                "ea20_change_pp": d_ea,
                "gap_base_pp": gap_b,
                "gap_compare_pp": gap_c,
                "gap_narrowing_pp": d_gap,
                "spain_accel_share_pct": (d_es / d_gap) * 100.0,
                "ea20_decel_share_pct": (-d_ea / d_gap) * 100.0,
            }
        )
    catch_df = pd.DataFrame(catch_rows)
    catch_df.to_csv(PROCESSED_DIR / "summary_productivity_catchup_decomposition.csv", index=False)
    print("\n=== H5-CATCHUP: SPAIN VS. EURO AREA PRODUCTIVITY-GAP NARROWING DECOMPOSITION ===")
    print(catch_df.to_string(index=False))

    # --- 1D. Per-industry shift-share attribution for Spain (9 non-RE industries) ---
    ind_rows = []
    for w_lbl, y0, y1 in [("1998-2007", 1998, 2007), ("2019-2025", 2019, 2025)]:
        n_yrs = y1 - y0
        g0 = piv[(piv["geo_code"] == "ES") & (piv["year"] == y0) & (piv["nace_r2"].isin(non_re_codes))].set_index("nace_r2")
        g1 = piv[(piv["geo_code"] == "ES") & (piv["year"] == y1) & (piv["nace_r2"].isin(non_re_codes))].set_index("nace_r2")
        s0 = g0["EMP_DC_THS_HW"] / g0["EMP_DC_THS_HW"].sum()
        s1 = g1["EMP_DC_THS_HW"] / g1["EMP_DC_THS_HW"].sum()
        p0 = g0["prod_clv20_eur_per_hr"]
        p1 = g1["prod_clv20_eur_per_hr"]
        p_sum0 = float((s0 * p0).sum())
        tot_dyn = float(((p1 - p0) * (s1 - s0)).sum()) / p_sum0 * 100.0 / n_yrs
        for code in non_re_codes:
            dp_i = float(p1.loc[code] - p0.loc[code])
            ds_i = float(s1.loc[code] - s0.loc[code])
            w_i = float(s0.loc[code]) * dp_i / p_sum0 * 100.0 / n_yrs
            st_i = float(p0.loc[code]) * ds_i / p_sum0 * 100.0 / n_yrs
            dy_i = dp_i * ds_i / p_sum0 * 100.0 / n_yrs
            ind_rows.append(
                {
                    "window": w_lbl,
                    "nace_r2": code,
                    "sector_en": NACE_LABELS_EN[code],
                    "within_pp_yr": w_i,
                    "static_pp_yr": st_i,
                    "dynamic_pp_yr": dy_i,
                    "total_reallocation_pp_yr": st_i + dy_i,
                    "share_of_total_dynamic_pct": (dy_i / tot_dyn * 100.0) if abs(tot_dyn) > 1e-9 else np.nan,
                }
            )
    ind_df = pd.DataFrame(ind_rows)
    ind_df.to_csv(PROCESSED_DIR / "summary_spain_shift_share_by_industry.csv", index=False)
    print("\n=== H5-INDUSTRY: SPAIN 1998-2007 DYNAMIC INTERACTION BY INDUSTRY (EX_REAL_ESTATE_L) ===")
    print(
        ind_df[ind_df["window"] == "1998-2007"]
        .sort_values("dynamic_pp_yr")
        [["nace_r2", "within_pp_yr", "static_pp_yr", "dynamic_pp_yr", "share_of_total_dynamic_pct"]]
        .to_string(index=False)
    )

    # Export detailed Spain sector profile across 1998-2007 vs 2019-2025 (including D11 & H7 sectoral real compensation!)
    hicp = pd.read_parquet(PROCESSED_DIR / "eurostat_hicp_annual.parquet")
    hicp_piv = hicp.pivot(index="year", columns="geo_code", values="value")

    es_sec = piv[(piv["geo_code"] == "ES") & (piv["nace_r2"].isin([*NACE_A10_PARTITION, "TOTAL"]))].copy()
    es_hicp_2025 = float(hicp_piv.loc[2025, "ES"])
    es_sec["hicp_to_2025"] = es_sec["year"].map(lambda y: es_hicp_2025 / float(hicp_piv.loc[y, "ES"]) if y in hicp_piv.index and pd.notna(hicp_piv.loc[y, "ES"]) else np.nan)
    es_sec["comp_real_hicp25_eur_per_sal_hr"] = es_sec["comp_nom_eur_per_sal_hr"] * es_sec["hicp_to_2025"]
    es_sec["wages_d11_real_hicp25_eur_per_sal_hr"] = es_sec["wages_d11_nom_eur_per_sal_hr"] * es_sec["hicp_to_2025"]
    es_sec.to_csv(PROCESSED_DIR / "summary_spain_nace_a10_panel.csv", index=False)

    # Sectoral comparison table for Spain (1998-2007 vs 2019-2025)
    prof_rows = []
    for w_lbl, y0, y1 in [("1998-2007", 1998, 2007), ("2019-2025", 2019, 2025)]:
        s0_df = es_sec[es_sec["year"] == y0].set_index("nace_r2")
        s1_df = es_sec[es_sec["year"] == y1].set_index("nace_r2")
        tot_h0 = float(s0_df.loc[list(NACE_A10_PARTITION), "EMP_DC_THS_HW"].sum())
        tot_h1 = float(s1_df.loc[list(NACE_A10_PARTITION), "EMP_DC_THS_HW"].sum())
        n_yrs = y1 - y0
        for code in [*NACE_A10_PARTITION, "TOTAL"]:
            r0, r1 = s0_df.loc[code], s1_df.loc[code]
            sh0 = (float(r0["EMP_DC_THS_HW"]) / tot_h0) * 100.0 if code != "TOTAL" else 100.0
            sh1 = (float(r1["EMP_DC_THS_HW"]) / tot_h1) * 100.0 if code != "TOTAL" else 100.0
            d11_log = (
                (np.log(r1["wages_d11_real_hicp25_eur_per_sal_hr"] / r0["wages_d11_real_hicp25_eur_per_sal_hr"]) / n_yrs)
                * 100.0
                if pd.notna(r0["wages_d11_real_hicp25_eur_per_sal_hr"]) and pd.notna(r1["wages_d11_real_hicp25_eur_per_sal_hr"])
                else np.nan
            )
            prof_rows.append(
                {
                    "window": w_lbl,
                    "nace_r2": code,
                    "sector_en": NACE_LABELS_EN.get(code, "Total Economy"),
                    "hours_share_start_pct": sh0,
                    "hours_share_end_pct": sh1,
                    "delta_hours_share_pp": sh1 - sh0,
                    "cum_hours_growth_pct": ((float(r1["EMP_DC_THS_HW"]) / float(r0["EMP_DC_THS_HW"])) - 1.0) * 100.0,
                    "prod_start_clv20_eur_hr": float(r0["prod_clv20_eur_per_hr"]),
                    "prod_end_clv20_eur_hr": float(r1["prod_clv20_eur_per_hr"]),
                    "ann_prod_log_pct": (np.log(r1["prod_clv20_eur_per_hr"] / r0["prod_clv20_eur_per_hr"]) / n_yrs) * 100.0,
                    "ann_real_hicp_comp_hr_log_pct": (
                        np.log(r1["comp_real_hicp25_eur_per_sal_hr"] / r0["comp_real_hicp25_eur_per_sal_hr"]) / n_yrs
                    )
                    * 100.0,
                    "ann_real_hicp_d11_hr_log_pct": d11_log,
                    "ann_real_product_comp_hr_log_pct": (
                        np.log(r1["comp_product_clv20_eur_per_sal_hr"] / r0["comp_product_clv20_eur_per_sal_hr"]) / n_yrs
                    )
                    * 100.0,
                    "comp_real_hicp25_start_eur_hr": float(r0["comp_real_hicp25_eur_per_sal_hr"]),
                    "comp_real_hicp25_end_eur_hr": float(r1["comp_real_hicp25_eur_per_sal_hr"]),
                    "wages_d11_real_hicp25_start_eur_hr": float(r0["wages_d11_real_hicp25_eur_per_sal_hr"]) if pd.notna(r0["wages_d11_real_hicp25_eur_per_sal_hr"]) else np.nan,
                    "wages_d11_real_hicp25_end_eur_hr": float(r1["wages_d11_real_hicp25_eur_per_sal_hr"]) if pd.notna(r1["wages_d11_real_hicp25_eur_per_sal_hr"]) else np.nan,
                    "adj_labor_share_start_pct": float(r0["adj_labor_share_pct"]),
                    "adj_labor_share_end_pct": float(r1["adj_labor_share_pct"]),
                }
            )

    prof_df = pd.DataFrame(prof_rows)
    prof_df.to_csv(PROCESSED_DIR / "summary_spain_sectoral_wages_and_shifts.csv", index=False)

    print("\n=== H5 & H7-SECTORAL: SPAIN NACE A*10 SHIFTS, PRODUCTIVITY, & REAL HOURLY COMPENSATION (D1 & D11) ===")
    print(prof_df[prof_df["window"] == "2019-2025"].to_string(index=False))

    # --- 1E. Cross-sector OLS / WLS regression (2019-2025, 10 NACE industries) ---
    s19_ols = prof_df[(prof_df["window"] == "2019-2025") & (prof_df["nace_r2"] != "TOTAL")].copy()

    def _fit_wls(x_arr: np.ndarray, y_arr: np.ndarray, w_arr: np.ndarray | None = None) -> tuple[float, float, float, float]:
        if w_arr is None:
            lr = stats.linregress(x_arr, y_arr)
            return float(lr.slope), float(lr.intercept), float(lr.rvalue), float(lr.pvalue)
        w = w_arr / w_arr.sum()
        xm = float(np.sum(w * x_arr))
        ym = float(np.sum(w * y_arr))
        cov_xy = float(np.sum(w * (x_arr - xm) * (y_arr - ym)))
        var_x = float(np.sum(w * (x_arr - xm) ** 2))
        var_y = float(np.sum(w * (y_arr - ym) ** 2))
        slope = cov_xy / var_x
        intercept = ym - slope * xm
        r_val = cov_xy / np.sqrt(var_x * var_y)
        n = len(x_arr)
        t_stat = r_val * np.sqrt((n - 2) / max(1e-12, 1.0 - r_val ** 2))
        p_val = float(2.0 * stats.t.sf(abs(t_stat), df=n - 2))
        return float(slope), float(intercept), float(r_val), p_val

    ols_specs = [
        ("ALL_10_UNWEIGHTED", s19_ols, "ann_real_hicp_comp_hr_log_pct", None),
        ("WEIGHTED_2019_HOURS", s19_ols, "ann_real_hicp_comp_hr_log_pct", "hours_share_start_pct"),
        ("WEIGHTED_2025_HOURS", s19_ols, "ann_real_hicp_comp_hr_log_pct", "hours_share_end_pct"),
        ("EX_REAL_ESTATE_L", s19_ols[s19_ols["nace_r2"] != "L"], "ann_real_hicp_comp_hr_log_pct", None),
        ("EX_INFO_TECH_J", s19_ols[s19_ols["nace_r2"] != "J"], "ann_real_hicp_comp_hr_log_pct", None),
        ("EX_AGRICULTURE_A", s19_ols[s19_ols["nace_r2"] != "A"], "ann_real_hicp_comp_hr_log_pct", None),
        ("ALL_10_UNWEIGHTED_D11", s19_ols.dropna(subset=["ann_real_hicp_d11_hr_log_pct"]), "ann_real_hicp_d11_hr_log_pct", None),
    ]
    ols_rows = []
    for spec_name, df_s, y_col, w_col in ols_specs:
        xv = df_s["cum_hours_growth_pct"].to_numpy(dtype=float)
        yv = df_s[y_col].to_numpy(dtype=float)
        wv = df_s[w_col].to_numpy(dtype=float) if w_col else None
        slope, intercept, r_val, p_val = _fit_wls(xv, yv, wv)
        ols_rows.append(
            {
                "spec": spec_name,
                "y_metric": y_col,
                "n_obs": len(df_s),
                "slope": slope,
                "intercept": intercept,
                "pearson_r": r_val,
                "p_value": p_val,
            }
        )
    ols_df = pd.DataFrame(ols_rows)
    ols_df.to_csv(PROCESSED_DIR / "summary_sectoral_hours_wage_ols.csv", index=False)
    print("\n=== H7-SECTORAL OLS/WLS: HOURS GROWTH VS. REAL HOURLY COMPENSATION (2019-2025) ===")
    print(ols_df.to_string(index=False))

    # Also export Spain vs EA20 / DE / FR / IT TOTAL real HICP hourly compensation (D1 & D11, 1996-2025)
    tot_peers = piv[(piv["nace_r2"] == "TOTAL") & (piv["year"].between(1996, 2025))].copy()
    peer_rows = []
    for _, r in tot_peers.iterrows():
        g, y = r["geo_code"], int(r["year"])
        if g in hicp_piv.columns and y in hicp_piv.index and pd.notna(hicp_piv.loc[y, g]) and pd.notna(hicp_piv.loc[2025, g]):
            defl = float(hicp_piv.loc[2025, g]) / float(hicp_piv.loc[y, g])
            real_c = float(r["comp_nom_eur_per_sal_hr"]) * defl
            real_d11 = float(r["wages_d11_nom_eur_per_sal_hr"]) * defl if pd.notna(r["wages_d11_nom_eur_per_sal_hr"]) else np.nan
        else:
            real_c = np.nan
            real_d11 = np.nan
        peer_rows.append(
            {
                "geo_code": g,
                "year": y,
                "prod_clv20_eur_per_hr": float(r["prod_clv20_eur_per_hr"]),
                "comp_nom_eur_per_sal_hr": float(r["comp_nom_eur_per_sal_hr"]),
                "comp_real_hicp25_eur_per_sal_hr": real_c,
                "wages_d11_nom_eur_per_sal_hr": float(r["wages_d11_nom_eur_per_sal_hr"]) if pd.notna(r["wages_d11_nom_eur_per_sal_hr"]) else np.nan,
                "wages_d11_real_hicp25_eur_per_sal_hr": real_d11,
                "comp_product_clv20_eur_per_sal_hr": float(r["comp_product_clv20_eur_per_sal_hr"]),
                "adj_labor_share_pct": float(r["adj_labor_share_pct"]),
            }
        )
    peer_comp_df = pd.DataFrame(peer_rows).sort_values(["geo_code", "year"])
    peer_comp_df.to_csv(PROCESSED_DIR / "summary_eu_hourly_comp_and_prod.csv", index=False)
    return ss_df, prof_df


def compute_chain_linked_capital_and_housing_intensity() -> pd.DataFrame:
    """Audit H6: Official chain-linked Net Fixed Capital Stocks (`nama_10_nfa_st` CLV20_MEUR) & Real GFCF (`nama_10_an6`).

    Uses official Eurostat/INE `CLV20_MEUR` net capital stocks (`N11N` Total, `N111N` Dwellings,
    `N112N` Non-residential buildings/structures, `N11MN` Machinery & equipment, `N1132N` ICT, `N117N` IP)
    paired with National Accounts `hours_emp_dc_ths_hw` and `pop_ths_per`, plus real annual GFCF (`1995-2025`).
    For the composite non-residential productive stock (`N112N + N11MN + N115N + N117N`), values are exact in the
    2020 reference year and near-additive across 1995-2024 (we also report each official atomic CLV20 asset series).
    """
    nfa = pd.read_parquet(PROCESSED_DIR / "eurostat_net_capital_stocks.parquet")
    nfa_clv = nfa[nfa["unit"] == "CLV20_MEUR"].pivot_table(
        index=["geo_code", "year"], columns="asset10", values="value", aggfunc="first"
    ).reset_index()

    gfcf = pd.read_parquet(PROCESSED_DIR / "eurostat_gfcf_by_asset.parquet")
    gfcf_clv = gfcf[
        (gfcf["unit"] == "CLV20_MEUR") & (gfcf["asset10"].isin(["N11G", "N111G", "N112G", "N11MG", "N117G"]))
    ].pivot_table(
        index=["geo_code", "year"], columns="asset10", values="value", aggfunc="first"
    ).reset_index()

    macro = pd.read_parquet(PROCESSED_DIR / "eurostat_macro_panel.parquet")[
        ["geo_code", "year", "hours_emp_dc_ths_hw", "pop_ths_per", "emp_dc_ths_per", "gdp_real_clv20_meur"]
    ]

    merged = macro.merge(nfa_clv, on=["geo_code", "year"], how="left").merge(
        gfcf_clv, on=["geo_code", "year"], how="left"
    )
    merged = merged[merged["year"].between(1995, 2025)].sort_values(["geo_code", "year"]).reset_index(drop=True)

    # Composite non-residential productive net capital (sum of 4 non-dwelling CLV20 sub-assets; exact in 2020)
    merged["nonres_prod_net_clv20_meur"] = (
        merged["N112N"] + merged["N11MN"] + merged["N115N"].fillna(0.0) + merged["N117N"]
    )

    # Per-hour & per-resident capital ratios (CLV20 EUR)
    merged["total_net_cap_per_hr_eur"] = (merged["N11N"] / merged["hours_emp_dc_ths_hw"]) * 1000.0
    merged["nonres_prod_cap_per_hr_eur"] = (
        merged["nonres_prod_net_clv20_meur"] / merged["hours_emp_dc_ths_hw"]
    ) * 1000.0
    merged["machinery_net_cap_per_hr_eur"] = (merged["N11MN"] / merged["hours_emp_dc_ths_hw"]) * 1000.0
    merged["structures_net_cap_per_hr_eur"] = (merged["N112N"] / merged["hours_emp_dc_ths_hw"]) * 1000.0
    merged["ipp_net_cap_per_hr_eur"] = (merged["N117N"] / merged["hours_emp_dc_ths_hw"]) * 1000.0
    merged["dwellings_net_cap_per_res_eur"] = (merged["N111N"] / merged["pop_ths_per"]) * 1000.0

    # Annual real GFCF investment flows per resident / per hour (available through 2025!)
    merged["dwelling_gfcf_per_res_eur"] = (merged["N111G"] / merged["pop_ths_per"]) * 1000.0
    merged["nonres_gfcf_per_hr_eur"] = ((merged["N11G"] - merged["N111G"]) / merged["hours_emp_dc_ths_hw"]) * 1000.0

    merged.to_csv(PROCESSED_DIR / "summary_eu_capital_and_housing_panel.csv", index=False)

    es = merged[merged["geo_code"] == "ES"].copy()
    for base_y in (1998, 2019):
        b = es[es["year"] == base_y].iloc[0]
        for c, short in [
            ("nonres_prod_cap_per_hr_eur", "prod_cap_hr"),
            ("machinery_net_cap_per_hr_eur", "mach_cap_hr"),
            ("ipp_net_cap_per_hr_eur", "ipp_cap_hr"),
            ("dwellings_net_cap_per_res_eur", "housing_cap_pc"),
            ("dwelling_gfcf_per_res_eur", "housing_gfcf_pc"),
            ("nonres_gfcf_per_hr_eur", "nonres_gfcf_hr"),
        ]:
            es[f"idx_{base_y}_{short}"] = (es[c] / float(b[c])) * 100.0

    es.to_csv(PROCESSED_DIR / "summary_spain_capital_and_housing_intensity.csv", index=False)

    print("\n=== H6: OFFICIAL CLV20 NET CAPITAL & GFCF INTENSITY IN SPAIN (1995-2025, CLV20 EUR) ===")
    print(
        es[es["year"].isin([1995, 1998, 2007, 2013, 2016, 2019, 2022, 2024, 2025])][
            [
                "year",
                "nonres_prod_cap_per_hr_eur",
                "machinery_net_cap_per_hr_eur",
                "ipp_net_cap_per_hr_eur",
                "dwellings_net_cap_per_res_eur",
                "dwelling_gfcf_per_res_eur",
                "nonres_gfcf_per_hr_eur",
            ]
        ].to_string(index=False)
    )

    print("\n=== PEER COMPARISON: 2019->2024 % CHANGE IN NET CAPITAL PER HOUR & DWELLING GFCF PER RESIDENT ===")
    p19 = merged[merged["year"] == 2019].set_index("geo_code")
    p24 = merged[merged["year"] == 2024].set_index("geo_code")
    p25 = merged[merged["year"] == 2025].set_index("geo_code")
    comp_rows = []
    for g in ["ES", "EA20", "DE", "FR", "IT", "PT"]:
        if g not in p19.index or g not in p24.index:
            continue
        comp_rows.append(
            {
                "geo_code": g,
                "pct_nonres_cap_hr_19_24": ((p24.loc[g, "nonres_prod_cap_per_hr_eur"] / p19.loc[g, "nonres_prod_cap_per_hr_eur"]) - 1.0) * 100.0,
                "pct_mach_cap_hr_19_24": ((p24.loc[g, "machinery_net_cap_per_hr_eur"] / p19.loc[g, "machinery_net_cap_per_hr_eur"]) - 1.0) * 100.0,
                "pct_dwell_stock_pc_19_24": ((p24.loc[g, "dwellings_net_cap_per_res_eur"] / p19.loc[g, "dwellings_net_cap_per_res_eur"]) - 1.0) * 100.0,
                "pct_dwell_gfcf_pc_19_25": ((p25.loc[g, "dwelling_gfcf_per_res_eur"] / p19.loc[g, "dwelling_gfcf_per_res_eur"]) - 1.0) * 100.0
                if g in p25.index
                else np.nan,
            }
        )
    print(pd.DataFrame(comp_rows).to_string(index=False))

    # --- 2B. Reproducible 3-way capital chain validation (INE 69074 PYP chain vs Eurostat CLV20) ---
    cap = pd.read_parquet(PROCESSED_DIR / "ine_capital_stocks_69074.parquet")
    cap_tot = cap[
        (cap["stock_type"] == "NET_STOCK")
        & (cap["cnae_total"] == "Total CNAE")
        & (cap["cnae_a10"] == "")
        & (cap["cnae_a21"] == "")
        & (cap["asset_l3"] == "")
    ].copy()
    an11 = cap_tot[(cap_tot["asset_l1"] == "AN.11 Activos fijos") & (cap_tot["asset_l2"] == "")].pivot(
        index="year", columns="valuation_basis", values="value"
    )
    an111 = cap_tot[cap_tot["asset_l2"] == "AN.111 Viviendas"].pivot(
        index="year", columns="valuation_basis", values="value"
    )
    nonres_cr = an11["CURRENT_REPLACEMENT_MEUR"] - an111["CURRENT_REPLACEMENT_MEUR"]
    nonres_pyp = an11["PREV_YEAR_REPLACEMENT_MEUR"] - an111["PREV_YEAR_REPLACEMENT_MEUR"]

    # Exact Laspeyres annual chaining referenced to 2020 = nonres_cr[2020]
    years_sorted = sorted(nonres_cr.index.tolist())
    chained: dict[int, float] = {2020: float(nonres_cr.loc[2020])}
    for y in range(2021, max(years_sorted) + 1):
        chained[y] = chained[y - 1] * (float(nonres_pyp.loc[y]) / float(nonres_cr.loc[y - 1]))
    for y in range(2019, min(years_sorted) - 1, -1):
        chained[y] = chained[y + 1] / (float(nonres_pyp.loc[y + 1]) / float(nonres_cr.loc[y]))

    es_idx = es.set_index("year").copy()
    es_idx["ine_chained_nonres_clv20_meur"] = pd.Series(chained)
    es_idx["sub_nonres_clv20_meur"] = es_idx["N11N"] - es_idx["N111N"]

    val_rows = []
    for y0, y1 in [(2007, 2013), (2016, 2024), (2019, 2024), (2022, 2024)]:
        hr_pct = ((es_idx.loc[y1, "hours_emp_dc_ths_hw"] / es_idx.loc[y0, "hours_emp_dc_ths_hw"]) - 1.0) * 100.0
        sum_stk_pct = ((es_idx.loc[y1, "nonres_prod_net_clv20_meur"] / es_idx.loc[y0, "nonres_prod_net_clv20_meur"]) - 1.0) * 100.0
        sub_stk_pct = ((es_idx.loc[y1, "sub_nonres_clv20_meur"] / es_idx.loc[y0, "sub_nonres_clv20_meur"]) - 1.0) * 100.0
        chn_stk_pct = ((es_idx.loc[y1, "ine_chained_nonres_clv20_meur"] / es_idx.loc[y0, "ine_chained_nonres_clv20_meur"]) - 1.0) * 100.0

        val_rows.append(
            {
                "window": f"{y0}-{y1}",
                "metric_family": "NONRES_NET_CAPITAL_PER_HR",
                "hours_pct": hr_pct,
                "sum_clv20_stock_pct": sum_stk_pct,
                "sum_clv20_per_hr_pct": ((1 + sum_stk_pct / 100.0) / (1 + hr_pct / 100.0) - 1.0) * 100.0,
                "n11n_minus_n111n_per_hr_pct": ((1 + sub_stk_pct / 100.0) / (1 + hr_pct / 100.0) - 1.0) * 100.0,
                "ine_pyp_chained_stock_pct": chn_stk_pct,
                "ine_pyp_chained_per_hr_pct": ((1 + chn_stk_pct / 100.0) / (1 + hr_pct / 100.0) - 1.0) * 100.0,
                "dwelling_gfcf_agg_pct": np.nan,
                "dwelling_gfcf_per_res_pct": np.nan,
            }
        )

    for y0, y1 in [(2016, 2025), (2019, 2025), (2022, 2025)]:
        g_agg_pct = ((es_idx.loc[y1, "N111G"] / es_idx.loc[y0, "N111G"]) - 1.0) * 100.0
        g_pc_pct = ((es_idx.loc[y1, "dwelling_gfcf_per_res_eur"] / es_idx.loc[y0, "dwelling_gfcf_per_res_eur"]) - 1.0) * 100.0
        val_rows.append(
            {
                "window": f"{y0}-{y1}",
                "metric_family": "DWELLING_GFCF",
                "hours_pct": np.nan,
                "sum_clv20_stock_pct": np.nan,
                "sum_clv20_per_hr_pct": np.nan,
                "n11n_minus_n111n_per_hr_pct": np.nan,
                "ine_pyp_chained_stock_pct": np.nan,
                "ine_pyp_chained_per_hr_pct": np.nan,
                "dwelling_gfcf_agg_pct": g_agg_pct,
                "dwelling_gfcf_per_res_pct": g_pc_pct,
            }
        )

    val_df = pd.DataFrame(val_rows)
    val_df.to_csv(PROCESSED_DIR / "summary_capital_chain_validation.csv", index=False)
    print("\n=== H6-VALIDATION: 3-WAY CAPITAL CHAIN & MULTI-WINDOW DWELLING GFCF ===")
    print(val_df.to_string(index=False))
    return es


def main() -> None:
    compute_nace_shift_share_decomposition()
    compute_chain_linked_capital_and_housing_intensity()


if __name__ == "__main__":
    main()
