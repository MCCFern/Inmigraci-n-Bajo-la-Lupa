"""Ingest regional (NUTS-2 / CCAA) rents, CPI, house prices, sales, tourist dwellings, tenure, 2021 census, and BdE permits.

Official Sources:
- INE IPVA `59056` (2011-2024) & `59004` (2021-2024): Official regional rent index (total, new vs. existing leases).
- INE IPC `76137` (2002M01-present): Regional CPI general index & `04.1 Alquiler de vivienda` subgroup (+ annual avg).
- INE IPV `80271` (2007-2025): Annual regional house purchase price index (general, new, second-hand).
- INE `6155` (2007-2025): Annual dwelling transactions by CCAA (total, new, used, free, protected).
- INE `39364` & `39365` (2020-2026): Tourist dwellings, beds, and % share of census housing stock by CCAA.
- INE ECV `76845` (2004-2025): Household tenure status (% owner, market rent, below-market rent, rent-free) by CCAA.
- INE 2021 Housing Census `tpx=59531` (electricity-verified vacancies) & `tpx=59521` (construction era).
- Banco de España `si_1_5.csv` (1995-2025): National permits (`visados`), starts (ES, Madrid, Barcelona, East Coast),
  appraised EUR/m2, price-to-income, mortgage effort, and total dwelling stock benchmark.
"""

from __future__ import annotations

import csv
import io
import re
from pathlib import Path

import pandas as pd
import requests

from src.config import INE_CCAA_TO_NUTS2, PROCESSED_DIR, RAW_DIR, SPAIN_NUTS2_NAMES
from src.ingest.ine_migration_flows import fetch_ine_csv, parse_spanish_numeric
from src.ingest.validation import print_validation_summary, write_fetch_metadata

INE_TPX_CSV_BASE = "https://www.ine.es/jaxi/files/tpx/es/csv_bdsc"
BDE_CSV_BASE = "https://www.bde.es/webbe/es/estadisticas/compartido/datos/csv"
ISTAC_HOUSING_CSV_URL = (
    "https://datos.canarias.es/api/estadisticas/statistical-resources/v1.0/datasets/"
    "ISTAC/E25004A_000001/~latest.csv"
)
_MONTH_RE = re.compile(r"^(\d{4})M(\d{2})$")
_ISTAC_MONTH_RE = re.compile(r"^(\d{4})-M(\d{2})$")
_ISTAC_YEAR_RE = re.compile(r"^(\d{4})$")
_BDE_DATE_MONTH_RE = re.compile(r"^([A-Z]{3})\s+(\d{4})$")
_ES_BDE_MONTHS = {
    "ENE": "01", "FEB": "02", "MAR": "03", "ABR": "04", "MAY": "05", "JUN": "06",
    "JUL": "07", "AGO": "08", "SEP": "09", "OCT": "10", "NOV": "11", "DIC": "12",
}


def _map_nuts2(series: pd.Series, *, context: str) -> pd.Series:
    cleaned = series.astype(str).str.strip()
    mapped = cleaned.map(INE_CCAA_TO_NUTS2)
    unmapped = mapped.isna()
    if unmapped.any():
        bad = sorted(cleaned[unmapped].unique().tolist())
        raise ValueError(f"[{context}] Unmapped CCAA labels: {bad}")
    return mapped


def fetch_ine_tpx_csv(table_id: int, *, notes: str) -> Path:
    """Download an immutable INE `jaxi/files/tpx/es/csv_bdsc` table to `data/raw/` with `*_meta.json`."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    url = f"{INE_TPX_CSV_BASE}/{table_id}.csv"
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    raw_path = RAW_DIR / f"ine_tpx_{table_id}.csv"
    raw_path.write_bytes(resp.content)
    write_fetch_metadata(
        raw_path,
        source_org="INE",
        dataset_code=f"tpx_{table_id}",
        url=resp.url,
        query_params={"format": "csv_bdsc_tpx"},
        notes=notes,
    )
    print(f"[INE tpx fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")
    return raw_path


def ingest_regional_ipva_rents() -> pd.DataFrame:
    """Ingest INE IPVA `59056` (2011-2024, building type) and `59004` (2021-2024, new vs. existing contracts)."""
    # 59056: building type
    p1 = fetch_ine_csv(59056, notes="INE IPVA regional rent index by building type (2011-2024).")
    r1 = pd.read_csv(io.StringIO(p1.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in1 = len(r1)
    geo1 = r1["Comunidades y Ciudades Autónomas"].str.strip()
    geo1 = geo1.where(geo1 != "", r1["Total Nacional"].str.strip())
    bldg_map = {"Total": "TOTAL", "Vivienda unifamiliar": "DETACHED", "Vivienda colectiva": "MULTI_FAMILY"}
    dtype_map = {"Índice": "INDEX_2015_100", "Variación anual": "YOY_PCT"}

    df1 = pd.DataFrame(
        {
            "freq": "A",
            "source_table": "INE_59056",
            "geo_code": _map_nuts2(geo1, context="INE_59056"),
            "time_period": r1["Periodo"].str.strip(),
            "year": r1["Periodo"].str.strip().astype(int),
            "breakdown_type": "BUILDING_TYPE",
            "breakdown_code": r1["Tipo de edificación"].str.strip().map(bldg_map),
            "metric_type": r1["Tipo de dato"].str.strip().map(dtype_map),
            "value": parse_spanish_numeric(r1["Total"], context="INE_59056"),
            "flag": "",
        }
    )

    # 59004: contract tenure (new vs. existing)
    p2 = fetch_ine_csv(59004, notes="INE IPVA regional rent index by contract tenure: new vs. existing (2021-2024).")
    r2 = pd.read_csv(io.StringIO(p2.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in2 = len(r2)
    geo2 = r2["Comunidades y Ciudades Autónomas"].str.strip()
    geo2 = geo2.where(geo2 != "", r2["Total Nacional"].str.strip())
    ten_map = {"Total": "TOTAL", "Nuevo contrato": "NEW_CONTRACT", "Contrato existente": "EXISTING_CONTRACT"}

    df2 = pd.DataFrame(
        {
            "freq": "A",
            "source_table": "INE_59004",
            "geo_code": _map_nuts2(geo2, context="INE_59004"),
            "time_period": r2["Periodo"].str.strip(),
            "year": r2["Periodo"].str.strip().astype(int),
            "breakdown_type": "CONTRACT_TENURE",
            "breakdown_code": r2["Antigüedad del contrato de arrendamiento"].str.strip().map(ten_map),
            "metric_type": r2["Tipo de dato"].str.strip().map(dtype_map),
            "value": parse_spanish_numeric(r2["Total"], context="INE_59004"),
            "flag": "",
        }
    )

    df = pd.concat([df1, df2], ignore_index=True)
    df = df.sort_values(["source_table", "geo_code", "breakdown_code", "metric_type", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_ipva_rents (INE 59056 + 59004)",
        input_row_count=in1 + in2,
        primary_keys=["source_table", "geo_code", "breakdown_code", "metric_type", "time_period"],
    )
    out = PROCESSED_DIR / "ine_regional_ipva_rents.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_regional_cpi_and_ipv() -> pd.DataFrame:
    """Ingest INE IPC `76137` (General & `04.1 Alquiler`, monthly + 12-mo annual avg) and IPV `80271` (annual)."""
    # 76137: ECOICOP v2 regional CPI
    p_ipc = fetch_ine_csv(76137, notes="INE IPC ECOICOP v2 regional CPI subgroups (General & 04.1 actual rentals).")
    raw_ipc = pd.read_csv(io.StringIO(p_ipc.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in_ipc = len(raw_ipc)

    subg_map = {
        "Índice general": "CPI_GENERAL",
        "04.1 Alquiler de vivienda": "CPI_RENT_041",
    }
    mask = (raw_ipc["Tipo de dato"].str.strip() == "Índice") & (raw_ipc["Subgrupos ECOICOP ver.2"].str.strip().isin(subg_map))
    f_ipc = raw_ipc.loc[mask].copy()
    print(
        f"[INE filter] Table 76137: kept {len(f_ipc):,} monthly index rows (General & 04.1 Rent) "
        f"out of {in_ipc:,} raw subgroup rows"
    )

    m_ext = f_ipc["Periodo"].str.strip().str.extract(_MONTH_RE)
    if m_ext[0].isna().any():
        bad = f_ipc.loc[m_ext[0].isna(), "Periodo"].unique().tolist()[:10]
        raise ValueError(f"[INE 76137] Unrecognized monthly period format: {bad}")

    ipc_m = pd.DataFrame(
        {
            "freq": "M",
            "source_table": "INE_76137",
            "geo_code": _map_nuts2(f_ipc["Comunidades y Ciudades Autónomas"], context="INE_76137"),
            "time_period": f_ipc["Periodo"].str.strip(),
            "year": m_ext[0].astype(int),
            "metric_code": f_ipc["Subgrupos ECOICOP ver.2"].str.strip().map(subg_map),
            "metric_type": "INDEX",
            "value": parse_spanish_numeric(f_ipc["Total"], context="INE_76137"),
            "flag": "",
        }
    )

    # Exact 12-month calendar annual averages (only complete 12-month years!)
    grp = (
        ipc_m.dropna(subset=["value"])
        .groupby(["geo_code", "metric_code", "year"], as_index=False)
        .agg(value=("value", "mean"), n_months=("value", "count"))
    )
    complete = grp[grp["n_months"] == 12].copy()
    skipped_incomplete = int((grp["n_months"] < 12).sum())
    print(
        f"[INE 76137 annualize] Created {len(complete):,} complete 12-month annual averages "
        f"(excluded {skipped_incomplete} incomplete year-geo-series rows)"
    )
    ipc_a = pd.DataFrame(
        {
            "freq": "A",
            "source_table": "INE_76137_ANN_AVG",
            "geo_code": complete["geo_code"],
            "time_period": complete["year"].astype(str),
            "year": complete["year"],
            "metric_code": complete["metric_code"],
            "metric_type": "INDEX_ANN_AVG",
            "value": complete["value"],
            "flag": "",
        }
    )

    # 80271: Annual House Price Index (IPV) by CCAA
    p_ipv = fetch_ine_csv(80271, notes="INE IPV annual house purchase price index by CCAA (2007-2025).")
    r_ipv = pd.read_csv(io.StringIO(p_ipv.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in_ipv = len(r_ipv)
    ipv_cat = {
        "General": "IPV_GENERAL",
        "Vivienda nueva": "IPV_NEW",
        "Vivienda segunda mano": "IPV_RESALE",
    }
    ipv_type = {"Media anual": "INDEX_ANN_AVG", "Variación anual": "YOY_PCT"}
    ipv_df = pd.DataFrame(
        {
            "freq": "A",
            "source_table": "INE_80271",
            "geo_code": _map_nuts2(r_ipv["Comunidades y Ciudades Autónomas"], context="INE_80271"),
            "time_period": r_ipv["Periodo"].str.strip(),
            "year": r_ipv["Periodo"].str.strip().astype(int),
            "metric_code": r_ipv["General, vivienda nueva y de segunda mano"].str.strip().map(ipv_cat),
            "metric_type": r_ipv["Índices y tasas"].str.strip().map(ipv_type),
            "value": parse_spanish_numeric(r_ipv["Total"], context="INE_80271"),
            "flag": "",
        }
    )

    df = pd.concat([ipc_m, ipc_a, ipv_df], ignore_index=True)
    df = df.sort_values(["source_table", "geo_code", "metric_code", "metric_type", "time_period"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_cpi_and_ipv (IPC 76137 + IPV 80271)",
        input_row_count=in_ipc + in_ipv,
        primary_keys=["source_table", "freq", "geo_code", "metric_code", "metric_type", "time_period"],
        row_delta_reason="Filtered IPC 76137 to General & 04.1 Index rows, added 12-month annual averages, appended IPV 80271",
    )
    out = PROCESSED_DIR / "ine_regional_cpi_and_ipv.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_housing_supply_tourism_tenure() -> pd.DataFrame:
    """Ingest INE `6155` (sales), `39364` & `39365` (tourist dwellings), and ECV `76845` (tenure)."""
    parts: list[pd.DataFrame] = []
    input_total = 0

    # 6155: annual dwelling transactions (strictly filter Provincias == ''!)
    p6155 = fetch_ine_csv(6155, notes="INE annual dwelling transactions (new vs. resale, free vs. protected) by CCAA.")
    r6155 = pd.read_csv(io.StringIO(p6155.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_total += len(r6155)
    f6155 = r6155[r6155["Provincias"].str.strip() == ""].copy()
    print(f"[INE filter] Table 6155: kept {len(f6155):,} national/CCAA rows (skipped {len(r6155) - len(f6155):,} provincial rows)")
    geo6155 = f6155["Comunidades y Ciudades Autónomas"].str.strip()
    geo6155 = geo6155.where(geo6155 != "", f6155["Total Nacional"].str.strip())
    reg_map = {
        "Viviendas: Total": "TX_TOTAL",
        "Vivienda nueva": "TX_NEW",
        "Vivienda usada": "TX_RESALE",
        "Vivienda libre": "TX_FREE",
        "Vivienda protegida": "TX_PROTECTED",
    }
    parts.append(
        pd.DataFrame(
            {
                "freq": "A",
                "source_table": "INE_6155",
                "geo_code": _map_nuts2(geo6155, context="INE_6155"),
                "time_period": f6155["Periodo"].str.strip(),
                "year": f6155["Periodo"].str.strip().astype(int),
                "metric_code": f6155["Régimen y estado"].str.strip().map(reg_map),
                "unit": "COUNT",
                "value": parse_spanish_numeric(f6155["Total"], context="INE_6155"),
                "flag": "",
            }
        )
    )

    # 39364: tourist dwellings, beds, beds per dwelling
    p39364 = fetch_ine_csv(39364, notes="INE experimental tourist dwellings and beds by CCAA (2020-2026).")
    r39364 = pd.read_csv(io.StringIO(p39364.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_total += len(r39364)
    f39364 = r39364[r39364["Provincias"].str.strip() == ""].copy()
    print(f"[INE filter] Table 39364: kept {len(f39364):,} national/CCAA rows (skipped {len(r39364) - len(f39364):,} provincial rows)")
    geo39364 = f39364["Comunidades y Ciudades Autónomas"].str.strip()
    geo39364 = geo39364.where(geo39364 != "", f39364["Total Nacional"].str.strip())
    td_map = {
        "Viviendas turísticas": "TOURIST_DWELLINGS",
        "Plazas": "TOURIST_BEDS",
        "Plazas por vivienda turística": "BEDS_PER_DWELLING",
    }
    td_unit = {"TOURIST_DWELLINGS": "COUNT", "TOURIST_BEDS": "COUNT", "BEDS_PER_DWELLING": "RATIO"}
    mcode364 = f39364["Viviendas y plazas"].str.strip().map(td_map)
    parts.append(
        pd.DataFrame(
            {
                "freq": "M",
                "source_table": "INE_39364",
                "geo_code": _map_nuts2(geo39364, context="INE_39364"),
                "time_period": f39364["Periodo"].str.strip(),
                "year": f39364["Periodo"].str.strip().str.slice(0, 4).astype(int),
                "metric_code": mcode364,
                "unit": mcode364.map(td_unit),
                "value": parse_spanish_numeric(f39364["Total"], context="INE_39364"),
                "flag": "",
            }
        )
    )

    # 39365: tourist dwellings as % of census housing stock
    p39365 = fetch_ine_csv(39365, notes="INE tourist dwellings as % of total census housing stock by CCAA.")
    r39365 = pd.read_csv(io.StringIO(p39365.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_total += len(r39365)
    f39365 = r39365[r39365["Provincias"].str.strip() == ""].copy()
    print(f"[INE filter] Table 39365: kept {len(f39365):,} national/CCAA rows (skipped {len(r39365) - len(f39365):,} provincial rows)")
    geo39365 = f39365["Comunidades y Ciudades Autónomas"].str.strip()
    geo39365 = geo39365.where(geo39365 != "", f39365["Total Nacional"].str.strip())
    parts.append(
        pd.DataFrame(
            {
                "freq": "M",
                "source_table": "INE_39365",
                "geo_code": _map_nuts2(geo39365, context="INE_39365"),
                "time_period": f39365["Periodo"].str.strip(),
                "year": f39365["Periodo"].str.strip().str.slice(0, 4).astype(int),
                "metric_code": "TOURIST_DWELLINGS_PCT_STOCK",
                "unit": "PC",
                "value": parse_spanish_numeric(f39365["Total"], context="INE_39365"),
                "flag": "",
            }
        )
    )

    # 76845: ECV household tenure status by CCAA (2004-2025)
    p76845 = fetch_ine_csv(76845, notes="INE ECV households by housing tenure regime (%) and CCAA (2004-2025).")
    r76845 = pd.read_csv(io.StringIO(p76845.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_total += len(r76845)
    ten_map = {
        "Propiedad": "TENURE_OWNER",
        "Propiedad con hipoteca": "TENURE_OWNER_MORTGAGE",
        "Propiedad sin hipoteca": "TENURE_OWNER_OUTRIGHT",
        "Alquiler a precio de mercado": "TENURE_MARKET_RENT",
        "Alquiler inferior al precio de mercado": "TENURE_SUBSIDIZED_RENT",
        "Cesión": "TENURE_RENT_FREE",
    }
    raw_ten = r76845["Régimen de tenencia de la vivienda principal"].str.strip()
    unmapped_ten = sorted(set(raw_ten.unique()) - set(ten_map.keys()))
    if unmapped_ten:
        raise ValueError(f"[INE 76845] Unmapped tenure labels: {unmapped_ten}")
    parts.append(
        pd.DataFrame(
            {
                "freq": "A",
                "source_table": "INE_76845",
                "geo_code": _map_nuts2(r76845["Comunidades y Ciudades Autónomas"], context="INE_76845"),
                "time_period": r76845["Periodo"].str.strip(),
                "year": r76845["Periodo"].str.strip().astype(int),
                "metric_code": raw_ten.map(ten_map),
                "unit": "PC",
                "value": parse_spanish_numeric(r76845["Total"], context="INE_76845"),
                "flag": "",
            }
        )
    )

    df = pd.concat(parts, ignore_index=True)
    df = df.sort_values(["source_table", "geo_code", "metric_code", "time_period"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_regional_housing_supply_tourism_tenure (6155, 39364, 39365, 76845)",
        input_row_count=input_total,
        primary_keys=["source_table", "geo_code", "metric_code", "time_period"],
        row_delta_reason="Filtered provincial rows out of hierarchical tables 6155, 39364, and 39365",
    )
    out = PROCESSED_DIR / "ine_regional_housing_supply_tourism_tenure.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def _slug_es(label: str) -> str:
    txt = label.strip().lower()
    repl = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n", "ü": "u"}
    for k, v in repl.items():
        txt = txt.replace(k, v)
    txt = re.sub(r"[^a-z0-9]+", "_", txt).strip("_")
    return txt.upper()


def ingest_census2021_vacancies_and_era() -> pd.DataFrame:
    """Ingest INE 2021 Housing Census electricity-verified vacancies (`tpx=59531`) & construction era (`tpx=59521`)."""
    # 59531: electricity-consumption intensity -> vacant vs sporadic vs occupied
    p531 = fetch_ine_tpx_csv(59531, notes="INE 2021 Housing Census: dwellings by electricity consumption intensity (vacancies).")
    r531 = pd.read_csv(io.StringIO(p531.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in531 = len(r531)
    m531 = (r531["Provincias"].str.strip() == "") & (r531["Municipios"].str.strip() == "")
    f531 = r531.loc[m531].copy()
    print(f"[INE filter] tpx=59531: kept {len(f531):,} national/CCAA rows (skipped {in531 - len(f531):,} prov/muni rows)")
    geo531 = f531["Comunidades y Ciudades Autónomas"].str.strip()
    geo531 = geo531.where(geo531 != "", f531["Total Nacional"].str.strip())

    df531 = pd.DataFrame(
        {
            "freq": "A",
            "source_table": "INE_TPX_59531",
            "geo_code": _map_nuts2(geo531, context="INE_TPX_59531"),
            "time_period": "2021",
            "year": 2021,
            "dimension_type": "ELECTRICITY_USAGE",
            "sub_type": "ALL_DWELLINGS",
            "category_raw": f531["Consumo eléctrico"].str.strip(),
            "category_code": f531["Consumo eléctrico"].map(_slug_es),
            "value": parse_spanish_numeric(f531["Total"], context="INE_TPX_59531"),
            "flag": "",
        }
    )

    # 59521: dwelling stock by construction era & primary/non-primary
    p521 = fetch_ine_tpx_csv(59521, notes="INE 2021 Housing Census: dwellings by primary/non-primary and construction era.")
    r521 = pd.read_csv(io.StringIO(p521.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    in521 = len(r521)
    geo_col = r521["Comunidad Autónoma y Provincia"].str.strip()
    m521 = geo_col.isin(INE_CCAA_TO_NUTS2)
    f521 = r521.loc[m521].copy()
    print(f"[INE filter] tpx=59521: kept {len(f521):,} national/CCAA rows (skipped {in521 - len(f521):,} provincial rows)")

    type_map = {
        "Total": "ALL_DWELLINGS",
        "Vivienda principal": "PRIMARY",
        "Vivienda no principal": "NON_PRIMARY",
    }
    df521 = pd.DataFrame(
        {
            "freq": "A",
            "source_table": "INE_TPX_59521",
            "geo_code": _map_nuts2(f521["Comunidad Autónoma y Provincia"], context="INE_TPX_59521"),
            "time_period": "2021",
            "year": 2021,
            "dimension_type": "CONSTRUCTION_ERA",
            "sub_type": f521["Tipo de vivienda (principal o no)"].str.strip().map(type_map),
            "category_raw": f521["Año de construcción del edificio"].str.strip(),
            "category_code": f521["Año de construcción del edificio"].map(_slug_es),
            "value": parse_spanish_numeric(f521["Total"], context="INE_TPX_59521"),
            "flag": "",
        }
    )

    df = pd.concat([df531, df521], ignore_index=True)
    df = df.sort_values(["source_table", "geo_code", "sub_type", "category_code"]).reset_index(drop=True)

    n_geos_521 = df521["geo_code"].nunique()
    n_geos_531 = df531["geo_code"].nunique()
    print(f"[Census 2021 audit] Distinct geos: tpx=59531 -> {n_geos_531}, tpx=59521 -> {n_geos_521}")

    print_validation_summary(
        df,
        dataset_name="ine_census2021_vacancies_and_era (tpx=59531 + tpx=59521)",
        input_row_count=in531 + in521,
        primary_keys=["source_table", "geo_code", "sub_type", "category_code", "time_period"],
        row_delta_reason="Filtered municipal and provincial rows to keep ES + 19 NUTS-2 regions only",
    )
    out = PROCESSED_DIR / "ine_census2021_vacancies_and_era.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def _normalize_bde_period(raw_period: str, freq_es: str) -> tuple[str, str]:
    p = raw_period.strip().upper()
    m = _BDE_DATE_MONTH_RE.match(p)
    if m and m.group(1) in _ES_BDE_MONTHS:
        ym = f"{m.group(2)}-{_ES_BDE_MONTHS[m.group(1)]}"
        if freq_es == "MENSUAL":
            return "M", ym
        if freq_es == "TRIMESTRAL":
            q = (int(_ES_BDE_MONTHS[m.group(1)]) - 1) // 3 + 1
            return "Q", f"{m.group(2)}-Q{q}"
        if freq_es == "SEMESTRAL":
            s = 1 if int(_ES_BDE_MONTHS[m.group(1)]) <= 6 else 2
            return "S", f"{m.group(2)}-S{s}"
        return "A", m.group(2)
    if re.match(r"^\d{4}$", p):
        return "A", p
    return "M", p


def ingest_bde_housing_synthesis(*, reuse_existing_raw: bool = False) -> pd.DataFrame:
    """Ingest Banco de España `si_1_5.csv` (national permits, starts, prices, effort, dwelling stock)."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / "bde_si_1_5.csv"
    if reuse_existing_raw and raw_path.exists() and raw_path.with_name("bde_si_1_5_meta.json").exists():
        print(f"[BdE reuse] Using immutable raw file {raw_path.name}")
    else:
        url = f"{BDE_CSV_BASE}/si_1_5.csv"
        resp = requests.get(url, timeout=45)
        resp.raise_for_status()
        raw_path.write_bytes(resp.content)
        write_fetch_metadata(
            raw_path,
            source_org="Banco de España",
            dataset_code="si_1_5",
            url=resp.url,
            query_params={"format": "csv_latin1"},
            notes="Banco de España Summary Indicators 1.5: housing permits (visados), starts, prices, effort, stock.",
        )
        print(f"[BdE fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")

    text = raw_path.read_bytes()
    rows = list(csv.reader(io.StringIO(text.decode("latin-1", errors="replace"))))
    codes = rows[0][1:]
    aliases = rows[2][1:]
    descs = rows[3][1:]
    units = rows[4][1:]
    freqs = rows[5][1:]

    target_aliases = {
        "SI_1_5.4", "SI_1_5.5", "SI_1_5.6", "SI_1_5.7", "SI_1_5.8", "SI_1_5.9",
        "SI_1_5.13", "SI_1_5.16", "SI_1_5.17", "SI_1_5.18", "SI_1_5.19",
        "SI_1_5.21", "SI_1_5.22", "SI_1_5.23",
        "SI_1_5.43", "SI_1_5.44", "SI_1_5.82", "SI_1_5.83",
    }
    keep_idx = [i for i, a in enumerate(aliases) if a.strip() in target_aliases]

    data_rows = rows[6:]
    records: list[dict[str, object]] = []
    n_missing_skipped = 0
    for r in data_rows:
        if not r or not r[0].strip():
            continue
        p_raw = r[0].strip()
        if p_raw.upper().startswith("FUENTE") or p_raw.upper().startswith("NOTA"):
            continue
        for i in keep_idx:
            raw_v = r[i + 1].strip() if i + 1 < len(r) else ""
            if raw_v in ("", "_", "-", "..", "."):
                n_missing_skipped += 1
                continue
            val = float(raw_v)
            freq_code, norm_p = _normalize_bde_period(p_raw, freqs[i].strip().upper())
            if not re.match(r"^\d{4}", norm_p):
                continue
            records.append(
                {
                    "freq": freq_code,
                    "geo_code": "ES",
                    "series_alias": aliases[i].strip(),
                    "series_code": codes[i].strip(),
                    "description": descs[i].strip(),
                    "unit": units[i].strip(),
                    "time_period": norm_p,
                    "year": int(norm_p[:4]),
                    "value": val,
                    "flag": "",
                }
            )

    df = pd.DataFrame(records)
    dup_count = int(df.duplicated(subset=["series_alias", "time_period"]).sum())
    if dup_count > 0:
        raise ValueError(f"[BdE si_1_5] Found {dup_count} conflicting non-null observations on (series_alias, time_period)")
    df = df.sort_values(["series_alias", "time_period"]).reset_index(drop=True)
    print(
        f"[BdE parse] si_1_5.csv: extracted {len(keep_idx)} target series -> {len(df):,} populated observations "
        f"(skipped {n_missing_skipped:,} empty intra-period '_' placeholder cells)"
    )

    print_validation_summary(
        df,
        dataset_name="bde_housing_synthesis (BdE si_1_5)",
        input_row_count=len(data_rows) * len(keep_idx),
        primary_keys=["series_alias", "time_period"],
        row_delta_reason="Selected 18 physical housing supply/affordability series and dropped blank intra-period monthly placeholders for Q/S/A series",
    )
    out = PROCESSED_DIR / "bde_housing_synthesis.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_istac_housing_completions() -> pd.DataFrame:
    """Ingest official ISTAC / MIVAU `E25004A_000001` housing starts & completions (ES + 19 NUTS-2, 2002-2026)."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    resp = requests.get(ISTAC_HOUSING_CSV_URL, timeout=90)
    resp.raise_for_status()
    raw_path = RAW_DIR / "istac_E25004A_000001.csv"
    raw_path.write_bytes(resp.content)
    write_fetch_metadata(
        raw_path,
        source_org="ISTAC / MIVAU",
        dataset_code="E25004A_000001",
        url=resp.url,
        query_params={"format": "csv"},
        notes=(
            "Monthly and annual free-market and protected housing starts & completions "
            "(ES, Autonomous Communities, provinces; 2002-2026). Official MIVAU mirror via ISTAC."
        ),
    )
    print(f"[ISTAC fetch] Saved {raw_path.name} ({raw_path.stat().st_size:,} bytes)")

    raw_df = pd.read_csv(io.BytesIO(resp.content), dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    # Filter strictly to ES + 19 NUTS-2 regions (exclude provincial ESxxx codes)
    geo_raw = raw_df["TERRITORIO_CODE"].str.strip()
    keep_geo = geo_raw.isin(SPAIN_NUTS2_NAMES)
    f_df = raw_df.loc[keep_geo].copy()
    print(
        f"[ISTAC filter] E25004A_000001: kept {len(f_df):,} ES/NUTS-2 rows "
        f"(excluded {input_rows - len(f_df):,} provincial rows)"
    )

    measure_map = {
        "VIVIENDAS_INICIADAS": "STARTS_TOTAL",
        "VIVIENDAS_INICIADAS_LIBRES": "STARTS_FREE",
        "VIVIENDAS_INICIADAS_PROTEGIDAS": "STARTS_PROTECTED",
        "VIVIENDAS_TERMINADAS": "COMPLETIONS_TOTAL",
        "VIVIENDAS_TERMINADAS_LIBRES": "COMPLETIONS_FREE",
        "VIVIENDAS_TERMINADAS_PROTEGIDAS": "COMPLETIONS_PROTECTED",
    }
    raw_med = f_df["MEDIDAS_CODE"].str.strip()
    bad_med = sorted(set(raw_med.unique()) - set(measure_map.keys()))
    if bad_med:
        raise ValueError(f"[ISTAC E25004A_000001] Unmapped MEDIDAS_CODE values: {bad_med}")

    # Normalize annual (YYYY) vs. monthly (YYYY-M## -> YYYY-MM) periods without mixing frequencies
    p_raw = f_df["TIME_PERIOD_CODE"].str.strip()
    is_ann = p_raw.str.match(_ISTAC_YEAR_RE)
    m_ext = p_raw.str.extract(_ISTAC_MONTH_RE)
    is_mon = m_ext[0].notna()
    unrec = ~(is_ann | is_mon)
    if unrec.any():
        bad_p = sorted(p_raw[unrec].unique().tolist())[:10]
        raise ValueError(f"[ISTAC E25004A_000001] Unrecognized TIME_PERIOD_CODE values: {bad_p}")

    freq_col = pd.Series("", index=f_df.index, dtype="object")
    freq_col.loc[is_ann] = "A"
    freq_col.loc[is_mon] = "M"

    norm_period = p_raw.copy()
    norm_period.loc[is_mon] = m_ext.loc[is_mon, 0] + "-" + m_ext.loc[is_mon, 1]
    year_col = norm_period.str.slice(0, 4).astype(int)

    vals = pd.to_numeric(f_df["OBS_VALUE"].str.strip(), errors="coerce")
    flags = f_df["ESTADO_OBSERVACION_CODE"].str.strip()
    n_nan = int(vals.isna().sum())
    flag_counts = flags[flags != ""].value_counts().to_dict()
    print(f"[ISTAC parse] NaN values: {n_nan:,} | Non-empty official flags: {flag_counts}")

    df = pd.DataFrame(
        {
            "freq": freq_col,
            "source_table": "ISTAC_E25004A_000001",
            "geo_code": f_df["TERRITORIO_CODE"].str.strip(),
            "time_period": norm_period,
            "year": year_col,
            "metric_code": raw_med.map(measure_map),
            "unit": "DWELLINGS",
            "value": vals,
            "flag": flags,
        }
    )
    df = df.sort_values(["freq", "geo_code", "metric_code", "time_period"]).reset_index(drop=True)

    # Reconcile ES annual STARTS_TOTAL (2020-2025) against BdE si_1_5 (SI_1_5.17)
    bde_path = PROCESSED_DIR / "bde_housing_synthesis.parquet"
    if bde_path.exists():
        bde = pd.read_parquet(bde_path)
        bde_st = (
            bde[(bde["series_alias"] == "SI_1_5.17") & (bde["year"].between(2020, 2025))]
            .groupby("year", as_index=False)
            .agg(bde_starts=("value", "sum"), n_mo=("value", "count"))
        )
        bde_st = bde_st[bde_st["n_mo"] == 12]
        ist_st = df[
            (df["freq"] == "A")
            & (df["geo_code"] == "ES")
            & (df["metric_code"] == "STARTS_TOTAL")
            & (df["year"].between(2020, 2025))
        ][["year", "value", "flag"]].rename(columns={"value": "istac_starts"})
        rec = bde_st.merge(ist_st, on="year", how="inner")
        rec["abs_diff"] = (rec["istac_starts"] - rec["bde_starts"]).abs()
        max_diff = float(rec["abs_diff"].max()) if not rec.empty else float("nan")
        print(
            f"[ISTAC vs BdE audit] ES STARTS_TOTAL 2020-2025 max |diff| vs SI_1_5.17 = {max_diff:.1f} dwellings "
            f"(years={rec['year'].tolist()})"
        )

    print_validation_summary(
        df,
        dataset_name="istac_regional_housing_completions (ISTAC/MIVAU E25004A_000001)",
        input_row_count=input_rows,
        primary_keys=["freq", "geo_code", "metric_code", "time_period"],
        row_delta_reason="Filtered provincial rows (ESxxx) to retain ES + 19 NUTS-2 regions only; separated A/M frequencies",
    )
    out = PROCESSED_DIR / "istac_regional_housing_completions.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ingest_regional_ipva_rents()
    ingest_regional_cpi_and_ipv()
    ingest_housing_supply_tourism_tenure()
    ingest_census2021_vacancies_and_era()
    ingest_bde_housing_synthesis()
    ingest_istac_housing_completions()


if __name__ == "__main__":
    main()
