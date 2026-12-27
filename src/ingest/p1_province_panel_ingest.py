"""Ingest 50-province (NUTS-3) H11 sensitivity panel datasets from INE & Eurostat.

Official Sources (all saved as new immutable files with SHA-256 `*_meta.json` sidecars):
- INE `56949` (ECP, 2002-2026 Jan-1): Provincial population by sex, citizenship, and macro origin region.
- INE `65349` (EPA, 2002-Q1..present): Provincial activity, unemployment, and employment rates (16+, Total).
- INE `59058` (IPVA, 2011-2024): Provincial rental price index (building type Total, common-regime 46 prov + 2 cities).
- INE `59005` (IPVA, 2021-2024): Provincial rental price index by contract tenure (Total / New / Existing).
- Eurostat `nama_10r_3gva` (2000-2024): NUTS-3 TOTAL GVA (CP_MEUR & PYP_MEUR), aggregated to 50 provinces + 2 cities.
- Eurostat `nama_10r_3empers` (2000-2024): NUTS-3 TOTAL employment (EMP, THS), aggregated to 50 provinces + 2 cities.

Run via: `uv run python -m src.ingest.p1_province_panel_ingest`
"""

from __future__ import annotations

import io
import re

import pandas as pd

from src.config import (
    EUROSTAT_NUTS3_TO_PROVINCE,
    INE_PROVINCE_TO_CODE,
    PROCESSED_DIR,
    RAW_DIR,
    SPAIN_PROVINCE_NAMES,
)
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.ine_migration_flows import (
    fetch_ine_csv,
    fetch_ine_provisional_periods,
    parse_spanish_numeric,
)
from src.ingest.regional_demography_tourism import (
    ORIGIN_MACRO_MAP,
    _fetch_ine_csv_stream,
    _parse_ecp_dates,
)
from src.ingest.validation import print_validation_summary

_PREFIX_RE = re.compile(r"^\d{2}\s+")
_QUARTER_RE = re.compile(r"^(\d{4})T([1-4])$")


def _map_province_code(series: pd.Series, *, context: str) -> pd.Series:
    cleaned = series.astype(str).str.strip().map(lambda s: _PREFIX_RE.sub("", s))
    mapped = cleaned.map(INE_PROVINCE_TO_CODE)
    if mapped.isna().any():
        bad = sorted(cleaned[mapped.isna()].unique().tolist())
        raise ValueError(f"[{context}] Unmapped province labels: {bad}")
    return mapped


def ingest_provincial_origin_enclaves() -> pd.DataFrame:
    """Ingest INE `56949` Jan-1 macro origin-region stocks by province (2002-2026)."""
    raw_path = RAW_DIR / "ine_56949.csv"
    if raw_path.exists() and raw_path.with_name("ine_56949_meta.json").exists():
        print(f"[INE reuse] Using immutable raw file {raw_path.name}")
    else:
        raw_path = _fetch_ine_csv_stream(
            56949,
            notes="ECP resident population by sex, province, citizenship and macro region of birth (Jan-1, Total sex & cit).",
            timeout=240,
        )

    kept_chunks: list[pd.DataFrame] = []
    input_rows = 0
    expected = ["Sexo", "Provincias", "Nacionalidad", "País de Nacimiento", "Periodo", "Total"]

    for chunk in pd.read_csv(
        raw_path,
        sep=";",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
        chunksize=250_000,
    ):
        if input_rows == 0 and list(chunk.columns) != expected:
            raise ValueError(f"[INE 56949] Unexpected header {list(chunk.columns)}")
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
        f"[INE filter] Table 56949: kept {len(filtered):,} Jan-1 Total-sex/Total-citizenship rows "
        f"out of {input_rows:,} raw rows"
    )

    origin_raw = filtered["País de Nacimiento"].str.strip()
    unmapped = sorted(set(origin_raw.unique()) - set(ORIGIN_MACRO_MAP.keys()))
    if unmapped:
        raise ValueError(f"[INE 56949] Unmapped origin macro-regions: {unmapped}")

    iso_dates, years, _ = _parse_ecp_dates(filtered["Periodo"], context="INE_56949")
    base_df = pd.DataFrame(
        {
            "freq": "A",
            "prov_code": _map_province_code(filtered["Provincias"], context="INE_56949"),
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
            "value": parse_spanish_numeric(filtered["Total"], context="INE_56949"),
            "flag": "",
        }
    )

    # Brexit-invariant EUROPE_EX_ES (EU28+Rest in 2002-2020; EU27+Rest in 2021-2026)
    eu_parts = base_df[
        base_df["origin_code"].isin(
            ["EU27_EX_ES", "REST_EUROPE", "EU28_EX_ES_LEGACY", "REST_EUROPE_EX_EU28_LEGACY"]
        )
    ].copy()
    eur_agg = (
        eu_parts.groupby(["freq", "prov_code", "time_period", "ref_date", "year"], as_index=False)["value"]
        .sum(min_count=1)
    )
    eur_agg["origin_raw"] = "Europa sin España (armonizado EU28/EU27)"
    eur_agg["origin_code"] = "EUROPE_EX_ES"
    eur_agg["is_enclave_partition"] = True
    eur_agg["flag"] = ""
    eur_agg = eur_agg[base_df.columns]

    df = pd.concat([base_df, eur_agg], ignore_index=True)
    prov_q = fetch_ine_provisional_periods(56949, quarterly=True)
    df.loc[df["ref_date"].isin(prov_q), "flag"] = "p"
    df = df.sort_values(["prov_code", "year", "origin_code"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_provincial_origin_groups (INE 56949)",
        input_row_count=input_rows,
        primary_keys=["prov_code", "time_period", "origin_code"],
        row_delta_reason="Filtered to Jan-1 Total-sex/Total-cit + added harmonized EUROPE_EX_ES partition rows",
    )
    out = PROCESSED_DIR / "ine_provincial_origin_groups.parquet"
    df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(df):,} rows)")
    return df


def ingest_provincial_epa_rates() -> pd.DataFrame:
    """Ingest INE EPA `65349` quarterly rates + full-4-quarter annual averages by province."""
    raw_path = RAW_DIR / "ine_65349.csv"
    if raw_path.exists() and raw_path.with_name("ine_65349_meta.json").exists():
        print(f"[INE reuse] Using immutable raw file {raw_path.name}")
    else:
        raw_path = fetch_ine_csv(
            65349,
            notes="INE EPA quarterly activity, unemployment, and employment rates (%) by province and sex.",
        )
    raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    input_rows = len(raw_df)

    expected = ["Sexo", "Provincias", "Tasas", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 65349] Unexpected header {list(raw_df.columns)}")

    sub = raw_df[raw_df["Sexo"].str.strip() == "Ambos sexos"].copy()
    print(f"[INE filter] Table 65349: kept {len(sub):,} Ambos-sexos rows out of {input_rows:,}")

    q_ext = sub["Periodo"].str.strip().str.extract(_QUARTER_RE)
    if q_ext[0].isna().any():
        bad = sub.loc[q_ext[0].isna(), "Periodo"].unique().tolist()[:10]
        raise ValueError(f"[INE 65349] Unexpected quarter format: {bad}")

    rate_map = {
        "Tasa de actividad": "EPA_ACT_RATE_PCT",
        "Tasa de paro": "EPA_UNEMP_RATE_PCT",
        "Tasa de paro de la población": "EPA_UNEMP_RATE_PCT",
        "Tasa de empleo": "EPA_EMP_RATE_PCT",
        "Tasa de empleo de la población": "EPA_EMP_RATE_PCT",
    }
    mapped_rate = sub["Tasas"].str.strip().map(rate_map)
    if mapped_rate.isna().any():
        bad = sorted(sub.loc[mapped_rate.isna(), "Tasas"].unique().tolist())
        raise ValueError(f"[INE 65349] Unmapped Tasas labels: {bad}")

    q_df = pd.DataFrame(
        {
            "freq": "Q",
            "prov_code": _map_province_code(sub["Provincias"], context="INE_65349"),
            "time_period": q_ext[0] + "-Q" + q_ext[1],
            "year": q_ext[0].astype(int),
            "quarter": q_ext[1].astype(int),
            "metric_id": mapped_rate,
            "unit": "PC",
            "value": parse_spanish_numeric(sub["Total"], context="INE_65349"),
            "flag": "",
        }
    )

    q_cnt = q_df.groupby("year")["quarter"].nunique()
    full_yrs = q_cnt[q_cnt == 4].index
    ann_df = (
        q_df[q_df["year"].isin(full_yrs)]
        .groupby(["prov_code", "year", "metric_id", "unit"], as_index=False)["value"]
        .mean()
    )
    ann_df["freq"] = "A"
    ann_df["time_period"] = ann_df["year"].astype(str)
    ann_df["quarter"] = 0
    ann_df["flag"] = ""
    ann_df = ann_df[q_df.columns]

    out_df = pd.concat([q_df, ann_df], ignore_index=True)
    out_df = out_df.sort_values(["freq", "prov_code", "metric_id", "time_period"]).reset_index(drop=True)

    print_validation_summary(
        out_df,
        dataset_name="ine_provincial_epa_rates (INE 65349)",
        input_row_count=input_rows,
        primary_keys=["freq", "prov_code", "metric_id", "time_period"],
        row_delta_reason="Filtered to Ambos sexos + appended full-4-quarter annual averages",
    )
    out = PROCESSED_DIR / "ine_provincial_epa_rates.parquet"
    out_df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(out_df):,} rows)")
    return out_df


def ingest_provincial_ipva_rents() -> pd.DataFrame:
    """Ingest INE IPVA `59058` (2011-2024 total) & `59005` (2021-2024 tenure) by province."""
    parts: list[pd.DataFrame] = []
    input_total = 0

    tenure_map = {
        "Total": "IPVA_TOTAL",
        "Nuevo contrato": "IPVA_NEW_CONTRACT",
        "Contrato existente": "IPVA_EXISTING_CONTRACT",
        "Contratos nuevos": "IPVA_NEW_CONTRACT",
        "Nuevos contratos": "IPVA_NEW_CONTRACT",
        "Contratos existentes": "IPVA_EXISTING_CONTRACT",
        "Resto de contratos": "IPVA_EXISTING_CONTRACT",
    }

    for tid, dim_col, keep_vals, src_tag, note in [
        (
            59058,
            "Tipo de edificación",
            {"Total": "IPVA_TOTAL"},
            "INE_59058",
            "INE IPVA provincial rental price index (building type Total, 2011-2024).",
        ),
        (
            59005,
            "Antigüedad del contrato de arrendamiento",
            tenure_map,
            "INE_59005",
            "INE IPVA provincial rental price index by contract tenure (new vs. existing, 2021-2024).",
        ),
    ]:
        raw_path = RAW_DIR / f"ine_{tid}.csv"
        if raw_path.exists() and raw_path.with_name(f"ine_{tid}_meta.json").exists():
            print(f"[INE reuse] Using immutable raw file {raw_path.name}")
        else:
            raw_path = fetch_ine_csv(tid, notes=note)
        raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
        input_total += len(raw_df)

        sub = raw_df[raw_df["Tipo de dato"].str.strip() == "Índice"].copy()
        dim_clean = sub[dim_col].str.strip()
        if tid == 59058:
            sub = sub[dim_clean == "Total"].copy()
            metric = pd.Series("IPVA_TOTAL", index=sub.index)
        else:
            metric = dim_clean.map(keep_vals)
            unmapped = sorted(dim_clean[metric.isna()].unique().tolist())
            if unmapped:
                raise ValueError(f"[{src_tag}] Unmapped tenure labels: {unmapped}")

        prov_raw = sub["Provincias"].str.strip()
        prov_code = pd.Series("", index=sub.index, dtype="object")
        nat_mask = prov_raw == ""
        prov_code.loc[nat_mask] = "ES"
        if (~nat_mask).any():
            prov_code.loc[~nat_mask] = _map_province_code(prov_raw.loc[~nat_mask], context=src_tag)

        d = pd.DataFrame(
            {
                "freq": "A",
                "source_table": src_tag,
                "prov_code": prov_code.astype(str),
                "time_period": sub["Periodo"].str.strip(),
                "year": sub["Periodo"].str.strip().astype(int),
                "metric_id": metric.values,
                "unit": "INDEX_2015_100",
                "value": parse_spanish_numeric(sub["Total"], context=src_tag),
                "flag": "",
            }
        )
        parts.append(d)

    out_df = pd.concat(parts, ignore_index=True)
    out_df = out_df.sort_values(["source_table", "metric_id", "prov_code", "year"]).reset_index(drop=True)

    print_validation_summary(
        out_df,
        dataset_name="ine_provincial_ipva_rents (INE 59058 + 59005)",
        input_row_count=input_total,
        primary_keys=["source_table", "prov_code", "metric_id", "time_period"],
        row_delta_reason="Filtered to Tipo de dato=='Índice' and Total building type in INE 59058",
    )
    out = PROCESSED_DIR / "ine_provincial_ipva_rents.parquet"
    out_df.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(out_df):,} rows)")
    return out_df


def _load_nuts2_gva_deflator() -> pd.DataFrame:
    """Compute parent NUTS-2 (CCAA) implicit GVA deflator (2020 = 1.0) from regional accounts."""
    acc = pd.read_parquet(PROCESSED_DIR / "eurostat_regional_accounts.parquet")
    tot = acc[acc["nace_r2"] == "TOTAL"].pivot_table(
        index=["geo_code", "year"], columns="metric_id", values="value", aggfunc="first"
    ).reset_index()
    ref20 = tot[tot["year"] == 2020][["geo_code", "B1G_CP_MEUR"]].rename(
        columns={"B1G_CP_MEUR": "b1g_2020_meur"}
    )
    tot = tot.merge(ref20, on="geo_code", how="left")
    tot["gva_real_2020_meur_nuts2"] = tot["b1g_2020_meur"] * (tot["B1G_I20"] / 100.0)
    tot["nuts2_gva_deflator_2020"] = tot["B1G_CP_MEUR"] / tot["gva_real_2020_meur_nuts2"]
    return tot[["geo_code", "year", "nuts2_gva_deflator_2020"]].rename(columns={"geo_code": "nuts2_code"})


def ingest_eurostat_nuts3_gva_and_emp() -> pd.DataFrame:
    """Ingest Eurostat `nama_10r_3gva` (CP_MEUR) & `nama_10r_3empers` for 59 ES NUTS-3 -> 52 prov/cities.

    Note: Eurostat publishes 0 PYP_MEUR cells for Spanish NUTS-3 units (CP_MEUR spans 2000-2023).
    We deflate provincial CP_MEUR by the parent NUTS-2 (CCAA) implicit GVA deflator (2020=1.0)
    and also retain nominal GVA per worker as an explicit sensitivity column.
    """
    nuts3_geos = [("geo", g) for g in sorted(EUROSTAT_NUTS3_TO_PROVINCE.keys())]

    gva_raw_path = RAW_DIR / "eurostat_nuts3_nama_10r_3gva.json"
    if gva_raw_path.exists() and gva_raw_path.with_name("eurostat_nuts3_nama_10r_3gva_meta.json").exists():
        print(f"[Eurostat reuse] Using immutable raw file {gva_raw_path.name}")
    else:
        gva_raw_path = fetch_eurostat_jsonstat(
            "nama_10r_3gva",
            [("freq", "A"), ("nace_r2", "TOTAL"), ("unit", "CP_MEUR"), ("unit", "PYP_MEUR"), *nuts3_geos],
            raw_filename="eurostat_nuts3_nama_10r_3gva.json",
            notes="NUTS-3 TOTAL GVA at current (CP_MEUR) and previous-year (PYP_MEUR) prices across 59 ES NUTS-3 units.",
        )
    df_gva_all, n_gva = parse_eurostat_jsonstat(gva_raw_path)
    pyp_pop = int(df_gva_all.loc[df_gva_all["unit"] == "PYP_MEUR", "value"].notna().sum())
    df_gva = df_gva_all[df_gva_all["unit"] == "CP_MEUR"].copy()
    print(f"[Eurostat NUTS-3 GVA] PYP_MEUR populated={pyp_pop} cells; using CP_MEUR ({int(df_gva['value'].notna().sum())} populated cells)")
    df_gva["year"] = df_gva["time_period"].astype(int)
    df_gva["prov_code"] = df_gva["geo_code"].map(EUROSTAT_NUTS3_TO_PROVINCE)

    emp_raw_path = RAW_DIR / "eurostat_nuts3_nama_10r_3empers.json"
    if emp_raw_path.exists() and emp_raw_path.with_name("eurostat_nuts3_nama_10r_3empers_meta.json").exists():
        print(f"[Eurostat reuse] Using immutable raw file {emp_raw_path.name}")
    else:
        emp_raw_path = fetch_eurostat_jsonstat(
            "nama_10r_3empers",
            [("freq", "A"), ("nace_r2", "TOTAL"), ("wstatus", "EMP"), ("unit", "THS"), *nuts3_geos],
            raw_filename="eurostat_nuts3_nama_10r_3empers.json",
            notes="NUTS-3 TOTAL employment (EMP, THS) across 59 ES NUTS-3 units.",
        )
    df_emp, n_emp = parse_eurostat_jsonstat(emp_raw_path)
    df_emp["year"] = df_emp["time_period"].astype(int)
    df_emp["prov_code"] = df_emp["geo_code"].map(EUROSTAT_NUTS3_TO_PROVINCE)

    # Aggregate constituent islands -> exact official provinces (07, 35, 38)
    gva_prov = (
        df_gva.groupby(["prov_code", "year"], as_index=False)
        .agg(
            gva_cp_meur=("value", lambda s: s.sum(min_count=1)),
            n_units=("value", lambda s: int(s.notna().sum())),
            gva_flag=("flag", lambda s: ",".join(sorted({x for x in s if x}))),
        )
    )
    emp_prov = (
        df_emp.groupby(["prov_code", "year"], as_index=False)
        .agg(
            emp_ths=("value", lambda s: s.sum(min_count=1)),
            emp_flag=("flag", lambda s: ",".join(sorted({x for x in s if x}))),
        )
    )

    merged = gva_prov.merge(emp_prov, on=["prov_code", "year"], how="outer")
    before_drop = len(merged)
    merged = merged[merged["gva_cp_meur"].notna() & merged["emp_ths"].notna()].copy()
    print(f"[Eurostat NUTS-3 filter] Kept {len(merged):,} populated province-year rows out of {before_drop:,} (dropped empty 2024 grid rows)")

    merged["nuts2_code"] = merged["prov_code"].map(lambda c: SPAIN_PROVINCE_NAMES[c]["nuts2"])
    defl = _load_nuts2_gva_deflator()
    merged = merged.merge(defl, on=["nuts2_code", "year"], how="left")
    if merged["nuts2_gva_deflator_2020"].isna().any():
        miss = merged.loc[merged["nuts2_gva_deflator_2020"].isna(), ["prov_code", "nuts2_code", "year"]].head(10).to_dict(orient="records")
        raise ValueError(f"Missing parent NUTS-2 GVA deflator for: {miss}")

    merged["gva_real_nuts2_defl_meur"] = merged["gva_cp_meur"] / merged["nuts2_gva_deflator_2020"]
    merged["nominal_gva_per_worker_eur"] = (merged["gva_cp_meur"] * 1000.0) / merged["emp_ths"]
    merged["real_gva_per_worker_nuts2_defl"] = (merged["gva_real_nuts2_defl_meur"] * 1000.0) / merged["emp_ths"]
    merged["freq"] = "A"
    merged["time_period"] = merged["year"].astype(str)
    merged["flag"] = (
        merged[["gva_flag", "emp_flag"]]
        .fillna("")
        .apply(lambda r: ",".join(sorted({tok for cell in r for tok in str(cell).split(",") if tok})), axis=1)
    )
    merged = merged.drop(columns=["gva_flag", "emp_flag"]).sort_values(["prov_code", "year"]).reset_index(drop=True)

    print_validation_summary(
        merged,
        dataset_name="eurostat_provincial_gva_emp (nama_10r_3gva CP_MEUR + NUTS-2 defl + 3empers)",
        input_row_count=n_gva + n_emp,
        primary_keys=["prov_code", "time_period"],
        row_delta_reason="Filtered to CP_MEUR (0 PYP_MEUR published), aggregated 59 NUTS-3 -> 52 prov/cities, dropped empty 2024",
    )
    out = PROCESSED_DIR / "eurostat_provincial_gva_emp.parquet"
    merged.to_parquet(out, index=False)
    print(f"[Export] Wrote {out} ({len(merged):,} rows)")
    return merged


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ingest_provincial_origin_enclaves()
    ingest_provincial_epa_rates()
    ingest_provincial_ipva_rents()
    ingest_eurostat_nuts3_gva_and_emp()


if __name__ == "__main__":
    main()
