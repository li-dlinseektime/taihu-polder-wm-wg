# SP-07D | WM–WG 重建、关系编码与实证分析规范 v0.1

2026-12-20 · Research Lead · **候选实施规范（待小样本校准）**

基线：`sp-07c-reconstruction@ae27ad5d1dc83606cee3ca7f32b3e1bc60241c80`。本文件不修改 RD、既有历史原件、SP-07B/C 记录或主分支，不预设最终案例和所有指标。SP-07C 是数据预测试 v0.2，本文件版本号是首次正式语义规范 v0.1，两者勿混淆。

## 0. 阶段裁决与交付范围

- **GO**：在现有真实资料基础上建立正式编码方法；采用事件级过程追踪、跨期/跨案结构比较及口径一致的局部量化。
- **Conditional GO**：历史—现代连续性、微观对象级配对、实际绩效检验，按各材料支持程度分别判断。禁止从相同名称、行政归属、近似面积推断边界未变。
- **Not GO**：当前直接批量编码全部圩区、将原型矩阵当实际治理适配率、合成适配指数、无证据归属网络边、以计数或产权代理治理权力、跨口径效率排名。
- SP-07C 的 107 条历史重建引文经本轮独立复查，在归档 X01/X02/V01/V02 的 SHA-256 和原定位内均通过去空白/分段子串匹配；此项只确认可追溯性，不等于语义、数量、关系或历史真实性已人工验证。28 条周市证据仍需按 PDF 原图复核关键表格。
- 07D 不要求一次完成正式数据生产，而要交付：①小样本语义迁移；②证据/关系分开的分析原型；③可复现校验；④当代资料兼容性；⑤作出正式生产的进入裁决。

## 1. 研究语义：我们究竟在重建什么

既定论文保持太湖流域长时段历史叙事，重点实证为近现代工程与治理转型，并以当代典型材料衔接。WM（water management）处理具体水问题、设施组织和行动；WG（water governance）讨论围绕这些需求的主体、权责、资源、规则及协调机制。两侧应分别可读，又可依据对象、任务、时间和证据连接。研究焦点不是证明某种制度天然更优，而是解释水力管理单元及任务发生变动时，治理安排有哪些响应、延续、分层或张力。

| 分析维度 | WM：重建对象 | WG：重建对象 | 可检验的连接 |
|---|---|---|---|
| 空间 | 水力控制单元、边界、嵌套、工程受益范围 | 法定/事实管辖范围、责任覆盖 | 覆盖、跨界、嵌套、职责适用范围 |
| 组织 | 设施、网络、功能分工 | 主体、组织层级、产权与角色 | 建设/管理/产权/运行的具体关系 |
| 功能 | 排涝、防洪、灌溉、调水、水环境等需求 | 任务责任、决策权限、协作规则 | 每项任务与特定责任/权限的对应 |
| 运行 | 维护、启闭、调度、工程调整与事件 | 执行主体、协调、资源、激励、监督 | 规则适用与实际执行分别比较 |
| 演变 | 工程重构、对象变化、设施退出/升级 | 责任转移、筹资方式、制度调整 | 时序与有证据的响应/张力 |

不把工程组织当作第三个独立研究对象；它是 WM 侧的设施系统关系，亦可作为 WG 规则的指向对象。IWRM 保留为讨论多目标治理的解释视角，不强制历史材料符合当代概念。

### 1.1 分析单位与尺度

最小可比较研究单位是 **具名水力对象或工程/治理事件 × 有效时间 × 具体水管理任务**。不是一个镇、一个朝代或一个文献段落自动对应一个观测。以圩/联圩为核心对象，项目、泵站、闸、堤、河段作为嵌套单元；村、乡镇、公社、县、流域机构作为行政/治理对象，不能混同为一张空间层级树。工程事件可发生于上位辖域，但不能无条件赋给下位圩。

历史预测试的 1949–1957、1958–1970、1971–1979、1980–1999 是初始比较窗口（分析派生变量），不等同各案真实的同步制度节点。先录事件时间与规则有效时间，后生成窗口；保留 1949 前背景、2000 年后当代及未知时间。只有长时段资料不必进入微观数据库。真正的转型前后比较，须明确对象谱系与各案变动节点。不能将一条跨期综述硬塞入首年所在时间桶。

## 2. 数据模型：轻量、可扩展、可追溯

逻辑模块六个：Evidence、Entities & Lineage、WM、WG、Relations、Observations。实施先用 UTF-8 JSONL（列表和空值原生表达），再自动导出 CSV 用于核验/分析；数据量不要求独立数据库。推荐 Python + Pydantic 或等价 JSON Schema 验证；不要求新平台、RAG、向量库或 Neo4j。实体/时间/关系语义由下述规范决定，不由模型实现自行发明。

建议文件：`sources.jsonl`、`evidence.jsonl`、`entities.jsonl`、`lineage.jsonl`、`wm_facts.jsonl`、`wg_facts.jsonl`、`relations.jsonl`、`observations.jsonl`；可另存 `migration_map.csv` 和 `issues.csv`。八个记录集合是六个逻辑模块的轻量实现建议，不是研究规模扩张。共享 ID 稳定、不可复用，不能以名称/行序为唯一键。JSONL 每行一个记录对象，空值为 null，不以 0 填缺项；多值采用数组，不在字符串中藏分隔符。拆分记录须保留旧 ID 映射。

### 2.1 通用时间、来源及审核元数据

- `time`：对象含 `kind`（event / validity / observation / unknown）、`raw`（原文时间表达）、`start`、`end`（ISO 年/年月/日期字符串或 null）、`precision`（year / month / day / approximate / unknown）。区间只在原文支持时表达；近似范围不可伪精确。某年事件 start=end=该年；长期规则可 open end；未知保持 null。史书出版年、回顾事件年、统计断面年不可互代。
- 一条原文跨多年包含多个事件/规则/统计时，提取为多条事实共享证据；一个确有持续期的事实保留区间。不能仅凭时间范围让其自动覆盖每年或强行归入一个时期。多窗口归属需根据事件、有效期或观测语义选择；区间不确定的保留待判。
- `review_status`：unreviewed / agent_checked / human_verified / rejected；`verification_note`。程序校验通过另记，不自动升级为 human_verified。
- `evidence_ids`：可追溯的证据 ID 数组，非空（关系候选可引用候选两侧证据但不得声称事实成立）。保留原记录 IDs。独立 Agent 同意不等于独立史料证实。
- `scope_note` / `uncertainty_note`：明确对象/尺度/时间限制；可为空，但存在限制时必须填。所有派生表继承审查和口径标签。

### 2.2 Evidence（原始证据与材料清单）

| 记录 | 最小字段 |
|---|---|
| sources | source_id（遵循原档案 ID）、title、source_type（gazetteer / official_rule / plan / operation_log / table / map / research / other）、publication_or_issue_date、locator_uri（原始发布链接或档案逻辑路径）、archive_status（original_archived / readable_not_archived / index_only / unavailable）、sha256（未取原件为空）、source_family_id（同本镇志/同报告等共源）、notes |
| evidence | evidence_id、source_id、locator（页/段/B块/表行列/图格，同时保留原文印页与PDF页区分）、excerpt（最短充分原文或表格转录）、medium（text / table_cell / map / image）、extraction_method（text / visual_transcription / OCR）、quote_check（exact_segments / visually_checked / partial / unchecked / mismatch）、review_status、verification_note |

来源层的 SHA-256 必须是 64 位真实校验值，未取件不得用伪 hash 或占位。OCR 或人工转录须存原图页/表格格位；同一来源的多段原文不是独立来源。对现代文件分别记录现行/历史/草案、计划/验收/运行的证据性质。原始材料继续放私人 Drive/本地归档，Repo 只存必要来源元数据、结构化事实、短引文、程序和允许流转的小图；不重复提交整本未经授权的原件。

### 2.3 Entities & Lineage（对象身份与变动）

`entities`：entity_id、label、entity_type（polder / polder_group / facility / hydraulic_network / project / administrative_area / actor / accounting_unit / other）、subtype、aliases（原名/异名与证据，不假设同名同对象）、evidence_ids、review_status、scope_note。

`lineage`：lineage_id、from_entity_ids、to_entity_ids、relation_type（merges_into / splits_into / renames_to / administrative_transfer / hydraulic_membership / geographic_overlap / project_within / facility_serves / uncertain_continuity）、time、evidence_ids、assertion_status（explicit / inferred_candidate / uncertain / contradicted）、review_status、scope_note。

关系指向明确 ID，而非叙述字符串。行政归属、工程受益范围和水力范围分别编码；存在边界变化时建立新的时态范围或后继对象，必要时保留身份候选。不做伪精确 GIS。桑田 1959 年划入斜塘及 1963 年联圩不能混为同一事件；更楼乡的行政村归属不能自动证明更楼联圩的水力归属。

### 2.4 WM 事实

| 字段 | 定义 |
|---|---|
| wm_id、case_id、entity_id | 可定位的水力对象、设施或项目；case 是组织分析的容器，不是实体主键 |
| task | flood_defense / drainage / irrigation / water_level_control / water_exchange / water_quality_ecology / maintenance / navigation_conflict / multi_objective / other；必要时多任务拆分或列出明确副任务 |
| fact_type | spatial_structure / facility_status / engineering_action / operational_action / management_need / event_effect / standard_target |
| time、scope_note | 见通用规则；工程作用范围必须区别行政覆盖 |
| assertion_stage | recorded_as_existing / designed / planned / as_built / operating_reported / outcome_reported / unknown |
| statement、evidence_ids、review_status | 一条最小但有意义的断言；原文数值进入 observations |

防洪、排涝、灌溉等是管理任务；联圩、泵闸、治理机构、财政分别是设施/行为/主体/资源维度，不能混成同一个排他任务分类。WM 可出现运行结果或问题，但不自动产生 WG 的角色关系。

### 2.5 WG 事实

| 字段 | 定义 |
|---|---|
| wg_id、case_id、actor_id | 行动或规则中的实际主体；主体层级保存在实体属性，不由名称包含“国营”“苏州”等关键词推断；原文不明的主体用 null 并说明 |
| governed_entity_id | 已知治理对象；若尚无具名圩落点，则指向明示适用的行政辖区/站组或 null，严禁猜填 |
| task | 与 WM 任务词表一致；不明记 unknown（WM 侧亦允许 unknown）；任务不明确不得建立直接配对 |
| role | decides / regulates / funds / contributes_labor / constructs / owns / operates / maintains / coordinates / supervises / accounts / bears_cost / other |
| mechanism | 规则、财政补助、集资、承包、收费、日常值守、协同等原文有据的机制；可扩展但保留原始表述 |
| time、scope_note | 明确法定、制度、实际执行对应的有效时段/范围 |
| claim_basis | formal_rule / recorded_action / ownership_record / financial_record / retrospective_account / inferred_candidate |
| statement、evidence_ids、review_status | 不得把产权当运行权、筹资当调度权、规定当实际执行 |

一条文本既描述工程又描述组织时，允许同一 evidence 支撑一个 WM 事实和一个或多个 WG 事实，而不是“BOTH_MIXED”直接算一对关系。角色不同须拆分。例如同一项目县拨款、社队投资、群众出工分别编码。原文未明示谁负责日常运行，则保持未知。

### 2.6 Relations（WM–WG 分析关系）

`relation_id`、`wm_ids`（非空数组）、`wg_ids`（非空数组）、`relation_type`（task_responsibility / resource_support / facility_ownership / construction_delivery / operational_rule / coordination / response_to_problem / other）、`link_status`（explicit / bounded_scope / candidate / contradicted）、`time`、`scope_note`、`evidence_ids`、`rationale`、`review_status`。

- explicit：两侧证据**明确指向同一任务、对象/可证明的子项目和有效时期**，且文本支持所称角色或机制。共现本身不成立。一个文本可以支持双侧关系，但不自动编码多条未明示关系。
- bounded_scope：上位制度明确覆盖相关对象类别/辖域/时段，但无该对象执行证据；保留制度适用限定。
- candidate：时间/地点/任务接近，存在合理假设但缺直接连接。保留待查，不参与正式机制成立统计。
- contradicted：材料显示拟议关系被相反证据否定或存在冲突；原文冲突另在 issues 中记录。没有资料不产生 contradicted 或“无治理”边。
- 时间序列和对象谱系可分别由适当事实/lineage 生成；SP-07C 六类关系是探索性标签，此处不强行将其原样保留为互斥类型。证据缺口属于审计结果，不是事实关系。
- 不要求每个 WM/WG 事实强行成对。明确缺少一侧、任务不匹配、对象不明的事实仍可用于历史叙事。

### 2.7 Observations（数值与比较口径）

`obs_id`、`entity_id`、`associated_fact_ids`、`metric`、`value`、`unit`、`time`、`measurement_basis`（design / actual_reported / inventory_snapshot / expenditure / cost / charge / target / unknown）、`scope_entity_ids`、`function_mode`（drainage_only / irrigation_only / combined / not_applicable / unknown）、`population_or_denominator`、`accounting_unit_id`（适用时）、`status_at_observation`（active / inactive / unknown / not_applicable）、`evidence_ids`、`review_status`、`notes`。费用另保留 nominal/real、货币、价格基年（若有）；不能从作业成本推断水费/经营效率。精确原始值和单位保留；换算另记公式、原值和派生字段。

比较要求任务、功能、统计时态、空间范围、设施状态、计量口径及分母可比，统一后才计算比率；不能统一则分层呈现或标为不可比。泵站逐站名录按设施记录重建，再由脚本筛选、汇总，而非硬编码总数。缺失/归属未知与真实 0 分开。数值争议保留两条原始断言和争议 ID，勿擅自平均。

## 3. 三个真实示范（技术验收用，不是完整最终数据）

### A. 1976 胜西联圩北部 5000 亩治理项目：项目尺度的直接关系
原件 V01 B42。独立对象：胜西联圩（全圩 11217 亩）与北部吨粮方项目（5000 亩）；建立项目嵌套谱系。WM：中心河、生产河、圩堤、机房等工程建设。WG：县补助 11.21 万元、社队投资 7.95 万元、生产队集资 11.50 万元、社员自筹 5.00 万元。合计 35.66 万元，四项分别约 31.4%、22.3%、32.2%、14.0%（四类来源，不能机械称为四个独立行政层级）。同一项目内确证 resource_support；不据此推断运行或调度权。中心河长度 B42 为 2.32 km，另一段载 3.23 km，保留冲突。治理后抗雨量 181 mm 是志书记载项目标准/效果，非独立实测全圩表现。

### B. 桑田排涝站与村办灌溉站：同现不等于关系
原件 X01 B141 表列北大荒排涝机泵 1976 年 8 月竣工、服务 2650 亩，产权未标明。X01 B178–181 的四条桑田村办泵站名录记灌区面积；X02 B28 可用于双田/桑田异名核验。这些条目不得合并为同一站，不得把村办灌溉站产权赋给排涝机泵；站名不足时保留独立表行实体或候选。同一时期同圩记录可以出现在证据覆盖矩阵，但不能生成北大荒站产权的 explicit relation。斜塘 1950 年救灾制度也不得下推给 1959 年才划入的桑田。

### C. 周市更楼/庙泾的站点产权、功能、核算尺度
H00-03 PDF p.183–185（SP-05B 转录，07D 重点逐图复核）。更楼含排在用站国营 6、集体 1；庙泾含排在用站国营 8、集体 0（纯灌集体站不纳入）。胜西 1999 V01 B71–78 全部表列站 2 国有、6 集体；使用相同“含排涝”条件后 1 国有、4 集体。此处比较的是设施产权配置，尚非治理权责配置或绩效。周市 1989–99 排涝作业成本按联圩，灌溉成本按站记录；不能以 1999 站群反填 1989，也不能由相同名义价格推断统一收费。镇级承包规则不自动适用于所有产权站点。

### D. 当代兼容性测试
江平/人字候选优先：使用既有 2000 年历史材料、2022 白鹤防汛预案（M03 原件未成功归档，须保持状态）、2023 上海圩区规划与治理导则 M04/M05（已归档）。区分现状、规划、制度和实际执行；江平 2000 年与 2022 年面积近似仅是身份候选，2023 规划面积不能视为同界。若 M03 无法取得原件，可先使用可读正文标为未归档，仅做规则适用和候选关系；并用已有明确归档的当代具名材料做替代小试（报告说明选择理由）。不展开新的全域搜集。至少验证空间嵌套、现代多目标任务、正式规则与实际行动分离和跨期身份不确定性。

## 4. 正式研究分析方案（不以数据密度做代理）

| 方法 | 输入与输出 | 正式用途及边界 |
|---|---|---|
| A 证据覆盖矩阵 | case × 时间窗 × 任务；分别列 WM/WG 证据是否可见、范围、待核与缺口 | 审计材料可得性；同现不等于关联，不作适配结果 |
| B 关系/责任矩阵 | wm_id × actor/role；explicit / bounded_scope / candidate / contradicted，空为尚不知；保留 evidence_ids | 论文的机制分析；逐个任务/对象看职责、权能、协调配置。可讨论已证实失配，不以无记录论治理缺位 |
| C 类型化关系图 | 节点为实体、必要事件/任务；边来自 accepted scope 或显式关系；虚线表示规则/候选（区分样式），不同期分图或时间编码 | 解释多层级组织与资源机制，不能用网络中心性推断政治权力；图边可追溯到关系/证据 ID |
| D 平行事件—制度时间轴 | 真实 WM/WG 事件与规则有效时段、lineage（可比较对象清楚才对齐） | 近现代转型的地方路径比较；不要强行将事件同步或将晚期存量当早期存量 |
| E 同口径量化剖面 | observations 派生：联并规模、设施能力/构成、筹资来源、分功能名义成本等；保留分母与口径 | 定量支持机制解释，仅限定对象、时间与观测；成本非效率，设计标准非实测 |

关于“适配性”暂采用结构性、任务性的证据判断：①水力范围与治理覆盖，②明确任务与角色/权能配置，③相互依赖主体是否有协同安排，④多目标冲突是否有明确处置规则/行动。相关确证可作为局部适配的证据；证据缺口与实际治理缺位分开。对可证的冲突/规则缺失可进行定性判断；只有必要任务/范围分母独立、完整且同口径核实后，才探索局部覆盖比率。**不采用单一综合评分或案例排名**，不把角色频数当治理有效性；不无故放弃真实量化数据。机制响应分析可通过时序/原文证据梳理，不以时间领先自动推断因果。历史叙事与当代建议须各自注明证据与外推限度。

## 5. 实施策略与 Gate

### AGY：SP-07D-A，语义迁移与现代适用性小试
基于本规范独立迁移，优先 10–15 个高价值、异质证据片段（不是硬规定最终事实条数）：A/B/C 案例至少各含一个；新增 5–8 个当代片段（归档/未归档区别）。同时选取包含反例、跨期、上位规则、歧义、数表的样本。只从原始文本/图表和既有源清单取证，不重跑全部 135 条。重新拆分事实并落表；给出 migration_map、issues、关系依据和不连原因。另选 2–3 个关系不成立的反例写作负向测试；真实材料才称证据，人工合成测试必须单独路径标记 fixture。遇到语义无法覆盖时提交 change_request，不私自改词义。

### Codex：SP-07D-B，数据工程与可复现验证
在 A 的样本和疑问交付后实现轻量 schema/validator、派生 CSV 和分析原型；必要时先从本文写独立单测，后接样本。不得改变原始数据或偷偷补值。配置化输入路径、源清单与版本锁定；缺原件明确报缺，不伪造哈希。图表数据必须从结构化表计算，不硬编码柱值/时间线节点/边；每行记录输出来源 IDs。环境依赖与运行说明可复现；若外部原档未同步，能重跑结构分析及对缺源明确警告，源核验单独执行。优先 CSV/JSONL 和 Python 测试；不搭建 Web 服务。

最小测试条件：
1. ID 唯一、所有外键/数组引用可解析、每条事实证据可追溯；明示关系存在两侧且来源覆盖机制，不靠同 case/period/task 自动定 direct。
2. 事件、有效区间、统计时点不得混淆；跨期记录处理可复核，不把所有事实单桶硬分。未知时间不算覆盖。
3. 上位规则不下推；桑田前史、胜西北部项目范围、周市行政/水力错位有边界测试。
4. 设施产权对比在同一功能和状态过滤下重算：胜西含排为 1 国有/4 集体；两案全站与含排分列；北大荒未知非 0 或集体。
5. 资金合计 35.66 万元，保留原四项；周市同一单位和时期成本可从转录表复算；不补造缺失序列。
6. 关系引用必须使用真实 evidence IDs；既有 6 条周市不规范引用改为可解析引用或降级，不把页码字符串当 ID。
7. 证据覆盖与实质关联两套独立输出；未见证据、矛盾、候选、制度覆盖、直接成立清楚区分；图表不得以总体适配率或网络权力出现。
8. 自动单测通过不等于语义通过；至少让不同 Agent 独立编码同一组有限样本（可用 Helium 和 Neon），报告遗漏、错误关联、字段一致性、原文定位、人工修订时间。语义裁决必须回溯原文。模型比较是限时工作流试验，不是论文强制研究问题。没有人工核对基准前不得声称准确率。

### 进入 SP-08 的 Gate（Research Lead 裁决）
- 关键语义例证和负例均正确编码；验证器能捕获明显错误；
- 关键表数值/原图/来源经研究者定向核验，有明确冲突记录；
- 现代小试可表达时代差异而不把计划或规则冒充运行事实；
- 至少一个历史过程链、一个责任/资源关系、一个可信同口径数值剖面、一个现代任务/责任示例能够由数据复跑；
- 研究者确认哪些案例和材料可进入正式生产，哪些仅为背景或备选；未验证当代连续性时允许历史机制与现代案例分层讨论，不强配同圩；仍不能满足 RD 主线则回报真正缺口，不继续盲目扩大样本。

## 6. 版本与协作

本分支为 Lead 语义规范；AGY 从本分支固定提交另开 `sp-07d-a-semantic-pilot`。Codex 后续从 A 交付的固定提交另开 `sp-07d-b-validation`（或在明确隔离时先提交独立验证器分支）。只新增07D产物，建议 `data/sp07d_pilot/`、`scripts/sp07d/`、`outputs/sp07d/`、`docs/SP-07D_A_REPORT.md`。不在 main 或 07C 分支上改写历史。每个 agent 回报仓库、分支、完整 SHA、基线 SHA、文件清单、实际核验/未核验范围、最小复跑命令/依赖和未解决问题。Lead 验收后才决定合并。当前规范是待试验的候选，不假称已执行或已人工审核；任务 A 的反馈回流后允许窄范围改版。
