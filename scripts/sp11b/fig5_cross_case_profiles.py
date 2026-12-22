"""Render Fig. 5: Cross-Case Institutional and Quantitative Profiles (3 Panels A, B, C).

Panel A: Contrasting capital-mobilization configurations (Shengxi North 1976 vs. Jiangping Main 2000;
         NO arrow implying linear transition; original unit '214,000 gong' preserved).
Panel B: 1999 Comparable Active Drainage-Capable Fixed Pumping Station Ownership
         (showing exact numerators/denominators; ownership != dispatch authority).
Panel C: Zhoushi 1989-1999 Dual-Scale Nominal Cost Accounting Series (single-station irrigation vs.
         joint-polder drainage in nominal CNY/mu + separate subplot for Miaojing irrigated area in mu,
         never merging mixed units).
Outputs: outputs/sp11b/figures/fig5_cross_case_profiles.{svg,pdf,png}
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11b" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11b" / "figures"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def render_fig5() -> dict[str, str]:
    apply_journal_style()
    fin = read_csv(FDATA / "fig5a_construction_financing.csv")
    own = read_csv(FDATA / "fig5b_1999_station_ownership.csv")
    pnl = read_csv(FDATA / "fig5c_zhoushi_cost_panel_1989_1999.csv")

    fig = plt.figure(figsize=(DOUBLE_COL_W, 138.0 * MM_TO_IN), dpi=450)
    outer = fig.add_gridspec(2, 1, height_ratios=[0.98, 1.12], hspace=0.44)

    # --- Top Row: Panel A (Capital Configurations) & Panel B (1999 Station Ownership) ---
    gs_top = outer[0].subgridspec(1, 2, width_ratios=[1.04, 1.0], wspace=0.46)

    # Panel A: Two Contrasting Capital Configurations (100% Horizontal Stacked Bars, NO temporal arrow)
    ax_a = fig.add_subplot(gs_top[0, 0])
    sx_rows = [r for r in fin if "Shengxi" in r["case_label"]]
    jp_rows = [r for r in fin if "Jiangping" in r["case_label"]]

    sx_cols = [PALETTE["navy"], PALETTE["teal"], PALETTE["amber"], "#E2B46E"]
    jp_cols = [PALETTE["navy"], PALETTE["sky"], "#94A3B8"]

    # Draw Shengxi (y=1) and Jiangping (y=0) cleanly separated
    left = 0.0
    for r, col in zip(sx_rows, sx_cols):
        sh = float(r["share_pct"])
        ax_a.barh(1.0, sh, left=left, height=0.44, color=col, edgecolor=PALETTE["white"], lw=0.7)
        if sh >= 12:
            short_lbl = r["source_tier"].replace("Upper-tier public (County)", "County").replace("Commune & brigade", "Commune").replace("Production team pooling", "Prod. team").replace("Member self-financing", "Members")
            ax_a.text(left + sh / 2, 1.0, f"{short_lbl}\n{sh:.1f}%", ha="center", va="center",
                      fontsize=5.55, fontweight="bold", color=PALETTE["white"] if col in (PALETTE["navy"], PALETTE["teal"]) else PALETTE["ink"])
        left += sh

    left = 0.0
    for r, col in zip(jp_rows, jp_cols):
        sh = float(r["share_pct"])
        ax_a.barh(0.0, sh, left=left, height=0.44, color=col, edgecolor=PALETTE["white"], lw=0.7)
        short_lbl = r["source_tier"].replace(" subsidy", "").replace(" self-raised", "")
        ax_a.text(left + sh / 2, 0.0, f"{short_lbl}\n{sh:.0f}%", ha="center", va="center",
                  fontsize=6.0, fontweight="bold", color=PALETTE["white"] if col == PALETTE["navy"] else PALETTE["ink"])
        left += sh

    ax_a.axhline(0.5, color="#CBD5E1", lw=0.7, ls=":")
    ax_a.set_yticks([1.0, 0.0])
    ax_a.set_yticklabels([
        "Shengxi North (1976)\n5,000 mu sub-polder\n0.3566M CNY\n+ 214,000 gong",
        "Jiangping Main (2000)\n6-village polder\n7.446M CNY\n(Qingkun dike excl.)",
    ], fontsize=6.3)
    ax_a.set_xlim(0, 100)
    ax_a.set_xlabel("Share of reported nominal construction capital (%)", fontsize=7.2)
    ax_a.set_title("Contrasting capital configurations (non-longitudinal)", fontsize=7.5, fontweight="bold", pad=6)
    ax_a.text(
        50, -0.34,
        "Different jurisdictions, scales & eras (no linear shift);\nclosed funding ≠ verified construction efficiency.",
        ha="center", va="top", fontsize=5.5, color=PALETTE["slate"], style="italic", linespacing=1.18,
    )
    ax_a.set_ylim(-0.72, 1.46)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)
    ax_a.grid(axis="x", alpha=0.4)
    add_panel_label(ax_a, "A", x=-0.38, y=1.06)

    # Panel B: 1999 Comparable Active Drainage-Capable Fixed Pumping Station Ownership
    ax_b = fig.add_subplot(gs_top[0, 1])
    y_b = np.arange(len(own))[::-1]
    st_n = [int(r["state_count"]) for r in own]
    co_n = [int(r["collective_count"]) for r in own]
    tot_n = [int(r["total_drainage_capable"]) for r in own]
    st_pct = [s / t * 100 for s, t in zip(st_n, tot_n)]
    co_pct = [c / t * 100 for c, t in zip(co_n, tot_n)]

    ax_b.barh(y_b, st_pct, height=0.50, color=PALETTE["navy"], edgecolor=PALETTE["white"], label="State-owned (guoying / guoyou)")
    ax_b.barh(y_b, co_pct, left=st_pct, height=0.50, color=PALETTE["amber"], edgecolor=PALETTE["white"], label="Collective-owned (jiti)")

    for yi, sn, cn, tn, sp, cp in zip(y_b, st_n, co_n, tot_n, st_pct, co_pct):
        if sn > 0:
            ax_b.text(sp / 2, yi, f"{sn}/{tn}", ha="center", va="center", fontsize=6.8, fontweight="bold", color=PALETTE["white"])
        if cn > 0:
            ax_b.text(sp + cp / 2, yi, f"{cn}/{tn}", ha="center", va="center", fontsize=6.8, fontweight="bold", color=PALETTE["white"])
        ax_b.text(102.0, yi, f"n = {tn}", ha="left", va="center", fontsize=6.5, fontweight="bold", color=PALETTE["ink"])

    ax_b.set_yticks(y_b)
    compact_own_lbls = [
        r["polder_label"].replace(", Kunshan", "").replace(", Suzhou", "") for r in own
    ]
    ax_b.set_yticklabels(compact_own_lbls, fontsize=6.5)
    ax_b.set_xlim(0, 118)
    ax_b.set_xticks([0, 25, 50, 75, 100])
    ax_b.set_xlabel("Share of active drainage-capable stations (%)", fontsize=7.2)
    ax_b.set_title("1999 facility registry ownership (not dispatch authority)", fontsize=7.5, fontweight="bold", pad=6)
    ax_b.legend(loc="lower center", bbox_to_anchor=(0.45, -0.35), ncol=2, fontsize=6.0, frameon=False)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="x", alpha=0.4)
    add_panel_label(ax_b, "B", x=-0.26, y=1.06)

    # --- Bottom Row: Panel C (Zhoushi 1989-1999 Dual-Scale Nominal Cost Series + Separate Area Subplot) ---
    gs_bot = outer[1].subgridspec(1, 2, width_ratios=[1.55, 0.85], wspace=0.25)

    years = [int(r["year"]) for r in pnl]
    gl_irr = [float(r["gl_irr_cost_cny_mu"]) for r in pnl]
    mj_irr = [float(r["mj_irr_cost_cny_mu"]) for r in pnl]
    gl_drn = [float(r["gl_drain_cost_cny_mu"]) for r in pnl]
    mj_drn = [float(r["mj_drain_cost_cny_mu"]) for r in pnl]
    mj_area = [float(r["mj_irr_area_mu"]) for r in pnl]
    gl_area = [float(r["gl_irr_area_mu"]) for r in pnl]

    # C1: Nominal unit costs (CNY/mu) — strictly homogeneous unit (nominal CNY/mu)
    ax_c1 = fig.add_subplot(gs_bot[0, 0])
    ax_c1.axvspan(1995.7, 1999.3, color=PALETTE["ochre_light"], alpha=0.55, zorder=0)
    ax_c1.plot(years, gl_irr, marker="o", ms=3.8, color=PALETTE["navy"], lw=1.35, label="Genglou Station — irrigation (single-station)")
    ax_c1.plot(years, mj_irr, marker="s", ms=3.6, color=PALETTE["teal"], lw=1.25, ls="--", label="Miaojing Station — irrigation (single-station)")
    ax_c1.plot(years, gl_drn, marker="^", ms=3.8, color=PALETTE["amber"], lw=1.25, label="Genglou Joint Polder — drainage (joint-polder)")
    ax_c1.plot(years, mj_drn, marker="D", ms=3.4, color=PALETTE["terracotta"], lw=1.20, ls=":", label="Miaojing Joint Polder — drainage (joint-polder)")

    ax_c1.text(1997.5, 2.2, "1996–99 identical\nnominal irrigation costs\n(unverified hypothesis)",
               ha="center", va="bottom", fontsize=5.8, color="#8A5210", fontweight="bold", linespacing=1.15)
    ax_c1.set_xlim(1988.6, 1999.5)
    ax_c1.set_xticks(years)
    ax_c1.set_xticklabels([str(y) for y in years], fontsize=6.3, rotation=28)
    ax_c1.set_ylim(0, 29.0)
    ax_c1.set_ylabel("Nominal unit cost (CNY / mu)", fontsize=7.4)
    ax_c1.set_xlabel("Year (Zhoushi Town Gazetteer, p. 149; nominal, non-deflated)", fontsize=7.0)
    ax_c1.set_title("Zhoushi dual-scale nominal cost accounting (1989–1999)", fontsize=7.7, fontweight="bold", pad=5)
    ax_c1.legend(loc="upper left", fontsize=6.0, frameon=True, facecolor=(1, 1, 1, 0.88), edgecolor=PALETTE["border"])
    ax_c1.spines["top"].set_visible(False)
    ax_c1.spines["right"].set_visible(False)
    ax_c1.grid(True, alpha=0.4)
    add_panel_label(ax_c1, "C", x=-0.12, y=1.06)

    # C2: Separate Irrigated Area Subplot (mu — kept strictly separate from CNY/mu!)
    ax_c2 = fig.add_subplot(gs_bot[0, 1])
    ax_c2.plot(years, gl_area, marker="o", ms=3.5, color=PALETTE["navy"], lw=1.2, label="Genglou Station")
    ax_c2.plot(years, mj_area, marker="s", ms=3.5, color=PALETTE["teal"], lw=1.3, ls="--", label="Miaojing Station")
    ax_c2.annotate(
        "1995→96 drop\n(1,259→607 mu;\ncompeting causes\nindeterminate)",
        xy=(1996, 607), xytext=(1990.0, 420),
        fontsize=5.7, color=PALETTE["slate"], linespacing=1.15,
        arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.7),
    )
    ax_c2.set_xlim(1988.6, 1999.5)
    ax_c2.set_xticks([1989, 1991, 1993, 1995, 1997, 1999])
    ax_c2.set_xticklabels(["1989", "1991", "1993", "1995", "1997", "1999"], fontsize=6.3, rotation=28)
    ax_c2.set_ylim(300, 1720)
    ax_c2.set_ylabel("Reported irrigated area (mu)", fontsize=7.3)
    ax_c2.set_xlabel("Year (separate unit: mu)", fontsize=7.0)
    ax_c2.set_title("Station irrigated area context", fontsize=7.6, fontweight="bold", pad=5)
    ax_c2.legend(loc="upper right", fontsize=6.0, frameon=False)
    ax_c2.spines["top"].set_visible(False)
    ax_c2.spines["right"].set_visible(False)
    ax_c2.grid(True, alpha=0.4)

    plt.subplots_adjust(left=0.14, right=0.985, top=0.93, bottom=0.09)
    return save_pub_figure(fig, FIG_OUT, "fig5_cross_case_profiles")


if __name__ == "__main__":
    print(render_fig5())
