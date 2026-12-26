# SP-15C Consistency, Bilingual Parity, and Quality Control Report

- **Target Manuscript:** `docs/MANUSCRIPT_v4.1_EN.md`
- **Bilingual Deliverables:**
  - `docs/MANUSCRIPT_v4.1_BILINGUAL.md` (strict 1:1 English–Chinese Markdown source)
  - `outputs/sp15c/MANUSCRIPT_v4.1_READING_EDITION.html` (self-contained interactive HTML reading edition, 11.34 MB, embedding all 10 SP-15B v4 figures)
  - Offline local author copy: `E:\RISILIENCE RESEARCH desktop\SPAPER\SP15C_Author_Ready_Edition\MANUSCRIPT_v4.1_READING_EDITION.html` (+ `MANUSCRIPT_v4.1_EN.md`)
- **Automated Metrics Artifact:** `outputs/sp15c/sp15c_qc_metrics.json`

## 1. Manuscript v4.1 Editorial & Scientific Hygiene Audit

| Check Item | Rule / Criterion | Result | Status |
| :--- | :--- | :--- | :---: |
| Abstract length | Target ≤ 300 words (journal standard) | **290 words** (down from 344 in v4) | PASS |
| Main prose length (Sections 1–7, excl. Tables) | Concise full-length research article | **8,975 words** (11,393 incl. 5 Tables) | PASS |
| Internal task-management / HTTP / sign-off phrases in main narrative | 0 hits for `HTTP`, `404`, `sign-off`, `package`, `12/12`, `seven baseline`, `five incremental`, `in this revision`, `supervisor`, `auditable`, `unit test`, `SHA-256`, `SP-\d+`, `REL_D_`, `EV_`, `Research Lead`, `Research Owner`, `zero numeric discrepancies` | **0 hits** | PASS |
| Internal doc codes in Main Text & Table 3 | 0 hits for `M00-02`, `M04`, `M05`, `M10`, `X03`, `X04`, `C1` (excl. `Fig. 5C1` panel label) | **0 hits** | PASS |
| Zhoushi autonomy/compatibility calibration | Explicit statement across Abstract, Table 2, §4.3.2, §5.1, §7 | Confirmed in all 5 locations | PASS |
| Unit & observation-cutoff guardrails | 0 hits for `1,173.34 million`, `493.50 million`, `2011–2028` | **0 hits** | PASS |
| Reference & citation parity | All 63 references cited in text; references verbatim identical to v4 | **63 / 63 cited (`0` uncited)** | PASS |

## 2. Figure, Table, and Supplementary Data Consistency Check

All figure numbers, captions, and numerical anchors in `docs/MANUSCRIPT_v4.1_EN.md` were cross-checked against the frozen SP-15B figure bundle (`outputs/sp15b/figures/*_v4.png`), figure manifest (`outputs/sp15b/sp15b_figure_data_manifest.csv`, 10 rows), figure datasets (`outputs/sp15b/figure_data/`, 14 CSVs), and supplementary tables (`outputs/sp15b/supplementary/Table_S1`–`Table_S6b_v4.csv`).

| Asset Group | Expected Count | Verified Count | Key Consistency Details | Status |
| :--- | :---: | :---: | :--- | :---: |
| Main Figures (`Fig. 1`–`Fig. 7`) | 7 | **7** | All 7 referenced in text (`[Insert Fig. 1–7]`), captioned verbatim, and embedded in HTML from `outputs/sp15b/figures/fig{1..7}_*_v4.png` | PASS |
| Supplementary Figures (`Fig. S1`–`Fig. S3`) | 3 | **3** | All 3 referenced in text & Supplementary Materials and embedded in HTML from `outputs/sp15b/figures/figS{1..3}_*_v4.png` | PASS |
| Main Tables (`Table 1`–`Table 5`) | 5 | **5** | Exact dimensions: Table 1 (`8×5`), Table 2 (`6×5`), Table 3 (`6×6`), Table 4 (`6×3`), Table 5 (`4×4`) = **140 bilingual cells** | PASS |
| Supplementary Tables (`Table S1`–`S6b v4`) | 7 CSVs | **7 CSVs** | `S1` (24 rows), `S2` (15 rows), `S3` (55 rows), `S4` (20 rows), `S5` (33 rows), `S6a` (31 rows: 30 active + 1 retired Zhuanglou), `S6b` (11 rows, 88 cells) | PASS |
| Key Numerical Anchors (EN ↔ ZH ↔ CSV) | 23 anchors | **23 / 23** | `746.93`, `7.446`, `180.2`, `356,600`, `214,000`, `33.2%`, `26.8%`, `14/15`, `4/5`, `11.73`, `4.94`, `42.1%`, `15.48%`, `132.7`, `6,175`, `5,643`, `2,106`, `11,486`, `3.00`, `2.8`, `13.82`, `1,842`, `505` — **0 missing** | PASS |

### Minor Visual/Cosmetic Observation (Non-Substantive, Logged Transparently)

- Inside frozen SP-15B `outputs/sp15b/figures/fig7_baihe_2026_nested_governance_v4.png` (lower-middle red status card), one factual archival note still reads `"portal URLs now return HTTP 404"`. Because SP-15C preserves frozen SP-15B figures untouched and this note records factual portal status matching Supplementary Note S1, it is NOT a scientific error; during final journal-submission formatting (post-author review), the author may optionally soften that single line inside the SVG/PDF source to `"portal URLs no longer publicly accessible"` to match the prose wording in §4.4 and Fig. 7 caption.

## 3. Strict 1:1 Bilingual Edition & Interactive HTML Verification

| Verification Metric | Result | Status |
| :--- | :--- | :---: |
| Total parsed manuscript blocks | **222** (`159` pre-Reference blocks `B000`–`B158` + `63` Reference blocks) | PASS |
| Pre-Reference blocks translated 1:1 | **159 / 159 (100%)** (`0` missing, `0` extra) | PASS |
| Paragraphs & list items parity (EN vs. ZH) | **118 EN == 118 ZH** | PASS |
| Bilingual table cells parity (EN vs. ZH) | **140 EN == 140 ZH** across 5 tables | PASS |
| Embedded base64 PNG figures in HTML | **10 / 10** (`Fig. 1–7` + `Fig. S1–S3`) | PASS |
| Annotatable blocks (paragraphs, tables, main figures) | **130 blocks** with `localStorage` persistence & tag selector | PASS |
| Terminology & reading companion separation | **16 glossary entries + 8 chapter companion notes** isolated in slide-out drawer (zero mixing into 1:1 formal text); figure tips toggleable via toolbar | PASS |
| Embedded JavaScript syntax check (`node --check`) | Exit code `0` (0 syntax errors) | PASS |
| Functional author-note export test (Node headless harness) | `buildExportPayload('md')` & `buildExportPayload('json')` verified PASS | PASS |

## 4. Frozen Baseline & Copyright Safety Verification

- `docs/MANUSCRIPT_v4_EN.md`, `docs/MANUSCRIPT_v3.1_EN.md`, `docs/MANUSCRIPT_v3_EN.md`, `docs/MANUSCRIPT_v2_EN.md`, `docs/MANUSCRIPT_v1*.md`: **0 modifications**.
- `data/`, `outputs/sp08b/`–`outputs/sp15b/`, `main`: **0 modifications**.
- Copyrighted gazetteer scans or private raw PDFs in Git workspace: **0 files**.
- **Substantive Scientific Issues Discovered in SP-15C:** **None.** No escalation to Research Lead for scientific redesign is required; manuscript and bilingual edition are ready for author-led journal writing and final editing.
