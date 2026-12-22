"""Unit tests for SP-11A: Evidence Integration, Full Manuscript Reconstruction, and Claim Calibration."""

from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs" / "sp11a"
DOCS_DIR = ROOT / "docs"
MS_PATH = DOCS_DIR / "MANUSCRIPT_v1_EN.md"
BIB_PATH = OUT_DIR / "references_manuscript_v1.bib"


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class TestSP11AManuscriptIntegration(unittest.TestCase):
    def test_manuscript_structure_length_and_zero_internal_jargon(self) -> None:
        raw = MS_PATH.read_text(encoding="utf-8")
        body = re.sub(r"<!--.*?-->", "", raw, flags=re.S)

        required_headings = [
            "## Abstract",
            "## 1. Introduction",
            "## 2. Analytical Framework and Methods",
            "## 3. Historical Evolution of Taihu Polder Systems",
            "## 4. Results",
            "### 4.1 Regional Engineering Transformation",
            "### 4.2 Late-Twentieth-Century Core Polder Cases",
            "### 4.3 Cross-Case Synthesis Across Three Analytical Dimensions",
            "### 4.4 Contemporary Urbanized Polder Governance Mechanisms",
            "## 5. Discussion",
            "## 6. Conclusion",
            "## Data Availability Statement",
            "## Supplementary Materials",
            "## References",
        ]
        for h in required_headings:
            self.assertIn(h, body, f"Missing manuscript heading: {h}")

        # Must be a substantial full academic manuscript
        main_prose = body.split("## References", 1)[0]
        self.assertGreaterEqual(len(main_prose.split()), 6000)

        # Strictly forbid internal task codes, schema codes, and database IDs in formal manuscript prose
        forbidden_tokens = [
            "SP-07", "SP-08", "SP-09", "SP-10", "SP-11",
            "Schema v0.2", "agent_checked", "human_verified",
            "EV_08B_", "EV_H0", "EV_C0", "SYN_0", "CLM_0", "FIT_0",
            "OUT2_", "REG_CAL_", "VERD_", "SYS_0", "HPROF_", "HSRC_",
            "M04", "M05", "M10", "M00-02", "C1_2022", "X03", "H00-02",
        ]
        for tok in forbidden_tokens:
            self.assertNotIn(tok, body, f"Internal workflow/database token leaked into formal manuscript: {tok}")

    def test_research_lead_rulings_a_b_c_embedded_accurately(self) -> None:
        raw = MS_PATH.read_text(encoding="utf-8")
        body = re.sub(r"<!--.*?-->", "", raw, flags=re.S)

        # Ruling A: Closest literature depth + Zhang Genfu (2012) & Zhang & Wu (2012)
        for token in (
            "1959 survey of 28 polders",
            "Fandian Polder",
            "Zhang (2012)",
            "Zhang and Wu (2012)",
            "10.14167/j.zjss.2012.09.003",
        ):
            self.assertIn(token, body, f"Missing Ruling A content: {token}")

        # Ruling B: Exact Liu & Cai (2023) Fig. 2 & Table 1 numbers + Gao & Lu 7 counties + Yang 2022 15,566.8 excluded
        for token in (
            "4,944", "3,195", "14,542", "17,717", "10,332", "20,664",
            "+4 cm", "+5 cm", "+11 cm", "+21 cm", "+9 cm", "+35 cm", "+27 cm", "+22 cm", "+20 cm",
            "Wujiang, Kunshan, Taicang, Qingpu, Songjiang, Jiaxing, and Huzhou",
            "12,800", "2,600", "5,860",
            "5,353 km²",
        ):
            self.assertIn(token, body, f"Missing Ruling B verified figure: {token}")
        self.assertNotIn("15,566.8", body, "Yang et al. (2022) unconfirmed Table 1 area should not appear in core manuscript body")

        # Ruling C: Article 45 (2011), ex-post gazetteer completion record for 119 polders / 74.70M CNY, 3D separation
        for token in (
            "Article 45",
            "Regulations on the Administration of the Taihu Basin",
            "State Council Decree No. 604",
            "74.70",
            "119 polders",
            "structural correspondence",
            "actual operational practice",
            "outcome representation",
        ):
            self.assertIn(token.lower(), body.lower(), f"Missing Ruling C content: {token}")

    def test_bibtex_and_references_exact_parity_and_valid_keys(self) -> None:
        raw = MS_PATH.read_text(encoding="utf-8")
        refs_section = raw.split("## References", 1)[1]
        ref_bullets = [ln for ln in refs_section.splitlines() if ln.strip().startswith("- ")]

        bib_text = BIB_PATH.read_text(encoding="utf-8")
        bib_keys = set(re.findall(r"@\w+\{([^,]+),", bib_text))

        # Exact 1-to-1 count match between Manuscript References list and BibTeX library
        self.assertEqual(len(ref_bullets), len(bib_keys))
        self.assertGreaterEqual(len(bib_keys), 55)

        # Every bibtex_key referenced in Claim-Evidence-Citation Map must exist in references_manuscript_v1.bib
        cmap = load_csv(OUT_DIR / "manuscript_claim_evidence_citation_map.csv")
        self.assertGreaterEqual(len(cmap), 12)
        for row in cmap:
            for key in [k.strip() for k in row["bibtex_keys"].split(";") if k.strip()]:
                self.assertIn(key, bib_keys, f"Claim map bibtex_key missing in .bib: {key}")

    def test_baseline_manifest_correction_register_and_merged_queue(self) -> None:
        manifest = json.loads((OUT_DIR / "baseline_integration_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["merge_conflicts_count"], 0)
        self.assertFalse(manifest["main_or_prior_branches_modified"])
        self.assertEqual(manifest["source_baselines"]["SP-09B"]["sha"], "394400738185707ce1d44338c33339148bb1033d")
        self.assertEqual(manifest["source_baselines"]["SP-10A"]["sha"], "2223c70d3751c7a6ee443f934c5f1ad312d00cd8")
        self.assertEqual(manifest["source_baselines"]["SP-10B"]["sha"], "13e5d5ee06f9720405f8229e40f32708800e4980")
        self.assertEqual(manifest["source_baselines"]["SP-10C"]["sha"], "a17012be685c3f24bed2f20ed18f94c92fc1158c")
        self.assertEqual(len(manifest["merge_commits_recorded"]), 3)

        corr = load_csv(OUT_DIR / "correction_register_sp11a.csv")
        self.assertGreaterEqual(len(corr), 13)
        for r in corr:
            self.assertEqual(r["prior_file_overwritten"], "no")

        avq = load_csv(OUT_DIR / "author_verification_queue_merged.csv")
        self.assertGreaterEqual(len(avq), 8)
        self.assertTrue(any(r["priority"] == "RESOLVED_in_SP11A" for r in avq))

        rev = load_csv(OUT_DIR / "manuscript_revision_changelog_1120_to_v1.csv")
        self.assertEqual(len(rev), 7)

        ftp = load_csv(OUT_DIR / "figure_table_plan.csv")
        self.assertEqual(sum(1 for r in ftp if r["item_type"] == "main_figure"), 5)
        self.assertEqual(sum(1 for r in ftp if r["item_type"] == "main_table"), 4)
        self.assertEqual(sum(1 for r in ftp if r["item_type"] == "supplementary_table"), 2)

    def test_privacy_and_zero_bad_doi_scan_across_sp11a_deliverables(self) -> None:
        files = [
            MS_PATH,
            DOCS_DIR / "SP-11A_MANUSCRIPT_CN_GUIDE_AND_SUMMARY.md",
            DOCS_DIR / "SP-11A_FIGURE_AND_TABLE_PLAN.md",
            BIB_PATH,
            OUT_DIR / "baseline_integration_manifest.json",
            OUT_DIR / "sp11a_summary.json",
        ] + list(OUT_DIR.glob("*.csv"))

        for p in files:
            self.assertTrue(p.exists(), f"Missing deliverable: {p}")
            txt = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("drive.google.com", txt.lower(), f"Private drive link in {p}")
            self.assertNotIn("human_verified", txt, f"Forbidden human_verified in {p}")
            self.assertNotIn("10.1016/j.polgeo.2017.10.005", txt, f"Bad Chien DOI in {p}")
            self.assertNotIn("10.5751/ES-05004-170302", txt, f"Bad Moss DOI in {p}")
            self.assertNotIn("10.7564/14-IJWG63", txt, f"Bad Zevenbergen DOI in {p}")


if __name__ == "__main__":
    unittest.main()
