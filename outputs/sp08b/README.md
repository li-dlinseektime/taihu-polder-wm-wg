# SP-08B Core Production Outputs & Reproducibility Guide

Baseline: `sp-07d-b-validation@58af67124f752c91d913e942daa2e091fdb64bbc`  
Branch: `sp-08b-core-production`

## Dependencies
- Python 3.12+ (standard library for validation & CSV derivation; `matplotlib` for editable SVG/PNG figure rendering; `lxml` for legacy SP-07B tests).

## Reproducible Commands (PowerShell, repository root)
```powershell
# Full run with optional read-only TAIHU_RAW on-disk SHA-256 verification
$env:TAIHU_RAW = 'G:\path\to\原始资料库（SP-07）'
python scripts/sp08b/run_sp08b.py

# Offline / CI run without local raw archive (gracefully skips disk hashing)
Remove-Item Env:TAIHU_RAW -ErrorAction SilentlyContinue
python scripts/sp08b/run_sp08b.py

# Run all repository unit tests (SP-07B + SP-07D-B + SP-08B = 28 tests)
python -m unittest discover -s tests -v
```

## Outputs
- `jiangping_timeline_lineage.csv`: Qingpu Jiangping 1999–2000 dual-track WM/WG/lineage timeline + post-2000 missing stop-line (`ISS_08B_01`).
- `shengxi_events_funding.csv`: Shengxi 1958–1999 milestones, 1976 4-source funding (35.66 10k CNY), Jiangping 2000 share contrast (744.6 10k CNY), and township agency context.
- `zhoushi_stations_comparison.csv`: 1999 comparable active station ownership counts (all & drainage-capable).
- `zhoushi_cost_panel.csv`: 1989–1999 Zhoushi Genglou & Miaojing dual-scale nominal cost & irrigated area panel (88 points).
- `contemporary_mechanisms.csv`: Independent contemporary mechanism contrasts separated by `realization_status` (`reported_action`, `prescribed`, `planned`, `contracted`).
- `fit_assessment_matrix.csv`: 4-dimension Proposition–Data–Judgement–Limit matrix (9 entries, zero composite scores, all `reviewer_status=unreviewed`).
- `conflicts_and_limits.csv`: Consolidated SP-07D-A + SP-08B source conflicts, missing records, and boundaries.
- `source_audit_sp08b.csv`: Authorized source identifiers & SHA-256 verification status (zero private drive links).
- `fig1_jiangping_timeline_lineage.svg` / `.png`, `fig2_shengxi_zhoushi_profiles.svg` / `.png`, `fig3_fit_and_contemporary_matrix.svg` / `.png`: Editable vector SVGs (`svg.fonttype='none'`) and PNGs rendered directly from the CSVs above.

## Failure & Resolution Log
1. First execution of `run_sp08b.py` failed frozen v0.2 validator on `observations/OBS_08B_JP_001: price_basis` because v0.2 requires `"unknown"` (not `null`) for non-monetary observations. Resolved by setting non-monetary `price_basis="unknown"` in `data/sp08b_core/delta/observations.jsonl`.
2. First execution of `test_sp08b.py` flagged the domain string literal inside `run_sp08b.py`'s sanitizer check itself. Resolved by distinguishing URL leakage checks in `.py` files vs strict domain bans across all data, CSV, JSON, and Markdown deliverables.
3. Targeted single-round public search for Jiangping post-2000 operation/cost-sharing/flood logs (`shqp.gov.cn`, `swj.sh.gov.cn`, `gov.cn`) returned no verifiable records; per SP-08A, stopped searching and logged `ISS_08B_01`.
