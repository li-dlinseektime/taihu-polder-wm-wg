# -*- coding: utf-8 -*-
"""SP-12B Automated Integrity & Parity Verification Suite."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp12b"))

from build_sp12b_reading_edition import (
    EN_MANUSCRIPT,
    FIGURES,
    OUT_HTML,
    OUT_MD,
    OUT_QC,
    READING_AID_ANCHORS,
    ZH_BLOCKS,
    parse_manuscript_blocks,
    parse_md_table,
)


class TestSP12BBilingualReadingEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.en_text = EN_MANUSCRIPT.read_text(encoding="utf-8")
        _, cls.blocks = parse_manuscript_blocks(cls.en_text)
        cls.ref_heading_id = next(
            b["id"] for b in cls.blocks if b["kind"] == "heading" and b["en"] == "## References"
        )
        cls.bilingual_md = OUT_MD.read_text(encoding="utf-8")
        cls.html_text = OUT_HTML.read_text(encoding="utf-8")
        cls.qc_metrics = json.loads(OUT_QC.read_text(encoding="utf-8"))

    def test_01_all_required_deliverables_exist(self) -> None:
        required = [
            REPO_ROOT / "docs" / "MANUSCRIPT_v2_BILINGUAL.md",
            REPO_ROOT / "outputs" / "sp12b" / "MANUSCRIPT_v2_READING_EDITION.html",
            REPO_ROOT / "docs" / "SP-12B_TERMINOLOGY_AND_READING_GUIDE.md",
            REPO_ROOT / "docs" / "SP-12B_TRANSLATION_QC.md",
            REPO_ROOT / "outputs" / "sp12b" / "sp12b_qc_metrics.json",
        ]
        for path in required:
            self.assertTrue(path.is_file(), f"Missing deliverable: {path}")
            self.assertGreater(path.stat().st_size, 1000, f"Deliverable unexpectedly small: {path}")

    def test_02_exact_en_zh_block_parity_and_verbatim_preservation(self) -> None:
        translatable = [b for b in self.blocks if b["id"] < self.ref_heading_id and b["kind"] != "hr"]
        self.assertEqual(len(translatable), 139)
        self.assertEqual(len(ZH_BLOCKS), 139)
        self.assertTrue(self.qc_metrics["block_parity_ok"])

        # Every verbatim English block (heading, paragraph, list item, table) must appear intact in MANUSCRIPT_v2_BILINGUAL.md
        for b in translatable:
            self.assertIn(
                b["en"],
                self.bilingual_md,
                f"Verbatim English block {b['id']:03d} ({b['kind']}) missing or altered in MANUSCRIPT_v2_BILINGUAL.md",
            )

        # Every verbatim Reference entry must appear intact
        refs = [b for b in self.blocks if b["id"] > self.ref_heading_id]
        self.assertEqual(len(refs), 61)
        for r in refs:
            self.assertIn(r["en"], self.bilingual_md, f"Reference block {r['id']} missing in bilingual MD")

    def test_03_all_four_tables_row_and_column_parity(self) -> None:
        en_tables = [b for b in self.blocks if b["kind"] == "table"]
        self.assertEqual(len(en_tables), 4)
        expected_dims = [(5, 7), (5, 5), (4, 4), (4, 5)]
        for idx, (tb, (exp_cols, exp_rows)) in enumerate(zip(en_tables, expected_dims), 1):
            en_h, en_r = parse_md_table(tb["en"])
            zh_h, zh_r = parse_md_table(ZH_BLOCKS[tb["id"]])
            self.assertEqual(len(en_h), exp_cols, f"Table {idx} EN col count mismatch")
            self.assertEqual(len(zh_h), exp_cols, f"Table {idx} ZH col count mismatch")
            self.assertEqual(len(en_r), exp_rows, f"Table {idx} EN row count mismatch")
            self.assertEqual(len(zh_r), exp_rows, f"Table {idx} ZH row count mismatch")
            for row in zh_r:
                self.assertEqual(len(row), exp_cols)

    def test_04_numeric_year_percent_decimal_and_verify_tag_parity(self) -> None:
        self.assertEqual(self.qc_metrics["year_diffs"], [], f"Year mismatches: {self.qc_metrics['year_diffs']}")
        self.assertEqual(self.qc_metrics["pct_diffs"], [], f"Percentage mismatches: {self.qc_metrics['pct_diffs']}")
        self.assertEqual(self.qc_metrics["decimal_diffs"], [], f"Decimal mismatches: {self.qc_metrics['decimal_diffs']}")
        self.assertEqual(self.qc_metrics["body_verify_tags_en"], 4)
        self.assertEqual(self.qc_metrics["body_verify_tags_zh"], 4)

    def test_05_all_eight_sp11c_figures_embedded_in_md_and_self_contained_html(self) -> None:
        self.assertEqual(len(FIGURES), 8)
        for fig in FIGURES:
            png_path = REPO_ROOT / fig["png_rel_from_repo"]
            self.assertTrue(png_path.is_file(), f"Missing SP-11C PNG: {png_path}")
            self.assertIn(fig["png_rel_from_docs"], self.bilingual_md, f"Missing image link for {fig['id']} in MD")
            self.assertIn(f'id="{fig["id"]}"', self.html_text, f"Missing figure container {fig['id']} in HTML")

        b64_imgs = re.findall(r'src="data:image/png;base64,[A-Za-z0-9+/=]{1000,}"', self.html_text)
        self.assertEqual(len(b64_imgs), 8, f"Expected 8 inline base64 PNG images in HTML, found {len(b64_imgs)}")

    def test_06_reading_aids_strictly_separated_and_complete(self) -> None:
        self.assertEqual(len(READING_AID_ANCHORS), 7)
        md_aids = re.findall(r"独立阅读辅助，不属于论文原文或译文", self.bilingual_md)
        html_aids = re.findall(r'class="reading-aid"', self.html_text)
        self.assertEqual(len(md_aids), 7, f"Expected 7 separated Reading Aid blocks in MD, found {len(md_aids)}")
        self.assertEqual(len(html_aids), 7, f"Expected 7 separated Reading Aid blocks in HTML, found {len(html_aids)}")

    def test_07_frozen_baseline_files_unmodified_and_no_private_links(self) -> None:
        # Ensure frozen manuscript, data/, and SP-11C figures have zero git diff vs HEAD/baseline
        res = subprocess.run(
            ["git", "status", "--porcelain", "--", "docs/MANUSCRIPT_v2_EN.md", "docs/MANUSCRIPT_v1.1_EN.md", "docs/MANUSCRIPT_v1_EN.md", "data/", "outputs/sp11c/"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", f"Frozen baseline paths were modified:\n{res.stdout}")

        # Ensure no private cloud URLs leaked into SP-12B deliverables
        for path in [
            OUT_MD,
            REPO_ROOT / "docs" / "SP-12B_TERMINOLOGY_AND_READING_GUIDE.md",
            REPO_ROOT / "docs" / "SP-12B_TRANSLATION_QC.md",
        ]:
            txt = path.read_text(encoding="utf-8")
            for forbidden in ("pan.baidu.com", "alipan.com", "aliyundrive.com", "drive.google.com/file"):
                self.assertNotIn(forbidden, txt, f"Forbidden private link '{forbidden}' found in {path}")


if __name__ == "__main__":
    unittest.main()
