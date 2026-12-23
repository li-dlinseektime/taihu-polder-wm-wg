# -*- coding: utf-8 -*-
"""
SP-13B Deterministic Asset Builder for Manuscript v3.

Produces:
1. Updated 5-paper Core Literature Contribution Matrix v2 (5/5 full_text_verified).
2. SP-13B Correction Register (incl. explicit SP-13A CPI 1999 index erratum 231.02 -> 205.62).
3. Synchronized journal-ready v3 figure suite (Fig. 1-8 + Fig. S1; zero internal workflow IDs/prefixes).
4. Synchronized reader-facing Supplementary Tables S1-S6 in outputs/sp13b/supplementary/.
5. Copyright-safe Author Verification Package table in outputs/sp13b/author_verification_package/
   PLUS local-only original gazetteer & Baihe 2026 page crops + offline HTML verifier in scratch/
   (never committed to GitHub).
"""

from __future__ import annotations

import base64
import csv
import html
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pymupdf

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUT_DIR = REPO_ROOT / "outputs" / "sp13b"
FIG_DIR = OUT_DIR / "figures"
SUPP_DIR = OUT_DIR / "supplementary"
VERIF_DIR = OUT_DIR / "author_verification_package"

LOCAL_RAW_DIR = Path(r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\原始资料库（SP-07）\01_历史志书与工程资料")
BAIHE_2026_PDF = Path(r"C:\Users\tmpph\.gemini\antigravity\brain\cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6\browser_sandbox\downloads\04f2bf5fc87b46f48d11c1ea051bb9d0.pdf")
LOCAL_CROP_PACK = Path(r"C:\Users\tmpph\.gemini\antigravity\brain\cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6\scratch\sp13b_author_verification_pack")

for d in (OUT_DIR, FIG_DIR, SUPP_DIR, VERIF_DIR, LOCAL_CROP_PACK):
    d.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save_fig(fig: plt.Figure, stem: str) -> dict:
    paths = {}
    for ext in ("svg", "pdf", "png"):
        p = FIG_DIR / f"{stem}.{ext}"
        kw = {"dpi": 450, "bbox_inches": "tight", "facecolor": "white"} if ext == "png" else {"bbox_inches": "tight", "facecolor": "white"}
        fig.savefig(p, **kw)
        paths[ext] = str(p.relative_to(REPO_ROOT)).replace("\\", "/")
    plt.close(fig)
    return paths


# =============================================================================
# 1. UPDATED 5-PAPER CORE LITERATURE CONTRIBUTION MATRIX v2 (5/5 FULL-TEXT)
# =============================================================================
def build_literature_matrix_v2() -> list[dict]:
    rows = [
        {
            "lit_id": "LIT_CORE_01",
            "citation": "Nolf, C., Xie, Y., Vannoorbeeck, F., & Chen, B. (2021)",
            "title": "Delta management in evolution: a comparative review of the Yangtze River Delta and Rhine-Meuse-Scheldt Delta",
            "venue": "Asia-Pacific Journal of Regional Science, 5(2), 597–624",
            "doi_or_url": "https://doi.org/10.1007/s41685-020-00177-1",
            "access_status": "full_text_verified",
            "access_verification_note": "Full text (75,628 chars, §§1–5) verified via institutional SpringerLink access.",
            "prior_empirical_and_analytical_scope": "Macro-delta comparative mapping (Delta Urbanism) and policy review of the Rhine–Meuse–Scheldt Delta and Taihu Basin: maps macro authorities (CWRC, TBA since 1984, 8 hydrologic sub-units vs. Dutch National Water Plan, Delta Commission, water boards), identifies 4 macro phases (<1949, 1949–1984, 1984–2002, 2002–present), contrasts heritage conservation and public participation (linked to land tenure), and explicitly nuances simple European bottom-up vs. Chinese top-down binaries.",
            "our_incremental_data": "Unit-level local water gazetteer primary records (Qingpu, Songjiang, Zhoushi, Shengpu, Xietang): village-level sluice registers, 1999 station-level ownership/power/flow inventories, 1976 and 2000 multi-tier budgets, 1989–1999 dual-scale fee and electricity panel, and 2011–2028 municipal/township polder instruments.",
            "our_incremental_analysis": "Micro-level WM–WG relational pairing operationalizing institutional fit across structural correspondence, actual operational practice, and outcome representation; cross-town ownership and capacity divergence; fee–electricity decoupling; and realization-state stratification of contemporary urban polder governance.",
            "remaining_open_gaps": "Independent polder-scale hydrological/water-quality monitoring, causal identification of governance performance, and historical cadastral GIS boundary reconstruction.",
            "novelty_boundary": "Do NOT claim first China–Netherlands delta comparison, first hydrological-vs-administrative mapping, or first critique of centralization/decentralization binaries.",
        },
        {
            "lit_id": "LIT_CORE_02",
            "citation": "Wang, Y.-W., Pendlebury, J., & Nolf, C. (2023)",
            "title": "The water heritage of China: the polders of Tai Lake Basin as continuing landscape",
            "venue": "Planning Perspectives, 38(5), 949–974 (published online 29 Nov 2022)",
            "doi_or_url": "https://doi.org/10.1080/02665433.2022.2135131",
            "access_status": "full_text_verified",
            "access_verification_note": "Hybrid Open Access (CC-BY-NC-ND); 27-page published PDF (79,312 chars) verified from Newcastle University official repository (outputs.ncl.ac.uk / Figshare 34460631). Direct T&F HTTP 403 was anti-bot blocking, not paywall.",
            "prior_empirical_and_analytical_scope": "Long-term cultural heritage and landscape evolution from 5th c. BCE to present ('continuing landscape'): tangpu -> jing-bang creek polders -> post-1949 land reform and People's Communes (1958–1983); discusses 1959 Jiangsu/Suzhou/Beijing Academy field study of 28 polders (Wujiang, Kunshan, Changshu, p. 16), Fandian Polder 1954 vs. 1987 morphological layout (Fig. 8, p. 16), lake reclamation (498 new polders, 239 lakes, ~530 km² by 1985), and Wujiang–Zhejiang inter-provincial disputes citing Zhang & Wu (2012, p. 17).",
            "our_incremental_data": "Unit-level financial, property-registry, and operational records absent from Wang et al. (0 mentions of Jiangping, Shengpu, or Zhoushi): Jiangping 1999–2000 consolidation and village sluices, Shengxi 1976 four-source budget and 1999 station ownership/kW/flow, Zhoushi 1999 station ownership and 1989–1999 cost/kWh ledger, Qingpu 2000 county O&M deficit, Shengpu seasonal ditch custody, and Baihe 2026 nested flood plan.",
            "our_incremental_analysis": "Shifts focus from landscape morphology and heritage conservation to task-specific WM–WG institutional pairing: separating registered title from capacity share and operational dispatch, documenting fee–electricity decoupling, contrasting archival visibility asymmetry against reported O&M deficits, and stratifying 2011–2028 urban polder instruments.",
            "remaining_open_gaps": "Diachronic GIS morphological overlay of Jiangping, Shengxi, and Zhoushi polders; field interviews with local water operators.",
            "novelty_boundary": "Do NOT claim first analysis of collectivization-era polder morphology, first discussion of 1959 polder-merging experiments, or first mention of Wujiang border conflicts.",
        },
        {
            "lit_id": "LIT_CORE_03",
            "citation": "Zhang, G. [张根福] (2012)",
            "title": "圩区建设与生态、社会效应——20世纪50—70年代太湖流域联圩并圩的考察 (Polder construction and its ecological and social effects: an investigation of joint-polder consolidation in the Taihu Basin, 1950s–1970s)",
            "venue": "中央民族大学学报（哲学社会科学版）(Journal of Minzu University of China, Philosophy and Social Sciences Edition), 39(4), 36–41",
            "doi_or_url": "https://doi.org/10.15970/j.cnki.1005-8575.2012.04.022",
            "access_status": "full_text_verified",
            "access_verification_note": "Full 6-page PDF (pp. 36–41, 11,859 chars) read verbatim from author's synced local archive.",
            "prior_empirical_and_analytical_scope": "Comprehensive historical-archival examination of 1950s–1970s lianwei bingwei across Suzhou, Changzhou, Shanghai, and Hangjiahu: documents positive engineering/agricultural effects (e.g., Wujiang 1958 cutting dike length 63.2% from 2,444.7 to 899.6 km; 310 mm 3–5d storm tolerance; rising rice yields and double-cropping, pp. 38–39) alongside negative basin externalities (external water area in Taihu plain fell 650 km² / 26% by late 1980s; Hangjiahu channels blocked 50.2%–71.3%; Shanghai Qingsong Grand Enclosure cut Kunshan's 25 eastward outlets to 2, reducing cross-section 90%; wetland reed & fishery decline, pp. 39–40), poor construction quality and dike encroachment/cultivation (pp. 40), AND early organizational deficits causing conflicts over water use, water-fee burden, labor mobilization, and staff pay (citing 1963 Shanghai Survey & Design Institute report, p. 40), noting post-1980s emergence of direct, reformed, and entrusted management modes (pp. 40–41).",
            "our_incremental_data": "Extends empirical depth into the 1980s–2000 standardized polder era and 2011–2028 urbanized era via unit-level gazetteer panels: 1999 station-by-station ownership/kW/flow registries in Zhoushi and Shengxi, 1971 township station devolution contrast, 1989–1999 dual-scale fee and kWh/mu ledger, 1999–2000 Jiangping six-village budget/sluice reconstruction, Qingpu 2000 county O&M record vs. Shengpu seasonal ditch custody, and contemporary municipal/township documents.",
            "our_incremental_analysis": "Absorbs Zhang's 1950s–1970s regional synthesis as established historical evidence rather than claiming it as new discovery; contributes granular late-reform task-by-task WM–WG pairing (showing opposite state vs. collective drainage ownership across neighboring towns in 1999 and fee–electricity decoupling), explicit distinction between registration, capacity, and dispatch, and contemporary realization-state analysis.",
            "remaining_open_gaps": "Archival retrieval of 1960s–1990s county water-fee tariff edicts and daily pump-station logs to test operational execution directly.",
            "novelty_boundary": "Do NOT claim first discovery of consolidation engineering benefits, basin hydrological externalities, embankment encroachment, or early water-fee/management conflicts in 1950s–1970s Taihu polders.",
        },
        {
            "lit_id": "LIT_CORE_04",
            "citation": "Zhang, G., & Wu, Y. [张根福、吴月芽] (2012)",
            "title": "苏浙边界的水利纠纷与政府运作——以20世纪50-60年代吴江县联圩引起的省际纠纷为例 (Water conservancy disputes along the Jiangsu–Zhejiang border and government operations: a case study of inter-provincial disputes triggered by Wujiang County's joint-polder construction in the 1950s–1960s)",
            "venue": "浙江社会科学 (Zhejiang Social Sciences), (9), 91–96, 158",
            "doi_or_url": "https://doi.org/10.14167/j.zjss.2012.09.003",
            "access_status": "full_text_verified",
            "access_verification_note": "Full 7-page PDF (pp. 91–96 + p. 158 abstract) read verbatim from author's synced local archive.",
            "prior_empirical_and_analytical_scope": "Detailed archival reconstruction of the 1959–1963 Jiangsu–Zhejiang inter-provincial water dispute triggered by Wujiang County's 71 joint polders: documents blockage of 53/77 cross-border rivers and ~39.96% of Lake Taihu outflow, upstream waterlogging in Hangjiahu (e.g., Nanxun pump hours up >40%, 77% drainage), sharp 1960–1961 technical disputes between Jiangsu and Zhejiang bureaus over stage rise (12 vs. 43 cm) and affected area (300k–800k vs. 2.5M mu), the 1962 Nanjing negotiations and Minister Qian Zhengying's mediation splitting 10 grand polders into 28 smaller enclosures and reopening 13 rivers in 1963, and concludes by advocating basin-wide master planning, adaptive comprehensive governance, and combining administrative negotiation with statutory rules and inter-provincial agreements (pp. 95–96).",
            "our_incremental_data": "Sub-county, inter-village, and nested contemporary boundary records: Jiangping 1999–2000 six-village consolidation plus separate 7.1 km Qingkun Shanghai–Jiangsu border dike, Baihe 2026 official plan documenting three-tier Qingsong–Jiangping–Renzi nesting and 2 Shanghai polders operated by Jiangsu Huaqiao under a joint flood protocol, plus Shanghai 2023/2024 and Suzhou/Wuxi contemporary instruments.",
            "our_incremental_analysis": "Demonstrates that boundary interplay is not confined to 1950s–1960s provincial borders (established by Zhang & Wu) but recurs across inter-village, township, and nested secondary/tertiary urban polder tiers even after statutory basin controls (2011 Art. 45) were enacted; connects sub-county task/ownership hybrids to institutional-fit theory and conditional IWRM principles.",
            "remaining_open_gaps": "Direct archival access to the full text and execution logs of the contemporary Baihe–Huaqiao joint flood protocol.",
            "novelty_boundary": "Do NOT claim first discovery of Jiangsu–Zhejiang boundary polder disputes, intergovernmental negotiation friction, or the policy call for combining basin planning with statutory/cross-boundary governance.",
        },
        {
            "lit_id": "LIT_CORE_05",
            "citation": "Cui, H., & Sun, J. [崔昊杰、孙建忠] (2022)",
            "title": "吴江长三角生态绿色一体化发展示范区圩区工程管理思考 (Thoughts on polder area project management in the demonstration zone of integrated ecological and green development in Yangtze River Delta in Wujiang District)",
            "venue": "水利发展研究 (Water Resources Development Research), 22(9), 65–68",
            "doi_or_url": "https://www.waterinfo.com.cn/xsyj/tszs/202302/t20230210_35362.html",
            "access_status": "full_text_verified",
            "access_verification_note": "Full 4-page print PDF (pp. 65–68, ISSN 1671-1408(2022)09-0065-04) read verbatim from author's synced local archive and cross-checked with MWR portal HTML.",
            "prior_empirical_and_analytical_scope": "Contemporary practitioner assessment of Wujiang District (2021: 122 joint polders, 1,469.5 km dikes, 505 drainage stations, 766 flood gates, 82 grading gates, 71 locks, 1,842 m³/s total drainage capacity): documents 3 historical management models (water-station direct; town-entrusted water station; town/village direct), the 2020 grass-roots integration placing all polder engineering management under town governments (595 staff, ~45.28M CNY), and two persistent operational dilemmas—'prioritizing flood safety over water circulation' (including pump-without-sluice construction) and 'prioritizing short-term construction over long-term O&M' (300M CNY construction in 2021 vs. tight O&M budgets and dike encroachment)—recommending marketized O&M, responsibility lists, and smart control sub-zones.",
            "our_incremental_data": "Multi-county historical micro-archives outside Wujiang (Qingpu, Shengpu, Zhoushi, Xietang, Songjiang) spanning 1950–2000 plus multi-jurisdiction contemporary instruments across Shanghai, SIP, Wuxi, Jiaxing, Wujiang, and Qingpu Baihe (2011–2028).",
            "our_incremental_analysis": "Uses Cui & Sun (2022) as independent contemporary practitioner corroboration that construction–O&M asymmetry and flood–ecology trade-offs persist in the YRD Demonstration Zone; adds 13-century historical perspective, micro-archival cross-case evidence, 7-level realization-state stratification separating rhetoric/plans from verified practice, and institutional-fit / bounded Dutch comparative synthesis.",
            "remaining_open_gaps": "Independent polder-level post-2020 O&M expenditure audits and biophysical performance evaluations following Wujiang's township integration reform.",
            "novelty_boundary": "Do NOT claim first identification of contemporary Taihu polder 'construction over O&M' (重建轻管), flood-vs-water-circulation dilemmas, or township-level management diversity.",
        },
    ]
    write_csv(OUT_DIR / "sp13b_literature_contribution_matrix_v2.csv", list(rows[0].keys()), rows)
    return rows


# =============================================================================
# 2. SP-13B CORRECTION & CPI ERRATUM REGISTER
# =============================================================================
def build_correction_and_cpi_erratum() -> list[dict]:
    sp13a_corr = read_csv(REPO_ROOT / "outputs" / "sp13a" / "sp13a_correction_register.csv")
    extra = [
        {
            "corr_id": "CORR_13B_01",
            "target_location": "SP-13A Report prose §C2/C4 vs. outputs/sp13a/zhoushi_1989_1999_differential_and_cpi_sensitivity.csv",
            "v2_statement": "SP-13A report text stated 1999 cumulative national CPI index (1989=100) was 231.02 (constant-1989 10.82 CNY/mu, 2.69-2.77x), inconsistent with the CSV value 205.62 (12.16 CNY/mu, 3.02-3.12x).",
            "verified_primary_fact": "Exact compounding from 1989=100 using 1990-1999 World Bank/NBS annual CPI rates gives 1999 index = 205.62 (25.00 / 2.0562 = 12.16 CNY/mu). The 231.02 figure in SP-13A prose inadvertently compounded 1989's own 18.25% rate on top of the 1989=100 base. Per SP-13B ruling, unnecessary CPI deflation is removed from Manuscript v3 main prose; this erratum is transparently preserved.",
            "severity": "P0_resolved_in_v3",
            "action_in_sp13a": "Logged in SP-13B correction register & review response; CPI deflation omitted from Manuscript v3 main text (nominal values clearly labeled).",
        },
        {
            "corr_id": "CORR_13B_02",
            "target_location": "MANUSCRIPT_v2_EN.md §2.3 & References (Songjiang Gazetteer; Hallegatte 2013; Dutch statutes; Gao & Han 1999; Cui & Sun 2022)",
            "v2_statement": "Contained [VERIFY] placeholders for Songjiang imprint year, Hallegatte DOI, and merged Dutch 2023 statutory entry; listed uncited Gao & Han (1999).",
            "verified_primary_fact": "Songjiang colophon (PDF p. 18) verified as September 1993 (Shanghai Scientific & Technical Publishers, ISBN 7-5323-3302-7/S·369); Hallegatte et al. (2013) DOI 10.1038/nclimate1979 verified via Crossref API; Dutch statutes split into Staatsblad 2022, 517 (Waterschapswet reform) and Staatsblad 2016, 156 (Omgevingswet, in force Jan 2024); uncited Gao & Han (1999) removed; Cui & Sun (2022, pp. 65-68), Zhang (2012, DOI 10.15970/j.cnki.1005-8575.2012.04.022), and Baihe Town People's Government (2026) added.",
            "severity": "P0_resolved_in_v3",
            "action_in_sp13a": "Fully resolved in MANUSCRIPT_v3_EN.md and Supplementary Table S1.",
        },
        {
            "corr_id": "CORR_13B_03",
            "target_location": "MANUSCRIPT_v2_EN.md §4.2.1 (Jiangping pre-2000 sluice wording) & §4.2.3 (Zhoushi table definitions & guoying vs guoyou)",
            "v2_statement": "Pre-2000 sluice phrasing could imply Wuxiang had pre-2000 sluices; did not explicitly distinguish original gazetteer labels 'guoying' (Zhoushi) vs 'guoyou' (Shengpu) or verbatim table headers on Zhoushi p. 149.",
            "verified_primary_fact": "Clarified in v3 that pre-2000 sluices (4 total) stood in Taiping (2) and Nanxing (2), with 0 in Wuxiang; distinguished original gazetteer terms guoying (Zhoushi) vs guoyou (Shengpu) and build year vs 1999 registration vs unrecorded ownership transfer history; cited verbatim Zhoushi p. 149 definitions ('irrigation and drainage water-fee cost', 'annual irrigation electricity per mu', 'drainage operating cost at joint-polder scale').",
            "severity": "P1_resolved_in_v3",
            "action_in_sp13a": "Fully integrated in MANUSCRIPT_v3_EN.md §4.2.1 & §4.2.3.",
        },
    ]
    all_corr = sp13a_corr + extra
    write_csv(OUT_DIR / "sp13b_correction_and_cpi_erratum.csv", list(all_corr[0].keys()), all_corr)
    return all_corr


# =============================================================================
# 3. SYNCHRONIZED JOURNAL-READY V3 FIGURES (FIG. 1–8 + FIG. S1)
# =============================================================================
def build_v3_figures() -> dict:
    manifest = {}
    # Sync verified SP-11C Figs 1–4 and Fig. S1 cleanly into outputs/sp13b/figures/
    sync_map = [
        ("fig1_study_area", "fig1_study_area"),
        ("fig2_historical_evolution", "fig2_historical_evolution"),
        ("fig3_regional_transformation", "fig3_regional_transformation"),
        ("fig4_jiangping_event", "fig4_jiangping_event"),
        ("figs1_external_hydrodynamic_model", "figs1_external_hydrodynamic_model"),
    ]
    sp11c_figs = REPO_ROOT / "outputs" / "sp11c" / "figures"
    for src_stem, dst_stem in sync_map:
        paths = {}
        for ext in ("svg", "pdf", "png"):
            src = sp11c_figs / f"{src_stem}.{ext}"
            dst = FIG_DIR / f"{dst_stem}.{ext}"
            shutil.copy2(src, dst)
            paths[ext] = str(dst.relative_to(REPO_ROOT)).replace("\\", "/")
        manifest[dst_stem] = paths

    # Render clean journal-ready Figs 5, 6, 7, 8 (ZERO internal workflow prefixes/codes!)
    zhoushi_panel = read_csv(REPO_ROOT / "outputs" / "sp13a" / "zhoushi_1989_1999_differential_and_cpi_sensitivity.csv")

    manifest["fig5_cross_case_profiles"] = draw_v3_fig5(zhoushi_panel)
    manifest["fig6_historical_wm_wg_synthesis"] = draw_v3_fig6()
    manifest["fig7_contemporary_mechanisms"] = draw_v3_fig7()
    manifest["fig8_baihe_nested_governance"] = draw_v3_fig8()
    return manifest


def draw_v3_fig5(zhoushi_panel: list[dict]) -> dict:
    fig = plt.figure(figsize=(13.2, 6.4))
    gs = fig.add_gridspec(2, 3, width_ratios=[0.98, 1.18, 1.34], height_ratios=[1.0, 1.0], wspace=0.33, hspace=0.40)

    # Panel A: Cash-only capital shares (with explicit non-monetized labor note)
    axA = fig.add_subplot(gs[:, 0])
    cases = ["Shengxi North\n(1976, 5,000 mu,\nJiangsu)", "Jiangping Main\n(2000, 746.93 ha,\nShanghai)"]
    x = np.arange(2)
    w = 0.52
    axA.bar(0, 31.44, w, color="#2b6cb0", label="Public fiscal (County / Municipal / Town)")
    axA.bar(0, 22.29, w, bottom=31.44, color="#d97706", label="Commune & Brigade")
    axA.bar(0, 32.25, w, bottom=53.73, color="#f59e0b", label="Production Team")
    axA.bar(0, 14.02, w, bottom=85.98, color="#fcd34d", label="Member Self-Financing")

    axA.bar(1, 50.0, w, color="#1e40af")
    axA.bar(1, 30.0, w, bottom=50.0, color="#2b6cb0")
    axA.bar(1, 20.0, w, bottom=80.0, color="#60a5fa")

    axA.text(0, 15.7, "County\n31.44%", ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    axA.text(0, 42.6, "Commune\n22.29%", ha="center", va="center", color="white", fontsize=7.1, fontweight="bold")
    axA.text(0, 69.8, "Team\n32.25%", ha="center", va="center", color="#1f2937", fontsize=7.1, fontweight="bold")
    axA.text(0, 93.0, "Member 14.02%", ha="center", va="center", color="#1f2937", fontsize=6.8, fontweight="bold")

    axA.text(1, 25.0, "Municipal\n50.0%", ha="center", va="center", color="white", fontsize=7.4, fontweight="bold")
    axA.text(1, 65.0, "County\n30.0%", ha="center", va="center", color="white", fontsize=7.4, fontweight="bold")
    axA.text(1, 90.0, "Town\n20.0%", ha="center", va="center", color="#1e3a8a", fontsize=7.4, fontweight="bold")

    axA.text(0, 102.5, "356,600 CNY cash\n(+214,000 gong*)", ha="center", va="bottom", fontsize=6.6, fontweight="bold", color="#2d3748")
    axA.text(1, 102.5, "7.446M CNY cash\n(excl. Qingkun dike)", ha="center", va="bottom", fontsize=6.6, fontweight="bold", color="#2d3748")

    axA.set_xticks(x)
    axA.set_xticklabels(cases, fontsize=7.5)
    axA.set_xlim(-0.58, 1.58)
    axA.set_ylim(0, 118)
    axA.set_ylabel("Share of Nominal Cash Expenditure (%)")
    axA.set_title("A. Construction Cash Mobilization\n(*Non-Monetized Labor Shown Separately)", loc="left")
    axA.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=7.0)

    # Panel B1: 1999 Active Stations by Function & Registered Title
    axB1 = fig.add_subplot(gs[0, 1])
    polders = ["Miaojing\n(Zhoushi)", "Genglou\n(Zhoushi)", "Shengxi\n(Shengpu)"]
    pd_st = np.array([1, 2, 0])
    du_st = np.array([7, 4, 1])
    pd_co = np.array([0, 0, 3])
    du_co = np.array([0, 1, 1])
    pi_st = np.array([1, 0, 1])
    pi_co = np.array([6, 0, 2])

    y_pos = np.arange(3)
    h = 0.34
    axB1.barh(y_pos + h/2, pd_st, h, color="#1e3a8a", label="State: Pure drainage")
    axB1.barh(y_pos + h/2, du_st, h, left=pd_st, color="#3b82f6", label="State: Dual (drain+irr)")
    axB1.barh(y_pos + h/2, pd_co, h, left=pd_st+du_st, color="#b45309", label="Collective: Pure drainage")
    axB1.barh(y_pos + h/2, du_co, h, left=pd_st+du_st+pd_co, color="#f59e0b", label="Collective: Dual")
    axB1.barh(y_pos - h/2, pi_st, h, color="#93c5fd", edgecolor="#1e3a8a", hatch="///", label="State: Pure irrigation")
    axB1.barh(y_pos - h/2, pi_co, h, left=pi_st, color="#fde68a", edgecolor="#b45309", hatch="///", label="Collective: Pure irrigation")

    for i, (dr_s, dr_t, ir_s, ir_t) in enumerate([(8, 8, 1, 7), (6, 7, 0, 0), (1, 5, 1, 3)]):
        axB1.text(dr_t + 0.18, y_pos[i] + h/2, f"Drain-cap: {dr_s}/{dr_t} state", va="center", fontsize=7.1, fontweight="bold", color="#1e3a8a")
        lbl_ir = f"Pure-irr: {ir_t-ir_s}/{ir_t} coll." if ir_t > 0 else "Pure-irr: 0"
        axB1.text(ir_t + 0.18, y_pos[i] - h/2, lbl_ir, va="center", fontsize=6.9, color="#6b7280")

    axB1.set_yticks(y_pos)
    axB1.set_yticklabels(polders, fontsize=7.8)
    axB1.set_xlim(0, 15.8)
    axB1.set_ylim(-0.6, 3.65)
    axB1.set_xlabel("Active Station Count (1999; 1 retired excl.)")
    axB1.set_title("B1. 1999 Active Stations by Function & Title", loc="left")
    axB1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.01), frameon=True, facecolor="white", framealpha=0.95, fontsize=5.8, ncol=2, columnspacing=0.8, handletextpad=0.4)

    # Panel B2: Count Share vs Capacity Share (1999 Drainage-Capable)
    axB2 = fig.add_subplot(gs[1, 1])
    xB = np.arange(3)
    count_state_pct = [100.0, 85.7, 20.0]
    kw_state_pct = [100.0, 88.0, 33.2]
    axB2.bar(xB - 0.19, count_state_pct, 0.34, color="#2563eb", label="State % of drainage-capable COUNT")
    axB2.bar(xB + 0.19, kw_state_pct, 0.34, color="#0d9488", label="State % of known electric POWER (kW)")
    for i, (c_v, k_v) in enumerate(zip(count_state_pct, kw_state_pct)):
        axB2.text(i - 0.19, c_v + 2.5, f"{c_v:.0f}%" if c_v == 100 else f"{c_v:.1f}%", ha="center", fontsize=7.0, color="#1e40af", fontweight="bold")
        axB2.text(i + 0.19, k_v + 2.5, f"{k_v:.0f}%" if k_v == 100 else f"{k_v:.1f}%", ha="center", fontsize=7.0, color="#0f766e", fontweight="bold")
    axB2.annotate("Shengxi: 1 state station\n(Yuejin, built 1959) =\n140/422 kW (33.2% kW)",
                  xy=(2.19, 38.0), xytext=(1.98, 76), ha="center",
                  arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0),
                  fontsize=6.3, bbox=dict(boxstyle="round,pad=0.3", fc="#f0fdfa", ec="#0d9488", lw=0.8))
    axB2.set_xlim(-0.55, 2.75)
    axB2.set_xticks(xB)
    axB2.set_xticklabels(["Miaojing\n(345 kW)", "Genglou*\n(250 kW+37hp)", "Shengxi\n(422 kW)"], fontsize=7.3)
    axB2.set_ylim(0, 120)
    axB2.set_ylabel("State-Registered Share (%)")
    axB2.set_title("B2. Station Count Share vs. Electric kW Share", loc="left")
    axB2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), frameon=False, fontsize=6.6)

    # Panel C1 & C2: Zhoushi 1989–1999 Nominal Costs & Cost-Electricity Divergence
    yrs = [int(r["year"]) for r in zhoushi_panel]
    gl_i = [float(r["genglou_irr_cny_mu"]) for r in zhoushi_panel]
    mj_i = [float(r["miaojing_irr_cny_mu"]) for r in zhoushi_panel]
    gl_d = [float(r["genglou_drn_cny_mu"]) for r in zhoushi_panel]
    mj_d = [float(r["miaojing_drn_cny_mu"]) for r in zhoushi_panel]
    irr_diff = [float(r["irr_cost_diff_gl_minus_mj"]) for r in zhoushi_panel]
    kwh_diff = [float(r["elec_diff_gl_minus_mj_kwh_mu"]) for r in zhoushi_panel]

    axC1 = fig.add_subplot(gs[0, 2])
    axC1.axvspan(1989.5, 1995.5, color="#fef9c3", alpha=0.5, label="1990–95: +0.03 CNY/mu spread")
    axC1.axvspan(1995.5, 1999.4, color="#fee2e2", alpha=0.45, label="1996–99: 0.00 CNY/mu spread")
    axC1.plot(yrs, gl_i, "-o", color="#1e3a8a", mfc="none", ms=6.2, lw=1.6, label="Genglou station irr.")
    axC1.plot(yrs, mj_i, "--s", color="#0d9488", ms=4.0, lw=1.4, label="Miaojing station irr.")
    axC1.plot(yrs, gl_d, ":^", color="#b45309", ms=4.5, lw=1.2, label="Genglou polder drn.")
    axC1.plot(yrs, mj_d, ":v", color="#d97706", ms=4.5, lw=1.2, label="Miaojing polder drn.")
    axC1.set_ylabel("Nominal Unit Cost (CNY/mu)")
    axC1.set_title("C1. Zhoushi Dual-Scale Nominal Costs (1989–1999)", loc="left")
    axC1.set_xticks(yrs[::2])
    axC1.legend(loc="upper left", frameon=True, facecolor="white", fontsize=6.2, ncol=2)

    axC2 = fig.add_subplot(gs[1, 2])
    axC2_r = axC2.twinx()
    axC2_r.spines["top"].set_visible(False)
    axC2.axhline(0, color="#9ca3af", lw=0.8, ls="--")
    axC2_r.bar(yrs, kwh_diff, width=0.52, color="#93c5fd", alpha=0.72, edgecolor="#2563eb", lw=0.7, label="Irrigation electricity diff (GL - MJ, kWh/mu)")
    axC2.plot(yrs, irr_diff, "-D", color="#dc2626", ms=4.8, lw=1.8, zorder=5, label="Nominal irr. fee-cost diff (GL - MJ, CNY/mu)")

    axC2.annotate("+0.12", (1989, 0.12), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=6.8, color="#991b1b", fontweight="bold")
    axC2.annotate("+0.03 (6 yrs)", (1992.5, 0.03), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=6.7, color="#991b1b", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    axC2.annotate("0.00 (4 yrs)", (1997.5, 0.00), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=6.7, color="#991b1b", fontweight="bold",
                  bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    axC2_r.annotate("+4.63\nkWh/mu", (1999, 4.63), textcoords="offset points", xytext=(-12, 4), ha="center", fontsize=6.6, color="#1d4ed8", fontweight="bold")

    axC2.set_ylim(-0.04, 0.16)
    axC2_r.set_ylim(-4.0, 6.2)
    axC2.set_ylabel("Fee-Cost Diff (CNY/mu)", color="#b91c1c")
    axC2_r.set_ylabel("Electricity Diff (kWh/mu)", color="#1d4ed8")
    axC2.set_xticks(yrs[::2])
    axC2.set_title("C2. Fee-Cost Convergence vs. Electricity Spread", loc="left")

    h1, l1 = axC2.get_legend_handles_labels()
    h2, l2 = axC2_r.get_legend_handles_labels()
    axC2.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, frameon=False, fontsize=6.7)
    return save_fig(fig, "fig5_cross_case_profiles")


def draw_v3_fig6() -> dict:
    """Journal-ready Fig. 6 (clean labels without internal workflow codes; full crosswalk in Table S5)."""
    groups = [
        ("1. Capital Consolidation Projects\n(Shengxi 1976, Jiangping 2000, Sangtian)",
         "Explicit pairing\n(4 rel., 8 rows)", "Construction\nreported", "Mixed: Shengxi/JP built;\nSangtian 1960s minimal →\n1976 rebuild turnaround", "#2563eb", "#0d9488", "#d97706"),
        ("2. Jiangping 6-Village Consolidation\n(Qingpu, 1999–2000)",
         "Explicit pairing\n(3 rel., 3 rows)", "Committee formed;\npost-2000 logs\nunavailable", "Design 180.2 mm/24h;\n2000 crop/factory report;\npost-2000 unverified", "#2563eb", "#64748b", "#d97706"),
        ("3. Qingkun Regional Boundary Dike\n(7.1 km separate regional works)",
         "Explicit pairing\n(1 rel., 1 row)", "Completed\n(>0.8M CNY)", "Separate regional dike\n(excl. from JP 7.446M)", "#2563eb", "#0d9488", "#94a3b8"),
        ("4. Early Xietang Small-Polder Repair\n(1950 pre-transfer context)",
         "Explicit pairing\n(1 rel., 1 row)", "Relief work\nreported", "Strictly isolated from\nSangtian (1959 transfer)", "#2563eb", "#0d9488", "#94a3b8"),
        ("5. 1999 Drainage-Capable Stations\n(Zhoushi vs. Shengxi)",
         "Explicit pairing\n(3 rel., 5 rows)", "1991/95 town\nmobilization;\ndispatch unrec.", "Zhoushi 1999 town breach\n(town context, not polder\nownership attribution)", "#2563eb", "#64748b", "#d97706"),
        ("6. 1999 Pure-Irrigation Stations\n(Miaojing & Sangtian collective)",
         "Explicit pairing\n(2 rel., 2 rows)", "Routine pump\nlogs unrecorded", "No independent yield or\nwater-efficiency audit", "#2563eb", "#94a3b8", "#94a3b8"),
        ("7. Zhoushi Dual-Scale Cost Panel\n(1989–1999 fee vs. kWh/mu)",
         "Candidate link\n(1 rel., 2 rows)", "Tariff edicts\nunrecorded", "Observed +0.12/+0.03/0.00\nfee convergence vs. kWh\nspread (cause unverified)", "#dc2626", "#94a3b8", "#d97706"),
        ("8. Routine O&M & Canal Custody\n(Town water stations & county records)",
         "Upper-tier rules\n(4 rel., 4 rows)", "Contrast: Shengpu\nseasonal ditch O&M\nvs. Qingpu neglect", "Shengpu annual ditch O&M;\nQingpu 2000 county off-\nseason theft (145 polders)", "#7c3aed", "#0d9488", "#dc2626"),
    ]

    fig, ax = plt.subplots(figsize=(12.6, 7.1))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.1, len(groups) + 0.5)
    ax.axis("off")

    cols = [(0.5, 34.5, "Historical Unit / Governance Task Group (1950–2000)"),
            (36.0, 17.0, "1. Structural Alignment"),
            (54.0, 20.5, "2. Operational Practice"),
            (75.5, 24.0, "3. Outcome Representation")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(groups) - 0.55), cw, 0.52, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(groups) - 0.29, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (label, s_txt, o_txt, out_txt, c1, c2, c3) in enumerate(groups):
        y = len(groups) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.92, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.text(1.2, y + 0.46, label, va="center", fontsize=7.5, fontweight="bold", color="#1f2937")
        for cx, cw, txt, col in [(36.0, 17.0, s_txt, c1), (54.0, 20.5, o_txt, c2), (75.5, 24.0, out_txt, c3)]:
            is_missing = col == "#94a3b8"
            ls = "--" if is_missing else "-"
            fc_cell = "#ffffff" if is_missing else col + "18"
            ax.add_patch(FancyBboxPatch((cx + 0.4, y + 0.08), cw - 0.8, 0.76, boxstyle="round,pad=0.05,rounding_size=0.12",
                                        fc=fc_cell, ec=col, lw=1.0, ls=ls))
            ax.text(cx + cw/2, y + 0.46, txt, ha="center", va="center", fontsize=6.9, color="#1f2937")

    ax.text(0.5, -0.90, "Dashed gray cells denote archival boundaries rather than low institutional fit. Summarizes 26 historical paired rows across 19 relations; full ID crosswalk in Supplementary Tables S3 and S5.",
            fontsize=7.2, color="#4a5568", style="italic")
    return save_fig(fig, "fig6_historical_wm_wg_synthesis")


def draw_v3_fig7() -> dict:
    """Journal-ready Fig. 7 (clean provenance & realization strata without internal project prefixes)."""
    rows = [
        ("1. Statutory Baseline", "Contextual Statute\n(National decree)", "Taihu Basin Regulations, Art. 45\n(State Council Decree No. 604, 2011)",
         "Binding national standard; aggregate\n1997–2020 trends do not test compliance", "#1e3a8a"),
        ("2. Reported Consultation", "Paired Database\n(1 rel., 1 row)", "Wujiang Yunxi Urban Polder\nPost-Typhoon Symposium (Aug 2025)",
         "Verifies problem-triggered multi-tier review;\ndistinct from verified gate/pump dispatch", "#0f766e"),
        ("3. Reported Build Progress", "Contextual Agency\nProgress Report", "Suzhou Industrial Park\n31 Gate-Pump Stations (Mar 2025)",
         "60% of total pre-flood repair work volume;\nnot 60% of stations or flood performance", "#0d9488"),
        ("4. Prescribed Rules", "Paired Database (2 rel.)\n+ Baihe 2026 PDF (3 rel.)", "Shanghai 2023 Guide, Wuxi Xibei 2022,\nQingpu Baihe 2026 Flood Plan*",
         "Formal dispatch triggers & nested duties;\nroutine execution logs publicly unavailable", "#2563eb"),
        ("5. Ex-Ante Plans & Budgets", "Paired Database (1 rel.)\n+ Contextual Budget", "Shanghai 2023–35 Plan (+15.48% water)\n& Jiaxing Xiuzhou 2024 Targets",
         "Pre-implementation spatial and fiscal\ntargets prior to realization", "#7c3aed"),
        ("6. Signed Future Contract", "Paired Database\n(1 rel., 2 rows)", "Suzhou Industrial Park Lot B O&M\n(33 facilities, 2027–2028 term)",
         "Formalized bundled flood–ecology O&M\ncontract ahead of service execution", "#d97706"),
        ("7. Unverified Candidates", "Paired Database\n(2 rel., 5 candidate rows)", "Xibei Flood–EOD Cross-Doc Link;\nLegacy Baihe 2022 Draft (HTTP 404)",
         "Retained transparently in Supplementary\nTable S5; excluded from supported findings", "#dc2626"),
    ]

    fig, ax = plt.subplots(figsize=(13.2, 6.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.1, len(rows) + 0.5)
    ax.axis("off")

    cols = [(0.5, 21.5, "Realization State"),
            (22.7, 18.8, "Evidence Provenance"),
            (42.2, 26.5, "Contemporary Instruments (2011–2028)"),
            (69.4, 30.1, "Verified Scope & Interpretive Boundary")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(rows) - 0.55), cw, 0.52, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(rows) - 0.29, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (strat, prov, inst, limit_txt, col) in enumerate(rows):
        y = len(rows) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.90, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.add_patch(FancyBboxPatch((0.9, y + 0.10), 20.7, 0.70, boxstyle="round,pad=0.04,rounding_size=0.10",
                                    fc=col + "20", ec=col, lw=1.1))
        ax.text(11.25, y + 0.45, strat, ha="center", va="center", fontsize=7.4, fontweight="bold", color=col)
        ax.text(23.3, y + 0.45, prov, va="center", fontsize=7.0, color="#334155")
        ax.text(42.8, y + 0.45, inst, va="center", fontsize=7.1, color="#1f2937", fontweight="bold")
        ax.text(70.0, y + 0.45, limit_txt, va="center", fontsize=6.9, color="#374151")

    ax.text(0.5, -0.90, "*Official superseding Baihe Town Flood Plan (Qingbai Fu [2026] No. 15) verifies Qingsong–Jiangping (3.00 m)–Renzi (2.8 m) nested rules; legacy 2022 URLs (HTTP 404) remain unverified in Row 7.",
            fontsize=7.2, color="#4a5568", style="italic")
    return save_fig(fig, "fig7_contemporary_mechanisms")


def draw_v3_fig8() -> dict:
    """Journal-ready Fig. 8: Baihe Town Nested Hydraulic Hierarchy & Prescribed Governance Responsibility."""
    fig, ax = plt.subplots(figsize=(13.0, 6.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def box(x, y, w, h, fc, ec, title, lines, ls="-", lw=1.4, title_color="#1a202c"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=0.9",
                           facecolor=fc, edgecolor=ec, linestyle=ls, linewidth=lw)
        ax.add_patch(p)
        ax.text(x + 1.1, y + h - 2.2, title, fontsize=8.4, fontweight="bold", color=title_color)
        for idx, ln in enumerate(lines):
            ax.text(x + 1.1, y + h - 4.5 - idx * 2.15, ln, fontsize=7.2, color="#2d3748")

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
         "• Localized inner waterlogging risk even before external rivers reach warning stage",
         "• Prescribed trigger (§4.4.2): Start pumps when Jiangping interior level reaches 2.8 m",
         "• Outside automatic coverage of Shanghai 2023 Trial Guidelines (Tier-1 & Tier-2 only)"],
        lw=1.5, title_color="#9c4221")

    box(1.2, 2.0, 56.3, 13.4, "#f0fff4", "#2f855a",
        "Cross-Boundary & Outer-Zone Polders (§4.4.2, Baihe 2026 Plan)",
        ["• 2 Baihe Tier-2 polders physically inside Jiangsu Huaqiao Grand Polder → operated by",
         "  Jiangsu Province under a bilateral joint flood-control agreement",
         "• 1 Tier-2 polder (Zhupu, 268 mu) outside Qingsong closes gates when Dongdaying pumps",
         "• Internal document discrepancy preserved: §2.3.1 cites 8 Tier-2 polders vs. §4.4.2 lists 9"],
        lw=1.3, title_color="#22543d")

    box(61.0, 38.2, 37.8, 21.3, "#f7fafc", "#2b6cb0",
        "Prescribed Governance Chain (2026 Official Plan)",
        ["• District tier: Qingpu District Flood Control HQ",
         "  (receives town plan revisions & filings, §8.4.1–8.4.2)",
         "• Town lead: Baihe Urban Construction Center",
         "  guides polder drainage, monitors Xiaozhaotun Port",
         "  (2.8 / 3.0 / 3.2 m alerts), triggers pre-drawdown",
         "• Village tier: Village flood leads execute directives",
         "• Realization state: Prescribed rule (no dispatch logs)"],
        lw=1.4, title_color="#1a365d")

    box(61.0, 19.6, 37.8, 16.4, "#fff5f5", "#c53030",
        "Superseded 2022 Plan Status (Unarchived)",
        ["• Legacy Qingbai Fu [2022] No. 12 URLs return HTTP 404",
         "  (removed online upon 2026 supersession)",
         "• Unverified 2022-specific items excluded from findings:",
         "  - 11,204 mu figure (vs. 11,486 mu in 2026 PDF)",
         "  - Taiping Village manager & Water Affairs Station",
         "    filing language (absent from 2026 official text)"],
        ls="--", lw=1.3, title_color="#9b2c2c")

    box(61.0, 2.0, 37.8, 15.4, "#faf5ff", "#6b46c1",
        "Jiangping Reported Area Across Four Documents",
        ["• 2000 as-built (Gazetteer):  746.93 ha (≈11,204 mu)",
         "• 2022 plan (HTTP 404):       11,204 mu (unarchived)",
         "• 2023 draft plan:            7.82 km²  (11,730 mu)",
         "• 2026 official plan:         11,486 mu (765.73 ha)",
         "→ Shared name does not imply static polygon boundary"],
        ls=":", lw=1.4, title_color="#553c9a")

    ax.annotate("", xy=(57.8, 48.0), xytext=(60.7, 48.0),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.6))
    ax.annotate("", xy=(55.8, 34.0), xytext=(60.7, 42.0),
                arrowprops=dict(arrowstyle="->", color="#2c5282", lw=1.2, ls="--"))
    return save_fig(fig, "fig8_baihe_nested_governance")


# =============================================================================
# 4. SYNCHRONIZED SUPPLEMENTARY TABLES S1–S6
# =============================================================================
def build_supplementary_tables() -> None:
    sp11c_supp = REPO_ROOT / "outputs" / "sp11c" / "supplementary"
    # Copy & update S1 (update Songjiang 1993 + Baihe 2026), S2, S3, S4; replace S5 with 3-level reconciliation; add S6 quantitative tables
    s1_rows = read_csv(sp11c_supp / "Table_S1_source_catalog_v2.csv")
    for r in s1_rows:
        if "Songjiang" in r.get("title", "") or "松江" in r.get("title", ""):
            for k in r:
                if "1991" in str(r[k]) or "VERIFY" in str(r[k]):
                    r[k] = str(r[k]).replace("ca. 1991–1992 [VERIFY: exact print imprint year]", "1993 (September 1993, Shanghai Scientific & Technical Publishers, ISBN 7-5323-3302-7/S·369)")
    if s1_rows:
        # Append Baihe 2026 official PDF entry cleanly matching existing columns
        cols = list(s1_rows[0].keys())
        new_row = {c: "" for c in cols}
        if "source_id" in new_row: new_row["source_id"] = "M11_BAIHE_2026"
        if "title" in new_row: new_row["title"] = "Baihe Town Flood and Typhoon Emergency Plan (Qingbai Fu [2026] No. 15)"
        if "source_type" in new_row: new_row["source_type"] = "official_rule"
        if "archive_status" in new_row: new_row["archive_status"] = "full_pdf_verified_online"
        if "locator_uri" in new_row: new_row["locator_uri"] = "https://www.shqp.gov.cn/zhengwu/bhzwgk/ml/2026/233/989405/04f2bf5fc87b46f48d11c1ea051bb9d0.pdf"
        if "sha256" in new_row: new_row["sha256"] = "2f78366e4ab092ac70dfcea525a55e673935f6dd9d57f3277da5c607823487ab"
        if "notes" in new_row: new_row["notes"] = "Official superseding 38-page PDF (issued 2026-06-30, published 2026-07-13); §§2.3.1 & 4.4.2 verify Qingsong-Jiangping(11,486 mu, 3.00 m)-Renzi(2.8 m) nesting, Urban Construction Center oversight, and 2 Jiangsu Huaqiao joint-protocol polders."
        s1_rows.append(new_row)
        write_csv(SUPP_DIR / "Table_S1_source_catalog_v3.csv", cols, s1_rows)

    for src_name, dst_name in [
        ("Table_S2_coding_rules_and_data_dictionary_en.csv", "Table_S2_coding_rules_and_data_dictionary_v3.csv"),
        ("Table_S3_full_wm_wg_paired_relations_v2.csv", "Table_S3_full_wm_wg_paired_relations_v3.csv"),
        ("Table_S4_outcome_evidence_inventory_v2.csv", "Table_S4_outcome_evidence_inventory_v3.csv"),
    ]:
        shutil.copy2(sp11c_supp / src_name, SUPP_DIR / dst_name)

    shutil.copy2(REPO_ROOT / "outputs" / "sp13a" / "sp13a_relation_row_group_reconciliation.csv",
                 SUPP_DIR / "Table_S5_relation_row_figure_reconciliation_v3.csv")
    shutil.copy2(REPO_ROOT / "outputs" / "sp13a" / "stations_1999_station_level_audit.csv",
                 SUPP_DIR / "Table_S6a_stations_1999_station_level_v3.csv")
    shutil.copy2(REPO_ROOT / "outputs" / "sp13a" / "zhoushi_1989_1999_differential_and_cpi_sensitivity.csv",
                 SUPP_DIR / "Table_S6b_zhoushi_1989_1999_cost_electricity_v3.csv")


# =============================================================================
# 5. MINIMAL ESSENTIAL AUTHOR VERIFICATION PACKAGE (REPO CSV + LOCAL-ONLY CROPS HTML)
# =============================================================================
def build_author_verification_package() -> list[dict]:
    items = [
        {
            "pack_id": "VPK_01",
            "priority": "P0",
            "source_file_local": "H00-03_周市镇志.pdf",
            "printed_and_pdf_page": "Printed p. 149 (PDF p. 183)",
            "crop_filename_local": "VPK_01_zhoushi_p149_cost_panel.png",
            "manuscript_v3_anchor": "Section 4.2.3; Fig. 5C1–C2; Table S6b",
            "key_values_to_sign_off": "1989–1999 Genglou vs. Miaojing irrigation water-fee cost (4.02→25.00 vs 3.90→25.00 CNY/mu; exact spreads +0.12, +0.03×6 yrs, 0.00×4 yrs), irrigation electricity per mu (11.10–19.70 vs 8.80–16.90 kWh/mu), Miaojing irrigated area drop (1,259→607→528 mu), and footnotes '排涝面积以联圩计算' / '排涝作业成本以联圩计算'.",
            "verbatim_excerpt": "表题：1989～1999年第一批电力排灌站成本及效益情况；分表：灌溉面积（亩）、效益（亩/每马力）、电度耗用（度/每亩，注：每年灌溉亩耗电度）、灌排水费成本（元/每亩，注：排涝作业成本以联圩计算）。",
            "github_redistribution": "Copyrighted local scan: page screenshot staged locally only (NOT pushed to GitHub).",
        },
        {
            "pack_id": "VPK_02",
            "priority": "P0",
            "source_file_local": "H00-03_周市镇志.pdf",
            "printed_and_pdf_page": "Printed pp. 150–151 (PDF pp. 184–185)",
            "crop_filename_local": "VPK_02_zhoushi_p150_stations.png",
            "manuscript_v3_anchor": "Section 4.2.3; Fig. 5B1–B2; Table S6a",
            "key_values_to_sign_off": "1999 active drainage-capable stations: Genglou 6 state (guoying) / 1 collective (incl. Nanjianjiao 37-hp engine); Miaojing 8 state (guoying) / 0 collective (excluding retired Zhuanglou; Putang visually corrected to 1 motor / 30 kW); 5 collective village small electric stations (Dongming build year corrected to 1995).",
            "verbatim_excerpt": "表题：1999年周市镇固定电力排灌站情况（表注：集体站6座，国营站28座，排涝面积是联圩的总面积）；1999年周市镇集体固定小电灌站情况。",
            "github_redistribution": "Copyrighted local scan: page screenshot staged locally only (NOT pushed to GitHub).",
        },
        {
            "pack_id": "VPK_03",
            "priority": "P0",
            "source_file_local": "H00-02_青浦水利志_XFZ35565.pdf",
            "printed_and_pdf_page": "Printed pp. 182–183 & 190–191 (PDF pp. 219–220 & 227–228)",
            "crop_filename_local": "VPK_03_qingpu_p182_190_jiangping.png",
            "manuscript_v3_anchor": "Section 4.2.1; Fig. 4A–B; Fig. 5A",
            "key_values_to_sign_off": "Jiangping 746.93 ha (558.7 ha arable, 51.1 ha water), 1999 flood (686.6 mm Meiyu, 3.93 m peak, ~2M CNY loss), 7.446M CNY main budget (50% municipal / 30% county / 20% town), 6-village management committee, 8 new 4 m sluices (Jiangjia Village unlisted in Table 5-3-2; pre-2000 4 sluices in Taiping 2 + Nanxing 2), separate 7.1 km Qingkun border dike (>0.8M CNY, p. 231 / PDF p. 268).",
            "verbatim_excerpt": "江平圩区总控制面积746.93公顷……总投资744.6万元（市50%、县30%、镇20%）……受益6村干部组成圩区管理委员会；表5-3-2未列江家村。",
            "github_redistribution": "Copyrighted local scan: page screenshot staged locally only (NOT pushed to GitHub).",
        },
        {
            "pack_id": "VPK_04",
            "priority": "P0",
            "source_file_local": "H00-02_青浦水利志_XFZ35565.pdf",
            "printed_and_pdf_page": "Printed pp. 166–168 (PDF pp. 203–205)",
            "crop_filename_local": "VPK_04_qingpu_p167_om_deficit.png",
            "manuscript_v3_anchor": "Section 4.1; Section 4.2.2; Table 1; Fig. 6",
            "key_values_to_sign_off": "End-2000 145 polders (40,592 ha controlled; 850.4 km dikes), 2000–2004 upgrading of 119 polders (74.70M CNY completed), and verbatim p. 167 county-level O&M observation (minority year-round management vs. majority guarded only in flood season with off-season theft).",
            "verbatim_excerpt": "除少数做到常年管理，制度健全，专人负责，效益明显外，大多数仅在汛期派人看管，平时无人过问，设施被盗现象时有发生。",
            "github_redistribution": "Copyrighted local scan: page screenshot staged locally only (NOT pushed to GitHub).",
        },
        {
            "pack_id": "VPK_05",
            "priority": "P0",
            "source_file_local": "H00-04_松江县水利志.pdf",
            "printed_and_pdf_page": "Colophon (PDF p. 18) & Overview p. 4 (PDF p. 27)",
            "crop_filename_local": "VPK_05_songjiang_colophon_1993.png",
            "manuscript_v3_anchor": "Section 3.1–3.2; Section 4.1; Table 1; References",
            "key_values_to_sign_off": "Verified publication date: September 1993 (Shanghai Scientific & Technical Publishers, ISBN 7-5323-3302-7/S·369); >1,000 → 135 polders; cumulative 233.56M CNY across all county water-conservancy works.",
            "verbatim_excerpt": "《松江县水利志》编志组编，上海科学技术出版社出版、发行，1993年9月第1版，ISBN 7-5323-3302-7/S·369。",
            "github_redistribution": "Copyrighted local scan: page screenshot staged locally only (NOT pushed to GitHub).",
        },
        {
            "pack_id": "VPK_06",
            "priority": "P0",
            "source_file_local": "Baihe 2026 Official PDF (04f2bf5fc87b46f48d11c1ea051bb9d0.pdf)",
            "printed_and_pdf_page": "PDF pp. 1, 3–4 (§2.3.1), 12 (§4.4.2), 33 (§8.4)",
            "crop_filename_local": "VPK_06_baihe_2026_p12_nesting.png",
            "manuscript_v3_anchor": "Section 4.4; Fig. 7; Fig. 8; Table S1",
            "key_values_to_sign_off": "Qingbai Fu [2026] No. 15 (SHA-256: 2f78366e...23487ab): Jiangping 11,486 mu & 3.00 m pre-drawdown; Renzi Tier-3 inside Jiangping (Jiangnan & Taiping villages, 2.8 m pump start); Town Urban Construction Center drainage management; 2 Jiangsu Huaqiao joint-protocol polders; internal 8 vs. 9 Tier-2 polder discrepancy.",
            "verbatim_excerpt": "镇圩区排水由城建中心指导管理。三级圩区：人字圩，位于江平圩区内，涉及江南村和太平村……江平圩区内水位达标2.8米，启动机泵……江平圩区水位达到3.00米时开启机泵预降。",
            "github_redistribution": "Public government disclosure PDF URL cited in Table S1; rendered crop staged locally.",
        },
        {
            "pack_id": "VPK_07",
            "priority": "P1",
            "source_file_local": "Official SIP Archives Digital HTML (Shengpu V01 & Xietang X01/X02) + Jiangsu Procurement Portal (SIP Lot B)",
            "printed_and_pdf_page": "V01:B11/B38/B42/B71–B78/B92/B96–B101; X01:B20; SIP Lot B Contract",
            "crop_filename_local": "(HTML/portal records — no PDF scan crop needed)",
            "manuscript_v3_anchor": "Section 4.2.2–4.2.3; Section 4.4; Fig. 5; Fig. 6; Fig. 7",
            "key_values_to_sign_off": "Optional author check of original print edition years for Shengpu & Xietang gazetteers (currently cited as 2021 SIP Archives official digital editions), Shengxi conflicts (2.32 vs. 3.23 km; 513 vs. 511 kW), and Jiangsu Procurement Portal signing date for SIP Lot B O&M contract (recorded as 17 December 2026 for 2027–2028 term).",
            "verbatim_excerpt": "V01:B96–B101 1971年体制下放给公社经营管理；V01:B92 每年10月下旬镇水利农机站布置三沟疏通整修，管水员划段包干；X01:B20 60年代效果甚微，1976年县拨款三年新农村建设彻底改变旧貌。",
            "github_redistribution": "Official public URLs cited in Table S1.",
        },
    ]
    write_csv(VERIF_DIR / "author_verification_items_v3.csv", list(items[0].keys()), items)

    # Render crisp local-only verification screenshots into LOCAL_CROP_PACK (outside repo!)
    crop_specs = [
        ("VPK_01_zhoushi_p149_cost_panel.png", LOCAL_RAW_DIR / "H00-03_周市镇志.pdf", 183),
        ("VPK_02_zhoushi_p150_stations.png", LOCAL_RAW_DIR / "H00-03_周市镇志.pdf", 184),
        ("VPK_03_qingpu_p182_190_jiangping.png", LOCAL_RAW_DIR / "H00-02_青浦水利志_XFZ35565.pdf", 219),
        ("VPK_03b_qingpu_p190_sluices.png", LOCAL_RAW_DIR / "H00-02_青浦水利志_XFZ35565.pdf", 227),
        ("VPK_04_qingpu_p167_om_deficit.png", LOCAL_RAW_DIR / "H00-02_青浦水利志_XFZ35565.pdf", 204),
        ("VPK_05_songjiang_colophon_1993.png", LOCAL_RAW_DIR / "H00-04_松江县水利志.pdf", 18),
        ("VPK_06_baihe_2026_p12_nesting.png", BAIHE_2026_PDF, 12),
    ]
    rendered = {}
    for fname, pdf_p, pno in crop_specs:
        if pdf_p.is_file():
            doc = pymupdf.open(pdf_p)
            pix = doc[pno - 1].get_pixmap(dpi=180)
            out_img = LOCAL_CROP_PACK / fname
            pix.save(out_img)
            rendered[fname] = out_img

    # Build a local-only self-contained HTML author sign-off workbench embedding those rendered page images
    cards = []
    for it in items:
        img_tag = ""
        cf = it["crop_filename_local"]
        if cf in rendered:
            b64 = base64.b64encode(rendered[cf].read_bytes()).decode("ascii")
            img_tag = f'<img src="data:image/png;base64,{b64}" style="max-width:100%;border:1px solid #cbd5e1;border-radius:6px;margin-top:10px;">'
        if it["pack_id"] == "VPK_03" and "VPK_03b_qingpu_p190_sluices.png" in rendered:
            b64b = base64.b64encode(rendered["VPK_03b_qingpu_p190_sluices.png"].read_bytes()).decode("ascii")
            img_tag += f'<img src="data:image/png;base64,{b64b}" style="max-width:100%;border:1px solid #cbd5e1;border-radius:6px;margin-top:10px;">'
        cards.append(
            f'<section style="background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:20px;margin-bottom:24px;">'
            f'<h2 style="margin:0 0 6px;color:#1e3a8a;">{html.escape(it["pack_id"])} [{html.escape(it["priority"])}] — {html.escape(it["source_file_local"])} ({html.escape(it["printed_and_pdf_page"])})</h2>'
            f'<p style="margin:4px 0;"><strong>正文定位：</strong>{html.escape(it["manuscript_v3_anchor"])}</p>'
            f'<p style="margin:4px 0;"><strong>待签核核心数字与事实：</strong>{html.escape(it["key_values_to_sign_off"])}</p>'
            f'<p style="margin:4px 0;background:#f8fafc;padding:8px 12px;border-left:3px solid #2563eb;"><strong>原文关键摘录：</strong>{html.escape(it["verbatim_excerpt"])}</p>'
            f'{img_tag}'
            f'</section>'
        )
    html_wb = (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<title>SP-13B 作者最小必要原始资料签核包（本地离线版）</title></head>'
        '<body style="font-family:PingFang SC,Microsoft YaHei,sans-serif;max-width:1040px;margin:24px auto;background:#f4f3ef;padding:0 16px;line-height:1.65;color:#1f2933;">'
        '<h1>SP-13B 最小必要原始资料作者签核工作台（本地离线版·不上传GitHub）</h1>'
        '<p>本页面直接内嵌来自作者本地原件的关键页高清截图，与 Manuscript v3 转录数字一一对照，方便作者快速逐页签核。</p>'
        + "".join(cards) + "</body></html>"
    )
    (LOCAL_CROP_PACK / "AUTHOR_VERIFICATION_WORKBENCH_LOCAL.html").write_text(html_wb, encoding="utf-8")
    return items


def main() -> None:
    lit_v2 = build_literature_matrix_v2()
    corr = build_correction_and_cpi_erratum()
    fig_manifest = build_v3_figures()
    build_supplementary_tables()
    vpk = build_author_verification_package()

    summary = {
        "stage": "SP-13B",
        "baseline_branch": "sp-13a-review-driven-refinement",
        "baseline_sha": "5893a093b78d3f946fd6f12b3f568844c0063382",
        "core_literature_total": len(lit_v2),
        "core_literature_full_text_verified": sum(1 for r in lit_v2 if r["access_status"] == "full_text_verified"),
        "correction_entries": len(corr),
        "v3_figures_count": len(fig_manifest),
        "v3_figures": fig_manifest,
        "author_verification_pack_items": len(vpk),
        "local_crop_workbench": str(LOCAL_CROP_PACK / "AUTHOR_VERIFICATION_WORKBENCH_LOCAL.html").replace("\\", "/"),
        "human_verified_count": 0,
    }
    (OUT_DIR / "sp13b_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SP-13B asset pipeline completed.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
