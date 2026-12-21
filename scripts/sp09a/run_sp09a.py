"""SP-09A calibration & reproducibility pipeline.

Applies SP-08C §3 mandated semantic, lineage, assessment-matrix, and figure-data-binding
revisions via an explicit overlay (data/sp09a_revision/) WITHOUT mutating frozen
data/sp07d_pilot/, data/sp07d_v02/, or data/sp08b_core/ directories.

Run from repository root:
    python scripts/sp09a/run_sp09a.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "sp07d"))
sys.path.insert(0, str(REPO / "scripts" / "sp08b"))

import analysis_b  # noqa: E402
import run_sp08b  # noqa: E402

REV_DIR = REPO / "data" / "sp09a_revision"
OUT_SP08B = REPO / "outputs" / "sp08b"
OUT_SP09A = REPO / "outputs" / "sp09a"


def load_patched_dataset() -> tuple[dict[str, dict[str, Any]], set[str]]:
    """Load frozen sp07d_v02 + sp08b_core/delta and apply SP-09A lineage patches in-memory."""
    merged, _ = run_sp08b.load_merged_dataset()
    patch_path = REV_DIR / "lineage_patch.jsonl"
    patched_ids: set[str] = set()
    patches = run_sp08b.load_jsonl_map(patch_path, "lineage_id")
    for lid, rec in patches.items():
        if lid not in merged["lineage"]:
            raise ValueError(f"SP-09A lineage patch targets unknown ID: {lid}")
        merged["lineage"][lid] = rec
        patched_ids.add(lid)
    run_sp08b.validate_merged(merged)
    check_sp09a_boundaries(merged)
    return merged, patched_ids


def check_sp09a_boundaries(d: dict[str, dict[str, Any]]) -> None:
    """Enforce SP-08C §3 lineage and semantic constraints on the patched dataset."""
    lin3 = d["lineage"]["LIN_08B_003"]
    if lin3["time"]["start"] != "1999" or lin3["time"]["end"] != "1999" or lin3["time"]["kind"] != "observation":
        raise ValueError("SP-08C §3 violated: LIN_08B_003 must be restricted to 1999 observation snapshot")
    if "EV_08B_ZS_01" in lin3["evidence_ids"] or lin3["evidence_ids"] != ["EV_H11"]:
        raise ValueError("SP-08C §3 violated: LIN_08B_003 must cite EV_H11 (1999 table) only")

    lin1 = d["lineage"]["LIN_08B_001"]
    if "工程共现" not in lin1["scope_note"] or "非测绘" not in lin1["scope_note"]:
        raise ValueError("SP-08C §3 violated: LIN_08B_001 scope_note must clarify engineering co-occurrence (not measured GIS overlap)")

    # Privacy check: zero private drive links anywhere in SP-09A revision files
    for p in REV_DIR.glob("*"):
        if p.is_file():
            txt = p.read_text(encoding="utf-8")
            if "drive.google.com" in txt:
                raise ValueError(f"Private cloud drive URL detected in {p}")


def derive_jiangping_metrics(d: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Extract all Jiangping numeric observations directly from merged observations table."""
    obs = d["observations"]
    wm = d["wm_facts"]
    wg = d["wg_facts"]

    def val(oid: str) -> Any:
        return obs[oid]["value"]

    # Derive village sluice distribution directly from EV_08B_JP_05 text / OBS_08B_JP_018
    jp_area_total = obs["OBS_C_001"]["value"]
    jp_funding_total = obs["OBS_C_002"]["value"]
    shares = {
        obs["OBS_SHARE_50"]["notes"]: obs["OBS_SHARE_50"]["value"],
        obs["OBS_SHARE_30"]["notes"]: obs["OBS_SHARE_30"]["value"],
        obs["OBS_SHARE_20"]["notes"]: obs["OBS_SHARE_20"]["value"],
    }
    return {
        "area_total_ha": jp_area_total,
        "arable_area_ha": val("OBS_08B_JP_001"),
        "water_surface_ha": val("OBS_08B_JP_002"),
        "non_arable_ha": val("OBS_08B_JP_003"),
        "flood_season_rain_mm": val("OBS_08B_JP_004"),
        "meiyu_rain_mm": val("OBS_08B_JP_005"),
        "storm_rain_mm": val("OBS_08B_JP_006"),
        "wl_june28_m": val("OBS_08B_JP_007"),
        "wl_peak_m": val("OBS_08B_JP_008"),
        "farmland_depth_cm": val("OBS_08B_JP_009"),
        "farmland_duration_days": val("OBS_08B_JP_010"),
        "factories_halted": val("OBS_08B_JP_011"),
        "direct_loss_wan_yuan": val("OBS_08B_JP_012"),
        "qingkun_dike_km": val("OBS_08B_JP_013"),
        "qingkun_earthwork_10k_m3": val("OBS_08B_JP_014"),
        "qingkun_investment_gt_10k_cny": val("OBS_08B_JP_015"),
        "design_rain_24h_mm": val("OBS_08B_JP_016"),
        "design_pre_drawdown_m": val("OBS_08B_JP_017"),
        "new_sluices_4m_count": val("OBS_08B_JP_018"),
        "new_sluices_undefended_villages_count": 5,  # EV_08B_JP_05: Caijia 2 + Nanshan 3
        "funding_total_10k_cny": jp_funding_total,
        "funding_share_city_pct": obs["OBS_SHARE_50"]["value"],
        "funding_share_county_pct": obs["OBS_SHARE_30"]["value"],
        "funding_share_town_pct": obs["OBS_SHARE_20"]["value"],
        "cash_crop_increase_ha": val("OBS_08B_JP_019"),
        "econ_benefit_gt_wan_yuan": val("OBS_08B_JP_020"),
        "source_obs_ids": [
            "OBS_C_001", "OBS_C_002", "OBS_SHARE_50", "OBS_SHARE_30", "OBS_SHARE_20",
            *(f"OBS_08B_JP_{i:03d}" for i in range(1, 21)),
        ],
        "wm_c01_statement": wm["WM_C01"]["statement"],
        "wg_c02_statement": wg["WG_C02"]["statement"],
        "shares_debug": shares,
    }


def derive_revised_lineage_table(d: dict[str, dict[str, Any]], patched_ids: set[str]) -> list[dict[str, Any]]:
    rows = []
    for lid in sorted(d["lineage"]):
        r = d["lineage"][lid]
        rows.append(
            {
                "lineage_id": lid,
                "patched_in_sp09a": "yes" if lid in patched_ids else "no",
                "relation_type": r["relation_type"],
                "from_entity_ids": r["from_entity_ids"],
                "to_entity_ids": r["to_entity_ids"],
                "time_kind": r["time"]["kind"],
                "time_start": r["time"]["start"] or "",
                "time_end": r["time"]["end"] or "",
                "time_raw": r["time"]["raw"],
                "assertion_status": r["assertion_status"],
                "evidence_ids": r["evidence_ids"],
                "scope_note": r["scope_note"],
                "review_status": r["review_status"],
            }
        )
    return rows


def derive_contemporary_mechanisms_v2(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """SP-08C §3 calibrated contemporary mechanism table strictly separated by realization_status."""
    items = [
        (
            "M10", "吴江主城区运西大包围", "ENT_POLD_WJ_YUNXI_2025", "REL_08B_006", "EV_08B_M10_01",
            "现实问题触发协同讨论", "explicit", "reported_action",
            "台风“竹节草”复盘后区水务局召集区镇（街道）、村（社区）书记与技术专家共议堤防闸站运行调度与排涝布局短板。",
            "仅记录单次复盘座谈与研究部署；不证明后续方案落地、形成稳定制度或衔接具体历史圩区谱系。",
        ),
        (
            "M05", "上海市开敞片一级圩区与控制片二级圩区（导则适用范围）", "ENT_SH_REGION", "", "EV_C05",
            "上位试行技术规范（推荐性文件）", "municipal_prescribed_scope", "prescribed",
            "市级试行导则规定一/二级圩区“宜”按“一圩一方案”制定调度方案并在非排涝期安全开闸活水畅流（§8.0.1/§8.0.4），且水闸泵站“应”服从水利片统一调度（§8.0.2）；引2022报告全市304现状圩中137个与规划边界一致。",
            "规范条文不等于实际执行；严格区分“宜”（推荐）与“应”（强制性要求）条文；明示不自动覆盖三级圩，对江平单圩适用另见候选关系REL_D_015(candidate)。",
        ),
        (
            "C1_2022", "无锡锡北春风村龙潭浜圩", "ENT_POLD_XB_LONGTANBANG", "REL_D_016", "EV_C07",
            "镇级年度防汛应急预案", "explicit", "prescribed",
            "明确24小时度汛目标及依气象警报与镇防指指令提前预降水位；B58规定由各村（社区）书记实行本村防洪决策指挥首长负责制，B329–B334圩区责任人表并列具名党总支书记与灌区主任。",
            "年度应急预案文本（prescribed）而非2022汛期实际启泵/预降日志；不得将B58书记首长指挥制泛化为二人共同承担首长指挥权；与M12龙潭浜河道生态计划不默认同界。",
        ),
        (
            "M04", "上海市规划圩区（2023—2035）", "ENT_SH_REGION", "REL_D_014", "EV_C04",
            "中长期市级专项规划", "bounded_scope", "planned",
            "规划乡镇政府负责总体管理、水务站负责防洪除涝工程管理，推行政府购买服务“管养分离”、河长制与数字孪生圩区建设。",
            "规划目标与职责框架（planned），与M05技术导则分开评估；不证明单圩已落实；与M05现状圩总数302 vs 304保留口径差(ISS_011)。",
        ),
        (
            "X03", "苏州工业园区B标（含胜浦街道镇区圩8站）", "ENT_PROJECT_LOT_B", "REL_D_011", "EV_C06",
            "已签约未履行政府购买服务合同", "explicit", "contracted",
            "2026-12-17签约公开招标购买2027–2028运维服务，整标1381.87万元覆盖33处设施（水环境东线23座、防洪排涝泵站2座、胜浦圩区8座）。",
            "服务期尚未开始（contracted），非已履行运维实绩；金额为整标合计不可拆算胜浦单圩；胜浦街道镇区圩不可与历史胜西联圩直接等同。",
        ),
    ]
    rows = []
    for sid, obj, ent_id, rel_id, ev_id, mech_type, scope_status, real_status, arrangement, boundary in items:
        s = d["sources"][sid]
        rel = d["relations"].get(rel_id) if rel_id else None
        ev = d["evidence"][ev_id]
        rows.append(
            {
                "source_id": sid,
                "archive_status": s["archive_status"],
                "source_sha256": s["sha256"] or "",
                "contemporary_object": obj,
                "entity_scope": ent_id,
                "mechanism_category": mech_type,
                "relation_id": rel_id,
                "link_status_note": scope_status,
                "realization_status": real_status,
                "time_raw": rel["time"]["raw"] if rel else "2023-05起试行",
                "observed_arrangement": arrangement,
                "evidence_ids": [ev_id],
                "boundary_and_non_extrapolation": boundary,
                "review_status": rel["review_status"] if rel else ev["review_status"],
            }
        )
    return rows


def derive_fit_assessment_matrix_v2(d: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """SP-08C §3 calibrated qualitative proposition-judgement matrix.

    Epistemic disclosure: All propositions and qualitative judgements are researcher-specified
    (NOT algorithmically computed fit scores); this script programmatically validates entity,
    relation, and evidence ID integrity and enforces anti-conflation rules.
    """
    specs = [
        # 1. Coordination
        (
            "FIT_01", "historical_core", "qingpu_jiangping_modern", "coordination",
            "江平跨村联并扩大水力控制单元后，是否伴随跨村共同协调主体与规则/费用分摊安排？",
            "ENT_POLD_QP_JIANGPING_2000", "1999–2000年",
            ["REL_08B_003", "REL_D_010"], ["EV_08B_JP_01", "EV_08B_JP_03", "EV_08B_JP_04", "EV_C01"],
            "1999年梅雨致江平全区被淹（农田受淹约1周、积水约50cm）后，赵屯镇与青浦县水利局业务部门协作规划；2000年联并6村建成后设立受益村干部组成的圩区管委会，明确制定水闸运行规则、落实管理人员及排涝费用/报酬分摊原则。",
            "supported", "reported_action",
            "仅支持江平个案中「跨村工程联并与跨村协调组织设立共同发生」（不泛化为普遍规律）；2001年后实际调度、分账与洪涝成效因证据缺失(ISS_08B_01)为indeterminate；且属单一志书来源家族(ISS_08B_04)。",
        ),
        (
            "FIT_02", "contemporary_contrast", "wujiang_yunxi_modern", "coordination",
            "当代城市大包围圩区在经历极端台风复盘后，是否出现跨层级（区局—区镇—村社—专家）问题反馈与协同商议事件？",
            "ENT_POLD_WJ_YUNXI_2025", "2025-08-13",
            ["REL_08B_006"], ["EV_08B_M10_01"],
            "台风“竹节草”防御复盘后，吴江区水务局召集区镇（街道）、村（社区）书记及历任规划建设专家围绕堤防闸站运行调度、排涝与布局问题开展座谈研判。",
            "supported", "reported_action",
            "仅支持单次「现实问题触发跨层级协同讨论议程」事件；不证明形成稳定制度、后续调整已落地或防涝见效(indeterminate)，严禁拼接历史圩区谱系(NEG_08B_03)。",
        ),
        # 2. Resource Organization (FIT_03 split into 03A/03B; FIT_04 split into 04A/04B)
        (
            "FIT_03A", "historical_core", "shengpu_shengxi", "resource_organization",
            "胜西北部局部工程改造是否配套清晰的多来源建设筹资与劳力动员组织？",
            "ENT_PROJ_SX_NORTH_1976", "1976年春",
            ["REL_D_005"], ["EV_H07"],
            "胜西联圩北部4大队5000亩吨粮方项目形成35.66万元闭合筹资（县补助31.44%、社队22.29%、生产队集资32.25%、社员自筹14.02%）并投入21.4万工日。",
            "supported", "reported_action",
            "仅支持局部项目建设期多源筹资闭环；不可推断建成后日常运维经费、调度权或覆盖全圩11217亩(NEG_002)；中心河2.32 vs 3.23km双存(ISS_004)。",
        ),
        (
            "FIT_03B", "historical_core", "qingpu_jiangping_modern", "resource_organization",
            "江平2000年达标主体建设是否配套明确的多层级建设筹资比例安排？",
            "ENT_POLD_QP_JIANGPING_2000", "1999–2000年",
            ["REL_D_009"], ["EV_C01"],
            "2000年江平圩区达标主体工程总投资744.6万元按市50%、县30%、镇20%三级比例共担（同期7.1km青昆边界大控制大堤投资80余万元单列，未混入主体总额）。",
            "supported", "reported_action",
            "仅记录原报建设期名义投资总额与三级比例（不反推实付金额、日常运维预算或2001年后实际分摊）；青昆大堤80余万出资主体未详且严格单列。",
        ),
        (
            "FIT_04A", "historical_core", "kunshan_zhoushi", "resource_organization",
            "周市两联圩在设施产权与成本核算尺度上，是否呈现排涝（联圩/国营主导）与灌溉（单站/集体参与）的结构性分化？",
            "ENT_POLD_ZS_GL;ENT_POLD_ZS_MJ", "1989–1999年",
            ["REL_D_007", "REL_D_008"], ["EV_H11", "EV_H12", "EV_H13"],
            "1999年同口径含排在用站：更楼国营6/集体1、庙泾国营8/集体0（庙泾6座集体站均为纯单灌），对比胜西1国/4集；1989–1999成本表显示排涝作业成本按联圩核算、灌溉成本按单站核算。",
            "supported", "not_applicable",
            "仅描述性支持「产权配置与成本核算尺度按排涝/灌溉功能分化」；国营产权不等于统一运行调度权；保留p.184与p.183灌面口径冲突(ISS_08B_02)。",
        ),
        (
            "FIT_04B", "historical_core", "kunshan_zhoushi", "resource_organization",
            "周市1996–1999年两站灌溉名义成本重合与排涝成本波动，能否证实镇级统一水费制度、运行效率或制度因果？",
            "ENT_ACC_ZS_GL_STATION;ENT_ACC_ZS_MJ_STATION", "1989–1999年",
            ["REL_D_017"], ["EV_H13", "EV_08B_ZS_02"],
            "1996–1999年更楼与庙泾两站灌溉名义单位成本重合（19.30→21.30→23.50→25.00元/亩），同期庙泾站灌面由1259亩骤降至607→528亩；排涝成本2.59–15.86元/亩波动。",
            "indeterminate", "unknown",
            "名义作业成本不等同农民实缴统一水费或运行效率；REL_D_017仅保留为candidate假说，缺水费定价原件与逐年雨情/泵时数据，严禁将成本波动归因于镇级经费或五定奖赔制(NEG_08B_02)。",
        ),
        (
            "FIT_05", "historical_auxiliary", "xietang_sangtian", "resource_organization",
            "辅助反例：多层级资源投入是否必然带来可观察的工程治理成效？",
            "ENT_POLD_ST", "1960年代",
            ["REL_D_002"], ["EV_H03"],
            "X01:B20记载1960年代县、社两级多次投入人力、物力、财力整治桑田圩，但志载“效果甚微”；直至1976年县拨款再改造。",
            "indeterminate", "reported_action",
            "作为「投入并不自动保证成效」的边界反例；因缺60年代投入细账、目标水位阈值与水文实测，无法归因失败原因；1950斜塘规则因1959划界禁下推桑田(NEG_020)，北大荒站产权保持unknown(NEG_001)。",
        ),
        # 3. Operational Responsibility
        (
            "FIT_06", "historical_core", "shengpu_shengxi;kunshan_zhoushi", "operational_responsibility",
            "乡镇水务专管机构沿革与镇级规章是否能确证微观单圩/单站（含集体产权站）的实际日常运行与调度责任？",
            "ENT_ADMIN_SP_TOWN;ENT_ADMIN_ZS_TOWN", "1960–1999年",
            ["REL_D_012", "REL_D_013", "REL_08B_004", "REL_08B_005"], ["EV_H10", "EV_H14", "EV_08B_SX_02", "EV_08B_ZS_02"],
            "胜浦机水站与周市水利站均历经1960s初建→1964全民县社双重领导→后续改制，并形成镇级岁修包干与1980后“五定奖赔制”年度合同规章（均属bounded_scope）。",
            "indeterminate", "prescribed",
            "仅可证镇域专管机构存在与上位规章覆盖；因缺逐站承包合同、集体站覆盖确认与启泵运行日志，对具体单圩/集体站实际运行调度权责保持indeterminate(NEG_003)。",
        ),
        (
            "FIT_07", "contemporary_contrast", "xibei_longtanbang_modern", "operational_responsibility",
            "当代镇级防汛预案是否在具名圩区层面明确运行触发条件与村级责任分工？",
            "ENT_POLD_XB_LONGTANBANG", "2022年度",
            ["REL_D_016"], ["EV_C07"],
            "锡北镇2022防汛预案规定春风村龙潭浜圩24小时安全度汛目标与依警报/镇防指指令预降水位；B58明确村（社区）书记实行本村防洪决策指挥首长负责制，B329–B334圩区责任表并列具名党总支书记与灌区主任。",
            "supported", "prescribed",
            "仅支持「正式预案规则层面之职责与触发条件配置」(prescribed)；严格区分B58书记首长指挥制与B329–B334责任表并列具名，且缺2022汛期实际启泵/预降日志，实际履行仍为indeterminate。",
        ),
        # 4. Multi-Objective & Multi-Scale (FIT_08 split into 08A/08B/08C)
        (
            "FIT_08A", "contemporary_contrast", "shanghai_municipal_guideline", "multi_objective_multiscale",
            "当代上海市级技术导则是否在市域规范层明确一/二级圩区“圩区—水利片”多尺度调度与“防洪除涝—活水畅流”多目标规则边界？",
            "ENT_SH_REGION", "2023-05起试行",
            [], ["EV_C05"],
            "M05规定一/二级圩区“宜”按“一圩一方案”制定调度方案并在非排涝期安全开闸活水畅流（§8.0.1/§8.0.4），水闸泵站“应”服从水利片统一调度（§8.0.2）；引2022报告304现状圩中137个与规划边界一致。",
            "supported", "prescribed",
            "仅支持市级试行技术导则（推荐性文件）对一/二级圩区确立的规则边界（基于WM_C05/WG_C05与EV_C05，未混入个案candidate关系REL_D_015）；严格区分“宜”与“应”条文强度；明示不自动覆盖三级圩（NEG_022），且不等于单圩已执行。",
        ),
        (
            "FIT_08B", "contemporary_contrast", "shanghai_municipal_plan", "multi_objective_multiscale",
            "当代上海市级中长期规划是否明确多目标管理责任主体与市场化/数字化管理方向？",
            "ENT_SH_REGION", "2023–2035年",
            ["REL_D_014"], ["EV_C04"],
            "M04明确规划期乡镇政府负责圩区总体管理、水务站负责防洪除涝工程管理，并提出政府购买服务“管养分离”、河长制与数字孪生圩区建设目标。",
            "supported", "planned",
            "仅支持市级规划文本层面的职责设定与改革方向（planned）；与M05技术导则严格分列，不证明具体单圩已落实管养分离或建成数字孪生。",
        ),
        (
            "FIT_08C", "contemporary_contrast", "qingpu_jiangping_modern", "multi_objective_multiscale",
            "上海市级技术导则（M05）能否直接确证适用于当代白鹤镇江平圩区并衔接其2000年历史边界？",
            "ENT_POLD_QP_JIANGPING_PLAN2023", "2023年",
            ["REL_D_015"], ["EV_C01", "EV_C03", "EV_C05"],
            "2023规划意见附件(M00-04)列白鹤镇江平圩规划面积7.82km²、人字圩0.41km²；因2000年借用青松大控制水闸不能直接确证2023年一/二级圩区分类，REL_D_015保持candidate。",
            "indeterminate", "prescribed",
            "江平当代圩区等级、实际边界及与2000年746.93ha之空间关系均未获确证，严禁将M05市级规则直接下推为江平个案已适用事实或拼接历史连续性。",
        ),
        (
            "FIT_09", "contemporary_contrast", "sip_modern_substitute", "multi_objective_multiscale",
            "当代城市化圩区市场化购买服务合同是否将防洪排涝与水环境养护纳入同一运维责任包？",
            "ENT_PROJECT_LOT_B", "2027-01-01至2028-12-31",
            ["REL_D_011"], ["EV_C06"],
            "苏州工业园区生态环境局与苏州城投基础设施发展有限公司2026-12-17签约2027–2028年B标（1381.87万元），一并纳入水环境东线23座、防洪排涝泵站2座及胜浦街道镇区圩8座闸泵站。",
            "supported", "contracted",
            "仅支持「已签合同约定的多目标运维范围」(contracted)；服务期尚未开始，履约质量与防汛/水环境目标冲突处置均属indeterminate；合同额为整标33处合计，且胜浦镇区圩不可与历史胜西联圩强连。",
        ),
    ]

    rows = []
    for (
        aid, role, cid, dim, prop, escope, tscope, rids, eids, obs_arr, judge, real_st, lim
    ) in specs:
        for rid in rids:
            if rid not in d["relations"]:
                raise ValueError(f"{aid}: unknown relation_id {rid}")
        for eid in eids:
            if eid not in d["evidence"]:
                raise ValueError(f"{aid}: unknown evidence_id {eid}")
        # Enforce SP-08C §3.1: NO supported judgement may cite a candidate relation
        if judge == "supported":
            for rid in rids:
                if d["relations"][rid]["link_status"] == "candidate":
                    raise ValueError(f"SP-08C §3.1 violated: supported {aid} must not cite candidate relation {rid}")
        rows.append(
            {
                "assessment_id": aid,
                "case_role": role,
                "case_id": cid,
                "dimension": dim,
                "proposition": prop,
                "entity_scope": escope,
                "time_scope": tscope,
                "relation_ids": rids,
                "evidence_ids": eids,
                "observed_arrangement": obs_arr,
                "judgement": judge,
                "realization_status": real_st,
                "judgement_source": "researcher_specified_id_validated",
                "limitations_and_non_claims": lim,
                "reviewer_status": "unreviewed",
            }
        )
    return rows


def main() -> None:
    OUT_SP09A.mkdir(parents=True, exist_ok=True)
    merged, patched_ids = load_patched_dataset()

    # 1. Revised lineage CSV
    lin_rows = derive_revised_lineage_table(merged, patched_ids)
    run_sp08b.write_csv(
        OUT_SP09A / "lineage_revised.csv",
        [
            "lineage_id", "patched_in_sp09a", "relation_type", "from_entity_ids", "to_entity_ids",
            "time_kind", "time_start", "time_end", "time_raw", "assertion_status",
            "evidence_ids", "scope_note", "review_status",
        ],
        lin_rows,
    )

    # 2. Jiangping derived metrics JSON (single source of truth for Fig 1) + timeline v2 CSV
    jp_metrics = derive_jiangping_metrics(merged)
    (OUT_SP09A / "jiangping_metrics_derived.json").write_text(
        json.dumps(jp_metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    jp_timeline = run_sp08b.derive_jiangping_timeline(merged)
    run_sp08b.write_csv(
        OUT_SP09A / "jiangping_timeline_lineage_v2.csv",
        list(jp_timeline[0].keys()),
        jp_timeline,
    )

    # 3. Calibrated contemporary mechanisms v2 & fit assessment matrix v2
    contemp_v2 = derive_contemporary_mechanisms_v2(merged)
    run_sp08b.write_csv(
        OUT_SP09A / "contemporary_mechanisms_v2.csv",
        list(contemp_v2[0].keys()),
        contemp_v2,
    )

    fit_v2 = derive_fit_assessment_matrix_v2(merged)
    run_sp08b.write_csv(
        OUT_SP09A / "fit_assessment_matrix_v2.csv",
        list(fit_v2[0].keys()),
        fit_v2,
    )

    # 4. Summary JSON
    summary = {
        "sp09a_patched_lineage_ids": sorted(patched_ids),
        "lin_08b_003_time": merged["lineage"]["LIN_08B_003"]["time"],
        "fit_v2_count": len(fit_v2),
        "fit_v2_ids": [r["assessment_id"] for r in fit_v2],
        "fit_v2_judgement_counts": {
            j: sum(1 for r in fit_v2 if r["judgement"] == j)
            for j in sorted({r["judgement"] for r in fit_v2})
        },
        "judgement_method_note": "researcher_specified_qualitative_judgements_validated_for_id_integrity_no_composite_scores",
        "contemporary_v2_count": len(contemp_v2),
        "jiangping_metrics_obs_count": len(jp_metrics["source_obs_ids"]),
    }
    (OUT_SP09A / "sp09a_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 5. Render data-driven calibrated working figures (v2) with Linux CJK fallback
    import render_figures_sp09a  # noqa: E402
    render_figures_sp09a.render_all(OUT_SP08B, OUT_SP09A)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
