# SP-07D-A Research Lead 验收与 v0.2 实施增补

2026-12-20 · 基线 `sp-07d-a-semantic-pilot@a6c8377b6eb9a2a7fd2084a978d57392dc66134d`

本文件是 SP-07D_SCHEMA_AND_METHOD_SPEC_v0.1.md 的有限实施增补；冲突处以本文为准。保留原 RD、v0.1、A 原始样本与报告。裁决：A 有条件通过；GO SP-07D-B，NOT GO SP-08 全量生产，待 B 及定向史料核验验收。工程可行性不可替代历史语义审核。

## 1. Lead 独立核查及研究价值

- A 基于 31d765509d694c1ed11bcc59f1a9a3e646e48756 正向增加一个提交、14 个新增文件。独立解析八个 JSONL 主集合（400条：12来源、23证据、87实体、48谱系、24 WM、30 WG、22关系、154观测），核查各表主键、来源、证据、实体、事实、核算单元及关系引用，未发现断链；未独立复跑 A 的 Python，也未重新取得全部原件、图像或双盲运行轨迹；原件哈希和目视核验、双 Agent 比对是 A 报告所述，不视为 Lead 人工核验。
- 独立从观测复算胜西四项资金之和35.66万元、1999含排在用产权（胜西1国/4集、更楼6国/1集、庙泾8国/0集）、庙泾含排电力345kW、周市88条唯一核算单元×指标×年观测；站点计数必须去重且限制共同断面与功能。桑田1976排涝机泵和1973–88灌溉名录不能拼成1999年断面。
- 22条关系原始状态为11 explicit/5 bounded_scope/3 candidate/3 contradicted，不是适配率或治理好坏，尚有下列修订。
- 案例优先候选：胜西1976子项目与1999产权剖面；桑田60年代投入收效甚微、1976/77改造（不得擅推失败原因）；周市两案1989–99功能分离核算与1999产权；特别提升江平1999–2000年联并达标、六村委员会设立、运行规则及费用分摊为机制案例候选（EV_C01）。它支持工程调整与治理组织响应，不证明后续绩效、也不证明2022/23历史对象同界。现代胜浦采购合同及锡北预案可作独立现代案例，不强配旧圩。合同仅约定未来履行、总金额覆盖B标33处工程，不能归入单圩支出。
- 关键原图转录纠错（浦塘1-30而非2-75、东明1995而非1992）仍须定向研究者核验原图；本轮不升级为human_verified。周市成本面板是名义成本而非统一收费、实际效率或因果；1996–99相同值只保留待检验解释。

## 2. CR_001–006 裁决

1. **采纳 CR_001**：source 增加 document_status（current/historical/draft/superseded/unknown；状态须有依据，不能仅因年代判定废止）及 epistemic_nature（plan/rule/contract/record/budget/gazetteer/other，可为数组以承载混合文档）。若整份来源混合性质，以证据片段/具体断言的性质为准；source_type 表示载体，不能单靠文件类型判断事实已执行。
2. **采纳 CR_002**：设施产权是时态属性/事实，非实体恒定属性。observations 增加 ownership_category（state_owned/collective/village_collective/private_or_market/mixed/unknown/not_applicable），保留 ownership_raw（国营、国有、村办等），unknown非零、not_applicable非未知。可冗余索引但校验同设施同时间同来源产权一致；不得把观测类别映射成具体机构或调度者。保留 conflict_issue_ids（数组）、currency、price_basis（nominal/real/unknown），单位与原值并存；金额/比率必须有一致口径和范围。旧 ownership_status_ref 迁移，保持映射。
3. **采纳并细化 CR_003**：WG 改用 actor_ids（已识别主体 ID 数组；无明确主体为空数组）；保留 actor_label_raw、actor_category（可空）、actor_identification（identified/category_only/unknown）、joint_action（true/false/null），在确证各方共同承担但无法拆分时用一条多人事实，不能重复把共同投入全部赋给各主体。若确有单独分项则独立事实；只有行政层级而无具名机构时可保存原文标签，不造具体机构。类别型产权只能表示产权类别，不能造“国营”主体节点；可明确身份的村集体组织另论。WG_002A/B 复核合并共同投入，WG_C01 按市/县/镇比例拆分数值而不猜拨付部门，WG_004 未知产权移至 observation/issue（不能当已成立 WG 所有权事实）。negative_relation_tests 正式作为测试集合，独立于关系事实、人工 fixture。
4. **采纳 CR_004**：WG claim_basis 增加 contract_record；WM assertion_stage 增加 contracted_pending_execution；observations.measurement_basis 增加 contract_amount（非expenditure、非实际支出）。将2026现状与2027–28合同服务期分别编码；建立B标项目实体（原文有据），合同金额作用范围必须是B标而非胜浦圩；单圩参与范围另以关系表达。若为整标承诺责任，不复制整标金额至每个对象。
5. **采纳 CR_005**：长表 JSONL 作主记录，自动派生宽表 CSV；每格保留证据、页码及行列锚点，必要时原图核验记录/允许流转的局部截图索引；不传整本未经授权的原件。观察表数值可分单元，不把整个表同一 Evidence ID 误当88份独立证据。
6. **采纳并细化 CR_006**：precision增加 season/half_year；value_qualifier（exact/approximate/gt/lt，必要时范围另字段），保持原表达和约数，不作精确值；claim_basis按断言实质编码，后见志书与原始制度原件的证据性质分别保留。未可回溯原件（包括M03）是候选或待核的制度覆盖，不能建立已确证实质关系；涉及反证但关键对象属性依赖M03时标条件性，而非无条件反证。来源已归档不自动代表所有语义成立。

## 3. 关系语义的关键纠偏（B必须处理）

v0.1 的 link_status 是连接的证据支持范围/强度，不是运行状态，也不是适配评价。增设 relation_basis（formal_rule/contract/recorded_action/resource_record/ownership_record/retrospective_account/analytical_hypothesis/other；组合证据可数组）与 realization_status（prescribed/contracted/planned/reported_action/reported_outcome/unknown/not_applicable）；formal_rule 与已签合同可确证文本中明确的指定责任（explicit），但 realization 仍为 prescribed/contracted，绝不视为实际履行。bounded_scope 只用于上位制度明确覆盖对象类别/区域但未明确点名该对象/任务的适用范围；若适用本身不确定则 candidate。不同实现状态和时态不得混成同一已实现关系计数。
- REL_D_016：已归档锡北具体具名防汛预案可确证指定对象的规定职责，explicit + prescribed；不等于实际调度执行。REL_D_011：explicit + contracted，合同范围与当前状态分离。
- REL_D_015：2000年史料称利用青松大控制水闸，不充分证明2023江平仍属该导则的二级适用范围。当前改 candidate，除非补足当代对象分类与适用证据。REL_D_014 的市级规定应指向区域/类别，不能暗示已明确适用某微观对象或已实施；将上位规则与单圩候选分别存放。REL_D_022：M05适用范围明示一级/二级，但人字2022三级身份依赖未归档M03；只能得“若确属三级则不得直接适用”的条件反例，移负例/候选待核，不列确证矛盾。
- REL_D_021：1950行政归属与1983—99水力单元不能直接对照为同一时点空间矛盾，移负例或候选问题；contradicted 只用于相同对象、命题、时期有可核查反证。REL_D_020 阻断机械行政下推，但不能证明1950实际水力覆盖，scope明确该否定仅为行政适用推断（若无直接适用证据，放负例）。REL_D_017统一计价为假说，不能当观察值本身证据所证明关系。
- WG_018 拆1975套闸启闭/收费、站级规定与1980后年度经营责任制；时态不得把镇志记述截止年当制度终止。WM_005/WG_005/REL_D_004 及桑田observations区分建站年、名录覆盖期和确证运行断面；空废除年不等于每个年持续在用。WM_C01/OBS_C_001的面积对应1999年末，不能与2000建成时精确边界视同；REL_D_010委员会设立是事件，规则有效期另记未知。
- 以上是最小重点复核项，B迁移应将原ID、旧值、新值、判定依据写入变更日志，保留A目录原始数据不动。在无法查原件时降级或明确标记，不补造；若裁决需要进一步史料支持，请报告而不是猜测。

## 4. 对“适配性结果表征”的增补

Relation 是证据关联，不是 fit。暂增加一个非强制小样本派生 assessment 表（不强制八表全面扩张，CSV即可）。最少字段 assessment_id, case/entity_id, task, time, dimension（spatial / functional / coordination / multi_objective）, criterion_text, observed_arrangement, judgement（supported / tension / mixed / indeterminate）, relation_ids, evidence_ids, realization_status, scope_note, reviewer_status。必须先明确该任务所需条件才判断，不能靠有关系/无关系或主体多少评分。specified formal alignment 与实际执行及绩效分离；已证据的任务/资源/规则适配不外推整体有效性。每类仅选有充分证据的案例试写2–4条；证据不足保留 indeterminate。江平可展示跨村联圩与委员会的结构响应，桑田历史“效果甚微”可展示有投入但结果报告不足以归因。不必强行给每个案例每个时期填满。暂不定义综合指数、排名、独立绩效因变量或因果回归。局部比率仅在独立完整分母和统计口径明确时计算，如功能过滤产权构成；不称适配率。

## 5. SP-07D-B 执行与验收（Codex）

从本增补提交另建 sp-07d-b-validation，保留A样本，新增 `data/sp07d_v02/`、`scripts/sp07d/`、`outputs/sp07d/`、`tests/` 和 `docs/SP-07D_B_REPORT.md`。先实施v0.2 schema/迁移和变更日志，再实现通用结构校验与口径复算。Python标准库或Pydantic任选，记录依赖版本、输入和输出路径、可运行命令；不搭Web或数据库。
- A 的轻量脚本已能测试固定样本，但仅time.kind/precision不验证起止关系、不能全面检查必填字段、合成fixture只检查隔离而非真正逐个拒绝，且依赖观测ID前缀筛选特定案例。B重建可复用 schema validator，不必删除A脚本。对类型、枚举、必填、主键/外键、时间合法性、证据链、来源可回溯性、review标记、时态和范围、unknown≠0、状态/任务/单位/币种/分母可比维护结构校验、可审计语义警告（机器不能替代史料审核）。
- 可复现派生：证据覆盖表（按真实时态/任务/范围，不把unknown算完整覆盖）、责任/关系矩阵（显式文本责任、制度适用、候选、实际行动分别）、类型化网络节点边表（仅据真实实体与事实，候选/反例隔离）、双线时间轴、同口径量化剖面箱（投资、1999站点构成、1989–99面板；独立去重，不依据ID前缀判定含排）。每个输出保留原始IDs/时态/证据范围；图表从派生数据计算，不硬编码; 先输出可编辑CSV+最小静态SVG/PNG原型，避免为美化扩大任务。
- 运行固定值断言作为回归测试，不用于构造结果。测试35.66、胜西1/4、更楼6/1、庙泾8/0和345kW、88点完整；检查重复观测不能重复数站、冲突不得平均、桑田混期不入1999比较、B标合同金额不得归单圩；对3个合成违规fixture逐个测试确实被拒绝；对真实负例建立语义审查测试与日志，不能以同地同期自动生成边。绕过源档可运行结构/数值检查，但需明确说明未重哈希、未核验原图；若路径提供也必须报告每个缺文件/未映射来源，不暗示全部已核。
- 无需再做大规模Agent模型评估。本轮双盲5组的改进线索有价值，缺独立完整保留的样本和计时日志，不报告准确率或将20–35分钟估计当实测。若时间允许，保留少量独立编码样本、差异及实测修订时间；不阻塞核心B。
- B交付需报告完整分支SHA与基线SHA、文件、实际测试通过/失败结果和未解决项；不要合并main。A原件/人工复核仍待Lead定向确认，不能自动升级human_verified。B之后再作SP-08正式案例/生产范围裁决。