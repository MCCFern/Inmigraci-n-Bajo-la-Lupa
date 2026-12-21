"""Editorial Matplotlib/Seaborn theme and bilingual (EN/ES) rendering helpers."""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

import matplotlib.pyplot as plt
import seaborn as sns

from src.config import FIGURES_EN_DIR, FIGURES_ES_DIR

Lang = Literal["en", "es"]

PALETTE: dict[str, str] = {
    "spain": "#C8102E",         # Deep editorial crimson for Spain
    "eu": "#1D4E89",            # Navy blue for EU-27 / Euro Area benchmark
    "peers_muted": "#7A8B99",   # Muted slate for peer counterfactuals (IT, FR, DE)
    "accent_teal": "#008080",   # Secondary contrasting series (e.g., per-capita / productivity)
    "accent_amber": "#D97706",  # Highlight / break / warning series
    "neutral_dark": "#1F2933",
    "grid": "#E4E7EB",
}


def apply_editorial_theme() -> None:
    """Configure a clean, high-contrast editorial style for Matplotlib and Seaborn."""
    sns.set_theme(style="whitegrid")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD2D9",
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.color": PALETTE["grid"],
            "grid.linestyle": "-",
            "grid.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.frameon": False,
            "legend.fontsize": 9.5,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
        }
    )


def render_bilingual_figure(
    stem: str,
    plot_fn: Callable[[Lang], plt.Figure],
    *,
    formats: tuple[str, ...] = ("png", "svg"),
) -> dict[Lang, list[str]]:
    """Render and save a figure in both English (`report/en/figures/`) and Spanish (`report/es/figures/`)."""
    apply_editorial_theme()
    FIGURES_EN_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_ES_DIR.mkdir(parents=True, exist_ok=True)

    saved: dict[Lang, list[str]] = {"en": [], "es": []}
    target_dirs = {"en": FIGURES_EN_DIR, "es": FIGURES_ES_DIR}

    for lang in ("en", "es"):
        fig = plot_fn(lang)
        for ext in formats:
            out_path = target_dirs[lang] / f"{stem}.{ext}"
            fig.savefig(out_path)
            saved[lang].append(str(out_path))
        plt.close(fig)

    return saved
