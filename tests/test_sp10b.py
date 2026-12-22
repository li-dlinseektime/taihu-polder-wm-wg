"""Automated verification suite for SP-10B system-scale quantitative tables, outcome v2, and feasibility verdicts."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "sp10b"))

import render_sp10b_charts  # noqa: E402
import run_sp10b  # noqa: E402

OUT_SP10B = REPO / "outputs" / "sp10b"
DOCS_DIR = REPO / "docs"


class TestSP10BSystemAndOutcomeFeasibility(unittest.TestCase):
    def test_qingpu_2000_table_arithmetic_closure_and_shangta_footnote(self) -> None:
        rows, check = run_sp10b.build_qingpu_2000_town_polders()
        self.assertEqual(len(rows), 21)
        for col in (
            "polder_count", "arable_area_ha", "lock_gates_count", "single_sluices_count",
            "revetment_length_km", "drainage_stations_count", "pump_units_count", "total_discharge_m3s",
        ):
            self.assertAlmostEqual(check["computed"][col], check["printed"][col], places=2, msg=f"Mismatch in {col}")

        # Footnote 1 exact check: 912.0 - 61.6 (Shangta) == 850.4 printed total
        self.assertAlmostEqual(check["computed"]["dike_length_km"] - 61.6, check["printed"]["dike_length_km"], places=1)

    def test_shanghai_shuilipian_existing_vs_planned_closure(self) -> None:
        rows, check = run_sp10b.build_shanghai_shuilipian_table()
        self.assertEqual(len(rows), 11)
        self.assertEqual(check["computed"]["existing_polder_count"], 302)
        self.assertEqual(check["computed"]["planned_polder_count"], 270)
        self.assertAlmostEqual(check["computed"]["existing_area_km2"], 1431.4, places=1)
        self.assertAlmostEqual(check["computed"]["planned_area_km2"], 1420.8, places=1)
        self.assertAlmostEqual(check["computed"]["existing_water_area_km2"], 71.7, places=1)
        self.assertAlmostEqual(check["computed"]["planned_water_area_km2"], 82.8, places=1)
        self.assertAlmostEqual(check["computed"]["planned_pump_discharge_m3s"], 2923.6, places=1)

    def test_system_inventory_and_comparability_non_splicing_rules(self) -> None:
        with (OUT_SP10B / "system_scale_evidence_inventory.csv").open("r", encoding="utf-8-sig") as f:
            sys_rows = list(csv.DictReader(f))
        with (OUT_SP10B / "scale_definition_comparability_table.csv").open("r", encoding="utf-8-sig") as f:
            comp_rows = list(csv.DictReader(f))
        self.assertEqual(len(sys_rows), 13)
        self.assertEqual(len(comp_rows), 6)
        for r in comp_rows:
            self.assertTrue(r["strictly_forbidden_splice"].strip())

    def test_outcome_evidence_inventory_v2_distinguishes_all_categories_and_zero_monitoring(self) -> None:
        with (OUT_SP10B / "outcome_evidence_inventory_v2.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 20)
        cats = [r["epistemic_category"] for r in rows]
        self.assertEqual(cats.count("engineering_capacity_or_target"), 5)
        self.assertEqual(cats.count("institutional_execution_record"), 5)
        self.assertEqual(cats.count("historical_reported_outcome"), 6)
        self.assertEqual(cats.count("monitoring_or_measured_data"), 0)
        self.assertEqual(cats.count("causal_effect"), 0)
        self.assertEqual(cats.count("missing_outcome_evidence"), 4)

        by_id = {r["outcome_v2_id"]: r for r in rows}
        self.assertIn("非汛期一般无人看守", by_id["OUT2_06"]["record_summary"])
        self.assertIn("4.21m", by_id["OUT2_13"]["record_summary"])
        self.assertIn("2025年12月", by_id["OUT2_17"]["record_summary"])

    def test_feasibility_verdicts_valid_and_charts_consistent(self) -> None:
        with (OUT_SP10B / "feasibility_verdicts.csv").open("r", encoding="utf-8-sig") as f:
            vrows = list(csv.DictReader(f))
        self.assertEqual(len(vrows), 4)
        vmap = {r["verdict_id"]: r["verdict_code"] for r in vrows}
        self.assertEqual(vmap, {"VERD_A": "GO", "VERD_B1": "LIMITED GO", "VERD_B2": "LIMITED GO", "VERD_B3": "STOP"})

        self.assertIn("Noto Sans CJK SC", render_sp10b_charts.FONT_FALLBACK_CHAIN[:2])
        for stem in ("fig_sp10b_system_scale_profiles", "fig_sp10b_outcome_v2_and_feasibility"):
            svg_p = OUT_SP10B / f"{stem}.svg"
            png_p = OUT_SP10B / f"{stem}.png"
            self.assertTrue(svg_p.exists() and svg_p.stat().st_size > 10000)
            self.assertTrue(png_p.exists() and png_p.stat().st_size > 10000)

        svg_a = (OUT_SP10B / "fig_sp10b_system_scale_profiles.svg").read_text(encoding="utf-8")
        for tok in ("2,195", "136", "145", "135", "127", "+15.5%", "137/304"):
            self.assertIn(tok, svg_a)

        svg_b = (OUT_SP10B / "fig_sp10b_outcome_v2_and_feasibility.svg").read_text(encoding="utf-8")
        for tok in ("总计 20 项", "实证库为 0", "LIMITED GO", "STOP"):
            self.assertIn(tok, svg_b)

    def test_privacy_and_zero_human_verified_in_sp10b_artifacts(self) -> None:
        scan_files = (
            list(OUT_SP10B.glob("*.csv"))
            + list(OUT_SP10B.glob("*.json"))
            + list((REPO / "scripts" / "sp10b").glob("*.py"))
            + [DOCS_DIR / "SP-10B_SYSTEM_OUTCOME_FEASIBILITY_REPORT.md"]
        )
        for p in scan_files:
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("drive.google.com", txt, f"Private cloud URL in {p}")
            if p.suffix in (".csv", ".json"):
                self.assertNotIn("human_verified", txt, f"Unauthorized human_verified in {p}")


if __name__ == "__main__":
    unittest.main()
