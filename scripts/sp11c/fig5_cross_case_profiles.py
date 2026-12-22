"""Render SP-11C Fig. 5: Cross-Case Institutional and Quantitative Profiles (Panels A, B, C).

SP-11C Scientific & Visual Refinements:
- Unified color semantics across panels (Navy/Teal = public/state/irrigation; Amber/Terracotta = collective/drainage).
- Overlapping 1996-1999 Genglou & Miaojing irrigation series rendered with hollow Navy rings framing solid Teal squares
  so BOTH coincident series remain visibly distinct at identical coordinates.
- Annotation explicitly separates observed ledger fact (1996-99 identical nominal irrigation costs) from the unverified
  institutional-cause hypothesis.
- Area types explicitly differentiated (sub-polder controlled area vs. station irrigated area).
Outputs: outputs/sp11c/figures/fig5_cross_case_profiles.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11c" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11c" / "figures"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def render_fig5() -> dict[str, str]:
    apply_journal_style()
    fin = read_csv(FDATA / "fig5a_construction_financing.csv")
    own = read_csv(FDATA / "fig5b_1999_station_ownership.csv")
    pnl = read_csv(FDATA / "fig5c_zhoushi_cost_panel_1989_1999.csv")

    fig = plt.figure(figsize=(DOUBLE_COL_W, 140.0 * MM_TO_IN), dpi=450)
    outer = fig.add_gridspec(2, 1, height_ratios=[0.98, 1.15], hspace=0.45)

    # --- Top Row: Panel A (Capital Configurations) & Panel B (1999 Station Ownership) ---
    gs_top = outer[0].subgridspec(1, 2, width_ratios=[1.04, 1.0], wspace=0.46)

    # Panel A: Consistent public (cool blues) vs. collective/member (warm ambers) palette
    ax_a = fig.add_subplot(gs_top[0, 0])
    sx_rows = [r for r in fin if "Shengxi" in r["case_label"]]
    jp_rows = [r for r in fin if "Jiangping" in r["case_label"]]

    sx_cols = [PALETTE["navy"], "#D49B4B", PALETTE["amber"], "#E9C78F"]  # Public blue vs. 3 collective/member warm tones
    jp_cols = [PALETTE["navy"], PALETTE["teal"], PALETTE["sky"]]          # All 3 public fiscal tiers in cool blues

    left = 0.0
    for r, col in zip(sx_rows, sx_cols):
        sh = float(r["share_pct"])
        ax_a.barh(1.0, sh, left=left, height=0.44, color=col, edgecolor=PALETTE["white"], lw=0.7)
        short_lbl = r["source_tier"].replace("Upper-tier public (County)", "County").replace("Commune & brigade", "Commune").replace("Production team pooling", "Prod. team").replace("Member self-financing", "Members")
        ax_a.text(left + sh / 2, 1.0, f"{short_lbl}\n{sh:.1f}%", ha="center", va="center",
                  fontsize=5.55, fontweight="bold", color=PALETTE["white"] if col in (PALETTE["navy"], PALETTE["amber"]) else PALETTE["ink"])
        left += sh

    left = 0.0
    for r, col in zip(jp_rows, jp_cols):
        sh = float(r["share_pct"])
        ax_a.barh(0.0, sh, left=left, height=0.44, color=col, edgecolor=PALETTE["white"], lw=0.7)
        short_lbl = r["source_tier"].replace(" subsidy", "").replace(" self-raised", "")
        ax_a.text(left + sh / 2, 0.0, f"{short_lbl}\n{sh:.0f}%", ha="center", va="center",
                  fontsize=6.0, fontweight="bold", color=PALETTE["white"] if col in (PALETTE["navy"], PALETTE["teal"]) else PALETTE["ink"])
        left += sh

    ax_a.axhline(0.5, color="#CBD5E1", lw=0.7, ls=":")
    ax_a.set_yticks([1.0, 0.0])
    ax_a.set_yticklabels([
        "Shengxi North (1976)\n5,000 mu sub-polder\n0.3566M CNY\n+ 214,000 gong",
        "Jiangping Main (2000)\n746.93 ha (6 villages)\n7.446M CNY\n(Qingkun dike excl.)",
    ], fontsize=6.25)
    ax_a.set_xlim(0, 100)
    ax_a.set_xlabel("Share of reported nominal construction capital (%)", fontsize=7.2)
    ax_a.set_title("Contrasting capital configurations (non-longitudinal)", fontsize=7.5, fontweight="bold", pad=6)
    ax_a.text(
        50, -0.34,
        "Blue = public fiscal tiers; Amber = collective/member tiers.\nDifferent jurisdictions, scales & eras; closed funding ≠ efficiency.",
        ha="center", va="top", fontsize=5.45, color=PALETTE["slate"], style="italic", linespacing=1.18,
    )
    ax_a.set_ylim(-0.75, 1.46)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)
    ax_a.grid(axis="x", alpha=0.4)
    add_panel_label(ax_a, "A", x=-0.38, y=1.06)

    # Panel B: 1999 Active Drainage-Capable Fixed Pumping Station Ownership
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
    compact_own_lbls = [r["polder_label"].replace(", Kunshan", "").replace(", Suzhou", "") for r in own]
    ax_b.set_yticklabels(compact_own_lbls, fontsize=6.5)
    ax_b.set_xlim(0, 118)
    ax_b.set_xticks([0, 25, 50, 75, 100])
    ax_b.set_xlabel("Share of active drainage-capable stations (%)", fontsize=7.2)
    ax_b.set_title("1999 facility registry ownership (≠ dispatch authority)", fontsize=7.5, fontweight="bold", pad=6)
    ax_b.legend(loc="lower center", bbox_to_anchor=(0.45, -0.36), ncol=2, fontsize=6.0, frameon=False)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="x", alpha=0.4)
    add_panel_label(ax_b, "B", x=-0.26, y=1.06)

    # --- Bottom Row: Panel C (Zhoushi 1989-1999 Dual-Scale Nominal Cost Series + Separate Irrigated Area) ---
    gs_bot = outer[1].subgridspec(1, 2, width_ratios=[1.55, 0.85], wspace=0.25)

    years = [int(r["year"]) for r in pnl]
    gl_irr = [float(r["gl_irr_cost_cny_mu"]) for r in pnl]
    mj_irr = [float(r["mj_irr_cost_cny_mu"]) for r in pnl]
    gl_drn = [float(r["gl_drain_cost_cny_mu"]) for r in pnl]
    mj_drn = [float(r["mj_drain_cost_cny_mu"]) for r in pnl]
    mj_area = [float(r["mj_irr_area_mu"]) for r in pnl]
    gl_area = [float(r["gl_irr_area_mu"]) for r in pnl]

    ax_c1 = fig.add_subplot(gs_bot[0, 0])
    ax_c1.axvspan(1995.7, 1999.3, color=PALETTE["ochre_light"], alpha=0.55, zorder=0)
    # Use larger open Navy circle for Genglou + smaller filled Teal square for Miaojing so coincident 1996-99 values remain BOTH visible!
    ax_c1.plot(years, gl_irr, marker="o", ms=5.6, mfc=PALETTE["white"], mec=PALETTE["navy"], mew=1.35,
               color=PALETTE["navy"], lw=1.45, zorder=3, label="Genglou Station — irrigation (single-station)")
    ax_c1.plot(years, mj_irr, marker="s", ms=3.1, mfc=PALETTE["teal"], mec=PALETTE["teal"],
               color=PALETTE["teal"], lw=1.15, ls="--", zorder=4, label="Miaojing Station — irrigation (single-station)")
    ax_c1.plot(years, gl_drn, marker="^", ms=3.9, color=PALETTE["amber"], lw=1.25, zorder=3, label="Genglou Joint Polder — drainage (joint-polder)")
    ax_c1.plot(years, mj_drn, marker="D", ms=3.3, color=PALETTE["terracotta"], lw=1.20, ls=":", zorder=4, label="Miaojing Joint Polder — drainage (joint-polder)")

    ax_c1.text(
        1997.5, 1.5,
        "1996–99: identical nominal\nirrigation costs (observed fact;\ninstitutional cause unverified)",
        ha="center", va="bottom", fontsize=5.55, color="#8A5210", fontweight="bold", linespacing=1.15,
    )
    ax_c1.set_xlim(1988.6, 1999.5)
    ax_c1.set_xticks(years)
    ax_c1.set_xticklabels([str(y) for y in years], fontsize=6.3, rotation=28)
    ax_c1.set_ylim(0, 29.0)
    ax_c1.set_ylabel("Nominal unit cost (CNY / mu)", fontsize=7.4)
    ax_c1.set_xlabel("Year (Zhoushi Town Gazetteer, p. 149; nominal, non-deflated)", fontsize=6.9)
    ax_c1.set_title("Zhoushi dual-scale nominal cost accounting (1989–1999)", fontsize=7.6, fontweight="bold", pad=5)
    ax_c1.legend(loc="upper left", fontsize=5.9, frameon=True, facecolor=(1, 1, 1, 0.90), edgecolor=PALETTE["border"])
    ax_c1.spines["top"].set_visible(False)
    ax_c1.spines["right"].set_visible(False)
    ax_c1.grid(True, alpha=0.4)
    add_panel_label(ax_c1, "C", x=-0.12, y=1.06)

    # C2: Separate Irrigated Area Context (explicitly irrigated area in mu, distinct from drainage area)
    ax_c2 = fig.add_subplot(gs_bot[0, 1])
    ax_c2.plot(years, gl_area, marker="o", ms=4.2, mfc=PALETTE["white"], mec=PALETTE["navy"], mew=1.2,
               color=PALETTE["navy"], lw=1.25, label="Genglou Station")
    ax_c2.plot(years, mj_area, marker="s", ms=3.4, color=PALETTE["teal"], lw=1.25, ls="--", label="Miaojing Station")
    ax_c2.annotate(
        "1995→96 drop\n(1,259→607 mu;\ncompeting causes\nunverified)",
        xy=(1996, 607), xytext=(1989.8, 415),
        fontsize=5.6, color=PALETTE["slate"], linespacing=1.15,
        arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.7),
    )
    ax_c2.set_xlim(1988.6, 1999.5)
    ax_c2.set_xticks([1989, 1991, 1993, 1995, 1997, 1999])
    ax_c2.set_xticklabels(["1989", "1991", "1993", "1995", "1997", "1999"], fontsize=6.3, rotation=28)
    ax_c2.set_ylim(300, 1740)
    ax_c2.set_ylabel("Reported station irrigated area (mu)", fontsize=7.1)
    ax_c2.set_xlabel("Year (irrigated area only; ≠ drainage area)", fontsize=6.5)
    ax_c2.set_title("Station irrigated area context", fontsize=7.5, fontweight="bold", pad=5)
    ax_c2.legend(loc="upper right", fontsize=5.9, frameon=False)
    ax_c2.spines["top"].set_visible(False)
    ax_c2.spines["right"].set_visible(False)
    ax_c2.grid(True, alpha=0.4)

    plt.subplots_adjust(left=0.14, right=0.985, top=0.93, bottom=0.09)
    return save_pub_figure(fig, FIG_OUT, "fig5_cross_case_profiles")


if __name__ == "__main__":
    print(render_fig5())
