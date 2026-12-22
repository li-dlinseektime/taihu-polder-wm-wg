"""Render SP-11C One-Page Visual QC Contact Sheet assembling Fig. 1-Fig. 7 + Supplementary Fig. S1.

Outputs: outputs/sp11c/fig_contact_sheet_v2.{pdf,png}
"""

from __future__ import annotations

import sys
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import PALETTE, apply_journal_style

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "outputs" / "sp11c" / "figures"
OUT_DIR = ROOT / "outputs" / "sp11c"


def render_contact_sheet() -> dict[str, str]:
    apply_journal_style()
    items = [
        ("Fig. 1 — Study Area and Case Locations", FIG_DIR / "fig1_study_area.png"),
        ("Fig. 2 — Long-Term Historical Evolution & Morphology", FIG_DIR / "fig2_historical_evolution.png"),
        ("Fig. 3 — Regional Engineering Transformation (Non-Spliced)", FIG_DIR / "fig3_regional_transformation.png"),
        ("Fig. 4 — Jiangping Event-Level Reconstruction (1999–2000)", FIG_DIR / "fig4_jiangping_event.png"),
        ("Fig. 5 — Cross-Case Institutional & Quantitative Profiles", FIG_DIR / "fig5_cross_case_profiles.png"),
        ("Fig. 6 — Historical WM–WG Pairings & Evidence Scope (1950–2000)", FIG_DIR / "fig6_historical_wm_wg_synthesis.png"),
        ("Fig. 7 — Contemporary Mechanisms by Realization State (2011–2028)", FIG_DIR / "fig7_contemporary_mechanisms.png"),
        ("Fig. S1 — External Hydrodynamic Model (Supplementary)", FIG_DIR / "figs1_external_hydrodynamic_model.png"),
    ]

    fig, axes = plt.subplots(4, 2, figsize=(11.69, 18.2), dpi=240)
    fig.patch.set_facecolor("#FFFFFF")

    for ax, (title, img_p) in zip(axes.flat, items):
        img = Image.open(img_p)
        ax.imshow(img)
        ax.set_title(title, fontsize=8.8, fontweight="bold", color=PALETTE["ink"], pad=4, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#CBD5E1")
            sp.set_linewidth(0.75)

    fig.suptitle(
        "Taihu Basin Polder WM–WG Study (Manuscript v2) — Publication Figures Contact Sheet (Fig. 1–Fig. 7 & Fig. S1)",
        fontsize=11.6, fontweight="bold", y=0.988, color=PALETTE["ink"],
    )
    fig.text(
        0.5, 0.009,
        "SP-11C Visual QC Contact Sheet | Editable vector SVG, vector PDF, and 450 DPI PNG files in outputs/sp11c/figures/ | Dynamic pairing check: 55 rows (24/5/8/13/5; 25 relation IDs).",
        ha="center", va="bottom", fontsize=7.2, color=PALETTE["slate"],
    )
    plt.subplots_adjust(left=0.025, right=0.975, top=0.962, bottom=0.028, wspace=0.07, hspace=0.14)

    pdf_p = OUT_DIR / "fig_contact_sheet_v2.pdf"
    png_p = OUT_DIR / "fig_contact_sheet_v2.png"
    fig.savefig(pdf_p, format="pdf")
    fig.savefig(png_p, format="png", dpi=220)
    plt.close(fig)
    return {"pdf": str(pdf_p), "png": str(png_p)}


if __name__ == "__main__":
    print(render_contact_sheet())
