"""Integrity, link, strict-JSON, and CSV-reconciliation tests for the Phase 4 static site."""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import PROCESSED_DIR, REPORT_EN_DIR, REPORT_ES_DIR
from src.viz.build_web_site import build_site


def _reject_nan(val: str) -> None:
    raise ValueError(f"Non-RFC-8259 JSON constant found: {val}")


def test_phase4_site_builds_all_pages_assets_and_links(tmp_path: Path) -> None:
    out = build_site(tmp_path / "site")

    expected_pages = [
        "index.html",
        "en/index.html",
        "en/explorers.html",
        "en/phase1.html",
        "en/phase2.html",
        "en/phase3.html",
        "en/references.html",
        "es/index.html",
        "es/explorers.html",
        "es/phase1.html",
        "es/phase2.html",
        "es/phase3.html",
        "es/references.html",
    ]
    for rel in expected_pages:
        p = out / rel
        assert p.exists() and p.stat().st_size > 1_000, f"Missing or tiny page: {rel}"

    for rel in ("assets/style.css", "assets/app.js", "data/web_bundle.json", "data/manifest.json"):
        p = out / rel
        assert p.exists() and p.stat().st_size > 100, f"Missing asset/data file: {rel}"

    # Verify all 18 bilingual SVG figures copied into EN & ES
    for lang in ("en", "es"):
        svgs = list((out / lang / "figures").glob("*.svg"))
        assert len(svgs) == 18, f"Expected 18 SVGs in {lang}/figures, found {len(svgs)}"

    # Verify every local href/src resolves cleanly inside `site/` & no unrendered math placeholders
    attr_re = re.compile(r'(?:href|src)="([^"]+)"')
    for rel in expected_pages:
        page_path = out / rel
        html = page_path.read_text(encoding="utf-8")
        assert "@@MATHBLOCK" not in html and "@@MATHINLINE" not in html, f"Unrestored math placeholder in {rel}"
        for target in attr_re.findall(html):
            if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            clean = target.split("#", 1)[0].split("?", 1)[0]
            if not clean:
                continue
            resolved = (page_path.parent / clean).resolve()
            assert resolved.exists(), f"Broken local link '{target}' in {rel} -> {resolved}"


def test_web_bundle_strict_json_and_csv_reconciliation(tmp_path: Path) -> None:
    out = build_site(tmp_path / "site")
    raw_json = (out / "data" / "web_bundle.json").read_text(encoding="utf-8")
    bundle = json.loads(raw_json, parse_constant=_reject_nan)

    # 1. Explorer 1: Macro series 7 geos x 31 years (1995-2025)
    assert set(bundle["macro_series"].keys()) == {"ES", "EA20", "EU27_2020", "IT", "DE", "FR", "PT"}
    assert len(bundle["macro_series"]["ES"]) == 31
    es19 = next(r for r in bundle["macro_series"]["ES"] if r["year"] == 2019)
    es25 = next(r for r in bundle["macro_series"]["ES"] if r["year"] == 2025)
    d_gdp = (np.log(es25["gdp_real"] / es19["gdp_real"]) / 6.0) * 100.0
    d_pop = (np.log(es25["pop"] / es19["pop"]) / 6.0) * 100.0
    md = pd.read_csv(PROCESSED_DIR / "summary_macro_decomposition.csv")
    row_md = md[(md["geo_code"] == "ES") & (md["start_year"] == 2019) & (md["end_year"] == 2025)].iloc[0]
    assert np.isclose((d_pop / d_gdp) * 100.0, row_md["pop_accounting_share_of_gdp_pct"], atol=0.05)

    # 2. Explorer 2: Catch-up 69.4% EA20 deceleration
    cu = next(c for c in bundle["catchup"] if c["compare_window"] == "2019-2025 (Wave 2 Clean Base)")
    assert np.isclose(cu["ea20_decel_share_pct"], 69.36, atol=0.1)

    # 3. Explorer 3: Live rent-slider formula reproduces summary_h10_matched_2021_2024_scenarios.csv exactly!
    es_p50 = next(r for r in bundle["lease_factors"] if r["geo_code"] == "ES" and r["measure"] == "P50")
    m10 = pd.read_csv(PROCESSED_DIR / "summary_h10_matched_2021_2024_scenarios.csv")
    ref = m10[(m10["geo_code"] == "ES") & (m10["measure_code"] == "P50")].iloc[0]
    for w, col in [(0.30, "new_minus_existing_30_pp"), (0.40, "new_minus_existing_40_pp")]:
        g_ex = (es_p50["nom_f"] / ((1.0 - w) * es_p50["non_rent_f"] + w * es_p50["rent_ex_f"]) - 1.0) * 100.0
        g_new = (es_p50["nom_f"] / ((1.0 - w) * es_p50["non_rent_f"] + w * es_p50["rent_new_f"]) - 1.0) * 100.0
        assert np.isclose(g_new - g_ex, float(ref[col]), atol=1e-4)

    # Verify new Explorer 1 preset buttons and Explorer 3 benchmark/EFF controls exist
    for lang in ("en", "es"):
        exp_html = (out / f"{lang}/explorers.html").read_text(encoding="utf-8")
        for token in (
            'id="e1-presets"',
            'data-e1-start="2021"',
            'data-e1-end="2024"',
            'id="e3-sup-window"',
            'id="e3-sup-bench"',
            'id="e3-eff-note"',
        ):
            assert token in exp_html, f"Missing '{token}' in {lang}/explorers.html"

    # 3b. Explorer 3: Housing 4-yr & 5-yr ES benchmarks and top-9 5-yr fields match CSV
    sup = pd.read_csv(PROCESSED_DIR / "summary_housing_supply_vs_demographics.csv")
    es_sup = sup[sup["geo_code"] == "ES"].iloc[0]
    b4 = bundle["supply_es_benchmark"]["w4"]
    b5 = bundle["supply_es_benchmark"]["w5"]
    assert np.isclose(b4["gap_comp"], float(es_sup["delta_hh_2021_2025"] - es_sup["cum_comp_total_2021_2024"]), atol=1e-4)
    assert np.isclose(b5["gap_comp"], float(es_sup["delta_hh_2021_2026"] - es_sup["cum_comp_total_2021_2025"]), atol=1e-4)
    assert np.isclose(b4["gap_comp"], 606_955.0, atol=1e-2)
    assert np.isclose(b5["gap_comp"], 754_237.0, atol=1e-2)
    assert np.isclose(b4["ratio_comp"], float(es_sup["comp_to_delta_hh_21_25"]), atol=1e-6)
    assert np.isclose(b5["ratio_comp"], float(es_sup["comp_to_delta_hh_21_26"]), atol=1e-6)
    avg_hh_w5 = (float(es_sup["households_2021_jan1"]) + float(es_sup["households_2026_jan1"])) / 2.0
    assert np.isclose(b5["gap_pct_avg_hh"], (754_237.0 / avg_hh_w5) * 100.0, atol=1e-4)
    assert len(bundle["supply_top9"]) == 9
    for item in bundle["supply_top9"]:
        for key in ("delta_hh_2021_2026", "cum_comp_total_2021_2025", "cum_tx_new_2021_2025"):
            assert key in item and item[key] is not None, f"Missing {key} in supply_top9 item {item.get('geo_code')}"

    # 4. Explorer 4: IV weights sum to 100% & Wave 1 = 78.04%
    pfe_w = [r for r in bundle["iv_weights"] if r["fe_spec"] == "PERIOD_FE_IV"]
    assert np.isclose(sum(r["omega_weight_pct"] for r in pfe_w), 100.0, atol=1e-4)
    w1 = next(r["omega_weight_pct"] for r in pfe_w if r["regime_subset"] == "2002-2007")
    assert np.isclose(w1, 78.04, atol=0.1)


def test_synthesis_and_rendered_html_free_of_retracted_claims(tmp_path: Path) -> None:
    out = build_site(tmp_path / "site")
    en_syn = (REPORT_EN_DIR / "00_executive_synthesis.md").read_text(encoding="utf-8")
    es_syn = (REPORT_ES_DIR / "00_sintesis_ejecutiva.md").read_text(encoding="utf-8")
    assert len(en_syn) > 2_000 and len(es_syn) > 2_000
    for code in ("H0", "H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8", "H9", "H10", "H11"):
        assert code in en_syn and code in es_syn

    forbidden = [
        "+0.223",
        "+0,223",
        "partially identified",
        "parcialmente identificada",
        "electricity-verified",
        "verificadas por consumo",
        "rent-cap inertia",
        "inercia de rentas",
        "p > 0.15",
        "97% of the foreign-born",
        "no negative cross-sector wage-supply slope",
    ]
    for rel in (
        "en/index.html",
        "es/index.html",
        "en/phase1.html",
        "es/phase1.html",
        "en/phase2.html",
        "es/phase2.html",
        "en/phase3.html",
        "es/phase3.html",
        "en/references.html",
        "es/references.html",
    ):
        txt = (out / rel).read_text(encoding="utf-8").lower()
        for bad in forbidden:
            assert bad not in txt, f"Found retracted phrase '{bad}' in {rel}"
