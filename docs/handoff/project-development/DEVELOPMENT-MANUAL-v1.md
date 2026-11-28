# 论文写作助手开发手册 v1

本页收录开发手册的 Agent 契约及 11 月 27 日交接修订。最新实施结论见[迁移台账](FRONTEND-MODULE-MIGRATION.md#当前状态)。

## Agent 与模块契约

红枫宿主管理论文任务的预检、授权、模型调用、预算和恢复。功能模块拥有自己的数据、版本和业务规则，声明何时向哪个调用提供约束、证据或工具。作者从独立页、总对话或后台任务发起同一写作操作时，使用同一套选材和采纳规则。新组件在所属模块定义接口，在宿主装配处登记。根目录对话的执行路径为 `app.py → agent_runtime → redmaple_runtime → agent-base/src/paperpilot-worker.js`。[宿主装配](../../../app.py) · [运行宿主](../../../paperpilot/services/agent_runtime.py)

AI 提议的写作修改依次经过任务提交、材料授权、实际调用、候选审阅和所有者提交。交付时还要从下游模块读回新版本。开发前按目录 ID 查清楚上游对象、适用阶段、消费者和正式写入者。[写作主线与模块依赖](WRITING-MODULE-DEPENDENCIES.md)

| 接入位置 | 运行时与模块的接口 |
|---|---|
| 提交对话任务 | 总对话与模块专题调用论文级 `POST /api/projects/{id}/agent/preview` 和 `/runs`。发送预检指纹、会话、目标和授权由宿主绑定。红枫管理预算、取消、调用回执和恢复，REQ-014 解析提供方。 |
| 提交固定格式任务 | 保留领域模块现有 API 和作者预检。所有者以 `ModuleTask(module, title, purpose)` 标明任务，通过 `text_turn` 或经授权的媒体适配器提交一次红枫运行。输入、输出协议、审阅及落盘仍由所有者定义。分片和逐项任务对每次发送分别授权校验和记录。 |
| 启用专项任务 | 模块可注册 `TaskProfile`，声明稳定 ID、修订、提示、材料发送说明和所属工具。`select(scope, instruction, explicit)` 返回本次可用的工具名或 `None`。子页可用 `task_modules` 点名一个或多个模块，对话可由模块识别作者指令。两种方式都经过预检。专项提示和工具绑定本次主任务，委派和二次调用按各自获准的输入工作。 |
| 提供约束或证据 | `InputProvider` 声明稳定 ID、修订、用途、消费者及适用的 `stages`、`tasks`。所有者通过 `read(conn, TaskScope)` 返回 `ModuleInput(references, content)`，引用携带对象身份和版本。作者确认的要求标为 `constraint`，供核对论据的材料标为 `evidence`。约束冲突时列出相应对象和版本，交作者裁定。可选材料缺席返回 `None`，必需材料缺失由所有者说明原因。 |
| 选择当前写作材料 | 各入口使用同一论文、章节或文件、选区及作者显式选择。`TaskScope` 已有 `file_path`、`selected_ids` 和 `targets`。局部写作还须把选区交给负责选材的所有者，供其匹配名称、别名和适用版本。宿主按实际消费者组装，每次请求中的同一份模块材料只注入一次。作者和 Agent 看到的材料引用同一对象版本。 |
| 指定对象 | 子页通过 `task_modules` 选择模块，并可用 `module_targets` 传入该模块的 `{id, version}`。由 `register_target` 登记的所有者读取器核对论文、对象和指定版本。固定目标时只发送该对象的投影。结果、图像、PDF、内容历史和恢复副本已有实现。 |
| 限定专题范围 | 需要专用工具、只读讨论或隔离发送时注册 `Policy`，声明用途、修订、材料准备、允许的工具及复核函数。结构大纲、学徒研究和匿名结果分组各自拥有策略。稿件分片、逐项引文和云视觉沿用各自审批的最小发送范围。 |
| 组装实际请求 | 主轮用 `turn`，委派用 `delegate:<专题>`，工具内调用用 `tool:<工具名>`。宿主按该次调用的实际阶段、用途和消费者，从原授权范围选择材料。子任务切换阶段时重新匹配。待发送的材料或接收方超出原授权时，先重新预检并取得授权。发送前和返回后校验本次材料的版本、授权和指纹。 |
| 提供工具 | 模块以现有 `get_tools()/register_provider` 声明参数、读操作或候选副作用。检索、计算、编译、导入和渲染继续使用所属模块的确定性服务。工具返回来源、版本与结果。工具内的模型请求使用宿主分配的调用通道，共享父运行的授权和预算。 |
| 人工审阅与写入 | 模块以 `agent_actions.register_operation(adapters, name, title=…, preview=…, apply=…)` 登记操作，`module_proposal` 卡片展示差异。作者采纳时，在提交事务内复核原预览、候选已用来源的版本和授权，以及目标基础版本。正式版本、历史和回执一起生效。同一请求重试返回原回执。直接编辑、对话采纳和批量导入均经目标所有者写入。 |

**候选实际用了哪些材料。** 生成候选时固定原运行、截至此时的模型调用和工具读取，以及实际使用的来源 ID、版本和授权范围。候选展示和采纳共用这份记录。已用的当前版材料换版或撤权，须指出受影响来源并阻止旧候选写入。作者指定历史版本时，复核所选版本的可读性和授权。仅新增未用材料时，目标和其他依赖仍有效的候选可正常采纳。旧候选按留存的原协议和快照回查。

**草稿怎样变成正式版本。** 派生草稿继承原运行及调用、读取的截止位置。正式提交时，所有者在同一事务内把这些记录关联到新版本。本次写入取代的具体目标旧版留作历史基础，其他已用来源按各自的版本语义持续复核。作者从当前正式对象重新预检并生成时，新草稿绑定该轮材料。可复用 `bind_artifact_run`、`inherit_artifact` 和 `review_artifact`，正式成果的缺口见下表。[来源记录与复核](../../../paperpilot/services/agent_module_context.py)

**固定任务与恢复。** 所有者在持久化结果的事务内调用 `link_output` 或 `link_candidate`，用 `register_recovery` 登记原回执的回填函数。建论文前的批次另提供 `check_scope`。结果不明时走所属模块对账。

**审阅界面。** `describe_artifact` 返回该版本实际使用的模块、对象引用和复核原因。模块可用 `InputProvider.display_reference` 为自己的来源提供显示名和版本链接，用 `workspace_catalog.register_artifact_links` 登记成果的回查入口。大纲草稿按这个接口显示材料。手工编辑待审草稿时，所属模块把原运行的依赖继承到下一版。[人工审阅接口](../../../paperpilot/services/agent_module_context.py) · [成果回查接口](../../../paperpilot/services/workspace_catalog.py)

**正文采纳。** 对话草稿调用原卡片 `/decision`，在 `application` 中提交请求 ID、文件基础版本、UTF-16 选区、插入或替换及重新定位选择，并附当前文件路径与内容哈希。编辑器写正文、记修订和候选决定共用事务，界面按返回的版本回执更新。旧客户端的决定记录仍按原协议读取。后台多文件写作继续走原分项采纳 API。

**接入验收。** 用隔离论文和至少两个独立的材料提供方检查组合。对同一选区、显式选择和授权，核对各入口实际发给模型的内容与版本，并检验只适用于一个消费者的材料。覆盖提供方缺席、用途或阶段变化、换版或撤权、跨论文、恢复及作者采纳。写入后从真实消费接口读回对象和来源。前端联调按[前端测试授权](FRONTEND-BASELINE.md#前端测试授权)执行。

候选可用 `source_refs` 引用明确选择的来源。来源模块通过 `agent_actions.register_source(kind, validate)` 接收当前论文和引用，在创建、预览与采纳时校验其对象、版本及授权。修改输入或任务声明的语义时提升接口修订。发送预检可查看实际模块内容、用途和版本。

以起草方法段为例，大纲模块提供本章目标，术语模块提供当前论文的定义。两者都声明适用于 `tool:write_draft`，红枫便将两份材料及版本放入实际起草请求。要增加一组适用于起草的写作规则，在新模块声明同一消费者即可。

[任务声明](../../../paperpilot/services/agent_task_profiles.py) · [固定任务与恢复](../../../paperpilot/services/agent_module_tasks.py) · [专题策略](../../../paperpilot/services/agent_policies.py) · [材料与产物](../../../paperpilot/services/agent_module_context.py) · [术语示例](../../../paperpilot/services/terminology.py) · [工具](../../../paperpilot/services/agent_tools.py) · [候选示例](../../../paperpilot/services/structure_integration.py) · [模块迁移表](AGENT-INTEGRATION-UPDATE-PLAN.md)

### 六处交接修订

**规范已修订，六处代码待修复。** 优先处理正文采纳，旧候选能把已更正的数值写入正式稿。下表的现象来自同一源码基线的隔离论文复审，涉及模型发送的用例使用本地替身。最后一列是修复后的验收条件。工程分工已写入红枫宿主和各功能模块的现行开发包。[实施顺序与模块分工](WRITING-HANDOFF-REMEDIATION.md) · [六项复现及证据](WRITING-MODULE-DEPENDENCIES.md#已复现的交接偏差)

| 修改位置 | 为什么改 | 接口怎么改 | 怎样验收 |
|---|---|---|---|
| 后台候选 → 正文。[context_snapshot_current](../../../paperpilot/services/context.py) · [candidate_payload](../../../paperpilot/services/ai_jobs.py) · [decide_candidate](../../../app.py) | 发给模型的校正值从 12 更正为 8 后，旧候选仍能写入 12。只新增未发送的语料反而会阻断采纳。 | 送模、显示候选和采纳共用实际来源清单，逐项复核版本与授权。编辑器在写入事务内另验目标文件基础版。 | 已用来源更正或撤权后无法写入。只新增未用语料时可采纳。目标文件被另行修改时报版本冲突。[语料对照用例](evidence/writing-handoff-20261127/corpus_adoption.py) |
| 大纲、术语 → 写作选区。[build_ai_context_snapshot](../../../paperpilot/services/context.py) · [read_outline](../../../paperpilot/services/outline.py) · [术语提供方](../../../paperpilot/services/terminology.py) | 跟写同时收到新旧章目标，漏掉中文句中的“相位裕度”，重复英文定义。相同选区的对话还带入了无关术语。 | 由大纲模块选择当前正式结构，仅有旧文本大纲时回退。术语模块按选区、名称、别名和显式选择返回适用定义，各入口共用。 | 用同一段中英混合正文核对实际请求。适用定义各一次，章节只有当前要求，未选且无关的术语缺席。只有旧大纲的论文仍能写作。 |
| 节点建议、Traceify → 正式大纲。[decide_candidate](../../../paperpilot/services/outline.py) · [apply](../../../paperpilot/services/structure_integration.py) · [成果来源](../../../paperpilot/services/agent_module_context.py) | 节点建议采纳后丢失已用术语等来源。Traceify 保留了来源，却把刚取代的旧大纲也判为过期。 | 两个入口都继承候选的原运行及两种截止位置。标出此次取代的目标基础版，保留其历史记录和其余来源的复核。 | 新大纲提交后可立即继续工作，能查到旧目标版。随后修改已用术语，两条路径都能指出受影响的对象和版本。 |
| 稿件导入 → 论证图 → 大纲、引文审查。[_write_logic](../../../paperpilot/services/manuscript_apply.py) · [read_graph](../../../paperpilot/services/logic_graph.py) · [list_linkable_resources](../../../paperpilot/services/outline.py) · [dependencies 与 analyze](../../../paperpilot/services/citation_support.py) | 导入节点已在正式图中，大纲关联和引文分析仍读旧表。对话采纳会额外同步，同一节点在两个下游都可见。 | 论证图所有者提供当前节点及版本。大纲关联、引文的依赖计算和分析读取同一投影，旧图的兼容读取归所有者。 | 分别从直接编辑、对话采纳、稿件导入提交节点。两个下游都能按同一节点 ID 读回当次内容。[下游读取对照](evidence/writing-handoff-20261127/import_handoffs.py) |
| 稿件导入 → 术语版本。[_write 的术语分支](../../../paperpilot/services/manuscript_apply.py) · [edit_term 与 history](../../../paperpilot/services/term_comparison.py) | 导入直接更新术语行。替换得到 v2 后，历史只读到 v2，新定义缺少稿件片段。 | 扩展术语所有者的写入接口以接收稿件来源。在原导入组事务内校验基础版、保存旧版和带片段的新版，并登记回执。 | 从术语历史读回 v1、v2，新版可定位来源与片段。同请求重试只返回原回执，组内失败一起回滚。[版本与来源用例](evidence/writing-handoff-20261127/import_handoffs.py) |
| 主任务 → 跨阶段委派。[delegate](../../../paperpilot/services/redmaple_runtime.py) · [invoke_model](../../../paperpilot/services/agent_runtime.py) · [bind](../../../paperpilot/services/agent_module_context.py) | 两个阶段限定的测试提供方复现了扩展接口缺陷。转入第二阶段后，子请求仍收到第一阶段材料。 | 子任务向宿主交付实际阶段、用途和消费者。宿主在原运行的预算和授权内重新选材，超出范围的发送须重新预检并获授权。 | 用两个分阶段提供方验证同阶段、跨阶段、可选提供方缺席。第二阶段只取其适用材料，超出原授权时在发送前停下。[委派复审](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#需要整改的接口) |

根目录前端、红枫运行、REQ-014 提供方和各模块原有业务入口继续作为开发基线。创新点、阶段规划、论文设置、文风和其他提供方沿用各自声明，公共接口变更时按依赖表回归受影响的消费者。

**另外两类接口有源码证据，运行表现待验。** 配置页已有格式检查报告，宿主目前只登记有效偏好。让 Agent 审阅报告时，应由格式检查模块提供带版本的只读视图。稿件导入替换题录链接、调用大纲私有写入方法，以及 OA 确认写语料，均需收回到相应所有者的事务内接口，并保留原有回滚与重试行为。[静态核查与代码位置](WRITING-MODULE-DEPENDENCIES.md#需要特别辨认的接口)
