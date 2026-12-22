"""Render SP-09B data-driven working prototype of the upgraded Fig 4:
5-Dimension x 5-Epistemic-Layer Cross-Case Fit Synthesis & Outcome Evidence Ladder.

All counts and cell placements are dynamically derived from outputs/sp09b/*.csv.
Uses open-source Linux CJK fallback fonts + editable SVG text (svg.fonttype='none').
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

FONT_FALLBACK_CHAIN = [
    "Noto Sans CJK SC",
    "WenQuanYi Zen Hei",
    "Microsoft YaHei",
    "SimHei",
    "DejaVu Sans",
]


def setup_style() -> None:
    plt.rcParams["font.sans-serif"] = FONT_FALLBACK_CHAIN
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["svg.fonttype"] = "none"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def render_sp09b_epistemic_ladder(out_dir: Path) -> None:
    setup_style()
    fit_rows = read_csv(out_dir / "cross_case_fit_synthesis_matrix.csv")
    out_rows = read_csv(out_dir / "outcome_evidence_inventory.csv")

    dims = [
        ("task_scale", "1. 任务尺度\nTask Scale"),
        ("organizational_scope", "2. 组织范围\nOrg. Scope"),
        ("resource_configuration", "3. 资源配置\nResource Config."),
        ("operational_responsibility", "4. 运行责任\nOperational Resp."),
        ("multi_objective_coordination", "5. 多目标协调\nMulti-Objective"),
    ]
    layers = [
        ("observed_institutional_configuration", "L1 制度配置\nInstitutional\nConfig.", "#e0e7ff", "#3730a3"),
        ("evidenced_structural_correspondence_or_conflict", "L2 结构对应/冲突\nStructural Match\nor Divergence", "#dcfce7", "#166534"),
        ("operational_alignment_in_practice", "L3 实际运行对应\nOperational\nPractice", "#fef3c7", "#92400e"),
        ("observed_outcome_or_performance", "L4 观察结果/绩效\nObserved\nOutcome", "#fee2e2", "#991b1b"),
        ("indeterminate_relation", "L5 无法判定\nIndeterminate\n(≠低适配)", "#f1f5f9", "#475569"),
    ]

    grid: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for r in fit_rows:
        grid[(r["dimension"], r["fit_evidence_layer"])].append(r)

    fig, (ax_l, ax_r) = plt.subplots(
        1, 2, figsize=(16.6, 7.2), dpi=220, gridspec_kw={"width_ratios": [2.25, 1.0]}
    )

    # --- Left Panel: 5 Dimensions x 5 Epistemic Layers Grid ---
    ax_l.set_xlim(-0.05, 6.25)
    ax_l.set_ylim(-0.45, 5.95)
    ax_l.axis("off")

    ax_l.text(
        0.0, 5.72,
        f"A. 跨案例 WM–WG 五维 × 五层可评价性综合矩阵（共 {len(fit_rows)} 项；证据支持 ≠ 高适配，无法判定 ≠ 低适配）",
        fontsize=10.6, fontweight="bold", color="#0f172a",
    )

    # Column headers
    ax_l.add_patch(mpatches.FancyBboxPatch((0.0, 4.95), 1.18, 0.58, boxstyle="round,pad=0.02", fc="#0f172a", ec="none"))
    ax_l.text(0.59, 5.24, "分析维度", ha="center", va="center", color="white", fontsize=8.4, fontweight="bold")

    for j, (lkey, llabel, lfc, lec) in enumerate(layers):
        x = 1.24 + j * 1.00
        ax_l.add_patch(mpatches.FancyBboxPatch((x, 4.95), 0.94, 0.58, boxstyle="round,pad=0.02", fc="#1e293b", ec="none"))
        ax_l.text(x + 0.47, 5.24, llabel, ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")

    short_labels = {
        "SYN_01": "周市双尺度分化",
        "SYN_02": "周市vs胜西产权分化",
        "SYN_03": "行政-水力边界错位",
        "SYN_04": "江平联并+六村管委会",
        "SYN_05": "胜浦/周市镇站沿革",
        "SYN_06": "历时边界连续性缺失",
        "SYN_07": "胜西76 vs 江平00筹资",
        "SYN_08": "桑田60s反例:效果甚微",
        "SYN_09": "周市成本/定价归因",
        "SYN_10": "历史日常调度/分账缺失",
        "SYN_11": "锡北2022预案职责",
        "SYN_12": "吴江2025台风复盘座谈",
        "SYN_13": "上海M05/M04规范规划",
        "SYN_14": "园区B标2027-28合同",
        "SYN_15": "锡北圩-河协同待证",
    }

    for i, (dkey, dlabel) in enumerate(dims):
        y = 4.00 - i * 0.96
        ax_l.add_patch(mpatches.FancyBboxPatch((0.0, y), 1.18, 0.84, boxstyle="round,pad=0.02", fc="#f8fafc", ec="#cbd5e1", lw=0.9))
        ax_l.text(0.59, y + 0.42, dlabel, ha="center", va="center", color="#0f172a", fontsize=8.1, fontweight="bold")

        for j, (lkey, _, lfc, lec) in enumerate(layers):
            x = 1.24 + j * 1.00
            items = grid.get((dkey, lkey), [])
            if items:
                ls = "--" if lkey == "indeterminate_relation" else "-"
                ax_l.add_patch(mpatches.FancyBboxPatch((x, y), 0.94, 0.84, boxstyle="round,pad=0.02", fc=lfc, ec=lec, lw=1.1, ls=ls))
                txt = "\n".join(f"{it['synthesis_id']}: {short_labels.get(it['synthesis_id'], '')}" for it in items)
                ax_l.text(x + 0.47, y + 0.42, txt, ha="center", va="center", color="#0f172a", fontsize=6.7, linespacing=1.35, fontweight="bold")
            else:
                ax_l.add_patch(mpatches.Rectangle((x, y), 0.94, 0.84, fc="#ffffff", ec="#e2e8f0", lw=0.6))
                ax_l.text(x + 0.47, y + 0.42, "—", ha="center", va="center", color="#cbd5e1", fontsize=9.0)

    ax_l.text(
        0.0, -0.32,
        "注：L4 唯一条目 SYN_08 为桑田 1960 年代“投入但效果甚微”之否定性历史报告反例；全库独立实测水文/绩效证据为 0 条。",
        fontsize=7.6, color="#475569",
    )

    # --- Right Panel: Outcome Evidence Inventory Bar Chart ---
    cats = [
        ("design_standard_or_reported_capacity", "设计标准 /\n志载抗雨能力", "#7c3aed"),
        ("historical_reported_outcome", "历史志书报告结果 /\n名义成本台账(非因果)", "#d97706"),
        ("measured_independent_performance", "独立实测水文 /\n净治理绩效", "#dc2626"),
        ("missing_outcome_evidence", "明确缺失的\n结果性证据停止线", "#475569"),
    ]
    counts = [sum(1 for r in out_rows if r["outcome_evidence_category"] == ck) for ck, _, _ in cats]
    y_pos = list(range(len(cats)))[::-1]

    bars = ax_r.barh(y_pos, counts, height=0.52, color=[c[2] for c in cats], edgecolor="white", lw=1.0)
    for y, cnt, (ck, _, col) in zip(y_pos, counts, cats):
        extra = " (实证库为 0!)" if ck == "measured_independent_performance" and cnt == 0 else " 项"
        ax_r.text(cnt + 0.18, y, f"{cnt}{extra}", va="center", fontsize=8.8, fontweight="bold", color=col)

    ax_r.set_yticks(y_pos)
    ax_r.set_yticklabels([c[1] for c in cats], fontsize=8.3)
    ax_r.set_xlim(0, max(counts) + 2.4)
    ax_r.set_xlabel(f"结果性证据审计条目数（总计 {len(out_rows)} 项，不含外部大规模检索）", fontsize=8.4)
    ax_r.set_title("B. 结果性证据盘点（Outcome Inventory）", fontsize=10.4, fontweight="bold", pad=12, color="#0f172a")
    ax_r.grid(axis="x", linestyle=":", alpha=0.5)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)

    fig.suptitle("SP-09B 跨案例 WM–WG 可评价层级综合与结果证据审计（投稿版 Fig. 4 原型）", fontsize=13.2, fontweight="bold", y=0.98, color="#0f172a")
    plt.tight_layout(rect=[0, 0.02, 1, 0.93])
    fig.savefig(out_dir / "fig4_sp09b_epistemic_fit_ladder.svg", format="svg")
    fig.savefig(out_dir / "fig4_sp09b_epistemic_fit_ladder.png", dpi=240)
    plt.close(fig)


if __name__ == "__main__":
    render_sp09b_epistemic_ladder(Path(__file__).resolve().parents[2] / "outputs" / "sp09b")
