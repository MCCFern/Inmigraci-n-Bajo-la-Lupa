"""Smoke tests for repository configuration, validation gate, and bilingual plotting theme."""

import pandas as pd

from src.config import INE_CCAA_TO_NUTS2, SPAIN_NUTS2_NAMES, STRUCTURAL_BREAKS
from src.ingest.validation import print_validation_summary
from src.viz.theme import PALETTE, apply_editorial_theme


def test_nuts2_mappings_are_consistent() -> None:
    for raw_label, code in INE_CCAA_TO_NUTS2.items():
        assert code in SPAIN_NUTS2_NAMES, f"{raw_label} mapped to unknown NUTS-2 code {code}"
    assert "ine_emcr_break" in STRUCTURAL_BREAKS


def test_validation_gate_passes_on_clean_frame() -> None:
    df = pd.DataFrame(
        {
            "geo_code": ["ES", "ES"],
            "time_period": ["2023", "2024"],
            "value": [100.0, 105.0],
            "flag": ["", "p"],
        }
    )
    print_validation_summary(
        df,
        dataset_name="smoke_test",
        input_row_count=2,
        primary_keys=["geo_code", "time_period"],
    )


def test_editorial_theme_applies() -> None:
    apply_editorial_theme()
    assert "spain" in PALETTE
