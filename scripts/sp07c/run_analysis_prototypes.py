"""
run_analysis_prototypes.py
--------------------------
Implements SP-07C Task B (WM-WG Relationship Analysis Prototypes) and Task C
(Zhoushi Cross-Case Transfer Validation).

Produces:
  Prototype 1: Multi-Level Hierarchical Coupling & Epistemic Gap Matrix
               (outputs/sp07c/prototype1_hierarchical_coupling_matrix.csv,
                outputs/sp07c/prototype1_coupling_and_gaps.png)
  Prototype 2: Typed Multi-Layer Actor-Resource-Object Relationship Network &
               Ownership/Resource Structural Profile
               (outputs/sp07c/prototype2_typed_network_metrics.csv,
                outputs/sp07c/prototype2_resource_burden_profile.csv,
                outputs/sp07c/prototype2_typed_relation_network.png)
  Prototype 3: Cross-Case Parallel Institutional Agency & Polder Evolution Timeline
               (outputs/sp07c/prototype3_lineage_and_regime_timeline.png)
  Task C:      3-Case Transfer Comparison (Sangtian vs Shengxi vs Zhoushi)
               (outputs/sp07c/zhoushi_transfer_comparison.csv,
                outputs/sp07c/zhoushi_transfer_comparison.png)

EPISTEMIC GUARDRAILS:
- NEVER computes a composite governance fit/resilience index.
- NEVER interprets network degree/centrality as actual political power.
- Explicitly distinguishes Direct Bilateral vs Hierarchical Scope-Applicable
  (unverified local execution) vs Archival Gap vs Explicit Tension/Failure.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np

# Configure clean Chinese-capable fonts on Windows
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_V02 = REPO_ROOT / "data" / "sp07c_v0_2"
OUT_DIR = REPO_ROOT / "outputs" / "sp07c"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PERIODS = [
    ("P1_1949_1957_Early_Reform", "P1\n1949–1957\n小乡救灾与初联"),
    ("P2_1958_1970_Commune_Early_Polder", "P2\n1958–1970\n公社化与初建圩站"),
    ("P3_1971_1979_Campaign_Lianwei", "P3\n1971–1979\n吨粮方会战与大联圩"),
    ("P4_1980_1999_PostHRS_Formalization", "P4\n1980–1999\n联产承包·制度化·园区"),
]

DOMAINS = [
    ("D1_Polder_Dike", "D1 联圩并圩与圩堤"),
    ("D2_River_Sluice", "D2 河网·三闸·沟系"),
    ("D3_Station_Power", "D3 排灌泵站与动力"),
    ("D4_Resource_Burden", "D4 筹资·劳力·负担"),
    ("D5_Agency_Maint", "D5 机构·产权·管护"),
    ("D6_Flood_Effect", "D6 洪涝检验与效果"),
]

TASK_TO_DOMAIN = {
    "polder_merger_reorg": "D1_Polder_Dike",
    "dike_or_polder_engineering": "D1_Polder_Dike",
    "sluice_or_river_dredging": "D2_River_Sluice",
    "drainage_irrigation_station": "D3_Station_Power",
    "labor_mobilization": "D4_Resource_Burden",
    "funding_and_burden_policy": "D4_Resource_Burden",
    "org_and_agency": "D5_Agency_Maint",
    "asset_and_maintenance_responsibility": "D5_Agency_Maint",
    "village_admin_lineage": "D5_Agency_Maint",
    "flood_control_operation": "D6_Flood_Effect",
}

FOCAL_SCALES = {"lianwei_polder", "single_polder", "project_or_facility", "village_or_brigade"}
SUPERIOR_SCALES = {"township_or_commune", "county_regional"}


def load_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def classify_cell_state(records: list[dict], case_group: str, period: str, domain: str) -> tuple[str, str]:
    """
    Transparently classify a (case_group, period, domain) cell into one of 6 epistemic states.
    Strictly preserves boundary caveats (e.g., Sangtian pre-1959 was NOT in Xietang!).
    """
    if not records:
        return "NO_RECORD", "资料未见记载"

    # Special hard boundary rule from X02 B76/B302: Sangtian transferred to Xietang in April 1959!
    if case_group == "xietang_sangtian" and period == "P1_1949_1957_Early_Reform":
        # Only township Xietang records exist; cannot project onto Sangtian polder
        sides = {r["side"] for r in records}
        if "BOTH_MIXED" in sides or ("WM" in sides and "WG" in sides):
            return "HIERARCHICAL_BOUNDARY_CAVEAT", "斜塘镇域双侧（桑田1959前属甪直/淞南，不可下推）"
        return "WG_ONLY_GAP" if "WG" in sides else "WM_ONLY_GAP", "仅斜塘镇域单侧（桑田未入斜塘）"

    # Check explicit operational failure / negative-effectiveness tension
    tension_ids = {"XT_R1_009", "XT_R1_024", "XT_R1_033", "XT_R1_034"}
    focal_recs = [r for r in records if r["object_scale"] in FOCAL_SCALES]
    sup_recs = [r for r in records if r["object_scale"] in SUPERIOR_SCALES]

    def has_wm(rs):
        return any(r["side"] in ("WM", "BOTH_MIXED") for r in rs)

    def has_wg(rs):
        return any(r["side"] in ("WG", "BOTH_MIXED") for r in rs)

    has_tension = any(r["evidence_id"] in tension_ids for r in records)

    # 1. Direct bilateral on focal polder/project/facility OR direct township flood/campaign bilateral
    if has_wm(focal_recs) and has_wg(focal_recs):
        if has_tension:
            return "EXPLICIT_TENSION_BILATERAL", "对象级双侧 + 显性张力/低效记录"
        return "DIRECT_BILATERAL", "对象级直接 WM–WG 双侧证据"

    # 2. Hierarchical coupling: focal WM + superior WG (or vice versa) -> explicitly bounded!
    if (has_wm(focal_recs) and has_wg(sup_recs)) or (has_wg(focal_recs) and has_wm(sup_recs)):
        if has_tension:
            return "EXPLICIT_TENSION_BILATERAL", "跨层级关联 + 显性张力/失效记录"
        return "HIERARCHICAL_LINKED", "层级传导双侧（镇制覆盖圩区，未证本地实操）"

    # 3. Superior-level direct bilateral (township flood response, agency, or township merger)
    if has_wm(sup_recs) and has_wg(sup_recs):
        if has_tension:
            return "EXPLICIT_TENSION_BILATERAL", "镇域双侧 + 显性失效/体制逆转记录"
        return "TOWNSHIP_BILATERAL", "镇域上位双侧证据（需核圩级落点）"

    # 4. Unilateral gaps (archival gap != governance absence!)
    if has_wm(records) and not has_wg(records):
        return "WM_ONLY_GAP", "仅见 WM 工程/存量（缺对应 WG 记录，非无治理）"
    if has_wg(records) and not has_wm(records):
        return "WG_ONLY_GAP", "仅见 WG 机构/制度（缺对应 WM 落点）"
    return "NO_RECORD", "无有效核心记录"


def build_prototype_1(core_ev: list[dict], zs_ev: list[dict]) -> list[dict]:
    cases = [
        ("xietang_sangtian", "案例1：斜塘—桑田圩（X01/X02）", core_ev),
        ("shengpu_shengxi", "案例2：胜浦—胜西联圩（V01/V02）", core_ev),
    ]
    if zs_ev:
        cases.append(("kunshan_zhoushi", "迁移案例3：周市—更楼/庙泾联圩（H00-03）", zs_ev))

    matrix_rows = []
    for cg, cname, ev_list in cases:
        sub = [r for r in ev_list if r["case_group"] == cg and r.get("include_in_core_analysis", "YES") == "YES"]
        for p_code, p_lbl in PERIODS:
            for d_code, d_lbl in DOMAINS:
                cell_recs = [
                    r for r in sub
                    if r["period_bucket"] == p_code and TASK_TO_DOMAIN.get(r["task_domain"], "") == d_code
                ]
                # Also map resource-bearing records into D4 when they have explicit resource_or_burden_detail
                if d_code == "D4_Resource_Burden":
                    extra = [
                        r for r in sub
                        if r["period_bucket"] == p_code
                        and r not in cell_recs
                        and (r.get("resource_or_burden_detail") or "").strip()
                        and r["task_domain"] not in ("org_and_agency", "village_admin_lineage")
                    ]
                    cell_recs = cell_recs + extra
                # Map asset-ownership / maintenance records into D5 if station table carries ownership
                if d_code == "D5_Agency_Maint":
                    extra = [
                        r for r in sub
                        if r["period_bucket"] == p_code
                        and r not in cell_recs
                        and r["evidence_id"] in ("XT_R1_036", "SP_R1_023", "ZS_C_011", "ZS_C_012")
                    ]
                    cell_recs = cell_recs + extra

                state, note = classify_cell_state(cell_recs, cg, p_code, d_code)
                wm_n = sum(1 for r in cell_recs if r["side"] in ("WM", "BOTH_MIXED"))
                wg_n = sum(1 for r in cell_recs if r["side"] in ("WG", "BOTH_MIXED"))
                focal_n = sum(1 for r in cell_recs if r["object_scale"] in FOCAL_SCALES)
                sup_n = sum(1 for r in cell_recs if r["object_scale"] in SUPERIOR_SCALES)
                matrix_rows.append(
                    {
                        "case_group": cg,
                        "case_label": cname,
                        "period_bucket": p_code,
                        "domain": d_code,
                        "domain_label": d_lbl,
                        "epistemic_state": state,
                        "record_count": len(cell_recs),
                        "wm_count": wm_n,
                        "wg_count": wg_n,
                        "focal_scale_count": focal_n,
                        "superior_scale_count": sup_n,
                        "evidence_ids": ";".join(r["evidence_id"] for r in cell_recs),
                        "epistemic_note": note,
                    }
                )

    out_csv = OUT_DIR / "prototype1_hierarchical_coupling_matrix.csv"
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(matrix_rows[0].keys()))
        w.writeheader()
        w.writerows(matrix_rows)

    # Plot Prototype 1 Heatmap/Matrix Figure
    state_meta = {
        "DIRECT_BILATERAL": (1, "#1B6CA8", "对象级直接双侧 (WM+WG)", "white"),
        "EXPLICIT_TENSION_BILATERAL": (2, "#D95F02", "双侧+显性失效/张力", "white"),
        "HIERARCHICAL_LINKED": (3, "#5DA5DA", "层级传导双侧 (镇制不下推)", "white"),
        "TOWNSHIP_BILATERAL": (4, "#8CC6EC", "镇域上位双侧", "#1A252F"),
        "HIERARCHICAL_BOUNDARY_CAVEAT": (5, "#E6AB02", "镇域双侧 (区划前史禁下推)", "#1A252F"),
        "WM_ONLY_GAP": (6, "#F4B183", "仅 WM (档案缺口≠无治理)", "#1A252F"),
        "WG_ONLY_GAP": (7, "#C5B0D5", "仅 WG (缺对象级工程落点)", "#1A252F"),
        "NO_RECORD": (8, "#F2F4F7", "资料未见记载", "#7F8C8D"),
    }

    n_cases = len(cases)
    fig, axes = plt.subplots(1, n_cases, figsize=(5.8 * n_cases, 6.4), dpi=220)
    if n_cases == 1:
        axes = [axes]

    for ax, (cg, cname, _) in zip(axes, cases):
        sub_m = [r for r in matrix_rows if r["case_group"] == cg]
        lookup = {(r["domain"], r["period_bucket"]): r for r in sub_m}
        ax.set_xlim(0, len(PERIODS))
        ax.set_ylim(0, len(DOMAINS))
        for ri, (d_code, d_lbl) in enumerate(reversed(DOMAINS)):
            for ci, (p_code, p_lbl) in enumerate(PERIODS):
                row = lookup[(d_code, p_code)]
                st = row["epistemic_state"]
                _, col, _, txt_col = state_meta[st]
                rect = mpatches.FancyBboxPatch(
                    (ci + 0.05, ri + 0.06),
                    0.90,
                    0.88,
                    boxstyle="round,pad=0.02,rounding_size=0.06",
                    facecolor=col,
                    edgecolor="#FFFFFF",
                    linewidth=1.5,
                )
                ax.add_patch(rect)
                short_tag = {
                    "DIRECT_BILATERAL": "直接双侧",
                    "EXPLICIT_TENSION_BILATERAL": "双侧·张力",
                    "HIERARCHICAL_LINKED": "层级覆盖",
                    "TOWNSHIP_BILATERAL": "镇域双侧",
                    "HIERARCHICAL_BOUNDARY_CAVEAT": "前史禁下推",
                    "WM_ONLY_GAP": "仅WM缺口",
                    "WG_ONLY_GAP": "仅WG缺口",
                    "NO_RECORD": "未见记载",
                }[st]
                if row["record_count"] > 0:
                    label_txt = f"{short_tag}\n(M:{row['wm_count']} G:{row['wg_count']})"
                else:
                    label_txt = "—"
                ax.text(
                    ci + 0.5,
                    ri + 0.5,
                    label_txt,
                    ha="center",
                    va="center",
                    fontsize=8.3,
                    fontweight="bold" if st in ("DIRECT_BILATERAL", "EXPLICIT_TENSION_BILATERAL") else "normal",
                    color=txt_col,
                )
        ax.set_xticks([i + 0.5 for i in range(len(PERIODS))])
        ax.set_xticklabels([p[1] for p in PERIODS], fontsize=8.5)
        ax.set_yticks([i + 0.5 for i in range(len(DOMAINS))])
        if ax == axes[0]:
            ax.set_yticklabels([d[1] for d in reversed(DOMAINS)], fontsize=9.2, fontweight="bold")
        else:
            ax.set_yticklabels([])
        ax.set_title(cname, fontsize=11, fontweight="bold", pad=10, color="#1A252F")
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.tick_params(length=0)

    # Legend below
    handles = [
        mpatches.Patch(facecolor=col, edgecolor="#CCCCCC", label=lbl)
        for _, (_, col, lbl, _) in state_meta.items()
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=8.5,
        bbox_to_anchor=(0.5, 0.01),
    )
    fig.suptitle(
        "原型一：多层级 WM–WG 耦合状态与档案证据缺口矩阵（SP-07C v0.2）\n"
        "注：M/G 为该单元格内含 WM/WG 侧证据条数；仅反映史料覆盖与层级结构，严禁解释为治理适配率或绩效得分",
        fontsize=11.5,
        fontweight="bold",
        y=0.98,
        color="#111827",
    )
    plt.tight_layout(rect=[0, 0.09, 1, 0.90])
    plt.savefig(OUT_DIR / "prototype1_coupling_and_gaps.png", dpi=220)
    plt.close(fig)
    return matrix_rows


def build_prototype_2(core_ev: list[dict], rels: list[dict], zs_ev: list[dict]):
    """
    Prototype 2: Typed Multi-Layer Actor-Task-Object-Resource Network +
    Non-Evaluative Structural & Ownership/Resource Profile.
    """
    # 1. Compute Actor-Tier × Period structural counts (NOT centrality = power!)
    def classify_actor_tier(actor_str: str) -> set[str]:
        tiers = set()
        if any(k in actor_str for k in ["吴县", "县委", "县政府", "县水利局", "江苏省", "苏州", "工业园区", "省政府", "国营"]):
            tiers.add("County_Provincial_SIP")
        if any(k in actor_str for k in ["公社", "镇", "乡", "小乡", "机水站", "管理服务站", "水利站", "救灾委员会", "人代会"]):
            tiers.add("Township_Commune_Agency")
        if any(k in actor_str for k in ["大队", "村", "村办", "灌溉站", "管水员"]):
            tiers.add("Brigade_Village_Station")
        if any(k in actor_str for k in ["生产队", "社员", "农户", "群众", "民工", "村组", "小组", "私人", "大户"]):
            tiers.add("Team_Group_Household")
        return tiers

    all_ev = [r for r in core_ev if r.get("include_in_core_analysis", "YES") == "YES"]
    if zs_ev:
        all_ev = all_ev + [r for r in zs_ev if r.get("include_in_core_analysis", "YES") == "YES"]

    net_metrics = []
    # Relation dimension breakdown per case
    dim_counts = Counter((r["case_group"], r["relation_dimension"]) for r in rels)
    for cg in sorted({r["case_group"] for r in rels}):
        for dim in [
            "direct_bilateral",
            "hierarchical_scope_link",
            "temporal_transition",
            "lineage_transformation",
            "resource_burden_flow",
            "evidence_gap_or_tension",
        ]:
            net_metrics.append(
                {
                    "metric_group": "relation_dimension_count",
                    "case_group": cg,
                    "dimension_or_tier": dim,
                    "period_bucket": "ALL_1949_1999",
                    "count": dim_counts[(cg, dim)],
                    "epistemic_warning": "反映已建构关系条目数，不代表治理强度或绩效",
                }
            )

    # Actor-tier mentions by period & case
    tier_counter = Counter()
    for r in all_ev:
        if r["period_bucket"] in [p[0] for p in PERIODS]:
            for t in classify_actor_tier(r.get("actors", "")):
                tier_counter[(r["case_group"], r["period_bucket"], t)] += 1

    tiers_ordered = [
        "County_Provincial_SIP",
        "Township_Commune_Agency",
        "Brigade_Village_Station",
        "Team_Group_Household",
    ]
    for cg in sorted({r["case_group"] for r in all_ev}):
        for p_code, _ in PERIODS:
            for t in tiers_ordered:
                net_metrics.append(
                    {
                        "metric_group": "actor_tier_record_mentions",
                        "case_group": cg,
                        "dimension_or_tier": t,
                        "period_bucket": p_code,
                        "count": tier_counter[(cg, p_code, t)],
                        "epistemic_warning": "反映志书对各层级主体的记录频次，不可将出现频次直接等同于实际治理权力",
                    }
                )

    with (OUT_DIR / "prototype2_typed_network_metrics.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(net_metrics[0].keys()))
        w.writeheader()
        w.writerows(net_metrics)

    # 2. Resource, Capital & Dual-Track Station Ownership Structural Profile (Strictly factual raw figures!)
    resource_profile = [
        # Station ownership comparison (real verified counts from X01 Table 2-3-4, V01 Table 2-3-2, H00-03 p.184)
        ("station_ownership", "xietang_sangtian", "斜塘全镇48站(1960–88表)", "state_owned", 7, "座", "多建于1960–1968；1980–86全镇废除9站含夏家国营站改单排", "X01:B156-B205"),
        ("station_ownership", "xietang_sangtian", "斜塘全镇48站(1960–88表)", "collective_or_village", 41, "座", "70年代大规模村办建设；桑田4站全属村办且无废除", "X01:B156-B205"),
        ("station_ownership", "xietang_sangtian", "桑田圩表列机电泵站", "state_owned", 0, "座", "表2-3-4未见国营站（另表2-3-3载1976.8北大荒排涝机泵1座未标产权）", "X01:B141;B178-B181"),
        ("station_ownership", "xietang_sangtian", "桑田圩表列机电泵站", "collective_or_village", 4, "座", "1973建1座、1977建3座，均属村办、无废除", "X01:B178-B181"),
        ("station_ownership", "shengpu_shengxi", "胜浦全镇30站(1999表2-3-2)", "state_owned", 9, "座", "8座建于1959–1968早期骨干，1座1978建", "V01:B59-B90"),
        ("station_ownership", "shengpu_shengxi", "胜浦全镇30站(1999表2-3-2)", "collective_or_village", 21, "座", "70年代大队按圩区投资建站为主（另金光征地拆5站、调布局废2站）", "V01:B57-B90"),
        ("station_ownership", "shengpu_shengxi", "胜西联圩8站(1999表2-3-2)", "state_owned", 2, "座", "1959建红旗(纯灌)、跃进(排灌结合)2站", "V01:B71-B78"),
        ("station_ownership", "shengpu_shengxi", "胜西联圩8站(1999表2-3-2)", "collective_or_village", 6, "座", "1974–1985新建向阳/旺坊/创新/胜西/庆西/沽浦6站", "V01:B71-B78"),
        ("station_ownership", "kunshan_zhoushi", "周市更楼联圩含排在用7站(1999)", "state_owned", 6, "座", "SP-05B逐图核验：更楼排涝组6座国营+1座集体（混合排涝组，排涝7801亩）", "H00-03:p.184"),
        ("station_ownership", "kunshan_zhoushi", "周市更楼联圩含排在用7站(1999)", "collective_or_village", 1, "座", "娄古浜集体站与国营站共处同一联圩排涝成本核算口径", "H00-03:p.184"),
        ("station_ownership", "kunshan_zhoushi", "周市庙泾联圩含排在用8站(1999)", "state_owned", 8, "座", "SP-05B逐图核验：含排在用8站全为国营（集体章泾属单灌，排涝13491亩）", "H00-03:p.184"),
        ("station_ownership", "kunshan_zhoushi", "周市庙泾联圩含排在用8站(1999)", "collective_or_village", 0, "座", "集体章泾站属单灌，故庙泾按排涝任务分流为纯国营排涝组", "H00-03:p.184"),
        # 1976 Shengxi capital breakdown (exact verified closure = 35.66)
        ("capital_share_1976", "shengpu_shengxi", "胜西北部5000亩吨粮方(1976)", "county_subsidy", 11.21, "万元(31.44%)", "县补助；总投资35.66万元闭合", "V01:B42"),
        ("capital_share_1976", "shengpu_shengxi", "胜西北部5000亩吨粮方(1976)", "commune_brigade", 7.95, "万元(22.29%)", "社队投资", "V01:B42"),
        ("capital_share_1976", "shengpu_shengxi", "胜西北部5000亩吨粮方(1976)", "production_team", 11.50, "万元(32.25%)", "生产队集资", "V01:B42"),
        ("capital_share_1976", "shengpu_shengxi", "胜西北部5000亩吨粮方(1976)", "member_self_raised", 5.00, "万元(14.02%)", "社员自筹（无法区分折工与现金）", "V01:B42"),
    ]
    with (OUT_DIR / "prototype2_resource_burden_profile.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["profile_type", "case_group", "unit_scope", "category", "value", "unit", "caveat", "source_locator"])
        w.writerows(resource_profile)

    # 3. Plot Prototype 2: 2-Panel Figure
    #    Left/Top: Typed Multi-Layer Actor -> Resource/Rule -> Object Network (Sangtian vs Shengxi)
    #    Right/Bottom: Dual-Track Ownership Structure & Cross-Era Actor-Tier Profile
    fig = plt.figure(figsize=(15.5, 8.2), dpi=220)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1.0], height_ratios=[1.0, 1.0], wspace=0.22, hspace=0.34)

    # Panel A (Top-Left): Sangtian/Xietang Typed Tripartite Network
    ax1 = fig.add_subplot(gs[0, 0])
    # Panel B (Bottom-Left): Shengxi/Shengpu Typed Tripartite Network
    ax2 = fig.add_subplot(gs[1, 0])

    def draw_tripartite(ax, title, nodes_by_layer, edges):
        ax.set_xlim(-0.28, 3.28)
        ax.set_ylim(-0.15, 1.15)
        ax.axis("off")
        ax.set_title(title, fontsize=10.5, fontweight="bold", loc="left", color="#1A252F", pad=6)

        layer_x = {"actor": 0.2, "mechanism": 1.5, "object": 2.8}
        layer_colors = {"actor": "#2C5F8A", "mechanism": "#D97706", "object": "#2E7D32"}
        layer_titles = {"actor": "治理主体层级 (WG)", "mechanism": "资源/规则传导机制", "object": "物理工程对象 (WM)"}

        pos = {}
        for lyr, x in layer_x.items():
            ax.text(x, 1.09, layer_titles[lyr], ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=layer_colors[lyr])
            items = nodes_by_layer[lyr]
            ys = np.linspace(0.92, 0.08, len(items)) if len(items) > 1 else [0.5]
            for (nid, nlbl), y in zip(items, ys):
                pos[nid] = (x, y)

        edge_styles = {
            "direct": ("#1B6CA8", "-", 2.0),
            "resource": ("#D97706", "-", 1.9),
            "hierarchical": ("#6B7280", "--", 1.5),
            "tension": ("#C0392B", ":", 1.8),
        }
        for u, v, etype in edges:
            x1, y1 = pos[u]
            x2, y2 = pos[v]
            col, ls, lw = edge_styles[etype]
            ax.annotate(
                "",
                xy=(x2 - 0.42, y2),
                xytext=(x1 + 0.42, y1),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, ls=ls, alpha=0.82, shrinkA=2, shrinkB=2),
            )

        for lyr, items in nodes_by_layer.items():
            for nid, nlbl in items:
                x, y = pos[nid]
                box = mpatches.FancyBboxPatch(
                    (x - 0.41, y - 0.08),
                    0.82,
                    0.16,
                    boxstyle="round,pad=0.015,rounding_size=0.04",
                    facecolor="#FFFFFF",
                    edgecolor=layer_colors[lyr],
                    linewidth=1.5,
                    zorder=4,
                )
                ax.add_patch(box)
                ax.text(x, y, nlbl, ha="center", va="center", fontsize=7.4, color="#111827", zorder=5)

    xt_nodes = {
        "actor": [
            ("A_CNTY", "吴县县委/县政府\n县水利局"),
            ("A_COMM", "斜塘公社党委\n5小乡救灾委(1950)"),
            ("A_AGCY", "斜塘水务服务站\n(1960国→70社→82分电)"),
            ("A_BRIG", "21支援大队 / 桑田村组"),
        ],
        "mechanism": [
            ("M_BURD", "1950民圩民修/工赈粮\n[桑田1959前禁下推]"),
            ("M_CAMP", "县拨近百万+跨队抽调\n(4200人/3907壮劳力)"),
            ("M_SUB", "县定员补贴(600元/人)\n村组分工+汛期统指"),
            ("M_PROP", "4座村办站权属\n60年代整治低效张力"),
        ],
        "object": [
            ("O_PRE", "120小圩/南北联圩\n(镇域1950–54)"),
            ("O_S1", "桑田圩(双田圩)\n1963合并·2650亩"),
            ("O_SA", "桑田大队方正化区\n1976–79五河·堤·平田"),
            ("O_FAC", "桑田4村办站+排涝站\n+5防洪闸(1973–95)"),
        ],
    }
    xt_edges = [
        ("A_COMM", "M_BURD", "resource"), ("M_BURD", "O_PRE", "direct"),
        ("A_CNTY", "M_CAMP", "resource"), ("A_COMM", "M_CAMP", "direct"), ("A_BRIG", "M_CAMP", "resource"),
        ("M_CAMP", "O_S1", "direct"), ("M_CAMP", "O_SA", "direct"),
        ("A_CNTY", "M_SUB", "resource"), ("A_AGCY", "M_SUB", "hierarchical"), ("A_BRIG", "M_SUB", "hierarchical"),
        ("M_SUB", "O_S1", "hierarchical"), ("M_SUB", "O_FAC", "hierarchical"),
        ("A_BRIG", "M_PROP", "direct"), ("M_PROP", "O_FAC", "direct"), ("M_PROP", "O_S1", "tension"),
    ]
    draw_tripartite(ax1, "A. 斜塘—桑田圩：有类型三层关系网络（实线=直接证据，虚线=镇制层级覆盖，点线=张力/低效）", xt_nodes, xt_edges)

    sp_nodes = {
        "actor": [
            ("A_CNTY", "吴县/苏州市\n苏州工业园区(1994+)"),
            ("A_COMM", "胜浦公社/乡政府\n乡人代会(1992立法)"),
            ("A_AGCY", "胜浦机水站\n(64全民→71下放→91创收)"),
            ("A_BRIG", "生产大队/生产队/社员\n5行政村与管水员"),
        ],
        "mechanism": [
            ("M_FUND", "1976四级筹资35.66万\n(县31%/队32%/社22%/民14%)"),
            ("M_MOB", "界河与会战劳力动员\n(3268人/6000人/3524人)"),
            ("M_RULE", "分级排水·三沟岁修\n1992细则+加油站自持"),
            ("M_DUAL", "双轨产权(国2+集6)\n1991/93/99洪涝应急"),
        ],
        "object": [
            ("O_RIV", "新浦河/友谊河/青秋浦\n(1975–77界河骨架)"),
            ("O_V1", "胜西联圩(1975成圩)\n11217亩·1984省典型"),
            ("O_VN", "胜西北吨粮方项目\n1976·5000亩·抗雨181mm"),
            ("O_FAC", "胜西8站(国2集6)\n三闸16座与园区拆站"),
        ],
    }
    sp_edges = [
        ("A_CNTY", "M_FUND", "resource"), ("A_COMM", "M_FUND", "resource"), ("A_BRIG", "M_FUND", "resource"),
        ("M_FUND", "O_VN", "direct"),
        ("A_COMM", "M_MOB", "direct"), ("A_BRIG", "M_MOB", "resource"),
        ("M_MOB", "O_RIV", "direct"), ("M_MOB", "O_VN", "direct"),
        ("A_COMM", "M_RULE", "direct"), ("A_AGCY", "M_RULE", "hierarchical"), ("A_BRIG", "M_RULE", "hierarchical"),
        ("M_RULE", "O_V1", "hierarchical"), ("M_RULE", "O_FAC", "hierarchical"),
        ("A_CNTY", "M_DUAL", "direct"), ("A_AGCY", "M_DUAL", "direct"), ("A_BRIG", "M_DUAL", "direct"),
        ("M_DUAL", "O_FAC", "direct"), ("M_DUAL", "O_V1", "tension"),
    ]
    draw_tripartite(ax2, "B. 胜浦—胜西联圩：有类型三层关系网络（体现四级筹资、双轨产权与 1991–99 洪涝/园区转型）", sp_nodes, sp_edges)

    # Panel C (Top-Right): Dual-Track Pumping Station Ownership across 3 cases (incl. Zhoushi!)
    ax3 = fig.add_subplot(gs[0, 1])
    groups = ["斜塘全镇\n(48站)", "桑田圩\n(4站)", "胜浦全镇\n(30站)", "胜西联圩\n(8站)", "周市更楼\n排涝(7站)", "周市庙泾\n排涝(8站)"]
    state_vals = np.array([7, 0, 9, 2, 6, 8])
    coll_vals = np.array([41, 4, 21, 6, 1, 0])
    x = np.arange(len(groups))
    ax3.bar(x, state_vals, width=0.56, label="国有/国营 (State-owned)", color="#1B6CA8")
    ax3.bar(x, coll_vals, width=0.56, bottom=state_vals, label="集体/村办 (Collective/Village)", color="#F39C12")
    for xi, sv, cv in zip(x, state_vals, coll_vals):
        if sv > 0:
            ax3.text(xi, sv / 2, str(sv), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        if cv > 0:
            ax3.text(xi, sv + cv / 2, str(cv), ha="center", va="center", color="#1A252F", fontsize=8.5, fontweight="bold")
    ax3.set_xticks(x)
    ax3.set_xticklabels(groups, fontsize=8.2)
    ax3.set_ylabel("表列机电排灌站数量（座）", fontsize=9)
    ax3.set_title("C. 跨案例泵站双轨产权结构（产权≠实际调度权）", fontsize=10, fontweight="bold", color="#1A252F")
    ax3.legend(frameon=False, fontsize=8.2, loc="upper right")
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.grid(axis="y", linestyle=":", alpha=0.5)

    # Panel D (Bottom-Right): Cross-Era Actor-Tier Mention Profile (Xietang vs Shengpu)
    ax4 = fig.add_subplot(gs[1, 1])
    p_short = ["P1\n(49–57)", "P2\n(58–70)", "P3\n(71–79)", "P4\n(80–99)"]
    tier_labels = [
        ("County_Provincial_SIP", "县/省/园区", "#1B6CA8"),
        ("Township_Commune_Agency", "公社/乡镇/水务站", "#2E7D32"),
        ("Brigade_Village_Station", "大队/村/灌溉站", "#F39C12"),
        ("Team_Group_Household", "生产队/社员/民工", "#8E44AD"),
    ]
    x4 = np.arange(len(PERIODS))
    bottom = np.zeros(len(PERIODS))
    for t_key, t_lbl, t_col in tier_labels:
        vals = np.array([
            tier_counter[("xietang_sangtian", p[0], t_key)] + tier_counter[("shengpu_shengxi", p[0], t_key)]
            for p in PERIODS
        ])
        ax4.bar(x4, vals, width=0.52, bottom=bottom, label=t_lbl, color=t_col, alpha=0.9)
        for xi, v, b in zip(x4, vals, bottom):
            if v >= 2:
                ax4.text(xi, b + v / 2, str(v), ha="center", va="center", color="white", fontsize=8.2, fontweight="bold")
        bottom += vals
    ax4.set_ylim(0, max(bottom.max() * 1.28, 32))
    ax4.set_xticks(x4)
    ax4.set_xticklabels(p_short, fontsize=8.8)
    ax4.set_ylabel("两案核心记录中层级主体出现频次", fontsize=8.8)
    ax4.set_title("D. 跨阶段治理主体层级记录剖面（反映文献记录结构）", fontsize=10, fontweight="bold", color="#1A252F")
    ax4.legend(frameon=False, fontsize=7.8, ncol=2, loc="upper left")
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)
    ax4.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle(
        "原型二：有类型多层 WM–WG 关系网络、资产产权与跨阶段主体层级剖面（SP-07C v0.2）\n"
        "注：严禁将网络连边数或节点度等同于实际治理权力；虚线代表镇域制度对圩区的层级覆盖而非已证实的本地实操日志",
        fontsize=11.5,
        fontweight="bold",
        y=0.985,
        color="#111827",
    )
    plt.savefig(OUT_DIR / "prototype2_typed_relation_network.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def build_prototype_3_timeline():
    """Prototype 3 (Complementary): Parallel Institutional Agency & Polder Evolution Timeline across 3 cases."""
    fig, ax = plt.subplots(figsize=(14.5, 5.8), dpi=220)
    tracks = [
        (2.4, "斜塘—桑田圩\n(吴县/苏州园区)", "#1B6CA8", [
            (1950, "5小乡救灾委\n民圩民修/工赈粮", 0.25),
            (1954, "大水1.76万亩\n转南北两大联圩", -0.32),
            (1959, "4月桑田自淞南\n划入斜塘21大队", 0.25),
            (1960, "国营抽水机站\n成立(4人)", -0.32),
            (1963, "4200人合圩\n成桑田圩", 0.25),
            (1970, "下放社办站\n改桑田大队", -0.32),
            (1977, "县拨款+21队\n3907人方正化", 0.25),
            (1982, "分电建站\n县定员年补600元", -0.32),
            (1986, "联产后机灌反超\n全镇废9电灌站", 0.25),
            (1994, "划入园区外分区\n续建防洪闸", -0.32),
        ]),
        (1.2, "胜浦—胜西联圩\n(吴县/苏州园区)", "#2E7D32", [
            (1954, "4.05m特大洪涝\n建保家圩", 0.25),
            (1959, "7446民工大会战\n建红旗/跃进站", -0.32),
            (1962, "机水站建站\n64升全民双重", 0.25),
            (1971, "体制下放公社\n大队按圩建21站", -0.32),
            (1975, "新浦/友谊河\n6圩转4大联圩", 0.25),
            (1976, "胜西北35.66万\n四级筹资吨粮方", -0.32),
            (1982, "分电改机水站\n84省先进典型", 0.25),
            (1991, "3.91m抗涝\n开加油站创收", -0.32),
            (1992, "乡人大通过\n水利管理细则", 0.25),
            (1994, "成建制划归\n苏州工业园区", -0.32),
            (1999, "4.28m超历史\n园区协同防汛", 0.25),
        ]),
        (0.0, "周市—更楼/庙泾\n(昆山·迁移校验)", "#D97706", [
            (1953, "乡水利委员会\n成立", 0.25),
            (1954, "周墅国营站\n供庙泾等4圩", -0.32),
            (1956, "127小圩联并\n成9大联圩", 0.25),
            (1960, "公社机电管理站\n64县社双重领导", -0.32),
            (1972, "机电排灌/套闸\n启闭与收费制度", 0.25),
            (1976, "庙泾/更楼骨干\n中心河与套闸", -0.32),
            (1980, "单站年度承包\n五定奖赔制度", 0.25),
            (1989, "更楼/庙泾联圩\n排涝成本核算序列", -0.32),
            (1999, "国营/集体并存\n单站考核+联圩核算", 0.25),
        ]),
    ]

    # Phase shaded bands
    bands = [
        (1949, 1957.5, "#F8FAFC", "P1 救灾与初联"),
        (1957.5, 1970.5, "#EEF6FC", "P2 公社化与初建圩站"),
        (1970.5, 1979.5, "#FEF7EC", "P3 会战联圩与双轨扩张"),
        (1979.5, 2000.5, "#F3F9F4", "P4 联产承包·制度化·园区转型"),
    ]
    for x0, x1, bcol, blbl in bands:
        ax.axvspan(x0, x1, color=bcol, zorder=0)
        ax.text((x0 + x1) / 2, 3.05, blbl, ha="center", va="bottom", fontsize=9, fontweight="bold", color="#374151")

    for y, lbl, col, pts in tracks:
        ax.plot([1949, 2000], [y, y], color=col, lw=2.6, alpha=0.85, zorder=2)
        ax.text(1948.2, y, lbl, ha="right", va="center", fontsize=9.5, fontweight="bold", color=col)
        for yr, txt, dy in pts:
            ax.scatter([yr], [y], color=col, s=48, zorder=4, edgecolor="white", linewidth=1.2)
            ax.plot([yr, yr], [y, y + dy * 0.72], color=col, lw=0.9, alpha=0.65, zorder=3)
            va = "bottom" if dy > 0 else "top"
            ax.text(
                yr,
                y + dy * 0.76,
                f"{yr}\n{txt}",
                ha="center",
                va=va,
                fontsize=7.2,
                color="#1F2937",
                bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor=col, alpha=0.92, lw=0.7),
                zorder=5,
            )

    ax.set_xlim(1943, 2001.5)
    ax.set_ylim(-0.62, 3.28)
    ax.set_xticks(range(1950, 2001, 5))
    ax.set_yticks([])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_title(
        "原型三（辅助视图）：三案例跨阶段水利机构、联圩谱系与制度转型平行时间轴（1949–1999）",
        fontsize=11.5,
        fontweight="bold",
        pad=14,
        color="#111827",
    )
    plt.tight_layout()
    plt.savefig(OUT_DIR / "prototype3_lineage_and_regime_timeline.png", dpi=220)
    plt.close(fig)


def build_zhoushi_transfer_comparison(core_ev: list[dict], zs_ev: list[dict], matrix_rows: list[dict]):
    if not zs_ev:
        return
    # Summarize 3-case comparison across core analytical dimensions
    comp_rows = [
        ("空间组织形态", "岛状独立联圩（桑田圩 2,650 亩，对应单村大队）", "大联圩嵌套五村（胜西联圩 11,217 亩，含北部 5,000 亩子项目）", "同镇多联圩并行核算（更楼 7,801 亩、庙泾 13,491 亩）"),
        ("核心资料体例", "网页镇志农田水利+村志（事件叙述+三闸/泵站名录表）", "网页镇志水利+大事记（联圩表+站表+投资四分项+洪涝年表）", "纸本PDF镇志（联圩排涝成本11年面板+固定站合并格表+承包规章）"),
        ("1949–1979 建设机制", "1950工赈粮（镇域）→1963公社4200人→1976–79县拨近百万+21大队", "1959全社7446人→1975界河3268人→1976四级筹资35.66万+6000人", "1954国营站→1956联并127→9大圩→1958兵团→1965/75/77骨干河闸"),
        ("机构演进平行度", "1960国营→1970下放社办→1982分电+县补→1992服务站", "1962建站→1964全民双重→1971下放公社→1982分电→1991加油站创收", "1953乡水利委→1960公社机电站→1964县社双重→1980后单站年度承包"),
        ("后期泵站双轨产权", "全镇48站（国7/村41）；桑田4站全村办（1980–86全镇废9站）", "全镇30站（国9/集21）；胜西8站（国2+集6，金光征地拆5站）", "更楼排涝组国6+集1（混合）；庙泾排涝组国8+集0（单灌集体剔除）"),
        ("后联产时代管护/财务机制", "村组分工管堤+镇站汛期统指+县定员补贴；缺逐站费用账", "镇站三沟岁修+管水员包干+1992人大细则+加油站自持；缺分村水费账", "单站年度承包“五定奖赔”+联圩口径1989–99亩均排涝/灌溉成本面板"),
        ("v0.2框架迁移检验结果", "完全适配（六维关系全覆盖）", "完全适配（六维关系全覆盖）", "核心六维成立，但暴露须扩展“运行成本核算口径(accounting_unit)”与“站级承包激励(contract_rule)”两个子字段"),
    ]
    out_csv = OUT_DIR / "zhoushi_transfer_comparison.csv"
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["comparison_dimension", "sangtian_xietang", "shengxi_shengpu", "genglou_miaojing_zhoushi"])
        w.writerows(comp_rows)

    # Also plot Zhoushi 1989-1999 real cost panel (from SP-05B verified cost.csv) if available!
    sp05b_cost = Path(r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\agent\SP-05B\cost.csv")
    if sp05b_cost.exists():
        cost_rows = load_csv(sp05b_cost)
        gl = sorted([r for r in cost_rows if "更楼" in str(r)], key=lambda x: int(x.get("year", x.get("年份", 0))))
        mj = sorted([r for r in cost_rows if "庙泾" in str(r)], key=lambda x: int(x.get("year", x.get("年份", 0))))
        if gl and mj:
            keys = list(cost_rows[0].keys())
            yr_k = [k for k in keys if "year" in k.lower() or "年" in k][0]
            drain_k = [k for k in keys if "drain" in k.lower() or "排" in k][0]
            irr_k = [k for k in keys if ("irr" in k.lower() or "灌" in k) and ("cost" in k.lower() or "成本" in k or "元" in k)][0]
            yrs = [int(r[yr_k]) for r in gl]
            gl_d = [float(r[drain_k]) for r in gl]
            mj_d = [float(r[drain_k]) for r in mj]
            gl_i = [float(r[irr_k]) for r in gl]
            mj_i = [float(r[irr_k]) for r in mj]

            fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=220)
            ax_l.plot(yrs, gl_d, marker="o", lw=2.2, color="#1B6CA8", label="更楼联圩（混合排涝：国6+集1）")
            ax_l.plot(yrs, mj_d, marker="s", lw=2.2, color="#D95F02", label="庙泾联圩（纯国营排涝：国8+集0）")
            ax_l.set_title("A. 周市两联圩排涝作业成本（1989–1999，元/亩）", fontsize=10, fontweight="bold")
            ax_l.set_ylabel("元/亩", fontsize=9)
            ax_l.grid(linestyle=":", alpha=0.5)
            ax_l.legend(frameon=False, fontsize=8.3)
            ax_l.spines["top"].set_visible(False)
            ax_l.spines["right"].set_visible(False)

            ax_r.plot(yrs, gl_i, marker="o", lw=2.2, color="#1B6CA8", label="更楼灌溉成本（元/亩）")
            ax_r.plot(yrs, mj_i, marker="s", lw=2.2, ls="--", color="#D95F02", label="庙泾灌溉成本（元/亩）")
            ax_r.set_ylim(2.5, 27.5)
            ax_r.annotate("1996–1999两圩灌溉\n单位成本完全重合\n(19.3→25.0元/亩)\n提示统一计价假说", xy=(1997, 21.3), xytext=(1989.3, 19.8),
                          arrowprops=dict(arrowstyle="->", color="#374151"), fontsize=8,
                          bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF7EC", edgecolor="#D97706"))
            ax_r.set_title("B. 周市两联圩灌溉作业成本（1989–1999，元/亩）", fontsize=10, fontweight="bold")
            ax_r.set_ylabel("元/亩", fontsize=9)
            ax_r.grid(linestyle=":", alpha=0.5)
            ax_r.legend(frameon=False, fontsize=8.3, loc="lower right")
            ax_r.spines["top"].set_visible(False)
            ax_r.spines["right"].set_visible(False)

            fig.suptitle(
                "Task C 周市迁移试验：联圩级作业成本核算与站群产权结构对照（据 H00-03 p.183–184 / SP-05B 逐图转录）\n"
                "注：共同核算口径容纳不同产权站点，但不可由成本曲线直接推断运营效率或财政补贴",
                fontsize=10.5,
                fontweight="bold",
                y=0.99,
            )
            plt.tight_layout(rect=[0, 0, 1, 0.90])
            plt.savefig(OUT_DIR / "zhoushi_transfer_comparison.png", dpi=220)
            plt.close(fig)


def main():
    core_ev = load_csv(DATA_V02 / "evidence_v0_2.csv")
    rels = load_csv(DATA_V02 / "wm_wg_relations_v0_2.csv")
    zs_ev = load_csv(DATA_V02 / "zhoushi_transfer_evidence_v0_2.csv")

    matrix_rows = build_prototype_1(core_ev, zs_ev)
    build_prototype_2(core_ev, rels, zs_ev)
    build_prototype_3_timeline()
    build_zhoushi_transfer_comparison(core_ev, zs_ev, matrix_rows)

    st_cnt = Counter((r["case_group"], r["epistemic_state"]) for r in matrix_rows)
    print("=== PROTOTYPES BUILT SUCCESSFULLY ===")
    for cg in sorted({r["case_group"] for r in matrix_rows}):
        sub = {k[1]: v for k, v in st_cnt.items() if k[0] == cg}
        print(f"  Prototype 1 [{cg}]: {sub}")
    print(f"Outputs written to: {OUT_DIR}")


if __name__ == "__main__":
    main()
