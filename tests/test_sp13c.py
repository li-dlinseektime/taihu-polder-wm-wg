"""Automated verification tests for SP-13C (Final Scientific Corrections & Manuscript v3.1)."""
from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


class TestSP13CFinalEditing(unittest.TestCase):
    def test_required_sp13c_deliverables_exist(self) -> None:
        required = [
            REPO_ROOT / "docs" / "MANUSCRIPT_v3.1_EN.md",
            REPO_ROOT / "docs" / "SP-13C_THREE_REVIEWER_RESPONSE_LEDGER.md",
            REPO_ROOT / "docs" / "SP-13C_SCIENTIFIC_CORRECTIONS_AND_SUPP_GUIDE.md",
            REPO_ROOT / "docs" / "SP-13C_FINAL_QUALITY_REVIEW_REPORT.md",
            REPO_ROOT / "outputs" / "sp13c" / "sp13c_scientific_corrections.csv",
            REPO_ROOT / "outputs" / "sp13c" / "sp13c_summary.json",
            REPO_ROOT / "outputs" / "sp13c" / "author_verification_package" / "author_verification_progress_v3_1.csv",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing SP-13C deliverable: {p}")

    def test_exact_relation_and_row_recomputation(self) -> None:
        summary = json.loads((REPO_ROOT / "outputs" / "sp13c" / "sp13c_summary.json").read_text(encoding="utf-8"))
        rc = summary["relation_recomputation"]
        self.assertEqual(rc["core_relations_total"], 25)
        self.assertEqual(rc["core_relations_by_class"], {"explicit": 16, "bounded_scope": 5, "candidate": 4})
        self.assertEqual(rc["expanded_paired_rows_total"], 37)
        self.assertEqual(rc["expanded_rows_by_class"], {
            "paired_explicit": 24,
            "paired_bounded_scope": 5,
            "paired_candidate": 8,
            "wm_only_unpaired": 13,
            "wg_only_unpaired": 5,
        })
        self.assertEqual(rc["total_db_rows"], 55)
        self.assertEqual(rc["historical_unique_relations"], 18)
        self.assertEqual(rc["contemporary_unique_relations"], 7)
        self.assertEqual(summary["peer_reviews_audited"], 3)
        self.assertEqual(summary["human_verified_count"], 2)
        self.assertEqual(summary["human_verified_partial_count"], 4)
        self.assertEqual(summary["human_verified_pending_count"], 1)

    def test_manuscript_v3_1_scientific_fixes_and_editorial_restraint(self) -> None:
        txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v3.1_EN.md").read_text(encoding="utf-8")
        body, refs = txt.split("## References")

        # Abstract within 240–305 words
        abs_m = re.search(r"## Abstract\s+(.*?)\n\*\*Keywords:", body, re.S)
        self.assertIsNotNone(abs_m)
        abs_w = len(abs_m.group(1).split())
        self.assertGreaterEqual(abs_w, 240)
        self.assertLessEqual(abs_w, 305)

        # Part A mandatory scientific corrections
        self.assertIn("Yuejin", body)
        self.assertIn("Hongqi", body)
        self.assertNotIn("Dongqiao", body)
        self.assertIn("1974–1985", body)
        self.assertNotIn("1975–1987", body)
        self.assertIn("16 explicit", body)
        self.assertIn("5 upper-tier bounded-scope", body)
        self.assertIn("4 candidate", body)
        self.assertIn("end-1999 pre-consolidation", body.lower())
        self.assertNotIn("2000 as-built", body.lower())
        self.assertNotIn("Legacy Baihe 2022 Draft", body)
        self.assertIn("Typhoon Co-may", body)
        self.assertNotIn("Zhujiecao", body)
        self.assertIn("52 aging sluices", body)
        self.assertIn("4,200 laborers", body)
        self.assertIn("17/22 collective", body)
        self.assertIn("518", body)
        self.assertIn("5.37", body)
        self.assertIn("Articles 39–40", body)

        # Part C editorial restraint
        self.assertIn("complementary analytical dimensions", body)
        self.assertNotIn("orthogonal", body.lower())
        self.assertNotIn("path-dependent", body.lower())
        self.assertNotIn("physically sever", body.lower())
        self.assertNotIn("CPI", body)

        pre_cap = body.split("## Figure Captions")[0]
        self_eval = re.findall(r"\b(?:verified|calibrated|strictly|transparently|explicitly)\b", pre_cap, re.I)
        self.assertLessEqual(len(self_eval), 5, f"Too many self-evaluative adjectives: {self_eval}")

        jargon = re.findall(
            r"\b(?:HG_0\d|CM_0\d|EV_H\d+|EV_08B\w*|OUT2_\d+|REL_D_\d+|REL_13A_\d+|M11_\w+|LAW_2011_604|SP-0\d[A-Z]?|SP-1\d[A-Z]?|Research Lead)\b|\[VERIFY[^\]]*\]",
            body,
        )
        self.assertEqual(jargon, [], f"Internal jargon found in v3.1 body: {jargon}")

        # References checks
        self.assertNotIn("Gao, J., & Han, C.", refs)
        self.assertIn("白鹤镇防汛防台专项应急总体预案", refs)
        self.assertIn("10.13928/j.cnki.wrdr.2022.09.014", refs)
        self.assertIn("518", refs)
        self.assertIn("5.37", refs)

    def test_v3_1_figures_and_supplementary_tables(self) -> None:
        fig_dir = REPO_ROOT / "outputs" / "sp13c" / "figures"
        for stem in (
            "fig1_study_area",
            "fig2_historical_evolution",
            "fig3_regional_transformation",
            "fig4_jiangping_event",
            "fig5_cross_case_profiles",
            "fig6_historical_wm_wg_synthesis",
            "fig7_contemporary_mechanisms",
            "fig8_baihe_nested_governance",
            "figs1_external_hydrodynamic_model",
        ):
            for ext in (".svg", ".pdf", ".png"):
                p = fig_dir / f"{stem}{ext}"
                self.assertTrue(p.exists() and p.stat().st_size > 5000, f"Missing/empty figure: {p}")

        # Verify Fig 7 & Fig 8 SVG fixes
        svg7 = (fig_dir / "fig7_contemporary_mechanisms.svg").read_text(encoding="utf-8")
        self.assertNotIn("Legacy Baihe 2022 Draft", svg7)
        self.assertIn("Baihe 2022 Official Plan", svg7)
        self.assertIn("Co-may", svg7)

        svg8 = (fig_dir / "fig8_baihe_nested_governance.svg").read_text(encoding="utf-8")
        self.assertNotIn("2000 as-built", svg8)
        self.assertIn("End-1999 pre-consolidation baseline", svg8)

        # Verify Table S1 v3.1 completed M11_BAIHE_2026, H00-04, and H05
        s1 = {r["source_id"]: r for r in read_csv(REPO_ROOT / "outputs" / "sp13c" / "supplementary" / "Table_S1_source_catalog_v3_1.csv")}
        self.assertIn("M11_BAIHE_2026", s1)
        self.assertIn("H05", s1)
        self.assertEqual(s1["H00-04"]["publication_or_issue_date"], "1993-09")
        self.assertIn("白鹤镇防汛防台专项应急总体预案", s1["M11_BAIHE_2026"]["title"])
        self.assertIn("989405.html", s1["M11_BAIHE_2026"]["public_locator_or_archive_note"])
        self.assertEqual(s1["M11_BAIHE_2026"]["sha256"], "2f78366e4ab092ac70dfcea525a55e673935f6dd9d57f3277da5c607823487ab")

        # Verify Table S5 v3.1 has source_provenance and REL_D_015 separated into Row 7
        s5 = {r["id"]: r for r in read_csv(REPO_ROOT / "outputs" / "sp13c" / "supplementary" / "Table_S5_relation_row_figure_reconciliation_v3_1.csv")}
        self.assertIn("source_provenance", s5["REL_D_015"])
        self.assertIn("Row 7", s5["REL_D_015"]["figure_group_targets"])

    def test_prior_manuscripts_unmodified(self) -> None:
        v3 = (REPO_ROOT / "docs" / "MANUSCRIPT_v3_EN.md").read_text(encoding="utf-8")
        self.assertIn("orthogonal analytical dimensions", v3)
        self.assertIn("Dongqiao", v3)


if __name__ == "__main__":
    unittest.main()
