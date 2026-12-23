"""Ingest Eurostat EU-LFS labor market & education indicators by country of birth, plus HICP deflator.

Official Eurostat Datasets:
- `lfsa_argacob`: Activity rates by sex, age and country of birth (%).
- `lfsa_ergacob`: Employment rates by sex, age and country of birth (%).
- `lfsa_urgacob`: Unemployment rates by sex, age and country of birth (%).
- `lfsa_etpgacob`: Temporary employees as percentage of the total number of employees, by sex, age and country of birth (%).
- `lfsa_eppgacob`: Part-time employment as percentage of the total employment, by sex, age and country of birth (%).
- `edat_lfs_9912`: Population by educational attainment level, sex, age and country of birth (%).
- `prc_hicp_aind`: HICP - annual data (average index `INX_A_AVG`, `CP00` all-items) for real-wage deflation.
"""

from __future__ import annotations

import pandas as pd

from src.config import EU_COUNTERFACTUAL_PEERS, PROCESSED_DIR
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.validation import print_validation_summary

ORIGIN_CODES = ("TOTAL", "NAT", "FOR", "EU27_2020_FOR", "NEU27_2020_FOR")


def _geo_params() -> list[tuple[str, str]]:
    return [("geo", g) for g in EU_COUNTERFACTUAL_PEERS]


def ingest_lfs_by_country_of_birth() -> pd.DataFrame:
    """Ingest harmonized EU-LFS participation, employment, unemployment, temp, and part-time rates by birthplace."""
    lfs_specs = [
        ("lfsa_argacob", "ACTIVITY_RATE_PCT", "PC", "EU-LFS activity rate (%) by country of birth."),
        ("lfsa_ergacob", "EMPLOYMENT_RATE_PCT", "PC", "EU-LFS employment rate (%) by country of birth."),
        ("lfsa_urgacob", "UNEMPLOYMENT_RATE_PCT", "PC", "EU-LFS unemployment rate (%) by country of birth."),
        ("lfsa_etpgacob", "TEMP_EMPLOYEE_SHARE_PCT", "PC", "EU-LFS temporary employees (% of employees) by country of birth."),
        ("lfsa_eppgacob", "PARTTIME_EMP_SHARE_PCT", "PC", "EU-LFS part-time employment (% of employment) by country of birth."),
    ]

    frames: list[pd.DataFrame] = []
    total_populated = 0

    for ds_code, indicator_id, unit_code, note in lfs_specs:
        params: list[tuple[str, str]] = [
            ("freq", "A"),
            ("sex", "T"),
            ("age", "Y15-64"),
            ("age", "Y25-54"),
            *[("c_birth", c) for c in ORIGIN_CODES],
            *_geo_params(),
        ]
        # Note: lfsa_urgacob offers PC_ACT and PC_POP; explicitly filter unit when needed
        if ds_code == "lfsa_urgacob":
            params.append(("unit", unit_code))
        else:
            params.append(("unit", "PC"))

        raw_path = fetch_eurostat_jsonstat(ds_code, params, notes=note)
        df, n_pop = parse_eurostat_jsonstat(raw_path)
        df["dataset"] = ds_code
        df["indicator"] = indicator_id
        df["origin_basis"] = "country_of_birth"
        df = df.rename(columns={"c_birth": "origin_code"})
        frames.append(df)
        total_populated += n_pop

    combined = pd.concat(frames, ignore_index=True)
    combined["year"] = combined["time_period"].astype(int)
    cols = [
        "freq",
        "dataset",
        "indicator",
        "geo_code",
        "time_period",
        "year",
        "origin_basis",
        "origin_code",
        "age",
        "sex",
        "unit",
        "value",
        "flag",
    ]
    combined = combined[cols].sort_values(["geo_code", "indicator", "origin_code", "age", "year"]).reset_index(drop=True)

    print_validation_summary(
        combined,
        dataset_name="eurostat_lfs_by_cob",
        input_row_count=total_populated,
        primary_keys=["geo_code", "indicator", "origin_code", "age", "sex", "time_period"],
        row_delta_reason="JSON-stat full grid expansion across 5 EU-LFS country-of-birth tables (explicit missing preserved as NaN)",
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "eurostat_lfs_by_cob.parquet"
    combined.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(combined):,} rows)")
    return combined


def ingest_education_by_country_of_birth() -> pd.DataFrame:
    """Ingest Eurostat `edat_lfs_9912` educational attainment (ISCED 0-2, 3-4, 5-8) by country of birth."""
    params: list[tuple[str, str]] = [
        ("freq", "A"),
        ("unit", "PC"),
        ("sex", "T"),
        ("age", "Y25-64"),
        ("age", "Y15-64"),
        *[("isced11", lv) for lv in ("ED0-2", "ED3_4", "ED5-8")],
        *[("c_birth", c) for c in ORIGIN_CODES],
        *_geo_params(),
    ]
    raw_path = fetch_eurostat_jsonstat(
        "edat_lfs_9912",
        params,
        notes="Educational attainment shares (ED0-2 low, ED3_4 medium, ED5-8 tertiary) by country of birth.",
    )
    df, n_pop = parse_eurostat_jsonstat(raw_path)
    df["origin_basis"] = "country_of_birth"
    df = df.rename(columns={"c_birth": "origin_code"})
    df["year"] = df["time_period"].astype(int)
    cols = [
        "freq",
        "geo_code",
        "time_period",
        "year",
        "origin_basis",
        "origin_code",
        "age",
        "sex",
        "isced11",
        "unit",
        "value",
        "flag",
    ]
    df = df[cols].sort_values(["geo_code", "age", "origin_code", "isced11", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_edat_lfs_9912_cob",
        input_row_count=n_pop,
        primary_keys=["geo_code", "age", "sex", "origin_code", "isced11", "time_period"],
        row_delta_reason="JSON-stat grid expansion across ISCED attainment levels and country of birth",
    )

    out_path = PROCESSED_DIR / "eurostat_education_by_cob.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def ingest_hicp_annual() -> pd.DataFrame:
    """Ingest Eurostat `prc_hicp_aind` annual average HICP index (`2015=100`, `CP00` all-items)."""
    params: list[tuple[str, str]] = [
        ("freq", "A"),
        ("coicop", "CP00"),
        ("unit", "INX_A_AVG"),
        *_geo_params(),
    ]
    raw_path = fetch_eurostat_jsonstat(
        "prc_hicp_aind",
        params,
        notes="Annual average All-Items HICP index (INX_A_AVG, 2015=100) for real wage deflation.",
    )
    df, n_pop = parse_eurostat_jsonstat(raw_path)
    df["year"] = df["time_period"].astype(int)
    df = df.sort_values(["geo_code", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_hicp_annual",
        input_row_count=n_pop,
        primary_keys=["geo_code", "coicop", "unit", "time_period"],
        row_delta_reason="JSON-stat grid expansion across peers and years (pre-HICP missing preserved as NaN)",
    )

    out_path = PROCESSED_DIR / "eurostat_hicp_annual.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def ingest_lfs_age_sex_strata() -> pd.DataFrame:
    """Ingest 20-cell 5-year age x sex EU-LFS rates (`lfsa_argacob`, `lfsa_ergacob`) & `migr_pop3ctb` pop weights."""
    age_bands = (
        "Y15-19",
        "Y20-24",
        "Y25-29",
        "Y30-34",
        "Y35-39",
        "Y40-44",
        "Y45-49",
        "Y50-54",
        "Y55-59",
        "Y60-64",
    )
    target_years = ("2019", "2024", "2025")
    origin_subset = ("TOTAL", "NAT", "FOR")
    specs = [
        (
            "lfsa_argacob",
            "ACTIVITY_RATE_PCT",
            "PC",
            "eurostat_lfsa_argacob_age_sex.json",
            "EU-LFS activity rate (%) by 5-year age band, sex, and country of birth (2019, 2024, 2025).",
        ),
        (
            "lfsa_ergacob",
            "EMPLOYMENT_RATE_PCT",
            "PC",
            "eurostat_lfsa_ergacob_age_sex.json",
            "EU-LFS employment rate (%) by 5-year age band, sex, and country of birth (2019, 2024, 2025).",
        ),
        (
            "migr_pop3ctb",
            "POP_JAN1_NR",
            "NR",
            "eurostat_migr_pop3ctb_age_sex.json",
            "January 1 resident population by 5-year age band, sex, and country of birth (2019, 2024, 2025).",
        ),
    ]

    frames: list[pd.DataFrame] = []
    total_populated = 0
    for ds_code, indicator_id, unit_code, raw_fname, note in specs:
        params: list[tuple[str, str]] = [
            ("freq", "A"),
            ("unit", unit_code),
            ("sex", "M"),
            ("sex", "F"),
            *[("age", a) for a in age_bands],
            *[("c_birth", c) for c in origin_subset],
            *[("time", y) for y in target_years],
            *_geo_params(),
        ]
        raw_path = fetch_eurostat_jsonstat(ds_code, params, raw_filename=raw_fname, notes=note)
        df, n_pop = parse_eurostat_jsonstat(raw_path)
        df["dataset"] = ds_code
        df["indicator"] = indicator_id
        df["origin_basis"] = "country_of_birth"
        df = df.rename(columns={"c_birth": "origin_code"})
        frames.append(df)
        total_populated += n_pop

    combined = pd.concat(frames, ignore_index=True)
    combined["year"] = combined["time_period"].astype(int)
    cols = [
        "freq",
        "dataset",
        "indicator",
        "geo_code",
        "time_period",
        "year",
        "origin_basis",
        "origin_code",
        "age",
        "sex",
        "unit",
        "value",
        "flag",
    ]
    combined = (
        combined[cols]
        .sort_values(["geo_code", "indicator", "origin_code", "sex", "age", "year"])
        .reset_index(drop=True)
    )

    print_validation_summary(
        combined,
        dataset_name="eurostat_lfs_age_sex_strata",
        input_row_count=total_populated,
        primary_keys=["geo_code", "indicator", "origin_code", "age", "sex", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 10 five-year age bands x 2 sexes x 3 years (missing cells preserved as NaN)",
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "eurostat_lfs_age_sex_strata.parquet"
    combined.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(combined):,} rows)")
    return combined


def ingest_overqualification_by_cob() -> pd.DataFrame:
    """Ingest Eurostat `lfsa_eoqgac` tertiary overqualification rates (%) by country of birth."""
    params: list[tuple[str, str]] = [
        ("freq", "A"),
        ("unit", "PC"),
        ("sex", "T"),
        ("age", "Y15-64"),
        ("age", "Y25-64"),
        *[("c_birth", c) for c in ORIGIN_CODES],
        *_geo_params(),
    ]
    raw_path = fetch_eurostat_jsonstat(
        "lfsa_eoqgac",
        params,
        notes="Over-qualification rates (% of employed tertiary graduates ISCED 5-8 in ISCO 4-9) by country of birth.",
    )
    df, n_pop = parse_eurostat_jsonstat(raw_path)
    df["origin_basis"] = "country_of_birth"
    df = df.rename(columns={"c_birth": "origin_code"})
    df["year"] = df["time_period"].astype(int)
    cols = [
        "freq",
        "geo_code",
        "time_period",
        "year",
        "origin_basis",
        "origin_code",
        "age",
        "sex",
        "unit",
        "value",
        "flag",
    ]
    df = df[cols].sort_values(["geo_code", "age", "origin_code", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_lfsa_eoqgac_cob",
        input_row_count=n_pop,
        primary_keys=["geo_code", "age", "sex", "origin_code", "time_period"],
        row_delta_reason="JSON-stat grid expansion across peers, ages, country of birth, and years",
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "eurostat_overqualification_by_cob.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def main() -> None:
    ingest_lfs_by_country_of_birth()
    ingest_education_by_country_of_birth()
    ingest_hicp_annual()
    ingest_lfs_age_sex_strata()
    ingest_overqualification_by_cob()


if __name__ == "__main__":
    main()
