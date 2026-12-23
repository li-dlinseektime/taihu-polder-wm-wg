# SP-13C | Scientific Corrections, Synchronized Supplementary Materials (v3.1), and Author Verification Progress

**Working Branch:** `sp-13c-final-manuscript-editing`  
**Target Manuscript:** `docs/MANUSCRIPT_v3.1_EN.md`  
**Machine-Readable Logs:**
- Scientific Correction Log: `outputs/sp13c/sp13c_scientific_corrections.csv`
- Summary & Exact Recomputation JSON: `outputs/sp13c/sp13c_summary.json`
- Author Verification Progress CSV: `outputs/sp13c/author_verification_package/author_verification_progress_v3_1.csv`

---

## 1. Part A Scientific & Data Corrections Executed (`CORR_13C_01`–`08`)

| Correction ID | Scope | Issue Identified in v3 | Verified Primary Fact & Fix Applied in v3.1 |
| :--- | :--- | :--- | :--- |
| **`CORR_13C_01`** | §4.2.3 | Named Shengxi's two 1959 state-owned stations as `Yuejin and Dongqiao`. | `Table_S6a` (`EV_H09`, *Shengpu Town Gazetteer* Table 2-3-2) confirms both 1959 state-owned (`国有`) stations are **`Yuejin` (140 kW, dual) and `Hongqi` (30 kW, pure irrigation)**. Fixed in §4.2.3. |
| **`CORR_13C_02`** | §4.2.3 | Gave post-1971 Shengxi collective build years as `1975–1987`. | `Table_S6a` confirms initial build years of the six post-1971 collective stations span **`1974–1985`** (Xiangyang 1974, Wangfang 1974, Qingxi 1976, Gupu 1976, Chuangxin 1977, Shengxi 1985). Fixed in §4.2.3. |
| **`CORR_13C_03`** | §2.4, §4.3, Figs. 6–7, Table S5 | Conflated relation-level and row-level counts; Fig. 6 footnote cited `19` relations; Fig. 7 Row 4 mixed candidate `REL_D_015` with explicit `REL_D_016`. | Recomputed directly from `Table_S3`: **25 core relations = 16 `explicit`, 5 `bounded_scope`, 4 `candidate`**, script-expanded into **37 paired rows = 24 `explicit`, 5 `bounded_scope`, 8 `candidate`** + **18 one-sided rows (13 WM, 5 WG) = 55 total rows**. Historical = **18 unique relations (26 paired rows; `REL_D_008` spans Groups 5 & 6)**; Contemporary = **7 unique DB relations (11 paired rows; `REL_D_015` isolated into Row 7 candidate tier)** + 3 contextual documents + 3 Baihe 2026 PDF relations. |
| **`CORR_13C_04`** | Fig. 7, Fig. 8, §4.4, Table S1/S5 | Called `Qingbai Fu [2022] No. 12` `"Legacy Baihe 2022 Draft"`. | `Qingbai Fu [2022] No. 12` was a **formerly promulgated official emergency plan** (issued 22 June 2022) subsequently removed online upon 2026 supersession (HTTP 404, unarchived). Relabeled accurately throughout. |
| **`CORR_13C_05`** | Fig. 8, §4.2.1, §4.4 | Labeled Jiangping `746.93 ha` as `"2000 as-built (Gazetteer)"`. | *Qingpu Water Conservancy Gazetteer* (2006, p. 182 verbatim) defines `746.93 ha` as the **end-1999 pre-consolidation regional total area baseline** (`该地区总面积746.93公顷……以上为1999年末资料`). Fixed in Fig. 8 & text. |
| **`CORR_13C_06`** | `Table_S1_v3_1.csv` | Row 23 (`M11_BAIHE_2026`) had empty columns; Row 16 (`H00-04` Songjiang) kept unconfirmed imprint; `H05` (cited by `OUT2_17`) missing. | Completed `M11_BAIHE_2026` with official notice title (`关于印发《白鹤镇防汛防台专项应急总体预案》的通知`, `青白府〔2026〕15号`), issue/publish dates (`2026-06-30 / 2026-07-13`), notice + PDF URLs, SHA-256 (`2f78366e...23487ab`), and 8-vs-9 internal discrepancy; fixed `H00-04` to `1993-09` (ISBN `7-5323-3302-7/S·369`); fixed `H00-03` to `2002-05`; added `H05`. |
| **`CORR_13C_07`** | §§1–5, Tables 1–5, Figs. 6–7 | GPT M5–M9 & Minor empirical refinements (SIP repair-only 60%, Shanghai voluntary guide preamble, Typhoon Co-may, Sangtian 1963 merge, Shengpu 52 sluices & 17/22 full-town check, Shanghai Table 3.1-2 zonal heterogeneity, Dutch *Stb. 2022, 518* & *Bkl Art. 5.37*). | All verified from primary/official sources and integrated seamlessly across `MANUSCRIPT_v3.1_EN.md`, Figs. 6–7, and Table S5. |
| **`CORR_13C_08`** | Full manuscript prose | Editorial over-claiming (`orthogonal`, `path-dependent`, generalized O&M asymmetry, prescriptive IWRM) and self-evaluative adjectives (`verified`, `calibrated`, `strictly`, `transparently`, `explicitly`). | Rewritten throughout `MANUSCRIPT_v3.1_EN.md`; self-evaluative adjectives reduced **-85%** (20 → 3). |

---

## 2. Synchronized v3.1 Figures & Supplementary Tables (`outputs/sp13c/`)

- **Figures (`outputs/sp13c/figures/`, SVG + PDF + 450 DPI PNG):** `fig1_study_area` through `fig8_baihe_nested_governance` + `figs1_external_hydrodynamic_model` (9 figures total; Figs. 6, 7, and 8 freshly re-rendered with SP-13C scientific fixes, wrapped footnotes, and verified zero overlap/clipping).
- **Supplementary Tables (`outputs/sp13c/supplementary/`):**
  - `Table_S1_source_catalog_v3_1.csv` *(completed `M11_BAIHE_2026`, `H00-04` 1993-09, `H00-03` 2002-05, `H05`)*
  - `Table_S2_coding_rules_and_data_dictionary_v3_1.csv`
  - `Table_S3_full_wm_wg_paired_relations_v3_1.csv` *(frozen 55-row core DB preserved intact)*
  - `Table_S4_outcome_evidence_inventory_v3_1.csv` *(internal `STOP` directive cleaned to `archival cutoff`)*
  - `Table_S5_relation_row_figure_reconciliation_v3_1.csv` *(added `source_provenance` column; corrected `REL_D_008`, `REL_D_015`, `REL_D_017`, `REL_D_018`, `REL_D_019`, and `EXT_RPT_SIP_2025` mappings)*
  - `Table_S6a_stations_1999_station_level_v3_1.csv`
  - `Table_S6b_zhoushi_1989_1999_cost_electricity_v3_1.csv`

---

## 3. Author Verification Progress Tracker (Part D — Updated After Author Round-1 Sign-Off)

- **Live Author Sign-Off Status:** **`2 / 7` complete (`VPK_01`, `VPK_06`) + `4 / 7` partial (`VPK_02`, `VPK_03`, `VPK_04`, `VPK_05` — all rendered pages verified by author with 0 numeric discrepancies; missing adjacent pages newly staged) + `1 / 7` pending (`VPK_07` — verbatim HTML blocks newly staged)**. Zero items auto-approved.
- **Author-Verified Primary Transcript Received:** `SP13B_签核资料文字复原稿.docx` (verified `《周市镇志》pp. 149–150`, `《青浦水利志》pp. 167, 182, 190`, `《松江县水利志》colophon 1993-09`, and `白鹤 2026 PDF pp. 1, 3–4, 12`; corrected `VPK_04` verbatim quote to `非汛期一般无人看守` and confirmed `南兴村`).
- **Local Visual Workbenches (Copyright-Safe, NOT Pushed to GitHub):**
  - Round-1 Workbench: `C:/Users/tmpph/.gemini/antigravity/brain/cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6/scratch/sp13b_author_verification_pack/AUTHOR_VERIFICATION_WORKBENCH_LOCAL.html`
  - **Missing-Pages & `VPK_07` Supplement Workbench (NEW):** `C:/Users/tmpph/.gemini/antigravity/brain/cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6/scratch/sp13b_author_verification_pack/AUTHOR_VERIFICATION_SUPPLEMENT_MISSING_PAGES.html` (embeds `周市 p.151`, `青浦 p.166`, `青浦 p.183`, `青浦 p.191`, `松江 p.4`, and verbatim `V01`/`X01`/`X02` HTML passages).
