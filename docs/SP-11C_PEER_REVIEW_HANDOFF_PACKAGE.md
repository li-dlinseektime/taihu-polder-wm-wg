# Independent Peer-Review & Editorial Handoff Package (Manuscript v2)

> **Package Branch:** `sp-11c-manuscript-refinement`  
> **Manuscript:** `docs/MANUSCRIPT_v2_EN.md`  
> **Target Audience:** External peer reviewers, journal editors, Research Lead, and co-authors preparing final journal submission.

---

## 1. Manuscript Snapshot & Submission Readiness

- **Recommended Title:** *Water Management and Governance in the Evolving Polder Systems of the Taihu Basin: Implications for Integrated Water Resources Management*
- **Length Profile:** Abstract **290 words**; Main body prose **8,484 words** (excluding 4 main tables and References; 10,580 words including Tables 1–4); 62 unified references (`outputs/sp11a/references_manuscript_v1.bib` synchronized with v2 Reference list).
- **Visual Package:** 7 publication-grade main figures (`Fig. 1`–`Fig. 7`) + 1 isolated supplementary figure (`Fig. S1`), each supplied as editable vector `.svg` (`svg.fonttype='none'`), vector `.pdf`, and 450 DPI `.png`, plus a one-page visual QC overview (`outputs/sp11c/fig_contact_sheet_v2.pdf`).
- **Reader-Facing Supplementary Package:** `docs/SP-11C_SUPPLEMENTARY_MATERIALS_v2.md` paired with 5 clean CSV tables (`outputs/sp11c/supplementary/Table_S1` through `Table_S5`), including an English Data Dictionary (`Table_S2`) and 1-to-1 Fig. 6/7 row-to-ID traceability (`Table_S5`).

---

## 2. File Navigation Map for Reviewers and Editors

| Package Component | Repository Path | Purpose |
| :--- | :--- | :--- |
| Main Manuscript (v2) | `docs/MANUSCRIPT_v2_EN.md` | Complete refined English manuscript ready for scientific & editorial review. |
| One-Page Figure Overview | `outputs/sp11c/fig_contact_sheet_v2.pdf` | Rapid single-page visual review of all 7 main figures + Fig. S1. |
| Individual Publication Figures | `outputs/sp11c/figures/*.{svg,pdf,png}` | Editable vector SVG, vector PDF, and 450 DPI PNG files for journal production. |
| Figure Captions & CN Guide | `docs/SP-11C_FIGURE_CAPTIONS_EN_AND_CN_GUIDE.md` | Publication captions (EN) and Chinese analytical reading guide. |
| Figure–Data–Claim Manifest | `outputs/sp11c/figure_data_claim_manifest_v2.csv` | Complete provenance from raw sources and scripts to every rendered figure. |
| Supplementary Materials (v2) | `docs/SP-11C_SUPPLEMENTARY_MATERIALS_v2.md` | Reader-facing guide to Fig. S1 and Tables S1–S5. |
| Supplementary CSV Tables | `outputs/sp11c/supplementary/Table_S1..S5*.csv` | Source catalog, English data dictionary, 55-row matrix, 20-entry outcome inventory, Fig. 6/7 crosswalk. |
| Claim–Evidence–Citation Matrix | `outputs/sp11c/claim_evidence_citation_matrix_v2.csv` | High-level audit connecting each core manuscript claim to empirical anchors and citations. |
| Revision Changelog (v1.1→v2) | `docs/SP-11C_CHANGELOG_v1.1_TO_v2.md` | Section-by-section summary of prose refinement and scientific calibrations. |
| Author Verification Queue | `outputs/sp11c/author_verification_queue_v2.csv` | Transparent P0/P1/P2 pre-submission author checks and literature full-text access log. |
| AI-Disclosure & Audit Logs (Internal) | `outputs/sp11c/internal_audit/` | Separated internal research controls and journal AI-assistance disclosure register. |

---

## 3. Literature Verification & Access Transparency (Zero Fabricated Access)

| Key Literature Group | Current Verification Status | Pre-Submission Action Needed |
| :--- | :--- | :--- |
| **Primary local gazetteers** (*Qingpu* 1986 & 2006; *Songjiang*; *Zhoushi* 2002; *Shengpu* & *Xietang* SIP Archives HTML) | Digitized scans / official HTML visually inspected verbatim for all quantitative tables and quotes. Original copyrighted scans retained offline only. | Co-author spot-check (`AVQ_07`) using `outputs/sp11b/primary_archive_verification_index.csv`; confirm print imprint years for Songjiang, Shengpu & Xietang (`AVQ_04`). |
| **Calibrated regional studies** (Liu & Cai 2023; Gao & Lu 2004) | Liu & Cai (2023) full 5-page published PDF inspected verbatim; Gao & Lu (2004, pp. 204–205) verified by Research Lead. | Final author sign-off (`AVQ_03`). |
| **Closest paywalled/CNKI papers** (Wang, Pendlebury & Nolf 2023; Nolf et al. 2021; Zhang 2012; Zhang & Wu 2012) | Bibliographic metadata, DOIs, abstracts, and Research Lead scope boundaries verified; automated PDF access returned HTTP 403 / closed access. Zero page numbers fabricated. | **P0 Mandatory (`AVQ_01`, `AVQ_02`):** Author institutional full-text inspection prior to submission to lock exact page citations. |
| **Dutch statutory & comparative references** (OECD 2014; Havekes et al. 2017; Room for the River papers; 2023 Waterschapswet & 2024 Omgevingswet) | Peer-reviewed literature and official policy summaries verified. | **P1 Recommended (`AVQ_05`):** Insert exact official Dutch *Staatsblad* citations. |

---

## 4. AI-Assistance Disclosure Readiness

Per leading journal transparency guidelines (Elsevier, Springer Nature, Wiley, Taylor & Francis), `outputs/sp11c/internal_audit/ai_assisted_extraction_and_human_verification_log.csv` explicitly separates AI-assisted technical support (OCR/render table transcription checking, relational coding scripts, GeoPandas/Matplotlib plotting scripts, and prose editing under Research Lead rules) from actual human verification status. No agent-verified record has been falsely labeled `human_verified`. Human authors must complete P0 institutional literature verification (`AVQ_01`–`AVQ_03`), primary table spot-checks (`AVQ_07`), and final intellectual approval before journal upload.

---

## 5. One-Command Full Reproducibility Check

```powershell
# 1. Rebuild dynamic figure data & traceable Fig. 6/7 crosswalk from frozen corpus
python scripts/sp11c/prepare_figure_data_v2.py

# 2. Regenerate all 7 main figures, Fig. S1, and contact sheet v2
python scripts/sp11c/fig1_study_area.py
python scripts/sp11c/fig2_historical_evolution.py
python scripts/sp11c/fig3_regional_transformation.py
python scripts/sp11c/fig4_jiangping_event.py
python scripts/sp11c/fig5_cross_case_profiles.py
python scripts/sp11c/fig6_historical_synthesis.py
python scripts/sp11c/fig7_contemporary_mechanisms.py
python scripts/sp11c/render_contact_sheet_v2.py

# 3. Rebuild manifests, Supplementary Tables S1-S5, internal audit logs & summary
python scripts/sp11c/build_sp11c_package.py

# 4. Run full repository verification suite (all prior SP tests + SP-11C tests)
python -B -m unittest discover -s tests -v
```
