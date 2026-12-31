# SP-17A｜Project-Level Academic Writing Style Guide (Manuscript v5 Calibration)

- **Stage:** SP-17A Addendum (calibrated in SP-17B on `sp-17b-manuscript-v5`)
- **Governing Rulings:** Research Lead Cumulative Decision Log (`D12`–`D13`, `D26`–`D40`)
- **Evaluated Baseline:** `docs/MANUSCRIPT_v4.1_EN.md` (`sp-15c-author-ready` @ `6478f0ec31eb43fd50cdae6bcc87f5081beeb554`)
- **Reproducible Exploratory Diagnostics:** `outputs/sp17b/sp17b_verified_exemplar_metrics.csv` (`scripts/sp17b/verify_exemplars_and_style.py`)

---

## 1. Exemplar Corpus Selection and Matching Rationale (`D29`)

To calibrate `Manuscript v5` toward mature, natural international water-governance prose—while honoring the supervisor team's established scholarly voice and minimizing contemporary generative-AI stylistic habits—eight accessible **full-text** articles (`EX01`–`EX08`) were selected from the SP-16A full-text cache and the project's local reference library (cross-checked against supervisor Yuting Xie's 2022 Springer monograph *Restructuring Cultural Landscapes in Metropolitan Areas*).

Six of the eight exemplars were published or accepted prior to 2022 (`2020–2021`), and three are directly authored, co-authored, or corresponding-authored (`*`) by our manuscript's supervisors/co-authors (**Yuting Xie** and **Christian Nolf**), including a 2025 sibling study funded under the exact same Zhejiang Provincial Natural Science Foundation grant (`LQ21E080016`):

| ID | Full-Text Exemplar | Journal & Year | Matching Role for Manuscript v5 |
| :--- | :--- | :--- | :--- |
| **EX01** | **Nolf, C., Xie, Y., Vannoorbeeck, F., & Chen, B.** *Delta management in evolution: A comparative review of the Yangtze River Delta and Rhine–Meuse–Scheldt Delta.* | *Asia-Pacific Journal of Regional Science* (2021; online Oct 2020; **Pre-2022**) | **Supervisor/Co-author baseline:** Long-term historical delta regime evolution and China–Netherlands comparative water management prose. |
| **EX02** | **Wang, Y.-W., Pendlebury, J., & Nolf, C.** *The water heritage of China: The polders of Tai Lake Basin as continuing landscape.* | *Planning Perspectives* (2023; online Nov 2022) | **Co-author Taihu polder baseline:** Historical narrative of Taihu *tangpu*, Ming–Qing *jing-bang* micro-polders, 1950s joint polders, and urban polder decline. |
| **EX03** | **Hong, Q., Zhang, H., Chen, B., Nijhuis, S., & Xie, Y.\*** *Where to go green and who benefits? Coordinated green infrastructure planning for cross-regional flood risk management.* | *International Journal of Disaster Risk Reduction*, 130, 105856 (2025; Grant `LQ21E080016`) | **Supervisor-guided (`Yuting Xie*`) empirical baseline:** Multi-jurisdictional YRD flood-risk framing, quantitative prose density, and calm forward-looking Limitations (`§4.3`). |
| **EX04** | **Wilder, M. O., Varady, R. G., Gerlak, A. K., Mumme, S. P., Flessa, K. W., Zuniga-Teran, A. A., Scott, C. A., Pineda Pablos, N., & Megdal, S. B.** *Hydrodiplomacy and adaptive governance at the U.S.–Mexico border: 75 years of tradition and innovation in transboundary water management.* | *Environmental Science & Policy*, 112, 189–202 (2020; **Pre-2022**) | **Target-journal (*ESP*) pure documentary/historical exemplar:** 75-year institutional reconstruction (zero interviews) showing confident non-defensive historical prose. |
| **EX05** | **Urfels, A., McDonald, A. J., Krupnik, T. J., & van Oel, P. R.** *Drivers of groundwater utilization in water-limited rice production systems in Nepal.* | *Water International*, 45(1), 39–59 (2020; **Pre-2022**) | **Target-journal (*WI*) pump-irrigation exemplar:** Clean integration of quantitative pump/energy metrics with institutional bottlenecks and action-oriented Discussion pathways. |
| **EX06** | **Liefferink, D., Graversgaard, M., Ørsted Nielsen, H., Boezeman, D., Crabbé, A., Wiering, M., & Kaufmann, M.** *How Hercules cleans up the Augean stables: Differentiated implementation of the EU Water Framework Directive.* | *Water Policy*, 23(4), 1000–1016 (2021; **Pre-2022**) | **Target-journal (*WP*) comparative matrix exemplar:** Demonstrates clean division of labor between compact comparative institutional tables and analytical prose. |
| **EX07** | **Lam, W.-F., Tang, C.-P., & Tang, S.-K.** *Bureaucratising co-production: Institutional adaptation of irrigation associations in Taiwan.* | *Water Alternatives*, 14(2), 435–452 (2021; **Pre-2022**) | **East Asian historical-institutional exemplar:** Multi-era evolution of farmer–state hydraulic organizations under rapid urbanization without binary oversimplification. |
| **EX08** | **Wang, R. Y., Chen, T., & Wang, O. B.** *Institutional bricolage in irrigation governance in rural northwest China: Diversity, legitimacy, and persistence.* | *Water Alternatives*, 14(2), 350–370 (2021; **Pre-2022**) | **Chinese local water-governance exemplar:** Translates Chinese county/township/village water institutions into natural international English with minimal pinyin clutter. |

---

## 2. Empirical Diagnosis: Structural & Stylistic Gaps Between `Manuscript v4.1` and Published Exemplars

Full-text diagnostic extraction (`outputs/sp17b/sp17b_verified_exemplar_metrics.csv`, dynamically computed by `scripts/sp17b/verify_exemplars_and_style.py` across JATS XML clean prose for `EX04`–`EX05` and exploratory publisher-PDF extraction for `EX01`–`EX03`, `EX06`–`EX08`) reveals why `Manuscript v4.1` triggered repeated author feedback regarding heavy parentheses, em-dashes, defensive disclaimers, and list-like density. Per `D38` and `D39`, because publisher PDF extractions unavoidably retain minor embedded captions or table strings alongside prose, these figures serve **strictly as exploratory diagnostic locators rather than formal stylistic evaluation thresholds**:

| Exploratory Diagnostic Metric *(Locators only, NOT rigid evaluation thresholds per `D34`/`D38`/`D39`)* | 8-Exemplar Range (`EX01`–`EX08`) | 8-Exemplar Median | `Manuscript v4.1` (Frozen) | Exploratory Ratio |
| :--- | :---: | :---: | :---: | :---: |
| **Mean sentence length (words/sentence)** | 25.4 – 38.3 *(JATS XML / clean PDFs: 25.4–29.5)* | **27.3** | **46.3** | **1.7× longer** |
| **Share of long sentences (>35 words)** | 18.1% – 35.5% | **22.1%** | **59.7%** | **2.7× higher** |
| **Total parentheses per 1,000 words** | 9.8 – 28.8 | **16.7** | **41.9** | **2.5× denser** |
| **Heavy parentheses (≥10 words inside `(...)`) per 1,000 words** | 0.22 – 1.60 *(almost all multi-ref citations)* | **1.17** | **7.13** | **6.1× denser** |
| **Em-dashes (`—`) per 1,000 words** | 0.44 – 5.91 *(Nolf/Xie 2021: 1.17)* | **2.09** | **6.46** | **3.1× denser** |
| **`"rather than"` contrastive constructions per 1,000 words** | 0.00 – 0.50 *(Nolf/Xie 2021: 0.00; Wang/Nolf 2023: 0.00)* | **0.16** | **2.34** *(21× in prose)* | **14.6× denser** |
| **Negative-caveat markers (`does not / cannot / unverified / unobserved / standalone`) per 1,000 words** | 0.00 – 1.57 | **0.48** | **1.78** *(plus dense table caveat columns)* | **3.7× denser** |

Six concrete writing pathologies explain these disparities:

1. **Parenthetical Data & Provenance Stuffing (`B070`, `B087`, `B092`, `B096`, `B108`, `B110`):** `v4.1` packs dual currency units `(1,173.34 wan CNY)`, dual decimal precisions `(13.8187 million CNY)`, spreadsheet cell counts `(8 series × 11 years = 88 cells)`, seven-clause statute strings `(§§2.3, 3.1–3.2, 4.4, 5.1–5.6, 7.2.2, 8.3–8.4)`, and multi-document discrepancy audits inside mid-sentence parentheses. In `EX01`–`EX08`, parentheses hold **citations, figure/table pointers, or brief 2–5 word glosses**—never mini-paragraphs.
2. **Anticipatory Reviewer-Rebuttal Framing (`"not X / rather than Y / does not prove Z"`, `B019`, `B085`, `B088`, `B118`–`B125`):** Because earlier workflow stages enforced strict non-inference rules, `v4.1` repeatedly states what its data *cannot* do inside Abstract, Methods, Results, Discussion tables, and Figure Captions. Published exemplars state **what the evidence shows** using precise verbs (`coexisted with`, `operated under`, `shifted`, `allocated`) and address non-measured outcomes once in Methods or Limitations.
3. **Figure–Table–Prose Triple Duplication (`B062`, `B071`, `B074`, `B082`, `B105`):** In `§4.1`, `§4.3`, and `§4.4`, identical numbers appear inside a multi-panel figure, a dense text table, a 120-word figure caption, and main-text prose. In `EX05` (Urfels et al., 2020) and `EX06` (Liefferink et al., 2021), tables/figures store exhaustive values while prose interprets **patterns, contrasts, and mechanisms** using only 1–2 anchor numbers.
4. **Enumerative Scaffold Inflation (`B014`, `B031`, `B040`, `B044`, `B135`):** Stacking `"four-tier architecture"`, `"one WM and five WG dimensions"`, `"three complementary analytical dimensions"`, `"three-tier spatial hierarchy"`, `"four evidentiary tiers"`, `"four coding conventions"`, and `"- RQ1 / In response to RQ1"` makes the paper read like a technical specification rather than scholarly narrative.
5. **Artificial Coinages & Audit Labels (`B084`, `B113`, `B118`, `B123`):** Labels such as `"Count-versus-Capacity Gap"`, `"Returning to the System Scale"`, `"Conditional Governance Options"`, and `"Bounded Functional Mirror"` sound mechanical or overly defensive compared with plain domain English.
6. **Mechanical Pinyin Overloading (`B079`, `B081`, `B088`, `B098`, `B106`, `B110`, `B129`):** Including full-clause pinyin (`tizhi xiafang gei gongshe jingying guanli`, `pailao zuoye chengben yi lianwei jisuan`) or ordinary nouns (`difangzhi`, `wan`, `quanwen tuijian`) clutters sentences without adding institutional precision for international readers.

---

## 3. Section-by-Section Rhetorical Guide and Generalizable Sentence Patterns (`D30`)

*Note: All patterns below abstract general academic discourse structures observed across `EX01`–`EX08`. Never copy unique phrasing, empirical claims, or citations from exemplar texts.*

### 3.1 Abstract (~180–200 words; single paragraph or clean 2-part flow; `D07`)
- **Rhetorical Sequence:**
  1. *Context & Core Problem (1–2 sentences):* Why managing lowland deltaic polders requires coordinating hydraulic infrastructure (`WM`) with multi-level institutional arrangements (`WG`), and what remains unclear beneath macro-historical delta periodizations.
  2. *Approach & Scope (1 sentence):* Combining long-term historical synthesis of China's Taihu Basin with county/township archival records of late-twentieth-century joint polders and contemporary governance documents.
  3. *Substantive Empirical Findings (2–3 sentences):* State the central argument directly—long-term coexistence of upper-tier hydraulic organization and grassroots water management alongside directional historical shifts—supported by how physical consolidation reshaped inter-tier coordination and how dispatch, financing, registration, accounting, and routine maintenance diverged across tasks and local jurisdictions.
  4. *Broader Implications (1 sentence):* How contemporary multi-objective polder governance informs cross-scale coordination, lifecycle maintenance, and water–land integration under IWRM.
- **Rules:** Zero em-dashes; zero `"one WM and five WG"` enumeration; zero document-code or future-contract lists; zero `"rather than standalone proof"` disclaimers.

### 3.2 Introduction (`§1`; ~1,000–1,150 words; 5–6 cohesive paragraphs; `D01`–`D03`, `D09`)
- **Rhetorical Sequence (modeled on `EX01`, `EX03`, `EX04`, `EX07`):**
  1. *Opening Hook & Conceptual Anchor:* Urbanization and flood-water quality pressures in lowland deltas → functional definition of Taihu Basin polders → interdependence of operational `water management (WM)` and institutional `water governance (WG)` within `Integrated Water Resources Management (IWRM)`.
  2. *Macro-Delta Evolution & Historical Scholarship:* Constructively synthesize comparative delta periodizations (`Nolf et al., 2021`; `Wang et al., 2023`) alongside Taihu historical water-conservancy studies (`Miao, 1982`; `Wang, 2013`; `Zhang, 2012`; `Zhang & Wu, 2012`), noting how macro trends toward consolidation or decentralization coexist with multi-tier divisions of labor.
  3. *Regional Hydrological Transformation & Contemporary Governance:* Summarize the basin-wide structural shift from scattered agricultural enclosures to consolidated urban polders (`Gao & Lu, 2004`; `Liu & Cai, 2023`—qualitative trend and external river pressure only, saving detailed tables for `§4.1`) and how open-river `River Chief System (RCS)` coordination interacts with enclosed-polder engineering management (`Ren, 2015`; `Wang et al., 2021`; `Cui & Sun, 2022`).
  4. *Analytical Problem (Institutional Fit & Multi-Attribute Governance):* Engage `Young (2002)`, `Ekstrom & Young (2009)`, `Ostrom (2010)`, and `Moss (2012)` (paraphrased, without unverified quotes) to explain why hydraulic rescaling reshapes administrative interfaces and why single institutional proxies (such as accounting units or asset titles) cannot capture overall governance centralization or decentralization.
  5. *Research Questions & Contribution (Natural Prose):* Pose the two core questions (historical WM–WG transformation across representative polders; contemporary multi-functional coordination and IWRM implications) in smooth prose (`1225` benchmark granularity) and state the study's empirical and conceptual contribution in 2–3 direct sentences.
- **Generalizable Patterns:**
  - *Constructive prior-work positioning:* `"Comparative studies at the delta scale have traced broad transitions from ... to ... [Citations]. Less understood, however, is how these macro-level shifts reorganized operational responsibilities, financing, and oversight within individual polders and townships."`
  - *Prose RQ framing (replacing `- RQ1:` bullets):* `"To address these gaps, this study examines two interrelated questions. First, how have changes in hydraulic scale and water management functions been associated with governance arrangements across institutional levels during the historical transformation of Taihu Basin polders, and what patterns and variations characterize representative cases? Second, how do contemporary multi-functional polders organize responsibilities and coordination across governance levels, and what implications follow for IWRM?"`

### 3.3 Study Area, Data Sources, and Analytical Framework (`§2`; ~1,000–1,150 words; `D06`, `D08`, `D09`)
- **Rhetorical Sequence (modeled on `EX04`, `EX05`, `EX08`):**
  - **`2.1 Study Area and Case Selection`:** Define the Taihu Basin (`36,895 km²`, nested within the broader Yangtze River Delta background; `Fig. 1`), explain why the low-lying eastern plain exemplifies intensive polderization, and introduce the purposively selected historical joint-polder cases and contemporary institutional settings via a **clean, compact Case Design Table (new `Table 1`, 4 columns, zero duplicate results or caveat columns)**.
  - **`2.2 Archival and Policy Sources`:** Describe the four documentary source families in smooth prose (county/township water and local gazetteers, basin hydrological surveys, contemporary basin/municipal statutes and plans, and district/township flood plans and O&M contracts), pointing readers to `Supplementary Table S1` for full bibliographic locators and minor internal source notes. Explain gazetteer genre characteristics positively in one sentence.
  - **`2.3 Analytical Framework and Coding Procedure`:** Explain **once** why analyzing `WM` (hydraulic scale and functional tasks) alongside five operational `WG` attributes (decision and dispatch authority, fiscal and labor mobilization, facility registration and technical oversight, cost accounting scale, and routine maintenance/execution) avoids equating any single attribute with overall centralization or decentralization. Note explicitly that these attributes are operational analytical lenses that can interact rather than exhaustive categories or a composite score. Close with a calm, transparent 2-sentence disclosure of structured WM–WG pairing (`Supplementary Tables S2–S3`), LLM-assisted extraction, and direct author verification against original pages.
- **Do / Avoid:**
  - **Avoid:** `"This study uses a four-tier architecture... rather than basin-wide statistical extrapolation or composite scoring... Documentary excerpts (34 core excerpts) were encoded into 89 entities, 52 lineage links..."`
  - **Do:** `"To examine how engineering rescaling interacted with local institutions, we pair physical water management tasks with five operational attributes of water governance across bounded polder and station records (Supplementary Tables S2–S3). Distinguishing dispatch authority, financing, facility registration, cost accounting, and routine upkeep allows us to examine whether these functions moved together or diverged across administrative tiers."`

### 3.4 Long-Term Historical Evolution (`§3`; ~1,100–1,250 words; four balanced subsections `3.1–3.4`; `D04`, `D05`, `D21`)
- **Rhetorical Sequence (modeled on `EX01`, `EX02`, `EX07`):**
  - Open with a concise framing paragraph linked to `Fig. 2`: establish the **four-phase historical trajectory**, making clear **both** the **dominant directional shift** of each era and the **enduring coexistence** of upper-tier waterway organization and grassroots polder management.
  - **`3.1` (Phase I — Early Reclamation to State-Organized *Tangpu* Systems):** Reuse validated `1120` narrative on early marshland diking, Eastern Wu *tuntian*, and Late Tang–Wuyue–Northern Song state-organized *tangpu* canals and dredging troops (*Liaoqian jun*), highlighting the dominant trend toward centralized regional hydraulic mobilization alongside early reclamation-versus-storage tensions (`1119`).
  - **`3.2` (Phase II — Micro-Polder Subdivision and Local Corvée Governance, 1127–1949):** Reuse validated `1120` narrative on large-polder fragmentation, separation of dike chiefs (*tangzhang*/*weizhang*) from grain chiefs (*liangzhang*), and manual waterwheel constraints (`1626`), highlighting the dominant shift toward decentralized landlord–tenant polder upkeep (*yeshi dianli*) alongside continued state mobilization on inter-county trunk rivers.
  - **`3.3` (Phase III — Post-1954 Joint-Polder Consolidation and Sectoral Restructuring, 1950s–2000):** Trace how the 1954 flood catalyzed state-led consolidation (*lianwei bingwei*) and mechanized pumping along locally staggered timelines (e.g., Zhoushi 1956 vs. Shengpu 1975), generating major dike-shortening gains alongside inter-provincial drainage disputes (`Zhang, 2012`; `Zhang & Wu, 2012`) and post-1985 urbanization and water-pollution pressures (`Pan et al., 2015`).
  - **`3.4` (Phase IV — Multi-Objective Urban Governance and the River Chief System, 2000s–Present):** Restore `1120 §3.4` assets on the **2007 Lake Taihu algal crisis** and the **River Chief System (RCS)** (`Ren, 2015`; `Wang et al., 2021`; `Liu et al., 2020, 2024`), showing how Party-state cross-departmental river accountability and statutory basin controls (`2011 Regulations`) emerged alongside persistent public-participation limits and the need to coordinate open-river targets with enclosed-polder gate-and-pump operations.

### 3.5 Empirical & Comparative Results (`§4`; ~2,500–2,800 words; `D10`–`D18`)
- **Core Paragraph Rule — Claim-First Architecture (`D12`):**
  Every Results paragraph must follow three clean moves:
  1. **Topic Claim (Sentence 1):** State the substantive empirical pattern, contrast, or mechanism (`"Inside Qingpu County, operational dispatch authority was stratified by hydraulic scale."`).
  2. **Selective Anchor Evidence (Sentences 2–4):** Cite only the primary figures/records needed to establish that claim, pointing to `Figs. 3–7` or `Supplementary Tables` for exhaustive breakdowns. Keep sentences predominantly in the **18–28 word** range.
  3. **Institutional Significance (Closing Sentence):** Explain what the evidence reveals about WM–WG coordination—never end a paragraph with a defensive `"does not prove"` disclaimer!
- **Encoding Document Status Through Concrete Nouns (`D18`):**
  - **Avoid:** `"Shanghai's 2024 document (+15.48% water area) and SIP's 2026 document (13.82M CNY) layer distinct realization states whose biophysical outcomes remain unobserved through 2026."`
  - **Do:** `"Shanghai's 2023–2035 municipal polder plan sets a long-term target to expand internal water surfaces by 15.5%, whereas Suzhou Industrial Park's December 2026 maintenance contract commits 13.82 million CNY over 2027–2028 to bundle eight urban-polder gate-pump stations with 23 water-environment sites."` *(The nouns `municipal plan target` and `2027–2028 maintenance contract` convey future/ex-ante status automatically without a single defensive adjective!)*

### 3.6 Discussion & Limitations (`§5`; ~1,450–1,650 words across `5.1–5.4`; `D20`–`D24`)
- **`5.1 Multi-Tiered Governance Coexistence and Task Differentiation Across Hydraulic Scales`:**
  - Synthesize how sub-county findings specify and enrich macro-delta periodizations (`Nolf et al., 2021`; `Wang et al., 2023`) and institutional-fit theory (`Young, 2002`; `Ekstrom & Young, 2009`; `Moss, 2012`).
  - Explain **how** physical polder consolidation relocates coordination onto new cross-village, cross-border, and nested hydraulic interfaces, and how open-river RCS hierarchies depend on underlying enclosed-polder operational arrangements.
- **`5.2 Implications for Integrated Water Resources Management` (Prose-driven; `Table 4` retired per `D22`):**
  - Organize around **three cohesive governance implications** in positive scholarly prose: (1) aligning dispatch authority and cross-border protocols across nested hydraulic tiers; (2) coupling capital construction grants with long-term maintenance financing and technical staffing; and (3) coordinating flood-drainage thresholds with ecological water circulation and operational transparency.
- **`5.3 Comparative Dialogue with Dutch Polder and Delta Governance` (Prose-driven; `Table 5` retired per `D23`):**
  - Integrate validated `1120` prose (*Room for the River*, spatial-planning coordination, stakeholder participation) with verified Dutch fiscal/legal mechanisms (*waterschappen* local taxes vs. national *Deltafonds*; *Omgevingswet* water-interest weighting), ensuring **every paragraph closes by returning directly to the corresponding Taihu Basin governance challenge**.
- **`5.4 Limitations and Future Research` (Supervisor `EX03 §4.3` style; `D24`):**
  - Two calm, cohesive paragraphs (no 5-bullet exclusion list): acknowledge eastern-plain gazetteer scope, the boundary between public policy texts and internal pump-dispatch/water-quality telemetry, and LLM-assisted extraction verified against primary pages, pairing each boundary directly with concrete future research directions (historical GIS polder-boundary reconstruction, cross-subregion archival comparison, and coupling institutional analysis with station SCADA telemetry).

### 3.7 Conclusions (`§6`; ~220–260 words; 2–3 crisp paragraphs; `D25`)
- **Paragraph 1:** State the **Central Argument** directly at the basin/system scale—moving beyond binary centralization-versus-decentralization alternation to highlight persistent multi-tier coexistence and shifting cross-level coordination demands under hydraulic rescaling.
- **Paragraph 2:** Synthesize the bridge from historical task differentiation (across dispatch, financing, registration, accounting, and custody) to contemporary multi-objective polder governance and IWRM in engineered deltas worldwide.
- **Zero** `In response to RQ1 / RQ2` labels, **zero** `1+5` counts, **zero** case-level arithmetic recaps, and **zero** `"conditional/bounded"` hedging adjectives.

---

## 4. Standardized Terminology, Verb Selection, and Pinyin Policy (`D09`, `D10`, `D17`, `D28`, `D32`)

### 4.1 Core Terminology Standard (Consistency Over Synonym Variation)

| Concept | Standardized English Term in `v5` | Expressions to Retire / Avoid |
| :--- | :--- | :--- |
| Spatial frame vs. study scope | **Taihu Basin** (study scope) within the **Yangtze River Delta (YRD)** (regional background) | Conflating YRD-wide totals with Taihu Basin statistics |
| Core analytical pair | **water management (WM)** and **water governance (WG)** (define once in Abstract, once in `§1`) | Repeatedly re-spelling bolded full definitions in `§2`, `§3`, and `Fig. 2` |
| Enclosed hydraulic units | **polder** (general), **micro-polder** (pre-modern subdivided unit), **joint polder** (post-1950s consolidated multi-village enclosure), **regional control zone** (*da kongzhi* / *shuilipian*) | Unexplained literal calques (`grand control envelope`, `polder compartment matrix`) |
| Station registry terms (`1999`) | **state-run (*guoying*)** (Zhoushi original term), **state-owned (*guoyou*)** (Shengpu original term), **collective (*jiti*)**, **village-run (*cunban*)** — *explain source-term distinction once in §4.3.1/caption* | Equating *guoying/guoyou* indiscriminately with operational dispatch control, or coining `"Count-versus-Capacity Gap"` / `"scissors gap"` |
| Liu & Cai (2023) Table 1 metric | **rise in peak daily-mean water level** *(faithful to `日均最高水位上涨幅度`)* | Ambiguous `"maximum daily mean water-level rise"` |
| Cross-level funding & coordination | **cost-sharing across government levels**; **intergovernmental coordination** | `"intergovernmental interface"` (`府际接口`), `"capital closure"` |
| Natural / terrain setting | **local terrain and hydrological conditions** *(or `reed-fringed water-locked island severely affected by schistosomiasis` for Sangtian)* | `"marshy, schistosomiasis-endemic island Sangtian"`, overused `"biophysical outcomes"` |
| Contemporary contracting | **contracted maintenance** / **separating administrative oversight from contracted maintenance** | `"management-versus-maintenance separation"` repeated with `(guanyang fenli)` in every section |
| River Chief System | **River Chief System (RCS)** | Typo `CRS` |

### 4.2 Preferred High-Clarity Academic Verbs (`D32`)
Prefer common, concrete, active verbs with explicit institutional or physical subjects (`EX01`–`EX08` core lexicon):
- *Describing institutional roles:* **allocated, assigned, coordinated, oversaw, supervised, financed, pooled, contracted, delegated, consolidated, integrated.**
- *Describing historical shifts & coexistence:* **coexisted with, shifted toward, expanded, fragmented into, reorganized, paired, diverged, persisted alongside, reshaped.**
- *Describing cautious empirical association (replacing defensive disclaimers):* **aligned with, coincided with, corresponded to, reflected, accompanied, operated within.**

### 4.3 Strict Pinyin Policy (`D28`)
1. **Retain italicized pinyin on first mention ONLY** when an English gloss alone loses specific Chinese hydraulic-institutional meaning: *tangpu weitian* (state-organized gridded canal-and-polder systems), *weitian* / *lianwei* (polders / joint polders), *tangzhang* / *weizhang* / *liangzhang* (dike, polder, and grain chiefs), *yeshi dianli* (landlord-funded, tenant-worked upkeep), *guoying* / *guoyou* / *jiti* (original gazetteer registration categories, explained once), and *wuding jiangpei* (five-fixed reward-and-penalty station contracting, explained once).
2. **Delete pinyin entirely** for: ordinary nouns (`local gazetteers` — drop *difangzhi*), currency units (convert to `million CNY` or `CNY` — drop *wan*), full Chinese clauses (*tizhi xiafang gei gongshe jingying guanli*, *pailao zuoye chengben yi lianwei jisuan*), general slogans/appraisals (*xiaoguo shenwei*, *chedi gaibian jiumao*, *dunliangfang*, *huaduan baogan*), and modern policy adjectives (*quanwen tuijian*, *guo jinrizi*, *shudihua*, *yigang duozhi*, *guanyang fenli*—at most gloss *shudihua* or *guanyang fenli* once if institutionally central, never repeat).

---

## 5. Anti-Defensive & Anti-Redundancy Editing Rules (`D31`)

| Defensive / Redundant Habit in `v4.1` | Positive Replacement Principle for `v5` |
| :--- | :--- |
| **False binary contrast** (`"operated through X rather than Y"` when no scholar claimed Y for that specific datum) | Delete the `"rather than Y"` tail; state `X` directly. Reserve explicit contrast **only** for genuine scholarly debates (e.g., macro binary alternation vs. multi-tier coexistence). |
| **In-paragraph non-inference disclaimers** (`"without proving causality, confirming uniform coverage, or implying zero discretion"`) | Choose an exact non-causal verb (`coexisted within`, `coincided with`, `was compatible with`). Accurate verbs carry their own epistemic boundary without needing negative footnotes. |
| **Repeated temporal/realization tags** (`"(observed through 2026)"`, `"(not observed execution)"`, `"unobserved through 2026"`) | State the document cutoff once in `§2.2`; elsewhere let concrete nouns (`the 2026 Baihe emergency plan`, `Shanghai's 2035 planning target`, `the 2027–2028 maintenance contract`) speak for themselves. |
| **Parenthetical data dumping** (`(A; B; C; D)` ≥10 words mid-sentence) | Promote essential evidence into a clean second sentence; move multi-item breakdowns to `Figs. 3–7` or `Supplementary Tables`; delete incidental arithmetic (`88 cells`, `41.25% of Year-2000 subtotal`). |
| **Caption & prose figure-reading** (re-listing all plotted numbers inside figure captions and main text) | Captions define **axes, panels, sample denominators, and primary sources**; prose highlights **1–2 anchor contrasts** and explains **why they matter**. |

---

## 6. SP-17C Independent Academic Writing Review Rubric (`Addendum §6`, `D33`, `D34`)

After `Manuscript v5` is drafted in **SP-17B** from the approved blueprint and this Style Guide, **SP-17C** will execute a single-pass independent review in a separate context window with full-text access to `EX01`–`EX08` and frozen `v4.1`.

### 6.1 Four Mandatory Audit Modules for SP-17C
1. **Module A — Reverse Exemplar Benchmarking:** Compare each drafted `v5` section against its matched exemplar benchmark (`§1` vs. `EX01/EX03`; `§2` vs. `EX04/EX05`; `§3` vs. `EX02/EX07`; `§4` vs. `EX05/EX06/EX08`; `§5–6` vs. `EX03/EX04/EX06`) on opening clarity, paragraph progression, prose–visual division of labor, and absence of workflow/report artifacts.
2. **Module B — Redundancy & Information-Hierarchy Check:** Verify zero triple-duplication across text, tables, and figure captions; confirm heavy parenthetical lists and duplicate currency/precision brackets have been resolved without orphaning any core quantitative anchor.
3. **Module C — Anti-Defensive & False-Contrast Pass:** Use sentence length, parenthetical density, em-dash count, `"rather than / not X but Y"`, and `"unverified / unobserved / standalone"` as **diagnostic locators** (never rigid pass/fail cutoffs per `D34`) to flag any residual defensive armor or simulated reviewer rebuttals.
4. **Module D — Strict Scientific Equivalence & Non-Inflation Verification (`Highest Gate`):** Cross-check every substantive claim in `v5` against `v4.1` and rulings `D01`–`D34` to verify:
   - **Zero claim inflation:** Language polishing has **not** turned historical association into proven causality (e.g., Shengpu 1971 devolution; Zhoushi *wuding* contracting), facility registration into dispatch control, or flood plans/contracts into measured flood or water-quality improvements.
   - **Zero loss of essential scientific conditions:** Key scope boundaries (selected-polder station denominators, nominal vs. metered costs, external hydrodynamic scenario framing, eastern-plain archival scope, honest AI-assisted workflow disclosure) remain accurately stated once in their proper place.
   - **100% numeric, unit, and citation fidelity:** Every number, area definition, date, and page locator matches verified primary records; zero withdrawn claims (such as Wuyue 86-year disaster causality or 1954 flood single-cause blame) have been accidentally reintroduced.

### 6.2 Required Output Format of SP-17C Review (`D34`)
Every flagged item in SP-17C must be reported in a structured 5-column table before final human polish by the Author and Supervisor:
`[Section & Paragraph ID] | [Issue Type: Style / Redundancy / Defensive / Scientific-Drift Risk] | [Drafted v5 Text] | [Recommended Calibration] | [Editorial Rationale & Scientific Equivalence Verification]`.
