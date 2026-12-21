"""Automated verification and epistemic boundary tests for SP-08B core empirical production."""

from __future__ import annotations

import csv
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "sp08b"))
sys.path.insert(0, str(REPO / "scripts" / "sp07d"))

import analysis_b  # noqa: E402
import run_sp08b  # noqa: E402


class TestSP08BCoreProduction(unittest.TestCase):
    def setUp(self) -> None:
        self.merged, self.delta_keys = run_sp08b.load_merged_dataset()

    def test_merge_and_schema_v02_validation(self) -> None:
        run_sp08b.validate_merged(self.merged)
        self.assertEqual(len(self.merged["sources"]), 13)
        self.assertEqual(len(self.merged["evidence"]), 34)
        self.assertEqual(len(self.delta_keys["evidence"]), 11)
        self.assertEqual(len(self.merged["relations"]), 25)
        self.assertEqual(len(self.merged["observations"]), 189)
        self.assertEqual(len(self.merged["negative_relation_tests"]), 10)

    def test_zero_human_verified_claim(self) -> None:
        for tbl in ("evidence", "entities", "lineage", "wm_facts", "wg_facts", "relations", "observations"):
            for k, r in self.merged[tbl].items():
                self.assertNotEqual(r.get("review_status"), "human_verified", f"{tbl}/{k}")

    def test_no_private_drive_links_in_sp08b_artifacts(self) -> None:
        targets = (
            list((REPO / "data" / "sp08b_core").rglob("*"))
            + list((REPO / "outputs" / "sp08b").glob("*.csv"))
            + list((REPO / "outputs" / "sp08b").glob("*.json"))
            + list((REPO / "scripts" / "sp08b").glob("*.py"))
        )
        doc = REPO / "docs" / "SP-08B_CORE_PRODUCTION_REPORT.md"
        if doc.exists():
            targets.append(doc)
        for p in targets:
            if p.is_file():
                txt = p.read_text(encoding="utf-8", errors="ignore")
                self.assertNotIn("https://drive.google.com", txt, f"Private drive URL leaked in {p}")
                if p.suffix != ".py":
                    self.assertNotIn("drive.google.com", txt, f"Private drive domain leaked in {p}")

    def test_jiangping_event_chain_and_funding_separation(self) -> None:
        # Qingkun boundary dike 80+ is separate from Jiangping 744.6 total
        obs = self.merged["observations"]
        self.assertEqual(obs["OBS_C_002"]["value"], 744.6)
        self.assertEqual(obs["OBS_08B_JP_015"]["entity_id"], "ENT_PROJ_QP_QINGKUN_DIKE_1999")
        self.assertEqual(obs["OBS_08B_JP_015"]["value"], 80)
        self.assertEqual(obs["OBS_08B_JP_015"]["value_qualifier"], "gt")
        # Design standards strictly marked measurement_basis=design
        self.assertEqual(obs["OBS_08B_JP_016"]["measurement_basis"], "design")
        self.assertEqual(obs["OBS_08B_JP_017"]["measurement_basis"], "design")
        # Post-2000 missing stop-line explicitly present in derived timeline
        tl = run_sp08b.derive_jiangping_timeline(self.merged)
        self.assertEqual(tl[-1]["stage_code"], "8_MISSING_POST2000")
        self.assertEqual(tl[-1]["record_id"], "ISS_08B_01")

    def test_shengxi_dual_conflicts_and_funding_recomputation(self) -> None:
        panel, funds = analysis_b.quantitative(self.merged)
        sx_parts = [r for r in funds if r["unit"] == "10k_cny"]
        self.assertEqual(len(sx_parts), 4)
        self.assertAlmostEqual(sum(float(r["value"]) for r in sx_parts), 35.66)
        self.assertEqual(len(panel), 8)
        # Dual values preserved for center river (2.32 vs 3.23) and B38 vs B71-78 (511 vs 513)
        obs = self.merged["observations"]
        self.assertEqual(sorted(o["value"] for o in obs.values() if "ISS_004" in o["conflict_issue_ids"]), [2.32, 3.23])
        self.assertEqual(obs["OBS_08B_SX_B38_KW"]["value"], 511)
        self.assertEqual(obs["OBS_08B_SX_B38_FL"]["value"], 10.04)

    def test_zhoushi_stations_and_p184_p183_conflict_preserved(self) -> None:
        st_rows = analysis_b.stations(self.merged)
        drainage = [(r["scope"], r["state_owned"], r["collective"], r["kw_if_complete"]) for r in st_rows if r["sample"] == "drainage"]
        self.assertEqual(
            drainage,
            [
                ("ENT_POLD_SX", 1, 4, 422),
                ("ENT_POLD_ZS_GL", 6, 1, None),
                ("ENT_POLD_ZS_MJ", 8, 0, 345),
            ],
        )
        # p.184 (1248 / 607) vs p.183 1999 (1073 / 528) kept distinct under ISS_08B_02
        obs = self.merged["observations"]
        self.assertEqual(obs["OBS_08B_ZS_CONFLICT_GL"]["value"], 1248)
        self.assertEqual(obs["OBS_ZS_PNL_GL_AREA_1999"]["value"], 1073)
        self.assertEqual(obs["OBS_08B_ZS_CONFLICT_MJ"]["value"], 607)
        self.assertEqual(obs["OBS_ZS_PNL_MJ_AREA_1999"]["value"], 528)

    def test_negative_boundary_rejections(self) -> None:
        # NEG_08B_01: forbid explicit causal relation on WM_08B_JP_06
        bad1 = deepcopy(self.merged)
        bad1["relations"]["BAD_JP"] = dict(
            bad1["relations"]["REL_D_010"],
            relation_id="BAD_JP",
            wm_ids=["WM_08B_JP_06"],
            evidence_ids=["EV_08B_JP_06", "EV_C01"],
        )
        self.assertRaisesRegex(ValueError, "NEG_08B_01", run_sp08b.check_sp08b_boundaries, bad1)

        # NEG_08B_02: forbid explicit link from Zhoushi township funding rule to cost panel
        bad2 = deepcopy(self.merged)
        bad2["relations"]["BAD_ZS"] = dict(
            bad2["relations"]["REL_D_001"],
            relation_id="BAD_ZS",
            wm_ids=["WM_014"],
            wg_ids=["WG_08B_ZS_02"],
        )
        self.assertRaisesRegex(ValueError, "NEG_08B_02", run_sp08b.check_sp08b_boundaries, bad2)

        # NEG_08B_03: forbid M10 meeting coded as construction_delivery
        bad3 = deepcopy(self.merged)
        bad3["relations"]["REL_08B_006"]["relation_type"] = "construction_delivery"
        self.assertRaisesRegex(ValueError, "NEG_08B_03", run_sp08b.check_sp08b_boundaries, bad3)

    def test_contemporary_contrasts_and_fit_matrix(self) -> None:
        contemp = run_sp08b.derive_contemporary_mechanisms(self.merged)
        self.assertEqual(len(contemp), 5)
        self.assertEqual(
            {r["source_id"]: r["realization_status"] for r in contemp},
            {
                "M10": "reported_action",
                "M05": "prescribed",
                "C1_2022": "prescribed",
                "M04": "planned",
                "X03": "contracted",
            },
        )
        fit = run_sp08b.derive_fit_assessment_matrix(self.merged)
        self.assertEqual(len(fit), 9)
        self.assertEqual(
            {r["dimension"] for r in fit},
            {"coordination", "resource_organization", "operational_responsibility", "multi_objective_multiscale"},
        )
        self.assertTrue(all(r["reviewer_status"] == "unreviewed" for r in fit))

    def test_missing_raw_archive_graceful_audit_and_figures_exist(self) -> None:
        with TemporaryDirectory() as tmp:
            audit = run_sp08b.audit_sources(self.merged, Path(tmp))
            statuses = [r["disk_hash_check"] for r in audit]
            self.assertEqual(statuses.count("missing_on_disk"), 12)
            self.assertEqual(statuses.count("unarchived_expected_null"), 1)
        out = REPO / "outputs" / "sp08b"
        for stem in ("fig1_jiangping_timeline_lineage", "fig2_shengxi_zhoushi_profiles", "fig3_fit_and_contemporary_matrix"):
            self.assertTrue((out / f"{stem}.svg").exists(), f"Missing editable SVG {stem}.svg")
            self.assertTrue((out / f"{stem}.png").exists(), f"Missing PNG {stem}.png")
            svg_txt = (out / f"{stem}.svg").read_text(encoding="utf-8")
            self.assertIn("<text", svg_txt, f"SVG {stem}.svg should contain editable <text> nodes")


if __name__ == "__main__":
    unittest.main()
