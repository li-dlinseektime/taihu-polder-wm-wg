"""Build dynamically verified SP-11C figure datasets and traceable Fig. 6/7 aggregation map.

Key SP-11C scientific calibrations enforced programmatically:
1. Dynamic pairing counts computed directly from frozen outputs/sp09b/wm_wg_paired_reconstruction.csv:
   paired_explicit=24, paired_bounded_scope=5, paired_candidate=8, wm_only_unpaired=13, wg_only_unpaired=5
   (total=55, paired=37, unpaired=18, distinct relation_id=25). Zero hardcoded summary numbers.
2. Complete 1-to-1 programmatic traceability of all 37 paired rows into non-conflated Fig. 6 (Historical, 8 rows)
   and Fig. 7 (Contemporary, 7 rows) groupings, preventing every conflation flagged in SP-11C Section 2B.
3. Temporal/factual consistency: Qingpu 2,195 anchored to early 1950s (never locked to 1949); Jiangjia marked
   'unlisted_in_table_5_3_2' (no unconditional zero); 180.2 mm marked design criterion; 1996-99 identical nominal
   irrigation costs distinguished as observed fact vs unverified institutional cause.
"""

from __future__ import annotations

import csv
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FDATA = ROOT / "outputs" / "sp11c" / "figure_data"
OUT = ROOT / "outputs" / "sp11c"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def sync_gis_vectors() -> None:
    """Copy verified open-licensed Natural Earth CC0 & OSM ODbL GeoJSON layers cleanly into sp11c."""
    src_gis = ROOT / "outputs" / "sp11b" / "figure_data" / "gis"
    dst_gis = FDATA / "gis"
    dst_gis.mkdir(parents=True, exist_ok=True)
    for p in src_gis.glob("*.geojson"):
        shutil.copy2(p, dst_gis / p.name)
    shutil.copy2(ROOT / "outputs" / "sp11b" / "figure_data" / "fig1_case_locations.csv", FDATA / "fig1_case_locations.csv")


def build_regional_and_case_datasets() -> None:
    # Fig. 3A, 3C, Fig. S1 copied directly from verified SP-11B bound data
    for fname in (
        "fig3a_liu2023_basin_1997_2020.csv",
        "fig3c_shanghai_zones_existing_vs_planned.csv",
        "figs1_liu2023_table1_external_model.csv",
        "fig4_jiangping_metrics.json",
        "fig5a_construction_financing.csv",
        "fig5b_1999_station_ownership.csv",
        "fig5c_zhoushi_cost_panel_1989_1999.csv",
    ):
        shutil.copy2(ROOT / "outputs" / "sp11b" / "figure_data" / fname, FDATA / fname)

    # Fig. 3B: Consistent temporal labels ('Early 1950s' for Qingpu 2,195; explicit lower-bound flag for Songjiang >1,000)
    sp10b_sum = json.loads((ROOT / "outputs" / "sp10b" / "sp10b_summary.json").read_text(encoding="utf-8"))
    qp_2000_n = int(sp10b_sum["qingpu_2000_check"]["printed"]["polder_count"])
    hist_consol = [
        {"jurisdiction_group": "7 Boundary Counties", "group_id": "G1", "period_label": "Early PRC", "polder_count": 12800, "qualifier": "exact_reported", "source": "Gao & Lu (2004, pp. 204-205)"},
        {"jurisdiction_group": "7 Boundary Counties", "group_id": "G1", "period_label": "1980", "polder_count": 2600, "qualifier": "exact_reported", "source": "Gao & Lu (2004, pp. 204-205; 5,860 km2)"},
        {"jurisdiction_group": "Qingpu County", "group_id": "G2", "period_label": "Early 1950s", "polder_count": 2195, "qualifier": "exact_reported", "source": "Qingpu Gazetteer (1986, p. 64)"},
        {"jurisdiction_group": "Qingpu County", "group_id": "G2", "period_label": "1985", "polder_count": 136, "qualifier": "exact_reported", "source": "Qingpu Gazetteer (1986, p. 65)"},
        {"jurisdiction_group": "Qingpu County", "group_id": "G2", "period_label": "End-2000", "polder_count": qp_2000_n, "qualifier": "exact_reported", "source": "Qingpu Gazetteer (2006, Table 5-1)"},
        {"jurisdiction_group": "Songjiang County", "group_id": "G3", "period_label": "Pre-1960s", "polder_count": 1000, "qualifier": "lower_bound_gt_1000", "source": "Songjiang Gazetteer (p. 4; '>1,000')"},
        {"jurisdiction_group": "Songjiang County", "group_id": "G3", "period_label": "1990", "polder_count": 135, "qualifier": "exact_reported", "source": "Songjiang Gazetteer (p. 4)"},
        {"jurisdiction_group": "Zhoushi Town", "group_id": "G4", "period_label": "Pre-1956", "polder_count": 127, "qualifier": "exact_reported", "source": "Zhoushi Gazetteer (2002, p. 151)"},
        {"jurisdiction_group": "Zhoushi Town", "group_id": "G4", "period_label": "1956", "polder_count": 9, "qualifier": "exact_reported", "source": "Zhoushi Gazetteer (2002, p. 151)"},
    ]
    write_csv(FDATA / "fig3b_same_jurisdiction_consolidation.csv", hist_consol)

    # Fig. 4B: Jiangjia explicitly encoded as unlisted_in_register (NOT unconditional zero!)
    sluices = [
        {"village_en": "Nanshan", "pre2000_protection": "Undefended", "pre2000_4m_sluices": "0", "new_4m_sluices_2000": "3", "register_status": "listed", "note": "Newly defended village"},
        {"village_en": "Caijia", "pre2000_protection": "Undefended", "pre2000_4m_sluices": "0", "new_4m_sluices_2000": "2", "register_status": "listed", "note": "Newly defended village"},
        {"village_en": "Taiping", "pre2000_protection": "Partial (old polder)", "pre2000_4m_sluices": "2", "new_4m_sluices_2000": "2", "register_status": "listed", "note": "2 prior sluices (1988-94) + 2 new"},
        {"village_en": "Wuxiang", "pre2000_protection": "Partial (old polder)", "pre2000_4m_sluices": "0", "new_4m_sluices_2000": "1", "register_status": "listed", "note": "1 new 4 m sluice"},
        {"village_en": "Nanxing", "pre2000_protection": "Partial (old polder)", "pre2000_4m_sluices": "2", "new_4m_sluices_2000": "0", "register_status": "listed_pre2000_only", "note": "2 prior sluices (1988-94); no new entry in Table 5-3-2"},
        {"village_en": "Jiangjia", "pre2000_protection": "Undefended", "pre2000_4m_sluices": "", "new_4m_sluices_2000": "", "register_status": "unlisted_in_table_5_3_2", "note": "Not listed in Table 5-3-2 (not plotted as unconditional zero)"},
    ]
    write_csv(FDATA / "fig4_jiangping_village_sluices.csv", sluices)


def build_fig6_fig7_and_aggregation_map() -> dict[str, object]:
    """Dynamically audit all 55 rows and build non-conflated Fig. 6 (Historical) & Fig. 7 (Contemporary)."""
    paired = read_csv(ROOT / "outputs" / "sp09b" / "wm_wg_paired_reconstruction.csv")
    cnt = Counter(r["alignment_status"] for r in paired)
    distinct_rels = sorted({r["relation_id"] for r in paired if r["relation_id"].strip()})

    counts = {
        "source_file": "outputs/sp09b/wm_wg_paired_reconstruction.csv",
        "total_records": len(paired),
        "paired_total": cnt["paired_explicit"] + cnt["paired_bounded_scope"] + cnt["paired_candidate"],
        "unpaired_total": cnt["wm_only_unpaired"] + cnt["wg_only_unpaired"],
        "paired_explicit": cnt["paired_explicit"],
        "paired_bounded_scope": cnt["paired_bounded_scope"],
        "paired_candidate": cnt["paired_candidate"],
        "wm_only_unpaired": cnt["wm_only_unpaired"],
        "wg_only_unpaired": cnt["wg_only_unpaired"],
        "distinct_relation_ids_count": len(distinct_rels),
        "distinct_relation_ids": distinct_rels,
    }
    # Assert exact consistency with frozen baseline
    assert counts["total_records"] == 55
    assert counts["paired_explicit"] == 24
    assert counts["paired_bounded_scope"] == 5
    assert counts["paired_candidate"] == 8
    assert counts["wm_only_unpaired"] == 13
    assert counts["wg_only_unpaired"] == 5
    assert counts["distinct_relation_ids_count"] == 25
    (FDATA / "fig6_raw_pairing_counts.json").write_text(json.dumps(counts, indent=2), encoding="utf-8")

    # Helper to look up pair_keys & evidence_ids dynamically from the frozen 55-row matrix
    by_pk = {r["pair_key"]: r for r in paired}

    def collect_group(pair_keys: list[str]) -> tuple[str, str, str, int]:
        rels, evs = [], []
        for pk in pair_keys:
            row = by_pk[pk]
            if row["relation_id"] and row["relation_id"] not in rels:
                rels.append(row["relation_id"])
            for ev in json.loads(row["evidence_ids"]):
                if ev not in evs:
                    evs.append(ev)
        return "; ".join(pair_keys), "; ".join(rels), "; ".join(evs), len(pair_keys)

    # --- Fig. 6: Strictly Non-Conflated Historical Core & Counterexample Pairings (8 rows) ---
    hist_specs = [
        (
            "HG_01",
            "Capital engineering\nconsolidation projects",
            "Multi-tier public &\ncollective financing",
            "Shengxi North (1976); Jiangping Main (2000); Sangtian (1960s/76)",
            "Project-level capital assembly only",
            "evidenced", "build_only", "sangtian_counterex",
            [
                "REL_D_005__WM_007__WG_006", "REL_D_005__WM_007__WG_007", "REL_D_005__WM_007__WG_008",
                "REL_D_005__WM_007__WG_009", "REL_D_005__WM_007__WG_009B",
                "REL_D_009__WM_C01__WG_C01", "REL_D_002__WM_002__WG_002", "REL_D_003__WM_003__WG_003",
            ],
            "OUT2_02; OUT2_15",
            "Capital closure verifies funding mobilization only; Sangtian 1960s reported 'minimal effect'.",
        ),
        (
            "HG_02",
            "Jiangping 6-village\nconsolidation (1999–2000)",
            "Town–county design &\n6-village committee",
            "Jiangping Polder, Zhaotun, Qingpu (isolated from Qingkun dike)",
            "Same-unit event; post-2000 stop-line",
            "evidenced", "unrecorded_post_2000", "unrecorded_post_2000",
            [
                "REL_08B_001__WM_08B_JP_02__WG_08B_JP_01",
                "REL_08B_003__WM_08B_JP_04__WG_08B_JP_03",
                "REL_D_010__WM_C01__WG_C02",
            ],
            "OUT2_01; OUT2_11; OUT2_12; OUT2_17",
            "Separate from Qingkun boundary dike & Qingpu county O&M deficit; post-2000 offline gazetteer unavailable.",
        ),
        (
            "HG_03",
            "Qingkun regional\nboundary dike (7.1 km)",
            "Zhaotun Town separate\ndike delivery (>0.8M CNY)",
            "Qingsong regional boundary line, Zhaotun (1999–2000)",
            "Concurrent regional dike (separate)",
            "evidenced", "build_delivered", "unrecorded_post_2000",
            ["REL_08B_002__WM_08B_JP_03__WG_08B_JP_02"],
            "OUT2_17",
            "Excluded from Jiangping 7.446M CNY main budget and kept distinct from Jiangping internal committee.",
        ),
        (
            "HG_04",
            "Early small-polder\ndike repair (120+ units)",
            "Sub-township relief\ncommittees & grain-for-work",
            "Xietang 5 sub-townships (1950; pre-1959, not Sangtian)",
            "Pre-1959 Xietang scope only",
            "evidenced", "relief_build_1950", "unrecorded",
            ["REL_D_001__WM_001__WG_001"],
            "none_applicable",
            "Strictly scoped to 1950 Xietang; NOT projected onto Sangtian (transferred into Xietang in April 1959).",
        ),
        (
            "HG_05",
            "Drainage-capable fixed\npump stations (1999)",
            "Divergent state vs.\ncollective ownership",
            "Zhoushi (14/15 state) vs. Shengxi (4/5 collective)",
            "Static registry (≠ dispatch; town flood ≠ polder attribution)",
            "evidenced_divergent", "town_flood_no_stn_log", "polder_unrecorded_town_breach_ctx",
            [
                "REL_D_006__WM_010__WG_010", "REL_D_006__WM_010__WG_011",
                "REL_D_007__WM_012__WG_013", "REL_D_007__WM_012__WG_014",
                "REL_D_008__WM_013__WG_015",
            ],
            "OUT2_07; OUT2_08; OUT2_13 (town-level context only); OUT2_18",
            "Ownership registry does not verify dispatch authority; Zhoushi 1999 town-wide flood breach is NOT attributed to Miaojing/Genglou ownership.",
        ),
        (
            "HG_06",
            "Localized pure-irrigation\npump stations (1999)",
            "Village collective\nasset ownership",
            "Zhoushi Miaojing (6/6 collective); Sangtian (4 village stations)",
            "Explicit static ownership registry",
            "evidenced", "unrecorded", "unrecorded",
            ["REL_D_008__WM_013__WG_016", "REL_D_004__WM_005__WG_005"],
            "OUT2_18",
            "Separated from REL_D_017 candidate cost hypothesis; Sangtian Beidahuang drainage pump ownership remains unrecorded.",
        ),
        (
            "HG_07",
            "Single-station irrigation\nvs. polder drainage costs",
            "Dual-scale accounting &\n1996–99 price convergence",
            "Zhoushi Genglou & Miaojing panel (1989–1999)",
            "Candidate institutional link (REL_D_017)",
            "candidate_only", "unrecorded", "nominal_ledger_only",
            ["REL_D_017__WM_014__WG_017", "REL_D_017__WM_015__WG_017"],
            "OUT2_16",
            "1996–99 identical nominal unit costs are an observed ledger fact; their institutional cause remains an unverified candidate hypothesis.",
        ),
        (
            "HG_08",
            "Routine canal upkeep &\nstation O&M custody",
            "Township water agencies,\nrules & county O&M record",
            "Shengpu & Zhoushi town rules; Qingpu 145-polder county record (2000)",
            "Bounded upper-tier scope (≠ Jiangping)",
            "bounded_scope_rule", "county_om_deficit_qp", "unrecorded",
            [
                "REL_08B_004__WM_011__WG_08B_SX_01",
                "REL_08B_005__WM_016__WG_08B_ZS_01",
                "REL_D_012__WM_011__WG_012",
                "REL_D_013__WM_016__WG_018A",
            ],
            "OUT2_06 (county-wide Qingpu); OUT2_18",
            "Qingpu 2000 off-season neglect & theft is a county-level record across 145 polders and is NOT inferred as failure of Jiangping's committee.",
        ),
    ]

    # --- Fig. 7: Independent Contemporary Urbanized Polder Mechanisms by Realization State (7 rows) ---
    contemp_specs = [
        (
            "CM_01",
            "Statutory baseline",
            "Taihu Basin (2011, effective Nov 2011)",
            "Controls on polder consolidation, standards & external water-surface area",
            "Taihu Basin Regulations Art. 45 (State Council Decree 604)",
            "prescribed_law", "not_inferred_from_trend", "not_available",
            [],
            "LAW_2011_604",
            "OUT2_20",
            "Aggregate 1997–2020 basin trends span pre- and post-2011 periods and do not test statutory enforcement.",
        ),
        (
            "CM_02",
            "Reported consultation",
            "Wujiang Yunxi Urban Polder (Aug 2025)",
            "Post-typhoon dike, sluice, drainage & dispatch bottleneck review",
            "District–town–village–expert post-typhoon symposium (13 Aug 2025)",
            "evidenced", "consultation_only_not_dispatch", "not_available",
            ["REL_08B_006__WM_08B_M10_01__WG_08B_M10_01"],
            "",
            "OUT2_09; OUT2_19",
            "Verifies actual multi-tier consultation activity only; does NOT constitute gate/pump dispatch logs or permanent institutionalization.",
        ),
        (
            "CM_03",
            "Reported build progress",
            "Suzhou Industrial Park (Mar 2025)",
            "Pre-flood repair & remote-automation retrofit across 31 gate-pump stations",
            "Official engineering progress report (5 subdistricts, 17.2 km²)",
            "evidenced", "work_volume_60pct_not_stations", "not_available",
            [],
            "X04",
            "OUT2_10; OUT2_19",
            "60% of total repair work volume completed (NOT 60% of stations completed and NOT verified flood-season operating performance).",
        ),
        (
            "CM_04",
            "Prescribed rules",
            "Shanghai Guidelines (2023) & Wuxi Xibei Plan (2022)",
            "Zone dispatch + ecological water exchange; Longtanbang 24 h flood target",
            "Mandatory/recommended technical clauses (DB31); village flood roster",
            "evidenced", "unrecorded", "not_available",
            ["REL_D_015__WM_C05__WG_C05", "REL_D_016__WM_C07__WG_C08"],
            "",
            "OUT2_05; OUT2_19",
            "Formal operational rules & emergency plans only; excludes Tier-3 polders automatically; dispatch execution logs unavailable.",
        ),
        (
            "CM_05",
            "Ex-ante plan / budget",
            "Shanghai Plan (2023–35) & Jiaxing Xiuzhou (2024)",
            "302→270 nested polders (+15.48% water area); 6-polder targets (≥49 m³/s)",
            "Township oversight + RCS linkage; 111.1M CNY earmarked budget",
            "bounded_scope_rule", "ex_ante_unexecuted", "not_available",
            ["REL_D_014__WM_C04__WG_C04"],
            "M00-02",
            "OUT2_05; OUT2_19",
            "Long-term spatial plan and ex-ante fiscal targets strictly distinguished from implemented actions or biophysical outcomes.",
        ),
        (
            "CM_06",
            "Signed future contract",
            "SIP Lot B O&M Contract (2027–2028 term)",
            "33 bundled drainage & eastern water-environment facilities (incl. 8 Shengpu stations)",
            "13.82M CNY public procurement service contract (signed Dec 2026)",
            "evidenced", "future_term_not_started", "not_available",
            ["REL_D_011__WM_LOT__WG_C06", "REL_D_011__WM_LOT__WG_C07"],
            "",
            "OUT2_19",
            "Signed contract prior to 2027–2028 execution; Shengpu Subdistrict Urban Polder is NOT equated spatially with historical Shengxi.",
        ),
        (
            "CM_07",
            "Unverified candidates",
            "Xibei Flood–EOD (2022/24) & Baihe Draft (2022)",
            "Longtanbang polder vs. river EOD overlap; nested Renzi Tier-3 draft",
            "Cross-document candidate links excluded from supported findings",
            "candidate_only", "unverified", "not_available",
            [
                "REL_D_019__WM_C07__WG_C08", "REL_D_019__WM_C07__WG_C09",
                "REL_D_019__WM_C08__WG_C08", "REL_D_019__WM_C08__WG_C09",
                "REL_D_018__WM_C02__WG_C03",
            ],
            "",
            "OUT2_19",
            "Candidate hypotheses retained transparently in mapping and excluded from supported empirical claims; Baihe 2022 PDF inaccessible.",
        ),
    ]

    # Build Fig. 6 CSV, Fig. 7 CSV, and unified traceable mapping CSV verifying 100% of all 37 paired rows!
    fig6_rows = []
    fig7_rows = []
    map_rows = []
    covered_pair_keys: list[str] = []

    for gid, wm, wg, cases, scope, s_st, o_st, r_st, pks, outs, note in hist_specs:
        pk_str, rel_str, ev_str, n_pk = collect_group(pks)
        covered_pair_keys.extend(pks)
        fig6_rows.append({
            "group_id": gid, "wm_node": wm, "wg_node": wg, "cases": cases, "scope_note": scope,
            "structural_status": s_st, "operational_status": o_st, "outcome_status": r_st,
            "paired_row_count": n_pk, "relation_ids": rel_str, "evidence_ids": ev_str, "outcome_ids": outs, "note": note,
        })
        map_rows.append({
            "figure_id": "Fig. 6", "group_id": gid, "layer": "historical_1950_2000",
            "group_label": f"{wm.replace(chr(10), ' ')} <-> {wg.replace(chr(10), ' ')}",
            "paired_row_count": n_pk, "pair_keys": pk_str, "relation_ids": rel_str,
            "evidence_or_source_ids": ev_str, "outcome_ids": outs, "boundary_and_non_conflation_rule": note,
        })

    for mid, rstate, jur, wm_sc, wg_in, s_st, o_st, r_st, pks, extra_src, outs, note in contemp_specs:
        pk_str, rel_str, ev_str, n_pk = collect_group(pks) if pks else ("(external_statute_or_report)", "", "", 0)
        if extra_src:
            ev_str = f"{ev_str}; {extra_src}".strip("; ")
        covered_pair_keys.extend(pks)
        fig7_rows.append({
            "mech_id": mid, "realization_state": rstate, "jurisdiction_period": jur,
            "wm_scope": wm_sc, "wg_instrument": wg_in,
            "structural_status": s_st, "operational_status": o_st, "outcome_status": r_st,
            "paired_row_count": n_pk, "relation_ids": rel_str, "evidence_or_source_ids": ev_str, "outcome_ids": outs, "note": note,
        })
        map_rows.append({
            "figure_id": "Fig. 7", "group_id": mid, "layer": "contemporary_2011_2028",
            "group_label": f"[{rstate}] {jur}",
            "paired_row_count": n_pk, "pair_keys": pk_str, "relation_ids": rel_str or "(non_paired_context)",
            "evidence_or_source_ids": ev_str, "outcome_ids": outs, "boundary_and_non_conflation_rule": note,
        })

    # Verify exact 1-to-1 coverage of all 37 paired rows (zero missed, zero duplicated!)
    all_paired_pks = sorted(r["pair_key"] for r in paired if r["alignment_status"].startswith("paired_"))
    assert len(covered_pair_keys) == len(set(covered_pair_keys)), "Duplicate pair_key across Fig. 6/7 groups!"
    assert sorted(covered_pair_keys) == all_paired_pks, (
        f"Mismatch between Fig. 6/7 groups and frozen 37 paired rows: "
        f"missing={set(all_paired_pks) - set(covered_pair_keys)}, extra={set(covered_pair_keys) - set(all_paired_pks)}"
    )

    # Also log the 18 unpaired records cleanly as a summary row in mapping CSV so 37 + 18 = 55 is fully closed
    unpaired_pks = [r["pair_key"] for r in paired if not r["alignment_status"].startswith("paired_")]
    unpaired_evs = sorted({ev for r in paired if not r["alignment_status"].startswith("paired_") for ev in json.loads(r["evidence_ids"])})
    map_rows.append({
        "figure_id": "Table S3 only", "group_id": "UNPAIRED_18", "layer": "unpaired_one_sided_records",
        "group_label": "One-sided WM (13) and WG (5) baseline/context records not forced into pairings",
        "paired_row_count": len(unpaired_pks), "pair_keys": "; ".join(unpaired_pks), "relation_ids": "(none_unpaired)",
        "evidence_or_source_ids": "; ".join(unpaired_evs), "outcome_ids": "OUT2_01; OUT2_02; OUT2_12; OUT2_17; OUT2_18",
        "boundary_and_non_conflation_rule": "Preserved intact in Supplementary Table S3 without forced automated pairing (13 wm_only_unpaired + 5 wg_only_unpaired = 18; 37 + 18 = 55 total).",
    })

    write_csv(FDATA / "fig6_historical_synthesis.csv", fig6_rows)
    write_csv(FDATA / "fig7_contemporary_mechanisms.csv", fig7_rows)
    write_csv(OUT / "fig6_fig7_aggregation_mapping.csv", map_rows)
    return counts


def main() -> None:
    FDATA.mkdir(parents=True, exist_ok=True)
    sync_gis_vectors()
    build_regional_and_case_datasets()
    counts = build_fig6_fig7_and_aggregation_map()
    print("SP-11C figure data & traceable aggregation map verified:")
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
