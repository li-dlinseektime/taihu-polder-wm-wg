# SP-09A｜Manuscript Reconstruction Blueprint, Discussion Outline, Figure Upgrade Plan, and Author Verification Checklist

**Status**: Working Reconstruction Blueprint (SP-09A) — awaiting Research Lead audit (SP-09B) and author sign-off  
**Baseline**: `sp-08b-core-production` @ `aac7f1fd03cfb8e4a5284b8af7aa1698148ed43f`  
**Branch**: `sp-09a-manuscript-reconstruction`  
**Companion Deliverables**:
- English Methods & Results v1: `docs/SP-09A_METHODS_AND_RESULTS_EN_v1.md`
- Paragraph-by-paragraph mapping of Manuscript 1120: `data/sp09a_revision/manuscript_1120_paragraph_map.csv`
- Early-history & comparative claim audit: `data/sp09a_revision/early_history_claim_audit.csv`
- SP-08C §3 calibration changelog & lineage patch: `data/sp09a_revision/change_log_sp09a.csv`, `data/sp09a_revision/lineage_patch.jsonl`
- Calibrated SP-09A derived tables & figures: `outputs/sp09a/`

> [!NOTE]
> **Privacy & Archival Compliance**: This blueprint and all accompanying repository artifacts contain zero unauthorized reproductions of Manuscript 1120 full text, zero raw copyrighted source texts, and zero private cloud-storage URLs. All source references use publicly verifiable bibliographic metadata and authorized repository IDs.

---

## 1. Summary of SP-08C §3 Calibration Fixes Executed Before Writing

All targeted fixes mandated by Research Lead (`SP-08C_EMPIRICAL_ACCEPTANCE_AND_MANUSCRIPT_DECISION.md` §3) were executed via an explicit overlay (`data/sp09a_revision/` + `scripts/sp09a/run_sp09a.py`) while leaving frozen `data/sp07d_pilot/`, `data/sp07d_v02/`, and `data/sp08b_core/` untouched:

1. **Lineage Tightening (Stable IDs Preserved)**:
   - `LIN_08B_003` narrowed from `1956–1999` continuous membership to the **1999 station-table observation snapshot** (`EV_H11` only), separating it from the 1956 town-level `127 → 9` consolidation (`LIN_08B_002`, `EV_08B_ZS_01`).
   - `LIN_08B_001` scope tightened to **1999–2000 multi-scale engineering co-occurrence / perimeter association** (explicitly not a GIS-measured polygon overlap; frozen Schema v0.2 enum `geographic_overlap` retained without inventing new fields).
2. **Qualitative Fit Assessment Matrix Splits (`outputs/sp09a/fit_assessment_matrix_v2.csv`, 13 rows)**:
   - **`FIT_03` → `FIT_03A` & `FIT_03B`**: Separates Shengxi 1976 northern 5,000 mu project (`REL_D_005`, `EV_H07`, 35.66 10k CNY) from Jiangping 2000 main upgrade (`REL_D_009`, `EV_C01`, 744.6 10k CNY; >80 10k CNY Qingkun dike kept separate).
   - **`FIT_04` → `FIT_04A` & `FIT_04B`**: Eliminates `mixed` conflation. `FIT_04A` (`supported`, `not_applicable`) covers observable ownership × function × dual-scale accounting differentiation (`REL_D_007`, `REL_D_008` only—removing `candidate` `REL_D_017`); `FIT_04B` (`indeterminate`, `unknown`) isolates `REL_D_017` (1996–1999 identical nominal irrigation costs) and forbids causal claims regarding uniform water fees or township rules.
   - **`FIT_07` Precision**: Explicitly separates village Party Secretary statutory flood-command chief responsibility (`C1_2022:B58`) from the named polder roster listing both Party Secretary and Irrigation District Director (`C1_2022:B329–B334`).
   - **`FIT_08` → `FIT_08A`, `FIT_08B`, `FIT_08C`**: Separates `M05` municipal Tier-1/2 guideline scope (`FIT_08A`, `supported`/`prescribed`, distinguishing recommended `宜` in §8.0.1/§8.0.4 from mandatory `应` in §8.0.2 and excluding `REL_D_015`), `M04` 2023–2035 municipal planning (`FIT_08B`, `supported`/`planned`, `REL_D_014`), and Jiangping individual classification applicability (`FIT_08C`, `indeterminate`, `REL_D_015` `candidate`).
   - **Programmatic Invariant**: `run_sp09a.py` enforces that **no `supported` proposition may cite any `candidate` relation**, and discloses explicitly that all qualitative judgements are researcher-specified and script-verified for ID integrity (never algorithmically computed scores).
3. **Figure Data-Binding & Cross-Platform Reproducibility**:
   - `scripts/sp09a/render_figures_sp09a.py` interpolates all numeric metrics dynamically from `outputs/sp09a/jiangping_metrics_derived.json` and derived CSVs (tested in `tests/test_sp09a.py`) and adds Linux CJK fallback fonts (`Noto Sans CJK SC`, `WenQuanYi Zen Hei`) ahead of Windows fonts.

---

## 2. Reconstructed Paper Identity: Candidate Titles, Research Questions, and Full Architecture

### 2.1 Candidate Titles (3 Options; Option 1 Recommended)

1. **Option 1 (Recommended — Balanced Historical-Empirical & Governance Focus)**:
   - *English*: **Aligning Water Management and Water Governance in Taihu Basin Polder Systems: Historical Evidence from Late-Twentieth-Century Consolidation and Contemporary Institutional Contrasts**
   - *Chinese*: **太湖流域圩区水管理与水治理的适配机制：二十世纪后期联圩实证与当代制度对照**
   - *Why recommended*: Anchors spatial scope accurately in the **Taihu Basin** (nested within the YRD context), centers the actual empirical contribution (WM–WG alignment during late-20th-century polder consolidation + independent contemporary contrasts), avoids collapsing into a single-polder Qingpu study, and eliminates unverified claims of a universally validated "collaborative model."
2. **Option 2 (IWRM & Deltaic Institutions Orientation)**:
   - *English*: **Engineering Consolidation and Governance Fit in Deltaic Polders: Archival Evidence from the Taihu Basin and Implications for Integrated Water Resources Management**
   - *Chinese*: **三角洲圩区的工程联并与治理适配：太湖流域档案实证及其综合水资源管理启示**
3. **Option 3 (Long-Term Evolution Motif Retained Explicitly)**:
   - *English*: **From Historical Polder Consolidation to Multi-Objective Governance: Evidence-Constrained Analysis of Water Management–Governance Fit in the Taihu Basin, China**
   - *Chinese*: **从历史联圩并圩到当代多目标治理：太湖流域圩区水管理—水治理适配的证据约束分析**

### 2.2 Two Aligned Research Questions (Replaces Manuscript 1120 P26)

- **RQ1 (Historical WM–WG Alignment Mechanism)**: *During the late-twentieth-century consolidation of Taihu Basin polder systems, how did changes in hydraulic control scale, engineering investments, and pumping/drainage functions align—or fail to align—with multi-tier financing, facility ownership, cost-accounting units, and cross-village coordination arrangements?*
- **RQ2 (Contemporary Realization Boundaries & IWRM Implications)**: *How do contemporary multi-objective and multi-scale polder governance mechanisms in the Taihu Basin—spanning post-event consultations, municipal technical guidelines, long-term plans, town emergency plans, and marketized operation contracts—compare with historical arrangements across different realization statuses, and what bounded lessons do they offer for Integrated Water Resources Management (IWRM) in deltaic polder regions?*

> [!IMPORTANT]
> **Spatial Generalization Discipline**: Both RQs and the reconstructed text explicitly enforce a three-tier spatial hierarchy:
> 1. **Regional Macro-Context**: Yangtze River Delta (YRD) deltaic urbanization and IWRM discourse (context only; never directly conflated with Taihu Basin statistics).
> 2. **Basin Analytical Context**: Taihu Basin polder systems (long-term historical background and regional institutional environment).
> 3. **Purposive Empirical Sites**: Three late-20th-century historical core sites (Qingpu Jiangping, Suzhou Shengpu Shengxi, Kunshan Zhoushi Genglou/Miaojing), one historical auxiliary counterexample (Suzhou Xietang Sangtian), and five independent contemporary contrast documents/sites (Wujiang Yunxi, Shanghai municipal guidelines/plans, Wuxi Xibei Longtanbang, Suzhou Industrial Park Lot B).

### 2.3 Full Reconstructed Manuscript Structure (Target ~7,500–8,500 Words Excluding References)

| New Section | Target Length | Content & Role | Relation to Manuscript 1120 (`manuscript_1120_paragraph_map.csv`) |
| :--- | :--- | :--- | :--- |
| **Title, Abstract, Highlights, Keywords** | ~300 words | Rewritten after full draft alignment to reflect purposive Taihu Basin empirical design, Schema v0.2 coding, and bounded findings. | Rewrites `P1`, `P8–P15`; redesigns `P16–P17` Graphic Abstract later. |
| **1. Introduction** | ~1,100 words | Climate/urbanization stress in deltaic polders; sharp conceptual distinction between **Water Management (WM)** and **Water Governance (WG)**; IWRM with **environment/ecology as an explicit stakeholder** (addressing Reviewer #1); engagement with closest prior Taihu/European comparative studies (Nolf et al. 2021; Taihu water-heritage & border-polder literature); dual gap narrowed to event-/facility-level WM–WG alignment and rule-vs-execution deficits; statement of **RQ1 & RQ2** and explicit contribution. | Retains/tightens `P18–P21`, `P23`; rewrites `P22`, `P24–P26` to fix novelty claims and spatial nesting. |
| **2. Materials and Methods** *(Drafted in `SP-09A_METHODS_AND_RESULTS_EN_v1.md`)* | ~1,400 words | `2.1` Study Context and Purposive Case Selection (with redrawn **Fig. 1 Study Area & Case Locator Map** labeling Lake Taihu, Taihu Basin, and all sites); `2.2` Primary Archival and Contemporary Source Compilation; `2.3` Structured WM–WG Semantic Coding Protocol (Schema v0.2: entity lineage, task, realization status, ownership vs operation); `2.4` Cross-Case and Historical–Contemporary Comparison Rules; `2.5` Handling Missing Data, Source Conflicts, and Non-Claims. | Replaces thin `P27–P34`; fixes `P29` (68.25M/4.8% Taihu vs YRD error) & `P31` (Yan et al. 2015 map); deletes `P35` (Baumgarten reference figure) and duplicate `P37`. |
| **3. Historical Context: Long-Term Evolution of Taihu Basin Polder Governance** | ~900 words | Concise, citation-audited background preserving the long-term evolution motif without millennial performance claims: `3.1` Pre-Modern State Mobilization and Local Co-Management (Song–Republican shifts, compressed & corrected); `3.2` Post-1950s Polder Consolidation (`lianwei`) and Mechanized Drainage Transition (bridging regional consolidation literature into micro-level cases); `3.3` Contemporary Turn Toward Multi-Objective and Urbanized Polder Governance (2007/2016 River Chief System timeline clarified). | Compresses and corrects `P36–P72` (`3.1–3.4`), deleting unverified performance claims (`AUD_03`–`AUD_06`) and removing unverified "35 ministries" proxy (`AUD_07`). |
| **4. Empirical Results** *(Drafted in `SP-09A_METHODS_AND_RESULTS_EN_v1.md`)* | ~2,400 words | `4.1` Event-Level Engineering Consolidation and Cross-Village Governance Adjustment: Qingpu Jiangping (1999–2000) (**Fig. 2**); `4.2` Multi-Source Capital Mobilization and the Non-Equivalence of Inputs and Outcomes: Shengxi, Jiangping, and Sangtian (**Fig. 3A**); `4.3` Facility Ownership, Function, and Dual-Scale Cost Accounting: Zhoushi and Shengxi (1989–1999) (**Fig. 3B–C**); `4.4` Independent Contemporary Mechanism Contrasts Across Realization Statuses (**Fig. 4** / Matrix). | **Brand-new empirical core** replacing unsupported evaluative summaries in `P64`, `P72`, `P83–P86`. |
| **5. Discussion** *(Outlined in §3 below)* | ~1,400 words | `5.1` Rethinking Centralization–Decentralization Through WM–WG Alignment; `5.2` Multi-Objective Expansion and the Scope of the River Chief System; `5.3` Bounded International Reflection: Task-Aligned Insights from the Dutch Experience; `5.4` Methodological Limitations, Source Silences, and Boundaries of Inference. | Reconstructs `P67–P79` (RCS & Dutch sections) as bounded, evidence-anchored analytical discussion. |
| **6. Conclusion** | ~500 words | Concise answers to RQ1 & RQ2 (3–4 bulleted/structured takeaways per Reviewer #2), explicit distinction between WM, WG, and IWRM (Reviewer #2 #4), non-claims disclosure, and priority agenda (post-2000 operational logs, multi-source triangulation, coupled hydrological-governance verification). | Fixes misnumbered `4 Conclusion` (`P80`), deletes `P83–P84` millennial ranking, rewrites `P81–P91`. |

---

## 3. Concrete Discussion Argument Outline (Section 5)

### 5.1 Rethinking Centralization–Decentralization Through Empirical WM–WG Alignment
- **Core Argument**: Moving beyond binary "centralized vs. decentralized" phase labels (which Manuscript 1120 risked treating as mutually exclusive eras), our late-20th-century Taihu Basin evidence shows that effective polder engineering consolidation operated through **functional hybridization across administrative tiers** rather than pure centralization or pure localism.
- **Evidence Anchors**:
  - *Scale expansion & cross-village coordination*: In Jiangping (1999–2000, `FIT_01`), an extreme flood triggered concurrent municipal/county/town capital sharing (`FIT_03B`), town–county technical planning, and the creation of a six-village polder management committee. Rather than displacing local actors, higher-tier financing and engineering standards co-occurred with a new inter-village institutional layer to allocate rules and operating costs.
  - *Functional scale differentiation*: In Zhoushi (`FIT_04A`), drainage-capable pumping infrastructure and drainage cost accounting were organized at the state-owned/joint-polder scale (`联圩`), whereas pure irrigation stations and irrigation cost accounting remained disaggregated at the single-station and village-collective scale—contrasting sharply with Shengxi's heavier collective ownership share (1 state / 4 collective drainage-capable stations). Ownership configurations thus varied across neighboring counties within the same basin and era.
  - *Non-equivalence of mobilization and outcome*: Shengxi's 1976 four-source closed capital structure (`FIT_03A`) and Sangtian's 1960s multi-tier mobilization reported as "minimal effect" (`FIT_05`) jointly demonstrate that resource mobilization is a necessary construction input, not a sufficient predictor of sustained hydraulic or governance performance.
  - *The missing operational middle*: Across both Shengpu and Zhoushi (`FIT_06`), township water-management agencies and formal annual contracting rules (`五定奖赔制`) are well documented, yet facility-level dispatch logs and collective-station compliance records are absent—cautioning against inferring actual operational governance from formal organizational charts or ownership titles.

### 5.2 Multi-Objective Expansion, Realization Gaps, and the Scope of the River Chief System
- **Core Argument**: Comparing late-20th-century agricultural-drainage polders with contemporary urbanizing polders reveals a structural shift from **single-dominant flood/irrigation tasks** to **coupled multi-objective and multi-scale tasks** (flood drainage, pre-storm drawdown, ecological water exchange/`活水畅流`, and regional watershed dispatch)—accompanied by a widening **realization-status gap** between prescribed rules and verifiable operational execution.
- **Evidence Anchors**:
  - *Differentiating realization statuses*: Separating `reported_action` (Wujiang 2025 post-typhoon consultation, `FIT_02`), `prescribed` technical guidelines and emergency plans (Shanghai `M05` distinguishing recommended `宜` vs. mandatory `应` clauses in `FIT_08A`; Wuxi Xibei 2022 plan separating village secretary chief command from named roster roles in `FIT_07`), `planned` reforms (Shanghai 2023–2035 digital twin and separation of management/maintenance in `FIT_08B`), and `contracted` future services (Suzhou Industrial Park Lot B 2027–2028 bundled flood-and-ecology O&M contract in `FIT_09`) exposes how contemporary governance relies on multiple layered instruments whose on-the-ground execution remains empirically unverified.
  - *Spatial and tier boundaries*: Shanghai's 2023 guideline reports that only 137 of 304 existing polders align with planned boundaries (`M05`), and explicitly excludes Tier-3 polders from automatic coverage (`FIT_08A`, `FIT_08C`). Thus, formal institutional coverage is itself spatially uneven.
  - *Bounded Role of the River Chief System (RCS)*: Addressing Manuscript 1120 `P67–P72` and Reviewer #1's ecological critique, the RCS (piloted in Wuxi in 2007 and rolled out nationally in 2016) strengthens cross-departmental river-corridor accountability and brings water-quality/ecological targets onto local executive agendas (as reflected in `M04` referencing RCS alongside polder management). However, our documentary contrasts indicate that **RCS does not replace polder-level engineering dispatch, town/village emergency command, or marketized gate-pump O&M contracting**. Treating RCS as a standalone explanation for polder-level governance or conflict reduction oversteps current evidence.

### 5.3 Bounded International Reflection: Task-Aligned Insights and Scope Conditions from the Dutch Experience
- **Core Argument**: Rather than presenting Dutch polder governance as a universally transferable template (as in Manuscript 1120 `P73–P79` and Fig. 5), international comparison is analytically productive only when **aligned by shared governance tasks** and explicitly bounded by institutional scope conditions.
- **Task-Aligned Points of Contact**:
  1. *Multi-scale hydraulic dispatch vs. local autonomy*: Both Taihu Basin `水利片—圩区` unified dispatch (`M05` §8.0.2) and Dutch regional water-board coordination confront tensions between local drainage preferences and watershed-level storage/retention constraints.
  2. *Dedicated O&M financing vs. ad hoc project capital*: While historical Taihu cases document clear construction-phase multi-source financing (Shengxi 1976, Jiangping 2000) and contemporary SIP pilots bundle flood/ecology O&M into multi-year procurement contracts (`X03`), Dutch regional water boards (*waterschappen*) institutionalize dedicated, ring-fenced taxation tied to functional representation.
  3. *Multi-objective ecological integration & stakeholder feedback*: Both contexts face trade-offs between flood safety, urban drainage, and ecological water exchange (addressing Reviewer #1's emphasis on environment as stakeholder). Wujiang's 2025 post-typhoon symposium (`M10`) illustrates problem-triggered multi-actor consultation (bureau, townships, village secretaries, technical experts), whereas Dutch participatory planning embeds statutory stakeholder consultation earlier in project cycles—albeit under different fiscal, legal, and property-rights regimes.
- **Explicit Scope Conditions**: Differences in land tenure, fiscal decentralization, administrative hierarchy, and legal standing of water boards preclude direct institutional transplantation; lessons apply strictly to **functional design questions** (clarifying O&M funding streams, defining trigger rules between flood drainage and water exchange, and closing the feedback loop from frontline operators to regional planners).

### 5.4 Methodological Limitations, Epistemic Boundaries, and Non-Claims
- **Single-source-family risk**: Jiangping's 1999–2000 chain relies on a single gazetteer family (*Qingpu Water Conservancy Gazetteer*, 2006) and terminates at an explicit post-2000 evidence stop-line (`ISS_08B_01`) pending archival access to the *Qingpu Water Affairs Gazetteer (2001–2020)* or village-level ledgers.
- **Archival gaps and preserved conflicts**: Missing pre-2000 village coordination baselines, missing pump-operation logs (`FIT_06`), unverified 2022 Baihe emergency plan (`M03`, HTTP 404), and preserved source discrepancies (Shengxi Center River 2.32 vs. 3.23 km; Shengxi 1999 station power 513 vs. 511 kW; Zhoushi p.184 vs. p.183 irrigated area) are transparently retained rather than smoothed.
- **Explicit Non-Claims**: This study **does not** construct composite fit scores or governance rankings, **does not** estimate causal hydrological/flood-loss/water-quality net effects, **does not** infer operational dispatch authority from facility ownership or township rules, and **does not** assert continuous physical boundaries between historical and contemporary polders without spatial proof.

---

## 4. Early-History & Comparative Citation Audit Summary

Full claim-level audit is maintained in `data/sp09a_revision/early_history_claim_audit.csv` (9 audit clusters `AUD_01`–`AUD_09`). No ancient quantitative reconstruction is initiated, and **zero citations are fabricated**. Key immediate actions required before submission:

1. **Confirmed Spatial & Citation Mismatches to Fix Immediately**:
   - `AUD_01` (`P29`): Separate Taihu Basin 2022 population (68.25M / 4.8% of China per Chen & Cai 2024) from the 358,000 km² YRD area; verify/remove misapplied Dongting Lake citation (`P125`).
   - `AUD_02` (`P31–P32`): Re-label/redraw Fig. 1 for Taihu Basin (Yan et al. 2015 covers Taihu Basin, not all YRD); verify statistical year and spatial scope of 21.21% wastewater share (Chen et al. 2022).
   - `AUD_03` (`P40–P43`, `P83`): **Remove `Luo et al. (2017)`** (Northwest China frontier *tuntian*, geographically inapplicable to Taihu); verify `Wang (1989)` (Eastern Wu vs. Wuyue) and `Miao (1982)`; eliminate the anachronistic stretch of *Tuntian* across `8th c. BC–10th c. AD`.
2. **Unsupported Performance / Causal Claims to Downgrade to Bounded Background**:
   - `AUD_04` (`P44–P46`, `P83`): Downgrade Wuyue Kingdom's "86 years, 4 floods, 1 drought" (Zheng 1987, exact page pending verification) from proof of centralized superiority to a brief historical note on state-organized dredging and large-polder maintenance.
   - `AUD_05` (`P47–P50`, `P84`): Verify or remove unreferenced "1430 mid-Ming reform / water-land separation"; stop citing modern border-dispute study (`Zhang & Wu 2012`) as evidence of pre-modern "indigenous knowledge"; reframe Song–Republican polders as shifting state–local co-management.
   - `AUD_06` (`P51`, `P54`): Verify exact page and denominator of 1954 "80% polders breached" (`破圩`, Wang 2006); frame 1954 as a major shock catalyzing post-1954 consolidation rather than causal proof that decentralization caused flood failure.
3. **Targeted Scholarship Gaps Flagged for Author Team (Do Not Fabricate)**:
   - `[CITATION NEEDED / AUTHOR VERIFICATION REQUIRED]` for concise Song–Ming–Qing Taihu Basin polder institutional history (e.g., author team's own verified historical geography monographs/papers on Taihu polders, if approved by the corresponding author).
   - Verify exact bibliographic print publication years of `V01` (*Shengpu Town Gazetteer*) and `X01`/`X02` (*Xietang Town Gazetteer*) web editions, and copyright-page publication year of `H00-03` (*Zhoushi Town Gazetteer*).

---

## 5. Publication-Grade Figure Upgrade Plan (Submission Specification)

To satisfy international journal standards (e.g., *Environmental Management*, *Water Policy*, *Journal of Environmental Management*, *Landscape and Urban Planning*) and address Reviewer #1/#2 feedback, the reconstructed manuscript will include **four publication-grade English figures** (1 new Study Area Map + 3 upgraded Empirical Figures).

### General Journal Standards Applied Across All Figures
- **Unified English Typography**: Sans-serif journal font (`Arial` or `Helvetica`, fallback `DejaVu Sans`), consistent hierarchy (panel titles 10 pt bold, axis labels 9 pt, annotations 7.5–8 pt, tick labels 8 pt), 300–600 DPI PNG/TIFF + editable vector SVG/PDF (`svg.fonttype='none'`).
- **Strip Internal Coding Clutter**: Remove internal database IDs (`EV_08B_JP_01`, `REL_D_010`, `WM_08B_JP_02`, `ISS_08B_01`, `review_status=agent_checked`) and raw English schema enum codes (`reported_action`, `not_applicable`) from figure bodies. Move full ID-to-source traceability into a **Supplementary Table S1 (Evidence & Code Traceability Index)** and cite clean primary source labels (e.g., *Qingpu Water Conservancy Gazetteer*, 2006) in figure captions.
- **Explicit Boundary Between Data-Driven Values and Concise Narrative Labels**: Maintain programmatic data binding (already implemented in `scripts/sp09a/render_figures_sp09a.py`) so every displayed number is formatted directly from derived CSV/JSON tables and verified by automated consistency assertions (`tests/test_sp09a.py`), while concise narrative phrases are stored in a dedicated, version-controlled English caption/label dictionary reviewed by the authors.
- **Visual Epistemic Grammar**: Consistently distinguish:
  - **Solid borders / filled bars** = observed inventory, reported construction/action, or recorded historical expenditure.
  - **Dashed borders / hatched fills** = engineering design standards, formal rules/plans (`prescribed`/`planned`), or future contracted scope (`contracted`).
  - **Dotted vertical red stop-line + neutral gray shading** = documented evidence stop-line / missing post-2000 operational records.

### Figure-by-Figure Submission Blueprint

| Manuscript Fig # | Working Source | Results Section Link | Submission-Grade English Redesign Specification |
| :--- | :--- | :--- | :--- |
| **Fig. 1 (New)** | Replaces Manuscript 1120 Fig. 1 (`P31`) | Section 2.1 (Study Context & Case Selection) | **Multi-Scale Study Area & Purposive Case Locator Map**: (A) Inset showing YRD & Taihu Basin within Eastern China; (B) Main Taihu Basin hydrological map clearly labeling **Lake Taihu**, Wusong/Taipu/main drainage corridors, and exact administrative locations of the 3 historical core sites (Qingpu Zhaotun/Jiangping, Suzhou Shengpu/Shengxi, Kunshan Zhoushi/Genglou–Miaojing), 1 auxiliary site (Suzhou Xietang/Sangtian), and contemporary contrast jurisdictions (Wujiang, Wuxi Xibei, Suzhou Industrial Park, Shanghai). Include scale bar, north arrow, projection, and verified basemap source (directly resolving Reviewer #1). |
| **Fig. 2 (Upgraded Working Fig. 1)** | `outputs/sp09a/fig1_jiangping_timeline_lineage_v2.svg` | Section 4.1 (Jiangping 1999–2000 Event Reconstruction) | **Event-Level Water Management–Governance Dual-Track Timeline: Jiangping Polder Consolidation (1999–2000)**: Two horizontal swimlanes (**Water Management & Hydraulic Lineage** vs. **Water Governance & Institutional Response**) across 7 chronological stages plus Stage 8 (**Post-2000 Evidence Stop-Line**). Replace internal `REL_*`/`WM_*` badges with clean human-readable coupling labels (*Emergency response*, *Dike delivery*, *Joint planning*, *3-tier capital sharing*, *Inter-village committee*). Explicitly annotate Qingkun boundary dike (>0.8M CNY, separate from 7.446M CNY main project) and 5 of 8 new 4 m sluices sited in previously undefended Caijia/Nanshan villages (siting expansion, not verified equal flood benefit). |
| **Fig. 3 (Upgraded Working Fig. 2)** | `outputs/sp09a/fig2_shengxi_zhoushi_profiles_v2.svg` | Sections 4.2 & 4.3 (Capital Mobilization, Ownership, Dual-Scale Accounting) | **Cross-Case Quantitative Profiles of Late-Twentieth-Century Polder Organization**: Three-panel composite: **(A)** Construction-phase funding composition comparing Shengxi 1976 north 5,000 mu project (0.3566M CNY across 4 tiers) vs. Jiangping 2000 main upgrade (7.446M CNY across city/county/town); **(B)** 1999 active drainage-capable pumping station ownership across Shengxi, Genglou, and Miaojing (state-owned vs. collective, excluding pure irrigation and retired stations, noting ownership ≠ dispatch authority); **(C)** Zhoushi 1989–1999 dual-scale nominal cost trajectories (single-station irrigation vs. joint-polder drainage, CNY/mu) with secondary axis for Miaojing irrigated area drop (1,259 → 607 → 528 mu) and shaded 1996–1999 identical nominal cost window labeled strictly as an *unverified pricing hypothesis*. |
| **Fig. 4 (Upgraded Working Fig. 3)** | `outputs/sp09a/fig3_fit_and_contemporary_matrix_v2.svg` | Section 4.4 & Section 5 (Cross-Case & Contemporary Synthesis) | **Evidence-Constrained Qualitative Assessment Matrix Across Four WM–WG Dimensions**: Clean journal-formatted matrix table/visual chart grouping the 13 calibrated propositions (`FIT_01`–`FIT_09`) across 4 dimensions (*Coordination*, *Resource Organization*, *Operational Responsibility*, *Multi-Objective & Multi-Scale*). Replace raw codes with intuitive icon/color glyphs for **Evidence Support** (*Locally supported* vs. *Indeterminate / evidence-limited*) and **Realization Status** (*Reported action*, *Prescribed rule*, *Long-term plan*, *Signed future contract*, *Static inventory/accounting*, *Unverified hypothesis*). Include clear footnote stating judgements are researcher-specified qualitative syntheses (no composite fit scores or performance rankings). |

*(Optional Supplementary Diagrams: Original Manuscript 1120 Figs. 2–4 may be retired or—only if authors verify every agency name, timeframe, and legal citation—relegated to Supplementary Material as historical context schematics.)*

---

## 6. Author Human-Verification Checklist (Required Before Final Submission)

Because all structured coding in SP-07D, SP-08B, and SP-09A remains strictly `agent_checked` or `unreviewed` (never `human_verified`), the human authors must complete and sign off on the following verification items prior to manuscript submission:

| Check ID | Source / Target | Exact Pages / Blocks to Inspect | Verification Task for Human Author | Sign-off Status |
| :--- | :--- | :--- | :--- | :--- |
| **CHK-01** | `H00-02` 《青浦水利志》(2006) | Printed pp. 182–183 (PDF pp. 219–220); Printed p. 231 (PDF p. 268) | Verify Jiangping 1999 baseline (6 villages, 746.93 ha, 558.7 ha arable, 3 undefended villages), 1999 flood figures (686.6 mm Meiyu, 3.61→3.93 m, entire area inundated / farmland ~1 week, ~50 cm, 4 factories, ~2M CNY loss), Qingkun 7.1 km dike (>0.8M CNY separate), 744.6 10k CNY (50/30/20%), 6-village committee wording, and OCR corrections (`溇滩圩`, `可耕地`, `180.2 mm`). | `[ ] Pending` |
| **CHK-02** | `H00-02` 《青浦水利志》(2006) | Printed pp. 190–191 (PDF pp. 227–228), Tables 5-3-2 & 5-3-3 rows 97–108 | Verify the 8 newly built 4 m single sluices in 2000 (Caijia 2, Wuxiang 1, Nanshan 3, Taiping 2) and 4 pre-2000 sluices (1988–1994 in Nanxing & Taiping). | `[ ] Pending` |
| **CHK-03** | `H00-03` 《周市镇志》 | Printed pp. 149–151, 154–155 (PDF pp. 183–185, 188–189) & copyright page | Confirm scanned table visual transcriptions: (a) p.183 1989–1999 88-point panel; (b) p.184 Putang station `1-30` (correcting earlier `2-75` error) and Lanjing `国营单排` / `680 mu`; (c) p.185 Dongming small station `1995` (correcting `1992`); (d) p.184 vs p.183 irrigated area mismatch (1248/607 vs 1073/528); (e) p.185 `127→9` 1956 merge; (f) record exact print publication year from copyright page. | `[ ] Pending` |
| **CHK-04** | `V01` 《胜浦镇志·水利》 | Web blocks `B11`, `B35–B38`, `B42`, `B60`, `B71–B78`, `B92`, `B96–B104` | Verify Shengxi 1976 north 5,000 mu funding closure (11.21+7.95+11.5+5.0 = 35.66 10k CNY, 214k person-days), Center River conflict (2.32 km in B42 vs. 3.23 km in B11), 1999 station power/discharge conflict (513 kW / 10.49 m³/s sum in B71–78 vs. 511 kW / 10.04 m³/s in B38), 1999 drainage-capable ownership (1 state / 4 collective), and print edition publication year. | `[ ] Pending` |
| **CHK-05** | `X01` & `X02` 《斜塘镇志》 | `X01`: B8, B20, B132–B133, B141, B156–B157, B178–B181; `X02`: B28, B302 | Confirm Sangtian 1959 administrative transfer into Xietang (`X02:B302`), 1960s "minimal effect" vs. 1976 county-funded upgrade (`X01:B20`), `双田`/`桑田` alias (`X02:B28`), absence of ownership column for Beidahuang station (`X01:B141`), and print edition publication year. | `[ ] Pending` |
| **CHK-06** | Contemporary Documents (`M10`, `M05`, `M04`, `M00-04`, `C1_2022`, `M12`, `X03`) | Key cited sections/blocks (`EV_08B_M10_01`, `EV_C03`–`EV_C08`) | Verify exact wording of `M05` (`宜` in §8.0.1/§8.0.4 vs. `应` in §8.0.2; 137/304 boundary table), `C1_2022` (B58 village secretary chief command vs. B329–B334 roster table), `X03` Lot B contract scope/date/amount (13,818,682.90 CNY, 2027–2028), and `M10` symposium date (13 Aug 2025, posted 15 Aug 2025). | `[ ] Pending` |
| **CHK-07** | Unarchived / Post-2000 Gap Items | `M03` (Baihe 2022 Plan, HTTP 404) & *Qingpu Water Affairs Gazetteer (2001–2020)* | Decide whether to obtain official archived copies to close post-2000 Jiangping evidence stop-line (`ISS_08B_01`) and confirm Jiangping's contemporary tier classification (`REL_D_015`), or keep `M03` excluded from main text and retain the post-2000 stop-line as a documented limitation. | `[ ] Pending` |
| **CHK-08** | Manuscript 1120 Background Citations | Audit items `AUD_01`–`AUD_09` (`early_history_claim_audit.csv`) | Confirm removal of `Luo et al. (2017)` and verification of `P125` (Dongting Lake), `Chen & Cai (2024)` Taihu vs YRD stats, `Chen et al. (2022)` 21.21% year/scope, `Zheng (1987)`, `Wang (2006)`, and replacement Song–Ming–Qing Taihu scholarship supplied by authors. | `[ ] Pending` |
