"""Automated QC tests for SP-16A Comparative Publication Benchmarking."""
from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_SP16A = REPO_ROOT / "outputs" / "sp16a"


class TestSP16ABenchmarking(unittest.TestCase):
    def test_01_all_required_deliverables_exist(self) -> None:
        required = [
            REPO_ROOT / "docs" / "SP-16A_COMPARATIVE_PUBLICATION_BENCHMARKING_REPORT.md",
            REPO_ROOT / "docs" / "SP-16A_JOURNAL_SELECTION_STRATEGY.md",
            REPO_ROOT / "docs" / "SP-16A_AUTHOR_BRIEF_CN.md",
            OUT_SP16A / "literature_screening.csv",
            OUT_SP16A / "benchmark_matrix.csv",
            OUT_SP16A / "benchmark_evidence_ledger.jsonl",
            OUT_SP16A / "journal_requirements.csv",
            OUT_SP16A / "sp16a_qc_report.md",
            REPO_ROOT / "scripts" / "sp16a" / "build_sp16a_structured.py",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing SP-16A deliverable: {p}")

    def test_02_screening_pool_and_fulltext_strictness(self) -> None:
        with open(OUT_SP16A / "literature_screening.csv", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(rows), 25)
        self.assertLessEqual(len(rows), 45)
        seeds = [r for r in rows if r["source_pool"] == "seed"]
        self.assertEqual(len(seeds), 8, "All 8 seed studies must be logged in literature_screening.csv")

        included = [r for r in rows if r["decision"] == "included_deep_benchmark"]
        self.assertEqual(len(included), 15, "Expected 15 full-text verified studies in deep benchmark corpus")
        for r in included:
            self.assertTrue(
                r["full_text_status"].startswith("full_text_verified_"),
                f"Non-full-text study illegally included: {r['screen_id']} ({r['full_text_status']})",
            )

    def test_03_benchmark_matrix_same_standard_and_coverage(self) -> None:
        with open(OUT_SP16A / "benchmark_matrix.csv", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 16, "Expected 15 benchmark studies + OUR_V4_1")
        ids = [r["bench_id"] for r in rows]
        self.assertIn("OUR_V4_1", ids)
        for i in range(1, 16):
            self.assertIn(f"BM{i:02d}", ids)

        # Must cover all 5 mandatory candidate journals
        journals = {r["journal"] for r in rows if r["bench_id"] != "OUR_V4_1"}
        for req_j in [
            "Environmental Science & Policy",
            "International Journal of Water Resources Development",
            "Water International",
            "Water Policy",
            "Water Alternatives",
        ]:
            self.assertIn(req_j, journals, f"Missing mandatory journal in benchmark_matrix: {req_j}")

        # No empty required fields
        for r in rows:
            for k, v in r.items():
                self.assertTrue(v and v.strip(), f"Empty cell in benchmark_matrix: {r['bench_id']}.{k}")

    def test_04_evidence_ledger_jsonl_valid_and_traceable(self) -> None:
        lines = [
            l.strip()
            for l in (OUT_SP16A / "benchmark_evidence_ledger.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        self.assertGreaterEqual(len(lines), 18)
        for idx, l in enumerate(lines, 1):
            obj = json.loads(l)
            for key in ("id", "subject", "doi_or_url", "locator", "source_tier", "finding"):
                self.assertTrue(obj.get(key), f"Ledger line {idx} missing {key}")

    def test_05_journal_requirements_and_ai_policy_verification(self) -> None:
        with open(OUT_SP16A / "journal_requirements.csv", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        names = {r["journal_name"] for r in rows}
        for req_j in [
            "Environmental Science & Policy",
            "International Journal of Water Resources Development",
            "Water International",
            "Water Policy",
            "Water Alternatives",
        ]:
            self.assertIn(req_j, names)
        wa = next(r for r in rows if r["journal_name"] == "Water Alternatives")
        self.assertIn("slow science", wa["generative_ai_policy_summary"].lower())
        self.assertIn("not recommended for submission", wa["scientific_fit_grade"].lower())

    def test_06_reports_structure_and_author_brief_word_budget(self) -> None:
        main_rep = (REPO_ROOT / "docs" / "SP-16A_COMPARATIVE_PUBLICATION_BENCHMARKING_REPORT.md").read_text(encoding="utf-8")
        for sec in [
            "## 1. Executive Summary",
            "## 2. Literature Selection Protocol",
            "## 3. Comparable Studies Overview",
            "## 4. Research Design Benchmark",
            "## 5. Empirical Evidence Benchmark",
            "## 6. Scientific Contribution Benchmark",
            "## 7. Manuscript Architecture Benchmark",
            "## 8. Strengths and Deficits of Our Study",
            "## 9. Candidate Journal Assessment",
            "## 10. Recommended Next Actions",
            "## 11. Limitations",
            "Scientific Escalations",
        ]:
            self.assertIn(sec, main_rep, f"Missing required section in main report: {sec}")

        brief = (REPO_ROOT / "docs" / "SP-16A_AUTHOR_BRIEF_CN.md").read_text(encoding="utf-8")
        cn_chars = len(re.findall(r"[\u4e00-\u9fff]", brief))
        self.assertGreaterEqual(cn_chars, 1450, f"Author brief too short: {cn_chars} Chinese chars")
        self.assertLessEqual(cn_chars, 2600, f"Author brief too long: {cn_chars} Chinese chars")

    def test_07_copyright_safety_no_fulltexts_or_pdfs_in_outputs_sp16a(self) -> None:
        bad = [
            p for p in OUT_SP16A.rglob("*")
            if p.suffix.lower() in {".pdf", ".xml", ".html", ".jpg", ".png", ".tif"}
        ]
        self.assertEqual(bad, [], f"Unexpected full-text/binary artifacts inside outputs/sp16a: {bad}")


if __name__ == "__main__":
    unittest.main()
