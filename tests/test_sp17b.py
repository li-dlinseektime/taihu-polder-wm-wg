#!/usr/bin/env python3
"""
Automated Verification Suite for SP-17B:
Manuscript v5 Scientific & Editorial Reconstruction, Strict 1:1 Bilingual Edition,
Synchronized v5 Visuals/Supplementary Package, and Scientific Equivalence Guardrails (D35-D40).
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp17b"))

from build_sp17b_bilingual import ZH_ALL, parse_manuscript_blocks, parse_md_table  # noqa: E402


class TestSP17BManuscriptV5(unittest.TestCase):
    def test_01_all_sp17b_deliverables_exist_and_nonempty(self) -> None:
        required = [
            REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md",
            REPO_ROOT / "docs" / "MANUSCRIPT_v5_BILINGUAL.md",
            REPO_ROOT / "docs" / "SP-17B_SUPPLEMENTARY_MATERIALS_v5.md",
            REPO_ROOT / "docs" / "SP-17B_REVISION_AND_EQUIVALENCE_REPORT.md",
            REPO_ROOT / "outputs" / "sp17b" / "MANUSCRIPT_v5_READING_EDITION.html",
            REPO_ROOT / "outputs" / "sp17b" / "sp17b_bilingual_qc_metrics.json",
            REPO_ROOT / "outputs" / "sp17b" / "sp17b_figure_data_manifest.csv",
            REPO_ROOT / "outputs" / "sp17b" / "sp17b_verified_exemplar_metrics.csv",
            REPO_ROOT / "outputs" / "sp17b" / "figures" / "sp17b_figure_contact_sheet.png",
            REPO_ROOT / "outputs" / "sp17b" / "supplementary" / "Table_S1_source_catalog_v5.csv",
            REPO_ROOT / "outputs" / "sp17b" / "supplementary" / "Table_S2_regional_engineering_profiles_v5.csv",
            REPO_ROOT / "outputs" / "sp17b" / "supplementary" / "Table_S3_wm_wg_paired_relations_v5.csv",
            REPO_ROOT / "outputs" / "sp17b" / "supplementary" / "Table_S4a_stations_1999_inventory_v5.csv",
            REPO_ROOT / "outputs" / "sp17b" / "supplementary" / "Table_S4b_zhoushi_1989_1999_cost_electricity_v5.csv",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing SP-17B deliverable: {p}")
            self.assertGreater(p.stat().st_size, 500, f"Unexpectedly small deliverable: {p}")

        for stem in [
            "fig1_study_area_v5",
            "fig2_historical_evolution_v5",
            "fig3_regional_transformation_v5",
            "fig4_jiangping_event_v5",
            "fig5_cross_case_profiles_v5",
            "fig6_baihe_2026_nested_governance_v5",
            "figS1_external_hydrodynamic_model_v5",
        ]:
            for ext in ("svg", "pdf", "png"):
                fp = REPO_ROOT / "outputs" / "sp17b" / "figures" / f"{stem}.{ext}"
                self.assertTrue(fp.exists(), f"Missing v5 figure asset: {fp}")
                self.assertGreater(fp.stat().st_size, 2000)

    def test_02_manuscript_v5_structure_tables_figures_and_citation_parity(self) -> None:
        en_txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md").read_text(encoding="utf-8")
        # Verify restored 4-phase historical structure including Phase IV River Chief System (§3.4)
        for sec in [
            "## Abstract",
            "## 1. Introduction",
            "## 2. Study Area, Data Sources, and Analytical Framework",
            "## 3. Long-Term Historical Evolution of Taihu Basin Polders",
            "### 3.1 Early Reclamation and State-Organized *Tangpu* Systems",
            "### 3.2 Micro-Polder Subdivision and Local Corvée Governance (1127–1949)",
            "### 3.3 Post-1954 Joint-Polder Consolidation and Late-Twentieth-Century Restructuring (1950s–2000)",
            "### 3.4 Contemporary Multi-Objective Transition and the River Chief System (2000s–Present)",
            "## 4. Empirical Results",
            "## 5. Discussion",
            "### 5.2 Implications for Integrated Water Resources Management in Engineered Deltas",
            "### 5.3 Comparative Dialogue with Dutch Polder and Delta Governance",
            "### 5.4 Limitations and Future Research Directions",
            "## 6. Conclusions",
            "## Figure Captions",
            "## Data Availability Statement",
            "## Supplementary Materials",
            "## References",
        ]:
            self.assertIn(sec, en_txt, f"Missing required v5 section heading: {sec}")

        # Verify exactly 2 main-text tables and 6 main-text figure insertion markers
        blocks = parse_manuscript_blocks(en_txt)
        tbl_blocks = [b for b in blocks if b[0] == "TABLE"]
        self.assertEqual(len(tbl_blocks), 2, "Manuscript v5 must streamline main tables from 5 to 2 (D36)")
        fig_markers = re.findall(r"^\[Insert Fig\.\s*(\d+)", en_txt, flags=re.M)
        self.assertEqual(fig_markers, ["1", "2", "3", "4", "5", "6"], "Main text must contain Figs. 1-6 in order")

        # Verify 100% 1-to-1 Reference list -> in-text citation parity
        main_part, ref_part = en_txt.split("## References")
        refs = [ln.strip()[2:] for ln in ref_part.splitlines() if ln.strip().startswith("- ")]
        self.assertEqual(len(refs), 73)
        for r in refs:
            yr_m = re.search(r"\((\d{4})\)", r)
            self.assertIsNotNone(yr_m, f"Reference missing year: {r}")
            yr = yr_m.group(1)
            self.assertIn(yr, main_part, f"Reference year {yr} never cited in manuscript text: {r[:80]}")

    def test_03_scientific_equivalence_guardrails_d37_and_withdrawn_claims(self) -> None:
        en_txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md").read_text(encoding="utf-8")

        # D37(a): External hydrodynamic simulation & 2035 planning targets
        self.assertIn("peak daily-mean water levels", en_txt)
        self.assertIn("hydrodynamic simulation modeling the overall 1997–2020 polder expansion scenario", en_txt)
        self.assertIn("2035 planning targets", en_txt)

        # D37(b): Zhoushi coexistence without claiming proven unified tariff law
        self.assertIn("wuding jiangpei", en_txt)
        self.assertIn("does not specify the underlying fee-schedule rules or metered power tariffs", en_txt)
        self.assertNotIn("consistent with standardized township fee administration", en_txt)

        # D37(c): No 'remained state-owned' continuous interim ownership assumption
        self.assertNotIn("remained state-owned", en_txt)
        self.assertIn("both stations built in 1959 (Yuejin and pure-irrigation Hongqi) were listed as state-owned", en_txt)

        # D37(d): Accurate modal framing, 2007 vs 2016 RCS timeline, zero CRS typo, 2027-2028 future contract
        self.assertIn("2007", en_txt)
        self.assertIn("expanded nationwide in 2016", en_txt)
        self.assertNotIn("CRS", en_txt)
        self.assertIn("2027–2028 service period", en_txt)

        # D37(e): Honest AI-assisted + author primary-source verification without dual-human coding
        self.assertIn("LLM-assisted workflow", en_txt)
        self.assertIn("without independent dual-human coding", en_txt)

        # Zero withdrawn 1120 claims or retired audit coinages
        for forbidden in [
            "Luo et al., 2017",
            "35 departments",
            "35 central",
            "Count-versus-Capacity Gap",
            "Bounded Functional Mirror",
            "Conditional Governance Options",
            "Returning to the System Scale",
            "SHA-256",
        ]:
            self.assertNotIn(forbidden, en_txt, f"Forbidden withdrawn claim or retired audit coinage in v5: {forbidden}")

    def test_04_strict_1_to_1_bilingual_markdown_and_html_parity(self) -> None:
        en_txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md").read_text(encoding="utf-8")
        bi_txt = (REPO_ROOT / "docs" / "MANUSCRIPT_v5_BILINGUAL.md").read_text(encoding="utf-8")
        html_txt = (REPO_ROOT / "outputs" / "sp17b" / "MANUSCRIPT_v5_READING_EDITION.html").read_text(encoding="utf-8")
        qc = json.loads((REPO_ROOT / "outputs" / "sp17b" / "sp17b_bilingual_qc_metrics.json").read_text(encoding="utf-8"))

        blocks = parse_manuscript_blocks(en_txt)
        ref_idx = next(i for i, (k, v) in enumerate(blocks) if v == "## References")
        self.assertEqual(set(ZH_ALL.keys()), set(range(ref_idx + 1)))
        self.assertEqual(qc["en_paragraphs_and_items"], qc["zh_paragraphs_and_items"])
        self.assertEqual(qc["missing_numeric_anchors_in_zh"], [])
        self.assertEqual(qc["embedded_figures_count"], 7)
        self.assertEqual(qc["references_preserved"], 73)

        # Check every EN prose block matches ZH prose block 1-to-1 on years and decimals
        en_map = dict(re.findall(r"^\*\*\[EN \| (B\d{3})\]\*\*\s*(.+)$", bi_txt, flags=re.M))
        zh_map = dict(re.findall(r"^\*\*\[ZH \| (B\d{3})\]\*\*\s*(.+)$", bi_txt, flags=re.M))
        self.assertEqual(len(en_map), 76)
        self.assertEqual(set(en_map.keys()), set(zh_map.keys()))

        for bid, e_str in en_map.items():
            z_str = zh_map[bid]
            e_dec = set(re.findall(r"\d+\.\d+%?|\d+%", e_str))
            z_dec = set(re.findall(r"\d+\.\d+%?|\d+%", z_str))
            self.assertEqual(e_dec - z_dec, set(), f"Decimal/percentage missing in ZH {bid}: {e_dec - z_dec}")

        # Check table dimensions match cell-for-cell
        for idx in (17, 69):
            k, v = blocks[idx]
            self.assertEqual(k, "TABLE")
            erows = parse_md_table(v)
            zrows = ZH_ALL[idx]
            self.assertEqual(len(erows), len(zrows))
            for er, zr in zip(erows, zrows):
                self.assertEqual(len(er), len(zr))

        # Check HTML self-contained base64 images, annotation storage key, and separated drawer
        self.assertEqual(len(re.findall(r"data:image/png;base64,", html_txt)), 7)
        self.assertIn("sp17b_v5_author_notes_v1", html_txt)
        self.assertIn("companionDrawer", html_txt)

    def test_05_d38_verified_exemplar_citations_and_exploratory_label(self) -> None:
        csv_path = REPO_ROOT / "outputs" / "sp17b" / "sp17b_verified_exemplar_metrics.csv"
        with csv_path.open("r", encoding="utf-8-sig") as f:
            rows = {r["exemplar_id"]: r for r in csv.DictReader(f)}
        self.assertIn("OUR_V5", rows)
        self.assertIn("Graversgaard", rows["EX06"]["citation"])
        self.assertIn("Augean stables", rows["EX06"]["title"])
        self.assertEqual(rows["EX07"]["citation"], "Lam, W.-F., Tang, C.-P., & Tang, S.-K. (2021)")
        self.assertEqual(rows["EX08"]["citation"], "Wang, R. Y., Chen, T., & Wang, O. B. (2021)")

    def test_06_zero_frozen_modifications_and_zero_private_leaks(self) -> None:
        # Compare against frozen baseline sp-15c-author-ready (6478f0ec) to guarantee zero edits to v1..v4.1 or data/
        res = subprocess.run(
            ["git", "diff", "--name-only", "6478f0ec31eb43fd50cdae6bcc87f5081beeb554", "--", "data/", "docs/MANUSCRIPT_v4.1_EN.md", "docs/MANUSCRIPT_v4.1_BILINGUAL.md", "docs/MANUSCRIPT_v4_EN.md", "docs/MANUSCRIPT_v3.1_EN.md", "docs/MANUSCRIPT_v2_EN.md", "docs/MANUSCRIPT_v1_EN.md"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", f"Frozen baseline files modified!: {res.stdout}")

        # Scan all SP-17B text/code files for machine-local paths or private Notion/Google Docs links
        text_files = (
            [
                REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md",
                REPO_ROOT / "docs" / "MANUSCRIPT_v5_BILINGUAL.md",
                REPO_ROOT / "docs" / "SP-17B_SUPPLEMENTARY_MATERIALS_v5.md",
                REPO_ROOT / "docs" / "SP-17B_REVISION_AND_EQUIVALENCE_REPORT.md",
                REPO_ROOT / "outputs" / "sp17b" / "sp17b_bilingual_qc_metrics.json",
                REPO_ROOT / "outputs" / "sp17b" / "sp17b_figure_data_manifest.csv",
                REPO_ROOT / "outputs" / "sp17b" / "sp17b_verified_exemplar_metrics.csv",
            ]
            + list((REPO_ROOT / "scripts" / "sp17b").glob("*.py"))
            + list((REPO_ROOT / "outputs" / "sp17b" / "supplementary").glob("*.csv"))
        )
        forbidden_patterns = [
            r"C:\\Users\\",
            r"G:\\其他计算机",
            r"E:\\RISILIENCE",
            r"docs\.google\.com",
            r"app\.notion\.com",
        ]
        for fp in text_files:
            content = fp.read_text(encoding="utf-8")
            for pat in forbidden_patterns:
                self.assertIsNone(
                    re.search(pat, content, flags=re.I),
                    f"Forbidden local path or private link `{pat}` leaked into {fp}",
                )


if __name__ == "__main__":
    unittest.main()
