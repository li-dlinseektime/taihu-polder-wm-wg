"""SP-10B: System-Scale Quantitative Evidence, Outcome Evidence Inventory v2, and Feasibility Verdict.

Branches cleanly from sp-09b-fit-synthesis (strictly read-only on all frozen files).
Does NOT construct composite fit indices, performance regressions, or basin-wide hydrological models.
Does NOT splice different regions, periods, or definitions into fake evolutionary trends.
Strictly distinguishes:
  - engineering_capacity_or_target
  - institutional_execution_record
  - historical_reported_outcome
  - monitoring_or_measured_data
  - causal_effect
  - missing_outcome_evidence

Run from repository root:
    python scripts/sp10b/run_sp10b.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "sp08b"))

import run_sp08b  # noqa: E402

OUT_SP10B = REPO / "outputs" / "sp10b"

ALLOWED_OUTCOME_V2_CATS = {
    "engineering_capacity_or_target",
    "institutional_execution_record",
    "historical_reported_outcome",
    "monitoring_or_measured_data",
    "causal_effect",
    "missing_outcome_evidence",
}

ALLOWED_VERDICTS = {"GO", "LIMITED GO", "STOP"}


def build_qingpu_2000_town_polders() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Visually verified transcription of H00-02 Table 5-1 (printed p.168 / PDF p.205, end-2000)."""
    raw_rows = [
        ("赵巷", 17, "1-17", 1696.31, 19, 8, 129.3, 18.8, 34, 43, 48.4, "1962-1978"),
        ("徐泾", 10, "18-27", 1212.38, 2, 19, 74.8, 7.2, 11, 14, 14.4, "1965-1979"),
        ("华新", 1, "28", 276.49, 0, 3, 8.0, 0.3, 2, 3, 2.7, "1979"),
        ("凤溪", 8, "29-36", 764.73, 2, 11, 44.3, 4.6, 15, 19, 16.55, "1964-1994"),
        ("重固", 9, "37-45", 1249.33, 12, 9, 41.2, 2.3, 17, 22, 24.8, "1962-1990"),
        ("白鹤", 1, "46", 127.68, 1, 4, 6.2, 0.1, 2, 2, 2.4, "1982"),
        ("赵屯", 7, "47-53", 795.47, 1, 17, 42.1, 0.4, 11, 14, 12.1, "1972-2000"),
        ("大盈", 3, "54-56", 1525.47, 0, 27, 36.9, 4.9, 15, 21, 21.3, "1985-1998"),
        ("香花桥", 6, "57-62", 894.33, 14, 8, 17.1, 9.1, 7, 10, 13.0, "1973-1982"),
        ("环城", 6, "63-68", 1012.43, 8, 7, 29.6, 9.1, 14, 20, 27.5, "1970-1974"),
        ("工业园区", 8, "69-76", 1582.47, 17, 21, 56.1, 17.1, 17, 27, 32.3, "1969-1976"),
        ("朱家角", 15, "77-91", 1592.50, 24, 23, 80.7, 13.2, 22, 29, 31.7, "1975-1992"),
        ("沈巷", 15, "92-106", 2191.53, 9, 28, 71.9, 24.9, 27, 35, 35.8, "1963-1996"),
        ("小蒸", 7, "107-113", 1091.29, 14, 16, 32.8, 28.3, 17, 20, 23.8, "1975-1982"),
        ("蒸淀", 6, "114-119", 1198.67, 17, 9, 33.7, 39.7, 12, 16, 17.9, "1982-1986"),
        ("练塘", 14, "120-133", 2659.77, 33, 17, 89.8, 66.0, 31, 40, 43.5, "1963-1985"),
        ("莲盛", 4, "134-137", 2060.40, 23, 12, 21.6, 11.0, 10, 14, 16.6, "1981-2000"),
        ("西岑", 3, "138-140", 112.67, 0, 0, 7.0, 6.1, 5, 8, 2.0, "1970-1972"),
        ("金泽", 1, "141", 0.00, 1, 0, 4.2, 3.0, 2, 2, 1.0, "1980"),
        ("商榻", 3, "142-144", 1410.60, 8, 34, 61.6, 53.7, 11, 19, 27.7, "1987"),
        ("青东农场", 1, "145", 300.00, 2, 0, 23.1, 1.0, 2, 4, 7.1, "1952"),
    ]
    rows = []
    for t, cnt, rng, arable, locks, single, dike_km, rev_km, st_cnt, units, flow, yr in raw_rows:
        rows.append(
            {
                "town_or_unit": t,
                "polder_count": cnt,
                "polder_id_range": rng,
                "arable_area_ha": arable,
                "lock_gates_count": locks,
                "single_sluices_count": single,
                "dike_length_km": dike_km,
                "revetment_length_km": rev_km,
                "drainage_stations_count": st_cnt,
                "pump_units_count": units,
                "total_discharge_m3s": flow,
                "built_years_raw": yr,
                "source_ref": "H00-02 印p.168/PDF p.205 表5-1(2000年底,原图目视核验)",
            }
        )
    printed_totals = {
        "polder_count": 145,
        "arable_area_ha": 23754.52,
        "lock_gates_count": 207,
        "single_sluices_count": 273,
        "dike_length_km": 850.4,
        "revetment_length_km": 320.8,
        "drainage_stations_count": 284,
        "pump_units_count": 382,
        "total_discharge_m3s": 422.55,
    }
    computed = {
        "polder_count": sum(r["polder_count"] for r in rows),
        "arable_area_ha": round(sum(r["arable_area_ha"] for r in rows), 2),
        "lock_gates_count": sum(r["lock_gates_count"] for r in rows),
        "single_sluices_count": sum(r["single_sluices_count"] for r in rows),
        "dike_length_km": round(sum(r["dike_length_km"] for r in rows), 1),
        "revetment_length_km": round(sum(r["revetment_length_km"] for r in rows), 1),
        "drainage_stations_count": sum(r["drainage_stations_count"] for r in rows),
        "pump_units_count": sum(r["pump_units_count"] for r in rows),
        "total_discharge_m3s": round(sum(r["total_discharge_m3s"] for r in rows), 2),
    }
    discrepancies = {
        k: {"printed": printed_totals[k], "sum_of_21_rows": computed[k]}
        for k in printed_totals
        if abs(printed_totals[k] - computed[k]) > 1e-6
    }
    return rows, {"printed": printed_totals, "computed": computed, "discrepancies": discrepancies}


def build_shanghai_shuilipian_table() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Direct transcription of M04 Table 3.1-2 (PDF p.13 / printed p.8): Existing vs Planned 2023-2035."""
    raw = [
        ("崇明岛片", 30, 57.4, 3.4, 5.9, 76.2, 25, 50.8, 2.7, 5.3, 76.0),
        ("淀南片", 4, 36.0, 1.7, 4.9, 55.1, 4, 36.0, 2.7, 7.4, 86.0),
        ("横沙岛片", 3, 7.9, 0.7, 8.6, 3.4, 3, 7.9, 0.7, 8.6, 3.4),
        ("嘉宝北片", 15, 80.8, 3.9, 4.8, 203.4, 16, 96.0, 5.7, 6.0, 225.7),
        ("浦东片", 9, 37.4, 1.5, 4.1, 89.5, 10, 46.2, 2.8, 6.1, 92.2),
        ("浦南东片", 19, 179.5, 6.5, 3.6, 380.9, 21, 184.1, 8.8, 4.8, 439.5),
        ("浦南西片", 37, 260.3, 10.3, 3.9, 593.4, 32, 264.7, 13.8, 5.2, 610.2),
        ("青松片", 158, 626.5, 33.2, 5.3, 1350.3, 140, 626.7, 37.9, 6.0, 1217.6),
        ("商榻片", 3, 25.3, 2.8, 10.9, 34.6, 3, 25.4, 2.0, 7.7, 26.2),
        ("太北片", 11, 42.4, 3.6, 8.6, 59.5, 11, 43.8, 3.6, 8.2, 54.3),
        ("太南片", 13, 77.9, 4.1, 5.2, 137.2, 5, 39.2, 2.1, 5.3, 92.5),
    ]
    rows = []
    for zone, en, ea, ew, er, eq, pn, pa, pw, pr, pq in raw:
        rows.append(
            {
                "water_control_zone": zone,
                "existing_polder_count": en,
                "existing_area_km2": ea,
                "existing_water_area_km2": ew,
                "existing_water_ratio_pct": er,
                "existing_pump_discharge_m3s": eq,
                "planned_polder_count": pn,
                "planned_area_km2": pa,
                "planned_water_area_km2": pw,
                "planned_water_ratio_pct": pr,
                "planned_pump_discharge_m3s": pq,
                "delta_polder_count": pn - en,
                "delta_water_area_km2": round(pw - ew, 1),
                "delta_pump_discharge_m3s": round(pq - eq, 1),
                "source_ref": "M04 印p.8/PDF p.13 表3.1-2 (沪水务〔2024〕130号)",
            }
        )
    printed = {
        "existing_polder_count": 302,
        "existing_area_km2": 1431.4,
        "existing_water_area_km2": 71.7,
        "existing_water_ratio_pct": 5.0,
        "existing_pump_discharge_m3s": 2983.4,
        "planned_polder_count": 270,
        "planned_area_km2": 1420.8,
        "planned_water_area_km2": 82.8,
        "planned_water_ratio_pct": 5.8,
        "planned_pump_discharge_m3s": 2923.6,
    }
    computed = {
        "existing_polder_count": sum(r["existing_polder_count"] for r in rows),
        "existing_area_km2": round(sum(r["existing_area_km2"] for r in rows), 1),
        "existing_water_area_km2": round(sum(r["existing_water_area_km2"] for r in rows), 1),
        "existing_pump_discharge_m3s": round(sum(r["existing_pump_discharge_m3s"] for r in rows), 1),
        "planned_polder_count": sum(r["planned_polder_count"] for r in rows),
        "planned_area_km2": round(sum(r["planned_area_km2"] for r in rows), 1),
        "planned_water_area_km2": round(sum(r["planned_water_area_km2"] for r in rows), 1),
        "planned_pump_discharge_m3s": round(sum(r["planned_pump_discharge_m3s"] for r in rows), 1),
    }
    return rows, {"printed": printed, "computed": computed}


def build_system_scale_inventory() -> list[dict[str, Any]]:
    """16 verified, strictly non-spliced system-scale quantitative anchors."""
    specs = [
        (
            "SYS_01", "taihu_basin", "太湖全流域", "contemporary_basin_anchor", "约2020年前后调查汇总",
            "杨素、万荣荣、李冰 (2022), 《湖泊科学》34(4): 1055–1074 (DOI: 10.18307/2022.0402)",
            "verified_secondary_scholarship", "polder_count_and_area",
            "4,944 座圩区；总面积 15,566.8 km²（占全流域面积 42.19%）",
            "单截面全流域宏观锚点，严禁与县域或市域数据拼接成时间序列。",
        ),
        (
            "SYS_02", "qingpu_county", "上海市青浦县（全县）", "same_county_multi_snapshot", "1949–1950年代初（建国初）",
            "H00-01《青浦县水利志》(1986) 印p.64/PDF p.98",
            "primary_source_inspected", "pre_consolidation_polder_count",
            "分散小圩（圩头）2,195 个（小则几十亩，大则几百亩）",
            "青浦同县域联圩前基线；与1985(136)、2000(145)构成同县三截面。",
        ),
        (
            "SYS_03", "qingpu_county", "上海市青浦县练塘泖河片", "same_county_pilot_consolidation", "1955–1956年",
            "H00-01《青浦县水利志》(1986) 印p.64/PDF p.98",
            "primary_source_inspected", "pilot_consolidation_scale",
            "261 只小圩（52,310 亩）联并建单闸 6 座分为东西两大片",
            "县内局部先行试点口径，不可外推至全县。",
        ),
        (
            "SYS_04", "qingpu_county", "上海市青浦县（全县）", "same_county_multi_snapshot", "1985年底",
            "H00-01 印p.65/PDF p.99 & H00-02 印p.167/PDF p.204",
            "primary_source_inspected", "polder_count_area_tiers_and_water_ratio",
            "136 个圩区，控制耕地 24,933 ha (37.4 万亩)，圩堤 806.2 km（约1/4未达标），平均调蓄水面率 7.4%（25.7% ≤4%）；5档设计抗雨能力：≥200mm(43)、176–199mm(26)、147–175mm(30)、120–146mm(25)、<120mm(12)",
            "两部青浦水利志完全一致；展示联圩达标之阶段性不均衡（非实测水文绩效）。",
        ),
        (
            "SYS_05", "qingpu_county", "上海市青浦县/区（全县19镇+园区+农场）", "same_county_multi_snapshot", "2000年底",
            "H00-02《青浦水利志》(2006) 印p.167–168/PDF p.204–205 表5-1（原图核验）",
            "primary_source_inspected", "polder_count_area_gates_and_drainage_capacity",
            "145 只圩区，控制总面积 40,592 ha，控制耕地 23,754.52 ha，圩堤 850.4 km（护坡 320.8 km），水闸 480 座（套闸 207 + 单闸 273），排涝站 284 座（382 台，总流量 422.55 m³/s）；其中赵屯镇 7 圩 / 795.47 ha / 11 站 / 12.1 m³/s",
            "1985→2000 同县对比：圩数 136→145（新增含江平等达标圩），圩堤 806.2→850.4 km，而控制耕地微降 24,933→23,754.52 ha（反映城市化/非农化与总控制面积口径区分）；保留护坡逐行和与合计差。",
        ),
        (
            "SYS_06", "qingpu_county", "上海市青浦区（119只达标圩区）", "same_county_financing_program", "2000–2004年",
            "H00-02《青浦水利志》(2006) 印p.166/PDF p.203",
            "primary_source_inspected", "multi_tier_capital_program",
            "全区 119 只圩区达标建设总投资 7,470 万元（市补 3,730 万 [49.93%]、区补 2,241 万 [30.00%]、镇筹 1,499 万 [20.07%]），新改建水闸 126 座、排涝站 170 座/212 台套；2000 首年投 1,805 万涉 36 圩（含赵屯江平）",
            "直接证明江平 2000 年 50%/30%/20% 三级筹资系青浦全区统一财政政策框架下的个案呈现，非孤立特例。",
        ),
        (
            "SYS_07", "songjiang_county", "上海市松江县（全县）", "same_county_snapshot", "1960年代初前 vs 1990年底",
            "H00-04《松江县水利志》印p.4/PDF p.27",
            "primary_source_inspected", "polder_consolidation_stations_and_investment_split",
            "旧有分散小圩上千个 → 1990 年联并成 135 个新圩区、配套水闸 482 座；固定电灌站 714 座（11,232 kW, 49.81 万亩）+ 纯排涝站 333 座（384 台, 20,895 kW）；建国后累计水利投资 23,356.17 万元（国家 11,869.57 万 [50.82%] vs 乡村集体 11,486.60 万 [49.18%]）",
            "邻县平行印证：松江与青浦体量相近（135 vs 136 圩），且累计投资呈现国家与乡村集体近似对半格局；不可与青浦直接合并做回归。",
        ),
        (
            "SYS_08", "zhoushi_town", "昆山市周市镇（全镇）", "same_town_multi_snapshot", "1956年",
            "H00-03《周市镇志》印p.151/PDF p.185",
            "primary_source_inspected", "town_consolidation_scale",
            "127 个分散小圩合并成 9 大联圩",
            "周市镇独立镇域联圩尺度，严禁与上海全市或青浦全县数据混拼。",
        ),
        (
            "SYS_09", "zhoushi_town", "昆山市周市镇（全镇）", "same_town_multi_snapshot", "1950s末/公社初 → 1990年 → 1999年",
            "H00-03《周市镇志》印p.144,148,150–151/PDF p.178,182,184–185",
            "primary_source_inspected", "town_pumping_capacity_ownership_and_investment",
            "固定电灌站：公社初 5 处 (632 hp, 排涝 10,826 亩) → 1990 年 34 座 (1,461 kW, 排涝 44,473 亩) → 1999 年 50 座在役排灌站（含 34 座固定站[28 国营 82.4% / 6 集体 17.6%] + 16 座村级集体小电灌站）、18 座三闸、总排涝流量 29 m³/s；建国至 1999 累计水利投工 701 万工日、资金 1,173 万元",
            "同镇三截面展现机电扩容与全镇固定站 28 国营/6 集体之产权结构（直接呼应更楼/庙泾个案）；产权不等同调度权。",
        ),
        (
            "SYS_10", "shanghai_municipality", "上海市全市12水利片（2022设施报告口径）", "contemporary_municipal_snapshot", "2022年度统计（2023-05导则引）",
            "M05《上海市圩区治理导则（试行）》(DB31 SW/Z 005—2023) 印p.25,34/PDF p.28,37",
            "primary_source_inspected", "municipal_polders_boundary_consistency_and_station_size",
            "现状圩区 304 个（一级 41 个[浦南西38+商榻3]、二级 263 个[含青松片 155 个, 占51.0%]），面积 0.009–3.0847 万亩；仅 137/304 (45.1%) 现状边界与规划一致；全市圩区泵站 1,466 座（<2 m³/s 652 座 [44.4%]，2–10 m³/s 814 座 [55.6%]）",
            "当代市域系统定位核心锚点：保留与M04现状302个之断面差(ISS_011)，严禁与历史青浦145圩直接相减算增减。",
        ),
        (
            "SYS_11", "shanghai_municipality", "上海市全市11水利片（规划文本现状 vs 2023–2035规划）", "contemporary_existing_vs_planned", "2023现状 vs 2023–2035规划",
            "M04《上海市圩区规划（2023—2035年）》(沪水务〔2024〕130号) 印p.8/PDF p.13 表3.1-2",
            "primary_source_inspected", "existing_vs_planned_reconsolidation_and_water_surface",
            "现状 302 圩 / 1,431.4 km² / 河湖 71.7 km² (5.0%) / 泵排 2,983.4 m³/s → 规划 270 圩 (-32) / 1,420.8 km² / 河湖 82.8 km² (+15.5%, 5.8%) / 泵排 2,923.6 m³/s (-2.0%)；其中青松片 158→140 圩 (626.5→626.7 km², 水面率 5.3%→6.0%)",
            "同文件、同口径之“现状 vs 规划目标”对照，凸显当代转向选择性再并圩与水面率恢复（+11.1 km²）；规划目标≠已实现绩效。",
        ),
        (
            "SYS_12", "suzhou_industrial_park", "苏州工业园区（全区5个城市圩区）", "contemporary_district_snapshot", "2025–2026年",
            "X03 园区采购公告(2026-12) & X04 园区水安全报道(2025-03-25)",
            "primary_source_inspected", "urban_polder_stock_and_automation_upgrade",
            "现存 5 个城市圩区（含胜浦街道镇区圩），总面积 17.2 km²，闸泵站 37 座；2025 汛前对 5 街道 31 座老旧泵闸实施维修与远控自动化改造（2025-03 报完成 60%）",
            "高度城市化新区独立截面，严禁与原吴县胜浦农业联圩直接等同。",
        ),
        (
            "SYS_13", "xiuzhou_district", "嘉兴市秀洲区（6个在建整治圩区）", "contemporary_budget_target_only", "2024年度预算绩效目标",
            "M00-02《秀洲区2024年度重点项目绩效目标表》PDF p.8",
            "primary_source_inspected", "budget_target_only_not_outcome",
            "2024 圩区整治预算 11,110 万元，涉及 6 圩 16.23 万亩，目标年内完工 4 圩/6 万亩、排涝能力 ≥49 m³/s、群众满意度 ≥90%",
            "严格隔离为年度财政绩效目标（planned_target），绝不可误作已竣工或已实现成效。",
        ),
    ]
    rows = []
    for sid, jid, jlbl, stype, period, src, vstat, metric, val, note in specs:
        rows.append(
            {
                "sys_id": sid,
                "jurisdiction_id": jid,
                "jurisdiction_label": jlbl,
                "series_type": stype,
                "time_anchor": period,
                "source_citation": src,
                "verification_status": vstat,
                "indicator_group": metric,
                "quantitative_summary": val,
                "comparability_and_boundary_note": note,
            }
        )
    return rows


def build_scale_comparability_table() -> list[dict[str, Any]]:
    """Explicit comparison of spatial scope, statistical definitions, valid comparisons, and forbidden splices."""
    rows = [
        {
            "comparison_unit": "太湖全流域 (Yang et al., 2022)",
            "spatial_scope": "全太湖流域 (~36,900 km²)",
            "time_snapshots": "单一现状截面 (~2020)",
            "area_and_count_definition": "全口径各类圩区总数 4,944 座；圩区总面积 15,566.8 km²（占全流域 42.19%）",
            "valid_analytical_use": "仅作 Section 2.1 研究区宏观定位锚点，说明圩区在流域尺度上的空间主导性。",
            "strictly_forbidden_splice": "严禁与上海304圩、青浦145圩或历史局部七县市统计做比例相除或趋势拟合。",
        },
        {
            "comparison_unit": "上海市青浦县/区 (H00-01 & H00-02)",
            "spatial_scope": "同一县/区行政辖域（青浦）",
            "time_snapshots": "建国初 (2,195) → 1985 (136) → 2000 (145) + 2000–2004 (119 圩达标计划)",
            "area_and_count_definition": "1985 报控制耕地 24,933 ha (37.4 万亩)；2000 同时报控制总面积 40,592 ha 与控制耕地 23,754.52 ha；2000 表 5-1 分镇列水闸/圩堤/排涝站流量",
            "valid_analytical_use": "高可比同县域三截面序列：验证分散小圩→联圩重组体量、1985→2000 微增圩数与耕地微降、以及 50/30/20% 全区财政筹资框架。",
            "strictly_forbidden_splice": "严禁将 1985 耕地 24,933 ha 与 2000 总控制面积 40,592 ha 混算增长率；严禁将青浦 145 圩直接等同当代青松片 155/158 圩（青松片跨青浦、松江等多区）。",
        },
        {
            "comparison_unit": "上海市松江县 (H00-04)",
            "spatial_scope": "松江县全县",
            "time_snapshots": "1960年代初前 (>1,000) → 1990 (135)",
            "area_and_count_definition": "1990 联并新圩区 135 个；固定电灌站 714 座 (11,232 kW) 与纯排涝站 333 座 (20,895 kW) 分列；累计投资按国家/集体分列",
            "valid_analytical_use": "作为与青浦平行的邻县参照截面，印证太湖下游郊县联圩重组体量及国家/集体投资各半格局。",
            "strictly_forbidden_splice": "严禁与青浦 1985/2000 数据合并构造上海全市历史序列（缺其余郊县数据且统计年不同）。",
        },
        {
            "comparison_unit": "昆山市周市镇 (H00-03)",
            "spatial_scope": "周市全镇（原周墅区/公社）",
            "time_snapshots": "1956 (127→9) → 公社初 (5站) → 1990 (34固定站) → 1999 (50在役站)",
            "area_and_count_definition": "联圩按全镇九大联圩口径；固定站 34 座（28 国营/6 集体）与村级集体小电灌站 16 座分表列示；排涝面积按联圩计",
            "valid_analytical_use": "同镇域多截面展现联圩重组、机电扩容与全镇国营主导产权背景，直接定位更楼/庙泾个案。",
            "strictly_forbidden_splice": "严禁将周市 127→9 镇级比率外推为苏州或全太湖流域平均并圩倍数；镇级洪涝记录不可直接下推单圩表现。",
        },
        {
            "comparison_unit": "上海市全市分水利片 (M04 & M05)",
            "spatial_scope": "上海市 8 郊区 / 11–12 个水利分片",
            "time_snapshots": "2022 设施报告 (304圩, M05) & 2023 规划现状 (302圩) vs 2023–2035 规划 (270圩, M04)",
            "area_and_count_definition": "M05 引 2022 报告 304 现状圩（含 137 边界一致、1,466 泵站）；M04 表 3.1-2 列 302 现状圩 (1,431.4 km²) 与 270 规划圩 (1,420.8 km²)",
            "valid_analytical_use": "同文件口径下分析当代空间异步（45.1% 边界一致）及规划转向（水面率 5.0%→5.8%，圩数 302→270 再整合）。",
            "strictly_forbidden_splice": "严禁把 M04 规划 270 圩当作已建成事实；严禁将 304 与 302 的断面差隐去不报（保留 ISS_011）。",
        },
        {
            "comparison_unit": "苏州工业园区 (X03 & X04) & 秀洲区 (M00-02)",
            "spatial_scope": "园区 5 街道城市圩区 (17.2 km²)；秀洲区 6 整治项目圩 (16.23 万亩)",
            "time_snapshots": "2025–2028 (园区)；2024 预算目标 (秀洲)",
            "area_and_count_definition": "园区为高度城市化片区现状设施/在建改造/未来采购合同；秀洲为单年财政预算绩效目标",
            "valid_analytical_use": "作为当代城市化片区工程改造与预算目标文本的独立对照样本。",
            "strictly_forbidden_splice": "严禁将胜浦街道镇区圩 (X03) 拼接至历史胜西联圩；严禁将秀洲预算目标 (M00-02) 当作治理结果。",
        },
    ]
    return rows


def build_outcome_evidence_inventory_v2() -> list[dict[str, Any]]:
    """Outcome Evidence Inventory v2 (20 rows) integrating SP-09B baseline + SP-10B targeted archival supplements."""
    specs = [
        # --- Group 1: Engineering Capacity or Target (工程能力 / 设计标准 / 规划与预算目标) ---
        ("OUT2_01", "qingpu_jiangping_modern", "ENT_POLD_QP_JIANGPING_2000", "1999–2000年", "engineering_capacity_or_target", "H00-02 PDF p.220", "江平设计标准：大堤5.0m，按20年一遇24h暴雨180.2mm 24h排出、雨前预降0.5m配置排涝动力。", "仅属设计条件，非2000年后实测排涝绩效。"),
        ("OUT2_02", "shengpu_shengxi", "ENT_POLD_SX;ENT_PROJ_SX_NORTH_1976", "1960/1976/1987年", "engineering_capacity_or_target", "V01:B42", "胜西志载抗雨能力：1960两站约50mm、1976北部5000亩181mm(2天排)、1987全圩8站约210mm。", "口径空间各异之志载工程能力，非独立水文实测，禁算改善倍数。"),
        ("OUT2_03", "qingpu_county", "青浦全县136圩(1985)", "1985年底", "engineering_capacity_or_target", "H00-01 PDF p.99 / H00-02 PDF p.204", "青浦136圩5档设计抗雨能力分布（≥200mm 43只至<120mm 12只）及1/4土堤未达标。", "县域工程能力断面，非实测暴雨表现，直接揭示达标不均衡。"),
        ("OUT2_04", "kunshan_zhoushi", "周市全镇(1999)", "1999年底", "engineering_capacity_or_target", "H00-03 PDF p.178,185", "周市全镇50座排灌站总流量29 m³/s，志载基本达到日雨200mm两天排出标准。", "镇域工程配置能力，非单圩暴雨实测绩效。"),
        ("OUT2_05", "contemporary_targets", "江平规划2023;锡北预案2022/2024;秀洲2024预算", "2022–2024年", "engineering_capacity_or_target", "M00-04 p.8; C1_2022; M12; M00-02 p.8", "江平草案14.3m³/s；锡北24h度汛与水质优Ⅲ类≥80%目标；秀洲2024预算目标(1.111亿元、≥49m³/s、满意度≥90%)。", "全部属规划参数、应急目标或预算绩效目标，严禁混充已实现结果。"),
        # --- Group 2: Institutional Execution Records (制度/工程执行记录 — 新增核心补证！) ---
        ("OUT2_06", "qingpu_county", "青浦全县145个低洼圩区", "2000年底", "institutional_execution_record", "H00-02 印p.167/PDF p.204 (NEW SP-10B)", "全县运行管理执行实录：“低洼圩区的管理工作，与要求差距很大。只有少数圩区能做到常年管理，制度健全，人员落实，效益显著。多数圩区仅在汛期落实专人管理，非汛期一般无人看守，水利设施被盗现象时有发生。”", "高价值县域执行短板一手实据：证明2000年青浦日常运维呈现明显的“汛期有人、非汛期失管”结构性缺口；属全县综述，不可直接推定江平单个管委会具体履职状态。"),
        ("OUT2_07", "kunshan_zhoushi", "周市全镇34座排涝站", "1991年夏汛", "institutional_execution_record", "H00-03 印p.153/PDF p.187 (NEW SP-10B)", "1991年特大洪涝（外河3.70m超警戒50cm）期间，全镇34座排涝站提前开机预降内河水位至最低，并组织4,600余人次抗洪抢险。", "确证镇级防汛指挥与全镇泵站提前预降之实际应急调度行动；但未拆分至更楼/庙泾单站，亦无逐站启泵小时与电费记录。"),
        ("OUT2_08", "shengpu_town", "胜浦全镇排灌站与防汛抢险", "1991-07-06 & 1995-07-06", "institutional_execution_record", "V02《胜浦镇志·大事记》(NEW SP-10B)", "1991-07-06全乡出动劳力4,636人、电动水泵45台等排涝8,809亩、加固圩堤4,983米；1995-07-06吴淞水位达3.80m时下午6时全镇各排灌站统一开泵排涝。", "确证胜浦全镇在汛期高水位触发条件下的集中开泵与抢险行动；属全镇口径，未分列胜西联圩单圩及集体站内部协调细节。"),
        ("OUT2_09", "wujiang_yunxi_modern", "ENT_POLD_WJ_YUNXI_2025", "2025-08-13", "institutional_execution_record", "M10:B1,B4,B5", "台风“竹节草”复盘后吴江区水务局召集区镇、村社书记与专家围绕运西大包围调度与排涝短板召开专题座谈会。", "确证单次问题触发之跨层级协同商议行动，不证明后续整改方案落地或形成常态机制。"),
        ("OUT2_10", "suzhou_industrial_park", "苏州工业园区5街道圩区31座泵闸站", "2025年3月（汛前施工进度）", "institutional_execution_record", "X04 园区水安全官方报道(2025-03-25, NEW SP-10B)", "园区对5个街道老旧圩区31座泵闸站实施维修及自动化远控改造，截至2025-03-25维修工程量已完成60%，计划汛前投用。", "确证工程改造执行进度（不同于纯规划），但不证明汛期实际远控调度绩效或2027–2028 B标合同履约。"),
        # --- Group 3: Historical Reported Outcomes (历史志书/官方报告结果 — 非独立实测、非因果效应) ---
        ("OUT2_11", "qingpu_jiangping_modern", "ENT_JP_AREA_1999", "1999-06-28至07-06", "historical_reported_outcome", "H00-02 PDF p.219", "江平1999梅雨(686.6mm, 3.61→3.93m)致全区被淹、农田约1周/深50cm、4厂停产、志载直损约200万元。", "联并前历史灾情报告；单一志书来源，无对照圩监测。"),
        ("OUT2_12", "qingpu_jiangping_modern", "ENT_POLD_QP_JIANGPING_2000", "2000年", "historical_reported_outcome", "H00-02 PDF p.220", "江平建后志载2000年新增经济作物230ha、效益600余万元、50厂获保障。", "单一来源同年报告，按NEG_08B_01严禁作联并因果绩效。"),
        ("OUT2_13", "kunshan_zhoushi", "周市全镇（含南片古塘河庙浜、潘家村）", "1991年夏 & 1999-06-24至07-02", "historical_reported_outcome", "H00-03 印p.153/PDF p.187 (NEW SP-10B)", "1991年1.2万亩受淹后夺丰收获省市县三级先进；1999年降雨312mm、水位3.99m（南片古塘河4.21m泥袋坍塌致庙浜、潘家两村农田宅基全淹），全镇淹田近万亩、12单位及400余户进水、直接经济损失500余万元。", "重要跨区同期对照：1999年同一梅雨期，已完成联圩与50站配套的周市镇仍受淹近万亩、直损500余万元并随即加高全镇50余km圩岸至4.5m——直观证伪“联圩建成即一劳永逸免灾”；但仍属全镇报告而非更楼/庙泾分圩实测。"),
        ("OUT2_14", "shengpu_town", "胜浦全镇（含江圩村等）", "1954-07-28 & 1999-07-01", "historical_reported_outcome", "V02《胜浦镇志·大事记》(NEW SP-10B)", "1954年最高水位4.05m，胜浦乡淹稻田6,100亩；1999-07-01水位升至4.28m，机关干部下乡防汛、园区主要领导赶赴江圩村视察。", "提供胜浦镇域1954与1999高水位灾情锚点，但缺1999年胜西联圩分圩损失与排涝实绩统计。"),
        ("OUT2_15", "xietang_sangtian", "ENT_POLD_ST;ENT_PROJ_ST_1976", "1960年代 & 1976–1979年", "historical_reported_outcome", "X01:B20", "1960年代县社多次投入但志载“效果甚微”；1976年县拨款3年综合改造志载“彻底改变旧貌”。", "关键否定性反例证伪“投入→成效”充分性；缺水文与财务细账，不可归因。"),
        ("OUT2_16", "kunshan_zhoushi", "更楼站/庙泾站及两联圩核算单元", "1989–1999年", "historical_reported_outcome", "H00-03 PDF p.183", "88点年度台账：单站灌溉亩耗电、名义灌溉水费成本(3.90→25.00元/亩)、联圩名义排涝成本(2.59→15.86元/亩)及年灌面(庙泾1510→528亩)。", "名义财务/电耗台账，非平减实际效率，严禁因果归因镇级制度(NEG_08B_02)。"),
        # --- Group 4 & 5: Monitoring/Measured Data (0!) & Causal Effect (0!) ---
        # Explicitly zero entries — verified programmatically in tests!
        # --- Group 6: Missing Outcome Evidence (明确缺失停止线) ---
        ("OUT2_17", "qingpu_jiangping_modern", "ENT_POLD_QP_JIANGPING_2000", "2001–2025年", "missing_outcome_evidence", "H05 (2025-12-15) & 定向检索", "《青浦水务志（2001—2020）》已于2025年12月线下成书发行但无公开全文电子版；公开检索未获江平圩2000年后洪涝实况、闸泵启闭日志、建后评价或六村费用分摊底账。", "核心个案证据停止线：线上补证应STOP；仅当作者团队线下取得2025年12月纸本新志时可做有限定向核查。"),
        ("OUT2_18", "shengpu_shengxi;kunshan_zhoushi", "ENT_POLD_SX;ENT_POLD_ZS_GL;ENT_POLD_ZS_MJ", "1976–2025年", "missing_outcome_evidence", "定向检索 & 既有志书核查", "虽新补全镇1991/1995/1999汛期响应与灾损，但仍完全缺失胜西、更楼、庙泾单圩分圩受淹监测、逐站“五定奖赔”年度考核得分原件、集体站签约清单及2000年后运行记录。", "单圩/单站微观运行与考核记录公开可得性极低，线上补证应STOP。"),
        ("OUT2_19", "contemporary_cases", "运西大包围;上海市一/二级圩;锡北龙潭浜圩;园区B标", "2022–2028年", "missing_outcome_evidence", "定向检索 & M04/M05/C1_2022/X03", "无运西座谈会后整改落地评估、无上海圩区活水畅流实测水质对比监测、无锡北龙潭浜圩2022–2025预降与水质日志、苏州园区B标2027–2028合同尚未启动。", "当代案例独立监测数据与履约评估均不可得，严禁以规划/导则/合同替代绩效。"),
        ("OUT2_20", "all_cases", "全部历史与当代样本", "全时段", "missing_outcome_evidence", "SP-09B & SP-10B 综合审计", "全库独立水文/水质监测对照数据 (`monitoring_or_measured_data`) = 0 条；可识别因果净效应 (`causal_effect`) = 0 条。", "构成整篇论文最清晰、诚实的科学边界宣言：本文贡献在于系统定位、结构化WM–WG机制与执行/实现分层审计，而非因果绩效估计。"),
    ]
    rows = []
    for oid, cid, escope, period, cat, src, summary, limit in specs:
        if cat not in ALLOWED_OUTCOME_V2_CATS:
            raise ValueError(f"{oid}: invalid outcome_v2 category {cat}")
        rows.append(
            {
                "outcome_v2_id": oid,
                "case_or_region": cid,
                "entity_scope": escope,
                "time_scope": period,
                "epistemic_category": cat,
                "source_ref": src,
                "record_summary": summary,
                "epistemic_limit_and_non_claim": limit,
                "review_status": "agent_checked",
            }
        )
    return rows


def build_feasibility_verdicts() -> list[dict[str, Any]]:
    """Explicit GO / LIMITED GO / STOP verdicts for Track A and Track B1/B2/B3."""
    specs = [
        (
            "VERD_A", "Track A: 区域系统尺度工程量化证据", "GO (用于同辖域多截面系统定位；STOP跨区拼接)",
            "GO",
            "本地已归档原件 H00-01/H00-02(青浦1950s/1985/2000/2000–04)、H00-04(松江1990)、H00-03(周市1956/1990/1999)、M04/M05(上海11片现状vs规划及1,466站)、X03/X04(园区5圩) + 杨素等(2022)全流域锚点(4,944圩/15,566.8km²)。",
            "覆盖全流域单截面、青浦三截面、周市三截面、松江双截面及上海11水利片现状—规划对照；除青浦1985→2000、周市1956→1999、上海M04表内对比外，跨辖域严格分列不拼接。",
            "极高：零额外田野成本，100%可复现并已完成原图/原文核验；直接消除“只见3个微观案例不见区域系统图景”的审稿痛点。",
            "零追加检索成本（仅需作者在CHK清单内复核表5-1护坡细项及高俊峰、陆铭峰2004原页表）。",
        ),
        (
            "VERD_B1", "Track B1: 江平2000年后运行结果与《青浦水务志（2001—2020）》", "LIMITED GO (仅限线下取得2025年12月纸本新志时定向摘录；线上STOP)",
            "LIMITED GO",
            "H05(2025-12-15官方报道)证实《青浦水务志（2001—2020）》已正式成书发行（43.7万字），但目前无任何公开网络全文；定向检索白鹤镇/江平圩2021–2025运行/费用/评价均无命中；但已从H00-02印p.167新获2000年全县“多数圩区仅汛期有人、非汛期失管被盗”关键执行短板实据。",
            "已获全县级2000年运维执行实录与119圩3级筹资框架，但仍缺江平单圩2001+运行日志与6村费用分账。",
            "中：已取得的H00-02全县运维短板可直接增强Results/Discussion；若作者通过复旦/上海渠道线下借阅《青浦水务志（2001—2020）》纸本，可在1–2人日内定向查核白鹤镇/江平圩条，无需重建案例。",
            "线上检索边际收益已归零（STOP）；线下借阅纸本成本低（1–2人日），若未借得则维持2000年后证据停止线完全不影响论文成立。",
        ),
        (
            "VERD_B2", "Track B2: 胜西与周市实际运行、年度考核与灾情结果补证", "LIMITED GO (已补镇域1991/1995/1999汛期行动与灾损；单站考核线上STOP)",
            "LIMITED GO",
            "已从本地归档H00-03 PDF p.187与V02《胜浦镇志·大事记》直接补出：周市1991(3.70m, 34站提前预降, 淹1.2万亩夺丰收)与1999(312mm, 3.99/4.21m, 破袋淹2村, 全镇淹近万亩直损>500万)实录，以及胜浦1954/1991(45电泵排8,809亩)/1995(3.80m统一开泵)/1999(4.28m)实录；公开网络无2000年后胜西/更楼/庙泾单圩运行或五定奖赔原件。",
            "均属镇域汇总历史报告与应急执行记录，能强力支撑“1999同次梅雨下已联圩镇仍受重创”与汛期统一开泵证据，但仍无法拆解至单圩或集体站年度合同履约。",
            "高（既有档案零成本增量）：可直接补充至Section 4.3与Outcome Inventory v2，丰富实证厚度且严守镇域≠单圩边界。",
            "继续公开网络检索单站合同/五定打分无收益（STOP）；获取原件需赴昆山/苏州档案馆线下查阅（高成本，不建议为本小论文启动）。",
        ),
        (
            "VERD_B3", "Track B3: 当代选定圩区规则执行、工程运行与水环境监测结果", "STOP (保留X04 60%施工进度作有限执行注记；停止追索公开监测绩效)",
            "STOP",
            "X04(2025-03-25)提供园区5街道31座老旧泵闸维修与远控改造完成60%之工程执行进度；M00-02(秀洲)经核实纯属2024预算绩效目标(planned_target)；吴江运西(M10/M11)与锡北龙潭浜圩(C1_2022/M12)公开检索均无2022–2026运行日志、整改验收或分圩水质实测数据。",
            "仅有零散工程施工进度与单次座谈报道；独立水文/水质监测数据与履约考核均为0。",
            "低（作为实测绩效）/ 高（作为“实现状态断层”证据）：诚实宣布STOP反而直接坐实本文“当代治理文档密集但运行与绩效可核验性不足”的核心学术发现。",
            "若强求当代监测绩效需向多地水务局申请非公开监测断面与泵站SCADA运行日志（高门槛、跨省审批难、超出当前小论文边界），故果断裁决STOP。",
        ),
    ]
    rows = []
    for vid, track, vlabel, vcode, sources, scope, reuse, cost in specs:
        if vcode not in ALLOWED_VERDICTS:
            raise ValueError(f"{vid}: invalid verdict {vcode}")
        rows.append(
            {
                "verdict_id": vid,
                "workstream": track,
                "verdict_code": vcode,
                "verdict_summary": vlabel,
                "evidence_sources": sources,
                "coverage_and_definition": scope,
                "reusability_for_paper": reuse,
                "marginal_acquisition_cost_and_stop_rule": cost,
            }
        )
    return rows


def main() -> None:
    OUT_SP10B.mkdir(parents=True, exist_ok=True)

    qp_rows, qp_check = build_qingpu_2000_town_polders()
    sh_rows, sh_check = build_shanghai_shuilipian_table()
    sys_inv = build_system_scale_inventory()
    comp_tbl = build_scale_comparability_table()
    out_v2 = build_outcome_evidence_inventory_v2()
    verdicts = build_feasibility_verdicts()

    run_sp08b.write_csv(OUT_SP10B / "qingpu_2000_town_polders.csv", list(qp_rows[0].keys()), qp_rows)
    run_sp08b.write_csv(OUT_SP10B / "shanghai_shuilipian_existing_vs_planned.csv", list(sh_rows[0].keys()), sh_rows)
    run_sp08b.write_csv(OUT_SP10B / "system_scale_evidence_inventory.csv", list(sys_inv[0].keys()), sys_inv)
    run_sp08b.write_csv(OUT_SP10B / "scale_definition_comparability_table.csv", list(comp_tbl[0].keys()), comp_tbl)
    run_sp08b.write_csv(OUT_SP10B / "outcome_evidence_inventory_v2.csv", list(out_v2[0].keys()), out_v2)
    run_sp08b.write_csv(OUT_SP10B / "feasibility_verdicts.csv", list(verdicts[0].keys()), verdicts)

    summary = {
        "system_scale_inventory_count": len(sys_inv),
        "qingpu_2000_towns_count": len(qp_rows),
        "qingpu_2000_check": qp_check,
        "shanghai_zones_count": len(sh_rows),
        "shanghai_check": sh_check,
        "shanghai_water_area_pct_change": round(
            (sh_check["printed"]["planned_water_area_km2"] - sh_check["printed"]["existing_water_area_km2"])
            / sh_check["printed"]["existing_water_area_km2"] * 100.0,
            2,
        ),
        "shanghai_pump_discharge_pct_change": round(
            (sh_check["printed"]["planned_pump_discharge_m3s"] - sh_check["printed"]["existing_pump_discharge_m3s"])
            / sh_check["printed"]["existing_pump_discharge_m3s"] * 100.0,
            2,
        ),
        "qingpu_2000_2004_program_shares_pct": {
            "municipal": round(3730 / 7470 * 100.0, 2),
            "district": round(2241 / 7470 * 100.0, 2),
            "town": round(1499 / 7470 * 100.0, 2),
        },
        "outcome_v2_total": len(out_v2),
        "outcome_v2_by_category": dict(Counter(r["epistemic_category"] for r in out_v2)),
        "monitoring_or_measured_count": sum(1 for r in out_v2 if r["epistemic_category"] == "monitoring_or_measured_data"),
        "causal_effect_count": sum(1 for r in out_v2 if r["epistemic_category"] == "causal_effect"),
        "verdicts": {r["verdict_id"]: r["verdict_code"] for r in verdicts},
    }
    (OUT_SP10B / "sp10b_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
