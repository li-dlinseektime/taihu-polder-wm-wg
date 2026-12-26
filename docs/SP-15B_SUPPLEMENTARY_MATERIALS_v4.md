# SP-15B｜Supplementary Materials Guide (Synchronized with Manuscript v4)

- **Accompanying Manuscript:** `docs/MANUSCRIPT_v4_EN.md`
- **Supplementary Data Directory:** `outputs/sp15b/supplementary/`
- **Supplementary Figures Directory:** `outputs/sp15b/figures/`
- **Figure–Data–Claim Manifest:** `outputs/sp15b/sp15b_figure_data_manifest.csv`

---

## Supplementary Note S1: Archival Transcription Checks, Preserved Internal Discrepancies, and Unit Conventions

1. **Direct Scan-Page Arithmetic Verification & OCR Corrections:** All printed gazetteer statistical tables cited in the manuscript were checked directly against rendered original page scans (`H00-02`, `H00-03`, `H00-04`). Earlier OCR transcription errors corrected against page scans include: Putang Station capacity in Miaojing (`1 motor / 30 kW`), Dongming small village station build year (`1995`), and Chonggu Town's row label in Qingpu Table 5-1. In Qingpu Table 5-1 (end-2000), the 21-town dike sum (`912.0 km`) minus Footnote 1's Shangta first-line flood dike (`61.6 km`) closes exactly to the printed total (`850.4 km`).
2. **Internal Source Discrepancies Retained Without Forced Reconciliation:**
   - **Shengxi Center River Length (`V01`):** Recorded as `2.32 km` in the Shengxi polder entry versus `3.23 km` in the river-dredging entry.
   - **Shengxi 1999 Station Sums (`V01`):** Summing individual active station rows in Table 2-3-2 yields `513 kW / 10.49 m³/s` across all 8 stations (`422 kW / 9.15 m³/s` across the 5 drainage-capable stations), versus `511 kW / 10.04 m³/s` in summary Table 2-3-1.
   - **Zhoushi 1999 Station-Table Irrigated Areas (`H00-03` pp. 149–150):** Irrigated areas printed in the 1999 station registry for Genglou (`1,248 mu`) and Ximiaojing (`607 mu`) match the `1996` entries of the 1989–1999 annual panel rather than the `1999` panel entries (`1,073` and `528 mu`), indicating carried-forward area figures.
   - **Zhoushi 1949–1999 Cumulative Investment Table Earthwork Header (`H00-03` p. 155, PDF p. 189):** Monetary totals (`1,173.34 wan CNY = 11.73 million CNY`; state subsidy `493.50 wan CNY = 4.94 million CNY`, `42.1%`) and labor (`701.10 wan person-days`) are arithmetically consistent; the earthwork column header prints `立方米` (m³) for a cumulative total of `1,149.77` (with 1949–1987 = `864.18`), which reflects an obvious missing `万` (10,000 m³) multiplier in the original printed table header and is therefore omitted from main-text prose.
   - **Baihe 2026 Tier-2 Polder Count (`M11_BAIHE_2026`):** Section 2.3.1 states `8` secondary polders (`7` inside Qingsong + `1` outside), whereas Section 4.4.2 enumerates `9` (`6` named Qingsong polders + `2` Jiangsu-operated Huaqiao polders + `1` outer-zone Zhupu Polder).
   - **Superseded Baihe 2022 Official Plan Provenance (`M03`):** *Qingbai Fu [2022] No. 12* (issued 22 June 2022) was a formally promulgated official emergency plan—not a draft—whose municipal portal URLs returned HTTP 404 after replacement by *Qingbai Fu [2026] No. 15*. Clauses unique to the unarchived 2022 text remain excluded from supported findings.
   - **Digitized *Shengpu* and *Xietang* Gazetteers (`V01`, `V02`, `X01`, `X02`):** Official full-text web editions published by the Suzhou Industrial Park Archives Management Center (posted February 2021) do not state the original printed edition publication years; this bibliographic detail is preserved transparently.
3. **Currency & Area Conventions:** All historical monetary amounts are retained in nominal Chinese yuan (CNY), converting *wan* CNY (10,000 CNY) cleanly to million CNY (`100 wan = 1 million CNY`). Area metrics distinguish controlled/enclosed area, arable area, drainage area, irrigated area, and embankment occupied land area.

---

## Supplementary Figures (S1–S3)

| Figure | File Path (`outputs/sp15b/figures/`) | Content & Role in Manuscript v4 |
| :--- | :--- | :--- |
| **Fig. S1** | `figS1_external_hydrodynamic_model_v4.{svg,pdf,png}` | External hydrodynamic model simulation of maximum daily mean water-level rises (+4 to +35 cm across 9 Taihu Basin gauges under overall 1997–2020 polder expansion; reproduced from Liu & Cai, 2023, Table 1). |
| **Fig. S2** | `figS2_historical_visibility_audit_v4.{svg,pdf,png}` | *(Migrated from v3.1 Fig. 6)* Historical three-dimension evidentiary visibility audit covering 18 unique core historical relations (13 explicit, 4 bounded-scope, 1 candidate) expanding to 26 paired rows (1950–2000). Dashed cells represent archival boundaries rather than low institutional fit. |
| **Fig. S3** | `figS3_contemporary_realization_audit_v4.{svg,pdf,png}` | *(Migrated from v3.1 Fig. 7)* Contemporary seven-tier realization-state audit crosswalk (observation cutoff 2026; 2027–2028 future contract; 2035 spatial plan), accounting for all 7 contemporary database relations (11 rows), 3 contextual records, and 3 verified 2026 Baihe relations. |

---

## Supplementary Tables (S1–S6b)

| Table | File Path (`outputs/sp15b/supplementary/`) | Records & Description |
| :--- | :--- | :--- |
| **Table S1** | `Table_S1_source_catalog_v4.csv` | 24-source catalog (updated with `EXT_CUI_SUN_2022` and SP-15B incremental locators for `H00-02 pp. 303–304`, `H00-03 pp. 154–155`, and `M11_BAIHE_2026` command/budget pages). |
| **Table S2** | `Table_S2_coding_rules_and_data_dictionary_v4.csv` | 15-field English coding dictionary retaining original Chinese archival terms. |
| **Table S3** | `Table_S3_full_wm_wg_paired_relations_v4.csv` | Frozen 55-row WM–WG paired reconstruction matrix (25 core relations → 37 paired rows [24 explicit, 5 bounded-scope, 8 candidate] + 18 one-sided rows [13 WM, 5 WG]). |
| **Table S4** | `Table_S4_outcome_evidence_inventory_v4.csv` | 20-row epistemically categorized outcome evidence directory (0 independent biophysical monitoring records; 0 causal net-effect estimates). |
| **Table S5** | `Table_S5_relation_row_figure_reconciliation_v4.csv` | 33-row exact reconciliation mapping all 25 core relations, 18 unpaired facts, 3 contextual contemporary documents, and 3 Baihe 2026 relations onto **Figs. S2 and S3**. |
| **Table S6a** | `Table_S6a_stations_1999_station_level_v4.csv` | 31-row (30 active + 1 retired) 1999 station-level inventory across Miaojing, Genglou, and Shengxi (build year, function, raw ownership label, kW, flow, irrigated area). |
| **Table S6b** | `Table_S6b_zhoushi_1989_1999_cost_electricity_v4.csv` | 11-year (1989–1999) Zhoushi dual-scale nominal cost and irrigation electricity-differential ledger (88 core cells). |
