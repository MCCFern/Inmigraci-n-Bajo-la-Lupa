"""Ingest INE population stock (ECP 2x2 origin matrix) and migration flows (EM 2008-2021 + EMCR 2021-2025).

Official INE Tables:
- `79273` (ECP): Resident population by date, sex, citizenship (Spanish/Foreign) and country of birth (Spain/Abroad).
- `24293` (EM, 2008-2021): External immigration flow by year, citizenship and country of birth (Spain/Abroad).
- `24301` (EM, 2008-2021): External emigration flow by year, country of birth (Spain/Abroad) and citizenship.
- `24309` (EM, 2008-2021): External net migration by year, citizenship and country of birth (Spain/Abroad).
- `69688` (EMCR, 2021-2025): External immigrations by year, sex, age, citizenship and country of birth (Spain/Abroad).
- `69703` (EMCR, 2021-2025): External emigrations by year, sex, age, citizenship and country of birth (Spain/Abroad).

Methodological Note:
In 2021, INE replaced *Estadística de Migraciones* (EM) with *Estadística de Migraciones y Cambios de Residencia*
(EMCR). Both surveys report 2021; we preserve both surveys explicitly and attach `flag = "b"` to 2021 EMCR records
so downstream analyses can measure the exact splice discontinuity rather than hiding it.
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from src.config import PROCESSED_DIR, RAW_DIR
from src.ingest.validation import print_validation_summary, write_fetch_metadata

INE_CSV_BDSC_BASE = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc"
INE_WSTEMPUS_BASE = "https://servicios.ine.es/wstempus/js/ES"
_ES_NUM_RE = re.compile(r"^[+-]?\d{1,3}(?:\.\d{3})*(?:,\d+)?$|^[+-]?\d+(?:,\d+)?$")

_SPANISH_MONTH_TO_ISO: dict[str, str] = {
    "enero": "01",
    "abril": "04",
    "julio": "07",
    "octubre": "10",
}
# INE FK_Periodo codes for quarterly 1-of-month dates (19=Jan, 20=Apr, 21=Jul, 22=Oct) and annual (28=Annual)
_FK_PERIODO_TO_MONTH: dict[int, str] = {19: "01", 20: "04", 21: "07", 22: "10"}
_ECP_DATE_RE = re.compile(r"^1 de (enero|abril|julio|octubre) de (\d{4})$")


def fetch_ine_provisional_periods(table_id: int, *, quarterly: bool = False, nult: int = 12) -> set[str]:
    """Query INE JSON API (`DATOS_TABLA`) dynamically to detect official provisional periods (`FK_TipoDato != 1`)."""
    url = f"{INE_WSTEMPUS_BASE}/DATOS_TABLA/{table_id}"
    resp = requests.get(url, params={"nult": nult}, timeout=30)
    resp.raise_for_status()
    series_list = resp.json()
    prov_periods: set[str] = set()
    if isinstance(series_list, list) and series_list:
        for pt in series_list[0].get("Data", []):
            if pt.get("FK_TipoDato", 1) != 1:
                yr = str(pt.get("Anyo"))
                if quarterly:
                    mm = _FK_PERIODO_TO_MONTH.get(int(pt.get("FK_Periodo", 0)))
                    if mm:
                        prov_periods.add(f"{yr}-{mm}-01")
                else:
                    prov_periods.add(yr)
    return prov_periods


def fetch_ine_csv(table_id: int, *, notes: str) -> Path:
    """Download an official INE `csv_bdsc` table to `data/raw/` with a `*_meta.json` sidecar."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    url = f"{INE_CSV_BDSC_BASE}/{table_id}.csv"
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    raw_path = RAW_DIR / f"ine_{table_id}.csv"
    raw_path.write_bytes(response.content)
    write_fetch_metadata(
        raw_path,
        source_org="INE",
        dataset_code=str(table_id),
        url=response.url,
        query_params={"format": "csv_bdsc"},
        notes=notes,
    )
    print(f"[INE fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")
    return raw_path


def parse_spanish_numeric(series: pd.Series, *, context: str) -> pd.Series:
    """Parse INE Spanish-formatted numbers (`1.234.567,89`) with zero silent data loss."""
    stripped = series.astype(str).str.strip()
    empty_mask = stripped.isin(["", "..", "."])
    n_empty = int(empty_mask.sum())
    if n_empty > 0:
        counts = stripped[empty_mask].value_counts().to_dict()
        print(f"[INE parse] {context}: {n_empty:,} explicit empty/missing cells preserved as NaN ({counts})")

    non_empty = stripped[~empty_mask]
    valid_mask = non_empty.str.match(_ES_NUM_RE)
    if not valid_mask.all():
        offending = non_empty[~valid_mask].value_counts().head(20).to_dict()
        raise ValueError(f"[{context}] Unrecognized numeric strings: {offending}")

    normalized = non_empty.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    out = pd.Series(np.nan, index=series.index, dtype="float64")
    out.loc[~empty_mask] = normalized.astype("float64")
    return out


def ingest_ecp_2x2() -> pd.DataFrame:
    """Ingest INE table `79273` (quarterly 2x2 matrix of citizenship x country of birth since 2002)."""
    raw_path = fetch_ine_csv(
        79273,
        notes="ECP national resident population by date, sex, citizenship (ES/Foreign) and birth place (ES/Foreign).",
    )
    text = raw_path.read_text(encoding="utf-8-sig")
    raw_df = pd.read_csv(io.StringIO(text), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    expected_cols = ["Sexo", "Nacionalidad", "País de nacimiento", "Periodo", "Total"]
    if list(raw_df.columns) != expected_cols:
        raise ValueError(f"[INE 79273] Unexpected header {list(raw_df.columns)}, expected {expected_cols}")

    date_parts = raw_df["Periodo"].str.strip().str.extract(_ECP_DATE_RE)
    if date_parts[0].isna().any():
        bad_dates = raw_df.loc[date_parts[0].isna(), "Periodo"].unique().tolist()
        raise ValueError(f"[INE 79273] Unrecognized Periodo format: {bad_dates}")

    months = date_parts[0].map(_SPANISH_MONTH_TO_ISO)
    years = date_parts[1]
    iso_dates = years + "-" + months + "-01"

    sex_map = {"Total": "T", "Hombres": "M", "Mujeres": "F"}
    cit_map = {"Total": "TOTAL", "Española": "NATIVE", "Extranjera": "FOREIGN"}
    cob_map = {"Total": "TOTAL", "España": "NATIVE", "Extranjero": "FOREIGN"}

    df = pd.DataFrame(
        {
            "freq": "Q",
            "geo_code": "ES",
            "time_period": iso_dates,
            "year": years.astype(int),
            "month": months.astype(int),
            "sex": raw_df["Sexo"].map(sex_map),
            "citizenship_group": raw_df["Nacionalidad"].map(cit_map),
            "birth_group": raw_df["País de nacimiento"].map(cob_map),
            "value": parse_spanish_numeric(raw_df["Total"], context="INE_79273"),
            "flag": "",
        }
    )

    # Detect provisional quarters dynamically via INE JSON API (`FK_TipoDato != 1`)
    prov_quarters = fetch_ine_provisional_periods(79273, quarterly=True)
    df.loc[df["time_period"].isin(prov_quarters), "flag"] = "p"
    df = df.sort_values(["time_period", "sex", "citizenship_group", "birth_group"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_ecp_79273_population_2x2",
        input_row_count=input_rows,
        primary_keys=["geo_code", "time_period", "sex", "citizenship_group", "birth_group"],
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "ine_ecp_population_2x2.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def _load_em_table(table_id: int, flow_type: str) -> tuple[pd.DataFrame, int]:
    """Fetch and parse an annual INE EM table (2008-2021)."""
    raw_path = fetch_ine_csv(
        table_id,
        notes=f"INE Estadística de Migraciones (EM, 2008-2021) — {flow_type} by citizenship and country of birth.",
    )
    text = raw_path.read_text(encoding="utf-8-sig")
    raw_df = pd.read_csv(io.StringIO(text), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    required = {"Nacionalidad", "País de nacimiento", "Periodo", "Total"}
    if set(raw_df.columns) != required:
        raise ValueError(f"[INE {table_id}] Unexpected columns {list(raw_df.columns)}")

    cob_map = {"Total": "TOTAL", "España": "NATIVE", "Extranjero": "FOREIGN"}
    df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": "ES",
            "source_survey": "EM",
            "table_id": str(table_id),
            "flow_type": flow_type,
            "time_period": raw_df["Periodo"].str.strip(),
            "year": raw_df["Periodo"].str.strip().astype(int),
            "citizenship_raw": raw_df["Nacionalidad"].str.strip(),
            "birth_group": raw_df["País de nacimiento"].str.strip().map(cob_map),
            "value": parse_spanish_numeric(raw_df["Total"], context=f"INE_{table_id}"),
            "flag": "",
        }
    )
    return df, input_rows


def _load_emcr_table(table_id: int, flow_type: str) -> tuple[pd.DataFrame, int]:
    """Fetch and parse an annual INE EMCR table (2021-2025), keeping both full detail and national totals."""
    raw_path = fetch_ine_csv(
        table_id,
        notes=f"INE EMCR (2021-2025) — {flow_type} by sex, age, citizenship and country of birth.",
    )
    text = raw_path.read_text(encoding="utf-8-sig")
    raw_df = pd.read_csv(io.StringIO(text), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    expected = ["País de nacimiento", "Nacionalidad", "Edad", "Sexo", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE {table_id}] Unexpected columns {list(raw_df.columns)}")

    # Filter explicitly to national totals across age & sex (`Edad == 'Total'` and `Sexo == 'Ambos sexos'`)
    # to match EM (`24293`/`24301`) granularity while logging exact row counts.
    mask = (raw_df["Edad"].str.strip() == "Total") & (raw_df["Sexo"].str.strip() == "Ambos sexos")
    filtered = raw_df.loc[mask].copy()
    print(
        f"[INE filter] Table {table_id}: selected {len(filtered):,} national total rows "
        f"(Edad='Total', Sexo='Ambos sexos') out of {input_rows:,} age/sex-disaggregated rows"
    )

    cob_map = {"Total": "TOTAL", "España": "NATIVE", "Extranjero": "FOREIGN"}
    period_str = filtered["Periodo"].str.strip()
    years = period_str.astype(int)
    prov_years = fetch_ine_provisional_periods(table_id, quarterly=False)
    flags = pd.Series("", index=filtered.index, dtype="object")
    flags.loc[years == 2021] = "b"  # Methodological transition EM -> EMCR
    flags.loc[period_str.isin(prov_years)] = flags.loc[period_str.isin(prov_years)] + "p"

    df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": "ES",
            "source_survey": "EMCR",
            "table_id": str(table_id),
            "flow_type": flow_type,
            "time_period": filtered["Periodo"].str.strip(),
            "year": years,
            "citizenship_raw": filtered["Nacionalidad"].str.strip(),
            "birth_group": filtered["País de nacimiento"].str.strip().map(cob_map),
            "value": parse_spanish_numeric(filtered["Total"], context=f"INE_{table_id}"),
            "flag": flags,
        }
    )
    return df, input_rows


def build_2x2_flows(detail_df: pd.DataFrame) -> pd.DataFrame:
    """Derive the clean 2x2 (`citizenship_group` x `birth_group`) flow matrix across EM and EMCR.

    In INE tables `24293`/`24301`/`24309`/`69688`/`69703`, `citizenship_raw` lists `'Total'`, `'Española'`,
    and individual foreign countries/EU aggregates. Foreign citizenship aggregate is exact (`Total - Española`).
    For EMCR, net external migration (`NET_MIGRATION`) is exact (`IMMIGRATION - EMIGRATION`).
    """
    sub = detail_df[detail_df["citizenship_raw"].isin(["Total", "Española"])].copy()
    sub["citizenship_group"] = sub["citizenship_raw"].map({"Total": "TOTAL", "Española": "NATIVE"})

    piv = sub.pivot_table(
        index=["freq", "geo_code", "source_survey", "flow_type", "time_period", "year", "birth_group", "flag"],
        columns="citizenship_group",
        values="value",
        aggfunc="first",
    ).reset_index()

    piv["FOREIGN"] = piv["TOTAL"] - piv["NATIVE"]
    melted = piv.melt(
        id_vars=["freq", "geo_code", "source_survey", "flow_type", "time_period", "year", "birth_group", "flag"],
        value_vars=["TOTAL", "NATIVE", "FOREIGN"],
        var_name="citizenship_group",
        value_name="value",
    )

    # Derive NET_MIGRATION for EMCR (where 69688=IMMIGRATION and 69703=EMIGRATION)
    emcr = melted[melted["source_survey"] == "EMCR"]
    emcr_piv = emcr.pivot_table(
        index=["freq", "geo_code", "source_survey", "time_period", "year", "birth_group", "citizenship_group", "flag"],
        columns="flow_type",
        values="value",
        aggfunc="first",
    ).reset_index()
    emcr_piv["value"] = emcr_piv["IMMIGRATION"] - emcr_piv["EMIGRATION"]
    emcr_piv["flow_type"] = "NET_MIGRATION"
    emcr_net = emcr_piv[melted.columns]

    out = pd.concat([melted, emcr_net], ignore_index=True)
    # Canonical spliced preference column: EM for <=2020, EMCR for >=2021 (keeping 2021 EM for overlap audit)
    out["is_canonical_series"] = (
        ((out["source_survey"] == "EM") & (out["year"] <= 2020))
        | ((out["source_survey"] == "EMCR") & (out["year"] >= 2021))
    )
    out = out.sort_values(
        ["year", "source_survey", "flow_type", "citizenship_group", "birth_group"]
    ).reset_index(drop=True)
    return out


def ingest_migration_flows() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ingest, validate, and export both detailed and 2x2 spliced INE external migration flows."""
    em_imm, n1 = _load_em_table(24293, "IMMIGRATION")
    em_emi, n2 = _load_em_table(24301, "EMIGRATION")
    em_net, n3 = _load_em_table(24309, "NET_MIGRATION")
    emcr_imm, n4 = _load_emcr_table(69688, "IMMIGRATION")
    emcr_emi, n5 = _load_emcr_table(69703, "EMIGRATION")

    total_input_rows = n1 + n2 + n3 + n4 + n5
    detail_df = pd.concat([em_imm, em_emi, em_net, emcr_imm, emcr_emi], ignore_index=True)

    print_validation_summary(
        detail_df,
        dataset_name="ine_migration_flows_detail (EM 2008-2021 + EMCR 2021-2025)",
        input_row_count=total_input_rows,
        primary_keys=["geo_code", "source_survey", "flow_type", "time_period", "citizenship_raw", "birth_group"],
        row_delta_reason="Selected national total age/sex slice (Edad='Total', Sexo='Ambos sexos') in EMCR 69688/69703 to match EM granularity",
    )

    detail_path = PROCESSED_DIR / "ine_migration_flows_detail.parquet"
    detail_df.to_parquet(detail_path, index=False)
    print(f"[Export] Wrote {detail_path} ({len(detail_df):,} rows)")

    flows_2x2 = build_2x2_flows(detail_df)
    print_validation_summary(
        flows_2x2,
        dataset_name="ine_migration_flows_2x2 (EM + EMCR spliced with 2021 overlap)",
        input_row_count=len(detail_df),
        primary_keys=[
            "geo_code",
            "source_survey",
            "flow_type",
            "time_period",
            "citizenship_group",
            "birth_group",
        ],
        row_delta_reason="Aggregated individual citizenship countries into 2x2 (TOTAL/NATIVE/FOREIGN citizenship x birth) and derived EMCR NET_MIGRATION",
    )

    out_2x2_path = PROCESSED_DIR / "ine_migration_flows_2x2.parquet"
    flows_2x2.to_parquet(out_2x2_path, index=False)
    print(f"[Export] Wrote {out_2x2_path} ({len(flows_2x2):,} rows)")
    return detail_df, flows_2x2


def main() -> None:
    ingest_ecp_2x2()
    ingest_migration_flows()


if __name__ == "__main__":
    main()
