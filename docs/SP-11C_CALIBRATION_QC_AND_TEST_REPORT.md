# SP-11C Scientific Calibration, Visual QC, and Automated Verification Report

> **Branch:** `sp-11c-manuscript-refinement`  
> **Baseline:** `sp-11b-scientific-visualization` (`8d969f2a9b9b1f982a89e2b64984177b7801eea4`)  
> **Summary JSON:** `outputs/sp11c/sp11c_summary.json`

---

## 1. Scientific Calibration Verification (SP-11C Section 2)

### A. Dynamic Fig. 6 Data-Binding Correction
Replaced the hardcoded SP-11B manifest counts (`22/4/7/16/6`) with 100% dynamic computation in `scripts/sp11c/prepare_figure_data_v2.py` reading directly from frozen `outputs/sp09b/wm_wg_paired_reconstruction.csv`:

| Alignment Category | Frozen Corpus (Actual) | SP-11C Dynamic JSON & Manifest | Automated Test Locked |
| :--- | :---: | :---: | :---: |
| `paired_explicit` | **24** | 24 | ✅ Exact assertion |
| `paired_bounded_scope` | **5** | 5 | ✅ Exact assertion |
| `paired_candidate` | **8** | 8 | ✅ Exact assertion |
| `wm_only_unpaired` | **13** | 13 | ✅ Exact assertion |
| `wg_only_unpaired` | **5** | 5 | ✅ Exact assertion |
| **Total Records (`paired` / `unpaired`)** | **55 (`37` / `18`)** | **55 (`37` / `18`)** | ✅ Exact closure |
| **Distinct Non-Empty `relation_id`** | **25** | **25** | ✅ Exact assertion |

### B. Cross-Case Aggregation Audit & Fig. 6 / Fig. 7 Split
To prevent every scope conflation identified by Research Lead, SP-11B's overloaded Fig. 6 was cleanly split into **Fig. 6 (Historical Core & Counterexample Synthesis, 1950–2000; `HG_01`–`HG_08`)** and **Fig. 7 (Independent Contemporary Mechanisms by Realization State, 2011–2028; `CM_01`–`CM_07`)**, backed by an exhaustive 1-to-1 programmatic crosswalk (`outputs/sp11c/fig6_fig7_aggregation_mapping.csv` / Supplementary Table S5) accounting for all **37 paired records** (26 historical + 11 contemporary) + **18 one-sided records** = **55 total**:
- **Jiangping Polder (`HG_02`)**, **Qingkun Regional Boundary Dike (`HG_03`)**, and **1950 Xietang relief committees (`HG_04`, pre-1959, never projected onto Sangtian)** are strictly separated into distinct rows.
- **Zhoushi 1999 town-wide flood breach (`OUT2_13`)** is isolated in a scope footnote on `HG_05` as town-level context, never attributed to Miaojing or Genglou station ownership.
- **Qingpu 2000 county-level O&M deficit (`OUT2_06`, 145 polders)** is kept strictly inside county-tier `HG_08`, never projected onto Jiangping's newly formed six-village committee (`HG_02`).
- **Miaojing explicit collective irrigation ownership (`HG_06`, `REL_D_008` irrigation + `REL_D_004`)** is strictly separated from **Zhoushi's candidate cost-convergence hypothesis (`HG_07`, `REL_D_017`)**.
- **Wujiang Yunxi (`CM_02`)** is explicitly scoped to reported post-typhoon consultation (`≠ dispatch`); **SIP 31 stations (`CM_03`)** explicitly states **`60% completion of total pre-flood repair work volume`** (`≠ 60% of individual stations completed`, `≠ operational performance`); statutory text, prescribed rules, ex-ante plans/budgets, future contracts, and unverified candidates occupy separate rows (`CM_01`, `CM_04`–`CM_07`).
- **NetworkX Scope:** Restricted strictly to internal bipartite topological integrity checking (`16 nodes, 8 edges` in `fig6_historical_synthesis.py`); zero standalone network-analysis metrics or findings are claimed.

### C. Figure–Text Fact Consistency Check
1. **Qingpu `2,195` small polders:** Unified to **`early 1950s`** across Manuscript v2 (§3.2, Table 1), Fig. 2, and Fig. 3B (never artificially locked to 1949).
2. **Historical periodization & 1119 event:** Phase I calibrated to **`c. eighth–early twelfth centuries CE (to 1127)`** so 1119 Mao Lake enclosure sits chronologically inside Phase I; Phase II spans **`1127–1949`**.
3. **Jiangping End-1999 area profile vs. Jun–Jul 1999 flood:** Fig. 4A Stage 1 relabeled **`1. Pre-Project Context (Pre-1999; End-1999 Area)`** with dashed context arrows, never ordering End-1999 chronologically ahead of June–July 1999.
4. **Jiangjia Village in Fig. 4B:** Replaced unconditional `"0"` with a dashed hollow placeholder labeled **`Not listed in Table 5-3-2 (status unrecorded)`**.
5. **`180.2 mm` standard:** Consistently framed as an **engineering design condition** across Manuscript v2 and Fig. 4A.
6. **Zhoushi 1996–1999 identical nominal irrigation costs:** Explicitly distinguished across Manuscript v2 (§4.2.3, Table 3) and Fig. 5C as an **observed ledger fact** whose **institutional cause remains an unverified hypothesis**.
7. **Area-metric precision:** Controlled/enclosed area, arable area, drainage area, station irrigated area, and occupied embankment land explicitly distinguished throughout Manuscript v2 (§2.4.4, §4.1–4.2), Fig. 4, Fig. 5C, and Supplementary Table S2.

---

## 2. Visual QC Inspection Log (All 8 Figures + Contact Sheet v2)

| Figure | SP-11C Refinements Applied | Defects Found & Resolved in Visual Inspection | Final Visual QC |
| :--- | :--- | :--- | :---: |
| **Fig. 1** | Radial non-crossing leader rays relocating Shengxi cleanly into northern corridor between Wuxi & Zhoushi; subdued geographic watermarks; crisp white marker halos. | Round 1 passed with **zero** crossing leader lines and **zero** symbol occlusion. | **PASS** |
| **Fig. 2** | Calibrated Phase I (to 1127) & Phase II (1127–1949); Qingpu early 1950s; tightened bullets; added restrained conceptual morphology schematic row (explicitly non-GIS). | Round 1 passed cleanly with crisp framing and generous margins. | **PASS** |
| **Fig. 3** | Integer log-axis formatting (`10`–`100,000`) with minor ticks; Songjiang `>1,000` dashed hatched floor bar + upward arrow. | Caught missing Arial subscript glyph (`log₁₀`) in Round 1 log -> replaced cleanly with `Polder count (log scale)` and verified zero warnings in Round 2. | **PASS** |
| **Fig. 4** | Fixed Stage 1 context chronology; emphasized `180.2 mm` design condition; replaced Jiangjia `"0"` with dashed `Not listed in Table 5-3-2` placeholder. | Round 1 passed cleanly with zero overlap or clipping. | **PASS** |
| **Fig. 5** | Unified public-blue vs. collective-amber semantics; hollow Navy rings around solid Teal squares for coincident 1996–99 irrigation series; observed-fact vs. unverified-cause annotation; irrigated-area axis clarity. | Round 1 passed cleanly; both overlapping 1996–99 markers visibly distinct. | **PASS** |
| **Fig. 6** | Standalone 8-row historical synthesis (`HG_01`–`HG_08`) with dynamic header counts (`55 records; 24 explicit, 5 bounded, 8 candidate`) and explicit town/county scope guardrails. | Round 1 passed cleanly with balanced spacing and zero overlap. | **PASS** |
| **Fig. 7** | Standalone 7-row contemporary realization-state matrix (`CM_01`–`CM_07`) separating statutory baseline, consultation, 60% repair work volume, rules, plans, future contracts, and candidates. | Caught slight 3rd-line hairline grazing in Round 1 -> increased row step to `9.55` & height to `136 mm`, re-rendered, and verified generous whitespace in Round 2. | **PASS** |
| **Fig. S1** | Retained clean external hydrodynamic model supplementary figure (`Liu & Cai, 2023, Table 1`). | Passed cleanly with explicit non-monitoring disclaimer. | **PASS** |

---

## 3. Manuscript v2 & Automated Verification Summary

- **Abstract:** **290 words** (target 250–300 words).
- **Main Body Prose (excl. Tables & References):** **8,484 words** (target 8,000–9,000 words).
- **Automated Test Suite (`tests/test_sp11c.py` + all prior repository tests):** Validates dynamic `24/5/8/13/5` counts (`55` total, `25` distinct relation IDs), 1-to-1 coverage of all 37 paired rows across Figs. 6–7, all 8 figures in `.svg/.pdf/.png` with live editable `<text>` nodes, contact sheet v2, clean reader-facing Supplementary Tables S1–S5 vs. separated internal audit logs, Manuscript v2 word-count ranges, calibrated scientific facts, preservation of untouched `v1` and `v1.1`, and zero private cloud URLs or unauthorized human-verified status claims.
