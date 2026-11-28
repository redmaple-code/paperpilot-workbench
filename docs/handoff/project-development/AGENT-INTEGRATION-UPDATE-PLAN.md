# 红枫 Agent 运行时与模块迁移表

2026-11-27 复审核对了模型实际收到的材料、正式写入及下游读取。下表记录各入口使用的接口，六处偏差的工程分工与复测要求已写入各现行模块包。[修正方案与本模块任务](WRITING-HANDOFF-REMEDIATION.md#模块分工) · [修改位置与验收](DEVELOPMENT-MANUAL-v1.md#六处交接修订) · [37 项模块依赖](WRITING-MODULE-DEPENDENCIES.md) · [写作交接复审](AGENT-WRITING-HANDOFF-AUDIT-20261127.md)

2026-11-26 · 根目录开发基线。目录中的 37 项入口覆盖 26 项现行需求。业务模型任务已经接入红枫，模块保留各自的版本、权限和审阅入口。下表供其他会话定位实际实现。[开发契约](DEVELOPMENT-MANUAL-v1.md#agent-与模块契约) · [37 项功能前端表](FRONTEND-MODULE-STATUS.md) · [宿主装配](../../../app.py)

## 各模块现在怎样接入

目录 ID 同时用于独立页 `/modules/<ID>`。同一行的入口共享表中所列的接口。对话任务可以组合多个模块，固定格式任务由原业务 API 提交一次红枫运行。人工操作直接走所有者服务。

| 目录 ID | Agent 使用的输入、操作与审阅 | 主要实现 |
|---|---|---|
| `research` | 学徒研究按专题策略读取获准的文献、语料、附件及阶段材料。阶段建议由固定任务生成，作者核对建议后才能写入规划。 | [学徒研究](../../../paperpilot/services/scholar_workspace.py) · [研究设计](../../../paperpilot/services/research_design.py) |
| `innovations` | 专题工具经各模块读取稿件、导入片段、规划和支撑对象。草稿绑定实际读取的版本，审阅时复核。作者确认后，提供方把主张、范围和版本交给适用的大纲和写作任务。 | [创新点](../../../paperpilot/services/innovation_points.py) · [来源与支撑](../../../paperpilot/services/innovation_sources.py) |
| `outline` | 大纲提供章节目标。节点建议走固定任务。Traceify 区分只读讨论与草稿生成，续生成、采纳结构和提交正式章节均校验原版本。 | [节点建议](../../../paperpilot/services/outline_suggestions.py) · [结构工具](../../../paperpilot/services/structure_tools.py) · [正式提交](../../../paperpilot/services/structure_integration.py) |
| `logic`、`terms` | 论证图以 `evidence` 提供主张、关系和待核对的证据，有效术语以 `constraint` 提供定义和别名。论证建议按图版本审阅。术语分类只发送预检选定的术语及领域信息，分类结果交作者复核。 | [论证图](../../../paperpilot/services/logic_graph.py) · [术语](../../../paperpilot/services/terminology.py) |
| `manuscript`、`companion`、`follow`、`continue`、`modify` | 正文、伴写、跟写、续写及局部修订的原任务 API 统一进入红枫，保留文件、选区、目标及预算。对话委派与起草工具按消费者获得材料。候选由作者插入、替换或分项采纳，编辑器负责版本提交。 | [写作任务](../../../paperpilot/services/ai_jobs.py) · [编辑器](../../../paperpilot/services/editor.py) · [对话候选](../../../paperpilot/services/agent_conversations.py) |
| `manuscript-import` | 本地解析后，由作者预检的片段逐个提交固定任务。建论文前由导入批次验证权限，回填定位到原片段。导入组保存作者的采纳决定。论证节点的下游读取和术语替换的版本历史待修复。 | [稿件导入](../../../paperpilot/services/manuscript_import.py) · [分组写入](../../../paperpilot/services/manuscript_apply.py) |
| `search`、`import`、`references`、`corpus`、`domain` | 检索产生临时候选。作者选择后可交接题录或公开全文。文献和语料由所有者校验当前论文、授权及版本。领域资源可通过已审阅的复制操作写入当前论文。 | [检索与导入交接](../../../paperpilot/services/agent_business_integration.py) · [文献](../../../paperpilot/services/reference_library.py) · [语料](../../../paperpilot/services/corpus_lifecycle.py) · [领域资料](../../../paperpilot/services/domain_workspace.py) |
| `results` | 原始数据、派生和绘图留在结果模块。对话可固定数据集版本。请求自动分组时只外发预检中的匿名描述，库存或布局变化使旧建议失效，作者决定是否采用。 | [结果工具与审阅](../../../paperpilot/services/result_conversations.py) |
| `images`、`draw`、`vision` | 图像可固定到指定版本。图像模型和云核验各用自己的授权、费用范围和红枫运行。生成候选由作者保存，核验报告可复核。本地绘图与检查继续由原模块执行。 | [多模态发送](../../../paperpilot/services/agent_media.py) · [资产](../../../paperpilot/services/visual_assets.py) · [任务](../../../paperpilot/services/visual_jobs.py) · [核验](../../../paperpilot/services/visual_evidence.py) |
| `compare`、`citation` | 引用键检查采用确定性规则，语义比对与逐项文献支撑审查通过固定任务发送选定正文及获准的来源。报告归引用模块，修改建议经作者决定。 | [支撑比对](../../../paperpilot/services/citation_semantic.py) · [逐项审查](../../../paperpilot/services/citation_review.py) |
| `progress`、`resources` | 已确认阶段目标进入适用任务。资源专题读取工作项，Agent 建议的更新经过预览和采纳，五阶段规划与待办继续使用原账本。 | [工作流](../../../paperpilot/services/workflow.py) |
| `revision`、`revisions`、`recovery`、`versions` | 人工修订模式、修订事件、恢复副本和正文历史向专题提供版本化视图。可指定历史内容或副本讨论，恢复由作者在原模块执行。 | [人工修订](../../../paperpilot/services/human_revision.py) · [内容版本](../../../paperpilot/services/content_versions.py) |
| `compile`、`pdf`、`release` | 构建和 PDF 可供 Agent 读取。Agent 发起的编译经作者采纳后排队，编译器使用固定快照。发布条件作为只读材料，正式发布由作者提交。 | [构建与 PDF](../../../paperpilot/services/build_snapshots.py) · [发布](../../../paperpilot/services/project_lifecycle.py) |
| `paper`、`style` | 配置模块提供当前有效偏好及来源版本，文风模块提供有授权且经批准的规则。任务按声明取用，撤权或替换后复核正在运行的任务和待审候选。 | [论文配置](../../../paperpilot/services/settings.py) · [文风学习](../../../paperpilot/services/style_learning.py) |
| `agent`、`tasks`、`model`、`papers` | 分别负责发送预检和授权、运行历史和恢复、REQ-014 提供方及能力审计、论文身份与生命周期。模型设置的连接测试仅发送固定测试材料。 | [运行宿主](../../../paperpilot/services/agent_runtime.py) · [任务与恢复](../../../paperpilot/services/agent_module_tasks.py) · [提供方](../../../paperpilot/services/provider_runtime.py) · [论文管理](../../../paperpilot/services/project_lifecycle.py) |

## 旧数据与恢复

- 已有候选、模块请求 ID、历史深链和版本继续由原入口读取。旧论文进入总对话可以使用现有材料，后台不会为此创建规划快照。较早产物按其已有的来源与版本记录校验。
- 新产物须保留实际模型调用和工具读取的来源。继续待审草稿须继承其原依赖，基于当前正式结构重新生成的草稿则绑定本轮材料。后台正文采纳和正式大纲的来源复核仍有已复现的偏差。[修订与验收](DEVELOPMENT-MANUAL-v1.md#六处交接修订)
- 重试同一固定任务使用稳定的运行 ID。发送成功但模块尚未落盘时，可核对原回执后回填。收到取消、检测到换版或结果不明时维持原记录，按所属模块的恢复或对账入口处理。

## 跨模块示例

作者确认一条方法创新，并在术语库定义其中的量。建立大纲时，红枫把已确认主张与术语版本交给 Traceify。随后起草方法段时，写作调用还能收到该章目标。作者更新术语后，沿用旧定义的待审提案会提示重新预检。新一轮使用更新后的定义，作者再决定是否采纳。[材料组合回归](../../../tests/test_agent_module_context.py) · [大纲换版与重新生成](../../../tests/test_structure_workspace.py) · [采纳与恢复回归](../../../tests/test_module_migration.py)

验证范围、复跑命令和待验事项统一记于[迁移台账](FRONTEND-MODULE-MIGRATION.md#验证记录)。2026-11-25 的原始断点留作追溯。迁移前审查
