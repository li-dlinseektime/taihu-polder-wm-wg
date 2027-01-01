#!/usr/bin/env python3
"""
SP-17D Synchronized Manuscript v5.1 Figures (Figs. 1-6 + Fig. S1) and Supplementary Materials (v5.1).

Implements Research Lead Rulings D46-D47 & D53-D65, Author's 31 v5 Annotations (incl. B072, B101),
and verified SP-17C factual/visual fixes (M01, M02, M05, M06, M10, M11, M16, R05, R08, R13, R14, O01):
- Fig. 1 & Fig. 3 & Fig. S1: Copied cleanly into `outputs/sp17d/figures/*_v5_1.{svg,pdf,png}` (Fig. 1 reserved for Author QGIS).
- Fig. 2 (`fig2_historical_evolution_v5_1`):
  * Fixes M01: Removes Yongtian Si from Phase I (keeping 1069 Northern Song Regulations) and places 1175 Southern Song
    Pingjiang Yongtian Si trunk-canal dredging in Phase II.
  * Fixes M02: Softens top-left row label to "Dominant phase trend" and removes unsupported Phase I grassroots governance claim.
  * Fixes M11: Separates 2020 urban/township polder shares (82% area; 17,420 m³/s = 84% pumping) from full-basin total (20,664 m³/s).
  * Reduces text density for cleaner visual scanning.
- Fig. 4 (`fig4_jiangping_event_v5_1`):
  * Fixes R05: Clarifies Stage 1 header ("1. Pre-1999 Dikes & End-1999 Area Baseline") so end-1999 table is not read as pre-flood survey.
  * Fixes M05: Notes Qingpu 2000-2004 119-polder realized shares (49.9 / 30.0 / 20.1%) without claiming an identical fixed formula.
  * Fixes M06: Notes main works recorded end-2000 (+2.7 km bank protection in 2001, p. 183) and relabels right boundary as
    "Event Reconstruction Scope (pp. 182-183)" rather than claiming the entire 2006 book ends in 2000.
  * Fixes B101/D60: Labels Jiangjia cleanly as "No entry in Table 5-3-2".
- Fig. 5 (`fig5_cross_case_profiles_v5_1`):
  * Fixes R14: Labels Panel A middle bar "Commune & Brigade 22.29%"; explains `Genglou*` engine-station denominator directly
    in Panel B2; and aligns left/right Y-axis zero lines (`y = 0`) at the exact same vertical height in Panel C2 (`-0.08..0.16`
    and `-3.1..6.2`, exact 1:2 negative-to-positive ratio) to eliminate dual-axis visual offset.
- Fig. 6 (`fig6_baihe_2026_nested_governance_v5_1`):
  * Fixes M10 & B072/D62: Moves the 5 smaller Qingsong Tier-2 polders (2.90 m) OUT of Jiangping's box into a parallel sibling
    Tier-2 box inside Qingsong (Tier 1); places Tier-3 Renzi Polder (2.80 m Jiangping interior stage) nested inside Tier-2A Jiangping
    (3.00 m); refines §5.1.3 ("overall dispatch; direct dispatch when needed") and §5.6.2 ("District terminates response");
    removes the p. 3 unit-anomaly `30.55` figure (noted in Note S1); and cuts diagram word count by ~45% for clean visual hierarchy.
"""

from __future__ import annotations

import csv
import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp11c"))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style

OUT_DIR = REPO_ROOT / "outputs" / "sp17d"
FIG_DIR = OUT_DIR / "figures"
FDATA_DIR = OUT_DIR / "figure_data"
SUPP_DIR = OUT_DIR / "supplementary"
for d in (OUT_DIR, FIG_DIR, FDATA_DIR, SUPP_DIR):
    d.mkdir(parents=True, exist_ok=True)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def save_fig(fig: plt.Figure, stem: str, dpi: int = 450) -> dict[str, str]:
    paths = {}
    for ext, kw in [("svg", {}), ("pdf", {}), ("png", {"dpi": dpi})]:
        p = FIG_DIR / f"{stem}.{ext}"
        fig.savefig(p, bbox_inches="tight", facecolor="white", pad_inches=0.06, **kw)
        paths[ext] = str(p.relative_to(REPO_ROOT)).replace("\\", "/")
    plt.close(fig)
    return paths


def draw_morphology_schematic(ax: plt.Axes, x: float, y: float, w: float, h: float, idx: int) -> None:
    pad = 0.8
    ix, iy, iw, ih = x + pad, y + 0.65, w - 2 * pad, h - 1.3
    ax.add_patch(mpatches.Rectangle((x, y), w, h, fc="#FBFDFF", ec="#CBD5E1", lw=0.55, ls="--" if idx == 4 else "-"))
    if idx == 0:
        ax.plot([ix, ix + iw], [iy + ih * 0.55, iy + ih * 0.42], color=PALETTE["water_edge"], lw=1.35)
        for rx, ry, rw, rh in [(0.08, 0.12, 0.28, 0.26), (0.55, 0.62, 0.30, 0.25), (0.58, 0.10, 0.25, 0.22)]:
            ax.add_patch(mpatches.Rectangle((ix + iw * rx, iy + ih * ry), iw * rw, ih * rh, fc="#DCE7D8", ec="#7A9A78", lw=0.6, ls=":"))
    elif idx == 1:
        for f in (0.05, 0.50, 0.95):
            ax.plot([ix + iw * f, ix + iw * f], [iy, iy + ih], color=PALETTE["water_edge"], lw=1.3)
        for f in (0.10, 0.55, 0.92):
            ax.plot([ix, ix + iw], [iy + ih * f, iy + ih * f], color=PALETTE["water_edge"], lw=1.1)
        for rx in (0.10, 0.55):
            for ry in (0.16, 0.60):
                ax.add_patch(mpatches.Rectangle((ix + iw * rx, iy + ih * ry), iw * 0.35, ih * 0.28, fc="#DDEAE2", ec=PALETTE["navy"], lw=0.6))
    elif idx == 2:
        ax.plot([ix, ix + iw], [iy + ih * 0.06, iy + ih * 0.06], color=PALETTE["water_edge"], lw=1.35)
        ax.plot([ix, ix + iw], [iy + ih * 0.94, iy + ih * 0.94], color=PALETTE["water_edge"], lw=1.35)
        for c in range(4):
            for r in range(3):
                cx = ix + iw * (0.06 + c * 0.23)
                cy = iy + ih * (0.15 + r * 0.25)
                ax.add_patch(mpatches.Rectangle((cx, cy), iw * 0.18, ih * 0.19, fc="#E6EFE5", ec="#52796F", lw=0.55))
    elif idx == 3:
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.06, iy + ih * 0.10), iw * 0.88, ih * 0.80, fc="#E2F0F3", ec=PALETTE["navy"], lw=1.3))
        ax.plot([ix + iw * 0.50, ix + iw * 0.50], [iy + ih * 0.12, iy + ih * 0.88], color=PALETTE["water_edge"], lw=0.9)
        ax.plot([ix + iw * 0.12, ix + iw * 0.88], [iy + ih * 0.50, iy + ih * 0.50], color=PALETTE["water_edge"], lw=0.75)
        for px, py in [(0.50, 0.90), (0.94, 0.50), (0.50, 0.10)]:
            ax.scatter([ix + iw * px], [iy + ih * py], marker="s", s=16, fc=PALETTE["terracotta"], ec=PALETTE["white"], lw=0.5, zorder=5)
    else:
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.06, iy + ih * 0.10), iw * 0.88, ih * 0.80, fc="#EDF2EE", ec=PALETTE["olive"], lw=1.2, ls="--"))
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.12, iy + ih * 0.56), iw * 0.28, ih * 0.26, fc="#CBD5E1", ec="#64748B", lw=0.45))
        ax.add_patch(mpatches.Rectangle((ix + iw * 0.60, iy + ih * 0.18), iw * 0.28, ih * 0.26, fc="#CBD5E1", ec="#64748B", lw=0.45))
        ax.add_patch(mpatches.Ellipse((ix + iw * 0.50, iy + ih * 0.50), iw * 0.34, ih * 0.34, fc=PALETTE["water_fill"], ec=PALETTE["water_edge"], lw=0.75))
        ax.annotate("", xy=(ix + iw * 0.25, iy + ih * 0.94), xytext=(ix + iw * 0.25, iy + ih * 0.78),
                    arrowprops=dict(arrowstyle="<->", color=PALETTE["teal"], lw=0.75, mutation_scale=5.5))
        ax.annotate("", xy=(ix + iw * 0.78, iy + ih * 0.06), xytext=(ix + iw * 0.78, iy + ih * 0.22),
                    arrowprops=dict(arrowstyle="<->", color=PALETTE["teal"], lw=0.75, mutation_scale=5.5))


def draw_v5_1_fig2() -> dict[str, str]:
    """Fig. 2 v5.1: Fixes M01 (1175 Yongtian Si -> Phase II), M02 (Phase I evidence scope), and M11 (Phase IV pumping denominator)."""
    apply_journal_style()
    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W * 1.18, 146.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 86)
    ax.axis("off")

    cols = [
        {
            "x": 12.0, "w": 14.0, "era": "Early Prelude", "dates": "5th c. BCE–7th c. CE",
            "sub": "Scattered marsh diking &\nEastern Wu tuntian", "gran": "Dominant trend:\nLocalized reclamation",
            "gran_fc": "#ECEFF2", "gran_tc": "#475569", "morph_cap": "Scattered field dikes",
            "wm": "• Localized marsh enclosures\n  & transport channels\n• No integrated regional\n  canal-and-polder grid",
            "wg_auth": "• Early community diking\n• Eastern Wu military-\n  agricultural tuntian (203+ CE)\n• Minimal civil water apparatus",
            "wg_fin": "• Garrisoned military &\n  agrarian labor mobilization\n• No codified basin water\n  levies or upkeep rules",
            "border": "#94A3B8", "bg_wm": "#F8FAFC", "bg_wg1": "#FAF9F6", "bg_wg2": "#FBFBF9",
        },
        {
            "x": 27.6, "w": 16.0, "era": "Phase I", "dates": "8th–early 12th c. CE",
            "sub": "Late Tang–Wuyue–\nNorthern Song (to 1127)", "gran": "Dominant trend:\nCentralized regional works",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"], "morph_cap": "Gridded tangpu blocks",
            "wm": "• State-organized trunk canals\n  & large tangpu enclosures\n• Coastal tidal sluices\n• Emerging storage tension\n  (1119 Mao Lake enclosure)",
            "wg_auth": "• Wuyue Water Office\n  (Dushui Yingtian Shi)\n• 1069 Northern Song Water\n  Conservancy Regulations",
            "wg_fin": "• Standing Wuyue dredging\n  army (Liaoqian jun) &\n  state-mobilized corvée\n• Farming inside state-built\n  canal-and-dike grid",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg1": "#FCF8F2", "bg_wg2": "#FDFBF7",
        },
        {
            "x": 45.2, "w": 16.8, "era": "Phase II", "dates": "1127–1949",
            "sub": "Southern Song–Ming–\nQing–Republican", "gran": "Dominant trend:\nLocal polder decentralization",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"], "morph_cap": "Subdivided micro-polders",
            "wm": "• Creek micro-polders suited\n  to manual waterwheels\n  (1626 edict; 2,195 in Qingpu)\n• Periodic trunk-river dredging",
            "wg_auth": "• 1175 Yongtian Si & imperial\n  inter-county trunk projects\n• 1430 reform separating dike/\n  polder chiefs from grain tax",
            "wg_fin": "• Land-proportional levies &\n  landlord-grain / tenant-labor\n  rule (yeshi dianli, 1626–1858)\n• Late Qing–Republican strain",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg1": "#FCF8F2", "bg_wg2": "#FDFBF7",
        },
        {
            "x": 63.6, "w": 17.2, "era": "Phase III (Archival Core)", "dates": "1950s–2000",
            "sub": "Post-1954 consolidation &\nmechanized pumping", "gran": "Dominant trend:\nState-led consolidation",
            "gran_fc": "#DCEAEF", "gran_tc": "#0F3D56", "morph_cap": "Consolidated joint polder",
            "wm": "• Post-1954 merging cut polder\n  counts 80–93% on staggered\n  timelines (1956–1975+)\n• Electric pump stations &\n  regional control sluice lines",
            "wg_auth": "• Municipal/county HQ dispatch\n  on regional perimeter gates\n• Divergent county vs. commune\n  station paths (1964 / 1971)\n• Six-village committee (2000)",
            "wg_fin": "• Multi-tier construction funds\n  (1976 4-source; 2000 3-tier)\n• Task-split titles & ledgers\n• Contrasting routine custody",
            "border": PALETTE["teal"], "bg_wm": "#EFF7F9", "bg_wg1": "#FBF5EA", "bg_wg2": "#FCF9F2",
        },
        {
            "x": 82.4, "w": 16.8, "era": "Phase IV", "dates": "2000s–2026*",
            "sub": "Multi-objective urban &\ncross-sector governance", "gran": "Dominant trend:\nCross-sector integration",
            "gran_fc": PALETTE["sage_light"], "gran_tc": "#2F5233", "morph_cap": "Nested urban polder",
            "wm": "• Urban/township polders: 82%\n  of polder area & 84% of pumps\n  (17,420 / 20,664 m³/s, 2020)\n• Nested triggers, water\n  exchange & 2035 targets*",
            "wg_auth": "• Post-2007 River Chief System\n  (2016 national) & 2011 Statute\n• Town territorial integration,\n  4-tier flood HQ & border rules",
            "wg_fin": "• High flood capital works vs.\n  tight town O&M & specialists\n• Contracted facility O&M\n  (e.g., 2027–28 SIP contract*)",
            "border": PALETTE["olive"], "bg_wm": "#F3F8F3", "bg_wg1": "#F8F7F2", "bg_wg2": "#FAF9F5",
        },
    ]

    ax.text(5.8, 80.6, "Dominant\nphase trend", ha="center", va="center", fontsize=6.1, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.8, 72.0, "Historical phase\n(not to scale)", ha="center", va="center", fontsize=6.1, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.8, 60.0, "Polder layout\n(schematic;\nnot to scale)", ha="center", va="center", fontsize=5.7, fontweight="bold", color=PALETTE["slate"], linespacing=1.15)

    ax.add_patch(mpatches.Rectangle((0.6, 37.8), 10.2, 15.8, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.7, 45.7, "Water\nManagement\n(WM)\n\nSpatial scale,\ninfrastructure\n& tasks",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=PALETTE["navy"], linespacing=1.16)

    ax.add_patch(mpatches.Rectangle((0.6, 20.6), 10.2, 16.0, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.7, 28.6, "Water\nGovernance\n(WG)\n\nMulti-level\nauthority &\ncoordination",
            ha="center", va="center", fontsize=5.95, fontweight="bold", color="#8A5210", linespacing=1.16)

    ax.add_patch(mpatches.Rectangle((0.6, 3.6), 10.2, 15.8, fc="#F6EFE6", ec="#9C6644", lw=0.75))
    ax.text(5.7, 11.5, "Water\nGovernance\n(WG)\n\nFinancing,\nfacilities &\nupkeep",
            ha="center", va="center", fontsize=5.95, fontweight="bold", color="#6F4518", linespacing=1.16)

    for idx, c in enumerate(cols):
        x, w = c["x"], c["w"]
        ls = "--" if idx == 4 else "-"
        ax.add_patch(mpatches.Rectangle((x, 78.0), w, 5.2, fc=c["gran_fc"], ec=c["border"], lw=0.6))
        ax.text(x + w / 2, 80.6, c["gran"], ha="center", va="center", fontsize=5.6, fontweight="bold", color=c["gran_tc"], linespacing=1.12)

        ax.add_patch(mpatches.Rectangle((x, 67.4), w, 9.6, fc=PALETTE["white"], ec=c["border"], lw=0.85))
        ax.text(x + w / 2, 75.1, c["era"], ha="center", va="center", fontsize=6.2, fontweight="bold", color=PALETTE["ink"])
        ax.text(x + w / 2, 72.7, c["dates"], ha="center", va="center", fontsize=5.35, fontweight="bold", color=c["border"])
        ax.text(x + w / 2, 69.5, c["sub"], ha="center", va="center", fontsize=5.5, color=PALETTE["slate"], linespacing=1.12)

        draw_morphology_schematic(ax, x, 55.4, w, 10.5, idx)
        ax.text(x + w / 2, 54.3, c["morph_cap"], ha="center", va="center", fontsize=5.35, style="italic", color=PALETTE["slate"])

        ax.add_patch(mpatches.Rectangle((x, 37.8), w, 15.8, fc=c["bg_wm"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 52.8, c["wm"], ha="left", va="top", fontsize=5.5, color=PALETTE["ink"], linespacing=1.22)

        ax.add_patch(mpatches.Rectangle((x, 20.6), w, 16.0, fc=c["bg_wg1"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 35.8, c["wg_auth"], ha="left", va="top", fontsize=5.5, color=PALETTE["ink"], linespacing=1.22)

        ax.add_patch(mpatches.Rectangle((x, 3.6), w, 15.8, fc=c["bg_wg2"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 18.6, c["wg_fin"], ha="left", va="top", fontsize=5.5, color=PALETTE["ink"], linespacing=1.22)

        if idx < len(cols) - 1:
            gx = x + w + 0.8
            ax.text(gx, 72.2, "//", ha="center", va="center", fontsize=7.4, fontweight="bold", color="#64748B")
            ax.annotate("", xy=(gx + 0.65, 45.7), xytext=(gx - 0.65, 45.7),
                        arrowprops=dict(arrowstyle="-|>", color=PALETTE["terracotta"] if idx == 2 else "#94A3B8", lw=1.1 if idx == 2 else 0.8))

    ax.text(
        12.0, 1.3,
        "*Contemporary documents examined through 2026; Shanghai's 2035 targets and Suzhou Industrial Park's 2027–2028 contract denote planned and contracted future horizons.\n"
        "Archival detail increases from dynastic chronicles (Prelude–Phase I) and county gazetteers (Phase II) to polder/station ledgers (Phase III) and contemporary rules/contracts (Phase IV).",
        ha="left", va="center", fontsize=5.45, color=PALETTE["slate"], linespacing=1.20,
    )
    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return save_fig(fig, "fig2_historical_evolution_v5_1")


def draw_v5_1_fig4() -> dict[str, str]:
    """Fig. 4 v5.1: Fixes M05, M06, R05, and B101/D60 for Jiangping 1999-2000 consolidation."""
    apply_journal_style()
    sp11c_fd = REPO_ROOT / "outputs" / "sp11c" / "figure_data"
    jp = json.loads((sp11c_fd / "fig4_jiangping_metrics.json").read_text(encoding="utf-8"))
    sluices = read_csv(sp11c_fd / "fig4_jiangping_village_sluices.csv")

    fig = plt.figure(figsize=(DOUBLE_COL_W, 132.0 * MM_TO_IN), dpi=450)
    gs = fig.add_gridspec(2, 1, height_ratios=[1.68, 0.82], hspace=0.26)

    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 65.0)
    ax.axis("off")

    ax.add_patch(mpatches.Rectangle((0.4, 41.2), 10.6, 9.6, fc="#F1F5F9", ec="#64748B", lw=0.65, ls="--"))
    ax.text(5.7, 46.0, "Regional\nboundary dike\n(separate)", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#475569")

    ax.add_patch(mpatches.Rectangle((0.4, 23.0), 10.6, 16.4, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.7, 31.2, "Water\nManagement\n(WM)\nPhysical &\nengineering", ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["navy"])

    ax.add_patch(mpatches.Rectangle((0.4, 2.8), 10.6, 16.4, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.7, 11.0, "Water\nGovernance\n(WG)\nPlanning, funds\n& organization", ha="center", va="center", fontsize=6.3, fontweight="bold", color="#8A5210")

    stages = [
        (12.2, 16.5, "1. Pre-1999 Dikes &\nEnd-1999 Area Baseline",
         f"End-1999 6-village profile:\n{jp['area_total_ha']:.2f} ha total (arable\n{jp['arable_area_ha']:.1f} ha; water {jp['water_surface_ha']:.1f} ha).\nPre-1999: 3 villages partial\ndikes; 3 undefended.",
         "Fragmented village dikes\n(former Renzi & Loutan\npolders); no pre-2000\ninter-village committee\nrecorded in gazetteer.",
         "#F8FAFC", "#FAF9F6", PALETTE["slate"]),
        (30.0, 16.5, "2. June–July 1999\nMeiyu Flood Shock",
         f"Meiyu rain {jp['meiyu_rain_mm']} mm\n(Zhaotun peak {jp['wl_peak_m']} m).\nFarmland flooded ~1 wk\n(~{jp['farmland_depth_cm']} cm), {jp['factories_halted']} factories halted;\n~{jp['direct_loss_wan_yuan']/100:.1f}M CNY reported loss.",
         "Zhaotun Town Gov.\nled emergency flood\nresponse; gazetteer cites\nborder-river siltation &\nunfinished regional dike.",
         PALETTE["rose_light"], "#FCF6F5", PALETTE["terracotta"]),
        (47.8, 17.6, "3. Joint-Polder Design &\nConstruction (1999–2000)",
         f"Merged Renzi & Loutan:\n15.6 km dikes, 5 pump\nstations, 3 culverts,\n{jp['new_sluices_4m_count']} new 4 m single sluices.\n20-yr drainage design:\n{jp['design_rain_24h_mm']} mm / 24 h (0.5 m pre-draw).",
         f"Town–county design.\nMain expenditure:\n{jp['funding_total_10k_cny']/100:.3f}M CNY ({jp['funding_share_city_pct']}% city /\n{jp['funding_share_county_pct']}% county / {jp['funding_share_town_pct']}% town;\ncf. 49.9/30.0/20.1% across\n2000–04 119 polders).",
         "#EFF7F9", "#FBF5EA", PALETTE["navy"]),
        (66.7, 15.8, "4. End-2000 Works &\n6-Village Committee",
         f"Main works recorded\nend-2000 (2.7 km bank\nprotection added 2001).\n2000 entry reports:\n+{jp['cash_crop_increase_ha']} ha cash crops &\n50 factories protected.",
         "Polder management\ncommittee formed by\nbeneficiary village cadres\nserving 6 villages (gate\nrules, staff & fee-sharing).",
         "#EFF7F9", "#FBF5EA", PALETTE["teal"]),
    ]

    for idx_s, (x, w, hdr, wm_txt, wg_txt, wm_bg, wg_bg, col) in enumerate(stages):
        ax.text(x + w / 2, 55.6, hdr, ha="center", va="center", fontsize=6.15, fontweight="bold", color=col, linespacing=1.12)
        ax.add_patch(mpatches.Rectangle((x, 23.0), w, 16.4, fc=wm_bg, ec=col, lw=0.75))
        ax.text(x + 0.55, 38.4, wm_txt, ha="left", va="top", fontsize=5.45, color=PALETTE["ink"], linespacing=1.20)
        ax.add_patch(mpatches.Rectangle((x, 2.8), w, 16.4, fc=wg_bg, ec=col, lw=0.75))
        ax.text(x + 0.55, 18.2, wg_txt, ha="left", va="top", fontsize=5.45, color=PALETTE["ink"], linespacing=1.19)
        if idx_s >= 1:
            ax.annotate("", xy=(x + w / 2, 22.8), xytext=(x + w / 2, 19.4),
                        arrowprops=dict(arrowstyle="<->", color=col, lw=0.85, mutation_scale=7.0))

    for i_arr, x_arr in enumerate((28.8, 46.6, 65.5)):
        ls_a = "--" if i_arr == 0 else "-"
        ax.annotate("", xy=(x_arr + 1.1, 31.2), xytext=(x_arr, 31.2),
                    arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9, ls=ls_a))
        ax.annotate("", xy=(x_arr + 1.1, 11.0), xytext=(x_arr, 11.0),
                    arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9, ls=ls_a))

    ax.add_patch(mpatches.Rectangle((47.8, 41.2), 34.7, 9.6, fc="#F8FAFC", ec="#475569", lw=0.75, ls="--"))
    ax.text(
        48.5, 50.0,
        f"Separate regional project (outside 7.446M CNY budget):\nQingkun Boundary Dike ({jp['qingkun_dike_km']} km)",
        ha="left", va="top", fontsize=5.45, fontweight="bold", color="#334155", linespacing=1.15,
    )
    ax.text(
        48.5, 45.1,
        f"Zhaotun Town completed Jiangsu–Shanghai regional control dike\n({jp['qingkun_earthwork_10k_m3']*10000:,} m³ earthwork; 14.87 ha occupied; >0.{jp['qingkun_investment_gt_10k_cny']}M CNY).",
        ha="left", va="top", fontsize=5.25, color=PALETTE["slate"], linespacing=1.15,
    )

    ax.plot([83.8, 83.8], [2.2, 51.6], color="#64748B", lw=1.2, ls=":")
    ax.add_patch(mpatches.Rectangle((84.7, 2.8), 14.8, 36.6, fc="#F8FAFC", ec="#94A3B8", lw=0.7, ls=":"))
    ax.text(92.1, 55.6, "Entry Scope\n(pp. 182–183)", ha="center", va="center", fontsize=6.15, fontweight="bold", color="#475569")
    ax.text(
        92.1, 21.1,
        "Cited Jiangping entry\ncovers 1999–2000 works\n(+2001 bank protection).\n\nSubsequent gate/pump\ndispatch logs and\ninter-village fee\nsettlements are not\nincluded in entry.",
        ha="center", va="center", fontsize=5.55, color="#334155", linespacing=1.22,
    )

    ax.text(0.4, 63.8, "A", fontsize=9.5, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")
    ax.text(3.2, 63.5, "Event-level WM–WG reconstruction for Jiangping Joint Polder, Zhaotun Town, Qingpu (1999–2000)",
            fontsize=8.0, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")

    ax_b = fig.add_subplot(gs[1, 0])
    villages = [r["village_en"] for r in sluices]
    pre_status = [r["pre2000_protection"] for r in sluices]
    x_v = np.arange(len(villages))
    w_bar = 0.34

    first_pre, first_new_undef, first_new_part = True, True, True
    for i, r in enumerate(sluices):
        st = r["pre2000_protection"]
        rs = r["register_status"]
        if rs == "unlisted_in_table_5_3_2":
            ax_b.add_patch(mpatches.Rectangle((i - 0.36, 0.04), 0.72, 1.05, fc="#F8FAFC", ec="#64748B", lw=0.85, ls="--"))
            ax_b.text(i, 0.56, "No entry in\nTable 5-3-2", ha="center", va="center",
                      fontsize=5.65, color="#475569", fontweight="bold", linespacing=1.15)
            continue

        ov = int(r["pre2000_4m_sluices"])
        nv = int(r["new_4m_sluices_2000"])
        if ov > 0:
            lbl = "Listed pre-2000 4 m sluices (1988–1994; total = 4)" if first_pre else None
            first_pre = False
            ax_b.bar(i - w_bar / 2, ov, width=w_bar, color=PALETTE["gray_mid"], label=lbl)
            ax_b.text(i - w_bar / 2, ov + 0.08, str(ov), ha="center", va="bottom", fontsize=6.6, color="#475569", fontweight="bold")
        if nv > 0:
            is_u = st == "Undefended"
            col = PALETTE["teal"] if is_u else PALETTE["navy"]
            if is_u and first_new_undef:
                lbl = "New 2000 4 m sluices — previously undefended village"
                first_new_undef = False
            elif (not is_u) and first_new_part:
                lbl = "New 2000 4 m sluices — partially diked village (total new = 8)"
                first_new_part = False
            else:
                lbl = None
            ax_b.bar(i + w_bar / 2, nv, width=w_bar, color=col, label=lbl)
            ax_b.text(i + w_bar / 2, nv + 0.08, str(nv), ha="center", va="bottom", fontsize=6.8, color=col, fontweight="bold")
        elif rs == "listed_pre2000_only":
            ax_b.text(i + w_bar / 2, 0.14, "0 new\nlisted", ha="center", va="bottom", fontsize=5.5, color=PALETTE["slate"], style="italic")

    ax_b.set_xticks(x_v)
    ax_b.set_xticklabels([f"{v}\n({'undefended' if s=='Undefended' else 'partial old'})" for v, s in zip(villages, pre_status)], fontsize=6.35)
    ax_b.set_ylim(0, 3.85)
    ax_b.set_yticks([0, 1, 2, 3])
    ax_b.set_ylabel("4 m single sluices (count)", fontsize=7.3)
    ax_b.set_title("Schematic village distribution of 4 m single sluices (not to geographic scale)",
                   fontsize=7.5, fontweight="bold", pad=5)
    ax_b.legend(loc="upper right", fontsize=5.85, frameon=True, facecolor=PALETTE["white"], edgecolor=PALETTE["border"])
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="y", alpha=0.45)
    add_panel_label(ax_b, "B", x=-0.08, y=1.06)

    plt.subplots_adjust(left=0.07, right=0.985, top=0.97, bottom=0.09)
    return save_fig(fig, "fig4_jiangping_event_v5_1")


def draw_v5_1_fig5(zhoushi_panel: list[dict]) -> dict[str, str]:
    """Fig. 5 v5.1: Fixes R14 (Commune & Brigade label, Genglou* asterisk note, and exact dual-axis y=0 alignment in Panel C2)."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 9.1,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.3,
        "ytick.labelsize": 7.3,
    })

    fig = plt.figure(figsize=(13.5, 6.8))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.0, 1.18, 1.36], height_ratios=[1.0, 1.0], wspace=0.33, hspace=0.45)

    axA = fig.add_subplot(gs[:, 0])
    cases = ["Shengxi North\n(1976, 5,000 mu,\nJiangsu)", "Jiangping Main\n(2000, 746.93 ha,\nShanghai)"]
    x = np.arange(2)
    w = 0.58
    axA.bar(0, 31.44, w, color="#2b6cb0", label="Public fiscal (County / Municipal / Town)")
    axA.bar(0, 22.29, w, bottom=31.44, color="#d97706", label="Commune & Brigade")
    axA.bar(0, 32.25, w, bottom=53.73, color="#f59e0b", label="Production Team")
    axA.bar(0, 14.02, w, bottom=85.98, color="#fcd34d", label="Member Self-Financing")

    axA.bar(1, 50.0, w, color="#1e40af")
    axA.bar(1, 30.0, w, bottom=50.0, color="#2b6cb0")
    axA.bar(1, 20.0, w, bottom=80.0, color="#60a5fa")

    axA.text(0, 15.7, "County\n31.44%", ha="center", va="center", color="white", fontsize=7.1, fontweight="bold")
    axA.text(0, 42.6, "Commune &\nBrigade\n22.29%", ha="center", va="center", color="white", fontsize=6.3, fontweight="bold", linespacing=1.08)
    axA.text(0, 69.8, "Team\n32.25%", ha="center", va="center", color="#1f2937", fontsize=7.0, fontweight="bold")
    axA.text(0, 93.0, "Member\n14.02%", ha="center", va="center", color="#1f2937", fontsize=6.3, fontweight="bold", linespacing=1.05)

    axA.text(1, 25.0, "Municipal\n50.0%", ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    axA.text(1, 65.0, "County\n30.0%", ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    axA.text(1, 90.0, "Town\n20.0%", ha="center", va="center", color="#1e3a8a", fontsize=7.3, fontweight="bold")

    axA.text(0, 102.5, "0.357M CNY cash\n(+214,000 labor units)", ha="center", va="bottom", fontsize=6.4, fontweight="bold", color="#2d3748")
    axA.text(1, 102.5, "7.446M CNY cash\n(excl. Qingkun dike)", ha="center", va="bottom", fontsize=6.4, fontweight="bold", color="#2d3748")

    axA.set_xticks(x)
    axA.set_xticklabels(cases, fontsize=7.3)
    axA.set_xlim(-0.62, 1.62)
    axA.set_ylim(0, 118)
    axA.set_ylabel("Share of Project Cash Expenditure (%)")
    axA.set_title("A. Project Construction Cash Shares\n(Non-Monetized Labor Shown Separately)", loc="left")
    axA.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=6.9)

    axB1 = fig.add_subplot(gs[0, 1])
    polders = ["Miaojing\n(Zhoushi)", "Genglou\n(Zhoushi)", "Shengxi\n(Shengpu)"]
    pd_st = np.array([1, 2, 0])
    du_st = np.array([7, 4, 1])
    pd_co = np.array([0, 0, 3])
    du_co = np.array([0, 1, 1])
    pi_st = np.array([1, 0, 1])
    pi_co = np.array([6, 0, 2])

    y_pos = np.arange(3)
    h = 0.34
    axB1.barh(y_pos + h / 2, pd_st, h, color="#1e3a8a", label="State: Pure drainage")
    axB1.barh(y_pos + h / 2, du_st, h, left=pd_st, color="#3b82f6", label="State: Dual (drain+irr)")
    axB1.barh(y_pos + h / 2, pd_co, h, left=pd_st + du_st, color="#b45309", label="Collective: Pure drainage")
    axB1.barh(y_pos + h / 2, du_co, h, left=pd_st + du_st + pd_co, color="#f59e0b", label="Collective: Dual")
    axB1.barh(y_pos - h / 2, pi_st, h, color="#93c5fd", edgecolor="#1e3a8a", hatch="///", label="State: Pure irrigation")
    axB1.barh(y_pos - h / 2, pi_co, h, left=pi_st, color="#fde68a", edgecolor="#b45309", hatch="///", label="Collective: Pure irrigation")

    for i, (dr_s, dr_t, ir_s, ir_t) in enumerate([(8, 8, 1, 7), (6, 7, 0, 0), (1, 5, 1, 3)]):
        axB1.text(dr_t + 0.18, y_pos[i] + h / 2, f"Drain-cap: {dr_s}/{dr_t} state", va="center", fontsize=6.9, fontweight="bold", color="#1e3a8a")
        lbl_ir = f"Pure-irr: {ir_t-ir_s}/{ir_t} coll." if ir_t > 0 else "Pure-irr: 0"
        axB1.text(ir_t + 0.18, y_pos[i] - h / 2, lbl_ir, va="center", fontsize=6.7, color="#6b7280")

    axB1.set_yticks(y_pos)
    axB1.set_yticklabels(polders, fontsize=7.6)
    axB1.set_xlim(0, 16.0)
    axB1.set_ylim(-0.6, 3.7)
    axB1.set_xlabel("Active Station Count (1999 registry)")
    axB1.set_title("B1. 1999 Registered Stations by Function", loc="left")
    axB1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), frameon=True, facecolor="white", framealpha=0.95, fontsize=5.7, ncol=2, columnspacing=0.8, handletextpad=0.4)

    axB2 = fig.add_subplot(gs[1, 1])
    xB = np.arange(3)
    count_state_pct = [100.0, 85.7, 20.0]
    kw_state_pct = [100.0, 88.0, 33.2]
    axB2.bar(xB - 0.19, count_state_pct, 0.34, color="#2563eb", label="State % of drainage-capable COUNT")
    axB2.bar(xB + 0.19, kw_state_pct, 0.34, color="#0d9488", label="State % of known electric POWER (kW)")
    for i, (c_v, k_v) in enumerate(zip(count_state_pct, kw_state_pct)):
        axB2.text(i - 0.19, c_v + 2.5, f"{c_v:.0f}%" if c_v == 100 else f"{c_v:.1f}%", ha="center", fontsize=6.9, color="#1e40af", fontweight="bold")
        axB2.text(i + 0.19, k_v + 2.5, f"{k_v:.0f}%" if k_v == 100 else f"{k_v:.1f}%", ha="center", fontsize=6.9, color="#0f766e", fontweight="bold")
    axB2.annotate("Shengxi (1999 registry):\nYuejin (built 1959, state)\n= 1/5 count (20.0%) &\n140/422 kW (33.2% kW)",
                  xy=(2.19, 38.0), xytext=(2.16, 88), ha="center",
                  arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0),
                  fontsize=5.65, bbox=dict(boxstyle="round,pad=0.25", fc="#f0fdfa", ec="#0d9488", lw=0.8))
    axB2.text(-0.48, 118.5, "*Genglou: 1 engine station (37 hp) in count; kW % over 250 kW electric",
              fontsize=5.45, color="#475569", style="italic")
    axB2.set_xlim(-0.55, 2.98)
    axB2.set_xticks(xB)
    axB2.set_xticklabels(["Miaojing\n(345 kW)", "Genglou*\n(250 kW+37hp)", "Shengxi\n(422 kW)"], fontsize=7.2)
    axB2.set_ylim(0, 127)
    axB2.set_ylabel("State-Registered Share (%)")
    axB2.set_title("B2. Station Count Share vs. Electric Power Share", loc="left")
    axB2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, fontsize=6.5)

    yrs = [int(r["year"]) for r in zhoushi_panel]
    gl_i = [float(r["genglou_irr_cny_mu"]) for r in zhoushi_panel]
    mj_i = [float(r["miaojing_irr_cny_mu"]) for r in zhoushi_panel]
    gl_d = [float(r["genglou_drn_cny_mu"]) for r in zhoushi_panel]
    mj_d = [float(r["miaojing_drn_cny_mu"]) for r in zhoushi_panel]
    irr_diff = [float(r["irr_cost_diff_gl_minus_mj"]) for r in zhoushi_panel]
    kwh_diff = [float(r["elec_diff_gl_minus_mj_kwh_mu"]) for r in zhoushi_panel]

    axC1 = fig.add_subplot(gs[0, 2])
    axC1.axvspan(1989.5, 1995.5, color="#fef9c3", alpha=0.5, label="1990–95: +0.03 CNY/mu spread")
    axC1.axvspan(1995.5, 1999.4, color="#fee2e2", alpha=0.45, label="1996–99: 0.00 CNY/mu spread")
    axC1.plot(yrs, gl_i, "-o", color="#1e3a8a", mfc="none", ms=6.0, lw=1.55, label="Genglou station irr.")
    axC1.plot(yrs, mj_i, "--s", color="#0d9488", ms=3.9, lw=1.35, label="Miaojing station irr.")
    axC1.plot(yrs, gl_d, ":^", color="#b45309", ms=4.4, lw=1.2, label="Genglou polder drn.")
    axC1.plot(yrs, mj_d, ":v", color="#d97706", ms=4.4, lw=1.2, label="Miaojing polder drn.")
    axC1.set_ylabel("Nominal Unit Cost (CNY/mu)")
    axC1.set_ylim(1.5, 31.5)
    axC1.set_title("C1. Zhoushi Dual-Scale Costs (1989–1999)\n(Coexisted w/ town station contracting)", loc="left", fontsize=8.3)
    axC1.set_xticks(yrs[::2])
    axC1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95, fontsize=5.8, ncol=2)

    # Panel C2: Exact dual-axis zero-line alignment (ymin:ymax = -1:2 on both axes -> y=0 coincides identically!)
    axC2 = fig.add_subplot(gs[1, 2])
    axC2_r = axC2.twinx()
    axC2_r.spines["top"].set_visible(False)
    axC2.axhline(0, color="#64748b", lw=0.9, ls="--", zorder=2)
    axC2_r.bar(yrs, kwh_diff, width=0.52, color="#93c5fd", alpha=0.72, edgecolor="#2563eb", lw=0.7, label="Irrigation electricity diff (GL - MJ, kWh/mu)")
    axC2.plot(yrs, irr_diff, "-D", color="#dc2626", ms=4.6, lw=1.75, zorder=5, label="Nominal irr. cost diff (GL - MJ, CNY/mu)")

    axC2.annotate("+0.12", (1989, 0.12), textcoords="offset points", xytext=(3, 5), ha="center", fontsize=6.7, color="#991b1b", fontweight="bold")
    axC2.annotate("+0.03 (6 yrs)", (1992.5, 0.03), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=6.5, color="#991b1b", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    axC2.annotate("0.00 (4 yrs)", (1997.5, 0.00), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=6.5, color="#991b1b", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    axC2_r.annotate("+4.63\nkWh/mu", (1999, 4.63), textcoords="offset points", xytext=(-11, 3), ha="center", fontsize=6.4, color="#1d4ed8", fontweight="bold")

    axC2.set_ylim(-0.08, 0.16)
    axC2_r.set_ylim(-3.1, 6.2)
    axC2.set_yticks([-0.06, 0.00, 0.06, 0.12])
    axC2_r.set_yticks([-3, 0, 3, 6])
    axC2.set_ylabel("Nominal Cost Diff (CNY/mu)", color="#b91c1c")
    axC2_r.set_ylabel("Electricity Diff (kWh/mu)", color="#1d4ed8")
    axC2.set_xticks(yrs[::2])
    axC2.set_title("C2. Cost Convergence vs. Electricity Spread (Aligned Zero)", loc="left", fontsize=8.3)

    h1, l1 = axC2.get_legend_handles_labels()
    h2, l2 = axC2_r.get_legend_handles_labels()
    axC2.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=1, frameon=False, fontsize=6.5)
    return save_fig(fig, "fig5_cross_case_profiles_v5_1")


def draw_v5_1_fig6_baihe() -> dict[str, str]:
    """Fig. 6 v5.1: Fixes M10 (parallel Tier-2 geometry: 5 smaller Tier-2 polders outside Jiangping box, inside Qingsong;
    exact §5.1.3 & §5.6.2 authority; omits p.3 unit-anomaly 30.55) and B072/D62 (low text density, high visual clarity).
    """
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(12.4, 5.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")

    def box(x, y, w, h, fc, ec, title, lines, ls="-", lw=1.4, title_color="#1a202c", line_step=2.55, title_fs=8.4, body_fs=7.2):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.45,rounding_size=0.9",
                           facecolor=fc, edgecolor=ec, linestyle=ls, linewidth=lw)
        ax.add_patch(p)
        ax.text(x + 1.1, y + h - 2.3, title, fontsize=title_fs, fontweight="bold", color=title_color)
        for idx, ln in enumerate(lines):
            ax.text(x + 1.1, y + h - 5.1 - idx * line_step, ln, fontsize=body_fs, color="#2d3748")

    # Left Outer Envelope: TIER 1 Qingsong Regional Control Zone
    box(1.2, 2.0, 57.2, 46.0, "#eef5fb", "#2b6cb0",
        "TIER 1: Qingsong Regional Control Zone (Outer Perimeter)",
        ["• Wusong River perimeter: 2 district-managed + 16 town-managed control pump-gates"],
        lw=1.6, title_color="#1e4e8c")

    # Parallel Tier-2 Box A: Jiangping Polder (with Tier-3 Renzi nested inside!)
    box(3.0, 15.8, 53.6, 23.6, "#dcebf7", "#2c5282",
        "TIER 2: Jiangping Polder (11,486 mu)  [Pre-Drawdown: 3.00 m]",
        ["• Largest secondary polder in Baihe; pumps start pre-drawdown at 3.00 m (§4.4.2)"],
        lw=1.4, title_color="#1a365d")

    # Nested Tier-3 Box inside Jiangping
    box(5.0, 17.4, 49.6, 13.8, "#fef5e7", "#c05621",
        "TIER 3: Renzi Polder (Nested in Jiangping)  [Pump Start: 2.80 m]",
        ["• Low-lying pocket across Jiangnan & Taiping villages (2.9–3.2 m elevation)",
         "• Prescribed rule (§4.4.2): Start pumps when Jiangping interior water reaches 2.80 m",
         "• Below Tier-1/Tier-2 scope of Shanghai's 2023 municipal technical guidelines"],
        lw=1.5, title_color="#9c4221", line_step=2.55, title_fs=8.1, body_fs=7.0)

    # Parallel Tier-2 Box B (OUTSIDE Jiangping, INSIDE Qingsong!): 5 Smaller Secondary Polders
    box(3.0, 3.6, 53.6, 10.2, "#e2eef8", "#2c5282",
        "TIER 2 (Parallel): 5 Smaller Qingsong Polders  [Pre-Drawdown: 2.90 m]",
        ["• Hongqi, Caijiabang, Xugou, Weilou & Zhoujing: tighter channel storage (§4.4.2)"],
        ls="--", lw=1.25, title_color="#1a365d", title_fs=8.1, body_fs=7.05)

    # Right Top: Prescribed Four-Tier Command & Budget
    box(61.4, 21.8, 37.4, 26.2, "#f8fafc", "#2b6cb0",
        "Four-Tier Command & Budget (2026 Plan)",
        ["• Municipal / District: Alerts (§5.6.1); District",
         "  terminates emergency response (§5.6.2)",
         "• Town Flood HQ: Overall dispatch; direct dispatch",
         "  when needed (§5.1.3); town budget funds routine",
         "  command & digital monitoring (§7.2.2)",
         "• Town Urban Construction Ctr.: Stage monitoring",
         "  (2.8 / 3.0 / 3.2 m) & drainage guidance (§3.2)",
         "• Frontline: Pro dike upkeep + village defense (§4.4.1)"],
        lw=1.4, title_color="#1a365d", line_step=2.45, title_fs=8.3, body_fs=7.05)

    # Right Bottom: Cross-Provincial & Outer-Zone Rules
    box(61.4, 2.0, 37.4, 17.6, "#f0fff4", "#2f855a",
        "Cross-Border & Outer-Zone Rules (§4.4.2)",
        ["• Cross-provincial enclave rule: 2 Baihe Tier-2",
         "  polders inside Jiangsu's Huaqiao Grand Polder",
         "  operated by Jiangsu under bilateral agreement",
         "• Outer-zone gate rule: Zhupu Polder (268 mu)",
         "  closes sluices when Dongdaying station pumps"],
        lw=1.35, title_color="#22543d", line_step=2.45, title_fs=8.3, body_fs=7.05)

    ax.annotate("", xy=(58.7, 36.0), xytext=(61.1, 36.0), arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.annotate("", xy=(56.9, 27.5), xytext=(61.1, 31.0), arrowprops=dict(arrowstyle="->", color="#2c5282", lw=1.2, ls="--"))
    ax.annotate("", xy=(58.7, 10.8), xytext=(61.1, 10.8), arrowprops=dict(arrowstyle="<->", color="#2f855a", lw=1.3))
    return save_fig(fig, "fig6_baihe_2026_nested_governance_v5_1")


def build_contact_sheet(ordered_pngs: list[tuple[str, Path]], out_path: Path) -> None:
    fig, axes = plt.subplots(4, 2, figsize=(14, 15), dpi=200)
    axes_flat = axes.flatten()
    for ax in axes_flat[len(ordered_pngs):]:
        ax.axis("off")
    for ax, (title, p) in zip(axes_flat, ordered_pngs):
        img = Image.open(p)
        ax.imshow(img)
        ax.set_title(title, fontsize=9.5, fontweight="bold", loc="left", pad=4)
        ax.axis("off")
    plt.tight_layout(pad=0.8)
    fig.savefig(out_path, dpi=200, facecolor="white")
    plt.close(fig)


def build_supplementary_v5_1() -> None:
    """Build updated Supplementary Materials package for Manuscript v5.1 (implementing M10, M16, R08, R13, O01)."""
    sp17b_supp = REPO_ROOT / "outputs" / "sp17b" / "supplementary"
    for fn, dst_fn in [
        ("Table_S1_source_catalog_v5.csv", "Table_S1_source_catalog_v5_1.csv"),
        ("Table_S3_wm_wg_paired_relations_v5.csv", "Table_S3_wm_wg_paired_relations_v5_1.csv"),
        ("Table_S4a_stations_1999_inventory_v5.csv", "Table_S4a_stations_1999_inventory_v5_1.csv"),
        ("Table_S4b_zhoushi_1989_1999_cost_electricity_v5.csv", "Table_S4b_zhoushi_1989_1999_cost_electricity_v5_1.csv"),
    ]:
        shutil.copy2(sp17b_supp / fn, SUPP_DIR / dst_fn)

    # Update Table S2 Shanghai & Qingpu notes with O01 (0.1 m³/s zonal display sum note) and M05 (waterlogging-drainage standard)
    s2_rows = read_csv(sp17b_supp / "Table_S2_regional_engineering_profiles_v5.csv")
    for r in s2_rows:
        if "Qingpu County" in r["spatial_tier_and_jurisdiction"]:
            r["pumping_and_water_surface_indicators"] = (
                "End-2000: 480 sluice gates; 284 pumping stations (382 units, 422.55 m3/s); 18/145 polders at <=5-yr "
                "waterlogging-drainage standard. 2000-2004 completed upgrading across 119 polders: 74.70 million CNY "
                "(37.30M municipal [49.93%], 22.41M district [30.00%], 14.99M town [20.07%])."
            )
        if "Shanghai Municipality" in r["spatial_tier_and_jurisdiction"]:
            r["scope_and_definition_notes"] = (
                "48 basin-survey macro units and 302/304 municipal polders reflect distinct administrative/control definitions "
                "(Shanghai municipal plan includes all 11 city water-control zones incl. Chongming Island; summing displayed "
                "zonal existing pump capacities yields 2,983.5 vs. printed total 2,983.4 m3/s due to rounding; 2035 figures are planning targets)."
            )
    write_csv(SUPP_DIR / "Table_S2_regional_engineering_profiles_v5_1.csv", list(s2_rows[0].keys()), s2_rows)

    supp_md = """# Supplementary Materials for Manuscript v5.1

**Title:** *Water Management and Governance in the Evolving Polder Systems of the Taihu Basin: Implications for Integrated Water Resources Management*  
**Accompanying Manuscript:** `docs/MANUSCRIPT_v5.1_EN.md`  
**Supplementary Data Directory:** `outputs/sp17d/supplementary/`  
**Supplementary Figures Directory:** `outputs/sp17d/figures/`

---

## Supplementary Note S1: Archival Provenance, Verification Scope, and Preserved Source Notes

1. **Primary-Source Verification Scope (`M16`):**
   - **Formal Author-Verified Source Packages (12 Packages: `VPK_01–07` and `NVPK_01–05`):** Core statistical tables and primary institutional clauses across *Qingpu Water Conservancy Gazetteer* (2006, pp. 166–168, 182–183, 190–191, 231, 303–304), *Songjiang County Water Conservancy Gazetteer* (1993, colophon and p. 4), *Zhoushi Town Gazetteer* (Tang & Chen, 2002, pp. 149–151, 154–155), the official digital editions of *Shengpu Town Gazetteer* and *Xietang Town Gazetteer* (Suzhou Industrial Park Archives Management Center, posted February 2021), Cui and Sun (2022, pp. 66–67), the 38-page official PDF of *Special Overall Emergency Plan for Flood and Typhoon Control of Baihe Town* (*Qingbai Fu [2026] No. 15*), and Suzhou Industrial Park's December 2026 Lot B procurement schedule and contract were verified directly by the authors against original page scans and official full texts.
   - **Additional Cross-Checked Gazetteer and Policy Records:** Pre-modern historical passages in *Qingpu County Water Conservancy Gazetteer* (1986, pp. 1, 7, 63–65) and *Songjiang County Water Conservancy Gazetteer* (1993, pp. 6, 56–57, including 1069 Northern Song water regulations and the 1175 Southern Song *Yongtian Si* office at Pingjiang) alongside contemporary national/municipal texts (State Council Decree No. 604 [2011], Shanghai Municipal Water Authority [2023, 2024], Xibei [2022, 2024], Xiuzhou [2024], Wujiang [2025], SIP [2025]) were cross-checked against scanned pages and official publications during manuscript compilation. Relational rows in `Table S3` carry programmatic and single-researcher review status (`agent_checked`); independent dual-human coding was not conducted.
2. **Preserved Internal Source Discrepancies and Scope Notes:**
   - **Qingpu Table 5-1 Dike Total (*Qingpu Water Conservancy Gazetteer*, 2006, pp. 166–167):** Summing the 21 township dike entries (`912.0 km`) and subtracting Footnote 1's Shangta first-line lake dike (`61.6 km`) closes exactly to the printed polder-dike total (`850.4 km`). In the Jiangping entry (pp. 182–183), main consolidation works and six-village committee responsibilities are recorded through end-2000, with `2.7 km` of bank protection noted as implemented in `2001`.
   - **Shengxi Center River Length & 1999 Station Sums (*Shengpu Town Gazetteer*, 2021):** Center River length is printed as `2.32 km` in the Shengxi polder entry versus `3.23 km` in the river-dredging entry. Summing individual active station rows in Table 2-3-2 yields `513 kW / 10.49 m³/s` across all 8 active stations (`422 kW / 9.15 m³/s` across the 5 drainage-capable stations), compared with `511 kW / 10.04 m³/s` in summary Table 2-3-1.
   - **Zhoushi 1989–1999 Irrigated-Area Shift, Registry Carry-Forward & p. 155 Header (*Zhoushi Town Gazetteer*, pp. 149–150, 155):** In the 1989–1999 cost panel (`Table S4b`), Miaojing Station's reported irrigated area shifted from `1,259 mu` (1995) to `607 mu` (1996) and `528 mu` (1999) following construction of five village small electric stations in 1994–1996 (`831 mu`), which affects per-*mu* electricity denominators alongside identical 1996–1999 printed nominal irrigation unit costs (`19.30–25.00 CNY/mu`). Irrigated areas in the 1999 fixed-station registry (`1,248` and `607 mu`) match the `1996` panel column. On p. 155, cumulative 1949–1999 monetary totals (`1,173.34 wan CNY = 11.73 million CNY`; state subsidy `493.50 wan CNY = 4.94 million CNY`, `42.1%`) close arithmetically, whereas the earthwork column header prints `立方米` above `1,149.77`, reflecting an omitted `万` (`10,000 m³`) prefix.
   - **Shanghai 2023–2035 Plan Zonal Display Sum & Basin-Survey Ratio Notes:** In `Liu & Cai (2023, pp. 20–21)`, urban/township polder area (`14,689` of `17,717 km²`, raw ratio `82.91%`) is source-reported as `82%`, while urban/township drainage capacity (`17,420` of `20,664 m³/s`) is `84%`. In *Shanghai Polder Plan (2023–2035)* Table 3.1-2, summing displayed existing pumping capacities across the 11 administrative water-control zones (including Chongming Island) yields `2,983.5 m³/s` versus the printed municipal total `2,983.4 m³/s` due to single-decimal rounding.
   - **Baihe 2026 Tier-2 Count, Flow Unit & Multi-Document Area Notes (*Qingbai Fu [2026] No. 15*):** Section 2.3.1 states `8` secondary polders (`7` inside Qingsong + `1` outside) and prints total town pump-gate flow (`30.55`) with the apparent unit typographical error `"立方米/米"` (for `m³/s`), whereas Section 4.4.2 lists `9` secondary polders (`6` Qingsong polders + `2` Huaqiao-enclosed polders operated by Jiangsu + `1` outer-zone Zhupu Polder). Across four documents—end-1999 six-village baseline (`746.93 ha`), superseded 2022 Baihe plan (`11,204 mu`; portal links no longer publicly accessible online, `M03` in `Table S1`), 2023 Qingpu planning opinion (`7.82 km²`), and 2026 Baihe plan (`11,486 mu` / `765.73 ha`)—recurring polder names serve as locational tracking anchors rather than proof of unchanged surveyed polygons. Similarly, *Qingpu Water Affairs Gazetteer (2001–2020)* (`H05` in `Table S1`, published in print December 2025) is not publicly accessible in digital full text.
3. **Unit and Relational Pairing Conventions:** Historical monetary sums are reported in nominal Chinese yuan (`1 million CNY = 100 wan CNY`). In `Table S3`, `34` documentary excerpts pair bounded hydraulic objects/tasks (`WM`) with institutional arrangements (`WG`) only where object, task, and period align (`25` core relations: `16` explicit, `5` bounded-scope upper-tier, `4` candidate; expanding to `37` paired rows and `18` single-sided contextual rows = `55` rows).

---

## Index of Formal Supplementary Figure and Tables (`v5.1`)

| Item | File Name (`outputs/sp17d/`) | Description |
| :--- | :--- | :--- |
| **Fig. S1** | `figures/figS1_external_hydrodynamic_model_v5_1.{svg,pdf,png}` | Simulated rise in peak daily-mean water level (+4 to +35 cm across 9 gauges) under the overall 1997–2020 polder expansion scenario (reproduced from Liu & Cai, 2023, p. 21, Table 1). |
| **Table S1** | `supplementary/Table_S1_source_catalog_v5_1.csv` | Source catalog of 24 local gazetteers, statutes, plans, emergency plans, procurement records, and surveys with access status notes. |
| **Table S2** | `supplementary/Table_S2_regional_engineering_profiles_v5_1.csv` | Source-separated multi-scale regional engineering statistics across basin surveys, external model scenarios, county/town gazetteers, and Shanghai 2035 planning targets. |
| **Table S3** | `supplementary/Table_S3_wm_wg_paired_relations_v5_1.csv` | Structured WM–WG paired relational dataset (25 core relations / 55 expanded rows) preserving spatial-temporal bounds and link status. |
| **Table S4a** | `supplementary/Table_S4a_stations_1999_inventory_v5_1.csv` | Station-level 1999 registry across Miaojing, Genglou, and Shengxi joint polders (30 active + 1 retired station). |
| **Table S4b** | `supplementary/Table_S4b_zhoushi_1989_1999_cost_electricity_v5_1.csv` | Annual 1989–1999 Zhoushi dual-scale nominal irrigation/drainage unit-cost and station electricity-consumption panel. |
"""
    (REPO_ROOT / "docs" / "SP-17D_SUPPLEMENTARY_MATERIALS_v5_1.md").write_text(supp_md, encoding="utf-8")


def main() -> None:
    sp17b_figs = REPO_ROOT / "outputs" / "sp17b" / "figures"
    zhoushi_panel = read_csv(REPO_ROOT / "outputs" / "sp17b" / "supplementary" / "Table_S4b_zhoushi_1989_1999_cost_electricity_v5.csv")

    fig_paths: dict[str, dict[str, str]] = {}
    for src_stem, dst_stem in [
        ("fig1_study_area_v5", "fig1_study_area_v5_1"),
        ("fig3_regional_transformation_v5", "fig3_regional_transformation_v5_1"),
        ("figS1_external_hydrodynamic_model_v5", "figS1_external_hydrodynamic_model_v5_1"),
    ]:
        paths = {}
        for ext in ("svg", "pdf", "png"):
            dst = FIG_DIR / f"{dst_stem}.{ext}"
            shutil.copy2(sp17b_figs / f"{src_stem}.{ext}", dst)
            paths[ext] = str(dst.relative_to(REPO_ROOT)).replace("\\", "/")
        fig_paths[dst_stem] = paths

    for csv_f in (REPO_ROOT / "outputs" / "sp17b" / "figure_data").glob("*.csv"):
        shutil.copy2(csv_f, FDATA_DIR / csv_f.name)

    fig_paths["fig2_historical_evolution_v5_1"] = draw_v5_1_fig2()
    fig_paths["fig4_jiangping_event_v5_1"] = draw_v5_1_fig4()
    fig_paths["fig5_cross_case_profiles_v5_1"] = draw_v5_1_fig5(zhoushi_panel)
    fig_paths["fig6_baihe_2026_nested_governance_v5_1"] = draw_v5_1_fig6_baihe()

    build_supplementary_v5_1()

    ordered = [
        ("Fig. 1 (Main Text)", FIG_DIR / "fig1_study_area_v5_1.png"),
        ("Fig. 2 (Main Text — v5.1 Calibrated)", FIG_DIR / "fig2_historical_evolution_v5_1.png"),
        ("Fig. 3 (Main Text)", FIG_DIR / "fig3_regional_transformation_v5_1.png"),
        ("Fig. 4 (Main Text — v5.1 Calibrated)", FIG_DIR / "fig4_jiangping_event_v5_1.png"),
        ("Fig. 5 (Main Text — v5.1 Zero-Aligned)", FIG_DIR / "fig5_cross_case_profiles_v5_1.png"),
        ("Fig. 6 (Main Text — v5.1 Parallel Tier-2 & Low-Density)", FIG_DIR / "fig6_baihe_2026_nested_governance_v5_1.png"),
        ("Fig. S1 (Supplementary)", FIG_DIR / "figS1_external_hydrodynamic_model_v5_1.png"),
    ]
    build_contact_sheet(ordered, FIG_DIR / "sp17d_figure_contact_sheet.png")

    manifest_rows = []
    for stem, pdict in fig_paths.items():
        manifest_rows.append({
            "figure_stem": stem,
            "svg_path": pdict["svg"],
            "pdf_path": pdict["pdf"],
            "png_path": pdict["png"],
        })
    write_csv(OUT_DIR / "sp17d_figure_data_manifest.csv", ["figure_stem", "svg_path", "pdf_path", "png_path"], manifest_rows)
    print(json.dumps({"v5_1_figures_built": len(fig_paths)}, indent=2))


if __name__ == "__main__":
    main()
