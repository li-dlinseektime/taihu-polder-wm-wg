"""Prepare clean, manifested, self-contained figure datasets under outputs/sp11b/figure_data/.

Every number is extracted directly from frozen/calibrated repository tables or verified primary PDFs
without manual drift or undocumented transformations.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11b" / "figure_data"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def build_fig1_sites() -> None:
    """Verified approximate town/district centroids from OpenStreetMap Nominatim (ODbL)."""
    rows = [
        {
            "site_id": "S_JP",
            "label_short": "Jiangping\n(Zhaotun, Qingpu)",
            "category": "historical_core",
            "precision_tier": "approximate_town_centroid",
            "lat": 31.2583,
            "lon": 121.0777,
            "osm_ref": "node/14165420338 (Zhaotun, Qingpu)",
            "period_scope": "1999-2000",
        },
        {
            "site_id": "S_SX",
            "label_short": "Shengxi\n(Shengpu, Suzhou)",
            "category": "historical_core",
            "precision_tier": "approximate_town_centroid",
            "lat": 31.3064,
            "lon": 120.8172,
            "osm_ref": "relation/7363883 (Shengpu Subdistrict)",
            "period_scope": "1958-1999",
        },
        {
            "site_id": "S_ZS",
            "label_short": "Miaojing & Genglou\n(Zhoushi, Kunshan)",
            "category": "historical_core",
            "precision_tier": "approximate_town_centroid",
            "lat": 31.4844,
            "lon": 120.9378,
            "osm_ref": "node/1919072105 (Zhoushi Town, Kunshan)",
            "period_scope": "1956-1999",
        },
        {
            "site_id": "S_ST",
            "label_short": "Sangtian\n(Xietang, Suzhou)",
            "category": "historical_counterexample",
            "precision_tier": "approximate_town_centroid",
            "lat": 31.2781,
            "lon": 120.7841,
            "osm_ref": "node/4942585167 (Xietang Subdistrict)",
            "period_scope": "1950-1988",
        },
        {
            "site_id": "S_YX",
            "label_short": "Yunxi Urban Polder\n(Wujiang, Suzhou)",
            "category": "contemporary_mechanism",
            "precision_tier": "district_centroid",
            "lat": 31.1415,
            "lon": 120.6407,
            "osm_ref": "relation/4591879 (Wujiang District)",
            "period_scope": "2025",
        },
        {
            "site_id": "S_LT",
            "label_short": "Longtanbang\n(Xibei, Wuxi)",
            "category": "contemporary_mechanism",
            "precision_tier": "town_centroid",
            "lat": 31.6677,
            "lon": 120.4413,
            "osm_ref": "relation/17054658 (Xibei Town)",
            "period_scope": "2022-2024",
        },
        {
            "site_id": "S_SIP",
            "label_short": "Suzhou Industrial Park\n(Lot B & 5 urban polders)",
            "category": "contemporary_mechanism",
            "precision_tier": "district_centroid",
            "lat": 31.3247,
            "lon": 120.7193,
            "osm_ref": "relation/7363894 (SIP)",
            "period_scope": "2025-2028",
        },
        {
            "site_id": "S_XZ",
            "label_short": "Xiuzhou\n(Jiaxing, 2024 targets)",
            "category": "contemporary_mechanism",
            "precision_tier": "district_centroid",
            "lat": 30.7668,
            "lon": 120.7049,
            "osm_ref": "relation/4590588 (Xiuzhou District)",
            "period_scope": "2024",
        },
        {
            "site_id": "S_SH",
            "label_short": "Shanghai Municipality\n(2023 Guidelines / 2035 Plan)",
            "category": "contemporary_municipal",
            "precision_tier": "municipal_center",
            "lat": 31.2313,
            "lon": 121.4700,
            "osm_ref": "relation/913067 (Shanghai)",
            "period_scope": "2023-2035",
        },
    ]
    write_csv(FDATA / "fig1_case_locations.csv", rows)


def build_fig3_and_s1_data() -> None:
    """Regional engineering transformation data (strictly non-spliced) + external hydrodynamic model (Fig. S1)."""
    # Panel A: Liu & Cai (2023) Figs. 2-3 (verified from 5-page published PDF)
    liu_basin = [
        {"metric": "Polder count", "unit": "count", "y1997": 4944, "y2020": 3195, "pct_change": -35.4, "source": "Liu & Cai (2023) Fig. 2"},
        {"metric": "Enclosed polder area", "unit": "km2", "y1997": 14542, "y2020": 17717, "pct_change": 21.8, "source": "Liu & Cai (2023) Fig. 2"},
        {"metric": "Total drainage discharge", "unit": "m3/s", "y1997": 10332, "y2020": 20664, "pct_change": 100.0, "source": "Liu & Cai (2023) Fig. 2"},
        {"metric": "Urban/township polder area share", "unit": "% of area", "y1997": 40.0, "y2020": 82.0, "pct_change": 105.0, "source": "Liu & Cai (2023) Fig. 3 (reported area share)"},
    ]
    write_csv(FDATA / "fig3a_liu2023_basin_1997_2020.csv", liu_basin)

    # Panel B: Non-spliced same-jurisdiction historical consolidation snapshots
    sp10b_sum = json.loads((ROOT / "outputs" / "sp10b" / "sp10b_summary.json").read_text(encoding="utf-8"))
    qp_2000_n = sp10b_sum["qingpu_2000_check"]["printed"]["polder_count"]
    hist_consol = [
        {"jurisdiction_group": "7 Boundary Counties\n(Gao & Lu, 2004)", "group_id": "G1", "period_label": "Early PRC", "polder_count": 12800, "qualifier": "exact_reported", "source": "Gao & Lu (2004, pp. 204-205)"},
        {"jurisdiction_group": "7 Boundary Counties\n(Gao & Lu, 2004)", "group_id": "G1", "period_label": "1980\n(5,860 km2)", "polder_count": 2600, "qualifier": "exact_reported", "source": "Gao & Lu (2004, pp. 204-205)"},
        {"jurisdiction_group": "Qingpu County\n(Primary archives)", "group_id": "G2", "period_label": "Early 1950s", "polder_count": 2195, "qualifier": "exact_reported", "source": "Qingpu Gazetteer (1986, p. 64)"},
        {"jurisdiction_group": "Qingpu County\n(Primary archives)", "group_id": "G2", "period_label": "1985", "polder_count": 136, "qualifier": "exact_reported", "source": "Qingpu Gazetteer (1986, p. 65)"},
        {"jurisdiction_group": "Qingpu County\n(Primary archives)", "group_id": "G2", "period_label": "End-2000", "polder_count": qp_2000_n, "qualifier": "exact_reported", "source": "Qingpu Gazetteer (2006, Table 5-1)"},
        {"jurisdiction_group": "Songjiang County\n(Primary archive)", "group_id": "G3", "period_label": "Pre-1960s\n(>1,000)", "polder_count": 1000, "qualifier": "lower_bound_gt_1000", "source": "Songjiang Gazetteer (p. 4)"},
        {"jurisdiction_group": "Songjiang County\n(Primary archive)", "group_id": "G3", "period_label": "1990", "polder_count": 135, "qualifier": "exact_reported", "source": "Songjiang Gazetteer (p. 4)"},
        {"jurisdiction_group": "Zhoushi Town\n(Primary archive)", "group_id": "G4", "period_label": "Pre-1956", "polder_count": 127, "qualifier": "exact_reported", "source": "Zhoushi Gazetteer (2002, p. 151)"},
        {"jurisdiction_group": "Zhoushi Town\n(Primary archive)", "group_id": "G4", "period_label": "1956", "polder_count": 9, "qualifier": "exact_reported", "source": "Zhoushi Gazetteer (2002, p. 151)"},
    ]
    write_csv(FDATA / "fig3b_same_jurisdiction_consolidation.csv", hist_consol)

    # Panel C: Shanghai 11 water-control zones (from verified SP-10B table)
    sh_raw = read_csv(ROOT / "outputs" / "sp10b" / "shanghai_shuilipian_existing_vs_planned.csv")
    zone_en = {
        "青松片": "Qingsong",
        "浦南西片": "Punan West",
        "崇明岛片": "Chongming Island",
        "浦南东片": "Punan East",
        "嘉宝北片": "Jiabao North",
        "太南片": "Tainan",
        "太北片": "Taibei",
        "商榻片": "Shangta",
        "淀北片": "Dianbei",
        "蕴南片": "Yunnan",
        "长兴岛片": "Changxing Island",
        "浦东片": "Pudong",
    }
    sh_clean = []
    for r in sh_raw:
        zn = r["water_control_zone"]
        sh_clean.append({
            "zone_zh": zn,
            "zone_en": zone_en.get(zn, zn),
            "existing_polders": int(r["existing_polder_count"]),
            "planned_polders": int(r["planned_polder_count"]),
            "existing_area_km2": float(r["existing_area_km2"]),
            "planned_area_km2": float(r["planned_area_km2"]),
            "existing_water_km2": float(r["existing_water_area_km2"]),
            "planned_water_km2": float(r["planned_water_area_km2"]),
            "existing_pump_m3s": float(r["existing_pump_discharge_m3s"]),
            "planned_pump_m3s": float(r["planned_pump_discharge_m3s"]),
        })
    write_csv(FDATA / "fig3c_shanghai_zones_existing_vs_planned.csv", sh_clean)

    # Fig. S1: External hydrodynamic model water-level impacts (Liu & Cai 2023, Table 1)
    model_rows = [
        {"station_en": "Fengqiao", "station_zh": "枫桥", "zone_en": "Yangcheng-Dianmao", "water_level_rise_cm": 35, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Chenmu", "station_zh": "陈墓", "zone_en": "Yangcheng-Dianmao", "water_level_rise_cm": 27, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Jiaxing", "station_zh": "嘉兴", "zone_en": "Hangjiahu", "water_level_rise_cm": 22, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Wuxi", "station_zh": "无锡", "zone_en": "Wuchengxiyu", "water_level_rise_cm": 21, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Wangjiangjing", "station_zh": "王江泾", "zone_en": "Hangjiahu", "water_level_rise_cm": 20, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Pingwang", "station_zh": "平望", "zone_en": "Taipu River", "water_level_rise_cm": 11, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Chenshu", "station_zh": "陈墅", "zone_en": "Wuchengxiyu", "water_level_rise_cm": 9, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Linqiao", "station_zh": "琳桥", "zone_en": "Wangyu River", "water_level_rise_cm": 5, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
        {"station_en": "Lake Taihu", "station_zh": "太湖", "zone_en": "Lake Taihu", "water_level_rise_cm": 4, "source": "Liu & Cai (2023) Table 1 (external hydrodynamic model)"},
    ]
    write_csv(FDATA / "figs1_liu2023_table1_external_model.csv", model_rows)


def build_fig4_jiangping_data() -> None:
    """Jiangping 1999-2000 verified metrics & 6-village schematic 4m sluice distribution."""
    jp = json.loads((ROOT / "outputs" / "sp09a" / "jiangping_metrics_derived.json").read_text(encoding="utf-8"))
    (FDATA / "fig4_jiangping_metrics.json").write_text(json.dumps(jp, ensure_ascii=False, indent=2), encoding="utf-8")

    # Verified row-by-row from Qingpu Water Conservancy Gazetteer (2006), Tables 5-3-2 & 5-3-3 (pp. 190-191)
    sluices = [
        {"village_en": "Nanshan", "pre2000_protection": "Undefended", "new_4m_sluices_2000": 3, "pre2000_4m_sluices": 0, "note": "Newly defended village"},
        {"village_en": "Caijia", "pre2000_protection": "Undefended", "new_4m_sluices_2000": 2, "pre2000_4m_sluices": 0, "note": "Newly defended village"},
        {"village_en": "Taiping", "pre2000_protection": "Partial (old polder)", "new_4m_sluices_2000": 2, "pre2000_4m_sluices": 2, "note": "Existing old sluices + 2 new"},
        {"village_en": "Wuxiang", "pre2000_protection": "Partial (old polder)", "new_4m_sluices_2000": 1, "pre2000_4m_sluices": 0, "note": "1 new 4m sluice"},
        {"village_en": "Nanxing", "pre2000_protection": "Partial (old polder)", "new_4m_sluices_2000": 0, "pre2000_4m_sluices": 2, "note": "2 prior sluices (1988-1994)"},
        {"village_en": "Jiangjia", "pre2000_protection": "Undefended", "new_4m_sluices_2000": 0, "pre2000_4m_sluices": 0, "note": "Unlisted in Table 5-3-2"},
    ]
    write_csv(FDATA / "fig4_jiangping_village_sluices.csv", sluices)


def build_fig5_cross_case_data() -> None:
    """Cross-case quantitative profiles: Financing (A), 1999 Drainage Station Ownership (B), Zhoushi Cost Panel (C)."""
    # Panel A: Construction Financing Composition (verified closures)
    fin = [
        {"case_label": "Shengxi North (1976)\n5,000 mu sub-polder\n0.3566M CNY + 214k gong", "source_tier": "Upper-tier public (County)", "amount_10k_cny": 11.21, "share_pct": 31.44},
        {"case_label": "Shengxi North (1976)\n5,000 mu sub-polder\n0.3566M CNY + 214k gong", "source_tier": "Commune & brigade", "amount_10k_cny": 7.95, "share_pct": 22.29},
        {"case_label": "Shengxi North (1976)\n5,000 mu sub-polder\n0.3566M CNY + 214k gong", "source_tier": "Production team pooling", "amount_10k_cny": 11.50, "share_pct": 32.25},
        {"case_label": "Shengxi North (1976)\n5,000 mu sub-polder\n0.3566M CNY + 214k gong", "source_tier": "Member self-financing", "amount_10k_cny": 5.00, "share_pct": 14.02},
        {"case_label": "Jiangping Main (2000)\n6-village consolidation\n7.446M CNY (Qingkun excl.)", "source_tier": "Municipal subsidy", "amount_10k_cny": 372.30, "share_pct": 50.00},
        {"case_label": "Jiangping Main (2000)\n6-village consolidation\n7.446M CNY (Qingkun excl.)", "source_tier": "County subsidy", "amount_10k_cny": 223.38, "share_pct": 30.00},
        {"case_label": "Jiangping Main (2000)\n6-village consolidation\n7.446M CNY (Qingkun excl.)", "source_tier": "Town self-raised", "amount_10k_cny": 148.92, "share_pct": 20.00},
    ]
    write_csv(FDATA / "fig5a_construction_financing.csv", fin)

    # Panel B: 1999 Comparable Active Drainage-Capable Fixed Stations (directly read from SP-08B/09A verified counts)
    own = [
        {"polder_label": "Miaojing\n(Zhoushi, Kunshan)", "state_count": 8, "collective_count": 0, "total_drainage_capable": 8, "excluded_pure_irr_collective": 6, "state_pct": 100.0},
        {"polder_label": "Genglou\n(Zhoushi, Kunshan)", "state_count": 6, "collective_count": 1, "total_drainage_capable": 7, "excluded_pure_irr_collective": 0, "state_pct": 85.7},
        {"polder_label": "Shengxi\n(Shengpu, Suzhou)", "state_count": 1, "collective_count": 4, "total_drainage_capable": 5, "excluded_pure_irr_collective": 2, "state_pct": 20.0},
    ]
    write_csv(FDATA / "fig5b_1999_station_ownership.csv", own)

    # Panel C: Extract Zhoushi 1989-1999 cost panel directly from outputs/sp08b/zhoushi_cost_panel.csv
    z_rows = read_csv(ROOT / "outputs" / "sp08b" / "zhoushi_cost_panel.csv")
    by_key = {(r["account"], r["metric"]): r for r in z_rows}
    panel_rows = []
    for yr in range(1989, 2000):
        ys = str(yr)
        panel_rows.append({
            "year": yr,
            "gl_irr_cost_cny_mu": float(by_key[("ENT_ACC_ZS_GL_STATION", "unit_irrigation_water_fee_cost")][ys]),
            "mj_irr_cost_cny_mu": float(by_key[("ENT_ACC_ZS_MJ_STATION", "unit_irrigation_water_fee_cost")][ys]),
            "gl_drain_cost_cny_mu": float(by_key[("ENT_ACC_ZS_GL_LIANWEI", "unit_drainage_operating_cost")][ys]),
            "mj_drain_cost_cny_mu": float(by_key[("ENT_ACC_ZS_MJ_LIANWEI", "unit_drainage_operating_cost")][ys]),
            "gl_irr_area_mu": float(by_key[("ENT_ACC_ZS_GL_STATION", "annual_irrigated_area")][ys]),
            "mj_irr_area_mu": float(by_key[("ENT_ACC_ZS_MJ_STATION", "annual_irrigated_area")][ys]),
            "gl_elec_kwh_mu": float(by_key[("ENT_ACC_ZS_GL_STATION", "irrigation_electricity_per_mu")][ys]),
            "mj_elec_kwh_mu": float(by_key[("ENT_ACC_ZS_MJ_STATION", "irrigation_electricity_per_mu")][ys]),
        })
    assert len(panel_rows) == 11, f"Expected 11 years for Zhoushi panel, got {len(panel_rows)}"
    write_csv(FDATA / "fig5c_zhoushi_cost_panel_1989_1999.csv", panel_rows)


def build_fig6_synthesis_data() -> None:
    """Semantically grouped WM-WG pairing table for Fig. 6 derived from outputs/sp09b/wm_wg_paired_reconstruction.csv."""
    paired = read_csv(ROOT / "outputs" / "sp09b" / "wm_wg_paired_reconstruction.csv")
    # Programmatic verification of raw counts
    counts = {
        "total_paired_rows": len(paired),
        "explicit": sum(1 for r in paired if r["alignment_status"] == "paired_explicit"),
        "bounded_scope": sum(1 for r in paired if r["alignment_status"] == "paired_bounded_scope"),
        "candidate": sum(1 for r in paired if r["alignment_status"] == "paired_candidate"),
        "wm_unpaired": sum(1 for r in paired if r["alignment_status"] == "wm_only_unpaired"),
        "wg_unpaired": sum(1 for r in paired if r["alignment_status"] == "wg_only_unpaired"),
    }
    (FDATA / "fig6_raw_pairing_counts.json").write_text(json.dumps(counts, indent=2), encoding="utf-8")

    # Semantically consolidated historical WM->WG links (full 55-row table retained in Supplementary Table S3)
    hist_links = [
        {
            "link_group_id": "HL_01",
            "wm_node": "Capital consolidation &\nupgrading projects",
            "wg_node": "Multi-tier public &\ncollective financing",
            "cases": "Shengxi (1976); Jiangping (2000); Qingpu 119 polders; Sangtian (1960s/76)",
            "merged_relation_ids": "REL_D_005(x5); REL_D_009; REL_D_002; REL_D_003",
            "structural_status": "evidenced",
            "operational_status": "partial_construction_only",
            "outcome_status": "mixed_counterexample",
            "note": "Closed financing documented; Sangtian 1960s 'minimal effect'; closure != efficiency",
        },
        {
            "link_group_id": "HL_02",
            "wm_node": "Perimeter dikes &\ncross-village enclosures",
            "wg_node": "Town-county planning &\ninter-village committee",
            "cases": "Jiangping (1999-2000) + separate Qingkun dike; Xietang (1950)",
            "merged_relation_ids": "REL_08B_001; REL_08B_002; REL_08B_003; REL_D_010; REL_D_001",
            "structural_status": "evidenced",
            "operational_status": "unrecorded_post_2000",
            "outcome_status": "unrecorded_post_2000",
            "note": "Event co-occurrence verified; post-2000 committee operation unrecorded",
        },
        {
            "link_group_id": "HL_03",
            "wm_node": "Joint-polder drainage\nstation clusters (1999)",
            "wg_node": "Divergent state vs.\ncollective ownership",
            "cases": "Zhoushi (14/15 state) vs. Shengxi (4/5 collective)",
            "merged_relation_ids": "REL_D_006(x2); REL_D_007(x2); REL_D_008(drainage)",
            "structural_status": "evidenced_divergent",
            "operational_status": "town_flood_only_no_station_log",
            "outcome_status": "counterexample_1999_breach",
            "note": "Ownership != dispatch authority; 1991/95 town pumping; 1999 Zhoushi breach",
        },
        {
            "link_group_id": "HL_04",
            "wm_node": "Localized irrigation\n& dual-scale costs",
            "wg_node": "Village collective stations\n& dual accounting units",
            "cases": "Zhoushi Miaojing (6/6 collective irr.) & 1989-99 cost panel",
            "merged_relation_ids": "REL_D_008(irrigation); REL_D_017(candidate)",
            "structural_status": "evidenced",
            "operational_status": "unrecorded",
            "outcome_status": "nominal_ledger_only",
            "note": "1996-99 identical nominal costs remain unverified hypothesis",
        },
        {
            "link_group_id": "HL_05",
            "wm_node": "Routine year-round\nO&M & gate dispatch",
            "wg_node": "Township water agencies &\nformal contracting rules",
            "cases": "Shengpu & Zhoushi (31-32 staff; 'five-fixed'); Qingpu 145 polders (2000)",
            "merged_relation_ids": "REL_08B_004; REL_08B_005; REL_D_012; REL_D_013",
            "structural_status": "bounded_scope_rule",
            "operational_status": "county_deficit_recorded",
            "outcome_status": "unrecorded",
            "note": "Qingpu 2000 off-season neglect & theft; station-level logs unrecorded",
        },
    ]
    write_csv(FDATA / "fig6a_historical_grouped_links.csv", hist_links)

    # Independent contemporary mechanisms (strictly separated from historical lineage)
    contemp = [
        {
            "mech_id": "CM_01",
            "realization_state": "Statutory baseline",
            "case_label": "Taihu Basin (2011)",
            "wm_scope": "Consolidation & external water area limits",
            "wg_instrument": "Regulations Art. 45 (Decree 604)",
            "structural_status": "prescribed_law",
            "operational_status": "not_assessed_from_trend",
            "outcome_status": "not_available",
        },
        {
            "mech_id": "CM_02",
            "realization_state": "Reported action",
            "case_label": "Wujiang Yunxi (2025) &\nSIP 31 stations (2025)",
            "wm_scope": "Urban flood/dispatch bottlenecks; 60% station repair",
            "wg_instrument": "Multi-tier post-typhoon consultation; pre-flood retrofit",
            "structural_status": "evidenced",
            "operational_status": "consultation_and_repair_not_dispatch",
            "outcome_status": "not_available",
        },
        {
            "mech_id": "CM_03",
            "realization_state": "Prescribed rule",
            "case_label": "Shanghai Guidelines (2023) &\nXibei Longtanbang (2022)",
            "wm_scope": "Zone dispatch + water exchange; 24h village flood targets",
            "wg_instrument": "Tiered mandatory/recommended clauses; village chief roster",
            "structural_status": "evidenced",
            "operational_status": "unrecorded",
            "outcome_status": "not_available",
        },
        {
            "mech_id": "CM_04",
            "realization_state": "Ex-ante plan / budget",
            "case_label": "Shanghai Plan (2023-35) &\nXiuzhou Budget (2024)",
            "wm_scope": "302->270 polders, +15.48% water area; 6-polder targets",
            "wg_instrument": "Long-term governance reform + RCS linkage; 111.1M budget",
            "structural_status": "evidenced",
            "operational_status": "future_or_ex_ante",
            "outcome_status": "not_available",
        },
        {
            "mech_id": "CM_05",
            "realization_state": "Signed contract",
            "case_label": "SIP Lot B O&M\n(2027-2028 term)",
            "wm_scope": "33 bundled drainage + water-environment facilities",
            "wg_instrument": "13.82M CNY public procurement service contract",
            "structural_status": "evidenced",
            "operational_status": "term_not_started",
            "outcome_status": "not_available",
        },
    ]
    write_csv(FDATA / "fig6b_contemporary_mechanisms.csv", contemp)


def main() -> None:
    FDATA.mkdir(parents=True, exist_ok=True)
    build_fig1_sites()
    build_fig3_and_s1_data()
    build_fig4_jiangping_data()
    build_fig5_cross_case_data()
    build_fig6_synthesis_data()
    print("All SP-11B figure datasets built cleanly under:", FDATA)


if __name__ == "__main__":
    main()
