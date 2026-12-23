"""Ingest Eurostat NACE A*10 sectoral accounts/GFCF and INE net fixed capital stocks (`69074`).

Official Datasets:
- Eurostat `nama_10_a10`: Gross value added (`B1G`), employee compensation (`D1`), and wages & salaries (`D11`) by A*10 NACE Rev. 2 industry.
- Eurostat `nama_10_a10_e`: Total employment (`EMP_DC`) and employees (`SAL_DC`) in persons (`THS_PER`) and hours (`THS_HW`) by A*10 industry.
- Eurostat `nama_10_an6`: Gross fixed capital formation by AN_F6 asset breakdown (`CLV20_MEUR` and `CP_MEUR`).
- INE `69074`: Non-financial asset balance sheets — Gross and Net Fixed Capital Stocks by asset class and CNAE industry (1995-2024),
  at current replacement cost and previous-year replacement cost (enabling exact chain-linked real capital stock series).
"""

from __future__ import annotations

import io

import pandas as pd

from src.config import EU_COUNTERFACTUAL_PEERS, PROCESSED_DIR
from src.ingest.eurostat_utils import fetch_eurostat_jsonstat, parse_eurostat_jsonstat
from src.ingest.ine_migration_flows import (
    fetch_ine_csv,
    fetch_ine_provisional_periods,
    parse_spanish_numeric,
)
from src.ingest.validation import print_validation_summary

# The 10 mutually exclusive NACE Rev. 2 A*10 branches that partition TOTAL (excluding sub-item 'C' inside 'B-E')
NACE_A10_PARTITION = ("A", "B-E", "F", "G-I", "J", "K", "L", "M_N", "O-Q", "R-U")


def _geo_params() -> list[tuple[str, str]]:
    return [("geo", g) for g in EU_COUNTERFACTUAL_PEERS]


def ingest_eurostat_nace_a10() -> pd.DataFrame:
    """Ingest and merge NACE A*10 output, compensation, headcount, and hours worked (`1995-2025`)."""
    raw_out = fetch_eurostat_jsonstat(
        "nama_10_a10",
        [
            ("freq", "A"),
            ("na_item", "B1G"),
            ("na_item", "D1"),
            ("unit", "CLV20_MEUR"),
            ("unit", "CP_MEUR"),
            *_geo_params(),
        ],
        raw_filename="eurostat_nama_10_a10_sectoral.json",
        notes="NACE A*10 sectoral Gross Value Added (B1G) and Compensation of Employees (D1) in CLV20_MEUR and CP_MEUR.",
    )
    df_out, n1 = parse_eurostat_jsonstat(raw_out)
    df_out["dataset"] = "nama_10_a10"

    raw_d11 = fetch_eurostat_jsonstat(
        "nama_10_a10",
        [
            ("freq", "A"),
            ("na_item", "D11"),
            ("unit", "CP_MEUR"),
            *_geo_params(),
        ],
        raw_filename="eurostat_nama_10_a10_d11.json",
        notes="NACE A*10 sectoral Wages and Salaries (D11, excluding employer social contributions D12) in CP_MEUR.",
    )
    df_d11, n_d11 = parse_eurostat_jsonstat(raw_d11)
    df_d11["dataset"] = "nama_10_a10"

    raw_emp = fetch_eurostat_jsonstat(
        "nama_10_a10_e",
        [
            ("freq", "A"),
            ("na_item", "EMP_DC"),
            ("na_item", "SAL_DC"),
            ("unit", "THS_PER"),
            ("unit", "THS_HW"),
            *_geo_params(),
        ],
        raw_filename="eurostat_nama_10_a10_e_sectoral.json",
        notes="NACE A*10 sectoral total employment (EMP_DC) and employees (SAL_DC) in THS_PER and THS_HW.",
    )
    df_emp, n2 = parse_eurostat_jsonstat(raw_emp)
    df_emp["dataset"] = "nama_10_a10_e"

    combined = pd.concat([df_out, df_d11, df_emp], ignore_index=True)
    combined["year"] = combined["time_period"].astype(int)
    combined["metric_id"] = combined["na_item"] + "_" + combined["unit"]
    combined["is_a10_partition"] = combined["nace_r2"].isin(NACE_A10_PARTITION)

    cols = [
        "freq",
        "dataset",
        "geo_code",
        "time_period",
        "year",
        "nace_r2",
        "is_a10_partition",
        "na_item",
        "unit",
        "metric_id",
        "value",
        "flag",
    ]
    combined = combined[cols].sort_values(["geo_code", "nace_r2", "metric_id", "year"]).reset_index(drop=True)

    print_validation_summary(
        combined,
        dataset_name="eurostat_nace_a10_sectoral",
        input_row_count=n1 + n_d11 + n2,
        primary_keys=["geo_code", "nace_r2", "metric_id", "time_period"],
        row_delta_reason="JSON-stat grid expansion across NACE A*10 value added, compensation, employment, and hours",
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "eurostat_nace_a10_sectoral.parquet"
    combined.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(combined):,} rows)")
    return combined


def ingest_eurostat_gfcf_assets() -> pd.DataFrame:
    """Ingest Eurostat `nama_10_an6` Gross Fixed Capital Formation by asset type (`CLV20_MEUR` & `CP_MEUR`)."""
    raw_gfcf = fetch_eurostat_jsonstat(
        "nama_10_an6",
        [
            ("freq", "A"),
            ("unit", "CLV20_MEUR"),
            ("unit", "CP_MEUR"),
            *_geo_params(),
        ],
        notes="Gross Fixed Capital Formation by AN_F6 asset class (dwellings vs machinery, ICT, IP) in CLV20_MEUR & CP_MEUR.",
    )
    df, n_pop = parse_eurostat_jsonstat(raw_gfcf)
    df["year"] = df["time_period"].astype(int)
    df = df.sort_values(["geo_code", "asset10", "unit", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_nama_10_an6_gfcf",
        input_row_count=n_pop,
        primary_keys=["geo_code", "asset10", "unit", "time_period"],
        row_delta_reason="JSON-stat grid expansion across AN_F6 fixed asset classes and years",
    )

    out_path = PROCESSED_DIR / "eurostat_gfcf_by_asset.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def ingest_ine_capital_stocks() -> pd.DataFrame:
    """Ingest INE Table `69074` (Gross & Net Fixed Capital Stock by asset class and CNAE industry, 1995-2024)."""
    raw_path = fetch_ine_csv(
        69074,
        notes="INE National Accounts Table 69074 — Gross & Net Fixed Capital Stocks by asset & CNAE (current & prev-year replacement cost).",
    )
    raw_df = pd.read_csv(io.StringIO(raw_path.read_text(encoding="utf-8-sig")), sep=";", dtype=str, keep_default_na=False)
    prov_periods = fetch_ine_provisional_periods(69074, quarterly=False)

    expected = [
        "Tipo de stock",
        "Activos: Nivel 1",
        "Activos: Nivel 2",
        "Activos: Nivel 3",
        "Total CNAE",
        "CNAE Agrupación A10",
        "CNAE Agrupación A21",
        "Tipo de valor",
        "Periodo",
        "Total",
    ]
    if list(raw_df.columns) != expected:
        raise ValueError(f"[INE 69074] Unexpected columns {list(raw_df.columns)}")

    stock_map = {
        "Stock bruto de capital fijo": "GROSS_STOCK",
        "Stock neto de capital fijo": "NET_STOCK",
    }
    val_map = {
        "Costes corrientes de reposición": "CURRENT_REPLACEMENT_MEUR",
        "Costes de reposición del año anterior": "PREV_YEAR_REPLACEMENT_MEUR",
    }

    period_str = raw_df["Periodo"].str.strip()
    df = pd.DataFrame(
        {
            "freq": "A",
            "geo_code": "ES",
            "table_id": "69074",
            "stock_type": raw_df["Tipo de stock"].str.strip().map(stock_map),
            "asset_l1": raw_df["Activos: Nivel 1"].str.strip(),
            "asset_l2": raw_df["Activos: Nivel 2"].str.strip(),
            "asset_l3": raw_df["Activos: Nivel 3"].str.strip(),
            "cnae_total": raw_df["Total CNAE"].str.strip(),
            "cnae_a10": raw_df["CNAE Agrupación A10"].str.strip(),
            "cnae_a21": raw_df["CNAE Agrupación A21"].str.strip(),
            "valuation_basis": raw_df["Tipo de valor"].str.strip().map(val_map),
            "time_period": period_str,
            "year": period_str.astype(int),
            "value": parse_spanish_numeric(raw_df["Total"], context="INE_69074"),
            "flag": period_str.map(lambda p: "p" if p in prov_periods else ""),
        }
    ).sort_values(["stock_type", "valuation_basis", "asset_l2", "asset_l3", "cnae_a10", "cnae_a21", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="ine_69074_capital_stocks",
        input_row_count=len(raw_df),
        primary_keys=[
            "geo_code",
            "stock_type",
            "asset_l1",
            "asset_l2",
            "asset_l3",
            "cnae_total",
            "cnae_a10",
            "cnae_a21",
            "valuation_basis",
            "time_period",
        ],
    )

    out_path = PROCESSED_DIR / "ine_capital_stocks_69074.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def ingest_eurostat_nfa_stocks() -> pd.DataFrame:
    """Ingest Eurostat `nama_10_nfa_st` official chain-linked (`CLV20_MEUR`) & current (`CRC_MEUR`) Net Fixed Capital Stocks."""
    assets = ("N11N", "N111N", "N112N", "N11MN", "N1132N", "N115N", "N117N")
    raw_nfa = fetch_eurostat_jsonstat(
        "nama_10_nfa_st",
        [
            ("freq", "A"),
            ("nace_r2", "TOTAL"),
            ("unit", "CLV20_MEUR"),
            ("unit", "CRC_MEUR"),
            *[("asset10", a) for a in assets],
            *_geo_params(),
        ],
        notes="Official ESA 2010 Net Fixed Capital Stocks (CLV20_MEUR & CRC_MEUR) across total economy by asset class.",
    )
    df, n_pop = parse_eurostat_jsonstat(raw_nfa)
    df["year"] = df["time_period"].astype(int)
    df = df.sort_values(["geo_code", "asset10", "unit", "year"]).reset_index(drop=True)

    print_validation_summary(
        df,
        dataset_name="eurostat_nama_10_nfa_st_net_stocks",
        input_row_count=n_pop,
        primary_keys=["geo_code", "nace_r2", "asset10", "unit", "time_period"],
        row_delta_reason="JSON-stat grid expansion across net fixed capital stock assets and EU peers",
    )

    out_path = PROCESSED_DIR / "eurostat_net_capital_stocks.parquet"
    df.to_parquet(out_path, index=False)
    print(f"[Export] Wrote {out_path} ({len(df):,} rows)")
    return df


def main() -> None:
    ingest_eurostat_nace_a10()
    ingest_eurostat_gfcf_assets()
    ingest_eurostat_nfa_stocks()
    ingest_ine_capital_stocks()


if __name__ == "__main__":
    main()
