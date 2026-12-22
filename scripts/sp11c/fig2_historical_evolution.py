"""Render SP-11C Fig. 2: Long-Term Historical Evolution of WM & WG with Conceptual Morphology Schematics.

SP-11C Scientific & Visual Refinements:
- Calibrated Phase I (c. 8th-early 12th c. CE, to 1127) & Phase II (1127-1949) so 1119 Mao Lake reclamation sits cleanly in Phase I.
- Unified Qingpu 2,195 small polders to 'early 1950s' (never locked to 1949).
- Condensed board text for crisp visual hierarchy.
- Added restrained conceptual engineering-morphology schematic band explicitly labeled '(conceptual schematic; not to scale)'.
Outputs: outputs/sp11c/figures/fig2_historical_evolution.{svg,pdf,png}
"""

from __future__ import annotations

import sys
from pathlib import Path
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FIG_OUT = ROOT / "outputs" / "sp11c" / "figures"


def draw_morphology_schematic(ax: plt.Axes, x: float, y: float, w: float, h: float, idx: int) -> None:
    """Minimalist conceptual polder-morphology schematic (strictly non-GIS, non-proportional)."""
    pad = 0.8
    ix, iy, iw, ih = x + pad, y + 0.7, w - 2 * pad, h - 1.4
    ax.add_patch(mpatches.Rectangle((x, y), w, h, fc="#FBFDFF", ec="#CBD5E1", lw=0.55, ls="--" if idx == 4 else "-"))

    if idx == 0:
        # Prelude: scattered wetland patches & single natural channel
        ax.plot([ix, ix + iw], [iy + ih * 0.55, iy + ih * 0.42], color=PALETTE["water_edge"], lw=1.4)
        for rx, ry, rw, rh in [(0.08, 0.12, 0.28, 0.26), (0.55, 0.62, 0.30, 0.25), (0.58, 0.10, 0.25, 0.22)]:
            ax.add_patch(mpatches.Rectangle((ix + iw * rx, iy + ih * ry), iw * rw, ih * rh,
                                            fc="#DCE7D8", ec="#7A9A78", lw=0.6, ls=":"))
    elif idx == 1:
        # Phase I: Gridded tangpu large rectangular canal blocks + sluice ticks
        for f in (0.05, 0.50, 0.95):
            ax.plot([ix + iw * f, ix + iw * f], [iy, iy + ih], color=PALETTE["water_edge"], lw=1.35)
        for f in (0.10, 0.55, 0.92):
            ax.plot([ix, ix + iw], [iy + ih * f, iy + ih * f], color=PALETTE["water_edge"], lw=1.15)
        for rx in (0.10, 0.55):
            for ry in (0.16, 0.60):
                ax.add_patch(mpatches.Rectangle((ix + iw * rx, iy + ih * ry), iw * 0.35, ih * 0.28,
                                                fc="#DDEAE2", ec=PALETTE["navy"], lw=0.6))
    elif idx == 2:
        # Phase II: Subdivided small bangjing polders inside main trunk canals
        ax.plot([ix, ix + iw], [iy + ih * 0.06, iy + ih * 0.06], color=PALETTE["water_edge"], lw=1.4)
        ax.plot([ix, ix + iw], [iy + ih * 0.94, iy + ih * 0.94], color=PALETTE["water_edge"], lw=1.4)
        for c in range(4):
            for r in range(3):
                cx = ix + iw * (0.06 + c * 0.23)
                cy = iy + ih * (0.15 + r * 0.25)
                ax.add_patch(mpatches.Rectangle((cx, cy), iw * 0.18, ih * 0.19,
                                                fc="#E6EFE5", ec="#52796F", lw=0.55))
    elif idx == 3:
        # Phase III: Consolidated large joint polder perimeter dike + electric pump symbols
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.06, iy + ih * 0.10), iw * 0.88, ih * 0.80,
                                        fc="#E2F0F3", ec=PALETTE["navy"], lw=1.35))
        # Internal drainage spine
        ax.plot([ix + iw * 0.50, ix + iw * 0.50], [iy + ih * 0.12, iy + ih * 0.88], color=PALETTE["water_edge"], lw=0.95)
        ax.plot([ix + iw * 0.12, ix + iw * 0.88], [iy + ih * 0.50, iy + ih * 0.50], color=PALETTE["water_edge"], lw=0.75)
        # Electric pump station markers at perimeter
        for px, py in [(0.50, 0.90), (0.94, 0.50), (0.50, 0.10)]:
            ax.scatter([ix + iw * px], [iy + ih * py], marker="s", s=16, fc=PALETTE["terracotta"], ec=PALETTE["white"], lw=0.5, zorder=5)
    else:
        # Phase IV: Urbanized multi-objective polder (urban grid + internal storage lake + water exchange arrows)
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.06, iy + ih * 0.10), iw * 0.88, ih * 0.80,
                                        fc="#EDF2EE", ec=PALETTE["olive"], lw=1.2, ls="--"))
        # Urban blocks + central ecological storage pond
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.12, iy + ih * 0.56), iw * 0.28, ih * 0.26, fc="#CBD5E1", ec="#64748B", lw=0.45))
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.60, iy + ih * 0.18), iw * 0.28, ih * 0.26, fc="#CBD5E1", ec="#64748B", lw=0.45))
        ax.add_patch(mpatches.Ellipse((ix + iw * 0.50, iy + ih * 0.50), iw * 0.34, ih * 0.34,
                                      fc=PALETTE["water_fill"], ec=PALETTE["water_edge"], lw=0.75))
        # Exchange arrows across perimeter
        ax.annotate("", xy=(ix + iw * 0.25, iy + ih * 0.94), xytext=(ix + iw * 0.25, iy + ih * 0.78),
                    arrowprops=dict(arrowstyle="<->", color=PALETTE["teal"], lw=0.75, mutation_scale=5.5))
        ax.annotate("", xy=(ix + iw * 0.78, iy + ih * 0.06), xytext=(ix + iw * 0.78, iy + ih * 0.22),
                    arrowprops=dict(arrowstyle="<->", color=PALETTE["teal"], lw=0.75, mutation_scale=5.5))


def render_fig2() -> dict[str, str]:
    apply_journal_style()
    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W, 128.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 74)
    ax.axis("off")

    cols = [
        {
            "x": 11.4, "w": 14.3,
            "era": "Prelude",
            "dates": "5th c. BCE–7th c. CE",
            "sub": "Early reclamation &\nEastern Wu tuntian",
            "gran": "Coarse context",
            "gran_fc": "#ECEFF2", "gran_tc": "#475569",
            "morph_cap": "Scattered ditches",
            "wm": "• Localized wetland\n  reclamation & corridors\n• No continuous basin-\n  wide polder network",
            "wg": "• Intermittent Eastern\n  Wu military colonies\n  (3rd c.) & local clearing\n• No durable basin regime",
            "border": "#94A3B8", "bg_wm": "#F8FAFC", "bg_wg": "#FAF9F6",
        },
        {
            "x": 27.5, "w": 16.3,
            "era": "Phase I",
            "dates": "c. 8th–early 12th c. CE",
            "sub": "Late Tang–Wuyue–\nNorthern Song (to 1127)",
            "gran": "Historical synthesis",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"],
            "morph_cap": "Gridded tangpu blocks",
            "wm": "• Trunk-canal & large\n  polder grid (tangpu)\n• Tidal sluices & outlets\n• Early enclosure tension\n  (1119 Mao Lake)",
            "wg": "• Wuyue Water Office &\n  standing Liaoqian corps\n• 1069 Water Regulations\n  & regional Yongtian Si\n  trunk-river offices",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg": "#FCF8F2",
        },
        {
            "x": 45.6, "w": 16.8,
            "era": "Phase II",
            "dates": "1127–1949",
            "sub": "Southern Song–Yuan–\nMing–Qing–Republican",
            "gran": "Synthesis + county\nwater gazetteers",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"],
            "morph_cap": "Subdivided micro-polders",
            "wm": "• State trunk dredging\n  (Panlong Tang 17+ times)\n• Small polders for manual\n  bailing (1626 edict)\n• Qingpu: 2,195 polders\n  (early 1950s baseline)",
            "wg": "• Multi-county state trunk\n  levies (1293, 1404, 1723)\n• Local water officers &\n  yeshi dianli cost-labor\n  rules (1626, 1858)\n• Wartime corvée limits",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg": "#FCF8F2",
        },
        {
            "x": 64.2, "w": 16.8,
            "era": "Phase III (Core)",
            "dates": "1950s–2000",
            "sub": "Mechanized joint-\npolder consolidation",
            "gran": "High-resolution\nprimary archives",
            "gran_fc": "#DCEAEF", "gran_tc": "#0F3D56",
            "morph_cap": "Consolidated joint polder",
            "wm": "• Post-1954 shock &\n  electrification invert\n  manual-drainage limit\n• Consolidation: Qingpu\n  2,195→145; Zhoushi 127→9\n• Electric pump clusters",
            "wg": "• Hybrid multi-tier capital\n• Divergent state vs.\n  collective ownership\n• Township water units &\n  6-village committee\n• Off-season O&M deficit",
            "border": PALETTE["teal"], "bg_wm": "#EFF7F9", "bg_wg": "#FBF5EA",
        },
        {
            "x": 82.8, "w": 16.4,
            "era": "Phase IV",
            "dates": "2000s–Present",
            "sub": "Urban multi-objective\n& realization layers",
            "gran": "Independent contrasts\nby realization state",
            "gran_fc": PALETTE["sage_light"], "gran_tc": "#2F5233",
            "morph_cap": "Urban storage + exchange",
            "wm": "• Urban area share\n  40%→82% (1997–2020);\n  pumping 20,664 m³/s\n• Flood + water exchange\n  + remote automation\n• Planned storage pivot",
            "wg": "• 2011 Art. 45 & River\n  Chief alongside polders\n• Post-typhoon review &\n  tiered tech guidelines\n• 2035 plans & bundled\n  O&M procurement",
            "border": PALETTE["olive"], "bg_wm": "#F3F8F3", "bg_wg": "#F8F7F2",
        },
    ]

    # Left-hand Track Labels
    ax.text(5.3, 68.5, "Evidence\ngranularity", ha="center", va="center", fontsize=6.5, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.3, 59.8, "Chronology\n(not to scale)", ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.3, 47.7, "Conceptual\nmorphology\n(schematic;\nnot to scale)", ha="center", va="center", fontsize=5.8, fontweight="bold", color=PALETTE["slate"], linespacing=1.15)

    ax.add_patch(mpatches.Rectangle((0.6, 22.8), 9.6, 17.6, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.4, 31.6, "Water\nManagement\n(WM)\n\nTechnology,\nscale & tasks",
            ha="center", va="center", fontsize=6.6, fontweight="bold", color=PALETTE["navy"], linespacing=1.18)

    ax.add_patch(mpatches.Rectangle((0.6, 3.6), 9.6, 17.6, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.4, 12.4, "Water\nGovernance\n(WG)\n\nActors, funds,\nrules & coord.",
            ha="center", va="center", fontsize=6.6, fontweight="bold", color="#8A5210", linespacing=1.18)

    for idx, c in enumerate(cols):
        x, w = c["x"], c["w"]
        # Granularity ribbon
        ax.add_patch(mpatches.Rectangle((x, 65.8), w, 5.4, fc=c["gran_fc"], ec=c["border"], lw=0.6))
        ax.text(x + w / 2, 68.5, c["gran"], ha="center", va="center", fontsize=5.95, fontweight="bold", color=c["gran_tc"], linespacing=1.12)

        # Era header
        ax.add_patch(mpatches.Rectangle((x, 55.2), w, 9.6, fc=PALETTE["white"], ec=c["border"], lw=0.85))
        ax.text(x + w / 2, 62.9, c["era"], ha="center", va="center", fontsize=6.35, fontweight="bold", color=PALETTE["ink"])
        ax.text(x + w / 2, 60.5, c["dates"], ha="center", va="center", fontsize=5.45, fontweight="bold", color=c["border"])
        ax.text(x + w / 2, 57.3, c["sub"], ha="center", va="center", fontsize=5.65, color=PALETTE["slate"], linespacing=1.12)

        # Conceptual Morphology Schematic Band
        draw_morphology_schematic(ax, x, 43.2, w, 10.6, idx)
        ax.text(x + w / 2, 41.9, c["morph_cap"], ha="center", va="center", fontsize=5.45, style="italic", color=PALETTE["slate"])

        # WM box
        ls = "--" if idx == 4 else "-"
        ax.add_patch(mpatches.Rectangle((x, 22.8), w, 17.6, fc=c["bg_wm"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.65, 39.4, c["wm"], ha="left", va="top", fontsize=5.85, color=PALETTE["ink"], linespacing=1.24)

        # WG box
        ax.add_patch(mpatches.Rectangle((x, 3.6), w, 17.6, fc=c["bg_wg"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.65, 20.2, c["wg"], ha="left", va="top", fontsize=5.85, color=PALETTE["ink"], linespacing=1.24)

        # Non-proportional breaks & transition arrows
        if idx < len(cols) - 1:
            gx = x + w + 0.9
            ax.text(gx, 60.0, "//", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#64748B")
            if idx == 2:
                ax.annotate("", xy=(gx + 0.8, 31.6), xytext=(gx - 0.8, 31.6),
                            arrowprops=dict(arrowstyle="-|>", color=PALETTE["terracotta"], lw=1.25))
            elif idx == 3:
                ax.plot([gx, gx], [3.6, 53.8], color=PALETTE["olive"], lw=0.95, ls=":")
            else:
                ax.annotate("", xy=(gx + 0.75, 31.6), xytext=(gx - 0.75, 31.6),
                            arrowprops=dict(arrowstyle="->", color="#94A3B8", lw=0.8))

    ax.text(
        11.4, 1.5,
        "Note: Chronological intervals are non-proportional ('//'). Conceptual morphology diagrams illustrate scale reorganization schematically (not GIS footprints).\n"
        "Dashed borders in Phase IV denote independent contemporary contrasts rather than continuous physical polder trajectories; no unverified performance curves are drawn.",
        ha="left", va="center", fontsize=5.65, color=PALETTE["slate"], linespacing=1.22,
    )

    plt.subplots_adjust(left=0.01, right=0.99, top=0.985, bottom=0.015)
    return save_pub_figure(fig, FIG_OUT, "fig2_historical_evolution")


if __name__ == "__main__":
    print(render_fig2())
