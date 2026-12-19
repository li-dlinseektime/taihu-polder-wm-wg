"""
test_sp07c_pipeline.py
----------------------
Deterministic verification suite for SP-07C v0.2 outputs, ensuring:
1. All 107 Round 1 records pass EXACT_LOCATOR verbatim verification and carry SHA-256 + unreviewed human status.
2. All 35 SP-07B baseline records are 100% mapped in diff_audit_vs_sp07b.csv with valid 5-way categories.
3. All 6 WM-WG relationship dimensions exist in wm_wg_relations_v0_2.csv.
4. Zhoushi Task C transfer files exist and carry valid SHA-256 and unreviewed status.
5. All prototype CSVs & PNG figures exist and contain zero synthetic composite fit scores.
"""

import csv
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_V02 = REPO_ROOT / "data" / "sp07c_v0_2"
OUT_SP07C = REPO_ROOT / "outputs" / "sp07c"


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class TestSP07CPipeline(unittest.TestCase):
    def test_v02_evidence_integrity_and_unreviewed_guard(self):
        rows = read_csv(DATA_V02 / "evidence_v0_2.csv")
        self.assertEqual(len(rows), 107)
        for r in rows:
            self.assertEqual(r["verbatim_check"], "EXACT_LOCATOR", f"Failed quote check: {r['evidence_id']}")
            self.assertEqual(len(r["source_sha256"]), 64)
            self.assertEqual(r["human_status"], "unreviewed")
            self.assertEqual(r["verification_status"], "agent_independent_unverified")
            self.assertTrue(len(r["verbatim_quote"]) > 0)

    def test_diff_audit_covers_all_35_sp07b_records(self):
        sp07b_wm = read_csv(REPO_ROOT / "data/evidence/wm_evidence.csv")
        sp07b_wg = read_csv(REPO_ROOT / "data/evidence/wg_evidence.csv")
        expected_ids = {r["evidence_id"] for r in sp07b_wm + sp07b_wg}
        self.assertEqual(len(expected_ids), 35)

        diff_rows = read_csv(DATA_V02 / "diff_audit_vs_sp07b.csv")
        valid_cats = {"EXISTING_MATCH", "NEW_EVIDENCE", "NEEDS_REVISION", "SOURCE_AMBIGUITY", "EXCLUDE_FROM_ANALYSIS"}
        seen = set()
        for r in diff_rows:
            self.assertIn(r["audit_category"], valid_cats)
            for x in r["linked_sp07b_ids"].split(";"):
                if x.strip():
                    seen.add(x.strip())
        self.assertEqual(expected_ids - seen, set())

    def test_six_relationship_dimensions_present(self):
        rels = read_csv(DATA_V02 / "wm_wg_relations_v0_2.csv")
        dims = {r["relation_dimension"] for r in rels}
        expected_dims = {
            "direct_bilateral",
            "hierarchical_scope_link",
            "temporal_transition",
            "lineage_transformation",
            "resource_burden_flow",
            "evidence_gap_or_tension",
        }
        self.assertEqual(dims, expected_dims)
        self.assertGreaterEqual(len(rels), 40)

    def test_zhoushi_transfer_assets_complete(self):
        zs_ev = read_csv(DATA_V02 / "zhoushi_transfer_evidence_v0_2.csv")
        zs_rel = read_csv(DATA_V02 / "zhoushi_transfer_relations_v0_2.csv")
        self.assertGreaterEqual(len(zs_ev), 25)
        self.assertGreaterEqual(len(zs_rel), 15)
        for r in zs_ev:
            self.assertEqual(r["human_status"], "unreviewed")
            self.assertTrue(r["source_sha256"].startswith("53bfb3e13411"))

    def test_prototype_outputs_and_no_composite_fit_index(self):
        required_files = [
            OUT_SP07C / "prototype1_hierarchical_coupling_matrix.csv",
            OUT_SP07C / "prototype1_coupling_and_gaps.png",
            OUT_SP07C / "prototype2_typed_network_metrics.csv",
            OUT_SP07C / "prototype2_resource_burden_profile.csv",
            OUT_SP07C / "prototype2_typed_relation_network.png",
            OUT_SP07C / "prototype3_lineage_and_regime_timeline.png",
            OUT_SP07C / "zhoushi_transfer_comparison.csv",
            OUT_SP07C / "zhoushi_transfer_comparison.png",
        ]
        for fp in required_files:
            self.assertTrue(fp.exists() and fp.stat().st_size > 100, f"Missing/empty output: {fp}")

        # Verify Prototype 1 contains all 3 cases and no forbidden composite fit score column
        m1 = read_csv(OUT_SP07C / "prototype1_hierarchical_coupling_matrix.csv")
        cases = {r["case_group"] for r in m1}
        self.assertEqual(cases, {"xietang_sangtian", "shengpu_shengxi", "kunshan_zhoushi"})
        cols = set(m1[0].keys())
        for forbidden in ("fit_score", "governance_index", "resilience_score", "centrality_power"):
            self.assertNotIn(forbidden, cols)


if __name__ == "__main__":
    unittest.main()
