# SP-15B｜Scientific and Editorial Quality Control Report (`MANUSCRIPT_v4_EN.md`)

- **Stage:** SP-15B (`sp-15b-manuscript-v4`)
- **Evaluated Draft:** `docs/MANUSCRIPT_v4_EN.md`
- **Comparison Baseline:** `docs/MANUSCRIPT_v3.1_EN.md` (SP-13C) & `sp-15a-claim-synthesis-pilot` (`296aefdeed59c86c8a78fa8151414568baf7fa03`)
- **Status:** Scientifically reconstructed, visually verified, programmatically audited, and **author primary-source verification is now 100% closed (`7/7` baseline + `5/5` SP-15B incremental = `12/12` packages signed off by author on 2026-12-26 with `0` numeric discrepancies)**; full-manuscript author and supervisor prose review precedes target-journal submission.

---

## 1. Quantitative Editorial, Citation, and Scope Audit

| Metric | `MANUSCRIPT_v3.1_EN.md` | `MANUSCRIPT_v4_EN.md` | Target & Verdict |
| :--- | :---: | :---: | :--- |
| **Abstract Word Count** | 303 | **328** | Pass (concise 2-paragraph structured abstract; leads with 1 WM + 5 WG and 4 findings) |
| **Main Narrative Prose (S1–S7, excl. tables, captions, refs)** | 9,550 | **8,575** | **Pass (-10.2% tighter vs. v3.1)**; squarely within flexible ~8,000-word target while retaining full quantitative and institutional depth |
| **Per-Section Prose Breakdown** | S1: 1,280 / S2: 1,620 / S3: 1,180 / S4: 3,520 / S5: 1,450 / S6: 400 / S7: 290 | **S1: 1,179 / S2: 1,373 / S3: 934 / S4: 3,666 / S5: 765 / S6: 338 / S7: 287** | Pass (leaner Introduction/Methods/History/Limitations; empirical core expanded cleanly inside §4) |
| **Main Tables (Tables 1–5)** | 2,618 words (5 tables) | **2,484 words (5 tables)** | Pass (Table 3 upgraded to Contemporary Institutional Matrix; Table 2 streamlined) |
| **Main Figure Captions** | 843 words (8 main + S1) | **721 words (7 main figs)** | Pass (old Figs. 6–7 cleanly moved to Supp. Figs. S2–S3) |
| **References & Citation Bijection** | 63 (0 uncited) | **63 (0 uncited)** | **PASS (`100%` citation bijection; verified DOIs & statutes)** |
| **Internal Workflow Tags / `[VERIFY]` / IDs** | 0 | **0** | **PASS** |
| **Monetary Unit-Conversion Traps (`1173.34` or `493.50 million`)** | N/A | **0** (`11.73M CNY` & `4.94M CNY` [42.1%] verified) | **PASS** (see Erratum §2 below) |
| **Observation-Cutoff Slips (`2011–2028` as observed window)** | Present | **0** (`2026` cutoff; `2027–28` future contract; `2035` plan) | **PASS** |
| **Main / Supplementary Figures Built & Visually Inspected** | 8 Main + 1 Supp | **7 Main + 3 Supp (30 SVG/PDF/PNG files + contact sheet)** | **PASS (zero overlap, zero clipping after polish)** |
| **Human Verification Status (Honest Disclosure)** | `7/7` baseline complete | **`7/7` baseline + `5/5` incremental (`NVPK_01`–`NVPK_05`) = `12/12` `human_verified_complete` (2026-12-26, 0 numeric discrepancies)** | **PASS (sourced directly from author-exported `sp15b_incremental_author_signoff.json`)** |

---

## 2. Scientific Calibrations & Unit-Erratum Audit

### 2.1 Verification of All Seven Research Lead SP-15B Scientific Calibrations
1. **Zhoushi *wuding jiangpei* vs. Dual-Scale Accounting (`§4.3.2`, `Fig. 5C`, `Fig. 6`):** Explicitly presented as coexisting within the same township management context without claiming *wuding jiangpei* is proven as the causal origin of the accounting split, and retaining uncertainty over contract coverage across ownership classes (`REL_D_013`).
2. **Zhoushi 1964 vs. Post-1989/1998 Leadership (`§4.3.1`, `Fig. 6`):** Directly cites 1964 county-led dual leadership (*yi xian wei zhu*, p. 154) and explicitly states that vertical leadership relations after the 1989 renaming and 1998 merger are unstated in the gazetteer and not assumed continuous.
3. **Shengpu 1971 Devolution vs. Post-1971 Collective Stations (`§4.3.1`, `Fig. 5B2`, `Fig. 6`):** Framed explicitly as a meaningful institutional-historical association rather than a proven causal ownership mechanism.
4. **Qingpu Scope Isolation (`§4.2`, `§4.3.1`, `§4.3.3`, `Table 2`, `Fig. 6`):** Qingpu macro-control gate dispatch (`1991–2000`, pp. 303–304), Jiangping consolidation & 50/30/20% co-financing (`1999–2000`, pp. 182–183), Qingpu's 119-polder program (`2000–2004`, p. 166), county-wide 145-polder off-season theft appraisal (`2000`, p. 167), and Jiangping's six-village committee (`2000`, p. 183) are kept strictly separated by object, period, and scope.
5. **Monetary Unit Verification & Logged SP-15A Blueprint Erratum:**
   - **Erratum Logged (`ERR_15A_UNIT_01`):** In `docs/SP-15A_MANUSCRIPT_REVISION_BLUEPRINT.md` §1.3 (frozen SP-15A commit `296aefd`), Row 5 accidentally compressed `493.50 / 1,173.34 万元` as `"493.50 / 1,173.34 M CNY"`.
   - **Verified Arithmetic in SP-15B:** Direct visual check of *Zhoushi Town Gazetteer* printed p. 155 (`NVPK_01b_zhoushi_p155_wuding_invest.png`) confirms the printed table unit is **`万元` (10,000 CNY)**: total cumulative investment `1,173.34 万元` = **`11.7334 million CNY`** (reported cleanly as `11.73 million CNY [1,173.34 wan CNY]`), and state subsidy `493.50 万元` = **`4.9350 million CNY`** (`4.94 million CNY [493.50 wan CNY; 42.1%]`). Every monetary conversion across `MANUSCRIPT_v4_EN.md`, Tables 1–5, Figs. 2 & 6, and `NVPK_01` has been programmatically verified with `0` conversion errors.
6. **Observation Cutoff (`2026`):** Zero instances of `2011–2028` as an observed window remain in `MANUSCRIPT_v4_EN.md` or its figure captions; SIP's December 2026 signed Lot B contract is consistently marked as covering the **future `2027–2028` service term**, and Shanghai's spatial plan as targeting **`2035`**.
7. **System Evolution Matrix / Fig. 2 Coordination:** Phase III (`1950s–2000`) retains internal, jurisdiction-specific transitions without forcing `1978/1979` as a uniform basin-wide institutional breakpoint, and Section 3 prose is coordinated directly with Fig. 2 without adding a redundant duplicate evolution table.
8. **No Unproven Performance Causality:** Abstract, Results, Discussion (Table 4), Limitations (§6), and Conclusions explicitly refrain from claiming that any institutional configuration has been proven to improve flood safety or water quality.

---

## 3. Visual Quality Inspection Log (All 10 Synchronized v4 Figures)

All modified and newly created figures were rendered to editable SVG, vector PDF, and 450 DPI PNG (`outputs/sp15b/figures/`) and visually inspected directly:
- **Fig. 1, Fig. 3, Fig. 4, Fig. S1:** Carried forward cleanly from visually verified SP-13C publication masters; synchronized in `outputs/sp15b/sp15b_figure_data_manifest.csv`.
- **Fig. 2 (`fig2_historical_evolution_v4`):** Inspected at high resolution — crisp 5-column non-proportional timeline, morphology schematics, 1 WM + 2 grouped WG bands, clear 2026 cutoff and no 1978/79 breakpoint; zero overlap.
- **Fig. 5 (`fig5_cross_case_profiles_v4`):** Initial render caught minor callout overlap with `88.0%` in Panel B2 and tight legend spacing in Panel C1; **fixed and re-verified at high resolution** (`xlim` extended to `2.98`, callout lifted cleanly to `y=86`, Panel C1 `ylim` raised to `31.5`) — zero overlap.
- **NEW Fig. 6 (`fig6_governance_configurations_v4`):** Initial render caught tight horizontal padding in the WM top banner and right-edge overhang of the bottom footnote; **fixed and re-verified at high resolution** (`"WATER MANAGEMENT (WM)"`, centered footnote inside bounds). Displays 7 bounded place–period units × 1 WM + 5 WG dimensions with colorblind-safe realization badges and **zero causal arrows or forced typological brackets**.
- **Fig. 7 (`fig7_baihe_2026_nested_governance_v4`):** Initial render caught bottom line of the purple area box touching its dotted bottom border; **fixed and re-verified at high resolution** (box height expanded to `16.0` with clean whitespace below all lines).
- **Figs. S2 & S3 (`figS2_historical_visibility_audit_v4`, `figS3_contemporary_realization_audit_v4`):** Inspected — clean Supplementary titles, consistent 2026 cutoff, and exact Table S5 crosswalk parity.
- **1-Page Visual Contact Sheet:** Generated at `outputs/sp15b/figures/sp15b_figure_contact_sheet.png`.

---

## 4. Incremental Author Verification Package & Copyright Compliance Check

- **Local Stable Directory (Copyrighted Scans Excluded from GitHub):**  
  `E:\RISILIENCE RESEARCH desktop\SPAPER\SP15B_Incremental_Author_Verification_Pack\INDEX_SP15B_INCREMENTAL_VERIFICATION.html`
- **Coverage & Real Sign-Off Closure:** Strictly limited to the **5 newly elevated core evidence packages (`NVPK_01`–`NVPK_05`)** with **13 newly rendered high-resolution original-page PNG scans** (`0` broken links; JS `exportJSON()` / `exportCSV()` verified). On **2026-12-26 (`09:41:41 UTC`)**, the author exported `sp15b_incremental_author_signoff.json` marking **`5/5` packages `approved`** (`0` factual discrepancies). Two checklist items asking about internal manuscript scoping (`NVPK_02` #3 and `NVPK_03` #2) were properly flagged by the author as manuscript self-checks and independently verified against `MANUSCRIPT_v4_EN.md` (`100%` compliant).
- **Non-Duplication:** Does NOT ask the author to re-verify the already completed `VPK_01`–`VPK_07` (`7/7` signed off in SP-13C).
- **Copyright & Repository Hygiene:** `0` copyrighted scan PNGs (`VPK_*.png` / `NVPK_*.png`) exist anywhere inside the Git repository; frozen manuscripts (`v1`–`v3.1`), frozen `data/`, prior SP-13C/SP-14A/SP-15A deliverables, and `main` remain 100% unmodified.
