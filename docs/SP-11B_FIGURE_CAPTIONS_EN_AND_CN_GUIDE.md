# Publication-Grade Figure Captions (EN) & Analytical Reading Guide (CN)

> **Associated Manuscript:** `docs/MANUSCRIPT_v1.1_EN.md`  
> **Figure Files:** `outputs/sp11b/figures/` (editable vector `.svg`, vector `.pdf`, 450 DPI `.png`)  
> **One-Page Visual QC Sheet:** `outputs/sp11b/fig_contact_sheet_all6.pdf` / `.png`  
> **Data Binding Manifest:** `outputs/sp11b/figure_data_claim_manifest.csv` & `.json`

---

## Fig. 1 — Study Area and Case Locations

### English Publication Caption
**Fig. 1. Study area hydrography and purposive empirical locations across the Taihu Basin.** (**A**) Macro-regional location of the Taihu study window within China's Yangtze River Delta (WGS84 geographic coordinates). (**B**) Taihu Basin hydrography and purposive study locations projected in UTM Zone 51N (EPSG:32651) with WGS84 degree reference ticks. Open rings denote late-twentieth-century historical core cases (Jiangping, Shengxi, and Miaojing & Genglou) and the auxiliary historical counterexample (Sangtian) plotted strictly at approximate township centroids; historical polder polygons and facility coordinates are not depicted where archival GIS boundaries are unavailable. Filled squares and triangle denote independent contemporary urbanized polder mechanism sites (2022–2028) and the municipal planning/guideline jurisdiction of Shanghai; shared sub-regional proximity does not imply direct physical boundary continuity between historical and contemporary polders. Dashed provincial boundaries are shown solely for geographic orientation and do not represent hydraulic catchment boundaries. Exact basin watershed boundary is omitted where an open-licensed authoritative vector is unavailable. GIS layers: Natural Earth 1:10m (Public Domain CC0) and OpenStreetMap Nominatim centroids and waterways (ODbL).

### 中文图表带读
- **论证职责**：落实论文 2.2 节的三层空间架构（长三角宏观背景 → 太湖水系区域定位 → 目的性抽样历史核心案例与当代机制对照点），为读者建立真实地理参照。
- **审慎制图边界**：
  - 使用 GeoPandas 与真实开源许可矢量（Natural Earth 1:10m CC0 + OpenStreetMap ODbL）投影至 UTM 51N 确保比例尺真实。
  - 历史案例（江平、胜西、周市庙泾与更楼、桑田反例）采用**空心点位表示近似乡镇质心**，严禁虚构 20 世纪圩区边界多边形或闸泵精确经纬度。
  - 明确声明**省界虚线仅作地理方位参考，不代表水力流域/水利片边界**；在缺乏开源权威流域矢量边界时诚实降级省略，不手绘伪边界。

---

## Fig. 2 — Long-Term Historical Evolution of Water Management and Governance

### English Publication Caption
**Fig. 2. Non-linear long-term co-evolution of water management (WM) and water governance (WG) in the Taihu Basin.** The dual-track diagram synthesizes physical infrastructure, drainage technology, and scale tasks (WM, upper track) alongside responsible actors, resource mobilization, rules, and coordination mechanisms (WG, lower track) across an early reclamation prelude (c. fifth century BCE–seventh century CE) and four main phases: Late Tang–Wuyue–Northern Song (Phase I), Southern Song–Yuan–Ming–Qing–Republican (Phase II), late-twentieth-century mechanized joint-polder consolidation (Phase III, core archival focus), and contemporary urban multi-objective governance (Phase IV). Double slashes (`//`) mark explicitly non-proportional chronological intervals. Top ribbons indicate the progressive shift in evidentiary granularity across phases; the red transition arrow between Phases II and III highlights the post-1954 electrification reversal of pre-modern manual-drainage constraints (cf. Qingpu's 1626 subdivision edict); and the vertical dotted break with dashed Phase IV borders denotes independent contemporary mechanism contrasts rather than continuous physical boundary trajectories from Phase III cases. No unverified governance performance curves are depicted. Sources: locally archived Qingpu (1986, 2006) and Songjiang water gazetteers, Miao (1982, 1985), Hamashima (1982), Lin (1986), Wang (2013), and Liu & Cai (2023).

### 中文图表带读
- **论证职责**：承接第 3 节长时段历史重构，直观展示太湖圩区并非在“纯集权”与“纯分权”间单向摇摆，而是呈现跨千年的“干流国家统筹 + 微观技术适配地方共治”分层协同。
- **核心读图要点**：
  - 顶部专门设置**证据颗粒度色带**（从粗略语境 → 历史综合 → 志书实录 → 高分辨率档案 → 当代实现状态对照），拒绝掩盖史料丰度差异。
  - 列间用 `//` 明确标注**非等长历史时间轴**；Phase II→III 的红色箭头标示 1954 年后机电排涝逆转 1626 年人工车戽尺度的关键技术转折。
  - 全图**不画未经证实的治理绩效高低曲线**；Phase IV 采用虚线框与点线隔离，强调其为独立机制对照而非历史原圩边界的自然延续。

---

## Fig. 3 — Regional Engineering Transformation (Non-Spliced)

### English Publication Caption
**Fig. 3. Multi-scale regional engineering transformation of Taihu Basin polder systems presented without cross-jurisdiction or cross-tier splicing.** (**A**) Basin-wide transformation between 1997 and 2020 from an external Taihu Basin Authority survey (Liu & Cai, 2023, Figs. 2–3), contrasting total polder count (-35%), enclosed area (+22%), total drainage pumping discharge (+100%), and the authors' reported urban/township polder area share (+42 percentage points, from 40% to 82%; count share 52.3% in 2020). Aggregate 1997–2020 change spans pre- and post-2011 periods and does not evaluate the enforcement effectiveness of the 2011 *Regulations on the Administration of the Taihu Basin*. (**B**) Same-jurisdiction historical consolidation profiles on a logarithmic vertical axis separated by hard vertical dashed dividers: seven Jiangsu–Zhejiang–Shanghai boundary counties/cities (Gao & Lu, 2004, pp. 204–205), Qingpu County (1986 & 2006 gazetteers), Songjiang County (lower bound >1,000 to 135; ca. 1991–1992 gazetteer, p. 4), and Zhoushi Town (127 to 9 in 1956; Tang & Chen, 2002, p. 151). (**C**) Shanghai municipal nested polders across water-control zones (*shuilipian*), contrasting existing inventory (302 polders, 1,431.4 km², solid bars) against non-realized 2035 targets (270 polders, hatched bars; Shanghai Municipal Water Authority, 2024, Table 3.1-2), alongside the planned municipal shift toward increased internal water-surface area (+15.5%) and slightly reduced pumping capacity (-2.0%). The callout explicitly notes that municipal nested counts (302) are distinct from and non-comparable with Liu & Cai's (2023, p. 20) 48 Shanghai units (5,353 km²). External hydrodynamic water-level simulations (Liu & Cai, 2023, Table 1) are isolated in Supplementary Fig. S1.

### 中文图表带读
- **论证职责**：服务第 4.1 节，把微观个案放入全流域及县镇工程演变坐标系，同时用硬分面与视觉规范严格杜绝“口径拼接”。
- **关键校准体现**：
  - Panel A 明确标注 `40%→82%` 为原作者报告的**城镇型圩区面积占比**（非数量占比），并把刘克强、蔡文婷（2023）表 1 的外部水动力模拟结果剥离至补充材料 **Fig. S1**，既保持正文图清爽，又杜绝将外部模拟混同为本文实测。
  - Panel B 用垂直虚线硬隔断七县市、青浦、松江（保留 `>1,000` 下界限定）与周市四个同口径辖区序列，绝不拉线拼接。
  - Panel C 用斜线填充严格区分上海 2035 年**未实现规划目标**与现状，并在图内框注说明上海 302 嵌套圩与流域调查 48 座（5,353 km²）属不同统计口径，不可直接比较。

---

## Fig. 4 — Jiangping Polder Event-Level WM–WG Reconstruction (1999–2000)

### English Publication Caption
**Fig. 4. Event-level WM–WG reconstruction and village-scale sluice siting for Jiangping Polder, Zhaotun Town, Qingpu (1999–2000).** (**A**) Dual-track reconstruction across the same physical polder unit tracking four chronological stages: pre-2000 baseline (6 villages, 746.93 ha; 3 partially diked, 3 undefended; pre-2000 inter-village governance unrecorded), the June–July 1999 acute Meiyu flood shock (686.6 mm Meiyu rainfall; Zhaotun peak 3.93 m; ~2.0M CNY reported direct loss), 1999–2000 consolidation design (180.2 mm / 24 h design storm conditional on 0.5 m pre-drawdown) and three-tier main project financing (7.446M CNY: 50% municipal / 30% county / 20% town), and end-2000 completion paired with formation of the six-village polder management committee. The concurrent 7.1 km Qingkun Regional Boundary Dike (60,000 m³ earthwork; 14.87 ha occupied; >0.80M CNY separate funding) is isolated in the dashed upper band and excluded from Jiangping's main budget. A vertical red dotted stop-line marks the post-2000 archival evidence boundary (the print-only 2001–2020 gazetteer is unavailable digitally); unrecorded post-2000 operations represent an archival boundary rather than low institutional fit. (**B**) Schematic village-level distribution of 4 m single sluices across the six beneficiary villages (no geographic coordinates implied), contrasting pre-2000 sluices (1988–1994; total = 4) against newly constructed 2000 sluices (total = 8), highlighting expansion into previously undefended Nanshan (3) and Caijia (2) while explicitly marking Jiangjia as unlisted in Table 5-3-2. Source: *Qingpu Water Conservancy Gazetteer* (2006, pp. 166, 182–183, 190–191 [Tables 5-3-2 & 5-3-3], 231).

### 中文图表带读
- **论证职责**：呈现全研究最高分辨率的“同一对象事件级 WM–WG 双轨追踪”（第 4.2.1 节），回应“洪灾冲击—工程联并—跨级筹资—跨村建制”如何同步发生，以及档案证据精确止步于何处。
- **审慎细节**：
  - 顶部虚线独立框严格分离**青昆边界大控制大堤（7.1 km、>80万元）**与江平主体工程（744.6万元），不混账。
  - 右侧红色点线与斜线区明确标出**2000年末证据停止线**，说明 2001+ 运行日志与费用分摊底账因新志线下未公开而缺失，绝不等同于“低适配”。
  - Panel B 采用**示意柱状分布**而非虚构闸位坐标，直呈 8 座新 4 米单闸扩布至南山（3）、蔡家（2）两个原无设防村，并诚实标出**江家村在续表 5-3-2 中未列新闸**。

---

## Fig. 5 — Cross-Case Institutional and Quantitative Profiles

### English Publication Caption
**Fig. 5. Cross-case quantitative profiles of construction financing, 1999 facility registry ownership, and dual-scale cost accounting.** (**A**) Contrasting non-longitudinal construction capital configurations comparing Shengxi North's 1976 nested 5,000-*mu* campaign (356,600 CNY arithmetically closed across four tiers plus 214,000 labor units [*gong*, verbatim *yonggong 21.4 wan ge*]) against Jiangping's 2000 main consolidation project (7.446M CNY across three public fiscal tiers; Qingkun dike excluded). Because the two cases differ across jurisdiction, scale, and era, no transition arrow is drawn, and closed capital assembly verifies mobilization only rather than construction efficiency. (**B**) Cross-town ownership structure in 1999 filtered strictly to active drainage-capable fixed pumping stations (drainage-only and dual drainage–irrigation; excluding retired and pure-irrigation units), showing exact numerators and denominators across Miaojing (8/8 state-owned), Genglou (6/7 state-owned), and Shengxi (1/5 state-owned, 4/5 collective-owned). Static ownership registries do not verify actual operational dispatch authority or prove polycentric decision-making. (**C**) Zhoushi's 1989–1999 dual-scale nominal unit cost panel (left; nominal, non-deflated CNY/*mu*) contrasting single-station irrigation water-fee costs against joint-polder drainage operating costs, paired with a separate subplot for reported station irrigated area (right; *mu*, kept strictly separate from monetary units). Shaded 1996–1999 interval highlights identical nominal irrigation unit costs at both stations (unverified hypothesis) alongside Miaojing's abrupt 1995→1996 irrigated-area drop (1,259→607 *mu*, competing explanations indeterminate). Sources: *Shengpu Town Gazetteer* (V01: B38, B42, B71–B78), *Qingpu Water Conservancy Gazetteer* (2006, p. 183), and *Zhoushi Town Gazetteer* (Tang & Chen, 2002, pp. 149–151).

### 中文图表带读
- **论证职责**：整合第 4.2.2 与 4.2.3 节三组硬核跨案例量化实证：建设筹资结构对照（A）、1999 同口径排涝站产权格局（B）及周市 11 年双尺度名义成本面板（C）。
- **防误读设计**：
  - Panel A 严格不画年代演变箭头，并原汁原味保留胜西 `214,000 gong`（用工 21.4 万个）原始计量单位。
  - Panel B 标出真实分子分母与 `n` 值，副标题直示产权登记不等于调度权。
  - Panel C 将 `元/亩`（名义未平减）与 `亩`（灌面）拆分至左右独立坐标轴，绝不混并混合量纲，并标注 1996–1999 名义灌溉成本重合与庙泾灌面骤降均属未验证假说/多因待定。

---

## Fig. 6 — Cross-Case WM–WG Correspondence and Contemporary Mechanisms

### English Publication Caption
**Fig. 6. Consolidated cross-case WM–WG correspondence and independent contemporary governance mechanisms across three analytical dimensions.** (**A**) Semantically consolidated bipartite pairings (topology verified via NetworkX; complete 55-row alignment matrix retained in Supplementary Table S3) linking physical WM units/tasks to WG institutional arrangements across the late-twentieth-century core cases (1956–2000), evaluated independently across **1. Structural correspondence**, **2. Actual operational practice**, and **3. Outcome representation** without composite scoring. Solid bidirectional arrows denote explicit same-unit structural evidence; dashed arrows denote upper-tier (township/county) bounded-scope rules without station-level execution logs. (**B**) Independent contemporary urbanized polder mechanisms (2011–2028) segregated below the dashed horizontal break to prevent inferring physical boundary continuity from historical cases, stratified strictly by **institutional realization state** (statutory baseline, reported action, prescribed rule, ex-ante plan/budget, and signed future contract). Glyph encoding explicitly distinguishes directly evidenced structural/statutory records (filled circles), partial-scope or proxy records (amber diamonds, e.g., Wujiang Yunxi post-typhoon consultation ≠ gate dispatch), negative counterexamples or documented deficits (terracotta triangles: Sangtian 1960s, Zhoushi 1999 flood breach, Qingpu 2000 O&M deficit), and unrecorded/unavailable evidence boundaries (hollow dashed circles, explicitly never representing low institutional fit or zero empirical effect).

### 中文图表带读
- **论证职责**：全篇最核心的综合分析图（对应 4.3 与 4.4 节），不是简单的“证据数量柱状图”，而是真正把工程任务（WM）与制度安排（WG）的配对拓扑，映射到**结构对应 / 实际运行 / 结果表征**三维证据剖面。
- **核心设计亮点**：
  - Panel A 通过语义归并将 55 条原始对齐记录精炼为 5 组清晰配对（完整 55 行底表附于 Supplementary Table S3，且通过 NetworkX 验证严格二分图拓扑），避免信息过载。
  - 中央绿色虚线强隔断历史核心案例（A）与当代城市圩区对照层（B），Panel B 按法定基线、已报告行动、既定规范、规划预算、已签未履约合同五个**制度实现状态**分层呈现。
  - 底部图例与空心虚线圆明确区分**证据缺载（Unrecorded / unavailable）**与**负向反例/短板（红色三角）**，杜绝读者将“无记录”误读为“低适配”或“零效果”。

---

## Supplementary Fig. S1 — External Hydrodynamic Model Water-Level Impact

### English Publication Caption
**Fig. S1. External hydrodynamic simulation of peripheral river and Lake Taihu peak water-level increases associated with 1997–2020 polder expansion (reproduced from Liu & Cai, 2023, Table 1).** Horizontal bars rank all nine reported hydrological stations in descending order of simulated daily peak water-level rise (cm), color-coded by Taihu Basin hydrological sub-region. This figure reproduces external published hydrodynamic modeling to contextualize basin-scale drainage externalities discussed in Section 4.1; it does not represent independent hydrological monitoring or causal governance evaluation conducted by this study.

### 中文图表带读
- **论证职责**：独立展示刘克强、蔡文婷（2023）表 1 的 9 站外部水动力模型模拟水位抬升（+4 cm 至 +35 cm），按研究负责人建议移入补充材料，既为正文 4.1 节的排涝外部性讨论提供精准视觉依据，又彻底避免与本文独立实证混淆。
