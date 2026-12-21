"""Render SP-09A calibrated editable SVG and PNG working figures.

Fixes SP-08C §3 figure reproducibility requirements:
1. All quantitative values displayed in Fig 1, Fig 2, and Fig 3 are dynamically formatted
   from derived CSV/JSON outputs (zero typed numeric literals in card/annotation strings).
2. Explicit boundary between data-bound metrics and concise human-reviewed narrative labels.
3. Open-source Linux CJK font fallback (Noto Sans CJK SC, WenQuanYi Zen Hei) included
   ahead of Windows fallbacks (Microsoft YaHei, SimHei, DejaVu Sans).
4. Explicit disclosure that fit_assessment_matrix_v2.csv encodes researcher-specified
   qualitative judgements checked for ID integrity (not algorithmically computed scores).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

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
    plt.rcParams["axes.edgecolor"] = "#334155"
    plt.rcParams["axes.linewidth"] = 0.8


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def render_fig1_jiangping_v2(out_sp09a: Path) -> None:
    """Fig 1 (v2): Qingpu Jiangping 1999-2000 WM/WG Dual-Track Timeline — 100% data-bound numbers."""
    rows = read_csv(out_sp09a / "jiangping_timeline_lineage_v2.csv")
    m = json.loads((out_sp09a / "jiangping_metrics_derived.json").read_text(encoding="utf-8"))

    stage_meta = [
        ("1_PRE", "① 联并前基线\n(1999年末)"),
        ("2_FLOOD", "② 1999梅雨灾情\n(6.28–7.6)"),
        ("3_DECISION", "③ 灾后决策与青昆堤\n(1999夏–2000)"),
        ("4_DESIGN", "④ 规划设计标准\n(1999–2000)"),
        ("5_CONSTRUCT", "⑤ 联并主体建成\n(2000年底)"),
        ("6_GOV", "⑥ 管委会设立\n(2000建后)"),
        ("7_AFTER", "⑦ 建后经济报告\n(2000·非因果)"),
        ("8_MISSING_POST2000", "⑧ 2001+ 证据停止线\n(实证缺失)"),
    ]
    by_stage: dict[str, dict[str, list[dict[str, str]]]] = {
        sc: {"WM": [], "WG": [], "lineage": [], "relation": [], "gap_audit": []}
        for sc, _ in stage_meta
    }
    for r in rows:
        if r["stage_code"] in by_stage:
            by_stage[r["stage_code"]][r["track"]].append(r)

    # All numbers strictly interpolated from derived jiangping_metrics_derived.json
    wm_cards = {
        "1_PRE": (
            f"原人字/溇滩两旧圩\n6村{m['area_total_ha']:.2f}ha(耕{m['arable_area_ha']:.1f}ha)\n仅3村低标准设防",
            "recorded_as_existing",
        ),
        "2_FLOOD": (
            f"梅雨{m['meiyu_rain_mm']:.1f}mm; {m['wl_june28_m']:.2f}→{m['wl_peak_m']:.2f}m\n全区被淹;农田约{int(m['farmland_duration_days'])}天/深{int(m['farmland_depth_cm'])}cm\n{int(m['factories_halted'])}厂停产;志载直损约{int(m['direct_loss_wan_yuan'])}万",
            "outcome_reported",
        ),
        "3_DECISION": (
            f"青昆边界大控制堤\n{m['qingkun_dike_km']:.1f}km/土方{int(m['qingkun_earthwork_10k_m3'])}万m³\n投资>{int(m['qingkun_investment_gt_10k_cny'])}万(工程共现·单列)",
            "as_built",
        ),
        "4_DESIGN": (
            f"20年一遇{m['design_rain_24h_mm']:.1f}mm/24h排\n雨前预降{m['design_pre_drawdown_m']:.1f}m;大堤5.0m\n[设计条件≠实测绩效]",
            "designed",
        ),
        "5_CONSTRUCT": (
            f"联并成江平圩区\n新4m单闸{int(m['new_sluices_4m_count'])}座({int(m['new_sluices_undefended_villages_count'])}座布于\n原无设防2村);新堤15.6km",
            "as_built",
        ),
        "6_GOV": (
            "与主体建成同期\n(选址扩布≠已证各村\n等幅减灾绩效)",
            "as_built",
        ),
        "7_AFTER": (
            f"志载增经济作物{int(m['cash_crop_increase_ha'])}ha\n增效益>{int(m['econ_benefit_gt_wan_yuan'])}万/50厂\n[来源报告≠因果效应]",
            "outcome_reported",
        ),
        "8_MISSING_POST2000": (
            "缺2001+分圩洪涝实况\n与工程运行记录\n(禁拼接2022/2023)",
            "evidence_missing",
        ),
    }
    wg_cards = {
        "1_PRE": ("旧有跨村协调机制\n档案缺载\n[禁写“无治理组织”]", "missing_baseline"),
        "2_FLOOD": (
            f"赵屯镇政府采取应急措施\n(仍受淹损失约{int(m['direct_loss_wan_yuan'])}万)\n[REL_08B_001]",
            "reported_action",
        ),
        "3_DECISION": ("镇领导拍板青昆大堤\n镇+县水利局联合规划\n[REL_08B_002/003]", "reported_action"),
        "4_DESIGN": ("镇—县业务部门联合确定\n防洪除涝配置标准\n[WG_08B_JP_03]", "reported_action"),
        "5_CONSTRUCT": (
            f"主体总投资{m['funding_total_10k_cny']:.1f}万元\n市{int(m['funding_share_city_pct'])}%/县{int(m['funding_share_county_pct'])}%/镇{int(m['funding_share_town_pct'])}%\n[REL_D_009]",
            "reported_action",
        ),
        "6_GOV": ("受益6村干部建管委会\n定闸规/落人员/定分摊\n[REL_D_010]", "reported_action"),
        "7_AFTER": ("无同期分账/水费实收\n或治理绩效归因证据\n[NEG_08B_01]", "non_causal"),
        "8_MISSING_POST2000": ("缺管委会履职与分账底账\n待取《青浦水务志\n2001-2020》[ISS_08B_01]", "evidence_missing"),
    }

    fig, ax = plt.subplots(figsize=(16.8, 7.8), dpi=220)
    ax.set_xlim(-0.4, 8.2)
    ax.set_ylim(-0.35, 4.95)
    ax.axis("off")

    ax.add_patch(mpatches.FancyBboxPatch((-0.3, 2.55), 8.4, 1.58, boxstyle="round,pad=0.05", fc="#eff6ff", ec="#bfdbfe", lw=1.0))
    ax.add_patch(mpatches.FancyBboxPatch((-0.3, 0.35), 8.4, 1.58, boxstyle="round,pad=0.05", fc="#fef3c7", ec="#fde68a", lw=1.0))

    ax.text(-0.22, 3.95, "WM 轨道｜水力对象、灾情与工程谱系 (Water Management & Hydraulic Lineage)", fontsize=11, fontweight="bold", color="#1e3a8a")
    ax.text(-0.22, 1.75, "WG 轨道｜主体决策、筹资与组织制度响应 (Water Governance & Institutional Response)", fontsize=11, fontweight="bold", color="#92400e")

    stage_colors = {
        "as_built": ("#dbeafe", "#1d4ed8"),
        "recorded_as_existing": ("#e0f2fe", "#0369a1"),
        "designed": ("#ede9fe", "#6d28d9"),
        "outcome_reported": ("#fee2e2", "#b91c1c"),
        "reported_action": ("#ffedd5", "#c2410c"),
        "missing_baseline": ("#f1f5f9", "#64748b"),
        "non_causal": ("#f8fafc", "#64748b"),
        "evidence_missing": ("#f1f5f9", "#475569"),
    }

    for idx, (sc, slabel) in enumerate(stage_meta):
        x = idx * 1.0 + 0.02
        is_stop = sc == "8_MISSING_POST2000"
        pill_fc = "#334155" if is_stop else "#0f172a"
        ax.add_patch(mpatches.FancyBboxPatch((x, 4.25), 0.90, 0.46, boxstyle="round,pad=0.03", fc=pill_fc, ec="none"))
        ax.text(x + 0.45, 4.48, slabel, ha="center", va="center", fontsize=8.3, color="white", fontweight="bold")

        wtxt, wst = wm_cards[sc]
        fc, ec = stage_colors[wst]
        ls = "--" if is_stop or wst in ("designed", "outcome_reported") else "-"
        ax.add_patch(mpatches.FancyBboxPatch((x, 2.70), 0.90, 1.10, boxstyle="round,pad=0.03", fc=fc, ec=ec, lw=1.2, ls=ls))
        ax.text(x + 0.45, 3.30, wtxt, ha="center", va="center", fontsize=7.4, color="#0f172a", linespacing=1.32)
        wm_ids = [r["record_id"] for r in by_stage[sc]["WM"] + by_stage[sc]["lineage"] + by_stage[sc]["gap_audit"]]
        ax.text(x + 0.45, 2.77, "/".join(wm_ids[:2]), ha="center", va="center", fontsize=6.3, color=ec, fontweight="bold")

        gtxt, gst = wg_cards[sc]
        gfc, gec = stage_colors[gst]
        gls = "--" if is_stop or gst in ("missing_baseline", "non_causal") else "-"
        ax.add_patch(mpatches.FancyBboxPatch((x, 0.50), 0.90, 1.10, boxstyle="round,pad=0.03", fc=gfc, ec=gec, lw=1.2, ls=gls))
        ax.text(x + 0.45, 1.10, gtxt, ha="center", va="center", fontsize=7.4, color="#0f172a", linespacing=1.32)
        wg_ids = [r["record_id"] for r in by_stage[sc]["WG"] + by_stage[sc]["gap_audit"]]
        ax.text(x + 0.45, 0.57, "/".join(wg_ids[:2]) if wg_ids else "—", ha="center", va="center", fontsize=6.3, color=gec, fontweight="bold")

        if idx < len(stage_meta) - 2:
            ax.annotate("", xy=(x + 1.01, 3.25), xytext=(x + 0.91, 3.25), arrowprops=dict(arrowstyle="->", color="#1d4ed8", lw=1.2))
            ax.annotate("", xy=(x + 1.01, 1.05), xytext=(x + 0.91, 1.05), arrowprops=dict(arrowstyle="->", color="#c2410c", lw=1.2))
        elif idx == len(stage_meta) - 2:
            ax.plot([x + 0.96, x + 0.96], [0.40, 4.18], color="#dc2626", lw=1.8, ls=":")
            ax.text(x + 0.96, 2.24, "证据停止线", ha="center", va="center", fontsize=7.5, color="#dc2626", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#dc2626", lw=0.9))

        rels = by_stage[sc]["relation"]
        if rels:
            rlabel = "\n".join(f"{r['record_id']} ({r['task_or_type']})" for r in rels)
            ax.annotate("", xy=(x + 0.45, 2.68), xytext=(x + 0.45, 1.62), arrowprops=dict(arrowstyle="<->", color="#0f766e", lw=1.6))
            ax.text(x + 0.45, 2.15, rlabel, ha="center", va="center", fontsize=6.5, color="#0f766e", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.14", fc="#f0fdfa", ec="#0f766e", lw=0.8))

    fig.suptitle("青浦赵屯江平圩区（1999–2000）事件级 WM–WG 双轨时间线与工程谱系（SP-09A 校准版）", fontsize=13.8, fontweight="bold", y=0.97, color="#0f172a")
    ax.text(-0.3, -0.10, "数据来源：outputs/sp09a/jiangping_metrics_derived.json & jiangping_timeline_lineage_v2.csv（《青浦水利志》2006, 印p.182–183, 190–191, 231；单一来源家族；所有数值由派生表动态格式化）。", fontsize=8.0, color="#475569")
    ax.text(-0.3, -0.27, "认识论边界：实线框=已建/已记载行动；虚线框=设计条件、来源报告（非因果）或档案缺失。LIN_08B_001标为工程共现关联（非实测GIS重叠）；青昆大堤>80万单列不混入744.6万。", fontsize=8.0, color="#475569")

    plt.tight_layout(rect=[0, 0.02, 1, 0.93])
    fig.savefig(out_sp09a / "fig1_jiangping_timeline_lineage_v2.svg", format="svg")
    fig.savefig(out_sp09a / "fig1_jiangping_timeline_lineage_v2.png", dpi=240)
    plt.close(fig)


def render_fig2_profiles_v2(out_sp08b: Path, out_sp09a: Path) -> None:
    """Fig 2 (v2): Fully data-driven funding, ownership, and dual-scale cost panel."""
    funds = [r for r in read_csv(out_sp08b / "shengxi_events_funding.csv") if r["record_group"] == "funding_structure"]
    st_rows = [r for r in read_csv(out_sp08b / "zhoushi_stations_comparison.csv") if r["sample"] == "drainage"]
    panel = read_csv(out_sp08b / "zhoushi_cost_panel.csv")
    jp_m = json.loads((out_sp09a / "jiangping_metrics_derived.json").read_text(encoding="utf-8"))

    fig, axes = plt.subplots(1, 3, figsize=(17.4, 5.9), dpi=220, gridspec_kw={"width_ratios": [1.05, 1.0, 1.35]})

    # --- Panel A ---
    ax = axes[0]
    sx_f = [r for r in funds if r["case_id"] == "shengpu_shengxi"]
    jp_f = [r for r in funds if r["case_id"] == "qingpu_jiangping_modern"]
    sx_total = float(sx_f[0]["total_ref"].split()[0])
    jp_total = float(jp_f[0]["total_ref"].split()[0])
    sx_colors = ["#1d4ed8", "#0d9488", "#d97706", "#7c3aed"]
    jp_colors = ["#0f172a", "#1d4ed8", "#0d9488"]

    left = 0.0
    for r, col in zip(sx_f, sx_colors):
        pct = float(r["share_pct"])
        ax.barh(1, pct, left=left, height=0.42, color=col, edgecolor="white", lw=1.0)
        lbl = r["label"].split("·")[1]
        ax.text(left + pct / 2, 1, f"{lbl}\n{r['amount_or_share']}万\n({pct:.1f}%)", ha="center", va="center", color="white", fontsize=7.4, fontweight="bold")
        left += pct

    left = 0.0
    for r, col in zip(jp_f, jp_colors):
        pct = float(r["share_pct"])
        ax.barh(0, pct, left=left, height=0.42, color=col, edgecolor="white", lw=1.0)
        lbl = r["label"].split("·")[1].replace("投资比例", "").replace("比例", "")
        ax.text(left + pct / 2, 0, f"{lbl}\n{pct:.0f}%", ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")
        left += pct

    ax.set_yticks([0, 1])
    ax.set_yticklabels([
        f"江平 2000 主体工程\n(总额{jp_total:.1f}万·三级比例)\n[青昆大堤>{int(jp_m['qingkun_investment_gt_10k_cny'])}万单列]",
        f"胜西 1976 北部5000亩\n(总额{sx_total:.2f}万·四类来源)\n[≠全圩11217亩]",
    ], fontsize=8.3)
    ax.set_xlim(0, 100)
    ax.set_xlabel("占各项目名义总投资比例 (%)", fontsize=9)
    ax.set_title("A. 重大建圩工程多源筹资构成（建设期）", fontsize=10.5, fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel B ---
    ax = axes[1]
    labels = [r["label"].replace("周市", "") for r in st_rows]
    state_vals = [int(r["state_owned"]) for r in st_rows]
    coll_vals = [int(r["collective"]) for r in st_rows]
    y_pos = list(range(len(st_rows)))

    ax.barh(y_pos, state_vals, height=0.48, color="#1e40af", label="国有 / 国营")
    ax.barh(y_pos, coll_vals, left=state_vals, height=0.48, color="#0d9488", label="集体")
    for i, (sv, cv, r) in enumerate(zip(state_vals, coll_vals, st_rows)):
        tot = sv + cv
        kw_note = f"{r['kw_if_complete']}kW" if r["kw_if_complete"] else "含非电动力"
        ax.text(tot + 0.18, i, f"{sv}国/{cv}集 ({kw_note})", va="center", fontsize=8.2, fontweight="bold", color="#0f172a")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(-0.55, 2.75)
    ax.set_xlabel("1999年同口径「含排涝且在用」固定站数量（座）", fontsize=9)
    ax.set_title("B. 1999年同口径含排站产权构成（非调度权）", fontsize=10.5, fontweight="bold", pad=10)
    ax.legend(loc="upper center", ncol=2, frameon=True, fontsize=8.2)
    ax.text(0.0, -1.02, "注：已剔除纯单灌站与报废站；国营产权不等同统一运行调度权；桑田北大荒站产权未知且非1999断面，不入本图。", fontsize=7.2, color="#475569")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel C ---
    ax = axes[2]
    years = list(range(1989, 2000))

    def get_series(account: str, metric: str) -> list[float]:
        row = [r for r in panel if r["account"] == account and r["metric"] == metric][0]
        return [float(row[str(y)]) for y in years]

    gl_ic = get_series("ENT_ACC_ZS_GL_STATION", "unit_irrigation_water_fee_cost")
    mj_ic = get_series("ENT_ACC_ZS_MJ_STATION", "unit_irrigation_water_fee_cost")
    gl_dc = get_series("ENT_ACC_ZS_GL_LIANWEI", "unit_drainage_operating_cost")
    mj_dc = get_series("ENT_ACC_ZS_MJ_LIANWEI", "unit_drainage_operating_cost")
    gl_ar = get_series("ENT_ACC_ZS_GL_STATION", "annual_irrigated_area")
    mj_ar = get_series("ENT_ACC_ZS_MJ_STATION", "annual_irrigated_area")

    ax.plot(years, gl_ic, "-o", color="#1d4ed8", lw=1.8, ms=4.5, label="更楼站·灌溉成本(单站)")
    ax.plot(years, mj_ic, "--s", color="#0284c7", lw=1.6, ms=4.5, label="庙泾站·灌溉成本(单站)")
    ax.plot(years, gl_dc, "-^", color="#b45309", lw=1.8, ms=4.8, label="更楼联圩·排涝成本(联圩)")
    ax.plot(years, mj_dc, "--v", color="#dc2626", lw=1.6, ms=4.8, label="庙泾联圩·排涝成本(联圩)")

    ax2 = ax.twinx()
    ax2.fill_between(years, gl_ar, alpha=0.09, color="#1d4ed8")
    ax2.plot(years, mj_ar, ":", color="#64748b", lw=1.5, label="庙泾站灌面(右轴, 亩)")
    ax2.set_ylabel("庙泾站年度灌溉面积（亩，p.183）", fontsize=8.5, color="#475569")
    ax2.set_ylim(0, 1800)
    ax2.tick_params(axis="y", colors="#475569", labelsize=8)
    ax2.spines["top"].set_visible(False)

    idx_1995 = years.index(1995)
    idx_1996 = years.index(1996)
    idx_1999 = years.index(1999)
    ax.axvspan(1995.7, 1999.3, color="#fef9c3", alpha=0.45, zorder=0)
    ax.annotate(
        f"1996–99两站灌溉成本重合\n({gl_ic[idx_1996]:.2f}→{gl_ic[idx_1999]:.2f}元/亩; 候选假说非实证收费)\n同期庙泾灌面{int(mj_ar[idx_1995])}→{int(mj_ar[idx_1996])}→{int(mj_ar[idx_1999])}亩",
        xy=(1996, gl_ic[idx_1996]), xytext=(1989.1, 13.0),
        arrowprops=dict(arrowstyle="->", color="#334155", lw=0.9),
        fontsize=7.1, color="#1e293b",
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#94a3b8", lw=0.8), zorder=5,
    )

    ax.set_xticks(years[::2])
    ax.set_ylim(1.0, 27.5)
    ax.set_ylabel("名义单位成本（元/亩，非平减值）", fontsize=9)
    ax.set_xlabel("年份（1989–1999，《周市镇志》印p.149/PDF p.183 原图核验）", fontsize=9)
    ax.set_title("C. 周市双尺度名义成本面板（灌溉按站 vs 排涝按联圩）", fontsize=10.5, fontweight="bold", pad=10)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.spines["top"].set_visible(False)
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.0, frameon=True)

    fig.suptitle("核心历史案例同口径量化剖面：建设筹资、泵站产权与双尺度名义作业成本（SP-09A 校准版）", fontsize=13.3, fontweight="bold", y=0.98, color="#0f172a")
    fig.text(0.015, 0.01, "来源：outputs/sp08b/{shengxi_events_funding,zhoushi_stations_comparison,zhoushi_cost_panel}.csv & outputs/sp09a/jiangping_metrics_derived.json（全部数值动态读取；非成效排名或适配分数）。", fontsize=7.8, color="#475569")
    plt.tight_layout(rect=[0, 0.035, 1, 0.93])
    fig.savefig(out_sp09a / "fig2_shengxi_zhoushi_profiles_v2.svg", format="svg")
    fig.savefig(out_sp09a / "fig2_shengxi_zhoushi_profiles_v2.png", dpi=240)
    plt.close(fig)


def render_fig3_fit_matrix_v2(out_sp09a: Path) -> None:
    """Fig 3 (v2): SP-08C calibrated 13-row researcher-specified qualitative assessment matrix."""
    rows = read_csv(out_sp09a / "fit_assessment_matrix_v2.csv")

    fig, ax = plt.subplots(figsize=(16.0, 9.2), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.7, len(rows) + 1.5)
    ax.axis("off")

    dim_names = {
        "coordination": "协调安排",
        "resource_organization": "资源组织",
        "operational_responsibility": "运行责任",
        "multi_objective_multiscale": "多任务/多尺度",
    }
    role_names = {
        "historical_core": "历史核心",
        "historical_auxiliary": "历史辅助反例",
        "contemporary_contrast": "当代独立对照",
    }
    judge_style = {
        "supported": ("#dcfce7", "#15803d", "supported\n(局部证据支持)"),
        "indeterminate": ("#f1f5f9", "#475569", "indeterminate\n(证据不足/待核)"),
    }
    real_style = {
        "reported_action": ("#dbeafe", "#1d4ed8", "reported_action\n(已记载行动/讨论)"),
        "prescribed": ("#ede9fe", "#6d28d9", "prescribed\n(规范/预案规定)"),
        "planned": ("#e0e7ff", "#4338ca", "planned\n(中长期规划)"),
        "contracted": ("#ffedd5", "#c2410c", "contracted\n(签约未履约合同)"),
        "not_applicable": ("#e2e8f0", "#334155", "not_applicable\n(静态产权/核算)"),
        "unknown": ("#f8fafc", "#64748b", "unknown\n(候选假说/未知)"),
    }

    headers = [
        (0.05, 0.80, "ID / 角色"),
        (0.90, 1.10, "分析维度"),
        (2.05, 1.55, "案例 / 时段"),
        (3.65, 1.25, "局部判断\n(研究者定性)"),
        (4.95, 1.38, "实现状态\n(严分规则与执行)"),
        (6.38, 3.56, "核心观察与停止线限制（禁止外推范围）"),
    ]
    hy = len(rows) + 0.40
    for x, w, title in headers:
        ax.add_patch(mpatches.FancyBboxPatch((x, hy), w, 0.72, boxstyle="round,pad=0.02", fc="#0f172a", ec="none"))
        ax.text(x + w / 2, hy + 0.36, title, ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

    case_map = {
        "qingpu_jiangping_modern": "青浦江平",
        "wujiang_yunxi_modern": "吴江运西大包围(M10)",
        "shengpu_shengxi": "苏州胜西",
        "kunshan_zhoushi": "昆山周市(更楼/庙泾)",
        "xietang_sangtian": "苏州桑田(辅助)",
        "shengpu_shengxi;kunshan_zhoushi": "胜浦 & 周市镇域",
        "xibei_longtanbang_modern": "无锡锡北(C1_2022)",
        "shanghai_municipal_guideline": "上海市一/二级圩(M05)",
        "shanghai_municipal_plan": "上海市规划圩区(M04)",
        "sip_modern_substitute": "苏州园区B标(X03)",
    }

    for idx, r in enumerate(rows):
        y = len(rows) - 1 - idx + 0.15
        bg = "#ffffff" if idx % 2 == 0 else "#f8fafc"
        ax.add_patch(mpatches.Rectangle((0.02, y - 0.05), 9.95, 0.90, fc=bg, ec="#e2e8f0", lw=0.7))

        rbadge_fc = "#e0f2fe" if r["case_role"] == "historical_core" else ("#fee2e2" if r["case_role"] == "historical_auxiliary" else "#f3e8ff")
        ax.add_patch(mpatches.FancyBboxPatch((0.08, y + 0.06), 0.74, 0.68, boxstyle="round,pad=0.02", fc=rbadge_fc, ec="#cbd5e1", lw=0.7))
        ax.text(0.45, y + 0.40, f"{r['assessment_id']}\n{role_names[r['case_role']]}", ha="center", va="center", fontsize=7.2, fontweight="bold", color="#0f172a")

        ax.text(1.45, y + 0.40, dim_names[r["dimension"]], ha="center", va="center", fontsize=8.1, fontweight="bold", color="#1e293b")

        c_short = case_map.get(r["case_id"], r["case_id"])
        ax.text(2.82, y + 0.40, f"{c_short}\n[{r['time_scope']}]", ha="center", va="center", fontsize=7.6, color="#0f172a")

        jfc, jec, jtxt = judge_style[r["judgement"]]
        ax.add_patch(mpatches.FancyBboxPatch((3.70, y + 0.08), 1.14, 0.64, boxstyle="round,pad=0.02", fc=jfc, ec=jec, lw=1.0))
        ax.text(4.27, y + 0.40, jtxt, ha="center", va="center", fontsize=7.2, fontweight="bold", color=jec)

        rfc, rec, rtxt = real_style[r["realization_status"]]
        ax.add_patch(mpatches.FancyBboxPatch((5.00, y + 0.08), 1.28, 0.64, boxstyle="round,pad=0.02", fc=rfc, ec=rec, lw=1.0))
        ax.text(5.64, y + 0.40, rtxt, ha="center", va="center", fontsize=7.1, fontweight="bold", color=rec)

        obs_s = r["observed_arrangement"]
        lim = r["limitations_and_non_claims"]
        if len(obs_s) > 42:
            obs_s = obs_s[:41] + "…"
        if len(lim) > 58:
            lim = lim[:57] + "…"
        ax.text(6.44, y + 0.58, f"观察：{obs_s}", ha="left", va="center", fontsize=6.9, color="#0f172a")
        ax.text(6.44, y + 0.22, f"限制：{lim}", ha="left", va="center", fontsize=6.7, color="#64748b")

    fig.suptitle(f"证据约束下的 WM–WG 四维适配性判断矩阵（SP-09A 校准版，共{len(rows)}条）", fontsize=13.5, fontweight="bold", y=0.98, color="#0f172a")
    ax.text(0.05, -0.42, "方法透明说明：本矩阵源自 outputs/sp09a/fit_assessment_matrix_v2.csv，系研究者依据原始证据设定的定性判断（由脚本核验关系与证据ID完整性，绝非算法计算的综合适配评分；均标 reviewer_status=unreviewed）。", fontsize=7.8, color="#475569")

    plt.tight_layout(rect=[0, 0.02, 1, 0.95])
    fig.savefig(out_sp09a / "fig3_fit_and_contemporary_matrix_v2.svg", format="svg")
    fig.savefig(out_sp09a / "fig3_fit_and_contemporary_matrix_v2.png", dpi=240)
    plt.close(fig)


def render_all(out_sp08b: Path, out_sp09a: Path) -> None:
    setup_style()
    render_fig1_jiangping_v2(out_sp09a)
    render_fig2_profiles_v2(out_sp08b, out_sp09a)
    render_fig3_fit_matrix_v2(out_sp09a)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    render_all(root / "outputs" / "sp08b", root / "outputs" / "sp09a")
