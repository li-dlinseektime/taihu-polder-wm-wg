"""Automated verification tests for SP-13B (Scientific Narrative Reconstruction & Manuscript v3)."""
from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


class TestSP13BDeliverables(unittest.TestCase):
    def test_required_docs_and_outputs_exist(self) -> None:
        required = [
            REPO_ROOT / "docs" / "MANUSCRIPT_v3_EN.md",
            REPO_ROOT / "docs" / "SP-13B_LITERATURE_CONTRIBUTION_MATRIX_v2.md",
            REPO_ROOT / "docs" / "SP-13B_REVIEW_RESPONSE_AND_REVISION_MAP.md",
            REPO_ROOT / "docs" / "SP-13B_SUPPLEMENTARY_MATERIALS_v3.md",
            REPO_ROOT / "docs" / "SP-13B_AUTHOR_VERIFICATION_PACKAGE.md",
            REPO_ROOT / "docs" / "SP-13B_WRITING_QUALITY_SELF_AUDIT.md",
            REPO_ROOT / "outputs" / "sp13b" / "sp13b_literature_contribution_matrix_v2.csv",
            REPO_ROOT / "outputs" / "sp13b" / "sp13b_correction_and_cpi_erratum.csv",
            REPO_ROOT / "outputs" / "sp13b" / "sp13b_summary.json",
            REPO_ROOT / "outputs" / "sp13b" / "author_verification_package" / "author_verification_items_v3.csv",
        ]
        for path in required:
            self.assertTrue(path.exists(), f"Missing required SP-13B deliverable: {path}")

    def test_five_core_papers_all_full_text_verified(self) -> None:
        rows = read_csv(REPO_ROOT / "outputs" / "sp13b" / "sp13b_literature_contribution_matrix_v2.csv")
        self.assertEqual(len(rows), 5)
        for r in rows:
            self.assertEqual(r["access_status"], "full_text_verified", f"Paper not full-text verified: {r['lit_id']}")
        dois = {r["lit_id"]: r["doi_or_url"] for r in rows}
        self.assertIn("10.15970/j.cnki.1005-8575.2012.04.022", dois["LIT_CORE_03"])
        self.assertIn("10.14167/j.zjss.2012.09.003", dois["LIT_CORE_04"])

    def test_manuscript_v3_clean_journal_prose_and_scientific_calibrations(self) -> None:
        txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v3_EN.md").read_text(encoding="utf-8")
        body, refs = txt.split("## References")

        # 1. Abstract length within 240–305 words
        abs_m = re.search(r"## Abstract\s+(.*?)\n\*\*Keywords:", body, re.S)
        self.assertIsNotNone(abs_m)
        abs_words = len(abs_m.group(1).split())
        self.assertGreaterEqual(abs_words, 240)
        self.assertLessEqual(abs_words, 305)

        # 2. Zero internal workflow codes / [VERIFY] tags in main body
        jargon_pattern = re.compile(
            r"\b(?:HG_0\d|CM_0\d|EV_H\d+|EV_08B\w*|OUT2_\d+|REL_D_\d+|REL_13A_\d+|M11_\w+|LAW_2011_604|SP-0\d[A-Z]?|SP-1\d[A-Z]?|Research Lead)\b|\[VERIFY[^\]]*\]"
        )
        self.assertEqual(jargon_pattern.findall(body), [], "Internal workflow jargon or [VERIFY] leaked into Manuscript v3 body")

        # 3. No CPI deflation in Manuscript v3 main text
        self.assertNotIn("CPI", body)
        self.assertNotIn("231.02", body)
        self.assertNotIn("205.62", body)

        # 4. Mandatory scientific calibrations present
        self.assertIn("6,175 km²", body)
        self.assertIn("5,643 km²", body)
        self.assertIn("4,444 km²", body)
        self.assertIn("2,106 km²", body)
        self.assertIn("33.2%", body)
        self.assertIn("1971", body)
        self.assertIn("huaduan baogan", body)
        self.assertIn("mixed reclamation", body.lower())
        self.assertIn("Qingbai Fu [2026] No. 15", body)
        self.assertIn("11,486", body)
        self.assertIn("Huaqiao", body)
        self.assertIn("Staatsblad", body)
        self.assertIn("517", body)
        self.assertIn("156", body)
        self.assertIn("guoying", body)
        self.assertIn("guoyou", body)
        self.assertIn("large-language-model", body.lower())
        self.assertIn("122 joint polders", body)
        self.assertIn("1,842 m³/s", body)
        self.assertNotIn("451 polders", body)
        self.assertIn("10.13928/j.cnki.wrdr.2022.09.014", refs)
        self.assertIn("dual-human coding", body.lower())

        # 5. Bibliographic upgrades verified & uncited Gao & Han (1999) removed
        self.assertNotIn("Gao, J., & Han, C.", refs)
        self.assertIn("September 1993", refs)
        self.assertIn("10.1038/nclimate1979", refs)
        self.assertIn("10.15970/j.cnki.1005-8575.2012.04.022", refs)
        self.assertIn("Cui, H., & Sun, J.", refs)
        self.assertIn("65–68", refs)
        self.assertIn("Baihe Town People's Government", refs)
        self.assertNotIn("[VERIFY", refs)

    def test_v3_figures_and_supplementary_tables_complete(self) -> None:
        fig_dir = REPO_ROOT / "outputs" / "sp13b" / "figures"
        expected_stems = [
            "fig1_study_area",
            "fig2_historical_evolution",
            "fig3_regional_transformation",
            "fig4_jiangping_event",
            "fig5_cross_case_profiles",
            "fig6_historical_wm_wg_synthesis",
            "fig7_contemporary_mechanisms",
            "fig8_baihe_nested_governance",
            "figs1_external_hydrodynamic_model",
        ]
        for stem in expected_stems:
            for ext in (".svg", ".pdf", ".png"):
                p = fig_dir / f"{stem}{ext}"
                self.assertTrue(p.exists() and p.stat().st_size > 5000, f"Missing/empty v3 figure: {p}")

        # Verify journal-ready Figs 5–8 SVGs contain editable text and zero internal codes
        for stem in ("fig5_cross_case_profiles", "fig6_historical_wm_wg_synthesis", "fig7_contemporary_mechanisms", "fig8_baihe_nested_governance"):
            svg_txt = (fig_dir / f"{stem}.svg").read_text(encoding="utf-8")
            self.assertIn("<text", svg_txt)
            for forbidden in ("HG_01", "CM_02", "OUT2_", "EV_H", "REL_13A_"):
                self.assertNotIn(forbidden, svg_txt, f"Internal ID {forbidden} leaked into {stem}.svg")

        supp_dir = REPO_ROOT / "outputs" / "sp13b" / "supplementary"
        for fname in (
            "Table_S1_source_catalog_v3.csv",
            "Table_S2_coding_rules_and_data_dictionary_v3.csv",
            "Table_S3_full_wm_wg_paired_relations_v3.csv",
            "Table_S4_outcome_evidence_inventory_v3.csv",
            "Table_S5_relation_row_figure_reconciliation_v3.csv",
            "Table_S6a_stations_1999_station_level_v3.csv",
            "Table_S6b_zhoushi_1989_1999_cost_electricity_v3.csv",
        ):
            self.assertTrue((supp_dir / fname).exists(), f"Missing supplementary table: {fname}")

    def test_honest_human_verification_and_cpi_erratum_logged(self) -> None:
        summary = json.loads((REPO_ROOT / "outputs" / "sp13b" / "sp13b_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["human_verified_count"], 0)
        self.assertEqual(summary["core_literature_full_text_verified"], 5)
        self.assertEqual(summary["v3_figures_count"], 9)

        corr = read_csv(REPO_ROOT / "outputs" / "sp13b" / "sp13b_correction_and_cpi_erratum.csv")
        ids = {r["corr_id"]: r for r in corr}
        self.assertIn("CORR_13B_01", ids)
        self.assertIn("231.02", ids["CORR_13B_01"]["v2_statement"])
        self.assertIn("205.62", ids["CORR_13B_01"]["verified_primary_fact"])

        pack = read_csv(REPO_ROOT / "outputs" / "sp13b" / "author_verification_package" / "author_verification_items_v3.csv")
        self.assertEqual(len(pack), 7)

    def test_frozen_manuscript_v2_unmodified(self) -> None:
        v2 = (REPO_ROOT / "docs" / "MANUSCRIPT_v2_EN.md").read_text(encoding="utf-8")
        self.assertIn("Version: Manuscript v2 (SP-11C Refined Academic Edition", v2)
        self.assertIn("HG_02", v2)


if __name__ == "__main__":
    unittest.main()
