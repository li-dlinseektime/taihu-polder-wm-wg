# -*- coding: utf-8 -*-
"""SP-11C figure embedding registry: anchor blocks, verbatim SP-11C EN captions, faithful ZH captions, and concise terminology glosses."""

FIGURES = [
    {
        "id": "fig1",
        "label_en": "Fig. 1",
        "label_zh": "图 1",
        "title_zh": "太湖流域研究区水系与目的性实证案例区位图",
        "anchor_after_block": 30,
        "png_rel_from_repo": "outputs/sp11c/figures/fig1_study_area.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig1_study_area.png",
        "caption_en": (
            "**Fig. 1. Study area hydrography and purposive empirical locations across the Taihu Basin.** "
            "(**A**) Macro-regional location of the Taihu study window within China's Yangtze River Delta (WGS84 geographic coordinates). "
            "(**B**) Taihu Basin hydrography and purposive study locations projected in UTM Zone 51N (EPSG:32651) with WGS84 degree reference ticks. "
            "Open rings mark late-twentieth-century historical core cases (Jiangping, Shengxi, and Miaojing & Genglou) and the auxiliary historical counterexample (Sangtian) positioned at approximate township centroids; historical polder polygons and facility coordinates are not depicted where archival GIS footprints are unavailable. "
            "Filled squares and triangle mark independent contemporary urbanized polder sites (2022–2028) and the Shanghai municipal jurisdiction; shared regional proximity does not imply continuous physical polder boundaries between historical and contemporary cases. "
            "Dashed provincial borders serve for geographic orientation only and do not represent hydraulic catchment boundaries. An exact basin watershed polygon is omitted where an open-licensed authoritative vector is unavailable. "
            "GIS sources: Natural Earth 1:10m (Public Domain CC0) and OpenStreetMap Nominatim centroids and waterways (ODbL)."
        ),
        "caption_zh": (
            "**图 1. 太湖流域研究区水系与目的性实证案例分布。**"
            "（**A**）太湖研究窗口在中国长江三角洲中的宏观区位（WGS84 地理坐标系）。"
            "（**B**）采用 UTM 51N 投影（EPSG:32651，附 WGS84 经纬度参考刻度）绘制的太湖流域水系与目的性研究点位。"
            "空心圆环标示20世纪中后期历史核心案例（江平、胜西、庙泾与更楼）及辅助历史反例（桑田），均定位于近似乡镇质心；在缺乏档案 GIS 足迹的情况下，未绘制历史圩区多边形与设施精确坐标。"
            "实心方块与三角形标示独立的当代城市化圩区点位（2022—2028年）及上海市级辖区；地理邻近并不意味着历史案例与当代案例之间存在连续的物理圩区边界。"
            "虚线省界仅作地理方位参照，不代表水力流域分水界。在缺乏开放许可权威矢量数据的情况下，省略精确流域边界多边形。"
            "GIS 数据来源：Natural Earth 1:10m（公有领域 CC0）与 OpenStreetMap Nominatim 质心及水系数据（ODbL）。"
        ),
        "terms_zh": (
            "图件术语说明：**Township centroid**（乡镇质心，近似点位而非精确圩堤范围）；"
            "**EPSG:32651 / WGS84**（UTM 第51带平面投影 / 世界大地坐标系经纬度）；"
            "**Auxiliary counterexample**（辅助反例，指桑田圩）；"
            "**Independent contemporary contrast**（独立当代机制对照，不预设物理延续性）。"
        ),
    },
    {
        "id": "fig2",
        "label_en": "Fig. 2",
        "label_zh": "图 2",
        "title_zh": "太湖流域水管理（WM）与水治理（WG）的非线性的长时段协同演变图",
        "anchor_after_block": 51,
        "png_rel_from_repo": "outputs/sp11c/figures/fig2_historical_evolution.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig2_historical_evolution.png",
        "caption_en": (
            "**Fig. 2. Non-linear long-term co-evolution of water management (WM) and water governance (WG) in the Taihu Basin.** "
            "The dual-track diagram synthesizes hydraulic scale and tasks (WM) alongside actors, resource mobilization, rules, and coordination (WG) across a preliminary reclamation prelude (fifth century BCE–seventh century CE) and four calibrated phases: "
            "Phase I (c. eighth–early twelfth centuries CE, Late Tang–Wuyue–Northern Song to 1127, enclosing the 1119 Mao Lake reclamation), "
            "Phase II (1127–1949, Southern Song–Yuan–Ming–Qing–Republican, culminating in Qingpu's early 1950s baseline of 2,195 small polders), "
            "Phase III (1950s–2000, mechanized joint-polder consolidation—empirical core), and Phase IV (2000s–present, contemporary urban multi-objective mechanisms). "
            "Double slashes (`//`) mark non-proportional chronological intervals. Top ribbons display shifts in archival granularity; "
            "the middle schematic band illustrates conceptual shifts in polder-scale engineering morphology (explicitly schematic and non-GIS); "
            "the red transition arrow highlights post-1954 rural electrification inverting manual-drainage constraints; "
            "and dashed borders in Phase IV separate independent contemporary contrasts from Phase III physical lineages. No unverified governance performance curves are depicted."
        ),
        "caption_zh": (
            "**图 2. 太湖流域水管理（WM）与水治理（WG）的非线性长时段协同演变。**"
            "该双轨示意图在早期垦殖前史（公元前5世纪—公元7世纪）与四个经校准的历史阶段上，同步综合水力尺度与工程任务（WM）以及行动主体、资源动员、规则与协调机制（WG）："
            "第一阶段（约公元8世纪—12世纪初，晚唐—吴越—北宋至1127年，涵盖1119年围裹华亭泖湖）；"
            "第二阶段（1127—1949年，南宋—元—明—清—民国，延续至20世纪50年代初青浦2,195座小圩基线）；"
            "第三阶段（20世纪50年代—2000年，机电联圩整合——本文核心实证段）；以及第四阶段（2000年代至今，当代城市多目标机制）。"
            "双斜杠（`//`）标示非等比例时间间隔。顶部色带显示档案颗粒度变化；中部示意带以概念图形展现圩区尺度的工程形态演变（明确为概念示意而非 GIS 足迹）；"
            "红色转折箭头突出1954年后农村电气化对人力排涝约束的逆转；第四阶段的虚线边框将独立的当代机制对照同第三阶段的物理谱系区隔开来。图中未绘制任何未经核验的治理绩效曲线。"
        ),
        "terms_zh": (
            "图件术语说明：**Archival granularity**（档案颗粒度，即不同时代史料详略程度）；"
            "**Tangpu weitian**（塘浦圩田，干河大网格圩田）；**Bangjing xiaowei**（浜泾小圩，河浜切割的细分小圩）；"
            "**Yeshi dianli**（业食佃力，地主出资/供粮、佃户出力）；**Non-proportional interval (`//`)**（非等比例时间轴断点）。"
        ),
    },
    {
        "id": "fig3",
        "label_en": "Fig. 3",
        "label_zh": "图 3",
        "title_zh": "太湖流域圩区系统的多尺度区域工程变迁（非跨口径拼接）",
        "anchor_after_block": 68,
        "png_rel_from_repo": "outputs/sp11c/figures/fig3_regional_transformation.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig3_regional_transformation.png",
        "caption_en": (
            "**Fig. 3. Multi-scale regional engineering transformation of Taihu Basin polder systems presented without cross-jurisdiction or cross-tier splicing.** "
            "(**A**) Basin-wide change between 1997 and 2020 from an external survey (Liu & Cai, 2023, Figs. 2–3), showing total polder count (-35%), enclosed area (+22%), total drainage discharge (+100%), and the authors' reported urban/township polder area share (+42 percentage points, from 40% to 82%; count share 52.3% in 2020). Aggregate 1997–2020 totals span pre- and post-2011 eras and do not evaluate enforcement of the 2011 *Regulations on the Administration of the Taihu Basin*. "
            "(**B**) Same-jurisdiction historical consolidation on a logarithmic scale (formatted in clean integers) separated by vertical dashed dividers: seven boundary counties/cities (Gao & Lu, 2004, pp. 204–205), Qingpu County (early 1950s to end-2000), Songjiang County (pre-1960s lower bound `>1,000` visually encoded with a dashed hatched cap and upward arrow to distinguish a floor value from exact counts), and Zhoushi Town (127 to 9 in 1956). "
            "(**C**) Shanghai municipal nested polders across water-control zones, contrasting existing counts (302 polders, 1,431.4 km², solid) against ex-ante 2035 targets (270 polders, hatched; Shanghai Municipal Water Authority, 2024, Table 3.1-2), explicitly distinguished from Liu & Cai's (2023, p. 20) 48 Shanghai units (5,353 km²). External hydrodynamic model simulations are presented separately in Supplementary Fig. S1."
        ),
        "caption_zh": (
            "**图 3. 不跨辖区与不跨层级拼接呈现的太湖流域圩区多尺度区域工程变迁。**"
            "（**A**）源自外部调查（Liu & Cai, 2023, Figs. 2–3）的1997至2020年全流域变化，展示圩区总数（-35%）、围合面积（+22%）、排涝总流量（+100%）以及原作者报告的城镇型圩区面积占比（+42个百分点，由40%升至82%；2020年数量占比为52.3%）。1997—2020年汇总总量横跨2011年前后时期，不用于评估2011年《太湖流域管理条例》的执行成效。"
            "（**B**）以整数刻度对数坐标呈现、并以竖向虚线分隔的同辖区历史联圩整合：七边界县市（Gao & Lu, 2004, pp. 204–205）、青浦县（20世纪50年代初至2000年底）、松江县（20世纪60年代前下界值 `>1,000` 以虚线斜纹顶帽及向上箭头标示，以区别于精确计数）以及周市镇（1956年由127座减至9座）。"
            "（**C**）按水利片分列的上海市嵌套圩区，对比现状数量（302座，1,431.4 km²，实心柱）与2035年事前规划目标（270座，斜纹柱；上海市水务局，2024，表 3.1-2），并与 Liu & Cai（2023, p. 20）所载上海48座单元（5,353 km²）明确区分。外部水动力模型模拟单独呈现于补充图 S1。"
        ),
        "terms_zh": (
            "图件术语说明：**Enclosed area**（围合面积/控制面积）；**Drainage discharge**（排涝流量，m³/s）；"
            "**Logarithmic scale**（对数纵轴，便于同图比较10至10,000+量级的圩区数）；"
            "**Lower bound / floor (`>1,000`)**（下界估计，非精确计数）；**Water-control zone (*shuilipian*)**（水利片，如青松片、淀北片等）；"
            "**Ex-ante 2035 target**（事前规划目标）。"
        ),
    },
    {
        "id": "fig4",
        "label_en": "Fig. 4",
        "label_zh": "图 4",
        "title_zh": "青浦赵屯江平联圩事件级 WM–WG 重建与村庄水闸布设图（1999—2000年）",
        "anchor_after_block": 80,
        "png_rel_from_repo": "outputs/sp11c/figures/fig4_jiangping_event.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig4_jiangping_event.png",
        "caption_en": (
            "**Fig. 4. Event-level WM–WG reconstruction and village-scale sluice siting for Jiangping Polder, Zhaotun Town, Qingpu (1999–2000).** "
            "(**A**) Same-unit reconstruction separating pre-project context (pre-1999 partial diking across three villages alongside the gazetteer's end-1999 controlled/arable/water area profile, linked by dashed context arrows rather than ordered chronologically ahead of the flood), "
            "the June–July 1999 acute Meiyu flood shock, 1999–2000 consolidation design (explicitly noting the 180.2 mm / 24 h storm with 0.5 m pre-drawdown as an engineering design condition) and three-tier main project financing (7.446M CNY: 50% municipal / 30% county / 20% town), "
            "and end-2000 completion paired with formation of the six-village polder management committee. "
            "The concurrent 7.1 km Qingkun Regional Boundary Dike (60,000 m³ earthwork, 14.87 ha occupied land, >0.80M CNY) is isolated in the upper dashed band and excluded from Jiangping's main budget. "
            "A vertical dotted line marks the post-2000 archival boundary (print-only 2001–2020 gazetteer unavailable digitally). "
            "(**B**) Schematic village distribution of 4 m single sluices across the six beneficiary villages (no geographic coordinates implied), contrasting pre-2000 sluices (total = 4) against new 2000 sluices (total = 8). "
            "Previously undefended Jiangjia Village is displayed as a dashed \"Not listed in Table 5-3-2\" placeholder rather than an unconditional zero count. "
            "Source: *Qingpu Water Conservancy Gazetteer* (2006, pp. 166, 182–183, 190–191, 231)."
        ),
        "caption_zh": (
            "**图 4. 青浦赵屯镇江平联圩事件级 WM–WG 重建与村庄尺度水闸布设（1999—2000年）。**"
            "（**A**）同一圩区单元的重建图，清晰区隔工程前背景（1999年前三村局部围护及志书所载1999年底控制/耕地/水面面积概况，以虚线背景箭头相连而非按时间先后排于洪灾之前）、"
            "1999年6—7月极端梅雨洪灾冲击、1999—2000年联圩设计（明确标注0.5 m 预降水位下24小时排干180.2 mm 暴雨属于工程设计条件）与主体工程三级筹资（744.6万元：市级50% / 县级30% / 镇级20%），"
            "以及2000年底竣工并成立六村圩区管理委员会。同期修筑的 7.1 km 青昆区域边界大堤（土方60,000 m³、挖压占地14.87 ha、投资>80万元）被隔离于顶部虚线带中，不计入江平主体预算。"
            "右侧竖向点线标示2000年后的档案截断边界（仅纸质出版的2001—2020年志书暂无数字全文）。"
            "（**B**）六个受益行政村 4 m 单孔水闸的示意分布（不隐含地理坐标），对比2000年前既有水闸（共4座）与2000年新建水闸（共8座）。"
            "此前无圩防护的江家村以虚线占位框标注“表 5-3-2 未列（Not listed in Table 5-3-2）”，而非无条件零值。数据来源：《青浦水利志》（2006, pp. 166, 182–183, 190–191, 231）。"
        ),
        "terms_zh": (
            "图件术语说明：**Same-unit reconstruction**（同一圩区单元的事件链重建）；**Engineering design condition**（工程设计条件，非实测灾后达标表现）；"
            "**Pre-drawdown**（汛前预降内河水位）；**Occupied land area**（修堤挖压占地面积，区别于圩区控制面积）；"
            "**Archival cutoff / boundary**（档案截断边界）；**Not listed in Table 5-3-2**（原志书水闸新建表未列该村，不武断记作 0）。"
        ),
    },
    {
        "id": "fig5",
        "label_en": "Fig. 5",
        "label_zh": "图 5",
        "title_zh": "跨案例建设筹资、1999年泵站产权与双尺度成本核算量化画像",
        "anchor_after_block": 95,
        "png_rel_from_repo": "outputs/sp11c/figures/fig5_cross_case_profiles.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig5_cross_case_profiles.png",
        "caption_en": (
            "**Fig. 5. Cross-case quantitative profiles of construction financing, 1999 pumping-station ownership, and dual-scale cost accounting.** "
            "(**A**) Contrasting non-longitudinal construction capital configurations (consistent cool blues for public fiscal tiers; warm ambers for collective and member tiers) comparing Shengxi North's 1976 nested 5,000-*mu* campaign (356,600 CNY closed across four sources plus 214,000 labor units [*gong*]) against Jiangping's 2000 main consolidation project (7.446M CNY across three public tiers; Qingkun dike excluded). "
            "(**B**) Cross-town ownership structure in 1999 filtered strictly to active drainage-capable fixed pumping stations (exact numerators/denominators across Miaojing 8/8 state, Genglou 6/7 state, and Shengxi 1/5 state and 4/5 collective); static ownership registries do not verify actual operational dispatch authority. "
            "(**C**) Zhoushi's 1989–1999 dual-scale nominal unit cost panel (left; nominal CNY/*mu*) contrasting single-station irrigation costs against joint-polder drainage costs, alongside a separate subplot for reported **station irrigated area** (right; *mu*, explicitly distinct from polder drainage area). "
            "Open navy rings framing solid teal squares keep both coincident 1996–1999 irrigation series visually distinct; shading highlights that identical 1996–1999 nominal unit costs are an observed ledger fact whose institutional cause remains an unverified hypothesis. "
            "Sources: *Shengpu Town Gazetteer* (V01), *Qingpu Water Conservancy Gazetteer* (2006), and *Zhoushi Town Gazetteer* (Tang & Chen, 2002)."
        ),
        "caption_zh": (
            "**图 5. 建设筹资结构、1999年泵站产权与双尺度成本核算的跨案例量化画像。**"
            "（**A**）非纵向的建设资金配置对照（冷蓝系统一代表公共财政层级；暖琥珀色系统一代表集体与社员层级），对比胜西北片1976年嵌套5,000亩工程战役（356,600元由四来源精确闭合，外加214,000工 [*gong*]）与江平2000年主体整合工程（744.6万元由三级公共财政分担，不含青昆大堤）。"
            "（**B**）1999年跨乡镇产权结构对比，严格筛选至在用、具备排涝功能的固定泵站（精确分子/分母：庙泾国有 8/8、更楼国有 6/7、胜西国有 1/5 且集体 4/5）；静态产权台账并不核验实际运行调度权。"
            "（**C**）周市1989—1999年双尺度名义单位成本面板（左图；名义元/亩），对比单站灌溉成本与联圩排涝成本，右侧附独立子图展示志书报告的**单站灌溉面积**（亩，明确区别于联圩排涝面积）。"
            "深蓝空心圆环套青色实心方块的叠加符号确保1996—1999年重合的两条灌溉成本序列清晰可辨；阴影区标示1996—1999年完全相同的名义单位成本为观察到的账册事实，但其制度成因仍属未验证假说。"
            "数据来源：《胜浦镇志》（V01）、《青浦水利志》（2006）及《周市镇志》（Tang & Chen, 2002）。"
        ),
        "terms_zh": (
            "图件术语说明：**Non-longitudinal comparison**（非纵向对照，指不同辖区/时期的横向模式对比，不暗示线性演变）；"
            "**Active drainage-capable fixed pumping stations**（在用含排固定泵站，不含报废站与纯灌溉站）；"
            "**Nominal unit cost (CNY/mu)**（名义单位成本，元/亩，未经通胀平减）；"
            "**Station irrigated area**（单站灌溉面积，区别于联圩排涝面积）。"
        ),
    },
    {
        "id": "fig6",
        "label_en": "Fig. 6",
        "label_zh": "图 6",
        "title_zh": "历史跨案例 WM–WG 配对与证据范围综合图（1950—2000年）",
        "anchor_after_block": 100,
        "png_rel_from_repo": "outputs/sp11c/figures/fig6_historical_wm_wg_synthesis.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig6_historical_wm_wg_synthesis.png",
        "caption_en": (
            "**Fig. 6. Cross-case historical WM–WG pairings (1950–2000) evaluated across structural correspondence, actual operation, and outcome representation.** "
            "Consolidates all 26 historical paired records (from the full 55-record relational corpus comprising 24 explicit, 5 bounded-scope, and 8 candidate paired records plus 18 one-sided records across 25 distinct relations; Supplementary Table S3) into eight strictly non-conflated unit/task groups (`HG_01`–`HG_08`; complete row-to-ID crosswalk in Supplementary Table S5). "
            "Jiangping Polder (`HG_02`), the concurrent 7.1 km Qingkun regional dike (`HG_03`), and pre-1959 Xietang local flood-relief committees (`HG_04`, never projected onto Sangtian) are maintained as separate units; "
            "Miaojing's explicit collective irrigation ownership (`HG_06`) is separated from the unverified candidate cost-convergence link (`HG_07`, `REL_D_017`); "
            "Zhoushi's town-wide 1999 flood breach (`OUT2_13`) is noted as town-level context rather than attributed to Miaojing or Genglou ownership (`HG_05`); "
            "and Qingpu's 2000 county-level off-season O&M deficit (`OUT2_06`) is scoped strictly to Qingpu County's 145 polders rather than attributed to Jiangping's committee (`HG_08`). "
            "Hollow dashed circles denote archival boundaries rather than low institutional fit."
        ),
        "caption_zh": (
            "**图 6. 跨结构对应、实际运行与结果表征评估的历史跨案例 WM–WG 配对综合（1950—2000年）。**"
            "将全部26条历史配对记录（出自包含24条明确配对、5条受限范围配对、8条候选配对与18条单侧记录、覆盖25条独立关系的55行完整关系语料库；见补充表 S3）归并为八组严格不混同的单元/任务组（`HG_01`–`HG_08`；完整逐行至 ID 对照见补充表 S5）。"
            "江平联圩（`HG_02`）、同期 7.1 km 青昆区域大堤（`HG_03`）与1959年前斜塘地方救灾委员会（`HG_04`，绝不投射至桑田）均保持为独立单元；"
            "庙泾明确的集体灌溉产权（`HG_06`）同未核实的成本趋同候选链接（`HG_07`，`REL_D_017`）分离呈现；"
            "周市1999年全镇溃口洪灾（`OUT2_13`）标注为镇级背景而非归因于庙泾或更楼产权（`HG_05`）；"
            "青浦2000年县域非汛期运维短板（`OUT2_06`）严格限定于青浦全县145座圩区，不归咎于江平管委会（`HG_08`）。"
            "空心虚线圆圈代表档案证据边界，而非低制度适配性。"
        ),
        "terms_zh": (
            "图件术语说明：**HG_01–HG_08**（历史归并单元组编号，可在补充表 S5 一一回溯至 `pair_key`、`relation_id`、`evidence_id` 与 `outcome_id`）；"
            "**Explicit / Bounded-scope / Candidate**（明确链接 / 上位受限范围链接 / 未核实候选链接）；"
            "**Hollow dashed circle**（空心虚线圆圈 = 档案未记载的边界，绝不表示“低适配”或“零效果”）。"
        ),
    },
    {
        "id": "fig7",
        "label_en": "Fig. 7",
        "label_zh": "图 7",
        "title_zh": "按制度实现状态分层的当代城市化圩区治理机制（2011—2028年）",
        "anchor_after_block": 107,
        "png_rel_from_repo": "outputs/sp11c/figures/fig7_contemporary_mechanisms.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/fig7_contemporary_mechanisms.png",
        "caption_en": (
            "**Fig. 7. Independent contemporary urbanized polder governance mechanisms (2011–2028) stratified by institutional realization state.** "
            "Presented as a standalone non-longitudinal contrast layer (assuming no physical boundary continuity with twentieth-century agricultural polders), covering all 11 contemporary paired records plus statutory and agency progress documents across seven distinct categories (`CM_01`–`CM_07`; traceable ID crosswalk in Supplementary Table S5). "
            "Realization states strictly separate national statutory baselines (2011 Regulations Art. 45, whose enforcement is not inferred from aggregate 1997–2020 trends), "
            "reported multi-tier consultation (Wujiang Yunxi post-typhoon symposium, distinct from gate/pump dispatch logs), "
            "reported engineering progress (Suzhou Industrial Park's March 2025 report of 60% completion of total pre-flood repair work volume across 31 stations—neither 60% of individual stations completed nor verified operating performance), "
            "prescribed technical and emergency rules (Shanghai 2023 Trial Guidelines and Wuxi Xibei 2022 Emergency Plan), "
            "ex-ante spatial plans and fiscal targets (Shanghai 2023–2035 Plan and Xiuzhou 2024 budget targets), "
            "signed future service contracts (SIP Lot B O&M contract for 2027–2028), "
            "and unverified cross-document candidate links (`CM_07`, excluded from supported empirical claims)."
        ),
        "caption_zh": (
            "**图 7. 按制度实现状态分层的独立当代城市化圩区治理机制（2011—2028年）。**"
            "作为独立的非纵向对照层呈现（不假设与20世纪农业圩区存在物理边界连续性），覆盖全部11条当代配对记录以及国家法规与部门进度文件，分为七个独立类别（`CM_01`–`CM_07`；可追溯 ID 对照见补充表 S5）。"
            "制度实现状态严格区隔：国家法定基线（2011年《条例》第45条，其执行情况不由1997—2020年汇总趋势推导）、"
            "已报道的多层级协商（吴江运西台风后座谈会，区别于闸泵调度日志）、"
            "已报道的工程进度（苏州工业园区2025年3月关于31座站点汛前维修总工程量完成60%的报道——既非60%站点已完工，亦非经核验的运行绩效）、"
            "规定性技术与应急规则（上海2023年试行导则与无锡锡北2022年应急预案）、"
            "事前空间规划与财政目标（上海2023—2035年规划与秀洲2024年预算目标）、"
            "已签署的未来服务合同（苏州工业园区 B 标段2027—2028年运维合同），"
            "以及未核实的跨文件候选链接（`CM_07`，排除于有效实证主张之外）。"
        ),
        "terms_zh": (
            "图件术语说明：**Institutional realization state**（制度实现状态，用于区分“法规文本—协商—施工进度—导则—规划—未来合同—未核实候选”七种证据层级）；"
            "**CM_01–CM_07**（当代机制分层编码，对应补充表 S5）；**Repair work volume (60%)**（维修总工程量占比，非完工站点数量占比）。"
        ),
    },
    {
        "id": "figs1",
        "label_en": "Supplementary Fig. S1",
        "label_zh": "补充图 S1",
        "title_zh": "外部水动力模型模拟的外围河道与太湖最高日水位抬升（重绘自 Liu & Cai, 2023）",
        "anchor_after_block": 147,
        "png_rel_from_repo": "outputs/sp11c/figures/figs1_external_hydrodynamic_model.png",
        "png_rel_from_docs": "../outputs/sp11c/figures/figs1_external_hydrodynamic_model.png",
        "caption_en": (
            "**Fig. S1. External hydrodynamic simulation of peripheral river and Lake Taihu peak daily water-level increases since 1997 (reproduced from Liu & Cai, 2023, Table 1).** "
            "Horizontal bars rank all nine reported hydrological stations in descending order of simulated peak rise (cm), color-coded by Taihu Basin sub-region. "
            "Reproduced strictly as external published hydrodynamic modeling illustrating basin-scale drainage externalities discussed in Section 4.1; does not constitute independent field monitoring or causal governance evaluation by this study."
        ),
        "caption_zh": (
            "**补充图 S1. 1997年以来外围河道与太湖最高日水位抬升的外部水动力模拟（重绘自 Liu & Cai, 2023, Table 1）。**"
            "水平柱状图按模拟最高水位抬升幅度（cm）降序排列全部九个报告水文站，并按太湖流域水利分区着色。"
            "本图严格作为已发表的外部水动力模型结果重绘，用于说明第 4.1 节讨论的流域尺度排涝外部性；不构成本研究的独立野外观测或因果治理评估。"
        ),
        "terms_zh": (
            "图件术语说明：**External hydrodynamic simulation**（外部已发表水动力数值模拟结果）；"
            "**Peak daily water-level rise (cm)**（模拟最高日水位抬升值，单位厘米）；"
            "**Drainage externality**（圩区高强度外排对周边河道与太湖水位产生的外部性影响）。"
        ),
    },
]
