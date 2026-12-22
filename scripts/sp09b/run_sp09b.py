"""SP-09B: WM-WG Cross-Case Synthesis, Outcome Evidence Inventory, and Claim Calibration.

Inherits SP-07D, SP-08B, and SP-09A datasets (strictly read-only on all frozen files).
Does NOT construct composite fit scores, rankings, or unvalidated evaluation indices.
Enforces strict separation between:
  - observed_institutional_configuration
  - evidenced_structural_correspondence_or_conflict
  - operational_alignment_in_practice
  - observed_outcome_or_performance
  - indeterminate_relation
and forbids equating 'supported' with 'high fit' or 'indeterminate' with 'low fit'.

Run from repository root:
    python scripts/sp09b/run_sp09b.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "sp07d"))
sys.path.insert(0, str(REPO / "scripts" / "sp08b"))
sys.path.insert(0, str(REPO / "scripts" / "sp09a"))

import run_sp08b  # noqa: E402
import run_sp09a  # noqa: E402

OUT_SP09B = REPO / "outputs" / "sp09b"

CASE_ROLES = {
    "qingpu_jiangping_modern": "historical_core_and_modern_contrast",
    "shengpu_shengxi": "historical_core",
    "kunshan_zhoushi": "historical_core",
    "xietang_sangtian": "historical_auxiliary_counterexample",
    "wujiang_yunxi_modern": "contemporary_contrast",
    "xibei_longtanbang_modern": "contemporary_contrast",
    "sip_modern_substitute": "contemporary_contrast",
}

SCALE_RANK = {
    "facility": 1,
    "accounting_unit": 2,
    "hydraulic_network": 2,
    "project_or_contract_lot": 3,
    "polder": 4,
    "polder_group": 5,
    "baseline_area": 4,
    "village_or_brigade": 3,
    "township_or_commune": 6,
    "municipal_or_regional": 7,
    "unknown": 0,
}

ALLOWED_FIT_LAYERS = {
    "observed_institutional_configuration",
    "evidenced_structural_correspondence_or_conflict",
    "operational_alignment_in_practice",
    "observed_outcome_or_performance",
    "indeterminate_relation",
}

ALLOWED_OUTCOME_CATS = {
    "design_standard_or_reported_capacity",
    "historical_reported_outcome",
    "measured_independent_performance",
    "missing_outcome_evidence",
}

ALLOWED_CLAIM_TYPES = {
    "factual_description",
    "mechanism_explanation",
    "performance_judgement",
    "normative_recommendation",
}


def classify_entity_scale(ent: dict[str, Any] | None) -> str:
    if not ent:
        return "unknown"
    et = ent["entity_type"]
    sub = ent.get("subtype", "")
    if et == "facility":
        return "facility"
    if et == "accounting_unit":
        return "accounting_unit"
    if et == "hydraulic_network":
        return "hydraulic_network"
    if et == "project":
        return "project_or_contract_lot"
    if et == "polder":
        return "polder"
    if et == "polder_group":
        return "polder_group"
    if et == "other" and sub == "baseline_area":
        return "baseline_area"
    if et == "administrative_area":
        if "village" in sub:
            return "village_or_brigade"
        if "township" in sub or "commune" in sub:
            return "township_or_commune"
        if "regional" in sub:
            return "municipal_or_regional"
    return "unknown"


def compare_scales(wm_scale: str, wg_scale: str, wm_eid: str, wg_eid: str) -> str:
    if wm_scale == "unknown" or wg_scale == "unknown":
        return "unpaired_or_unknown"
    if wm_eid == wg_eid:
        return "exact_entity_and_scale_match"
    r_wm = SCALE_RANK.get(wm_scale, 0)
    r_wg = SCALE_RANK.get(wg_scale, 0)
    if r_wm == r_wg:
        return "same_scale_distinct_entities"
    if r_wg > r_wm:
        return "wg_broader_than_wm"
    return "wm_broader_than_wg"


def period_bucket(t: dict[str, Any]) -> str:
    s = t.get("start") or ""
    e = t.get("end") or ""
    year_s = int(s[:4]) if len(s) >= 4 and s[:4].isdigit() else None
    year_e = int(e[:4]) if len(e) >= 4 and e[:4].isdigit() else None
    ref = year_s or year_e
    if ref is None:
        return "unspecified_window"
    if ref <= 1959:
        return "1950s_early_consolidation"
    if ref <= 1979:
        return "1960s_1970s_collective_mechanization"
    if ref <= 2000:
        return "1980s_2000_late_collective_and_transition"
    return "2022_2028_contemporary_contrast"


def find_lineage_for_entities(d: dict[str, dict[str, Any]], eids: set[str]) -> list[str]:
    hits = []
    for lid, lin in sorted(d["lineage"].items()):
        involved = set(lin["from_entity_ids"]) | set(lin["to_entity_ids"])
        if involved & eids:
            hits.append(lid)
    return hits


def find_neg_tests(d: dict[str, dict[str, Any]], tokens: set[str], case_id: str) -> list[str]:
    hits = []
    for nid, nrec in sorted(d["negative_relation_tests"].items()):
        if nrec["case_id"] != case_id:
            continue
        blob = f"{nrec['proposed_invalid_link']} {nrec['rejection_reason']}"
        if any(tok and tok in blob for tok in tokens):
            hits.append(nid)
    return hits


def derive_wm_wg_paired_table(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Build 100%-coverage WM-WG paired reconstruction table preserving 1-to-many & unpaired gaps."""
    rows: list[dict[str, Any]] = []
    paired_wm: set[str] = set()
    paired_wg: set[str] = set()

    # 1. Expand every relation into explicit (wm_id, wg_id) aligned rows (preserving 1-to-many)
    for rid, rel in sorted(d["relations"].items()):
        for wm_id in rel["wm_ids"]:
            for wg_id in rel["wg_ids"]:
                wm = d["wm_facts"][wm_id]
                wg = d["wg_facts"][wg_id]
                paired_wm.add(wm_id)
                paired_wg.add(wg_id)

                wm_ent = d["entities"].get(wm["entity_id"])
                wg_ent = d["entities"].get(wg["governed_entity_id"]) if wg.get("governed_entity_id") else None
                wm_scale = classify_entity_scale(wm_ent)
                wg_scale = classify_entity_scale(wg_ent)
                scale_rel = compare_scales(wm_scale, wg_scale, wm["entity_id"], wg.get("governed_entity_id") or "")

                eids = {wm["entity_id"]}
                if wg.get("governed_entity_id"):
                    eids.add(wg["governed_entity_id"])
                if rel.get("target_entity_id"):
                    eids.add(rel["target_entity_id"])

                lin_ids = find_lineage_for_entities(d, eids)
                neg_ids = find_neg_tests(d, {wm_id, wg_id, rid, *eids}, wm["case_id"])
                all_evs = sorted(set(rel["evidence_ids"]) | set(wm["evidence_ids"]) | set(wg["evidence_ids"]))

                align_status = f"paired_{rel['link_status']}"
                gap_note = ""
                if rel["link_status"] == "bounded_scope":
                    gap_note = "上位镇域/市域制度覆盖，缺少单圩或单站实际履约/调度证据"
                elif rel["link_status"] == "candidate":
                    gap_note = "候选假说/待核适用关系，严禁计入已证实适配"
                elif rel["realization_status"] in ("prescribed", "planned", "contracted"):
                    gap_note = f"仅达{rel['realization_status']}实现层级，缺乏实际运行与效果日志"
                elif rel["relation_type"] == "facility_ownership":
                    gap_note = "仅表静态设施产权归属，不可外推为实际运行或统一调度权"
                elif rel["relation_type"] == "resource_support":
                    gap_note = "仅表建设期资金/劳力支持，不可外推为日常运维或水文成效"

                rows.append(
                    {
                        "pair_key": f"{rid}__{wm_id}__{wg_id}",
                        "case_id": wm["case_id"],
                        "case_role": CASE_ROLES.get(wm["case_id"], "other"),
                        "alignment_status": align_status,
                        "wm_entity_id": wm["entity_id"],
                        "wm_entity_label": wm_ent["label"] if wm_ent else "",
                        "wm_scale": wm_scale,
                        "wg_entity_id": wg.get("governed_entity_id") or "",
                        "wg_entity_label": wg_ent["label"] if wg_ent else "",
                        "wg_scale": wg_scale,
                        "scale_relation": scale_rel,
                        "period_bucket": period_bucket(rel["time"]),
                        "time_raw": rel["time"]["raw"],
                        "wm_task": wm["task"],
                        "wg_task": wg["task"],
                        "wm_id": wm_id,
                        "wm_assertion_stage": wm["assertion_stage"],
                        "wm_statement": wm["statement"],
                        "wg_id": wg_id,
                        "wg_role": wg["role"],
                        "wg_claim_basis": wg["claim_basis"],
                        "wg_statement": wg["statement"],
                        "relation_id": rid,
                        "relation_type": rel["relation_type"],
                        "link_status": rel["link_status"],
                        "realization_status": rel["realization_status"],
                        "lineage_ids": lin_ids,
                        "evidence_ids": all_evs,
                        "negative_test_guards": neg_ids,
                        "missing_counterpart_or_gap_note": gap_note,
                        "review_status": rel["review_status"],
                    }
                )

    # 2. Explicitly append all UNPAIRED WM facts (zero silent drops)
    unpaired_wm_reasons = {
        "WM_004": "原表(X01:B141)无产权列且缺运行主体记录，严禁由同圩村办灌溉站外推(NEG_001)",
        "WM_006": "胜西全圩11217亩空间基线，与1976北部5000亩项目筹资隔离(NEG_002)",
        "WM_008": "胜西北部5000亩志载设计抗雨标准(181mm)，非独立实测绩效亦无日常运行配对(NEG_002)",
        "WM_009": "胜西中心河3.23km(B11)与2.32km(B42)原文冲突条目(ISS_004)，未单列独立治理主体",
        "WM_08B_JP_01": "江平1999年末联并前空间设防基线；旧有跨村协调机制档案缺载（禁写无治理组织）",
        "WM_08B_JP_05": "2000年江平新建4m单闸8座逐闸名录（扩布至蔡家2、南山3等村），缺2000年后启闭运行日志(ISS_08B_01)",
        "WM_08B_JP_06": "2000年江平建后单一志书经济报告，按NEG_08B_01硬约束禁止与联并或管委会建立因果边",
        "WM_08B_SX_01": "胜西1958–1960初期两站建置基线，缺同期单圩资金与运行组织细账",
        "WM_08B_SX_02": "胜西1985–1987全圩8站510kW断面，缺同期具体单圩运行调度与筹资配对",
        "WM_08B_ZS_01": "周市1956年127小圩联并九大联圩镇级汇总事件，缺当年具体组织分工与逐圩名录",
        "WM_C01_BASE": "江平1999年末地区总面积746.93ha统计基线（非建成后精确圩界）",
        "WM_C03": "2023青浦水利规划行业意见草案参数表（非批复文件），缺直接执行治理主体配对",
        "WM_C06": "2026采购文件列示胜浦街道镇区圩8站现状基线（与B标合同标的WM_LOT分离编码，且禁连历史胜西NEG_004）",
    }
    for wm_id in sorted(set(d["wm_facts"]) - paired_wm):
        wm = d["wm_facts"][wm_id]
        wm_ent = d["entities"].get(wm["entity_id"])
        wm_scale = classify_entity_scale(wm_ent)
        lin_ids = find_lineage_for_entities(d, {wm["entity_id"]})
        neg_ids = find_neg_tests(d, {wm_id, wm["entity_id"]}, wm["case_id"])
        rows.append(
            {
                "pair_key": f"UNPAIRED_WM__{wm_id}",
                "case_id": wm["case_id"],
                "case_role": CASE_ROLES.get(wm["case_id"], "other"),
                "alignment_status": "wm_only_unpaired",
                "wm_entity_id": wm["entity_id"],
                "wm_entity_label": wm_ent["label"] if wm_ent else "",
                "wm_scale": wm_scale,
                "wg_entity_id": "",
                "wg_entity_label": "",
                "wg_scale": "missing",
                "scale_relation": "unpaired_missing_wg_counterpart",
                "period_bucket": period_bucket(wm["time"]),
                "time_raw": wm["time"]["raw"],
                "wm_task": wm["task"],
                "wg_task": "missing",
                "wm_id": wm_id,
                "wm_assertion_stage": wm["assertion_stage"],
                "wm_statement": wm["statement"],
                "wg_id": "",
                "wg_role": "",
                "wg_claim_basis": "",
                "wg_statement": "",
                "relation_id": "",
                "relation_type": "none_unpaired",
                "link_status": "unpaired",
                "realization_status": "not_applicable",
                "lineage_ids": lin_ids,
                "evidence_ids": wm["evidence_ids"],
                "negative_test_guards": neg_ids,
                "missing_counterpart_or_gap_note": unpaired_wm_reasons.get(wm_id, "缺少可追溯配对WG事实"),
                "review_status": wm["review_status"],
            }
        )

    # 3. Explicitly append all UNPAIRED WG facts (zero silent drops)
    unpaired_wg_reasons = {
        "WG_018G": "1975年周市17座套闸启闭与过闸收费镇级规章，缺对应更楼/庙泾单闸运行事实配对",
        "WG_018S": "周市公社机电站站级操作/养护考核规定（起始年未单列），缺单站履约事实配对",
        "WG_019": "1950年更楼乡行政管辖对照条目，用于验证行政区划与水力边界错位(NEG_021)，不建水力执行边",
        "WG_08B_ZS_02": "周市1950–1999镇域经费体制演变叙述，按NEG_08B_02硬约束禁止直接因果链接至1989–1999成本面板",
        "WG_C02_RULE": "江平2000建后管委会制定闸规与费用分摊原则（规则有效期未知），因缺2001+运行/分账日志(ISS_08B_01)未与运行事实配对",
    }
    for wg_id in sorted(set(d["wg_facts"]) - paired_wg):
        wg = d["wg_facts"][wg_id]
        wg_ent = d["entities"].get(wg["governed_entity_id"]) if wg.get("governed_entity_id") else None
        wg_scale = classify_entity_scale(wg_ent)
        eids = {wg["governed_entity_id"]} if wg.get("governed_entity_id") else set()
        lin_ids = find_lineage_for_entities(d, eids)
        neg_ids = find_neg_tests(d, {wg_id, *eids}, wg["case_id"])
        rows.append(
            {
                "pair_key": f"UNPAIRED_WG__{wg_id}",
                "case_id": wg["case_id"],
                "case_role": CASE_ROLES.get(wg["case_id"], "other"),
                "alignment_status": "wg_only_unpaired",
                "wm_entity_id": "",
                "wm_entity_label": "",
                "wm_scale": "missing",
                "wg_entity_id": wg.get("governed_entity_id") or "",
                "wg_entity_label": wg_ent["label"] if wg_ent else "",
                "wg_scale": wg_scale,
                "scale_relation": "unpaired_missing_wm_counterpart",
                "period_bucket": period_bucket(wg["time"]),
                "time_raw": wg["time"]["raw"],
                "wm_task": "missing",
                "wg_task": wg["task"],
                "wm_id": "",
                "wm_assertion_stage": "",
                "wm_statement": "",
                "wg_id": wg_id,
                "wg_role": wg["role"],
                "wg_claim_basis": wg["claim_basis"],
                "wg_statement": wg["statement"],
                "relation_id": "",
                "relation_type": "none_unpaired",
                "link_status": "unpaired",
                "realization_status": "not_applicable",
                "lineage_ids": lin_ids,
                "evidence_ids": wg["evidence_ids"],
                "negative_test_guards": neg_ids,
                "missing_counterpart_or_gap_note": unpaired_wg_reasons.get(wg_id, "缺少可追溯配对WM事实"),
                "review_status": wg["review_status"],
            }
        )

    rows.sort(key=lambda r: (r["case_id"], r["period_bucket"], r["alignment_status"], r["pair_key"]))
    return rows


def derive_cross_case_relation_matrix(
    d: dict[str, dict[str, Any]], paired_rows: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Case-level descriptive coverage matrix across link statuses and realization statuses (NO fit scores)."""
    case_ids = sorted(set(CASE_ROLES) | {r["case_id"] for r in paired_rows})
    out = []
    for cid in case_ids:
        wm_c = [w for w in d["wm_facts"].values() if w["case_id"] == cid]
        wg_c = [g for g in d["wg_facts"].values() if g["case_id"] == cid]
        p_c = [r for r in paired_rows if r["case_id"] == cid]
        rel_ids = sorted({r["relation_id"] for r in p_c if r["relation_id"]})
        rels = [d["relations"][rid] for rid in rel_ids]
        link_cnt = Counter(r["link_status"] for r in rels)
        real_cnt = Counter(r["realization_status"] for r in rels)
        neg_cnt = sum(1 for n in d["negative_relation_tests"].values() if n["case_id"] == cid)
        unpaired_wm = sum(1 for r in p_c if r["alignment_status"] == "wm_only_unpaired")
        unpaired_wg = sum(1 for r in p_c if r["alignment_status"] == "wg_only_unpaired")
        out.append(
            {
                "case_id": cid,
                "case_role": CASE_ROLES.get(cid, "other"),
                "wm_facts_count": len(wm_c),
                "wg_facts_count": len(wg_c),
                "unique_relations_count": len(rels),
                "paired_wm_wg_edges_count": sum(1 for r in p_c if r["relation_id"]),
                "rel_explicit": link_cnt.get("explicit", 0),
                "rel_bounded_scope": link_cnt.get("bounded_scope", 0),
                "rel_candidate": link_cnt.get("candidate", 0),
                "unpaired_wm_count": unpaired_wm,
                "unpaired_wg_count": unpaired_wg,
                "negative_tests_count": neg_cnt,
                "real_reported_action": real_cnt.get("reported_action", 0),
                "real_prescribed": real_cnt.get("prescribed", 0),
                "real_contracted": real_cnt.get("contracted", 0),
                "real_not_applicable": real_cnt.get("not_applicable", 0),
                "real_unknown": real_cnt.get("unknown", 0),
                "relation_ids": rel_ids,
                "coverage_note": "严格为证据覆盖与实现层级分布统计，严禁解读为适配高低或绩效评分。",
            }
        )
    return out


def derive_cross_case_fit_synthesis_matrix(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """5-dimension x 5-epistemic-layer cross-case WM-WG synthesis matrix (NO composite scores)."""
    specs = [
        # Dimension 1: Task Scale
        (
            "SYN_01", "task_scale", "evidenced_structural_correspondence_or_conflict",
            "kunshan_zhoushi", "1989–1999年",
            "周市更楼与庙泾两联圩呈现排涝（联圩尺度/国营主导）与灌溉（单站尺度/集体参与）的任务—产权—核算双尺度分化。",
            "evidenced", "structural_correspondence_observed",
            ["REL_D_007", "REL_D_008"], ["EV_H11", "EV_H12", "EV_H13"], ["NEG_003", "NEG_08B_02"],
            "同口径1999含排在用站：更楼6国/1集、庙泾8国/0集（庙泾6集体站全为单灌）；1989–1999表注明排涝作业成本按联圩计、灌溉按单站计。",
            "产权登记与成本核算口径分化可能反映公社/镇级财政统筹排涝与村队自办微灌之分工，也可能部分继承早期机电建设路径依赖。",
            "可推：两联圩在设施产权与成本核算尺度上存在清晰功能分化；不可推：国营排涝站实际实行统一调度，或此分化带来更高排涝/灌溉效率。",
        ),
        (
            "SYN_02", "task_scale", "evidenced_structural_correspondence_or_conflict",
            "shengpu_shengxi;kunshan_zhoushi", "1999年断面",
            "同处太湖流域且同为1999年断面，邻近乡镇联圩的含排泵站产权结构呈现显著跨案例分化（周市国营主导14/15 vs 胜西集体主导4/5）。",
            "evidenced", "cross_case_structural_divergence",
            ["REL_D_006", "REL_D_007", "REL_D_008"], ["EV_H09", "EV_H11"], [],
            "同口径剔除纯单灌与报废站后：周市两联圩14国营/1集体，胜西联圩1国有/4集体（422kW）。",
            "差异可能源于昆山与吴县两县机电投资体制、镇村集体财力差异或修志分类口径（国营 vs 国有）细微差别，尚无法单因子归因。",
            "可推：同一流域同一时期并不存在单一产权模板；不可推：集体主导或国营主导哪一方“适配更高”或运行更好。",
        ),
        (
            "SYN_03", "task_scale", "evidenced_structural_correspondence_or_conflict",
            "kunshan_zhoushi;xietang_sangtian", "1950–1999年",
            "行政区划边界与圩区水力控制单元存在明确跨案例错位（非自动重合），且行政划界变更阻断跨期规则外推。",
            "evidenced", "boundary_mismatch_confirmed",
            ["REL_D_001"], ["EV_H01", "EV_H02", "EV_H12", "EV_H15"], ["NEG_020", "NEG_021"],
            "周市杨庄/平庄1950年属更楼乡但水系与驻地属庙泾联圩；桑田1959-04才由淞南划入斜塘，故1950斜塘工赈规则不适用桑田。",
            "历史水系改造与建国后乡社行政区划调整并行演进，导致行政村/乡名与联圩名称同名不同界。",
            "可推：水力单元与行政边界必须分实体编码核验；不可推：行政错位必然导致治理失灵（缺少冲突或绩效记录）。",
        ),
        # Dimension 2: Organizational Scope
        (
            "SYN_04", "organizational_scope", "evidenced_structural_correspondence_or_conflict",
            "qingpu_jiangping_modern", "1999–2000年",
            "江平个案中，跨6村工程联并（合并原人字/溇滩两旧圩并扩建8座4m单闸）与跨层级规划及六村圩区管委会设立共同发生。",
            "evidenced", "event_cooccurrence_observed",
            ["REL_08B_001", "REL_08B_002", "REL_08B_003", "REL_D_009", "REL_D_010"],
            ["EV_08B_JP_01", "EV_08B_JP_02", "EV_08B_JP_03", "EV_08B_JP_04", "EV_08B_JP_05", "EV_C01"],
            ["NEG_08B_01"],
            "1999梅雨后镇—县水利局协作规划，2000年建成主体工程（5/8新闸布于原无设防蔡家2、南山3村，江家村未列新建4m单闸），建后设立6村干部管委会。",
            "属单一志书来源家族(H00-02)；联并决策同时受1999极端梅雨与青松大控制外围青昆边界堤工程窗口推动，非单纯内生制度演进。",
            "可推：江平个案呈现灾后工程扩尺与跨村协调组织设立共现；不可推：此模式为流域普遍规律，或管委会2001年后有效运转（实证缺失）。",
        ),
        (
            "SYN_05", "organizational_scope", "observed_institutional_configuration",
            "shengpu_shengxi;kunshan_zhoushi", "1960–1999年",
            "胜浦与周市乡镇水务专管机构呈现跨县平行的组织演进轨迹（1960s初建→1964全民县社双重领导→1980s–90s改制与约31–32人规模）。",
            "evidenced", "parallel_township_agency_configuration",
            ["REL_08B_004", "REL_08B_005"], ["EV_08B_SX_02", "EV_08B_ZS_02"], ["NEG_003"],
            "胜浦机水站(1962→1964→1971→1982→1999共31人)与周市水利站(1960→1964→1989→1998→1999共32人)均经历相似体制沿革。",
            "反映苏南地区县—社/镇二级水利事业体制的共同上位政策框架，不反映各站对单个联圩的实际控制力度。",
            "可推：乡镇专管机构构成晚近集体与转型期水务制度底座；不可推：机构存在即代表对单圩/集体站具备实际运行调度权。",
        ),
        (
            "SYN_06", "organizational_scope", "indeterminate_relation",
            "qingpu_jiangping_modern;sip_modern_substitute", "2000–2026年",
            "历史联圩与当代同名或同区域圩区（江平2000 vs 2023规划7.82km²；胜西1999 vs 胜浦街道镇区圩2026）之间缺乏空间边界连续性证据。",
            "indeterminate", "cannot_evaluate_continuity",
            ["REL_D_015"], ["EV_C01", "EV_C03", "EV_C05", "EV_C06", "EV_H09"], ["NEG_004"],
            "M05明载上海304现状圩中仅137个(45.1%)现状边界与规划一致；江平与胜浦当代对象均缺历时GIS叠图或调整档案。",
            "高速城市化与园区开发可能大幅改道河网与拆分合并旧农业圩区，同名极易掩盖物理范围重构。",
            "可推：历史与当代材料只能作独立机制对照；不可推：同一圩区跨越25年的纵向治理演化。",
        ),
        # Dimension 3: Resource Configuration
        (
            "SYN_07", "resource_configuration", "evidenced_structural_correspondence_or_conflict",
            "shengpu_shengxi;qingpu_jiangping_modern", "1976年 vs 2000年",
            "重大建圩工程在两个不同案例与时期均形成闭合/清晰的多层级建设筹资，但资金来源结构显著不同（胜西1976四源+投工 vs 江平2000市/县/镇财政比例）。",
            "evidenced", "cross_case_financing_contrast",
            ["REL_D_005", "REL_D_009"], ["EV_H07", "EV_C01"], ["NEG_002"],
            "胜西1976北部5000亩项目35.66万元（县31.44%/社队22.29%/生产队32.25%/社员14.02%+21.4万工日）；江平2000主体744.6万元（市50%/县30%/镇20%，青昆堤>80万单列）。",
            "差异同时混含时代变迁（1976人民公社 vs 2000财政体制）、行政层级（吴县 vs 上海市直辖县）与项目尺度（局部5000亩 vs 六村全联并），不可单归因于时间演变。",
            "可推：重大工程建设期具备清晰多源筹资组织能力；不可推：单一地区的纵向财政转轨规律，或建成后日常运维资金有保障。",
        ),
        (
            "SYN_08", "resource_configuration", "observed_outcome_or_performance",
            "xietang_sangtian", "1960年代",
            "桑田辅助反例：1960年代县、社两级多次投入人力、物力、财力整治，但志载治理“效果甚微”，直接否定“投入必然带来成效”。",
            "evidenced", "input_outcome_non_equivalence",
            ["REL_D_002", "REL_D_003"], ["EV_H03"], ["NEG_020"],
            "X01:B20并记1960年代多层级多次投入与“效果甚微”，直至1976年县拨款3年综合改造方称改观。",
            "1960年代成效不佳可能源于地势极低孤岛条件、血吸虫荒滩基线、投入分散不足或施工技术限制，因缺账目与水文数据无法归因具体原因。",
            "可推：多层级资源动员是必要非充分条件，不能以建设投入替代效果评价；不可推：1960年代失败由某种特定治理失配因果导致。",
        ),
        (
            "SYN_09", "resource_configuration", "indeterminate_relation",
            "kunshan_zhoushi", "1989–1999年",
            "周市1996–1999两站名义灌溉成本重合（19.30→25.00元/亩）与排涝成本波动，无法确证为镇级统一实收水费、运行效率或制度因果。",
            "indeterminate", "cannot_evaluate_pricing_or_efficiency",
            ["REL_D_017"], ["EV_H13", "EV_08B_ZS_02"], ["NEG_003", "NEG_08B_02"],
            "p.183记录名义单位成本，同期庙泾灌面由1259骤降至607→528亩（与1994–96新建5座集体小电灌站831亩同期）；且p.184与p.183存在1996/1999灌面口径差(ISS_08B_02)。",
            "成本上升与重合可能混含1990年代通胀、电价调整、镇级统一定价核算或灌面分流至村级小站/征地，缺水费文件、平减指数与泵时无法分离。",
            "可推：存在值得后续档案核查的统一计账候选假说；不可推：农民实缴水费统一、运营效率高低或“五定奖赔制”因果驱动成本变化。",
        ),
        # Dimension 4: Operational Responsibility
        (
            "SYN_10", "operational_responsibility", "indeterminate_relation",
            "shengpu_shengxi;kunshan_zhoushi;qingpu_jiangping_modern", "1975–2001+年",
            "跨全部历史核心案例，微观单圩/单站（尤其集体产权站）及建后日常启泵调度、水闸启闭与费用实收分账的实际运行对应关系均无法判定。",
            "indeterminate", "cannot_evaluate_operational_alignment",
            ["REL_D_012", "REL_D_013", "REL_08B_004", "REL_08B_005"],
            ["EV_H10", "EV_H14", "EV_08B_SX_02", "EV_08B_ZS_02", "EV_C01"],
            ["NEG_002", "NEG_003"],
            "胜浦外三沟岁修、周市五定奖赔制仅属镇域规章(bounded_scope)，江平管委会缺2001+日志与分账(ISS_08B_01)。",
            "首要竞争性解释为档案体裁偏差：地方志习惯记录工程竣工、机构沿革与规章条文，极少保存逐站合同原件、启泵日志与村级分账底账。",
            "可推：日常运行与分账层存在跨案例一致的“证据停止线”；不可推：历史圩区实际运行失灵、缺乏协调或低适配（indeterminate ≠ 低适配）。",
        ),
        (
            "SYN_11", "operational_responsibility", "observed_institutional_configuration",
            "xibei_longtanbang_modern", "2022年度",
            "当代镇级防汛预案(C1_2022)在具名村圩层面规定了24小时度汛目标、触发预降规则及村党总支书记首长指挥制/双人责任表。",
            "evidenced", "prescribed_rule_configuration_only",
            ["REL_D_016"], ["EV_C07"], [],
            "C1_2022:B58明确村（社区）书记实行本村防洪决策指挥首长负责制；B329–B334表并列具名党总支书记与灌区主任。",
            "年度应急预案属例行行政文书，文本明确责任人并不代表汛期实际按预警提前预降或无执行摩擦。",
            "可推：当代应急规则在文本层实现了具名圩区—责任人—触发条件绑定；不可推：2022汛期实际运行履约或减灾成效(Layer 3/4为indeterminate)。",
        ),
        # Dimension 5: Multi-Objective & Multi-Scale Coordination
        (
            "SYN_12", "multi_objective_coordination", "operational_alignment_in_practice",
            "wujiang_yunxi_modern", "2025-08-13",
            "当代城市大包围圩区在台风复盘后出现跨层级（区水务局—区镇—村社书记—技术专家）问题反馈与协同商议事件(M10)。",
            "partially_evidenced", "single_event_consultation_observed",
            ["REL_08B_006"], ["EV_08B_M10_01"], ["NEG_08B_03"],
            "2025-08-13吴江座谈会围绕堤防闸站调度、排涝与布局短板开展多方交流与专家建言，属已记载之协同商议行动(reported_action)。",
            "属灾后复盘触发的单次专题会议报道，可能受上级防汛复盘要求驱动，不证明已形成常态化闭环反馈机制或后续方案落地。",
            "可推：极端天气复盘可触发跨层级多主体问题反馈议程；不可推：形成稳定制度、优化方案已执行或防涝见效。",
        ),
        (
            "SYN_13", "multi_objective_coordination", "observed_institutional_configuration",
            "qingpu_jiangping_modern", "2023–2035年",
            "上海市级试行技术导则(M05)与中长期规划(M04)在市域规范/规划层构建了“圩区—水利片”多尺度调度及“防洪除涝—活水畅流”多目标框架，且显式区分强制与推荐强度及分级适用边界。",
            "evidenced", "prescribed_and_planned_framework_only",
            ["REL_D_014"], ["EV_C04", "EV_C05"], ["NEG_022"],
            "M05规定一/二级圩“宜”行一圩一方案及非排涝期开闸活水畅流(§8.0.1/8.0.4)，“应”服从水利片统一调度(§8.0.2)，不自动覆盖三级圩；M04规划管养分离、河长制与数字孪生。",
            "推荐性技术导则与中长期规划受财政、边界未到位(167/304未按规划建成)及防汛与活水调度权衡制约，落地程度未知。",
            "可推：当代市域制度已正式纳入生态活水与流域片区统筹目标；不可推：单圩实际执行度高，或已自动覆盖江平/人字三级圩。",
        ),
        (
            "SYN_14", "multi_objective_coordination", "observed_institutional_configuration",
            "sip_modern_substitute", "2027–2028年合同期",
            "苏州工业园区B标政府采购合同(X03)通过市场化购买服务将防洪排涝泵站、胜浦街道镇区圩8站与水环境东线23处打包纳入同一运维责任包。",
            "evidenced", "contracted_bundle_pending_execution",
            ["REL_D_011"], ["EV_C06"], ["NEG_004"],
            "2026-12-17签约1381.87万元（服务期2027-01-01至2028-12-31），覆盖33处防洪排涝与水环境设施。",
            "打包发包虽在合同层面整合多目标运维主体，但汛期防洪优先与常态水环境活水之间仍可能存在操作权衡，履约尚未开始。",
            "可推：高度城市化园区正探索通过市场化合同打包整合多目标运维；不可推：合同已履约见效、成本效率更高，或胜浦镇区圩等同历史胜西联圩。",
        ),
        (
            "SYN_15", "multi_objective_coordination", "indeterminate_relation",
            "xibei_longtanbang_modern", "2022 vs 2024年",
            "无锡锡北春风村龙潭浜圩防汛预案(2022)与锡北运河流域龙潭浜河道EOD生态治理计划(2024)同名同镇，但水力重合与多目标协同关系无法判定。",
            "indeterminate", "candidate_multi_objective_link_unverified",
            ["REL_D_019"], ["EV_C07", "EV_C08"], [],
            "两份官方文件分别关注圩区24小时防汛与河道水质优Ⅲ类≥80%目标，未载双方水力连接或协同机制。",
            "河道名称与相邻村圩同名在江南水网极为常见，不可由地名邻近推定防洪与生态工程已协同运作。",
            "可推：多目标政策在镇域层面并行推进；不可推：龙潭浜圩与龙潭浜河道EOD项目实现了IWRM实质整合。",
        ),
    ]

    rows = []
    for (
        sid, dim, layer, cases, period, stmt, ev_st, finding, rids, eids, nids, basis, comp_exp, can_cannot
    ) in specs:
        if layer not in ALLOWED_FIT_LAYERS:
            raise ValueError(f"{sid}: invalid fit_evidence_layer {layer}")
        for rid in rids:
            if rid not in d["relations"]:
                raise ValueError(f"{sid}: unknown relation_id {rid}")
        for eid in eids:
            if eid not in d["evidence"]:
                raise ValueError(f"{sid}: unknown evidence_id {eid}")
        for nid in nids:
            if nid not in d["negative_relation_tests"]:
                raise ValueError(f"{sid}: unknown neg_id {nid}")
        rows.append(
            {
                "synthesis_id": sid,
                "dimension": dim,
                "fit_evidence_layer": layer,
                "cases_covered": cases,
                "time_scope": period,
                "synthesis_statement": stmt,
                "evidence_status": ev_st,
                "fit_substantive_finding": finding,
                "relation_ids": rids,
                "evidence_ids": eids,
                "negative_test_guards": nids,
                "evidence_basis_summary": basis,
                "competing_explanations": comp_exp,
                "permissible_and_forbidden_inferences": can_cannot,
                "review_status": "agent_checked",
            }
        )
    return rows


def derive_outcome_evidence_inventory(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Inventory of all outcome-adjacent records strictly distinguishing design/reported/measured/missing."""
    specs = [
        # 1. Design standards & gazetteer-reported capacities (NOT measured performance)
        (
            "OUT_01", "qingpu_jiangping_modern", "ENT_POLD_QP_JIANGPING_2000", "1999–2000年",
            "engineering_design_standard", "design_standard_or_reported_capacity",
            ["WM_08B_JP_04"], ["OBS_08B_JP_016", "OBS_08B_JP_017"], ["EV_08B_JP_04"],
            "大控制堤顶5.0m/大河4.5m/小河4.2m；按63年型24h暴雨180.2mm(20年一遇)24h排出、雨前预降0.5m配置排涝动力。",
            "仅属工程规划与动力配置设计条件，绝非2000年建成后实测抗洪或排涝绩效。",
        ),
        (
            "OUT_02", "shengpu_shengxi", "ENT_POLD_SX", "1960年",
            "gazetteer_reported_capacity", "design_standard_or_reported_capacity",
            ["WM_08B_SX_01"], ["OBS_08B_SX_001", "OBS_08B_SX_002"], ["EV_08B_SX_01"],
            "跃进、红旗两站装机108kW、流量1.7m³/s，志载抗雨量50mm左右。",
            "早期两站口径之志载能力，非实测灾情表现，且禁止与1976(181mm)或1987(210mm)计算改善倍数。",
        ),
        (
            "OUT_03", "shengpu_shengxi", "ENT_PROJ_SX_NORTH_1976", "1976年春",
            "gazetteer_reported_capacity", "design_standard_or_reported_capacity",
            ["WM_008"], ["OBS_SX_009"], ["EV_H07"],
            "北部5000亩吨粮方项目治理后志载能防御1954年型洪水、日抗雨181mm两天排出不成灾。",
            "限定北部5000亩项目口径之志载工程能力/标准，非独立水文实测且不覆盖全圩11217亩(NEG_002)。",
        ),
        (
            "OUT_04", "shengpu_shengxi", "ENT_POLD_SX", "1987年",
            "gazetteer_reported_capacity", "design_standard_or_reported_capacity",
            ["WM_08B_SX_02"], ["OBS_08B_SX_003", "OBS_08B_SX_004"], ["EV_08B_SX_01"],
            "全圩8座机房510kW、流量8.84m³/s，志载日抗雨量210mm左右。",
            "全圩1987断面志载工程能力，非实测暴雨排涝表现。",
        ),
        (
            "OUT_05", "qingpu_jiangping_modern;xibei_longtanbang_modern", "ENT_POLD_QP_JIANGPING_PLAN2023;ENT_POLD_XB_LONGTANBANG;ENT_HNET_XB_LONGTANBANG_RIVER", "2022–2024年",
            "planned_or_prescribed_target", "design_standard_or_reported_capacity",
            ["WM_C03", "WM_C07", "WM_C08"], ["OBS_C_006"], ["EV_C03", "EV_C07", "EV_C08"],
            "江平2023规划草案列排涝能力14.3m³/s(除涝最高水位3m)；锡北2022预案定龙潭浜圩24小时安全度汛目标；锡北2024计划力争全镇河道水质优Ⅲ类≥80%。",
            "全部属规划参数、应急预案目标或年度工作计划，未证实任何实际水文或水质达成度。",
        ),
        # 2. Historical reported outcomes (single-source / administrative accounting, non-causal)
        (
            "OUT_06", "qingpu_jiangping_modern", "ENT_JP_AREA_1999", "1999-06-28至1999-07-06",
            "flood_impact_reported", "historical_reported_outcome",
            ["WM_08B_JP_02"], ["OBS_08B_JP_004", "OBS_08B_JP_005", "OBS_08B_JP_006", "OBS_08B_JP_007", "OBS_08B_JP_008", "OBS_08B_JP_009", "OBS_08B_JP_010", "OBS_08B_JP_011", "OBS_08B_JP_012"], ["EV_08B_JP_02"],
            "1999梅雨686.6mm致赵屯站水位3.61→3.93m，整个江平地区被淹，农田受淹约1周、积水约50cm，4厂停产，志载直接经济损失约200万元。",
            "联并前历史灾情报告（单一志书来源）；客观呈现未设防/低设防状态与应急局限，但无对照圩水文监测，志载客水/界河归因仅作来源解释。",
        ),
        (
            "OUT_07", "qingpu_jiangping_modern", "ENT_POLD_QP_JIANGPING_2000", "2000年",
            "post_construction_economic_report", "historical_reported_outcome",
            ["WM_08B_JP_06"], ["OBS_08B_JP_019", "OBS_08B_JP_020"], ["EV_08B_JP_06"],
            "志书报告2000年受益6村增加经济作物230ha、新增经济效益600多万元、50家工厂生产获保障。",
            "单一志书同年定性/估算报告，无对照组、无水文实测亦无农业市场控制变量，按NEG_08B_01严禁作联并或管委会因果绩效。",
        ),
        (
            "OUT_08", "xietang_sangtian", "ENT_POLD_ST", "1960年代",
            "negative_historical_outcome", "historical_reported_outcome",
            ["WM_002"], [], ["EV_H03"],
            "1960年代县、社两级多次投入人力、物力、财力整治桑田圩，志载“效果甚微”。",
            "高价值反例记录，证明多层级投入不自动等价于成效；但缺投入细账、水位指标与对照，无法归因失败原因。",
        ),
        (
            "OUT_09", "xietang_sangtian", "ENT_PROJ_ST_1976", "1976–1979年",
            "qualitative_transformation_report", "historical_reported_outcome",
            ["WM_003"], [], ["EV_H03"],
            "1976年县拨款展开3年新农村建设综合改造，志载“彻底改变旧貌”。",
            "定性回顾性修志结论，缺前后可比水文、受淹面积或产量实测指标，不可作定量成效评估。",
        ),
        (
            "OUT_10", "shengpu_shengxi", "ENT_POLD_SX", "1984年",
            "administrative_award_report", "historical_reported_outcome",
            ["WM_08B_SX_01"], [], ["EV_08B_SX_01"],
            "1984年胜西联圩获江苏省水利厅“半高田联圩治理先进典型”奖。",
            "属上级行政表彰记录，不等同于独立水文实测绩效或跨圩区效率优势证明。",
        ),
        (
            "OUT_11", "kunshan_zhoushi", "ENT_ACC_ZS_GL_STATION;ENT_ACC_ZS_MJ_STATION;ENT_ACC_ZS_GL_LIANWEI;ENT_ACC_ZS_MJ_LIANWEI", "1989–1999年",
            "nominal_operating_cost_and_energy_panel", "historical_reported_outcome",
            ["WM_014", "WM_015"], ["OBS_ZS_PNL_GL_ICST_1989", "OBS_ZS_PNL_GL_ICST_1999", "OBS_ZS_PNL_MJ_ICST_1989", "OBS_ZS_PNL_MJ_ICST_1999", "OBS_ZS_PNL_GL_DCST_1989", "OBS_ZS_PNL_GL_DCST_1999", "OBS_ZS_PNL_MJ_DCST_1989", "OBS_ZS_PNL_MJ_DCST_1999"], ["EV_H13"],
            "88个年度台账点：灌溉亩耗电(8.8–19.7度/亩)、单站名义灌溉成本(3.90→25.00元/亩)、联圩名义排涝成本(2.59→15.86元/亩)及年灌面(庙泾1510→528亩)。",
            "属志载名义作业成本与电耗台账（未平减通胀与电价变动），不等同农民实缴统一水费或管理效率，严禁因果归因于镇级规章(NEG_08B_02)。",
        ),
        # 3. Missing outcome evidence (explicit stop-lines; note ZERO measured_independent_performance rows!)
        (
            "OUT_12", "qingpu_jiangping_modern", "ENT_POLD_QP_JIANGPING_2000", "2001年及以后",
            "post_construction_operation_and_flood_outcome", "missing_outcome_evidence",
            [], [], ["EV_C01"],
            "缺失江平圩2000年底建成后的实际水闸启闭日志、6村排涝费用/报酬实收分账底账及2001+分圩洪涝实测表现(ISS_08B_01)。",
            "明确证据停止线；不得以2000设计标准(180.2mm)或同年经济报告替代建后运行与减灾实效。",
        ),
        (
            "OUT_13", "shengpu_shengxi;kunshan_zhoushi", "ENT_POLD_SX;ENT_POLD_ZS_GL;ENT_POLD_ZS_MJ", "1976–1999年",
            "storm_event_performance_and_station_dispatch_logs", "missing_outcome_evidence",
            [], [], ["EV_H07", "EV_H09", "EV_H11", "EV_H14"],
            "缺失胜西与周市具体暴雨事件的圩内实测水位/受淹比例、逐站启泵时长与集体站合同履约台账。",
            "明确证据停止线；阻断从泵站产权、装机功率或镇级规章推导实际运行适配与防洪净绩效。",
        ),
        (
            "OUT_14", "wujiang_yunxi_modern;qingpu_jiangping_modern;xibei_longtanbang_modern;sip_modern_substitute", "ENT_POLD_WJ_YUNXI_2025;ENT_SH_REGION;ENT_POLD_XB_LONGTANBANG;ENT_PROJECT_LOT_B", "2022–2028年",
            "contemporary_execution_and_multi_objective_outcomes", "missing_outcome_evidence",
            [], [], ["EV_08B_M10_01", "EV_C05", "EV_C04", "EV_C07", "EV_C06"],
            "缺失吴江座谈会后调整落地记录、上海一/二级圩活水畅流与统一调度实测水质/水位结果、锡北2022汛期实际预降日志及苏州园区2027–2028尚未启用的合同履约考核结果。",
            "明确证据停止线；所有当代对照仅可评估各自实现层级（讨论/规范/规划/签约），不可推演当代治理净绩效。",
        ),
    ]

    rows = []
    for oid, cid, escope, period, otype, cat, wm_ids, obs_ids, ev_ids, summary, limit in specs:
        if cat not in ALLOWED_OUTCOME_CATS:
            raise ValueError(f"{oid}: invalid outcome category {cat}")
        for w in wm_ids:
            if w not in d["wm_facts"]:
                raise ValueError(f"{oid}: unknown wm_id {w}")
        for o in obs_ids:
            if o not in d["observations"]:
                raise ValueError(f"{oid}: unknown obs_id {o}")
        for e in ev_ids:
            if e not in d["evidence"]:
                raise ValueError(f"{oid}: unknown evidence_id {e}")
        rows.append(
            {
                "outcome_id": oid,
                "case_id": cid,
                "entity_scope": escope,
                "time_scope": period,
                "outcome_domain": otype,
                "outcome_evidence_category": cat,
                "wm_ids": wm_ids,
                "sample_obs_ids": obs_ids,
                "evidence_ids": ev_ids,
                "recorded_content_or_gap": summary,
                "epistemic_limit_and_non_claim": limit,
                "review_status": "agent_checked",
            }
        )
    return rows


def derive_claim_evidence_inference_matrix(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Substantive audit of SP-09A Methods/Results v1 and Blueprint Discussion/IWRM claims."""
    specs = [
        (
            "CLM_01", "factual_description", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.1",
            "江平1999梅雨(686.6mm, 3.61→3.93m)致全区被淹、农田约1周/深50cm、4厂停产、志载直损约200万；2000年联并6村建成主体工程(744.6万, 50/30/20%)并单列7.1km青昆大堤(>80万)，建后设6村管委会。",
            ["EV_08B_JP_01", "EV_08B_JP_02", "EV_08B_JP_03", "EV_08B_JP_04", "EV_08B_JP_05", "EV_C01"],
            "pass_with_minor_precision_upgrade",
            "主体事实与页码准确；但§4.1提及8座新4m单闸中有5座布于原无设防的蔡家(2)和南山(3)时，应同时明示第三个原无设防村（江家村）在续表5-3-2中未列新建4m单闸，以进一步防堵“各村均等受益”误读。",
            "在§4.1补充一句明确指出江家村未列新建4m单闸，强化“设施选址向原无设防村扩布 ≠ 已证实各村均等减灾效益”。",
        ),
        (
            "CLM_02", "mechanism_explanation", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.1",
            "§4.1首句称江平提供了“极端洪灾如何催化(catalyzed)同步物理扩张与跨村制度重组”的事件级记录。",
            ["EV_08B_JP_02", "EV_08B_JP_03", "EV_C01"],
            "requires_scope_hedge",
            "“catalyzed”带有一定因果触发语气；尽管志书原文明确叙述“梅雨季节刚过，镇领导抓住主要矛盾”，但全链属单一志书来源且无反事实对照。",
            "将“catalyzed”改为“was followed in the gazetteer account by”或“prompted, as recorded in the gazetteer,”，并明示单源叙事边界。",
        ),
        (
            "CLM_03", "factual_description", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.2",
            "胜西1976北部5000亩项目35.66万元闭合四源筹资（31.44%/22.29%/32.25%/14.02%）与21.4万工日，保留中心河2.32 vs 3.23km原文冲突。",
            ["EV_H07", "EV_H08"],
            "pass_as_written",
            "口径、比例闭合、冲突保留及非全圩11217亩边界均严谨准确。",
            "保持现有表述。",
        ),
        (
            "CLM_04", "mechanism_explanation", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.2",
            "§4.2称对比胜西1976与江平2000“highlights a structural shift in capital mobilization”（凸显建设筹资的结构性转变）。",
            ["EV_H07", "EV_C01"],
            "overreach_cross_case_as_temporal_shift",
            "关键纠偏：胜西(江苏吴县、1976、局部5000亩吨粮方)与江平(上海青浦、2000、六村全联并)同时跨省市体制、跨项目尺度与跨时代；写成“structural shift”会把跨案例差异误导为同一体系内的纵向历史演变！",
            "改为对比两种截然不同的建设筹资配置（“two contrasting capital-mobilization configurations across distinct jurisdictions, project scales, and eras”），明确说明不可单归因于时间演变。",
        ),
        (
            "CLM_05", "performance_judgement", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.2",
            "桑田1960年代县社多次投入但志载“效果甚微”，证明多层级资源动员并不自动产生有效水力结果。",
            ["EV_H03"],
            "pass_as_written",
            "作为否定性边界证据（反例证伪“投入→成效”充分条件）逻辑完全成立，且明确声明1960年代具体失利原因不可判定。",
            "保持现有表述，强调其作用是“证伪充分条件”而非归因具体治理失灵机制。",
        ),
        (
            "CLM_06", "factual_description", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.3",
            "§4.3称1999年庙泾联圩内“ownership aligned tightly with function: state-owned stations handled drainage and combined tasks, while collective stations handled localized irrigation”。",
            ["EV_H11", "EV_H12"],
            "overreach_ownership_or_rule_scope",
            "潜在误读风险：“handled”虽指站群功能分类，但读者可能误解为国营部门实际统一调度运行全部排涝业务，模糊了静态产权登记与日常调度权之边界。",
            "改为“in the 1999 facility registry, state-owned stations were designated for drainage and combined tasks whereas collective stations were registered solely for localized irrigation (without directly verifying unified state operational dispatch)”。",
        ),
        (
            "CLM_07", "mechanism_explanation", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.3",
            "§4.3描述1996年庙泾站灌面由1259亩骤降至607亩，但未在正文讨论与1994–1996年庙泾新建5座村级集体小电灌站(共831亩)并存的竞争性解释。",
            ["EV_H12", "EV_H13"],
            "requires_competing_explanation",
            "正文仅提灌面骤降和p.184/p.183差异，漏掉了数据内已存在的极佳竞争性解释（1994–1996村级小电灌站分流灌面 vs 土地征用/种植变化）。",
            "在§4.3补充一句明确列出两个未证实的竞争性解释（1994–1996村级集体小电灌站分流 vs 土地/农作变化），并说明因缺划转记录而保持indeterminate。",
        ),
        (
            "CLM_08", "factual_description", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.4",
            "§4.4将5个当代机制严格按reported_action/prescribed/planned/contracted分述，区分M05“宜/应”与C1_2022 B58/B329–B334。",
            ["EV_08B_M10_01", "EV_C05", "EV_C04", "EV_C07", "EV_C06"],
            "pass_as_written",
            "事实准确、实现状态边界清晰、无跨期谱系拼接。",
            "保持现有分述结构。",
        ),
        (
            "CLM_09", "mechanism_explanation", "SP-09A_METHODS_AND_RESULTS_EN_v1 §4.4 末段",
            "§4.4末段总结13条判断称：建设筹资、产权、规章与合同获`supported`，而日常调度与实效一贯撞上`indeterminate`停止线。",
            ["EV_C01", "EV_H10", "EV_H14", "EV_C05", "EV_C06"],
            "overreach_evidence_support_as_fit_or_effect",
            "双重风险：(1)需显式防堵读者将`supported`等同于“高适配”、将`indeterminate`等同于“低适配”；(2)“consistently hit stop-lines”需点明“档案与公开政务文书体裁偏好（重建设、重规章、轻运行日志）”是首要竞争性解释，而非断言现实中不存在日常运行协调。",
            "改写§4.4末段，明示supported仅指“特定实现层级下的证据确证（非高适配或高绩效）”、indeterminate仅指“证据边界（非低适配）”，并点出档案体裁偏差竞争性解释。",
        ),
        (
            "CLM_10", "performance_judgement", "SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT §5.1",
            "Blueprint §5.1称：“our late-20th-century Taihu Basin evidence shows that **effective** polder engineering consolidation operated through functional hybridization...”。",
            ["EV_C01", "EV_H07", "EV_H11"],
            "overreach_evidence_support_as_fit_or_effect",
            "关键纠偏：“effective”一词偷渡了未经证实的水文/治理绩效判断！现有证据仅证实“已记录的工程联并与建成交付（completed engineering consolidation）”，不证实水文减灾有效性。",
            "删除“effective”，改为“documented late-twentieth-century polder consolidation and upgrading projects operated through multi-tier functional hybridization”。",
        ),
        (
            "CLM_11", "mechanism_explanation", "SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT §5.2",
            "Blueprint §5.2称：对比历史农业圩区与当代城市化圩区揭示了“structural shift”及“a **widening** realization-status gap”。",
            ["EV_08B_M10_01", "EV_C04", "EV_C05", "EV_C06", "EV_H14"],
            "overreach_cross_case_as_temporal_shift",
            "关键纠偏：(1)历史案例与当代文件对象不同、尺度不同，不宜断言纵向“structural shift”；(2)历史时期本身同样存在规章与运行日志断层(FIT_06)，并无证据显示该断层在当代“扩大(widening)”。",
            "改为“contrasting archived late-twentieth-century cases with independent contemporary policy and procurement documents illustrates an expansion in formally articulated multi-objective mandates alongside persistent realization-status gaps across both eras”。",
        ),
        (
            "CLM_12", "mechanism_explanation", "SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT §5.2",
            "Blueprint §5.2称河长制“strengthens cross-departmental river-corridor accountability and brings water-quality/ecological targets onto local executive agendas”，但不能替代圩内闸泵调度与市场化运维合同。",
            ["EV_C04", "EV_C05", "EV_C06", "EV_C07"],
            "requires_scope_hedge",
            "后半句（河长制不替代圩内闸泵调度/预案/运维合同）获当代多文件对比支持；前半句（河长制强化跨部门问责）来自外部二手文献(Liu et al. 2020/2024等)，并非本文一手数据验证结果，必须明确标注归属外部文献。",
            "将前半句明示为“prior scholarship suggests... (citing audited secondary studies)”，将本文增量严格限定在“our contemporary polder documents show that basin/river-level RCS frameworks operate alongside—rather than replacing—polder-level technical guidelines, emergency command plans, and O&M contracts”。",
        ),
        (
            "CLM_13", "normative_recommendation", "SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT §5.3",
            "Blueprint §5.3将荷兰水务委员会经验定位为任务对齐的国际对照反思（多尺度调度、专款运维财源、生态活水与一线反馈），并明示产权、财税与法律范围条件。",
            ["EV_08B_M10_01", "EV_C05", "EV_C06", "EV_H07", "EV_C01"],
            "pass_with_minor_precision_upgrade",
            "整体定位合理克制；须确保在正式撰写§5.3时，每条荷兰对照点都明确标为“条件性规范反思/设计问题镜鉴（normative reflection / design heuristic）”，而非经本文数据验证的可迁移方案。",
            "保持任务对齐框架，在§5.3段首加一句明确声明其属规范性比较讨论，不构成对称实证比较。",
        ),
        (
            "CLM_14", "normative_recommendation", "SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT §2.2 RQ1/RQ2",
            "RQ1问晚近联圩中WM与WG如何“align—or fail to align”；RQ2问当代机制跨实现状态如何对比及对IWRM提供何种有边界启示。",
            ["EV_C01", "EV_H07", "EV_H11", "EV_H03", "EV_08B_M10_01", "EV_C05"],
            "requires_scope_hedge",
            "RQ1中的“fail to align”易令审稿人误以为本文能证明“治理失配导致绩效失败”；实际上我们能直接证实的是“结构分化、边界错位、投入与结果非等价以及证据断层”，而非运行失配本身。",
            "微调RQ1为“how did changes in hydraulic control scale, engineering investments, and pumping functions correspond to—or diverge from—multi-tier financing, facility ownership, cost-accounting units, and cross-village coordination arrangements, and where do evidentiary boundaries limit assessment of operational fit?”。",
        ),
        (
            "CLM_15", "factual_description", "SP-09A_METHODS_AND_RESULTS_EN_v1 §2.1 & §2.3",
            "§2.1界定YRD/太湖流域/目的性个案三级空间层级；§2.3陈述Schema v0.2与34证据/89实体/52谱系/36 WM/38 WG/189观测/25关系/10反例测试。",
            ["EV_H01", "EV_C01", "EV_08B_M10_01"],
            "pass_with_minor_precision_upgrade",
            "数字与当前冻结+增量库完全一致；进入SP-09B后可在§2.4补充说明“五层适配证据阶梯（制度配置 / 结构对应或冲突 / 运行对应 / 观察结果 / 无法判定）”及“证据支持≠高适配、无法判定≠低适配”原则。",
            "在Methods §2.4增补五层适配分类判据与结果证据审计清单(Outcome Evidence Inventory)说明，使Methods与SP-09B综合分析完全闭环。",
        ),
        (
            "CLM_16", "performance_judgement", "SP-09A_METHODS_AND_RESULTS_EN_v1 §2.5 & §4 全文",
            "全文是否存在任何被隐含保留的“综合适配分数、案例优劣排名或净水文/水质因果归因”？",
            ["EV_H03", "EV_H13", "EV_08B_JP_06"],
            "pass_as_written",
            "经逐段核查，SP-09A英文Methods/Results未引入任何综合评分、案例排名或净水文归因；主要需修正的是上述CLM_04/CLM_10/CLM_11三处措辞漂移及CLM_01/02/06/07/09五处精度强化。",
            "按本表修订建议统一更新EN Methods & Results v1及Blueprint即可进入整稿写作。",
        ),
    ]

    rows = []
    for clm_id, ctype, loc, orig, eids, audit_st, issue, rev in specs:
        if ctype not in ALLOWED_CLAIM_TYPES:
            raise ValueError(f"{clm_id}: invalid claim_type {ctype}")
        for eid in eids:
            if eid not in d["evidence"]:
                raise ValueError(f"{clm_id}: unknown evidence_id {eid}")
        rows.append(
            {
                "claim_id": clm_id,
                "claim_type": ctype,
                "sp09a_source_location": loc,
                "claim_summary": orig,
                "supporting_or_tested_evidence_ids": eids,
                "audit_verdict": audit_st,
                "identified_calibration_issue": issue,
                "recommended_revision": rev,
                "review_status": "agent_checked",
            }
        )
    return rows


def main() -> None:
    OUT_SP09B.mkdir(parents=True, exist_ok=True)
    merged, _ = run_sp09a.load_patched_dataset()

    # 1. WM-WG Paired Reconstruction Table (100% coverage of 36 WM + 38 WG + 25 relations)
    paired = derive_wm_wg_paired_table(merged)
    run_sp08b.write_csv(OUT_SP09B / "wm_wg_paired_reconstruction.csv", list(paired[0].keys()), paired)

    # Verify 100% coverage of WM and WG facts
    covered_wm = {r["wm_id"] for r in paired if r["wm_id"]}
    covered_wg = {r["wg_id"] for r in paired if r["wg_id"]}
    if covered_wm != set(merged["wm_facts"]):
        raise ValueError(f"Unaccounted WM facts: {set(merged['wm_facts']) - covered_wm}")
    if covered_wg != set(merged["wg_facts"]):
        raise ValueError(f"Unaccounted WG facts: {set(merged['wg_facts']) - covered_wg}")

    # 2. Cross-Case Relation Coverage Matrix
    rel_matrix = derive_cross_case_relation_matrix(merged, paired)
    run_sp08b.write_csv(OUT_SP09B / "cross_case_relation_matrix.csv", list(rel_matrix[0].keys()), rel_matrix)

    # 3. Cross-Case Fit Synthesis Matrix (5 dimensions x 5 epistemic layers)
    fit_syn = derive_cross_case_fit_synthesis_matrix(merged)
    run_sp08b.write_csv(OUT_SP09B / "cross_case_fit_synthesis_matrix.csv", list(fit_syn[0].keys()), fit_syn)

    # 4. Outcome Evidence Inventory
    outcomes = derive_outcome_evidence_inventory(merged)
    run_sp08b.write_csv(OUT_SP09B / "outcome_evidence_inventory.csv", list(outcomes[0].keys()), outcomes)

    # 5. Claim-Evidence-Inference Audit Matrix
    claims = derive_claim_evidence_inference_matrix(merged)
    run_sp08b.write_csv(OUT_SP09B / "claim_evidence_inference_matrix.csv", list(claims[0].keys()), claims)

    # 6. Summary JSON
    summary = {
        "wm_facts_total": len(merged["wm_facts"]),
        "wg_facts_total": len(merged["wg_facts"]),
        "relations_total": len(merged["relations"]),
        "paired_table_rows_total": len(paired),
        "paired_alignment_counts": dict(Counter(r["alignment_status"] for r in paired)),
        "wm_coverage_complete": covered_wm == set(merged["wm_facts"]),
        "wg_coverage_complete": covered_wg == set(merged["wg_facts"]),
        "fit_synthesis_rows_total": len(fit_syn),
        "fit_synthesis_by_layer": dict(Counter(r["fit_evidence_layer"] for r in fit_syn)),
        "fit_synthesis_by_dimension": dict(Counter(r["dimension"] for r in fit_syn)),
        "outcome_inventory_rows_total": len(outcomes),
        "outcome_inventory_by_category": dict(Counter(r["outcome_evidence_category"] for r in outcomes)),
        "measured_independent_performance_count": sum(
            1 for r in outcomes if r["outcome_evidence_category"] == "measured_independent_performance"
        ),
        "claim_audit_rows_total": len(claims),
        "claim_audit_by_verdict": dict(Counter(r["audit_verdict"] for r in claims)),
        "claim_audit_by_type": dict(Counter(r["claim_type"] for r in claims)),
        "epistemic_invariants": {
            "composite_fit_score": False,
            "supported_equals_high_fit": False,
            "indeterminate_equals_low_fit": False,
        },
    }
    (OUT_SP09B / "sp09b_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
