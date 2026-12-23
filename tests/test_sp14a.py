import json
import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LOCAL_WORKBENCH_DIR = Path(r"E:\RISILIENCE RESEARCH desktop\SPAPER\SP14A_Author_Verification_Workbench")


class TestSP14ADeliverables(unittest.TestCase):
    def test_required_repo_files_exist(self):
        required = [
            REPO_ROOT / "docs/MANUSCRIPT_v3.1_EN.md",
            REPO_ROOT / "docs/MANUSCRIPT_v3.1_BILINGUAL.md",
            REPO_ROOT / "docs/SP-14A_CHINESE_READING_GUIDE.md",
            REPO_ROOT / "docs/SP-14A_QUALITY_CONTROL_REPORT.md",
            REPO_ROOT / "outputs/sp14a/MANUSCRIPT_v3.1_READING_EDITION.html",
            REPO_ROOT / "outputs/sp14a/sp14a_qc_metrics.json",
            REPO_ROOT / "scripts/sp14a/build_sp14a_deliverables.py",
            REPO_ROOT / "scripts/sp14a/zh_translations_part1.py",
            REPO_ROOT / "scripts/sp14a/zh_translations_part2.py",
        ]
        for path in required:
            self.assertTrue(path.exists(), f"Missing required SP-14A file: {path}")

    def test_qc_metrics_and_parity(self):
        qc = json.loads((REPO_ROOT / "outputs/sp14a/sp14a_qc_metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(qc["stage"], "SP-14A")
        self.assertEqual(qc["baseline_sha"], "fb0bf3b87d83a8d771933268bd38d033f72c4202")
        bi = qc["bilingual_qc"]
        self.assertEqual(bi["total_source_blocks"], 228)
        self.assertEqual(bi["pre_ref_blocks_translated"], 165)
        self.assertEqual(bi["en_paragraphs_and_items"], bi["zh_paragraphs_and_items"])
        self.assertEqual(bi["en_paragraphs_and_items"], 122)
        self.assertEqual(len(bi["tables_checked"]), 5)
        self.assertEqual(len(bi["embedded_figures"]), 9)
        self.assertEqual(bi["references_preserved"], 63)

    def test_bilingual_markdown_preserves_en_verbatim_and_numbers(self):
        en_text = (REPO_ROOT / "docs/MANUSCRIPT_v3.1_EN.md").read_text(encoding="utf-8")
        bi_text = (REPO_ROOT / "docs/MANUSCRIPT_v3.1_BILINGUAL.md").read_text(encoding="utf-8")

        # Every non-table, non-fence English content line must appear verbatim in bilingual MD
        for line in en_text.splitlines():
            s = line.strip()
            if not s or s.startswith("---") or s.startswith("|") or s == "```":
                continue
            self.assertIn(s, bi_text, f"English line missing from bilingual MD: {s[:80]}")

        # Every English table cell must appear verbatim
        for line in en_text.splitlines():
            s = line.strip()
            if s.startswith("|") and set(s.replace("|", "").replace("-", "").replace(":", "").strip()):
                for cell in [c.strip() for c in s.strip("|").split("|")]:
                    if cell:
                        self.assertIn(cell, bi_text, f"English table cell missing: {cell[:60]}")

        # Key numerical tokens preserved
        for tok in ["746.93", "744.6", "356,600", "140", "422", "33.2%", "6,175", "5,643", "4,444", "11,204", "180.2"]:
            self.assertIn(tok, bi_text, f"Key numerical token missing: {tok}")

    def test_reading_edition_html_has_all_9_embedded_figures(self):
        html = (REPO_ROOT / "outputs/sp14a/MANUSCRIPT_v3.1_READING_EDITION.html").read_text(encoding="utf-8")
        b64_imgs = re.findall(r"data:image/png;base64,", html)
        self.assertEqual(len(b64_imgs), 9, f"Expected 9 embedded SP-13C figures, found {len(b64_imgs)}")
        for fig_label in ["Fig. 1", "Fig. 2", "Fig. 3", "Fig. 4", "Fig. 5", "Fig. 6", "Fig. 7", "Fig. 8", "Fig. S1"]:
            self.assertIn(fig_label, html)

    def test_reading_guide_covers_all_eight_sections(self):
        guide = (REPO_ROOT / "docs/SP-14A_CHINESE_READING_GUIDE.md").read_text(encoding="utf-8")
        for marker in ["## 一、", "## 二、", "## 三、", "## 四、", "## 五、", "## 六、", "## 七、", "## 八、"]:
            self.assertIn(marker, guide, f"Missing reading guide section: {marker}")

    def test_no_copyrighted_scans_in_repo(self):
        scan_files = list(REPO_ROOT.rglob("VPK_*.png"))
        self.assertEqual(scan_files, [], f"Copyrighted scan PNGs must not exist inside Git repo: {scan_files}")

    def test_frozen_manuscript_unmodified_against_baseline(self):
        res = subprocess.run(
            ["git", "diff", "fb0bf3b87d83a8d771933268bd38d033f72c4202", "--", "docs/MANUSCRIPT_v3.1_EN.md", "data/"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.stdout.strip(), "", "Frozen MANUSCRIPT_v3.1_EN.md or data/ was modified!")

    def test_local_stable_workbench_if_present(self):
        if not LOCAL_WORKBENCH_DIR.exists():
            self.skipTest("Local author workbench directory is host-specific and absent in CI.")
        wb_html_path = LOCAL_WORKBENCH_DIR / "INDEX_AUTHOR_VERIFICATION_WORKBENCH.html"
        self.assertTrue(wb_html_path.exists())
        self.assertTrue((LOCAL_WORKBENCH_DIR / "MANUSCRIPT_v3.1_READING_EDITION.html").exists())
        self.assertTrue((LOCAL_WORKBENCH_DIR / "SP14A_CHINESE_READING_GUIDE.html").exists())

        wb_html = wb_html_path.read_text(encoding="utf-8")
        img_refs = re.findall(r"src='(assets/[^']+)'", wb_html)
        self.assertEqual(len(img_refs), 12)
        for rel in img_refs:
            self.assertTrue((LOCAL_WORKBENCH_DIR / rel).exists(), f"Broken local workbench image ref: {rel}")

        # Ensure zero auto-approved radio buttons (all 7 default to pending)
        checked_vals = re.findall(r'value=["\']([^"\']+)["\'][^>]*checked', wb_html)
        self.assertEqual(checked_vals, ["pending"] * 7, f"Expected 7 pending defaults, got {checked_vals}")
        for fn in ["exportJSON", "exportCSV", "saveState", "loadState", "resetAll"]:
            self.assertIn(f"function {fn}", wb_html)


if __name__ == "__main__":
    unittest.main()
