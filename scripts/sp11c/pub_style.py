"""Shared publication-grade styling for SP-11C scientific figures (Figs. 1-7 & Fig. S1)."""

from __future__ import annotations

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

MM_TO_IN = 1.0 / 25.4
SINGLE_COL_W = 89.0 * MM_TO_IN
DOUBLE_COL_W = 184.0 * MM_TO_IN

# Colorblind-safe, restrained academic palette (consistent semantic mapping across all figures)
PALETTE = {
    "navy": "#1B4965",       # WM / state / public primary / baseline
    "teal": "#2A7B88",       # Consolidation / municipal / single-station irrigation
    "sky": "#5FA8C2",        # Secondary water / county public tier
    "amber": "#C87D28",      # WG / collective / joint-polder drainage
    "ochre_light": "#F7EBD7",
    "terracotta": "#B84A39", # Flood shock / counterexample / alert / drainage stress
    "rose_light": "#F8E6E3",
    "olive": "#4D774E",      # Contemporary contrast / reported action
    "sage_light": "#E8F0E8",
    "purple": "#5C4780",     # Future signed contract
    "slate": "#4A5568",      # Secondary ink / neutral
    "gray_mid": "#94A3B8",   # Prior baseline / secondary bar
    "gray_light": "#F4F6F8", # Panel subtle fill
    "border": "#CBD5E1",     # Hairline dividers
    "water_fill": "#CFE3EE", # Map water fill
    "water_edge": "#4A7C9B", # Map rivers & coastlines
    "ink": "#1A202C",        # Primary text
    "white": "#FFFFFF",
}


def apply_journal_style() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans", "Liberation Sans"],
        "font.size": 8.0,
        "axes.titlesize": 8.6,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.0,
        "axes.edgecolor": "#475569",
        "axes.linewidth": 0.65,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "legend.fontsize": 7.0,
        "legend.frameon": False,
        "grid.color": "#DCE3EA",
        "grid.linewidth": 0.45,
        "grid.linestyle": ":",
        "axes.axisbelow": True,
        "svg.fonttype": "none",  # Guarantee live editable <text> nodes in SVG
        "pdf.fonttype": 42,      # Embed TrueType fonts in vector PDF
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.04,
    })


def add_panel_label(ax: plt.Axes, label: str, x: float = -0.10, y: float = 1.05) -> None:
    ax.text(
        x, y, label,
        transform=ax.transAxes,
        fontsize=9.8,
        fontweight="bold",
        color=PALETTE["ink"],
        va="bottom",
        ha="left",
    )


def save_pub_figure(fig: plt.Figure, out_dir: Path, stem: str, dpi: int = 450) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_p = out_dir / f"{stem}.svg"
    pdf_p = out_dir / f"{stem}.pdf"
    png_p = out_dir / f"{stem}.png"
    fig.savefig(svg_p, format="svg")
    fig.savefig(pdf_p, format="pdf")
    fig.savefig(png_p, format="png", dpi=dpi)
    plt.close(fig)
    return {"svg": str(svg_p), "pdf": str(pdf_p), "png": str(png_p)}
