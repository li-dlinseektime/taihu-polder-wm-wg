"""Automated verification tests for SP-11B publication-grade visualization & Manuscript v1.1."""

from __future__ import annotations

import csv
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "sp11b"
FIG_DIR = OUT / "figures"
SUPP_DIR = OUT / "supplementary"
DOCS = ROOT / "docs"


class TestSP11BDeliverables(unittest.TestCase):
    EXPECTED_FIG_STEMS = [
        "fig1_study_area",
        "fig2_historical_evolution",
        "fig3_regional_transformation",
        "fig4_jiangping_event",
        "fig5_cross_case_profiles",
        "fig6_wm_wg_synthesis",
        "figs1_external_hydrodynamic_model",
    ]

    def test_all_figures_exist_in_three_publication_formats_and_svg_editable(self) -> None:
        ns = {"svg": "http://www.w3.org/2000/svg"}
        for stem in self.EXPECTED_FIG_STEMS:
            for ext in (".svg", ".pdf", ".png"):
                p = FIG_DIR / f"{stem}{ext}"
                self.assertTrue(p.exists(), f"Missing publication output: {p}")
                self.assertGreater(p.stat().st_size, 5000, f"Suspiciously small file: {p}")

            svg_p = FIG_DIR / f"{stem}.svg"
            root = ET.fromstring(svg_p.read_text(encoding="utf-8"))
            text_nodes = root.findall(".//svg:text", ns)
            self.assertGreater(len(text_nodes), 20, f"SVG lacks editable <text> nodes: {svg_p}")

    def test_contact_sheet_exists(self) -> None:
        for ext in (".pdf", ".png"):
            p = OUT / f"fig_contact_sheet_all6{ext}"
            self.assertTrue(p.exists(), f"Missing contact sheet: {p}")
            self.assertGreater(p.stat().st_size, 100000, f"Contact sheet too small: {p}")

    def test_figure_data_claim_manifest_integrity(self) -> None:
        m_csv = OUT / "figure_data_claim_manifest.csv"
        m_json = OUT / "figure_data_claim_manifest.json"
        self.assertTrue(m_csv.exists() and m_json.exists())

        rows = json.loads(m_json.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 7, "Manifest must document 6 main figures + Fig. S1")
        for r in rows:
            for key in ("plotting_script", "output_svg", "output_pdf", "output_png"):
                self.assertTrue((ROOT / r[key]).exists(), f"Broken manifest path {key}: {r[key]}")
            self.assertGreater(int(r["svg_editable_text_count"]), 20)

    def test_supplementary_tables_and_privacy_compliance(self) -> None:
        expected_rows = {
            "Table_S1_source_catalog_and_traceability.csv": 21,
            "Table_S2_outcome_evidence_inventory.csv": 20,
            "Table_S3_full_wm_wg_paired_relations.csv": 55,
            "Table_S4_non_inference_guardrails_and_corrections.csv": 30,
        }
        for fname, min_count in expected_rows.items():
            p = SUPP_DIR / fname
            self.assertTrue(p.exists(), f"Missing supplementary table: {p}")
            txt = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("drive.google.com", txt, f"Private cloud URL leaked in {fname}")
            self.assertNotIn("human_verified", txt, f"Unauthorized human_verified tag in {fname}")
            with p.open("r", encoding="utf-8-sig") as f:
                data = list(csv.DictReader(f))
            self.assertEqual(len(data), min_count, f"Unexpected row count in {fname}")

    def test_verification_queue_and_archive_index(self) -> None:
        avq_p = OUT / "author_verification_queue_sp11b.csv"
        idx_p = OUT / "primary_archive_verification_index.csv"
        self.assertTrue(avq_p.exists() and idx_p.exists())
        for p in (avq_p, idx_p):
            txt = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("drive.google.com", txt)
        with avq_p.open("r", encoding="utf-8-sig") as f:
            avq = list(csv.DictReader(f))
        self.assertTrue(any(r["avq_id"] == "AVQ_RESOLVED_SP11B_01" for r in avq))
        with idx_p.open("r", encoding="utf-8-sig") as f:
            idx = list(csv.DictReader(f))
        self.assertGreaterEqual(len(idx), 9)

    def test_manuscript_v1_preserved_and_v1_1_synchronized_and_calibrated(self) -> None:
        v1 = DOCS / "MANUSCRIPT_v1_EN.md"
        v1_1 = DOCS / "MANUSCRIPT_v1.1_EN.md"
        self.assertTrue(v1.exists(), "Original Manuscript v1 must remain intact")
        self.assertTrue(v1_1.exists(), "Manuscript v1.1 candidate missing")

        txt = v1_1.read_text(encoding="utf-8")
        # Strip leading editorial HTML comment before checking formal body text
        body = re.sub(r"^<!--.*?-->\s*", "", txt, flags=re.S)

        # All 6 main figures + Fig. S1 + Supplementary Tables S1-S4 referenced
        for ref in ("Fig. 1", "Fig. 2", "Fig. 3", "Fig. 4", "Fig. 5", "Fig. 6", "Fig. S1", "Table S1", "Table S2", "Table S3", "Table S4"):
            self.assertIn(ref, body, f"Missing synchronized citation {ref} in Manuscript v1.1")

        # Mandatory RL Section 5 factual & conceptual calibrations present
        required_calibrations = [
            "reported area share",
            "214,000 labor units",
            "across all county water-conservancy works",
            "causal effects were not estimated or identified",
            "does not constitute empirical proof of polycentric operational decision-making authority",
            "rather than proving contemporaneous institutional misfit",
            "cannot evaluate the implementation effectiveness of Article 45",
        ]
        for phrase in required_calibrations:
            self.assertIn(phrase, body, f"Missing RL Section 5 calibration phrase: {phrase}")

        # Forbidden overstatements, private links, and internal SP task IDs absent from formal body
        forbidden = [
            "zero causal net effects",
            "causal net effects = 0",
            "person-days of collective labor",
            "214,000 labor-days",
            "drive.google.com",
            "human_verified",
            "SP-07",
            "SP-08",
            "SP-09",
            "SP-10",
            "SP-11",
        ]
        for bad in forbidden:
            self.assertNotIn(bad, body, f"Forbidden string found in Manuscript v1.1 body: {bad}")

    def test_required_sp11b_markdown_docs_exist(self) -> None:
        for doc_name in (
            "SP-11B_FIGURE_CAPTIONS_EN_AND_CN_GUIDE.md",
            "SP-11B_SUPPLEMENTARY_MATERIALS_v1.md",
            "SP-11B_VISUALIZATION_QC_REPORT.md",
        ):
            p = DOCS / doc_name
            self.assertTrue(p.exists(), f"Missing SP-11B doc: {p}")
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("drive.google.com", txt)
            self.assertNotIn("human_verified", txt)


if __name__ == "__main__":
    unittest.main()
