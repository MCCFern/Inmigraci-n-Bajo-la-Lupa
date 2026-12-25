"""Ingest P1 comparative-literature extensions from Eurostat JSON-stat APIs.

Official Eurostat Datasets:
- `lfst_r_lfe2emprc`: NUTS-2 employment rates (%) by **country of birth** (TOTAL/NAT/FOR/EU27_2020_FOR/NEU27_2020_FOR).
- `lfst_r_lfp2actrc`: NUTS-2 labor-force participation rates (%) by **country of birth**.
- `lfso_21educ03`: 2021 EU-LFS Ad-Hoc Module — foreign qualification formal recognition status (`THS_PER`).
- `lfso_21educ05`: 2021 EU-LFS Ad-Hoc Module — employed foreign-born skill-level change post-migration (`THS_PER`).

All downloads save immutable payloads + `*_meta.json` sidecars to `data/raw/` without overwriting existing files.
Run via: `uv run python -m src.ingest.p1_extensions_ingest`
"""

from __future__ import annotations

import pandas as pd

from src.config import PROCESSED_DIR, SPAIN_NUTS2_NAMES
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.validation import print_validation_summary

ORIGIN_COB_CODES: tuple[str, ...] = ("TOTAL", "NAT", "FOR", "EU27_2020_FOR", "NEU27_2020_FOR")
LFSO_PEERS: tuple[str, ...] = ("ES", "EU27_2020", "DE", "FR", "IT", "PT")


def ingest_regional_lfs_by_cob() -> pd.DataFrame:
    """Ingest NUTS-2 employment & activity rates by country of birth (`lfst_r_lfe2emprc`, `lfst_r_lfp2actrc`)."""
    geos = [("geo", g) for g in SPAIN_NUTS2_NAMES]
    parts: list[pd.DataFrame] = []
    input_total = 0

    specs = [
        (
            "lfst_r_lfe2emprc",
            "LFS_EMP_RATE_COB_PCT",
            "NUTS-2 LFS employment rate (%) by country of birth (TOTAL/NAT/FOR/EU/non-EU), ages 15-64 and 25-54.",
        ),
        (
            "lfst_r_lfp2actrc",
            "LFS_ACT_RATE_COB_PCT",
            "NUTS-2 LFS activity rate (%) by country of birth (TOTAL/NAT/FOR/EU/non-EU), ages 15-64 and 25-54.",
        ),
    ]

    for ds, metric_id, note in specs:
        raw_path = fetch_eurostat_jsonstat(
            ds,
            [
                ("freq", "A"),
                ("unit", "PC"),
                ("sex", "T"),
                ("isced11", "TOTAL"),
                *[("age", a) for a in ("Y15-64", "Y25-54")],
                *[("c_birth", c) for c in ORIGIN_COB_CODES],
                *geos,
            ],
            raw_filename=f"eurostat_regional_{ds}.json",
            notes=note,
        )
        df, n_pop = parse_eurostat_jsonstat(raw_path)
        input_total += n_pop
        df["source_table"] = ds
        df["metric_id"] = metric_id
        df["origin_basis"] = "country_of_birth"
        df = df.rename(columns={"c_birth": "origin_code"})
        df["year"] = df["time_period"].astype(int)
        parts.append(
            df[
                [
                    "freq",
                    "source_table",
                    "geo_code",
                    "time_period",
                    "year",
                    "metric_id",
                    "age",
                    "origin_basis",
                    "origin_code",
                    "sex",
                    "unit",
                    "value",
                    "flag",
                ]
            ]
        )

    out_df = pd.concat(parts, ignore_index=True)
    out_df = out_df.sort_values(
        ["source_table", "geo_code", "metric_id", "age", "origin_code", "year"]
    ).reset_index(drop=True)

    print_validation_summary(
        out_df,
        dataset_name="eurostat_regional_lfs_cob (lfst_r_lfe2emprc + lfst_r_lfp2actrc)",
        input_row_count=input_total,
        primary_keys=["source_table", "geo_code", "metric_id", "age", "origin_code", "sex", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 20 geos, 2 ages, 5 c_birth groups (missing preserved as NaN)",
    )
    out_path = PROCESSED_DIR / "eurostat_regional_lfs_cob.parquet"
    out_df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(out_df):,} rows)")
    return out_df


def ingest_lfso21_credentials_and_skill_change() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ingest 2021 EU-LFS Ad-Hoc Module tables on credential recognition & post-migration skill change."""
    geo_params = [("geo", g) for g in LFSO_PEERS]

    # 1. lfso_21educ03: Foreign qualification formal recognition status
    raw_rec = fetch_eurostat_jsonstat(
        "lfso_21educ03",
        [
            ("freq", "A"),
            ("unit", "THS_PER"),
            ("sex", "T"),
            *[("age", a) for a in ("Y15-64", "Y25-74")],
            *[("isced11", lv) for lv in ("TOTAL", "ED5-8")],
            *[("c_educ", ce) for ce in ("TOTAL", "EU27_2020_FOR", "NEU27_2020_FOR")],
            *[("effect", ef) for ef in ("FQLF_REC", "FQLF_NREC", "PROC_UW", "NAP_NAPLD", "NRP")],
            *geo_params,
        ],
        raw_filename="eurostat_lfso_21educ03.json",
        notes="2021 EU-LFS Ad-Hoc Module: foreign qualification recognition status across ES & EU peers (THS_PER).",
    )
    df_rec, n_rec = parse_eurostat_jsonstat(raw_rec)
    df_rec["year"] = df_rec["time_period"].astype(int)
    df_rec["origin_basis"] = "country_of_education"
    df_rec = df_rec[
        [
            "freq",
            "geo_code",
            "time_period",
            "year",
            "age",
            "sex",
            "isced11",
            "origin_basis",
            "c_educ",
            "effect",
            "unit",
            "value",
            "flag",
        ]
    ].sort_values(["geo_code", "age", "isced11", "c_educ", "effect"]).reset_index(drop=True)

    print_validation_summary(
        df_rec,
        dataset_name="eurostat_lfso_21educ_recognition (lfso_21educ03)",
        input_row_count=n_rec,
        primary_keys=["geo_code", "age", "sex", "isced11", "c_educ", "effect", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 6 peers, 2 ages, 2 ISCED, 3 c_educ, 5 statuses (missing as NaN)",
    )
    out_rec = PROCESSED_DIR / "eurostat_lfso_21educ_recognition.parquet"
    df_rec.to_parquet(out_rec, index=False)
    print(f"[Export] Wrote {out_rec} ({len(df_rec):,} rows)")

    # 2. lfso_21educ05: Employed foreign-born by skill-level change vs. last job before migrating
    raw_sk = fetch_eurostat_jsonstat(
        "lfso_21educ05",
        [
            ("freq", "A"),
            ("unit", "THS_PER"),
            ("sex", "T"),
            *[("age", a) for a in ("Y15-64", "Y25-54")],
            *[("isced11", lv) for lv in ("TOTAL", "ED5-8")],
            *[("c_birth", cb) for cb in ("FOR", "EU27_2020_FOR", "NEU27_2020_FOR")],
            *[("change", ch) for ch in ("TOTAL", "INCR", "SAME", "DECR", "NWRK", "NRP")],
            *geo_params,
        ],
        raw_filename="eurostat_lfso_21educ05.json",
        notes="2021 EU-LFS Ad-Hoc Module: employed foreign-born skill-level change post-migration (THS_PER).",
    )
    df_sk, n_sk = parse_eurostat_jsonstat(raw_sk)
    df_sk["year"] = df_sk["time_period"].astype(int)
    df_sk["origin_basis"] = "country_of_birth"
    df_sk = df_sk.rename(columns={"c_birth": "origin_code"})
    df_sk = df_sk[
        [
            "freq",
            "geo_code",
            "time_period",
            "year",
            "age",
            "sex",
            "isced11",
            "origin_basis",
            "origin_code",
            "change",
            "unit",
            "value",
            "flag",
        ]
    ].sort_values(["geo_code", "age", "isced11", "origin_code", "change"]).reset_index(drop=True)

    print_validation_summary(
        df_sk,
        dataset_name="eurostat_lfso_21educ_skill_change (lfso_21educ05)",
        input_row_count=n_sk,
        primary_keys=["geo_code", "age", "sex", "isced11", "origin_code", "change", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 6 peers, 2 ages, 2 ISCED, 3 c_birth, 6 change codes (missing as NaN)",
    )
    out_sk = PROCESSED_DIR / "eurostat_lfso_21educ_skill_change.parquet"
    df_sk.to_parquet(out_sk, index=False)
    print(f"[Export] Wrote {out_sk} ({len(df_sk):,} rows)")
    return df_rec, df_sk


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ingest_regional_lfs_by_cob()
    ingest_lfso21_credentials_and_skill_change()


if __name__ == "__main__":
    main()
