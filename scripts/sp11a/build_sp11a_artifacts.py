"""SP-11A: Build Baseline Integration Manifest, Correction Register, Merged Author Verification Queue,
Manuscript Claim-Evidence-Citation Map, Revision Changelog (1120 -> v1), Figure/Table Plan CSV,
and Automated Manuscript Consistency Summary.

Does NOT modify any frozen datasets or prior SP-08B/09A/09B/10A/10B/10C outputs.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "outputs" / "sp11a"
MS_PATH = ROOT / "docs" / "MANUSCRIPT_v1_EN.md"
BIB_PATH = OUT_DIR / "references_manuscript_v1.bib"


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"Empty rows for {path}")
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def sha256_tree(rel_dir: str) -> str:
    h = hashlib.sha256()
    d = ROOT / rel_dir
    for p in sorted(d.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(str(p.relative_to(ROOT)).replace("\\", "/").encode("utf-8"))
            h.update(p.read_bytes())
    return h.hexdigest()


def git_out(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True, encoding="utf-8").strip()


def build_baseline_integration_manifest() -> dict:
    merge_log = git_out("log", "--merges", "--format=%H|%s", "394400738185707ce1d44338c33339148bb1033d..HEAD")
    merges = []
    for line in merge_log.splitlines():
        if "|" in line:
            sha, subj = line.split("|", 1)
            merges.append({"merge_commit_sha": sha, "subject": subj})

    frozen_dirs = [
        "data/sp07d_pilot",
        "data/sp07d_v02",
        "data/sp08b_core",
        "data/sp09a_revision",
        "outputs/sp09b",
        "outputs/sp10a",
        "outputs/sp10b",
        "outputs/sp10c",
    ]
    return {
        "target_branch": "sp-11a-manuscript-integration",
        "integration_method": "controlled_no_ff_merges_from_sp09b_common_baseline",
        "source_baselines": {
            "SP-09B": {"branch": "sp-09b-fit-synthesis", "sha": "394400738185707ce1d44338c33339148bb1033d"},
            "SP-10A": {"branch": "sp-10a-historical-evidence", "sha": "2223c70d3751c7a6ee443f934c5f1ad312d00cd8"},
            "SP-10B": {"branch": "sp-10b-system-outcome", "sha": "13e5d5ee06f9720405f8229e40f32708800e4980"},
            "SP-10C": {"branch": "sp-10c-literature-iwrm", "sha": "a17012be685c3f24bed2f20ed18f94c92fc1158c"},
        },
        "merge_commits_recorded": merges,
        "merge_conflicts_count": 0,
        "conflict_resolution_note": "Zero merge conflicts across SP-10A, SP-10B, and SP-10C; non-overlapping folder namespaces preserved all prior outputs intact.",
        "main_or_prior_branches_modified": False,
        "frozen_and_prior_output_tree_hashes": {d: sha256_tree(d) for d in frozen_dirs},
        "baseline_tests_verified_post_merge": 57,
        "reproducibility_scripts_intact": [
            "scripts/sp09a/run_sp09a.py",
            "scripts/sp09b/run_sp09b.py",
            "scripts/sp10a/run_sp10a.py",
            "scripts/sp10b/run_sp10b.py",
            "scripts/sp10c/run_sp10c.py",
            "scripts/sp11a/build_sp11a_artifacts.py",
        ],
    }


def build_correction_register() -> list[dict[str, str]]:
    """Incremental correction register covering all Research Lead SP-11A Rulings A, B, and C without overwriting prior files."""
    return [
        {
            "corr_id": "CORR_11A_01",
            "ruling_group": "A_closest_literature",
            "target_prior_artifact": "outputs/sp10c/closest_literature_comparison_matrix.csv (CMP_01, CMP_02)",
            "issue_identified": "SP-10C positioned Wang, Pendlebury & Nolf (2023) and Nolf et al. (2021) at abstract level without acknowledging that 2023 already covered collectivization, joint-polder experiments, 1959 28-polder survey, Fandian morphology, and inter-provincial disputes, and 2021 already contrasted hydrological-administrative-management units and questioned simple centralization/decentralization binaries.",
            "calibration_applied_in_sp11a": "Attempted automated full-text retrieval (Newcastle Figshare PDF & ResearchGate returned HTTP 403; OpenAlex confirms Nolf 2021 closed access; access limits logged honestly without fabrication). Updated Manuscript v1 (§1, §3.3, §5.1) to credit those exact prior contributions and focus our originality strictly on micro-archival WM-WG task pairing, cross-case synthesis, and contemporary institutional mechanism analysis.",
            "access_or_verification_status": "rl_verified_content_automated_pdf_403_logged_for_author_p0",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_02",
            "ruling_group": "A_closest_literature",
            "target_prior_artifact": "outputs/sp10c/core_literature_verification_catalog.csv",
            "issue_identified": "Two closest Chinese historical-governance papers—Zhang Genfu (2012) on 1950s-1970s consolidation ecological/social effects and Zhang Genfu & Wu Yueya (2012, DOI 10.14167/j.zjss.2012.09.003) on Wujiang inter-provincial water disputes—were in SP-10A but omitted from SP-10C's closest-literature matrix.",
            "calibration_applied_in_sp11a": "Formally integrated both works into Manuscript v1 (§1, §3.3, §5.1), unified BibTeX (zhang2012ecological, zhang2012disputes), and Claim-Evidence-Citation map; recorded abstract/metadata access status honestly and logged full-text page verification in Author Verification Queue.",
            "access_or_verification_status": "metadata_and_synopsis_verified_fulltext_pending_author",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_03",
            "ruling_group": "B_regional_quantitative",
            "target_prior_artifact": "outputs/sp10c/regional_scale_evidence_increment_and_calibration.csv (REG_CAL_03, REG_CAL_04)",
            "issue_identified": "SP-10C lacked exact Fig. 2 and Table 1 numerical values from Liu & Cai (2023).",
            "calibration_applied_in_sp11a": "Directly downloaded and verified the 5-page published PDF of Liu & Cai (2023) (10.16867/j.issn.1673-9264.2023268). Verified Fig. 2 (1997 vs 2020: polders 4,944->3,195; area 14,542->17,717 km2; discharge 10,332->20,664 m3/s), Fig. 3 (agricultural 60%->18%; urban/township 40%->82%), and Table 1 external hydrodynamic model rises (Taihu +4, Linqiao +5, Pingwang +11, Wuxi +21, Chenshu +9, Fengqiao +35, Chenmu +27, Jiaxing +22, Wangjiangjing +20 cm). Tagged strictly as external survey and external hydrodynamic model, never this study's monitoring or causal performance.",
            "access_or_verification_status": "published_full_pdf_inspected_and_rl_confirmed",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_04",
            "ruling_group": "B_regional_quantitative",
            "target_prior_artifact": "outputs/sp10c/regional_scale_evidence_increment_and_calibration.csv (REG_CAL_01, REG_CAL_02)",
            "issue_identified": "Gao & Lu (2004) seven-county names and 1980 area were pending; Yang, Wan & Li (2022) Table 1 (4,944 polders / 15,566.8 km2) baseline year remained unresolved.",
            "calibration_applied_in_sp11a": "Incorporated RL-verified Gao & Lu (2004, pp. 204-205) exact seven counties (Wujiang, Kunshan, Taicang, Qingpu, Songjiang, Jiaxing, Huzhou: ~12,800 -> 2,600 polders covering 5,860 km2 in 1980). Excluded Yang et al. (2022) Table 1 4,944/15,566.8 km2 from core Manuscript v1 body figures (citing Yang et al. 2022 solely for basin hydrological connectivity review context) and strictly avoided splicing with Liu & Cai (2023).",
            "access_or_verification_status": "rl_verified_gao2004_and_yang2022_table1_excluded_from_body",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_05",
            "ruling_group": "B_regional_quantitative_and_C_calibration",
            "target_prior_artifact": "outputs/sp10c/regional_scale_evidence_increment_and_calibration.csv (REG_CAL_05) & SP-10C Discussion",
            "issue_identified": "Shanghai's 48 polders (Liu & Cai 2023) vs 302/304 (Shanghai M04/M05) had an unverified definition gap and risked being over-read as governance misfit.",
            "calibration_applied_in_sp11a": "Full-text PDF verification of Liu & Cai (2023, p. 20) confirmed Shanghai's 48 units cover 5,353 km2 under Pudong-Puxi large macro control-zone enclosures (da kongzhipian, mean modulus ~0.25 m3/(s*km2)), whereas Shanghai M04/M05 count 302/304 nested municipal polders (1,431.4 km2). Manuscript v1 explicitly presents them as non-comparable control tiers/definitions and NEVER treats the difference as institutional misfit.",
            "access_or_verification_status": "published_full_pdf_and_primary_plan_verified",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_06",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "outputs/sp10b/system_scale_evidence_inventory.csv (SYS_06) & SP-10C Discussion",
            "issue_identified": "Required verifying whether Qingpu's 2000-2004 119 polders / 74.70M CNY in H00-02 was a plan, budget, or actual completed expenditure, and checking consistency with Jiangping.",
            "calibration_applied_in_sp11a": "Visually inspected original scan of H00-02 printed p. 166 (PDF p. 203): verbatim text states 'originally scheduled for 3 years, extended 2 years and completed at end-2004, total investment 74.70M CNY (municipal 37.30M, district 22.41M, town 14.99M) across 119 polders.' Classified accurately in Manuscript v1 as ex-post gazetteer-reported completion total (not an ex-ante budget, yet not audited final financial accounts), and transparently noted Year-2000 subtotal (18.05M CNY / 1,317.3 ha across 36 polders) vs Jiangping case entry (7.446M CNY / 746.93 ha).",
            "access_or_verification_status": "primary_gazetteer_scan_visually_verified",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_07",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-10C_DISCUSSION_EN_DRAFT_v1.md §5.2",
            "issue_identified": "Closed capital-financing accounting could be misread as verified construction efficiency.",
            "calibration_applied_in_sp11a": "Manuscript v1 (§4.2.2, Table 3, §5.1) states explicitly that arithmetically closed capital assembly verifies resource mobilization only—never construction efficiency, O&M funding, or dispatch authority.",
            "access_or_verification_status": "calibrated_in_manuscript_v1",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_08",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-09A_METHODS_AND_RESULTS_EN_v1.md §4.3 & SP-10C Discussion",
            "issue_identified": "Facility ownership (state vs collective) could be misread as actual operational dispatching authority.",
            "calibration_applied_in_sp11a": "Manuscript v1 (§4.2.3, Table 3, §5.2) strictly limits 1999 station inventories to registered ownership and explicitly states ownership registries do not verify actual day-to-day dispatch authority.",
            "access_or_verification_status": "calibrated_in_manuscript_v1",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_09",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-09A_METHODS_AND_RESULTS_EN_v1.md §4.2",
            "issue_identified": "Comparing Shengxi (1976, Jiangsu sub-polder) and Jiangping (2000, Shanghai 6-village consolidation) as a 'structural shift' implied linear institutional transition of the same unit.",
            "calibration_applied_in_sp11a": "Manuscript v1 (§4.2.2) frames them strictly as two contrasting capital-mobilization configurations across different jurisdictions, scales, and eras, explicitly ruling out linear single-unit transition.",
            "access_or_verification_status": "calibrated_in_manuscript_v1",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_10",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-10C_DISCUSSION_EN_DRAFT_v1.md §5.2 & §5.3",
            "issue_identified": "Shanghai's 137/304 planned-vs-existing boundary match risked being interpreted directly as WM-WG governance misfit.",
            "calibration_applied_in_sp11a": "Manuscript v1 (§4.1, §4.4, Table 3, §5.1) treats 137/304 strictly as a physical planning-implementation/boundary alignment count—explicitly noting it does not prove WM-WG governance misfit.",
            "access_or_verification_status": "calibrated_in_manuscript_v1",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_11",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-10C_DISCUSSION_EN_DRAFT_v1.md §5.2",
            "issue_identified": "Wujiang Yunxi post-typhoon symposium (August 2025) risked being conflated with actual gate/pump dispatch execution.",
            "calibration_applied_in_sp11a": "Manuscript v1 (§4.4, Table 3) strictly characterizes Yunxi as verified evidence of actual multi-tier operational consultation—explicitly NOT proof of actual gate/pump dispatch execution or permanent institutionalization.",
            "access_or_verification_status": "calibrated_in_manuscript_v1",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_12",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-10C_DISCUSSION_EN_DRAFT_v1.md (global architecture)",
            "issue_identified": "Needed clearer separation of unknown status from evidence strength, explicit three-dimensional structure (structural correspondence / actual operational practice / outcome representation), and guard against generalizing cross-case findings as basin-wide laws.",
            "calibration_applied_in_sp11a": "Embedded three orthogonal analytical dimensions across §2.1, §4.3, Table 3, and Fig. 5 plan; explicitly limited cross-case mechanisms to studied sites and scope conditions rather than basin-wide universal laws.",
            "access_or_verification_status": "calibrated_in_manuscript_v1",
            "prior_file_overwritten": "no",
        },
        {
            "corr_id": "CORR_11A_13",
            "ruling_group": "C_claim_calibration",
            "target_prior_artifact": "docs/SP-10C_DISCUSSION_EN_DRAFT_v1.md §5.3 & outputs/sp10c/iwrm_finding_mechanism_implication_matrix.csv (IWRM_05)",
            "issue_identified": "SP-10C recommended discharge ceilings and water-surface protection without acknowledging existing national statutory rules in Article 45 of the 2011 Regulations on the Administration of the Taihu Basin (State Council Decree No. 604).",
            "calibration_applied_in_sp11a": "Verified verbatim text of Article 45 (promulgated 7 Sept 2011, effective 1 Nov 2011: compliance with basin flood requirements, rational polder standards & external drainage river scale, strict control of consolidation, prohibition of enclosing lakes/marshes or shrinking external water area). Integrated into §1, §3.3, §4.4, Table 3, §5.2, §6, and BibTeX (statecouncil2011taihu), reframing IWRM implications around enforcement, O&M financing, and post-implementation auditing.",
            "access_or_verification_status": "official_statute_text_verified_and_integrated",
            "prior_file_overwritten": "no",
        },
    ]


def build_merged_author_verification_queue() -> list[dict[str, str]]:
    """Consolidated, deduplicated P0/P1/P2 Author Verification Queue merging SP-09A, SP-10A, SP-10B, SP-10C, and SP-11A."""
    return [
        {
            "avq_id": "AVQ_01",
            "priority": "P0_mandatory_before_submission",
            "origin_stage": "SP-10C / SP-11A Ruling A",
            "target_item": "Wang, Pendlebury & Nolf (2023) & Nolf et al. (2021) Full-Text Boundary Check",
            "current_status": "rl_verified_key_points_automated_pdf_403_closed_access",
            "action_required": "Author team to inspect institutional-access full texts of both co-authored papers to verify exact page citations (1959 28-polder survey, Fandian polder, hydrological-administrative unit matrix) and confirm zero self-duplication.",
        },
        {
            "avq_id": "AVQ_02",
            "priority": "P0_mandatory_before_submission",
            "origin_stage": "SP-11A Ruling A",
            "target_item": "张根福 (2012) & 张根福、吴月芽 (2012, DOI 10.14167/j.zjss.2012.09.003) Full-Text Verification",
            "current_status": "bib_and_synopsis_verified_cnki_fulltext_pending",
            "action_required": "Author team to check CNKI full texts of both 2012 articles to confirm exact page citations for 1950s-1970s consolidation effects and Wujiang Jiangsu-Zhejiang inter-provincial water disputes.",
        },
        {
            "avq_id": "AVQ_03",
            "priority": "P0_mandatory_before_submission",
            "origin_stage": "SP-11A Manuscript Finalization",
            "target_item": "Author Metadata, Target Journal Formatting, Hallegatte et al. (2013) DOI & Gao & Lu (2004) Final Page Sign-Off",
            "current_status": "placeholder_author_block_and_single_doi_check_pending",
            "action_required": "Finalize author order, affiliations, funding, CRediT statement, confirm Hallegatte et al. (2013) DOI (10.1038/nclimate1979), and sign off RL-verified Gao & Lu (2004, pp. 204-205) seven-county citation.",
        },
        {
            "avq_id": "AVQ_04",
            "priority": "P1_recommended_for_precision",
            "origin_stage": "SP-09A / SP-10A",
            "target_item": "Primary Gazetteer Imprint Years: Songjiang (H00-04), Shengpu (V01), Xietang (X01/X02)",
            "current_status": "zhoushi_2002_and_qingpu_1986_2006_verified_three_editions_pending",
            "action_required": "Verify exact print publication year of undated Songjiang County Water Conservancy Gazetteer (plates through Aug 1991) and original print edition years of SIP Archives digital editions of Shengpu and Xietang town gazetteers.",
        },
        {
            "avq_id": "AVQ_05",
            "priority": "P1_recommended_for_precision",
            "origin_stage": "SP-10C / SP-11A",
            "target_item": "Official Dutch Statutory Citations (2023 Waterschapswet geborgde zetels reform & 2024 Omgevingswet) + OECD (2014) Page Numbers",
            "current_status": "official_policy_summaries_verified_statute_numbers_pending",
            "action_required": "Confirm exact Staatsblad / parliamentary bill identifiers for the 2023 abolition of business seats (bedrijfszetels) and Omgevingswet Watertoets provisions before journal submission.",
        },
        {
            "avq_id": "AVQ_06",
            "priority": "P1_recommended_for_precision",
            "origin_stage": "SP-10A / SP-10C",
            "target_item": "Wang Jiange (2013), Hamashima (1982), Chien & Hong (2018), Wang & Chen (2020) Specific Chapter/Page Citations",
            "current_status": "bib_toc_abstract_verified_exact_pages_optional",
            "action_required": "Optional precision upgrade: add exact chapter/page ranges for Wang (2013) and Hamashima (1982) and verify full-text Taihu RCS examples in Chien & Hong (2018) and Wang & Chen (2020).",
        },
        {
            "avq_id": "AVQ_07",
            "priority": "P1_recommended_for_precision",
            "origin_stage": "SP-09A / SP-11A",
            "target_item": "Human Sign-Off on Visually Transcribed Primary Archival Tables & Preserved Conflicts",
            "current_status": "agent_visually_verified_human_signoff_pending",
            "action_required": "Human co-author spot-check of visually transcribed tables (Qingpu Table 5-1, Jiangping sluices pp.190-191, Zhoushi stations/cost panel pp.149-151, Shengxi 1976/1999) and Qingpu p.166 Year-2000 subtotal (18.05M CNY) vs Jiangping (7.446M CNY) note.",
        },
        {
            "avq_id": "AVQ_08",
            "priority": "P2_optional_offline_enhancement",
            "origin_stage": "SP-10B (VERD_B1)",
            "target_item": "Offline Print Inspection of Qingpu Water Affairs Gazetteer (2001-2020) (published Dec 2025)",
            "current_status": "offline_print_only_online_stop_verdict",
            "action_required": "Non-blocking optional check: if print copy becomes accessible offline, verify post-2000 Jiangping operation and six-village committee records; otherwise retain the explicit end-2000 evidence stop-line.",
        },
        {
            "avq_id": "AVQ_RESOLVED_01",
            "priority": "RESOLVED_in_SP11A",
            "origin_stage": "SP-10C AV_SP10C_02 & AV_SP10C_03",
            "target_item": "Liu & Cai (2023) Fig. 2, Table 1, Shanghai 48 Definition & Gao & Lu (2004) 7 Counties + H00-02 p.166 Verification + Zhoushi 2002 Imprint",
            "current_status": "resolved_via_full_pdf_and_original_scan_inspection",
            "action_required": "Resolved in SP-11A: Liu & Cai (2023) full 5-page PDF inspected; Shanghai 48 confirmed as 5,353 km2 macro control-zone enclosures; Gao & Lu 7 counties + 5,860 km2 incorporated; H00-02 p.166 visually confirmed as ex-post completion total; Zhoushi CIP verified May 2002; Yang et al. (2022) Table 1 unconfirmed baseline excluded from core body figures.",
        },
    ]


def build_claim_evidence_citation_map() -> list[dict[str, str]]:
    """Section-by-section Manuscript Claim-Evidence-Citation traceability matrix."""
    return [
        {
            "map_id": "MAP_01",
            "manuscript_section": "1. Introduction",
            "core_claim_summary": "Prior scholarship established Taihu continuing polder heritage (incl. collectivization, 1959 28-polder survey, Fandian, inter-provincial disputes), YRD-RMS macro unit mapping & centralization critique, and 1950s-70s boundary disputes; our increment is micro-archival WM-WG task pairing, 3D synthesis, and contemporary polder mechanisms.",
            "analytical_dimension": "literature_positioning",
            "repo_evidence_or_synthesis_ids": "CORR_11A_01; CORR_11A_02; CMP_01–CMP_08",
            "public_citations": "Wang (2013); Wang, Pendlebury & Nolf (2023); Nolf et al. (2021); Zhang (2012); Zhang & Wu (2012); Gao & Lu (2004); Liu & Cai (2023); Yang et al. (2022)",
            "bibtex_keys": "wang2013watertown;wang2023heritage;nolf2021delta;zhang2012ecological;zhang2012disputes;gao2004boundary;liu2023taihu;yang2022connectivity",
            "verification_status": "crossref_and_rl_verified_fulltext_p0_queued_for_4_works",
        },
        {
            "map_id": "MAP_02",
            "manuscript_section": "2. Analytical Framework & Methods",
            "core_claim_summary": "WM vs WG distinction operationalized across 3 orthogonal dimensions (structural correspondence, actual operational practice, outcome representation), 34 archival excerpts / 89 entities / 52 lineages / 36 WM / 38 WG / 189 observations / 25 relations / 10 non-inference guardrails; zero composite scores.",
            "analytical_dimension": "methodology_and_epistemology",
            "repo_evidence_or_synthesis_ids": "SP08B/09A/09B corpus; NEG_001–NEG_08B_03",
            "public_citations": "Pahl-Wostl (2009); Woodhouse & Muller (2017); Young (2002); Ekstrom & Young (2009); Moss (2012); Epstein et al. (2015)",
            "bibtex_keys": "pahlwostl2009conceptual;woodhouse2017historical;young2002institutional;ekstrom2009functional;moss2012spatial;epstein2015institutional",
            "verification_status": "reproducibly_validated_by_unit_tests",
        },
        {
            "map_id": "MAP_03",
            "manuscript_section": "3.1 Tangpu Weitian (8th-11th c.)",
            "core_claim_summary": "Early Warring States/Han/Eastern Wu tuntian did not form a continuous Taihu polder regime; institutionalized tangpu weitian emerged under Late Tang-Wuyue (Dushui Yingtian Shi, Liaoqian corps) and Northern Song (1069 rules); raw disaster tallies withdrawn as performance proof.",
            "analytical_dimension": "historical_context",
            "repo_evidence_or_synthesis_ids": "HPROF_00; HPROF_01; HQ_01; HSRC_01; HSRC_02; HSRC_07–09",
            "public_citations": "Miao (1982, 1985); Wang (1989); Zheng (1987); Qingpu County Water Conservancy Gazetteer (1986, p. 63); Songjiang County Water Conservancy Gazetteer (p. 6)",
            "bibtex_keys": "miao1982tangpu;miao1985history;wang1989easternwu;zheng1987technical;qingpu1986gazetteer;songjiang1991gazetteer",
            "verification_status": "primary_gazetteers_and_verified_secondary",
        },
        {
            "map_id": "MAP_04",
            "manuscript_section": "3.2 Subdivided Polders (12th c.-1949)",
            "core_claim_summary": "Sustained state trunk-river mobilization (1293 >130,000 workers; 1404 Xia Yuanji; Panlong Tang 17+ dredgings incl. 1723-25 3-county dredging) coexisted with technologically adaptive micro-polder subdivision (1626 Qingpu edict for manual bailing) and yeshi dianli co-governance (1626, 1858); 2,195 small polders in Qingpu by 1949.",
            "analytical_dimension": "historical_context",
            "repo_evidence_or_synthesis_ids": "HPROF_02; HQ_02–HQ_07; HSRC_01; HSRC_02; HSRC_11–14",
            "public_citations": "Songjiang Gazetteer (pp. 6, 56-57); Qingpu Gazetteer (1986, pp. 7, 63-64); Hamashima (1982); Lin (1986); Geng & Sun (1980); Wang (2013)",
            "bibtex_keys": "songjiang1991gazetteer;qingpu1986gazetteer;hamashima1982ming;lin1986tangzhang;geng1980zhuwei;wang2013watertown",
            "verification_status": "primary_gazetteers_inspected_and_verified_secondary",
        },
        {
            "map_id": "MAP_05",
            "manuscript_section": "4.1 Regional Engineering (External Basin & Boundary)",
            "core_claim_summary": "1997->2020 basin polders 4,944->3,195, area 14,542->17,717 km2, pumping 10,332->20,664 m3/s, urban share 40%->82%, Table 1 external model rises +4 to +35 cm; 7 boundary counties early PRC ~12,800->2,600 (5,860 km2) by 1980; Shanghai 48 macro control zones (5,353 km2) non-comparable with 302/304 nested municipal polders (1,431.4 km2).",
            "analytical_dimension": "outcome_representation",
            "repo_evidence_or_synthesis_ids": "CORR_11A_03; CORR_11A_04; CORR_11A_05; SYS_10; SYS_11",
            "public_citations": "Liu & Cai (2023, pp. 20-21, Figs. 2-3, Table 1); Gao & Lu (2004, pp. 204-205); Shanghai Municipal Water Authority (2023, 2024)",
            "bibtex_keys": "liu2023taihu;gao2004boundary;shanghai2023guidelines;shanghai2024plan",
            "verification_status": "published_full_pdf_and_rl_verified",
        },
        {
            "map_id": "MAP_06",
            "manuscript_section": "4.1 Regional Engineering (County & Town Archives)",
            "core_claim_summary": "Qingpu 2,195->136 (1985)->145 (2000; 480 gates, 284 stations, 422.55 m3/s; Table 5-1 exact closure incl. 61.6 km Shangta fn.1) & 2000-2004 119 polders / 74.70M CNY ex-post gazetteer completion total (49.93/30.00/20.07%); Songjiang 135 polders (233.56M CNY 50.82/49.18%); Zhoushi 127->9 & 5->34->50 stations.",
            "analytical_dimension": "structural_correspondence",
            "repo_evidence_or_synthesis_ids": "SYS_02–SYS_09; CORR_11A_06",
            "public_citations": "Qingpu Gazetteer (1986, pp. 64-65); Qingpu Gazetteer (2006, pp. 166-168); Songjiang Gazetteer (p. 4); Zhoushi Gazetteer (Tang & Chen, 2002, pp. 144, 148, 150-151)",
            "bibtex_keys": "qingpu1986gazetteer;qingpu2006gazetteer;songjiang1991gazetteer;tang2002zhoushi",
            "verification_status": "primary_archive_scans_arithmetically_verified",
        },
        {
            "map_id": "MAP_07",
            "manuscript_section": "4.2.1 Jiangping Case (1999-2000)",
            "core_claim_summary": "1999 Meiyu flood (686.6 mm, 3.93 m, ~2M CNY loss) followed in gazetteer account by separate 7.1 km Qingkun boundary dike (>0.8M CNY), 6-village consolidation (746.93 ha, 8 new 4 m sluices with Caijia 2/Nanshan 3 & Jiangjia unlisted), 7.446M CNY 50/30/20% funding, and 6-village management committee; post-2000 operations indeterminate.",
            "analytical_dimension": "structural_correspondence",
            "repo_evidence_or_synthesis_ids": "EV_08B_JP_01–06; EV_C01; SYN_04; OUT2_01; OUT2_11; OUT2_12; OUT2_17",
            "public_citations": "Qingpu Water Conservancy Gazetteer (2006, pp. 166, 182-183, 190-191, 231)",
            "bibtex_keys": "qingpu2006gazetteer",
            "verification_status": "primary_archive_scans_visually_verified",
        },
        {
            "map_id": "MAP_08",
            "manuscript_section": "4.2.2 Shengxi, Sangtian & Qingpu O&M Counterexamples",
            "core_claim_summary": "Shengxi 1976 north 5,000 mu closed 4-source capital (356,600 CNY: 31.44/22.29/32.25/14.02%) + 214,000 labor-days contrasts with Jiangping 2000 across jurisdictions/scales/eras (not linear transition; closure ≠ efficiency). Sangtian 1960s investments yielded 'minimal effect'; Qingpu 2000 county record documents widespread off-season neglect & theft.",
            "analytical_dimension": "outcome_representation",
            "repo_evidence_or_synthesis_ids": "EV_H01–08; SYN_07; SYN_08; OUT2_06; OUT2_15; CORR_11A_07; CORR_11A_09",
            "public_citations": "Shengpu Town Gazetteer (B11, B42); Xietang Town Gazetteer (B20, B302); Qingpu Gazetteer (2006, p. 167)",
            "bibtex_keys": "shengpu2021gazetteer;xietang2021gazetteer;qingpu2006gazetteer",
            "verification_status": "primary_archive_inspected",
        },
        {
            "map_id": "MAP_09",
            "manuscript_section": "4.2.3 Zhoushi & Shengxi (1989-1999)",
            "core_claim_summary": "1999 active drainage-capable stations: Zhoushi 14 state/1 collective (Miaojing 8/0, all 6 collective pure irrigation) vs Shengxi 1 state/4 collective (ownership ≠ dispatch); Zhoushi dual-scale cost accounting (station irrigation vs joint-polder drainage, 88 points); town-wide 1991/1995 mobilization yet 1999 Zhoushi breach flooding ~10,000 mu (>5M CNY).",
            "analytical_dimension": "actual_operational_practice",
            "repo_evidence_or_synthesis_ids": "EV_H09–15; SYN_01–03; SYN_09; SYN_10; OUT2_07; OUT2_08; OUT2_13; OUT2_14; OUT2_16; CORR_11A_08",
            "public_citations": "Zhoushi Gazetteer (Tang & Chen, 2002, pp. 35-36, 41, 149-155); Shengpu Gazetteer (B38, B71-78, B92, B96-101, Chronicle)",
            "bibtex_keys": "tang2002zhoushi;shengpu2021gazetteer",
            "verification_status": "primary_archive_scans_visually_verified",
        },
        {
            "map_id": "MAP_10",
            "manuscript_section": "4.4 Contemporary Mechanisms & Art. 45",
            "core_claim_summary": "Statutory baseline: 2011 Taihu Basin Regulations Art. 45 restricts consolidation & bans shrinking external water area. Contemporary instruments stratified by realization state: reported consultation/progress (Yunxi Aug 2025 consultation ≠ dispatch; SIP 60% repair), prescribed (Shanghai 2023 Guidelines 137/304 boundary count ≠ misfit; Xibei 2022 plan), planned (Shanghai 2023-2035 Plan; Xiuzhou 2024 budget), contracted (SIP Lot B 13.8187M CNY, 2027-2028).",
            "analytical_dimension": "actual_operational_practice",
            "repo_evidence_or_synthesis_ids": "EV_C03–C08; EV_08B_M10_01; SYN_11–15; OUT2_05; OUT2_09; OUT2_10; OUT2_19; CORR_11A_10; CORR_11A_11; CORR_11A_13",
            "public_citations": "State Council (2011, Art. 45); Wujiang Water Affairs Bureau (2025); SIP Admin. Committee (2025); Shanghai Municipal Water Authority (2023, 2024); Xibei Gov. (2022, 2024); Xiuzhou Gov. (2024); SIP Eco. Env. Bureau (2026)",
            "bibtex_keys": "statecouncil2011taihu;wujiang2025yunxi;sip2025renovation;shanghai2023guidelines;shanghai2024plan;xibei2022emergency;xibei2024report;xiuzhou2024targets;sip2026contract",
            "verification_status": "official_documents_archived_and_verified",
        },
        {
            "map_id": "MAP_11",
            "manuscript_section": "5.1–5.2 Theoretical Dialogue & IWRM Implications",
            "core_claim_summary": "Connects cross-case evidence to polycentric diversity (Ostrom 2010), spatial-fit critique (Moss 2012), fit-outcome gap (Epstein et al. 2015), and River Chief System corridor literature (Chien & Hong 2018; Wang & Chen 2020; Li et al. 2020; Ouyang et al. 2020; Wu et al. 2020); frames 5 bounded IWRM implications beyond existing Art. 45 prohibitions.",
            "analytical_dimension": "normative_implication",
            "repo_evidence_or_synthesis_ids": "IWRM_01–IWRM_06; CORR_11A_12; CORR_11A_13",
            "public_citations": "Ostrom (2010); Moss (2012); Young (2002); Epstein et al. (2015); Biswas (2004); Giordano & Shah (2014); Benson et al. (2015); OECD (2011, 2015); Chien & Hong (2018); Wang & Chen (2020); Li et al. (2020); Ouyang et al. (2020); Wu et al. (2020)",
            "bibtex_keys": "ostrom2010polycentric;moss2012spatial;young2002institutional;epstein2015institutional;biswas2004iwrm;giordano2014iwrm;benson2015iwrm;oecd2011multilevel;oecd2015principles;chien2018river;wang2020rcs;li2020rcs;ouyang2020rcs;wu2020participation",
            "verification_status": "crossref_and_official_docs_verified",
        },
        {
            "map_id": "MAP_12",
            "manuscript_section": "5.3 Bounded Dutch Comparative Reflection",
            "core_claim_summary": "Corrects MS 1120 historical centralization error (12th-13th c. bottom-up waterschappen vs 1798 Rijkswaterstaat); contrasts 21 water authorities, earmarked taxes & Deltafonds, Room for the River/Watertoets/Omgevingswet, centralized framing + decentralized execution, and OECD 2014 awareness gap + 2023 geborgde zetels reform with explicit constitutional/fiscal non-transferability.",
            "analytical_dimension": "normative_implication",
            "repo_evidence_or_synthesis_ids": "NL_01–NL_05",
            "public_citations": "OECD (2014); Havekes et al. (2017); Rijke et al. (2012); Zevenbergen et al. (2015); van Alphen (2016); Edelenbos et al. (2017); van der Brugge et al. (2005); Nillesen & Kok (2015); Government of the Netherlands (2023)",
            "bibtex_keys": "oecd2014netherlands;havekes2017dutch;rijke2012room;zevenbergen2015room;vanalphen2016delta;edelenbos2017stakeholder;vanderbrugge2005transition;nillesen2015integrated;dutchgov2023reforms",
            "verification_status": "crossref_and_official_summaries_verified_statutes_p1",
        },
    ]


def build_revision_changelog_1120_to_v1() -> list[dict[str, str]]:
    """Section-level revision changelog mapping original Manuscript 1120 to reconstructed Manuscript v1."""
    return [
        {
            "rev_id": "REV_01",
            "ms1120_section": "Title, Highlights & Abstract (P0–P13)",
            "manuscript_v1_section": "Title & Abstract",
            "revision_action": "rewritten",
            "key_changes_and_rationale": "Replaced unverified 'Collaborative Governance / Centralized vs Decentralized pendulum' title & highlights with Taihu Basin WM-WG evolution and IWRM framing; embedded multi-scale empirical scope, 3D analytical separation, and calibrated findings.",
            "reviewer_comment_addressed": "Editor & Reviewer #1 (research-paper identity); Reviewer #2 #2 (novelty & significance)",
        },
        {
            "rev_id": "REV_02",
            "ms1120_section": "1 Introduction (P14–P22)",
            "manuscript_v1_section": "1. Introduction",
            "revision_action": "substantially_reconstructed",
            "key_changes_and_rationale": "Connected four scholarly streams organically (Wang 2013, Wang/Pendlebury/Nolf 2023, Nolf et al. 2021, Zhang 2012, Zhang & Wu 2012, Gao & Lu 2004, Liu & Cai 2023, institutional fit/IWRM, River Chief System); replaced broad 'lack of history' gap with three sharp verifiable gaps, calibrated RQ1-RQ2, and explicit original increments.",
            "reviewer_comment_addressed": "Reviewer #2 #1 (connect cited literature) & #2 (explain novelty/significance)",
        },
        {
            "rev_id": "REV_03",
            "ms1120_section": "2 Methodology (P23–P29: thin Study Area & Content Analysis)",
            "manuscript_v1_section": "2. Analytical Framework and Methods (§2.1–§2.4)",
            "revision_action": "replaced_with_rigorous_empirical_methods",
            "key_changes_and_rationale": "Removed Dongting Lake mis-citation (Wang et al. 2016) and YRD/Taihu statistical conflation; established WM-WG 3D framework (structural / operational / outcome), four-tier multi-scale design, primary archival visual verification protocol, semantic coding & non-automated pairing, 10 negative boundary tests, and non-splicing rules.",
            "reviewer_comment_addressed": "Editor & Reviewer #1 (no real data collection/analysis methods); Reviewer #2 #3 & #5",
        },
        {
            "rev_id": "REV_04",
            "ms1120_section": "3 A Historical Review: 3.1–3.4 (P30–P61)",
            "manuscript_v1_section": "3. Historical Evolution of Taihu Polder Systems (§3.1–§3.3)",
            "revision_action": "scientifically_reconstructed_and_calibrated",
            "key_changes_and_rationale": "Preserved long-term historical motif while removing NW China tuntian mis-citation (Luo et al. 2017), correcting 1,800-year Tuntian stretch & 1430 reform error, withdrawing Wuyue '86 years 4 floods' causal claim, proving Ming-Qing trunk-river state continuity & 1626 manual-drainage adaptation from Qingpu/Songjiang gazetteers, and distinguishing evidence granularity across eras.",
            "reviewer_comment_addressed": "Reviewer #1 & #2 (evidence rigor; avoiding unsupported binary governance narratives)",
        },
        {
            "rev_id": "REV_05",
            "ms1120_section": "None (MS 1120 lacked an empirical Results section)",
            "manuscript_v1_section": "4. Results (§4.1–§4.4, Tables 1–3)",
            "revision_action": "newly_built_empirical_core",
            "key_changes_and_rationale": "Constructed full multi-scale empirical Results: §4.1 non-spliced regional transformation (Liu & Cai 2023 survey + external model; Gao & Lu 2004 7 counties; Qingpu/Songjiang/Zhoushi/Shanghai); §4.2 3 core archival cases (Jiangping, Shengxi, Zhoushi) + Sangtian counterexample; §4.3 3D cross-case synthesis; §4.4 realization-stratified contemporary mechanisms + 2011 Art. 45 statutory baseline.",
            "reviewer_comment_addressed": "Editor & Reviewer #1 ('no real results presented'); Reviewer #2 #3 & #6",
        },
        {
            "rev_id": "REV_06",
            "ms1120_section": "4 Collaborative Governance Towards IWRM: Insights from the Dutch Experience (P62–P67)",
            "manuscript_v1_section": "5. Discussion (§5.1–§5.4, Table 4)",
            "revision_action": "reconstructed_and_factually_corrected",
            "key_changes_and_rationale": "Expanded into structured theoretical positioning (§5.1), 5-dimension IWRM chain calibrated to existing 2011 Art. 45 (§5.2), bounded Dutch reflection (§5.3) correcting P64 historical centralization error, adding earmarked taxes/Deltafonds, OECD 2014 awareness gap & 2023 geborgde zetels reform, and explicit evidentiary boundaries (§5.4).",
            "reviewer_comment_addressed": "Reviewer #2 #4 (distinguish IWRM & governance models) & #6 (facts must support discussion)",
        },
        {
            "rev_id": "REV_07",
            "ms1120_section": "4 Conclusion [misnumbered] (P68–P71)",
            "manuscript_v1_section": "6. Conclusion + Data Availability + Supplementary Materials + References",
            "revision_action": "rewritten_and_renumbered",
            "key_changes_and_rationale": "Fixed duplicate section numbering ('4 Conclusion' -> '6. Conclusion'); withdrew unsupported ancient centralized superiority claims (P70-P71); directly answered RQ1 and RQ2 with verified empirical and methodological contributions; added Data Availability, Supplementary Materials, and 61 unified verified references.",
            "reviewer_comment_addressed": "Reviewer #2 #6 (stronger, evidence-backed conclusion)",
        },
    ]


def build_figure_table_plan_csv() -> list[dict[str, str]]:
    return [
        {
            "item_id": "Fig. 1",
            "item_type": "main_figure",
            "manuscript_section": "2.2",
            "title_en": "Multi-Scale Study Area and Purposive Case Locator Map of the Taihu Basin",
            "argumentative_purpose": "Establish YRD -> Taihu Basin -> purposive case spatial hierarchy and replace MS 1120 mislabeled map.",
            "data_dependencies": "GIS basin/river/provincial layers + coordinates of 3 core historical, 1 auxiliary, and 5 contemporary sites",
            "sp11a_status": "planned_only_defer_production_to_sp11b",
        },
        {
            "item_id": "Fig. 2",
            "item_type": "main_figure",
            "manuscript_section": "3",
            "title_en": "Non-Linear Long-Term Evolution of Hydraulic Scale, Technology, and Layered State-Local Governance (8th c. CE-Present)",
            "argumentative_purpose": "Refute centralized-vs-decentralized pendulum narrative and display explicit evidence granularity tiers.",
            "data_dependencies": "outputs/sp10a/historical_wm_wg_profiles.csv; outputs/sp10a/historical_quantitative_records.csv",
            "sp11a_status": "planned_only_defer_production_to_sp11b",
        },
        {
            "item_id": "Fig. 3",
            "item_type": "main_figure",
            "manuscript_section": "4.1",
            "title_en": "Non-Spliced Regional Engineering Transformation Profiles Across Basin, Boundary-County, County, Town, and Municipal Tiers",
            "argumentative_purpose": "Anchor micro-cases inside regional consolidation and 1997-2020 pumping growth while quarantining Liu & Cai Table 1 external model and Shanghai 48 vs 302/304 tiers.",
            "data_dependencies": "outputs/sp10b/qingpu_2000_town_polders.csv; outputs/sp10b/shanghai_shuilipian_existing_vs_planned.csv; outputs/sp11a/correction_register_sp11a.csv",
            "sp11a_status": "planned_only_defer_production_to_sp11b",
        },
        {
            "item_id": "Fig. 4",
            "item_type": "main_figure",
            "manuscript_section": "4.2",
            "title_en": "Late-Twentieth-Century Micro-Archival Evidence: Jiangping Event Chain, Contrasting Capital Configurations, 1999 Ownership Divergence, and Zhoushi Dual-Scale Costs",
            "argumentative_purpose": "Present full quantitative micro-archival core across Jiangping, Shengxi, and Zhoushi with stop-line and ownership≠dispatch guards.",
            "data_dependencies": "outputs/sp09a/jiangping_metrics_derived.json; data/sp08b_core/",
            "sp11a_status": "planned_only_defer_production_to_sp11b",
        },
        {
            "item_id": "Fig. 5",
            "item_type": "main_figure",
            "manuscript_section": "4.3-4.4",
            "title_en": "Three-Dimensional Cross-Case Synthesis Matrix and Outcome Evidence Inventory",
            "argumentative_purpose": "Visually separate structural correspondence, actual operation, and outcomes (0 independent monitoring / 0 causal net effects) with zero composite scores.",
            "data_dependencies": "outputs/sp09b/cross_case_fit_synthesis_matrix.csv; outputs/sp10b/outcome_evidence_inventory_v2.csv",
            "sp11a_status": "planned_only_defer_production_to_sp11b",
        },
        {
            "item_id": "Table 1",
            "item_type": "main_table",
            "manuscript_section": "4.1",
            "title_en": "Multi-Scale Regional Engineering Profiles of Taihu Basin Polder Systems (Non-Spliced)",
            "argumentative_purpose": "Present verified external and primary regional engineering benchmarks with explicit non-splicing rules.",
            "data_dependencies": "Liu & Cai (2023); Gao & Lu (2004); outputs/sp10b/*.csv; outputs/sp11a/correction_register_sp11a.csv",
            "sp11a_status": "drafted_in_manuscript_v1",
        },
        {
            "item_id": "Table 2",
            "item_type": "main_table",
            "manuscript_section": "4.2",
            "title_en": "Purposive Empirical Cases and Contemporary Mechanism Contrasts",
            "argumentative_purpose": "Summarize WM scope, WG configuration, realization state, and primary evidentiary limit across all cases.",
            "data_dependencies": "data/sp08b_core/; outputs/sp09b/wm_wg_paired_reconstruction.csv",
            "sp11a_status": "drafted_in_manuscript_v1",
        },
        {
            "item_id": "Table 3",
            "item_type": "main_table",
            "manuscript_section": "4.3",
            "title_en": "Cross-Case WM-WG Synthesis Across Three Analytical Dimensions",
            "argumentative_purpose": "Synthesize findings strictly by structural correspondence, actual operational practice, and outcome representation.",
            "data_dependencies": "outputs/sp09b/cross_case_fit_synthesis_matrix.csv; outputs/sp10b/outcome_evidence_inventory_v2.csv",
            "sp11a_status": "drafted_in_manuscript_v1",
        },
        {
            "item_id": "Table 4",
            "item_type": "main_table",
            "manuscript_section": "5.3",
            "title_en": "Bounded Comparative Reflection on Shared Polder Governance Problems: Taihu Basin vs. The Netherlands",
            "argumentative_purpose": "Deliver problem-dimensioned comparative reflection with documented Dutch tensions and non-transferability limits.",
            "data_dependencies": "outputs/sp10c/dutch_comparative_reflection_matrix.csv",
            "sp11a_status": "drafted_in_manuscript_v1",
        },
        {
            "item_id": "Table S1",
            "item_type": "supplementary_table",
            "manuscript_section": "Supplementary Materials",
            "title_en": "Primary Archival Source Catalog, SHA-256 Metadata, and Public-to-Database Traceability Register",
            "argumentative_purpose": "Provide full reviewer auditability without cluttering main text with internal coding IDs.",
            "data_dependencies": "outputs/sp09b/wm_wg_paired_reconstruction.csv; outputs/sp10a/historical_source_catalog.csv; outputs/sp11a/manuscript_claim_evidence_citation_map.csv",
            "sp11a_status": "planned_for_sp11b_packaging",
        },
        {
            "item_id": "Table S2",
            "item_type": "supplementary_table",
            "manuscript_section": "Supplementary Materials",
            "title_en": "Complete Outcome Evidence Inventory, Ten Non-Inference Guardrails, and SP-11A Correction Register",
            "argumentative_purpose": "Document full epistemic boundaries, zero-monitoring audit, and incremental claim calibrations.",
            "data_dependencies": "outputs/sp10b/outcome_evidence_inventory_v2.csv; outputs/sp11a/correction_register_sp11a.csv",
            "sp11a_status": "planned_for_sp11b_packaging",
        },
    ]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = build_baseline_integration_manifest()
    corr = build_correction_register()
    avq = build_merged_author_verification_queue()
    cmap = build_claim_evidence_citation_map()
    rev = build_revision_changelog_1120_to_v1()
    ftp = build_figure_table_plan_csv()

    (OUT_DIR / "baseline_integration_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_csv(OUT_DIR / "correction_register_sp11a.csv", corr)
    write_csv(OUT_DIR / "author_verification_queue_merged.csv", avq)
    write_csv(OUT_DIR / "manuscript_claim_evidence_citation_map.csv", cmap)
    write_csv(OUT_DIR / "manuscript_revision_changelog_1120_to_v1.csv", rev)
    write_csv(OUT_DIR / "figure_table_plan.csv", ftp)

    ms_text = MS_PATH.read_text(encoding="utf-8")
    # Strip editorial HTML comment before computing formal manuscript body stats
    body_text = re.sub(r"<!--.*?-->", "", ms_text, flags=re.S)
    ref_split = body_text.split("## References", 1)
    main_prose = ref_split[0]
    bib_text = BIB_PATH.read_text(encoding="utf-8")
    bib_keys = re.findall(r"@\w+\{([^,]+),", bib_text)
    ref_bullets = [ln for ln in (ref_split[1].splitlines() if len(ref_split) > 1 else []) if ln.strip().startswith("- ")]

    summary = {
        "manuscript_total_words_incl_refs": len(body_text.split()),
        "manuscript_body_words_excl_refs": len(main_prose.split()),
        "references_in_manuscript_count": len(ref_bullets),
        "bibtex_entries_count": len(bib_keys),
        "verify_tags_in_manuscript_count": len(re.findall(r"\[VERIFY:", body_text)),
        "correction_register_count": len(corr),
        "author_queue_counts": dict(Counter(r["priority"] for r in avq)),
        "claim_map_rows": len(cmap),
        "revision_changelog_rows": len(rev),
        "figure_table_plan_counts": dict(Counter(r["item_type"] for r in ftp)),
        "merge_conflicts_count": manifest["merge_conflicts_count"],
        "independent_monitoring_count": 0,
        "causal_net_effect_count": 0,
    }
    (OUT_DIR / "sp11a_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
