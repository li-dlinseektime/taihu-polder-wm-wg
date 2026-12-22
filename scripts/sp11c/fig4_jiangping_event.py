"""Render SP-11C Fig. 4: Jiangping Polder Event-Level WM-WG Reconstruction & Village Sluice Siting.

SP-11C Scientific & Visual Refinements:
- Stage 1 no longer orders 'End-1999' chronologically ahead of the June-July 1999 flood; distinguishes
  pre-1999 partial diking from the gazetteer's end-1999 pre-project area profile (controlled/arable/water).
- Explicitly marks 180.2 mm / 24 h drainage parameter as an engineering design condition.
- Panel B marks Jiangjia strictly as 'Not listed in Table 5-3-2' using a dashed hollow placeholder with
  NO unconditional zero numeral; distinguishes Nanxing's pre-2000 sluices cleanly.
Outputs: outputs/sp11c/figures/fig4_jiangping_event.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11c" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11c" / "figures"


def render_fig4() -> dict[str, str]:
    apply_journal_style()
    jp = json.loads((FDATA / "fig4_jiangping_metrics.json").read_text(encoding="utf-8"))
    with (FDATA / "fig4_jiangping_village_sluices.csv").open("r", encoding="utf-8-sig") as f:
        sluices = list(csv.DictReader(f))

    fig = plt.figure(figsize=(DOUBLE_COL_W, 132.0 * MM_TO_IN), dpi=450)
    gs = fig.add_gridspec(2, 1, height_ratios=[1.68, 0.82], hspace=0.26)

    # --- Panel A: Dual-Track Event-Level Reconstruction ---
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 65.0)
    ax.axis("off")

    ax.add_patch(mpatches.Rectangle((0.4, 41.2), 10.6, 9.6, fc="#F1F5F9", ec="#64748B", lw=0.65, ls="--"))
    ax.text(5.7, 46.0, "Adjacent\nregional dike\n(separate)", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#475569")

    ax.add_patch(mpatches.Rectangle((0.4, 23.0), 10.6, 16.4, fc="#EBF3F6", ec=PALETTE["navy"], lw=0.75))
    ax.text(5.7, 31.2, "Water\nManagement\n(WM)\nPhysical &\nengineering", ha="center", va="center", fontsize=6.3, fontweight="bold", color=PALETTE["navy"])

    ax.add_patch(mpatches.Rectangle((0.4, 2.8), 10.6, 16.4, fc="#F9F1E4", ec=PALETTE["amber"], lw=0.75))
    ax.text(5.7, 11.0, "Water\nGovernance\n(WG)\nPlanning, funds\n& organization", ha="center", va="center", fontsize=6.3, fontweight="bold", color="#8A5210")

    stages = [
        (12.2, 16.5, "1. Pre-Project Context\n(Pre-1999; End-1999 Area)",
         f"6 villages; end-1999 area\nprofile: {jp['area_total_ha']:.2f} ha total\n(arable {jp['arable_area_ha']:.1f} ha; water\n{jp['water_surface_ha']:.1f} ha, 6.8%).\nPre-1999: 3 villages partial\ndikes; 3 undefended.",
         "Pre-2000 inter-village\ncoordination unrecorded\nin local gazetteer\n(unknown baseline;\nnot assumed absent).",
         "#F8FAFC", "#FAF9F6", PALETTE["slate"]),
        (30.0, 16.5, "2. Acute Flood Shock\n(Jun–Jul 1999)",
         f"Meiyu rain {jp['meiyu_rain_mm']} mm\n(flood season {jp['flood_season_rain_mm']} mm).\nZhaotun peak {jp['wl_peak_m']} m.\nFull area inundated ~1 wk\n(~{jp['farmland_depth_cm']} cm), {jp['factories_halted']} factories halted;\n~{jp['direct_loss_wan_yuan']/100:.1f}M CNY reported loss.",
         "Zhaotun Town Gov.\nled emergency flood\nresponse.\nGazetteer notes border\nriver & unfinished dike\nconstraints (official\ndiagnosis).",
         PALETTE["rose_light"], "#FCF6F5", PALETTE["terracotta"]),
        (47.8, 17.6, "3. Consolidation &\nDesign (1999–2000)",
         f"Merged Renzi & Loutan:\n15.6 km dikes, 5 pump\nstations, 3 culverts,\n{jp['new_sluices_4m_count']} new 4 m single sluices.\nDesign condition: {jp['design_rain_24h_mm']} mm\n24 h storm w/ {jp['design_pre_drawdown_m']} m pre-\ndrawdown (design only).",
         f"Town–county technical\ndesign coordination.\nMain project funding:\n{jp['funding_total_10k_cny']/100:.3f}M CNY\n({jp['funding_share_city_pct']}% municipal / {jp['funding_share_county_pct']}%\ncounty / {jp['funding_share_town_pct']}% town;\nQingpu 119-polder frame).",
         "#EFF7F9", "#FBF5EA", PALETTE["navy"]),
        (66.7, 15.8, "4. Completion &\nCommittee (End-2000)",
         f"Physical works completed\nend-2000 (sluice siting\nexpanded to Caijia &\nNanshan; see Panel B).\nGazetteer 2000 report:\n+{jp['cash_crop_increase_ha']} ha cash crops\n(descriptive report).",
         "6-village polder\nmanagement committee\nformed by beneficiary\nvillage cadres: draft\ngate rules, assign staff,\nset drainage fee-sharing\nprinciples.",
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

    # Connect Context -> Flood with dashed line (non-strict-temporal context link); Flood -> Design -> Completion solid
    for i_arr, x_arr in enumerate((28.8, 46.6, 65.5)):
        ls_a = "--" if i_arr == 0 else "-"
        ax.annotate("", xy=(x_arr + 1.1, 31.2), xytext=(x_arr, 31.2),
                    arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9, ls=ls_a))
        ax.annotate("", xy=(x_arr + 1.1, 11.0), xytext=(x_arr, 11.0),
                    arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9, ls=ls_a))

    # Separate Top Parallel Band: Qingkun Regional Boundary Dike
    ax.add_patch(mpatches.Rectangle((47.8, 41.2), 34.7, 9.6, fc="#F8FAFC", ec="#475569", lw=0.75, ls="--"))
    ax.text(
        48.5, 50.0,
        f"Separate regional project (excl. from 7.446M CNY fund):\nQingkun Boundary Dike ({jp['qingkun_dike_km']} km)",
        ha="left", va="top", fontsize=5.45, fontweight="bold", color="#334155", linespacing=1.15,
    )
    ax.text(
        48.5, 45.1,
        f"Zhaotun Town completed stalled Jiangsu–Shanghai dike\n({jp['qingkun_earthwork_10k_m3']*10000:,} m³ earthwork; 14.87 ha occupied; >0.{jp['qingkun_investment_gt_10k_cny']}M CNY).",
        ha="left", va="top", fontsize=5.25, color=PALETTE["slate"], linespacing=1.15,
    )

    # Post-2000 Evidence Boundary
    ax.plot([83.8, 83.8], [2.2, 51.6], color=PALETTE["terracotta"], lw=1.4, ls=":")
    ax.add_patch(mpatches.Rectangle((84.7, 2.8), 14.8, 36.6, fc="#F4F5F7", ec="#94A3B8", lw=0.7, ls=":", hatch="///"))
    ax.add_patch(mpatches.Rectangle((85.3, 5.8), 13.6, 30.6, fc=(1, 1, 1, 0.92), ec="none"))
    ax.text(92.1, 55.6, "Post-2000\nArchival Boundary", ha="center", va="center", fontsize=6.25, fontweight="bold", color=PALETTE["terracotta"])
    ax.text(
        92.1, 21.1,
        "Unrecorded in\navailable archives:\n\n• Gate/pump dispatch\n  logs (2001+)\n• Inter-village fee\n  settlement ledgers\n• Post-2000 storm\n  monitoring\n\n(Print-only 2001–2020\ngazetteer offline;\nnot low fit)",
        ha="center", va="center", fontsize=5.65, color="#334155", linespacing=1.20,
    )

    ax.text(0.4, 63.8, "A", fontsize=9.5, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")
    ax.text(3.2, 63.5, "Event-level WM–WG reconstruction for Jiangping Polder, Zhaotun Town, Qingpu (1999–2000)",
            fontsize=8.0, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")

    # --- Panel B: Schematic Village-Level Siting of 4 m Single Sluices (Jiangjia NOT plotted as unconditional zero) ---
    ax_b = fig.add_subplot(gs[1, 0])
    villages = [r["village_en"] for r in sluices]
    pre_status = [r["pre2000_protection"] for r in sluices]
    reg_status = [r["register_status"] for r in sluices]
    x_v = np.arange(len(villages))
    w_bar = 0.34

    # Draw listed counts cleanly; draw Jiangjia as an explicit dashed 'Not listed' placeholder (NO '0')
    first_pre = True
    first_new_undef = True
    first_new_part = True
    for i, r in enumerate(sluices):
        st = r["pre2000_protection"]
        rs = r["register_status"]
        if rs == "unlisted_in_table_5_3_2":
            ax_b.add_patch(mpatches.Rectangle(
                (i - 0.36, 0.04), 0.72, 1.05,
                fc="#FCF6F5", ec=PALETTE["terracotta"], lw=0.85, ls="--",
            ))
            ax_b.text(i, 0.56, "Not listed\nin Table 5-3-2\n(status unrecorded)", ha="center", va="center",
                      fontsize=5.6, color=PALETTE["terracotta"], fontweight="bold", linespacing=1.15)
            continue

        ov = int(r["pre2000_4m_sluices"])
        nv = int(r["new_4m_sluices_2000"])
        if ov > 0:
            lbl = "Pre-2000 4 m sluices (1988–1994; total = 4)" if first_pre else None
            first_pre = False
            ax_b.bar(i - w_bar / 2, ov, width=w_bar, color=PALETTE["gray_mid"], label=lbl)
            ax_b.text(i - w_bar / 2, ov + 0.08, str(ov), ha="center", va="bottom", fontsize=6.6, color="#475569", fontweight="bold")
        if nv > 0:
            is_u = (st == "Undefended")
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
    ax_b.set_xticklabels([f"{v}\n({'undefended' if s=='Undefended' else 'partial old'})" for v, s in zip(villages, pre_status)],
                         fontsize=6.35)
    ax_b.set_ylim(0, 3.85)
    ax_b.set_yticks([0, 1, 2, 3])
    ax_b.set_ylabel("4 m single sluices (count)", fontsize=7.3)
    ax_b.set_title("Schematic village distribution of 4 m single sluices across six beneficiary villages (no geographic coordinates implied)",
                   fontsize=7.5, fontweight="bold", pad=5)
    ax_b.legend(loc="upper right", fontsize=5.9, frameon=True, facecolor=PALETTE["white"], edgecolor=PALETTE["border"])
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="y", alpha=0.45)
    add_panel_label(ax_b, "B", x=-0.08, y=1.06)

    plt.subplots_adjust(left=0.07, right=0.985, top=0.97, bottom=0.09)
    return save_pub_figure(fig, FIG_OUT, "fig4_jiangping_event")


if __name__ == "__main__":
    print(render_fig4())
