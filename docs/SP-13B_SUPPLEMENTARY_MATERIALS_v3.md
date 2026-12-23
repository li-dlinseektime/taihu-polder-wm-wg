# Supplementary Materials (v3)

**Companion to:** *Water Management and Governance in the Evolving Polder Systems of the Taihu Basin: Implications for Integrated Water Resources Management* (`docs/MANUSCRIPT_v3_EN.md`)  
**Repository Directory:** `outputs/sp13b/supplementary/` and `outputs/sp13b/figures/`

---

## Overview of Reader-Facing Supplementary Files

All internal database identifiers, coding protocols, full relational crosswalks, and station-level quantitative tables are archived here so that the main manuscript remains concise and readable while preserving full empirical traceability.

| Supplementary Item | File Path in Repository | Description & Analytical Role |
| :--- | :--- | :--- |
| **Supplementary Fig. S1** | `outputs/sp13b/figures/figs1_external_hydrodynamic_model.{svg,pdf,png}` | External hydrodynamic model simulation of peripheral water-level increases (+4 to +35 cm across nine Taihu Basin gauges under 1997–2020 polder expansion), reproduced directly from Liu and Cai (2023, p. 21, Table 1) as external literature context. |
| **Supplementary Table S1** | `outputs/sp13b/supplementary/Table_S1_source_catalog_v3.csv` | Complete primary archival, statutory, and external source catalog with verified publication dates (including *Songjiang County Water Conservancy Gazetteer*, September 1993), printed page locators, URLs, and SHA-256 verification metadata for the official 2026 *Baihe Town Flood and Typhoon Emergency Plan* PDF (`2f78366e4ab092ac70dfcea525a55e673935f6dd9d57f3277da5c607823487ab`). |
| **Supplementary Table S2** | `outputs/sp13b/supplementary/Table_S2_coding_rules_and_data_dictionary_v3.csv` | Relational coding rules, analytical field definitions, and English data dictionary preserving original Chinese archival terms (*guoying*, *guoyou*, *jiti*, *lianwei*, *huaduan baogan*, *yeshi dianli*, etc.). |
| **Supplementary Table S3** | `outputs/sp13b/supplementary/Table_S3_full_wm_wg_paired_relations_v3.csv` | Complete 55-row WM–WG paired reconstruction matrix covering 25 core historical and contemporary relations (24 explicit links, 5 upper-tier bounded-scope links, 8 candidate links, and 18 one-sided baseline entries). |
| **Supplementary Table S4** | `outputs/sp13b/supplementary/Table_S4_outcome_evidence_inventory_v3.csv` | Epistemically stratified outcome evidence inventory distinguishing engineering design conditions, gazetteer-reported historical outcomes, external hydrodynamic model outputs, and unmonitored outcomes. |
| **Supplementary Table S5** | `outputs/sp13b/supplementary/Table_S5_relation_row_figure_reconciliation_v3.csv` | Complete three-level reconciliation table mapping all 25 core relational linkages, 55 expanded rows, 3 contextual contemporary statutory/agency documents, and 3 newly verified 2026 Baihe nested-governance linkages onto the clean thematic rows of Figs. 6 and 7. |
| **Supplementary Table S6a** | `outputs/sp13b/supplementary/Table_S6a_stations_1999_station_level_v3.csv` | Full 31-station inventory (30 active stations + 1 retired station excluded from active denominators) across Miaojing, Genglou, and Shengxi in 1999, detailing build year, functional category, original gazetteer ownership term, motor/engine configuration, installed electric power (kW), and rated discharge (m³/s). |
| **Supplementary Table S6b** | `outputs/sp13b/supplementary/Table_S6b_zhoushi_1989_1999_cost_electricity_v3.csv` | Complete 1989–1999 Zhoushi dual-scale nominal cost and electricity panel (88 core observations across Genglou and Miaojing), including exact year-by-year nominal irrigation fee-cost differentials (+0.12 / +0.03 / 0.00 CNY/*mu*), irrigation electricity spreads (-2.57 to +4.63 kWh/*mu*), implied unit power costs, and historical sensitivity notes. *(Note: National CPI sensitivity columns are retained strictly for archive reproducibility; per `CORR_13B_01`, CPI deflation is omitted from Manuscript v3 main text.)* |

---

## Synchronized Main Figures Directory (`outputs/sp13b/figures/`)

All eight main figures and one supplementary figure are exported in editable vector SVG (with selectable text), vector PDF, and 450 DPI PNG formats via `scripts/sp13b/build_sp13b_assets.py`:

- **Fig. 1:** `fig1_study_area.{svg,pdf,png}`
- **Fig. 2:** `fig2_historical_evolution.{svg,pdf,png}`
- **Fig. 3:** `fig3_regional_transformation.{svg,pdf,png}`
- **Fig. 4:** `fig4_jiangping_event.{svg,pdf,png}`
- **Fig. 5:** `fig5_cross_case_profiles.{svg,pdf,png}` *(v3 journal-ready calibration: cash mobilization, 1999 station counts vs. electric kW shares, Zhoushi fee convergence vs. electricity spreads)*
- **Fig. 6:** `fig6_historical_wm_wg_synthesis.{svg,pdf,png}` *(v3 journal-ready calibration: clean thematic labels without internal workflow IDs; Sangtian recoded as mixed reclamation turnaround; Shengpu seasonal ditch custody added)*
- **Fig. 7:** `fig7_contemporary_mechanisms.{svg,pdf,png}` *(v3 journal-ready calibration: clean provenance & realization strata integrating Baihe 2026 official PDF)*
- **Fig. 8:** `fig8_baihe_nested_governance.{svg,pdf,png}` *(v3 journal-ready nested hydraulic hierarchy & prescribed governance chain from Baihe 2026 official PDF)*
- **Fig. S1:** `figs1_external_hydrodynamic_model.{svg,pdf,png}`
