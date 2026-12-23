"""SP-13C Final Scientific Corrections, Synchronized Figures (v3.1), and Supplementary Tables."""
from __future__ import annotations

import csv
import json
import shutil
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "outputs" / "sp13c"
FIG_DIR = OUT_DIR / "figures"
SUPP_DIR = OUT_DIR / "supplementary"
VPK_DIR = OUT_DIR / "author_verification_package"
for d in (OUT_DIR, FIG_DIR, SUPP_DIR, VPK_DIR):
    d.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 9.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.3,
    "xtick.labelsize": 7.6,
    "ytick.labelsize": 7.6,
})


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def save_fig(fig: plt.Figure, stem: str) -> dict:
    paths = {}
    for ext, kw in [("svg", {}), ("pdf", {}), ("png", {"dpi": 450})]:
        p = FIG_DIR / f"{stem}.{ext}"
        fig.savefig(p, bbox_inches="tight", facecolor="white", **kw)
        paths[ext] = str(p.relative_to(REPO_ROOT)).replace("\\", "/")
    plt.close(fig)
    return paths


# =============================================================================
# 1. DYNAMIC RECOMPUTATION OF RELATION-LEVEL & EXPANDED-ROW COUNTS
# =============================================================================
def recompute_relation_counts() -> dict:
    s3 = read_csv(REPO_ROOT / "outputs" / "sp13b" / "supplementary" / "Table_S3_full_wm_wg_paired_relations_v3.csv")
    row_by_cls: dict[str, int] = defaultdict(int)
    rel_by_cls: dict[str, set[str]] = defaultdict(set)
    hist_rel: set[str] = set()
    contemp_rel: set[str] = set()
    hist_rows_by_cls: dict[str, int] = defaultdict(int)
    contemp_rows_by_cls: dict[str, int] = defaultdict(int)

    for r in s3:
        cls = r["alignment_status"].strip()
        rid = r["relation_id"].strip()
        is_contemp = (
            r["case_role"].strip() == "contemporary_contrast"
            or r["period_bucket"].strip() == "2022_2028_contemporary_contrast"
        )
        row_by_cls[cls] += 1
        if rid:
            rel_by_cls[cls].add(rid)
            if is_contemp:
                contemp_rel.add(rid)
                contemp_rows_by_cls[cls] += 1
            else:
                hist_rel.add(rid)
                hist_rows_by_cls[cls] += 1

    result = {
        "total_db_rows": len(s3),
        "core_relations_total": sum(len(v) for v in rel_by_cls.values()),
        "core_relations_by_class": {
            "explicit": len(rel_by_cls["paired_explicit"]),
            "bounded_scope": len(rel_by_cls["paired_bounded_scope"]),
            "candidate": len(rel_by_cls["paired_candidate"]),
        },
        "expanded_paired_rows_total": row_by_cls["paired_explicit"] + row_by_cls["paired_bounded_scope"] + row_by_cls["paired_candidate"],
        "expanded_rows_by_class": {
            "paired_explicit": row_by_cls["paired_explicit"],
            "paired_bounded_scope": row_by_cls["paired_bounded_scope"],
            "paired_candidate": row_by_cls["paired_candidate"],
            "wm_only_unpaired": row_by_cls["wm_only_unpaired"],
            "wg_only_unpaired": row_by_cls["wg_only_unpaired"],
        },
        "historical_unique_relations": len(hist_rel),
        "contemporary_unique_relations": len(contemp_rel),
        "historical_paired_rows_by_class": dict(hist_rows_by_cls),
        "contemporary_paired_rows_by_class": dict(contemp_rows_by_cls),
        "contextual_out_of_db_docs": 3,
        "baihe_2026_verified_relations": 3,
    }
    assert result["core_relations_by_class"] == {"explicit": 16, "bounded_scope": 5, "candidate": 4}
    assert result["expanded_rows_by_class"] == {
        "paired_explicit": 24,
        "paired_bounded_scope": 5,
        "paired_candidate": 8,
        "wm_only_unpaired": 13,
        "wg_only_unpaired": 5,
    }
    assert result["historical_unique_relations"] == 18
    assert result["contemporary_unique_relations"] == 7
    return result


# =============================================================================
# 2. SP-13C SCIENTIFIC CORRECTION LOG
# =============================================================================
def build_correction_log() -> list[dict]:
    rows = [
        {
            "corr_id": "CORR_13C_01",
            "part_ref": "Part A.1",
            "location_in_v3": "MANUSCRIPT_v3_EN.md §4.2.3",
            "v3_error_or_issue": "Named Shengxi's two 1959 state-owned stations as 'Yuejin and Dongqiao'.",
            "verified_primary_correction": "Table S6a (EV_H09, Shengpu Town Gazetteer Table 2-3-2) confirms the two 1959 state-owned (guoyou) stations in Shengxi are Yuejin (140 kW, dual drainage-irrigation) and Hongqi (30 kW, pure irrigation).",
            "action_in_v3_1": "Corrected to 'Yuejin and Hongqi' in MANUSCRIPT_v3.1_EN.md §4.2.3.",
        },
        {
            "corr_id": "CORR_13C_02",
            "part_ref": "Part A.2",
            "location_in_v3": "MANUSCRIPT_v3_EN.md §4.2.3",
            "v3_error_or_issue": "Stated the six post-1971 collective stations in Shengxi were built in '1975–1987'.",
            "verified_primary_correction": "Table S6a confirms the six post-1971 collective stations have initial build years spanning 1974–1985 (Xiangyang 1974, Wangfang 1974, Qingxi 1976, Gupu 1976, Chuangxin 1977, Shengxi 1985).",
            "action_in_v3_1": "Corrected to '1974–1985' in MANUSCRIPT_v3.1_EN.md §4.2.3.",
        },
        {
            "corr_id": "CORR_13C_03",
            "part_ref": "Part A.3 & A.7",
            "location_in_v3": "MANUSCRIPT_v3_EN.md §2.4, §4.3; Fig. 6 footnote; Fig. 7 Row 4 & Row 7; Table S5",
            "v3_error_or_issue": "Conflated relation-level and expanded-row counts in prose; Fig. 6 footnote cited '19 relations' (double-counting REL_D_008 across Groups 5 & 6); Fig. 7 Row 4 grouped candidate link REL_D_015 alongside explicit rule REL_D_016.",
            "verified_primary_correction": "Recomputed directly from Table S3: 25 core relations = 16 explicit, 5 bounded_scope, 4 candidate; expanding to 37 paired rows (24 explicit, 5 bounded_scope, 8 candidate) + 18 one-sided rows (13 WM, 5 WG) = 55 total DB rows. Historical = 18 unique relations (26 paired rows; REL_D_008 spans Groups 5 & 6). Contemporary = 7 unique DB relations (11 paired rows) + 3 contextual docs + 3 Baihe 2026 PDF relations; REL_D_015 (Shanghai 2023 applicability to historical Jiangping) separated into candidate tier (Row 7) while Shanghai 2023 voluntary technical guide text remains in Row 4.",
            "action_in_v3_1": "Updated §2.4, §4.3, Fig. 6, Fig. 7, and Table_S5_relation_row_figure_reconciliation_v3_1.csv with exact provenance and non-conflated counts.",
        },
        {
            "corr_id": "CORR_13C_04",
            "part_ref": "Part A.4",
            "location_in_v3": "Fig. 7 Row 7 & footnote; Table S5",
            "v3_error_or_issue": "Labeled Qingbai Fu [2022] No. 12 as 'Legacy Baihe 2022 Draft'.",
            "verified_primary_correction": "Qingbai Fu [2022] No. 12 was a formally issued official emergency plan (promulgated 22 June 2022) whose government portal URLs subsequently returned HTTP 404 upon 2026 supersession; it was NOT a draft.",
            "action_in_v3_1": "Relabeled in Fig. 7, Fig. 8, Table S5, and MANUSCRIPT_v3.1_EN.md as 'Superseded Baihe 2022 Official Plan (formerly issued; HTTP 404, unarchived)'.",
        },
        {
            "corr_id": "CORR_13C_05",
            "part_ref": "Part A.5",
            "location_in_v3": "Fig. 8 lower-right panel",
            "v3_error_or_issue": "Labeled Jiangping's 746.93 ha figure as '2000 as-built (Gazetteer)'.",
            "verified_primary_correction": "Qingpu Water Conservancy Gazetteer (2006, p. 182 verbatim) defines 746.93 ha as the end-1999 pre-consolidation regional total area baseline ('该地区总面积746.93公顷……以上为1999年末资料'), not a post-completion as-built survey.",
            "action_in_v3_1": "Corrected in Fig. 8 and MANUSCRIPT_v3.1_EN.md to 'End-1999 pre-consolidation baseline (Gazetteer): 746.93 ha (≈11,204 mu)'.",
        },
        {
            "corr_id": "CORR_13C_06",
            "part_ref": "Part A.6",
            "location_in_v3": "Table_S1_source_catalog_v3.csv (Rows 16 & 23, missing H05)",
            "v3_error_or_issue": "Row 23 (M11_BAIHE_2026) had blank metadata columns (family, epistemic_nature, date, public locator, notes); Row 16 (H00-04 Songjiang) retained unconfirmed imprint string; H05 cited in S4 OUT2_17 lacked an S1 entry.",
            "verified_primary_correction": "Completed M11_BAIHE_2026 with exact official title '关于印发《白鹤镇防汛防台专项应急总体预案》的通知（青白府〔2026〕15号）', issue/publish dates (2026-06-30 / 2026-07-13), notice URL + PDF URL, SHA-256, and internal 8-vs-9 Tier-2 polder discrepancy; updated H00-04 Songjiang to 1993-09 (Shanghai Scientific & Technical Publishers, ISBN 7-5323-3302-7/S·369); added H05 entry.",
            "action_in_v3_1": "Delivered in Table_S1_source_catalog_v3_1.csv.",
        },
        {
            "corr_id": "CORR_13C_07",
            "part_ref": "Part A.7 & GPT M5/M6/M7/M8/M9",
            "location_in_v3": "MANUSCRIPT_v3_EN.md §§1–6; Table 1–5; Fig. 6–7",
            "v3_error_or_issue": "SIP Mar 2025 60% merged repair + automation & cited 2026 procurement area/station count without distinction; Shanghai 2023 Guidelines omitted voluntary preamble ('全文推荐'); Typhoon Zhujiecao lacked official English name 'Co-may'; Fig. 6 Group 6 combined Sangtian 4 village stations with 1999 Miaojing pure-irrigation ratio; Liu & Cai modulus/urban-share reporting nuances, Shanghai Table 3.1-2 zonal heterogeneity, Sangtian 1963 winter mobilization, Shengpu 1999 52-sluice repair & town-wide 17/22 sensitivity check, and Dutch Stb. 2022, 518 / Bkl Art. 5.37 details needed integration.",
            "verified_primary_correction": "Integrated all primary-checked calibrations cleanly into MANUSCRIPT_v3.1_EN.md, Tables 1–5, Figs. 6–8, and Table S5.",
            "action_in_v3_1": "Completed across MANUSCRIPT_v3.1_EN.md and SP-13C figures/tables.",
        },
        {
            "corr_id": "CORR_13C_08",
            "part_ref": "Part C (Editorial Calibration)",
            "location_in_v3": "MANUSCRIPT_v3_EN.md full prose",
            "v3_error_or_issue": "Used 'orthogonal analytical dimensions', 'path-dependent structural diversity', generalized 'construction–O&M asymmetry', overly prescriptive IWRM recommendations, and repetitive self-evaluative adjectives ('verified', 'calibrated', 'strictly', 'transparently', 'explicitly').",
            "verified_primary_correction": "Reframed to 'complementary analytical dimensions', 'jurisdiction-specific institutional diversity' with historical explanatory clues, scoped O&M observations without asserting universal basin law, conditional governance options in §5.2/Table 4, separated regional Dutch water taxes from national Delta Fund in §5.3/Table 5, and pruned self-evaluative adjectives & redundant fact repetition.",
            "action_in_v3_1": "Completed throughout MANUSCRIPT_v3.1_EN.md.",
        },
    ]
    write_csv(OUT_DIR / "sp13c_scientific_corrections.csv", list(rows[0].keys()), rows)
    return rows


# =============================================================================
# 3. SYNCHRONIZED FIGURES (v3.1: COPY FIGS 1–5 & S1 FROM SP-13B; RE-RENDER CALIBRATED FIGS 6–8)
# =============================================================================
def build_v3_1_figures() -> dict:
    manifest = {}
    sp13b_figs = REPO_ROOT / "outputs" / "sp13b" / "figures"
    for stem in [
        "fig1_study_area",
        "fig2_historical_evolution",
        "fig3_regional_transformation",
        "fig4_jiangping_event",
        "fig5_cross_case_profiles",
        "figs1_external_hydrodynamic_model",
    ]:
        paths = {}
        for ext in ("svg", "pdf", "png"):
            src = sp13b_figs / f"{stem}.{ext}"
            dst = FIG_DIR / f"{stem}.{ext}"
            shutil.copy2(src, dst)
            paths[ext] = str(dst.relative_to(REPO_ROOT)).replace("\\", "/")
        manifest[stem] = paths

    manifest["fig6_historical_wm_wg_synthesis"] = draw_v3_1_fig6()
    manifest["fig7_contemporary_mechanisms"] = draw_v3_1_fig7()
    manifest["fig8_baihe_nested_governance"] = draw_v3_1_fig8()
    return manifest


def draw_v3_1_fig6() -> dict:
    """SP-13C calibrated Fig. 6: exact non-conflated relation/row counts, cross-jurisdiction cue, Sangtian mixed record."""
    groups = [
        ("1. Capital Consolidation Projects\n(Shengxi 1976, Jiangping 2000, Sangtian)",
         "Explicit pairing\n(4 rel., 8 rows)", "Construction\nreported", "Mixed: Shengxi/JP built;\nSangtian 1963 merge & 1960s\nminimal → 1976 rebuild", "#2563eb", "#0d9488", "#d97706"),
        ("2. Jiangping 6-Village Consolidation\n(Qingpu, 1999–2000)",
         "Explicit pairing\n(3 rel., 3 rows)", "Committee formed;\npost-2000 logs\nunrecorded", "Design 180.2 mm/24h;\n2000 crop/factory report;\npost-2000 unrecorded", "#2563eb", "#64748b", "#d97706"),
        ("3. Qingkun Regional Boundary Dike\n(7.1 km separate regional works)",
         "Explicit pairing\n(1 rel., 1 row)", "Completed\n(>0.8M CNY)", "Separate regional dike\n(excl. from JP 7.446M)", "#2563eb", "#0d9488", "#94a3b8"),
        ("4. Early Xietang Small-Polder Repair\n(1950 pre-transfer context)",
         "Explicit pairing\n(1 rel., 1 row)", "Relief work\nreported", "Isolated from Sangtian\n(1959 transfer boundary)", "#2563eb", "#0d9488", "#94a3b8"),
        ("5. 1999 Drainage-Capable Stations\n(Miaojing, Genglou & Shengxi)",
         "Explicit pairing\n(3 rel.*, 5 rows)", "1991/95 town\nmobilization;\ndispatch unrec.", "Zhoushi 1999 town breach\n(town context, not polder\nstation attribution)", "#2563eb", "#64748b", "#d97706"),
        ("6. Pure-Irrigation Stations\n(Miaojing 1999; Sangtian village)",
         "Explicit pairing\n(2 rel.*, 2 rows)", "Miaojing 6/7 coll.;\nSangtian 4 village\n(1999 status unrec.)", "No independent yield or\nwater-efficiency audit", "#2563eb", "#94a3b8", "#94a3b8"),
        ("7. Zhoushi Dual-Scale Cost Panel\n(1989–1999 nominal fee vs. kWh/mu)",
         "Ledger fact + 1\ncandidate link (2 rows)", "Tariff edicts\nunrecorded", "Observed +0.12/+0.03/0.00\nnominal spread vs. kWh/mu\n(pricing cause candidate)", "#dc2626", "#94a3b8", "#d97706"),
        ("8. Routine O&M & Canal Custody\n(Shengpu/Zhoushi; cross-county Qingpu)",
         "Upper-tier rules\n(4 rel., 4 rows)", "Shengpu ditch O&M\n& 52 sluices (1999);\nZhoushi rules", "Cross-county evidence:\nQingpu 2000 off-season\nneglect/theft (145 polders)", "#7c3aed", "#0d9488", "#dc2626"),
    ]

    fig, ax = plt.subplots(figsize=(12.8, 7.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.15, len(groups) + 0.5)
    ax.axis("off")

    cols = [(0.5, 34.5, "Historical Unit / Governance Task Group (1950–2000)"),
            (36.0, 17.5, "1. Structural Alignment"),
            (54.5, 20.5, "2. Operational Practice"),
            (76.0, 23.5, "3. Outcome / Context Record")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(groups) - 0.55), cw, 0.52, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(groups) - 0.29, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (label, s_txt, o_txt, out_txt, c1, c2, c3) in enumerate(groups):
        y = len(groups) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.92, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.text(1.2, y + 0.46, label, va="center", fontsize=7.4, fontweight="bold", color="#1f2937")
        for cx, cw, txt, col in [(36.0, 17.5, s_txt, c1), (54.5, 20.5, o_txt, c2), (76.0, 23.5, out_txt, c3)]:
            is_missing = col == "#94a3b8"
            ls = "--" if is_missing else "-"
            fc_cell = "#ffffff" if is_missing else col + "18"
            ax.add_patch(FancyBboxPatch((cx + 0.4, y + 0.08), cw - 0.8, 0.76, boxstyle="round,pad=0.05,rounding_size=0.12",
                                        fc=fc_cell, ec=col, lw=1.0, ls=ls))
            ax.text(cx + cw/2, y + 0.46, txt, ha="center", va="center", fontsize=6.7, color="#1f2937")

    ax.text(0.5, -0.98, "*Summarizes 18 unique historical core relations (13 explicit, 4 bounded-scope, 1 candidate) expanding to 26 paired rows (Miaojing station relation spans Groups 5 & 6).\nDashed cells denote unrecorded archival evidence rather than low institutional fit; complete ID-level crosswalk in Supplementary Table S5.",
            fontsize=6.9, color="#4a5568", style="italic")
    return save_fig(fig, "fig6_historical_wm_wg_synthesis")


def draw_v3_1_fig7() -> dict:
    """SP-13C calibrated Fig. 7: exact Baihe 2022 official-unarchived status, REL_D_015 in candidate tier, SIP repair scope."""
    rows = [
        ("1. Statutory Baseline", "Contextual Statute\n(National decree)", "Taihu Basin Regulations\nArts. 39–40 & 45 (Decree No. 604, 2011)",
         "Binding national framework; aggregate\n1997–2020 trends do not test compliance", "#1e3a8a"),
        ("2. Reported Consultation", "Paired Database\n(1 explicit rel., 1 row)", "Wujiang Yunxi Urban Polder\nPost-Typhoon Co-may Review (Aug 2025)",
         "Single problem-triggered multi-tier review;\ndistinct from standing mechanism or dispatch", "#0f766e"),
        ("3. Reported Repair Progress", "Contextual Agency\nProgress Report", "Suzhou Industrial Park\n31 Gate-Pump Stations (Mar 2025)",
         "60% of pre-flood repair work volume only\n(automation reported separately; ≠ flood outcome)", "#0d9488"),
        ("4. Prescribed Rules &\n    Technical Guides", "1 explicit DB rel. + Guide\n+ Baihe 2026 PDF (3 rel.)", "Shanghai 2023 Voluntary Guide,\nWuxi Xibei 2022, Baihe 2026 Plan*",
         "Formal dispatch triggers & nested duties\n(Shanghai guide voluntary); execution logs unrec.", "#2563eb"),
        ("5. Ex-Ante Plans & Budgets", "1 bounded-scope DB rel.\n+ Contextual Budget", "Shanghai 2023–35 Plan (+15.48% water)\n& Jiaxing Xiuzhou 2024 Targets",
         "Pre-implementation spatial & fiscal targets\n(unverified realization ≠ non-execution)", "#7c3aed"),
        ("6. Signed Future Contract", "Paired Database\n(1 explicit rel., 2 rows)", "Suzhou Industrial Park Lot B O&M\n(33 facilities, 2027–2028 term)",
         "Contract signed Dec 2026 (13.82M CNY);\nservice execution falls in future 2027–2028 term", "#d97706"),
        ("7. Candidate / Unarchived\n    Links", "Paired Database\n(3 candidate rel., 6 rows)", "Shanghai 2023→Jiangping scope;\nXibei Flood–EOD; Baihe 2022 Official Plan†",
         "Scope-candidate links & formerly issued 2022\nplan (HTTP 404, unarchived); excl. from findings", "#dc2626"),
    ]

    fig, ax = plt.subplots(figsize=(13.4, 6.7))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.2, len(rows) + 0.5)
    ax.axis("off")

    cols = [(0.5, 22.0, "Realization State"),
            (23.2, 19.3, "Evidence Provenance"),
            (43.2, 26.8, "Contemporary Instruments (2011–2028)"),
            (70.7, 28.8, "Documented Scope & Interpretive Limit")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(rows) - 0.55), cw, 0.52, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(rows) - 0.29, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (strat, prov, inst, limit_txt, col) in enumerate(rows):
        y = len(rows) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.90, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.add_patch(FancyBboxPatch((0.9, y + 0.10), 21.2, 0.70, boxstyle="round,pad=0.04,rounding_size=0.10",
                                    fc=col + "20", ec=col, lw=1.1))
        ax.text(11.5, y + 0.45, strat, ha="center", va="center", fontsize=7.1, fontweight="bold", color=col)
        ax.text(23.8, y + 0.45, prov, va="center", fontsize=6.8, color="#334155")
        ax.text(43.8, y + 0.45, inst, va="center", fontsize=6.9, color="#1f2937", fontweight="bold")
        ax.text(71.3, y + 0.45, limit_txt, va="center", fontsize=6.7, color="#374151")

    ax.text(0.5, -1.02, "*Baihe 2026 Official Plan (Qingbai Fu [2026] No. 15, archived PDF) sets Qingsong–Jiangping (3.00 m)–Renzi (2.8 m) nesting. †Qingbai Fu [2022] No. 12 was a formally issued official\nplan later removed online (HTTP 404); unarchived text excluded. Covers all 7 contemporary DB relations (11 rows) + 3 contextual documents + 3 Baihe 2026 relations.",
            fontsize=6.8, color="#4a5568", style="italic")
    return save_fig(fig, "fig7_contemporary_mechanisms")


def draw_v3_1_fig8() -> dict:
    """SP-13C calibrated Fig. 8: fixes 746.93 ha to End-1999 pre-consolidation baseline & official Baihe 2022/2026 titles."""
    fig, ax = plt.subplots(figsize=(13.2, 6.5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def box(x, y, w, h, fc, ec, title, lines, ls="-", lw=1.4, title_color="#1a202c"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=0.9",
                           facecolor=fc, edgecolor=ec, linestyle=ls, linewidth=lw)
        ax.add_patch(p)
        ax.text(x + 1.1, y + h - 2.2, title, fontsize=8.3, fontweight="bold", color=title_color)
        for idx, ln in enumerate(lines):
            ax.text(x + 1.1, y + h - 4.5 - idx * 2.15, ln, fontsize=7.05, color="#2d3748")

    box(1.2, 17.5, 56.3, 42.0, "#eef5fb", "#2b6cb0",
        "TIER 1: Qingsong Grand Control Zone (Primary Control Envelope)",
        ["• Regional flood-control zone covering northwestern Baihe Town",
         "• Wusong River perimeter: 2 district-managed + 16 town-managed control pump-gates",
         "• Town totals (§2.3.1): 17,770 mu controlled area; 19 pump-gates (30 units, 30.55 m³/s); 53.3 km dikes"],
        lw=1.6, title_color="#1e4e8c")

    box(3.2, 19.6, 52.3, 28.5, "#dcebf7", "#2c5282",
        "TIER 2: Jiangping Polder (Secondary Polder)  [Pre-Drawdown: 3.00 m]",
        ["• Largest secondary polder in Baihe: 11,486 mu (= 765.73 ha) in 2026 official plan",
         "• Prescribed trigger (§4.4.2): Start pumps to pre-draw interior water level at 3.00 m",
         "• Contrast: 5 smaller Qingsong Tier-2 polders (Hongqi, Caijiabang, Xugou, Weilou,",
         "  Zhoujing) trigger pre-drawdown earlier at 2.90 m due to smaller channel storage"],
        lw=1.4, title_color="#1a365d")

    box(5.4, 21.4, 47.9, 13.8, "#fef5e7", "#c05621",
        "TIER 3: Renzi Polder (Nested Inside Jiangping)  [Pump Start: 2.80 m]",
        ["• Spans Jiangnan & Taiping villages; low ground elevation 2.9–3.2 m",
         "• Localized inner waterlogging risk prior to external river warning stages",
         "• Prescribed trigger (§4.4.2): Start pumps when Jiangping interior level reaches 2.8 m",
         "• Outside automatic scope of Shanghai 2023 Voluntary Guidelines (Tier-1 & Tier-2 only)"],
        lw=1.5, title_color="#9c4221")

    box(1.2, 2.0, 56.3, 13.4, "#f0fff4", "#2f855a",
        "Cross-Boundary & Outer-Zone Polders (§4.4.2, Baihe 2026 Plan)",
        ["• 2 Baihe Tier-2 polders physically inside Jiangsu Huaqiao Grand Polder → operated by",
         "  Jiangsu Province under a bilateral joint flood-control agreement",
         "• 1 Tier-2 polder (Zhupu, 268 mu) outside Qingsong closes gates when Dongdaying pumps",
         "• Internal document discrepancy retained: §2.3.1 cites 8 Tier-2 polders vs. §4.4.2 lists 9"],
        lw=1.3, title_color="#22543d")

    box(61.0, 38.2, 37.8, 21.3, "#f7fafc", "#2b6cb0",
        "Prescribed Governance Chain (Qingbai Fu [2026] No. 15)",
        ["• District tier: Qingpu District Flood Control HQ",
         "  (receives town plan revisions & filings, §8.4.1–8.4.2)",
         "• Town lead: Baihe Urban Construction Center",
         "  guides polder drainage, monitors Xiaozhaotun Port",
         "  (2.8 / 3.0 / 3.2 m alerts), triggers pre-drawdown",
         "• Village tier: Village flood leads execute directives",
         "• Realization state: Prescribed rule (no dispatch logs)"],
        lw=1.4, title_color="#1a365d")

    box(61.0, 19.6, 37.8, 16.4, "#fff5f5", "#c53030",
        "Superseded 2022 Official Plan (Unarchived)",
        ["• Qingbai Fu [2022] No. 12 was formally promulgated",
         "  (22 Jun 2022) but portal URLs now return HTTP 404",
         "• Unarchived 2022-only clauses excluded from findings:",
         "  - 11,204 mu figure (vs. 11,486 mu in 2026 PDF)",
         "  - Taiping Village dedicated manager & Water Station",
         "    filing wording (absent from archived 2026 PDF)"],
        ls="--", lw=1.3, title_color="#9b2c2c")

    box(61.0, 2.0, 37.8, 15.4, "#faf5ff", "#6b46c1",
        "Jiangping Reported Area Across Four Documents",
        ["• End-1999 pre-consolidation baseline (Gazetteer):",
         "  746.93 ha (≈11,204 mu; regional total area, p. 182)",
         "• 2022 official plan (HTTP 404): 11,204 mu (unarchived)",
         "• 2023 planning opinion: 7.82 km² (11,730 mu)",
         "• 2026 official plan (archived): 11,486 mu (765.73 ha)",
         "→ Shared name does not imply static surveyed boundary"],
        ls=":", lw=1.4, title_color="#553c9a")

    ax.annotate("", xy=(57.8, 48.0), xytext=(60.7, 48.0),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.6))
    ax.annotate("", xy=(55.8, 34.0), xytext=(60.7, 42.0),
                arrowprops=dict(arrowstyle="->", color="#2c5282", lw=1.2, ls="--"))
    return save_fig(fig, "fig8_baihe_nested_governance")


# =============================================================================
# 4. UPDATED SUPPLEMENTARY TABLES (S1–S6b v3.1)
# =============================================================================
def build_supplementary_tables_v3_1() -> None:
    sp13b_supp = REPO_ROOT / "outputs" / "sp13b" / "supplementary"

    # Table S1 v3.1: Fix Row 16 (Songjiang 1993), complete Row 23 (M11_BAIHE_2026), add H05
    s1_rows = read_csv(sp13b_supp / "Table_S1_source_catalog_v3.csv")
    cols_s1 = list(s1_rows[0].keys())
    for r in s1_rows:
        if r["source_id"] == "H00-04":
            r["publication_or_issue_date"] = "1993-09"
            r["public_locator_or_archive_note"] = "Shanghai Scientific & Technical Publishers (ISBN 7-5323-3302-7/S·369); local print scan checked on colophon (PDF p. 18) and pp. 4, 6, 56-57 (PDF pp. 27, 29, 79-80)"
            r["verification_and_scope_notes"] = "Colophon confirms September 1993 first edition (narrative cutoff 1990). p. 4 confirms 233.5617M CNY (state 118.6957M / collective 114.866M) is cumulative post-1949 investment across ALL county water-conservancy categories, not polders alone."
        elif r["source_id"] == "H00-03":
            r["publication_or_issue_date"] = "2002-05"
            r["verification_and_scope_notes"] = "Guangdong People's Publishing House (May 2002, ISBN 7-218-02330-4; Tang & Chen eds.), 372-page scan, narrative cutoff 1999; printed pp. 149-151 (PDF pp. 183-185) image tables checked directly from page renders."
        elif r["source_id"] == "M03":
            r["verification_and_scope_notes"] = "Formally promulgated official emergency plan (issued 2022-06-22, Qingbai Fu [2022] No. 12; NOT a draft), subsequently removed online upon 2026 supersession (portal HTML & PDF return HTTP 404). Unarchived 2022-only clauses excluded from supported findings."
        elif r["source_id"] == "M11_BAIHE_2026":
            r["source_family_id"] = "FAM_BAIHE_FLOOD_PLAN_2026"
            r["title"] = "关于印发《白鹤镇防汛防台专项应急总体预案》的通知（青白府〔2026〕15号）"
            r["source_type"] = "official_rule"
            r["epistemic_nature"] = "rule; plan"
            r["publication_or_issue_date"] = "2026-06-30 (published 2026-07-13)"
            r["archive_status"] = "original_archived"
            r["public_locator_or_archive_note"] = "Notice: https://www.shqp.gov.cn/zhengwu/bhzwgk/ml/2026/233/989405.html | PDF: https://www.shqp.gov.cn/zhengwu/bhzwgk/ml/2026/233/989405/04f2bf5fc87b46f48d11c1ea051bb9d0.pdf"
            r["sha256"] = "2f78366e4ab092ac70dfcea525a55e673935f6dd9d57f3277da5c607823487ab"
            r["verification_and_scope_notes"] = "Official superseding 38-page PDF (452,366 bytes); §§2.3.1, 4.4.2, 8.4 document Qingsong (17,770 mu) -> Jiangping (11,486 mu, 3.00 m pre-drawdown) -> Renzi (2.8 m pump start), Urban Construction Center oversight, and 2 Baihe polders operated by Jiangsu Huaqiao under bilateral protocol. Preserves internal discrepancy: §2.3.1 states 8 Tier-2 polders vs. §4.4.2 lists 9."

    # Add H05 entry referenced by Table S4 OUT2_17
    if not any(r["source_id"] == "H05" for r in s1_rows):
        s1_rows.append({
            "source_id": "H05",
            "source_family_id": "FAM_QINGPU_WATER_GAZETTEER_2025",
            "title": "《青浦水务志（2001—2020）》出版发行公告",
            "source_type": "official_announcement",
            "epistemic_nature": "bibliographic_record",
            "publication_or_issue_date": "2025-12",
            "archive_status": "announcement_archived_book_offline",
            "public_locator_or_archive_note": "Qingpu District Water Affairs Bureau publication announcement HTML (book issued offline in print Dec 2025; no public digital full text)",
            "sha256": "not_applicable_offline_print_book",
            "verification_and_scope_notes": "Confirms why Jiangping post-2000 operational history marks an explicit archival cutoff in current digital sources (referenced by Table S4 OUT2_17).",
        })
    write_csv(SUPP_DIR / "Table_S1_source_catalog_v3_1.csv", cols_s1, s1_rows)

    # Copy S2, S3, S4, S6a, S6b cleanly (preserving frozen DB content while cleaning OUT2_17 internal STOP tag in reader S4 copy)
    for src_name, dst_name in [
        ("Table_S2_coding_rules_and_data_dictionary_v3.csv", "Table_S2_coding_rules_and_data_dictionary_v3_1.csv"),
        ("Table_S3_full_wm_wg_paired_relations_v3.csv", "Table_S3_full_wm_wg_paired_relations_v3_1.csv"),
        ("Table_S6a_stations_1999_station_level_v3.csv", "Table_S6a_stations_1999_station_level_v3_1.csv"),
        ("Table_S6b_zhoushi_1989_1999_cost_electricity_v3.csv", "Table_S6b_zhoushi_1989_1999_cost_electricity_v3_1.csv"),
    ]:
        shutil.copy2(sp13b_supp / src_name, SUPP_DIR / dst_name)

    s4_rows = read_csv(sp13b_supp / "Table_S4_outcome_evidence_inventory_v3.csv")
    for r in s4_rows:
        for k, v in list(r.items()):
            if isinstance(v, str) and "STOP" in v:
                r[k] = v.replace("STOP", "archival cutoff")
    write_csv(SUPP_DIR / "Table_S4_outcome_evidence_inventory_v3_1.csv", list(s4_rows[0].keys()), s4_rows)

    # Upgrade Table S5 with explicit source_provenance & corrected Fig. 7 REL_D_015 / REL_D_018 / REL_D_019 / Fig. 6 notes
    s5_rows = read_csv(sp13b_supp / "Table_S5_relation_row_figure_reconciliation_v3.csv")
    new_cols = list(s5_rows[0].keys()) + ["source_provenance"]
    for r in s5_rows:
        uc = r["unit_class"]
        if uc == "frozen_database_relation":
            r["source_provenance"] = "Core relational database (Table S3)"
        elif uc == "frozen_database_unpaired_facts":
            r["source_provenance"] = "Core relational database unpaired facts (Table S3)"
        elif uc == "out_of_database_institutional_material":
            r["source_provenance"] = "Contextual statute / agency report / budget outside 55-row DB"
        else:
            r["source_provenance"] = "Archived Baihe 2026 official flood plan PDF (M11_BAIHE_2026)"

        rid = r["id"]
        if rid == "REL_D_008":
            r["notes"] = "Cartesian expansion 1 WM x 2 WG = 2 paired rows; single relation spans Fig. 6 Group 5 (drainage-capable) & Group 6 (pure-irrigation), so 18 unique historical relations produce 26 paired rows."
        elif rid == "REL_D_015":
            r["figure_group_targets"] = "Fig. 7:Row 7 (Candidate scope link; Shanghai 2023 voluntary guide text separately contextualized in Row 4)"
            r["notes"] = "Candidate cross-era applicability link (1 rel., 1 row) asking whether Shanghai 2023 voluntary technical guide covers historical Jiangping; separated from explicit prescribed rules in Row 4."
        elif rid == "REL_D_017":
            r["notes"] = "Candidate institutional-cause hypothesis (1 rel., 2 rows) paired with observed 1989–1999 dual-scale accounting ledger facts (+0.12/+0.03/0.00 nominal fee spread vs. kWh/mu)."
        elif rid == "REL_D_018":
            r["figure_group_targets"] = "Fig. 7:Row 7 (Superseded Baihe 2022 Official Plan — HTTP 404, unarchived)"
            r["notes"] = "Formerly issued official plan (Qingbai Fu [2022] No. 12, NOT a draft) currently unavailable online (HTTP 404); retained transparently as unarchived candidate and excluded from supported findings."
        elif rid == "REL_D_019":
            r["notes"] = "2 WM x 2 WG = 4 expanded rows capturing the candidate cross-document flood-EOD coordination proposition; intra-document flood-plan pair (WM_C07 x WG_C08) is already explicitly coded in REL_D_016."
        elif rid == "EXT_RPT_SIP_2025":
            r["notes"] = "SIP 25 Mar 2025 official report: 60% of pre-flood repair work volume across 31 stations (automation reported separately; 5 urban polders / 17.2 km² / 37 stations derives from 2026 procurement notice X03)."
    write_csv(SUPP_DIR / "Table_S5_relation_row_figure_reconciliation_v3_1.csv", new_cols, s5_rows)


# =============================================================================
# 5. AUTHOR VERIFICATION PROGRESS TRACKER (HONEST LIVE STATUS AFTER ROUND-1 SIGN-OFF)
# =============================================================================
def build_author_verification_tracker() -> list[dict]:
    items = read_csv(REPO_ROOT / "outputs" / "sp13b" / "author_verification_package" / "author_verification_items_v3.csv")
    cols = list(items[0].keys()) + ["author_signoff_status", "author_notes"]
    status_map = {
        "VPK_01": (
            "human_verified_complete",
            "Author verified all 4 tables (88 cells) and all 4 footnotes on Zhoushi p. 149 (SP13B_签核资料文字复原稿.docx): 0 numeric discrepancies; separate irrigation vs. drainage rows confirmed.",
        ),
        "VPK_02": (
            "human_verified_complete",
            "Author verified both Zhoushi p. 150 (fixed stations, Putang 1-30 kW, Zhuanglou retired, 28 state / 6 collective) and p. 151 (16 small collective stations, Miaojing 5 stations = 831 mu, Dongming 1995, 1956 127->9 consolidation): 0 discrepancies.",
        ),
        "VPK_03": (
            "human_verified_complete",
            "Author verified Qingpu pp. 182-183 (746.93 ha baseline, 1999 flood, 7.1 km Qingkun dike, 180.2 mm design, 744.6M CNY 50/30/20%, 6-village committee, 2000 benefits) and pp. 190-191 (8 new Jiangping sluices, Jiangjia unlisted, 4 pre-2000 sluices incl. p.191 #108 Jinliangou Old 1994, Nanxing confirmed 南兴村): 0 discrepancies.",
        ),
        "VPK_04": (
            "human_verified_complete",
            "Author verified Qingpu p. 166 (2000-2004 119 polders, 7,470M CNY = 3,730/2,241/1,499M, Year-2000 1,805M / 36 polders) and p. 167 (1985 136 polders; 2000 145 polders / 40,592 ha / 850.4 km / 480 gates / 284 stations / 422.55 m3/s; exact verbatim O&M quote): 0 discrepancies.",
        ),
        "VPK_05": (
            "human_verified_complete",
            "Author verified Songjiang colophon (September 1993, Shanghai Scientific & Technical Publishers, ISBN 7-5323-3302-7/S·369) and p. 4 overview (714 irr / 333 drn stations, >1,000->135 polders, 482 sluices, 233.5617M CNY across all county water works): 0 discrepancies.",
        ),
        "VPK_06": (
            "human_verified_complete",
            "Author verified Baihe 2026 official PDF pp. 1, 3-4, 12 (Qingbai Fu [2026] No. 15, 11,486 mu, 3.00 m / 2.8 m triggers, Urban Construction Center, 2 Jiangsu Huaqiao polders, internal 8-vs-9 discrepancy); §8.4 filing confirmed on PDF pp. 32-33.",
        ),
        "VPK_07": (
            "human_verified_complete",
            "Author verified all V01/X01/X02 narrative excerpts (1975 4 joint polders, Shengxi 1976 35.66M + 21.4w gong, 1971 devolution, ditch custody, 52 sluices, Sangtian 1959/1963/1960s/1976-79) AND all 8 Shengxi station rows parsed verbatim from official HTML Table 2-3-2 (1959 state Yuejin & Hongqi; 1974-1985 6 collective; 140/422 kW = 33.2% drainage-capable vs 513 kW all 8 active): 0 discrepancies.",
        ),
    }
    for r in items:
        pid = r["pack_id"]
        if pid == "VPK_04":
            r["verbatim_excerpt"] = "只有少数圩区能做到常年管理，制度健全，人员落实，效益显著。多数圩区仅在汛期落实专人管理，非汛期一般无人看守，水利设施被盗现象时有发生。"
        elif pid == "VPK_06":
            r["printed_and_pdf_page"] = "PDF pp. 1, 3–4 (§2.3.1), 12 (§4.4.2), 32–33 (§8.4)"
            r["crop_filename_local"] = "VPK_06_baihe_2026_p12_nesting.png"
        elif pid == "VPK_07":
            r["key_values_to_sign_off"] = "Shengxi 1976 4-source 356,600 CNY + 214,000 gong; 1971 devolution; 1999 8 active stations (1959 state Yuejin & Hongqi; 1974–1985 6 collective); Shengpu winter–spring ditch custody (huaduan baogan) & 1999 52-sluice repair; Sangtian 1959 transfer, 1963 4,200-labor merge, 1960s minimal effect -> 1976 3-year rebuild."
        st, note = status_map[pid]
        r["author_signoff_status"] = st
        r["author_notes"] = note
    write_csv(VPK_DIR / "author_verification_progress_v3_1.csv", cols, items)
    return items


def main() -> None:
    rel_counts = recompute_relation_counts()
    corr_rows = build_correction_log()
    fig_manifest = build_v3_1_figures()
    build_supplementary_tables_v3_1()
    vpk_rows = build_author_verification_tracker()

    summary = {
        "stage": "SP-13C",
        "baseline_branch": "sp-13b-manuscript-v3",
        "baseline_sha": "847f5fdf8cc8601e22e43c81b3531dc44bd4cb57",
        "peer_reviews_audited": 3,
        "peer_reviews_list": [
            "SP-12A_PEER_REVIEW-dsh.md (DeepSeek)",
            "sp_12a_independent_peer_review-neon.md (Gemini Neon)",
            "SP-12A_INDEPENDENT_SCIENTIFIC_PEER_REVIEW-6.3astray.md (GPT)",
        ],
        "relation_recomputation": rel_counts,
        "scientific_corrections_logged": len(corr_rows),
        "v3_1_figures_count": len(fig_manifest),
        "v3_1_figures": fig_manifest,
        "author_verification_items_total": len(vpk_rows),
        "human_verified_count": sum(1 for r in vpk_rows if r["author_signoff_status"] == "human_verified_complete"),
        "human_verified_partial_count": sum(1 for r in vpk_rows if r["author_signoff_status"] == "human_verified_partial"),
        "human_verified_pending_count": sum(1 for r in vpk_rows if r["author_signoff_status"] == "pending_author_signoff"),
        "local_html_workbench": "C:/Users/tmpph/.gemini/antigravity/brain/cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6/scratch/sp13b_author_verification_pack/AUTHOR_VERIFICATION_WORKBENCH_LOCAL.html",
        "local_html_supplement_missing_pages": "C:/Users/tmpph/.gemini/antigravity/brain/cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6/scratch/sp13b_author_verification_pack/AUTHOR_VERIFICATION_SUPPLEMENT_MISSING_PAGES.html",
    }
    (OUT_DIR / "sp13c_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("SP-13C asset pipeline completed.")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
