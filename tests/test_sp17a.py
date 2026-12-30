#!/usr/bin/env python3
"""
Automated Verification Suite for SP-17A:
Argument, Original-Asset & Figure/Table Audit + Academic Writing Style Calibration
"""

from __future__ import annotations

import csv
import pathlib
import re
import subprocess
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


class TestSP17ADeliverables(unittest.TestCase):
    def test_01_all_required_deliverables_exist_and_nonempty(self) -> None:
        required = [
            REPO_ROOT / "docs" / "SP-17A_REVISION_BLUEPRINT_CN.md",
            REPO_ROOT / "docs" / "SP-17A_ACADEMIC_WRITING_STYLE_GUIDE.md",
            REPO_ROOT / "docs" / "SP-17A_WRITING_CALIBRATION_PILOT.md",
            REPO_ROOT / "outputs" / "sp17a" / "SP-17A_AUTHOR_COMMENT_DISPOSITION.csv",
            REPO_ROOT / "outputs" / "sp17a" / "SP-17A_ORIGINAL_ASSET_AUDIT.csv",
            REPO_ROOT / "outputs" / "sp17a" / "SP-17A_FIGURE_TABLE_AUDIT.csv",
            REPO_ROOT / "outputs" / "sp17a" / "sp17a_exemplar_style_metrics.csv",
            REPO_ROOT / "scripts" / "sp17a" / "build_sp17a_audits.py",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing deliverable: {p}")
            self.assertGreater(p.stat().st_size, 1500, f"Deliverable unexpectedly small: {p}")

    def test_02_author_comment_disposition_exact_105_coverage_and_rulings(self) -> None:
        csv_path = REPO_ROOT / "outputs" / "sp17a" / "SP-17A_AUTHOR_COMMENT_DISPOSITION.csv"
        with csv_path.open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 105, "Must cover all 105 author comments 1-to-1")

        # Verify unique block IDs match frozen HTML data-block anchors
        html_txt = (REPO_ROOT / "outputs" / "sp15c" / "MANUSCRIPT_v4.1_READING_EDITION.html").read_text(
            encoding="utf-8"
        )
        html_bids = set(re.findall(r"data-block=['\"](B\d{3})['\"]", html_txt))
        seen_bids = [r["block_id"] for r in rows]
        self.assertEqual(len(seen_bids), len(set(seen_bids)), "Duplicate block_id in comment CSV")
        for bid in seen_bids:
            self.assertIn(bid, html_bids, f"Block {bid} missing from frozen HTML reading edition")

        # Verify Batch 1 (47) + Batch 2 (58) = 105
        b1 = [r for r in rows if r["review_batch"].startswith("Batch_1")]
        b2 = [r for r in rows if r["review_batch"].startswith("Batch_2")]
        self.assertEqual(len(b1), 47)
        self.assertEqual(len(b2), 58)
        self.assertEqual(b1[0]["block_id"], "B003")
        self.assertEqual(b1[-1]["block_id"], "B071")
        self.assertEqual(b2[0]["block_id"], "B073")
        self.assertEqual(b2[-1]["block_id"], "B152")

        # Verify 5-class independent judgment taxonomy
        valid_classes = {
            "must_resolve",
            "author_expression_preference",
            "scientific_question",
            "proposal_pending_evaluation",
            "already_resolved",
        }
        for r in rows:
            self.assertIn(r["independent_judgment_class"], valid_classes)
            self.assertTrue(r["rl_decision_ids"].strip(), f"Empty RL decision ID on {r['block_id']}")
            self.assertTrue(r["independent_scientific_assessment"].strip())
            self.assertTrue(r["planned_v5_action"].strip())

        # Verify all D01..D34 rulings are covered across CSVs and Style Guide
        referenced_d: set[str] = set()
        for r in rows:
            referenced_d.update(re.findall(r"D\d{2}", r["rl_decision_ids"]))
        style_txt = (REPO_ROOT / "docs" / "SP-17A_ACADEMIC_WRITING_STYLE_GUIDE.md").read_text(encoding="utf-8")
        referenced_d.update(re.findall(r"D\d{2}", style_txt))
        expected_d = {f"D{i:02d}" for i in range(1, 35)}
        self.assertEqual(expected_d - referenced_d, set(), f"Uncovered RL rulings: {expected_d - referenced_d}")

    def test_03_original_1120_asset_audit_taxonomy_and_key_assets(self) -> None:
        csv_path = REPO_ROOT / "outputs" / "sp17a" / "SP-17A_ORIGINAL_ASSET_AUDIT.csv"
        with csv_path.open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(rows), 20)
        valid_disp = {
            "directly_inherit",
            "reorganize_with_new_evidence",
            "qualify_or_revise",
            "superseded_by_new_research",
            "do_not_restore",
        }
        present_disp = {r["disposition"] for r in rows}
        self.assertEqual(present_disp, valid_disp, "All 5 required 1120 disposition tiers must be represented")

        combined = " ".join(
            r["orig_locator"] + " " + r["orig_section"] + " " + r["asset_summary"] + " " + r["rationale_and_v5_instruction"]
            for r in rows
        )
        for key in ["River Chief System", "Room for the River", "Tuntian", "1430", "Luo et al. (2017"]:
            self.assertIn(key, combined, f"Missing expected 1120 audit anchor: {key}")

    def test_04_figure_table_audit_complete_coverage(self) -> None:
        csv_path = REPO_ROOT / "outputs" / "sp17a" / "SP-17A_FIGURE_TABLE_AUDIT.csv"
        with csv_path.open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        valid_disp = {
            "retain",
            "restructure",
            "merge",
            "move_to_supplementary",
            "keep_in_repository_only",
            "remove",
        }
        for r in rows:
            self.assertIn(r["recommended_disposition"], valid_disp)
            self.assertTrue(r["supported_scientific_claim"].strip())
            self.assertTrue(r["core_evidence_preservation_and_v5_plan"].strip())

        labels = " | ".join(r["item_label"] for r in rows)
        for expected_visual in [
            "Fig. 1", "Fig. 2", "Fig. 3", "Fig. 4", "Fig. 5", "Fig. 6", "Fig. 7",
            "Table 1", "Table 2", "Table 3", "Table 4", "Table 5",
            "Fig. S1", "Fig. S2", "Fig. S3", "Table S1", "Tables S6a & S6b",
        ]:
            self.assertIn(expected_visual, labels, f"Missing visual/table audit item: {expected_visual}")

    def test_05_style_guide_and_calibration_pilot_completeness(self) -> None:
        style_txt = (REPO_ROOT / "docs" / "SP-17A_ACADEMIC_WRITING_STYLE_GUIDE.md").read_text(encoding="utf-8")
        for marker in ["EX01", "EX03", "EX04", "EX08", "SP-17C", "rise in peak daily-mean water level"]:
            self.assertIn(marker, style_txt)

        pilot_txt = (REPO_ROOT / "docs" / "SP-17A_WRITING_CALIBRATION_PILOT.md").read_text(encoding="utf-8")
        pilots = re.findall(r"^## Pilot \d+", pilot_txt, flags=re.M)
        self.assertGreaterEqual(len(pilots), 5, "Calibration pilot should test at least 5 high-issue passages")
        self.assertIn("§4.1", pilot_txt, "Addendum §5 explicitly requires a §4.1 pilot passage")
        self.assertIn("Scientific Meaning & Boundary Equivalence Check", pilot_txt)

        blueprint_txt = (REPO_ROOT / "docs" / "SP-17A_REVISION_BLUEPRINT_CN.md").read_text(encoding="utf-8")
        for sec_marker in [
            "科学论证架构审查",
            "1120 原始稿件资产审查",
            "105 条作者批注",
            "Figure、Table 与补充材料功能重整方案",
            "Manuscript v5 完整章节写作蓝图",
            "科学与范围裁决",
        ]:
            self.assertIn(sec_marker, blueprint_txt)

    def test_06_zero_frozen_modifications_and_zero_private_path_or_copyright_leaks(self) -> None:
        # Check git status / diff against sp-16a-publication-benchmarking baseline
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        for line in res.stdout.splitlines():
            if not line.strip():
                continue
            rel_path = line[3:].strip().replace("\\", "/")
            # Only newly added SP-17A files are allowed
            allowed = (
                rel_path.startswith("docs/SP-17A_")
                or rel_path.startswith("outputs/sp17a")
                or rel_path.startswith("scripts/sp17a")
                or rel_path == "tests/test_sp17a.py"
            )
            self.assertTrue(allowed, f"Forbidden modification or untracked file outside SP-17A scope: {line}")

        # Verify no machine-local paths, private Notion/Drive URLs, or binary PDFs inside SP-17A files
        sp17a_files = (
            list((REPO_ROOT / "docs").glob("SP-17A_*"))
            + list((REPO_ROOT / "outputs" / "sp17a").glob("*"))
            + list((REPO_ROOT / "scripts" / "sp17a").glob("*.py"))
            + [REPO_ROOT / "tests" / "test_sp17a.py"]
        )
        forbidden_patterns = [
            r"C:\\Users\\",
            r"G:\\其他计算机",
            r"E:\\RISILIENCE",
            r"docs\.google\.com",
            r"app\.notion\.com",
        ]
        for fp in sp17a_files:
            self.assertNotIn(fp.suffix.lower(), {".pdf", ".png", ".jpg", ".docx"}, f"Unexpected binary file: {fp}")
            content = fp.read_text(encoding="utf-8")
            for pat in forbidden_patterns:
                if fp.name == "test_sp17a.py":
                    continue
                self.assertIsNone(
                    re.search(pat, content, flags=re.I),
                    f"Forbidden private/local path or link pattern `{pat}` found in {fp}",
                )


if __name__ == "__main__":
    unittest.main()
