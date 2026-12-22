# SP-09B｜WM–WG 跨案例综合分析、结果证据审计与论文主张校准报告

**Repository**: `li-dlinseektime/taihu-polder-wm-wg`  
**Baseline**: `sp-09a-manuscript-reconstruction` @ `b0a13a889cafaa0dcf17e47d5169e47aba51304a`  
**Branch**: `sp-09b-fit-synthesis`  
**Pipeline & Reproducibility**: `scripts/sp09b/run_sp09b.py`, `scripts/sp09b/render_sp09b_overview.py`, `tests/test_sp09b.py`

> [!IMPORTANT]
> **核心认识论声明**：本报告完整继承 SP-07D、SP-08B 与 SP-09A 的冻结数据、Schema v0.2 与证据边界，**不重新设计 RD、不引入任何综合适配评分或未验证指数、不以发现正向效应或证明治理失配为目标**。贯穿全部产物的一项刚性判据是：**`supported`（有证据支持）绝不等同于“高适配”或“治理有效”，`indeterminate`（无法判断）绝不等同于“低适配”或“治理失败”**。

---

## 1. 任务总览与产物索引

SP-09B 实现了从“案例内部描述与单案判断”向“**全记录双线对齐 → 五层可评价性跨案例综合 → 结果证据盘点 → SP-09A 论文主张实质审计**”的跃升。全部机器可复算产物均位于 `outputs/sp09b/`：

| 对应任务 | 交付文件 | 核心规模与覆盖校验 |
| :--- | :--- | :--- |
| **A. WM–WG 双线对齐** | `outputs/sp09b/wm_wg_paired_reconstruction.csv` | **55 行**，实现全部 **36/36 条 WM facts** 与 **38/38 条 WG facts** 100% 覆盖（24 条 explicit 配对边、5 条 bounded_scope 边、8 条 candidate 边、13 条未配对 WM、5 条未配对 WG），保留全部一对多展开、尺度对照、谱系与反向禁用测试。 |
| **A. 跨案例关系矩阵** | `outputs/sp09b/cross_case_relation_matrix.csv` | 7 个案例单元 × 关系强度 × 实现层级 × 缺失配对 × 反向测试的纯描述性覆盖矩阵（非评分）。 |
| **B & C. 跨案例适配综合** | `outputs/sp09b/cross_case_fit_synthesis_matrix.csv` | **15 条综合条目（`SYN_01`–`SYN_15`）**，按 5 个分析维度 × 5 个可评价层级分类，显式区分证据状态与实质发现，逐条列出竞争性解释及可推/不可推边界。 |
| **D. 结果证据审计清单** | `outputs/sp09b/outcome_evidence_inventory.csv` | **14 条结果性证据审计（`OUT_01`–`OUT_14`）**：5 条设计标准/志载能力、6 条历史志书报告结果/名义成本台账、**0 条独立实测绩效**、3 条明确缺失停止线。 |
| **E. 主张—证据—推断审计** | `outputs/sp09b/claim_evidence_inference_matrix.csv` | **16 条实质审计（`CLM_01`–`CLM_16`）**，逐条核查 SP-09A 英文 Methods/Results v1 与 Blueprint Discussion/IWRM 提纲，捕获 5 处须优先校准的推断漂移并给出可直接落稿的改写建议。 |
| **图表升级原型** | `outputs/sp09b/fig4_sp09b_epistemic_fit_ladder.{svg,png}` | 基于 `cross_case_fit_synthesis_matrix.csv` 与 `outcome_evidence_inventory.csv` 动态渲染的投稿版 Fig. 4 原型（含 Linux 开源中文字体回退与可编辑 SVG）。 |

---

## 2. A. WM–WG 双线对齐审计发现

通过 `scripts/sp09b/run_sp09b.py` 以 `(case_id, entity/scale, period_bucket, task)` 为共同分析键展开全部 25 条 `relations` 并补全全部未配对记录，暴露出四个对论文结构极具价值的对齐特征：

1. **一对多（1-to-many）配对的实质含义**：
   - 胜西 1976 年北部 5000 亩工程（`WM_007`）通过 `REL_D_005` 同时对应 5 条 WG 筹资与投工记录（县补助 `WG_006`、社队 `WG_007`、生产队 `WG_008`、社员自筹 `WG_009`、未具名投工 `WG_009B`），证明大型建设行动在治理侧是**多主体拼装**，而非单一层级行政指令。
   - 胜西 1999 站群（`WM_010`）与周市两联圩（`WM_012`/`WM_013`）在产权层均呈现国有/国营与集体并存的一对多配置（`REL_D_006`–`008`）；锡北龙潭浜圩防汛与龙潭浜河道生态（`REL_D_019`）展开为 4 条 `candidate` 边，凸显多目标跨域协同在当前证据中尚未闭合。
2. **尺度错配与上位覆盖（`wg_broader_than_wm`）集中出现在运行责任维**：
   - 全部 5 条 `bounded_scope` 配对边（`REL_D_012`, `REL_D_013`, `REL_08B_004`, `REL_08B_005`, `REL_D_014`）均为**镇域或市域制度/机构**去覆盖辖内水力设施与圩区，且全部停留在 `prescribed` 实现层级，未能下沉到单圩/单站的 `explicit` 运行执行边。
3. **18 条未配对记录（13 条 `wm_only_unpaired` + 5 条 `wg_only_unpaired`）的诊断价值**：
   - 未配对并非数据疏漏，而是证据边界的直接显影：包括桑田北大荒排涝站缺产权与运行主体（`WM_004`, `NEG_001`）、江平联并前旧协调机制缺载（`WM_08B_JP_01`）、江平建后经济报告被反向测试阻断建立因果边（`WM_08B_JP_06`, `NEG_08B_01`）、江平管委会规则缺 2001+ 执行日志配对（`WG_C02_RULE`, `ISS_08B_01`）、周市镇域经费沿革被阻断直连成本面板（`WG_08B_ZS_02`, `NEG_08B_02`）以及周市 1950 更楼乡行政管辖对照（`WG_019`, `NEG_021`）。
4. **`qingpu_jiangping_modern` 内部的历史与当代分拆**：
   - 在冻结 Schema v0.2 沿用的 `case_id` 下，`qingpu_jiangping_modern` 包含 1999–2000 年历史江平 5 条 `explicit` 关系（`REL_08B_001`–`003`, `REL_D_009`–`010`）以及 2022–2035 年上海/白鹤 3 条当代关系（`REL_D_014` `bounded_scope`、`REL_D_015`/`REL_D_018` `candidate`）。SP-09B 综合矩阵将其严格拆入 `SYN_04`（历史事件）、`SYN_06`（历时连续性缺失）与 `SYN_13`（当代市域规范/规划），彻底阻断跨期混淆。

---

## 3. B. 五层可评价性分类框架与适配综合判据

为彻底取代粗糙的“适配高/低”二分或综合打分，SP-09B 建立**五层适配证据阶梯（Five-Layer Epistemic Fit Ladder）**，并把**证据状态（`evidence_status`）**与**实质关系类型（`fit_substantive_finding`）**正交分离：

| 可评价层级 (`fit_evidence_layer`) | 判定依据（最低证据门槛） | 本研究覆盖情况 (`SYN_01`–`SYN_15`) | 严格禁止的误读 |
| :--- | :--- | :--- | :--- |
| **L1 观察到的制度配置**<br>(`observed_institutional_configuration`) | 有正式规范、规划、预案、采购合同或志载机构沿革明确记录治理主体与职责设定，但无实际执行日志。 | 4 项（`SYN_05` 胜浦/周市镇站、`SYN_11` 锡北预案、`SYN_13` 上海导则/规划、`SYN_14` 园区B标合同） | 严禁视为“已落地执行”或“制度高适配”。 |
| **L2 有证据支持的结构对应或明确冲突**<br>(`evidenced_structural_correspondence_or_conflict`) | 同口径实体/表格/事件记录明确展现 WM 与 WG 在尺度、产权、核算或建设筹资上的对应、跨案例分化或边界错位。 | 5 项（`SYN_01` 周市双尺度分化、`SYN_02` 周市vs胜西产权分化、`SYN_03` 行政-水力错位、`SYN_04` 江平联并+管委会共现、`SYN_07` 胜西/江平建设筹资对照） | 严禁将“结构对应”直接等同于“运行高效”，或将“跨案例差异”等同于“纵向历史变迁”。 |
| **L3 实际运行中的对应关系**<br>(`operational_alignment_in_practice`) | 存在针对具体运行/调度问题发生的多主体实际互动、协商或操作调整记录。 | 1 项且仅部分确证（`SYN_12` 吴江 2025 台风复盘跨层级座谈；历史案例日常调度全为空白） | 单次座谈会仅证实议程触发，不证明常态机制或方案落地。 |
| **L4 已观察到的结果或绩效**<br>(`observed_outcome_or_performance`) | 存在可核验的工程或治理结果记录，且明确区分“历史报告结果”与“独立实测绩效”。 | 仅 1 项否定性历史报告反例（`SYN_08` 桑田 1960s 投入“效果甚微”）；**独立实测绩效为 0 项** | 不可由桑田反例反推出“某种特定治理模式导致失败”，亦不可用设计标准冒充 L4。 |
| **L5 无法判断的关系**<br>(`indeterminate_relation`) | 关键运行日志、分账底账、边界叠图或定价文件缺失，或仅存在未验证的 `candidate` 假说。 | 4 项（`SYN_06` 历史-当代连续性、`SYN_09` 周市定价/成本因果、`SYN_10` 全部历史案例日常调度与分账、`SYN_15` 锡北圩-河多目标协同） | **严禁将 `indeterminate` 解释为“低适配”或“无协调”**；首要竞争性解释含档案体裁偏好。 |

---

## 4. C. 跨案例机制提炼（可重复模式、跨案例分化与反证）

综合江平、胜西、周市与桑田辅助反例（辅以 5 组当代机制对照），可提炼出四组经得起审稿人检验的跨案例机制结论：

### 机制 M1｜可重复观察到的建设动员与乡镇专管底座（`SYN_05`, `SYN_07`）
- **证据基础**：胜西 1976（`EV_H07` 四源闭合 35.66 万元 + 21.4 万工日）、江平 2000（`EV_C01` 三级比例 744.6 万元 + 青昆大堤 >80 万单列）；胜浦与周市乡镇机水站/水利站平行体制演进（`EV_08B_SX_02`, `EV_08B_ZS_02`）。
- **跨案例可比较性**：两者均记录了“离散重大工程建设期”的多主体筹资闭环；胜浦与周市同处苏南县域体系，1960–1999 年机构升格与编制规模（31 人 vs 32 人）高度可比。
- **竞争性解释**：胜西 1976 与江平 2000 的出资结构差异（社队/生产队/社员集资+投工 vs 市/县/镇公共财政比例）**同时混含行政体制层级（江苏吴县 vs 上海青浦）、项目尺度（北部 5000 亩局部工程 vs 六村全联并）与时代政策变迁（1976 vs 2000）**，无法单因子归因。
- **可推 / 不可推**：可推“太湖晚近联圩在重大工程建设期具备清晰的多层级资源拼装能力，且乡镇专管机构是稳定的区域制度底座”；**不可推**“单一地区的纵向财政转轨规律”或“建成后的日常运维财源与调度权”。

### 机制 M2｜同流域同时期的结构性分化与非单一产权模板（`SYN_01`, `SYN_02`）
- **证据基础**：1999 年同口径“含排涝且在用”固定泵站核验（`EV_H09`, `EV_H11`, `EV_H12`）与周市 1989–1999 双尺度成本表（`EV_H13`）。
- **跨案例可比较性**：高可比性——同一观测年份（1999）、同一筛选口径（剔除纯单灌与报废站）、邻近县域（昆山周市 vs 吴县胜浦）。结果呈现清晰反差：**周市两联圩含排站为 14 国营/1 集体（庙泾 8 国/0 集且 6 集体站全为纯单灌），而邻近胜西联圩为 1 国有/4 集体**；同时周市表显式呈现“排涝按联圩核算、灌溉按单站核算”的双尺度分化。
- **竞争性解释**：跨县产权分化可能源于昆山与吴县基层财力、早期机电投资归口或修志产权术语口径（“国营”vs“国有”）的细微差异；庙泾 1996 年灌面由 1259 骤降至 607 亩，同时存在“1994–1996 新建 5 座村级集体小电灌站（合计 831 亩）分流灌面”与“建设用地征占/种植结构变化”两种竞争性解释。
- **可推 / 不可推**：可推“即便在同一流域同一时期，联圩排涝基础设施也不存在单一产权模板，且功能尺度分化清晰体现在登记与核算结构中”；**不可推**“国营主导或集体主导孰优孰劣”或“国营登记即等于统一运行调度”。

### 机制 M3｜行政—水力边界非重合与事件级扩尺协同（`SYN_03`, `SYN_04`）
- **证据基础**：周市杨庄/平庄行政属更楼乡而水力属庙泾联圩（`EV_H15`）；桑田 1959 年行政划转阻断 1950 斜塘规则外推（`EV_H01`, `EV_H02`）；江平 1999–2000 灾后跨 6 村联并、8 座新 4m 单闸选址扩布（其中 5 座落于原无设防的蔡家 2 座、南山 3 座，但第三个原无设防村江家村未列新建 4m 单闸）与六村管委会设立共现（`EV_08B_JP_01`–`05`, `EV_C01`）。
- **跨案例可比较性**：边界错位在周市与桑田跨案例重复出现；江平为唯一具备完整灾情—规划—建设—组织设立事件链的个案（但属单一志书家族 `H00-02`）。
- **竞争性解释**：江平联并并非纯粹村际自发协作，而是同时叠加了 1999 年极端梅雨冲击、青松大控制外围 7.1 km 青昆边界大控制堤建设窗口与市/县财政 80% 支持的外部驱动。
- **可推 / 不可推**：可推“行政与水力边界错位是太湖圩区的结构性特征，且在江平个案中工程扩尺伴随跨村协调组织的正式设立”；**不可推**“江平模式系普遍规律”“各村获得均等减灾效益”或“管委会 2001 年后稳定履职”。

### 机制 M4｜投入—成效非等价反证与跨案例运行停止线（`SYN_08`, `SYN_10`, `SYN_11`–`15`）
- **证据基础**：桑田 1960 年代县社多次投入但志载“效果甚微”（`EV_H03`）；全库历史与当代案例在日常启泵调度、分账与实测水文结果上的系统性证据缺口（`OUT_12`–`14`）。
- **跨案例可比较性**：桑田反例在逻辑上证伪“多层级投入→必然见效”的充分条件；运行停止线横跨全部历史核心案例与当代 5 组机制。
- **竞争性解释**：运行日志与绩效证据的普遍缺席，**首要竞争性解释是档案与公开政务文书的体裁偏好**（地方志与政府网站系统记录工程竣工、资产名录、规划文本与采购合同，极少公开保存日常启泵日志、村级水费分账底账与分圩灾情实测），不能直接解读为现实运行长期真空。
- **可推 / 不可推**：可推“任何以建设投入、产权配置、政策文本或签约合同替代运行与绩效评估的推断都缺乏证据支撑”；**不可推**“历史或当代圩区在日常运行中处于低适配或普遍失灵”。

---

## 5. D. 结果证据审计（Outcome Evidence Inventory）

`outputs/sp09b/outcome_evidence_inventory.csv` 对现有全部 36 条 WM 事实与 189 条数值观测进行了无遗漏盘点（不引入外部大规模检索），得出极其清醒的实证边界：

1. **设计标准 / 志载抗雨能力 / 规划目标（5 项：`OUT_01`–`OUT_05`）**：涵盖江平 20 年一遇 180.2 mm/24h 与预降 0.5 m 设计条件、胜西 1960（~50 mm）/1976 北部 5000 亩（181 mm）/1987 全圩（~210 mm）志载能力，以及江平 2023 草案（14.3 m³/s）、锡北 24 小时度汛与河道水质 ≥80% 优Ⅲ类目标。**全部属于设计条件或规划目标，不可冒充实测绩效。**
2. **历史志书报告结果与名义成本台账（6 项：`OUT_06`–`OUT_11`）**：包括江平 1999 梅雨灾情（`OUT_06`）、江平 2000 建后单一来源经济报告（`OUT_07`，`NEG_08B_01` 禁作因果）、桑田 1960s “效果甚微”（`OUT_08`）与 1976–1979 “彻底改变旧貌”（`OUT_09`）、胜西 1984 省级先进表彰（`OUT_10`）以及周市 1989–1999 88 点名义成本与电耗台账（`OUT_11`，未平减且禁作效率或制度因果）。
3. **独立实测结果与净绩效（`measured_independent_performance`）：0 项！**
   - 这一“零记录”本身是本轮审计最关键的诚实结论：现有档案与公开政务语料库**完全不支持**独立水文减灾净效应、水质改善净效应或治理效率优劣检验。
4. **明确缺失的结果性证据停止线（3 大类：`OUT_12`–`OUT_14`）**：江平 2001+ 启闭/分账/洪涝实况、胜西/周市具体暴雨实测与逐站履约记录、以及当代 5 组对照的落地执行与水文/水质实测结果。

---

## 6. E. 对 SP-09A 稿件与论证提纲的实质审计与修订指令

基于 `outputs/sp09b/claim_evidence_inference_matrix.csv`（16 项逐段核查，`CLM_01`–`CLM_16`），SP-09A 英文 Methods & Results v1 总体证据严谨、无综合打分或净因果归因，但审计捕获出 **5 项必须修订的实质性论证漂移** 与 **4 项精度强化项**：

### 必须修订的 5 项核心漂移
1. **【跨案例差异误作历史变迁】`CLM_04`（`SP-09A_METHODS_AND_RESULTS_EN_v1.md` §4.2）**：
   - *原句问题*：`"Contrasting Shengxi's 1976 collective-era financing with Jiangping's 2000 fiscal co-financing highlights a structural shift in capital mobilization..."` —— 胜西（江苏吴县 1976 局部 5000 亩）与江平（上海青浦 2000 六村全联并）跨辖区、跨尺度、跨时代，写成 `structural shift` 会把跨案例差异误读为纵向历史演变。
   - *建议改写*：`"Contrasting two distinct construction episodes—collective-era sub-polder mobilization in northern Shengxi (Wu County, Jiangsu, 1976) versus municipal-era full-polder consolidation in Jiangping (Qingpu County, Shanghai, 2000)—illustrates two sharply different capital-mobilization configurations (multi-tier collective/household co-financing plus manual labor versus formal three-tier public fiscal shares), although cross-jurisdictional and project-scale differences preclude attributing this contrast solely to temporal transition."`
2. **【跨案例与无基线误作“扩大”】`CLM_11`（`SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT.md` §5.2）**：
   - *原句问题*：`"reveals a structural shift from single-dominant flood/irrigation tasks to coupled multi-objective and multi-scale tasks—accompanied by a widening realization-status gap"` —— 当代 5 组材料并非历史案例的纵向复测，且历史时期同样存在规章与执行断层（`FIT_06`），并无基线证明该断层在当代“扩大（widening）”。
   - *建议改写*：`"Contrasting archived late-twentieth-century cases with independent contemporary policy and procurement documents illustrates a marked expansion in formally articulated multi-objective mandates alongside persistent realization-status gaps between institutional prescriptions and verifiable operational records across both historical and contemporary evidence."`
3. **【偷渡绩效词 `effective`】`CLM_10`（`SP-09A_MANUSCRIPT_RECONSTRUCTION_BLUEPRINT.md` §5.1）**：
   - *原句问题*：`"our late-20th-century Taihu Basin evidence shows that effective polder engineering consolidation operated through functional hybridization"` —— `effective` 隐含未经证实的水文/治理绩效判断。
   - *建议改写*：删除 `effective`，改为 `"documented late-twentieth-century polder consolidation and upgrading projects operated through multi-tier functional hybridization"`。
4. **【产权表述易误读为调度权】`CLM_06`（`SP-09A_METHODS_AND_RESULTS_EN_v1.md` §4.3）**：
   - *原句问题*：`"state-owned stations handled drainage and combined tasks, while collective stations handled localized irrigation"` —— `handled` 易被误解为国营机构实际统一调度运行排涝业务。
   - *建议改写*：`"in the 1999 facility registry, state-owned stations were designated for drainage and combined tasks whereas collective stations were registered solely for localized irrigation (without directly verifying unified state operational dispatch)."`
5. **【防堵 `supported = 高适配` / `indeterminate = 低适配` 及点明档案体裁偏差】`CLM_09`（`SP-09A_METHODS_AND_RESULTS_EN_v1.md` §4.4 末段）**：
   - *原句问题*：末段未显式切割 `supported` 与“高适配”，且 `"consistently hit archival or temporal evidence stop-lines"` 需避免被读作“现实中缺乏日常运行”。
   - *建议改写*：明确补充两句：(a) `supported` 仅代表特定实现层级下结构/制度配置的证据确证（不代表高适配或高绩效），`indeterminate` 仅代表证据停止线（不代表低适配或治理失败）；(b) 运行与绩效证据缺口同时反映了地方志与公开政务文书重工程/重规章、轻日常操作日志的**档案体裁偏好（archival genre bias）**。

### 同步建议落地的 4 项精度升级
- **`CLM_01`（§4.1）**：在说明 8 座新 4m 单闸有 5 座布于原无设防的蔡家（2）和南山（3）时，补充明示第三个原无设防村**江家村在续表 5-3-2 中未列新建 4m 单闸**，进一步坐实“选址扩布 ≠ 各村均等受益”。
- **`CLM_02`（§4.1）**：将首句 `"how an acute flood shock catalyzed..."` 收敛为 `"how, in the local gazetteer account, an acute flood shock was followed by concurrent physical expansion and cross-village institutional reorganization"`。
- **`CLM_07`（§4.3）**：在周市 1996 年庙泾站灌面由 1,259 亩骤降至 607 亩处，补充竞争性解释（同期 1994–1996 庙泾新建 5 座村级集体小电灌站合计 831 亩可能存在灌面分流，以及潜在土地/种植变化，因缺划转记录而保持 `indeterminate`）。
- **`CLM_12` & `CLM_14`（Blueprint RQ1 & §5.2–5.3）**：将 RQ1 中的 `"align—or fail to align"` 精修为 `"correspond to—or diverge from... and where do evidentiary boundaries limit assessment of operational fit?"`；在 §5.2 将河长制强化问责表述明确归属外部二手文献，本文贡献限定于“当代圩区治理文件表明河长制与圩区导则、镇村预案及市场化运维合同并行而非相互替代”；在 §5.3 段首明示荷兰对照属条件性规范反思（design heuristic），非对称实证比较。

---

## 7. F. 更新后的论文级分析图表架构建议

结合 SP-09B 综合分析，建议将最终投稿稿件的 **4 张主图 + 1 张核心附表** 按下表定型：

1. **Fig. 1（新增：多尺度研究区、系统宏观锚点与目的性案例定位图）**：
   - 保持 SP-09A 方案（清晰标注太湖、太湖流域边界及全部历史/当代案例行政区），并在图侧或 Table 1 轻量嵌入权威系统尺度宏观定位锚点（历史联圩重组体量 + 上海 2022 报告 304 现状圩中仅 137 个与规划一致 + 园区 5 圩 37 站），消除审稿人“只见个案不见流域格局”的顾虑。
2. **Fig. 2（升级自 SP-09A 工作图 1：青浦江平 1999–2000 事件级 WM–WG 双轨时间线）**：
   - 按 `CLM_01` 增补标注：新建 8 座 4m 单闸分布于蔡家(2)、南山(3)、吴巷(1)、太平(2)，原无设防的江家村未列新建 4m 单闸；青昆大堤 >0.8M CNY 标明“多尺度工程共现（单列）”；保留 2001+ 红色虚线证据停止线；剥离内部 `WM_*`/`REL_*` 编码入附表 S1。
3. **Fig. 3（升级自 SP-09A 工作图 2：跨案例同口径量化剖面 A/B/C）**：
   - Panel A 标题改为 **Two Contrasting Construction-Financing Configurations（跨案例筹资配置对照）**，移除可能暗示纵向趋势的箭头或措辞；Panel B 标题明确标注 **1999 Facility Registry Ownership (Not Dispatch Authority)**；Panel C 在 1996 年灌面骤降处增补注记“同期 1994–96 新建 5 座村级小电灌站（831 亩）等竞争性解释待核”。
4. **Fig. 4（重大升级——本轮原型见 `outputs/sp09b/fig4_sp09b_epistemic_fit_ladder.png`）**：
   - **不再使用单纯罗列 `supported`/`indeterminate` 的长文字表**，改为 **双联视觉矩阵**：
     - **Panel A（5 维度 × 5 层可评价性矩阵）**：横轴为 L1 制度配置 → L2 结构对应/冲突 → L3 实际运行 → L4 观察结果 → L5 无法判定，纵轴为 5 个适配维度，直接填入 `SYN_01`–`SYN_15` 简洁标签。读者一眼即可看懂“证据集中在 L1–L2，L3 仅单次当代座谈，L4 仅有桑田否定反例，L5 揭示运行与连续性边界”——**在视觉结构上彻底杜绝把 `supported` 误读为“高适配”**。
     - **Panel B（结果性证据盘点柱图）**：直观展示设计标准/志载能力（5）、历史报告/名义台账（6）、**独立实测绩效（0）**与缺失停止线（3），以极高透明度支撑论文的克制定位。
5. **Supplementary Table S1（公开文献—内部编码—双线对齐与反向测试溯源总表）**：
   - 直接由 `wm_wg_paired_reconstruction.csv` 与 SP-09A 附表映射派生，供审稿人随时复核每一条断言的书页、单元格与禁用边界。
