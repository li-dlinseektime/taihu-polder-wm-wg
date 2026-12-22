# Supplementary Materials (v2 — Reader-Facing Academic Edition)

**Manuscript:** *Water Management and Governance in the Evolving Polder Systems of the Taihu Basin: Implications for Integrated Water Resources Management* (`docs/MANUSCRIPT_v2_EN.md`)  
**Machine-Readable Supplementary Files:** `outputs/sp11c/supplementary/` and `outputs/sp11c/figures/figs1_external_hydrodynamic_model.{svg,pdf,png}`

This reader-facing Supplementary Materials package provides complete primary source provenance, an English coding data dictionary preserving original Chinese archival strings, the complete 55-row WM–WG paired reconstruction corpus, the 20-entry outcome evidence inventory, the exhaustive row-to-ID aggregation crosswalk for Figs. 6 and 7, and the isolated external hydrodynamic simulation (Fig. S1). Internal repository workflow controls, Git baseline audits, and AI-assistance verification logs are maintained separately under `outputs/sp11c/internal_audit/` rather than mixed into reader-facing supplementary materials.

---

## Overview of Supplementary Items

| Item | Filename | Contents & Size |
| :--- | :--- | :--- |
| **Supplementary Fig. S1** | `outputs/sp11c/figures/figs1_external_hydrodynamic_model.{svg,pdf,png}` | External hydrodynamic simulation of peripheral river and Lake Taihu peak water-level increases (+4 to +35 cm across 9 stations; reproduced from Liu & Cai, 2023, Table 1). |
| **Supplementary Table S1** | `outputs/sp11c/supplementary/Table_S1_source_catalog_v2.csv` | Complete catalog of 21 primary local gazetteers, statutory/official documents, and calibrated external studies with bibliographic details, public locators/DOIs, and archival verification notes (no copyrighted scans or private cloud links redistributed). |
| **Supplementary Table S2** | `outputs/sp11c/supplementary/Table_S2_coding_rules_and_data_dictionary_en.csv` | English data dictionary (15 structured entries) defining every field, controlled vocabulary, epistemic tier, realization state, and area-metric convention across Tables S3–S5 while retaining original Chinese archival strings verbatim. |
| **Supplementary Table S3** | `outputs/sp11c/supplementary/Table_S3_full_wm_wg_paired_relations_v2.csv` | Complete 55-row WM–WG paired reconstruction matrix spanning **25 distinct relation IDs**: **37 paired records** (`24` explicit, `5` bounded-scope, `8` candidate) and **18 one-sided records** (`13` WM-only, `5` WG-only). |
| **Supplementary Table S4** | `outputs/sp11c/supplementary/Table_S4_outcome_evidence_inventory_v2.csv` | Complete 20-entry outcome evidence inventory stratified across engineering capacities/targets (5), documented operational/engineering actions (5), historical reported outcomes (6), and explicit archival/monitoring boundaries (4), confirming that independent biophysical monitoring was unavailable and causal effects were not estimated or identified. |
| **Supplementary Table S5** | `outputs/sp11c/supplementary/Table_S5_fig6_fig7_aggregation_map.csv` | Exhaustive 1-to-1 crosswalk linking all 8 historical groups in **Fig. 6** (`HG_01`–`HG_08`, covering all 26 historical paired rows), all 7 contemporary mechanism groups in **Fig. 7** (`CM_01`–`CM_07`, covering all 11 contemporary paired rows plus statutory/progress records), and the 18 preserved one-sided records (`UNPAIRED_18`) back to exact `pair_key`, `relation_id`, `evidence_id`, and `outcome_id` entries (`26 + 11 + 18 = 55`). |

---

## Notes on Coding Conventions and Area-Metric Precision

1. **Bilingual Preservation:** To ensure international accessibility without losing archival nuance, Table S2 defines all analytical categories, scale classifications, realization states, and relational schemas in English, while Tables S3 and S4 preserve exact Chinese archival terms, place names, and documentary excerpts verbatim.
2. **Strict Separation of Area Metrics:** Throughout Manuscript v2 and Tables S1–S5, five physical area measures are never merged: (a) *controlled/enclosed polder area* (`控制/圩区面积`, e.g., Jiangping 746.93 ha, Qingpu 40,592 ha, Taihu Basin 14,542→17,717 km²), (b) *arable land area* (`耕地面积`, e.g., Jiangping 558.7 ha, Shengxi 7,215 *mu*), (c) *polder drainage area* (`排涝面积`, e.g., Miaojing 13,491 *mu*, Genglou 7,801 *mu*), (d) *single-station irrigated area* (`单站灌溉面积`, e.g., Miaojing Station 1,259→607 *mu*), and (e) *occupied/excavated embankment land* (`挖压大田`, e.g., Qingkun dike 14.87 ha).
3. **External Hydrodynamic Model Boundary (Fig. S1):** Fig. S1 reproduces Table 1 of Liu and Cai (2023, p. 21; DOI `10.16867/j.issn.1673-9264.2023268`) strictly to contextualize basin-scale drainage externalities discussed in Section 4.1 of Manuscript v2; it is neither independent field monitoring nor a causal evaluation of polder governance by the present authors.
