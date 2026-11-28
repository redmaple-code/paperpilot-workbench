# PaperPilot 功能前端表与迁移工作总结

2026-11-26 按根目录目录定义逐项核对。37 项均有同一应用内的独立子页，覆盖 REQ-001～027 中的 26 项现行需求。REQ-012 由 REQ-022、023、024 承接。对话产品入口为 `/#chat`，独立页、原深链和会话共用业务组件、数据和运行记录。[统一基准](FRONTEND-BASELINE.md) · [模块接口归属](AGENT-INTEGRATION-UPDATE-PLAN.md) · [目录源码](../../../paperpilot/services/workspace_catalog.py)

## 功能前端表

独立入口按 `/modules/<ID>?project=<论文ID>` 使用。论文库与稿件导入可以从空工作区开始。「旧入口」列中的工作区路径通常带 `#chat/`，弹窗或目录项使用名称标识。按目录登记的主要操作，18 项可由 Agent 执行，11 项供 Agent 读取，4 项从模块内发起专项 Agent 任务，4 项为手动工具。部分专项任务页也支持交给专题对话。业务运行与浏览器验收范围见文末。

| 功能 / REQ | ID | 旧入口 | 独立子页中的操作与 Agent |
|---|---|---|---|
| 领域研究与创新 / 021 | `research` | 研究成果，`planning/startup` | 五阶段研究规划、研究图和待审设计；研究专题 |
| 论文创新点 / 027 | `innovations` | `/innovations`、`#chat/innovations` | 读取稿件、审阅主副创新候选、确认及版本追溯。已确认主张按用途提供给大纲与写作 |
| 发现论文 / 019 | `search` | `knowledge/discover` | 检索式、学术结果、分页、保存和交接；知识与文献专题 |
| 外部论文导入 / 018 | `import` | `knowledge/references` 的导入入口 | OA 获取、预览、确认入库 |
| 已有论文导入 / 025 | `manuscript-import` | 新建论文及对话弹窗 | 上传、拆分、逐片预检、恢复原片段回执、分项审阅及采纳 |
| 参考文献 / 005 | `references` | `knowledge/references` | 文献库、版本、全文与引用归属；知识与文献专题 |
| 语料库 / 009 | `corpus` | `knowledge/corpus` | 添加、全文检索、授权、索引、来源及校正；知识与文献专题 |
| 术语库 / 002 | `terms` | `/terms`、`knowledge/terms` | 论文与领域术语、别名、分类和沉淀；术语与证据专题 |
| 领域资料与复用 / 016、017 | `domain` | `knowledge/shared` | 领域资料、版本和跨论文复制 |
| 论文正文 / 001、015 | `manuscript` | `write` | 多文件编辑、版本保存、自动写作。对话候选可插入或替换选区，取得编辑器版本回执 |
| 章节大纲 / 003 | `outline` | `/outline`、`outline/nodes` | Traceify 只读讨论、生成和续作。审阅时可展开实际使用的模块与版本，材料失效后提示原因。作者采纳后提交正式章节 |
| 论证图 / 004 | `logic` | `knowledge/graph` | 论证节点、边、证据和版本；论证专题 |
| 自动伴写 / 006 | `companion` | `write` 写作工具 | 当前上下文、模型预览和候选；正文专题 |
| 跟写 / 007 | `follow` | `write` 写作工具 | 示例选区、表达延续、预览和候选；正文专题 |
| 续写 / 008 | `continue` | `write` 续写面板 | 节点选择、分段、预算、生成与确认；正文专题 |
| 指定部分修改 / 010 | `modify` | `write` 修改面板 | 正文选区、修改预览、候选与冲突检查；正文专题 |
| 人工修订 / 015 | `revision` | `write` 的模式控件 | 人工修订模式、草稿和检查点 |
| 结果数据 / 026 | `results` | `view=module#chat/visual/results` | 数据集和版本、派生、图表、原件，指定版本讨论。对话结果库可审阅匿名分组 |
| 图像库与版本 / 022 | `images` | `visual/library` | 导入、替换、复制和归档，查看或复制固定版 LaTeX 引用，检查存储并清理已列出的孤立文件 |
| 图像生成与编辑 / 023 | `draw` | `visual/drawing` | 类型、模型和费用预检，生成待审候选、编辑、恢复，管理风格规则并编译计划 |
| 视觉证据与图文检查 / 024 | `vision` | `visual/review` | 本地或授权云核验、容量预检、报告、人工复核、颜色候选及云任务对账 |
| 文献支撑与表达对照 / 013 | `compare` | `knowledge/references` 的语义检查 | 接收范围、来源片段、主张关系、报告和待审修改 |
| 引用检查 / 011、013 | `citation` | `knowledge/references` 的引用比对 | 缺失、重复或未使用引用核对，与语义检查共用参考文献状态 |
| LaTeX 编译 / 011 | `compile` | `history/builds` | 构建用途、选项、日志、重建和打开对应 PDF |
| PDF 阅读与预览 / 011 | `pdf` | `preview` | 阅读器、构建版本、冻结源码和双向定位 |
| 发布与导出 / 005、021 | `release` | `planning/progress` 的生命周期入口 | 检查发布条件、显式发布、恢复和导出 |
| 论文进展 / 021 | `progress` | `planning/progress` | 阶段进展及下一步，已确认目标供 Agent 使用。五阶段规划历史在研究规划页查看 |
| 资源待办 / 021 | `resources` | `planning/resources` | 材料缺口、工作项和操作记录；资源专题 |
| 内容版本与恢复 / 001、015 | `versions` | `history/content` | 内容历史、比较和恢复 |
| 修订记录 / 015 | `revisions` | `history/revisions` | 修订事件、检查点和回查 |
| 人工修订恢复副本 / 015 | `recovery` | `write` 的恢复区 | 草稿比较、保护、恢复与副本管理 |
| AI 任务与恢复 / 001、008 | `tasks` | `history/ai` | 运行状态、所属模块与产物、失败原因和恢复。已知响应可在校验后回填 |
| 论文与文风配置 / 017 | `paper` | `settings/paper` | 论文配置、继承规则、版本来源、域绑定与同步 |
| 文本与图像模型 / 014 | `model` | `settings/models`、`settings/images` | 提供方与用途绑定、能力测试、影响预览、项目模型调用审计查询和清理 |
| 文风学习与经验 / 020 | `style` | `settings/learning` | 授权、信号、蒸馏、规则、批准、回滚与清理 |
| 发送范围与预算 / 001、014 | `agent` | 对话内发送范围设置弹窗 | 既有会话、预览、模型授权、执行记录、记忆与消息 |
| 论文库 / 005、016 | `papers` | 左侧论文选择和管理 | 工作区创建、检索、切换、归档恢复和生命周期 |

工程需求对照 `/conformance`、PDF 嵌入阅读器和产品评审文档是辅助界面。它们继续沿用既有路由。前端功能与产品规格的反查入口见功能与三包索引。

## 后端能力与前端入口

37 项目录能力均有业务前端。上轮盘点标记的七项子能力已逐一找到按钮、事件处理和对应 API。下表列出实际操作位置。

| 子能力 | 作者或维护者从哪里操作 | 前端实现与服务端 |
|---|---|---|
| 模型审计 | 模型设置内查询本论文审计、展开记录并确认清理 | [模型设置](../../../static/provider-settings-ui.js) · [审计 API](../../../paperpilot/api/provider_runtime.py) |
| 绘图风格规则 | 绘图页的「图像风格规则」浏览、录入、批准规则，可为选定任务编译计划 | [绘图页](../../../static/visual-generation-ui.js) · [绘图 API](../../../paperpilot/api/drawing.py) |
| 图像存储检查与恢复 | 图像库的「图像存储检查」列出损坏项与孤立文件，确认清理所列孤立文件 | [图像库](../../../static/visual-assets-ui.js) · [存储 API](../../../paperpilot/api/visual.py) |
| 固定版图像 LaTeX 引用 | 图像详情选定版本后点击「查看此版本 LaTeX 引用」，可直接复制 | [版本详情](../../../static/visual-assets-ui.js) · [引用 API](../../../paperpilot/api/visual.py) |
| 五阶段规划历史 | 研究规划页输入历史版本，与当前规划对照 | [规划页](../../../static/startup-workflow-ui.js) · [规划 API](../../../paperpilot/api/startup.py) |
| 云视觉任务对账 | 视觉核验页的「核验任务对账」按运行编号核对并展示结果状态 | [核验页](../../../static/visual-evidence-ui.js) · [核验 API](../../../paperpilot/api/visual_evidence.py) |
| 工程需求表单 | 维护者在 `/conformance` 按需求生成表单或确认 | [工程对照页](../../../static/conformance.js) · [表单 API](../../../paperpilot/api/conformance.py) |

按上述 37 项目录及七项已知子能力核对，待补业务界面为 **0 项**。底层传输、Worker 心跳、检查点及内部回执由运行时使用。浏览器交互、实际提供方及作者验收仍待验证。工作批次、命令及结果见[迁移台账](FRONTEND-MODULE-MIGRATION.md#验证记录)。
