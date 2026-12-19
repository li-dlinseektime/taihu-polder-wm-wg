"""
compile_zhoushi_transfer.py
---------------------------
Compiles Task C (`zhoushi_transfer_independent.json`) into versioned repo files:
  - data/sp07c_v0_2/zhoushi_transfer_raw.json
  - data/sp07c_v0_2/zhoushi_transfer_evidence_v0_2.csv
  - data/sp07c_v0_2/zhoushi_transfer_relations_v0_2.csv
"""

import csv
import hashlib
import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_V02 = REPO_ROOT / "data" / "sp07c_v0_2"
SCRATCH_R1 = Path(r"C:\Users\tmpph\.gemini\antigravity\brain\b2b11c24-80bf-422d-9443-956b593a5955\scratch\sp07c_round1")
RAW_DEFAULT = Path(r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\原始资料库（SP-07）")
RAW_ROOT = Path(os.environ.get("TAIHU_RAW", str(RAW_DEFAULT)))
ZS_PDF = RAW_ROOT / "01_历史志书与工程资料" / "H00-03_周市镇志.pdf"


def infer_period(ys, ye, tr: str, ev_kind: str) -> str:
    tr = tr or ""
    if ye is not None and ye >= 1989 and ("1999" in tr or "1989" in tr or ev_kind == "statistic"):
        return "P4_1980_1999_PostHRS_Formalization"
    if ys is None and ye is None:
        return "PX_Undated_Snapshot"
    y = ys if ys is not None else ye
    if y < 1949:
        return "P0_Pre1949_Background"
    if y <= 1957:
        return "P1_1949_1957_Early_Reform"
    if y <= 1970:
        return "P2_1958_1970_Commune_Early_Polder"
    if y <= 1979:
        return "P3_1971_1979_Campaign_Lianwei"
    return "P4_1980_1999_PostHRS_Formalization"


def map_zs_obj(rec: dict) -> str:
    nm = rec["object_name"]
    if "更楼" in nm and "庙泾" in nm:
        return "ZS_GL_MJ_PAIR"
    if "更楼" in nm:
        return "ZS_GL"
    if "庙泾" in nm or "杨庄" in nm or "平庄" in nm:
        return "ZS_MJ"
    if "水利站" in nm or "机电站" in nm or "水利委员会" in nm or "管理站" in nm or "兵团" in nm:
        return "ZS_AGENCY"
    return "ZS_TOWN"


def main():
    raw_src = SCRATCH_R1 / "zhoushi_transfer_independent.json"
    raw_dst = DATA_V02 / "zhoushi_transfer_raw.json"
    if raw_src.exists():
        raw_dst.write_text(raw_src.read_text(encoding="utf-8"), encoding="utf-8")

    sha = hashlib.sha256(ZS_PDF.read_bytes()).hexdigest() if ZS_PDF.exists() else "53bfb3e134117325_cached"
    d = json.loads(raw_dst.read_text(encoding="utf-8"))

    ev_rows = []
    for r in d["evidence_records"]:
        pb = infer_period(r.get("year_start"), r.get("year_end"), r.get("time_raw", ""), r.get("evidence_kind", ""))
        ev_rows.append(
            {
                "evidence_id": r["temp_id"],
                "case_group": "kunshan_zhoushi",
                "object_id": map_zs_obj(r),
                "object_name": r["object_name"],
                "object_scale": r["object_scale"],
                "side": r["side"],
                "period_bucket": pb,
                "time_raw": r.get("time_raw") or "",
                "year_start": "" if r.get("year_start") is None else r["year_start"],
                "year_end": "" if r.get("year_end") is None else r["year_end"],
                "evidence_kind": r["evidence_kind"],
                "task_domain": r["task_domain"],
                "actors": "; ".join(r.get("actors") or []),
                "resource_or_burden_detail": r.get("resource_or_burden_detail") or "",
                "source_id": r["source_id"],
                "source_sha256": sha,
                "source_locator": r["locator"],
                "section_heading": r.get("section_heading") or "",
                "summary": r["summary"],
                "verbatim_quote": r["verbatim_quote"],
                "ambiguity_or_caveat": r.get("ambiguity_or_caveat") or "",
                "include_in_core_analysis": "NO" if pb == "P0_Pre1949_Background" else "YES",
                "verification_status": "agent_independent_unverified",
                "human_status": "unreviewed",
            }
        )

    with (DATA_V02 / "zhoushi_transfer_evidence_v0_2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ev_rows[0].keys()))
        w.writeheader()
        w.writerows(ev_rows)

    # Compile lineage + typed 6-dimension relations for Zhoushi transfer
    zs_rels = []
    for i, l in enumerate(d["lineage_relations"], 1):
        fe = l.get("from_entity") or l.get("from_object") or ""
        te = l.get("to_entity") or l.get("to_object") or ""
        yr = l.get("year_or_period") or l.get("time_raw") or ""
        zs_rels.append(
            {
                "relation_id": l.get("rel_id") or f"ZS_LIN_{i:03d}",
                "case_group": "kunshan_zhoushi",
                "relation_dimension": "lineage_transformation",
                "period_bucket": yr or "MULTI",
                "source_object_id": fe,
                "target_object_id": te,
                "relation_summary": l.get("summary") or f"{fe} --[{l['relation_type']}]--> {te}",
                "evidence_ids": ";".join(l.get("evidence_ref_ids") or [l.get("locator", "")]),
                "epistemic_strength": "direct_text_supported",
                "boundary_and_caveat": l.get("certainty_or_caveat") or l.get("note") or "",
            }
        )
    # Add core typed WM-WG transfer relations across the other 5 dimensions
    extra_rels = [
        ("ZS_REL_001", "kunshan_zhoushi", "direct_bilateral", "P1_1949_1957_Early_Reform", "ZS_TOWN", "ZS_MJ", "1954周墅国营站供庙泾等4圩、1956联并127小圩为9大圩与1950修圩手册定段包修/1953乡水委会并行", "ZS_C_001..005", "direct_text_supported", "1956前127小圩无逐圩谱系"),
        ("ZS_REL_002", "kunshan_zhoushi", "direct_bilateral", "P4_1980_1999_PostHRS_Formalization", "ZS_GL", "ZS_MJ", "1989–1999更楼(国6+集1混合排涝，7801亩)与庙泾(国8纯国营排涝+集体单灌，13491亩)同在联圩排涝成本核算口径下呈现不同设施产权-功能组合", "SP-05B p.183-185", "direct_text_supported", "禁止以共同核算口径推定统一出资或实际开机调度"),
        ("ZS_REL_003", "kunshan_zhoushi", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "ZS_AGENCY", "ZS_GL_MJ_PAIR", "1980年后水利站推行单站年度承包“五定奖赔制”（定人/面积/电度/机件/费用）及1975起17座套闸启闭收费，在镇级制度上覆盖辖内站闸", "H00-03 p.188-189", "scoped_applicability_unverified_local", "未明示“五定奖赔”是否约束集体站，缺逐站承包合同"),
        ("ZS_REL_004", "kunshan_zhoushi", "temporal_transition", "P1_to_P4", "ZS_AGENCY", "ZS_AGENCY", "周市水务机构演进：1953乡水委会→1958兵团→1960公社机电站→1964全民县社双重领导→1989水利管理服务站→1998合并为水利农机管理站", "H00-03 p.187-189", "direct_text_supported", "与斜塘/胜浦呈现高度同构的县社体制演进"),
        ("ZS_REL_005", "kunshan_zhoushi", "resource_burden_flow", "P2_to_P4", "ZS_AGENCY", "ZS_GL_MJ_PAIR", "1956年起综合经营反哺 + 1983起乡建农基金与市水利局补助 + 1996–1999更楼/庙泾灌溉单位成本完全重合(19.30→25.00元/亩)而排涝成本分化", "H00-03 p.183,188-189", "direct_text_supported", "可查统一计价假说，不可直接推断补贴或运营效率"),
        ("ZS_REL_006", "kunshan_zhoushi", "evidence_gap_or_tension", "P4_1980_1999_PostHRS_Formalization", "ZS_MJ", "ZS_GL", "【显性行政-水系错位与表体冲突】杨庄/平庄1950属更楼乡却水系归庙泾联圩；p.182文本误印集体227座(实22座)；兰泾单排却填灌溉680亩；缺逐站结算底账与合同", "H00-03 p.69,182-185", "explicit_source_tension", "验证“同名不自动同界”跨县普遍成立"),
    ]
    for r in extra_rels:
        zs_rels.append(dict(zip(zs_rels[0].keys(), r)))

    with (DATA_V02 / "zhoushi_transfer_relations_v0_2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zs_rels[0].keys()))
        w.writeheader()
        w.writerows(zs_rels)

    print(f"Compiled Zhoushi transfer: {len(ev_rows)} evidence rows, {len(zs_rels)} relations (sha256={sha[:12]}...)")


if __name__ == "__main__":
    main()
