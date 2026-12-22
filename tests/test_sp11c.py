"""Automated verification suite for SP-11C scientific calibration, refined Figs. 1-7 & Fig. S1,
reader-facing Supplementary Materials v2, separated internal audit logs, and Manuscript v2.
"""

from __future__ import annotations

import csv
import json
import re
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "sp11c"
FIG_DIR = OUT / "figures"
FDATA = OUT / "figure_data"
SUPP = OUT / "supplementary"
AUDIT = OUT / "internal_audit"
DOCS = ROOT / "docs"


class TestSP11CRefinement(unittest.TestCase):
    EXPECTED_FIG_STEMS = [
        "fig1_study_area",
        "fig2_historical_evolution",
        "fig3_regional_transformation",
        "fig4_jiangping_event",
        "fig5_cross_case_profiles",
        "fig6_historical_wm_wg_synthesis",
        "fig7_contemporary_mechanisms",
        "figs1_external_hydrodynamic_model",
    ]

    def test_dynamic_pairing_counts_exact_parity_with_frozen_corpus(self) -> None:
        with (ROOT / "outputs" / "sp09b" / "wm_wg_paired_reconstruction.csv").open(encoding="utf-8-sig") as f:
            frozen = list(csv.DictReader(f))
        with (SUPP / "Table_S3_full_wm_wg_paired_relations_v2.csv").open(encoding="utf-8-sig") as f:
            s3 = list(csv.DictReader(f))
        self.assertEqual(len(frozen), 55)
        self.assertEqual(len(s3), 55)

        cnt = Counter(r["alignment_status"] for r in frozen)
        self.assertEqual(cnt["paired_explicit"], 24)
        self.assertEqual(cnt["paired_bounded_scope"], 5)
        self.assertEqual(cnt["paired_candidate"], 8)
        self.assertEqual(cnt["wm_only_unpaired"], 13)
        self.assertEqual(cnt["wg_only_unpaired"], 5)

        rels = {r["relation_id"] for r in frozen if r["relation_id"].strip()}
        self.assertEqual(len(rels), 25)

        dyn = json.loads((FDATA / "fig6_raw_pairing_counts.json").read_text(encoding="utf-8"))
        for k, expected in [
            ("total_records", 55),
            ("paired_total", 37),
            ("unpaired_total", 18),
            ("paired_explicit", 24),
            ("paired_bounded_scope", 5),
            ("paired_candidate", 8),
            ("wm_only_unpaired", 13),
            ("wg_only_unpaired", 5),
            ("distinct_relation_ids_count", 25),
        ]:
            self.assertEqual(dyn[k], expected, f"Mismatch on dynamic count {k}")

        # Manifest must reflect dynamic 24/5/8/13/5 and NEVER contain legacy 22/4/7/16/6 error
        manifest_txt = (OUT / "figure_data_claim_manifest_v2.json").read_text(encoding="utf-8")
        self.assertIn("24 explicit", manifest_txt)
        self.assertIn("5 bounded_scope", manifest_txt)
        self.assertIn("8 candidate", manifest_txt)
        self.assertNotIn("22 explicit", manifest_txt)

    def test_fig6_fig7_aggregation_non_conflation_and_full_traceability(self) -> None:
        with (ROOT / "outputs" / "sp09b" / "wm_wg_paired_reconstruction.csv").open(encoding="utf-8-sig") as f:
            frozen = list(csv.DictReader(f))
        all_paired_pks = sorted(r["pair_key"] for r in frozen if r["alignment_status"].startswith("paired_"))
        all_unpaired_pks = sorted(r["pair_key"] for r in frozen if not r["alignment_status"].startswith("paired_"))

        with (OUT / "fig6_fig7_aggregation_mapping.csv").open(encoding="utf-8-sig") as f:
            mp = list(csv.DictReader(f))
        by_gid = {r["group_id"]: r for r in mp}

        # Strict non-conflation separation checks
        self.assertIn("REL_D_010", by_gid["HG_02"]["relation_ids"])
        self.assertNotIn("REL_08B_002", by_gid["HG_02"]["relation_ids"])  # Qingkun isolated in HG_03
        self.assertNotIn("REL_D_001", by_gid["HG_02"]["relation_ids"])    # Xietang 1950 isolated in HG_04
        self.assertEqual(by_gid["HG_03"]["relation_ids"], "REL_08B_002")
        self.assertEqual(by_gid["HG_04"]["relation_ids"], "REL_D_001")
        self.assertNotIn("REL_D_017", by_gid["HG_06"]["relation_ids"])    # Candidate cost link isolated in HG_07
        self.assertEqual(by_gid["HG_07"]["relation_ids"], "REL_D_017")

        # 1-to-1 exhaustive paired coverage (all 37 paired rows accounted for once)
        covered_paired: list[str] = []
        for r in mp:
            if r["group_id"] == "UNPAIRED_18":
                continue
            pks = [x.strip() for x in r["pair_keys"].split(";") if x.strip() and not x.strip().startswith("(")]
            covered_paired.extend(pks)
        self.assertEqual(len(covered_paired), 37)
        self.assertEqual(sorted(covered_paired), all_paired_pks)

        unpaired_logged = sorted(x.strip() for x in by_gid["UNPAIRED_18"]["pair_keys"].split(";") if x.strip())
        self.assertEqual(unpaired_logged, all_unpaired_pks)

    def test_all_8_figures_exist_editable_svg_and_contact_sheet_v2(self) -> None:
        ns = {"svg": "http://www.w3.org/2000/svg"}
        for stem in self.EXPECTED_FIG_STEMS:
            for ext in (".svg", ".pdf", ".png"):
                p = FIG_DIR / f"{stem}{ext}"
                self.assertTrue(p.exists(), f"Missing SP-11C figure output: {p}")
                self.assertGreater(p.stat().st_size, 5000)
            root = ET.fromstring((FIG_DIR / f"{stem}.svg").read_text(encoding="utf-8"))
            self.assertGreater(len(root.findall(".//svg:text", ns)), 20)

        for ext in (".pdf", ".png"):
            cs = OUT / f"fig_contact_sheet_v2{ext}"
            self.assertTrue(cs.exists())
            self.assertGreater(cs.stat().st_size, 100000)

    def test_manuscript_v2_quality_word_counts_facts_and_preserved_prior_versions(self) -> None:
        # Prior versions preserved
        self.assertTrue((DOCS / "MANUSCRIPT_v1_EN.md").exists())
        self.assertTrue((DOCS / "MANUSCRIPT_v1.1_EN.md").exists())

        txt = (DOCS / "MANUSCRIPT_v2_EN.md").read_text(encoding="utf-8")
        body = re.sub(r"^<!--.*?-->\s*", "", txt, flags=re.S)

        # Check word count targets (Abstract 250-300; Prose body excl. tables/Refs 8,000-9,000)
        summary = json.loads((OUT / "sp11c_summary.json").read_text(encoding="utf-8"))
        wc = summary["manuscript_v2_word_counts"]
        self.assertTrue(250 <= wc["abstract_words"] <= 300, f"Abstract word count out of range: {wc['abstract_words']}")
        self.assertTrue(8000 <= wc["total_body_excl_references_prose"] <= 9000,
                        f"Prose body word count out of range: {wc['total_body_excl_references_prose']}")

        # All 7 main figures + Fig. S1 + Tables 1-4 + Supplementary Tables S1-S5 referenced
        for ref in ("Fig. 1", "Fig. 2", "Fig. 3", "Fig. 4", "Fig. 5", "Fig. 6", "Fig. 7", "Fig. S1",
                    "Table 1", "Table 2", "Table 3", "Table 4", "Table S1", "Table S2", "Table S3", "Table S4", "Table S5"):
            self.assertIn(ref, body, f"Missing reference {ref} in Manuscript v2")

        # Mandatory SP-11C factual calibrations present
        for phrase in (
            "early 1950s",
            "to 1127",
            "1127–1949",
            "engineering design condition",
            "Jiangjia Village was not listed in Table 5-3-2",
            "observed accounting fact",
            "60% completion of total pre-flood repair and remote-automation engineering work volume",
            "24 explicit",
            "5 upper-tier bounded-scope",
            "8 unverified candidate",
            "causal effects of consolidation or governance reforms on flood damage and water quality were not estimated or identified",
        ):
            self.assertIn(phrase, body, f"Missing SP-11C calibrated phrase in Manuscript v2: {phrase}")

        # No internal workflow/agent jargon or private links in formal body
        for bad in (
            "programmatic negative",
            "non-inference guardrail",
            "drive.google.com",
            "human_verified",
            "SP-07",
            "SP-08",
            "SP-09",
            "SP-10",
            "SP-11",
        ):
            self.assertNotIn(bad, body, f"Forbidden internal token in Manuscript v2 body: {bad}")

    def test_reader_supplementary_vs_internal_audit_separation_and_privacy(self) -> None:
        for fname in (
            "Table_S1_source_catalog_v2.csv",
            "Table_S2_coding_rules_and_data_dictionary_en.csv",
            "Table_S3_full_wm_wg_paired_relations_v2.csv",
            "Table_S4_outcome_evidence_inventory_v2.csv",
            "Table_S5_fig6_fig7_aggregation_map.csv",
        ):
            p = SUPP / fname
            self.assertTrue(p.exists(), f"Missing reader-facing supplementary table: {p}")
            txt = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("drive.google.com", txt)
            self.assertNotIn("human_verified", txt)

        for fname in (
            "agent_non_inference_and_git_audit_rules.csv",
            "ai_assisted_extraction_and_human_verification_log.csv",
        ):
            p = AUDIT / fname
            self.assertTrue(p.exists(), f"Missing separated internal audit log: {p}")
            self.assertNotIn("drive.google.com", p.read_text(encoding="utf-8-sig"))

        for doc in (
            "SP-11C_FIGURE_CAPTIONS_EN_AND_CN_GUIDE.md",
            "SP-11C_SUPPLEMENTARY_MATERIALS_v2.md",
            "SP-11C_CHANGELOG_v1.1_TO_v2.md",
            "SP-11C_PEER_REVIEW_HANDOFF_PACKAGE.md",
            "SP-11C_CALIBRATION_QC_AND_TEST_REPORT.md",
        ):
            p = DOCS / doc
            self.assertTrue(p.exists(), f"Missing SP-11C doc: {p}")
            self.assertNotIn("drive.google.com", p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
