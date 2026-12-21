"""Automated verification suite for SP-09A calibration fixes, figure data-binding, and deliverables."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "sp09a"))

import render_figures_sp09a  # noqa: E402
import run_sp09a  # noqa: E402

REV_DIR = REPO / "data" / "sp09a_revision"
OUT_SP09A = REPO / "outputs" / "sp09a"
DOCS_DIR = REPO / "docs"


class TestSP09ACalibrationAndDeliverables(unittest.TestCase):
    def test_sp09a_patched_dataset_validates_under_frozen_v02_schema(self) -> None:
        merged, patched = run_sp09a.load_patched_dataset()
        self.assertEqual(patched, {"LIN_08B_001", "LIN_08B_003"})

        lin3 = merged["lineage"]["LIN_08B_003"]
        self.assertEqual(lin3["time"]["start"], "1999")
        self.assertEqual(lin3["time"]["end"], "1999")
        self.assertEqual(lin3["time"]["kind"], "observation")
        self.assertEqual(lin3["evidence_ids"], ["EV_H11"])

        lin1 = merged["lineage"]["LIN_08B_001"]
        self.assertIn("工程共现", lin1["scope_note"])
        self.assertIn("非测绘", lin1["scope_note"])

    def test_fit_assessment_matrix_v2_splits_and_invariants(self) -> None:
        merged, _ = run_sp09a.load_patched_dataset()
        with (OUT_SP09A / "fit_assessment_matrix_v2.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))

        by_id = {r["assessment_id"]: r for r in rows}
        expected_ids = {
            "FIT_01", "FIT_02", "FIT_03A", "FIT_03B",
            "FIT_04A", "FIT_04B", "FIT_05", "FIT_06",
            "FIT_07", "FIT_08A", "FIT_08B", "FIT_08C", "FIT_09",
        }
        self.assertEqual(set(by_id), expected_ids)

        # No 'mixed' conflation remains; all judgements are researcher-specified & unreviewed
        for r in rows:
            self.assertIn(r["judgement"], {"supported", "indeterminate"})
            self.assertEqual(r["judgement_source"], "researcher_specified_id_validated")
            self.assertEqual(r["reviewer_status"], "unreviewed")
            rids = json.loads(r["relation_ids"])
            if r["judgement"] == "supported":
                for rid in rids:
                    self.assertNotEqual(
                        merged["relations"][rid]["link_status"],
                        "candidate",
                        f"Supported row {r['assessment_id']} must not cite candidate {rid}",
                    )

        # Specific SP-08C §3.1 checks
        self.assertEqual(json.loads(by_id["FIT_03A"]["relation_ids"]), ["REL_D_005"])
        self.assertEqual(json.loads(by_id["FIT_03B"]["relation_ids"]), ["REL_D_009"])
        self.assertEqual(json.loads(by_id["FIT_04A"]["relation_ids"]), ["REL_D_007", "REL_D_008"])
        self.assertEqual(by_id["FIT_04A"]["judgement"], "supported")
        self.assertEqual(json.loads(by_id["FIT_04B"]["relation_ids"]), ["REL_D_017"])
        self.assertEqual(by_id["FIT_04B"]["judgement"], "indeterminate")
        self.assertIn("B58", by_id["FIT_07"]["observed_arrangement"])
        self.assertIn("B329", by_id["FIT_07"]["observed_arrangement"])
        self.assertIn("宜", by_id["FIT_08A"]["observed_arrangement"])
        self.assertIn("应", by_id["FIT_08A"]["observed_arrangement"])
        self.assertEqual(by_id["FIT_08B"]["realization_status"], "planned")
        self.assertEqual(by_id["FIT_08C"]["judgement"], "indeterminate")

    def test_figures_v2_exist_editable_svg_and_data_consistent(self) -> None:
        # Linux CJK fallback check
        self.assertIn("Noto Sans CJK SC", render_figures_sp09a.FONT_FALLBACK_CHAIN[:2])
        self.assertIn("WenQuanYi Zen Hei", render_figures_sp09a.FONT_FALLBACK_CHAIN[:2])

        jp_m = json.loads((OUT_SP09A / "jiangping_metrics_derived.json").read_text(encoding="utf-8"))
        for stem in (
            "fig1_jiangping_timeline_lineage_v2",
            "fig2_shengxi_zhoushi_profiles_v2",
            "fig3_fit_and_contemporary_matrix_v2",
        ):
            svg_p = OUT_SP09A / f"{stem}.svg"
            png_p = OUT_SP09A / f"{stem}.png"
            self.assertTrue(svg_p.exists() and svg_p.stat().st_size > 10000, f"Missing/small {svg_p}")
            self.assertTrue(png_p.exists() and png_p.stat().st_size > 10000, f"Missing/small {png_p}")

        # Dynamic value consistency in Fig 1 SVG
        svg1 = (OUT_SP09A / "fig1_jiangping_timeline_lineage_v2.svg").read_text(encoding="utf-8")
        for expected_val in (
            f"{jp_m['area_total_ha']:.2f}",
            f"{jp_m['meiyu_rain_mm']:.1f}",
            f"{jp_m['design_rain_24h_mm']:.1f}",
            f"{jp_m['funding_total_10k_cny']:.1f}",
            f"{int(jp_m['qingkun_investment_gt_10k_cny'])}",
        ):
            self.assertIn(expected_val, svg1, f"Fig 1 SVG missing derived value {expected_val}")

        # Dynamic value consistency in Fig 2 SVG
        svg2 = (OUT_SP09A / "fig2_shengxi_zhoushi_profiles_v2.svg").read_text(encoding="utf-8")
        for expected_val in ("35.66", "744.6", "19.30", "25.00", "1259", "607", "528"):
            self.assertIn(expected_val, svg2, f"Fig 2 SVG missing derived value {expected_val}")

        # Row count consistency in Fig 3 SVG
        svg3 = (OUT_SP09A / "fig3_fit_and_contemporary_matrix_v2.svg").read_text(encoding="utf-8")
        self.assertIn("共13条", svg3)
        self.assertIn("FIT_04A", svg3)
        self.assertIn("FIT_04B", svg3)
        self.assertIn("FIT_08C", svg3)

    def test_manuscript_mapping_audit_and_changelog_complete(self) -> None:
        with (REV_DIR / "manuscript_1120_paragraph_map.csv").open("r", encoding="utf-8-sig") as f:
            pmap = list(csv.DictReader(f))
        self.assertGreaterEqual(len(pmap), 35)
        self.assertEqual(pmap[0]["orig_para_id"], "P1")
        self.assertEqual(pmap[-1]["orig_para_id"], "P99-P146")
        self.assertTrue(any(r["orig_para_id"] == "P37" and r["action"] == "delete" for r in pmap))

        with (REV_DIR / "early_history_claim_audit.csv").open("r", encoding="utf-8-sig") as f:
            aud = list(csv.DictReader(f))
        self.assertEqual(len(aud), 9)
        aud_txt = json.dumps(aud, ensure_ascii=False)
        for token in ("Luo et al. (2017)", "Chen & Cai (2024)", "Zheng (1987)", "Wang (2006)"):
            self.assertIn(token, aud_txt)

        with (REV_DIR / "change_log_sp09a.csv").open("r", encoding="utf-8-sig") as f:
            chg = list(csv.DictReader(f))
        self.assertEqual(len(chg), 8)

    def test_methods_and_results_en_v1_public_citations_and_epistemic_wording(self) -> None:
        md = (DOCS_DIR / "SP-09A_METHODS_AND_RESULTS_EN_v1.md").read_text(encoding="utf-8")
        for citation in (
            "Qingpu Water Conservancy Gazetteer",
            "Zhoushi Town Gazetteer",
            "Shengpu Town Gazetteer",
            "Xietang Town Gazetteer",
            "DB31 SW/Z 005",
            "Hu Shuiwu [2024] No. 130",
            "Xibei Zhengfa [2022] No. 5",
        ):
            self.assertIn(citation, md, f"Missing public citation {citation} in English draft")
        for calibrated_phrase in (
            "inundating the entire Jiangping area",
            "Farmland remained flooded for approximately one week",
            "researcher-specified assessments rather than algorithmically computed scores",
            "minimal effect",
            "indeterminate",
        ):
            self.assertIn(calibrated_phrase, md)

    def test_privacy_and_zero_human_verified_in_sp09a_artifacts(self) -> None:
        scan_files = (
            list(REV_DIR.glob("*"))
            + list(OUT_SP09A.glob("*.csv"))
            + list(OUT_SP09A.glob("*.json"))
            + list((REPO / "scripts" / "sp09a").glob("*.py"))
            + list(DOCS_DIR.glob("SP-09A_*.md"))
        )
        for p in scan_files:
            if not p.is_file():
                continue
            txt = p.read_text(encoding="utf-8")
            if p.suffix == ".py":
                self.assertNotIn("https://drive.google.com", txt, f"Private URL in {p}")
            else:
                self.assertNotIn("drive.google.com", txt, f"Private URL in {p}")
            if p.suffix in (".csv", ".json", ".jsonl"):
                self.assertNotIn("human_verified", txt, f"Unauthorized human_verified in {p}")


if __name__ == "__main__":
    unittest.main()
