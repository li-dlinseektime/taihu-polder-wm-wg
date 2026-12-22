"""Render SP-10C data-driven visual summary (editable SVG + high-DPI PNG).

All counts and dimensions are read dynamically from outputs/sp10c/*.csv and sp10c_summary.json.
"""

from __future__ import annotations

import csv
import json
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


def render_sp10c_overview(out_dir: Path) -> None:
    setup_style()
    lit = read_csv(out_dir / "core_literature_verification_catalog.csv")
    iwrm = read_csv(out_dir / "iwrm_finding_mechanism_implication_matrix.csv")
    dutch = read_csv(out_dir / "dutch_comparative_reflection_matrix.csv")
    reg = read_csv(out_dir / "regional_scale_evidence_increment_and_calibration.csv")
    summary = json.loads((out_dir / "sp10c_summary.json").read_text(encoding="utf-8"))

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(17.4, 6.8), dpi=220, gridspec_kw={"width_ratios": [1.0, 1.52]}
    )

    # --- Panel A: Core Literature Catalog by Cluster & Bib Verification ---
    clusters = [
        ("closest_taihu_delta", "最相近太湖/三角洲研究\n(Wang23/Nolf21/王13/高04/刘23/杨22)", "#1d4ed8"),
        ("institutional_fit", "制度适配理论\n(Young/Folke/Ekstrom/Moss/Epstein)", "#0f766e"),
        ("multilevel_governance", "多层级治理与多中心\n(Pahl-Wostl/Moss&Newig/Ostrom/OECD)", "#0284c7"),
        ("iwrm_and_historical", "IWRM 反思与历史水治理\n(GWP/Biswas/Giordano/Benson/Woodhouse)", "#7c3aed"),
        ("river_chief_system", "中国河长制实证研究\n(Chien/Wang&Chen/Li/Ouyang/Wu)", "#d97706"),
        ("dutch_comparative", "荷兰制度文件与反思文献\n(OECD14/Havekes/Rijke/vanAlphen等)", "#be123c"),
    ]
    y_pos = list(range(len(clusters)))[::-1]
    totals = [sum(1 for r in lit if r["cluster"] == ck) for ck, _, _ in clusters]
    doi_verified = [
        sum(
            1
            for r in lit
            if r["cluster"] == ck
            and r["bib_verification_status"] in ("crossref_doi_verified", "chndoi_verified")
        )
        for ck, _, _ in clusters
    ]
    other_verified = [t - d for t, d in zip(totals, doi_verified)]

    ax1.barh(y_pos, doi_verified, height=0.56, color=[c[2] for c in clusters], edgecolor="white", label="Crossref / CHNDOI 精确核验")
    ax1.barh(
        y_pos,
        other_verified,
        left=doi_verified,
        height=0.56,
        color="#94a3b8",
        hatch="///",
        edgecolor="white",
        label="官方制度文件 / 出版社目录核验",
    )
    for y, t, d in zip(y_pos, totals, doi_verified):
        ax1.text(t + 0.18, y, f"{t} 篇 (DOI核验 {d})", va="center", fontsize=8.0, fontweight="bold", color="#0f172a")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([c[1] for c in clusters], fontsize=7.9)
    ax1.set_xlim(0, max(totals) + 4.8)
    ax1.set_xlabel(f"SP-10C 核心文献核验目录条数（总计 {summary['core_literature_total']} 篇；0 编造 DOI）", fontsize=8.5)
    ax1.set_title("A. 核心文献聚类与书目核验构成", fontsize=10.5, fontweight="bold", pad=12)
    ax1.legend(loc="upper right", fontsize=7.6, frameon=True)
    ax1.grid(axis="x", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel B: Calibrated Argumentation Chain (Finding -> Mechanism -> IWRM -> Dutch Mirror) ---
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0.15, 7.25)
    ax2.axis("off")
    ax2.text(
        0.08,
        6.92,
        f"B. 论文论证链校准架构（{len(iwrm)} 项 IWRM 维度 × {len(dutch)} 项荷兰有限镜鉴 × {len(reg)} 项区域口径校准）",
        fontsize=10.3,
        fontweight="bold",
        color="#0f172a",
    )

    cards = [
        (
            5.25,
            "#eff6ff",
            "#1d4ed8",
            "1. 区域尺度口径校准层（不覆写 SP-10B 原文件）",
            "• 纳入高俊峰/陆铭峰(2004)七县市 12,800→2,600(印pp.204–205)与刘克强/蔡文婷(2023)图2(1997 vs 2020)\n"
            "• 撤回 SP-10B 对杨素等(2022) 4,944 圩的“约2020年”标签；严禁跨文献拼接，上海 48 vs 302/304 严禁直比\n"
            "• 刘克强/蔡文婷(2023)表1水动力水位影响单独标为外部模型证据（本研究实测=0、因果净效应=0）",
        ),
        (
            3.72,
            "#f0fdfa",
            "#0f766e",
            "2. 原创增量定位层（清晰切割 5 篇最相近文献 + 4 支理论脉络）",
            "• 不再宣称首创长时段形态叙事(Wang23/王13)、首创中荷宏大三角洲对比(Nolf21)或首证宏观并圩外部性(高04/刘23)\n"
            "• 真实原创增量：(i) 圩区/泵站微观档案 WM–WG 对齐与反例检验；(ii) 五层适配证据阶梯与实现状态分层方法；\n"
            "  (iii) 将河长制主导的河道治理讨论补齐至封闭/半封闭圩区内部工程与运维制度层",
        ),
        (
            2.18,
            "#fefce8",
            "#b45309",
            "3. IWRM 五维论证链（严格区分：经验发现 ≠ 外部证据 ≠ 理论解释 ≠ 规范建议）",
            "• 尺度协调(水力/行政边界非重合) | 任务差异化(排涝/灌溉跨镇产权分异) | 建管衔接(筹资强/常年运维脆弱)\n"
            "• 多目标耦合(防洪—活水—生态—数字分层) | 跨界排涝外部性(强排抬升外河水位) | 制度存在≠治理实效\n"
            "• 每项建议均绑定适用边界与禁止推论，杜绝由观察到某制度存在直接推出其绩效优越性",
        ),
        (
            0.55,
            "#fff1f2",
            "#be123c",
            "4. 荷兰经验有限比较反思（纠偏原稿 1120，仅作同问题维度解释性镜鉴）",
            "• 纠偏原稿[P64]“荷兰历史高度集权”史实混同；补齐水务税(watersysteemheffing)与法定三角洲基金(Deltafonds)核心对照\n"
            "• 纳入荷兰真实张力：OECD(2014)公众“认知缺口”、2023废除企业保留席位(geborgde zetels)、央地框架谈判成本\n"
            "• 明示宪政/财税/土地制度不可迁移边界，不写成对称双国实证或普适改革蓝图",
        ),
    ]

    for y, fc, ec, title, body in cards:
        ax2.add_patch(
            mpatches.FancyBboxPatch(
                (0.08, y),
                9.82,
                1.28,
                boxstyle="round,pad=0.04",
                fc=fc,
                ec=ec,
                lw=1.15,
            )
        )
        ax2.text(0.28, y + 1.04, title, ha="left", va="center", fontsize=8.5, fontweight="bold", color=ec)
        ax2.text(0.28, y + 0.48, body, ha="left", va="center", fontsize=7.25, color="#1e293b", linespacing=1.34)

    # Arrows connecting layers downwards
    for y_top in (5.24, 3.71, 2.17):
        ax2.annotate(
            "",
            xy=(4.98, y_top - 0.16),
            xytext=(4.98, y_top - 0.01),
            arrowprops=dict(arrowstyle="->", color="#475569", lw=1.4),
        )

    fig.suptitle(
        "SP-10C 文献定位、区域口径校准、IWRM 论证链与荷兰有限比较架构总览",
        fontsize=13.2,
        fontweight="bold",
        y=0.98,
        color="#0f172a",
    )
    fig.text(
        0.015,
        0.012,
        "注：所有条数由 outputs/sp10c/*.csv 动态读取；书目核验区分 Crossref/CHNDOI 精确核验与官方/出版社目录核验；正文实证严守“零综合适配分、零外部模型冒充实测、零因果净效应夸大”。",
        fontsize=7.6,
        color="#475569",
    )
    plt.tight_layout(rect=[0, 0.035, 1, 0.935])
    fig.savefig(out_dir / "fig_sp10c_positioning_and_iwrm_chain.svg", format="svg")
    fig.savefig(out_dir / "fig_sp10c_positioning_and_iwrm_chain.png", dpi=240)
    plt.close(fig)


if __name__ == "__main__":
    render_sp10c_overview(Path(__file__).resolve().parents[2] / "outputs" / "sp10c")
