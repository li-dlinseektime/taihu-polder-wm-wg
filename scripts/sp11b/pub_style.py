"""Unified academic publication style module for SP-11B figures.

Design standards:
- Standard journal double-column print width: 180 mm (7.087 in); single-column: 88 mm (3.465 in).
- Restrained colorblind-safe academic palette (no dashboard banners or neon fills).
- Vector-editable exports: SVG (svg.fonttype='none'), PDF (pdf.fonttype=42), and 450 DPI PNG.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MM_TO_IN = 1.0 / 25.4
DOUBLE_COL_W = 180.0 * MM_TO_IN  # 7.087 in
SINGLE_COL_W = 88.0 * MM_TO_IN   # 3.465 in

# Restrained colorblind-safe journal palette (adapted from Tol Muted / Okabe-Ito)
PALETTE = {
    "navy": "#1B4965",        # Primary structural / state / baseline
    "teal": "#2A7F8E",        # Secondary hydro / planned / water
    "sky": "#62B6CB",         # Light hydro / secondary series
    "water_fill": "#C9E4EC",  # Lakes & water bodies
    "water_edge": "#3B7A9E",  # Rivers & water shorelines
    "amber": "#C87D28",       # Collective / historical / emphasis
    "ochre_light": "#F6E7CB", # Soft emphasis fill
    "terracotta": "#B84A39",  # Counterexample / stop-line / flood / external model
    "rose_light": "#F7DFDC",  # Soft warning fill
    "olive": "#588157",       # Contemporary / ecological
    "sage_light": "#E4EFE3",  # Soft contemporary fill
    "slate": "#4A5568",       # Secondary text / neutral
    "gray_mid": "#94A3B8",    # Muted structural / undetermined
    "gray_light": "#F4F6F8",  # Clean panel/land tint
    "border": "#CBD5E1",      # Hairline divider
    "ink": "#1A202C",         # Crisp dark charcoal text
    "white": "#FFFFFF",
}


def apply_journal_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.facecolor": PALETTE["white"],
        "axes.facecolor": PALETTE["white"],
        "axes.edgecolor": "#475569",
        "axes.linewidth": 0.65,
        "axes.labelsize": 8.0,
        "axes.labelcolor": PALETTE["ink"],
        "axes.titlesize": 8.5,
        "axes.titleweight": "bold",
        "axes.titlecolor": PALETTE["ink"],
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "xtick.color": "#334155",
        "ytick.color": "#334155",
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "legend.fontsize": 6.9,
        "legend.frameon": False,
        "grid.color": "#CBD5E1",
        "grid.linewidth": 0.45,
        "grid.linestyle": ":",
        "lines.linewidth": 1.2,
        "patch.linewidth": 0.6,
    })


def save_pub_figure(fig: plt.Figure, out_dir: Path, stem: str, dpi: int = 450) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_p = out_dir / f"{stem}.svg"
    pdf_p = out_dir / f"{stem}.pdf"
    png_p = out_dir / f"{stem}.png"
    fig.savefig(svg_p, format="svg", bbox_inches="tight", pad_inches=0.04)
    fig.savefig(pdf_p, format="pdf", bbox_inches="tight", pad_inches=0.04)
    fig.savefig(png_p, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return {
        "svg": str(svg_p),
        "pdf": str(pdf_p),
        "png": str(png_p),
    }


def add_panel_label(ax: plt.Axes, label: str, x: float = -0.10, y: float = 1.05) -> None:
    ax.text(
        x, y, label, transform=ax.transAxes,
        fontsize=9.5, fontweight="bold", color=PALETTE["ink"],
        ha="left", va="bottom",
    )
