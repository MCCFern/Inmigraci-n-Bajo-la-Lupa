"""Ingest INE EPA occupational/sectoral/educational employment by nationality (incl. dual) & wages by birthplace.

Official INE Tables:
- `65137` (EPA, 2011-Q1..present): Employed persons by CNO-11 occupation, sex, and citizenship (Sole ES, Dual, Foreign regions).
- `65127` (EPA, 2008-Q1..present): Employed persons by economic sector, sex, and citizenship (Sole ES, Dual, Foreign regions).
- `65114` (EPA, 2014-Q1..present): Employed persons by educational attainment, sex, and citizenship (Sole ES, Dual, Foreign regions).
- `82369` (EPA Wage Decile Subsample, 2006-2025): Mean gross monthly wage by working time, sex, and Place of Birth (Spain/Abroad).
- `82366` (EPA Wage Decile Subsample, 2006-2025): Mean gross monthly wage by working time, sex, and Citizenship (Sole ES, Dual, Foreign).
- `82335` (EPA Wage Decile Subsample, 2006-2025): Salaried employees by Place of Birth (Spain/Abroad) and Wage Decile (D1-D10).
- `28191` (Encuesta Anual de Estructura Salarial, 2008-2024): Annual gross earnings mean and percentiles (P10, P25, P50, P75, P90).
"""

from __future__ import annotations

import io
import re

import pandas as pd

from src.config import INE_CCAA_TO_NUTS2, PROCESSED_DIR
from src.ingest.ine_migration_flows import (
    fetch_ine_csv,
    fetch_ine_provisional_periods,
    parse_spanish_numeric,
)
from src.ingest.validation import print_validation_summary

_QUARTER_RE = re.compile(r"^(\d{4})T([1-4])$")

NATIONALITY_8_MAP: dict[str, str] = {
    "Total": "TOTAL",
    "Española": "ES_SOLE",
    "Doble nacionalidad": "DUAL_CITIZEN",
    "Extranjera: Total": "FOREIGN_TOTAL",
    "Extranjera: Unión Europea": "FOREIGN_EU",
    "Extranjera: Resto de Europa": "FOREIGN_REST_EUROPE",
    "Extranjera: América Latina": "FOREIGN_LATAM",
    "Extranjera: Resto del mundo y apátrida": "FOREIGN_REST_WORLD",
}


def _normalize_quarter(series: pd.Series, *, context: str) -> tuple[pd.Series, pd.Series, pd.Series]:
    extracted = series.astype(str).str.strip().str.extract(_QUARTER_RE)
    if extracted[0].isna().any():
        bad = series[extracted[0].isna()].unique().tolist()
        raise ValueError(f"[{context}] Unexpected quarterly Periodo strings: {bad}")
    yr = extracted[0].astype(int)
    q = extracted[1].astype(int)
    iso_q = extracted[0] + "-Q" + extracted[1]
    return iso_q, yr, q


def ingest_epa_quarterly_breakdowns() -> pd.DataFrame:
    """Ingest INE EPA quarterly employment by CNO-11 (`65137`), macro-sector (`65127`), and education (`65114`)."""
    specs = [
        (65137, "Ocupación CNO-11", "OCCUPATION_CNO11"),
        (65127, "Sector económico", "MACRO_SECTOR"),
        (65114, "Nivel de formación alcanzado", "EDUCATION_LEVEL"),
    ]
    frames: list[pd.DataFrame] = []
    total_input = 0

    for tid, dim_col_es, dim_type in specs:
        raw_path = fetch_ine_csv(
            tid,
            notes=f"INE EPA quarterly employed persons (thousands) by {dim_type}, sex, and 8-category citizenship (incl. dual).",
        )
        raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
        total_input += len(raw_df)

        expected = ["Sexo", dim_col_es, "Nacionalidad", "Periodo", "Total"]
        if list(raw_df.columns) != expected:
            raise ValueError(f"[INE {tid}] Unexpected columns {list(raw_df.columns)}, expected {expected}")

        iso_q, yr, qtr = _normalize_quarter(raw_df["Periodo"], context=f"INE_{tid}")
        sex_map = {"Ambos sexos": "T", "Hombres": "M", "Mujeres": "F"}
        nat_mapped = raw_df["Nacionalidad"].str.strip().map(NATIONALITY_8_MAP)
        if nat_mapped.isna().any():
            bad_nat = raw_df.loc[nat_mapped.isna(), "Nacionalidad"].unique().tolist()
            raise ValueError(f"[INE {tid}] Unmapped Nacionalidad values: {bad_nat}")

        df = pd.DataFrame(
            {
                "freq": "Q",
                "geo_code": "ES",
                "table_id": str(tid),
                "dimension_type": dim_type,
                "category_raw": raw_df[dim_col_es].str.strip(),
                "origin_basis": "citizenship_with_dual",
                "citizenship_detail": nat_mapped,
                "sex": raw_df["Sexo"].str.strip().map(sex_map),
                "time_period": iso_q,
                "year": yr,
                "quarter": qtr,
                "unit": "THS_PER",
                "value": parse_spanish_numeric(raw_df["Total"], context=f"INE_{tid}"),
                "flag": raw_df["Total"].str.strip().map(lambda v: "u" if v == ".." else ""),
            }
        )
        frames.append(df)

    out = pd.concat(frames, ignore_index=True)
    out = out.sort_values(["dimension_type", "time_period", "sex", "citizenship_detail", "category_raw"]).reset_index(drop=True)

    print_validation_summary(
        out,
        dataset_name="ine_epa_employed_by_citizenship_detail (65137 + 65127 + 65114)",
        input_row_count=total_input,
        primary_keys=["geo_code", "dimension_type", "category_raw", "citizenship_detail", "sex", "time_period"],
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "ine_epa_employed_ breakdowns.parquet".replace(" ", "")
    out.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(out):,} rows)")
    return out


def ingest_epa_wages_and_deciles() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ingest EPA annual mean monthly wages (`82369` by birthplace, `82366` by citizenship) and deciles (`82335`)."""
    # 1. Mean monthly gross wages (EUR/month) by birthplace (82369) and citizenship incl. dual (82366)
    raw_82369 = fetch_ine_csv(
        82369,
        notes="INE EPA mean monthly gross wage (EUR) by working-time regime, sex, and Place of Birth (2006-2025).",
    )
    df_69 = pd.read_csv(io.StringIO(raw_82369.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    prov_69 = fetch_ine_provisional_periods(82369, quarterly=False)

    raw_82366 = fetch_ine_csv(
        82366,
        notes="INE EPA mean monthly gross wage (EUR) by working-time regime, sex, and Citizenship incl. Dual (2006-2025).",
    )
    df_66 = pd.read_csv(io.StringIO(raw_82366.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    prov_66 = fetch_ine_provisional_periods(82366, quarterly=False)

    wt_map = {
        "Total": "TOTAL",
        "Jornada a tiempo completo": "FULL_TIME",
        "Jornada a tiempo parcial": "PART_TIME",
    }
    sex_map = {"Ambos sexos": "T", "Hombres": "M", "Mujeres": "F"}
    cob_map = {"Total": "TOTAL", "España": "NATIVE_BORN", "Extranjero": "FOREIGN_BORN"}
    cit_map = {
        "Total": "TOTAL",
        "Española": "ES_SOLE",
        "Doble nacionalidad": "DUAL_CITIZEN",
        "Extranjera": "FOREIGN_CITIZEN",
    }

    w_cob = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": "ES",
            "table_id": "82369",
            "origin_basis": "country_of_birth",
            "origin_group": df_69["Lugar de nacimiento"].str.strip().map(cob_map),
            "worktime": df_69["Tipo de jornada"].str.strip().map(wt_map),
            "sex": df_69["Sexo"].str.strip().map(sex_map),
            "time_period": df_69["Periodo"].str.strip(),
            "year": df_69["Periodo"].str.strip().astype(int),
            "unit": "EUR_MONTH_GROSS",
            "value": parse_spanish_numeric(df_69["Total"], context="INE_82369"),
            "flag": df_69["Periodo"].str.strip().map(lambda p: "p" if p in prov_69 else ""),
        }
    )
    w_cit = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": "ES",
            "table_id": "82366",
            "origin_basis": "citizenship_with_dual",
            "origin_group": df_66["Nacionalidad"].str.strip().map(cit_map),
            "worktime": df_66["Tipo de jornada"].str.strip().map(wt_map),
            "sex": df_66["Sexo"].str.strip().map(sex_map),
            "time_period": df_66["Periodo"].str.strip(),
            "year": df_66["Periodo"].str.strip().astype(int),
            "unit": "EUR_MONTH_GROSS",
            "value": parse_spanish_numeric(df_66["Total"], context="INE_82366"),
            "flag": df_66["Periodo"].str.strip().map(lambda p: "p" if p in prov_66 else ""),
        }
    )
    wages_df = pd.concat([w_cob, w_cit], ignore_index=True).sort_values(
        ["origin_basis", "origin_group", "worktime", "sex", "year"]
    ).reset_index(drop=True)

    print_validation_summary(
        wages_df,
        dataset_name="ine_epa_mean_wages_by_origin (82369 + 82366)",
        input_row_count=len(df_69) + len(df_66),
        primary_keys=["geo_code", "origin_basis", "origin_group", "worktime", "sex", "time_period"],
    )
    out_wages = PROCESSED_DIR / "ine_epa_mean_wages_by_origin.parquet"
    wages_df.to_parquet(out_wages, index=False)
    print(f"[Export] Wrote {out_wages} ({len(wages_df):,} rows)")

    # 2. Wage decile distribution by place of birth (82335)
    raw_82335 = fetch_ine_csv(
        82335,
        notes="INE EPA salaried employees by Place of Birth (Spain/Abroad) and Wage Decile D1-D10 (2006-2025).",
    )
    df_35 = pd.read_csv(io.StringIO(raw_82335.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    prov_35 = fetch_ine_provisional_periods(82335, quarterly=False)
    dtype_map = {
        "Valor absoluto": "THS_PER",
        "Porcentaje variable": "PCT_WITHIN_ORIGIN",
        "Porcentaje decil": "PCT_WITHIN_DECILE",
    }
    deciles_df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": "ES",
            "table_id": "82335",
            "origin_basis": "country_of_birth",
            "origin_group": df_35["Lugar de nacimiento"].str.strip().map(cob_map),
            "decile": df_35["Decil"].str.strip().replace({"Total": "TOTAL"}),
            "metric_type": df_35["Tipo de dato"].str.strip().map(dtype_map),
            "time_period": df_35["Periodo"].str.strip(),
            "year": df_35["Periodo"].str.strip().astype(int),
            "value": parse_spanish_numeric(df_35["Total"], context="INE_82335"),
            "flag": df_35["Periodo"].str.strip().map(lambda p: "p" if p in prov_35 else ""),
        }
    ).sort_values(["metric_type", "origin_group", "year", "decile"]).reset_index(drop=True)

    print_validation_summary(
        deciles_df,
        dataset_name="ine_epa_wage_deciles_by_cob (82335)",
        input_row_count=len(df_35),
        primary_keys=["geo_code", "origin_group", "decile", "metric_type", "time_period"],
    )
    out_deciles = PROCESSED_DIR / "ine_epa_wage_deciles_by_cob.parquet"
    deciles_df.to_parquet(out_deciles, index=False)
    print(f"[Export] Wrote {out_deciles} ({len(deciles_df):,} rows)")
    return wages_df, deciles_df


def ingest_eaes_wage_percentiles() -> pd.DataFrame:
    """Ingest INE `28191` (Encuesta Anual de Estructura Salarial, 2008-2024) annual earnings percentiles."""
    raw_28191 = fetch_ine_csv(
        28191,
        notes="INE Encuesta Anual de Estructura Salarial (2008-2024) — Mean and P10/P25/P50/P75/P90 annual gross wages by CCAA and sex.",
    )
    raw_df = pd.read_csv(io.StringIO(raw_28191.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    prov_28191 = fetch_ine_provisional_periods(28191, quarterly=False)

    stat_map = {
        "Media": "MEAN",
        "Percentil 10": "P10",
        "Cuartil inferior": "P25",
        "Mediana": "P50",
        "Cuartil superior": "P75",
        "Percentil 90": "P90",
    }
    sex_map = {"Ambos sexos": "T", "Hombres": "M", "Mujeres": "F"}
    geo_mapped = raw_df["Comunidades autónomas"].str.strip().map(INE_CCAA_TO_NUTS2)
    if geo_mapped.isna().any():
        bad_geo = raw_df.loc[geo_mapped.isna(), "Comunidades autónomas"].unique().tolist()
        raise ValueError(f"[INE 28191] Unmapped CCAA labels: {bad_geo}")

    df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": geo_mapped,
            "table_id": "28191",
            "sex": raw_df["Sexo"].str.strip().map(sex_map),
            "stat_metric": raw_df["Medidas y percentiles"].str.strip().map(stat_map),
            "time_period": raw_df["Periodo"].str.strip(),
            "year": raw_df["Periodo"].str.strip().astype(int),
            "unit": "EUR_YEAR_GROSS",
            "value": parse_spanish_numeric(raw_df["Total"], context="INE_28191"),
            "flag": raw_df["Periodo"].str.strip().map(lambda p: "p" if p in prov_28191 else ""),
        }
    ).sort_values(["geo_code", "sex", "stat_metric", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_eaes_28191_wage_percentiles",
        input_row_count=len(raw_df),
        primary_keys=["geo_code", "sex", "stat_metric", "time_period"],
    )
    out_path = PROCESSED_DIR / "ine_eaes_wage_percentiles.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def _slugify_contract_subtype(raw_label: str) -> str:
    """Create a deterministic ASCII uppercase slug for temporary contract subtype rows."""
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", raw_label.upper()).strip("_")
    return f"TEMPORARY_SUBTYPE_{cleaned[:48]}"


def ingest_epa_contract_subtypes() -> pd.DataFrame:
    """Ingest INE EPA Table `65194` (salaried employees by detailed contract subtype, incl. fijo discontinuo)."""
    raw_path = fetch_ine_csv(
        65194,
        notes=(
            "INE EPA quarterly salaried employees (thousands and %) by detailed contract subtype "
            "(indefinite permanent vs. indefinite discontinuous / fijo discontinuo vs. temporary subtypes) and sex."
        ),
    )
    raw_df = pd.read_csv(
        io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False
    )
    prov_periods = fetch_ine_provisional_periods(65194, quarterly=True)

    expected = ["Tipo de contrato o relación laboral", "Sexo", "Unidad", "Periodo", "Total"]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 65194] Unexpected columns {list(raw_df.columns)}, expected {expected}")

    iso_q, yr, qtr = _normalize_quarter(raw_df["Periodo"], context="INE_65194")
    sex_map = {"Ambos sexos": "T", "Hombres": "M", "Mujeres": "F"}
    unit_map = {"Valor absoluto": "THS_PER", "Porcentaje": "PCT"}
    contract_core_map = {
        "Total": "TOTAL",
        "De duración indefinida: Total": "INDEFINITE_TOTAL",
        "De duración indefinida: Permanente a lo largo del tiempo": "INDEFINITE_PERMANENT",
        "De duración indefinida: Discontinuo": "INDEFINITE_DISCONTINUOUS",
        "Temporal: Total": "TEMPORARY_TOTAL",
    }

    raw_contract = raw_df["Tipo de contrato o relación laboral"].str.strip()
    mapped_code = raw_contract.map(lambda s: contract_core_map.get(s, _slugify_contract_subtype(s)))

    raw_total = raw_df["Total"].str.strip()
    flags = [
        ("u" if val == ".." else ("p" if per in prov_periods else ""))
        for val, per in zip(raw_total, raw_df["Periodo"].str.strip(), strict=False)
    ]

    df = pd.DataFrame(
        {
            "freq": "Q",
            "geo_code": "ES",
            "table_id": "65194",
            "contract_type_code": mapped_code,
            "contract_type_raw": raw_contract,
            "sex": raw_df["Sexo"].str.strip().map(sex_map),
            "unit": raw_df["Unidad"].str.strip().map(unit_map),
            "time_period": iso_q,
            "year": yr,
            "quarter": qtr,
            "value": parse_spanish_numeric(raw_total, context="INE_65194"),
            "flag": flags,
        }
    ).sort_values(["unit", "sex", "contract_type_code", "time_period"]).reset_index(drop=True)

    if df["sex"].isna().any() or df["unit"].isna().any():
        raise ValueError("[INE 65194] Unmapped sex or unit labels detected.")

    print_validation_summary(
        df,
        dataset_name="ine_epa_65194_contract_subtypes",
        input_row_count=len(raw_df),
        primary_keys=["geo_code", "contract_type_raw", "sex", "unit", "time_period"],
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "ine_epa_contract_subtypes.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def main() -> None:
    ingest_epa_quarterly_breakdowns()
    ingest_epa_wages_and_deciles()
    ingest_eaes_wage_percentiles()
    ingest_epa_contract_subtypes()


if __name__ == "__main__":
    main()
