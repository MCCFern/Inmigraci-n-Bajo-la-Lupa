"""Ingest Eurostat ESA 2010 National Accounts (GDP, population, employment, hours worked, PPS per capita).

Official Eurostat Datasets:
- `nama_10_gdp`: GDP and main components (output, expenditure and income) — real chain-linked volumes & nominal/PPS.
- `nama_10_pe`: Population and employment (national accounts concept, `THS_PER`).
- `nama_10_a10_e`: Employment by A*10 industry breakdowns (`TOTAL` industry `THS_HW` thousand hours worked & `THS_PER`).
- `nama_10_pc`: Main GDP aggregates per capita (`CLV20_EUR_HAB`, `CP_PPS_EU27_2020_HAB`, `PC_EU27_2020_HAB_MPPS_CP`).
"""

from __future__ import annotations

import pandas as pd

from src.config import EU_COUNTERFACTUAL_PEERS, PROCESSED_DIR
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.validation import print_validation_summary


def _geo_params() -> list[tuple[str, str]]:
    return [("geo", g) for g in EU_COUNTERFACTUAL_PEERS]


def ingest_macro_long() -> pd.DataFrame:
    """Fetch and combine all core macroeconomic National Accounts indicators in tidy long format."""
    # 1. GDP aggregates
    raw_gdp = fetch_eurostat_jsonstat(
        "nama_10_gdp",
        [
            ("freq", "A"),
            ("na_item", "B1GQ"),
            *[("unit", u) for u in ("CLV20_MEUR", "CLV15_MEUR", "CP_MEUR", "CP_MPPS_EU27_2020")],
            *_geo_params(),
        ],
        notes="Annual GDP (B1GQ) in chain-linked volumes (2020 & 2015 ref), current EUR, and PPS EU27_2020.",
    )
    df_gdp, n_gdp = parse_eurostat_jsonstat(raw_gdp)
    df_gdp["dataset"] = "nama_10_gdp"
    df_gdp["metric_id"] = "GDP_" + df_gdp["unit"]

    # 2. Population & employment (persons)
    raw_pe = fetch_eurostat_jsonstat(
        "nama_10_pe",
        [
            ("freq", "A"),
            ("unit", "THS_PER"),
            *[("na_item", item) for item in ("POP_NC", "EMP_DC", "SAL_DC")],
            *_geo_params(),
        ],
        notes="National accounts total population (POP_NC) and domestic employment (EMP_DC, SAL_DC) in thousand persons.",
    )
    df_pe, n_pe = parse_eurostat_jsonstat(raw_pe)
    df_pe["dataset"] = "nama_10_pe"
    df_pe["metric_id"] = df_pe["na_item"] + "_" + df_pe["unit"]

    # 3. Total hours worked (and domestic employment cross-check)
    raw_hw = fetch_eurostat_jsonstat(
        "nama_10_a10_e",
        [
            ("freq", "A"),
            ("nace_r2", "TOTAL"),
            *[("na_item", item) for item in ("EMP_DC", "SAL_DC")],
            *[("unit", u) for u in ("THS_HW", "THS_PER")],
            *_geo_params(),
        ],
        notes="National accounts total hours worked (THS_HW) and persons (THS_PER) across all NACE activities.",
    )
    df_hw, n_hw = parse_eurostat_jsonstat(raw_hw)
    df_hw["dataset"] = "nama_10_a10_e"
    df_hw["metric_id"] = "A10_" + df_hw["na_item"] + "_" + df_hw["unit"]
    df_hw = df_hw.drop(columns=["nace_r2"])

    # 4. Per-capita official benchmarks & EU-27=100 PPS convergence index
    raw_pc = fetch_eurostat_jsonstat(
        "nama_10_pc",
        [
            ("freq", "A"),
            ("na_item", "B1GQ"),
            *[
                ("unit", u)
                for u in (
                    "CLV20_EUR_HAB",
                    "CLV15_EUR_HAB",
                    "CP_PPS_EU27_2020_HAB",
                    "PC_EU27_2020_HAB_MPPS_CP",
                )
            ],
            *_geo_params(),
        ],
        notes="Per-capita real GDP (CLV20/CLV15 EUR) and PPS convergence index (EU27_2020 = 100).",
    )
    df_pc, n_pc = parse_eurostat_jsonstat(raw_pc)
    df_pc["dataset"] = "nama_10_pc"
    df_pc["metric_id"] = "PC_" + df_pc["unit"]

    long_df = pd.concat([df_gdp, df_pe, df_hw, df_pc], ignore_index=True)
    long_df["year"] = long_df["time_period"].astype(int)
    cols = [
        "freq",
        "dataset",
        "metric_id",
        "na_item",
        "unit",
        "geo_code",
        "time_period",
        "year",
        "value",
        "flag",
    ]
    long_df = long_df[cols].sort_values(["geo_code", "metric_id", "year"]).reset_index(drop=True)

    print_validation_summary(
        long_df,
        dataset_name="eurostat_macro_long",
        input_row_count=n_gdp + n_pe + n_hw + n_pc,
        primary_keys=["geo_code", "metric_id", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 4 ESA 2010 tables (explicit missing years preserved as NaN)",
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_long = PROCESSED_DIR / "eurostat_macro_long.parquet"
    long_df.to_parquet(out_long, index=False)
    print(f"[Export] Wrote {out_long} ({len(long_df):,} rows)")
    return long_df


def build_macro_panel(long_df: pd.DataFrame) -> pd.DataFrame:
    """Pivot core macro series into an analytical country-year panel with exact derived ratios."""
    core_metrics = {
        "GDP_CLV20_MEUR": "gdp_real_clv20_meur",
        "GDP_CLV15_MEUR": "gdp_real_clv15_meur",
        "GDP_CP_MEUR": "gdp_nominal_meur",
        "GDP_CP_MPPS_EU27_2020": "gdp_pps_eu27_meur",
        "POP_NC_THS_PER": "pop_ths_per",
        "EMP_DC_THS_PER": "emp_dc_ths_per",
        "A10_EMP_DC_THS_HW": "hours_emp_dc_ths_hw",
        "PC_CLV20_EUR_HAB": "gdp_pc_clv20_eur_official",
        "PC_CP_PPS_EU27_2020_HAB": "gdp_pc_pps_eu27",
        "PC_PC_EU27_2020_HAB_MPPS_CP": "gdp_pc_pps_idx_eu27_100",
    }
    sub = long_df[long_df["metric_id"].isin(core_metrics)].copy()
    sub["col_name"] = sub["metric_id"].map(core_metrics)

    val_piv = sub.pivot_table(
        index=["freq", "geo_code", "time_period", "year"],
        columns="col_name",
        values="value",
        aggfunc="first",
    ).reset_index()

    # Aggregate non-empty flags across the core metrics for each (geo_code, time_period)
    flag_agg = (
        sub.groupby(["geo_code", "time_period"], as_index=False)["flag"]
        .agg(lambda s: ",".join(sorted({f for f in s if f})))
    )
    panel = val_piv.merge(flag_agg, on=["geo_code", "time_period"], how="left")
    panel["flag"] = panel["flag"].fillna("")

    # Derived accounting ratios:
    # GDP_CLV20_MEUR is million EUR (10^6); POP_NC_THS_PER and EMP_DC_THS_PER are thousand persons (10^3);
    # A10_EMP_DC_THS_HW is thousand hours (10^3).
    # Therefore:
    # - EUR per person = (MEUR * 10^6) / (THS_PER * 10^3) = (MEUR / THS_PER) * 1000
    # - EUR per hour   = (MEUR * 10^6) / (THS_HW  * 10^3) = (MEUR / THS_HW)  * 1000
    # - Annual hours per worker = (THS_HW * 10^3) / (THS_PER * 10^3) = THS_HW / THS_PER
    panel["gdp_pc_clv20_eur"] = (panel["gdp_real_clv20_meur"] / panel["pop_ths_per"]) * 1000.0
    panel["gdp_per_worker_clv20_eur"] = (panel["gdp_real_clv20_meur"] / panel["emp_dc_ths_per"]) * 1000.0
    panel["gdp_per_hour_clv20_eur"] = (panel["gdp_real_clv20_meur"] / panel["hours_emp_dc_ths_hw"]) * 1000.0
    panel["emp_to_pop_ratio"] = panel["emp_dc_ths_per"] / panel["pop_ths_per"]
    panel["hours_per_worker"] = panel["hours_emp_dc_ths_hw"] / panel["emp_dc_ths_per"]
    panel["hours_per_capita"] = panel["hours_emp_dc_ths_hw"] / panel["pop_ths_per"]

    panel = panel.sort_values(["geo_code", "year"]).reset_index(drop=True)

    print_validation_summary(
        panel,
        dataset_name="eurostat_macro_panel",
        input_row_count=len(sub),
        primary_keys=["geo_code", "time_period"],
        row_delta_reason="Pivoted 10 core macro metrics from long format into 1 row per (geo_code, year) panel",
    )

    out_panel = PROCESSED_DIR / "eurostat_macro_panel.parquet"
    panel.to_parquet(out_panel, index=False)
    print(f"[Export] Wrote {out_panel} ({len(panel):,} rows)")
    return panel


def main() -> None:
    long_df = ingest_macro_long()
    build_macro_panel(long_df)


if __name__ == "__main__":
    main()
