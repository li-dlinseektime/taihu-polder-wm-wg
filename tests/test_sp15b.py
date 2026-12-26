import csv
import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LOCAL_INC_PACK = Path(r"E:\RISILIENCE RESEARCH desktop\SPAPER\SP15B_Incremental_Author_Verification_Pack")


class TestSP15BDeliverables(unittest.TestCase):
    def test_required_deliverables_exist(self):
        required = [
            REPO_ROOT / "docs/MANUSCRIPT_v4_EN.md",
            REPO_ROOT / "docs/SP-15B_MANUSCRIPT_REVISION_MAP.md",
            REPO_ROOT / "docs/SP-15B_SCIENTIFIC_AND_EDITORIAL_QC.md",
            REPO_ROOT / "docs/SP-15B_SUPPLEMENTARY_MATERIALS_v4.md",
            REPO_ROOT / "docs/SP-15B_INCREMENTAL_AUTHOR_VERIFICATION_GUIDE.md",
            REPO_ROOT / "outputs/sp15b/sp15b_figure_data_manifest.csv",
            REPO_ROOT / "outputs/sp15b/sp15b_incremental_verification_queue.csv",
            REPO_ROOT / "outputs/sp15b/figure_data/fig6_governance_configurations_v4.csv",
            REPO_ROOT / "outputs/sp15b/figures/sp15b_figure_contact_sheet.png",
        ]
        for p in required:
            self.assertTrue(p.exists(), f"Missing SP-15B deliverable: {p}")

    def test_all_10_v4_figures_and_7_supplementary_tables_exist(self):
        manifest_path = REPO_ROOT / "outputs/sp15b/sp15b_figure_data_manifest.csv"
        with manifest_path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 10, f"Expected 10 figures in manifest (7 main + 3 supp), got {len(rows)}")
        for r in rows:
            for col in ("svg_path", "pdf_path", "png_path"):
                fp = REPO_ROOT / r[col]
                self.assertTrue(fp.exists(), f"Missing figure artifact {r['figure_number']} ({col}): {fp}")
                self.assertGreater(fp.stat().st_size, 5000)

        supp_tables = [
            "Table_S1_source_catalog_v4.csv",
            "Table_S2_coding_rules_and_data_dictionary_v4.csv",
            "Table_S3_full_wm_wg_paired_relations_v4.csv",
            "Table_S4_outcome_evidence_inventory_v4.csv",
            "Table_S5_relation_row_figure_reconciliation_v4.csv",
            "Table_S6a_stations_1999_station_level_v4.csv",
            "Table_S6b_zhoushi_1989_1999_cost_electricity_v4.csv",
        ]
        for st in supp_tables:
            self.assertTrue((REPO_ROOT / "outputs/sp15b/supplementary" / st).exists(), f"Missing v4 supp table: {st}")

    def test_manuscript_v4_scientific_calibrations_and_citation_parity(self):
        txt = (REPO_ROOT / "docs/MANUSCRIPT_v4_EN.md").read_text(encoding="utf-8")
        lines = txt.splitlines()
        ref_idx = next(i for i, l in enumerate(lines) if l.strip() == "## References")
        body = "\n".join(lines[:ref_idx])
        refs = [l for l in lines[ref_idx + 1 :] if l.strip().startswith("- ")]

        # 1. Central argument & 1 WM + 5 WG framework
        self.assertIn("multi-tiered and task-differentiated governance configurations", body)
        for dim_token in ["WG-1", "WG-2", "WG-3", "WG-4", "WG-5"]:
            self.assertIn(dim_token, body)

        # 2. All 7 Research Lead scientific calibrations
        self.assertIn("without proving that annual contracting was the sole causal origin", body)
        self.assertIn("unstated in the text and are not assumed unchanged", body)
        self.assertIn("meaningful institutional-historical association rather than a proven causal ownership mechanism", body)
        self.assertIn("11.73 million CNY", body)
        self.assertIn("4.94 million CNY", body)
        self.assertEqual(re.findall(r"(?:1,?173\.34|493\.50)\s*(?:M|million)", body, flags=re.I), [])
        self.assertEqual(re.findall(r"2011[–-]2028", body), [])
        self.assertIn("uniform 1978/1979 basin-wide institutional breakpoint", body)
        self.assertIn("does not claim that any governance configuration has been proven to improve flood safety or water quality", body)

        # 3. Zero internal workflow tags
        self.assertEqual(re.findall(r"\[VERIFY\]|SP-\d+[A-Z]?|REL_D_\d+|EV_[A-Z0-9_]+", body), [])

        # 4. Exact 63 references, zero uncited
        self.assertEqual(len(refs), 63)
        for r in refs:
            m_yr = re.search(r"\((\d{4})\)", r)
            yr = m_yr.group(1) if m_yr else ""
            tok = re.split(r"[,.\[(]", r[2:].strip())[0].strip()
            if "Kingdom of the Netherlands" in r:
                tok = "Staatsblad"
            elif "State Council" in r:
                tok = "604"
            elif "Qingpu County" in r:
                tok = "Qingpu County Water Conservancy Gazetteer"
            elif "Qingpu Water" in r:
                tok = "Qingpu Water Conservancy Gazetteer"
            elif "Songjiang County" in r:
                tok = "Songjiang County Water Conservancy Gazetteer"
            elif "Shengpu Town" in r:
                tok = "Shengpu Town Gazetteer"
            elif "Xietang Town" in r:
                tok = "Xietang Town Gazetteer"
            elif "Shanghai Municipal" in r:
                tok = "Shanghai Municipal Water Authority"
            elif "Suzhou Industrial Park" in r:
                tok = "Suzhou Industrial Park"
            elif "Baihe Town" in r:
                tok = "Baihe Town People"
            elif "Wujiang District" in r:
                tok = "Wujiang"
            elif "Xibei Town" in r:
                tok = "Xibei"
            elif "Xiuzhou District" in r:
                tok = "Xiuzhou"
            self.assertIn(tok, body, f"Uncited reference token '{tok}' from: {r[:80]}")
            self.assertIn(yr, body, f"Missing year '{yr}' for reference: {r[:80]}")

    def test_incremental_verification_queue_signed_off_and_no_scans_in_repo(self):
        q_path = REPO_ROOT / "outputs/sp15b/sp15b_incremental_verification_queue.csv"
        with q_path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["pack_id"] for r in rows], ["NVPK_01", "NVPK_02", "NVPK_03", "NVPK_04", "NVPK_05"])
        for r in rows:
            self.assertEqual(r["verification_status"], "human_verified_complete")
            self.assertEqual(r["author_signoff_timestamp_utc"], "2026-12-26T09:41:41.449Z")

        # Zero copyrighted scan PNGs anywhere inside the Git repository
        self.assertEqual(list(REPO_ROOT.rglob("NVPK_*.png")), [])
        self.assertEqual(list(REPO_ROOT.rglob("VPK_*.png")), [])

    def test_local_incremental_workbench_if_present(self):
        if not LOCAL_INC_PACK.exists():
            self.skipTest("Local incremental verification directory is host-specific.")
        wb = LOCAL_INC_PACK / "INDEX_SP15B_INCREMENTAL_VERIFICATION.html"
        self.assertTrue(wb.exists())
        wb_html = wb.read_text(encoding="utf-8")
        refs = re.findall(r"src='(assets/[^']+)'", wb_html)
        self.assertEqual(len(refs), 13)
        for rel in refs:
            self.assertTrue((LOCAL_INC_PACK / rel).exists(), f"Broken local scan link: {rel}")
        checked = re.findall(r"value='([^']+)' checked", wb_html)
        self.assertEqual(checked, ["pending"] * 5)

    def test_frozen_baseline_unmodified(self):
        res = subprocess.run(
            [
                "git",
                "diff",
                "296aefdeed59c86c8a78fa8151414568baf7fa03",
                "--",
                "docs/MANUSCRIPT_v3.1_EN.md",
                "docs/MANUSCRIPT_v3_EN.md",
                "docs/MANUSCRIPT_v2_EN.md",
                "docs/SP-15A_SUPERVISOR_FEEDBACK_RESPONSE.md",
                "data/",
                "outputs/sp13c/",
                "outputs/sp14a/",
                "outputs/sp15a/",
            ],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", "Frozen manuscripts, data, or prior outputs were modified!")


if __name__ == "__main__":
    unittest.main()
