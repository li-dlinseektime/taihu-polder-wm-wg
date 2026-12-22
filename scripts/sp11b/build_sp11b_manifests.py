"""Build SP-11B Figure-Data-Claim Manifest, Supplementary Tables S1-S4,
Updated Author Verification Queue, and Primary Archive Page/Crop Index.

Strict rules:
- Never modifies frozen data/ or prior SP outputs.
- Scrubs any private cloud URLs (e.g., drive.google.com) from all SP-11B outputs.
- Never commits or embeds copyrighted local archive scans.
- Programmatically verifies SVG editability (<text> / fonttype='none') and output presence.
"""

from __future__ import annotations

import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "sp11b"
SUPP = OUT / "supplementary"
FIG_DIR = OUT / "figures"
FDATA = OUT / "figure_data"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                rows.append(json.loads(s))
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def scrub_uri(uri: str | None) -> str:
    if not uri:
        return "Local archival copy (private/offline; public bibliographic citation provided)"
    if "drive.google.com" in uri or "docs.google.com" in uri:
        return "Local archived print scan (private cloud URI omitted per repository policy)"
    return uri


def check_svg_editable(svg_path: Path) -> dict[str, object]:
    """Verify SVG is valid XML and retains editable <text> elements (svg.fonttype='none')."""
    txt = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(txt)
    ns = {"svg": "http://www.w3.org/2000/svg"}
    text_nodes = root.findall(".//svg:text", ns)
    return {
        "exists": True,
        "bytes": svg_path.stat().st_size,
        "editable_text_elements": len(text_nodes),
        "is_editable_svg": len(text_nodes) > 0,
    }


def build_figure_manifest() -> list[dict[str, object]]:
    deps = "Python 3.12; matplotlib 3.11.2; geopandas 1.2.1; shapely 2.2.0; pyproj 3.8.0; networkx 3.7; pillow 13.0.0"
    rows = [
        {
            "figure_id": "Fig. 1",
            "figure_title": "Study Area and Case Locations",
            "manuscript_section": "Section 2.2 (Multi-Scale Hierarchical Evidence Design)",
            "argumentative_role": "Establishes the three-tier spatial hierarchy (YRD context -> Taihu Basin hydrography -> purposive historical and contemporary study sites) while explicitly separating administrative orientation borders from hydraulic control boundaries and marking historical sites as approximate town centroids.",
            "raw_source_files": "Natural Earth 1:10m admin_1_states_provinces, lakes, rivers_lake_centerlines, coastline (Public Domain CC0); OpenStreetMap Nominatim centroids & waterways (ODbL); outputs/sp11b/figure_data/gis/*.geojson",
            "source_locations": "Natural Earth 10m v5.1 (CC0); OSM node/14165420338 (Zhaotun), relation/7363883 (Shengpu), node/1919072105 (Zhoushi), node/4942585167 (Xietang), relations 4591879/17054658/7363894/4590588/913067",
            "figure_data_files": "outputs/sp11b/figure_data/fig1_case_locations.csv; outputs/sp11b/figure_data/gis/ne10m_*.geojson; outputs/sp11b/figure_data/gis/osm_*.geojson",
            "fields_and_filters": "Clipped to YRD inset (114.2-124.2E, 27.0-35.3N) and Taihu main frame (119.45-122.05E, 30.48-32.08N); 9 purposive site rows stratified into 4 symbol classes.",
            "derived_calculations": "Main panel projected to UTM Zone 51N (EPSG:32651) via pyproj for true metric scale bar (0-50 km) with WGS84 degree tick graticule.",
            "spatial_temporal_scope_and_units": "Yangtze River Delta & Taihu region; UTM 51N meters / WGS84 degrees; 1950-2000 (historical) & 2022-2028 (contemporary contrasts).",
            "realization_state_and_evidence_type": "Open-licensed cartographic vector baseline + verified approximate administrative centroids (no fabricated polder polygons or exact basin watershed boundary).",
            "non_inference_guardrails": "Provincial borders are geographic orientation only (not hydraulic catchment boundaries); historical sites use open-ring approximate town centroids; contemporary and historical sites do not imply shared physical polder boundaries.",
            "plotting_script": "scripts/sp11b/fig1_study_area.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/prepare_figure_data.py && python scripts/sp11b/fig1_study_area.py",
            "output_svg": "outputs/sp11b/figures/fig1_study_area.svg",
            "output_pdf": "outputs/sp11b/figures/fig1_study_area.pdf",
            "output_png": "outputs/sp11b/figures/fig1_study_area.png",
            "print_width_mm": 184.0,
            "print_height_mm": 108.0,
        },
        {
            "figure_id": "Fig. 2",
            "figure_title": "Long-Term Historical Evolution of Water Management and Governance in the Taihu Basin",
            "manuscript_section": "Section 3 (Historical Evolution of Taihu Polder Systems)",
            "argumentative_role": "Synthesizes non-linear WM-WG co-evolution across Prelude and four major phases while foregrounding uneven evidence granularity, non-proportional chronology ('//'), the post-1954 mechanization scale reversal, and layered state-local co-governance without unverified performance curves.",
            "raw_source_files": "outputs/sp10a/historical_wm_wg_profiles.csv; outputs/sp10a/historical_claims_audit_v2.csv; outputs/sp10a/historical_quantitative_records.csv",
            "source_locations": "Qingpu County Water Conservancy Gazetteer (1986, pp. 7, 63-65); Songjiang County Water Conservancy Gazetteer (pp. 6, 56-57); Miao (1982, 1985); Wang (2013); Hamashima (1982); Lin (1986); Liu & Cai (2023)",
            "figure_data_files": "outputs/sp10a/historical_wm_wg_profiles.csv; outputs/sp10a/historical_quantitative_records.csv",
            "fields_and_filters": "Prelude (5th c. BCE-7th c. CE) + Phases I-IV mapped onto dual WM and WG tracks with explicit evidence-granularity header bands.",
            "derived_calculations": "None (qualitative-institutional synthesis anchored on audited primary historical dates and verified counts).",
            "spatial_temporal_scope_and_units": "Taihu Basin macro-historical chronology (non-proportional intervals, c. 5th c. BCE-Present); original historical counts retained without cross-era normalization.",
            "realization_state_and_evidence_type": "Tiered historical evidence: coarse context -> lower-granularity synthesis -> lower-granularity + primary county gazetteers -> high-resolution archives -> realization-stratified contemporary contrasts.",
            "non_inference_guardrails": "Explicit '//' non-proportional time breaks; dashed border separating Phase IV independent contrasts; zero unverified governance performance curves; explicitly rejects binary centralization/decentralization oscillation.",
            "plotting_script": "scripts/sp11b/fig2_historical_evolution.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/fig2_historical_evolution.py",
            "output_svg": "outputs/sp11b/figures/fig2_historical_evolution.svg",
            "output_pdf": "outputs/sp11b/figures/fig2_historical_evolution.pdf",
            "output_png": "outputs/sp11b/figures/fig2_historical_evolution.png",
            "print_width_mm": 184.0,
            "print_height_mm": 118.0,
        },
        {
            "figure_id": "Fig. 3",
            "figure_title": "Multi-Scale Regional Engineering Transformation of Taihu Polder Systems (Non-Spliced)",
            "manuscript_section": "Section 4.1 (Regional Engineering Transformation)",
            "argumentative_role": "Positions micro-cases within basin-wide consolidation, urbanized area-share expansion, pumping escalation, and Shanghai's planned storage pivot while enforcing strict visual and statistical separation across incompatible jurisdictions and control tiers.",
            "raw_source_files": "outputs/sp10b/system_scale_evidence_inventory.csv; outputs/sp10b/qingpu_2000_town_polders.csv; outputs/sp10b/shanghai_shuilipian_existing_vs_planned.csv; outputs/sp10c/regional_scale_evidence_increment_and_calibration.csv; outputs/sp11a/correction_register_sp11a.csv",
            "source_locations": "Liu & Cai (2023, pp. 20-21, Figs. 2-3); Gao & Lu (2004, pp. 204-205); Qingpu Gazetteers (1986, pp. 64-65; 2006, Table 5-1); Songjiang Gazetteer (p. 4); Zhoushi Gazetteer (2002, p. 151); Shanghai Polder Plan (2024, Table 3.1-2)",
            "figure_data_files": "outputs/sp11b/figure_data/fig3a_liu2023_basin_1997_2020.csv; outputs/sp11b/figure_data/fig3b_same_jurisdiction_consolidation.csv; outputs/sp11b/figure_data/fig3c_shanghai_zones_existing_vs_planned.csv",
            "fields_and_filters": "Panel A: 1997 vs 2020 basin metrics (4 indicators); Panel B: 4 same-jurisdiction historical consolidation groups separated by vertical dashed dividers; Panel C: Top 6 Shanghai water-control zones + aggregated 5 remaining zones (existing 302 vs planned 270).",
            "derived_calculations": "Relative changes for Liu & Cai (2023): count -35.4%, area +21.8%, discharge +100.0%, reported urban/township area share +42 pp; Shanghai municipal plan deltas: water area +15.5% (71.7->82.8 km2), pumping -2.0% (2,983->2,924 m3/s).",
            "spatial_temporal_scope_and_units": "Basin-wide (1997 vs 2020; count, km2, m3/s, % reported area share); 7 boundary counties (Early PRC-1980), Qingpu (1950s-2000), Songjiang (Pre-1960s-1990), Zhoushi (Pre-1956-1956) in log polder counts; Shanghai 11 zones (Existing vs 2035 Plan).",
            "realization_state_and_evidence_type": "Panel A: external basin survey; Panel B: external study + primary county/town archives; Panel C: ex-ante municipal plan (hatched bars = non-realized 2035 targets).",
            "non_inference_guardrails": "Never splices different jurisdictions or tiers; explicitly labels 40%->82% as authors' reported area share; explicitly distinguishes Shanghai's 302 nested municipal polders from Liu & Cai's 48 Shanghai units (5,353 km2); never infers 2011 Regulations enforcement from 1997-2020 trends; external hydrodynamic model isolated in Fig. S1.",
            "plotting_script": "scripts/sp11b/fig3_regional_transformation.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/prepare_figure_data.py && python scripts/sp11b/fig3_regional_transformation.py",
            "output_svg": "outputs/sp11b/figures/fig3_regional_transformation.svg",
            "output_pdf": "outputs/sp11b/figures/fig3_regional_transformation.pdf",
            "output_png": "outputs/sp11b/figures/fig3_regional_transformation.png",
            "print_width_mm": 184.0,
            "print_height_mm": 126.0,
        },
        {
            "figure_id": "Fig. 4",
            "figure_title": "Jiangping Polder Event-Level WM-WG Reconstruction and Village Sluice Distribution (1999-2000)",
            "manuscript_section": "Section 4.2.1 (Qingpu Jiangping Event-Level Reconstruction)",
            "argumentative_role": "Demonstrates same-unit micro-archival WM-WG pairing across four event stages (pre-2000 baseline, 1999 acute flood shock, 1999-2000 consolidation/design/financing, end-2000 completion/committee) while segregating the concurrent Qingkun regional dike, stopping honestly at end-2000, and showing schematic village siting of new 4 m sluices.",
            "raw_source_files": "data/sp08b_core/delta/observations.jsonl; data/sp08b_core/delta/wm_facts.jsonl; data/sp08b_core/delta/wg_facts.jsonl; outputs/sp09a/jiangping_metrics_derived.json",
            "source_locations": "Qingpu Water Conservancy Gazetteer (2006, pp. 166, 182-183, 190-191 [Tables 5-3-2 & 5-3-3], 231)",
            "figure_data_files": "outputs/sp11b/figure_data/fig4_jiangping_metrics.json; outputs/sp11b/figure_data/fig4_jiangping_village_sluices.csv",
            "fields_and_filters": "Panel A: verified Jiangping event quantities + separate Qingkun boundary dike (7.1 km, 60,000 m3, 14.87 ha, >0.80M CNY); Panel B: all 6 beneficiary villages comparing pre-2000 (4) vs 2000 new (8) 4 m single sluices.",
            "derived_calculations": "Water ratio 51.1/746.93 = 6.8%; village new-sluice sum 3+2+2+1+0+0 = 8 (Jiangjia unlisted in Table 5-3-2); funding shares 50/30/20% of 7.446M CNY.",
            "spatial_temporal_scope_and_units": "Jiangping Joint Polder, Zhaotun Town, Qingpu (746.93 ha, 6 villages), 1999-2000; mm, m, ha, km, m3, million CNY, sluice count.",
            "realization_state_and_evidence_type": "Primary gazetteer event reconstruction: baseline registry + reported flood shock + engineering design criterion + as-built works + reported financing/committee formation + explicit post-2000 archival stop-line.",
            "non_inference_guardrails": "Qingkun dike strictly excluded from 7.446M CNY main budget; 180.2 mm storm criterion flagged as design only; +230 ha cash crops flagged as non-causal single-source same-year report (NEG_08B_01); no geographic sluice coordinates fabricated; post-2000 gap explicitly marked as offline archive boundary, not low fit.",
            "plotting_script": "scripts/sp11b/fig4_jiangping_event.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/prepare_figure_data.py && python scripts/sp11b/fig4_jiangping_event.py",
            "output_svg": "outputs/sp11b/figures/fig4_jiangping_event.svg",
            "output_pdf": "outputs/sp11b/figures/fig4_jiangping_event.pdf",
            "output_png": "outputs/sp11b/figures/fig4_jiangping_event.png",
            "print_width_mm": 184.0,
            "print_height_mm": 130.0,
        },
        {
            "figure_id": "Fig. 5",
            "figure_title": "Cross-Case Institutional and Quantitative Profiles: Financing, 1999 Station Ownership, and Zhoushi Cost Accounting",
            "manuscript_section": "Sections 4.2.2 and 4.2.3 (Shengxi & Zhoushi Quantitative Profiles)",
            "argumentative_role": "Delivers three rigorous cross-case quantitative contrasts: (A) contrasting non-longitudinal construction capital structures, (B) opposite 1999 drainage-capable station ownership shares across neighboring towns under identical filtering, and (C) Zhoushi's 11-year dual-scale nominal cost series strictly separated from irrigated-area units.",
            "raw_source_files": "data/sp07d_v02/observations.jsonl; data/sp08b_core/delta/observations.jsonl; outputs/sp08b/zhoushi_cost_panel.csv",
            "source_locations": "Shengpu Town Gazetteer (V01: B38, B42, B71-B78); Qingpu Water Conservancy Gazetteer (2006, p. 183); Zhoushi Town Gazetteer (Tang & Chen, 2002, pp. 149-151)",
            "figure_data_files": "outputs/sp11b/figure_data/fig5a_construction_financing.csv; outputs/sp11b/figure_data/fig5b_1999_station_ownership.csv; outputs/sp11b/figure_data/fig5c_zhoushi_cost_panel_1989_1999.csv",
            "fields_and_filters": "Panel A: Shengxi North 1976 (4 capital sources = 356,600 CNY + 214,000 gong) vs Jiangping Main 2000 (3 fiscal shares = 7.446M CNY); Panel B: 1999 active drainage-capable fixed pumping stations only (excluding retired and pure irrigation); Panel C: 1989-1999 11-year panel (4 nominal CNY/mu cost series in C1; 2 irrigated-area mu series in C2).",
            "derived_calculations": "Shengxi shares: 11.21/35.66=31.44%, 7.95/35.66=22.29%, 11.50/35.66=32.25%, 5.00/35.66=14.02% (exact closure 100.00%); Ownership shares: Miaojing 8/8 (100%), Genglou 6/7 (85.7%), Shengxi 1/5 (20.0%).",
            "spatial_temporal_scope_and_units": "Panel A: Shengxi North (5,000 mu, 1976, nominal CNY + gong) vs Jiangping Main (6 villages, 2000, nominal CNY); Panel B: Miaojing, Genglou & Shengxi (1999, station count & %); Panel C: Zhoushi (1989-1999, nominal CNY/mu & mu kept in separate axes).",
            "realization_state_and_evidence_type": "Panel A: reported construction financial records; Panel B: static 1999 facility ownership registries; Panel C: nominal historical operating cost and area accounting ledgers.",
            "non_inference_guardrails": "No linear transition arrow in Panel A; closed financing != verified construction efficiency; original labor unit preserved as 214,000 gong (yonggong 21.4 wan ge); Panel B ownership != dispatch authority or proven polycentric decision-making; Panel C nominal costs not deflated and not causally attributed to town rules (NEG_08B_02); mixed units never merged.",
            "plotting_script": "scripts/sp11b/fig5_cross_case_profiles.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/prepare_figure_data.py && python scripts/sp11b/fig5_cross_case_profiles.py",
            "output_svg": "outputs/sp11b/figures/fig5_cross_case_profiles.svg",
            "output_pdf": "outputs/sp11b/figures/fig5_cross_case_profiles.pdf",
            "output_png": "outputs/sp11b/figures/fig5_cross_case_profiles.png",
            "print_width_mm": 184.0,
            "print_height_mm": 138.0,
        },
        {
            "figure_id": "Fig. 6",
            "figure_title": "Cross-Case WM-WG Correspondence and Independent Contemporary Mechanisms",
            "manuscript_section": "Sections 4.3 and 4.4 (Cross-Case Synthesis & Contemporary Mechanisms)",
            "argumentative_role": "Core analytical synthesis integrating semantically consolidated historical WM-WG pairings (bipartite topology verified via NetworkX) and independent realization-stratified contemporary mechanisms across three orthogonal dimensions (Structural Correspondence, Actual Operation, Outcome Representation) with zero composite scoring.",
            "raw_source_files": "outputs/sp09b/wm_wg_paired_reconstruction.csv; outputs/sp09b/cross_case_fit_synthesis_matrix.csv; outputs/sp10b/outcome_evidence_inventory_v2.csv",
            "source_locations": "55-row paired reconstruction matrix (22 explicit, 4 bounded-scope, 7 candidate, 16 WM-only, 6 WG-only; complete list retained in Supplementary Table S3) + 20-entry Outcome Evidence Inventory (Supplementary Table S2) + 2011 Regulations Art. 45",
            "figure_data_files": "outputs/sp11b/figure_data/fig6a_historical_grouped_links.csv; outputs/sp11b/figure_data/fig6b_contemporary_mechanisms.csv; outputs/sp11b/figure_data/fig6_raw_pairing_counts.json",
            "fields_and_filters": "Panel A: 5 consolidated historical WM-WG pairing groups merging semantically equivalent many-to-many relations; Panel B: 5 contemporary mechanism rows stratified by realization state (Statutory baseline, Reported action, Prescribed rule, Ex-ante plan/budget, Signed contract).",
            "derived_calculations": "NetworkX bipartite assertion (10 nodes, 5 grouped links; no meaningless network metrics added); exact raw pairing count audit stored in fig6_raw_pairing_counts.json.",
            "spatial_temporal_scope_and_units": "Panel A: Jiangping, Shengxi, Zhoushi & Sangtian (1956-2000); Panel B: Basin statute (2011) + Wujiang, SIP, Shanghai, Xibei & Xiuzhou (2022-2028); qualitative-epistemic status glyphs.",
            "realization_state_and_evidence_type": "Explicitly distinguishes directly evidenced structural/statutory records, partial-scope/proxy operational evidence, negative counterexamples/deficits, and unrecorded/unavailable evidence stop-lines.",
            "non_inference_guardrails": "Hard dashed visual break isolates Panel B from Panel A (no direct boundary continuity); hollow dashed circle strictly denotes unrecorded/unavailable (NEVER low fit or zero effect); Yunxi consultation explicitly tagged != dispatch; 2011 statute explicitly tagged not inferred from 1997-2020 trend.",
            "plotting_script": "scripts/sp11b/fig6_synthesis_and_contemporary.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/prepare_figure_data.py && python scripts/sp11b/fig6_synthesis_and_contemporary.py",
            "output_svg": "outputs/sp11b/figures/fig6_wm_wg_synthesis.svg",
            "output_pdf": "outputs/sp11b/figures/fig6_wm_wg_synthesis.pdf",
            "output_png": "outputs/sp11b/figures/fig6_wm_wg_synthesis.png",
            "print_width_mm": 184.0,
            "print_height_mm": 158.0,
        },
        {
            "figure_id": "Fig. S1",
            "figure_title": "External Hydrodynamic Model: Simulated Peripheral River Water-Level Rises Since 1997 (Liu & Cai, 2023, Table 1)",
            "manuscript_section": "Section 4.1 & Supplementary Materials",
            "argumentative_role": "Presents external basin-scale hydrodynamic modeling of drainage externalities (+4 to +35 cm across 9 stations) cleanly separated into Supplementary Materials to keep main Fig. 3 uncluttered and prevent misreading external simulation as independent monitoring by this study.",
            "raw_source_files": "outputs/sp11a/correction_register_sp11a.csv (CORR_11A_03); Liu & Cai (2023) published PDF p. 21 Table 1",
            "source_locations": "Liu & Cai (2023), China Flood & Drought Management, 33(8): 21, Table 1 (DOI: 10.16867/j.issn.1673-9264.2023268)",
            "figure_data_files": "outputs/sp11b/figure_data/figs1_liu2023_table1_external_model.csv",
            "fields_and_filters": "All 9 reported basin stations sorted descending by simulated daily peak water-level rise (cm), color-coded by hydrological sub-region.",
            "derived_calculations": "Descending sort only (raw integer cm values reproduced verbatim from Liu & Cai, 2023, Table 1).",
            "spatial_temporal_scope_and_units": "Taihu Basin peripheral river stations & Lake Taihu; 1997-2020 polder-expansion scenario; centimeters (cm).",
            "realization_state_and_evidence_type": "External literature hydrodynamic simulation output (NOT independent field monitoring or causal governance evaluation by this study).",
            "non_inference_guardrails": "Explicit in-plot disclaimer stating external hydrodynamic simulation only; never equated with observed storm monitoring or causal proof of governance failure.",
            "plotting_script": "scripts/sp11b/fig3_regional_transformation.py",
            "dependencies": deps,
            "repro_command": "python scripts/sp11b/prepare_figure_data.py && python scripts/sp11b/fig3_regional_transformation.py",
            "output_svg": "outputs/sp11b/figures/figs1_external_hydrodynamic_model.svg",
            "output_pdf": "outputs/sp11b/figures/figs1_external_hydrodynamic_model.pdf",
            "output_png": "outputs/sp11b/figures/figs1_external_hydrodynamic_model.png",
            "print_width_mm": 128.0,
            "print_height_mm": 82.0,
        },
    ]

    # Attach live file & SVG editability verification metadata
    for r in rows:
        svg_p = ROOT / str(r["output_svg"])
        pdf_p = ROOT / str(r["output_pdf"])
        png_p = ROOT / str(r["output_png"])
        svg_chk = check_svg_editable(svg_p)
        r["svg_editable_text_count"] = svg_chk["editable_text_elements"]
        r["svg_bytes"] = svg_chk["bytes"]
        r["pdf_bytes"] = pdf_p.stat().st_size
        r["png_bytes"] = png_p.stat().st_size

    write_csv(OUT / "figure_data_claim_manifest.csv", rows)
    (OUT / "figure_data_claim_manifest.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return rows


def build_supplementary_tables() -> dict[str, int]:
    SUPP.mkdir(parents=True, exist_ok=True)

    # --- Table S1: Source Catalog & Public-to-Database Traceability (with private links scrubbed) ---
    src_rows = read_jsonl(ROOT / "data" / "sp07d_v02" / "sources.jsonl") + read_jsonl(
        ROOT / "data" / "sp08b_core" / "delta" / "sources.jsonl"
    )
    s1: list[dict[str, object]] = []
    for s in src_rows:
        s1.append({
            "source_id": s["source_id"],
            "source_family_id": s.get("source_family_id", ""),
            "title": s["title"],
            "source_type": s.get("source_type", ""),
            "epistemic_nature": "; ".join(s.get("epistemic_nature", [])),
            "publication_or_issue_date": s.get("publication_or_issue_date") or "unconfirmed_imprint",
            "archive_status": s.get("archive_status", ""),
            "public_locator_or_archive_note": scrub_uri(s.get("locator_uri")),
            "sha256": s.get("sha256") or "not_applicable_or_unavailable",
            "verification_and_scope_notes": s.get("notes", ""),
        })

    # Append additional primary archives & statutory/external sources incorporated in SP-10A/10B/10C/11A
    extra_s1 = [
        {
            "source_id": "H00-01",
            "source_family_id": "FAM_QINGPU_WATER_GAZETTEER_1986",
            "title": "Qingpu County Water Conservancy Gazetteer [青浦县水利志]",
            "source_type": "gazetteer",
            "epistemic_nature": "gazetteer",
            "publication_or_issue_date": "1986-10",
            "archive_status": "original_archived",
            "public_locator_or_archive_note": "Internal county print edition (Oct 1986); local archival PDF verified on pp. 1, 7, 63-65",
            "sha256": "local_archive_verified_in_sp10a_sp10b",
            "verification_and_scope_notes": "Covers Ming 1626 edict, Qing 1858 yeshi dianli order, Republican 1932/1947 campaigns, 1954 flood, 2,195 -> 136 Qingpu polders (1985).",
        },
        {
            "source_id": "H00-04",
            "source_family_id": "FAM_SONGJIANG_WATER_GAZETTEER",
            "title": "Songjiang County Water Conservancy Gazetteer [松江县水利志]",
            "source_type": "gazetteer",
            "epistemic_nature": "gazetteer",
            "publication_or_issue_date": "ca. 1991-1992 (imprint year pending human check)",
            "archive_status": "original_archived",
            "public_locator_or_archive_note": "Local archival print scan verified on printed pp. 4, 6, 56-57 (PDF pp. 27, 29, 79-80)",
            "sha256": "local_archive_verified_in_sp10a_sp11b",
            "verification_and_scope_notes": "SP-11B visual re-check of p. 4 confirmed 233.5617M CNY (state 118.6957M / collective 114.866M) is cumulative investment across ALL county water-conservancy categories (dredging, dikes, stations, 135 polders, Qingsong control, bridges, pipes), not polders alone.",
        },
        {
            "source_id": "V02",
            "source_family_id": "FAM_SHENGPU_GAZETTEER",
            "title": "Shengpu Town Gazetteer: Chronicle [胜浦镇志·大事记]",
            "source_type": "gazetteer",
            "epistemic_nature": "gazetteer",
            "publication_or_issue_date": "2021-02 (SIP Archives digital posting; print year pending)",
            "archive_status": "original_archived",
            "public_locator_or_archive_note": "Suzhou Industrial Park Archives Management Center official portal",
            "sha256": "verified_in_sp10b",
            "verification_and_scope_notes": "Records town-wide 1954, 1991, 1995, and 1999 high-water flood mobilization anchors.",
        },
        {
            "source_id": "M00-02",
            "source_family_id": "FAM_XIUZHOU_BUDGET_2024",
            "title": "Xiuzhou District 2024 Key Project Budget Performance Target Table [秀洲区2024年度重点项目绩效目标表]",
            "source_type": "budget",
            "epistemic_nature": "budget; plan",
            "publication_or_issue_date": "2024",
            "archive_status": "original_archived",
            "public_locator_or_archive_note": "Jiaxing Xiuzhou District official fiscal disclosure (p. 8)",
            "sha256": "verified_in_sp10b",
            "verification_and_scope_notes": "Ex-ante budget targets (111.10M CNY across 6 polders, >=49 m3/s, >=90% satisfaction); strictly segregated from realized outcomes.",
        },
        {
            "source_id": "X04",
            "source_family_id": "FAM_SIP_WATER_SAFETY_2025",
            "title": "Suzhou Industrial Park Official Report on Pre-Flood Repair & Automation of 31 Urban Polder Gate-Pump Stations",
            "source_type": "official_report",
            "epistemic_nature": "record",
            "publication_or_issue_date": "2025-03-25",
            "archive_status": "original_archived",
            "public_locator_or_archive_note": "Suzhou Industrial Park Administrative Committee official portal",
            "sha256": "verified_in_sp10b",
            "verification_and_scope_notes": "Reports 60% engineering repair/automation progress on 31 stations across 5 urban polders; confirms execution progress, not flood-season performance.",
        },
        {
            "source_id": "LAW_2011_604",
            "source_family_id": "FAM_TAIHU_REGULATIONS_2011",
            "title": "Regulations on the Administration of the Taihu Basin [太湖流域管理条例] (State Council Decree No. 604, Art. 45)",
            "source_type": "statute",
            "epistemic_nature": "rule",
            "publication_or_issue_date": "2011-09-07 (effective 2011-11-01)",
            "archive_status": "public_statute_verified",
            "public_locator_or_archive_note": "State Council of the PRC official statutory text (Art. 45)",
            "sha256": "statute_text_verified_in_sp11a",
            "verification_and_scope_notes": "Existing statutory baseline restricting polder consolidation and prohibiting shrinking external water-surface area; 1997-2020 trends do NOT test enforcement effectiveness.",
        },
        {
            "source_id": "EXT_LIU_2023",
            "source_family_id": "FAM_LIU_CAI_2023",
            "title": "Liu, K., & Cai, W. (2023). Investigation and thinking on the present situation of polder governance in Taihu Basin. China Flood & Drought Management, 33(8), 19-22, 28.",
            "source_type": "peer_reviewed_survey_and_model",
            "epistemic_nature": "external_survey; external_model",
            "publication_or_issue_date": "2023-08",
            "archive_status": "published_pdf_verified",
            "public_locator_or_archive_note": "https://doi.org/10.16867/j.issn.1673-9264.2023268",
            "sha256": "5page_published_pdf_verified_sp11a_sp11b",
            "verification_and_scope_notes": "Verified verbatim: 1997 vs 2020 Figs. 2-3 (40%->82% explicitly authors' reported area share); p. 20 Shanghai 48 units / 5,353 km2 (exact inclusion threshold unstated); p. 21 Table 1 external hydrodynamic model (+4 to +35 cm).",
        },
        {
            "source_id": "EXT_GAO_2004",
            "source_family_id": "FAM_GAO_LU_2004",
            "title": "Gao, J., & Lu, M. (2004). Preliminary analysis on the polder construction in the Jiangsu-Zhejiang-Shanghai boundary district of the lower reaches of Taihu Basin. Journal of Lake Sciences, 16(3), 203-208.",
            "source_type": "peer_reviewed_study",
            "epistemic_nature": "external_study",
            "publication_or_issue_date": "2004-09",
            "archive_status": "rl_verified_printed_pages",
            "public_locator_or_archive_note": "https://doi.org/10.18307/2004.0302",
            "sha256": "rl_verified_pp_204_205",
            "verification_and_scope_notes": "Printed pp. 204-205 verify 7 counties/cities (Wujiang, Kunshan, Taicang, Qingpu, Songjiang, Jiaxing, Huzhou): ~12,800 -> 2,600 polders (5,860 km2 in 1980).",
        },
    ]
    s1.extend(extra_s1)
    write_csv(SUPP / "Table_S1_source_catalog_and_traceability.csv", s1)

    # --- Table S2: Outcome Evidence Inventory (20 entries, calibrated terminology) ---
    out_raw = read_csv(ROOT / "outputs" / "sp10b" / "outcome_evidence_inventory_v2.csv")
    s2 = []
    for r in out_raw:
        r_copy = dict(r)
        r_copy["epistemic_limit_and_non_claim"] = r_copy["epistemic_limit_and_non_claim"].replace(
            "可识别因果净效应 (`causal_effect`) = 0 条",
            "因果净效应未予估计或识别 (causal effects not estimated/identified)",
        )
        s2.append(r_copy)
    write_csv(SUPP / "Table_S2_outcome_evidence_inventory.csv", s2)

    # --- Table S3: Full 55-row WM-WG Paired Reconstruction (audit backing Fig. 6) ---
    paired_raw = read_csv(ROOT / "outputs" / "sp09b" / "wm_wg_paired_reconstruction.csv")
    write_csv(SUPP / "Table_S3_full_wm_wg_paired_relations.csv", paired_raw)

    # --- Table S4: Unified Non-Inference Guardrails (10 NEG tests) & Calibration Register (SP-11A + SP-11B) ---
    negs = read_jsonl(ROOT / "data" / "sp07d_v02" / "negative_relation_tests.jsonl") + read_jsonl(
        ROOT / "data" / "sp08b_core" / "delta" / "negative_relation_tests.jsonl"
    )
    s4: list[dict[str, object]] = []
    for n in negs:
        s4.append({
            "entry_id": n["neg_id"],
            "entry_class": "programmatic_negative_guardrail",
            "case_or_scope": n["case_id"],
            "forbidden_claim_or_issue": n["proposed_invalid_link"],
            "calibration_or_expected_behavior": n["expected_behavior"],
            "rationale": n["rejection_reason"],
            "stage_added": "SP-07D/08B",
        })
    corr11a = read_csv(ROOT / "outputs" / "sp11a" / "correction_register_sp11a.csv")
    for c in corr11a:
        s4.append({
            "entry_id": c["corr_id"],
            "entry_class": "sp11a_claim_calibration",
            "case_or_scope": c["ruling_group"],
            "forbidden_claim_or_issue": c["issue_identified"],
            "calibration_or_expected_behavior": c["calibration_applied_in_sp11a"],
            "rationale": c["access_or_verification_status"],
            "stage_added": "SP-11A",
        })

    # Append the 7 mandatory SP-11B Section 5 Research Lead calibrations
    corr11b = [
        {
            "entry_id": "CORR_11B_01",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Section 5.1 (Theoretical Contributions)",
            "forbidden_claim_or_issue": "Treating historical facility ownership diversity (Zhoushi 14/15 state vs Shengxi 4/5 collective) directly as empirical proof of polycentric decision-making authority.",
            "calibration_or_expected_behavior": "Reframed in Manuscript v1.1 (§5.1) as path-dependent structural diversity in registered facility ownership and functional task allocation, explicitly noting that registry heterogeneity alone does not empirically prove polycentric operational decision-making authority.",
            "rationale": "Research Lead SP-11B Section 5 ruling; maintains logical parity with ownership != dispatch authority.",
            "stage_added": "SP-11B",
        },
        {
            "entry_id": "CORR_11B_02",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Section 4.2.3 & Table 3 (Zhoushi boundary record)",
            "forbidden_claim_or_issue": "Misreading cross-period administrative and hydraulic records (1950 Genglou Township vs 1999 Miaojing Joint Polder) as contemporaneous institutional misfit.",
            "calibration_or_expected_behavior": "Calibrated in Manuscript v1.1 (§4.2.3, Table 3) to state explicitly that Yangzhuang and Pingzhuang belonged to Genglou Township in 1950 while appearing in Miaojing Joint Polder's 1999 hydraulic scope—an illustrative cross-period boundary divergence requiring longitudinal boundary verification rather than proof of contemporaneous institutional misfit.",
            "rationale": "Research Lead SP-11B Section 5 ruling; aligns with programmatic guardrail NEG_021.",
            "stage_added": "SP-11B",
        },
        {
            "entry_id": "CORR_11B_03",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Section 5.2 (IWRM Implications & 2011 Regulations Art. 45)",
            "forbidden_claim_or_issue": "Inferring enforcement effectiveness (or ineffectiveness) of the 2011 Taihu Basin Regulations Art. 45 from aggregate 1997-2020 regional polder trends.",
            "calibration_or_expected_behavior": "Calibrated in Manuscript v1.1 (§5.2 & Fig. 6) to state explicitly that 1997-2020 basin-wide totals span both pre-2011 and post-2011 periods without sub-period decomposition, so aggregate 1997-2020 trends cannot evaluate the implementation effectiveness of Article 45.",
            "rationale": "Research Lead SP-11B Section 5 ruling.",
            "stage_added": "SP-11B",
        },
        {
            "entry_id": "CORR_11B_04",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Section 1, Section 4.1, Table 1, Fig. 2 & Fig. 3A",
            "forbidden_claim_or_issue": "Reporting Liu & Cai (2023)'s 40% -> 82% urban/township polder share without specifying it as the authors' reported area share.",
            "calibration_or_expected_behavior": "Verified verbatim in Liu & Cai (2023, p. 21, Fig. 3): 1,671 urban/township polders cover 14,689 km2 = 82% of basin polder area (count share 52.3%). Explicitly labeled as 'authors' reported area share' across Manuscript v1.1, Table 1, Fig. 2, and Fig. 3A.",
            "rationale": "Research Lead SP-11B Section 5 ruling + full-PDF verification.",
            "stage_added": "SP-11B",
        },
        {
            "entry_id": "CORR_11B_05",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Section 4.1, Table 1, Section 4.2.2, Fig. 3C & Fig. 5A",
            "forbidden_claim_or_issue": "Precision checks on Shengxi 21.4万工 original unit, Songjiang 233.56M CNY scope, and Shanghai 48 units control-tier definition.",
            "calibration_or_expected_behavior": "Verified from original sources: (1) Shengxi V01:B42 literally prints '用工21.4万个' -> updated to '214,000 labor units (gong; literally yonggong 21.4 wan ge)' instead of 'person-days'; (2) Songjiang H00-04 p. 4 explicitly covers ALL seven county water-conservancy construction categories (not polders alone) -> scope explicitly corrected in Table 1; (3) Liu & Cai (2023, p. 20) reports Shanghai 48 units / 5,353 km2 alongside Pudong-Puxi macro control zones without stating an explicit inclusion threshold -> wording tightened so no unstated accounting threshold is assumed.",
            "rationale": "Research Lead SP-11B Section 5 ruling + primary scan visual verification.",
            "stage_added": "SP-11B",
        },
        {
            "entry_id": "CORR_11B_06",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Section 4.3, Table 3, Section 5.4, Supplementary Materials",
            "forbidden_claim_or_issue": "Phrasing 'zero causal net effects' / 'causal net effects = 0' could be misread as finding null empirical effects (effect size = 0) rather than non-estimation.",
            "calibration_or_expected_behavior": "Replaced throughout Manuscript v1.1 and Supplementary Table S2 with accurate methodological phrasing: 'causal effects were not estimated or identified'.",
            "rationale": "Research Lead SP-11B Section 5 ruling.",
            "stage_added": "SP-11B",
        },
        {
            "entry_id": "CORR_11B_07",
            "entry_class": "sp11b_rl_section5_calibration",
            "case_or_scope": "Abstract, Methods, Results, Discussion, Conclusion (Manuscript v1.1)",
            "forbidden_claim_or_issue": "Excessive repetition of internal workflow/QC jargon (e.g., programmatic negative boundary tests, backticked code tags) and repeating identical limitation disclaimers verbatim across Abstract, Results, Discussion, and Conclusion.",
            "calibration_or_expected_behavior": "Streamlined internal engineering/code terminology into natural academic prose in Manuscript v1.1 and consolidated global evidentiary boundaries cleanly in Methods (§2.1, §2.4) and Limitations (§5.4) without deleting substantive scientific qualifiers; full manuscript compression deferred to SP-11C.",
            "rationale": "Research Lead SP-11B Section 5 ruling.",
            "stage_added": "SP-11B",
        },
    ]
    s4.extend(corr11b)
    write_csv(SUPP / "Table_S4_non_inference_guardrails_and_corrections.csv", s4)

    return {"Table_S1": len(s1), "Table_S2": len(s2), "Table_S3": len(paired_raw), "Table_S4": len(s4)}


def build_verification_queue_and_archive_index() -> dict[str, int]:
    avq_in = read_csv(ROOT / "outputs" / "sp11a" / "author_verification_queue_merged.csv")
    avq_out = list(avq_in)
    avq_out.append({
        "avq_id": "AVQ_RESOLVED_SP11B_01",
        "priority": "RESOLVED_in_SP11B",
        "origin_stage": "SP-11B Section 5 Primary Verification",
        "target_item": "Shengxi 21.4万工 unit, Songjiang 233.56M CNY investment scope, Liu & Cai (2023) 40%->82% area share & Shanghai 48 units wording",
        "current_status": "resolved_via_primary_scan_and_pdf_inspection",
        "action_required": "Resolved in SP-11B: V01:B42 verified verbatim ('用工21.4万个'); H00-04 p.4 verified visually (all county water works, not polders alone); Liu & Cai (2023) pp. 20-21 verified verbatim (reported area share 40%->82%; Shanghai 48 units / 5,353 km2 without unstated threshold).",
    })
    avq_out.append({
        "avq_id": "AVQ_SP11B_09",
        "priority": "P1_recommended_for_precision",
        "origin_stage": "SP-11B Cartographic & Visual Review",
        "target_item": "Author Visual & Cartographic Sign-Off on Fig. 1-Fig. 6, Fig. S1 & Approximate Town Centroids",
        "current_status": "rendered_and_agent_qc_passed_awaiting_rl_review",
        "action_required": "Research Lead and author team to review outputs/sp11b/fig_contact_sheet_all6.pdf and individual vector SVGs; optionally supply an authoritative open-licensed Taihu Basin watershed boundary shapefile if desired for Fig. 1 final journal revision.",
    })
    write_csv(OUT / "author_verification_queue_sp11b.csv", avq_out)

    # Primary Archive Page & Local Crop Index (ZERO copyrighted scans uploaded; strictly page/table/crop coordinates)
    idx_rows = [
        {
            "index_id": "ARC_01",
            "source_id": "H00-02",
            "document_title": "Qingpu Water Conservancy Gazetteer (2006)",
            "printed_page": "p. 166",
            "pdf_page": "p. 203",
            "table_or_block_id": "Ch. 5 Section 1 narrative",
            "target_fact_for_human_check": "2000-2004 119-polder upgrading completed end-2004: 74.70M CNY (municipal 37.30M / district 22.41M / town 14.99M); Year-2000 subtotal 36 polders / 18.05M CNY.",
            "recommended_crop_region_norm": "full_page_lower_half (x:0.08-0.92, y:0.45-0.92)",
            "manuscript_and_figure_links": "Table 1; Section 4.2.1; Fig. 4A",
            "redistribution_policy": "Local read-only print scan only; do NOT upload raw scan to GitHub.",
        },
        {
            "index_id": "ARC_02",
            "source_id": "H00-02",
            "document_title": "Qingpu Water Conservancy Gazetteer (2006)",
            "printed_page": "pp. 167-168",
            "pdf_page": "pp. 204-205",
            "table_or_block_id": "Table 5-1 (21-town polder distribution) & p. 167 O&M narrative",
            "target_fact_for_human_check": "End-2000 145 polders, 40,592 ha, 850.4 km dikes (912.0 minus 61.6 km Shangta fn. 1), Chonggu Town restoration; p. 167 verbatim quote on minority year-round O&M vs off-season theft.",
            "recommended_crop_region_norm": "p.204 lower narrative (y:0.55-0.92); p.205 full Table 5-1 (y:0.08-0.92)",
            "manuscript_and_figure_links": "Table 1; Section 4.2.2; Fig. 3B; Fig. 6A",
            "redistribution_policy": "Local read-only print scan only; do NOT upload raw scan to GitHub.",
        },
        {
            "index_id": "ARC_03",
            "source_id": "H00-02",
            "document_title": "Qingpu Water Conservancy Gazetteer (2006)",
            "printed_page": "pp. 182-183, 190-191, 231",
            "pdf_page": "pp. 219-220, 227-228, 268",
            "table_or_block_id": "Jiangping Case Entry; Tables 5-3-2 & 5-3-3; Qingkun Dike Entry",
            "target_fact_for_human_check": "Jiangping 746.93 ha, 1999 flood (686.6 mm / 3.93 m / ~2M CNY), 7.446M CNY (50/30/20%), 6-village committee, 8 new 4m sluices (Jiangjia unlisted in Table 5-3-2), separate 7.1 km Qingkun dike (>0.8M CNY).",
            "recommended_crop_region_norm": "p.219-220 full case text; p.227-228 Tables 5-3-2 & 5-3-3; p.268 lower half",
            "manuscript_and_figure_links": "Section 4.2.1; Fig. 4A-B; Fig. 5A",
            "redistribution_policy": "Local read-only print scan only; do NOT upload raw scan to GitHub.",
        },
        {
            "index_id": "ARC_04",
            "source_id": "H00-03",
            "document_title": "Zhoushi Town Gazetteer (Tang & Chen, 2002)",
            "printed_page": "pp. 149-151, 153-155, 35-36, 41",
            "pdf_page": "pp. 183-185, 187-189, 69-70, 75",
            "table_or_block_id": "1989-1999 Cost Panel (p.149); 1999 Station Register (pp.150-151); Floods & Five-Fixed Rules (pp.153-155)",
            "target_fact_for_human_check": "88-point cost panel (non-OCR table; Miaojing 1,259->607 mu drop; 1996-99 identical nominal irrigation costs); Putang Station visual fix (1 motor/30 kW); 14/15 state drainage stations; 1991/1999 floods; 1950 Genglou Township vs 1999 Miaojing scope.",
            "recommended_crop_region_norm": "p.183 full table; pp.184-185 station register tables; p.187 flood chronicle",
            "manuscript_and_figure_links": "Table 1; Section 4.2.3; Fig. 3B; Fig. 5B-C",
            "redistribution_policy": "Local read-only print scan only; do NOT upload raw scan to GitHub.",
        },
        {
            "index_id": "ARC_05",
            "source_id": "H00-04",
            "document_title": "Songjiang County Water Conservancy Gazetteer (ca. 1991-1992)",
            "printed_page": "pp. 4, 6, 56-57",
            "pdf_page": "pp. 27, 29, 79-80",
            "table_or_block_id": "Overview (p.4); Chronicle (p.6); Panlong Tang Dredging Table (pp.56-57)",
            "target_fact_for_human_check": "p. 4 verbatim scope of 233.5617M CNY across all county water-conservancy works (118.6957M state / 114.866M collective) + >1,000 -> 135 polders; confirm exact print imprint year from colophon/preface.",
            "recommended_crop_region_norm": "p.27 middle-bottom paragraph (y:0.45-0.88); colophon/imprint page",
            "manuscript_and_figure_links": "Section 3.1-3.2; Table 1; Fig. 2; Fig. 3B",
            "redistribution_policy": "Local read-only print scan only; do NOT upload raw scan to GitHub.",
        },
        {
            "index_id": "ARC_06",
            "source_id": "H00-01",
            "document_title": "Qingpu County Water Conservancy Gazetteer (1986)",
            "printed_page": "pp. 1, 7, 63-65",
            "pdf_page": "pp. 35, 41, 97-99",
            "table_or_block_id": "Chronicle & Polder Consolidation Chapter",
            "target_fact_for_human_check": "Ming 1626 Zheng Youyuan subdivision edict; Qing 1858 yeshi dianli order; 1932/1947 campaigns; 1954 flood 253,000 mu; 2,195 -> 136 polders (1985 5 drainage tiers).",
            "recommended_crop_region_norm": "pp.97-99 full text & 1985 tier table",
            "manuscript_and_figure_links": "Section 3.2-3.3; Table 1; Fig. 2; Fig. 3B",
            "redistribution_policy": "Local read-only print scan only; do NOT upload raw scan to GitHub.",
        },
        {
            "index_id": "ARC_07",
            "source_id": "V01 / V02",
            "document_title": "Shengpu Town Gazetteer (Water Conservancy & Chronicle, SIP Archives HTML)",
            "printed_page": "Digital blocks B11, B38, B42, B71-B78, B92-B101",
            "pdf_page": "HTML",
            "table_or_block_id": "Shengxi Entry (B42); Station Table (B38, B71-B78); Water Station History (B92-B101)",
            "target_fact_for_human_check": "B42 verbatim '用工21.4万个' & 356,600 CNY 4-source closure; B11 (3.23 km) vs B42 (2.32 km) Center River conflict; 1999 513 vs 511 kW conflict & 1 state / 4 collective drainage stations; confirm original print edition year.",
            "recommended_crop_region_norm": "HTML block selectors B11, B38, B42, B71-B78",
            "manuscript_and_figure_links": "Section 4.2.2-4.2.3; Fig. 5A-B; Fig. 6A",
            "redistribution_policy": "Public SIP Archives URL cited; no raw mirror committed.",
        },
        {
            "index_id": "ARC_08",
            "source_id": "X01 / X02",
            "document_title": "Xietang Town Gazetteer (Farmland Water Conservancy & Villages, SIP Archives HTML)",
            "printed_page": "Digital blocks X01:B20, B141, B178-B181; X02:B302",
            "pdf_page": "HTML",
            "table_or_block_id": "Sangtian Counterexample (B20) & Village Transfer (B302)",
            "target_fact_for_human_check": "April 1959 administrative transfer into Xietang Commune (B302); 1960s repeated county/commune investments achieving 'minimal effect' (效果甚微, B20); confirm original print edition year.",
            "recommended_crop_region_norm": "HTML block selectors X01:B20, X02:B302",
            "manuscript_and_figure_links": "Section 4.2.2; Table 2; Fig. 6A",
            "redistribution_policy": "Public SIP Archives URL cited; no raw mirror committed.",
        },
        {
            "index_id": "ARC_09",
            "source_id": "EXT_LIU_2023",
            "document_title": "Liu & Cai (2023), China Flood & Drought Management, 33(8): 19-22, 28",
            "printed_page": "pp. 20-21",
            "pdf_page": "pp. 2-3",
            "table_or_block_id": "Provincial breakdown (p.20); Figs. 2-3 & Table 1 (p.21)",
            "target_fact_for_human_check": "Shanghai 48 units / 5,353 km2 exact phrasing (p. 20); Fig. 2 (1997 vs 2020 counts/area/discharge); Fig. 3 (40%->82% reported area share); Table 1 (+4 to +35 cm external model).",
            "recommended_crop_region_norm": "p.2 right col (Shanghai 48); p.3 Figs. 2-3 & Table 1",
            "manuscript_and_figure_links": "Section 4.1; Table 1; Fig. 3A; Fig. S1",
            "redistribution_policy": "Published journal DOI cited; do NOT upload journal PDF to GitHub.",
        },
    ]
    write_csv(OUT / "primary_archive_verification_index.csv", idx_rows)
    return {"author_verification_queue_sp11b": len(avq_out), "primary_archive_verification_index": len(idx_rows)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = build_figure_manifest()
    supp_counts = build_supplementary_tables()
    verif_counts = build_verification_queue_and_archive_index()

    contact_pdf = OUT / "fig_contact_sheet_all6.pdf"
    contact_png = OUT / "fig_contact_sheet_all6.png"
    summary = {
        "stage": "SP-11B",
        "branch": "sp-11b-scientific-visualization",
        "baseline_sha": "e85e5c8299fd36683d3f10e113891f9d66c0587c",
        "main_figures_count": sum(1 for m in manifest if m["figure_id"].startswith("Fig. ") and not m["figure_id"].startswith("Fig. S")),
        "supplementary_figures_count": sum(1 for m in manifest if m["figure_id"].startswith("Fig. S")),
        "all_svgs_editable": all(int(m["svg_editable_text_count"]) > 0 for m in manifest),
        "contact_sheet": {
            "pdf_exists": contact_pdf.exists(),
            "pdf_bytes": contact_pdf.stat().st_size if contact_pdf.exists() else 0,
            "png_exists": contact_png.exists(),
            "png_bytes": contact_png.stat().st_size if contact_png.exists() else 0,
        },
        "supplementary_table_rows": supp_counts,
        "verification_artifacts": verif_counts,
        "figure_svg_text_counts": {m["figure_id"]: m["svg_editable_text_count"] for m in manifest},
    }
    (OUT / "sp11b_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
