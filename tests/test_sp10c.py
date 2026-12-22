"""Unit tests for SP-10C: Literature Positioning, Regional Calibration, IWRM Chain, and Dutch Comparative Reflection."""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs" / "sp10c"
DOCS_DIR = ROOT / "docs"


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class TestSP10CLiteratureIWRMDutch(unittest.TestCase):
    def test_core_literature_catalog_completeness_and_no_known_bad_dois(self) -> None:
        lit = load_csv(OUT_DIR / "core_literature_verification_catalog.csv")
        self.assertGreaterEqual(len(lit), 30)

        dois = {r["doi_or_isbn"] for r in lit}
        # Mandatory verified DOIs across the 5 closest works & key corrected citations
        required_dois = {
            "10.1080/02665433.2022.2135131",  # Wang, Pendlebury & Nolf 2023
            "10.1007/s41685-020-00177-1",     # Nolf et al. 2021
            "10.18307/2004.0302",             # Gao & Lu 2004
            "10.16867/j.issn.1673-9264.2023268",  # Liu & Cai 2023
            "10.18307/2022.0402",             # Yang, Wan & Li 2022
            "10.1016/j.polgeo.2017.10.001",   # Chien & Hong 2018 (Crossref-corrected)
            "10.5751/ES-04821-170302",        # Moss 2012 (Crossref-corrected)
            "10.7564/13-IJWG63",              # Zevenbergen et al. 2015 (Crossref-corrected)
            "10.1787/9789264102637-en",       # OECD 2014
        }
        self.assertTrue(required_dois.issubset(dois))

        # Regression guard against previously caught bad/hallucinated DOIs
        forbidden_dois = {
            "10.1016/j.polgeo.2017.10.005",
            "10.5751/ES-05004-170302",
            "10.7564/14-IJWG63",
        }
        self.assertTrue(dois.isdisjoint(forbidden_dois))

        # Must include Wang Jiange (2013)
        self.assertTrue(any("水乡生态与江南社会" in r["title"] and r["year"] == "2013" for r in lit))

        # Never fabricate human_verified
        for r in lit:
            self.assertNotEqual(r["review_status"], "human_verified")
            self.assertNotEqual(r["content_access_status"], "full_text_inspected")

    def test_closest_literature_comparison_matrix_guards_novelty_bounds(self) -> None:
        cmp_rows = load_csv(OUT_DIR / "closest_literature_comparison_matrix.csv")
        self.assertEqual(len(cmp_rows), 8)
        all_clusters = " ".join(r["reference_cluster"] for r in cmp_rows)
        for token in ("Wang, Pendlebury & Nolf", "Nolf, Xie", "王建革", "高俊峰", "刘克强", "Institutional Fit", "River Chief System", "Dutch"):
            self.assertIn(token, all_clusters)
        for r in cmp_rows:
            self.assertIn("CANNOT", r["cannot_claim_as_novel"])
            self.assertTrue(len(r["our_genuine_increment"].strip()) > 40)

    def test_regional_calibration_corrects_4944_label_and_quarantines_model_and_shanghai48(self) -> None:
        reg = load_csv(OUT_DIR / "regional_scale_evidence_increment_and_calibration.csv")
        self.assertEqual(len(reg), 6)
        by_id = {r["cal_id"]: r for r in reg}

        # Gao & Lu 2004 pp.204-205 12,800 -> 2,600
        self.assertIn("12,800", by_id["REG_CAL_01"]["reported_or_verified_content"])
        self.assertIn("2,600", by_id["REG_CAL_01"]["reported_or_verified_content"])
        self.assertIn("204-205", by_id["REG_CAL_01"]["source_citation"])

        # Yang et al. 2022 4,944 label corrected & splicing forbidden
        self.assertIn("修正", by_id["REG_CAL_02"]["time_anchor_calibrated"])
        self.assertIn("严禁", by_id["REG_CAL_02"]["comparability_and_non_splicing_rule"])

        # Liu & Cai 2023 Fig 2 (1997 vs 2020) and Table 1 strictly quarantined as external hydrodynamic model
        self.assertIn("1997", by_id["REG_CAL_03"]["time_anchor_calibrated"])
        self.assertIn("2020", by_id["REG_CAL_03"]["time_anchor_calibrated"])
        self.assertEqual(by_id["REG_CAL_04"]["evidence_epistemic_type"], "external_hydrodynamic_model_result")
        self.assertIn("仍为 0", by_id["REG_CAL_04"]["comparability_and_non_splicing_rule"])

        # Shanghai 48 vs 302/304 strictly marked non-comparable
        self.assertIn("48", by_id["REG_CAL_05"]["reported_or_verified_content"])
        self.assertIn("302", by_id["REG_CAL_05"]["reported_or_verified_content"])
        self.assertIn("不可直接比较", by_id["REG_CAL_05"]["reported_or_verified_content"])

        # Summary JSON preserves 0 independent monitoring & 0 causal net effects
        summary = json.loads((OUT_DIR / "sp10c_summary.json").read_text(encoding="utf-8"))
        self.assertTrue(summary["external_model_quarantined"])
        self.assertEqual(summary["independent_monitoring_count_unchanged"], 0)
        self.assertEqual(summary["causal_net_effect_count_unchanged"], 0)

    def test_iwrm_matrix_covers_five_required_dimensions_and_epistemic_separation(self) -> None:
        iwrm = load_csv(OUT_DIR / "iwrm_finding_mechanism_implication_matrix.csv")
        dims = {r["problem_dimension"] for r in iwrm}
        required = {
            "scale_coordination",
            "task_differentiation",
            "construction_om_linkage",
            "multi_objective_management",
            "cross_boundary_externalities",
            "realization_status_and_outcome_verification",
        }
        self.assertEqual(dims, required)
        for r in iwrm:
            for col in (
                "empirical_finding_our_study",
                "underlying_mechanism",
                "external_scholarly_evidence",
                "theoretical_interpretation",
                "normative_implication",
                "applicability_conditions_and_limits",
                "forbidden_overclaim",
            ):
                self.assertTrue(len(r[col].strip()) > 30, f"Empty/short {col} in {r['iwrm_id']}")

    def test_dutch_reflection_audits_ms1120_and_forbids_blueprint_transfer(self) -> None:
        nl = load_csv(OUT_DIR / "dutch_comparative_reflection_matrix.csv")
        self.assertEqual(len(nl), 5)
        joined = " ".join(
            f"{r['ms1120_claim_audit']} {r['dutch_institutional_mechanism']} {r['dutch_documented_tensions_and_limits']}"
            for r in nl
        )
        self.assertIn("1798", joined)
        self.assertIn("watersysteemheffing", joined)
        self.assertIn("Deltafonds", joined)
        self.assertIn("awareness gap", joined)
        self.assertIn("2023", joined)
        self.assertIn("Omgevingswet", joined)
        for r in nl:
            self.assertTrue(len(r["transferability_boundary_why_not_blueprint"].strip()) > 40)

    def test_deliverables_charts_privacy_and_discussion_draft_invariants(self) -> None:
        report = DOCS_DIR / "SP-10C_LITERATURE_IWRM_DUTCH_REPORT.md"
        disc = DOCS_DIR / "SP-10C_DISCUSSION_EN_DRAFT_v1.md"
        chk = OUT_DIR / "author_verification_checklist_sp10c.csv"
        svg = OUT_DIR / "fig_sp10c_positioning_and_iwrm_chain.svg"
        png = OUT_DIR / "fig_sp10c_positioning_and_iwrm_chain.png"

        for p in (report, disc, chk, svg, png):
            self.assertTrue(p.exists(), f"Missing deliverable: {p}")
            self.assertGreater(p.stat().st_size, 500)

        chk_rows = load_csv(chk)
        self.assertGreaterEqual(len(chk_rows), 8)
        self.assertGreaterEqual(sum(1 for r in chk_rows if r["priority"].startswith("P0")), 4)

        # Privacy & integrity scan across all SP-10C text artifacts
        text_files = [report, disc] + list(OUT_DIR.glob("*.csv")) + [OUT_DIR / "sp10c_summary.json"]
        for p in text_files:
            content = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("drive.google.com", content.lower(), f"Private drive link in {p}")
            self.assertNotIn("human_verified", content, f"Forbidden human_verified in {p}")
            self.assertNotIn("10.1016/j.polgeo.2017.10.005", content, f"Bad Chien DOI in {p}")
            self.assertNotIn("10.5751/ES-05004-170302", content, f"Bad Moss DOI in {p}")
            self.assertNotIn("10.7564/14-IJWG63", content, f"Bad Zevenbergen DOI in {p}")

        # Discussion draft must contain all five calibrated sections & verified references
        disc_txt = disc.read_text(encoding="utf-8")
        for heading in ("### 5.1", "### 5.2", "### 5.3", "### 5.4", "### 5.5", "Verified References"):
            self.assertIn(heading, disc_txt)


if __name__ == "__main__":
    unittest.main()
