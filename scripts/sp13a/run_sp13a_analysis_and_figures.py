# -*- coding: utf-8 -*-
"""
SP-13A Reproducible Analytical Pipeline & Scientific Figure Calibration.

Reads frozen baseline data (data/sp07d_v02, data/sp08b_core, outputs/sp08b, outputs/sp09b,
outputs/sp11c) WITHOUT modifying any frozen file, computes all Part A–D quantitative refinements,
generates structured incremental evidence/correction tables in outputs/sp13a/, and renders four
publication-clean reproducible figures (SVG, PDF, 450 DPI PNG).
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUT_DIR = REPO_ROOT / "outputs" / "sp13a"
FIG_DIR = OUT_DIR / "figures"
FIG_DATA_DIR = OUT_DIR / "figure_data"

OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)
FIG_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Matplotlib clean academic styling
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
    "svg.fonttype": "none",  # keep SVG text editable
    "pdf.fonttype": 42,
})


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# =============================================================================
# 1. PART A: FIVE CORE LITERATURE VERIFICATION CATALOG
# =============================================================================
def build_part_a_literature_matrix() -> list[dict]:
    rows = [
        {
            "lit_id": "SP13A_LIT_01",
            "citation": "Nolf, C., Xie, Y., Vannoorbeeck, F., & Chen, B. (2021)",
            "title": "Delta management in evolution: a comparative review of the Yangtze River Delta and Rhine-Meuse-Scheldt Delta",
            "venue": "Asia-Pacific Journal of Regional Science, 5(2), 597-624",
            "doi_or_url": "https://doi.org/10.1007/s41685-020-00177-1",
            "access_status": "full_text_verified",
            "http_or_access_note": "HTTP 200 full HTML (75,628 chars) retrieved via institutional SpringerLink access (Zhejiang University Library); OpenAlex oa_status=closed.",
            "existing_scope_verified": "Macro-delta comparative mapping (Delta Urbanism) & policy review of RMS Delta vs. Taihu Basin (§3.1 macro authorities CWRC/TBA/8 units; §3.3 four macro Taihu phases <1949, 1949-1984, 1984-2002, 2002-present; §4.3 heritage & participation contrast; §5 nuances binary European bottom-up vs. Chinese top-down narratives).",
            "our_added_data": "Unit-level local water gazetteer primary archives (Qingpu, Songjiang, Zhoushi, Shengpu, Xietang): individual polder sluices, 1999 pumping-station ownership/capacity tables, 1976 & 2000 multi-tier budgets, 1989-1999 dual-scale cost/kWh panel, and 2011-2028 municipal/township polder instruments.",
            "our_added_analysis": "Micro-archival WM-WG relational pairing across 3 orthogonal dimensions (structural correspondence, actual operational practice, outcome representation), task-specific state-vs-collective divergence inside neighboring towns, and realization-state stratification of contemporary instruments.",
            "still_unresolved": "Independent biophysical/hydrological monitoring and causal attribution of governance arrangements to flood or water-quality outcomes; historical cadastral GIS boundary overlays.",
            "prohibited_novelty_claim": "Must NOT claim to be the first to compare Taihu/YRD with the Dutch/RMS delta, first to map hydrological vs. administrative units, or first to critique simple centralization/decentralization binaries.",
        },
        {
            "lit_id": "SP13A_LIT_02",
            "citation": "Wang, Y.-W., Pendlebury, J., & Nolf, C. (2023)",
            "title": "The water heritage of China: the polders of Tai Lake Basin as continuing landscape",
            "venue": "Planning Perspectives, 38(5), 949-974 (published online 29 Nov 2022)",
            "doi_or_url": "https://doi.org/10.1080/02665433.2022.2135131",
            "access_status": "full_text_verified",
            "http_or_access_note": "Direct Taylor & Francis URL returned HTTP 403 Forbidden (anti-bot block, NOT paywall); OpenAlex confirms hybrid OA (CC-BY-NC-ND); full 27-page published PDF (7.15 MB, 79,312 chars) verified from Newcastle University official repository (outputs.ncl.ac.uk / Figshare 34460631).",
            "existing_scope_verified": "Long-term cultural landscape & heritage trajectory since 5th c. BCE ('continuing landscape'): tangpu -> jing-bang creek polders -> post-1949 land reform & People's Communes (1958-1983); 1959 Jiangsu/Suzhou/Beijing Academy field study of 28 polders (Wujiang, Kunshan, Changshu, p.16); Fandian Polder 1954 vs. 1987 morphological layout (Fig. 8, p.16); lake reclamation (498 new polders, 239 lakes, ~530 km2 by 1985); cites Zhang & Wu (2012) on Wujiang-Zhejiang border disputes (p.17).",
            "our_added_data": "Primary county/township engineering and financial ledgers absent from Wang et al. (0 mentions of Jiangping, Shengpu, or Zhoushi): Jiangping 1999-2000 event chain & 8-sluice village register; Shengxi 1976 4-source budget & 1999 station ownership/kW table; Zhoushi 1999 station registry & 1989-1999 cost/kWh panel; Qingpu 2000 county O&M record; Baihe 2026 nested flood plan.",
            "our_added_analysis": "Analytical shift from cultural heritage morphology to institutional-fit & multi-level governance evaluation: separating asset ownership from dispatch authority, showing single-station irrigation cost decoupling from kWh/mu electricity use, contrasting construction closure against off-season O&M deficits, and stratifying 2011-2028 urban polder instruments.",
            "still_unresolved": "Longitudinal GIS tracking of historic-to-urban polder morphology across our three micro-cases; field-level heritage/stakeholder interviews.",
            "prohibited_novelty_claim": "Must NOT claim to be the first to link Taihu polder morphology to collectivization/joint-polder consolidation, first to discuss 1950s polder-merging experiments, or first to note Wujiang inter-provincial polder disputes.",
        },
        {
            "lit_id": "SP13A_LIT_03",
            "citation": "Zhang, G. [张根福] (2012)",
            "title": "圩区建设与生态、社会效应：20世纪50—70年代太湖流域联圩并圩的考察",
            "venue": "中央民族大学学报（哲学社会科学版）, 39(4), 36-41 (reprinted in 中国社会科学文摘 2012(11))",
            "doi_or_url": "No Crossref DOI; CNKI/Wanfang subscription database",
            "access_status": "metadata_and_secondary_summary_only",
            "http_or_access_note": "Full text not publicly accessible without institutional CNKI/Wanfang login; verified bibliographic metadata and scholarly summary via public academic indices. Flagged for author institutional full-text check.",
            "existing_scope_verified": "Historical-sociological analysis of 1950s-1970s Taihu joint-polder consolidation (lianwei bingwei), examining drivers after flood shocks, transformation of Jiangnan water-network landscapes, and dual ecological/social consequences (agricultural protection alongside ecological disruption and water conflicts).",
            "our_added_data": "Post-1970s through 1999-2000 micro-archival panels (Jiangping 1999-2000; Shengxi 1976-1999; Zhoushi 1989-1999) plus 2011-2028 contemporary urbanized polder instruments.",
            "our_added_analysis": "Formalized WM-WG relational database comparing facility ownership, dual-scale cost accounting, and construction-O&M asymmetry across jurisdictions, extending beyond the 1950s-1970s collective period into reform-era and contemporary urban governance.",
            "still_unresolved": "Direct page-level citation comparison pending author full-text inspection of Zhang (2012) via CNKI.",
            "prohibited_novelty_claim": "Must NOT claim to be the first historical study of 1950s-1970s joint-polder consolidation or its ecological and social trade-offs.",
        },
        {
            "lit_id": "SP13A_LIT_04",
            "citation": "Zhang, G., & Wu, Y. [张根福、吴月芽] (2012)",
            "title": "苏浙边界的水利纠纷与政府运作——以20世纪50-60年代吴江县联圩引起的省际纠纷为例",
            "venue": "浙江社会科学, (9), 91-96, 158",
            "doi_or_url": "https://doi.org/10.14167/j.zjss.2012.09.003",
            "access_status": "chndoi_and_secondary_summary_only",
            "http_or_access_note": "chndoi.org resolves HTTP 200 to CNKI (kns.cnki.net); journal homepage zjss.com.cn timed out on TLS; full text requires institutional CNKI access. Also directly cited in Wang, Pendlebury & Nolf (2023, p. 17). Flagged for author full-text check.",
            "existing_scope_verified": "Archival case study of 1950s-1960s Jiangsu-Zhejiang inter-provincial water disputes triggered by Wujiang County's joint-polder expansion, analyzing intergovernmental bargaining, cross-provincial flood-risk transfer, and state coordination under planned-economy administrative boundaries.",
            "our_added_data": "Sub-county/inter-village archival cases in Shanghai Qingpu (Jiangping + Qingkun boundary dike + Baihe 2026 Huaqiao joint protocol), Suzhou Shengpu (Shengxi), and Kunshan Zhoushi (Miaojing & Genglou), plus contemporary 2011-2028 statutory/municipal mechanisms.",
            "our_added_analysis": "Demonstrates that boundary interfaces persist not only at provincial borders (as shown by Zhang & Wu) but recursively down to inter-village, township, and nested secondary/tertiary polder scales (e.g., Qingsong -> Jiangping -> Renzi), paired with internal task/ownership differentiation.",
            "still_unresolved": "Direct archival comparison of provincial negotiation mechanisms pending author full-text inspection of Zhang & Wu (2012) via CNKI.",
            "prohibited_novelty_claim": "Must NOT claim to be the first to document Jiangsu-Zhejiang cross-boundary polder disputes or intergovernmental friction caused by lianwei.",
        },
        {
            "lit_id": "SP13A_LIT_05",
            "citation": "Cui, H., & Sun, J. [崔昊杰、孙建忠] (2022)",
            "title": "吴江长三角生态绿色一体化发展示范区圩区工程管理思考",
            "venue": "水利发展研究 (Water Resources Development Research), 22(9) [reprinted on MWR Development Research Center portal 2023-02-10]",
            "doi_or_url": "https://www.waterinfo.com.cn/xsyj/tszs/202302/t20230210_35362.html",
            "access_status": "full_text_verified",
            "http_or_access_note": "HTTP 200 full HTML (4,916 chars) retrieved directly from official MWR Development Research Center portal (waterinfo.com.cn); exact page numbers in 2022 vol. 22(9) print issue flagged for author check.",
            "existing_scope_verified": "Contemporary practitioner diagnosis of Wujiang District (2021: 122 joint polders, 1,469.5 km dikes, 505 drainage stations, 766 flood gates, 82 grading gates, 71 locks, 1,842 m3/s drainage capacity). Documents 3 historical management modes (water-station direct; town-entrusted water station; town/village direct), 2020 grass-roots integration assigning all polder engineering management to town governments (595 staff, ~45.28M CNY), and core operational dilemmas: '重防汛安全，轻调水引流' (including pumps built without sluices) and '重短时投入，轻长效管护' (300M CNY construction in 2021 vs. tight O&M budgets and dike encroachment). Recommends marketized O&M, responsibility lists, and smart control zones.",
            "our_added_data": "Long-term historical synthesis (8th c. CE-present), multi-county 1950-2000 micro-archival panels outside Wujiang (Qingpu, Shengpu, Zhoushi, Xietang), and cross-jurisdiction contemporary instruments across Shanghai, SIP, Wuxi, Jiaxing, and Wujiang.",
            "our_added_analysis": "Embeds practitioner observations like Cui & Sun's '重建轻管' and flood-vs-water-exchange tensions into a rigorous 13-century historical-institutional & IWRM framework, adding: (1) archival proof that construction-O&M asymmetry pre-dates modern urbanization (Qingpu 2000), (2) formal realization-state stratification preventing policy/plan rhetoric from being conflated with execution, and (3) bounded international comparison with Dutch water governance.",
            "still_unresolved": "Independent polder-level post-2020 O&M expenditure audits and biophysical performance evaluation of Wujiang's 2020 township integration reform.",
            "prohibited_novelty_claim": "Must NOT claim to be the first to identify contemporary Taihu polder '重建轻管' (construction over O&M), flood-vs-water-exchange operational conflict, or township-level management mode diversity.",
        },
    ]
    write_csv(OUT_DIR / "sp13a_literature_contribution_matrix.csv", list(rows[0].keys()), rows)
    return rows


# =============================================================================
# 2. PART B: BAIHE 2022 (UNARCHIVED 404) VS. BAIHE 2026 (ARCHIVED PDF) DELTA
# =============================================================================
def build_part_b_baihe_delta() -> dict:
    # Incremental structured evidence, WM, WG, relation, and area-comparison records
    baihe_sources = [
        {
            "source_id": "M03",
            "title": "关于印发《白鹤镇防汛防台总体预案》的通知（青白府〔2022〕12号）",
            "issue_date": "2022-06-22",
            "url_notice": "https://www.shqp.gov.cn/baih/bhzwgk/ml/jg/20220720/954414.html",
            "url_pdf": "https://www.shqp.gov.cn/baih/baih/upload/202207/0721_162616_120.pdf",
            "access_status": "http_404_removed_online_readable_not_archived",
            "sha256": "",
            "verification_note": "Both legacy URLs return HTTP 404 (custom shqp.gov.cn .img404 page) in both Python urllib and live Chromium browser; Wayback Machine CDX returns 0 snapshots; exhaustive scan of /zhengwu/bhzwgk/ml/jg/ confirms sequential index skips 青白府〔2022〕12号 (QE7205000-2022-0006) between 11号 and 13号, indicating removal upon supersession. 2022-specific clauses (11,204 mu; Taiping Village full-time manager; filing with Water Affairs Station) remain unverified pending author local copy.",
        },
        {
            "source_id": "M11_BAIHE_2026",
            "title": "青浦区白鹤镇人民政府关于印发《白鹤镇防汛防台专项应急总体预案》的通知（青白府〔2026〕15号）",
            "issue_date": "2026-06-30 (published 2026-07-13; index QE730300020260001)",
            "url_notice": "https://www.shqp.gov.cn/zhengwu/bhzwgk/ml/2026/233/989405.html",
            "url_pdf": "https://www.shqp.gov.cn/zhengwu/bhzwgk/ml/2026/233/989405/04f2bf5fc87b46f48d11c1ea051bb9d0.pdf",
            "access_status": "full_pdf_verified_online",
            "sha256": "2f78366e4ab092ac70dfcea525a55e673935f6dd9d57f3277da5c607823487ab",
            "verification_note": "Live HTTP 200 official 38-page PDF (452,366 bytes) verified verbatim via PyMuPDF. Confirms Qingsong Tier-1 -> Jiangping Tier-2 (11,486 mu; 3.00 m pre-drawdown) -> Renzi Tier-3 (Jiangnan & Taiping villages, 2.9-3.2 m elevation, 2.8 m pump start), Town Urban Construction Center (城建中心) drainage oversight, filing with District Flood Control HQ (§8.4), and 2 Jiangsu Huaqiao cross-provincial polders. Preserves internal count discrepancy (§2.3.1: 8 Tier-2 polders vs. §4.4.2: 9 Tier-2 polders).",
        },
    ]
    write_csv(OUT_DIR / "baihe_source_verification.csv", list(baihe_sources[0].keys()), baihe_sources)

    # Incremental WM/WG/Relation records for Baihe 2026 (strictly kept separate from frozen v0.2 JSONL)
    baihe_inc_records = [
        {
            "record_layer": "evidence",
            "record_id": "EV_13A_BH26_01",
            "source_id": "M11_BAIHE_2026",
            "locator": "PDF pp. 3-4 (§2.3.1 工程体系)",
            "entity_or_scope": "ENT_POLD_QP_JIANGPING_2026; ENT_POLD_QP_RENZI_2026; ENT_ZONE_QINGSONG_T1",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "uncertain_continuity_vs_2000_and_2022",
            "content_summary": "Baihe Town lies in NW Qingsong Grand Control Zone (2 district-managed + 16 town-managed control pump-gates along Wusong River; 17,770 mu total controlled area; 19 drainage pump-gates / 30 units / 30.55 m3/s; 14 single sluices; 53.3 km first-line dikes). Jiangping Polder is the largest secondary polder at 11,486 mu (=765.73 ha); due to terrain relief, tertiary Renzi Polder sits nested inside Jiangping Polder to prevent localized waterlogging before external rivers reach warning stage.",
        },
        {
            "record_layer": "evidence",
            "record_id": "EV_13A_BH26_02",
            "source_id": "M11_BAIHE_2026",
            "locator": "PDF p. 12 (§4.4.2 镇区和圩区排水（排涝）方案) & p. 33 (§8.4 预案管理)",
            "entity_or_scope": "ENT_POLD_QP_JIANGPING_2026; ENT_POLD_QP_RENZI_2026; ENT_ACT_BH_CJZX; ENT_POLD_BH_HUAQIAO_2",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "non_longitudinal_formal_rule",
            "content_summary": "Town polder drainage is guided and managed by Town Urban Construction Center (城建中心). Renzi Tier-3 Polder sits inside Jiangping Polder spanning Jiangnan & Taiping villages (ground elevation 2.9-3.2 m); pumps start when Jiangping interior level reaches 2.8 m. Jiangping Tier-2 Polder starts pumps for pre-drawdown at 3.00 m (vs. 2.9 m for five smaller Qingsong Tier-2 polders). Two Baihe Tier-2 polders inside Jiangsu Huaqiao Grand Polder are managed/operated by Jiangsu under a joint flood-control agreement. Plan revisions are filed with District Flood Control HQ (§8.4.1-8.4.2).",
        },
        {
            "record_layer": "wm_fact",
            "record_id": "WM_13A_JP26_01",
            "source_id": "M11_BAIHE_2026",
            "locator": "§2.3.1 & §4.4.2",
            "entity_or_scope": "ENT_POLD_QP_JIANGPING_2026",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "uncertain_continuity_vs_2000_746.93ha",
            "content_summary": "Tier-2 polder nested inside Qingsong Tier-1 zone; controlled area 11,486 mu (765.73 ha); prescribed pump pre-drawdown threshold 3.00 m.",
        },
        {
            "record_layer": "wm_fact",
            "record_id": "WM_13A_RZ26_01",
            "source_id": "M11_BAIHE_2026",
            "locator": "§2.3.1 & §4.4.2",
            "entity_or_scope": "ENT_POLD_QP_RENZI_2026",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "uncertain_continuity_vs_pre2000_renzi",
            "content_summary": "Tier-3 polder nested inside Jiangping Polder spanning Jiangnan & Taiping villages (elevation 2.9-3.2 m); prescribed pump activation threshold when Jiangping interior reaches 2.8 m.",
        },
        {
            "record_layer": "wg_fact",
            "record_id": "WG_13A_BH26_01",
            "source_id": "M11_BAIHE_2026",
            "locator": "§4.4.2 & §8.4.1-8.4.2",
            "entity_or_scope": "ENT_ACT_BH_CJZX (Baihe Town Urban Construction Center)",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "replaces_unverified_2022_water_station_reference",
            "content_summary": "Baihe Town Urban Construction Center (城建中心) holds formal guidance and management mandate over town polder drainage, flood monitoring (Xiaozhaotun Port 2.8/3.0/3.2 m warning tiers), and pre-drawdown; plan revisions filed with Qingpu District Flood Control HQ.",
        },
        {
            "record_layer": "wg_fact",
            "record_id": "WG_13A_BH26_02",
            "source_id": "M11_BAIHE_2026",
            "locator": "§4.4.2 (p. 12)",
            "entity_or_scope": "ENT_ACT_JS_HUAQIAO_JOINT",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "cross_provincial_protocol_rule_only",
            "content_summary": "Two Baihe Tier-2 polders physically located inside Jiangsu Huaqiao Grand Polder are assigned to Jiangsu Province for management and operation under a joint flood-control agreement (联合防汛协议).",
        },
        {
            "record_layer": "relation",
            "record_id": "REL_13A_001",
            "source_id": "M11_BAIHE_2026",
            "locator": "§2.3.1 & §4.4.2",
            "entity_or_scope": "WM_13A_JP26_01 <-> WG_13A_BH26_01",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "prescribed_rule_execution_unverified",
            "content_summary": "Explicit prescribed operational rule linking Jiangping Tier-2 Polder (3.00 m pre-drawdown) to Baihe Town Urban Construction Center drainage management; actual pump execution logs unverified.",
        },
        {
            "record_layer": "relation",
            "record_id": "REL_13A_002",
            "source_id": "M11_BAIHE_2026",
            "locator": "§2.3.1 & §4.4.2",
            "entity_or_scope": "WM_13A_RZ26_01 <-> WG_13A_BH26_01",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "prescribed_rule_execution_unverified",
            "content_summary": "Explicit prescribed nested drainage rule for Renzi Tier-3 Polder (inside Jiangping; Jiangnan & Taiping villages; 2.8 m pump start) under Baihe Town Urban Construction Center oversight; village-level manager clause from unarchived 2022 draft NOT present in 2026 text.",
        },
        {
            "record_layer": "relation",
            "record_id": "REL_13A_003",
            "source_id": "M11_BAIHE_2026",
            "locator": "§4.4.2 (p. 12)",
            "entity_or_scope": "ENT_POLD_BH_HUAQIAO_2 <-> WG_13A_BH26_02",
            "realization_status": "prescribed",
            "link_status": "explicit",
            "continuity_status": "cross_provincial_protocol_execution_unverified",
            "content_summary": "Explicit cross-provincial delegation rule assigning operation of 2 Shanghai Baihe polders inside Jiangsu Huaqiao Grand Polder to Jiangsu under joint flood protocol; actual joint dispatch logs unverified.",
        },
    ]
    write_csv(OUT_DIR / "baihe_2026_incremental_wm_wg_records.csv", list(baihe_inc_records[0].keys()), baihe_inc_records)

    # Four-document area & institutional comparison table for Jiangping / Renzi
    area_compare = [
        {
            "doc_vintage": "2000 as-built baseline",
            "source_id": "H00-02 (Qingpu Water Conservancy Gazetteer, 2006, pp. 182-183)",
            "archive_status": "original_archived",
            "jiangping_area_raw": "746.93 ha",
            "jiangping_area_mu": "11203.95",
            "jiangping_area_km2": "7.469",
            "renzi_status": "Merged with Loutan into Jiangping (end-2000)",
            "prescribed_or_recorded_wg": "6-village polder management committee formed upon completion (recorded_action); post-2000 logs unavailable",
            "boundary_continuity_verdict": "Historical baseline; physical polygon unavailable",
        },
        {
            "doc_vintage": "2022 flood plan (青白府〔2022〕12号)",
            "source_id": "M03 (legacy URLs HTTP 404; removed online)",
            "archive_status": "readable_not_archived (HTTP 404)",
            "jiangping_area_raw": "11,204 mu (prior SP-05/07 excerpt; unverified against PDF)",
            "jiangping_area_mu": "11204",
            "jiangping_area_km2": "7.469",
            "renzi_status": "Tier-3 nested polder inside Jiangping (Jiangnan & Taiping villages); 2.80 m trigger",
            "prescribed_or_recorded_wg": "Unverified excerpt: Taiping Village full-time manager reporting to Water Affairs Station (水务所)",
            "boundary_continuity_verdict": "inferred_candidate (11,204 mu likely inherited 2000 statistical figure; PDF unarchived)",
        },
        {
            "doc_vintage": "2023 draft planning opinion (M00-04)",
            "source_id": "M00-04 (Qingpu Planning Control Elements Table, p. 8)",
            "archive_status": "original_archived (draft plan)",
            "jiangping_area_raw": "7.82 km2",
            "jiangping_area_mu": "11730",
            "jiangping_area_km2": "7.820",
            "renzi_status": "Listed separately as 0.41 km2 (615 mu; max drainage level 2.8 m, pump 0.7 m3/s)",
            "prescribed_or_recorded_wg": "Ex-ante planning control parameters only (14.3 m3/s planned pump capacity; 3.0 m max level)",
            "boundary_continuity_verdict": "uncertain (+35 ha / +4.7% vs. 2000; draft planning footprint != existing boundary)",
        },
        {
            "doc_vintage": "2026 official flood plan (青白府〔2026〕15号)",
            "source_id": "M11_BAIHE_2026 (live HTTP 200 PDF, SHA-256 verified)",
            "archive_status": "full_pdf_verified_online",
            "jiangping_area_raw": "11,486 mu",
            "jiangping_area_mu": "11486",
            "jiangping_area_km2": "7.657",
            "renzi_status": "Explicit Tier-3 polder inside Jiangping (Jiangnan & Taiping villages, 2.9-3.2 m elev., 2.8 m pump start)",
            "prescribed_or_recorded_wg": "Town Urban Construction Center (城建中心) guides/manages drainage; plan filed with District Flood Control HQ (§8.4); 3.00 m Jiangping pre-drawdown",
            "boundary_continuity_verdict": "uncertain (+282 mu / +18.8 ha vs. 2000; confirms shifting administrative/operational accounting across 2000-2026)",
        },
    ]
    write_csv(OUT_DIR / "jiangping_four_document_area_institution_comparison.csv", list(area_compare[0].keys()), area_compare)
    return {"sources": baihe_sources, "records": baihe_inc_records, "area_compare": area_compare}


# =============================================================================
# 3. PART C1: 1999 PUMPING STATION GROUPING (COUNT + CAPACITY + BUILD ERA)
# =============================================================================
def build_part_c1_station_analysis() -> tuple[list[dict], list[dict]]:
    raw_stations = [
        # (polder, town, station, build_year, rebuild_note, raw_func, norm_func, raw_own, norm_own, status, kw, flow_m3s, irr_mu, source_ev)
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Xiangyang (向阳)", 1974, "1988 rebuild", "纯灌", "pure_irrigation", "集体", "collective", "active", 30.0, 0.45, 350, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Hongqi (红旗)", 1959, "1963/78/87 rebuild", "纯灌", "pure_irrigation", "国有", "state", "active", 30.0, 0.45, 400, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Wangfang (旺坊)", 1974, "1986/98 rebuild", "排灌结合", "dual_drainage_irrigation", "集体", "collective", "active", 60.0, 0.90, 250, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Yuejin (跃进)", 1959, "1981/83 rebuild", "排灌结合", "dual_drainage_irrigation", "国有", "state", "active", 140.0, 2.45, 650, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Chuangxin (创新)", 1977, "", "纯灌", "pure_irrigation", "集体", "collective", "active", 31.0, 0.44, 500, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Shengxi (胜西)", 1985, "2000 rebuild", "纯排", "pure_drainage", "集体", "collective", "active", 30.0, 2.00, None, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Qingxi (庆西)", 1976, "", "纯排", "pure_drainage", "集体", "collective", "active", 118.0, 2.00, None, "EV_H09"),
        ("Shengxi Joint Polder", "Shengpu Town (Wu County)", "Gupu (沽浦)", 1976, "", "纯排", "pure_drainage", "集体", "collective", "active", 74.0, 1.80, None, "EV_H09"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Yijiabang (一家浜)", 1962, "1997 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 50.0, None, 582, "EV_H11"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Gengbei (更北)", 1965, "1984 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 59.0, None, 142, "EV_H11"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Lanjing (兰泾)", 1967, "1981 rebuild", "单排", "pure_drainage", "国营", "state", "active", 30.0, None, 680, "EV_H11"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Genglou (更楼)", 1958, "1988 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 67.0, None, 1248, "EV_H11"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Sunjiaqiao (孙家桥)", 1965, "", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 14.0, None, 434, "EV_H11"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Lougubang (娄古浜)", 1976, "", "灌排", "dual_drainage_irrigation", "集体", "collective", "active", 30.0, None, 903, "EV_H11"),
        ("Genglou Joint Polder", "Zhoushi Town (Kunshan)", "Nanjianjiao (南尖角)", 1978, "engine-driven 37 hp", "单排", "pure_drainage", "国营", "state", "active_engine_37hp", None, None, None, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Lianqin (联勤)", 1984, "", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 30.0, None, 567, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Putang (浦塘)", 1965, "1992 rebuild; visual OCR fix 1-30 kW", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 30.0, None, 860, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Zhangjing (章泾)", 1988, "", "单灌", "pure_irrigation", "集体", "collective", "active", 30.0, None, 589, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Dongmiaojing (东庙泾)", 1967, "1987 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 28.0, None, 805, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Ximiaojing (西庙泾)", 1958, "1989 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 75.0, None, 607, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Dongming (东明)", 1963, "1977 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 22.0, None, 564, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Xuchang (许昌)", 1987, "", "单灌", "pure_irrigation", "国营", "state", "active", 22.0, None, 370, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Wangjiabang (王家浜)", 1970, "", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 28.0, None, 246, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Shengli (胜利)", 1960, "1984 rebuild", "灌排", "dual_drainage_irrigation", "国营", "state", "active", 77.0, None, 813, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Zhuanglou (庄娄)", 1963, "1977 rebuild; retired (已报废)", "灌排", "dual_drainage_irrigation", "国营", "state", "retired", 22.0, None, None, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Shidonghe (市东河)", 1975, "1991 rebuild", "单排", "pure_drainage", "国营", "state", "active", 55.0, None, None, "EV_H11"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Pingzhuang small (平庄小电灌)", 1994, "village small electric", "单灌", "pure_irrigation", "集体", "collective", "active", 7.5, None, 93, "EV_H12"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Zhujiawan small (朱家湾小电灌)", 1994, "village small electric", "单灌", "pure_irrigation", "集体", "collective", "active", 15.0, None, 270, "EV_H12"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Dongming small (东明小电灌)", 1995, "village small electric; OCR fix 1995", "单灌", "pure_irrigation", "集体", "collective", "active", 7.5, None, 178, "EV_H12"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Yangzhuang-1 small (杨庄1小电灌)", 1996, "village small electric", "单灌", "pure_irrigation", "集体", "collective", "active", 7.5, None, 120, "EV_H12"),
        ("Miaojing Joint Polder", "Zhoushi Town (Kunshan)", "Yangzhuang-2 small (杨庄2小电灌)", 1996, "village small electric", "单灌", "pure_irrigation", "集体", "collective", "active", 7.5, None, 170, "EV_H12"),
    ]

    station_rows = []
    for r in raw_stations:
        station_rows.append({
            "polder": r[0],
            "town": r[1],
            "station_name": r[2],
            "year_snapshot": 1999,
            "build_year": r[3],
            "era_vs_1971": "pre_1971" if r[3] < 1971 else "post_1971",
            "rebuild_or_note": r[4],
            "raw_function_term": r[5],
            "function_group": r[6],
            "raw_ownership_term": r[7],
            "ownership_group": r[8],
            "operational_status": r[9],
            "installed_kw": "" if r[10] is None else r[10],
            "flow_m3s": "" if r[11] is None else r[11],
            "irrigated_area_mu": "" if r[12] is None else r[12],
            "evidence_id": r[13],
        })
    write_csv(OUT_DIR / "stations_1999_station_level_audit.csv", list(station_rows[0].keys()), station_rows)

    summary_rows = []
    for polder in ["Shengxi Joint Polder", "Genglou Joint Polder", "Miaojing Joint Polder"]:
        p_all = [r for r in raw_stations if r[0] == polder]
        p_act = [r for r in p_all if r[9] != "retired"]
        for grp_label, fltr in [
            ("pure_drainage", lambda x: x[6] == "pure_drainage"),
            ("dual_drainage_irrigation", lambda x: x[6] == "dual_drainage_irrigation"),
            ("drainage_capable_subtotal", lambda x: x[6] in ("pure_drainage", "dual_drainage_irrigation")),
            ("pure_irrigation", lambda x: x[6] == "pure_irrigation"),
            ("all_active_stations", lambda x: True),
        ]:
            sub = [x for x in p_act if fltr(x)]
            st = [x for x in sub if x[8] == "state"]
            co = [x for x in sub if x[8] == "collective"]
            st_kw = sum(x[10] for x in st if x[10] is not None)
            co_kw = sum(x[10] for x in co if x[10] is not None)
            tot_kw = st_kw + co_kw
            st_fl = sum(x[11] for x in st if x[11] is not None)
            co_fl = sum(x[11] for x in co if x[11] is not None)
            tot_fl = st_fl + co_fl
            eng_cnt = sum(1 for x in sub if x[9] == "active_engine_37hp")
            raw_terms = "; ".join(sorted({f"{x[7]}/{x[5]}" for x in sub}))
            summary_rows.append({
                "polder": polder,
                "snapshot_year": 1999,
                "function_stratum": grp_label,
                "listed_total_in_polder": len(p_all),
                "retired_excluded": len(p_all) - len(p_act),
                "active_denominator": len(sub),
                "state_count": len(st),
                "collective_count": len(co),
                "state_count_pct": round(100.0 * len(st) / len(sub), 1) if sub else "",
                "electric_kw_complete_n": sum(1 for x in sub if x[10] is not None),
                "engine_non_kw_n": eng_cnt,
                "state_kw": round(st_kw, 1),
                "collective_kw": round(co_kw, 1),
                "state_kw_pct_of_known": round(100.0 * st_kw / tot_kw, 1) if tot_kw > 0 else "",
                "state_flow_m3s": round(st_fl, 2) if tot_fl > 0 else "",
                "collective_flow_m3s": round(co_fl, 2) if tot_fl > 0 else "",
                "state_flow_pct": round(100.0 * st_fl / tot_fl, 1) if tot_fl > 0 else "",
                "raw_gazetteer_terms": raw_terms,
                "epistemic_caveat": "Static 1999 asset registry only; count share != capacity share (e.g. Shengxi drainage-capable state=20.0% count vs 33.2% kW & 26.8% flow) and ownership != operational dispatch authority.",
            })
    write_csv(OUT_DIR / "stations_1999_grouped_summary.csv", list(summary_rows[0].keys()), summary_rows)
    return station_rows, summary_rows


# =============================================================================
# 4. PART C2 & C4: ZHOUSHI 1989–1999 COST, ELECTRICITY & OPTIONAL NATIONAL CPI
# =============================================================================
def build_part_c2_c4_zhoushi_panel() -> list[dict]:
    panel_path = REPO_ROOT / "outputs" / "sp08b" / "zhoushi_cost_panel.csv"
    data = {}
    with panel_path.open("r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            data[(r["account"], r["metric"])] = {y: float(r[str(y)]) for y in range(1989, 2000)}

    # Official World Bank WDI / NBS China National CPI annual inflation % (FP.CPI.TOTL.ZG, fetched 2026-12-23)
    # Strictly optional descriptive sensitivity check ONLY (NOT a Kunshan agricultural/electricity deflator; NOT causal attribution)
    wb_cpi_pct = {
        1989: 18.2456, 1990: 3.0523, 1991: 3.5567, 1992: 6.3540, 1993: 14.6101,
        1994: 24.2570, 1995: 16.7912, 1996: 8.3132, 1997: 2.7865, 1998: -0.7732, 1999: -1.4015,
    }
    cpi_idx = {1989: 100.0}
    for y in range(1990, 2000):
        cpi_idx[y] = cpi_idx[y - 1] * (1.0 + wb_cpi_pct[y] / 100.0)

    out_rows = []
    for y in range(1989, 2000):
        gl_i = data[("ENT_ACC_ZS_GL_STATION", "unit_irrigation_water_fee_cost")][y]
        mj_i = data[("ENT_ACC_ZS_MJ_STATION", "unit_irrigation_water_fee_cost")][y]
        gl_e = data[("ENT_ACC_ZS_GL_STATION", "irrigation_electricity_per_mu")][y]
        mj_e = data[("ENT_ACC_ZS_MJ_STATION", "irrigation_electricity_per_mu")][y]
        gl_a = data[("ENT_ACC_ZS_GL_STATION", "annual_irrigated_area")][y]
        mj_a = data[("ENT_ACC_ZS_MJ_STATION", "annual_irrigated_area")][y]
        gl_d = data[("ENT_ACC_ZS_GL_LIANWEI", "unit_drainage_operating_cost")][y]
        mj_d = data[("ENT_ACC_ZS_MJ_LIANWEI", "unit_drainage_operating_cost")][y]

        regime = "1989_initial_spread(+0.12)" if y == 1989 else ("1990_1995_fixed_spread(+0.03)" if y <= 1995 else "1996_1999_zero_spread(0.00)")
        def_factor = cpi_idx[y] / 100.0
        out_rows.append({
            "year": y,
            "irrigation_spread_regime": regime,
            "genglou_irr_cny_mu": round(gl_i, 2),
            "miaojing_irr_cny_mu": round(mj_i, 2),
            "irr_cost_diff_gl_minus_mj": round(gl_i - mj_i, 2),
            "genglou_elec_kwh_mu": round(gl_e, 2),
            "miaojing_elec_kwh_mu": round(mj_e, 2),
            "elec_diff_gl_minus_mj_kwh_mu": round(gl_e - mj_e, 2),
            "genglou_implied_cny_per_kwh": round(gl_i / gl_e, 3),
            "miaojing_implied_cny_per_kwh": round(mj_i / mj_e, 3),
            "implied_cny_kwh_gap_pct": round(100.0 * ((mj_i / mj_e) - (gl_i / gl_e)) / (gl_i / gl_e), 1),
            "genglou_irrigated_area_mu": int(gl_a),
            "miaojing_irrigated_area_mu": int(mj_a),
            "genglou_drn_cny_mu": round(gl_d, 2),
            "miaojing_drn_cny_mu": round(mj_d, 2),
            "drn_cost_diff_gl_minus_mj": round(gl_d - mj_d, 2),
            "china_nat_cpi_yoy_pct_wb": round(wb_cpi_pct[y], 2),
            "china_nat_cpi_index_1989_100": round(cpi_idx[y], 2),
            "genglou_irr_const1989_cny_sensitivity": round(gl_i / def_factor, 2),
            "miaojing_irr_const1989_cny_sensitivity": round(mj_i / def_factor, 2),
            "genglou_drn_const1989_cny_sensitivity": round(gl_d / def_factor, 2),
            "miaojing_drn_const1989_cny_sensitivity": round(mj_d / def_factor, 2),
            "cpi_caveat": "National CPI sensitivity only (World Bank WDI FP.CPI.TOTL.ZG / NBS); NOT a Kunshan electricity/input deflator and NOT causal attribution.",
        })
    write_csv(OUT_DIR / "zhoushi_1989_1999_differential_and_cpi_sensitivity.csv", list(out_rows[0].keys()), out_rows)
    return out_rows


# =============================================================================
# 5. PART D1 & D2: LIU & CAI (2023) WATER-AREA CORRECTION & HYDRAULIC METRIC AUDIT
# =============================================================================
def build_part_d_corrections_and_mappings() -> dict:
    # D1: Correction register for Liu & Cai (2023) + Sangtian/Shengpu + Baihe
    corrections = [
        {
            "corr_id": "CORR_13A_01",
            "target_location": "MANUSCRIPT_v2_EN.md Table 1 (row 1), §4.1, Table 4 (row 3)",
            "v2_statement": "External basin water area fell 6,175 km2 (early 1980s) -> 5,643 km2 (2020).",
            "verified_primary_fact": "Liu & Cai (2023, p. 21 verbatim PDF): Taihu Basin TOTAL water area (太湖流域水面积) declined from 6,175 km2 (early 1980s) to 5,643 km2 (2020) (-532 km2, -8.6%). Separately, 2020 EXTERNAL water area outside polders (流域圩外水面积) is 4,444 km2 (incl. Lake Taihu 2,338 km2), leaving only 2,106 km2 of river-network external water area (河网圩外水面积), with flood storage <20% of the 100-year flood volume (16.3 billion m3).",
            "severity": "P0_mandatory_v3_fix",
            "action_in_sp13a": "Logged in SP-13A correction register & review report without altering frozen MANUSCRIPT_v2_EN.md.",
        },
        {
            "corr_id": "CORR_13A_02",
            "target_location": "MANUSCRIPT_v2_EN.md Abstract, §4.2.2, §4.3, Table 2, Table 3, Fig. 6 (HG_01)",
            "v2_statement": "Cites Sangtian 1960s 'minimal effect' alongside Qingpu 2000 off-season neglect under construction-O&M asymmetry.",
            "verified_primary_fact": "EV_H03 (X01:B20) explicitly describes Sangtian as a marshy, reed-covered, schistosomiasis-affected island where 1960s multi-tier reclamation inputs yielded 'minimal effect' (效果甚微), followed by a 1976 county-funded 3-year comprehensive rebuild that 'thoroughly transformed its old appearance' (彻底改变旧貌), paired with a 1976 80-hp drainage pump (EV_H04) and 4 collective irrigation stations (EV_H05). Source does NOT attribute 1960s shortfall to O&M failure.",
            "severity": "P0_mandatory_v3_fix",
            "action_in_sp13a": "Recoded in SP-13A calibrated Fig. 6 as mixed reclamation/engineering outcome (NOT O&M failure); Shengpu EV_H10 seasonal ditch maintenance added as positive O&M counterpoint.",
        },
        {
            "corr_id": "CORR_13A_03",
            "target_location": "MANUSCRIPT_v2_EN.md §4.2.3 & Fig. 5B",
            "v2_statement": "Reports 1999 drainage-capable station count ratios (Zhoushi 14/15 state vs. Shengxi 4/5 collective) without contrasting installed power/flow shares or pre-/post-1971 agency devolution.",
            "verified_primary_fact": "Station-level capacity audit shows Shengxi's 1/5 state drainage-capable station (Yuejin, built 1959) accounts for 140/422 kW (33.2%) and 2.45/9.15 m3/s (26.8%), exceeding its 20.0% count share; moreover, ALL 6 Shengxi stations built after Shengpu's 1971 commune devolution (EV_08B_SX_02) are collective, whereas both 1959 pre-devolution stations are state-owned.",
            "severity": "P1_analytical_deepening",
            "action_in_sp13a": "Delivered in stations_1999_grouped_summary.csv & fig_sp13a_fig5_calibrated.",
        },
        {
            "corr_id": "CORR_13A_04",
            "target_location": "MANUSCRIPT_v2_EN.md §4.2.3 & Fig. 5C",
            "v2_statement": "Focuses on 1996-1999 identical nominal irrigation costs without quantifying the 1989 (+0.12) and 1990-1995 exact constant (+0.03 CNY/mu) regimes against kWh/mu electricity differentials.",
            "verified_primary_fact": "Recalculation of zhoushi_cost_panel.csv shows 1990-1995 maintained an exact +0.03 CNY/mu spread across 6 consecutive years despite kWh/mu differentials swinging from -0.49 to +3.30 kWh/mu, shifting to 0.00 CNY/mu in 1996-1999 despite +1.40 to +4.63 kWh/mu differentials and Miaojing's >50% area drop.",
            "severity": "P1_analytical_deepening",
            "action_in_sp13a": "Delivered in zhoushi_1989_1999_differential_and_cpi_sensitivity.csv & fig_sp13a_fig5_calibrated.",
        },
        {
            "corr_id": "CORR_13A_05",
            "target_location": "MANUSCRIPT_v2_EN.md §2.3, §4.4, Fig. 7 (CM_07)",
            "v2_statement": "Baihe 2022 flood plan (M03) inaccessible/unarchived; Jiangping post-2000 contemporary operational rules absent from supported tier.",
            "verified_primary_fact": "Legacy 青白府〔2022〕12号 URLs confirmed genuinely HTTP 404 (removed upon supersession), while live official superseding plan 青白府〔2026〕15号 (M11_BAIHE_2026, SHA-256 verified 38-page PDF) verifies Qingsong Tier-1 -> Jiangping Tier-2 (11,486 mu, 3.00 m pre-drawdown) -> Renzi Tier-3 (2.8 m pump start, Jiangnan & Taiping villages), Town Urban Construction Center (城建中心) oversight, and 2 Jiangsu Huaqiao joint-protocol polders.",
            "severity": "P1_evidence_strengthening",
            "action_in_sp13a": "Delivered in baihe_2026_incremental_wm_wg_records.csv, fig_sp13a_baihe_nested_governance, and fig_sp13a_fig7_calibrated.",
        },
        {
            "corr_id": "CORR_13A_06",
            "target_location": "MANUSCRIPT_v2_EN.md §4.3, Fig. 6, Fig. 7, Table S5",
            "v2_statement": "Aggregation mapping reported expanded row counts alongside out-of-database documents (0 rows) without an explicit 3-level relation -> expanded-row -> figure-group reconciliation schema.",
            "verified_primary_fact": "25 frozen relations expand into 37 paired rows (24 explicit + 5 bounded_scope + 8 candidate) plus 18 one-sided rows (13 WM + 5 WG) = 55 total rows, supplemented by 3 out-of-database contemporary statutory/agency documents (LAW_2011_604, X04, M00-02) and 3 new SP-13A Baihe 2026 relations (REL_13A_001-003).",
            "severity": "P1_methodological_transparency",
            "action_in_sp13a": "Delivered in sp13a_relation_row_group_reconciliation.csv & fig_sp13a_fig6/7_calibrated.",
        },
    ]
    write_csv(OUT_DIR / "sp13a_correction_register.csv", list(corrections[0].keys()), corrections)

    # D2: Hydraulic metric epistemic taxonomy table
    hyd_metrics = [
        {
            "metric_tier": "1. Engineering Design / Installed Capacity",
            "examples_in_study": "Taihu Basin total pump discharge 10,332 -> 20,664 m3/s (Liu & Cai, 2023); Jiangping 2000 design condition 180.2 mm/24 h with 0.5 m pre-drawdown; Shengxi 1976 300 kW / 6.46 m3/s; Baihe 2026 19 stations / 30.55 m3/s; Shanghai 2024 plan 2,983.4 -> 2,923.6 m3/s",
            "what_it_measures": "Rated nameplate mechanical capacity or ex-ante engineering design standard under assumed boundary conditions.",
            "what_it_cannot_prove": "Does NOT measure actual storm-season pump-hours, effective drained runoff volume, actual drainage efficiency, or flood-loss reduction.",
        },
        {
            "metric_tier": "2. Actual Discharged Volume / Operational Dispatch Logs",
            "examples_in_study": "Unrecorded quantitatively in studied local gazetteers; qualitative/anecdotal storm records only (Zhoushi 1991 all 34 stations started at 3.70 m; Shengpu 1991/1995 mobilization; Liu & Cai 2023 2016 Grand Canal 6.40 m vs. polder interior 3.00 m).",
            "what_it_measures": "Realized hydraulic pumping volume (m3), pump operating hours, gate opening durations, and real-time exterior-interior water-level differentials.",
            "what_it_cannot_prove": "Absent continuous telemetric SCADA/pump-hour records, actual operational dispatch compliance across routine and extreme storms cannot be verified.",
        },
        {
            "metric_tier": "3. External Hydrodynamic Model Simulations",
            "examples_in_study": "Liu & Cai (2023, Table 1; Fig. S1): simulated 1997-2020 polder-construction impact on peak daily water levels at 9 stations (+4 cm Lake Taihu to +35 cm Fengqiao).",
            "what_it_measures": "Model-estimated scenario sensitivity of peripheral river flood stages under counterfactual polderization assumptions.",
            "what_it_cannot_prove": "Published external model context ONLY; does NOT constitute independent field observation by this study or causal identification of institutional governance effects.",
        },
    ]
    write_csv(OUT_DIR / "hydraulic_metric_epistemic_separation.csv", list(hyd_metrics[0].keys()), hyd_metrics)

    # D3: Full 3-level reconciliation (Relation -> Expanded Rows -> Figure Group -> Evidence Category)
    paired_csv = list(csv.DictReader((REPO_ROOT / "outputs" / "sp09b" / "wm_wg_paired_reconstruction.csv").open(encoding="utf-8-sig")))
    fig_map_csv = list(csv.DictReader((REPO_ROOT / "outputs" / "sp11c" / "fig6_fig7_aggregation_mapping.csv").open(encoding="utf-8-sig")))
    rels = load_jsonl(REPO_ROOT / "data" / "sp07d_v02" / "relations.jsonl") + load_jsonl(REPO_ROOT / "data" / "sp08b_core" / "delta" / "relations.jsonl")

    # Map pair_key -> (figure_id, group_id)
    pk_to_grp = {}
    for row in fig_map_csv:
        for pk in [x.strip() for x in row["pair_keys"].split(";") if x.strip() and not x.strip().startswith("(")]:
            pk_to_grp[pk] = (row["figure_id"], row["group_id"], row["group_label"])

    rel_to_rows = {}
    for pr in paired_csv:
        rid = pr["relation_id"]
        if rid and rid not in ("", "none", "unpaired"):
            rel_to_rows.setdefault(rid, []).append(pr)

    recon_rows = []
    # 1. All 25 frozen relations
    for r in rels:
        rid = r["relation_id"]
        exp_rows = rel_to_rows.get(rid, [])
        pks = [x["pair_key"] for x in exp_rows]
        grps = sorted({f"{pk_to_grp[pk][0]}:{pk_to_grp[pk][1]}" for pk in pks if pk in pk_to_grp})
        cat_map = {
            "explicit": "explicit_task_coverage",
            "bounded_scope": "upper_tier_bounded_rule",
            "candidate": "candidate_relation",
        }
        recon_rows.append({
            "unit_class": "frozen_database_relation",
            "id": rid,
            "relation_category": cat_map.get(r["link_status"], r["link_status"]),
            "link_status": r["link_status"],
            "realization_status": r["realization_status"],
            "relation_type": r["relation_type"],
            "wm_count": len(r["wm_ids"]),
            "wg_count": len(r["wg_ids"]),
            "expanded_row_count": len(exp_rows),
            "figure_group_targets": "; ".join(grps),
            "evidence_ids": "; ".join(r.get("evidence_ids", [])),
            "notes": f"Cartesian expansion {len(r['wm_ids'])} WM x {len(r['wg_ids'])} WG = {len(exp_rows)} paired rows.",
        })

    # 2. One-sided WM (13) and WG (5) baseline facts
    wm_unp = [x for x in paired_csv if x["alignment_status"] == "wm_only_unpaired"]
    wg_unp = [x for x in paired_csv if x["alignment_status"] == "wg_only_unpaired"]
    recon_rows.append({
        "unit_class": "frozen_database_unpaired_facts",
        "id": "UNPAIRED_WM_13",
        "relation_category": "one_sided_wm_fact",
        "link_status": "unpaired",
        "realization_status": "baseline_or_context",
        "relation_type": "none_unpaired",
        "wm_count": len(wm_unp),
        "wg_count": 0,
        "expanded_row_count": len(wm_unp),
        "figure_group_targets": "Table S3 only (UNPAIRED_18)",
        "evidence_ids": "; ".join(sorted({x["evidence_ids"] for x in wm_unp if x.get("evidence_ids")})),
        "notes": "13 one-sided WM baseline/context facts preserved without forced pairing.",
    })
    recon_rows.append({
        "unit_class": "frozen_database_unpaired_facts",
        "id": "UNPAIRED_WG_05",
        "relation_category": "one_sided_wg_fact",
        "link_status": "unpaired",
        "realization_status": "baseline_or_context",
        "relation_type": "none_unpaired",
        "wm_count": 0,
        "wg_count": len(wg_unp),
        "expanded_row_count": len(wg_unp),
        "figure_group_targets": "Table S3 only (UNPAIRED_18)",
        "evidence_ids": "; ".join(sorted({x["evidence_ids"] for x in wg_unp if x.get("evidence_ids")})),
        "notes": "5 one-sided WG baseline/context facts preserved without forced pairing.",
    })

    # 3. Out-of-database institutional/statutory context materials (explicitly separated!)
    for ext_id, fg, rel_st, ev_id, desc in [
        ("EXT_STAT_2011_ART45", "Fig. 7:CM_01", "statutory_baseline", "LAW_2011_604", "2011 Taihu Basin Regulations Art. 45 (national statutory baseline; outside 55-row micro-pairing table)."),
        ("EXT_RPT_SIP_2025", "Fig. 7:CM_03", "reported_engineering_progress", "X04", "SIP 25 Mar 2025 official report: 60% of total pre-flood repair work volume across 31 stations (out-of-DB agency progress report)."),
        ("EXT_BUD_XIUZHOU_2024", "Fig. 7:CM_05", "ex_ante_budget_target", "M00-02", "Jiaxing Xiuzhou 2024 key project budget target (111.10M CNY across 6 polders; out-of-DB fiscal target)."),
    ]:
        recon_rows.append({
            "unit_class": "out_of_database_institutional_material",
            "id": ext_id,
            "relation_category": "out_of_db_institutional_context",
            "link_status": "not_in_55row_db",
            "realization_status": rel_st,
            "relation_type": "contextual_institutional_record",
            "wm_count": 0,
            "wg_count": 0,
            "expanded_row_count": 0,
            "figure_group_targets": fg,
            "evidence_ids": ev_id,
            "notes": desc,
        })

    # 4. SP-13A Incremental Baihe 2026 relations (outside frozen 55-row v0.2 corpus)
    for rid, fg, desc in [
        ("REL_13A_001", "Fig. 7:CM_04 (SP-13A increment)", "Baihe 2026 Plan (青白府〔2026〕15号): Jiangping Tier-2 Polder (11,486 mu, 3.00 m pre-drawdown) <-> Town Urban Construction Center."),
        ("REL_13A_002", "Fig. 7:CM_04 (SP-13A increment)", "Baihe 2026 Plan: Renzi Tier-3 Polder (nested inside Jiangping; 2.8 m pump start; Jiangnan & Taiping villages) <-> Town Urban Construction Center."),
        ("REL_13A_003", "Fig. 7:CM_04 (SP-13A increment)", "Baihe 2026 Plan: 2 Baihe Tier-2 polders inside Jiangsu Huaqiao Grand Polder <-> Jiangsu joint flood-control management protocol."),
    ]:
        recon_rows.append({
            "unit_class": "sp13a_incremental_relation",
            "id": rid,
            "relation_category": "explicit_prescribed_rule_increment",
            "link_status": "explicit",
            "realization_status": "prescribed",
            "relation_type": "operational_rule_and_responsibility",
            "wm_count": 1,
            "wg_count": 1,
            "expanded_row_count": 1,
            "figure_group_targets": fg,
            "evidence_ids": "EV_13A_BH26_01; EV_13A_BH26_02",
            "notes": desc,
        })

    write_csv(OUT_DIR / "sp13a_relation_row_group_reconciliation.csv", list(recon_rows[0].keys()), recon_rows)

    # D4: Case screening, source-family dependence, retrospective bias & AI disclosure register
    screening_rows = [
        {
            "case_or_site": "Jiangping Joint Polder (Qingpu, Shanghai)",
            "tier": "Historical Core Case 1 (1999-2000)",
            "selection_rationale": "Unique event-level primary chain linking acute 1999 flood -> cross-tier engineering design -> 3-tier fiscal shares (50/30/20%) -> village-level sluice register -> 6-village committee formation.",
            "source_family": "FAM_QINGPU_GAZETTEER (H00-02, 2006) + contemporary M11_BAIHE_2026 / M00-04 / M03(404)",
            "known_bias_or_limit": "Single gazetteer family for 1999-2000; retrospective celebration of flood recovery; post-2000 archive cutoff (2001-2020 gazetteer print-only).",
            "verification_responsibility": "agent_checked via original page renders (Tables 5-3-2, 5-3-3); human_verified = 0 pending author sign-off.",
        },
        {
            "case_or_site": "Shengxi Joint Polder (Shengpu, Suzhou)",
            "tier": "Historical Core Case 2 (1958-1999)",
            "selection_rationale": "Documents 1976 closed 4-source capital + 214,000-gong labor mobilization, 1971 commune station devolution, 1999 collective-majority drainage ownership (4/5 count; 66.8% kW), and positive annual seasonal ditch maintenance (EV_H10).",
            "source_family": "FAM_SHENGPU_GAZETTEER (V01, SIP Archives digital HTML)",
            "known_bias_or_limit": "Single gazetteer family; omits accompanying paper maps; internal conflicts (Center River 2.32 vs. 3.23 km; 1999 sum 513 vs. 511 kW) preserved.",
            "verification_responsibility": "agent_checked from archived HTML; original print publication year flagged [VERIFY] for author.",
        },
        {
            "case_or_site": "Miaojing & Genglou Joint Polders (Zhoushi, Kunshan)",
            "tier": "Historical Core Case 3 (1956-1999)",
            "selection_rationale": "Only primary archive pairing 1956 town consolidation (127->9) with 1999 state-dominant drainage ownership (14/15 count), 11-year (1989-1999) dual-scale cost & kWh/mu panel, and town 'five-fixed' contracting rules.",
            "source_family": "FAM_ZHOUSHI_GAZETTEER (H00-03, Tang & Chen 2002 scanned PDF)",
            "known_bias_or_limit": "Single gazetteer family; scanned tables required visual OCR correction (Putang 1-30 kW; Dongming 1995); lacks tariff edicts & pump-hour logs.",
            "verification_responsibility": "agent_checked via original page renders (PDF pp. 183-185); human_verified = 0 pending author sign-off.",
        },
        {
            "case_or_site": "Sangtian Polder (Xietang, Suzhou)",
            "tier": "Auxiliary Historical Counterexample (1950-1988)",
            "selection_rationale": "Demonstrates mixed reclamation outcome (1960s 'minimal effect' in extreme marsh terrain -> 1976 county-funded turnaround) and tests temporal boundary isolation (April 1959 transfer from Songnan).",
            "source_family": "FAM_XIETANG_GAZETTEER (X01 & X02; same gazetteer family, non-independent)",
            "known_bias_or_limit": "X01 & X02 are two chapters of the same gazetteer (not independent corroboration); omits 1960s financial ledgers.",
            "verification_responsibility": "agent_checked from archived HTML; original print year flagged [VERIFY] for author.",
        },
        {
            "case_or_site": "Songjiang County (Shanghai)",
            "tier": "Regional Quantitative Context Only (screened out as micro-case)",
            "selection_rationale": "Retained for long-term historical chronicles (Phase I-II) and county-level consolidation (>1,000->135) & cumulative investment (233.56M CNY); excluded from micro-case tier due to lack of unit-level polder budget/station ownership pairing.",
            "source_family": "FAM_SONGJIANG_GAZETTEER (ca. 1991-1992)",
            "known_bias_or_limit": "Cumulative investment spans all county hydraulic works (not polders alone); exact imprint year flagged [VERIFY].",
            "verification_responsibility": "agent_checked via scanned page renders; imprint year pending author sign-off.",
        },
        {
            "case_or_site": "Contemporary Mechanisms (2011-2028): Basin Statute, Wujiang, SIP, Shanghai, Wuxi Xibei, Jiaxing Xiuzhou, Qingpu Baihe 2026",
            "tier": "Independent Contemporary Contrast Layer",
            "selection_rationale": "Purposively sampled across all 7 realization states (statutory baseline, post-typhoon consultation, repair progress, prescribed guidelines/plans, 2035 spatial/budget targets, signed future O&M contract, and unverified candidates) across Jiangsu, Shanghai, and Zhejiang.",
            "source_family": "Multiple independent municipal/district portals (State Council, Shanghai Water Authority, Wujiang, SIP, Wuxi Xibei, Jiaxing Xiuzhou, Qingpu Baihe)",
            "known_bias_or_limit": "Public portals emphasize formal plans, awards, and procurement notices while omitting routine SCADA dispatch logs and biophysical outcomes; Baihe 2022 legacy URLs HTTP 404 (superseded by archived 2026 plan).",
            "verification_responsibility": "agent_checked from archived official portals/PDFs; SIP Lot B contract signing date (2026-12-17) flagged for author portal check.",
        },
    ]
    write_csv(OUT_DIR / "case_screening_and_bias_audit.csv", list(screening_rows[0].keys()), screening_rows)
    return {"corrections": corrections, "hyd_metrics": hyd_metrics, "reconciliation": recon_rows, "screening": screening_rows}


# =============================================================================
# 6. REPRODUCIBLE PUBLICATION-CLEAN FIGURES (SP-13A)
# =============================================================================
def save_fig(fig: plt.Figure, stem: str) -> dict:
    paths = {}
    for ext in ("svg", "pdf", "png"):
        p = FIG_DIR / f"{stem}.{ext}"
        kw = {"dpi": 450, "bbox_inches": "tight", "facecolor": "white"} if ext == "png" else {"bbox_inches": "tight", "facecolor": "white"}
        fig.savefig(p, **kw)
        paths[ext] = str(p.relative_to(REPO_ROOT)).replace("\\", "/")
    plt.close(fig)
    return paths


def draw_fig_baihe_nested() -> dict:
    """Part B: Concise nested management & task responsibility diagram for Baihe (2026 verified vs. 2022 unarchived)."""
    fig, ax = plt.subplots(figsize=(13.2, 6.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 66)
    ax.axis("off")

    ax.text(1.2, 63.6, "Nested Hydraulic Hierarchy & Prescribed Governance Responsibility: Qingpu Baihe Town",
            fontsize=11.5, fontweight="bold", color="#1b2a4a")
    ax.text(1.2, 60.8, "Verified from Official Superseding Plan Qingbai Fu [2026] No. 15 (PDF archived, SHA-256 verified) vs. Unarchived 2022 Plan Qingbai Fu [2022] No. 12 (HTTP 404)",
            fontsize=8.0, color="#4a5568")

    def box(x, y, w, h, fc, ec, title, lines, ls="-", lw=1.4, title_color="#1a202c"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=0.9",
                           facecolor=fc, edgecolor=ec, linestyle=ls, linewidth=lw)
        ax.add_patch(p)
        ax.text(x + 1.1, y + h - 2.2, title, fontsize=8.4, fontweight="bold", color=title_color)
        for idx, ln in enumerate(lines):
            ax.text(x + 1.1, y + h - 4.5 - idx * 2.15, ln, fontsize=7.2, color="#2d3748")

    # Tier 1 outer container (x=1.2 .. 57.5)
    box(1.2, 17.5, 56.3, 41.0, "#eef5fb", "#2b6cb0",
        "TIER 1: Qingsong Grand Control Zone (Primary Control Envelope)",
        ["• Regional flood-control envelope (NW sector in Baihe Town)",
         "• Wusong River perimeter: 2 district-managed + 16 town-managed control pump-gates",
         "• Town total controlled area: 17,770 mu; 19 pump-gates (30 units, 30.55 m³/s); 53.3 km dikes"],
        lw=1.6, title_color="#1e4e8c")

    # Tier 2 inside Tier 1 (x=3.2 .. 55.5)
    box(3.2, 19.6, 52.3, 28.0, "#dcebf7", "#2c5282",
        "TIER 2: Jiangping Polder (Secondary Polder)  [Pre-Drawdown: 3.00 m]",
        ["• Largest secondary polder in Baihe: 11,486 mu (= 765.73 ha) in 2026 official plan",
         "• Prescribed rule (§4.4.2): Start pumps to pre-draw interior water level at 3.00 m",
         "• Contrast: 5 smaller Qingsong Tier-2 polders (Hongqi, Caijiabang, Xugou, Weilou,",
         "  Zhoujing) trigger pre-drawdown earlier at 2.90 m due to smaller storage"],
        lw=1.4, title_color="#1a365d")

    # Tier 3 inside Tier 2 (x=5.4 .. 53.3)
    box(5.4, 21.4, 47.9, 13.8, "#fef5e7", "#c05621",
        "TIER 3: Renzi Polder (Nested Inside Jiangping)  [Pump Start: 2.80 m]",
        ["• Spans Jiangnan & Taiping villages; low ground elevation 2.9–3.2 m",
         "• Inner waterlogging risk even before external rivers reach warning stage",
         "• Prescribed rule (§4.4.2): Start pumps when Jiangping interior level reaches 2.8 m",
         "• Outside automatic coverage of Shanghai 2023 Guidelines (Tier-1/2 only; NEG_022)"],
        lw=1.5, title_color="#9c4221")

    # Cross-provincial box below Tier 1
    box(1.2, 2.0, 56.3, 13.4, "#f0fff4", "#2f855a",
        "Cross-Boundary & Outer-Zone Polders (§4.4.2, Baihe 2026 Plan)",
        ["• 2 Baihe Tier-2 polders sit inside Jiangsu Huaqiao Grand Polder -> managed & operated",
         "  by Jiangsu Province under a joint flood-control protocol (Lianhe Fangxun Xieyi)",
         "• 1 Tier-2 polder (Zhupu, 268 mu) outside Qingsong closes gates when Dongdaying pumps",
         "• Internal doc conflict preserved: §2.3.1 states 8 Tier-2 polders vs. §4.4.2 lists 9"],
        lw=1.3, title_color="#22543d")

    # Right column (x=61.0 .. 98.8)
    box(61.0, 38.2, 37.8, 20.3, "#f7fafc", "#2b6cb0",
        "Prescribed WG Chain (Qingbai Fu [2026] No. 15)",
        ["• District tier: Qingpu District Flood Control HQ",
         "  (receives town plan revisions & filings, §8.4.1–8.4.2)",
         "• Town lead: Baihe Urban Construction Center",
         "  (Chengjian Zhongxin) guides drainage, monitors",
         "  Xiaozhaotun Port (2.8/3.0/3.2 m), triggers drawdown",
         "• Village tier: Village flood leads execute directives",
         "• REALIZATION STATE: Prescribed rule ONLY (no logs)"],
        lw=1.4, title_color="#1a365d")

    box(61.0, 19.6, 37.8, 16.4, "#fff5f5", "#c53030",
        "2022 Plan Status (Qingbai Fu [2022] No. 12)",
        ["• Legacy notice & PDF URLs return HTTP 404",
         "  (removed online upon 2026 supersession)",
         "• 2022-specific items remain UNVERIFIED:",
         "  - 11,204 mu figure (vs. 11,486 mu in 2026 PDF)",
         "  - Taiping Village full-time manager & Water Affairs",
         "    Station (Shuiwusuo) filing clause (absent in 2026)"],
        ls="--", lw=1.3, title_color="#9b2c2c")

    box(61.0, 2.0, 37.8, 15.4, "#faf5ff", "#6b46c1",
        "Non-Conflation of Jiangping Area (2000–2026)",
        ["• 2000 as-built (Gazetteer):  746.93 ha (≈11,204 mu)",
         "• 2022 plan (HTTP 404):       11,204 mu (unarchived)",
         "• 2023 draft plan (M00-04):   7.82 km²  (11,730 mu)",
         "• 2026 official plan (M11):   11,486 mu (765.73 ha)",
         "-> Shared name != proven continuous historical boundary"],
        ls=":", lw=1.4, title_color="#553c9a")

    ax.annotate("", xy=(57.8, 48.0), xytext=(60.7, 48.0),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.6))
    ax.annotate("", xy=(55.8, 34.0), xytext=(60.7, 42.0),
                arrowprops=dict(arrowstyle="->", color="#2c5282", lw=1.2, ls="--"))

    return save_fig(fig, "fig_sp13a_baihe_nested_governance")


def draw_fig5_calibrated(station_summary: list[dict], zhoushi_panel: list[dict]) -> dict:
    """Part C1-C4: Scientifically calibrated Fig. 5 (dual count+kW ownership + cost vs kWh/mu decoupling)."""
    fig = plt.figure(figsize=(13.2, 6.2))
    gs = fig.add_gridspec(2, 3, width_ratios=[0.95, 1.15, 1.35], height_ratios=[1.0, 1.0], wspace=0.32, hspace=0.38)

    # Panel A (spans 2 rows, col 0): Construction Financing
    axA = fig.add_subplot(gs[:, 0])
    cases = ["Shengxi North\n(1976 sub-polder,\n5,000 mu, Jiangsu)", "Jiangping Main\n(2000 6-village,\n746.93 ha, Shanghai)"]
    # Shengxi: County 31.44%, Commune/Brigade 22.29%, Team 32.25%, Member 14.02%
    # Jiangping: Municipal 50%, County 30%, Town 20%
    x = np.arange(2)
    w = 0.52
    # Stacked segments (Cool blues = public fiscal; warm ambers = collective/member)
    axA.bar(0, 31.44, w, color="#2b6cb0", label="Public fiscal (County / Municipal / Town)")
    axA.bar(0, 22.29, w, bottom=31.44, color="#d97706", label="Commune & Brigade")
    axA.bar(0, 32.25, w, bottom=53.73, color="#f59e0b", label="Production Team")
    axA.bar(0, 14.02, w, bottom=85.98, color="#fcd34d", label="Member Self-Fund")

    axA.bar(1, 50.0, w, color="#1e40af")
    axA.bar(1, 30.0, w, bottom=50.0, color="#2b6cb0")
    axA.bar(1, 20.0, w, bottom=80.0, color="#60a5fa")

    axA.text(0, 15.7, "County\n31.4%", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
    axA.text(0, 42.6, "Commune\n22.3%", ha="center", va="center", color="white", fontsize=7.3, fontweight="bold")
    axA.text(0, 69.8, "Team\n32.3%", ha="center", va="center", color="#1f2937", fontsize=7.3, fontweight="bold")
    axA.text(0, 93.0, "Member 14.0%", ha="center", va="center", color="#1f2937", fontsize=7.0, fontweight="bold")

    axA.text(1, 25.0, "Municipal\n50.0%", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
    axA.text(1, 65.0, "County\n30.0%", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
    axA.text(1, 90.0, "Town\n20.0%", ha="center", va="center", color="#1e3a8a", fontsize=7.5, fontweight="bold")

    axA.text(0, 102.5, "356,600 CNY\n+ 214,000 gong", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#2d3748")
    axA.text(1, 102.5, "7.446M CNY\n(excl. Qingkun dike)", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#2d3748")

    axA.set_xticks(x)
    axA.set_xticklabels(cases, fontsize=7.5)
    axA.set_ylim(0, 118)
    axA.set_ylabel("Share of Nominal Cash Budget (%)")
    axA.set_title("A. Construction Capital Mobilization\n(Non-Longitudinal Contrast)", loc="left")
    axA.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=7.0)

    # Panel B Top: 1999 Station Counts by Function & Ownership (Active Stations)
    axB1 = fig.add_subplot(gs[0, 1])
    polders = ["Miaojing\n(Zhoushi)", "Genglou\n(Zhoushi)", "Shengxi\n(Shengpu)"]
    # Drainage-capable breakdown (Pure Drain State, Dual State, Pure Drain Coll, Dual Coll)
    pd_st = np.array([1, 2, 0])
    du_st = np.array([7, 4, 1])
    pd_co = np.array([0, 0, 3])
    du_co = np.array([0, 1, 1])
    pi_st = np.array([1, 0, 1])
    pi_co = np.array([6, 0, 2])

    y_pos = np.arange(3)
    h = 0.34
    # Top bar: Drainage-capable stations
    axB1.barh(y_pos + h/2, pd_st, h, color="#1e3a8a", label="State: Pure drainage")
    axB1.barh(y_pos + h/2, du_st, h, left=pd_st, color="#3b82f6", label="State: Dual (drain+irr)")
    axB1.barh(y_pos + h/2, pd_co, h, left=pd_st+du_st, color="#b45309", label="Collective: Pure drainage")
    axB1.barh(y_pos + h/2, du_co, h, left=pd_st+du_st+pd_co, color="#f59e0b", label="Collective: Dual")
    # Bottom bar: Pure irrigation stations (hatched)
    axB1.barh(y_pos - h/2, pi_st, h, color="#93c5fd", edgecolor="#1e3a8a", hatch="///", label="State: Pure irrigation")
    axB1.barh(y_pos - h/2, pi_co, h, left=pi_st, color="#fde68a", edgecolor="#b45309", hatch="///", label="Collective: Pure irrigation")

    for i, (dr_s, dr_t, ir_s, ir_t) in enumerate([(8, 8, 1, 7), (6, 7, 0, 0), (1, 5, 1, 3)]):
        axB1.text(dr_t + 0.18, y_pos[i] + h/2, f"Drain-cap: {dr_s}/{dr_t} state", va="center", fontsize=7.2, fontweight="bold", color="#1e3a8a")
        lbl_ir = f"Pure-irr: {ir_t-ir_s}/{ir_t} coll." if ir_t > 0 else "Pure-irr: 0"
        axB1.text(ir_t + 0.18, y_pos[i] - h/2, lbl_ir, va="center", fontsize=7.0, color="#6b7280")

    axB1.set_yticks(y_pos)
    axB1.set_yticklabels(polders, fontsize=7.8)
    axB1.set_xlim(0, 15.8)
    axB1.set_ylim(-0.6, 3.65)
    axB1.set_xlabel("Active Station Count (1999; 1 retired excl.)")
    axB1.set_title("B1. 1999 Active Stations by Function & Title", loc="left")
    axB1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.01), frameon=True, facecolor="white", framealpha=0.95, fontsize=5.8, ncol=2, columnspacing=0.8, handletextpad=0.4)

    # Panel B Bottom: Capacity Share vs Count Share (Drainage-Capable Electric kW)
    axB2 = fig.add_subplot(gs[1, 1])
    xB = np.arange(3)
    count_state_pct = [100.0, 85.7, 20.0]
    kw_state_pct = [100.0, 88.0, 33.2]  # Genglou: 6/7 electric (excl. 1 state 37hp engine)
    axB2.bar(xB - 0.19, count_state_pct, 0.34, color="#2563eb", label="State % of drainage-capable COUNT")
    axB2.bar(xB + 0.19, kw_state_pct, 0.34, color="#0d9488", label="State % of known electric POWER (kW)")
    for i, (c_v, k_v) in enumerate(zip(count_state_pct, kw_state_pct)):
        axB2.text(i - 0.19, c_v + 2.5, f"{c_v:.0f}%" if c_v == 100 else f"{c_v:.1f}%", ha="center", fontsize=7.0, color="#1e40af", fontweight="bold")
        axB2.text(i + 0.19, k_v + 2.5, f"{k_v:.0f}%" if k_v == 100 else f"{k_v:.1f}%", ha="center", fontsize=7.0, color="#0f766e", fontweight="bold")
    axB2.annotate("Shengxi: 1 state station\n(Yuejin, 1959) = 140/422 kW\n(33.2% kW vs 20.0% count)",
                  xy=(2.19, 36.5), xytext=(0.92, 57),
                  arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0),
                  fontsize=6.5, bbox=dict(boxstyle="round,pad=0.3", fc="#f0fdfa", ec="#0d9488", lw=0.8))
    axB2.set_xticks(xB)
    axB2.set_xticklabels(["Miaojing\n(345 kW)", "Genglou*\n(250 kW+37hp)", "Shengxi\n(422 kW)"], fontsize=7.3)
    axB2.set_ylim(0, 120)
    axB2.set_ylabel("State-Owned Share (%)")
    axB2.set_title("B2. Count Share != Capacity Share (1999)", loc="left")
    axB2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), frameon=False, fontsize=6.6)

    # Panel C Top: Zhoushi 1989-1999 Nominal Costs (Irrigation vs Drainage)
    yrs = [r["year"] for r in zhoushi_panel]
    gl_i = [r["genglou_irr_cny_mu"] for r in zhoushi_panel]
    mj_i = [r["miaojing_irr_cny_mu"] for r in zhoushi_panel]
    gl_d = [r["genglou_drn_cny_mu"] for r in zhoushi_panel]
    mj_d = [r["miaojing_drn_cny_mu"] for r in zhoushi_panel]
    irr_diff = [r["irr_cost_diff_gl_minus_mj"] for r in zhoushi_panel]
    kwh_diff = [r["elec_diff_gl_minus_mj_kwh_mu"] for r in zhoushi_panel]

    axC1 = fig.add_subplot(gs[0, 2])
    axC1.axvspan(1989.5, 1995.5, color="#fef9c3", alpha=0.5, label="1990–95: exact +0.03 diff")
    axC1.axvspan(1995.5, 1999.4, color="#fee2e2", alpha=0.45, label="1996–99: exact 0.00 diff")
    axC1.plot(yrs, gl_i, "-o", color="#1e3a8a", mfc="none", ms=6.2, lw=1.6, label="Genglou station irr.")
    axC1.plot(yrs, mj_i, "--s", color="#0d9488", ms=4.0, lw=1.4, label="Miaojing station irr.")
    axC1.plot(yrs, gl_d, ":^", color="#b45309", ms=4.5, lw=1.2, label="Genglou polder drn.")
    axC1.plot(yrs, mj_d, ":v", color="#d97706", ms=4.5, lw=1.2, label="Miaojing polder drn.")
    axC1.set_ylabel("Nominal Cost (CNY/mu)")
    axC1.set_title("C1. Zhoushi Dual-Scale Nominal Costs (1989–1999)", loc="left")
    axC1.set_xticks(yrs[::2])
    axC1.legend(loc="upper left", frameon=True, facecolor="white", fontsize=6.4, ncol=2)

    # Panel C Bottom: Decoupling of Cost Diff (CNY/mu) vs Electricity Diff (kWh/mu)
    axC2 = fig.add_subplot(gs[1, 2])
    axC2_r = axC2.twinx()
    axC2_r.spines["top"].set_visible(False)

    axC2.axhline(0, color="#9ca3af", lw=0.8, ls="--")
    bars = axC2_r.bar(yrs, kwh_diff, width=0.52, color="#93c5fd", alpha=0.72, edgecolor="#2563eb", lw=0.7, label="Electricity diff (GL - MJ, kWh/mu)")
    line = axC2.plot(yrs, irr_diff, "-D", color="#dc2626", ms=4.8, lw=1.8, zorder=5, label="Nominal irr. cost diff (GL - MJ, CNY/mu)")

    axC2.annotate("+0.12", (1989, 0.12), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=6.8, color="#991b1b", fontweight="bold")
    axC2.annotate("Exact +0.03\n(6 yrs)", (1992.5, 0.03), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=6.8, color="#991b1b", fontweight="bold")
    axC2.annotate("Exact 0.00\n(4 yrs)", (1997.5, 0.00), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=6.8, color="#991b1b", fontweight="bold")
    axC2_r.annotate("+4.63\nkWh/mu", (1999, 4.63), textcoords="offset points", xytext=(-12, 4), ha="center", fontsize=6.6, color="#1d4ed8", fontweight="bold")

    axC2.set_ylim(-0.04, 0.16)
    axC2_r.set_ylim(-4.0, 6.2)
    axC2.set_ylabel("Irr. Cost Diff (CNY/mu)", color="#b91c1c")
    axC2_r.set_ylabel("Electricity Diff (kWh/mu)", color="#1d4ed8")
    axC2.set_xticks(yrs[::2])
    axC2.set_title("C2. Cost Diff Decoupled from Electricity Use (kWh/mu)", loc="left")

    # Combined legend
    h1, l1 = axC2.get_legend_handles_labels()
    h2, l2 = axC2_r.get_legend_handles_labels()
    axC2.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, frameon=False, fontsize=6.8)

    fig.suptitle("SP-13A Calibrated Fig. 5: Capital Mobilization, Count-vs-Capacity Ownership, and Cost–Electricity Decoupling",
                 fontsize=10.5, fontweight="bold", y=1.01)
    return save_fig(fig, "fig_sp13a_fig5_calibrated")


def draw_fig6_calibrated() -> dict:
    """Part C5 & D3: Calibrated Fig. 6 fixing Sangtian misattribution, adding Shengpu positive O&M, and showing Relation vs Row counts."""
    groups = [
        ("HG_01 [R=4, n=8]\nCapital consolidation <-> Multi-tier funding",
         "Explicit (8)", "Reported build", "Mixed: Shengxi/JP built;\nSangtian 1960s minimal ->\n1976 rebuild turnaround*", "#2563eb", "#0d9488", "#d97706"),
        ("HG_02 [R=3, n=3]\nJiangping 6-village merger <-> Committee",
         "Explicit (3)", "Pre/post-2000\ncommittee set;\nlogs cutoff", "Design 180.2 mm/24h;\n2000 crop/factory report;\npost-2000 unverified", "#2563eb", "#64748b", "#d97706"),
        ("HG_03 [R=1, n=1]\nQingkun 7.1 km dike <-> Town separate build",
         "Explicit (1)", "Completed\n(>0.8M CNY)", "Separate regional line;\nexcl. from JP 7.446M", "#2563eb", "#0d9488", "#94a3b8"),
        ("HG_04 [R=1, n=1]\n1950 Xietang small dikes <-> Relief committees",
         "Explicit (1)\n(pre-1959 only)", "Grain-for-work\nreported", "Isolated from Sangtian\n(transferred Apr 1959)", "#2563eb", "#0d9488", "#94a3b8"),
        ("HG_05 [R=3, n=5]\n1999 drainage stations <-> State vs Collective",
         "Explicit (5)\nCount != kW", "Town 1991/95\nstorm start;\ndispatch unrec.", "Zhoushi 1999 town breach\n(town context, NOT\npolder ownership cause)", "#2563eb", "#64748b", "#d97706"),
        ("HG_06 [R=2, n=2]\n1999 pure-irrigation <-> Village collective",
         "Explicit (2)", "Routine pump\nlogs unrec.", "No independent yield /\nwater-efficiency audit", "#2563eb", "#94a3b8", "#94a3b8"),
        ("HG_07 [R=1, n=2]\nZhoushi cost vs kWh/mu <-> Dual-scale rules",
         "Candidate (2)\n(REL_D_017)", "Tariff edicts\nunrecorded", "Observed +0.12/+0.03/0.00\ndecoupling from kWh/mu;\ncause = hypothesis", "#dc2626", "#94a3b8", "#d97706"),
        ("HG_08 [R=4, n=4]\nRoutine O&M custody <-> Water stations/rules",
         "Bounded (4)\n(town-level)", "CONTRAST:\nShengpu seasonal\nvs Qingpu neglect", "Shengpu annual ditch O&M;\nQingpu 2000 county off-\nseason theft (145 polders)", "#7c3aed", "#0d9488", "#dc2626"),
    ]

    fig, ax = plt.subplots(figsize=(12.6, 7.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.15, len(groups) + 0.9)
    ax.axis("off")

    ax.text(0.5, len(groups) + 0.55, "SP-13A Calibrated Fig. 6: Historical WM–WG Synthesis (1950–2000) — Relation (R) vs. Expanded Row (n) Reconciliation",
            fontsize=10.5, fontweight="bold", color="#1a202c")
    ax.text(0.5, len(groups) + 0.15, "26 historical paired rows across 19 relations (of 55-row frozen corpus: 24 explicit, 5 bounded, 8 candidate, 18 unpaired) | *Sangtian recoded as mixed engineering outcome (NOT O&M failure); Shengpu EV_H10 seasonal maintenance added",
            fontsize=7.3, color="#4a5568")

    # Column headers
    cols = [(0.5, 36.5, "Non-Conflated Historical Unit / Task Group"),
            (38.0, 16.0, "1. Structural Pairing"),
            (55.0, 20.0, "2. Actual Operation"),
            (76.0, 23.5, "3. Outcome Representation")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(groups) - 0.55), cw, 0.5, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(groups) - 0.30, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (label, s_txt, o_txt, out_txt, c1, c2, c3) in enumerate(groups):
        y = len(groups) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.92, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.text(1.2, y + 0.46, label, va="center", fontsize=7.6, fontweight="bold", color="#1f2937")
        for cx, cw, txt, col in [(38.0, 16.0, s_txt, c1), (55.0, 20.0, o_txt, c2), (76.0, 23.5, out_txt, c3)]:
            is_missing = col == "#94a3b8"
            ls = "--" if is_missing else "-"
            fc_cell = "#ffffff" if is_missing else col + "18"
            ax.add_patch(FancyBboxPatch((cx + 0.4, y + 0.08), cw - 0.8, 0.76, boxstyle="round,pad=0.05,rounding_size=0.12",
                                        fc=fc_cell, ec=col, lw=1.0, ls=ls))
            ax.text(cx + cw/2, y + 0.46, txt, ha="center", va="center", fontsize=6.9, color="#1f2937")

    ax.text(0.5, -0.92, "Dashed gray cells = archival visibility boundary (NEVER low institutional fit). Complete 25-relation -> 55-row -> group reconciliation in outputs/sp13a/sp13a_relation_row_group_reconciliation.csv.",
            fontsize=7.2, color="#4a5568", style="italic")
    return save_fig(fig, "fig_sp13a_fig6_calibrated")


def draw_fig7_calibrated() -> dict:
    """Part B & D3: Calibrated Fig. 7 separating Baihe 2026 archived rule (CM_04) from Baihe 2022 404 candidate (CM_07) & DB vs out-of-DB provenance."""
    rows = [
        ("CM_01 | Statutory Baseline", "Out-of-DB Statute\n(LAW_2011_604)", "Taihu Basin Regulations\nArt. 45 (2011, eff. Nov 2011)",
         "Statutory rule | Enforcement NOT inferred\nfrom aggregate 1997–2020 basin trends", "#1e3a8a"),
        ("CM_02 | Reported Consultation", "DB Explicit [R=1, n=1]\n(REL_08B_006)", "Wujiang Yunxi Urban Polder\nPost-Typhoon Symposium (Aug 2025)",
         "Actual multi-tier consultation activity |\nDoes NOT verify gate/pump dispatch logs", "#0f766e"),
        ("CM_03 | Reported Build Progress", "Out-of-DB Agency Report\n(X04)", "Suzhou Industrial Park\n31 Gate-Pump Stations (Mar 2025)",
         "60% total repair work volume completed |\nNOT 60% stations done; NOT flood perf.", "#0d9488"),
        ("CM_04 | Prescribed Rules*", "DB [R=2, n=2] +\nSP-13A [R=3, n=3]", "Shanghai 2023 Guide + Xibei 2022\n+ Baihe 2026 Official PDF*",
         "Prescribed nested triggers & duties verified |\nActual dispatch execution logs absent", "#2563eb"),
        ("CM_05 | Ex-Ante Plans & Budgets", "DB [R=1, n=1] +\nOut-of-DB (M00-02)", "Shanghai 2023–35 Plan (+15.48% water)\n+ Jiaxing Xiuzhou 2024 Budget",
         "Ex-ante spatial plan & fiscal targets |\nPre-implementation targets only", "#7c3aed"),
        ("CM_06 | Signed Future Contract", "DB Explicit [R=2, n=2]\n(REL_D_011)", "SIP Lot B Bundled O&M Contract\n(33 facilities, 2027–2028 term)",
         "Signed future service contract | Shengpu\nurban != historical Shengxi; date check", "#d97706"),
        ("CM_07 | Unverified Candidates", "DB Candidate [R=2, n=5]\n(REL_D_018 / REL_D_019)", "Xibei Flood–EOD Candidate +\nLegacy Baihe 2022 Draft (HTTP 404)",
         "Unverified cross-doc link / HTTP 404 |\nExcluded from supported empirical claims", "#dc2626"),
    ]

    fig, ax = plt.subplots(figsize=(13.4, 6.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.15, len(rows) + 0.9)
    ax.axis("off")

    ax.text(0.5, len(rows) + 0.55, "SP-13A Calibrated Fig. 7: Contemporary Urbanized Polder Mechanisms (2011–2028) — Realization State & Provenance",
            fontsize=10.8, fontweight="bold", color="#1a202c")
    ax.text(0.5, len(rows) + 0.15, "Explicitly separates frozen 55-row DB relations, SP-13A verified Baihe 2026 increment (*Qingbai Fu [2026] No. 15), and out-of-DB statutory/agency documents",
            fontsize=7.6, color="#4a5568")

    cols = [(0.5, 22.0, "Realization Stratum"),
            (23.2, 18.0, "DB / Provenance Tier"),
            (41.9, 25.5, "Contemporary Instruments"),
            (68.1, 31.4, "Verified Boundary / Epistemic Limit")]
    for cx, cw, ctitle in cols:
        ax.add_patch(FancyBboxPatch((cx, len(rows) - 0.55), cw, 0.5, boxstyle="square,pad=0", fc="#1e3a5f", ec="none"))
        ax.text(cx + cw/2, len(rows) - 0.30, ctitle, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    for idx, (strat, prov, inst, limit_txt, col) in enumerate(rows):
        y = len(rows) - 1.55 - idx
        bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        ax.add_patch(FancyBboxPatch((0.5, y), 99.0, 0.90, boxstyle="square,pad=0", fc=bg, ec="#e2e8f0", lw=0.7))
        ax.add_patch(FancyBboxPatch((0.9, y + 0.10), 21.2, 0.70, boxstyle="round,pad=0.04,rounding_size=0.10",
                                    fc=col + "20", ec=col, lw=1.1))
        ax.text(11.5, y + 0.45, strat, ha="center", va="center", fontsize=7.3, fontweight="bold", color=col)
        ax.text(23.8, y + 0.45, prov, va="center", fontsize=7.0, color="#334155")
        ax.text(42.5, y + 0.45, inst, va="center", fontsize=7.1, color="#1f2937", fontweight="bold")
        ax.text(68.7, y + 0.45, limit_txt, va="center", fontsize=6.9, color="#374151")

    ax.text(0.5, -0.92, "*Baihe 2026 official PDF (SHA-256 verified) upgrades Qingsong->Jiangping(3.00m)->Renzi(2.8m) nesting to CM_04 prescribed rules; legacy Baihe 2022 (HTTP 404) stays isolated in CM_07.",
            fontsize=7.2, color="#4a5568", style="italic")
    return save_fig(fig, "fig_sp13a_fig7_calibrated")


# =============================================================================
# 7. PART E: AUTHOR VERIFICATION CHECKLIST CSV & SUMMARY JSON
# =============================================================================
def build_author_checklist() -> list[dict]:
    items = [
        {"item_id": "AV_13A_01", "priority": "P0", "category": "Core Literature Full-Text", "target": "Zhang (2012) & Zhang & Wu (2012)", "specific_check": "Obtain institutional CNKI/Wanfang full texts to verify exact page citations on 1950s-1970s lianwei consolidation and Wujiang Jiangsu-Zhejiang provincial disputes.", "status": "requires_author_institutional_access"},
        {"item_id": "AV_13A_02", "priority": "P0", "category": "Contemporary Primary Archive", "target": "Baihe Town 2022 Plan (青白府〔2022〕12号)", "specific_check": "Legacy shqp.gov.cn URLs confirmed HTTP 404 (superseded by archived 青白府〔2026〕15号). If author holds local copy of 0721_162616_120.pdf, verify 11,204 mu, Taiping Village manager, and Water Affairs Station filing; otherwise use archived 2026 plan (11,486 mu, Urban Construction Center).", "status": "optional_if_local_pdf_exists"},
        {"item_id": "AV_13A_03", "priority": "P0", "category": "Contemporary Contract Date", "target": "SIP Lot B O&M Contract (2027-2028)", "specific_check": "Confirm actual contract signing date on Jiangsu Government Procurement Portal (currently recorded as 17 December 2026 for 2027-2028 term).", "status": "requires_author_portal_check"},
        {"item_id": "AV_13A_04", "priority": "P0", "category": "Primary Gazetteer Numbers", "target": "Zhoushi 1989-1999 Cost Panel (H00-03 p. 149) & Stations (pp. 150-151)", "specific_check": "Human sign-off on visually verified OCR corrections (Putang 1-30 kW; Dongming 1995) and confirm 1990-1995 (+0.03 CNY/mu) & 1996-1999 (0.00 CNY/mu) ledger digits directly from original scan.", "status": "agent_checked_human_signoff_needed"},
        {"item_id": "AV_13A_05", "priority": "P0", "category": "Primary Gazetteer Numbers", "target": "Jiangping Sluice Registers (H00-02 pp. 190-191) & Qingpu 2000 O&M (p. 167)", "specific_check": "Human sign-off on 8 new 4m sluices (Jiangjia Village unlisted in Table 5-3-2), 7.446M CNY (50/30/20%), >0.8M CNY Qingkun dike, and Qingpu 2000 county-level off-season neglect passage.", "status": "agent_checked_human_signoff_needed"},
        {"item_id": "AV_13A_06", "priority": "P1", "category": "Primary Gazetteer Imprints", "target": "Songjiang, Shengpu, and Xietang Gazetteers", "specific_check": "Verify exact original print publication years (replace [VERIFY] tags in References) and confirm Shengpu 1999 station totals conflict (513 vs. 511 kW) & Center River length (2.32 vs. 3.23 km).", "status": "requires_author_bibliographic_check"},
        {"item_id": "AV_13A_07", "priority": "P1", "category": "External Literature Citation", "target": "Cui & Sun (2022) exact page numbers + Gao & Han (1999) uncited ref", "specific_check": "Confirm print page numbers for Cui & Sun (2022) in 水利发展研究 22(9); decide whether to re-cite or remove uncited Gao & Han (1999) in Manuscript v3.", "status": "requires_author_decision"},
        {"item_id": "AV_13A_08", "priority": "P1", "category": "Dutch Statutes & DOI", "target": "Hallegatte et al. (2013) DOI + 2023 Waterschapswet / 2024 Omgevingswet", "specific_check": "Confirm Hallegatte et al. (2013) DOI and insert official Staatsblad statutory citations for Dutch 2023 business-seat abolition and 2024 Environment and Planning Act.", "status": "requires_author_bibliographic_check"},
        {"item_id": "AV_13A_09", "priority": "P2", "category": "Offline Post-2000 Archive", "target": "《青浦水务志（2001—2020）》（2025年12月线下出版）", "specific_check": "Optional physical library check if author wishes to extend Jiangping post-2000 operational history; non-blocking if declared as explicit archival boundary.", "status": "optional_post_2000_extension"},
    ]
    write_csv(OUT_DIR / "author_verification_checklist_sp13a.csv", list(items[0].keys()), items)
    return items


def main() -> None:
    lit_rows = build_part_a_literature_matrix()
    baihe_out = build_part_b_baihe_delta()
    st_rows, st_sum = build_part_c1_station_analysis()
    zs_panel = build_part_c2_c4_zhoushi_panel()
    d_out = build_part_d_corrections_and_mappings()
    av_items = build_author_checklist()

    fig_manifest = {
        "fig_sp13a_baihe_nested_governance": draw_fig_baihe_nested(),
        "fig_sp13a_fig5_calibrated": draw_fig5_calibrated(st_sum, zs_panel),
        "fig_sp13a_fig6_calibrated": draw_fig6_calibrated(),
        "fig_sp13a_fig7_calibrated": draw_fig7_calibrated(),
    }

    # Copy exact figure-backing data slices to figure_data/
    summary = {
        "stage": "SP-13A",
        "baseline_branch": "sp-11c-manuscript-refinement",
        "baseline_sha": "237e1885246111934c767a6b6cae73a624e46056",
        "literature_verified_count": len(lit_rows),
        "literature_full_text_verified": sum(1 for r in lit_rows if r["access_status"] == "full_text_verified"),
        "baihe_2022_status": "http_404_removed_online_readable_not_archived",
        "baihe_2026_status": "full_pdf_verified_online",
        "baihe_2026_pdf_sha256": "2f78366e4ab092ac70dfcea525a55e673935f6dd9d57f3277da5c607823487ab",
        "stations_1999_total_listed": len(st_rows),
        "stations_1999_active": sum(1 for r in st_rows if r["operational_status"] != "retired"),
        "zhoushi_panel_years": len(zs_panel),
        "correction_register_entries": len(d_out["corrections"]),
        "reconciliation_entries": len(d_out["reconciliation"]),
        "author_verification_items": len(av_items),
        "figures": fig_manifest,
        "human_verified_count": 0,
    }
    (OUT_DIR / "sp13a_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SP-13A pipeline completed successfully.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
