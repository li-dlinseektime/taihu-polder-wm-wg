# SP-16A Quality Control & Reproducibility Report

- **Branch:** `sp-16a-publication-benchmarking` (created from exact baseline `6478f0ec31eb43fd50cdae6bcc87f5081beeb554`)
- **Audit Date:** `2026-12-26`
- **Frozen Baseline Protection:** Zero edits to `docs/MANUSCRIPT_v4.1_EN.md`, `docs/MANUSCRIPT_v4_EN.md`, earlier manuscripts, `data/`, `outputs/sp08b`–`sp15c/`, or `main`.

## 1. Corpus & Full-Text Compliance Audit

| Check Item | Target / Rule | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| Initial screening pool size | ~25–40 studies | **36 studies** (incl. all **8/8 seed studies**) | PASS |
| Deep benchmarking full-text corpus | ~12–15 papers, 100% full-text verified | **15 full-text papers (`BM01`–`BM15`) + 1 frozen `OUR_V4_1` = 16 rows** | PASS |
| Abstract-only papers included in deep corpus | 0 allowed (SP-16A §6.2) | **0** (15 paywalled/403 papers transparently logged as excluded in `literature_screening.csv`) | PASS |
| Candidate journal coverage in deep corpus | All 5 mandatory journals + optional related | **ESP (3), IJWRD (2), Water International (2), Water Policy (2), Water Alternatives (4), Ecology & Society (2)** | PASS |
| Challenging benchmarks retained | Must include stronger fieldwork/theory studies | Confirmed (`BM04` 97 interviews, `BM06` 1,052 surveys, `BM08` 6-yr fieldwork, `BM10` 30 villages, `BM12` 2026 Red River Delta polder SLB ethnography, `BM14` SRSG, `BM15` 132 interviews + GitHub code) | PASS |
| Unreported fields integrity | Marked `not reported` (zero guessing) | Checked across `benchmark_matrix.csv` (e.g., exact interview N in `BM02`, `BM08`, `BM10`, `BM11`) | PASS |
| Evidence ledger traceability | Every major judgment linked to DOI/URL & locator | **22 JSONL entries** in `benchmark_evidence_ledger.jsonl` | PASS |
| Journal policy source stratification | Separate official vs. third-party vs. unverified | All **6 journals** in `journal_requirements.csv` explicitly split official, third-party, and unverified facts | PASS |
| Copyright & privacy safety | Zero copyrighted PDFs/full-texts/scans in Git | All downloaded OA PDFs/XMLs kept strictly outside repo in scratch cache; `outputs/sp16a/` holds metadata/summaries only | PASS |

## 2. README & Automated Test Execution Log

- **Executed:** `python -B -m unittest discover -s tests -v` (all inherited tests across SP-07D through SP-15C + new `tests/test_sp16a.py`).
- **Not Executed & Reason:** `python src/pilot.py` (listed in historical SP-07B `README.md`) was **intentionally NOT run**, because per `README.md` (`重跑覆盖派生证据、谱系、匹配及复算表`) and SP-16A §11 (`不得为了测试而覆盖冻结数据`), running `pilot.py` would overwrite frozen upstream SP-07B/08B derived data tables. All read-only verification tests run cleanly without touching frozen data.
