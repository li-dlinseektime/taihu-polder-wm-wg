"""Automated verification suite for SP-09B cross-case synthesis, outcome inventory, and claim audit."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "sp09a"))
sys.path.insert(0, str(REPO / "scripts" / "sp09b"))

import render_sp09b_overview  # noqa: E402
import run_sp09a  # noqa: E402
import run_sp09b  # noqa: E402

OUT_SP09B = REPO / "outputs" / "sp09b"
DOCS_DIR = REPO / "docs"


class TestSP09BCrossCaseSynthesis(unittest.TestCase):
    def test_wm_wg_paired_table_achieves_full_coverage_and_preserves_unpaired(self) -> None:
        merged, _ = run_sp09a.load_patched_dataset()
        with (OUT_SP09B / "wm_wg_paired_reconstruction.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))

        covered_wm = {r["wm_id"] for r in rows if r["wm_id"]}
        covered_wg = {r["wg_id"] for r in rows if r["wg_id"]}
        self.assertEqual(covered_wm, set(merged["wm_facts"]))
        self.assertEqual(covered_wg, set(merged["wg_facts"]))

        # Verify 1-to-many expansion preserved (REL_D_005 connects WM_007 to 5 WG facts)
        rel_d005_rows = [r for r in rows if r["relation_id"] == "REL_D_005"]
        self.assertEqual(len(rel_d005_rows), 5)

        # Verify explicit unpaired preservation (e.g., WM_004 Sangtian Beidahuang, WG_C02_RULE Jiangping)
        statuses = {r["pair_key"]: r["alignment_status"] for r in rows}
        self.assertEqual(statuses["UNPAIRED_WM__WM_004"], "wm_only_unpaired")
        self.assertEqual(statuses["UNPAIRED_WM__WM_08B_JP_06"], "wm_only_unpaired")
        self.assertEqual(statuses["UNPAIRED_WG__WG_C02_RULE"], "wg_only_unpaired")
        self.assertEqual(statuses["UNPAIRED_WG__WG_08B_ZS_02"], "wg_only_unpaired")

    def test_cross_case_relation_matrix_sums_match_corpus(self) -> None:
        with (OUT_SP09B / "cross_case_relation_matrix.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(sum(int(r["wm_facts_count"]) for r in rows), 36)
        self.assertEqual(sum(int(r["wg_facts_count"]) for r in rows), 38)
        self.assertEqual(sum(int(r["unique_relations_count"]) for r in rows), 25)
        self.assertEqual(sum(int(r["negative_tests_count"]) for r in rows), 10)

    def test_cross_case_fit_synthesis_five_layers_and_no_composite_scores(self) -> None:
        with (OUT_SP09B / "cross_case_fit_synthesis_matrix.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 15)
        layers_seen = {r["fit_evidence_layer"] for r in rows}
        self.assertEqual(layers_seen, run_sp09b.ALLOWED_FIT_LAYERS)
        dims_seen = {r["dimension"] for r in rows}
        self.assertEqual(
            dims_seen,
            {
                "task_scale",
                "organizational_scope",
                "resource_configuration",
                "operational_responsibility",
                "multi_objective_coordination",
            },
        )
        # Ensure every row documents competing explanations and permissible/forbidden inferences
        for r in rows:
            self.assertTrue(r["competing_explanations"].strip())
            self.assertTrue(r["permissible_and_forbidden_inferences"].strip())
            self.assertNotIn("composite_score", r)

    def test_outcome_evidence_inventory_distinguishes_four_categories_and_zero_measured(self) -> None:
        with (OUT_SP09B / "outcome_evidence_inventory.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 14)
        cats = [r["outcome_evidence_category"] for r in rows]
        self.assertEqual(cats.count("design_standard_or_reported_capacity"), 5)
        self.assertEqual(cats.count("historical_reported_outcome"), 6)
        self.assertEqual(cats.count("measured_independent_performance"), 0)
        self.assertEqual(cats.count("missing_outcome_evidence"), 3)

    def test_claim_evidence_inference_audit_catches_key_sp09a_drifts(self) -> None:
        with (OUT_SP09B / "claim_evidence_inference_matrix.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 16)
        by_id = {r["claim_id"]: r for r in rows}
        self.assertEqual(by_id["CLM_04"]["audit_verdict"], "overreach_cross_case_as_temporal_shift")
        self.assertEqual(by_id["CLM_06"]["audit_verdict"], "overreach_ownership_or_rule_scope")
        self.assertEqual(by_id["CLM_09"]["audit_verdict"], "overreach_evidence_support_as_fit_or_effect")
        self.assertEqual(by_id["CLM_10"]["audit_verdict"], "overreach_evidence_support_as_fit_or_effect")
        self.assertEqual(by_id["CLM_11"]["audit_verdict"], "overreach_cross_case_as_temporal_shift")

    def test_sp09b_overview_figure_and_privacy_invariants(self) -> None:
        self.assertIn("Noto Sans CJK SC", render_sp09b_overview.FONT_FALLBACK_CHAIN[:2])
        svg_p = OUT_SP09B / "fig4_sp09b_epistemic_fit_ladder.svg"
        png_p = OUT_SP09B / "fig4_sp09b_epistemic_fit_ladder.png"
        self.assertTrue(svg_p.exists() and svg_p.stat().st_size > 10000)
        self.assertTrue(png_p.exists() and png_p.stat().st_size > 10000)

        svg_txt = svg_p.read_text(encoding="utf-8")
        for token in ("共 15 项", "SYN_01", "SYN_08", "SYN_15", "实证库为 0"):
            self.assertIn(token, svg_txt)

        # Privacy & zero human_verified across all SP-09B outputs/docs/scripts
        scan_files = (
            list(OUT_SP09B.glob("*.csv"))
            + list(OUT_SP09B.glob("*.json"))
            + list((REPO / "scripts" / "sp09b").glob("*.py"))
            + [DOCS_DIR / "SP-09B_CROSS_CASE_SYNTHESIS_REPORT.md"]
        )
        for p in scan_files:
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("drive.google.com", txt, f"Private cloud URL in {p}")
            if p.suffix in (".csv", ".json"):
                self.assertNotIn("human_verified", txt, f"Unauthorized human_verified in {p}")


if __name__ == "__main__":
    unittest.main()
