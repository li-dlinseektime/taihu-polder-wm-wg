"""SP-15B Synchronized v4 Figures (Figs. 1-7 + Figs. S1-S3), Supplementary Tables (S1-S6b),
Figure-Data-Claim Manifest, and Visual Contact Sheet.

Implements all Research Lead SP-15B rulings:
- 1 WM + 5 WG framework in NEW Fig. 6 (zero causal arrows or forced typological clusters;
  distinct places, periods, and realization states preserved).
- Coordinated Fig. 2 (no forced 1978/1979 basin-wide breakpoint; 2026 observation cutoff).
- Annotated Fig. 5 (1964/1971 clue & wuding context without claiming proven causation).
- Old Fig. 8 promoted to Fig. 7 (Baihe 2026 nested governance + 4-tier command/budget).
- Old Figs. 6 & 7 migrated to Supplementary Figs. S2 & S3.
- Exact unit conversions verified (Zhoushi 1,173.34 wan = 11.73M CNY; 493.50 wan = 4.94M CNY).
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
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, apply_journal_style

OUT_DIR = REPO_ROOT / "outputs" / "sp15b"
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
    with path.open("w", encoding="utf-8", newline="") as fh:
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


def draw_v4_fig2() -> dict[str, str]:
    """Fig. 2 v4: System-level WM & 5-WG Evolution Overview (coordinated with §3; no forced 1978/79 breakpoint; 2026 cutoff)."""
    apply_journal_style()
    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W * 1.18, 146.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 86)
    ax.axis("off")

    cols = [
        {
            "x": 12.0, "w": 14.0, "era": "Prelude", "dates": "5th c. BCE–7th c. CE",
            "sub": "Early reclamation &\nEastern Wu tuntian", "gran": "Coarse context",
            "gran_fc": "#ECEFF2", "gran_tc": "#475569", "morph_cap": "Scattered ditches",
            "wm": "• Localized marsh dikes &\n  transport corridors\n• No continuous basin-\n  wide polder network",
            "wg_auth": "• Intermittent Eastern Wu\n  military tuntian (3rd c.)\n  & local clearing\n• No basin water office",
            "wg_fin": "• Localized military &\n  agrarian labor\n• Internal accounting &\n  custody unrecorded",
            "border": "#94A3B8", "bg_wm": "#F8FAFC", "bg_wg1": "#FAF9F6", "bg_wg2": "#FBFBF9",
        },
        {
            "x": 27.6, "w": 16.0, "era": "Phase I", "dates": "c. 8th–early 12th c. CE",
            "sub": "Late Tang–Wuyue–\nNorthern Song (to 1127)", "gran": "Historical synthesis",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"], "morph_cap": "Gridded tangpu blocks",
            "wm": "• Gridded trunk canals &\n  large tangpu blocks\n• Tidal outlets & sluices\n• Early enclosure tension\n  (1119 Mao Lake)",
            "wg_auth": "• Wuyue Water Office &\n  regional Song Yongtian\n  Si trunk-river offices\n• 1069 Water Regulations",
            "wg_fin": "• Standing Liaoqian corps\n  (thousands of troops) &\n  imperial corvée\n• Unit custody unrecorded",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg1": "#FCF8F2", "bg_wg2": "#FDFBF7",
        },
        {
            "x": 45.2, "w": 16.8, "era": "Phase II", "dates": "1127–1949",
            "sub": "Southern Song–Yuan–\nMing–Qing–Republican", "gran": "Synthesis + county\nwater gazetteers",
            "gran_fc": "#E3EDF2", "gran_tc": PALETTE["navy"], "morph_cap": "Subdivided micro-polders",
            "wm": "• State trunk dredging\n  (Panlong Tang ≥17×)\n• Small polders for manual\n  bailing (1626 edict)\n• Qingpu: 2,195 polders\n  (early 1950s baseline)",
            "wg_auth": "• Layered co-governance:\n  imperial trunk levies\n  (1293, 1404, 1723–25)\n• Magistrates directing\n  gentry & constables",
            "wg_fin": "• 1430 Pingmifa → zhaotian\n  paifu & yeshi dianli\n  (1626, 1858)\n• Separate water officers;\n  wartime corvée limits",
            "border": PALETTE["navy"], "bg_wm": "#F4F8FA", "bg_wg1": "#FCF8F2", "bg_wg2": "#FDFBF7",
        },
        {
            "x": 63.6, "w": 17.2, "era": "Phase III (Core)", "dates": "1950s–2000",
            "sub": "Joint-polder consolidation\n(varied local timing)", "gran": "High-resolution\nprimary archives",
            "gran_fc": "#DCEAEF", "gran_tc": "#0F3D56", "morph_cap": "Consolidated joint polder",
            "wm": "• Post-1954 shock & pumps\n  (Zhoushi 1956 127→9;\n  Shengpu 1975 4 polders;\n  Qingpu 2,195→145)\n• Macro-control lines &\n  1990s water transfers",
            "wg_auth": "• County/municipal macro-\n  gate dispatch (Qingpu)\n• Diverging water stations\n  (1964 county-led vs.\n  Shengpu 1971 devolved)\n• 6-village committee (JP)",
            "wg_fin": "• Mixed capital: collective\n  cash/labor (Shengxi 76),\n  50/30/20% (JP 2000)\n• Task-sorted titles/ledgers\n• Uneven custody: Qingpu\n  theft vs. Shengpu ditches",
            "border": PALETTE["teal"], "bg_wm": "#EFF7F9", "bg_wg1": "#FBF5EA", "bg_wg2": "#FCF9F2",
        },
        {
            "x": 82.4, "w": 16.8, "era": "Phase IV", "dates": "2000s–2026 obs.*",
            "sub": "Urban multi-objective &\nrealization layers", "gran": "Independent contrasts\n(obs. cutoff 2026)",
            "gran_fc": PALETTE["sage_light"], "gran_tc": "#2F5233", "morph_cap": "Urban storage + exchange",
            "wm": "• Urban area share\n  40%→82% (1997–2020);\n  pumping 20,664 m³/s\n• Nested 3-tier polders;\n  flood + water exchange\n• 2035 storage targets*",
            "wg_auth": "• 2011 Basin Statute Art.45\n• Baihe 2026 4-tier HQ &\n  Huaqiao bilateral rule\n• Wujiang 2020 shudihua\n  town integration (122)\n• River Chief + 1+N+1",
            "wg_fin": "• Municipal/town budgets\n  (Wujiang 300M capex vs.\n  45.3M O&M; Baihe §7.2)\n• Outsourced O&M (SIP\n  2027–28 contract*)\n• No public SCADA logs",
            "border": PALETTE["olive"], "bg_wm": "#F3F8F3", "bg_wg1": "#F8F7F2", "bg_wg2": "#FAF9F5",
        },
    ]

    # Left Track Headers
    ax.text(5.8, 80.6, "Evidence\ngranularity", ha="center", va="center", fontsize=6.4, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.8, 72.0, "Chronology\n(not to scale)", ha="center", va="center", fontsize=6.2, fontweight="bold", color=PALETTE["slate"])
    ax.text(5.8, 60.0, "Conceptual\nmorphology\n(schematic;\nnot to scale)", ha="center", va="center", fontsize=5.7, fontweight="bold", color=PALETTE["slate"], linespacing=1.15)

    ax.add_patch(mpatches.Rectangle((0.6, 37.8), 10.2, 15.8, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.7, 45.7, "WM Dimension\n\nEngineering\nscale, tech &\nwater tasks",
            ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["navy"], linespacing=1.18)

    ax.add_patch(mpatches.Rectangle((0.6, 20.6), 10.2, 16.0, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.7, 28.6, "WG: Authority\n& Management\n\nDecision, dispatch\n& organizational\ntiers",
            ha="center", va="center", fontsize=6.1, fontweight="bold", color="#8A5210", linespacing=1.16)

    ax.add_patch(mpatches.Rectangle((0.6, 3.6), 10.2, 15.8, fc="#F6EFE6", ec="#9C6644", lw=0.75))
    ax.text(5.7, 11.5, "WG: Finance,\nRegistration,\nAccounting &\nCustody",
            ha="center", va="center", fontsize=6.1, fontweight="bold", color="#6F4518", linespacing=1.18)

    for idx, c in enumerate(cols):
        x, w = c["x"], c["w"]
        ls = "--" if idx == 4 else "-"
        ax.add_patch(mpatches.Rectangle((x, 78.0), w, 5.2, fc=c["gran_fc"], ec=c["border"], lw=0.6))
        ax.text(x + w / 2, 80.6, c["gran"], ha="center", va="center", fontsize=5.8, fontweight="bold", color=c["gran_tc"], linespacing=1.12)

        ax.add_patch(mpatches.Rectangle((x, 67.4), w, 9.6, fc=PALETTE["white"], ec=c["border"], lw=0.85))
        ax.text(x + w / 2, 75.1, c["era"], ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["ink"])
        ax.text(x + w / 2, 72.7, c["dates"], ha="center", va="center", fontsize=5.35, fontweight="bold", color=c["border"])
        ax.text(x + w / 2, 69.5, c["sub"], ha="center", va="center", fontsize=5.55, color=PALETTE["slate"], linespacing=1.12)

        draw_morphology_schematic(ax, x, 55.4, w, 10.5, idx)
        ax.text(x + w / 2, 54.3, c["morph_cap"], ha="center", va="center", fontsize=5.35, style="italic", color=PALETTE["slate"])

        ax.add_patch(mpatches.Rectangle((x, 37.8), w, 15.8, fc=c["bg_wm"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 52.8, c["wm"], ha="left", va="top", fontsize=5.55, color=PALETTE["ink"], linespacing=1.22)

        ax.add_patch(mpatches.Rectangle((x, 20.6), w, 16.0, fc=c["bg_wg1"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 35.8, c["wg_auth"], ha="left", va="top", fontsize=5.55, color=PALETTE["ink"], linespacing=1.22)

        ax.add_patch(mpatches.Rectangle((x, 3.6), w, 15.8, fc=c["bg_wg2"], ec=c["border"], lw=0.75, linestyle=ls))
        ax.text(x + 0.55, 18.6, c["wg_fin"], ha="left", va="top", fontsize=5.55, color=PALETTE["ink"], linespacing=1.22)

        if idx < len(cols) - 1:
            gx = x + w + 0.8
            ax.text(gx, 72.2, "//", ha="center", va="center", fontsize=7.4, fontweight="bold", color="#64748B")
            if idx == 2:
                ax.annotate("", xy=(gx + 0.7, 45.7), xytext=(gx - 0.7, 45.7),
                            arrowprops=dict(arrowstyle="-|>", color=PALETTE["terracotta"], lw=1.2))
            elif idx == 3:
                ax.plot([gx, gx], [3.6, 65.8], color=PALETTE["olive"], lw=0.95, ls=":")
            else:
                ax.annotate("", xy=(gx + 0.65, 45.7), xytext=(gx - 0.65, 45.7),
                            arrowprops=dict(arrowstyle="->", color="#94A3B8", lw=0.8))

    ax.text(
        12.0, 1.3,
        "*Observation cutoff is 2026; Shanghai's 2035 spatial targets and SIP's signed 2027–2028 O&M contract represent ex-ante plans and future service terms.\n"
        "Phase III retains internal jurisdiction-specific transitions (1956–2000) without imposing a uniform 1978/1979 basin-wide institutional breakpoint.",
        ha="left", va="center", fontsize=5.55, color=PALETTE["slate"], linespacing=1.22,
    )
    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return save_fig(fig, "fig2_historical_evolution_v4")


def draw_v4_fig5(zhoushi_panel: list[dict]) -> dict[str, str]:
    """Fig. 5 v4: Quantitative profiles with restrained institutional-context callouts (no causal over-claim)."""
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

    # Panel A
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

    axA.text(0, 102.5, "356,600 CNY cash\n(+214,000 gong*)", ha="center", va="bottom", fontsize=6.5, fontweight="bold", color="#2d3748")
    axA.text(1, 102.5, "7.446M CNY cash\n(excl. Qingkun dike)", ha="center", va="bottom", fontsize=6.5, fontweight="bold", color="#2d3748")

    axA.set_xticks(x)
    axA.set_xticklabels(cases, fontsize=7.4)
    axA.set_xlim(-0.58, 1.58)
    axA.set_ylim(0, 118)
    axA.set_ylabel("Share of Nominal Cash Expenditure (%)")
    axA.set_title("A. Construction Cash Mobilization\n(*Non-Monetized Labor Shown Separately)", loc="left")
    axA.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=6.9)

    # Panel B1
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
    axB1.barh(y_pos + h/2, pd_st, h, color="#1e3a8a", label="State: Pure drainage")
    axB1.barh(y_pos + h/2, du_st, h, left=pd_st, color="#3b82f6", label="State: Dual (drain+irr)")
    axB1.barh(y_pos + h/2, pd_co, h, left=pd_st+du_st, color="#b45309", label="Collective: Pure drainage")
    axB1.barh(y_pos + h/2, du_co, h, left=pd_st+du_st+pd_co, color="#f59e0b", label="Collective: Dual")
    axB1.barh(y_pos - h/2, pi_st, h, color="#93c5fd", edgecolor="#1e3a8a", hatch="///", label="State: Pure irrigation")
    axB1.barh(y_pos - h/2, pi_co, h, left=pi_st, color="#fde68a", edgecolor="#b45309", hatch="///", label="Collective: Pure irrigation")

    for i, (dr_s, dr_t, ir_s, ir_t) in enumerate([(8, 8, 1, 7), (6, 7, 0, 0), (1, 5, 1, 3)]):
        axB1.text(dr_t + 0.18, y_pos[i] + h/2, f"Drain-cap: {dr_s}/{dr_t} state", va="center", fontsize=6.9, fontweight="bold", color="#1e3a8a")
        lbl_ir = f"Pure-irr: {ir_t-ir_s}/{ir_t} coll." if ir_t > 0 else "Pure-irr: 0"
        axB1.text(ir_t + 0.18, y_pos[i] - h/2, lbl_ir, va="center", fontsize=6.7, color="#6b7280")

    axB1.set_yticks(y_pos)
    axB1.set_yticklabels(polders, fontsize=7.6)
    axB1.set_xlim(0, 16.0)
    axB1.set_ylim(-0.6, 3.7)
    axB1.set_xlabel("Active Station Count (1999; 1 retired excl.)")
    axB1.set_title("B1. 1999 Active Stations by Function & Title", loc="left")
    axB1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), frameon=True, facecolor="white", framealpha=0.95, fontsize=5.7, ncol=2, columnspacing=0.8, handletextpad=0.4)

    # Panel B2
    axB2 = fig.add_subplot(gs[1, 1])
    xB = np.arange(3)
    count_state_pct = [100.0, 85.7, 20.0]
    kw_state_pct = [100.0, 88.0, 33.2]
    axB2.bar(xB - 0.19, count_state_pct, 0.34, color="#2563eb", label="State % of drainage-capable COUNT")
    axB2.bar(xB + 0.19, kw_state_pct, 0.34, color="#0d9488", label="State % of known electric POWER (kW)")
    for i, (c_v, k_v) in enumerate(zip(count_state_pct, kw_state_pct)):
        axB2.text(i - 0.19, c_v + 2.5, f"{c_v:.0f}%" if c_v == 100 else f"{c_v:.1f}%", ha="center", fontsize=6.9, color="#1e40af", fontweight="bold")
        axB2.text(i + 0.19, k_v + 2.5, f"{k_v:.0f}%" if k_v == 100 else f"{k_v:.1f}%", ha="center", fontsize=6.9, color="#0f766e", fontweight="bold")
    axB2.annotate("Shengxi: 1959 state Yuejin\n= 140/422 kW (33.2% kW);\nall 6 post-1971 built = coll.\n(1971 devolution clue)",
                  xy=(2.19, 38.0), xytext=(2.20, 86), ha="center",
                  arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0),
                  fontsize=5.7, bbox=dict(boxstyle="round,pad=0.25", fc="#f0fdfa", ec="#0d9488", lw=0.8))
    axB2.set_xlim(-0.55, 2.98)
    axB2.set_xticks(xB)
    axB2.set_xticklabels(["Miaojing\n(345 kW)", "Genglou*\n(250 kW+37hp)", "Shengxi\n(422 kW)"], fontsize=7.2)
    axB2.set_ylim(0, 126)
    axB2.set_ylabel("State-Registered Share (%)")
    axB2.set_title("B2. Station Count Share vs. Electric kW Share", loc="left")
    axB2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, fontsize=6.5)

    # Panel C1 & C2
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
    axC1.set_title("C1. Zhoushi Dual-Scale Costs (1989–1999)\n(Context: town wuding station contracting)", loc="left", fontsize=8.4)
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
    return save_fig(fig, "fig5_cross_case_profiles_v4")


def draw_v4_new_fig6() -> dict[str, str]:
    """NEW Fig. 6: Multi-Tiered and Task-Differentiated Governance Configurations across
    1 WM Dimension + 5 WG Dimensions.

    Strictly honors Research Lead SP-15B §2 & §5:
    - Preserves distinct places, periods, and evidence realization states.
    - NO causal arrows and NO typological grouping brackets implying unproven causation/classification.
    - Separates Qingpu macro-control gates (1991-2000), Jiangping polder (1999-2000), and Qingpu county O&M (2000).
    - Separates Zhoushi 1964 county-led record from unstated 1989/1998 leadership and bounded wuding scope.
    - Marks 2026 observation cutoff cleanly (2027-28 future contract; 2035 plan target).
    """
    # Realization state styles: (fill_hex, border_hex, linestyle, short_tag)
    ST = {
        "act": ("#e6f4f1", "#0f766e", "-", "Act"),      # Documented action / archive record
        "reg": ("#e8f0fe", "#1d4ed8", "-", "Reg"),      # Registry / structural / fiscal record
        "rul": ("#f3e8ff", "#6d28d9", "-", "Rule"),     # Prescribed rule / official plan
        "fut": ("#fef3c7", "#b45309", "-", "Plan/Fut"), # Ex-ante plan / signed future contract
        "gap": ("#f8fafc", "#94a3b8", "--", "Unrec"),   # Not recorded in examined archives
    }

    # Columns: Place/Period | WM Scale & Tasks | WG1 Decision & Dispatch | WG2 Fiscal & Resources | WG3 Facility Reg. & Mgmt | WG4 Economic Accounting | WG5 Execution & Custody
    rows_data = [
        (
            "Qingpu Macro-Control\n(Qingsong Line,\n1991–2000)",
            ("85.1 km control line;\n68 locks, 9 large sluices;\nflood & water transfer", "act"),
            ("Municipal & County Flood\nHQ direct orders (1991,\n1994, 1996, 1998–2000)", "act"),
            ("County/municipal public\ncapital works (5 planned\npump stations unbuilt)", "reg"),
            ("County-managed sluices;\nland titling & management\nzones (mid-1980s+)", "reg"),
            ("Not disaggregated at\nindividual sluice level\nin examined gazetteer", "gap"),
            ("Annual/biannual county\noverhauls; rated staff\npost responsibility", "act"),
        ),
        (
            "Jiangping Polder &\nQingpu County Context*\n(1999–2000)",
            ("Jiangping: 746.93 ha*\n6-village merge (15.6 km\ndikes, 5 stn., 8 sluices)", "act"),
            ("Town–county design;\n6-village cadre committee\n(post-2000 dispatch unrec.)", "act"),
            ("7.446M CNY: 50% mun. /\n30% county / 20% town\n(separate Qingkun >0.8M)", "reg"),
            ("Public-funded polder\nassets; village gate rules\n& staffing assigned", "act"),
            ("Committee set drainage\nfee-sharing principles;\nactual ledgers unrecorded", "gap"),
            ("JP post-2000 unrecorded;\nCounty context (145 p.):\noff-season theft risk", "act"),
        ),
        (
            "Zhoushi Town:\nMiaojing & Genglou\n(1964–1999)",
            ("1956: 127→9 joint polders;\n22 active stations (1999);\ndrainage & irrigation", "act"),
            ("1964: county-led dual\nleadership (post-89/98\nunstated); 1991 34 stn.", "act"),
            ("1949–99: 11.73M CNY\n(42.1% state subsidy);\npost-83 town ag. fund", "reg"),
            ("1999 drain-cap: 14/15\nstate-run (guoying);\nMiaojing irr.: 6/7 coll.", "reg"),
            ("Dual-scale ledger (89–99):\npolder drn. vs. station irr.\n(wuding contract context)", "reg"),
            ("Annual wuding contracts\n(coverage bounded);\n1999 town flood breach", "rul"),
        ),
        (
            "Shengpu Town:\nShengxi Joint Polder\n(1964–1999)",
            ("1975: 4 joint polders;\nShengxi 11,217 mu; 1976\nnorth 5,000-mu rebuild", "act"),
            ("1964 county-led → 1971\ndevolution to commune;\n1995 unified pump start", "act"),
            ("1976: 356.6k CNY (31.4%\ncounty + 68.6% local)\n+ 214,000 gong labor", "reg"),
            ("1999 drain-cap: 4/5 coll.\n(1959 state Yuejin = 33.2%\nkW); town tech. oversight", "reg"),
            ("Project cash/labor closed;\nmulti-year station fee\nledgers unrecorded", "gap"),
            ("Annual Oct. segment-\ncontracted ditch custody\n& 1999 52-sluice repair", "act"),
        ),
        # --- CONTEMPORARY DIVIDER AFTER INDEX 3 ---
        (
            "Wujiang District\n(Cui & Sun, 2022;\nYunxi 2025)",
            ("122 joint polders, 505\nstations, 1,842 m³/s;\nflood + water circulation", "act"),
            ("Pre-2020: 3 elevation-\nstratified modes → 2020\ntown shudihua; 2025 rev.", "act"),
            ("2021: 300M CNY capex vs.\n45.28M CNY O&M & 595\nstaff (fiscal squeeze)", "act"),
            ("Water stations merged\ninto town gov.; technician\naging & multi-hatting", "act"),
            ("District-level aggregate\nexpenditure reported;\npolder accounts unrec.", "gap"),
            ("1+N+1 patrol (1,275/yr);\nflood-over-circulation &\nO&M lag noted", "act"),
        ),
        (
            "Baihe Town, Qingpu\n(2026 Official Plan,\nobs. cutoff 2026)",
            ("3-tier nesting: Qingsong\n→ Jiangping (11,486 mu)\n→ Renzi; 2 Huaqiao units", "rul"),
            ("4-tier HQ command; Town\nHQ direct dispatch; 3.00 /\n2.9 / 2.8 m triggers", "rul"),
            ("Routine command & IT in\ntown fiscal budget (§7.2);\nrelief links upper funds", "rul"),
            ("Wusong gates: 2 district +\n16 town; 2 Huaqiao units\nrun by Jiangsu protocol", "rul"),
            ("Budgetary mandate stated;\npost-event expenditure\naccounting unrecorded", "gap"),
            ("Pro-unit dike upkeep +\nvillage defense; property\nco. urban drainage", "rul"),
        ),
        (
            "Shanghai & SIP\n(2023–2026 docs;\n2027–28 / 2035*)",
            ("SH 302→270 (2035*),\nwater +15.5%; SIP 31 rep.\n& 33 bundled facilities", "fut"),
            ("2011 Basin Statute Art.45;\nSH 2023 voluntary guide\n(control-zone dispatch)", "rul"),
            ("SIP Lot B: 13.82M CNY\ncontract (2027–28*); Xiu-\nzhou 111.1M budget target", "fut"),
            ("Town oversight + water\nstation mgmt + contracted\nO&M (guanyang fenli)", "fut"),
            ("Public tender & budget\ntargets published; actual\nO&M audits unrecorded", "gap"),
            ("SIP 60% pre-flood repair\nwork vol. (Mar 2025);\nLot B delivery in 2027–28*", "act"),
        ),
    ]

    # Save structured figure data CSV for full data binding
    fdata_rows = []
    for r in rows_data:
        fdata_rows.append({
            "place_period_unit": r[0].replace("\n", " "),
            "wm_scale_tasks": r[1][0].replace("\n", " "),
            "wm_state": r[1][1],
            "wg1_decision_dispatch": r[2][0].replace("\n", " "),
            "wg1_state": r[2][1],
            "wg2_fiscal_resources": r[3][0].replace("\n", " "),
            "wg2_state": r[3][1],
            "wg3_facility_mgmt": r[4][0].replace("\n", " "),
            "wg3_state": r[4][1],
            "wg4_economic_accounting": r[5][0].replace("\n", " "),
            "wg4_state": r[5][1],
            "wg5_execution_custody": r[6][0].replace("\n", " "),
            "wg5_state": r[6][1],
        })
    write_csv(FDATA_DIR / "fig6_governance_configurations_v4.csv", list(fdata_rows[0].keys()), fdata_rows)

    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(15.4, 8.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.25, 8.55)
    ax.axis("off")

    # Column geometry (sum = 99.0 from x=0.5 to x=99.5)
    col_specs = [
        (0.5, 13.0, "Bounded Place &\nPeriod Unit", "#0f172a"),
        (13.8, 14.0, "WM Dimension\nEngineering Scale & Tasks", "#1b4965"),
        (28.1, 14.2, "WG-1\nDecision & Dispatch", "#1e3a5f"),
        (42.6, 14.0, "WG-2\nFiscal & Resource Mob.", "#1e3a5f"),
        (56.9, 14.1, "WG-3\nFacility Reg. & Mgmt", "#1e3a5f"),
        (71.3, 14.0, "WG-4\nEconomic Accounting", "#1e3a5f"),
        (85.6, 13.9, "WG-5\nExecution & Custody", "#1e3a5f"),
    ]

    # Top Group Banners (WM vs 5 WG)
    ax.add_patch(FancyBboxPatch((13.8, 8.12), 14.0, 0.36, boxstyle="square,pad=0", fc="#2a7b88", ec="none"))
    ax.text(20.8, 8.30, "WATER MANAGEMENT (WM)", ha="center", va="center", color="white", fontsize=6.2, fontweight="bold")
    ax.add_patch(FancyBboxPatch((28.1, 8.12), 71.4, 0.36, boxstyle="square,pad=0", fc="#8a5210", ec="none"))
    ax.text(63.8, 8.30, "FIVE INSTITUTIONAL WATER GOVERNANCE (WG) DIMENSIONS", ha="center", va="center", color="white", fontsize=6.9, fontweight="bold")

    # Column headers
    for cx, cw, ctitle, ccol in col_specs:
        ax.add_patch(FancyBboxPatch((cx, 7.42), cw, 0.66, boxstyle="square,pad=0", fc=ccol, ec="white", lw=0.6))
        ax.text(cx + cw / 2, 7.75, ctitle, ha="center", va="center", color="white", fontsize=7.1, fontweight="bold", linespacing=1.15)

    # Row Y positions (leave a clean labeled divider band between historical rows 0-3 and contemporary rows 4-6)
    row_ys = [6.36, 5.34, 4.32, 3.30, 2.02, 1.00, -0.02]
    row_h = 0.94

    # Historical vs Contemporary section divider band (strictly chronological/source boundary, NO causal arrow)
    ax.add_patch(FancyBboxPatch((0.5, 3.01), 99.0, 0.24, boxstyle="square,pad=0", fc="#eef2f6", ec="#cbd5e1", lw=0.6))
    ax.text(50.0, 3.13, "INDEPENDENT CONTEMPORARY INSTITUTIONAL CONTRASTS (OBSERVATION CUTOFF: 2026; NO CONTINUOUS HISTORICAL BOUNDARY ASSUMED)",
            ha="center", va="center", fontsize=6.4, fontweight="bold", color="#334155")

    for ridx, rdata in enumerate(rows_data):
        y = row_ys[ridx]
        # Left place/period label box
        lbl_fc = "#f1f5f9" if ridx < 4 else "#f3f7f2"
        lbl_ec = "#475569" if ridx < 4 else "#4d774e"
        ax.add_patch(FancyBboxPatch((0.5, y), 13.0, row_h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc=lbl_fc, ec=lbl_ec, lw=0.9))
        ax.text(7.0, y + row_h / 2, rdata[0], ha="center", va="center", fontsize=6.8, fontweight="bold", color="#0f172a", linespacing=1.18)

        # 6 dimension cells
        for cidx in range(1, 7):
            cx, cw = col_specs[cidx][0], col_specs[cidx][1]
            txt, st_code = rdata[cidx]
            fc, ec, ls, tag = ST[st_code]
            ax.add_patch(FancyBboxPatch((cx, y), cw, row_h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                        fc=fc, ec=ec, lw=0.95, ls=ls))
            # Subtle realization badge in top-right corner
            badge_w = 2.6 if len(tag) <= 4 else 3.6
            ax.add_patch(FancyBboxPatch((cx + cw - badge_w - 0.15, y + row_h - 0.21), badge_w, 0.17,
                                        boxstyle="round,pad=0.01,rounding_size=0.04", fc=ec, ec="none", alpha=0.88))
            ax.text(cx + cw - badge_w / 2 - 0.15, y + row_h - 0.125, tag, ha="center", va="center",
                    fontsize=4.8, fontweight="bold", color="white")
            ax.text(cx + 0.35, y + row_h * 0.43, txt, ha="left", va="center", fontsize=6.05, color="#1e293b", linespacing=1.18)

    # Legend strip & scientific boundary note
    leg_y = -0.58
    ax.text(0.5, leg_y, "Realization State Key:", ha="left", va="center", fontsize=6.5, fontweight="bold", color="#1e293b")
    leg_items = [
        (13.2, "act", "Act = Documented action / archive report"),
        (33.8, "reg", "Reg = Registry / fiscal / ledger record"),
        (53.0, "rul", "Rule = Prescribed plan / statutory rule"),
        (71.5, "fut", "Plan/Fut = Ex-ante 2035 plan / 2027–28 contract*"),
        (13.2, "gap", "Unrec = Not recorded in examined archives (dashed; ≠ institutional failure)"),
    ]
    for lx, code, ltxt in leg_items[:4]:
        fc, ec, ls, _ = ST[code]
        ax.add_patch(FancyBboxPatch((lx, leg_y - 0.10), 1.4, 0.20, boxstyle="round,pad=0.01,rounding_size=0.03", fc=fc, ec=ec, lw=0.9, ls=ls))
        ax.text(lx + 1.8, leg_y, ltxt, ha="left", va="center", fontsize=6.1, color="#334155")
    fc, ec, ls, _ = ST["gap"]
    ax.add_patch(FancyBboxPatch((13.2, leg_y - 0.40), 1.4, 0.20, boxstyle="round,pad=0.01,rounding_size=0.03", fc=fc, ec=ec, lw=0.9, ls=ls))
    ax.text(15.0, leg_y - 0.30, leg_items[4][2], ha="left", va="center", fontsize=6.1, color="#334155")
    ax.text(50.8, leg_y - 0.30, "*JP 746.93 ha = end-1999 baseline; 2027–28 & 2035 are future horizons. No causal arrows or forced typologies.",
            ha="left", va="center", fontsize=5.8, style="italic", color="#475569")

    return save_fig(fig, "fig6_governance_configurations_v4")


def draw_v4_fig7() -> dict[str, str]:
    """Fig. 7 v4 (promoted from old Fig. 8): Baihe 2026 Three-Tier Nested Hydraulic Hierarchy & Four-Tier Command."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(13.2, 6.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 63)
    ax.axis("off")

    def box(x, y, w, h, fc, ec, title, lines, ls="-", lw=1.4, title_color="#1a202c", line_step=2.05):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=0.9",
                           facecolor=fc, edgecolor=ec, linestyle=ls, linewidth=lw)
        ax.add_patch(p)
        ax.text(x + 1.1, y + h - 2.1, title, fontsize=8.1, fontweight="bold", color=title_color)
        for idx, ln in enumerate(lines):
            ax.text(x + 1.1, y + h - 4.3 - idx * line_step, ln, fontsize=6.9, color="#2d3748")

    box(1.2, 17.8, 56.3, 42.6, "#eef5fb", "#2b6cb0",
        "TIER 1: Qingsong Grand Control Zone (Primary Control Envelope)",
        ["• Regional flood-control zone covering northwestern Baihe Town",
         "• Wusong River perimeter: 2 district-managed + 16 town-managed control pump-gates",
         "• Town totals (§2.3.1): 17,770 mu controlled; 19 pump-gates (30 units, 30.55 m³/s); 53.3 km dikes"],
        lw=1.6, title_color="#1e4e8c")

    box(3.2, 19.8, 52.3, 28.8, "#dcebf7", "#2c5282",
        "TIER 2: Jiangping Polder (Secondary Polder)  [Pre-Drawdown: 3.00 m]",
        ["• Largest secondary polder in Baihe: 11,486 mu (= 765.73 ha) in 2026 official plan",
         "• Prescribed trigger (§4.4.2): Start pumps to pre-draw interior water level at 3.00 m",
         "• Contrast: 5 smaller Qingsong Tier-2 polders (Hongqi, Caijiabang, Xugou, Weilou,",
         "  Zhoujing) trigger pre-drawdown earlier at 2.90 m due to smaller channel storage"],
        lw=1.4, title_color="#1a365d")

    box(5.4, 21.6, 47.9, 13.8, "#fef5e7", "#c05621",
        "TIER 3: Renzi Polder (Nested Inside Jiangping)  [Pump Start: 2.80 m]",
        ["• Spans Jiangnan & Taiping villages; low ground elevation 2.9–3.2 m",
         "• Localized inner waterlogging risk prior to external river warning stages",
         "• Prescribed trigger (§4.4.2): Start pumps when Jiangping interior level reaches 2.8 m",
         "• Outside automatic scope of Shanghai 2023 Voluntary Guidelines (Tier-1 & Tier-2 only)"],
        lw=1.5, title_color="#9c4221")

    box(1.2, 2.0, 56.3, 13.5, "#f0fff4", "#2f855a",
        "Cross-Boundary & Outer-Zone Polders (§4.4.2, Baihe 2026 Plan)",
        ["• 2 Baihe Tier-2 polders physically inside Jiangsu Huaqiao Grand Polder → operated by",
         "  Jiangsu Province under a bilateral joint flood-control agreement",
         "• 1 Tier-2 polder (Zhupu, 268 mu) outside Qingsong closes gates when Dongdaying pumps",
         "• Internal document discrepancy retained: §2.3.1 cites 8 Tier-2 polders vs. §4.4.2 lists 9"],
        lw=1.3, title_color="#22543d")

    box(61.0, 36.2, 37.8, 24.2, "#f7fafc", "#2b6cb0",
        "Prescribed Four-Tier Command & Budget (2026 Plan)",
        ["• Municipal/District: Alerts & emergency termination (§5.6.2);",
         "  District Flood HQ receives town plan filings (§8.4)",
         "• Town Flood HQ: Unified/direct engineering dispatch (§5.1.3);",
         "  routine command & IT funded in town fiscal budget (§7.2.2)",
         "• Town Urban Construction Ctr.: Hydrology (Xiaozhaotun Port",
         "  2.8/3.0/3.2 m) & polder drainage guidance (§3.2, §4.4.2)",
         "• Frontline split: Pro-unit dike upkeep + village defense (§4.4.1);",
         "  property co. urban drainage; prescribed rule (no storm logs)"],
        lw=1.4, title_color="#1a365d", line_step=2.02)

    box(61.0, 20.0, 37.8, 14.3, "#fff5f5", "#c53030",
        "Superseded 2022 Official Plan (Unarchived)",
        ["• Qingbai Fu [2022] No. 12 was formally promulgated",
         "  (22 Jun 2022) but portal URLs now return HTTP 404",
         "• Unarchived 2022-only clauses excluded from findings:",
         "  - 11,204 mu figure (vs. 11,486 mu in 2026 PDF)",
         "  - Taiping dedicated manager & Water Station wording"],
        ls="--", lw=1.3, title_color="#9b2c2c", line_step=1.92)

    box(61.0, 2.0, 37.8, 16.0, "#faf5ff", "#6b46c1",
        "Jiangping Reported Area Across Four Documents",
        ["• End-1999 pre-consolidation baseline (Gazetteer):",
         "  746.93 ha (≈11,204 mu; regional total area, p. 182)",
         "• 2022 official plan (HTTP 404): 11,204 mu (unarchived)",
         "• 2023 planning opinion: 7.82 km² (11,730 mu)",
         "• 2026 official plan (archived): 11,486 mu (765.73 ha)",
         "→ Shared name does not imply static surveyed boundary"],
        ls=":", lw=1.4, title_color="#553c9a", line_step=1.88)

    ax.annotate("", xy=(57.8, 48.0), xytext=(60.7, 48.0), arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.annotate("", xy=(55.8, 34.0), xytext=(60.7, 41.5), arrowprops=dict(arrowstyle="->", color="#2c5282", lw=1.2, ls="--"))
    return save_fig(fig, "fig7_baihe_2026_nested_governance_v4")


def draw_v4_figS2() -> dict[str, str]:
    """Fig. S2 (migrated from old Main-Text Fig. 6): Historical Evidentiary Visibility Audit Matrix."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "pdf.fonttype": 42})
    groups = [
        ("1. Capital Consolidation Projects\n(Shengxi 1976, Jiangping 2000, Sangtian)",
         "Explicit pairing\n(4 rel., 8 rows)", "Construction\nreported", "Mixed: Shengxi/JP built;\nSangtian 1963 merge & 1960s\nminimal → 1976 rebuild", "#2563eb", "#0d9488", "#d97706"),
        ("2. Jiangping 6-Village Consolidation\n(Qingpu, 1999–2000)",
         "Explicit pairing\n(3 rel., 3 rows)", "Committee formed;\npost-2000 logs\nunrecorded", "Design 180.2 mm/24h;\n2000 crop/factory report;\npost-2000 unrecorded", "#2563eb", "#64748b", "#d97706"),
        ("3. Qingkun Regional Boundary Dike\n(7.1 km separate regional works)",
         "Explicit pairing\n(1 rel., 1 row)", "Completed\n(>0.8M CNY)", "Separate regional dike\n(excl. from JP 7.446M)", "#2563eb", "#0d9488", "#94a3b8"),
        ("4. Early Xietang Small-Polder Repair\n(1950 pre-transfer context)",
         "Explicit pairing\n(1 rel., 1 row)", "Relief work\nreported", "Isolated from Sangtian\n(1959 transfer boundary)", "#2563eb", "#0d9488", "#94a3b8"),
        ("5. 1999 Drainage-Capable Stations\n(Miaojing, Genglou & Shengxi)",
         "Explicit pairing\n(3 rel.*, 5 rows)", "1991/95 town\nmobilization;\ndispatch unrec.", "Zhoushi 1999 town breach\n(town context, not polder\nstation attribution)", "#2563eb", "#64748b", "#d97706"),
        ("6. Pure-Irrigation Stations\n(Miaojing 1999; Sangtian village)",
         "Explicit pairing\n(2 rel.*, 2 rows)", "Miaojing 6/7 coll.;\nSangtian 4 village\n(1999 status unrec.)", "No independent yield or\nwater-efficiency audit", "#2563eb", "#94a3b8", "#94a3b8"),
        ("7. Zhoushi Dual-Scale Cost Panel\n(1989–1999 nominal fee vs. kWh/mu)",
         "Ledger fact + 1\ncandidate link (2 rows)", "Tariff edicts\nunrecorded", "Observed +0.12/+0.03/0.00\nnominal spread vs. kWh/mu\n(pricing cause candidate)", "#dc2626", "#94a3b8", "#d97706"),
        ("8. Routine O&M & Canal Custody\n(Shengpu/Zhoushi; cross-county Qingpu)",
         "Upper-tier rules\n(4 rel., 4 rows)", "Shengpu ditch O&M\n& 52 sluices (1999);\nZhoushi rules", "Cross-county evidence:\nQingpu 2000 off-season\nneglect/theft (145 polders)", "#7c3aed", "#0d9488", "#dc2626"),
    ]
    fig, ax = plt.subplots(figsize=(12.8, 7.3))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.15, len(groups) + 0.65)
    ax.axis("off")
    ax.text(0.5, len(groups) + 0.35, "Supplementary Figure S2. Historical Relational Coding & Three-Dimension Evidentiary Visibility Audit (1950–2000)",
            fontsize=9.0, fontweight="bold", color="#0f172a")

    cols = [(0.5, 34.5, "Historical Unit / Governance Task Group (1950–2000)"),
            (36.0, 17.5, "1. Structural Alignment"),
            (54.5, 20.5, "2. Operational Practice"),
            (76.0, 23.5, "3. Outcome / Context Record")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(groups) - 0.55), cw, 0.52, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(groups) - 0.29, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (label, s_txt, o_txt, out_txt, c1, c2, c3) in enumerate(groups):
        y = len(groups) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.92, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.text(1.2, y + 0.46, label, va="center", fontsize=7.4, fontweight="bold", color="#1f2937")
        for cx, cw, txt, col in [(36.0, 17.5, s_txt, c1), (54.5, 20.5, o_txt, c2), (76.0, 23.5, out_txt, c3)]:
            is_missing = col == "#94a3b8"
            ls = "--" if is_missing else "-"
            fc_cell = "#ffffff" if is_missing else col + "18"
            ax.add_patch(FancyBboxPatch((cx + 0.4, y + 0.08), cw - 0.8, 0.76, boxstyle="round,pad=0.05,rounding_size=0.12",
                                        fc=fc_cell, ec=col, lw=1.0, ls=ls))
            ax.text(cx + cw/2, y + 0.46, txt, ha="center", va="center", fontsize=6.7, color="#1f2937")

    ax.text(0.5, -0.98, "*Summarizes 18 unique historical core relations (13 explicit, 4 bounded-scope, 1 candidate) expanding to 26 paired rows (Miaojing station relation spans Groups 5 & 6).\nDashed cells denote unrecorded archival evidence rather than low institutional fit; full ID-level crosswalk in Supplementary Table S5.",
            fontsize=6.9, color="#4a5568", style="italic")
    return save_fig(fig, "figS2_historical_visibility_audit_v4")


def draw_v4_figS3() -> dict[str, str]:
    """Fig. S3 (migrated from old Main-Text Fig. 7): Contemporary Realization-State Audit Crosswalk (obs. cutoff 2026)."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "pdf.fonttype": 42})
    rows = [
        ("1. Statutory Baseline", "Contextual Statute\n(National decree)", "Taihu Basin Regulations\nArts. 39–40 & 45 (Decree No. 604, 2011)",
         "Binding national framework; aggregate\n1997–2020 trends do not test compliance", "#1e3a8a"),
        ("2. Reported Consultation", "Paired Database\n(1 explicit rel., 1 row)", "Wujiang Yunxi Urban Polder\nPost-Typhoon Co-may Review (Aug 2025)",
         "Single problem-triggered multi-tier review;\ndistinct from standing mechanism or dispatch", "#0f766e"),
        ("3. Reported Repair Progress", "Contextual Agency\nProgress Report", "Suzhou Industrial Park\n31 Gate-Pump Stations (Mar 2025)",
         "60% of pre-flood repair work volume only\n(automation reported separately; ≠ flood outcome)", "#0d9488"),
        ("4. Prescribed Rules &\n    Technical Guides", "1 explicit DB rel. + Guide\n+ Baihe 2026 PDF (3 rel.)", "Shanghai 2023 Voluntary Guide,\nWuxi Xibei 2022, Baihe 2026 Plan*",
         "Formal dispatch triggers & nested duties\n(Shanghai guide voluntary); execution logs unrec.", "#2563eb"),
        ("5. Ex-Ante Plans & Budgets", "1 bounded-scope DB rel.\n+ Contextual Budget", "Shanghai 2023–35 Plan (+15.48% water)\n& Jiaxing Xiuzhou 2024 Targets",
         "Pre-implementation 2035 spatial & fiscal targets\n(unverified realization ≠ non-execution)", "#7c3aed"),
        ("6. Signed Future Contract", "Paired Database\n(1 explicit rel., 2 rows)", "Suzhou Industrial Park Lot B O&M\n(33 facilities; 2027–2028 term)",
         "Contract signed Dec 2026 (13.82M CNY);\nservice execution falls in future 2027–2028 term", "#d97706"),
        ("7. Candidate / Unarchived\n    Links", "Paired Database\n(3 candidate rel., 6 rows)", "Shanghai 2023→Jiangping scope;\nXibei Flood–EOD; Baihe 2022 Official Plan†",
         "Scope-candidate links & formerly issued 2022\nplan (HTTP 404, unarchived); excl. from findings", "#dc2626"),
    ]
    fig, ax = plt.subplots(figsize=(13.4, 6.9))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.2, len(rows) + 0.65)
    ax.axis("off")
    ax.text(0.5, len(rows) + 0.35, "Supplementary Figure S3. Realization-State Audit of Contemporary Taihu Polder Documents (Observation Cutoff: 2026)",
            fontsize=9.0, fontweight="bold", color="#0f172a")

    cols = [(0.5, 22.0, "Realization State"),
            (23.2, 19.3, "Evidence Provenance"),
            (43.2, 26.8, "Contemporary Instruments (2011–2026 obs.)"),
            (70.7, 28.8, "Documented Scope & Interpretive Limit")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(rows) - 0.55), cw, 0.52, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(rows) - 0.29, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (strat, prov, inst, limit_txt, col) in enumerate(rows):
        y = len(rows) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.90, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.add_patch(FancyBboxPatch((0.9, y + 0.10), 21.2, 0.70, boxstyle="round,pad=0.04,rounding_size=0.10",
                                    fc=col + "20", ec=col, lw=1.1))
        ax.text(11.5, y + 0.45, strat, ha="center", va="center", fontsize=7.1, fontweight="bold", color=col)
        ax.text(23.8, y + 0.45, prov, va="center", fontsize=6.8, color="#334155")
        ax.text(43.8, y + 0.45, inst, va="center", fontsize=6.9, color="#1f2937", fontweight="bold")
        ax.text(71.3, y + 0.45, limit_txt, va="center", fontsize=6.7, color="#374151")

    ax.text(0.5, -1.02, "*Observation cutoff is 2026 (SIP Lot B covers future 2027–2028 term; Shanghai Plan targets 2035). †Qingbai Fu [2022] No. 12 was formally issued then removed online (HTTP 404).\nCovers all 7 contemporary DB relations (11 rows) + 3 contextual documents + 3 Baihe 2026 relations (Table S5).",
            fontsize=6.8, color="#4a5568", style="italic")
    return save_fig(fig, "figS3_contemporary_realization_audit_v4")


def build_contact_sheet(ordered_pngs: list[tuple[str, Path]], out_path: Path) -> None:
    fig, axes = plt.subplots(5, 2, figsize=(14, 18), dpi=200)
    axes_flat = axes.flatten()
    for ax, (title, p) in zip(axes_flat, ordered_pngs):
        img = Image.open(p)
        ax.imshow(img)
        ax.set_title(title, fontsize=9.5, fontweight="bold", loc="left", pad=4)
        ax.axis("off")
    plt.tight_layout(pad=0.8)
    fig.savefig(out_path, dpi=200, facecolor="white")
    plt.close(fig)


def sync_supplementary_tables_v4() -> None:
    src_supp = REPO_ROOT / "outputs" / "sp13c" / "supplementary"
    for src_name, dst_name in [
        ("Table_S2_coding_rules_and_data_dictionary_v3_1.csv", "Table_S2_coding_rules_and_data_dictionary_v4.csv"),
        ("Table_S3_full_wm_wg_paired_relations_v3_1.csv", "Table_S3_full_wm_wg_paired_relations_v4.csv"),
        ("Table_S4_outcome_evidence_inventory_v3_1.csv", "Table_S4_outcome_evidence_inventory_v4.csv"),
        ("Table_S6a_stations_1999_station_level_v3_1.csv", "Table_S6a_stations_1999_station_level_v4.csv"),
        ("Table_S6b_zhoushi_1989_1999_cost_electricity_v3_1.csv", "Table_S6b_zhoushi_1989_1999_cost_electricity_v4.csv"),
    ]:
        shutil.copy2(src_supp / src_name, SUPP_DIR / dst_name)

    # Update Table S1 v4: add Cui & Sun (2022) and newly elevated locator notes on H00-02 p.303-304 & H00-03 p.154-155
    s1 = read_csv(src_supp / "Table_S1_source_catalog_v3_1.csv")
    cols_s1 = list(s1[0].keys())
    for r in s1:
        if r["source_id"] == "H00-02":
            r["verification_and_scope_notes"] += " [SP-15B incremental: Ch. 9 pp. 303-304 (PDF pp. 339-340) Qingsong macro-control sluice dispatch orders (1991, 1994, 1996, 1998-2000) staged in NVPK_02.]"
        elif r["source_id"] == "H00-03":
            r["verification_and_scope_notes"] += " [SP-15B incremental: Ch. 5 pp. 154-155 (PDF pp. 188-189) water station evolution (1964 county-led; post-89/98 unstated), 1949-99 investment 11.73M CNY (42.1% state), and post-1980 wuding contracts staged in NVPK_01.]"
        elif r["source_id"] == "M11_BAIHE_2026":
            r["verification_and_scope_notes"] += " [SP-15B incremental: PDF pp. 4, 6, 11, 14, 24, 28, 31 four-tier command, direct dispatch, and town budget (§7.2.2) clauses staged in NVPK_03.]"
    if not any(r["source_id"] == "EXT_CUI_SUN_2022" for r in s1):
        s1.append({
            "source_id": "EXT_CUI_SUN_2022",
            "source_family_id": "FAM_WUJIANG_PRACTITIONER_2022",
            "title": "吴江长三角生态绿色一体化发展示范区圩区工程管理思考 (Cui & Sun, 2022)",
            "source_type": "peer_reviewed_practitioner_journal",
            "epistemic_nature": "published_practitioner_empirical_assessment",
            "publication_or_issue_date": "2022-09",
            "archive_status": "full_text_verified_local_print_pdf",
            "public_locator_or_archive_note": "Water Resources Development Research, 22(9), 65-68. DOI: 10.13928/j.cnki.wrdr.2022.09.014",
            "sha256": "published_journal_doi_verified",
            "verification_and_scope_notes": "Full-text verified print PDF (pp. 65-68); Wujiang 122 joint polders, pre-2020 3 modes -> 2020 shudihua town consolidation (595 staff, 45.28M CNY vs. 300M capex), 1+N+1 patrols (1,275/yr), technician multi-hatting. Staged in NVPK_04.",
        })
    write_csv(SUPP_DIR / "Table_S1_source_catalog_v4.csv", cols_s1, s1)

    # Update Table S5 v4: remap old Fig. 6 -> Fig. S2 and old Fig. 7 -> Fig. S3 cleanly
    s5 = read_csv(src_supp / "Table_S5_relation_row_figure_reconciliation_v3_1.csv")
    cols_s5 = list(s5[0].keys())
    for r in s5:
        r["figure_group_targets"] = (
            r["figure_group_targets"]
            .replace("Fig. 6:", "Fig. S2:")
            .replace("Fig. 7:", "Fig. S3:")
        )
        r["notes"] = r["notes"].replace("Fig. 6", "Fig. S2").replace("Fig. 7", "Fig. S3")
    write_csv(SUPP_DIR / "Table_S5_relation_row_figure_reconciliation_v4.csv", cols_s5, s5)


def main() -> None:
    sp13c_figs = REPO_ROOT / "outputs" / "sp13c" / "figures"
    zhoushi_panel = read_csv(REPO_ROOT / "outputs" / "sp13c" / "supplementary" / "Table_S6b_zhoushi_1989_1999_cost_electricity_v3_1.csv")

    fig_paths: dict[str, dict[str, str]] = {}
    # Copy unchanged verified SP-13C figures (Fig. 1, Fig. 3, Fig. 4, Fig. S1)
    for src_stem, dst_stem in [
        ("fig1_study_area", "fig1_study_area_v4"),
        ("fig3_regional_transformation", "fig3_regional_transformation_v4"),
        ("fig4_jiangping_event", "fig4_jiangping_event_v4"),
        ("figs1_external_hydrodynamic_model", "figS1_external_hydrodynamic_model_v4"),
    ]:
        paths = {}
        for ext in ("svg", "pdf", "png"):
            dst = FIG_DIR / f"{dst_stem}.{ext}"
            shutil.copy2(sp13c_figs / f"{src_stem}.{ext}", dst)
            paths[ext] = str(dst.relative_to(REPO_ROOT)).replace("\\", "/")
        fig_paths[dst_stem] = paths

    # Copy core figure data CSVs from SP-11C / SP-13C into outputs/sp15b/figure_data/
    sp11c_fd = REPO_ROOT / "outputs" / "sp11c" / "figure_data"
    if sp11c_fd.exists():
        for csv_f in sp11c_fd.glob("*.csv"):
            shutil.copy2(csv_f, FDATA_DIR / csv_f.name)
    shutil.copy2(REPO_ROOT / "outputs" / "sp13c" / "supplementary" / "Table_S6a_stations_1999_station_level_v3_1.csv", FDATA_DIR / "fig5b_stations_1999_v4.csv")
    shutil.copy2(REPO_ROOT / "outputs" / "sp13c" / "supplementary" / "Table_S6b_zhoushi_1989_1999_cost_electricity_v3_1.csv", FDATA_DIR / "fig5c_zhoushi_panel_v4.csv")

    # Render updated/new v4 figures
    fig_paths["fig2_historical_evolution_v4"] = draw_v4_fig2()
    fig_paths["fig5_cross_case_profiles_v4"] = draw_v4_fig5(zhoushi_panel)
    fig_paths["fig6_governance_configurations_v4"] = draw_v4_new_fig6()
    fig_paths["fig7_baihe_2026_nested_governance_v4"] = draw_v4_fig7()
    fig_paths["figS2_historical_visibility_audit_v4"] = draw_v4_figS2()
    fig_paths["figS3_contemporary_realization_audit_v4"] = draw_v4_figS3()

    sync_supplementary_tables_v4()

    # Build Figure-Data-Claim Manifest
    manifest_rows = [
        ("Fig. 1", "Main Text", "fig1_study_area_v4", "§2.2", "Open Natural Earth + OSM layers; township centroid coordinates", "Multi-scale study area positioning (YRD -> Taihu -> eastern cases); non-GIS centroids"),
        ("Fig. 2", "Main Text", "fig2_historical_evolution_v4", "§3", "SP-10A historical profiles + SP-15B system synthesis (no forced 1978/79 split)", "System-level WM & 5-WG long-term evolution (8th c. CE–2026 obs.; 2035 plans)"),
        ("Fig. 3", "Main Text", "fig3_regional_transformation_v4", "§4.1", "Liu & Cai (2023); Gao & Lu (2004); H00-01..04; Shanghai M04/M05", "Source-separated regional WM shifts (basin 1997–2020, counties, Shanghai 2035)"),
        ("Fig. 4", "Main Text", "fig4_jiangping_event_v4", "§4.2", "H00-02 pp. 182–183, 190–191, 231; fig4_jiangping_village_sluices.csv", "Intact 1999–2000 Jiangping flood -> consolidation -> 50/30/20% -> 8 sluices -> 6-village committee"),
        ("Fig. 5", "Main Text", "fig5_cross_case_profiles_v4", "§4.3", "fig5b_stations_1999_v4.csv; fig5c_zhoushi_panel_v4.csv; V01 B42; H00-02 p.183", "Construction cash shares, 1999 station function/title/kW (33.2%), Zhoushi 1989–99 cost vs. kWh"),
        ("Fig. 6", "Main Text (NEW)", "fig6_governance_configurations_v4", "§4.3, §4.4, §5.1", "fig6_governance_configurations_v4.csv; SP-15A institutional matrix + SP-15B calibrations", "Multi-tiered, task-differentiated governance across 1 WM + 5 WG dimensions (no causal arrows)"),
        ("Fig. 7", "Main Text (ex-Fig. 8)", "fig7_baihe_2026_nested_governance_v4", "§4.4", "Baihe 2026 Official Plan PDF (Qingbai Fu [2026] No. 15, §§2.3, 3.2, 4.4, 5.1, 5.6, 7.2, 8.4)", "Baihe 3-tier hydraulic nesting (3.00/2.9/2.8 m), 4-tier command, town budget, Huaqiao protocol"),
        ("Fig. S1", "Supplementary", "figS1_external_hydrodynamic_model_v4", "§4.1, §5.2", "Liu & Cai (2023, p. 21, Table 1)", "External hydrodynamic model of 1997–2020 maximum daily mean water-level rises (+4 to +35 cm)"),
        ("Fig. S2", "Supplementary (ex-Fig. 6)", "figS2_historical_visibility_audit_v4", "§2.4, §4.3", "Table_S3_v4.csv; Table_S5_v4.csv (18 unique historical rel. -> 26 rows)", "Historical three-dimension evidentiary visibility audit (dashed cells = unrecorded, ≠ low fit)"),
        ("Fig. S3", "Supplementary (ex-Fig. 7)", "figS3_contemporary_realization_audit_v4", "§2.4, §4.4", "Table_S3_v4.csv; Table_S5_v4.csv (7 contemp. DB rel. + 3 contextual + 3 Baihe 2026)", "Contemporary seven-tier realization-state audit (observation cutoff 2026; 2027–28 / 2035 future)"),
    ]
    manifest_dicts = []
    for fnum, placement, stem, sec, src_data, claim in manifest_rows:
        p = fig_paths[stem]
        manifest_dicts.append({
            "figure_number": fnum,
            "placement": placement,
            "file_stem": stem,
            "manuscript_v4_section": sec,
            "data_sources": src_data,
            "analytical_claim": claim,
            "svg_path": p["svg"],
            "pdf_path": p["pdf"],
            "png_path": p["png"],
        })
    write_csv(OUT_DIR / "sp15b_figure_data_manifest.csv", list(manifest_dicts[0].keys()), manifest_dicts)

    # Render contact sheet of all 10 figures
    ordered = [(f"{r['figure_number']} ({r['placement']})", REPO_ROOT / r["png_path"]) for r in manifest_dicts]
    build_contact_sheet(ordered, FIG_DIR / "sp15b_figure_contact_sheet.png")

    print(json.dumps({"figures_built": len(manifest_dicts), "manifest": "outputs/sp15b/sp15b_figure_data_manifest.csv"}, indent=2))


if __name__ == "__main__":
    main()
