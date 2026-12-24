"""Ingest regional (NUTS-2 / CCAA) national accounts, labor rates, CRE cross-checks, and EAES wages.

Official Sources:
- Eurostat `nama_10r_2gdp` (2000-2024): NUTS-2 nominal GDP & PPS per inhabitant.
- Eurostat `nama_10r_2gvagr` (2000-2024): NUTS-2 chain-linked real GDP/GVA volume indices (`I20`, `2020=100`).
- Eurostat `nama_10r_3gva` (2000-2024): NUTS-2 NACE A*10 GVA at current & previous-year prices (`CP_MEUR`, `PYP_MEUR`).
- Eurostat `nama_10r_2emhrw` (2000-2024): NUTS-2 NACE A*10 hours worked (`EMP`, `SAL`, `THS`).
- Eurostat `nama_10r_3empers` (2000-2024): NUTS-2 NACE A*10 employment persons (`EMP`, `SAL`, `THS`).
- Eurostat `nama_10r_2coe` (2000-2024): NUTS-2 NACE A*10 compensation of employees (`D1`, `MIO_EUR`).
- Eurostat `nama_10r_2hhinc` (2000-2024): NUTS-2 household net primary (`B5N`) & disposable (`B6N`) income.
- Eurostat `lfst_r_lfe2emprt` & `lfst_r_lfp2actrt` (1999-2025): Regional LFS employment & activity rates.
- INE EPA `65310` & `65336` (2002-Q1..present): Regional employment & unemployment rates by nationality.
- INE CRE `45599` & `45600` (2015-2025): Real GDP/capita & productivity growth cross-check.
- INE EAES `28191` (2008-2024): Annual gross earnings mean & percentiles across ES + 17 CCAA (reuses immutable raw CSV).
"""

from __future__ import annotations

import io
import re

import pandas as pd

from src.config import INE_CCAA_TO_NUTS2, PROCESSED_DIR, RAW_DIR, SPAIN_NUTS2_NAMES
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.ine_migration_flows import (
    fetch_ine_csv,
    fetch_ine_provisional_periods,
    parse_spanish_numeric,
)
from src.ingest.validation import print_validation_summary

A10_SECTORS: tuple[str, ...] = ("A", "B-E", "F", "G-I", "J", "K", "L", "M_N", "O-Q", "R-U")
NACE_FETCH: tuple[str, ...] = ("TOTAL", *A10_SECTORS)
_QUARTER_RE = re.compile(r"^(\d{4})T([1-4])$")


def _geo_params() -> list[tuple[str, str]]:
    return [("geo", g) for g in SPAIN_NUTS2_NAMES]


def _map_nuts2(series: pd.Series, *, context: str) -> pd.Series:
    cleaned = series.astype(str).str.strip()
    mapped = cleaned.map(INE_CCAA_TO_NUTS2)
    unmapped = mapped.isna()
    if unmapped.any():
        bad = sorted(cleaned[unmapped].unique().tolist())
        raise ValueError(f"[{context}] Unmapped CCAA labels: {bad}")
    return mapped


def ingest_eurostat_regional_accounts() -> pd.DataFrame:
    """Ingest NUTS-2 GDP, CLV indices, A*10 GVA (CP/PYP), hours, persons, COE, and household income."""
    geos = _geo_params()
    nace_params = [("nace_r2", n) for n in NACE_FETCH]

    # 1. GDP nominal & PPS
    raw_gdp = fetch_eurostat_jsonstat(
        "nama_10r_2gdp",
        [
            ("freq", "A"),
            *[("unit", u) for u in ("MIO_EUR", "EUR_HAB", "MIO_PPS_EU27_2020", "PPS_EU27_2020_HAB")],
            *geos,
        ],
        raw_filename="eurostat_regional_nama_gdp.json",
        notes="NUTS-2 GDP nominal EUR and PPS EU27_2020 (total & per inhabitant).",
    )
    df_gdp, n_gdp = parse_eurostat_jsonstat(raw_gdp)
    df_gdp["dataset"] = "nama_10r_2gdp"
    df_gdp["metric_id"] = "GDP_" + df_gdp["unit"]
    df_gdp["nace_r2"] = "TOTAL"
    df_gdp["wstatus"] = "NA"

    # 2. Real chain-linked volume index (2020=100) & YoY growth
    raw_gr = fetch_eurostat_jsonstat(
        "nama_10r_2gvagr",
        [
            ("freq", "A"),
            *[("na_item", item) for item in ("B1GQ", "B1G")],
            *[("unit", u) for u in ("I20", "PCH_PRE")],
            *geos,
        ],
        raw_filename="eurostat_regional_nama_gvagr.json",
        notes="NUTS-2 real chain-linked GDP (B1GQ) & GVA (B1G) volume index (2020=100) and YoY % change.",
    )
    df_gr, n_gr = parse_eurostat_jsonstat(raw_gr)
    df_gr["dataset"] = "nama_10r_2gvagr"
    df_gr["metric_id"] = df_gr["na_item"] + "_" + df_gr["unit"]
    df_gr["nace_r2"] = "TOTAL"
    df_gr["wstatus"] = "NA"
    df_gr = df_gr.drop(columns=["na_item"])

    # 3. A*10 GVA at current & previous-year prices (exact PYP chain-linking)
    raw_gva = fetch_eurostat_jsonstat(
        "nama_10r_3gva",
        [
            ("freq", "A"),
            *[("unit", u) for u in ("CP_MEUR", "PYP_MEUR")],
            *nace_params,
            *geos,
        ],
        raw_filename="eurostat_regional_nama_gva_a10.json",
        notes="NUTS-2 A*10 GVA at current prices (CP_MEUR) and previous-year prices (PYP_MEUR).",
    )
    df_gva, n_gva = parse_eurostat_jsonstat(raw_gva)
    df_gva["dataset"] = "nama_10r_3gva"
    df_gva["metric_id"] = "B1G_" + df_gva["unit"]
    df_gva["wstatus"] = "NA"

    # 4. A*10 Hours worked (EMP & SAL)
    raw_hw = fetch_eurostat_jsonstat(
        "nama_10r_2emhrw",
        [
            ("freq", "A"),
            ("unit", "THS"),
            *[("wstatus", w) for w in ("EMP", "SAL")],
            *nace_params,
            *geos,
        ],
        raw_filename="eurostat_regional_nama_hours_a10.json",
        notes="NUTS-2 A*10 thousand hours worked (total employed EMP & employees SAL).",
    )
    df_hw, n_hw = parse_eurostat_jsonstat(raw_hw)
    df_hw["dataset"] = "nama_10r_2emhrw"
    df_hw["metric_id"] = "HOURS_" + df_hw["wstatus"] + "_THS"

    # 5. A*10 Employment persons (EMP & SAL)
    raw_emp = fetch_eurostat_jsonstat(
        "nama_10r_3empers",
        [
            ("freq", "A"),
            ("unit", "THS"),
            *[("wstatus", w) for w in ("EMP", "SAL")],
            *nace_params,
            *geos,
        ],
        raw_filename="eurostat_regional_nama_emp_a10.json",
        notes="NUTS-2 A*10 thousand employed persons (EMP & SAL).",
    )
    df_emp, n_emp = parse_eurostat_jsonstat(raw_emp)
    df_emp["dataset"] = "nama_10r_3empers"
    df_emp["metric_id"] = "EMP_" + df_emp["wstatus"] + "_THS"

    # 6. A*10 Compensation of employees (D1, current EUR)
    raw_coe = fetch_eurostat_jsonstat(
        "nama_10r_2coe",
        [
            ("freq", "A"),
            ("currency", "MIO_EUR"),
            *nace_params,
            *geos,
        ],
        raw_filename="eurostat_regional_nama_coe_a10.json",
        notes="NUTS-2 A*10 compensation of employees (D1, MIO_EUR).",
    )
    df_coe, n_coe = parse_eurostat_jsonstat(raw_coe)
    df_coe["dataset"] = "nama_10r_2coe"
    df_coe["metric_id"] = "D1_CP_MEUR"
    df_coe["unit"] = df_coe["currency"]
    df_coe["wstatus"] = "SAL"
    df_coe = df_coe.drop(columns=["currency"])

    # 7. Household primary (B5N) & net disposable (B6N) income balances
    raw_hh = fetch_eurostat_jsonstat(
        "nama_10r_2hhinc",
        [
            ("freq", "A"),
            ("direct", "BAL"),
            *[("na_item", item) for item in ("B5N", "B6N")],
            *[("unit", u) for u in ("MIO_EUR", "EUR_HAB", "PPS_EU27_2020_HAB")],
            *geos,
        ],
        raw_filename="eurostat_regional_nama_hhinc.json",
        notes="NUTS-2 household primary (B5N) and net disposable (B6N) income balances.",
    )
    df_hh, n_hh = parse_eurostat_jsonstat(raw_hh)
    df_hh["dataset"] = "nama_10r_2hhinc"
    df_hh["metric_id"] = "HH_" + df_hh["na_item"] + "_" + df_hh["unit"]
    df_hh["nace_r2"] = "TOTAL"
    df_hh["wstatus"] = "NA"
    df_hh = df_hh.drop(columns=["direct", "na_item"])

    cols = ["freq", "dataset", "geo_code", "time_period", "metric_id", "nace_r2", "wstatus", "unit", "value", "flag"]
    df = pd.concat(
        [df_gdp[cols], df_gr[cols], df_gva[cols], df_hw[cols], df_emp[cols], df_coe[cols], df_hh[cols]],
        ignore_index=True,
    )
    df["year"] = df["time_period"].astype(int)
    df = df.sort_values(["dataset", "geo_code", "metric_id", "nace_r2", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_regional_accounts (7 NUTS-2 ESA 2010 tables)",
        input_row_count=n_gdp + n_gr + n_gva + n_hw + n_emp + n_coe + n_hh,
        primary_keys=["dataset", "geo_code", "metric_id", "nace_r2", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 20 geos and 11 NACE codes (missing preserved as NaN)",
    )
    out = PROCESSED_DIR / "eurostat_regional_accounts.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_labor_and_cre() -> pd.DataFrame:
    """Ingest Eurostat regional LFS rates, INE EPA 65310/65336 by nationality, and INE CRE 45599/45600."""
    geos = _geo_params()
    parts: list[pd.DataFrame] = []
    input_total = 0

    for ds, metric_id, note in [
        ("lfst_r_lfe2emprt", "LFS_EMP_RATE_PCT", "NUTS-2 LFS employment rate (%) ages 15-64 and 25-54."),
        ("lfst_r_lfp2actrt", "LFS_ACT_RATE_PCT", "NUTS-2 LFS activity rate (%) ages 15-64 and 25-54."),
    ]:
        raw = fetch_eurostat_jsonstat(
            ds,
            [("freq", "A"), ("unit", "PC"), ("sex", "T"), *[("age", a) for a in ("Y15-64", "Y25-54")], *geos],
            raw_filename=f"eurostat_regional_{ds}.json",
            notes=note,
        )
        d, n = parse_eurostat_jsonstat(raw)
        input_total += n
        d["source_table"] = ds
        d["metric_id"] = metric_id
        d["group_dim"] = d["age"]
        d["unit"] = "PC"
        parts.append(d[["freq", "source_table", "geo_code", "time_period", "metric_id", "group_dim", "sex", "unit", "value", "flag"]])

    # Harmonized NUTS-2 LFS employment & activity rates by citizenship (Y15-64 & Y25-54, TOTAL/NAT/FOR)
    for ds, metric_id, note in [
        (
            "lfst_r_lfe2emprtn",
            "LFS_EMP_RATE_CIT_PCT",
            "NUTS-2 LFS employment rate (%) by citizenship (TOTAL/NAT/FOR), ages 15-64 and 25-54 (1999-2025).",
        ),
        (
            "lfst_r_lfp2actrtn",
            "LFS_ACT_RATE_CIT_PCT",
            "NUTS-2 LFS activity rate (%) by citizenship (TOTAL/NAT/FOR), ages 15-64 and 25-54 (1999-2025).",
        ),
    ]:
        raw = fetch_eurostat_jsonstat(
            ds,
            [
                ("freq", "A"),
                ("unit", "PC"),
                ("sex", "T"),
                ("isced11", "TOTAL"),
                *[("age", a) for a in ("Y15-64", "Y25-54")],
                *[("citizen", c) for c in ("TOTAL", "NAT", "FOR")],
                *geos,
            ],
            raw_filename=f"eurostat_regional_{ds}.json",
            notes=note,
        )
        d, n = parse_eurostat_jsonstat(raw)
        input_total += n
        d["source_table"] = ds
        d["metric_id"] = metric_id
        d["group_dim"] = d["age"].astype(str) + "__" + d["citizen"].astype(str)
        d["unit"] = "PC"
        parts.append(d[["freq", "source_table", "geo_code", "time_period", "metric_id", "group_dim", "sex", "unit", "value", "flag"]])

    # INE EPA 65310 (employment rate) & 65336 (unemployment rate) by nationality & CCAA
    nat_map = {
        "Total": "TOTAL",
        "Española": "ES_CITIZEN",
        "Extranjera: Total": "FOREIGN_TOTAL",
        "Extranjera: Unión Europea": "FOREIGN_EU",
        "Extranjera: No pertenecientes a la Unión Europea": "FOREIGN_NON_EU",
    }
    sex_map = {"Ambos sexos": "T", "Hombres": "M", "Mujeres": "F"}
    for tid, metric_id, note in [
        (65310, "EPA_EMP_RATE_PCT", "INE EPA quarterly employment rate (%) by CCAA, sex, and nationality."),
        (65336, "EPA_UNEMP_RATE_PCT", "INE EPA quarterly unemployment rate (%) by CCAA, sex, and nationality."),
    ]:
        p = fetch_ine_csv(tid, notes=note)
        raw_df = pd.read_csv(io.StringIO(p.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
        input_total += len(raw_df)
        q_ext = raw_df["Periodo"].str.strip().str.extract(_QUARTER_RE)
        if q_ext[0].isna().any():
            raise ValueError(f"[INE {tid}] Unexpected quarter format")
        time_iso = q_ext[0] + "-Q" + q_ext[1]
        d = pd.DataFrame(
            {
                "freq": "Q",
                "source_table": f"INE_{tid}",
                "geo_code": _map_nuts2(raw_df["Comunidades y Ciudades Autónomas"], context=f"INE_{tid}"),
                "time_period": time_iso,
                "metric_id": metric_id,
                "group_dim": raw_df["Nacionalidad"].str.strip().map(nat_map),
                "sex": raw_df["Sexo"].str.strip().map(sex_map),
                "unit": "PC",
                "value": parse_spanish_numeric(raw_df["Total"], context=f"INE_{tid}"),
                "flag": "",
            }
        )
        parts.append(d)

    # INE CRE 45599 (real GDP/cap growth %) & 45600 (real productivity growth %) for 2025 cross-check
    for tid, metric_id, note in [
        (45599, "CRE_REAL_GDP_PC_GROWTH_PCT", "INE CRE annual real GDP per capita growth (%) by CCAA."),
        (45600, "CRE_REAL_PROD_GROWTH_PCT", "INE CRE annual real labor productivity growth (%) by CCAA."),
    ]:
        p = fetch_ine_csv(tid, notes=note)
        raw_df = pd.read_csv(io.StringIO(p.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
        input_total += len(raw_df)
        prov_yrs = fetch_ine_provisional_periods(tid, quarterly=False)
        period_str = raw_df["Periodo"].str.strip()
        flags = pd.Series("", index=raw_df.index, dtype="object")
        flags.loc[period_str.isin(prov_yrs)] = "p"
        d = pd.DataFrame(
            {
                "freq": "A",
                "source_table": f"INE_{tid}",
                "geo_code": _map_nuts2(raw_df["Comunidades y Ciudades Autónomas"], context=f"INE_{tid}"),
                "time_period": period_str,
                "metric_id": metric_id,
                "group_dim": "TOTAL",
                "sex": "T",
                "unit": "PCH_PRE",
                "value": parse_spanish_numeric(raw_df["Total"], context=f"INE_{tid}"),
                "flag": flags,
            }
        )
        parts.append(d)

    df = pd.concat(parts, ignore_index=True)
    df["year"] = df["time_period"].str.slice(0, 4).astype(int)
    df = df.sort_values(["source_table", "metric_id", "geo_code", "group_dim", "sex", "time_period"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="regional_labor_and_cre (LFS + EPA 65310/65336 + CRE 45599/45600)",
        input_row_count=input_total,
        primary_keys=["source_table", "geo_code", "metric_id", "group_dim", "sex", "time_period"],
        row_delta_reason="JSON-stat grid expansion on Eurostat LFS tables; INE EPA/CRE kept 1:1",
    )
    out = PROCESSED_DIR / "regional_labor_and_cre.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_eaes_wages() -> pd.DataFrame:
    """Parse all 17 CCAA + ES from INE EAES `28191` (2008-2024), reusing immutable Phase 2 raw file if present."""
    raw_path = RAW_DIR / "ine_28191.csv"
    if not raw_path.exists():
        raw_path = fetch_ine_csv(
            28191,
            notes="INE EAES annual gross earnings mean and percentiles (P10-P90) by CCAA and sex.",
        )
    else:
        meta_path = raw_path.with_name(f"{raw_path.stem}_meta.json")
        if not meta_path.exists():
            raise FileNotFoundError(f"Expected metadata sidecar for existing {raw_path.name}")
        print(f"[INE reuse] Using immutable Phase 2 raw file {raw_path.name} (not overwritten)")

    raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)
    expected = ["Sexo", "Comunidades autónomas", "Medidas y percentiles", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 28191] Unexpected header {list(raw_df.columns)}")

    sex_map = {"Ambos sexos": "T", "Mujeres": "F", "Hombres": "M"}
    meas_map = {
        "Media": "MEAN",
        "Percentil 10": "P10",
        "Cuartil inferior": "P25",
        "Mediana": "P50",
        "Cuartil superior": "P75",
        "Percentil 90": "P90",
    }

    df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": _map_nuts2(raw_df["Comunidades autónomas"], context="INE_28191"),
            "time_period": raw_df["Periodo"].str.strip(),
            "year": raw_df["Periodo"].str.strip().astype(int),
            "sex": raw_df["Sexo"].str.strip().map(sex_map),
            "measure_code": raw_df["Medidas y percentiles"].str.strip().map(meas_map),
            "unit": "EUR_ANNUAL_NOMINAL",
            "value": parse_spanish_numeric(raw_df["Total"], context="INE_28191_REGIONAL"),
            "flag": "",
        }
    )
    df = df.sort_values(["geo_code", "sex", "measure_code", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_eaes_wages (INE 28191, ES + 17 CCAA)",
        input_row_count=input_rows,
        primary_keys=["geo_code", "sex", "measure_code", "time_period"],
    )
    out = PROCESSED_DIR / "ine_regional_eaes_wages.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ingest_eurostat_regional_accounts()
    ingest_regional_labor_and_cre()
    ingest_regional_eaes_wages()


if __name__ == "__main__":
    main()
