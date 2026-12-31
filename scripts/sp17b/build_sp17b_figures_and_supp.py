#!/usr/bin/env python3
"""
SP-17B Synchronized Manuscript v5 Figures (Figs. 1-6 + Fig. S1) and Streamlined Supplementary Materials (S1-S4b).

Implements Research Lead Rulings D10-D27 and D35-D40:
- Retires the redundant 217-node 7x7 text-matrix v4 Fig. 6 from the main text (retaining it intact in
  `outputs/sp15b/figures/` repository archive per D19/D36 & SP-17B §5), because system-level historical-to-modern
  synthesis is carried by Fig. 2, historical cross-case quantitative contrasts by Fig. 5, and contemporary
  cross-case institutional contrasts by Main-Text Table 2 + renumbered Fig. 6 (Baihe 2026 nested governance).
- Calibrates Fig. 2: removes explicit "5-WG" banner labels (D06/D14), highlights each phase's dominant directional
  trend alongside multi-tier coexistence (D04/D05), restores Phase IV River Chief System (RCS) <-> enclosed-polder
  linkage (D21/D37d), and removes internal audit jargon ("No public SCADA logs").
- Calibrates Fig. 4: preserves verified village labels (Nanxing, Wuxiang, Jiangjia not listed in Table 5-3-2) while
  removing defensive workflow parentheticals ("unknown baseline; not assumed absent", "official diagnosis", "not low fit").
- Calibrates Fig. 5: refines Panel B2 & C1 annotations per D37(b)/(c) (1999 registry snapshot vs. build years;
  coexistence with township station quota/contract rules without asserting continuous ownership or causal fee laws).
- Calibrates Fig. 6 (formerly v4 Fig. 7, Baihe 2026): removes the two bottom-right internal audit boxes
  ("Superseded 2022 Official Plan HTTP 404" and "Jiangping Reported Area Across Four Documents", relocated to Note S1)
  while preserving exact prescribed thresholds (3.00 / 2.90 / 2.80 m), 4-tier command, town budget, and Huaqiao protocol.
- Calibrates Fig. S1: updates title/axis to exact Liu & Cai (2023, Table 1) terminology ("Simulated Rise in Peak
  Daily-Mean Water Level", 日均最高水位上涨幅度/cm) under the overall 1997-2020 polder expansion scenario (D10/D37a).
- Streamlines Journal-Submission Supplementary Materials to core reproducible items (Note S1, Fig. S1, Tables S1-S4b).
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

OUT_DIR = REPO_ROOT / "outputs" / "sp17b"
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


def draw_v5_fig2() -> dict[str, str]:
    """Fig. 2 v5: Long-term evolution of WM and WG showing phase directional shifts & multi-tier coexistence."""
    apply_journal_style()
    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W * 1.18, 148.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 86)
    ax.axis("off")

    cols = [
        {
            "x": 12.0, "w": 14.0, "era": "Early Prelude", "dates": "5th c. BCE–7th c. CE",
            "sub": "Scattered marsh diking &\nEastern Wu tuntian", "gran": "Dominant trend:\nLocalized reclamation",
            "gran_fc": "#ECEFF2", "gran_tc": "#475569", "morph_cap": "Scattered field dikes",
            "wm": "• Localized marsh enclosures\n  & canal transport corridors\n• No integrated basin-wide\n  polder-and-canal grid",
            "wg_auth": "• Community clearing paired\n  with Eastern Wu military-\n  agricultural tuntian (203+ CE)\n• Minimal civil water apparatus",
            "wg_fin": "• Military colony & local\n  agrarian labor mobilization\n• No codified basin water\n  taxation or maintenance rules",
            "border": "#94A3B8", "bg_wm": "#F8FAFC", "bg_wg1": "#FAF9F6", "bg_wg2": "#FBFBF9",
        },
        {
            "x": 27.6, "w": 16.0, "era": "Phase I", "dates": "8th–early 12th c. CE",
            "sub": "Late Tang–Wuyue–\nNorthern Song (to 1127)", "gran": "Dominant trend:\nCentralized regional works",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"], "morph_cap": "Gridded tangpu blocks",
            "wm": "• State-organized trunk canals\n  & large tangpu enclosures\n• Coastal tidal sluices\n• Emerging lake-reclamation\n  tension (1119 Mao Lake)",
            "wg_auth": "• Wuyue Water Office (Dushui\n  Yingtian Shi) & Song regional\n  Yongtian Si offices\n• 1069 Song Water Regulations",
            "wg_fin": "• Standing Wuyue dredging\n  army (Liaoqian jun) &\n  state-mobilized corvée\n• Local polder cultivation\n  within state canal frame",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg1": "#FCF8F2", "bg_wg2": "#FDFBF7",
        },
        {
            "x": 45.2, "w": 16.8, "era": "Phase II", "dates": "1127–1949",
            "sub": "Southern Song–Ming–\nQing–Republican", "gran": "Dominant trend:\nLocal polder decentralization",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"], "morph_cap": "Subdivided micro-polders",
            "wm": "• Subdivision into creek\n  micro-polders suited to\n  manual waterwheel bailing\n  (1626 edict; 2,195 in Qingpu)\n• Periodic trunk-river dredging",
            "wg_auth": "• 1430 reform separating dike/\n  polder chiefs from grain chiefs\n• Gentry/local micro-polder\n  upkeep alongside imperial\n  inter-county trunk projects",
            "wg_fin": "• Land-proportional levies &\n  landlord-grain / tenant-labor\n  rule (yeshi dianli, 1626–1858)\n• Late Qing–Republican fiscal\n  & wartime maintenance strain",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg1": "#FCF8F2", "bg_wg2": "#FDFBF7",
        },
        {
            "x": 63.6, "w": 17.2, "era": "Phase III (Archival Core)", "dates": "1950s–2000",
            "sub": "Post-1954 consolidation &\nmechanized pumping", "gran": "Dominant trend:\nState-led consolidation",
            "gran_fc": "#DCEAEF", "gran_tc": "#0F3D56", "morph_cap": "Consolidated joint polder",
            "wm": "• Post-1954 merging cut polder\n  counts 80–93% along staggered\n  local timelines (1956–1975+)\n• Electric pump stations &\n  regional control sluice lines",
            "wg_auth": "• Municipal/county HQ dispatch\n  on regional control gates\n• Divergent county vs. commune\n  water-station paths (1964/71)\n• Inter-village committees (2000)",
            "wg_fin": "• Multi-tier capital sharing\n  (collective labor/cash 1976;\n  50/30/20% fiscal grants 2000)\n• Task-split titles & ledgers\n• Contrasting off-season upkeep",
            "border": PALETTE["teal"], "bg_wm": "#EFF7F9", "bg_wg1": "#FBF5EA", "bg_wg2": "#FCF9F2",
        },
        {
            "x": 82.4, "w": 16.8, "era": "Phase IV", "dates": "2000s–2026*",
            "sub": "Multi-objective urban &\ncross-sector governance", "gran": "Dominant trend:\nCross-sector integration",
            "gran_fc": PALETTE["sage_light"], "gran_tc": "#2F5233", "morph_cap": "Nested urban polder",
            "wm": "• Urban/township polders reach\n  82% of enclosed area (2020);\n  pumping 20,664 m³/s\n• Nested polder flood triggers,\n  water exchange & 2035 targets*",
            "wg_auth": "• Post-2007 River Chief System\n  (RCS; 2016 national rollout)\n  & 2011 Basin Regulations\n• Town territorial integration,\n  4-tier flood HQ & border rules",
            "wg_fin": "• Public flood capital works vs.\n  tightening town O&M & staff\n• Contracted professional O&M\n  (e.g., 2027–28 SIP contract*)\n• Limited grassroots voice",
            "border": PALETTE["olive"], "bg_wm": "#F3F8F3", "bg_wg1": "#F8F7F2", "bg_wg2": "#FAF9F5",
        },
    ]

    ax.text(5.8, 80.6, "Phase direction\n(& coexistence)", ha="center", va="center", fontsize=6.1, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.8, 72.0, "Historical phase\n(not to scale)", ha="center", va="center", fontsize=6.1, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.8, 60.0, "Polder layout\n(schematic;\nnot to scale)", ha="center", va="center", fontsize=5.7, fontweight="bold", color=PALETTE["slate"], linespacing=1.15)

    ax.add_patch(mpatches.Rectangle((0.6, 37.8), 10.2, 15.8, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.7, 45.7, "Water\nManagement\n(WM)\n\nHydraulic scale,\ninfrastructure\n& tasks",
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
        ax.text(x + w / 2, 80.6, c["gran"], ha="center", va="center", fontsize=5.55, fontweight="bold", color=c["gran_tc"], linespacing=1.12)

        ax.add_patch(mpatches.Rectangle((x, 67.4), w, 9.6, fc=PALETTE["white"], ec=c["border"], lw=0.85))
        ax.text(x + w / 2, 75.1, c["era"], ha="center", va="center", fontsize=6.2, fontweight="bold", color=PALETTE["ink"])
        ax.text(x + w / 2, 72.7, c["dates"], ha="center", va="center", fontsize=5.35, fontweight="bold", color=c["border"])
        ax.text(x + w / 2, 69.5, c["sub"], ha="center", va="center", fontsize=5.5, color=PALETTE["slate"], linespacing=1.12)

        draw_morphology_schematic(ax, x, 55.4, w, 10.5, idx)
        ax.text(x + w / 2, 54.3, c["morph_cap"], ha="center", va="center", fontsize=5.35, style="italic", color=PALETTE["slate"])

        ax.add_patch(mpatches.Rectangle((x, 37.8), w, 15.8, fc=c["bg_wm"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 52.8, c["wm"], ha="left", va="top", fontsize=5.45, color=PALETTE["ink"], linespacing=1.20)

        ax.add_patch(mpatches.Rectangle((x, 20.6), w, 16.0, fc=c["bg_wg1"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 35.8, c["wg_auth"], ha="left", va="top", fontsize=5.45, color=PALETTE["ink"], linespacing=1.20)

        ax.add_patch(mpatches.Rectangle((x, 3.6), w, 15.8, fc=c["bg_wg2"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 18.6, c["wg_fin"], ha="left", va="top", fontsize=5.45, color=PALETTE["ink"], linespacing=1.20)

        if idx < len(cols) - 1:
            gx = x + w + 0.8
            ax.text(gx, 72.2, "//", ha="center", va="center", fontsize=7.4, fontweight="bold", color="#64748B")
            ax.annotate("", xy=(gx + 0.65, 45.7), xytext=(gx - 0.65, 45.7),
                        arrowprops=dict(arrowstyle="-|>", color=PALETTE["terracotta"] if idx == 2 else "#94A3B8", lw=1.1 if idx == 2 else 0.8))

    ax.text(
        12.0, 1.3,
        "*Contemporary documents examined through 2026; Shanghai's 2035 spatial targets and Suzhou Industrial Park's 2027–2028 maintenance contract denote planned and contracted future horizons.\n"
        "Archival resolution progresses from dynastic chronicles and county gazetteers (Prelude–Phase II) to station- and polder-level ledgers (Phase III) and contemporary statutes, plans, and contracts (Phase IV).",
        ha="left", va="center", fontsize=5.45, color=PALETTE["slate"], linespacing=1.20,
    )
    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return save_fig(fig, "fig2_historical_evolution_v5")


def draw_v5_fig4() -> dict[str, str]:
    """Fig. 4 v5: Jiangping 1999-2000 event reconstruction with clean non-defensive archival labels."""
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
        (12.2, 16.5, "1. Pre-Project Baseline\n(Pre-1999; End-1999 Area)",
         f"6 villages; end-1999 area\nprofile: {jp['area_total_ha']:.2f} ha total\n(arable {jp['arable_area_ha']:.1f} ha; water\n{jp['water_surface_ha']:.1f} ha, 6.8%).\nPre-1999: 3 villages partial\ndikes; 3 undefended.",
         "Fragmented village dikes\n(former Renzi & Loutan\npolders); pre-2000 inter-\nvillage coordination not\nrecorded in gazetteer.",
         "#F8FAFC", "#FAF9F6", PALETTE["slate"]),
        (30.0, 16.5, "2. June–July 1999\nMeiyu Flood Shock",
         f"Meiyu rain {jp['meiyu_rain_mm']} mm\n(flood season {jp['flood_season_rain_mm']} mm).\nZhaotun peak {jp['wl_peak_m']} m.\nFarmland flooded ~1 wk\n(~{jp['farmland_depth_cm']} cm), {jp['factories_halted']} factories halted;\n~{jp['direct_loss_wan_yuan']/100:.1f}M CNY reported loss.",
         "Zhaotun Town Gov.\nled emergency flood\nresponse; gazetteer cites\nborder-river siltation &\nunfinished regional dike.",
         PALETTE["rose_light"], "#FCF6F5", PALETTE["terracotta"]),
        (47.8, 17.6, "3. Joint-Polder Design &\nConstruction (1999–2000)",
         f"Merged Renzi & Loutan:\n15.6 km dikes, 5 pump\nstations, 3 culverts,\n{jp['new_sluices_4m_count']} new 4 m single sluices.\n20-yr design standard:\n{jp['design_rain_24h_mm']} mm/24 h w/ {jp['design_pre_drawdown_m']} m\npre-drawdown.",
         f"Town–county technical\ndesign coordination.\nMain project expenditure:\n{jp['funding_total_10k_cny']/100:.3f}M CNY\n({jp['funding_share_city_pct']}% municipal / {jp['funding_share_county_pct']}%\ncounty / {jp['funding_share_town_pct']}% town;\nQingpu 119-polder program).",
         "#EFF7F9", "#FBF5EA", PALETTE["navy"]),
        (66.7, 15.8, "4. Completion &\n6-Village Committee (2000)",
         f"Works completed end-2000\n(new sluices extended to\nCaijia & Nanshan; Panel B).\nGazetteer 2000 report:\n+{jp['cash_crop_increase_ha']} ha cash crops &\n50 factories protected.",
         "6-village polder\nmanagement committee\nformed by beneficiary\nvillage cadres to set\ngate rules, staffing &\ndrainage fee-sharing.",
         "#EFF7F9", "#FBF5EA", PALETTE["teal"]),
    ]

    for idx_s, (x, w, hdr, wm_txt, wg_txt, wm_bg, wg_bg, col) in enumerate(stages):
        ax.text(x + w / 2, 55.6, hdr, ha="center", va="center", fontsize=6.25, fontweight="bold", color=col, linespacing=1.12)
        ax.add_patch(mpatches.Rectangle((x, 23.0), w, 16.4, fc=wm_bg, ec=col, lw=0.75))
        ax.text(x + 0.6, 38.4, wm_txt, ha="left", va="top", fontsize=5.75, color=PALETTE["ink"], linespacing=1.22)
        ax.add_patch(mpatches.Rectangle((x, 2.8), w, 16.4, fc=wg_bg, ec=col, lw=0.75))
        ax.text(x + 0.6, 18.2, wg_txt, ha="left", va="top", fontsize=5.75, color=PALETTE["ink"], linespacing=1.22)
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

    ax.plot([83.8, 83.8], [2.2, 51.6], color=PALETTE["terracotta"], lw=1.4, ls=":")
    ax.add_patch(mpatches.Rectangle((84.7, 2.8), 14.8, 36.6, fc="#F4F5F7", ec="#94A3B8", lw=0.7, ls=":", hatch="///"))
    ax.add_patch(mpatches.Rectangle((85.3, 5.8), 13.6, 30.6, fc=(1, 1, 1, 0.92), ec="none"))
    ax.text(92.1, 55.6, "End-2000\nGazetteer Cutoff", ha="center", va="center", fontsize=6.25, fontweight="bold", color=PALETTE["terracotta"])
    ax.text(
        92.1, 21.1,
        "2006 gazetteer narrative\nends at end-2000:\n\n• Post-2000 gate/pump\n  dispatch logs\n• Inter-village fee\n  settlement accounts\n• Post-2000 storm\n  records\n\nnot included in\n2006 edition",
        ha="center", va="center", fontsize=5.6, color="#334155", linespacing=1.20,
    )

    ax.text(0.4, 63.8, "A", fontsize=9.5, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")
    ax.text(3.2, 63.5, "Event-level WM–WG reconstruction for Jiangping Joint Polder, Zhaotun Town, Qingpu (1999–2000)",
            fontsize=8.0, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")

    ax_b = fig.add_subplot(gs[1, 0])
    villages = [r["village_en"] for r in sluices]
    pre_status = [r["pre2000_protection"] for r in sluices]
    reg_status = [r["register_status"] for r in sluices]
    x_v = np.arange(len(villages))
    w_bar = 0.34

    first_pre, first_new_undef, first_new_part = True, True, True
    for i, r in enumerate(sluices):
        st = r["pre2000_protection"]
        rs = r["register_status"]
        if rs == "unlisted_in_table_5_3_2":
            ax_b.add_patch(mpatches.Rectangle((i - 0.36, 0.04), 0.72, 1.05, fc="#FCF6F5", ec=PALETTE["terracotta"], lw=0.85, ls="--"))
            ax_b.text(i, 0.56, "Not listed\nin Table 5-3-2", ha="center", va="center",
                      fontsize=5.65, color=PALETTE["terracotta"], fontweight="bold", linespacing=1.15)
            continue

        ov = int(r["pre2000_4m_sluices"])
        nv = int(r["new_4m_sluices_2000"])
        if ov > 0:
            lbl = "Pre-2000 4 m sluices (1988–1994; total = 4)" if first_pre else None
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
            ax_b.text(i + w_bar / 2, 0.14, "no new\nentry", ha="center", va="bottom", fontsize=5.5, color=PALETTE["slate"], style="italic")

    ax_b.set_xticks(x_v)
    ax_b.set_xticklabels([f"{v}\n({'undefended' if s=='Undefended' else 'partial old'})" for v, s in zip(villages, pre_status)], fontsize=6.35)
    ax_b.set_ylim(0, 3.85)
    ax_b.set_yticks([0, 1, 2, 3])
    ax_b.set_ylabel("4 m single sluices (count)", fontsize=7.3)
    ax_b.set_title("Schematic distribution of 4 m single sluices across six beneficiary villages (not to geographic scale)",
                   fontsize=7.5, fontweight="bold", pad=5)
    ax_b.legend(loc="upper right", fontsize=5.9, frameon=True, facecolor=PALETTE["white"], edgecolor=PALETTE["border"])
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="y", alpha=0.45)
    add_panel_label(ax_b, "B", x=-0.08, y=1.06)

    plt.subplots_adjust(left=0.07, right=0.985, top=0.97, bottom=0.09)
    return save_fig(fig, "fig4_jiangping_event_v5")


def draw_v5_fig5(zhoushi_panel: list[dict]) -> dict[str, str]:
    """Fig. 5 v5: Cross-case quantitative profiles calibrated to D37(b) and D37(c)."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 9.2,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.1,
        "xtick.labelsize": 7.4,
        "ytick.labelsize": 7.4,
    })

    fig = plt.figure(figsize=(13.4, 6.7))
    gs = fig.add_gridspec(2, 3, width_ratios=[0.98, 1.18, 1.36], height_ratios=[1.0, 1.0], wspace=0.33, hspace=0.44)

    axA = fig.add_subplot(gs[:, 0])
    cases = ["Shengxi North\n(1976, 5,000 mu,\nJiangsu)", "Jiangping Main\n(2000, 746.93 ha,\nShanghai)"]
    x = np.arange(2)
    w = 0.52
    axA.bar(0, 31.44, w, color="#2b6cb0", label="Public fiscal (County / Municipal / Town)")
    axA.bar(0, 22.29, w, bottom=31.44, color="#d97706", label="Commune & Brigade")
    axA.bar(0, 32.25, w, bottom=53.73, color="#f59e0b", label="Production Team")
    axA.bar(0, 14.02, w, bottom=85.98, color="#fcd34d", label="Member Self-Financing")

    axA.bar(1, 50.0, w, color="#1e40af")
    axA.bar(1, 30.0, w, bottom=50.0, color="#2b6cb0")
    axA.bar(1, 20.0, w, bottom=80.0, color="#60a5fa")

    axA.text(0, 15.7, "County\n31.44%", ha="center", va="center", color="white", fontsize=7.2, fontweight="bold")
    axA.text(0, 42.6, "Commune\n22.29%", ha="center", va="center", color="white", fontsize=7.0, fontweight="bold")
    axA.text(0, 69.8, "Team\n32.25%", ha="center", va="center", color="#1f2937", fontsize=7.0, fontweight="bold")
    axA.text(0, 93.0, "Member 14.02%", ha="center", va="center", color="#1f2937", fontsize=6.7, fontweight="bold")

    axA.text(1, 25.0, "Municipal\n50.0%", ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    axA.text(1, 65.0, "County\n30.0%", ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    axA.text(1, 90.0, "Town\n20.0%", ha="center", va="center", color="#1e3a8a", fontsize=7.3, fontweight="bold")

    axA.text(0, 102.5, "0.357M CNY cash\n(+214,000 labor units*)", ha="center", va="bottom", fontsize=6.5, fontweight="bold", color="#2d3748")
    axA.text(1, 102.5, "7.446M CNY cash\n(excl. Qingkun dike)", ha="center", va="bottom", fontsize=6.5, fontweight="bold", color="#2d3748")

    axA.set_xticks(x)
    axA.set_xticklabels(cases, fontsize=7.4)
    axA.set_xlim(-0.58, 1.58)
    axA.set_ylim(0, 118)
    axA.set_ylabel("Share of Nominal Cash Expenditure (%)")
    axA.set_title("A. Construction Cash Mobilization\n(*Non-Monetized Labor Shown Separately)", loc="left")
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
    axB2.annotate("Shengxi 1999 registry:\n1959-built Yuejin (state)\n= 140/422 kW (33.2% kW);\n6 stations built 1974–85\nlisted collective",
                  xy=(2.19, 38.0), xytext=(2.20, 86), ha="center",
                  arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0),
                  fontsize=5.65, bbox=dict(boxstyle="round,pad=0.25", fc="#f0fdfa", ec="#0d9488", lw=0.8))
    axB2.set_xlim(-0.55, 2.98)
    axB2.set_xticks(xB)
    axB2.set_xticklabels(["Miaojing\n(345 kW)", "Genglou*\n(250 kW+37hp)", "Shengxi\n(422 kW)"], fontsize=7.2)
    axB2.set_ylim(0, 126)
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

    axC2 = fig.add_subplot(gs[1, 2])
    axC2_r = axC2.twinx()
    axC2_r.spines["top"].set_visible(False)
    axC2.axhline(0, color="#9ca3af", lw=0.8, ls="--")
    axC2_r.bar(yrs, kwh_diff, width=0.52, color="#93c5fd", alpha=0.72, edgecolor="#2563eb", lw=0.7, label="Irrigation electricity diff (GL - MJ, kWh/mu)")
    axC2.plot(yrs, irr_diff, "-D", color="#dc2626", ms=4.6, lw=1.75, zorder=5, label="Nominal irr. cost diff (GL - MJ, CNY/mu)")

    axC2.annotate("+0.12", (1989, 0.12), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=6.7, color="#991b1b", fontweight="bold")
    axC2.annotate("+0.03 (6 yrs)", (1992.5, 0.03), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=6.6, color="#991b1b", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    axC2.annotate("0.00 (4 yrs)", (1997.5, 0.00), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=6.6, color="#991b1b", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    axC2_r.annotate("+4.63\nkWh/mu", (1999, 4.63), textcoords="offset points", xytext=(-12, 4), ha="center", fontsize=6.5, color="#1d4ed8", fontweight="bold")

    axC2.set_ylim(-0.04, 0.16)
    axC2_r.set_ylim(-4.0, 6.2)
    axC2.set_ylabel("Nominal Cost Diff (CNY/mu)", color="#b91c1c")
    axC2_r.set_ylabel("Electricity Diff (kWh/mu)", color="#1d4ed8")
    axC2.set_xticks(yrs[::2])
    axC2.set_title("C2. Cost Convergence vs. Electricity Spread", loc="left")

    h1, l1 = axC2.get_legend_handles_labels()
    h2, l2 = axC2_r.get_legend_handles_labels()
    axC2.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=1, frameon=False, fontsize=6.5)
    return save_fig(fig, "fig5_cross_case_profiles_v5")


def draw_v5_fig6_baihe() -> dict[str, str]:
    """Fig. 6 v5 (renumbered from v4 Fig. 7): Baihe 2026 Three-Tier Nested Hydraulic Hierarchy & Prescribed Four-Tier Command.
    Removes bottom-right 'Superseded 2022 HTTP 404' and '4-Document Area Drift' boxes per D18/D26/D36 (archived in Note S1).
    """
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(12.8, 5.5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")

    def box(x, y, w, h, fc, ec, title, lines, ls="-", lw=1.4, title_color="#1a202c", line_step=2.25):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=0.9",
                           facecolor=fc, edgecolor=ec, linestyle=ls, linewidth=lw)
        ax.add_patch(p)
        ax.text(x + 1.1, y + h - 2.3, title, fontsize=8.3, fontweight="bold", color=title_color)
        for idx, ln in enumerate(lines):
            ax.text(x + 1.1, y + h - 4.8 - idx * line_step, ln, fontsize=7.05, color="#2d3748")

    # Left: Nested 3-Tier Hydraulic Units
    box(1.2, 2.2, 57.0, 45.6, "#eef5fb", "#2b6cb0",
        "TIER 1: Qingsong Regional Control Zone (Primary Perimeter Envelope)",
        ["• Regional flood-control zone enclosing northwestern Baihe Town (Qingpu, Shanghai)",
         "• Wusong River perimeter: 2 district-managed + 16 town-managed control pump-gates",
         "• Town totals (§2.3.1): 17,770 mu controlled; 19 pump-gates (30 units, 30.55 m³/s); 53.3 km dikes"],
        lw=1.6, title_color="#1e4e8c")

    box(3.2, 4.2, 53.0, 31.8, "#dcebf7", "#2c5282",
        "TIER 2: Jiangping Polder (Secondary) [Pre-Drawdown: 3.00 m]",
        ["• Largest secondary polder in Baihe: 11,486 mu (= 765.73 ha) in 2026 emergency plan",
         "• Prescribed rule (§4.4.2): Start pumps to pre-draw interior water level at 3.00 m",
         "• Storage contrast: 5 smaller Qingsong Tier-2 polders (Hongqi, Caijiabang, Xugou,",
         "  Weilou, Zhoujing) initiate pre-drawdown earlier at 2.90 m due to tighter channel storage"],
        lw=1.4, title_color="#1a365d")

    box(5.4, 6.2, 48.6, 15.2, "#fef5e7", "#c05621",
        "TIER 3: Renzi Polder (Inside Jiangping) [Pump Start: 2.80 m]",
        ["• Low-lying interior pocket across Jiangnan & Taiping villages (2.9–3.2 m elevation)",
         "• Vulnerable to inner waterlogging before external rivers reach warning stage",
         "• Prescribed rule (§4.4.2): Start pumps when Jiangping interior water reaches 2.80 m",
         "• Sits below Tier-1/Tier-2 scope of Shanghai's 2023 voluntary technical guidelines"],
        lw=1.5, title_color="#9c4221")

    # Right Top: Prescribed Four-Tier Emergency Command & Fiscal Mandate
    box(61.2, 23.0, 37.6, 24.8, "#f7fafc", "#2b6cb0",
        "Prescribed Four-Tier Command & Budget (2026 Plan)",
        ["• Municipal / District: Issue flood alerts & terminate",
         "  emergency response (§5.6.2); District receives plan filings",
         "• Town Flood Control HQ: Unified & direct engineering",
         "  dispatch (§5.1.3); routine command & digital monitoring",
         "  funded in township fiscal budget (§7.2.2)",
         "• Town Urban Construction Ctr.: Hydrological monitoring",
         "  (Xiaozhaotun Port 2.8/3.0/3.2 m) & drainage guidance",
         "• Frontline division: Professional dike upkeep + village",
         "  flood defense (§4.4.1); property co. estate drainage"],
        lw=1.4, title_color="#1a365d", line_step=2.12)

    # Right Bottom: Cross-Provincial & Outer-Zone Coordination Rules
    box(61.2, 2.2, 37.6, 18.2, "#f0fff4", "#2f855a",
        "Cross-Boundary & Outer-Zone Rules (§4.4.2)",
        ["• Cross-provincial delegation: 2 Baihe Tier-2 polders",
         "  physically enclosed within Jiangsu's Huaqiao Grand",
         "  Polder are operated by Jiangsu authorities under a",
         "  bilateral joint flood-control agreement",
         "• Outer-zone gate rule: Zhupu Polder (268 mu, outside",
         "  Qingsong) closes sluices when Dongdaying station pumps"],
        lw=1.35, title_color="#22543d", line_step=2.18)

    ax.annotate("", xy=(58.5, 36.0), xytext=(60.9, 36.0), arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.annotate("", xy=(56.4, 22.0), xytext=(60.9, 28.5), arrowprops=dict(arrowstyle="->", color="#2c5282", lw=1.2, ls="--"))
    ax.annotate("", xy=(58.5, 11.2), xytext=(60.9, 11.2), arrowprops=dict(arrowstyle="<->", color="#2f855a", lw=1.3))
    return save_fig(fig, "fig6_baihe_2026_nested_governance_v5")


def draw_v5_figS1() -> dict[str, str]:
    """Fig. S1 v5: External hydrodynamic scenario simulation from Liu & Cai (2023, p. 21, Table 1),
    calibrated to exact metric translation ('Simulated Rise in Peak Daily-Mean Water Level', 日均最高水位上涨幅度/cm; D10/D37a).
    """
    apply_journal_style()
    gauges = [
        ("Fengqiao\n(Yangcheng-Dianmao)", 35, "#b91c1c"),
        ("Chenmu\n(Yangcheng-Dianmao)", 27, "#dc2626"),
        ("Jiaxing\n(Hangjiahu)", 22, "#d97706"),
        ("Wuxi\n(Wucheng-Xiyu)", 21, "#2563eb"),
        ("Wangjiangjing\n(Hangjiahu)", 20, "#d97706"),
        ("Pingwang\n(Taipu River)", 11, "#0d9488"),
        ("Chenshu\n(Wucheng-Xiyu)", 9, "#2563eb"),
        ("Linqiao\n(Wangyu River)", 5, "#0d9488"),
        ("Lake Taihu\n(Lake body)", 4, "#475569"),
    ][::-1]

    fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=450)
    labels = [g[0] for g in gauges]
    vals = [g[1] for g in gauges]
    cols = [g[2] for g in gauges]
    y = np.arange(len(gauges))

    ax.barh(y, vals, height=0.58, color=cols, alpha=0.88, edgecolor="#1e293b", lw=0.6)
    for yi, v in zip(y, vals):
        ax.text(v + 0.6, yi, f"+{v} cm", va="center", ha="left", fontsize=7.6, fontweight="bold", color="#1e293b")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7.6)
    ax.set_xlim(0, 40.5)
    ax.set_xlabel("Simulated Rise in Peak Daily-Mean Water Level (cm)", fontsize=8.4, fontweight="bold")
    ax.set_title(
        "External Hydrodynamic Simulation of Overall 1997–2020 Polder Expansion Scenario\n"
        "(Reproduced from Liu & Cai, 2023, p. 21, Table 1; Basin River-Network Model)",
        loc="left", fontsize=8.8, fontweight="bold", pad=8,
    )
    ax.grid(axis="x", alpha=0.35, ls="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return save_fig(fig, "figS1_external_hydrodynamic_model_v5")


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


def build_streamlined_supplementary_v5() -> None:
    """Build streamlined 5-item journal-submission Supplementary Materials package (D27, D36)."""
    sp15b_supp = REPO_ROOT / "outputs" / "sp15b" / "supplementary"

    # 1. Table S1: Complete 24-source catalog (clean copy from verified v4 Table S1)
    shutil.copy2(sp15b_supp / "Table_S1_source_catalog_v4.csv", SUPP_DIR / "Table_S1_source_catalog_v5.csv")

    # 2. Table S2: Source-Separated Multi-Scale Regional Engineering Inventory (migrated from v4.1 Main-Text Table 1)
    regional_rows = [
        {
            "spatial_tier_and_jurisdiction": "Taihu Basin (Basin-wide survey)",
            "period": "1997 vs. 2020 (water area from early 1980s)",
            "polder_count_and_area": "4,944 -> 3,195 polders (-35%); enclosed area 14,542 -> 17,717 km2 (+22%); urban/township polder area share 40% -> 82% (1,671 units, 14,689 km2); polders >700 hm2 (510 units, 16%) hold 75% of enclosed area.",
            "pumping_and_water_surface_indicators": "Installed drainage capacity 10,332 -> 20,664 m3/s (reported mean modulus 0.8 -> 1.6 m3/(s*km2); urban/township polders hold 84% = 17,420 m3/s). Total basin water area 6,175 km2 (early 1980s) -> 5,643 km2 (2020) (-532 km2, -8.6%); 2020 external water area = 4,444 km2 (incl. Lake Taihu 2,338 km2), leaving 2,106 km2 external river-network water area.",
            "primary_or_published_source": "Liu & Cai (2023, pp. 20-21, Figs. 2-3)",
            "scope_and_definition_notes": "Basin-wide survey; installed pumping capacity denotes rated equipment capacity rather than metered annual pumped volume.",
        },
        {
            "spatial_tier_and_jurisdiction": "Taihu Basin (External hydrodynamic scenario)",
            "period": "1997 -> 2020 expansion scenario",
            "polder_count_and_area": "Models comprehensive 1997-2020 polder expansion and associated water-network changes across six basin zones.",
            "pumping_and_water_surface_indicators": "Simulated rise in peak daily-mean water level (日均最高水位上涨幅度): Fengqiao +35 cm, Chenmu +27 cm, Jiaxing +22 cm, Wuxi +21 cm, Wangjiangjing +20 cm, Pingwang +11 cm, Chenshu +9 cm, Linqiao +5 cm, Lake Taihu +4 cm (Fig. S1).",
            "primary_or_published_source": "Liu & Cai (2023, p. 21, Table 1)",
            "scope_and_definition_notes": "Published external hydrodynamic model scenario of overall 1997-2020 polder construction; does not isolate pump-capacity doubling alone.",
        },
        {
            "spatial_tier_and_jurisdiction": "Inter-Provincial Boundary Zone (7 counties/cities)",
            "period": "Early 1950s -> 1980",
            "polder_count_and_area": "Wujiang, Kunshan, Taicang, Qingpu, Songjiang, Jiaxing, Huzhou: ~12,800 small polders -> 2,600 consolidated polders covering 5,860 km2 by 1980.",
            "pumping_and_water_surface_indicators": "Consolidation along the low-lying Jiangsu-Zhejiang-Shanghai boundary plain.",
            "primary_or_published_source": "Gao & Lu (2004, pp. 204-205)",
            "scope_and_definition_notes": "Seven-jurisdiction boundary scope; distinct from full-basin totals.",
        },
        {
            "spatial_tier_and_jurisdiction": "Qingpu County / District, Shanghai",
            "period": "Early 1950s -> 1985 -> End-2000; 2000-2004 program",
            "polder_count_and_area": "2,195 small polders -> 136 polders in 1985 (24,933 ha arable; 806.2 km dikes; 7.4% water ratio) -> 145 polders across 21 towns/units at end-2000 (40,592 ha controlled; 23,754.52 ha arable; 850.4 km polder dikes excl. 61.6 km Shangta first-line dike).",
            "pumping_and_water_surface_indicators": "End-2000: 480 sluice gates; 284 pumping stations (382 units, 422.55 m3/s); 18/145 polders at <=5-yr standard. 2000-2004 completed upgrading across 119 polders: 74.70 million CNY (49.93% municipal, 30.00% district, 20.07% town).",
            "primary_or_published_source": "Qingpu County Water Conservancy Gazetteer (1986, pp. 64-65); Qingpu Water Conservancy Gazetteer (2006, pp. 166-168, Table 5-1)",
            "scope_and_definition_notes": "Same-county gazetteer series; 74.70 million CNY is reported completion expenditure across 2000-2004.",
        },
        {
            "spatial_tier_and_jurisdiction": "Songjiang County, Shanghai",
            "period": "Pre-1960s -> 1990",
            "polder_count_and_area": ">1,000 small polders -> 135 consolidated polders by 1990.",
            "pumping_and_water_surface_indicators": "482 sluices, 714 fixed irrigation stations (11,232 kW), 333 drainage stations (20,895 kW). Cumulative 1949-1990 expenditure across all county water works: 233.56 million CNY (50.82% state, 49.18% collective).",
            "primary_or_published_source": "Songjiang County Water Conservancy Gazetteer (1993, p. 4)",
            "scope_and_definition_notes": "Investment total spans all county hydraulic works (river dredging, dikes, stations, polders, Qingsong control works, bridges, conduits).",
        },
        {
            "spatial_tier_and_jurisdiction": "Zhoushi Town, Kunshan, Jiangsu",
            "period": "1956 -> 1990 -> 1999 (1949-1999 cumulative)",
            "polder_count_and_area": "127 small polders merged into 9 joint polders in 1956.",
            "pumping_and_water_surface_indicators": "5 early commune stations -> 34 fixed stations (1990, 1,461 kW) -> 50 active stations in 1999 (34 fixed [28 state-run guoying, 6 collective] + 16 small collective; 29 m3/s). 1949-1999 town hydraulic investment: 11.73 million CNY (state subsidy 4.94 million CNY, 42.1%) + 7.01 million labor-days.",
            "primary_or_published_source": "Zhoushi Town Gazetteer (Tang & Chen, 2002, pp. 144, 148, 150-151, 155)",
            "scope_and_definition_notes": "Same-town series framing Miaojing and Genglou cases; p. 155 earthwork column header printing anomaly noted in Note S1.",
        },
        {
            "spatial_tier_and_jurisdiction": "Shanghai Municipality (Survey vs. 2023-2035 Plan)",
            "period": "2020 survey; 2023-2024 baseline vs. 2035 planning targets",
            "polder_count_and_area": "Basin survey (Liu & Cai, 2023, p. 20): 48 macro units (5,353 km2). Shanghai Polder Plan (2024, Table 3.1-2): 302 existing municipal polders (1,431.4 km2; Qingsong = 158 [52.3%]) -> 270 planned by 2035 (1,420.8 km2). 2023 Guidelines (Table 1): 304 existing (41 Tier-1, 263 Tier-2), with 137/304 (45.1%) matching planned boundaries.",
            "pumping_and_water_surface_indicators": "2035 planning targets (Table 3.1-2): internal water area planned to rise from 71.7 km2 (5.0%) to 82.8 km2 (5.8%, +15.48%); total pumping capacity planned to shift from 2,983.4 to 2,923.6 m3/s (-59.8 m3/s, -2.0%), combining -132.7 m3/s planned reduction in Qingsong Zone with ~+73 m3/s net planned additions across other zones (5 zones increase, 5 decrease, 1 unchanged).",
            "primary_or_published_source": "Liu & Cai (2023, p. 20); Shanghai Municipal Water Authority (2023, pp. 25, 34; 2024, p. 8, Table 3.1-2)",
            "scope_and_definition_notes": "48 basin-survey macro units and 302/304 municipal polders reflect distinct control/statistical definitions; 2035 figures are ex-ante planning targets.",
        },
    ]
    write_csv(SUPP_DIR / "Table_S2_regional_engineering_profiles_v5.csv", list(regional_rows[0].keys()), regional_rows)

    # 3. Table S3: Core WM-WG paired relations (clean copy of verified 55-row paired dataset, paired with concise dictionary in guide)
    shutil.copy2(sp15b_supp / "Table_S3_full_wm_wg_paired_relations_v4.csv", SUPP_DIR / "Table_S3_wm_wg_paired_relations_v5.csv")

    # 4. Tables S4a & S4b: 1999 station-level inventory & 1989-1999 Zhoushi cost/electricity ledger
    shutil.copy2(sp15b_supp / "Table_S6a_stations_1999_station_level_v4.csv", SUPP_DIR / "Table_S4a_stations_1999_inventory_v5.csv")
    shutil.copy2(sp15b_supp / "Table_S6b_zhoushi_1989_1999_cost_electricity_v4.csv", SUPP_DIR / "Table_S4b_zhoushi_1989_1999_cost_electricity_v5.csv")

    # Write synchronized Markdown guide for Manuscript v5 Supplementary Materials
    supp_md = """# Supplementary Materials for Manuscript v5

**Title:** *Water Management and Governance in the Evolving Polder Systems of the Taihu Basin: Implications for Integrated Water Resources Management*  
**Accompanying Manuscript:** `docs/MANUSCRIPT_v5_EN.md`  
**Supplementary Data Directory:** `outputs/sp17b/supplementary/`  
**Supplementary Figures Directory:** `outputs/sp17b/figures/`

---

## Supplementary Note S1: Archival Provenance, Source Verification, and Preserved Discrepancies

1. **Primary-Source Verification Scope:** Core printed statistical tables and key institutional passages across *Qingpu County Water Conservancy Gazetteer* (1986), *Qingpu Water Conservancy Gazetteer* (2006), *Songjiang County Water Conservancy Gazetteer* (1993), *Zhoushi Town Gazetteer* (Tang & Chen, 2002), the official digital editions of *Shengpu Town Gazetteer* and *Xietang Town Gazetteer* (Suzhou Industrial Park Archives Management Center, posted February 2021), Cui and Sun (2022), and the 38-page official PDF of *Special Overall Emergency Plan for Flood and Typhoon Control of Baihe Town* (*Qingbai Fu [2026] No. 15*) were checked directly by the authors against original page scans and full official texts (12 primary-source verification packages). In Qingpu Table 5-1 (2006, pp. 166–167), summing the 21 township dike entries (`912.0 km`) and subtracting Footnote 1's Shangta first-line lake dike (`61.6 km`) closes exactly to the printed polder-dike total (`850.4 km`).
2. **Preserved Internal Source Discrepancies and Multi-Document Scope Notes:**
   - **Shengxi Center River Length (*Shengpu Town Gazetteer*):** Recorded as `2.32 km` in the Shengxi polder entry versus `3.23 km` in the river-dredging entry.
   - **Shengxi 1999 Station Totals (*Shengpu Town Gazetteer*, Tables 2-3-1 vs. 2-3-2):** Summing individual active station rows in Table 2-3-2 yields `513 kW / 10.49 m³/s` across all 8 active stations (`422 kW / 9.15 m³/s` across the 5 drainage-capable stations), compared with `511 kW / 10.04 m³/s` in summary Table 2-3-1.
   - **Zhoushi 1999 Station-Registry Irrigated Areas (*Zhoushi Town Gazetteer*, pp. 149–150):** Irrigated areas printed in the 1999 station registry for Genglou (`1,248 mu`) and Ximiaojing (`607 mu`) match the `1996` column of the 1989–1999 annual cost panel rather than the `1999` panel column (`1,073` and `528 mu`), indicating carried-forward registry area figures. Comparing 1999 nominal irrigation unit cost (`25.00 CNY/mu` at both stations) against annual electricity intensity (`14.80` vs. `10.17 kWh/mu`) yields an accounting ratio of `1.69` vs. `2.46 CNY/kWh`; this derived ratio reflects total nominal station water-fee cost per kWh rather than a metered electricity tariff.
   - **Zhoushi 1949–1999 Cumulative Investment Table Earthwork Header (*Zhoushi Town Gazetteer*, p. 155):** Monetary totals (`1,173.34 wan CNY = 11.73 million CNY`; state subsidy `493.50 wan CNY = 4.94 million CNY`, `42.1%`) and labor (`701.10 wan person-days = 7.01 million labor-days`) close arithmetically; the earthwork column header prints `立方米` (m³) above `1,149.77` (`864.18` for 1949–1987), reflecting an omitted `万` (`10,000 m³`) unit prefix in the printed header.
   - **Baihe 2026 Tier-2 Polder Count (*Qingbai Fu [2026] No. 15*):** Section 2.3.1 states `8` secondary polders (`7` inside Qingsong + `1` outside), whereas Section 4.4.2 lists `9` (`6` Qingsong polders + `2` Huaqiao-enclosed polders operated by Jiangsu + `1` outer-zone Zhupu Polder).
   - **Jiangping Polder Area Definitions Across Documents (1999–2026):** *Qingpu Water Conservancy Gazetteer* (2006, p. 182) reports `746.93 ha` (`~11,204 mu`) as the end-1999 pre-consolidation six-village regional area baseline; a superseded 2022 Baihe emergency plan (*Qingbai Fu [2022] No. 12*, formally issued 22 June 2022, whose portal links ceased public access following 2026 replacement; unarchived 2022-only clauses are excluded from findings) cited `11,204 mu`; a 2023 Qingpu planning consultation table listed `7.82 km²` (`11,730 mu`); and the 2026 official Baihe emergency plan (*Qingbai Fu [2026] No. 15*, §2.3.1, §4.4.2) lists `11,486 mu` (`765.73 ha`). Shared polder names across decades reflect administrative continuity of the named enclosure rather than identical surveyed polygon boundaries.
   - **Digital Township Gazetteer Imprints:** Official full-text web editions of *Shengpu Town Gazetteer* and *Xietang Town Gazetteer* posted by the Suzhou Industrial Park Archives Management Center (February 2021) do not state the original printed book publication years.
3. **Unit and Coding Conventions:** Historical monetary sums are reported in nominal Chinese yuan (`1 million CNY = 100 wan CNY`). Area categories preserve source distinctions among controlled/enclosed area, arable area, drainage service area, irrigated area, and dike-occupied land. In `Table S3`, `34` primary documentary excerpts link bounded hydraulic entities and tasks (`WM`) to institutional arrangements (`WG`) across `25` core relations (`16` explicit, `5` upper-tier bounded-scope, `4` candidate; expanding to `37` paired rows plus `18` single-sided contextual rows = `55` rows; coding dictionary archived in repository `outputs/sp15b/supplementary/Table_S2_coding_rules_and_data_dictionary_v4.csv`).

---

## Index of Formal Supplementary Figure and Tables

| Item | File Name (`outputs/sp17b/`) | Description |
| :--- | :--- | :--- |
| **Fig. S1** | `figures/figS1_external_hydrodynamic_model_v5.{svg,pdf,png}` | Simulated rise in peak daily-mean water level (+4 to +35 cm across 9 gauges) under the overall 1997–2020 polder expansion scenario (reproduced from Liu & Cai, 2023, p. 21, Table 1). |
| **Table S1** | `supplementary/Table_S1_source_catalog_v5.csv` | Complete catalog of 24 primary local gazetteers, statutes, plans, emergency plans, procurement records, and regional surveys with page/clause locators. |
| **Table S2** | `supplementary/Table_S2_regional_engineering_profiles_v5.csv` | Source-separated multi-scale regional engineering statistics across basin surveys, external model scenarios, county/town gazetteers, and Shanghai 2023–2035 planning targets. |
| **Table S3** | `supplementary/Table_S3_wm_wg_paired_relations_v5.csv` | Structured WM–WG paired relational dataset (25 core relations / 55 expanded rows) preserving spatial-temporal bounds and link status. |
| **Table S4a** | `supplementary/Table_S4a_stations_1999_inventory_v5.csv` | Station-level 1999 registry across Miaojing, Genglou, and Shengxi joint polders (30 active stations + 1 retired station: build year, function, original registered category, kW, discharge, irrigated area). |
| **Table S4b** | `supplementary/Table_S4b_zhoushi_1989_1999_cost_electricity_v5.csv` | Annual 1989–1999 Zhoushi dual-scale nominal irrigation/drainage unit-cost and station irrigation electricity-consumption panel across Genglou and Miaojing. |

*(Additional internal workflow verification matrices and row-reconciliation files from earlier project stages remain permanently archived in the GitHub repository under `outputs/sp15b/`.)*
"""
    (REPO_ROOT / "docs" / "SP-17B_SUPPLEMENTARY_MATERIALS_v5.md").write_text(supp_md, encoding="utf-8")


def main() -> None:
    sp15b_figs = REPO_ROOT / "outputs" / "sp15b" / "figures"
    zhoushi_panel = read_csv(REPO_ROOT / "outputs" / "sp15b" / "supplementary" / "Table_S6b_zhoushi_1989_1999_cost_electricity_v4.csv")

    fig_paths: dict[str, dict[str, str]] = {}
    # Copy unchanged verified Fig. 1 and Fig. 3 into outputs/sp17b/figures/
    for src_stem, dst_stem in [
        ("fig1_study_area_v4", "fig1_study_area_v5"),
        ("fig3_regional_transformation_v4", "fig3_regional_transformation_v5"),
    ]:
        paths = {}
        for ext in ("svg", "pdf", "png"):
            dst = FIG_DIR / f"{dst_stem}.{ext}"
            shutil.copy2(sp15b_figs / f"{src_stem}.{ext}", dst)
            paths[ext] = str(dst.relative_to(REPO_ROOT)).replace("\\", "/")
        fig_paths[dst_stem] = paths

    # Copy core figure data CSVs
    for csv_f in (REPO_ROOT / "outputs" / "sp15b" / "figure_data").glob("*.csv"):
        if "fig6_governance_configurations" not in csv_f.name:
            shutil.copy2(csv_f, FDATA_DIR / csv_f.name)

    # Render calibrated v5 figures
    fig_paths["fig2_historical_evolution_v5"] = draw_v5_fig2()
    fig_paths["fig4_jiangping_event_v5"] = draw_v5_fig4()
    fig_paths["fig5_cross_case_profiles_v5"] = draw_v5_fig5(zhoushi_panel)
    fig_paths["fig6_baihe_2026_nested_governance_v5"] = draw_v5_fig6_baihe()
    fig_paths["figS1_external_hydrodynamic_model_v5"] = draw_v5_figS1()

    build_streamlined_supplementary_v5()

    manifest_rows = [
        ("Fig. 1", "Main Text", "fig1_study_area_v5", "§2.1", "Open Natural Earth + OSM layers; township administrative center coordinates", "Multi-scale study area positioning (YRD background -> Taihu Basin scope -> eastern-plain cases); author QGIS refinement deferred"),
        ("Fig. 2", "Main Text", "fig2_historical_evolution_v5", "§3", "County water gazetteers + historical scholarship + contemporary policy records", "Four-phase WM-WG evolution showing dominant historical directions alongside multi-tier coexistence & Phase IV RCS interface"),
        ("Fig. 3", "Main Text", "fig3_regional_transformation_v5", "§4.1", "Liu & Cai (2023); Gao & Lu (2004); Qingpu/Songjiang/Zhoushi gazetteers; Shanghai 2023-2035 Plan", "Source-separated regional hydraulic restructuring (1997-2020 basin shift, 80-93% consolidation, Shanghai 2035 planning targets)"),
        ("Fig. 4", "Main Text", "fig4_jiangping_event_v5", "§4.2", "Qingpu Water Conservancy Gazetteer (2006, pp. 182-183, 190-191, 231); fig4_jiangping_village_sluices.csv", "Event-level 1999-2000 Jiangping flood, dual-track boundary/polder works, 50/30/20% co-financing, sluice siting & 6-village committee"),
        ("Fig. 5", "Main Text", "fig5_cross_case_profiles_v5", "§4.3", "Table_S4a_stations_1999_inventory_v5.csv; Table_S4b_zhoushi_1989_1999_cost_electricity_v5.csv; Shengpu & Qingpu gazetteers", "Construction cash shares, 1999 station registry by function & kW share (20.0% vs 33.2%), Zhoushi 1989-99 dual-scale costs & electricity spread"),
        ("Fig. 6", "Main Text (ex-Fig. 7)", "fig6_baihe_2026_nested_governance_v5", "§4.4", "Baihe Town Flood Emergency Plan PDF (Qingbai Fu [2026] No. 15, §§2.3, 3.2, 4.4, 5.1, 5.6, 7.2, 8.4)", "Three-tier nested hydraulic hierarchy (prescribed 3.00/2.90/2.80 m triggers), four-tier command/budget & Huaqiao cross-provincial delegation"),
        ("Fig. S1", "Supplementary", "figS1_external_hydrodynamic_model_v5", "§4.1", "Liu & Cai (2023, p. 21, Table 1)", "External hydrodynamic scenario simulation of rises in peak daily-mean water level (+4 to +35 cm) under overall 1997-2020 polder expansion"),
    ]
    manifest_dicts = []
    for fnum, placement, stem, sec, src_data, claim in manifest_rows:
        p = fig_paths[stem]
        manifest_dicts.append({
            "figure_number": fnum,
            "placement": placement,
            "file_stem": stem,
            "manuscript_v5_section": sec,
            "data_sources": src_data,
            "analytical_claim": claim,
            "svg_path": p["svg"],
            "pdf_path": p["pdf"],
            "png_path": p["png"],
        })
    write_csv(OUT_DIR / "sp17b_figure_data_manifest.csv", list(manifest_dicts[0].keys()), manifest_dicts)

    ordered = [(f"{r['figure_number']} ({r['placement']})", REPO_ROOT / r["png_path"]) for r in manifest_dicts]
    build_contact_sheet(ordered, FIG_DIR / "sp17b_figure_contact_sheet.png")
    print(json.dumps({"v5_figures_built": len(manifest_dicts), "manifest": "outputs/sp17b/sp17b_figure_data_manifest.csv"}, indent=2))


if __name__ == "__main__":
    main()
