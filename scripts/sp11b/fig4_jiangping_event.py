"""Render Fig. 4: Jiangping Polder Event-Level WM-WG Reconstruction (1999-2000).

Panel A: Dual-track chronological reconstruction of WM & WG across the same polder unit,
explicitly separating the 7.1 km Qingkun Regional Boundary Dike (>0.8M CNY) from Jiangping's
main consolidation project (7.446M CNY) and marking the end-2000 operational evidence boundary.
Panel B: Schematic village-level siting distribution of the 8 newly built 4 m single sluices
(no fabricated geographic coordinates), explicitly highlighting Jiangjia (previously undefended,
unlisted in Table 5-3-2).
Outputs: outputs/sp11b/figures/fig4_jiangping_event.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11b" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11b" / "figures"


def render_fig4() -> dict[str, str]:
    apply_journal_style()
    jp = json.loads((FDATA / "fig4_jiangping_metrics.json").read_text(encoding="utf-8"))
    with (FDATA / "fig4_jiangping_village_sluices.csv").open("r", encoding="utf-8-sig") as f:
        sluices = list(csv.DictReader(f))

    fig = plt.figure(figsize=(DOUBLE_COL_W, 130.0 * MM_TO_IN), dpi=450)
    gs = fig.add_gridspec(2, 1, height_ratios=[1.68, 0.80], hspace=0.26)

    # --- Panel A: Dual-Track Event Reconstruction (Same Unit: Jiangping, 1999-2000) ---
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 64.5)
    ax.axis("off")

    # Left track labels
    ax.add_patch(mpatches.Rectangle((0.4, 41.2), 10.6, 9.6, fc="#F1F5F9", ec="#64748B", lw=0.65, ls="--"))
    ax.text(5.7, 46.0, "Adjacent\nregional dike\n(separate)", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#475569")

    ax.add_patch(mpatches.Rectangle((0.4, 23.0), 10.6, 16.4, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.7, 31.2, "Water\nManagement\n(WM)\nPhysical &\nengineering", ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["navy"])

    ax.add_patch(mpatches.Rectangle((0.4, 2.8), 10.6, 16.4, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.7, 11.0, "Water\nGovernance\n(WG)\nPlanning, funds\n& organization", ha="center", va="center", fontsize=6.3, fontweight="bold", color="#8A5210")

    stages = [
        (12.2, 16.5, "1. Pre-2000 Baseline\n(End-1999)",
         f"6 villages, {jp['area_total_ha']:.2f} ha\n(arable {jp['arable_area_ha']:.1f} ha;\nwater {jp['water_surface_ha']:.1f} ha, 6.8%).\nOnly 3 villages partially\ndiked (Renzi & Loutan);\n3 villages undefended.",
         "Pre-2000 inter-village\ncoordination unrecorded\nin gazetteer\n(treated as unknown\nbaseline, not absence\nof local organization).",
         "#F8FAFC", "#FAF9F6", PALETTE["slate"]),
        (30.0, 16.5, "2. Acute Flood Shock\n(Jun–Jul 1999)",
         f"Meiyu rain {jp['meiyu_rain_mm']} mm\n(flood season {jp['flood_season_rain_mm']} mm).\nZhaotun peak {jp['wl_peak_m']} m.\nFull area inundated ~1 wk\n(~{jp['farmland_depth_cm']} cm), {jp['factories_halted']} factories halted;\n~{jp['direct_loss_wan_yuan']/100:.1f}M CNY reported loss.",
         "Zhaotun Town Gov.\nexecuted emergency\nflood response.\nGazetteer notes border\nriver & unfinished dike\nconstraints (official\ndiagnosis, non-causal).",
         PALETTE["rose_light"], "#FCF6F5", PALETTE["terracotta"]),
        (47.8, 17.6, "3. Consolidation &\nDesign (1999–2000)",
         f"Merged Renzi & Loutan:\n15.6 km dikes, 5 pump\nstations, 3 culverts,\n{jp['new_sluices_4m_count']} new 4 m single sluices.\nDesign criterion: {jp['design_rain_24h_mm']} mm\n24 h storm w/ {jp['design_pre_drawdown_m']} m pre-\ndrawdown (design only).",
         f"Town–county technical\ndesign coordination.\nMain project funding:\n{jp['funding_total_10k_cny']/100:.3f}M CNY\n({jp['funding_share_city_pct']}% municipal / {jp['funding_share_county_pct']}%\ncounty / {jp['funding_share_town_pct']}% town;\nQingpu 119-polder frame).",
         "#EFF7F9", "#FBF5EA", PALETTE["navy"]),
        (66.7, 15.8, "4. Completion &\nCommittee (End-2000)",
         f"Physical works completed\nend-2000 (siting expanded\nto Caijia & Nanshan;\nsee Panel B).\nSame-year report: +{jp['cash_crop_increase_ha']} ha\ncash crops (single source,\nnon-causal).",
         "6-village polder\nmanagement committee\ncreated by beneficiary\nvillage cadres: draft gate\nrules, assign staff, set\ndrainage cost-sharing\nprinciples.",
         "#EFF7F9", "#FBF5EA", PALETTE["teal"]),
    ]

    for x, w, hdr, wm_txt, wg_txt, wm_bg, wg_bg, col in stages:
        # Stage top header cleanly above boxes and below Panel A title
        ax.text(x + w / 2, 55.4, hdr, ha="center", va="center", fontsize=6.4, fontweight="bold", color=col, linespacing=1.12)
        # WM box
        ax.add_patch(mpatches.Rectangle((x, 23.0), w, 16.4, fc=wm_bg, ec=col, lw=0.75))
        ax.text(x + 0.6, 38.4, wm_txt, ha="left", va="top", fontsize=5.8, color=PALETTE["ink"], linespacing=1.22)
        # WG box
        ax.add_patch(mpatches.Rectangle((x, 2.8), w, 16.4, fc=wg_bg, ec=col, lw=0.75))
        ax.text(x + 0.6, 18.2, wg_txt, ha="left", va="top", fontsize=5.8, color=PALETTE["ink"], linespacing=1.22)
        # Crisp vertical WM<->WG coupling arrow across clear 3.8-unit gap
        if x > 20:
            ax.annotate("", xy=(x + w / 2, 22.8), xytext=(x + w / 2, 19.4),
                        arrowprops=dict(arrowstyle="<->", color=col, lw=0.85, mutation_scale=7.0))

    # Horizontal progression arrows between stages 1->2->3->4
    for x_arr in (28.8, 46.6, 65.5):
        ax.annotate("", xy=(x_arr + 1.1, 31.2), xytext=(x_arr, 31.2),
                    arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9))
        ax.annotate("", xy=(x_arr + 1.1, 11.0), xytext=(x_arr, 11.0),
                    arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9))

    # Separate Top Parallel Band: Qingkun Regional Boundary Dike (wrapped strictly within x=47.8..82.5)
    ax.add_patch(mpatches.Rectangle((47.8, 41.2), 34.7, 9.6, fc="#F8FAFC", ec="#475569", lw=0.75, ls="--"))
    ax.text(
        48.5, 50.0,
        f"Separate regional project (excl. from 7.446M CNY fund):\nQingkun Boundary Dike ({jp['qingkun_dike_km']} km)",
        ha="left", va="top", fontsize=5.45, fontweight="bold", color="#334155", linespacing=1.15,
    )
    ax.text(
        48.5, 45.1,
        f"Zhaotun Town completed stalled Jiangsu–Shanghai dike\n({jp['qingkun_earthwork_10k_m3']*10000:,} m³ earthwork; 14.87 ha; >0.{jp['qingkun_investment_gt_10k_cny']}M CNY separate).",
        ha="left", va="top", fontsize=5.3, color=PALETTE["slate"], linespacing=1.15,
    )

    # Hard Red Dotted Evidence Stop-Line + Post-2000 Boundary Box
    ax.plot([83.8, 83.8], [2.2, 51.6], color=PALETTE["terracotta"], lw=1.4, ls=":")
    ax.add_patch(mpatches.Rectangle((84.7, 2.8), 14.8, 36.6, fc="#F4F5F7", ec="#94A3B8", lw=0.7, ls=":", hatch="///"))
    ax.add_patch(mpatches.Rectangle((85.3, 5.8), 13.6, 30.6, fc=(1, 1, 1, 0.92), ec="none"))
    ax.text(92.1, 55.4, "Post-2000\nEvidence Boundary", ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["terracotta"])
    ax.text(
        92.1, 21.1,
        "Not recorded in\navailable archives:\n\n• Gate/pump dispatch\n  logs (2001+)\n• Inter-village fee\n  settlement ledgers\n• Post-2000 flood\n  monitoring\n\n(Print-only 2001–2020\ngazetteer offline;\nnot low fit)",
        ha="center", va="center", fontsize=5.65, color="#334155", linespacing=1.20,
    )

    ax.text(0.4, 63.6, "A", fontsize=9.5, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")
    ax.text(3.2, 63.3, "Event-level WM–WG reconstruction for Jiangping Polder, Zhaotun Town, Qingpu (1999–2000)",
            fontsize=8.0, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")

    # --- Panel B: Schematic Village-Level Siting of 8 New 4 m Sluices (No Fabricated Coordinates) ---
    ax_b = fig.add_subplot(gs[1, 0])
    villages = [r["village_en"] for r in sluices]
    new_cnt = [int(r["new_4m_sluices_2000"]) for r in sluices]
    old_cnt = [int(r["pre2000_4m_sluices"]) for r in sluices]
    pre_status = [r["pre2000_protection"] for r in sluices]

    x_v = np.arange(len(villages))
    w_bar = 0.34
    ax_b.bar(x_v - w_bar / 2, old_cnt, width=w_bar, color=PALETTE["gray_mid"], label="Pre-2000 4 m sluices (1988–1994; total = 4)")
    bar_cols_new = [PALETTE["teal"] if st == "Undefended" else PALETTE["navy"] for st in pre_status]
    ax_b.bar(x_v + w_bar / 2, new_cnt, width=w_bar, color=bar_cols_new,
             label="New 4 m sluices built in 2000 (total = 8; teal = previously undefended village)")

    for i, (ov, nv, st) in enumerate(zip(old_cnt, new_cnt, pre_status)):
        if ov > 0:
            ax_b.text(i - w_bar / 2, ov + 0.08, str(ov), ha="center", va="bottom", fontsize=6.6, color="#475569", fontweight="bold")
        if nv > 0:
            ax_b.text(i + w_bar / 2, nv + 0.08, str(nv), ha="center", va="bottom", fontsize=6.8,
                      color=PALETTE["teal"] if st == "Undefended" else PALETTE["navy"], fontweight="bold")
        elif villages[i] == "Jiangjia":
            ax_b.text(i + w_bar / 2, 0.14, "0\n(unlisted in\nTable 5-3-2)", ha="center", va="bottom",
                      fontsize=5.8, color=PALETTE["terracotta"], fontweight="bold", linespacing=1.1)

    ax_b.set_xticks(x_v)
    ax_b.set_xticklabels([f"{v}\n({'undefended' if s=='Undefended' else 'partial old'})" for v, s in zip(villages, pre_status)],
                         fontsize=6.4)
    ax_b.set_ylim(0, 3.85)
    ax_b.set_yticks([0, 1, 2, 3])
    ax_b.set_ylabel("4 m single sluices (count)", fontsize=7.3)
    ax_b.set_title("Schematic village distribution of 4 m single sluices across six beneficiary villages (no geographic coordinates implied)",
                   fontsize=7.6, fontweight="bold", pad=5)
    ax_b.legend(loc="upper right", fontsize=6.1, frameon=True, facecolor=PALETTE["white"], edgecolor=PALETTE["border"])
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="y", alpha=0.45)
    add_panel_label(ax_b, "B", x=-0.08, y=1.06)

    plt.subplots_adjust(left=0.07, right=0.985, top=0.97, bottom=0.09)
    return save_pub_figure(fig, FIG_OUT, "fig4_jiangping_event")


if __name__ == "__main__":
    print(render_fig4())
