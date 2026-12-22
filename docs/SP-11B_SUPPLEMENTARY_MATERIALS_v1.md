# Supplementary Materials (Initial Edition v1)

**Manuscript:** *Water Management and Governance in the Evolving Polder Systems of the Taihu Basin: Implications for Integrated Water Resources Management* (`docs/MANUSCRIPT_v1.1_EN.md`)  
**Repository Snapshot:** Branch `sp-11b-scientific-visualization`

This document accompanies **Manuscript v1.1** and organizes the external hydrodynamic visualization, primary source traceability catalog, full outcome evidence inventory, complete 55-row WM–WG paired reconstruction matrix, and non-inference guardrail/calibration register into an auditable supplementary package. Machine-readable CSV versions of Tables S1–S4 are stored under `outputs/sp11b/supplementary/`.

---

## Contents

1. **Supplementary Fig. S1** — External Hydrodynamic Model: Simulated Peripheral River Water-Level Rises Since 1997 (`outputs/sp11b/figures/figs1_external_hydrodynamic_model.{svg,pdf,png}`)
2. **Supplementary Table S1** — Primary Archival Source Catalog, Verification Metadata, and Public-to-Database Traceability Register (`outputs/sp11b/supplementary/Table_S1_source_catalog_and_traceability.csv`, 21 sources)
3. **Supplementary Table S2** — Complete Outcome Evidence Inventory Stratified Across Six Epistemic Tiers (`outputs/sp11b/supplementary/Table_S2_outcome_evidence_inventory.csv`, 20 records)
4. **Supplementary Table S3** — Complete 55-Row WM–WG Paired Reconstruction Matrix Backing Consolidated Pairings in Fig. 6 (`outputs/sp11b/supplementary/Table_S3_full_wm_wg_paired_relations.csv`, 55 rows)
5. **Supplementary Table S4** — Programmatic Non-Inference Guardrails and Claim-Calibration Register (`outputs/sp11b/supplementary/Table_S4_non_inference_guardrails_and_corrections.csv`, 30 entries)

---

## Supplementary Fig. S1: External Hydrodynamic Model Water-Level Impacts

- **Files:** `outputs/sp11b/figures/figs1_external_hydrodynamic_model.svg` (editable vector), `.pdf` (vector), `.png` (450 DPI)
- **Data File:** `outputs/sp11b/figure_data/figs1_liu2023_table1_external_model.csv`
- **Source:** Liu, K., & Cai, W. (2023). Investigation and thinking on the present situation of polder governance in Taihu Basin. *China Flood & Drought Management*, 33(8), 19–22, 28 (Table 1, p. 21; DOI: `10.16867/j.issn.1673-9264.2023268`).
- **Scope & Epistemic Boundary:** Reproduces external published hydrodynamic simulation outputs comparing 2020 against 1997 basin polder configurations across nine gauge stations (Fengqiao +35 cm, Chenmu +27 cm, Jiaxing +22 cm, Wuxi +21 cm, Wangjiangjing +20 cm, Pingwang +11 cm, Chenshu +9 cm, Linqiao +5 cm, Lake Taihu +4 cm). Strictly external simulation evidence; not independent monitoring or causal governance evaluation by this study.

---

## Supplementary Table S1: Primary Archival Source Catalog and Verification Metadata

- **Full CSV File:** `outputs/sp11b/supplementary/Table_S1_source_catalog_and_traceability.csv` (21 primary, statutory, and calibrated external sources).
- **Redistribution & Privacy Policy:** Original copyrighted print gazetteer scans (e.g., *Qingpu Water Conservancy Gazetteer* 1986 & 2006; *Songjiang County Water Conservancy Gazetteer*) are retained in local read-only archival storage and are not redistributed publicly; private cloud storage links have been scrubbed from all public supplementary deliverables. Every source includes full bibliographic metadata, public official URLs or DOIs where publicly hosted, epistemic classification, and SHA-256 verification metadata where applicable.

| Source Class | Count | Representative Sources Included |
| :--- | :---: | :--- |
| Primary local historical gazetteers | 8 | Qingpu (1986, 2006), Songjiang (ca. 1991–1992), Zhoushi (2002), Shengpu (Water Conservancy & Chronicle), Xietang (Farmland Water Conservancy & Villages) |
| Statutory & contemporary official documents | 11 | 2011 Taihu Basin Regulations (Decree 604 Art. 45), Shanghai 2023 Guidelines & 2023–2035 Plan, Qingpu 2023 draft opinion, Wujiang Yunxi 2025 symposium report, SIP 2025 renovation report & 2026 Lot B contract, Xibei 2022 plan & 2024 report, Xiuzhou 2024 budget targets, Baihe 2022 plan (logged inaccessible / excluded) |
| Calibrated external regional studies | 2 | Liu & Cai (2023, full 5-page PDF verified), Gao & Lu (2004, printed pp. 204–205 verified) |

---

## Supplementary Table S2: Complete Outcome Evidence Inventory

- **Full CSV File:** `outputs/sp11b/supplementary/Table_S2_outcome_evidence_inventory.csv` (20 audited records across all historical cases, county/town contexts, and contemporary mechanisms).
- **Epistemic Distribution:**
  - *Engineering design capacity or ex-ante targets:* 5 entries (`OUT2_01`–`OUT2_05`)
  - *Documented institutional or engineering execution records:* 5 entries (`OUT2_06`–`OUT2_10`, including Qingpu's 2000 county O&M deficit record, Zhoushi 1991 & Shengpu 1991/1995 town-wide flood mobilization, Wujiang Yunxi Aug 2025 consultation, and SIP Mar 2025 60% station repair progress)
  - *Historical reported outcomes (non-causal, single-source or town-level):* 6 entries (`OUT2_11`–`OUT2_16`, including Jiangping 1999 flood losses & non-causal 2000 economic report, Zhoushi 1991 & 1999 flood breaches, Shengpu 1954 & 1999 anchors, Sangtian 1960s "minimal effect", and Zhoushi 1989–1999 nominal cost panel)
  - *Explicit missing-evidence boundaries:* 4 entries (`OUT2_17`–`OUT2_20`, documenting the offline print-only 2001–2020 Qingpu gazetteer, unrecorded station-level logs, unavailable contemporary monitoring datasets, and explicit confirmation that **independent biophysical monitoring datasets were unavailable and causal net effects were not estimated or identified**).

---

## Supplementary Table S3: Complete 55-Row WM–WG Paired Reconstruction Matrix

- **Full CSV File:** `outputs/sp11b/supplementary/Table_S3_full_wm_wg_paired_relations.csv` (55 complete rows preserving all one-to-many alignments, persistent entity IDs, spatial/temporal scopes, lineage links, evidence IDs, and gap notes).
- **Relationship to Main Fig. 6:** To ensure publication legibility in main Fig. 6A, semantically equivalent many-to-many historical relations (e.g., the five financing/labor links inside Shengxi's 1976 north 5,000-*mu* campaign `REL_D_005`) were merged into five structured pairing groups while keeping all 55 underlying records fully auditable in Table S3:
  - `paired_explicit`: 22 rows
  - `paired_bounded_scope`: 4 rows
  - `paired_candidate`: 7 rows (excluded from supported structural claims)
  - `wm_only_unpaired`: 16 rows (preserving documented physical facts lacking direct WG counterparts)
  - `wg_only_unpaired`: 6 rows (preserving documented institutional facts lacking direct WM counterparts)

---

## Supplementary Table S4: Non-Inference Guardrails and Claim-Calibration Register

- **Full CSV File:** `outputs/sp11b/supplementary/Table_S4_non_inference_guardrails_and_corrections.csv` (30 total entries).
- **Structure:**
  1. **Programmatic Negative Guardrails (10 entries: `NEG_001`–`NEG_004`, `NEG_020`–`NEG_022`, `NEG_08B_01`–`NEG_08B_03`):** Formal non-inference rules blocking unsupported cross-table ownership extrapolation, sub-polder-to-full-polder projection, township-to-collective contract over-reading, false historical–contemporary boundary continuity, pre-transfer jurisdictional attribution, cross-period boundary conflation, and non-causal economic/cost attribution.
  2. **SP-11A Integration Calibrations (13 entries: `CORR_11A_01`–`CORR_11A_13`):** Incremental calibrations governing closest-literature positioning, Liu & Cai (2023) & Gao & Lu (2004) regional data precision, Qingpu 2000–2004 ex-post completion status, 2011 Regulations Art. 45 integration, and separation of analytical dimensions.
  3. **SP-11B Editorial & Primary-Source Calibrations (7 entries: `CORR_11B_01`–`CORR_11B_07`):** Calibrations verifying Shengxi's original labor unit (`yonggong 21.4 wan ge`), Songjiang's all-county hydraulic investment scope (`233.56M CNY`), Liu & Cai's reported area-share definition (`40% → 82%`) and Shanghai `48` units wording, separating ownership diversity from proven polycentric decision-making, preventing cross-period boundary misreading (1950 vs. 1999), preventing inference of 2011 statute enforcement from 1997–2020 aggregate trends, replacing "zero causal net effects" with "causal effects were not estimated or identified," and reducing internal workflow terminology in formal manuscript prose.
