"""Render Fig. 2: Long-Term Historical Evolution of Water Management and Governance in the Taihu Basin.

Dual-track non-proportional evolutionary diagram covering Prelude + 4 major phases.
Explicitly encodes non-proportional time breaks ('//') and evidence granularity bands,
avoiding any unverified governance performance curves.
Outputs: outputs/sp11b/figures/fig2_historical_evolution.{svg,pdf,png}
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FIG_OUT = ROOT / "outputs" / "sp11b" / "figures"


def render_fig2() -> dict[str, str]:
    apply_journal_style()
    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W, 118.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 66)
    ax.axis("off")

    # Column geometry (Left track label column: 0..10.4; 5 phase columns with explicit non-proportional gaps)
    cols = [
        {
            "x": 11.2, "w": 14.5,
            "era": "Prelude",
            "dates": "5th c. BCE–7th c. CE",
            "sub": "Early reclamation &\nEastern Wu tuntian",
            "gran": "Coarse context",
            "gran_fc": "#ECEFF2", "gran_tc": "#475569",
            "wm": "Localized wetland\nreclamation; scattered\nditches & military\nfarming corridors.\n\nNo continuous basin-\nwide polder network.",
            "wg": "Intermittent state\nmilitary colonization\n(3rd c. Eastern Wu)\n& local clearing.\n\nNot a continuous\npolder regime.",
            "border": "#94A3B8", "bg_wm": "#F8FAFC", "bg_wg": "#FAF9F6",
        },
        {
            "x": 27.5, "w": 16.3,
            "era": "Phase I",
            "dates": "c. 8th–11th c. CE",
            "sub": "Late Tang–Wuyue–\nNorthern Song",
            "gran": "Lower-granularity\nhistorical synthesis",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"],
            "wm": "Gridded trunk-canal &\nlarge polder network\n(tangpu weitian);\ntidal sluices & Wusong\nRiver outlets.\n\nEarly wetland enclosure\ntensions (e.g., 1119).",
            "wg": "Wuyue Water Office\n(Dushui Yingtian Shi)\n& standing Liaoqian\ndredging corps;\nN. Song 1069 Water\nRegulations & regional\nYongtian Si offices.",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg": "#FCF8F2",
        },
        {
            "x": 45.6, "w": 16.8,
            "era": "Phase II",
            "dates": "c. 12th c.–1949",
            "sub": "Southern Song–Yuan–\nMing–Qing–Republican",
            "gran": "Lower-granularity +\nprimary gazetteers",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"],
            "wm": "Two-tier scale split:\n• Trunk river dredging\n  (e.g., Panlong Tang\n  17+ times, 1038–1946)\n• Small subdivided\n  polders adapted to\n  manual bailing (1626)\n• Qingpu: 2,195 (1949)",
            "wg": "Layered co-governance:\n• Sustained state &\n  multi-county trunk\n  mobilization (1293,\n  1404, 1723–25)\n• Local water officers\n  & landlord-funded /\n  tenant-worked rules\n  (yeshi dianli, 1626/1858)",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg": "#FCF8F2",
        },
        {
            "x": 64.2, "w": 16.8,
            "era": "Phase III (Core)",
            "dates": "1950s–2000",
            "sub": "Mechanized joint-\npolder consolidation",
            "gran": "High-resolution\nprimary archives",
            "gran_fc": "#DCEAEF", "gran_tc": "#0F3D56",
            "wm": "Post-1954 shock &\nelectrification invert\nmanual-drainage limit:\n• Consolidation (lianwei)\n  e.g., Qingpu 2,195→145;\n  Zhoushi 127→9\n• Electric pump stations\n  (drainage vs irrigation)",
            "wg": "Hybrid multi-tier WG:\n• Multi-tier public &\n  collective capital\n• Divergent state vs\n  collective ownership\n• Township water units;\n  6-village committee\n• Fragile off-season O&M\n  (Qingpu 2000 record)",
            "border": PALETTE["teal"], "bg_wm": "#EFF7F9", "bg_wg": "#FBF5EA",
        },
        {
            "x": 82.8, "w": 16.4,
            "era": "Phase IV",
            "dates": "2000s–Present",
            "sub": "Urban multi-objective\n& realization layers",
            "gran": "Independent contrasts\nby realization state",
            "gran_fc": PALETTE["sage_light"], "gran_tc": "#2F5233",
            "wm": "Urbanized shift (area\nshare 40%→82%,\n1997–2020); pumping\ndoubled (20,664 m³/s).\n\nCoupled flood, water-\nzone dispatch, water\nexchange & automation;\nplanned storage pivot.",
            "wg": "2011 Regulations Art. 45\n& River Chief System\nalongside polder layer:\n• Post-typhoon review\n• Tiered tech guidelines\n• Village flood rosters\n• 2035 plans & bundled\n  O&M procurement",
            "border": PALETTE["olive"], "bg_wm": "#F3F8F3", "bg_wg": "#F8F7F2",
        },
    ]

    # Left-hand Track Labels
    ax.text(5.2, 59.8, "Evidence\ngranularity", ha="center", va="center", fontsize=6.7, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.2, 51.0, "Chronology\n(not to scale)", ha="center", va="center", fontsize=6.4, fontweight="bold", color=PALETTE["slate"])

    # Track vertical header bands
    ax.add_patch(mpatches.Rectangle((0.6, 25.0), 9.4, 20.2, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.3, 35.1, "Water\nManagement\n(WM)\n\nTechnology,\nstructure,\nscale & tasks",
            ha="center", va="center", fontsize=6.8, fontweight="bold", color=PALETTE["navy"], linespacing=1.18)

    ax.add_patch(mpatches.Rectangle((0.6, 3.4), 9.4, 20.2, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.3, 13.5, "Water\nGovernance\n(WG)\n\nActors,\nfinancing,\nrules &\ncoordination",
            ha="center", va="center", fontsize=6.8, fontweight="bold", color="#8A5210", linespacing=1.18)

    # Render each phase column
    for idx, c in enumerate(cols):
        x, w = c["x"], c["w"]
        # Granularity ribbon
        ax.add_patch(mpatches.Rectangle((x, 56.9), w, 5.8, fc=c["gran_fc"], ec=c["border"], lw=0.6))
        ax.text(x + w / 2, 59.8, c["gran"], ha="center", va="center", fontsize=6.1, fontweight="bold", color=c["gran_tc"], linespacing=1.12)

        # Era header (cleanly stacked 2-line title + subtitle; zero horizontal overflow)
        ax.add_patch(mpatches.Rectangle((x, 46.2), w, 9.8, fc=PALETTE["white"], ec=c["border"], lw=0.85))
        ax.text(x + w / 2, 54.1, c["era"], ha="center", va="center", fontsize=6.4, fontweight="bold", color=PALETTE["ink"])
        ax.text(x + w / 2, 51.8, c["dates"], ha="center", va="center", fontsize=5.6, fontweight="bold", color=c["border"])
        ax.text(x + w / 2, 48.4, c["sub"], ha="center", va="center", fontsize=5.8, color=PALETTE["slate"], linespacing=1.12)

        # WM box
        ls = "--" if idx == 4 else "-"
        ax.add_patch(mpatches.Rectangle((x, 25.0), w, 20.2, fc=c["bg_wm"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.65, 44.0, c["wm"], ha="left", va="top", fontsize=5.95, color=PALETTE["ink"], linespacing=1.24)

        # WG box
        ax.add_patch(mpatches.Rectangle((x, 3.4), w, 20.2, fc=c["bg_wg"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.65, 22.4, c["wg"], ha="left", va="top", fontsize=5.95, color=PALETTE["ink"], linespacing=1.24)

        # Non-proportional time-scale breaks '//' between columns
        if idx < len(cols) - 1:
            gx = x + w + 0.9
            ax.text(gx, 51.1, "//", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#64748B")
            if idx == 2:
                # Highlight technology-mediated scale reversal between Phase II and Phase III
                ax.annotate("", xy=(gx + 0.8, 35.1), xytext=(gx - 0.8, 35.1),
                            arrowprops=dict(arrowstyle="-|>", color=PALETTE["terracotta"], lw=1.2))
            elif idx == 3:
                # Explicit dashed separator marking independent contemporary contrast (not direct unit continuity)
                ax.plot([gx, gx], [3.4, 45.2], color=PALETTE["olive"], lw=0.9, ls=":")
            else:
                ax.annotate("", xy=(gx + 0.75, 35.1), xytext=(gx - 0.75, 35.1),
                            arrowprops=dict(arrowstyle="->", color="#94A3B8", lw=0.8))

    # Subtle bottom explanatory note (restrained academic caption footnote)
    ax.text(
        11.5, 1.3,
        "Note: Horizontal intervals are non-proportional ('//'). Dashed border in Phase IV denotes independent contemporary mechanism contrasts (not direct physical boundary continuations of Phase III cases).\n"
        "No unverified governance performance curves are depicted; all phases combined upper-tier coordination with local organization rather than oscillating cleanly between centralization and decentralization.",
        ha="left", va="center", fontsize=5.8, color=PALETTE["slate"], linespacing=1.22,
    )

    plt.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02)
    return save_pub_figure(fig, FIG_OUT, "fig2_historical_evolution")


if __name__ == "__main__":
    print(render_fig2())
