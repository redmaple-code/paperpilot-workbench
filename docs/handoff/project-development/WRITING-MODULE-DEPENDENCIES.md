# 功能模块与论文写作主线的依赖

2026-11-27 · 根目录开发基线。**总对话、独立子页和后台任务共用红枫执行。** 本表追到对象版本进入的实际调用、作者采纳后的写入者及下游读回。隔离论文复现的六处偏差已写入现行开发规范，代码修复待验。[开发手册的修改位置、原因与验收](DEVELOPMENT-MANUAL-v1.md#六处交接修订) · [复现证据](#已复现的交接偏差)

本文是跨模块开发的依赖索引。改一个模块，先找它的目录 ID，顺着该行的上游和消费者检查影响。37 行与宿主目录逐项对应，共覆盖 26 项现行需求。REQ-012 的三项职责已分别归入 REQ-022、023、024。两种前端共用这些边界，产品入口为 `/#chat`，独立页为 `/modules/<ID>?project=<论文ID>`。[目录定义](../../../paperpilot/services/workspace_catalog.py) · [开发手册](DEVELOPMENT-MANUAL-v1.md#agent-与模块契约) · 需求所有权

## 一篇论文怎样走过主线

| 时刻 | 上游交给下游什么 | 哪个动作改变正式状态 |
|---|---|---|
| 建论文、定方向 | 论文 ID 确定数据范围。研究模块产出候选和来源，工作流提供当前分支已连续确认的阶段字段，创新点模块提供作者另行确认的主副创新。 | 保存研究卡写入阶段草稿。确认规划推进工作流版本，确认创新推进创新版本，两次确认可独立发生。 |
| 做大纲、理顺论证 | 大纲任务读取适用的创新、阶段目标、术语、论文偏好、文风及论证关系。作者可将稿件或构思绑定到 Traceify 工作区。证据通过选定来源或工具补充。 | 审阅节点建议，或将 Traceify 草稿采纳到工作区再提交正式大纲。论证节点和边由论证图单独提交。 |
| 写一段、改一段 | 写作调用组合章节目标、适用主张、术语和文风，连同目标文件、选区及本次获准的证据。结果和图像可固定到作者选定的版本。 | 对话或后台生成候选。作者决定插入、替换或分项采纳，正文写入端核对目标版本，返回新内容版本和修订回执。 |
| 核对、编译、发布 | 工程引用检查看实际定义的键。语义审查和视觉核验提供带来源和有效期或失效原因的报告。构建固定源码、题录、图像及编译配置，PDF 绑定构建快照。 | 作者提交发布时复核当前正式构建和工程缺失引用。若有论证缺口或冲突，还须记录继续发布的理由。 |
| 回到上游修改 | 论文、目标对象、调用记录、来源版本和授权决定哪些候选要重审。历史版本可回看，重试或恢复须找原运行和所属模块。 | 正式稿的修订或恢复产生可追溯的写入。一个来源换版究竟影响了哪些成果，当前实现存在下文列出的缺口。 |

规划的五个阶段分别为研究问题与创新点、写作大纲、文章结构、术语与证据准备、工作量与资源计划，最后一阶段可跳过。它们记录作者的规划进度。阶段二的文字目标进入上下文，正式章节树由大纲模块提交。Traceify 的正式章节提案也会反向更新阶段二草稿。阶段五的资源计划保存在规划字段，逐项待办另记工作项和状态。普通写作可在规划未完成时进行，分段续写则确实要求选择正式大纲节点。[阶段定义与确认前缀](../../../paperpilot/services/plan_state.py) · [规划命令](../../../paperpilot/services/startup_workflow.py) · [AI 可用性](../../../paperpilot/services/ai_access.py) · [续写前提](../../../paperpilot/services/continuation.py)

## 红枫怎样选择模块

| 何时使用 | 实际材料或职责 | 调用边界 |
|---|---|---|
| 一般论文或结构任务 | 默认参与选材的六类约束为 `innovations`、`outline`、`terms`、`progress`、`paper`、`style`。另有论证图 `logic`，标为证据。只对实际存在且有效的内容形成材料块。 | 创新、大纲、论证、阶段和论文设置声明主轮、各委派及 `tool:write_draft`。术语和文风声明主轮、写作与大纲委派及该起草工具。术语在未指定 ID 的对话读取全部有效项，后台选区另行筛选。 |
| 作者点名专题或命中专题选择条件 | 18 个专题材料视图提供文献、获准语料目录、结果版本、图像、核验报告、待办、历史和交付状态等。工具还可按需读取具体来源。 | `task_modules` 选择专题。`module_targets` 的五个读取器支持结果、图像、PDF、内容版本、修订副本。读取器校验本论文、对象和版本。固定结果只给列、行数等投影，固定图像给校验值，PDF 给快照及文件清单。 |
| 有专门发送范围 | Traceify 区分讨论和生成，学徒研究有研究阶段和工具限制，结果分组只传匿名结构。稿件拆分、术语分类、逐项引文、云视觉使用各自预检的输入。 | `Policy` 限定工具和接收范围，`ModuleTask` 为固定协议保留请求 ID 和原回执。逐片或逐条预检的任务沿用该次的发送范围。 |
| 执行和采纳 | 检索、原文解析、数值派生、引用键检查、本地绘图、编译及恢复由各自服务执行。需要模型的操作走红枫及 REQ-014。 | 专题提示、材料、工具和正式写入各有登记点。人工确认操作校验来源和目标版本。增加模块时在所有者及宿主登记适用接口，复用现有预检、回执和审阅。 |

装配实查为 25 个材料提供方、32 个专题任务声明、3 个专题策略、5 个指定对象读取器、13 个审阅操作、14 个固定任务恢复处理器。一个入口可以同时承担几种职责。每次实际发送由 `TaskScope` 的论文、用途、阶段、专题和消费者决定，另受授权制约。任务切换阶段和后台选材的现状见偏差表。[宿主装配](../../../app.py) · [输入与成果引用](../../../paperpilot/services/agent_module_context.py) · [任务声明](../../../paperpilot/services/agent_task_profiles.py) · [专题策略](../../../paperpilot/services/agent_policies.py) · [固定任务](../../../paperpilot/services/agent_module_tasks.py)

固定任务的 14 个恢复入口为 `manuscript`、`companion`、`follow`、`continue`、`modify`、`research`、`outline`、`logic`、`terms`、`manuscript-import`、`citation`、`compare`、`draw` 和 `vision`。没有独立专题提示的五个入口中，`manuscript-import` 自行发起逐片红枫任务，其余四项 `papers`、`agent`、`model`、`tasks` 分别管理论文身份、发送授权、提供方和运行回执。[接口迁移表](AGENT-INTEGRATION-UPDATE-PLAN.md) · [固定任务装配](../../../app.py)

未确认创新、没有获批文风或尚无论证图时，通用写作可略过缺席的材料。作者指定的结果版不可读、已选来源被撤权、正式节点过期时，应由相应所有者返回原因。重试使用原对象身份与回执，扩大范围或改用其他材料须重新预检。[适用范围与判旧](../../../paperpilot/services/agent_module_context.py) · [结果定版](../../../paperpilot/services/results.py) · [续写节点复核](../../../paperpilot/services/continuation.py)

## 全部入口的依赖表

可按开发位置直达对应行。[论文身份、设置与运行](#论文身份设置与运行) · [资料取得、导入与复用](#资料取得导入与复用) · [规划、创新与文章结构](#规划创新与文章结构) · [正文、修订与历史](#正文修订与历史) · [结果、图像、核验与交付](#结果图像核验与交付)

### 论文身份、设置与运行

| 入口 | 需求 | 触发与输入 | 输出、消费者与写入归属 |
|---|---|---|---|
| `papers` 论文库 | REQ-005、REQ-016 | 新建或切换论文，选择领域和模板，携带论文 ID 与项目修订号。 | 项目服务创建文件、初始内容版本、工作流和有效配置。所有业务模块按论文取数。归档和发布状态控制可写性，跨论文复用另经复制命令。[论文初始化](../../../app.py) · [项目生命周期](../../../paperpilot/services/project_lifecycle.py) |
| `paper` 论文与文风配置 | REQ-017 | 论文绑定的领域基线、逐字段覆盖与来源版本，经作者预览同步或恢复。 | 设置模块提供有效写作偏好给红枫，格式检查和构建也读取相应配置。显式配置与学习规则分别保留来源。[有效配置](../../../paperpilot/services/settings.py) · [格式检查](../../../paperpilot/services/format_check.py) |
| `style` 文风学习与经验 | REQ-020 | 作者授权的采纳、拒绝、示例或反馈信号。本地蒸馏产生候选规则，作者批准后形成有效档案。 | 文风模块按档案版本、同意记录及信号来源提供写作规则，供主轮、写作和大纲委派、起草消费。暂停、撤权、到期会影响有效规则及相关上下文。绘图色彩规则归 `draw`。[规则与治理](../../../paperpilot/services/style_learning.py) |
| `model` 文本与图像模型 | REQ-014 | 作者配置提供方、用途与论文绑定，按能力探测、配置修订和额度预检。 | 提供方模块向红枫提供获准模型、能力、用量及错误审计。配置连接测试用固定材料。生成、媒体和后台任务均须使用该次运行获准的接收方。[提供方](../../../paperpilot/services/provider_runtime.py) · [图像用途绑定](../../../paperpilot/services/visual_provider.py) |
| `agent` 发送范围与预算 | REQ-001、REQ-014 | 论文、会话、任务指令、目标文件/选区、适用材料、提供方和预算汇入预检。 | 红枫宿主管主轮、委派、工具内发送、调用次数和回执。选区和附件带指纹，关联对话与记忆按其范围读取。业务成果交所属模块审阅。[发送宿主](../../../paperpilot/services/agent_runtime.py) · [会话选材](../../../paperpilot/services/agent_materials.py) · [Worker](../../../agent-base/src/paperpilot-worker.js) |
| `tasks` AI 任务与恢复 | REQ-001、REQ-008 | 原运行 ID、模块请求 ID、发送状态、取消状态、来源版本及已有输出。 | 任务历史回到原模块。已知成功响应且产物缺失时，校验后可回填原片段、逐项报告或写作候选等。响应或费用未明时转原模块对账。正文仍需采纳。[恢复协议](../../../paperpilot/services/agent_module_tasks.py) · [执行账本](../../../paperpilot/services/agent_execution.py) |

### 资料取得、导入与复用

| 入口 | 需求 | 触发与输入 | 输出、消费者与写入归属 |
|---|---|---|---|
| `search` 发现论文 | REQ-019 | 作者或专题工具发起检索，得到按查询、来源和会话限定的候选 ID。作者可保存搜索或选中一条交接。 | 选中候选可交 `references` 建题录草稿，或交 `import` 建公开全文导入请求。研究查重可读取检索摘要。会话过期后，交接须重新选择有效候选。题录和原文分别确认。[检索交接](../../../paperpilot/services/academic_handoff.py) · [对话装配](../../../paperpilot/services/agent_business_integration.py) |
| `import` 外部论文导入 | REQ-018 | DOI、URL 或检索候选 → 公开可取的原件 → 解析预览 → 作者确认全部或所选片段。无公开全文时可保留题录。 | 导入模块管理请求、尝试和附件。确认事务建立外部证据、项目语料及其首版和索引。`corpus` 负责此后原文、校订和授权。导入专题读取已授权的导入目录。将证据挂接到论文已关联的题录后，须刷新该论文的题录链接才会使用新版。[导入确认](../../../app.py) · [来源生命周期](../../../paperpilot/services/corpus_lifecycle.py) |
| `references` 参考文献 | REQ-005 | 搜索交接、手工题录或导入书目形成文献记录。论文用引用键关联指定题录版，全文另行挂接。 | 文献库维护题录版和论文链接。研究、术语、写作和引文核验使用各自获准的投影。作者可预览并写入工程 `.bib`，由内容版本接口提交。要让工程采用更新后的题录，作者须再次提交书目差异。[文献所有者](../../../paperpilot/services/reference_library.py) · [工程书目交接](../../../paperpilot/services/bibliography_import.py) |
| `corpus` 语料库 | REQ-009 | 手动材料、已确认 OA、稿件片段或复用副本。校订、刷新及授权以来源 ID 和版本管理。 | 语料模块提供获准目录、指定原文和版本。研究、写作、视觉核验和关联文献的引文审查各按范围取用。撤权或已用来源换版须复核，后台正文采纳存在反例。[来源及授权](../../../paperpilot/services/corpus_lifecycle.py) · [证据关联与迁移](../../../paperpilot/services/corpus_migrations.py) |
| `domain` 领域资料与复用 | REQ-016、REQ-017 | 读取论文绑定领域的有效资源。复制时核对目标论文，专题提案还固定源资源版本。另可显式从已发布论文复制资源。 | 复制产生目标论文自有的术语、语料或文献及其来源记录。复制的语料初始授权为 `unknown`，获准后才可入模。领域术语发布/导入及论文配置同步各有版本命令。[领域所有者](../../../paperpilot/services/domain_workspace.py) · [跨论文复制](../../../paperpilot/services/project_resources.py) |
| `manuscript-import` 已有论文导入 | REQ-025 | 新建前批次或现有论文，固定原件、分片、文字位置与批次修订。本地拆分可直接审阅，模型拆分逐片授权。 | 可采纳到 **正文、大纲、研究阶段草稿、论证图、术语、语料、文献、图像** 八类目标。按依赖分组提交，失败组回滚，成功组可凭回执接续。表格原文可入语料，结果数据集另由 `results` 建立。已采纳主稿可供 Traceify 和创新点追溯。论证同步和术语历史见偏差表。[候选分类](../../../paperpilot/services/manuscript_plan.py) · [分组采纳](../../../paperpilot/services/manuscript_apply.py) |
| `terms` 术语库 | REQ-002 | 正文、导入稿、选定文献或领域术语可供术语对照和人工复核。分类专项读取选中术语及领域信息，作者决定归属。 | 论文术语所有者维护有效名称、定义、别名和版本，提供给适用的写作及大纲调用。领域沉淀另经审批。直接编辑会留存历史，导入替换路径见偏差表。[材料与分类](../../../paperpilot/services/terminology.py) · [术语比对与历史](../../../paperpilot/services/term_comparison.py) · [领域文献术语](../../../paperpilot/services/domain_reference_terms.py) |

### 规划、创新与文章结构

| 入口 | 需求 | 触发与输入 | 输出、消费者与写入归属 |
|---|---|---|---|
| `research` 领域研究与创新 | REQ-021 | 阶段、规划版本、获准文献/语料、附件、研究会话进入专题。学徒研究在第一阶段维护研究图和路线。阶段建议按当前阶段协议生成。 | 研究图和候选由研究模块维护。把候选采纳到某个阶段字段会写工作流草稿，另行确认后才由 `progress` 供稿。研究表述可被 `innovations` 引作来源。[学徒专题](../../../paperpilot/services/scholar_workspace.py) · [阶段建议与采纳](../../../paperpilot/services/research_design.py) |
| `progress` 论文进展 | REQ-021 | 读取当前工作流分支、快照、确认/回退命令。连续已确认阶段依次形成字段与 `confirmed_workflow_version`。 | 工作流是规划真相源。确认的前缀供下游任务，第一阶段的拟议创新字段从这份通用投影剔除。回退会重新核验下游。复制规划带来源版本，新论文重新确认。[阶段投影](../../../paperpilot/services/workflow.py) · [分支与复制](../../../paperpilot/services/startup_workflow.py) |
| `resources` 资源待办 | REQ-021 | 工作流初始化术语、语料、文献待办。资源专题读取工作项 ID、状态与更新时间。作者可直接处理或审阅状态变更提案。 | 工作流写工作项状态。创新支撑目录可引用某一工作项及其版本。阶段五方案另存草稿与确认版本，创新、证据的确认分别由各自所有者处理。[工作项与审阅](../../../paperpilot/services/workflow.py) · [支撑目录](../../../paperpilot/services/innovation_sources.py) |
| `innovations` 论文创新点 | REQ-027 | 可读取稿件文件、已采纳导入稿、第一阶段表述和论文对话。可关联待办、章节、论证节点、结果版和图像版。工具读取来源后生成有出处的主副创新草稿。 | 作者确认后，模块按主副角色、主张、差异、范围、支撑说明及版本供规划、大纲、论证、写作与修订使用。主张仍需独立证据支撑。显式涉及创新的图表/表格/派生结果卡也可登记用过的主张。模块仅提交创新对象。[创新点与适用条件](../../../paperpilot/services/innovation_points.py) · [来源与支撑](../../../paperpilot/services/innovation_sources.py) |
| `outline` 章节大纲 | REQ-003 | 节点建议用正式结构及适用约束。Traceify 可从阶段一构思或导入原稿创建工作区，读入当前章节和论证图。讨论使用只读工具，生成和续作留下可审阅草稿。章节可链接文件、术语、语料、文献和论证节点。 | 大纲所有者提交正式节点和目标版本，供写作、分段续写及创新支撑读取。Traceify 的正式提案同时更新工作区绑定和阶段二草稿。修改已确认阶段需作者认可，后续已确认阶段回到待审。旧论文可从文本大纲迁移。正式来源和后台读取见偏差表。[章节与链接](../../../paperpilot/services/outline.py) · [结构工作区](../../../paperpilot/services/structure_workspaces.py) · [Traceify 提交](../../../paperpilot/services/structure_integration.py) |
| `logic` 论证图 | REQ-004 | 作者、图建议、对话提案或稿件导入提交带来源锚点的节点和关系，更新需匹配图的基础版本。建议生成可取大纲、相关语料和术语。 | 图所有者保存节点、边、缺口及冲突。图是写作和结构任务的证据，也是创新支撑、章节关联、引文审查上下文及发布告警的来源。图建议须另行采纳。稿件导入后的下游可见性见偏差表。[正式图](../../../paperpilot/services/logic_graph.py) · [对话写入适配](../../../paperpilot/services/agent_business_integration.py) |

### 正文、修订与历史

| 入口 | 需求 | 触发与输入 | 输出、消费者与写入归属 |
|---|---|---|---|
| `manuscript` 论文正文 | REQ-001、REQ-015 | 手工编辑用文件路径与基础版。对话起草用文件/选区哈希、论文材料及授权。后台写作用任务预览和目标基础版。 | 对话草稿经 `decision` 交编辑器插入、替换或重新定位，写入与回执同一事务。后台补丁经候选决定和 `apply_bundle` 提交。正式文件供术语发现、创新提取、核验和构建。[编辑器](../../../paperpilot/services/editor.py) · [对话决定](../../../paperpilot/services/agent_conversations.py) · [内容版本](../../../paperpilot/services/content_versions.py) |
| `companion` 自动伴写 | REQ-006 | 当前段落、写作指令、目标文件基础版及本次上下文预览，走后台写作任务或写作专题。 | 返回可审阅候选、上下文和运行回执。采纳走共享正文决定接口。若作者在期间改稿须核对基础版。[候选生命周期](../../../paperpilot/services/ai_jobs.py) · [写作上下文](../../../paperpilot/services/context.py) |
| `follow` 跟写 | REQ-007 | 示例选区、相邻正文、任务相关术语、语料、偏好和有效文风，按所选范围生成表达延续。 | 跟写操作产出候选。人工修订接受时写目标版本并留痕。已实测同一选区与对话的用料差异，以及已用语料换版后仍可采纳。[材料选择](../../../paperpilot/services/context.py) · [同稿送模及采纳对照](AGENT-WRITING-HANDOFF-AUDIT-20261127.md) |
| `continue` 分段续写 | REQ-008 | 正式大纲节点及版本、目标文件或文本大纲基础版、分段目标、锚点和预算。创建批次时校验节点。 | 续写模块持有批次、段任务、预算预留和恢复状态。逐段候选从共享正文决定接口采纳。大纲变更、目标变化或预算不足会影响后续执行。[批次与节点检查](../../../paperpilot/services/continuation.py) · [预算](../../../paperpilot/services/continuation_budget.py) |
| `modify` 指定部分修改 | REQ-010 | 选定文件/范围、修改指令、目标版本、上下文与任务预览，形成修改请求和差异。 | 作者决定接受哪些补丁，写作任务记录修改历史，正文/文本大纲的实际写入经过共享版本门禁。清理历史使用单独的预览与选择。[修改请求](../../../paperpilot/services/modification.py) · [候选判定](../../../paperpilot/services/ai_jobs.py) |
| `revision` 人工修订模式 | REQ-015 | 当前工作流、目标文件或文本大纲、基础版本、已有共享草稿及其时间戳。可接收引用建议或构建恢复草稿。 | 人工修订模块管模式、共享草稿和检查点。保存草稿后可比较，提交检查点才进入内容版本。退出模式需处置未完成草稿。专题可读取当前模式版本。[人工修订](../../../paperpilot/services/human_revision.py) |
| `revisions` 修订记录 | REQ-015 | 写入、采纳、拒绝、检查点等动作的事件 ID、目标与基础版。 | 作者和专题可回查操作、状态与候选。已授权的编辑/拒绝行为可给文风学习提供信号。获批规则另有审阅过程。[事件记录](../../../paperpilot/services/human_revision.py) · [学习信号](../../../paperpilot/services/style_learning.py) |
| `recovery` 人工修订恢复副本 | REQ-015 | 并发修订或草稿保存留下的副本，用副本 ID、更新时间、目标和基础版区分。 | 专题可固定某一副本读取内容。作者在相应目标载入副本，比对后保存为共享草稿，再提交检查点。基础版过期时可手动合并。[副本投影](../../../paperpilot/services/human_revision.py) · [载入到编辑器](../../../static/workflow-ui.js) |
| `versions` 内容版本与恢复 | REQ-001、REQ-015 | 读取论文、目标类型/路径、内容版本 ID 和版号。可选择两个版本比较或指定历史版讨论。 | 内容版本服务保留父版本及恢复来源。作者显式恢复时产生一个新当前版，旧版本仍供回查，依赖原目标的候选须重新核对。[历史、恢复与定版读取](../../../paperpilot/services/content_versions.py) |

### 结果、图像、核验与交付

| 入口 | 需求 | 触发与输入 | 输出、消费者与写入归属 |
|---|---|---|---|
| `results` 结果数据 | REQ-026 | 原件/对话附件 → 数据集版本 → 显式派生操作或制图参数。固定历史数据时使用数据集 ID 与版本 ID。匿名分组还绑定库存及布局状态。 | 数值计算和原件读取在本地完成，结果模块保存派生版及父版本。作者确认图表后，图像库保存带数据来源的资产。另审阅插图目标后才写正文。专题可读版本摘要，分组任务只传匿名描述，创新支撑可引用指定版本。[结果与派生](../../../paperpilot/services/results.py) · [制图接口](../../../paperpilot/api/results.py) · [卡片与分组](../../../paperpilot/services/result_conversations.py) |
| `draw` 图像生成与编辑 | REQ-023 | 绘图意图、类型/编辑规格、有效绘图风格计划、选定参考图或遮罩。模型绘图还需能力、费用和材料授权。 | 本地渲染或专项红枫运行产生候选。作者保存后才由 `images` 建资产版本。绘图模块管理操作历史、撤销/重做、候选与对账。图像字节由领域模块管理。[绘图任务](../../../paperpilot/services/visual_jobs.py) · [媒体发送](../../../paperpilot/services/agent_media.py) |
| `images` 图像库与版本 | REQ-022 | 手工导入、替换、复制、导入稿图像、结果图或绘图候选。资产 ID、版本 ID、校验值与受管文件对应。 | 图像库支持固定版本预览/引用。作者插入时核对文件基础版，经编辑器写入并绑定资产版。视觉核验、创新支撑和构建读取该版。替换当前图可保留历史引用。[资产与清单](../../../paperpilot/services/visual_assets.py) · [正文插入](../../../paperpilot/services/visual_insertion.py) |
| `vision` 视觉证据与图文检查 | REQ-024 | 目标资产版、可选获准语料版、参考图版与区域、检查类型、规则版。云视觉另行审核图像范围、容量及费用。 | 视觉模块保存报告及追加的人工意见。构建快照和引文报告读回可取有效投影，缺报告时返回不可用。定位区域可提取颜色规则候选，批准后由绘图使用。[核验与报告投影](../../../paperpilot/services/visual_evidence.py) · [绘图规则](../../../paperpilot/services/visual_generation.py) |
| `compare` 文献支撑与表达对照 | REQ-013 | 选择已存正文、草稿或候选的输入范围，按文件锚点、论断、来源范围和规则形成预览。逐项模型审查固定本次授权的论断及来源。 | 引文审查模块维护任务、逐项报告和人工处置。对有确定目标及有效来源的建议，作者可交接到人工修订草稿，再由作者提交。换版或撤权影响报告有效性。[逐项支撑审查](../../../paperpilot/services/citation_review.py) · [语义输入](../../../paperpilot/services/citation_semantic.py) |
| `citation` 引用检查 | REQ-011、REQ-013 | 工程扫描解析已引用键和工程定义。题录库的可用键单列。语义比对另读正文、术语、大纲、论证和有关联的来源，选用模型时走专项预检。 | 工程缺失键交给构建和发布。语义报告及建议来自引用模块。专题可读有效诊断。报告读回可附图像核验摘要。仅有题录时应标明证据限度。作者可经书目导入使键进入工程。[工程扫描](../../../paperpilot/services/citation_engineering.py) · [语义报告读回](../../../paperpilot/services/citation_support.py) · [键检查调用](../../../app.py) |
| `compile` LaTeX 编译 | REQ-011 | 用途决定取已保存源码、编辑器/修订草稿或指定候选。冻结文件、题录快照、资产版与配置。正式提交/发布构建使用已保存文件。 | 编译模块持有输入快照、队列、日志、PDF 和校验值。人工命令可直接排队，Agent 提案须作者采纳后排队。任务记录工程键检查与正式论证图。提交/发布用途的构建结果供生命周期检查。[输入来源](../../../paperpilot/services/build_sources.py) · [快照](../../../paperpilot/services/build_snapshots.py) · [队列与检查组装](../../../app.py) |
| `pdf` PDF 阅读与预览 | REQ-011 | 选定成功构建的 job ID、snapshot ID、PDF 哈希及可用源映射。 | 作者查看或下载对应 PDF，定位回同一份冻结源码，满足版本条件时可回到当前编辑器。专题定版读取构建摘要和源码清单。历史源码恢复回人工修订预览。[源映射](../../../paperpilot/services/build_source_maps.py) · [恢复预览](../../../paperpilot/services/build_restores.py) |
| `release` 发布与导出 | REQ-005、REQ-021 | 核对当前项目修订、有效提交/发布构建、PDF 校验、工程缺失键及论证缺口/冲突。 | 专题可读检查和状态。发布由作者在审阅态显式执行，写生命周期事件。有论证告警须填写理由。可交付文件来自选定构建的 PDF。视觉、格式及逐项语义报告可辅助人工判断。[发布条件与状态](../../../paperpilot/services/project_lifecycle.py) · [构建与 PDF](../../../paperpilot/services/build_snapshots.py) |

## 需要特别辨认的接口

- **共用子功能也有明确接收方。** 编辑器的 Markdown/LaTeX 转换先预览，再按目标基础版应用。历史构建恢复先核对资源并准备修订草稿。术语对照能读取稿件和选定文献的固定版本，领域参考文献提词还要经领域复核后才能发布。这些操作分别落在正文/修订、构建、论文术语和领域资料的所有者边界内。[编辑与转换](../../../paperpilot/services/editor.py) · [构建恢复](../../../paperpilot/services/build_restores.py) · [稿件术语对照](../../../paperpilot/services/term_comparison.py) · [领域文献术语](../../../paperpilot/services/domain_reference_terms.py)
- **专题对话里的资料也有身份。** 普通文档附件绑定论文、会话与哈希。CSV/TSV 结果附件由结果工具在本地解析。论文记忆按论文、激活状态和当前来源召回。学徒专题依赖本机 `scholar-apprentice` 的版本及论文自己的研究图/路线库。开发者的 `/conformance` 则读取工程需求和验收材料，其输出供维护者使用。[附件](../../../paperpilot/services/agent_attachments.py) · [记忆](../../../paperpilot/services/agent_memory.py) · [学徒工作区](../../../paperpilot/services/scholar_workspace.py) · [工程对照](../../../paperpilot/api/conformance.py)
- **文件和来源的版本含义不同。** 校验文件需要路径、基础版和内容或选区哈希。语料提供来源 ID、原文版和授权，题录固定到本论文链接的版本。结果和图像使用对象 ID 与版本 ID，PDF 使用构建 ID 与快照 ID。历史定版仍可读取时，应保留作者所选版本。引用当前生效规则的候选则须复核该规则是否已被替换或撤权。[对象目标读取](../../../app.py) · [来源复核](../../../paperpilot/services/agent_actions.py)
- **研究材料会经历几个不同的作者决定。** 检索候选可以成为题录草稿。确认并关联题录后可以编入工程书目。取得 OA 原文、确认片段、给文献关联可用证据是另一条路径。已有稿件导入则可能同时写多个目标，须核对每个采纳组的结果。目录中的跳转入口不计作正式写入。[检索交接](../../../paperpilot/services/academic_handoff.py) · [文献与证据](../../../paperpilot/services/reference_library.py) · [稿件采纳](../../../paperpilot/services/manuscript_apply.py)
- **有些投影只服务人工或诊断。** 当前 `paper` 给 Agent 的内容是有效偏好。配置页的格式检查另有按文件和配置生成的报告与历史。宿主未登记该报告的读取器或任务工具。若后续要让 Agent 审阅格式问题，接入点是格式报告的版本化只读投影。`vision` 的有效报告已经进入构建快照，报告的 `blocks_build` 为 `False`。`release` 的硬条件由生命周期模块判断。[格式报告](../../../paperpilot/services/format_check.py) · [设置页实现](../../../static/development-ui.js) · [宿主装配](../../../app.py) · [视觉报告投影](../../../paperpilot/services/visual_evidence.py)
- **读表和写入的归属仍有历史例外。** 大纲的可链接资源和引文审查的部分上下文直接查兼容表。稿件导入替换术语直接更新 `terms`，替换题录链接直接操作链接与历史表，另调用大纲的私有写版本函数。OA 确认在宿主事务先写证据和语料记录，再调用语料版本及索引接口。这些路径修改时，应由对象所有者公开事务内的读取或写入方法，保留分组回滚、请求幂等与旧数据读取，再用下游实际读取验证。[大纲资源读取](../../../paperpilot/services/outline.py) · [引文上下文](../../../paperpilot/services/citation_support.py) · [导入写入](../../../paperpilot/services/manuscript_apply.py) · [OA 确认](../../../app.py)

## 已复现的交接偏差

工程实施时按本表定位复现，再打开承担该接口的现行模块包。每个包记录本轮负责的写入、消费或回归动作。[模块分工与开发包](WRITING-HANDOFF-REMEDIATION.md#模块分工)

| 依赖边 | 当前能观察到的结果 | 所有者修订与验收条件 |
|---|---|---|
| **优先 · 已用语料 → 后台候选 → 正文** | 送模的校正值由 12 换成 8 后，作者仍能采纳写入 12。反向对照中只新增一条未发送语料，原候选却被拒。 | 写作候选和语料所有者共用实际发送的对象、版本和授权逐项复核，同时校验目标文件。分别验证已用来源换版阻断、未用来源新增仍可采纳。[两项可复跑反例](evidence/writing-handoff-20261127/corpus_adoption.py) |
| **优先 · 章节与术语 → 同一选区** | 对话主轮、委派和起草工具收到新章目标及术语。后台跟写同时收到旧文本大纲与新目标，漏掉连续中文句内术语，重复已匹配的英文定义。 | 后台和对话使用大纲所有者的同一当前投影与一致的选区匹配。用同一段中文和英文术语对照实际模型入参，另验只有旧文本大纲的论文。[同稿送模记录](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#同一段方法正文模型实际收到了什么) |
| **优先 · 候选来源 → 正式大纲** | 节点建议采纳前能识别术语换版，采纳后的正式版只索引创新，漏掉已用术语。Traceify 则继承被此次提交取代的目标版本，刚提交就显示过期。 | 大纲所有者在正式成果登记实际外部来源，把旧目标版作为历史基线。验新成果立即可继续、外部材料换版后能指出来源。源码还显示正式论证建议和阶段草稿也调用按提供方回调的 `record_usage`，整改时分别读回核对。[正式成果复审](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#需要整改的接口) · [来源存储](../../../paperpilot/services/agent_module_context.py) |
| **优先 · 导入稿主张 → 大纲关联与引文审查** | 本轮隔离导入并采纳一个论证节点，正式论证图 v1 可见。大纲的可链接论证节点和引文分析的论证上下文都找不到它。对照中，经总对话的提案审阅接口采纳，同一对消费者均可见。 | 论证图所有者统一维护可消费投影，或让两个读者从所有者读取当前图。验直接编辑、对话采纳和稿件导入三个入口后，读者返回同一个节点 ID 和当前内容。[可复跑对照](evidence/writing-handoff-20261127/import_handoffs.py) · [导入写图](../../../paperpilot/services/manuscript_apply.py) · [对话同步](../../../paperpilot/services/agent_business_integration.py) |
| **导入稿定义 → 术语版本与来源** | 本轮先建 v1，再从稿件预览选择“替换”。当前定义成功升到 v2，术语历史只返回 v2，且 v2 的来源列表为空。采纳批次本身仍留有引文。 | 导入替换应复用术语所有者带版本快照和来源的写入。在术语页读回 v1、v2 及新定义的稿件片段，再检查重复采纳只返回原回执。[可复跑反例](evidence/writing-handoff-20261127/import_handoffs.py) · [术语历史](../../../paperpilot/services/term_comparison.py) |
| **扩展接口 · 主任务 → 跨阶段委派** | 注册两项仅在不同阶段适用的测试提供方，第一阶段委派到第二阶段时，子请求身份已换，材料仍来自第一阶段。直接进入第二阶段则正确。该案例验证的是扩展契约。 | 宿主按子任务的阶段、用途与消费者重新解析已获准材料，超出授权的内容重新预检。验同阶段、跨阶段、提供方缺席三种情形。[跨阶段复审](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#需要整改的接口) · [委派实现](../../../paperpilot/services/redmaple_runtime.py) |

## 验证与接续

本次重新计算根目录开发基线，561 个文件的 SHA-256 汇总为 `7f32d429deed836aaab3f866c93ef9968b18ee3a5a28f1a3f2b7531658acf96d`，与同日写作复审一致。按目录源码逐项比对了 37 个 ID 和 45 项入口与需求的对应关系，再核对宿主装配、业务服务与下游读取。上表四项引用同基线的前次隔离复审，两项稿件导入偏差是本轮在临时 SQLite 中新增的复现。本轮验证限于源码和进程内后端，浏览器交互和真实提供方连通性待验。[指纹算法](FRONTEND-BASELINE.md#开发基准) · [前次复审的验证范围](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#复测范围)

本轮另跑 **11 项既有后端检查，全部通过**。覆盖目录和模型传输装配、复制语料的目标授权、规划确认前缀、主稿到 Traceify、导入组回滚、题录到工程书目、固定结果版制图、插图时的文件版本冲突、视觉报告的条件读取和撤权。测试使用隔离数据库和进程内业务接口。[装配与语料复制](../../../tests/test_module_migration.py) · [五阶段](../../../tests/test_req021_startup.py) · [稿件交接](../../../tests/test_manuscript_import.py) · [书目](../../../tests/test_stage4_bibliography.py) · [结果与插图](../../../tests/test_result_conversation.py) · [视觉报告](../../../tests/test_req024_evidence.py)

从项目根目录可单独复测两条导入边。命令按期望行为断言。当前对话论证采纳对照通过，导入论证投影和导入术语历史两项失败。

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
python -X utf8 -m pytest -q -p no:cacheprovider --tb=short docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py
```

修改模块接口时，同步更新对应行的触发条件、来源版本、消费者和正式写入者。涉及上表偏差时，保留验证样本，按实际复测结果更新状态。跨会话接续见[迁移台账](FRONTEND-MODULE-MIGRATION.md#当前状态)。
