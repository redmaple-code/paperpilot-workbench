# PaperPilot 独立子页迁移台账

## 当前状态

2026-11-28 REQ-003 完成当前章节选材、正式大纲来源、论证节点关联和稿件导入交接的定向后端验证。真实 WENO-AS 主稿恢复 32 个章节，节点建议、总对话提案和 Traceify 均从 v1 提交 v2。浏览器与真实模型验收待授权。[大纲工程包](packages/REQ-003/v17/ENGINEERING-PACKAGE.md#2026-11-28-实作与-weno-as-分模块验证)

2026-11-28 REQ-009 已完成后台候选与 OA 确认的隔离后端联验。写作快照、对话读取和候选采纳按实际使用的语料 ID 与原文版本核对。已用语料换版或撤权时阻断正文写入，新增未用语料后可采纳并读回正式版本。OA 确认在同一事务中提交证据、首版与索引。独立页 `/modules/corpus?project=<ID>` 与原对话入口 `#chat/knowledge/corpus` 继续共用来源血缘、检索和刷新接口。使用 WENO-AS 原件及 9 段抽取语料完成核验，浏览器交互待授权。[接口、样本与验证](packages/REQ-009/v13/ENGINEERING-PACKAGE.md#weno-as-语料与验证)

2026-11-28 REQ-002 已用 WENO-AS 隔离样稿核对三项交接。跟写与红枫对话按选区及显式 ID 各发送一次适用定义。导入替换可从术语历史读回 v1、v2 和新版稿件片段，重放返回 v2。节点建议与 Traceify 提交后的正式大纲均能在已用术语换版时指出原版本。浏览器验收待授权。[术语库命令与实测记录](packages/REQ-002/v17/ENGINEERING-PACKAGE.md#weno-as-模块验证)

2026-11-27 修正方案已分发到红枫宿主和 26 个现行功能工程包，覆盖 37 个目录入口。当前交付到工程设计。六处业务修复待实施，静态发现待行为对照，兼容用例待相关接口落地后复测。接手时先打开所属模块的“写作主线接口修正”，按该节验收条件登记回执与下游读回。[模块任务](WRITING-HANDOFF-REMEDIATION.md#模块分工) · [复测与交接](WRITING-HANDOFF-REMEDIATION.md#复测与交接)

2026-11-27 开发手册已按 37 项入口的依赖审计修订。六处已复现的交接偏差仍待代码修复，先处理已用语料更正后旧候选仍能写入正文的问题。接手会话按手册对应行定位所有者、修改接口并执行该行正反例，取得新证据后更新本台账。[修改位置、原因与验收](DEVELOPMENT-MANUAL-v1.md#六处交接修订) · [37 项模块依赖与导入复现](WRITING-MODULE-DEPENDENCIES.md) · [写作送模与采纳复审](AGENT-WRITING-HANDOFF-AUDIT-20261127.md)

2026-11-26 根目录基准已覆盖 37 项功能入口、26 项现行需求。业务模型任务使用红枫运行、授权和回执。作者从独立子页或对话使用同一论文与业务接口。逐项旧入口、独立页及七项原后端能力的按钮位置见[功能前端表](FRONTEND-MODULE-STATUS.md)。要接入新模块或定位现有实现，见[模块接口归属表](AGENT-INTEGRATION-UPDATE-PLAN.md)。

新页用 `/modules/<目录ID>?project=<论文ID>`，也可从「资料与工具 → 打开独立页」在新标签页进入。已存在的独立页、对话工具入口和历史深链可继续使用。目录、业务组件、论文对象和 Agent 运行由根目录应用共用。[模块规范](FRONTEND-MODULE-TEST.md) · [前端测试授权](FRONTEND-BASELINE.md#前端测试授权)

## 已迁移批次

2026-11-25 先迁入语料库，再将目录的 37 项接入根目录应用。原有大纲、术语、创新点直达页和对话深链随模块页保留。2026-11-26 完成下列业务接口迁移。表内以论文为单位的 API 省略共同前缀 `/api/projects/{id}`。

| 入口与能力 | 共用组件和接口 | 跨模块交接与审阅 |
|---|---|---|
| 总对话、各专题、独立页的 Agent 按钮 | 工作区及对话组件共用 `/agent/preview`、`/agent/runs`、运行恢复和候选决定。子页携带模块 ID，指定对象时携带版本。 | 主轮、委派及工具内部的模型请求使用各自声明的材料。红枫保存预检、授权、调用和来源记录。新增模块按用途注册。[运行时契约](DEVELOPMENT-MANUAL-v1.md#agent-与模块契约) |
| 研究规划、创新点、大纲、论证和术语 | 研究规划页、创新点编辑器、Traceify、论证图及术语库继续使用各自的建议、结构工作区或命令 API。 | 研究及结构建议可在原页生成候选。创新点向适用任务提供已确认的主张。草稿继续沿用已读材料，重新定位保留其余依赖。正式大纲可用新材料重新生成。[创新点及来源](../../../paperpilot/services/innovation_sources.py) · [结构审阅](../../../paperpilot/services/structure_integration.py) |
| 正文、伴写、跟写、续写、局部修改和人工修订 | 共用正文编辑器、原写作任务和草稿接口。对话草稿通过 `/agent/conversations/{cid}/cards/{card}/decision` 提交选区、内容指纹和基础版本。 | 红枫生成候选。作者选择插入、替换或重新定位后，编辑器在同一事务中提交正文、修订事件和采纳回执。中断后可用原请求 ID 查询结果。[编辑器](../../../paperpilot/services/editor.py) · [对话按钮](../../../static/agent-chat-ui.js) |
| 检索、外部与已有论文导入、文献、语料、领域复用和引文审阅 | 原导入批次、文献工作台、语料库及逐项引文界面继续使用所属模块的解析、预检、来源和采纳接口。跨论文复制用 `/copy-resource`。 | 外部材料经过来源授权与版本校验。稿件分析只处理获批片段，逐项审阅只回填原主张。复制操作检查来源发布状态和目标论文版本。[复制服务](../../../paperpilot/services/project_resources.py) · [引文审阅](../../../paperpilot/services/citation_review.py) |
| 结果、图像库、绘图和视觉核验 | 共用结果库、图像版本详情、绘图和核验组件。图像生成使用 `/drawing/runs`，云核验使用 `/visual-checks` 及对应对账接口。 | 结果和图像可按固定版本讨论。分组模型按预检读取匿名描述。绘图与视觉核验各自申请发送授权，图像候选交资产模块保存，核验结论留在报告中。[多模态任务](../../../paperpilot/services/agent_media.py) · [结果分组](../../../paperpilot/services/result_conversations.py) |
| 进展、资源待办、历史恢复、编译、PDF、发布、文风、论文和模型设置 | 复用原工作流、历史、构建、PDF、配置与论文管理组件。七项之前标记为后端待补的子操作均有按钮及对应 API。 | 目标与已批准规则按用途进入模型请求。Agent 提议的工作项更改和编译先审阅。发布、恢复、清理和模型连通性测试由相应界面显式操作。[业务归属](AGENT-INTEGRATION-UPDATE-PLAN.md#各模块现在怎样接入) · [七项操作对照](FRONTEND-MODULE-STATUS.md#后端能力与前端入口) |

## 旧资料和恢复

- 旧论文可以用现有材料开始对话。缺少来源版本的历史语料在初始化时获得首版记录，标为 `legacy / unknown`。跨论文或领域复制的语料在目标论文独立登记，作者在语料库确认授权后，Agent 才能读取。[来源版本](../../../paperpilot/services/corpus_lifecycle.py) · [隔离库回归](../../../tests/test_module_migration.py)
- 已确认创新点和结构保留历史。旧创新候选有运行回执时按原候选的调用截止位置关联。来源变化会在审阅时给出原因。作者可以按当前材料重新生成，也可以显式以作者录入的主张保存。早期工作项使用固定值 `1` 的引用显示为「旧记录未固定版本」。[创新点命令](../../../paperpilot/services/innovation_points.py) · [换版、迁移和重新录入回归](../../../tests/test_innovation_points.py)
- 已收到模型结果但原模块未完成保存时，固定任务核对原回执、对象、授权和版本后恢复。部分导入与逐项引文继续对应原片段或原主张。结果不明的任务进入所属模块的对账流程。[运行恢复](../../../paperpilot/services/agent_module_tasks.py)
- Traceify 通过工作流、论文对话及研究候选的所属模块读取构思材料。手工修改待审草稿时保留各轮继承的材料。作者可展开草稿使用的模块和版本，过期的草稿链接会提示重新核对。写作候选也按同一接口登记它用过的材料。[结构工作区](../../../paperpilot/services/structure_workspaces.py) · [写作候选](../../../paperpilot/services/ai_jobs.py)

## 验证记录

### 2026-11-28 REQ-003 大纲交接

沿用 `/outline?project=<论文ID>#outline/nodes`、模块目录 `/modules/outline?project=<论文ID>` 和总对话入口的 Traceify 工作台。三处使用同一正式大纲 API、节点建议与作者采纳。后台续写从同一大纲按预检选择读取章节。[入口与接口](packages/REQ-003/v17/ENGINEERING-PACKAGE.md#2026-11-28-实作与-weno-as-分模块验证)

| 交接 | 隔离样本的下游结果 |
|---|---|
| 大纲、术语 → 写作 | 对话起草和后台续写实发 v2 章目标与两条适用定义，各出现一次。文本旧大纲仍可进入跟写预检。 |
| 节点建议、总对话提案、Traceify → 正式大纲 | 三条入口采纳后均读回 v2、原运行及历史基础 v1。已用术语换版指出「光滑度量」v1。Traceify 异常回滚大纲、来源和工作区。 |
| 稿件导入 → 大纲、Traceify 与论证关联 | 固定 PDF 30 页恢复 32 个章节。Traceify 保留导入稿身份及方法章 ID。正式论证节点可关联，改名和删除分别标记过期与缺失。REQ-013 的引文分析读回待对应模块联验。 |

两批后端测试分别通过 42 项和 79 项，含 WENO-AS 专项 5 项。Traceify 离线 JavaScript 回归通过 16 项。使用临时 SQLite、进程内 API 和本地模型替身。561 个源码文件汇总 SHA-256 为 `5a7b649064db49bb0c65e05e53a578ff9f31696a030a102822be1fd62d5ef493`。[执行命令与阶段状态](packages/REQ-003/v17/ENGINEERING-PACKAGE.md#2026-11-28-实作与-weno-as-分模块验证)

### 2026-11-26 根目录回归

本批使用根目录代码、临时 SQLite 论文库及本地模型替身。涉及生成的集成用例执行随项目提供的红枫 Worker。实际提供方、存量论文库升级和浏览器交互留待相应授权验收。

| 检查范围 | 本轮记录 |
|---|---|
| Python 全量回归 | 87 个测试文件按文件分三批执行，分别通过 253、252、218 项。三份 JUnit 结果与同一筛选条件下收集的 723 个用例 ID 逐项一致，失败、错误、跳过均为 0。另有 3 项因需要访问页面或启动应用服务排除在本轮范围外。 |
| 实际调用与采纳 | 检查主轮、委派和工具内模型入参，确认可组合的模块材料及版本。覆盖结果卡片生成和回放、创新候选的其他材料换版、大纲草稿手工编辑与旧提案失效、新一轮重新生成、正文原子采纳以及已知响应的回填。[模块组合](../../../tests/test_agent_module_context.py) · [结构草稿](../../../tests/test_structure_workspace.py) · [创新候选](../../../tests/test_innovation_points.py) · [结果卡片](../../../tests/test_result_conversation.py) · [采纳与恢复](../../../tests/test_module_migration.py) |
| 前端与目录静态核对 | 37 个目录 ID 和 26 项需求与两份现行模块表逐项一致。5 个第一方 HTML 的 69 处脚本及样式引用均可定位，17 个目录焦点选择器在源码中均有对应元素标识。 |
| 语法与工程文档 | 344 个 Python 文件通过 AST 解析，74 个第一方 JavaScript 文件通过 `node --check`。12 份治理文档的本地链接与章节锚点核对通过。 |
| 红枫及客户端离线测试 | 42 项通过。覆盖红枫执行、预算和恢复，以及会话状态、编辑器、结构工作台与 Traceify 数据处理。 |
| 验收所用源码 | 按[前端基准](FRONTEND-BASELINE.md#开发基准)计算，561 个文件的 SHA-256 汇总为 `7f32d429deed836aaab3f866c93ef9968b18ee3a5a28f1a3f2b7531658acf96d`。 |

从根目录复跑后端与离线 JavaScript 回归可使用以下命令。后端命令排除一项页面访问和两项需要启动应用服务的用例。

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
python -X utf8 -m pytest -q tests -k 'not test_page_is_served and not test_real_server_restart_discards_unsaved_but_keeps_explicit_save and not test_real_two_workers_refuse_wrong_affinity_without_disk_write' --tb=line --disable-warnings
node --test --test-concurrency=1 agent-base/test/agent.test.js agent-base/test/recovery.test.js tests/agent_conversation_store.test.cjs tests/editor_live.test.cjs tests/structure-native.test.mjs tests/traceify-host.test.mjs
```

## 接续与验收

1. 待用户授权前端测试后，从[前端功能表](FRONTEND-MODULE-STATUS.md#功能前端表)选择入口，使用同一份隔离论文。先核对独立页的论文身份、主要操作及持久化，再从对话目录进入同一模块。涉及历史稿件、只读论文或旧对象时保留各自验证场景。
2. 核对跨模块手递手操作。稿件导入批次进入采纳目标模块，手动结果和图像版本双向跳转，构建历史打开指定 PDF，编辑器保留原文件和草稿。逐项检查刷新后的对象身份。
3. 模块页可通过预检和运行接口的 `task_modules` 指定专项能力。发送前展示模块声明的材料、对象版本和授权范围。验收核对实际模型请求、工具调用与候选采纳，分别记录模型替身与真实模型的结果。[Agent 与模块契约](DEVELOPMENT-MANUAL-v1.md#agent-与模块契约) · [已有模块更新方案](AGENT-INTEGRATION-UPDATE-PLAN.md)
4. 把实际入口、源码指纹、数据、模型类型、浏览器结果和新增缺口写回功能表。现有代码对照和状态由功能表维护，项目规则、README、工程索引和台账均可以找到它。

前端服务和浏览器运行仍须获用户明确授权。离线回归通过只代表相应代码和接口检查，浏览器验收的状态单独记录。
