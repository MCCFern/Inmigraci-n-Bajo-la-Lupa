"""Ingest regional (NUTS-2 / CCAA) demography, birthplace enclaves, households, migration flows, and tourism.

Official Sources:
- INE `79274` (ECP, 2002-Q1..present): Resident population by CCAA, sex, citizenship (ES/Foreign), and country of birth.
- INE `59588` (ECP, 2002-Q1..present): Resident population by CCAA, 5-year age band, country of birth, and sex (Jan-1).
- INE `56944` (ECP, 2002..present): Resident population by sex, CCAA, citizenship, and macro origin region (Jan-1).
- INE `60131` (ECP, 2021-Q1..present): Households in family dwellings by CCAA and household size.
- INE `33545` (EM, 2008-2021) & `69763` (EMCR, 2021-2025): Regional migration flows & net balances by birthplace (`2021 flag='b'`).
- Eurostat `demo_r_gind3` (2000-2026) & `tour_occ_nin2` (1990-2025): Regional demographic balance & tourist nights/1k hab.
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import pandas as pd
import requests

from src.config import INE_CCAA_TO_NUTS2, PROCESSED_DIR, RAW_DIR, SPAIN_NUTS2_NAMES
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.ine_migration_flows import (
    INE_CSV_BDSC_BASE,
    fetch_ine_csv,
    fetch_ine_provisional_periods,
    parse_spanish_numeric,
)
from src.ingest.validation import print_validation_summary, write_fetch_metadata

_SPANISH_MONTH_TO_ISO: dict[str, str] = {
    "enero": "01",
    "abril": "04",
    "julio": "07",
    "octubre": "10",
}
_ECP_DATE_RE = re.compile(r"^1 de (enero|abril|julio|octubre) de (\d{4})$")
_AGE_RANGE_RE = re.compile(r"^De (\d+) a (\d+) años$")

ORIGIN_MACRO_MAP: dict[str, tuple[str, bool]] = {
    # label -> (standardized_code, is_enclave_partition)
    "Total": ("TOTAL", False),
    "España": ("SPAIN", False),
    "Extranjero": ("FOREIGN_TOTAL", False),
    "UE27_2020 sin España": ("EU27_EX_ES", True),
    "Europa menos UE27_2020": ("REST_EUROPE", True),
    "África": ("AFRICA", True),
    "América del Norte": ("NORTH_AMERICA", True),
    "Centro América y Caribe": ("CENTRAL_AMERICA_CARIBBEAN", True),
    "Sudamérica": ("SOUTH_AMERICA", True),
    "Asia": ("ASIA", True),
    "Oceanía": ("OCEANIA", True),
    # Legacy overlapping EU28 classifications preserved for completeness but excluded from 8-region partition
    "UE28 sin España": ("EU28_EX_ES_LEGACY", False),
    "Europa menos UE28": ("REST_EUROPE_EX_EU28_LEGACY", False),
}

SEX_MAP: dict[str, str] = {
    "Total": "T",
    "Ambos sexos": "T",
    "Hombres": "M",
    "Mujeres": "F",
}


def _map_nuts2(series: pd.Series, *, context: str) -> pd.Series:
    cleaned = series.astype(str).str.strip()
    mapped = cleaned.map(INE_CCAA_TO_NUTS2)
    unmapped = mapped.isna()
    if unmapped.any():
        bad = sorted(cleaned[unmapped].unique().tolist())
        raise ValueError(f"[{context}] Unmapped CCAA labels: {bad}")
    return mapped


def _parse_ecp_dates(series: pd.Series, *, context: str) -> tuple[pd.Series, pd.Series, pd.Series]:
    parts = series.astype(str).str.strip().str.extract(_ECP_DATE_RE)
    if parts[0].isna().any():
        bad = series[parts[0].isna()].unique().tolist()[:10]
        raise ValueError(f"[{context}] Unrecognized ECP date format: {bad}")
    months = parts[0].map(_SPANISH_MONTH_TO_ISO)
    years = parts[1]
    iso_dates = years + "-" + months + "-01"
    return iso_dates, years.astype(int), months.astype(int)


def _fetch_ine_csv_stream(table_id: int, *, notes: str, timeout: int = 120) -> Path:
    """Stream a large immutable INE `csv_bdsc` table to `data/raw/` with a `*_meta.json` sidecar."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    url = f"{INE_CSV_BDSC_BASE}/{table_id}.csv"
    raw_path = RAW_DIR / f"ine_{table_id}.csv"
    with requests.get(url, stream=True, timeout=timeout) as resp:
        resp.raise_for_status()
        final_url = resp.url
        with raw_path.open("wb") as fh:
            for chunk in resp.iter_content(chunk_size=1024 * 256):
                if chunk:
                    fh.write(chunk)
    write_fetch_metadata(
        raw_path,
        source_org="INE",
        dataset_code=str(table_id),
        url=final_url,
        query_params={"format": "csv_bdsc"},
        notes=notes,
    )
    print(f"[INE stream fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")
    return raw_path


def _map_age_band(label: str) -> tuple[str, str]:
    s = label.strip()
    if s in ("Todas las edades", "Total"):
        return "TOTAL", "TOTAL"
    if s in ("90 y más años", "90 y más"):
        return "Y_GE90", "Y_GE65"
    if s in ("85 y más años", "85 y más"):
        return "Y_GE85", "Y_GE65"
    if s in ("100 y más años", "100 y más"):
        return "Y_GE100", "Y_GE65"
    m = _AGE_RANGE_RE.match(s)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        code = f"Y{lo}-{hi}"
        if hi < 15:
            broad = "Y_LT15"
        elif lo >= 65:
            broad = "Y_GE65"
        else:
            broad = "Y15-64"
        return code, broad
    raise ValueError(f"[INE 59588] Unrecognized age band label: {label!r}")


def ingest_regional_pop_2x2() -> pd.DataFrame:
    """Ingest INE `79274` quarterly 2x2 origin matrix by CCAA (2002-Q1..present)."""
    raw_path = fetch_ine_csv(
        79274,
        notes="ECP quarterly resident population by CCAA, sex, citizenship (ES/Foreign) and country of birth.",
    )
    raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    expected = ["Comunidades y ciudades autónomas", "Sexo", "Nacionalidad", "País de nacimiento", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 79274] Unexpected header {list(raw_df.columns)}")

    iso_dates, years, months = _parse_ecp_dates(raw_df["Periodo"], context="INE_79274")
    cit_map = {"Total": "TOTAL", "Española": "NATIVE", "Extranjera": "FOREIGN"}
    cob_map = {"Total": "TOTAL", "España": "NATIVE", "Extranjero": "FOREIGN"}

    df = pd.DataFrame(
        {
            "freq": "Q",
            "geo_code": _map_nuts2(raw_df["Comunidades y ciudades autónomas"], context="INE_79274"),
            "time_period": iso_dates,
            "year": years,
            "month": months,
            "sex": raw_df["Sexo"].str.strip().map(SEX_MAP),
            "citizenship_group": raw_df["Nacionalidad"].str.strip().map(cit_map),
            "birth_group": raw_df["País de nacimiento"].str.strip().map(cob_map),
            "value": parse_spanish_numeric(raw_df["Total"], context="INE_79274"),
            "flag": "",
        }
    )

    prov_q = fetch_ine_provisional_periods(79274, quarterly=True)
    df.loc[df["time_period"].isin(prov_q), "flag"] = "p"
    df = df.sort_values(["geo_code", "time_period", "sex", "citizenship_group", "birth_group"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_pop_2x2 (INE 79274)",
        input_row_count=input_rows,
        primary_keys=["geo_code", "time_period", "sex", "citizenship_group", "birth_group"],
    )
    out = PROCESSED_DIR / "ine_regional_pop_2x2.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_age_cob_jan1() -> pd.DataFrame:
    """Ingest INE `59588` Jan-1 snapshots by CCAA, 5-year age band, birthplace, and sex (2002-2026)."""
    raw_path = _fetch_ine_csv_stream(
        59588,
        notes="ECP resident population by CCAA, 5-year age band, country of birth and sex (filtered to Jan-1).",
        timeout=90,
    )
    raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    expected = ["Comunidades y ciudades autónomas", "Grupo quinquenal de edad", "País de nacimiento", "Sexo", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 59588] Unexpected header {list(raw_df.columns)}")

    jan1_mask = raw_df["Periodo"].str.strip().str.startswith("1 de enero de ")
    filtered = raw_df.loc[jan1_mask].copy()
    print(
        f"[INE filter] Table 59588: kept {len(filtered):,} Jan-1 annual snapshot rows "
        f"out of {input_rows:,} quarterly rows (skipped Apr/Jul/Oct quarters)"
    )

    iso_dates, years, _ = _parse_ecp_dates(filtered["Periodo"], context="INE_59588")
    cob_map = {"Total": "TOTAL", "España": "NATIVE", "Extranjero": "FOREIGN"}
    age_pairs = filtered["Grupo quinquenal de edad"].map(_map_age_band)
    age_codes = age_pairs.map(lambda p: p[0])
    broad_ages = age_pairs.map(lambda p: p[1])

    df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": _map_nuts2(filtered["Comunidades y ciudades autónomas"], context="INE_59588"),
            "time_period": years.astype(str),
            "ref_date": iso_dates,
            "year": years,
            "age_band": age_codes,
            "broad_age_group": broad_ages,
            "birth_group": filtered["País de nacimiento"].str.strip().map(cob_map),
            "sex": filtered["Sexo"].str.strip().map(SEX_MAP),
            "value": parse_spanish_numeric(filtered["Total"], context="INE_59588"),
            "flag": "",
        }
    )

    prov_q = fetch_ine_provisional_periods(59588, quarterly=True)
    df.loc[df["ref_date"].isin(prov_q), "flag"] = "p"
    df = df.sort_values(["geo_code", "year", "sex", "birth_group", "age_band"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_age_cob_jan1 (INE 59588)",
        input_row_count=input_rows,
        primary_keys=["geo_code", "time_period", "sex", "birth_group", "age_band"],
        row_delta_reason="Filtered quarterly ECP table to annual 1 January snapshots (month == 01)",
    )
    out = PROCESSED_DIR / "ine_regional_age_cob_jan1.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_origin_groups(*, reuse_existing_raw: bool = False) -> pd.DataFrame:
    """Ingest INE `56944` Jan-1 macro origin-region stocks by CCAA (2002-2026) for 2002 enclave shares.

    Creates a harmonized, Brexit-invariant 7-region foreign-birth partition (`is_enclave_partition == True`):
    `EUROPE_EX_ES` (sum of EU28+Rest of Europe in 2002-2020; sum of EU27+Rest of Europe in 2021-2026),
    `AFRICA`, `NORTH_AMERICA`, `CENTRAL_AMERICA_CARIBBEAN`, `SOUTH_AMERICA`, `ASIA`, and `OCEANIA`.
    Original EU27/EU28 rows are retained with `is_enclave_partition == False` for full auditability.
    """
    raw_path = RAW_DIR / "ine_56944.csv"
    if reuse_existing_raw and raw_path.exists() and raw_path.with_name("ine_56944_meta.json").exists():
        print(f"[INE reuse] Using immutable raw file {raw_path.name}")
    else:
        raw_path = _fetch_ine_csv_stream(
            56944,
            notes="ECP resident population by sex, CCAA, citizenship and world region of birth (filtered to Jan-1, Total sex & cit).",
            timeout=180,
        )
    kept_chunks: list[pd.DataFrame] = []
    input_rows = 0
    expected = ["Sexo", "Comunidades y ciudades autónomas", "Nacionalidad", "País de Nacimiento", "Periodo", "Total"]

    for chunk in pd.read_csv(
        raw_path,
        sep=";",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
        chunksize=200_000,
    ):
        if input_rows == 0 and list(chunk.columns) != expected:
            raise ValueError(f"[INE 56944] Unexpected header {list(chunk.columns)}")
        input_rows += len(chunk)
        mask = (
            (chunk["Sexo"].str.strip() == "Total")
            & (chunk["Nacionalidad"].str.strip() == "Total")
            & (chunk["Periodo"].str.strip().str.startswith("1 de enero de "))
        )
        if mask.any():
            kept_chunks.append(chunk.loc[mask].copy())

    filtered = pd.concat(kept_chunks, ignore_index=True)
    print(
        f"[INE filter] Table 56944: kept {len(filtered):,} Jan-1 Total-sex/Total-citizenship rows "
        f"out of {input_rows:,} raw rows"
    )

    origin_raw = filtered["País de Nacimiento"].str.strip()
    unmapped_origins = sorted(set(origin_raw.unique()) - set(ORIGIN_MACRO_MAP.keys()))
    if unmapped_origins:
        raise ValueError(f"[INE 56944] Unmapped origin macro-regions: {unmapped_origins}")

    iso_dates, years, _ = _parse_ecp_dates(filtered["Periodo"], context="INE_56944")
    base_df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": _map_nuts2(filtered["Comunidades y ciudades autónomas"], context="INE_56944"),
            "time_period": years.astype(str),
            "ref_date": iso_dates,
            "year": years,
            "origin_raw": origin_raw,
            "origin_code": origin_raw.map(lambda k: ORIGIN_MACRO_MAP[k][0]),
            "is_enclave_partition": origin_raw.map(
                lambda k: ORIGIN_MACRO_MAP[k][0]
                in {
                    "AFRICA",
                    "NORTH_AMERICA",
                    "CENTRAL_AMERICA_CARIBBEAN",
                    "SOUTH_AMERICA",
                    "ASIA",
                    "OCEANIA",
                }
            ),
            "value": parse_spanish_numeric(filtered["Total"], context="INE_56944"),
            "flag": "",
        }
    )

    # Derive Brexit-invariant EUROPE_EX_ES (EU28+Rest in 2002-2020; EU27+Rest in 2021-2026)
    eu_parts = base_df[
        base_df["origin_code"].isin(
            ["EU27_EX_ES", "REST_EUROPE", "EU28_EX_ES_LEGACY", "REST_EUROPE_EX_EU28_LEGACY"]
        )
    ].copy()
    eur_agg = (
        eu_parts.groupby(["freq", "geo_code", "time_period", "ref_date", "year"], as_index=False)["value"]
        .sum(min_count=1)
    )
    eur_agg["origin_raw"] = "Europa sin España (armonizado EU28/EU27)"
    eur_agg["origin_code"] = "EUROPE_EX_ES"
    eur_agg["is_enclave_partition"] = True
    eur_agg["flag"] = ""
    eur_agg = eur_agg[base_df.columns]

    df = pd.concat([base_df, eur_agg], ignore_index=True)

    prov_q = fetch_ine_provisional_periods(56944, quarterly=True)
    df.loc[df["ref_date"].isin(prov_q), "flag"] = "p"
    df = df.sort_values(["geo_code", "year", "origin_code"]).reset_index(drop=True)

    # Audit harmonized 7-region enclave partition vs. FOREIGN_TOTAL
    part_sum = (
        df[df["is_enclave_partition"]]
        .groupby(["geo_code", "year"], as_index=False)["value"]
        .sum()
        .rename(columns={"value": "enclave_sum"})
    )
    for_tot = (
        df[df["origin_code"] == "FOREIGN_TOTAL"][["geo_code", "year", "value"]]
        .rename(columns={"value": "foreign_total"})
    )
    chk = part_sum.merge(for_tot, on=["geo_code", "year"], how="inner")
    chk["diff"] = (chk["enclave_sum"] - chk["foreign_total"]).abs()
    chk["pct_diff"] = chk["diff"] / chk["foreign_total"].replace(0, pd.NA) * 100.0
    print(
        f"[INE 56944 audit] Harmonized 7-region enclave partition vs FOREIGN_TOTAL across {len(chk)} (geo, year) cells: "
        f"max |diff| = {chk['diff'].max():,.1f} persons, max |pct_diff| = {chk['pct_diff'].max():.4f}%"
    )

    print_validation_summary(
        df,
        dataset_name="ine_regional_origin_groups (INE 56944)",
        input_row_count=input_rows,
        primary_keys=["geo_code", "time_period", "origin_code"],
        row_delta_reason="Filtered 1.06M rows to Jan-1 annual snapshots, Sex='Total', Citizenship='Total' + derived EUROPE_EX_ES",
    )
    out = PROCESSED_DIR / "ine_regional_origin_groups.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_households() -> pd.DataFrame:
    """Ingest INE `60131` quarterly household counts by CCAA and household size (2021-Q1..present)."""
    raw_path = fetch_ine_csv(
        60131,
        notes="ECP quarterly household counts in family dwellings by CCAA and household size.",
    )
    raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    expected = ["Comunidades y ciudades autónomas", "Tamaño del hogar", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 60131] Unexpected header {list(raw_df.columns)}")

    size_map = {"Total": "TOTAL", "1": "SIZE_1", "2": "SIZE_2", "3": "SIZE_3", "4 y más": "SIZE_4_PLUS"}
    iso_dates, years, months = _parse_ecp_dates(raw_df["Periodo"], context="INE_60131")

    df = pd.DataFrame(
        {
            "freq": "Q",
            "geo_code": _map_nuts2(raw_df["Comunidades y ciudades autónomas"], context="INE_60131"),
            "time_period": iso_dates,
            "year": years,
            "month": months,
            "household_size": raw_df["Tamaño del hogar"].str.strip().map(size_map),
            "value": parse_spanish_numeric(raw_df["Total"], context="INE_60131"),
            "flag": "",
        }
    )

    prov_q = fetch_ine_provisional_periods(60131, quarterly=True)
    df.loc[df["time_period"].isin(prov_q), "flag"] = "p"
    df = df.sort_values(["geo_code", "time_period", "household_size"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_households (INE 60131)",
        input_row_count=input_rows,
        primary_keys=["geo_code", "time_period", "household_size"],
    )
    out = PROCESSED_DIR / "ine_regional_households.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_migration_flows() -> pd.DataFrame:
    """Ingest INE EM `33545` (2008-2021) & EMCR `69763` (2021-2025) regional flows/balances by birthplace."""
    cob_map = {"Total": "TOTAL", "España": "NATIVE", "Extranjero": "FOREIGN"}

    # EM 33545: External immigration inflow by CCAA & birthplace (2008-2021)
    p_em = fetch_ine_csv(
        33545,
        notes="INE EM (2008-2021) external immigration inflow by CCAA, sex, age, and birthplace.",
    )
    r_em = pd.read_csv(io.StringIO(p_em.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in_em = len(r_em)
    m_em = (r_em["Sexo"].str.strip() == "Ambos sexos") & (r_em["Grupo quinquenal de edad"].str.strip() == "Total")
    f_em = r_em.loc[m_em].copy()
    print(f"[INE filter] Table 33545: kept {len(f_em):,} total age/sex rows out of {in_em:,}")

    df_em = pd.DataFrame(
        {
            "freq": "A",
            "source_survey": "EM",
            "table_id": "33545",
            "geo_code": _map_nuts2(f_em["Comunidades y ciudades autónomas"], context="INE_33545"),
            "time_period": f_em["Periodo"].str.strip(),
            "year": f_em["Periodo"].str.strip().astype(int),
            "birth_group": f_em["País de nacimiento"].str.strip().map(cob_map),
            "flow_type": "EXTERNAL_IMMIGRATION",
            "value": parse_spanish_numeric(f_em["Total"], context="INE_33545"),
            "flag": "",
        }
    )

    # EMCR 69763: Total / External / Internal net migration balance by CCAA & birthplace (2021-2025)
    p_emcr = fetch_ine_csv(
        69763,
        notes="INE EMCR (2021-2025) migration net balances (total/external/internal) by CCAA, age, sex, and birthplace.",
    )
    r_emcr = pd.read_csv(io.StringIO(p_emcr.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in_emcr = len(r_emcr)
    m_emcr = (r_emcr["Sexo"].str.strip() == "Ambos sexos") & (r_emcr["Edad"].str.strip() == "Total")
    f_emcr = r_emcr.loc[m_emcr].copy()
    print(f"[INE filter] Table 69763: kept {len(f_emcr):,} total age/sex rows out of {in_emcr:,}")

    geo_labels = f_emcr["Comunidades y Ciudades Autónomas"].str.strip()
    geo_labels = geo_labels.where(geo_labels != "", f_emcr["Total Nacional"].str.strip())
    bal_map = {
        "Saldo total": "NET_TOTAL",
        "Saldo exterior": "NET_EXTERNAL",
        "Saldo interior": "NET_INTERNAL",
    }
    period_str = f_emcr["Periodo"].str.strip()
    years_emcr = period_str.astype(int)
    prov_emcr = fetch_ine_provisional_periods(69763, quarterly=False)
    flags = pd.Series("", index=f_emcr.index, dtype="object")
    flags.loc[years_emcr == 2021] = "b"
    flags.loc[period_str.isin(prov_emcr)] = flags.loc[period_str.isin(prov_emcr)] + "p"

    df_emcr = pd.DataFrame(
        {
            "freq": "A",
            "source_survey": "EMCR",
            "table_id": "69763",
            "geo_code": _map_nuts2(geo_labels, context="INE_69763"),
            "time_period": period_str,
            "year": years_emcr,
            "birth_group": f_emcr["País de nacimiento"].str.strip().map(cob_map),
            "flow_type": f_emcr["Tipo de saldo"].str.strip().map(bal_map),
            "value": parse_spanish_numeric(f_emcr["Total"], context="INE_69763"),
            "flag": flags,
        }
    )

    df = pd.concat([df_em, df_emcr], ignore_index=True)
    df = df.sort_values(["source_survey", "flow_type", "geo_code", "birth_group", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_migration_flows (EM 33545 + EMCR 69763)",
        input_row_count=in_em + in_emcr,
        primary_keys=["source_survey", "geo_code", "flow_type", "birth_group", "time_period"],
        row_delta_reason="Selected total age/sex slices (Sexo='Ambos sexos', Edad='Total') in EM 33545 and EMCR 69763",
    )
    out = PROCESSED_DIR / "ine_regional_migration_flows.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_eurostat_regional_demo_tourism() -> pd.DataFrame:
    """Ingest Eurostat NUTS-2 `demo_r_gind3` (2000-2026) and `tour_occ_nin2` (1990-2025)."""
    geo_params = [("geo", g) for g in SPAIN_NUTS2_NAMES]

    raw_demo = fetch_eurostat_jsonstat(
        "demo_r_gind3",
        [
            ("freq", "A"),
            *[
                ("indic_de", ind)
                for ind in ("JAN", "GROW", "NATGROW", "CNMIGRAT", "GROWRT", "NATGROWRT", "CNMIGRATRT")
            ],
            *geo_params,
        ],
        raw_filename="eurostat_regional_demo_gind.json",
        notes="NUTS-2 annual demographic balance (population, natural change, net migration + stat adj).",
    )
    df_demo, n_demo = parse_eurostat_jsonstat(raw_demo)
    df_demo["dataset"] = "demo_r_gind3"
    df_demo["metric_id"] = "DEMO_" + df_demo["indic_de"]
    df_demo["sub_dim"] = "TOTAL"
    df_demo["unit"] = df_demo["indic_de"].map(
        lambda x: "RATE_PER_1000" if x.endswith("RT") else "NR"
    )
    df_demo = df_demo.drop(columns=["indic_de"])

    raw_tour = fetch_eurostat_jsonstat(
        "tour_occ_nin2",
        [
            ("freq", "A"),
            ("nace_r2", "I551-I553"),
            *[("c_resid", c) for c in ("TOTAL", "DOM", "FOR")],
            *[("unit", u) for u in ("NR", "P_THAB")],
            *geo_params,
        ],
        raw_filename="eurostat_regional_tourism_nights.json",
        notes="NUTS-2 nights spent at tourist accommodation establishments (I551-I553, total & per 1,000 hab).",
    )
    df_tour, n_tour = parse_eurostat_jsonstat(raw_tour)
    df_tour["dataset"] = "tour_occ_nin2"
    df_tour["metric_id"] = "TOUR_NIGHTS_" + df_tour["unit"]
    df_tour["sub_dim"] = df_tour["c_resid"]
    df_tour = df_tour.drop(columns=["nace_r2", "c_resid"])

    df = pd.concat([df_demo, df_tour], ignore_index=True)
    df["year"] = df["time_period"].astype(int)
    cols = ["freq", "dataset", "geo_code", "time_period", "year", "metric_id", "sub_dim", "unit", "value", "flag"]
    df = df[cols].sort_values(["dataset", "geo_code", "metric_id", "sub_dim", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_regional_demo_tourism (demo_r_gind3 + tour_occ_nin2)",
        input_row_count=n_demo + n_tour,
        primary_keys=["dataset", "geo_code", "metric_id", "sub_dim", "time_period"],
        row_delta_reason="JSON-stat grid expansion across 20 Spanish geos (missing preserved as NaN)",
    )
    out = PROCESSED_DIR / "eurostat_regional_demo_tourism.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ingest_regional_pop_2x2()
    ingest_regional_age_cob_jan1()
    ingest_regional_origin_groups()
    ingest_regional_households()
    ingest_regional_migration_flows()
    ingest_eurostat_regional_demo_tourism()


if __name__ == "__main__":
    main()
