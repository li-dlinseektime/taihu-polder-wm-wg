"""SP-08B core empirical production pipeline: merge v0.2 + SP-08B delta, validate, derive CSVs & figures.

Run from repository root:
    python scripts/sp08b/run_sp08b.py
    python scripts/sp08b/run_sp08b.py --raw "G:\\path\\to\\原始资料库（SP-07）"

Preserves data/sp07d_pilot/ and data/sp07d_v02/ completely untouched.
Never writes to TAIHU_RAW. Never emits private cloud drive URLs in SP-08B outputs.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "sp07d"))

import analysis_b  # noqa: E402
import migrate as sp07d_migrate  # noqa: E402
import validate as sp07d_validate  # noqa: E402

A_DIR = REPO / "data" / "sp07d_pilot"
B_DIR = REPO / "data" / "sp07d_v02"
CORE_DIR = REPO / "data" / "sp08b_core"
DELTA_DIR = CORE_DIR / "delta"
OUT_DIR = REPO / "outputs" / "sp08b"
REGISTRY_IDX = REPO / "data" / "registry" / "index.csv"

TABLES = list(sp07d_migrate.KEY.items())


def load_jsonl_map(path: Path, key_field: str) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            k = row[key_field]
            if k in out:
                raise ValueError(f"Duplicate key {k} in {path}")
            out[k] = row
    return out


def load_merged_dataset() -> tuple[dict[str, dict[str, Any]], dict[str, set[str]]]:
    """Merge frozen sp07d_v02 base with sp08b_core/delta; forbid any key collision."""
    merged: dict[str, dict[str, Any]] = {}
    delta_keys: dict[str, set[str]] = {}
    for tbl, key_field in TABLES:
        base_rows = load_jsonl_map(B_DIR / f"{tbl}.jsonl", key_field)
        delta_rows = load_jsonl_map(DELTA_DIR / f"{tbl}.jsonl", key_field)
        overlap = set(base_rows) & set(delta_rows)
        if overlap:
            raise ValueError(f"ID collision between sp07d_v02 and sp08b_core delta in {tbl}: {sorted(overlap)}")
        merged[tbl] = {**base_rows, **delta_rows}
        delta_keys[tbl] = set(delta_rows)
    return merged, delta_keys


def validate_merged(merged: dict[str, dict[str, Any]]) -> None:
    """Run frozen Schema v0.2 validator over merged dataset using schema_sp08b.json & merged issues."""
    schema_sp08b = json.loads((CORE_DIR / "schema_sp08b.json").read_text(encoding="utf-8"))
    old_schema = sp07d_validate.SCHEMA
    try:
        sp07d_validate.SCHEMA = schema_sp08b
        issues: set[str] = set()
        for ipath in (A_DIR / "issues.csv", CORE_DIR / "issues_sp08b.csv"):
            with ipath.open("r", encoding="utf-8-sig") as f:
                issues |= {r["issue_id"] for r in csv.DictReader(f)}
        seen: set[str] = set()
        owners: dict[Any, Any] = {}
        for tbl, key_field in TABLES:
            for item_id, row in merged[tbl].items():
                try:
                    sp07d_validate.require(row.get(key_field) == item_id and item_id not in seen, "primary key")
                    seen.add(item_id)
                    sp07d_validate.check_row(tbl, row, merged)
                    if tbl == "observations":
                        sp07d_validate.check_obs(row, merged, owners, issues)
                    if tbl == "relations":
                        sp07d_validate.check_relation(row, merged)
                except (KeyError, TypeError, ValueError) as err:
                    raise ValueError(f"{tbl}/{item_id}: {err}") from err
        # Additional SP-08B boundary checks
        check_sp08b_boundaries(merged)
    finally:
        sp07d_validate.SCHEMA = old_schema


def check_sp08b_boundaries(d: dict[str, dict[str, Any]]) -> None:
    """Enforce Research Lead SP-08A non-inference and anti-leakage boundaries."""
    # 1. Zero human_verified claims
    for tbl in ("evidence", "entities", "lineage", "wm_facts", "wg_facts", "relations", "observations"):
        for k, r in d[tbl].items():
            if r.get("review_status") == "human_verified":
                raise ValueError(f"{tbl}/{k}: AI output must not be marked human_verified")

    # 2. Qingkun boundary dike investment (gt 80) must NOT be mixed into Jiangping 744.6 total
    jp_fund = [
        o for o in d["observations"].values()
        if o["entity_id"] == "ENT_POLD_QP_JIANGPING_2000" and o["metric"] == "funding_total"
    ]
    if len(jp_fund) != 1 or jp_fund[0]["value"] != 744.6:
        raise ValueError("Jiangping funding_total must remain exactly 744.6 (separate from 80+ Qingkun dike)")

    # 3. Negative relation tests NEG_08B_01..03 must not be violated in relations
    for rel in d["relations"].values():
        if rel["link_status"] == "explicit":
            if "WM_08B_JP_06" in rel["wm_ids"]:
                raise ValueError("NEG_08B_01 violated: JP_AFTER economic report must not have explicit causal relation")
            if "WG_08B_ZS_02" in rel["wg_ids"] and any(w in ("WM_014", "WM_015") for w in rel["wm_ids"]):
                raise ValueError("NEG_08B_02 violated: Zhoushi township rule must not be linked explicitly to cost panel")
            if "WG_08B_M10_01" in rel["wg_ids"] and rel["relation_type"] == "construction_delivery":
                raise ValueError("NEG_08B_03 violated: M10 meeting is discussion only, not construction_delivery")

    # 4. No private drive links in SP-08B delta files
    for p in DELTA_DIR.glob("*.jsonl"):
        txt = p.read_text(encoding="utf-8")
        if "drive.google.com" in txt:
            raise ValueError(f"Private cloud drive URL detected in {p}")


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            clean = {}
            for k in fieldnames:
                v = r.get(k, "")
                if isinstance(v, (list, dict)):
                    clean[k] = json.dumps(v, ensure_ascii=False)
                elif v is None:
                    clean[k] = ""
                else:
                    clean[k] = v
            w.writerow(clean)


def sanitize_locator(source_id: str, uri: str) -> str:
    if "drive.google.com" in (uri or ""):
        return f"registry:{source_id}"
    return uri or f"registry:{source_id}"


def audit_sources(d: dict[str, dict[str, Any]], raw_root: Path | None) -> list[dict[str, Any]]:
    reg_map: dict[str, dict[str, str]] = {}
    if REGISTRY_IDX.exists():
        with REGISTRY_IDX.open("r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                reg_map[row["source_id"]] = row

    rows = []
    for sid, s in sorted(d["sources"].items()):
        expected = s["sha256"]
        disk_status = "skipped_no_raw_path"
        disk_sha = ""
        if s["archive_status"] != "original_archived":
            disk_status = "unarchived_expected_null"
        elif raw_root and raw_root.exists():
            if sid in reg_map:
                fp = raw_root / reg_map[sid]["folder"] / reg_map[sid]["archive_filename"]
                if fp.exists():
                    disk_sha = hashlib.sha256(fp.read_bytes()).hexdigest()
                    if disk_sha != expected:
                        raise ValueError(f"SHA-256 mismatch on disk for {sid}: {disk_sha} != {expected}")
                    disk_status = "matched"
                else:
                    disk_status = "missing_on_disk"
            else:
                disk_status = "unmapped_in_registry"
        rows.append(
            {
                "source_id": sid,
                "title": s["title"],
                "source_family_id": s["source_family_id"],
                "source_type": s["source_type"],
                "document_status": s["document_status"],
                "epistemic_nature": s["epistemic_nature"],
                "archive_status": s["archive_status"],
                "sha256": expected or "",
                "authorized_ref": sanitize_locator(sid, s["locator_uri"]),
                "disk_hash_check": disk_status,
            }
        )
    return rows


def derive_jiangping_timeline(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Event-level dual-track WM/WG/Lineage timeline strictly for Qingpu Jiangping 1999-2000 core chain."""
    order_stages = [
        ("1_PRE", "转型前空间与设防状态", "lineage", "LIN_C01"),
        ("1_PRE", "转型前空间与设防状态", "WM", "WM_C01_BASE"),
        ("1_PRE", "转型前空间与设防状态", "WM", "WM_08B_JP_01"),
        ("2_FLOOD", "1999年梅雨洪涝灾情与应急", "WM", "WM_08B_JP_02"),
        ("2_FLOOD", "1999年梅雨洪涝灾情与应急", "WG", "WG_08B_JP_01"),
        ("2_FLOOD", "1999年梅雨洪涝灾情与应急", "relation", "REL_08B_001"),
        ("3_DECISION", "灾后决策、青昆大堤与联规划", "WM", "WM_08B_JP_03"),
        ("3_DECISION", "灾后决策、青昆大堤与联规划", "WG", "WG_08B_JP_02"),
        ("3_DECISION", "灾后决策、青昆大堤与联规划", "relation", "REL_08B_002"),
        ("3_DECISION", "灾后决策、青昆大堤与联规划", "lineage", "LIN_08B_001"),
        ("3_DECISION", "灾后决策、青昆大堤与联规划", "WG", "WG_08B_JP_03"),
        ("4_DESIGN", "工程设计标准（非实测绩效）", "WM", "WM_08B_JP_04"),
        ("4_DESIGN", "工程设计标准（非实测绩效）", "relation", "REL_08B_003"),
        ("5_CONSTRUCT", "2000年主体建成与三级筹资", "WM", "WM_C01"),
        ("5_CONSTRUCT", "2000年主体建成与三级筹资", "WM", "WM_08B_JP_05"),
        ("5_CONSTRUCT", "2000年主体建成与三级筹资", "WG", "WG_C01"),
        ("5_CONSTRUCT", "2000年主体建成与三级筹资", "relation", "REL_D_009"),
        ("6_GOV", "建后六村管委会设立与规则制定", "WG", "WG_C02"),
        ("6_GOV", "建后六村管委会设立与规则制定", "WG", "WG_C02_RULE"),
        ("6_GOV", "建后六村管委会设立与规则制定", "relation", "REL_D_010"),
        ("7_AFTER", "建后志载农业经济报告（非因果）", "WM", "WM_08B_JP_06"),
    ]
    rows = []
    for stage_code, stage_label, track, rec_id in order_stages:
        if track == "WM":
            r = d["wm_facts"][rec_id]
            stmt = r["statement"]
            status = r["assertion_stage"]
            entity_ref = r["entity_id"]
            task = r["task"]
        elif track == "WG":
            r = d["wg_facts"][rec_id]
            stmt = r["statement"]
            status = r["claim_basis"]
            entity_ref = r["governed_entity_id"]
            task = f"{r['task']}/{r['role']}"
        elif track == "lineage":
            r = d["lineage"][rec_id]
            stmt = r["scope_note"]
            status = r["assertion_status"]
            entity_ref = f"{','.join(r['from_entity_ids'])} -> {','.join(r['to_entity_ids'])}"
            task = r["relation_type"]
        else:
            r = d["relations"][rec_id]
            stmt = r["rationale"]
            status = f"{r['link_status']}:{r['realization_status']}"
            entity_ref = f"{','.join(r['wg_ids'])} -> {','.join(r['wm_ids'])}"
            task = r["relation_type"]
        evs = r["evidence_ids"]
        fams = sorted({d["sources"][d["evidence"][e]["source_id"]]["source_family_id"] for e in evs})
        rows.append(
            {
                "stage_code": stage_code,
                "stage_label": stage_label,
                "track": track,
                "record_id": rec_id,
                "entity_or_link": entity_ref,
                "task_or_type": task,
                "time_raw": r["time"]["raw"],
                "time_start": r["time"]["start"] or "",
                "time_end": r["time"]["end"] or "",
                "status": status,
                "statement": stmt,
                "scope_note": r["scope_note"],
                "evidence_ids": evs,
                "source_families": fams,
                "review_status": r["review_status"],
            }
        )
    # Explicit post-2000 evidence-stop row
    rows.append(
        {
            "stage_code": "8_MISSING_POST2000",
            "stage_label": "2001年后运行调度/分账/洪涝（实证缺失停止线）",
            "track": "gap_audit",
            "record_id": "ISS_08B_01",
            "entity_or_link": "ENT_POLD_QP_JIANGPING_2000",
            "task_or_type": "operation_and_cost_sharing_missing",
            "time_raw": "2001年及以后",
            "time_start": "2001",
            "time_end": "",
            "status": "evidence_missing",
            "statement": "本地归档与一轮定向政务检索均未取得江平圩2000年建成后实际运行日志、费用分摊底账或后续分圩洪涝实况；禁止将2022未归档M03或2023规划面积自动拼接为历史连续性。",
            "scope_note": "待取《青浦水务志（2001—2020）》原件或白鹤镇基层台账。",
            "evidence_ids": ["EV_C01"],
            "source_families": ["FAM_QINGPU_WATER_GAZETTEER"],
            "review_status": "agent_checked",
        }
    )
    return rows


def derive_shengxi_events_funding(d: dict[str, dict[str, Any]], funds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Combine Shengxi engineering trajectory (1958-1999), 1976 4-source funding, Jiangping 2000 share contrast, and agency evolution."""
    rows = []
    # Engineering & organization milestones
    milestones = [
        ("shengpu_shengxi", "1958–1960", "engineering_baseline", "WM_08B_SX_01", "108 kW / 1.7 m³/s / 志载抗雨约50mm", "OBS_08B_SX_001;OBS_08B_SX_002", "早期两站口径，禁算改善倍数"),
        ("shengpu_shengxi", "1962–1999", "township_agency_evolution", "WG_08B_SX_01", "1962企管→1964全民县社双重→1971下放→1982分电→1999共31人(定编13人)", "OBS_08B_SX_STAFF", "镇级机构背景(bounded_scope)，不下推单站运行权"),
        ("shengpu_shengxi", "1976年春", "nested_project_upgrade", "WM_007", "北部4大队5000亩综合治理：3机房300kW/6.46m³/s、日抗雨181mm、21.4万工日、35.66万元", "OBS_SX_002;OBS_SX_007;OBS_SX_008;OBS_SX_009", "局部项目口径≠全圩11217亩；中心河2.32 vs 3.23km双存(ISS_004)"),
        ("shengpu_shengxi", "1985–1987", "full_polder_upgrade", "WM_08B_SX_02", "全圩8座机房510kW / 8.84 m³/s / 志载日抗雨约210mm", "OBS_08B_SX_003;OBS_08B_SX_004", "全圩1987断面，志载标准非实测"),
        ("shengpu_shengxi", "1999断面", "station_ownership_snapshot", "WM_010", "全站8座(2国6集，逐站513kW/10.49m³/s vs 表2-3-1汇总511/10.04)；含排在用5座(1国4集)", "OBS_08B_SX_B38_KW;OBS_08B_SX_B38_FL", "保留513 vs 511kW冲突(ISS_005)；产权不推运行权"),
    ]
    for case_id, period, category, fid, summary, oids, caveat in milestones:
        frec = d["wm_facts"].get(fid) or d["wg_facts"][fid]
        rows.append(
            {
                "record_group": "milestone",
                "case_id": case_id,
                "period": period,
                "category": category,
                "fact_id": fid,
                "label": summary,
                "amount_or_share": "",
                "unit": "",
                "total_ref": "",
                "share_pct": "",
                "obs_ids": oids,
                "evidence_ids": frec["evidence_ids"],
                "caveat": caveat,
            }
        )
    # Funding breakdown rows directly from analysis_b.quantitative() (Shengxi 1976 + Jiangping 2000 contrast)
    part_names = {
        "funding_county_subsidy": "胜西1976·县补助",
        "funding_commune_brigade": "胜西1976·社队投资",
        "funding_production_team": "胜西1976·生产队集资",
        "funding_member_self_raised": "胜西1976·社员自筹",
        "市": "江平2000·市投资比例",
        "县": "江平2000·县投资比例",
        "镇": "江平2000·镇自筹比例",
    }
    for fr in funds:
        cid = "shengpu_shengxi" if fr["entity"] == "ENT_PROJ_SX_NORTH_1976" else "qingpu_jiangping_modern"
        rows.append(
            {
                "record_group": "funding_structure",
                "case_id": cid,
                "period": fr["time"]["raw"],
                "category": fr["part"],
                "fact_id": ";".join(fr["facts"]),
                "label": part_names.get(fr["part"], fr["part"]),
                "amount_or_share": fr["value"],
                "unit": fr["unit"],
                "total_ref": f"{fr['total']} {fr['total_unit']}",
                "share_pct": str(fr["share_pct"]),
                "obs_ids": ";".join(fr["obs_ids"]),
                "evidence_ids": fr["evidence_ids"],
                "caveat": "建设期名义投资分项（不推日常运维或调度权；江平仅记原报比例不反推实付；青昆大堤80余万单列不混加）",
            }
        )
    return rows


def derive_contemporary_mechanisms(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Independent contemporary mechanism contrast separated strictly by realization_status."""
    items = [
        ("M10", "吴江主城区运西大包围", "REL_08B_006", "EV_08B_M10_01", "现实问题触发协同讨论", "reported_action", "台风“竹节草”复盘后区水务局召集区镇、村社与专家共议闸站调度与排涝布局短板", "仅证明议程讨论与研究部署；不证明方案已实施或见效，不拼接历史谱系"),
        ("M05", "上海市一/二级圩区（导则范围）", "REL_D_015", "EV_C05", "上位试行技术规范", "prescribed", "规定“一圩一方案”、服从水利片统一调度（限排/超蓄/预降）及非排涝期开闸活水畅流；引2022报告304圩中137边界一致", "推荐性指导文件非实际执行；明示仅覆盖一/二级圩，江平当代分级及人字三级圩待补证"),
        ("C1_2022", "无锡锡北春风村龙潭浜圩", "REL_D_016", "EV_C07", "镇级年度应急预案", "prescribed", "明确24小时度汛目标、村级首长负责制（党总支书记+灌区主任）及按警报/镇防指指令提前预降水位", "年度预案制度规定，缺2022汛期实际调度日志；与M12龙潭浜河道生态计划不可默认同界"),
        ("M04", "上海市规划圩区（2023—2035）", "REL_D_014", "EV_C04", "中长期市级规划", "planned", "规划乡镇政府总体负责、水务站专项管理、推行政府购买服务“管养分离”、河长制与数字孪生管控", "规划目标与职责框架，不证明具体单圩已落实；与M05现状圩总数302 vs 304存断面差(ISS_011)"),
        ("X03", "苏州工业园区B标（含胜浦街道镇区圩8站）", "REL_D_011", "EV_C06", "已签约未履行采购合同", "contracted", "2026-12-17签约公开招标购买2027–2028运维服务，整标1381.87万元覆盖33处设施（水环境23+防洪排涝2+胜浦圩8）", "未来服务期合同约定而非已履行绩效；金额为整标不可拆算胜浦单圩；胜浦镇区圩≠历史胜西联圩"),
    ]
    rows = []
    for sid, obj, rel_id, ev_id, mech_type, real_status, arrangement, boundary in items:
        s = d["sources"][sid]
        rel = d["relations"][rel_id]
        rows.append(
            {
                "source_id": sid,
                "archive_status": s["archive_status"],
                "source_sha256": s["sha256"] or "",
                "contemporary_object": obj,
                "mechanism_category": mech_type,
                "relation_id": rel_id,
                "link_status": rel["link_status"],
                "realization_status": real_status,
                "time_raw": rel["time"]["raw"],
                "observed_arrangement": arrangement,
                "evidence_ids": [ev_id],
                "boundary_and_non_extrapolation": boundary,
                "review_status": rel["review_status"],
            }
        )
    return rows


def derive_fit_assessment_matrix(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Proposition–Data–Judgement–Limit matrix across the 4 dimensions mandated in SP-08A §3."""
    specs = [
        # 1. Coordination
        (
            "FIT_01", "historical_core", "qingpu_jiangping_modern", "coordination",
            "跨村联并扩大水力控制单元后，是否伴随跨村共同协调主体与费用/规则分摊安排？",
            "ENT_POLD_QP_JIANGPING_2000", "1999–2000年",
            ["REL_08B_003", "REL_D_010"], ["EV_08B_JP_01", "EV_08B_JP_03", "EV_C01"],
            "1999梅雨受淹后由赵屯镇与县水利局协作规划；2000年联并6村建成后设立受益村干部组成的圩区管委会，明确制定水闸运行规则、落实管理人员及排涝费用/报酬分摊原则。",
            "supported", "reported_action",
            "仅支持「工程联并与跨村协调组织设立共同发生」；2001年后实际调度、费用分账与后续洪涝效果因证据缺失(ISS_08B_01)判为indeterminate；且全链属单一志书来源家族(ISS_08B_04)。",
        ),
        (
            "FIT_02", "contemporary_contrast", "wujiang_yunxi_modern", "coordination",
            "当代城市大包围圩区在经历极端台风检验后，是否形成跨层级（区局—区镇—村社—专家）问题反馈与协同商议机制？",
            "ENT_POLD_WJ_YUNXI_2025", "2025-08-13",
            ["REL_08B_006"], ["EV_08B_M10_01"],
            "台风“竹节草”复盘后，吴江区水务局召集区镇（街道）、村（社区）书记及历任规划建设专家围绕堤防闸站运行调度、排涝与布局问题开展座谈研判。",
            "supported", "reported_action",
            "仅支持「现实问题触发跨层级协同讨论议程」；后续调整方案是否落地及防涝效果完全未知(indeterminate)，严禁拼接历史圩区谱系(NEG_08B_03)。",
        ),
        # 2. Resource Organization
        (
            "FIT_03", "historical_core", "shengpu_shengxi", "resource_organization",
            "大规模局部圩区工程改造是否配套清晰的多来源建设筹资与劳力动员组织？",
            "ENT_PROJ_SX_NORTH_1976", "1976年春",
            ["REL_D_005"], ["EV_H07"],
            "胜西北部4大队5000亩吨粮方项目形成35.66万元闭合筹资（县补助31.44%、社队22.29%、生产队集资32.25%、社员自筹14.02%）并投入21.4万工日；对照江平2000年744.6万元按市50%/县30%/镇20%分担(REL_D_009)。",
            "supported", "reported_action",
            "仅支持建设期多源筹资闭环；不能由建设筹资推断建成后的日常运维经费、调度权或全圩11217亩覆盖(NEG_002)；胜西中心河2.32 vs 3.23km(ISS_004)与青昆大堤80余万单列保留。",
        ),
        (
            "FIT_04", "historical_core", "kunshan_zhoushi", "resource_organization",
            "联圩尺度排涝与单站尺度灌溉是否呈现功能—产权—核算尺度的分化配置？",
            "ENT_POLD_ZS_GL;ENT_POLD_ZS_MJ", "1989–1999年",
            ["REL_D_007", "REL_D_008", "REL_D_017"], ["EV_H11", "EV_H12", "EV_H13", "EV_08B_ZS_02"],
            "1999同口径含排在用站：更楼国营6/集体1、庙泾国营8/集体0（庙泾6集体站全为纯单灌），对比胜西1国/4集；1989–1999面板显示排涝作业成本按联圩核算、灌溉成本按单站核算，1996–99两站名义灌溉成本重合(19.30→25.00元/亩)。",
            "mixed", "not_applicable",
            "支持「产权配置与核算尺度按排涝/灌溉功能分化」；但名义成本不等同农民实缴统一水费或运行效率，不可断言镇级经费/五定奖赔制度因果决定成本变动(NEG_08B_02)，且p.184与p.183灌面口径冲突保留(ISS_08B_02)。",
        ),
        (
            "FIT_05", "historical_auxiliary", "xietang_sangtian", "resource_organization",
            "辅助反例：多层级资源投入是否必然带来工程治理成效？",
            "ENT_POLD_ST", "1960年代",
            ["REL_D_002"], ["EV_H03"],
            "X01:B20记载1960年代县、社两级多次投入人力、物力、财力整治桑田圩，但志载“效果甚微”；直至1976年县拨款再改造。",
            "indeterminate", "reported_action",
            "作为「投入并不自动保证结果」的边界反例；因缺乏60年代投入细账、目标水位阈值与水文实测，无法归因特定治理失败原因；另1950斜塘规则因1959划界禁下推桑田(NEG_020)，北大荒站产权保持unknown(NEG_001)。",
        ),
        # 3. Operational Responsibility
        (
            "FIT_06", "historical_core", "shengpu_shengxi;kunshan_zhoushi", "operational_responsibility",
            "乡镇水务专管机构与管理规章是否能确证微观单圩/单站（含集体产权站）的实际日常运行与调度责任？",
            "ENT_ADMIN_SP_TOWN;ENT_ADMIN_ZS_TOWN", "1960–1999年",
            ["REL_D_012", "REL_D_013", "REL_08B_004", "REL_08B_005"], ["EV_H10", "EV_H14", "EV_08B_SX_02", "EV_08B_ZS_02"],
            "胜浦机水站与周市水利站均历经1960s初建→1964全民县社双重领导→后续改制，并形成镇级岁修包干与1980后“五定奖赔制”年度合同规章（均属bounded_scope）。",
            "indeterminate", "prescribed",
            "仅可证镇域机构存在与上位规章覆盖；因缺逐站承包合同、集体站覆盖确认与启泵运行日志，对具体单圩/集体站实际运行权责必须保持indeterminate(NEG_003)。",
        ),
        (
            "FIT_07", "contemporary_contrast", "xibei_longtanbang_modern", "operational_responsibility",
            "当代镇级防汛预案是否在具名圩区层面明确运行触发条件与村级责任人？",
            "ENT_POLD_XB_LONGTANBANG", "2022年度",
            ["REL_D_016"], ["EV_C07"],
            "锡北镇2022防汛预案明确春风村龙潭浜圩24小时安全度汛目标、村党总支书记与灌区主任首长负责制及依警报和镇防指指令预降水位。",
            "supported", "prescribed",
            "仅支持「正式预案规则层面之职责与触发条件配置」(prescribed)；缺乏2022汛期实际启泵/预降执行日志，故实际履行仍为indeterminate。",
        ),
        # 4. Multi-objective & Multi-scale Coordination
        (
            "FIT_08", "contemporary_contrast", "qingpu_jiangping_modern", "multi_objective_multiscale",
            "当代市级技术规范是否针对“圩区—水利片”多尺度调度及“防洪除涝—活水畅流”多目标提出明确规则边界？",
            "ENT_SH_REGION", "2023-05起试行",
            ["REL_D_014", "REL_D_015"], ["EV_C04", "EV_C05"],
            "M05要求一/二级圩区实行“一圩一方案”、服从水利片统一调度（控排/超蓄/预降）并在非排涝期安全开闸活水畅流；引2022报告全市304现状圩中137个与规划边界一致。",
            "supported", "prescribed",
            "仅支持规范层协调框架(prescribed)；明示不自动覆盖三级圩（人字三级圩属条件排除NEG_022），且对江平当代适用仍为candidate(REL_D_015)，不得将规划面积7.82km²与历史746.93ha视为同界。",
        ),
        (
            "FIT_09", "contemporary_contrast", "sip_modern_substitute", "multi_objective_multiscale",
            "当代城市化圩区市场化购买服务合同是否将防洪排涝与水环境养护纳入同一运维责任包？",
            "ENT_PROJECT_LOT_B", "2027-01-01至2028-12-31",
            ["REL_D_011"], ["EV_C06"],
            "苏州工业园区生态环境局与苏州城投基础设施发展有限公司签约2027–2028年B标（1381.87万元），一并纳入水环境东线23座、防洪排涝泵站2座及胜浦街道镇区圩8座闸泵站。",
            "supported", "contracted",
            "仅支持「已签合同约定的多目标运维范围」(contracted)；服务期尚未开始，履约质量与防汛/水环境目标冲突处置均属indeterminate；合同额为整标33处合计，且胜浦镇区圩不可与历史胜西联圩强连。",
        ),
    ]
    rows = []
    for (
        aid, role_group, case_id, dim, prop, ent_ref, time_s, rel_ids, ev_ids,
        obs_arr, judge, real_st, limit_note
    ) in specs:
        for rid in rel_ids:
            if rid not in d["relations"]:
                raise ValueError(f"Assessment {aid} references missing relation {rid}")
        for eid in ev_ids:
            if eid not in d["evidence"]:
                raise ValueError(f"Assessment {aid} references missing evidence {eid}")
        rows.append(
            {
                "assessment_id": aid,
                "case_role": role_group,
                "case_id": case_id,
                "dimension": dim,
                "proposition": prop,
                "entity_scope": ent_ref,
                "time_scope": time_s,
                "relation_ids": rel_ids,
                "evidence_ids": ev_ids,
                "observed_arrangement": obs_arr,
                "judgement": judge,
                "realization_status": real_st,
                "limitations_and_non_claims": limit_note,
                "reviewer_status": "unreviewed",
            }
        )
    return rows


def collect_conflicts_and_limits() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for origin, ipath in [("SP-07D-A", A_DIR / "issues.csv"), ("SP-08B", CORE_DIR / "issues_sp08b.csv")]:
        with ipath.open("r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                rows.append(
                    {
                        "origin": origin,
                        "issue_id": r["issue_id"],
                        "category": r["category"],
                        "severity": r["severity"],
                        "case_id": r["case_id"],
                        "summary": r["summary"],
                        "evidence_ids": r["evidence_ids"],
                        "handling": r.get("handling_in_sp08b") or r.get("handling_in_pilot", ""),
                        "action_needed": r["action_needed"],
                    }
                )
    return rows


def run_pipeline(raw_root: Path | None = None, render_charts: bool = True) -> dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    merged, delta_keys = load_merged_dataset()
    validate_merged(merged)

    # Core v0.2 recomputations over merged dataset
    station_rows = analysis_b.stations(merged)
    panel_rows, fund_rows = analysis_b.quantitative(merged)

    # Derive SP-08B tables
    jp_timeline = derive_jiangping_timeline(merged)
    sx_funding = derive_shengxi_events_funding(merged, fund_rows)
    contemp = derive_contemporary_mechanisms(merged)
    fit_matrix = derive_fit_assessment_matrix(merged)
    conflicts = collect_conflicts_and_limits()
    src_audit = audit_sources(merged, raw_root)

    write_csv(
        OUT_DIR / "jiangping_timeline_lineage.csv",
        [
            "stage_code", "stage_label", "track", "record_id", "entity_or_link",
            "task_or_type", "time_raw", "time_start", "time_end", "status",
            "statement", "scope_note", "evidence_ids", "source_families", "review_status",
        ],
        jp_timeline,
    )
    write_csv(
        OUT_DIR / "shengxi_events_funding.csv",
        [
            "record_group", "case_id", "period", "category", "fact_id", "label",
            "amount_or_share", "unit", "total_ref", "share_pct", "obs_ids",
            "evidence_ids", "caveat",
        ],
        sx_funding,
    )
    write_csv(
        OUT_DIR / "zhoushi_stations_comparison.csv",
        list(station_rows[0].keys()),
        station_rows,
    )
    panel_fields = ["account", "metric", "unit", "scope", "basis", "price", "currency", "review"]
    for yr in range(1989, 2000):
        panel_fields.extend([str(yr), f"{yr}_ref"])
    write_csv(OUT_DIR / "zhoushi_cost_panel.csv", panel_fields, panel_rows)
    write_csv(
        OUT_DIR / "contemporary_mechanisms.csv",
        [
            "source_id", "archive_status", "source_sha256", "contemporary_object",
            "mechanism_category", "relation_id", "link_status", "realization_status",
            "time_raw", "observed_arrangement", "evidence_ids",
            "boundary_and_non_extrapolation", "review_status",
        ],
        contemp,
    )
    write_csv(
        OUT_DIR / "fit_assessment_matrix.csv",
        [
            "assessment_id", "case_role", "case_id", "dimension", "proposition",
            "entity_scope", "time_scope", "relation_ids", "evidence_ids",
            "observed_arrangement", "judgement", "realization_status",
            "limitations_and_non_claims", "reviewer_status",
        ],
        fit_matrix,
    )
    write_csv(
        OUT_DIR / "conflicts_and_limits.csv",
        ["origin", "issue_id", "category", "severity", "case_id", "summary", "evidence_ids", "handling", "action_needed"],
        conflicts,
    )
    write_csv(
        OUT_DIR / "source_audit_sp08b.csv",
        [
            "source_id", "title", "source_family_id", "source_type", "document_status",
            "epistemic_nature", "archive_status", "sha256", "authorized_ref", "disk_hash_check",
        ],
        src_audit,
    )

    summary = {
        "base_counts": {t: len(merged[t]) - len(delta_keys[t]) for t, _ in TABLES},
        "delta_counts": {t: len(delta_keys[t]) for t, _ in TABLES},
        "merged_counts": {t: len(merged[t]) for t, _ in TABLES},
        "stations_1999_drainage": [
            {
                "scope": r["scope"],
                "label": r["label"],
                "active": r["active"],
                "state_owned": r["state_owned"],
                "collective": r["collective"],
                "kw_if_complete": r["kw_if_complete"],
            }
            for r in station_rows
            if r["sample"] == "drainage"
        ],
        "shengxi_1976_funding_total": round(sum(float(r["value"]) for r in fund_rows if r["unit"] == "10k_cny"), 2),
        "jiangping_2000_funding_total": 744.6,
        "qingkun_1999_dike_investment_separate_gt": 80,
        "zhoushi_panel_points": sum(str(y) in r for r in panel_rows for y in range(1989, 2000)),
        "assessments_count": len(fit_matrix),
        "contemporary_contrasts_count": len(contemp),
        "disk_sha256_matched": sum(1 for r in src_audit if r["disk_hash_check"] == "matched"),
        "disk_sha256_mode": "verified_against_raw" if (raw_root and raw_root.exists()) else "skipped_no_raw_path",
    }
    (OUT_DIR / "sp08b_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    if render_charts:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import render_figures  # noqa: E402

        render_figures.render_all(OUT_DIR)

    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SP-08B core empirical production & validation.")
    parser.add_argument("--raw", default=os.environ.get("TAIHU_RAW"), help="Optional read-only path to SP-07 raw archive.")
    parser.add_argument("--no-figures", action="store_true", help="Skip figure rendering.")
    args = parser.parse_args()
    raw_root = Path(args.raw) if args.raw else None
    summary = run_pipeline(raw_root=raw_root, render_charts=not args.no_figures)
    print("=== SP-08B Core Empirical Production Summary ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
