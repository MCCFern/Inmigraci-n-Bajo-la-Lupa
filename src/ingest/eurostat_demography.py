"""Ingest Eurostat long-horizon demographic balance (1960-2025) and population stocks by origin.

Datasets:
- Eurostat `demo_gind`: Population change - Demographic balance and crude rates at national level.
- Eurostat `migr_pop3ctb`: Population on 1 January by age group, sex and country of birth.
- Eurostat `migr_pop1ctz`: Population on 1 January by age group, sex and citizenship.
"""

from __future__ import annotations

import pandas as pd

from src.config import EU_COUNTERFACTUAL_PEERS, PROCESSED_DIR
from src.ingest.eurostat_utils import (
    fetch_eurostat_jsonstat,
    fetch_eurostat_tsv,
    parse_eurostat_jsonstat,
    parse_eurostat_tsv,
)
from src.ingest.validation import print_validation_summary

PEER_GEOS = "+".join(EU_COUNTERFACTUAL_PEERS.keys())

ORIGIN_GROUP_HARMONIZATION: dict[str, str] = {
    "TOTAL": "TOTAL",
    "NAT": "NATIVE",
    "FOR": "FOREIGN",
    "FOR_STLS": "FOREIGN",
    "EU27_2020_FOR": "EU27_FOREIGN",
    "NEU27_2020_FOR": "NON_EU27_FOREIGN",
    "STLS": "STATELESS",
    "UNK": "UNKNOWN",
}


def ingest_demo_gind() -> pd.DataFrame:
    """Fetch and normalize Eurostat `demo_gind` (1960-present) for Spain and EU peers."""
    raw_path = fetch_eurostat_tsv(
        dataset_code="demo_gind",
        sdmx_key=f"A..{PEER_GEOS}",
        notes="Annual demographic balance (births, deaths, natural change, net migration + adjustment) since 1960.",
    )
    df, wide_rows = parse_eurostat_tsv(raw_path)
    df = df.rename(columns={"indic_de": "indicator"})
    df["year"] = df["time_period"].astype(int)
    df = df.sort_values(["geo_code", "indicator", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_demo_gind",
        input_row_count=wide_rows,
        primary_keys=["geo_code", "indicator", "time_period"],
        row_delta_reason="Wide-to-long reshape across annual columns (zero rows dropped; ':' preserved as NaN)",
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "eurostat_demo_balance.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def ingest_population_by_origin() -> pd.DataFrame:
    """Fetch and harmonize `migr_pop3ctb` (country of birth) and `migr_pop1ctz` (citizenship)."""
    common_params: list[tuple[str, str]] = [
        ("freq", "A"),
        ("unit", "NR"),
        ("sex", "T"),
        *[("age", a) for a in ("TOTAL", "Y_LT15", "Y15-64")],
        *[("geo", g) for g in EU_COUNTERFACTUAL_PEERS],
    ]

    ctb_params = [
        *common_params,
        *[
            ("c_birth", c)
            for c in ("TOTAL", "NAT", "FOR", "EU27_2020_FOR", "NEU27_2020_FOR", "UNK")
        ],
    ]
    raw_ctb = fetch_eurostat_jsonstat(
        dataset_code="migr_pop3ctb",
        query_params=ctb_params,
        notes="Population on 1 Jan by country of birth and major age group (TOTAL, <15, 15-64).",
    )
    df_ctb, pop_ctb = parse_eurostat_jsonstat(raw_ctb)
    df_ctb["origin_basis"] = "country_of_birth"
    df_ctb = df_ctb.rename(columns={"c_birth": "origin_code"})

    ctz_params = [
        *common_params,
        *[
            ("citizen", c)
            for c in ("TOTAL", "NAT", "FOR_STLS", "EU27_2020_FOR", "NEU27_2020_FOR", "STLS", "UNK")
        ],
    ]
    raw_ctz = fetch_eurostat_jsonstat(
        dataset_code="migr_pop1ctz",
        query_params=ctz_params,
        notes="Population on 1 Jan by citizenship and major age group (TOTAL, <15, 15-64).",
    )
    df_ctz, pop_ctz = parse_eurostat_jsonstat(raw_ctz)
    df_ctz["origin_basis"] = "citizenship"
    df_ctz = df_ctz.rename(columns={"citizen": "origin_code"})

    df = pd.concat([df_ctb, df_ctz], ignore_index=True)
    df["origin_group"] = df["origin_code"].map(ORIGIN_GROUP_HARMONIZATION)
    unmapped = df["origin_group"].isna()
    if unmapped.any():
        bad = df.loc[unmapped, "origin_code"].unique().tolist()
        raise ValueError(f"Unmapped origin codes: {bad}")

    # Partition hygiene: mark mutually exclusive components that sum exactly to TOTAL without double-counting
    # - country_of_birth: NAT + FOR + UNK == TOTAL
    # - citizenship:      NAT + FOR_STLS + UNK == TOTAL (STLS & EU27/NEU27 are sub-aggregates of FOR_STLS/FOR)
    df["is_partition_component"] = (
        ((df["origin_basis"] == "country_of_birth") & df["origin_code"].isin(["NAT", "FOR", "UNK"]))
        | ((df["origin_basis"] == "citizenship") & df["origin_code"].isin(["NAT", "FOR_STLS", "UNK"]))
    )

    df["year"] = df["time_period"].astype(int)
    cols = [
        "freq",
        "geo_code",
        "time_period",
        "year",
        "origin_basis",
        "origin_code",
        "origin_group",
        "is_partition_component",
        "age",
        "sex",
        "unit",
        "value",
        "flag",
    ]
    df = df[cols].sort_values(["geo_code", "origin_basis", "origin_code", "age", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_population_by_origin (migr_pop3ctb + migr_pop1ctz)",
        input_row_count=pop_ctb + pop_ctz,
        primary_keys=["geo_code", "origin_basis", "origin_code", "age", "sex", "time_period"],
        row_delta_reason="JSON-stat full grid expansion across country_of_birth + citizenship stocks (missing preserved as NaN)",
    )

    out_path = PROCESSED_DIR / "eurostat_population_by_origin.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def main() -> None:
    ingest_demo_gind()
    ingest_population_by_origin()


if __name__ == "__main__":
    main()
