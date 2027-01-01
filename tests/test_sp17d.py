"""Automated verification tests for SP-17D (Manuscript v5.1 Targeted Revision)."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestSP17DDeliverables(unittest.TestCase):
    def test_required_deliverables_exist(self) -> None:
        required = [
            "docs/MANUSCRIPT_v5.1_EN.md",
            "docs/MANUSCRIPT_v5.1_BILINGUAL.md",
            "docs/SP-17D_SUPPLEMENTARY_MATERIALS_v5_1.md",
            "docs/SP-17D_TARGETED_REVISION_REPORT.md",
            "outputs/sp17d/MANUSCRIPT_v5.1_READING_EDITION.html",
            "outputs/sp17d/sp17d_bilingual_qc_metrics.json",
            "outputs/sp17d/sp17d_figure_data_manifest.csv",
            "outputs/sp17d/SP-17D_AUTHOR_31_NOTES_DISPOSITION.csv",
            "outputs/sp17d/SP-17D_SP17C_34_ISSUES_DISPOSITION.csv",
            "outputs/sp17d/figures/sp17d_figure_contact_sheet.png",
            "outputs/sp17d/supplementary/Table_S1_source_catalog_v5_1.csv",
            "outputs/sp17d/supplementary/Table_S2_regional_engineering_profiles_v5_1.csv",
            "outputs/sp17d/supplementary/Table_S3_wm_wg_paired_relations_v5_1.csv",
            "outputs/sp17d/supplementary/Table_S4a_stations_1999_inventory_v5_1.csv",
            "outputs/sp17d/supplementary/Table_S4b_zhoushi_1989_1999_cost_electricity_v5_1.csv",
        ]
        for rel in required:
            p = REPO_ROOT / rel
            self.assertTrue(p.exists(), f"Missing SP-17D deliverable: {rel}")
            self.assertGreater(p.stat().st_size, 100, f"Empty SP-17D deliverable: {rel}")

        for stem in [
            "fig1_study_area_v5_1",
            "fig2_historical_evolution_v5_1",
            "fig3_regional_transformation_v5_1",
            "fig4_jiangping_event_v5_1",
            "fig5_cross_case_profiles_v5_1",
            "fig6_baihe_2026_nested_governance_v5_1",
            "figS1_external_hydrodynamic_model_v5_1",
        ]:
            for ext in ("svg", "pdf", "png"):
                fp = REPO_ROOT / "outputs" / "sp17d" / "figures" / f"{stem}.{ext}"
                self.assertTrue(fp.exists(), f"Missing figure output: {fp}")
                self.assertGreater(fp.stat().st_size, 1000)

    def test_dispositions_cover_all_31_author_notes_and_34_sp17c_issues(self) -> None:
        with (REPO_ROOT / "outputs" / "sp17d" / "SP-17D_AUTHOR_31_NOTES_DISPOSITION.csv").open(
            "r", encoding="utf-8-sig", newline=""
        ) as fh:
            auth_rows = list(csv.DictReader(fh))
        self.assertEqual(len(auth_rows), 31)
        expected_auth_ids = {
            "B010", "B020", "B022", "B023", "B025", "B029", "B034", "B037", "B038",
            "B043", "B044", "B048", "B050", "B052", "B056", "B060", "B061", "B062",
            "B064", "B065", "B067", "B069", "B070", "B072", "B073", "B078", "B079",
            "B080", "B093", "B096", "B101",
        }
        self.assertEqual({r["v5_block_id"] for r in auth_rows}, expected_auth_ids)

        with (REPO_ROOT / "outputs" / "sp17d" / "SP-17D_SP17C_34_ISSUES_DISPOSITION.csv").open(
            "r", encoding="utf-8-sig", newline=""
        ) as fh:
            sp17c_rows = list(csv.DictReader(fh))
        self.assertEqual(len(sp17c_rows), 34)
        expected_sp17c = (
            {f"M{i:02d}" for i in range(1, 18)}
            | {f"R{i:02d}" for i in range(1, 15)}
            | {"O01", "O02", "O03"}
        )
        self.assertEqual({r["issue_id"] for r in sp17c_rows}, expected_sp17c)

    def test_scientific_calibrations_in_manuscript_v5_1(self) -> None:
        en = (REPO_ROOT / "docs" / "MANUSCRIPT_v5.1_EN.md").read_text(encoding="utf-8")
        v5 = (REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md").read_text(encoding="utf-8")

        # Net length maintained or moderately trimmed relative to v5
        v5_body_words = len(v5.split("## Figure Captions")[0].split())
        v51_body_words = len(en.split("## Figure Captions")[0].split())
        self.assertLessEqual(v51_body_words, v5_body_words)
        self.assertGreater(v51_body_words, 8500)

        # M01: 1069 in §3.1, 1175 Yongtian Si in §3.2 (not §3.1)
        sec31 = en.split("### 3.1")[1].split("### 3.2")[0]
        sec32 = en.split("### 3.2")[1].split("### 3.3")[0]
        self.assertIn("1069", sec31)
        self.assertNotIn("Yongtian Si", sec31)
        self.assertIn("1175", sec32)
        self.assertIn("Yongtian Si", sec32)

        # M02, M03, M04, M05, M06
        self.assertNotIn("Across every phase", en)
        self.assertNotIn("representative eastern-basin joint polders", en)
        self.assertIn("selected joint polders in the eastern Taihu plain", en)
        self.assertIn("below flood-season river stages", en)
        self.assertIn("waterlogging-drainage standards", en)
        self.assertIn("49.93% municipal, 30.00% district, 20.07% town", en)
        self.assertIn("2.7 km of bank protection added in 2001", en)

        # M08, B061, B062, B064
        self.assertNotIn("closed construction budgets", en)
        self.assertNotIn("zhibiao daozhan", en)
        self.assertNotIn("wuding jiangpei", en)
        self.assertNotIn("(*gong*)", en)
        self.assertIn("administrative cost-accounting conventions rather than irregular bookkeeping", en)

        # M09, M10, M11, M12, M13, M15, M16
        self.assertIn("State Council administrative regulation", en)
        self.assertIn("prior consent", en)
        self.assertIn("parallel secondary polders", en)
        self.assertIn("exercises direct dispatch when necessary", en)
        self.assertIn("17,420 m³/s (84%) of the basin's 20,664 m³/s", en)
        self.assertIn("1,275 annual water-law enforcement patrols", en)
        self.assertIn("non-drainage periods under safe water-level conditions", en)
        self.assertIn("8 Shengpu polder facilities, 2 flood-drainage pumping stations, and 23 water-environment facilities", en)
        self.assertIn("co-finances major primary dike-reinforcement projects jointly with regional water authorities", en)
        self.assertEqual(en.count("independent dual-human coding was not conducted"), 1)

        # B080 concrete RCS mechanism & B096 trimmed conclusion
        self.assertNotIn("institutional coordination interface", en)
        self.assertIn("the same perimeter sluices and pumps regulate both storm flood defense and everyday river–polder water circulation", en)
        sec6 = en.split("## 6. Conclusions")[1].split("## Figure Captions")[0]
        self.assertNotIn("single-station cost ledgers", sec6)

    def test_bilingual_1to1_equivalence_and_chinese_proper_names(self) -> None:
        metrics = json.loads((REPO_ROOT / "outputs" / "sp17d" / "sp17d_bilingual_qc_metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(metrics["en_paragraphs_and_items"], metrics["zh_paragraphs_and_items"])
        self.assertEqual(metrics["embedded_figures_count"], 7)
        self.assertEqual(metrics["missing_numeric_anchors_in_zh"], [])

        bi = (REPO_ROOT / "docs" / "MANUSCRIPT_v5.1_BILINGUAL.md").read_text(encoding="utf-8")
        self.assertIn("吴巷", bi)
        self.assertNotIn("五巷", bi)
        self.assertIn("溇滩圩", bi)
        self.assertNotIn("浪滩圩", bi)
        self.assertIn("尚未形成完整防线", bi)
        self.assertNotIn("合龙", bi)
        self.assertIn("未开展独立双人编码", bi)
        self.assertNotIn("盲编", bi)

        html_text = (REPO_ROOT / "outputs" / "sp17d" / "MANUSCRIPT_v5.1_READING_EDITION.html").read_text(encoding="utf-8")
        self.assertIn("sp17d_v5_1_author_notes_v1", html_text)
        self.assertEqual(len(re.findall(r"data:image/png;base64,", html_text)), 7)

    def test_no_private_leaks_and_frozen_files_untouched(self) -> None:
        for rel in [
            "docs/MANUSCRIPT_v5.1_EN.md",
            "docs/MANUSCRIPT_v5.1_BILINGUAL.md",
            "docs/SP-17D_SUPPLEMENTARY_MATERIALS_v5_1.md",
            "docs/SP-17D_TARGETED_REVISION_REPORT.md",
            "scripts/sp17d/build_sp17d_figures_and_supp.py",
            "scripts/sp17d/build_sp17d_bilingual.py",
            "scripts/sp17d/build_sp17d_dispositions_and_report.py",
        ]:
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("C:\\Users\\", txt)
            self.assertNotIn("E:\\RISILIENCE", txt)
            self.assertNotIn("G:\\其他计算机", txt)
            self.assertNotIn("app.notion.com", txt)

        res = subprocess.run(
            [
                "git", "diff", "fac731dc21cebe961d0f2bdc1bcfa9ad8880b006", "--",
                "docs/MANUSCRIPT_v5_EN.md",
                "docs/MANUSCRIPT_v5_BILINGUAL.md",
                "docs/MANUSCRIPT_v4.1_EN.md",
                "docs/SP-17C_INDEPENDENT_SCIENTIFIC_AND_WRITING_AUDIT.md",
                "docs/SP-17C_AUDIT_ISSUES.csv",
                "data/",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", f"Frozen baseline files modified: {res.stdout}")


if __name__ == "__main__":
    unittest.main()
