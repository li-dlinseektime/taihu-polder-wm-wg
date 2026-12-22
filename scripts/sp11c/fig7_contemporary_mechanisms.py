"""Render SP-11C Fig. 7: Contemporary Urbanized Polder Mechanisms Stratified by Realization State (2011-2028).

Split cleanly into a dedicated standalone figure (authorized by SP-11C Section 4) so that statutory baselines,
reported consultations, engineering repair volume, prescribed rules, ex-ante plans/budgets, signed future contracts,
and unverified cross-document candidates are never visually conflated with historical lineages or with each other.
Outputs: outputs/sp11c/figures/fig7_contemporary_mechanisms.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import sys
import textwrap
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11c" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11c" / "figures"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wrap_lines(text: str, width: int) -> str:
    return "\n".join(textwrap.wrap(text.replace("\n", " "), width=width, break_long_words=False))


def draw_contemp_glyph(ax: plt.Axes, x: float, y: float, status: str) -> None:
    if status in ("evidenced", "prescribed_law"):
        ax.scatter([x], [y], marker="o", s=40, fc=PALETTE["navy"], ec=PALETTE["navy"], lw=0.8, zorder=5)
        ax.text(x, y - 1.9, "Statute" if status == "prescribed_law" else "Documented", ha="center", va="top",
                fontsize=4.95, color=PALETTE["navy"], fontweight="bold")
    elif status == "bounded_scope_rule":
        ax.scatter([x], [y], marker="s", s=34, fc="#CBD5E1", ec=PALETTE["navy"], lw=1.0, zorder=5)
        ax.text(x, y - 1.9, "Plan / budget\nframework", ha="center", va="top", fontsize=4.8, color="#334155", linespacing=1.05)
    elif status == "candidate_only":
        ax.scatter([x], [y], marker="D", s=32, fc=PALETTE["white"], ec=PALETTE["amber"], lw=1.1, ls=":", zorder=5)
        ax.text(x, y - 1.9, "Candidate\nonly (excl.)", ha="center", va="top", fontsize=4.75, color="#8A5210", style="italic", linespacing=1.05)
    elif status in ("consultation_only_not_dispatch", "work_volume_60pct_not_stations"):
        ax.scatter([x], [y], marker="D", s=34, fc=PALETTE["sage_light"], ec=PALETTE["olive"], lw=1.1, zorder=5)
        lbl = "Consultation\n(≠ dispatch)" if status == "consultation_only_not_dispatch" else "60% work vol.\n(≠ 60% stns)"
        ax.text(x, y - 1.9, lbl, ha="center", va="top", fontsize=4.75, color="#2F5233", fontweight="bold", linespacing=1.06)
    else:
        ax.scatter([x], [y], marker="o", s=38, fc=PALETTE["white"], ec="#94A3B8", lw=1.05, ls="--", zorder=5)
        lbls = {
            "not_inferred_from_trend": "Not inferred\nfrom trend",
            "unrecorded": "Logs\nunrecorded",
            "ex_ante_unexecuted": "Ex-ante\n(unexecuted)",
            "future_term_not_started": "Future term\n(2027–28)",
            "unverified": "Unverified",
            "not_available": "Monitoring\nunavailable",
        }
        ax.text(x, y - 1.9, lbls.get(status, "Unavailable"), ha="center", va="top", fontsize=4.8, color="#64748B", linespacing=1.05)


def render_fig7() -> dict[str, str]:
    apply_journal_style()
    rows = read_csv(FDATA / "fig7_contemporary_mechanisms.csv")

    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W, 136.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 90)
    ax.axis("off")

    col_d1, col_d2, col_d3 = 74.5, 84.5, 94.5

    ax.text(
        1.0, 88.6,
        "Independent contemporary urbanized polder mechanisms (2011–2028) stratified by institutional realization state",
        fontsize=7.6, fontweight="bold", color=PALETTE["ink"], ha="left", va="top",
    )
    ax.text(
        1.0, 85.4,
        "Non-longitudinal contrast layer: no physical boundary continuity assumed with twentieth-century agricultural polders.",
        fontsize=6.1, style="italic", color="#2F5233", ha="left", va="top",
    )

    hdr_y = 80.6
    ax.text(8.2, hdr_y, "Realization state", ha="center", va="center", fontsize=6.1, fontweight="bold", color="#2F5233")
    ax.text(29.6, hdr_y, "Jurisdiction, period & WM scope", ha="center", va="center", fontsize=6.1, fontweight="bold", color=PALETTE["navy"])
    ax.text(56.4, hdr_y, "WG instrument & source ID", ha="center", va="center", fontsize=6.1, fontweight="bold", color="#8A5210")
    ax.text(col_d1, hdr_y, "1. Structural\n/ formal", ha="center", va="center", fontsize=5.9, fontweight="bold", color=PALETTE["ink"])
    ax.text(col_d2, hdr_y, "2. Execution\nstatus", ha="center", va="center", fontsize=5.9, fontweight="bold", color=PALETTE["ink"])
    ax.text(col_d3, hdr_y, "3. Biophysical\nmonitoring", ha="center", va="center", fontsize=5.9, fontweight="bold", color=PALETTE["ink"])
    ax.plot([0.8, 99.2], [77.6, 77.6], color="#475569", lw=0.75)

    ax.add_patch(mpatches.Rectangle((69.6, 10.6), 29.8, 66.8, fc="#F8FAFC", ec="none", zorder=0))
    for vx in (79.5, 89.5):
        ax.plot([vx, vx], [10.6, 77.4], color="#E2E8F0", lw=0.5, zorder=1)

    state_colors = {
        "Statutory baseline":     ("#E2E8F0", "#334155"),
        "Reported consultation":  (PALETTE["sage_light"], "#2F5233"),
        "Reported build progress":(PALETTE["sage_light"], "#2F5233"),
        "Prescribed rules":       ("#EBF3F6", PALETTE["navy"]),
        "Ex-ante plan / budget":  (PALETTE["ochre_light"], "#8A5210"),
        "Signed future contract": ("#EDE9F5", PALETTE["purple"]),
        "Unverified candidates":  ("#FAF5F0", "#9A6732"),
    }

    y_start = 72.6
    y_step = 9.55
    for idx, r in enumerate(rows):
        yc = y_start - idx * y_step
        if idx > 0:
            ax.plot([0.8, 99.2], [yc + y_step / 2, yc + y_step / 2], color="#E2E8F0", lw=0.45, zorder=1)
        fc_s, tc_s = state_colors[r["realization_state"]]
        is_cand = r["realization_state"] == "Unverified candidates"
        ax.add_patch(mpatches.Rectangle((1.0, yc - 2.4), 14.4, 4.8, fc=fc_s, ec=tc_s, lw=0.68, ls=":" if is_cand else "-", zorder=2))
        ax.text(8.2, yc, wrap_lines(r["realization_state"], 16), ha="center", va="center",
                fontsize=5.45, fontweight="bold", color=tc_s, linespacing=1.12, zorder=3)

        jur_txt = wrap_lines(r["jurisdiction_period"], 38)
        wm_txt = wrap_lines(r["wm_scope"], 39)
        ax.text(16.4, yc + 3.2, jur_txt, ha="left", va="top", fontsize=5.25, fontweight="bold", color=PALETTE["ink"], linespacing=1.12)
        n_j = jur_txt.count("\n") + 1
        ax.text(16.4, yc + 2.85 - n_j * 1.85, wm_txt, ha="left", va="top", fontsize=5.0, color=PALETTE["slate"], linespacing=1.15)

        wg_full = f"{r['wg_instrument']} [{r['mech_id']}]"
        ax.text(44.4, yc, wrap_lines(wg_full, 29), ha="left", va="center", fontsize=5.2, color="#475569", linespacing=1.16)

        draw_contemp_glyph(ax, col_d1, yc + 1.35, r["structural_status"])
        draw_contemp_glyph(ax, col_d2, yc + 1.35, r["operational_status"])
        draw_contemp_glyph(ax, col_d3, yc + 1.35, r["outcome_status"])

    # Legend & concise analytical footnote
    leg_y = 7.4
    items = [
        (1.8, "o", PALETTE["navy"], PALETTE["navy"], "Documented rule / statute / contract"),
        (29.0, "D", PALETTE["sage_light"], PALETTE["olive"], "Verified action (narrow scope only)"),
        (56.0, "D", PALETTE["white"], PALETTE["amber"], "Candidate only (excl.)"),
        (74.5, "o", PALETTE["white"], "#94A3B8", "Unavailable / unexecuted (≠ failure)"),
    ]
    for lx, mk, fc, ec, lbl in items:
        ax.scatter([lx], [leg_y], marker=mk, s=26, fc=fc, ec=ec, lw=0.95, zorder=5)
        ax.text(lx + 1.3, leg_y, lbl, ha="left", va="center", fontsize=5.3, color=PALETTE["slate"])

    ax.text(
        1.0, 3.0,
        "Realization boundary: In CM_02, the Wujiang Yunxi symposium verifies multi-tier consultation rather than gate/pump dispatch. In CM_03, SIP's March 2025 report records 60% completion\n"
        "of total pre-flood repair work volume across 31 stations—neither 60% of individual stations completed nor verified storm-season performance. Full ID mapping: Supplementary Table S5.",
        ha="left", va="center", fontsize=5.15, color=PALETTE["slate"], linespacing=1.24,
    )

    plt.subplots_adjust(left=0.01, right=0.99, top=0.985, bottom=0.01)
    return save_pub_figure(fig, FIG_OUT, "fig7_contemporary_mechanisms")


if __name__ == "__main__":
    print(render_fig7())
