"""Render a one-page visual QC contact sheet assembling all 6 publication-grade main figures.

Outputs: outputs/sp11b/fig_contact_sheet_all6.{pdf,png}
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import PALETTE, apply_journal_style

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "outputs" / "sp11b" / "figures"
OUT_DIR = ROOT / "outputs" / "sp11b"


def render_contact_sheet() -> dict[str, str]:
    apply_journal_style()
    items = [
        ("Fig. 1 — Study Area and Case Locations", FIG_DIR / "fig1_study_area.png"),
        ("Fig. 2 — Long-Term Historical Evolution (WM–WG Dual Track)", FIG_DIR / "fig2_historical_evolution.png"),
        ("Fig. 3 — Regional Engineering Transformation (Non-Spliced)", FIG_DIR / "fig3_regional_transformation.png"),
        ("Fig. 4 — Jiangping Event-Level Reconstruction (1999–2000)", FIG_DIR / "fig4_jiangping_event.png"),
        ("Fig. 5 — Cross-Case Institutional & Quantitative Profiles", FIG_DIR / "fig5_cross_case_profiles.png"),
        ("Fig. 6 — Cross-Case WM–WG Correspondence & Contemporary Mechanisms", FIG_DIR / "fig6_wm_wg_synthesis.png"),
    ]

    # Standard A4 landscape-ish / A3 review sheet (2 columns x 3 rows)
    fig, axes = plt.subplots(3, 2, figsize=(11.69, 16.53), dpi=260)  # A3/A4 portrait review proportion
    fig.patch.set_facecolor("#FFFFFF")

    for ax, (title, img_p) in zip(axes.flat, items):
        img = Image.open(img_p)
        ax.imshow(img)
        ax.set_title(title, fontsize=9.0, fontweight="bold", color=PALETTE["ink"], pad=5, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#CBD5E1")
            sp.set_linewidth(0.75)

    fig.suptitle(
        "Taihu Basin Polder WM–WG Study — Publication-Grade Main Figures Contact Sheet (Fig. 1 – Fig. 6)",
        fontsize=12.0, fontweight="bold", y=0.985, color=PALETTE["ink"],
    )
    fig.text(
        0.5, 0.012,
        "SP-11B Visual QC Contact Sheet | Individual vector SVG, vector PDF, and 450 DPI PNG files in outputs/sp11b/figures/ | External hydrodynamic model placed in Supplementary Fig. S1.",
        ha="center", va="bottom", fontsize=7.5, color=PALETTE["slate"],
    )
    plt.subplots_adjust(left=0.03, right=0.97, top=0.955, bottom=0.035, wspace=0.08, hspace=0.14)

    pdf_p = OUT_DIR / "fig_contact_sheet_all6.pdf"
    png_p = OUT_DIR / "fig_contact_sheet_all6.png"
    fig.savefig(pdf_p, format="pdf")
    fig.savefig(png_p, format="png", dpi=240)
    plt.close(fig)
    return {"pdf": str(pdf_p), "png": str(png_p)}


if __name__ == "__main__":
    print(render_contact_sheet())
