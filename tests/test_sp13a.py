# -*- coding: utf-8 -*-
"""SP-13A Automated Verification & Integrity Test Suite."""

from __future__ import annotations

import csv
import json
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "outputs" / "sp13a"


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class TestSP13AReviewRefinement(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.summary = json.loads((OUT_DIR / "sp13a_summary.json").read_text(encoding="utf-8"))

    def test_01_required_docs_and_outputs_exist(self) -> None:
        required = [
            REPO_ROOT / "docs" / "SP-13A_REVIEW_RESPONSE_EVIDENCE_REPORT.md",
            REPO_ROOT / "docs" / "SP-13A_LITERATURE_CONTRIBUTION_MATRIX.md",
            REPO_ROOT / "docs" / "SP-13A_AUTHOR_VERIFICATION_CHECKLIST.md",
            OUT_DIR / "sp13a_literature_contribution_matrix.csv",
            OUT_DIR / "baihe_source_verification.csv",
            OUT_DIR / "baihe_2026_incremental_wm_wg_records.csv",
            OUT_DIR / "jiangping_four_document_area_institution_comparison.csv",
            OUT_DIR / "stations_1999_station_level_audit.csv",
            OUT_DIR / "stations_1999_grouped_summary.csv",
            OUT_DIR / "zhoushi_1989_1999_differential_and_cpi_sensitivity.csv",
            OUT_DIR / "sp13a_correction_register.csv",
            OUT_DIR / "hydraulic_metric_epistemic_separation.csv",
            OUT_DIR / "sp13a_relation_row_group_reconciliation.csv",
            OUT_DIR / "case_screening_and_bias_audit.csv",
            OUT_DIR / "author_verification_checklist_sp13a.csv",
            OUT_DIR / "sp13a_summary.json",
        ]
        for p in required:
            self.assertTrue(p.is_file(), f"Missing SP-13A deliverable: {p}")
            self.assertGreater(p.stat().st_size, 100, f"Deliverable too small: {p}")

    def test_02_part_a_five_core_papers_and_403_distinction(self) -> None:
        rows = read_csv(OUT_DIR / "sp13a_literature_contribution_matrix.csv")
        self.assertEqual(len(rows), 5)
        full_text = [r for r in rows if r["access_status"] == "full_text_verified"]
        self.assertEqual(len(full_text), 3)
        wang = next(r for r in rows if "Wang, Y.-W." in r["citation"])
        self.assertIn("HTTP 403", wang["http_or_access_note"])
        self.assertIn("NOT paywall", wang["http_or_access_note"])
        cui = next(r for r in rows if "Cui, H." in r["citation"])
        self.assertEqual(cui["access_status"], "full_text_verified")

    def test_03_part_b_baihe_2022_vs_2026_honest_separation(self) -> None:
        srcs = read_csv(OUT_DIR / "baihe_source_verification.csv")
        self.assertEqual(len(srcs), 2)
        m03 = next(r for r in srcs if r["source_id"] == "M03")
        m11 = next(r for r in srcs if r["source_id"] == "M11_BAIHE_2026")
        self.assertEqual(m03["sha256"], "")
        self.assertIn("404", m03["access_status"])
        self.assertEqual(len(m11["sha256"]), 64)
        self.assertEqual(m11["access_status"], "full_pdf_verified_online")

        inc = read_csv(OUT_DIR / "baihe_2026_incremental_wm_wg_records.csv")
        self.assertEqual(len(inc), 9)
        for r in inc:
            self.assertEqual(r["realization_status"], "prescribed")

    def test_04_part_c1_1999_station_count_vs_capacity_exact_math(self) -> None:
        st_rows = read_csv(OUT_DIR / "stations_1999_station_level_audit.csv")
        self.assertEqual(len(st_rows), 31)
        active = [r for r in st_rows if r["operational_status"] != "retired"]
        self.assertEqual(len(active), 30)

        sx = [r for r in active if r["polder"] == "Shengxi Joint Polder"]
        self.assertEqual(sum(1 for r in sx if r["era_vs_1971"] == "pre_1971" and r["ownership_group"] == "state"), 2)
        self.assertEqual(sum(1 for r in sx if r["era_vs_1971"] == "post_1971" and r["ownership_group"] == "collective"), 6)

        sum_rows = read_csv(OUT_DIR / "stations_1999_grouped_summary.csv")
        sx_drn = next(r for r in sum_rows if r["polder"] == "Shengxi Joint Polder" and r["function_stratum"] == "drainage_capable_subtotal")
        self.assertEqual(sx_drn["state_count"], "1")
        self.assertEqual(sx_drn["collective_count"], "4")
        self.assertEqual(sx_drn["state_count_pct"], "20.0")
        self.assertEqual(sx_drn["state_kw_pct_of_known"], "33.2")
        self.assertEqual(sx_drn["state_flow_pct"], "26.8")

    def test_05_part_c2_zhoushi_cost_and_kwh_decoupling_exact_math(self) -> None:
        rows = read_csv(OUT_DIR / "zhoushi_1989_1999_differential_and_cpi_sensitivity.csv")
        self.assertEqual(len(rows), 11)
        by_y = {int(r["year"]): r for r in rows}
        self.assertAlmostEqual(float(by_y[1989]["irr_cost_diff_gl_minus_mj"]), 0.12, places=2)
        for y in range(1990, 1996):
            self.assertAlmostEqual(float(by_y[y]["irr_cost_diff_gl_minus_mj"]), 0.03, places=2)
        for y in range(1996, 2000):
            self.assertAlmostEqual(float(by_y[y]["irr_cost_diff_gl_minus_mj"]), 0.00, places=2)
        self.assertAlmostEqual(float(by_y[1999]["elec_diff_gl_minus_mj_kwh_mu"]), 4.63, places=2)

    def test_06_part_d_liu_cai_correction_and_reconciliation_and_figures(self) -> None:
        corr = read_csv(OUT_DIR / "sp13a_correction_register.csv")
        c01 = next(r for r in corr if r["corr_id"] == "CORR_13A_01")
        self.assertIn("4,444 km2", c01["verified_primary_fact"])
        self.assertIn("2,106 km2", c01["verified_primary_fact"])

        recon = read_csv(OUT_DIR / "sp13a_relation_row_group_reconciliation.csv")
        frozen_rel_rows = [r for r in recon if r["unit_class"] == "frozen_database_relation"]
        unpaired_rows = [r for r in recon if r["unit_class"] == "frozen_database_unpaired_facts"]
        self.assertEqual(len(frozen_rel_rows), 25)
        self.assertEqual(sum(int(r["expanded_row_count"]) for r in frozen_rel_rows), 37)
        self.assertEqual(sum(int(r["expanded_row_count"]) for r in unpaired_rows), 18)

        for stem, fpaths in self.summary["figures"].items():
            for ext in ("svg", "pdf", "png"):
                fp = REPO_ROOT / fpaths[ext]
                self.assertTrue(fp.is_file(), f"Missing figure {stem}.{ext}")
                self.assertGreater(fp.stat().st_size, 5000)
            svg_txt = (REPO_ROOT / fpaths["svg"]).read_text(encoding="utf-8")
            self.assertIn("<text", svg_txt, f"SVG {stem} does not contain editable <text> nodes")

    def test_07_frozen_baseline_unmodified_and_zero_human_verified_fabrication(self) -> None:
        self.assertEqual(self.summary["human_verified_count"], 0)
        res = subprocess.run(
            ["git", "status", "--porcelain", "--", "docs/MANUSCRIPT_v2_EN.md", "docs/MANUSCRIPT_v1.1_EN.md", "docs/MANUSCRIPT_v1_EN.md", "data/", "outputs/sp08b/", "outputs/sp09b/", "outputs/sp11c/"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", f"Frozen baseline paths modified:\n{res.stdout}")


if __name__ == "__main__":
    unittest.main()
