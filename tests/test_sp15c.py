"""Automated QC tests for SP-15C Author-Ready Manuscript v4.1 & Strict Bilingual Edition."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestSP15CDeliverables(unittest.TestCase):
    def test_01_required_deliverables_exist(self) -> None:
        required = [
            REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_EN.md",
            REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_BILINGUAL.md",
            REPO_ROOT / "docs" / "SP-15C_V4_TO_V4_1_EDITORIAL_CHANGELOG.md",
            REPO_ROOT / "docs" / "SP-15C_CONSISTENCY_AND_QC_REPORT.md",
            REPO_ROOT / "outputs" / "sp15c" / "MANUSCRIPT_v4.1_READING_EDITION.html",
            REPO_ROOT / "outputs" / "sp15c" / "sp15c_qc_metrics.json",
            REPO_ROOT / "scripts" / "sp15c" / "build_sp15c_bilingual.py",
            REPO_ROOT / "scripts" / "sp15c" / "zh_v4_1_part1.py",
            REPO_ROOT / "scripts" / "sp15c" / "zh_v4_1_part2.py",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing SP-15C deliverable: {p}")

    def test_02_manuscript_v4_1_editorial_hygiene_and_word_budget(self) -> None:
        txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_EN.md").read_text(encoding="utf-8")
        m_da = re.search(r"^## Data Availability", txt, re.M)
        self.assertIsNotNone(m_da)
        main = txt[: m_da.start()]

        # Abstract concise <= 305 words
        abs_m = re.search(r"^## Abstract\s*\n(.*?)(?=\n\*\*Keywords)", txt, re.S | re.M)
        self.assertIsNotNone(abs_m)
        abs_words = len(re.findall(r"\b[\w\-\u2013\u2014]+\b", abs_m.group(1)))
        self.assertLessEqual(abs_words, 305, f"Abstract too long: {abs_words} words")
        self.assertGreaterEqual(abs_words, 240, f"Abstract too short: {abs_words} words")

        # Zero internal task/HTTP/sign-off/doc-code wording in main narrative
        forbidden = [
            r"HTTP",
            r"\b404\b",
            r"sign-off",
            r"signoff",
            r"package",
            r"12/12",
            r"seven baseline",
            r"five incremental",
            r"in this revision",
            r"supervisor",
            r"auditable",
            r"unit test",
            r"SHA-256",
            r"\[VERIFY\]",
            r"\bSP-\d+",
            r"REL_D_",
            r"\bEV_\w+",
            r"\bM0[0-9]\b",
            r"\bM10\b",
            r"\bX0[0-9]\b",
            r"1,173\.34\s*million",
            r"493\.50\s*million",
            r"2011[\u2013\-]2028",
            r"Research Lead",
            r"Research Owner",
            r"zero numeric discrepancies",
        ]
        for pat in forbidden:
            hits = re.findall(pat, main, re.I)
            self.assertEqual(len(hits), 0, f"Forbidden pattern {pat!r} found in v4.1 main narrative: {hits}")

        # Zhoushi compatibility & non-absence-of-discretion calibration present
        self.assertIn("compatibility with hierarchical oversight", main)
        self.assertIn("lacked all operational discretion", main)

    def test_03_reference_and_citation_parity(self) -> None:
        v40 = (REPO_ROOT / "docs" / "MANUSCRIPT_v4_EN.md").read_text(encoding="utf-8")
        v41 = (REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_EN.md").read_text(encoding="utf-8")
        r40 = v40[re.search(r"^## References", v40, re.M).start() :].strip()
        r41 = v41[re.search(r"^## References", v41, re.M).start() :].strip()
        self.assertEqual(r40, r41, "References section must remain verbatim identical to v4.0")

        body = v41[: re.search(r"^## References", v41, re.M).start()]
        ref_lines = [l.strip() for l in r41.splitlines() if l.strip().startswith("- ")]
        self.assertEqual(len(ref_lines), 63)
        for rl in ref_lines:
            ym = re.search(r"\((\d{4}[a-z]?)\)", rl)
            self.assertIsNotNone(ym, f"Missing year in ref: {rl}")
            yr = ym.group(1)
            surname = rl[2 : ym.start()].split(",")[0].split("(")[0].strip().rstrip(".")
            self.assertTrue(
                (surname in body or surname.split()[0] in body) and yr in body,
                f"Uncited reference in v4.1: {surname} ({yr})",
            )

    def test_04_bilingual_parity_and_html_embedding(self) -> None:
        metrics = json.loads((REPO_ROOT / "outputs" / "sp15c" / "sp15c_qc_metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(metrics["total_source_blocks"], 222)
        self.assertEqual(metrics["pre_ref_blocks_translated"], 159)
        self.assertEqual(metrics["en_paragraphs_and_items"], metrics["zh_paragraphs_and_items"])
        self.assertEqual(metrics["total_table_cells_bilingual"], 140)
        self.assertEqual(metrics["embedded_figures_count"], 10)
        self.assertEqual(metrics["references_preserved"], 63)
        self.assertEqual(metrics["missing_numeric_anchors"], [])

        html_txt = (REPO_ROOT / "outputs" / "sp15c" / "MANUSCRIPT_v4.1_READING_EDITION.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"data:image/png;base64,", html_txt)), 10)
        self.assertIn("术语表与章节带读（独立辅助区）", html_txt)
        self.assertIn("buildExportPayload", html_txt)
        self.assertIn("exportNotes('md')", html_txt)
        self.assertIn("exportNotes('json')", html_txt)

        # Verify embedded JS syntax via node --check
        m = re.search(r"<script>(.*?)</script>", html_txt, re.S)
        self.assertIsNotNone(m)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
            tf.write(m.group(1))
            js_path = Path(tf.name)
        try:
            proc = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"JS syntax check failed: {proc.stderr}")
        finally:
            js_path.unlink(missing_ok=True)

    def test_05_frozen_v4_untouched_and_no_copyrighted_scans_in_sp15c(self) -> None:
        # Ensure MANUSCRIPT_v4_EN.md still exists and retains its frozen v4 wording
        v40 = (REPO_ROOT / "docs" / "MANUSCRIPT_v4_EN.md").read_text(encoding="utf-8")
        self.assertIn("seven baseline primary-source packages", v40)
        self.assertIn("HTTP 404", v40)
        # No raw copyrighted gazetteer scans or PDFs added under outputs/sp15c
        sp15c_files = list((REPO_ROOT / "outputs" / "sp15c").rglob("*"))
        bad_ext = [p for p in sp15c_files if p.suffix.lower() in {".pdf", ".jpg", ".jpeg", ".tif", ".tiff"}]
        self.assertEqual(bad_ext, [], f"Unexpected binary/scan files in outputs/sp15c: {bad_ext}")


if __name__ == "__main__":
    unittest.main()
