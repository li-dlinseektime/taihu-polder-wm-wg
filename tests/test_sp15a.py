import csv
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestSP15ADeliverables(unittest.TestCase):
    def test_all_five_required_deliverables_exist(self):
        required = [
            REPO_ROOT / "docs/SP-15A_SUPERVISOR_FEEDBACK_RESPONSE.md",
            REPO_ROOT / "outputs/sp15a/SP-15A_INSTITUTIONAL_CLAIM_EVIDENCE_MATRIX.csv",
            REPO_ROOT / "docs/SP-15A_SYSTEM_LEVEL_SYNTHESIS.md",
            REPO_ROOT / "docs/SP-15A_LITERATURE_POSITIONING.md",
            REPO_ROOT / "docs/SP-15A_MANUSCRIPT_REVISION_BLUEPRINT.md",
        ]
        for path in required:
            self.assertTrue(path.exists(), f"Missing SP-15A deliverable: {path}")
            self.assertGreater(path.stat().st_size, 1500, f"Deliverable unexpectedly small: {path}")

    def test_institutional_claim_evidence_matrix_schema_and_dimensions(self):
        csv_path = REPO_ROOT / "outputs/sp15a/SP-15A_INSTITUTIONAL_CLAIM_EVIDENCE_MATRIX.csv"
        with csv_path.open(encoding="utf-8-sig", newline="") as f:
            raw_rows = list(csv.reader(f))
        header = raw_rows[0]
        for idx, raw_row in enumerate(raw_rows[1:], 2):
            self.assertEqual(len(raw_row), len(header), f"CSV row {idx} column count mismatch: {len(raw_row)} != {len(header)}")
        with csv_path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 18, f"Expected 18 institutional claims, got {len(rows)}")
        for r in rows:
            self.assertNotIn(None, r, f"Extra unquoted column in {r.get('claim_id')}")
            for k, v in r.items():
                self.assertTrue((v or "").strip(), f"Empty cell {k} in {r.get('claim_id')}")

        expected_cols = [
            "claim_id",
            "governance_dimension",
            "case_or_era_scope",
            "candidate_or_prior_claim",
            "direct_primary_evidence_ids",
            "direct_evidence_summary",
            "indirect_or_contextual_evidence",
            "alternative_explanations",
            "supports_centralization_decentralization_claim",
            "evidence_strength",
            "verdict",
            "calibrated_claim_for_v4",
            "missing_evidence_or_supplement_need",
        ]
        self.assertEqual(list(rows[0].keys()), expected_cols)

        # All 6 core institutional dimensions + cross-dimensional synthesis must be represented
        dims = {r["governance_dimension"] for r in rows}
        for dim in [
            "engineering_spatial_scale",
            "economic_accounting",
            "facility_property_registration",
            "fiscal_resource_mobilization",
            "operational_execution_custody",
            "decision_dispatch_authority",
            "cross_dimensional_synthesis",
        ]:
            self.assertIn(dim, dims, f"Missing governance dimension in matrix: {dim}")

        # Supervisor key check: Zhoushi single-station accounting & ownership must NOT support binary centralization claims
        by_id = {r["claim_id"]: r for r in rows}
        self.assertEqual(by_id["IC_03"]["verdict"], "RETRACT_BINARY_LABEL")
        self.assertEqual(by_id["IC_03"]["supports_centralization_decentralization_claim"], "no_reframe_required")
        self.assertIn("wuding jiangpei", by_id["IC_03"]["direct_evidence_summary"])
        self.assertEqual(by_id["IC_06"]["verdict"], "RETRACT_BINARY_LABEL")
        self.assertIn("33.2%", by_id["IC_06"]["direct_evidence_summary"])
        self.assertIn("1971", by_id["IC_07"]["direct_evidence_summary"])
        self.assertIn("p.303", by_id["IC_08"]["direct_primary_evidence_ids"])
        self.assertIn("CUI_SUN_2022", by_id["IC_15"]["direct_primary_evidence_ids"])
        self.assertIn("M11_BAIHE_2026", by_id["IC_16"]["direct_primary_evidence_ids"])

    def test_nolf_2021_correction_and_five_core_studies_covered(self):
        lit_text = (REPO_ROOT / "docs/SP-15A_LITERATURE_POSITIONING.md").read_text(encoding="utf-8")
        for token in [
            "CORR_15A_NOLF",
            "10.1007/s41685-020-00177-1",
            "Nolf et al. (2021)",
            "Wang, Pendlebury & Nolf (2023)",
            "Zhang (2012)",
            "Zhang & Wu (2012)",
            "Cui & Sun (2022)",
            "decentralized polder-based system",
            "European bottom-up",
        ]:
            self.assertIn(token, lit_text, f"Missing required literature positioning anchor: {token}")

    def test_system_synthesis_and_blueprint_required_sections(self):
        sys_text = (REPO_ROOT / "docs/SP-15A_SYSTEM_LEVEL_SYNTHESIS.md").read_text(encoding="utf-8")
        for token in [
            "System Scale",
            "Case Scale",
            "Relation Scale",
            "Evidence Scale",
            "Table B1",
            "Table B2",
            "Fig. S2",
            "Fig. S3",
            "PROPOSED NEW Fig. 6",
        ]:
            self.assertIn(token, sys_text, f"Missing system-level synthesis element: {token}")

        bp_text = (REPO_ROOT / "docs/SP-15A_MANUSCRIPT_REVISION_BLUEPRINT.md").read_text(encoding="utf-8")
        for token in [
            "1.1 Already-Resolved Legacy Issues",
            "1.2 New SP-15A Findings and Scientific Rulings",
            "1.3 Key Propositions Still Requiring Caveat Retention",
            "1.4 Rejected or Deferred Candidate Research Directions",
            "Sample Rewrite 1",
            "Sample Rewrite 2",
            "Sample Rewrite 3",
            "Sample Rewrite 4",
            "Approval Gate Before Launching SP-15B",
        ]:
            self.assertIn(token, bp_text, f"Missing blueprint element: {token}")

    def test_frozen_manuscripts_and_data_unmodified_against_sp14a_baseline(self):
        res = subprocess.run(
            [
                "git",
                "diff",
                "1a9faf0ebd48d389a4bf4ec11483867ec9c562ea",
                "--",
                "docs/MANUSCRIPT_v3.1_EN.md",
                "docs/MANUSCRIPT_v3_EN.md",
                "docs/MANUSCRIPT_v2_EN.md",
                "data/",
                "outputs/sp13c/",
                "outputs/sp14a/",
            ],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", "Frozen manuscripts, data, or prior outputs were modified!")


if __name__ == "__main__":
    unittest.main()
