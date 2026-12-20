# SP-07D-A | 语义编码、原件核验与当代兼容性预测试报告

> **日期**：2026-12-20 ｜ **分支**：`sp-07d-a-semantic-pilot`（基于 `sp-07d-method-design@31d765509d694c1ed11bcc59f1a9a3e646e48756`）  
> **执行规范**：[SP-07D_SCHEMA_AND_METHOD_SPEC_v0.1.md](SP-07D_SCHEMA_AND_METHOD_SPEC_v0.1.md)（第 5 节 SP-07D-A）  
> **审查状态声明**：本预测试全部记录均标记为 `agent_checked` 或 `unreviewed`（未归档来源 `M03`），**无任何记录标记为 `human_verified`**。程序化外键/口径校验通过与双 Agent 盲编一致均不等同于研究者人工审核通过，也不得在缺乏人工基准前声称“准确率”。

---

## 1. 预测试总览与交付清单

本次 SP-07D-A 不展开新的全域资料搜集，也不批量重跑 SP-07C 全部 135 条证据，而是选取 **15 条高价值异质历史证据**（覆盖斜塘桑田、胜浦胜西、昆山周市更楼/庙泾）与 **8 条当代及历史—现代衔接证据**（覆盖青浦江平/人字、上海规划与导则、苏州工业园区购买服务合同及无锡锡北防汛/生态材料），按 `v0.1` 候选规范完成端到端结构化重建、原件/原图回溯核验、四类关系与负例边界测试、双 Agent 独立盲编比对与 Schema 改进提案。

| 产物路径 | 记录数 | 用途与校验结果 |
| :--- | :---: | :--- |
| [data/sp07d_pilot/sources.jsonl](../data/sp07d_pilot/sources.jsonl) | 12 | 11 份已归档原件（本地 `TAIHU_RAW` 实测 SHA-256 100% 匹配）+ 1 份未归档 `M03`（`sha256: null`） |
| [data/sp07d_pilot/evidence.jsonl](../data/sp07d_pilot/evidence.jsonl) | 23 | 15 条历史摘录（`EV_H01`–`EV_H15`）+ 8 条当代/衔接摘录（`EV_C01`–`EV_C08`） |
| [data/sp07d_pilot/entities.jsonl](../data/sp07d_pilot/entities.jsonl) | 87 | 行政区、圩区、项目、河网、主体、核算单元及 **36 座逐站实体化泵站** |
| [data/sp07d_pilot/lineage.jsonl](../data/sp07d_pilot/lineage.jsonl) | 48 | 行政划转、项目嵌套、设施服务、水力归属、跨期候选与相反否定谱系 |
| [data/sp07d_pilot/wm_facts.jsonl](../data/sp07d_pilot/wm_facts.jsonl) | 24 | 严格区隔任务、事实类型、时态与 `assertion_stage`（现状/设计/规划/已建/运行） |
| [data/sp07d_pilot/wg_facts.jsonl](../data/sp07d_pilot/wg_facts.jsonl) | 30 | 按主体与角色拆分；产权与运行权分离；原文不明主体保留 `actor_id: null` |
| [data/sp07d_pilot/relations.jsonl](../data/sp07d_pilot/relations.jsonl) | 22 | `explicit: 11`、`bounded_scope: 5`、`candidate: 3`、`contradicted: 3`；100% 使用可解析 `EV_*` 引用 |
| [data/sp07d_pilot/observations.jsonl](../data/sp07d_pilot/observations.jsonl) | 154 | 含胜西 35.66 万筹资、双值冲突、36 座泵站断面及周市 1989–1999 完整 88 条成本面板 |
| [data/sp07d_pilot/negative_relation_tests.jsonl](../data/sp07d_pilot/negative_relation_tests.jsonl) | 4 | 4 组基于真实史料/当代材料的「不应建立关系」负向边界测试 |
| [data/sp07d_pilot/fixtures/invalid_schema_fixtures.jsonl](../data/sp07d_pilot/fixtures/invalid_schema_fixtures.jsonl) | 3 | 隔离存放的人工合成违规夹具（`is_synthetic_fixture: true`），供 SP-07D-B 验证器负向单测 |
| [data/sp07d_pilot/migration_map.csv](../data/sp07d_pilot/migration_map.csv) | 14 | SP-07B/07C 旧 ID 到 SP-07D 新记录 IDs 的一对多/拆分/降级映射及周市 6 条非规范引用整改台账 |
| [data/sp07d_pilot/issues.csv](../data/sp07d_pilot/issues.csv) | 17 | 11 条原文冲突/口径歧义/转录纠错/归档缺失问题（`ISS_001`–`ISS_011`）+ 6 项 Schema Change Requests（`CR_001`–`CR_006`） |
| [scripts/sp07d/verify_pilot_integrity.py](../scripts/sp07d/verify_pilot_integrity.py) | 1 | 轻量完整性、外键、SHA-256 及同口径复算校验脚本（支持无 `TAIHU_RAW` 时优雅降级告警） |

---

## 2. 实际核验范围与原件/原图重大纠错

### 2.1 原件核验覆盖清单
- **HTML 归档原件（DOM 块逐字/逐格核对）**：`X01`、`X02`、`V01`、`X03`、`C1_2022`、`M12`（6 份全部通过本地磁盘 64 位 SHA-256 一致性校验与精确 DOM 块定位）。
- **PDF 归档原件（文本层核对 + 高清原图渲染目视核验）**：
  - `H00-03《周市镇志》`：对文本层缺失表体的 **PDF p.183（书 p.149）、p.184（书 p.150）、p.185（书 p.151）** 进行 200 dpi 渲染并逐格目视核验；对 p.69–70、p.75、p.188–189 进行文本层核对。
  - `H00-02《青浦水利志》`：对 **PDF p.219–220（书 p.182–183）** 进行 180 dpi 原图渲染核验，并核查版权页（p.482，方志出版社 2006 年 5 月出版）。
  - `M00-04`、`M04`、`M05`：逐页核对规划控制要素表、管理责任条文、适用范围条款及条文说明表 1。
- **未归档来源（明确留痕未核）**：`M03《白鹤镇防汛防台总体预案》`（青白府〔2022〕12 号）PDF 与官网 HTML 直取均返回 HTTP 404，严格保持 `archive_status: readable_not_archived`、`sha256: null`、`quote_check: unchecked`、`review_status: unreviewed`，仅依据 SP-05/07 公开检索可读正文摘录并限于候选关系测试。

### 2.2 本轮回溯原图发现的实质纠错（`ISS_006` 等）
回溯原始扫描图像直接发现并纠正了此前 SP-05B/SP-07C 转录及 PDF 文本层 OCR 中的 **4 处真实错误**：
1. **`H00-03` PDF p.184（书 p.150）行 21 浦塘站**：SP-07C `ZS_C_018`（承袭 SP-05B 转录）误录为 `2-75`（2 台 75 kW），导致庙泾 8 座在用含排站误计为 `11 台 390 kW`；**原图清晰印作 `1-30`（1 台 30 kW、1 泵）**，故庙泾 8 座在用含排站电动装机实为 **10 台 345 kW**。
2. **`H00-03` PDF p.185（书 p.151）行 9 东明集体小电灌站**：SP-07C `ZS_C_019` 误录首建年份为 `1992`；**原图清晰印作 `1995`**。
3. **`H00-02` PDF p.219（书 p.182）江平圩区文本层 OCR 误识**：PDF 文本层误作“漤滩圩”“呵耕地面积”，**原图清晰印作“溇滩圩”“可耕地面积”**。
4. **`H00-03` PDF p.184（书 p.150）原书自身冲突确认**：原图证实第 15 行**兰泾站**确印为 `性质 = 国营单排` 而 `灌溉面积 = 680 亩`（非转录错误，属原表内部口径冲突，记入 `ISS_007`）；第 19 行**南尖角站**确印 `机-37`（动力单位未标，记入 `ISS_008`）。

---

## 3. 四大示范场景与数值口径复算检验

所有数值指标均由 [verify_pilot_integrity.py](../scripts/sp07d/verify_pilot_integrity.py) 直接从 `observations.jsonl` 逐条过滤汇总复算（零硬编码总数）：

### 示范 A：1976 胜西联圩北部 5000 亩治理项目（`EV_H07`, `EV_H08`）
- **对象嵌套**：胜西全圩（`ENT_POLD_SX`, 11217 亩，耕地 7215 亩）与北部吨粮方子项目（`ENT_PROJ_SX_NORTH_1976`, 4 大队 5000 亩）分离建实体并以 `LIN_008 (project_within)` 关联。
- **筹资闭合**：四项独立 WG 资金事实加总精确闭合：`11.21（县补助 31.4%）+ 7.95（社队投资 22.3%）+ 11.50（生产队集资 32.2%）+ 5.00（社员自筹 14.0%）= 35.66 万元`（名义 CNY），保留“社队”复合主体而不机械称为“四个行政层级”；经双盲比对后，21.4 万工日独立拆为 `WG_009B (actor_id: null, contributes_labor)`。
- **关系与冲突边界**：项目内确证 `REL_D_005 (resource_support, explicit)`，拒推日常运行权或全圩覆盖（`NEG_002`）；日抗雨 181 mm 编为 `standard_target / designed` 而非全圩实测；中心河长度保留 `OBS_SX_010 (2.32 km, V01:B42)` 与 `OBS_SX_011 (3.23 km, V01:B11)` 双值冲突（`ISS_004`）。

### 示范 B：桑田排涝机泵与村办灌溉站（`EV_H04`, `EV_H05`, `EV_H06`）
- **同现≠合并≠产权外推**：`X01:B141` 北大荒排涝机泵（1976-08 竣工，1 台 32 吋 80 马力，排涝 2650 亩，表列双田圩）与 `X01:B178–B181` 4 座桑田村办泵站（1973/1977，各 13 kW，仅列灌区面积）分别建立 5 个独立设施实体；`X02:B28`（补齐表头 `B12–B13`）确证“双田”为“桑田”曾书写名（支持 `LIN_003`）。
- **未知显性化**：北大荒排涝机泵在 `WG_004` 保持 `actor_id: null`、在 `OBS_ST_001` 保持 `ownership_status_ref: unknown`（非 0、非集体），并在 `NEG_001` 明确禁止由同圩村办灌溉站外推产权。

### 示范 C：跨案同口径泵站产权配置与核算尺度（`EV_H09`, `EV_H11`, `EV_H12`, `EV_H13`, `EV_H14`）
由脚本从 36 座逐站观测按统一 `status_at_observation = active` 及 `function_mode ∈ {drainage_only, combined}` 过滤重算结果如下（仅表征 1999 断面设施产权配置，**非治理权责配置或绩效排名**）：

| 联圩案例 | 全部表列在用站（国/集/未知） | 同口径「含排涝在用站」（国/集/未知） | 排除项与关键口径说明 |
| :--- | :---: | :---: | :--- |
| **胜西联圩**（`V01:B71–78`） | 8 座（2 国有 / 6 集体） | **5 座（1 国有 / 4 集体）** | 排除 3 座纯灌（向阳、红旗[国有]、创新）；逐站加总 513 kW / 10.49 m³/s vs B38 汇总 511 / 10.04（`ISS_005`） |
| **周市更楼联圩**（`H00-03 p.184`） | 7 座（6 国营 / 1 集体） | **7 座（6 国营 / 1 集体）** | 全部含排在用；兰泾印“国营单排”但填灌面 680 亩（`ISS_007`）；南尖角 `机-37` 单位未明（`ISS_008`） |
| **周市庙泾联圩**（`H00-03 p.184–185`） | 15 座在用 + 1 报废 | **8 座（8 国营 / 0 集体）** | 排除已报废 1 座（庄娄）、纯单灌国营 1 座（许昌）、纯单灌集体固定 1 座（章泾）及村级集体小单灌 5 座；原图纠错后 8 站共 345 kW |
| **斜塘桑田圩**（`X01:B141, B178–181`） | 5 座（0 国 / 4 村办 / **1 未知**） | **1 座（产权未知 `unknown`）** | 4 座村办表 2-3-4 仅列灌区面积；北大荒排涝机泵产权未知，**严禁计为 0 或集体** |

- **核算尺度与规则边界**：周市 1989–1999 成本面板（88 条观测）严格区分 `accounting_unit_id`（单站灌溉 vs 联圩排涝，均标 `currency: CNY`, `price_basis: nominal`）；禁止用 1999 站群反填 1989；1996–1999 两站灌溉成本同为 `19.30→25.00 元/亩` 仅列为 `REL_D_017 (candidate)`，不推统一收费或效率；1980 后“五定奖赔制”列为 `REL_D_013 (bounded_scope)`，不下推集体站（`NEG_003`）。

### 示范 D：当代兼容性测试（`EV_C01`–`EV_C08`）
1. **江平/人字主线（`H00-02` + `M03` + `M00-04` + `M04` + `M05`）**：
   - 验证**跨期身份不确定性**：2000 年建成基线 746.93 公顷（≈11203.95 亩）→ 2022 年未归档预案 `M03` 11204 亩（`LIN_C02`, `inferred_candidate`，疑承袭旧统计基数）→ 2023 年非最终批复规划 `M00-04` 7.82 km²（`LIN_C04`, `uncertain`）；`M05` 条文说明表 1 证实上海 304 现状圩中仅 137 个（45.1%）现状与规划边界一致，实证否定“规划=现状”。
   - 验证**空间嵌套与规则边界**：`M03` 记人字三级圩嵌套于江平圩内（跨江南、太平两村而由太平村专人管理上报水务所），但因 `M03` 未归档暂限为 `REL_D_018 (candidate)`；`M05 §1.0.2` 仅覆盖一级/二级圩区，对人字三级圩之直接适用被显式编码为 `REL_D_022 (contradicted)`。
   - 验证**现代多目标与规划/执行分离**：`M04` 与 `M05` 引入“活水畅流（`water_exchange`）、水生态、水域保洁、数字孪生、政府购买服务管养分离”，全部以 `planned` / `formal_rule` / `bounded_scope` 与实际执行严格隔离。
2. **已归档当代具名替代小试（选择理由）**：因 `M03` 尚未成功归档原件，按规范 §3.D 选用两套**已归档且具名**的当代官方材料进行互补校验：
   - **苏州工业园区 `X03`（`EV_C06`）**：与历史案例斜塘/胜浦地理直接衔接，实证当代城市化圩区以**政府公开招标购买服务**（生态环境局 → 苏州城投基础设施发展有限公司，B 标 1381.87 万元含胜浦街道镇区圩 8 座闸泵站，服务期 2027–2028）承接防洪排涝与水环境双目标；同时验证“合同约定≠已履约绩效”及“胜浦街道镇区圩 8 站 ≠ 1999 历史胜西联圩 8 站”（`LIN_C05`, `NEG_004`）。
   - **无锡锡北 `C1_2022` + `M12`（`EV_C07`, `EV_C08`）**：实证当代镇级防汛预案（春风村龙潭浜圩 24 小时安全度汛与村级责任人，`REL_D_016 bounded_scope`）与 EOD 流域生态治理规划（龙潭浜河道水质提升计划，`WM_C08 planned`）的多目标对接，同时验证“龙潭浜河道”与“龙潭浜圩”同名不自动同界（`LIN_C06`, `REL_D_019 candidate`）。

---

## 4. 四类关系状态、负向测试与 SP-07C 迁移审计

- **四类 `link_status` 全覆盖**：`explicit`（11 条，仅在同一对象/任务/时段被原文直接支撑时建立）、`bounded_scope`（5 条，上位镇制/规划/导则/预案覆盖辖域但不下推本地执行）、`candidate`（3 条，含 `M03` 未归档、周市统一计价假说与锡北防洪—生态跨对象衔接）、`contradicted`（3 条：`REL_D_020` 否定 1950 斜塘制度下推 1959 才划入的桑田、`REL_D_021` 否定 1950 更楼乡行政村归入更楼联圩水力范围、`REL_D_022` 否定 `M05` 一/二级导则自动覆盖人字三级圩）。
- **负向测试与人工夹具隔离**：[negative_relation_tests.jsonl](../data/sp07d_pilot/negative_relation_tests.jsonl) 记录 4 组基于真实材料的禁止连边反例（不混入 `relations.jsonl`）；[fixtures/invalid_schema_fixtures.jsonl](../data/sp07d_pilot/fixtures/invalid_schema_fixtures.jsonl) 单独存放 3 条人工合成违规记录（伪造未归档 SHA-256、关系表填页码字符串、以 0 填未知产权并冒标 `human_verified`），明确标注 `is_synthetic_fixture: true` 供 SP-07D-B 编写校验器负向测试。
- **周市 6 条非规范引用整改（规范 §5 测试 #6）**：SP-07C `zhoushi_transfer_relations_v0_2.csv` 中 `ZS_REL_001`–`006` 全部存在页码字符串或省略号范围引用。本预测试已将其中的 `ZS_REL_002/003/005/006` 重构为 100% 可解析的 `EV_H11`–`EV_H15`（并将 `ZS_REL_005` 统一计价假说降级为 `candidate`，将 `ZS_REL_006` 拆为 `contradicted` + `issues.csv`）；未入本小样本的 `ZS_REL_001` 与 `ZS_REL_004` 已在 [migration_map.csv](../data/sp07d_pilot/migration_map.csv) 与 `ISS_009` 登记，须在 SP-07D-B/SP-08 统一整改。

---

## 5. 双 Agent 独立盲编一致性小试（Neon vs Helium）

按规范 §5 最小测试条件 #8，在严格隔离条件下（Helium 仅阅读 `v0.1` 规范与脱敏原文摘录，严禁读取 `data/sp07d_pilot/`），对 5 组异质样本（斜塘/桑田前史、桑田泵站、胜西 1976 吨粮方、周市更楼表与规章、当代江平/人字）开展 Neon 与 Helium 双独立编码比对，并全部回溯原文裁决：

| 对比维度 | 一致表现（无显著分歧） | 实质分歧与回溯原文裁决 |
| :--- | :--- | :--- |
| **核心认识论边界与负例** | 5/5 组全部独立达成一致：均拒绝 1950 斜塘下推桑田、拒绝村办产权外推北大荒、拒绝 35.66 万推断运行权、拒绝 `M05` 覆盖人字三级圩、拒绝默认 2022/2023 江平同界，并均独立保留 2.32 vs 3.23 km 双值与复算 6 国/1 集及 137/304 (45.07%)。 | 无错误关联（0 条跨边界误连 `explicit` 边）。 |
| **实体与角色切分粒度** | 泵站逐行实体化、四项筹资分列高度一致。 | 1) **Helium 检出 3 处有价值改进（已回溯原文采纳）**：补齐 `X02:B28` 缺失的表头 `B12–B13`；将 `V01:B42` “共用工 21.4 万个”由社员主体独立拆出为 `WG_009B (actor_id: null, contributes_labor)`；在 `REL_D_015` 显式补引 `EV_C01` 证明江平属青松控制片二级圩。<br>2) **主体编码口径分歧**：对“国营/集体”，Neon 建产权类别主体实体便于矩阵汇总，Helium 严守无具名机构填 `actor_id: null`（需 Lead 裁定）。 |
| **枚举词表与时间/证据等级** | `task`、`link_status` 主干一致。 | 1) `claim_basis` 在镇志转述政策/账目时于 `retrospective_account` 与 `formal_rule`/`financial_record` 间摇摆；<br>2) `M03` 未归档规则在 `candidate`（Neon，从严）与 `explicit+未归档标记`（Helium）间存在上限争议；<br>3) `time.precision` 缺 `season`/`half_year`，“120 多只”缺约数修饰符。 |
| **原文定位与异常线索** | 均能准确定位 B 块/页码；Helium 另提示 `X01:B141` 型号 `322LD-100` 疑为 `32ZLD-100` 字形误差及 `B178 100kVA/13kW` 偏高线索。 | 原文印页与 PDF 页双标注在压缩摘录中易漏，规范要求强制双页码极具必要性。 |

- **人工修订耗时评估（试跑估算，非正式基准）**：基于本轮 5 组（10 条摘录）双盲对照，若仅核验自动脚本通过但存在上述规则分歧的条款，预计研究者定向人工裁决耗时约 **20–35 分钟**（平均每组 4–7 分钟），主要集中在原图核表（如 `H00-03 p.183–185`）与 `claim_basis`/类别主体口径拍板；一旦 `CR_001`–`CR_006` 在 `v0.2` 明确规则，后续人工复核时间可显著压缩。**因尚无人工金标准，本文不报告任何编码准确率百分比。**

---

## 6. 方法可行性评估与 Schema Change Requests（CR-01 至 CR-06）

**总体方法结论**：`SP-07D v0.1` 的六模块 JSONL 模型在历史小样本与当代多目标材料上**整体可行、认识论边界清晰**——能干净隔离“现状/规划/合同/执行”“产权/运行”“行政/水力”“缺失/0”四类最容易导致历史—现代比较失真的陷阱，并使 SP-07D-B 能够零硬编码复算跨案泵站产权、筹资构成与成本面板。同时，预测试暴露出 **6 项须在 `v0.2` 窄范围修订的 Schema Change Requests**（详表见 [issues.csv](../data/sp07d_pilot/issues.csv)）：

1. **`CR_001`（`sources.jsonl`）**：增设显式 `document_status`（`current/historical/draft/superseded/unknown`）与 `epistemic_nature`（`plan/rule/contract/record/budget/gazetteer`），避免当代规划草案/合同性质混写于 `notes`。
2. **`CR_002`（`observations.jsonl` / `entities.jsonl`）**：正式纳入 `ownership_category`（含 `unknown`）、`conflict_issue_id`、`currency`、`price_basis`（`nominal/real/unknown`），使跨案同口径产权过滤与名义成本检验成为原生标准字段。
3. **`CR_003`（`wg_facts.jsonl` / `relations.jsonl`）**：裁定类别型产权（“国营”“集体”）及复合主体（“县、社两级”“社队”“市/县/镇按比例”）应采用 `actor_id: null`、类别主体实体还是 `actor_ids` 数组；并确认 `negative_relation_tests.jsonl` 是否纳入正式测试集结构。
4. **`CR_004`（当代外包合同词表）**：在 `wg_facts.claim_basis` 增补 `contract_record`，在 `wm_facts.assertion_stage` 增补 `contracted_pending_execution`，精确刻画苏州工业园区 `X03` 等“已签约未履约”政府购买服务合同。
5. **`CR_005`（面板数表与原图核验留痕）**：确认高密度时序面板（如周市 88 条）统一采用长表 JSONL 展开并在 SP-07D-B 派生透视 CSV，同时规范 `quote_check = visually_checked` 的原图页码与本地核验记录格式。
6. **`CR_006`（双盲试跑规则统一）**：增补 `time.precision` 的 `season`/`half_year` 与 `observations.value_qualifier`（`exact/approximate/gt/lt`）；明确 `claim_basis` 按内容实质编码（媒介归 `source_type`）；明确 `archive_status != original_archived` 来源在 `relations.link_status` 中的上限（建议不超过 `candidate`/`bounded_scope`）。

---

## 7. 最小复跑命令与尚未解决的问题

### 最小复跑命令（仓库根目录，PowerShell）
```powershell
# 完整核验（含本地 TAIHU_RAW 磁盘 SHA-256 校验，只读不写）
$env:TAIHU_RAW = 'G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\原始资料库（SP-07）'
python scripts/sp07d/verify_pilot_integrity.py
python -m unittest discover -s tests -v

# 无本地原档环境下的结构与复算复跑（对缺原档显式警告、不伪造哈希）
Remove-Item Env:TAIHU_RAW -ErrorAction SilentlyContinue
python scripts/sp07d/verify_pilot_integrity.py
```

### 尚未解决的问题（移交 Research Lead 裁决与 SP-07D-B/SP-08 跟进）
1. **未归档原件缺口**：`M03`（2022 白鹤防汛预案）及 `M05` 引用的《2022 年度上海市水利工程设施（泵闸）报告》仍未取得本地原件，制约江平/人字历史—现代边界连续性与人字三级圩管护关系的最终确证。
2. **历史原件自身冲突与缺账待人工裁决**：胜西中心河 `2.32 km` vs `3.23 km`（`ISS_004`）、表 2-3-1 与表 2-3-2 汇总差（`ISS_005`）、桑田 1976 拨款 vs 1977.11 施工起年及五河土方差（`ISS_002`）、周市兰泾站“国营单排”填 680 亩（`ISS_007`）、南尖角 `机-37` 单位（`ISS_008`），以及桑田北大荒排涝机泵原始产权（`ISS_003`）、周市“五定奖赔制”是否约束集体站（`NEG_003`）。
3. **SP-07C 遗留周市引用全量清理**：本小样本已整改 `ZS_REL_002/003/005/006`，剩余 `ZS_REL_001` 与 `ZS_REL_004` 须在 SP-07D-B 校验器落地及全量迁移时完成整改（`ISS_009`）。
4. **人工审核与正式生产准入**：需 Research Lead 审定 `CR_001`–`CR_006` 并对本小样本关键原图纠错（`ISS_006`）与当代替代案例（`X03`、`C1_2022`/`M12`）进行定向人工复核后，再决定 SP-07D-B 正式 schema 锁定与 SP-08 案例入库范围。
