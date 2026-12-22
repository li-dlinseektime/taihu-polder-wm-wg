"""Automated verification suite for SP-10A long-term historical evidence, source catalog, profiles, and figure."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "sp10a"))

import render_sp10a_evolution  # noqa: E402
import run_sp10a  # noqa: E402

OUT_SP10A = REPO / "outputs" / "sp10a"
DOCS_DIR = REPO / "docs"


class TestSP10AHistoricalSynthesis(unittest.TestCase):
    def test_source_catalog_strict_verification_tiers_and_rejected_citations(self) -> None:
        with (OUT_SP10A / "historical_source_catalog.csv").open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 23)
        by_id = {r["hsrc_id"]: r for r in rows}

        # Every source has a valid epistemic status; primary inspected sources carry verified SHA-256
        for r in rows:
            self.assertIn(r["verification_status"], run_sp10a.ALLOWED_SOURCE_STATUS)
            if r["verification_status"] == "primary_source_inspected":
                self.assertEqual(len(r["sha256_if_local_archive"]), 64, f"Missing SHA-256 for {r['hsrc_id']}")

        # Rejected inapplicable 1120 citations explicitly quarantined
        self.assertEqual(by_id["HSRC_21"]["verification_status"], "rejected_inapplicable_citation")
        self.assertIn("northwestern frontiers", by_id["HSRC_21"]["bibliographic_entry"])
        self.assertEqual(by_id["HSRC_22"]["verification_status"], "rejected_inapplicable_citation")
        self.assertIn("Dongting Lake", by_id["HSRC_22"]["bibliographic_entry"])

        # Unverified leads explicitly quarantined (not passed off as inspected)
        self.assertEqual(by_id["HSRC_19"]["verification_status"], "unverified_lead_not_retrieved")
        self.assertEqual(by_id["HSRC_20"]["verification_status"], "unverified_lead_not_retrieved")

    def test_historical_claims_audit_v2_and_changelog_consistency(self) -> None:
        with (OUT_SP10A / "historical_claims_audit_v2.csv").open("r", encoding="utf-8-sig") as f:
            claims = list(csv.DictReader(f))
        with (OUT_SP10A / "historical_claim_changelog.csv").open("r", encoding="utf-8-sig") as f:
            chg = list(csv.DictReader(f))
        self.assertEqual(len(claims), 14)
        self.assertEqual(len(chg), 14)

        by_id = {r["hclaim_id"]: r for r in claims}
        self.assertEqual(by_id["HCLM_01"]["audit_verdict"], "withdraw_and_replace")
        self.assertEqual(by_id["HCLM_02"]["audit_verdict"], "withdraw_and_replace")
        self.assertEqual(by_id["HCLM_04"]["audit_verdict"], "downgrade_and_reframe")
        self.assertEqual(by_id["HCLM_06"]["audit_verdict"], "withdraw_and_replace")
        self.assertEqual(by_id["HCLM_10"]["audit_verdict"], "withdraw_and_replace")

    def test_wm_wg_profiles_exclude_rejected_or_unverified_sources(self) -> None:
        with (OUT_SP10A / "historical_source_catalog.csv").open("r", encoding="utf-8-sig") as f:
            cat = {r["hsrc_id"]: r["verification_status"] for r in csv.DictReader(f)}
        with (OUT_SP10A / "historical_wm_wg_profiles.csv").open("r", encoding="utf-8-sig") as f:
            profs = list(csv.DictReader(f))
        self.assertEqual(len(profs), 5)
        for p in profs:
            for sid in json.loads(p["verified_hsrc_ids"]):
                self.assertIn(
                    cat[sid],
                    {"primary_source_inspected", "verified_secondary_scholarship"},
                    f"Profile {p['profile_id']} must not rely on unverified/rejected source {sid}",
                )

    def test_quantitative_records_preserve_raw_units_and_verified_sources(self) -> None:
        with (OUT_SP10A / "historical_quantitative_records.csv").open("r", encoding="utf-8-sig") as f:
            qrows = list(csv.DictReader(f))
        self.assertEqual(len(qrows), 14)
        q_by_id = {r["hquant_id"]: r for r in qrows}
        self.assertIn("2,195", q_by_id["HQ_07"]["value_raw"])
        self.assertIn("25.3万亩", q_by_id["HQ_08"]["value_raw"])
        self.assertIn("136只圩区", q_by_id["HQ_12"]["value_raw"])
        self.assertIn("127个小圩", q_by_id["HQ_10"]["value_raw"])

    def test_evolution_diagram_and_privacy_invariants(self) -> None:
        self.assertIn("Noto Sans CJK SC", render_sp10a_evolution.FONT_FALLBACK_CHAIN[:2])
        svg_p = OUT_SP10A / "fig_sp10a_longterm_evolution.svg"
        png_p = OUT_SP10A / "fig_sp10a_longterm_evolution.png"
        self.assertTrue(svg_p.exists() and svg_p.stat().st_size > 10000)
        self.assertTrue(png_p.exists() and png_p.stat().st_size > 10000)

        svg_txt = svg_p.read_text(encoding="utf-8")
        for token in ("共5阶段画像", "14条保留原单位", "2,195", "136圩", "非连续边界"):
            self.assertIn(token, svg_txt)

        doc_txt = (DOCS_DIR / "SP-10A_HISTORICAL_EVOLUTION_SYNTHESIS.md").read_text(encoding="utf-8")
        for key_term in ("1626", "yeshi dianli", "2,195", "136 polders", "Liaoqian", "Panlong Tang"):
            self.assertIn(key_term, doc_txt)

        # Zero private cloud URLs or human_verified flags across SP-10A artifacts
        scan_files = (
            list(OUT_SP10A.glob("*.csv"))
            + list(OUT_SP10A.glob("*.json"))
            + list((REPO / "scripts" / "sp10a").glob("*.py"))
            + [DOCS_DIR / "SP-10A_HISTORICAL_EVOLUTION_SYNTHESIS.md"]
        )
        for p in scan_files:
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("drive.google.com", txt, f"Private cloud URL in {p}")
            if p.suffix in (".csv", ".json"):
                self.assertNotIn("human_verified", txt, f"Unauthorized human_verified in {p}")


if __name__ == "__main__":
    unittest.main()
