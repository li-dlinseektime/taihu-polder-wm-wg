"""Render Fig. 6: Cross-Case WM-WG Correspondence and Independent Contemporary Mechanisms.

Core analytical synthesis figure (NOT an evidence-count bar chart).
Validates bipartite WM-WG graph topology via NetworkX, merges semantically equivalent
many-to-many relations for publication clarity (retaining the full 55-row alignment table
in Supplementary Table S3), separates Structural Correspondence, Actual Operational Practice,
and Outcome Representation, isolates contemporary mechanisms as independent contrasts (never
continuous arrows from historical cases), and strictly distinguishes unrecorded evidence
boundaries from low fit or zero effect.

Outputs: outputs/sp11b/figures/fig6_wm_wg_synthesis.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import textwrap
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11b" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11b" / "figures"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wrap_lines(text: str, width: int) -> str:
    return "\n".join(textwrap.wrap(text.replace("\n", " "), width=width, break_long_words=False))


def verify_bipartite_topology(hist_rows: list[dict[str, str]]) -> dict[str, int]:
    """Programmatic NetworkX bipartite verification of consolidated WM-WG pairing graph."""
    G = nx.Graph()
    for r in hist_rows:
        wm = f"WM::{r['link_group_id']}"
        wg = f"WG::{r['link_group_id']}"
        G.add_node(wm, bipartite=0, label=r["wm_node"])
        G.add_node(wg, bipartite=1, label=r["wg_node"])
        G.add_edge(wm, wg, structural=r["structural_status"], operational=r["operational_status"])
    assert nx.is_bipartite(G), "WM-WG pairing graph must remain strictly bipartite"
    return {"nodes": G.number_of_nodes(), "edges": G.number_of_edges()}


def draw_status_glyph(ax: plt.Axes, x: float, y: float, status: str) -> None:
    """Restrained geometric encoding strictly separating evidenced, partial, counterexample, and unrecorded."""
    if status in ("evidenced", "prescribed_law"):
        ax.scatter([x], [y], marker="o", s=44, facecolor=PALETTE["navy"], edgecolor=PALETTE["navy"], lw=0.8, zorder=5)
        ax.text(x, y - 2.05, "Evidenced" if status == "evidenced" else "Statute", ha="center", va="top", fontsize=5.2, color=PALETTE["navy"], fontweight="bold")
    elif status == "evidenced_divergent":
        ax.scatter([x], [y], marker="o", s=44, facecolor=PALETTE["teal"], edgecolor=PALETTE["navy"], lw=1.0, zorder=5)
        ax.text(x, y - 2.05, "Divergent", ha="center", va="top", fontsize=5.2, color=PALETTE["teal"], fontweight="bold")
    elif status == "bounded_scope_rule":
        ax.scatter([x], [y], marker="s", s=38, facecolor="#CBD5E1", edgecolor=PALETTE["navy"], lw=1.0, zorder=5)
        ax.text(x, y - 2.05, "Upper-tier\nrule only", ha="center", va="top", fontsize=4.95, color="#334155", linespacing=1.06)
    elif status in ("partial_construction_only", "town_flood_only_no_station_log", "consultation_and_repair_not_dispatch", "nominal_ledger_only"):
        ax.scatter([x], [y], marker="D", s=34, facecolor=PALETTE["ochre_light"], edgecolor=PALETTE["amber"], lw=1.1, zorder=5)
        lbl_map = {
            "partial_construction_only": "Build only",
            "town_flood_only_no_station_log": "Town flood\n(no stn log)",
            "consultation_and_repair_not_dispatch": "Consult / repair\n(≠ dispatch)",
            "nominal_ledger_only": "Nominal\nledger only",
        }
        ax.text(x, y - 2.05, lbl_map[status], ha="center", va="top", fontsize=4.9, color="#8A5210", linespacing=1.06)
    elif status in ("mixed_counterexample", "counterexample_1999_breach", "county_deficit_recorded"):
        ax.scatter([x], [y], marker="^", s=44, facecolor=PALETTE["terracotta"], edgecolor=PALETTE["terracotta"], lw=0.9, zorder=5)
        lbl_map = {
            "mixed_counterexample": "Counterex.\n(Sangtian)",
            "counterexample_1999_breach": "1999 flood\nbreach",
            "county_deficit_recorded": "County O&M\ndeficit",
        }
        ax.text(x, y - 2.05, lbl_map[status], ha="center", va="top", fontsize=4.9, color=PALETTE["terracotta"], fontweight="bold", linespacing=1.06)
    else:
        ax.scatter([x], [y], marker="o", s=42, facecolor=PALETTE["white"], edgecolor="#94A3B8", lw=1.1, ls="--", zorder=5)
        lbl_map = {
            "unrecorded_post_2000": "Unrecorded\n(2001+)",
            "unrecorded": "Unrecorded",
            "not_assessed_from_trend": "Not inferred\nfrom trend",
            "future_or_ex_ante": "Ex-ante\nplan/budget",
            "term_not_started": "Future term\n(2027–28)",
            "not_available": "Monitoring\nunavailable",
        }
        ax.text(x, y - 2.05, lbl_map.get(status, "Unrecorded"), ha="center", va="top", fontsize=4.9, color="#64748B", linespacing=1.06)


def render_fig6() -> dict[str, str]:
    apply_journal_style()
    hist = read_csv(FDATA / "fig6a_historical_grouped_links.csv")
    contemp = read_csv(FDATA / "fig6b_contemporary_mechanisms.csv")
    topo = verify_bipartite_topology(hist)

    fig, ax = plt.subplots(figsize=(DOUBLE_COL_W, 158.0 * MM_TO_IN), dpi=450)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 106)
    ax.axis("off")

    # Column x-positions (strictly bounded text cells; zero horizontal spillover)
    x_wm, w_wm = 1.0, 19.8
    x_wg, w_wg = 24.4, 20.6
    x_case, w_case = 46.2, 22.6
    col_d1, col_d2, col_d3 = 74.5, 84.5, 94.5

    # === SECTION A: Historical Core WM-WG Pairing & Three-Dimensional Assessment ===
    ax.text(0.8, 104.5, "A", fontsize=9.5, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")
    ax.text(3.4, 104.3, "Historical core cases (1956–2000): consolidated WM–WG pairings and three-dimensional evidence profile",
            fontsize=7.7, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")

    hdr_y = 99.0
    ax.text(x_wm + w_wm / 2, hdr_y, "Water Management (WM)\nPhysical unit / task", ha="center", va="center", fontsize=6.2, fontweight="bold", color=PALETTE["navy"])
    ax.text(x_wg + w_wg / 2, hdr_y, "Water Governance (WG)\nInstitutional arrangement", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#8A5210")
    ax.text(x_case + w_case / 2, hdr_y, "Cases & empirical scope", ha="center", va="center", fontsize=6.2, fontweight="bold", color=PALETTE["slate"])
    ax.text(col_d1, hdr_y, "1. Structural\ncorresp.", ha="center", va="center", fontsize=6.0, fontweight="bold", color=PALETTE["ink"])
    ax.text(col_d2, hdr_y, "2. Actual\noperation", ha="center", va="center", fontsize=6.0, fontweight="bold", color=PALETTE["ink"])
    ax.text(col_d3, hdr_y, "3. Outcome\nrepres.", ha="center", va="center", fontsize=6.0, fontweight="bold", color=PALETTE["ink"])
    ax.plot([0.8, 99.2], [95.8, 95.8], color="#475569", lw=0.7)

    # Vertical light shading behind 3-dimension matrix (aligned across Panels A and B)
    ax.add_patch(mpatches.Rectangle((69.6, 53.0), 29.8, 42.6, fc="#F8FAFC", ec="none", zorder=0))
    for vx in (79.5, 89.5):
        ax.plot([vx, vx], [53.0, 95.6], color="#E2E8F0", lw=0.5, zorder=1)

    y_start_a = 91.2
    y_step_a = 8.4
    for idx, r in enumerate(hist):
        yc = y_start_a - idx * y_step_a
        if idx > 0:
            ax.plot([0.8, 99.2], [yc + y_step_a / 2, yc + y_step_a / 2], color="#E2E8F0", lw=0.45, zorder=1)
        # WM box
        ax.add_patch(mpatches.Rectangle((x_wm, yc - 2.7), w_wm, 5.4, fc="#EFF6F9", ec=PALETTE["navy"], lw=0.65, zorder=2))
        ax.text(x_wm + w_wm / 2, yc, r["wm_node"], ha="center", va="center", fontsize=5.8, color=PALETTE["ink"], linespacing=1.12, zorder=3)
        # WG box
        ax.add_patch(mpatches.Rectangle((x_wg, yc - 2.7), w_wg, 5.4, fc="#FBF5EA", ec=PALETTE["amber"], lw=0.65, zorder=2))
        ax.text(x_wg + w_wg / 2, yc, r["wg_node"], ha="center", va="center", fontsize=5.8, color=PALETTE["ink"], linespacing=1.12, zorder=3)
        # Connecting bipartite link
        ls_edge = "--" if r["structural_status"] == "bounded_scope_rule" else "-"
        lw_edge = 1.0 if ls_edge == "-" else 0.85
        ax.annotate("", xy=(x_wg - 0.15, yc), xytext=(x_wm + w_wm + 0.15, yc),
                    arrowprops=dict(arrowstyle="<->", color=PALETTE["navy"] if ls_edge == "-" else "#64748B", lw=lw_edge, ls=ls_edge, mutation_scale=7.0), zorder=3)
        # Strictly wrapped Case & Scope text (stays comfortably left of x=69.6)
        ax.text(x_case, yc, wrap_lines(r["cases"], 29), ha="left", va="center", fontsize=5.35, color=PALETTE["slate"], linespacing=1.18)
        # 3 Analytical Dimension Glyphs
        draw_status_glyph(ax, col_d1, yc + 1.35, r["structural_status"])
        draw_status_glyph(ax, col_d2, yc + 1.35, r["operational_status"])
        draw_status_glyph(ax, col_d3, yc + 1.35, r["outcome_status"])

    # === HARD VISUAL SEPARATOR (NO DIRECT CONTINUITY BETWEEN HISTORICAL & CONTEMPORARY!) ===
    sep_y = 49.8
    ax.plot([0.8, 99.2], [sep_y, sep_y], color=PALETTE["olive"], lw=1.1, ls="--")
    ax.text(
        50.0, sep_y,
        "  Independent contemporary contrast layer (non-longitudinal; no direct boundary continuity assumed)  ",
        ha="center", va="center", fontsize=5.95, fontweight="bold", color="#2F5233",
        bbox=dict(boxstyle="square,pad=0.18", fc=PALETTE["white"], ec="none"),
    )

    # === SECTION B: Contemporary Mechanisms Stratified by Realization State ===
    ax.text(0.8, 46.8, "B", fontsize=9.5, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")
    ax.text(3.4, 46.6, "Contemporary urbanized polder mechanisms (2011–2028) stratified by institutional realization state",
            fontsize=7.7, fontweight="bold", color=PALETTE["ink"], ha="left", va="top")

    hdr_b = 42.0
    ax.text(8.0, hdr_b, "Realization state", ha="center", va="center", fontsize=6.1, fontweight="bold", color="#2F5233")
    ax.text(29.0, hdr_b, "Jurisdiction & WM scope", ha="center", va="center", fontsize=6.1, fontweight="bold", color=PALETTE["navy"])
    ax.text(56.0, hdr_b, "WG instrument", ha="center", va="center", fontsize=6.1, fontweight="bold", color="#8A5210")
    ax.text(col_d1, hdr_b, "1. Structural", ha="center", va="center", fontsize=5.95, fontweight="bold", color=PALETTE["ink"])
    ax.text(col_d2, hdr_b, "2. Operation", ha="center", va="center", fontsize=5.95, fontweight="bold", color=PALETTE["ink"])
    ax.text(col_d3, hdr_b, "3. Outcome", ha="center", va="center", fontsize=5.95, fontweight="bold", color=PALETTE["ink"])
    ax.plot([0.8, 99.2], [39.6, 39.6], color="#475569", lw=0.7)

    ax.add_patch(mpatches.Rectangle((69.6, 4.8), 29.8, 34.6, fc="#F8FAFC", ec="none", zorder=0))
    for vx in (79.5, 89.5):
        ax.plot([vx, vx], [4.8, 39.4], color="#E2E8F0", lw=0.5, zorder=1)

    state_colors = {
        "Statutory baseline": ("#E2E8F0", "#334155"),
        "Reported action": (PALETTE["sage_light"], "#2F5233"),
        "Prescribed rule": ("#EBF3F6", PALETTE["navy"]),
        "Ex-ante plan / budget": (PALETTE["ochre_light"], "#8A5210"),
        "Signed contract": ("#EDE9F5", "#4C3575"),
    }
    y_start_b = 35.6
    y_step_b = 6.8
    for idx, r in enumerate(contemp):
        yc = y_start_b - idx * y_step_b
        if idx > 0:
            ax.plot([0.8, 99.2], [yc + y_step_b / 2, yc + y_step_b / 2], color="#E2E8F0", lw=0.45, zorder=1)
        fc_s, tc_s = state_colors[r["realization_state"]]
        ax.add_patch(mpatches.Rectangle((1.0, yc - 2.1), 13.8, 4.2, fc=fc_s, ec=tc_s, lw=0.65, zorder=2))
        ax.text(7.9, yc, r["realization_state"], ha="center", va="center", fontsize=5.65, fontweight="bold", color=tc_s, zorder=3)

        # Strictly wrapped Jurisdiction & WM scope (x=15.8..42.4) and WG instrument (x=43.8..68.6)
        jur_line = r["case_label"].replace("\n", " ")
        wm_wrapped = wrap_lines(r["wm_scope"], 34)
        ax.text(15.8, yc + 2.3, wrap_lines(jur_line, 34), ha="left", va="top", fontsize=5.35, fontweight="bold", color=PALETTE["ink"], linespacing=1.12)
        n_jur_lines = wrap_lines(jur_line, 34).count("\n") + 1
        ax.text(15.8, yc + 2.1 - n_jur_lines * 1.65, wm_wrapped, ha="left", va="top", fontsize=5.2, color=PALETTE["slate"], linespacing=1.12)

        ax.text(43.8, yc, wrap_lines(r["wg_instrument"], 30), ha="left", va="center", fontsize=5.3, color="#475569", linespacing=1.18)

        draw_status_glyph(ax, col_d1, yc + 1.25, r["structural_status"])
        draw_status_glyph(ax, col_d2, yc + 1.25, r["operational_status"])
        draw_status_glyph(ax, col_d3, yc + 1.25, r["outcome_status"])

    # Clean compact bottom legend explaining glyphs explicitly (unrecorded != low fit!)
    leg_y = 1.9
    items = [
        (2.4, "o", PALETTE["navy"], PALETTE["navy"], "Directly evidenced (structural / statute)"),
        (26.2, "D", PALETTE["ochre_light"], PALETTE["amber"], "Partial scope / proxy only"),
        (44.2, "^", PALETTE["terracotta"], PALETTE["terracotta"], "Negative counterexample / deficit"),
        (65.0, "o", PALETTE["white"], "#94A3B8", "Unrecorded / unavailable (NOT low fit or zero effect)"),
    ]
    for lx, mk, fc, ec, lbl in items:
        ax.scatter([lx], [leg_y], marker=mk, s=28, facecolor=fc, edgecolor=ec, lw=1.0, zorder=5)
        ax.text(lx + 1.4, leg_y, lbl, ha="left", va="center", fontsize=5.55, color=PALETTE["slate"])

    plt.subplots_adjust(left=0.01, right=0.99, top=0.985, bottom=0.015)
    res = save_pub_figure(fig, FIG_OUT, "fig6_wm_wg_synthesis")
    res["networkx_bipartite_check"] = topo
    return res


if __name__ == "__main__":
    print(render_fig6())
