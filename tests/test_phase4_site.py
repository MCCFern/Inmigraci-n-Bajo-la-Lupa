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
        "es/index.html",
        "es/explorers.html",
        "es/phase1.html",
        "es/phase2.html",
        "es/phase3.html",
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
    for rel in ("en/index.html", "es/index.html", "en/phase1.html", "es/phase1.html", "en/phase2.html", "es/phase2.html", "en/phase3.html", "es/phase3.html"):
        txt = (out / rel).read_text(encoding="utf-8").lower()
        for bad in forbidden:
            assert bad not in txt, f"Found retracted phrase '{bad}' in {rel}"
