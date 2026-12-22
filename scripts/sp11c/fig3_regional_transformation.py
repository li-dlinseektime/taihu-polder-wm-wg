"""Render SP-11C Fig. 3 (Regional Engineering Transformation, Non-Spliced) & Supplementary Fig. S1.

SP-11C Visual & Scientific Refinements:
- Panel B log-axis ticks formatted as crisp integers (10; 100; 1,000; 10,000; 100,000) with subtle minor ticks.
- Songjiang Pre-1960s '>1,000' lower bound visually encoded with dashed open top cap + upward arrow so readers
  immediately see a floor estimate rather than an exact 1,000 count.
- Consistent Qingpu 'Early 1950s' label; Fig. S1 strictly retained as isolated external hydrodynamic model.
Outputs: outputs/sp11c/figures/fig3_regional_transformation.{svg,pdf,png} & figs1_external_hydrodynamic_model.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11c" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11c" / "figures"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def render_fig3() -> dict[str, str]:
    apply_journal_style()
    liu = read_csv(FDATA / "fig3a_liu2023_basin_1997_2020.csv")
    hist = read_csv(FDATA / "fig3b_same_jurisdiction_consolidation.csv")
    sh = read_csv(FDATA / "fig3c_shanghai_zones_existing_vs_planned.csv")

    fig = plt.figure(figsize=(DOUBLE_COL_W, 128.0 * MM_TO_IN), dpi=450)
    outer = fig.add_gridspec(2, 1, height_ratios=[0.95, 1.18], hspace=0.40)

    # --- Panel A: External Basin Survey (1997 vs 2020, Liu & Cai 2023 Figs. 2-3) ---
    gs_top = outer[0].subgridspec(1, 4, wspace=0.38)
    titles_a = [
        ("Polder count\n(number)", "count"),
        ("Enclosed area\n(km²)", "km2"),
        ("Drainage discharge\n(m³/s)", "m3/s"),
        ("Urban/township\nreported area share (%)", "%"),
    ]
    for i, (row, (ttl, _)) in enumerate(zip(liu, titles_a)):
        ax = fig.add_subplot(gs_top[0, i])
        v97, v20 = float(row["y1997"]), float(row["y2020"])
        pct = float(row["pct_change"])
        ax.bar([0, 1], [v97, v20], width=0.56,
               color=[PALETTE["gray_mid"], PALETTE["navy"] if i != 2 else PALETTE["terracotta"]],
               edgecolor="none")
        ymax = max(v97, v20) * 1.32
        ax.set_ylim(0, ymax)
        for bx, val in zip([0, 1], [v97, v20]):
            fmt = f"{int(val):,}" if val >= 100 else f"{val:.0f}%"
            ax.text(bx, val + ymax * 0.03, fmt, ha="center", va="bottom", fontsize=6.6, fontweight="bold", color=PALETTE["ink"])
        delta_txt = f"{pct:+.0f}%" if i < 3 else "+42 pp"
        ax.text(0.5, ymax * 0.90, delta_txt, ha="center", va="top", fontsize=6.5, fontweight="bold",
                color=PALETTE["terracotta"] if i >= 2 else PALETTE["navy"])
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["1997", "2020"], fontsize=7.0)
        ax.set_title(ttl, fontsize=7.1, fontweight="bold", pad=4)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", alpha=0.45)
        ax.tick_params(axis="y", labelsize=6.2)
        if i == 0:
            add_panel_label(ax, "A", x=-0.38, y=1.18)
            ax.text(-0.38, 1.33, "Basin-wide polder shift, 1997 vs. 2020 (external survey: Liu & Cai, 2023, Figs. 2–3)",
                    transform=ax.transAxes, fontsize=7.6, fontweight="bold", color=PALETTE["ink"], ha="left")

    # --- Bottom Row: Panel B (Same-Jurisdiction Consolidation, Optimized Log Axis & Lower-Bound Visual) & Panel C ---
    gs_bot = outer[1].subgridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.28)
    ax_b = fig.add_subplot(gs_bot[0, 0])
    x_pos = [0.0, 0.85, 2.05, 2.90, 3.75, 4.95, 5.80, 7.00, 7.85]
    bar_cols = [
        "#7C8C99", PALETTE["navy"],
        "#9EB8C5", "#2B6B84", PALETTE["teal"],
        "#DFC59B", PALETTE["amber"],
        "#D49A89", PALETTE["terracotta"],
    ]
    vals_b = [int(r["polder_count"]) for r in hist]
    quals_b = [r["qualifier"] for r in hist]

    for xi, v, q, col in zip(x_pos, vals_b, quals_b, bar_cols):
        if q == "lower_bound_gt_1000":
            # Explicitly distinguish lower-bound floor (>1,000) via dashed edge, light hatch & upward arrow
            ax_b.bar(xi, v, width=0.62, color=col, edgecolor=PALETTE["amber"], lw=0.9, ls="--", hatch="///")
            ax_b.annotate("", xy=(xi, v * 2.25), xytext=(xi, v * 1.04),
                          arrowprops=dict(arrowstyle="-|>", color=PALETTE["amber"], lw=1.1, mutation_scale=8))
            ax_b.text(xi, v * 2.45, ">1,000\n(floor)", ha="center", va="bottom", fontsize=5.8,
                      fontweight="bold", color="#8A5210", linespacing=1.08)
        else:
            ax_b.bar(xi, v, width=0.62, color=col, edgecolor="none")
            ax_b.text(xi, v * 1.18, f"{v:,}", ha="center", va="bottom", fontsize=6.0, fontweight="bold", color=PALETTE["ink"])

    ax_b.set_yscale("log")
    ax_b.set_ylim(5, 220000)
    ax_b.yaxis.set_major_locator(mticker.FixedLocator([10, 100, 1000, 10000, 100000]))
    ax_b.yaxis.set_major_formatter(mticker.FuncFormatter(lambda val, _: f"{int(val):,}"))
    ax_b.yaxis.set_minor_locator(mticker.LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=12))
    ax_b.yaxis.set_minor_formatter(mticker.NullFormatter())

    for div_x in (1.45, 4.35, 6.40):
        ax_b.axvline(div_x, color="#94A3B8", ls="--", lw=0.75)

    for gx, gtxt in [
        (0.42, "7 Boundary\nCounties"),
        (2.90, "Qingpu\nCounty"),
        (5.38, "Songjiang\nCounty"),
        (7.42, "Zhoushi\nTown"),
    ]:
        ax_b.text(gx, 160000, gtxt, ha="center", va="top", fontsize=6.1, fontweight="bold", color=PALETTE["slate"])

    ax_b.set_xticks(x_pos)
    ax_b.set_xticklabels([r["period_label"] for r in hist], fontsize=5.95, rotation=32, ha="right")
    ax_b.set_ylabel("Polder count (log scale)", fontsize=7.4)
    ax_b.set_title("Same-jurisdiction consolidation (non-spliced)", fontsize=7.8, fontweight="bold", pad=6)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="y", which="major", alpha=0.5)
    ax_b.grid(axis="y", which="minor", alpha=0.18)
    add_panel_label(ax_b, "B", x=-0.18, y=1.06)

    # Panel C: Shanghai Municipal Nested Polders (Existing 302 vs Planned 2035 270)
    ax_c = fig.add_subplot(gs_bot[0, 1])
    sh_sorted = sorted(sh, key=lambda r: int(r["existing_polders"]), reverse=True)
    top6, rest = sh_sorted[:6], sh_sorted[6:]
    plot_rows = list(top6) + [{
        "zone_en": f"Other {len(rest)} zones",
        "existing_polders": sum(int(r["existing_polders"]) for r in rest),
        "planned_polders": sum(int(r["planned_polders"]) for r in rest),
    }]
    y_c = np.arange(len(plot_rows))[::-1]
    ex_v = [int(r["existing_polders"]) for r in plot_rows]
    pl_v = [int(r["planned_polders"]) for r in plot_rows]
    h = 0.36
    ax_c.barh(y_c + h / 2, ex_v, height=h, color=PALETTE["navy"], label="Existing (302; water 5.0%)")
    ax_c.barh(y_c - h / 2, pl_v, height=h, color=PALETTE["teal"], hatch="///", edgecolor=PALETTE["white"],
              label="Planned 2035 (270; water 5.8%)")
    for yi, ev, pv in zip(y_c, ex_v, pl_v):
        ax_c.text(max(ev, pv) + 3.0, yi, f"{ev}→{pv}", va="center", ha="left", fontsize=6.4, fontweight="bold", color=PALETTE["ink"])

    ax_c.set_yticks(y_c)
    ax_c.set_yticklabels([r["zone_en"] for r in plot_rows], fontsize=6.7)
    ax_c.set_xlim(0, 192)
    ax_c.set_xlabel("Nested municipal polder count", fontsize=7.4)
    ax_c.set_title("Shanghai existing vs. 2035 plan (ex-ante)", fontsize=7.8, fontweight="bold", pad=6)
    ax_c.legend(loc="lower right", fontsize=6.25, frameon=True, facecolor=PALETTE["white"], edgecolor=PALETTE["border"])
    ax_c.text(
        0.97, 0.30,
        "Planned municipal shift:\n• Water area +15.5% (71.7→82.8 km²)\n• Pumping −2.0% (2,983→2,924 m³/s)\nNote: Distinct from Liu & Cai (2023)\n48 Shanghai units (5,353 km²)",
        transform=ax_c.transAxes, ha="right", va="bottom", fontsize=5.85, color=PALETTE["slate"],
        linespacing=1.22, bbox=dict(boxstyle="square,pad=0.25", fc=PALETTE["gray_light"], ec=PALETTE["border"], lw=0.5),
    )
    ax_c.spines["top"].set_visible(False)
    ax_c.spines["right"].set_visible(False)
    ax_c.grid(axis="x", alpha=0.45)
    add_panel_label(ax_c, "C", x=-0.18, y=1.06)

    plt.subplots_adjust(left=0.08, right=0.985, top=0.90, bottom=0.11)
    return save_pub_figure(fig, FIG_OUT, "fig3_regional_transformation")


def render_figs1() -> dict[str, str]:
    """Supplementary Fig. S1: External hydrodynamic simulation (Liu & Cai, 2023, Table 1)."""
    apply_journal_style()
    rows = read_csv(FDATA / "figs1_liu2023_table1_external_model.csv")
    fig, ax = plt.subplots(figsize=(128.0 * MM_TO_IN, 82.0 * MM_TO_IN), dpi=450)

    zone_cols = {
        "Yangcheng-Dianmao": PALETTE["terracotta"],
        "Hangjiahu": PALETTE["amber"],
        "Wuchengxiyu": PALETTE["navy"],
        "Taipu River": PALETTE["teal"],
        "Wangyu River": PALETTE["sky"],
        "Lake Taihu": "#64748B",
    }
    y = np.arange(len(rows))[::-1]
    vals = [int(r["water_level_rise_cm"]) for r in rows]
    cols = [zone_cols.get(r["zone_en"], PALETTE["navy"]) for r in rows]
    labels = [f"{r['station_en']} ({r['zone_en']})" for r in rows]

    ax.barh(y, vals, height=0.60, color=cols, edgecolor="none")
    for yi, v in zip(y, vals):
        ax.text(v + 0.6, yi, f"+{v} cm", va="center", ha="left", fontsize=7.0, fontweight="bold", color=PALETTE["ink"])

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7.0)
    ax.set_xlim(0, 42)
    ax.set_xlabel("Simulated daily peak water-level rise since 1997 (cm)", fontsize=7.6)
    ax.set_title("External hydrodynamic model: peripheral river water-level impact (Liu & Cai, 2023, Table 1)",
                 fontsize=7.8, fontweight="bold", pad=6)
    ax.text(
        0.98, 0.06,
        "External literature hydrodynamic simulation only;\nnot independent monitoring or governance evaluation.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=6.1, color=PALETTE["slate"],
        bbox=dict(boxstyle="square,pad=0.25", fc=PALETTE["gray_light"], ec=PALETTE["border"], lw=0.5),
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.45)
    plt.subplots_adjust(left=0.36, right=0.97, top=0.90, bottom=0.14)
    return save_pub_figure(fig, FIG_OUT, "figs1_external_hydrodynamic_model")


if __name__ == "__main__":
    print("Fig. 3:", render_fig3())
    print("Fig. S1:", render_figs1())
