# 写作接口修正的会话提示词

在 PaperPilot 项目中新开会话，复制对应模块下面的整个文本块即可。每段都包含实际工程包、任务边界、隔离用例和交付位置。27 段覆盖红枫宿主及 26 个现行功能模块。另有一段用于跨模块验收，可交给已有会话。[工程修正方案](WRITING-HANDOFF-REMEDIATION.md) · [跨模块验收提示词](#跨模块验收)

| 分发时机 | 可直接复制的模块提示词 |
|---|---|
| 先发的四个会话 | [AGENT-BASE 红枫运行宿主](#agent-base-红枫运行宿主) · [REQ-001 写作任务与候选](#req-001-写作任务与候选) · [REQ-009 语料与证据版本](#req-009-语料与证据版本) · [REQ-015 编辑器与人工修订](#req-015-编辑器与人工修订) |
| 可以同时开的材料与结构会话 | [REQ-002 术语库](#req-002-术语库) · [REQ-004 论证图](#req-004-论证图) · [REQ-003 章节大纲与 Traceify](#req-003-章节大纲与-traceify) |
| 接入上游的六个会话 | [REQ-025 已有稿件导入](#req-025-已有稿件导入) · [REQ-013 引文与支撑审查](#req-013-引文与支撑审查) · [REQ-006 自动伴写](#req-006-自动伴写) · [REQ-007 局部跟写](#req-007-局部跟写) · [REQ-008 分段续写](#req-008-分段续写) · [REQ-010 指定部分修改](#req-010-指定部分修改) |
| 先取行为对照的会话 | [REQ-005 论文库、题录与发布](#req-005-论文库题录与发布) · [REQ-017 论文配置与格式检查](#req-017-论文配置与格式检查) · [REQ-018 外部论文 OA 导入](#req-018-外部论文-oa-导入) |
| 公共接口变更后的兼容会话 | [REQ-011 编译、PDF 与工程引用](#req-011-编译pdf-与工程引用) · [REQ-014 模型与提供方](#req-014-模型与提供方) · [REQ-016 工作区隔离与领域复用](#req-016-工作区隔离与领域复用) · [REQ-019 论文检索与候选](#req-019-论文检索与候选) · [REQ-020 文风学习](#req-020-文风学习) · [REQ-021 五阶段规划与研究](#req-021-五阶段规划与研究) · [REQ-022 图像资产与版本](#req-022-图像资产与版本) · [REQ-023 绘图与编辑任务](#req-023-绘图与编辑任务) · [REQ-024 视觉证据与图文核验](#req-024-视觉证据与图文核验) · [REQ-026 结果与图表](#req-026-结果与图表) · [REQ-027 论文创新点](#req-027-论文创新点) |

## 并行交接

- 先读根目录 `AGENTS.md` 和开发手册的“Agent 与模块契约”。按工程包“写作主线接口修正”追到实际调用和写入。总对话、模块页和后台任务沿用根目录同一套业务接口与红枫运行。新增组件由所有者注册，模型调用与授权交给宿主。[项目规范](../../../AGENTS.md) · [开发手册](DEVELOPMENT-MANUAL-v1.md#agent-与模块契约)
- 多个会话共享这份源码。开工时读取工程包最近的实作记录和当前文件，已修的先复核。提交修改前重读同一段，保留其他会话的改动。多个任务碰到同一函数时，由下表的负责方合入，消费方提供调用点、样本和断言。上游接口准备期间可做本地复现和所有者侧的工作。
- 本包接口可用后，立即在本包“写作主线接口修正”一节追加交接记录，写清可调用的文件和符号、所需版本、返回或错误、实际命令与结果，以及谁还要读回。其他会话按分工表直接查该包。用例通过的范围和待联验的依赖分别登记。[各模块工程包](WRITING-HANDOFF-REMEDIATION.md#模块分工)
- 同一条跨模块结果由负责联验的会话在真实下游读回后更新一次迁移台账，引用各模块记录。集中验收时由验收会话汇总，单独分发时可由该链路的牵头会话回填。修改台账时只补本次证据。前端服务、浏览器、预览和 Web 界面自动化验证都须有用户在该会话另行明确授权。[迁移台账](FRONTEND-MODULE-MIGRATION.md#当前状态) · [前端验证授权](FRONTEND-BASELINE.md#前端测试授权)

| 共享位置 | 负责合入的位置与消费方 |
|---|---|
| 红枫调用与材料记录 | AGENT-BASE 维护 `agent_module_context`、通用固定任务适配、`agent_runtime` 的实际发送和 `redmaple_runtime.delegate`。REQ-014 在传输边界核对发送与费用，领域模块登记自己的材料及工具。 |
| 后台写作与正文事务 | REQ-001 合入 `context.build_ai_context_snapshot`、`ai_jobs` 的候选生命周期和 `app.decide_candidate`。REQ-009 提供来源校验，REQ-015 维护文件版本与事务内写入。REQ-006/007/008/010 维护各自的任务参数与回执。 |
| 导入同一个保存点 | REQ-025 维护 `manuscript_apply` 的调用和分组回执。REQ-002 提供事务内术语写入，REQ-004 提供正式图服务，REQ-003 与 REQ-005 分别提供章节和题录链接接口。 |
| 正式图与正式大纲 | REQ-004 维护图投影和兼容同步。REQ-003、REQ-013 分别替换大纲关联和引文分析的读取。REQ-003 合入两个正式大纲决定入口，调用 AGENT-BASE 提供的成果来源接口。 |
| OA 确认与格式报告 | REQ-018 合入 `app.confirm_oa_import`，证据和首版语料由 REQ-009 提供事务内写入。REQ-017 维护格式报告读回及本专题投影。共享宿主文件按具体函数和注册项局部修改。 |

文本块中的“起始用例”是可从项目根目录定位的已有后端样本。按本段验收条件补足它未覆盖的对照。使用临时 SQLite、隔离数据、进程内业务接口及本地模型替身，PowerShell 可先设置 `$env:PYTHON_DOTENV_DISABLED = '1'`，再用 `python -X utf8 -m pytest -q -p no:cacheprovider` 加所列节点运行。

## 先发的四个会话

优先处理旧候选错写正文。四个会话可以同时开工，REQ-001 先复现，再用其他三个会话的实际接口联验。

### AGENT-BASE 红枫运行宿主

```text
请在 当前 PaperPilot 仓库 负责 AGENT-BASE 红枫运行宿主，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/AGENT-BASE/v2/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

先给 REQ-001 提供按 run_id、call_id、消费者和授权范围取得实际来源的接口。候选冻结 through_seq 和 through_read_seq，供 REQ-003 将原运行及截止位置交给正式大纲。
处理 agent_module_context、agent_module_tasks 的公共契约，以及 redmaple_runtime.delegate 到 agent_runtime 实际发送的路径。委派及工具使用自己的阶段、用途和消费者。需要扩大授权时在请求发出前停下。

用两个阶段限定的提供方对比直达第二阶段与跨阶段委派。核对实际消息、缺席时的行为、越权时发送次数为零，以及候选产生后新增的读取不会污染旧候选。
起始用例（项目根目录相对路径）
tests/test_agent_module_context.py::test_registered_inputs_reach_parent_delegate_and_nested_draft

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-001 写作任务与候选

```text
请在 当前 PaperPilot 仓库 负责 REQ-001 写作任务与候选，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-001/v24/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

优先修后台候选把已更正的旧值写进正文。负责 context.build_ai_context_snapshot、ai_jobs.complete_job / candidate_payload 和 app.decide_candidate。让发送、候选展示与首次采纳复核同一份实际来源。
接红枫宿主的调用截止位置、REQ-009 的逐项来源校验、REQ-015 的事务内文件校验。先跑反例。把共用的候选入口和冲突回执交给伴写、跟写、续写和指定修改。

同一来源的校正值从 12 改成 8，旧候选应显示过期且正文版本增量为零。只新增未用语料仍可采纳。另验撤权、文件冲突、分项采纳、拒绝和幂等重放。
起始用例（项目根目录相对路径）
docs/handoff/project-development/evidence/writing-handoff-20261127/corpus_adoption.py

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-009 语料与证据版本

```text
请在 当前 PaperPilot 仓库 负责 REQ-009 语料与证据版本，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-009/v13/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 corpus_lifecycle 中检查 writing_sources、authorized_source 和 validate_agent_reference。使写作和动态工具读取能按论文、来源 ID、原文版本和实际授权逐项校验，把可调用的接口和错误语义交给 REQ-001。
并与 REQ-018 核对 OA 确认。由本模块提供可在原事务内提交选中证据、首版语料、授权及索引的接口，REQ-018 持有导入任务与重试状态。

校正值 12 换成 8 或已用来源撤权时，采纳须受阻。新增未用语料时，其他依赖有效的原候选仍可采纳。复制到另一论文后按目标授权复核，OA 确认失败时无半份证据。
起始用例（项目根目录相对路径）
tests/test_req009_lifecycle.py::test_refresh_accept_creates_new_source_version_and_old_candidate_conflicts

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-015 编辑器与人工修订

```text
请在 当前 PaperPilot 仓库 负责 REQ-015 编辑器与人工修订，接入共享接口并验证本入口。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-015/v16/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

负责 editor、content_versions 的正文提交和人工修订边界。与 REQ-001 对齐事务内复核的位置，由 REQ-001 合入 app.decide_candidate，在同一提交中检查来源、文件基础版、路径及适用的选区哈希。
保留对话插入、替换、显式重新定位和后台分项采纳的原协议。有效写入产生内容版本、修订事件及原请求回执，供版本历史和恢复副本读回。

分别制造撤权、文件并发修改、选区偏移，核对冲突后正文和版本。再采纳一个有效请求并重放，确认只有一次写入和修订。拒绝候选时正文保持原版。
起始用例（项目根目录相对路径）
tests/test_module_migration.py::test_chat_draft_commits_file_and_receipt_in_one_owner_transaction

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

## 可以同时开的材料与结构会话

先交付各自拥有的读取或写入接口。大纲的正式成果继承等宿主接口就绪后联验，论证节点联验等图接口就绪。

### REQ-002 术语库

```text
请在 当前 PaperPilot 仓库 负责 REQ-002 术语库，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-002/v17/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

交付两个接口。给写作入口提供按选区、名称、别名及显式 ID 选材的 terminology.AGENT_INPUT。给 REQ-025 提供术语所有者的事务内写入，输入含期望版本、请求身份、source_id 和 fragment_id。
在 term_comparison 内保留旧定义的快照，给新定义关联本次稿件片段。让导入会话调用此接口，实际导入分支由 REQ-025 改。新的选材和版本语义交给 REQ-001、REQ-003。

中英混合选区中“相位裕度”和 Fluxmeter 的适用定义各出现一次。导入替换后从 history 读回 v1、v2 和 v2 的片段，重放不升为 v3。再联验术语换版后大纲指出具体来源。
起始用例（项目根目录相对路径）
docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py::test_imported_term_replacement_preserves_versions_and_source

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-004 论证图

```text
请在 当前 PaperPilot 仓库 负责 REQ-004 论证图，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-004/v16/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 logic_graph 为当前论文提供按 ID 或列表读取正式论证节点的接口，返回下游所需的 ID、版本、内容和状态。旧图回退与兼容同步由论证图所有者处理。
统一直接编辑、对话采纳和稿件导入后的可读结果。把公共读接口交给 REQ-003 和 REQ-013，写入接口交给 REQ-025。写作材料继续声明为 evidence。

三个入口分别提交论点，再从大纲可关联列表与引文分析读回同一个节点及当次内容。改名、删除和只有旧图的论文也要检查，记录节点版本及旧链接状态。
起始用例（项目根目录相对路径）
docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py::test_accepted_logic_action_reaches_both_readers

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-003 章节大纲与 Traceify

```text
请在 当前 PaperPilot 仓库 负责 REQ-003 章节大纲与 Traceify，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-003/v17/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

先以 outline.read_outline 统一章节目标，有正式结构时取当前版本，只有旧文本大纲的论文按原途径回退。给 REQ-001/008 交付章节和版本。
接红枫的成果继承接口，在 outline.decide_candidate 和 structure_integration.apply 的原事务内继承候选来源。仅把本次取代的具体大纲旧版记为历史。接 REQ-004 的公开节点投影，切换可关联列表和已有链接状态，并把导入大纲的公开写入交给 REQ-025。

同一节点建议与 Traceify 各自从 v1 提交 v2 后，都能立即继续写作。再更改已用术语，两者都指出术语及版本。另验旧文本大纲、导入节点可关联和提交失败回滚。
起始用例（项目根目录相对路径）
tests/test_structure_workspace.py::test_outline_apply_updates_workflow_and_workspace_atomically

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

## 接入上游的六个会话

可先准备隔离样本。导入分别接已交付的术语与论证接口，引文接正式图，四种写作入口接共享选材和候选决定。每条边就绪即可验。

### REQ-025 已有稿件导入

```text
请在 当前 PaperPilot 仓库 负责 REQ-025 已有稿件导入，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-025/v4/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

负责 manuscript_apply 的导入分组与调用点。在原连接和 manuscript_group 保存点内调用 REQ-002 的术语替换和 REQ-004 的图写入，传入期望版本、请求 ID 及本次所选稿件片段。
先用现有反例记录差异。题录替换与导入大纲分别接 REQ-005、REQ-003 的公开接口。可以先准备分组用例，再接所有者实际交付的签名。

导入论点后从大纲、引文两处读回。导入术语后从历史读回 v1、v2 和出处。验证组内失败整组回滚、独立成功组可读、同请求重放、建论文前批次恢复。
起始用例（项目根目录相对路径）
docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-013 引文与支撑审查

```text
请在 当前 PaperPilot 仓库 负责 REQ-013 引文与支撑审查，实施接口修复并完成本模块验证。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-013/v13/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 citation_support.dependencies 和 analyze 两处一起接入 REQ-004 的正式节点投影。让报告指纹与实际分析消费同一节点内容，保留报告字段、正文锚点和失效原因。
可先做导入和对话两条读回对照，拿到图所有者接口后完成接入。REQ-025 负责导入写入，引文逐项发送继续只取作者选定的论断及获准来源。

导入节点与对话采纳节点均进入引文上下文和依赖指纹。修改节点后旧报告须复核，再验撤权和固定任务恢复。
起始用例（项目根目录相对路径）
docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py::test_imported_logic_reaches_both_readers

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-006 自动伴写

```text
请在 当前 PaperPilot 仓库 负责 REQ-006 自动伴写，接入共享接口并验证本入口。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-006/v16/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

把当前段、目标文件基础版和作者点名的来源交给共享写作入口。保留伴写提示和任务状态，从 REQ-001 的原候选读回材料及采纳回执。
共享快照与决定函数由 REQ-001 维护。若现有伴写调用已传齐所需信息，直接完成本入口的联验。若缺参数，只补伴写调用点并写明接收方。

同一段分别经伴写和对话起草，比较实际请求里的章目标与术语。改正文应报冲突，只新增未用语料仍可采纳，重复决定只写一次。
起始用例（项目根目录相对路径）
tests/test_req004_006.py::test_req006_candidate_rejection_preserves_original_file

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-007 局部跟写

```text
请在 当前 PaperPilot 仓库 负责 REQ-007 局部跟写，接入共享接口并验证本入口。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-007/v13/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

从真实跟写入口提交选区、相邻正文、目标文件与 context_source_ids，接 REQ-001 的共享选材和决定接口。用 REQ-002 的术语及 REQ-003 的正式大纲做同稿对照。
保留局部跟写范围。若共享快照或采纳判旧有差异，把样本、调用点及预期交给 REQ-001，本模块完成跟写参数和回执的接入。

同一段含“相位裕度”和 Fluxmeter，捕获后台与对话实际收到的定义及章目标，验重复、遗漏和旧文本大纲回退。跑 12 改 8 与只新增未用语料的两个反例并读回正文。
起始用例（项目根目录相对路径）
docs/handoff/project-development/evidence/writing-handoff-20261127/corpus_adoption.py

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-008 分段续写

```text
请在 当前 PaperPilot 仓库 负责 REQ-008 分段续写，接入共享接口并验证本入口。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-008/v14/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 continuation 和 continuation_budget 中保留每个续写段自己的正式节点、目标文件基础版、材料、预算和恢复身份。对接 REQ-001 的候选截止位置与决定接口。
每段用 REQ-003 的节点版本建任务，候选由编辑器提交。检查暂停、重试和恢复是否沿用原段、调用与预算回执。

让两段选择不同来源。只更正第二段的来源时，第一段在其余条件有效时可采纳。再验目标文件或所选节点换版、恢复不重复生成或收费。
起始用例（项目根目录相对路径）
tests/test_req008_continuation.py::test_continuation_segment_decision_reuses_candidate_apply_contract

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-010 指定部分修改

```text
请在 当前 PaperPilot 仓库 负责 REQ-010 指定部分修改，接入共享接口并验证本入口。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-010/v11/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 modification 的请求入口把指定范围、目标版本、选区与显式来源交到共享预检，继续由本模块持有差异和修订事件。分项采纳经 REQ-001/015 的决定接口。
先准备双目标样本，随后用已交付的候选接口联验。共同的 app.decide_candidate 由 REQ-001 合入，本模块维护修改请求的映射。

只采纳两个目标中的一个，读回原文、修改后的内容和修订事件。分别验证已用来源撤权、仅新增未用来源、目标并发变化和同请求重放。
起始用例（项目根目录相对路径）
tests/test_req010_modifications.py::test_modification_request_persists_target_snapshot_and_reuses_candidate_apply

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

## 先取行为对照的会话

可立即记录修正前的行为。题录与稿件导入、OA 与语料的接口分别对接。格式报告只在相应审阅专题验证发送范围。

### REQ-005 论文库、题录与发布

```text
请在 当前 PaperPilot 仓库 负责 REQ-005 论文库、题录与发布，先实测现有行为，再落实工程包的所有权修正。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-005/v29/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

先在隔离论文复现导入替换题录链接，记录替换前后的引用键、题录版本、链接和历史。这个分支来自源码核查，结论以实际读回为准。
在 reference_library 提供可沿用调用方事务的替换入口，说明论文、旧链接基础版、目标题录版及请求 ID。把签名交 REQ-025 去改稿件导入调用点。

复核过期目标、组内回滚、重复请求和作者显式提交工程书目。发布检查仍从选定构建和正式图读取论证告警。
起始用例（项目根目录相对路径）
tests/test_stage4_bibliography.py::test_preview_cancel_commit_and_library_update_keep_engineering_snapshot

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-017 论文配置与格式检查

```text
请在 当前 PaperPilot 仓库 负责 REQ-017 论文配置与格式检查，先实测现有行为，再落实工程包的所有权修正。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-017/v20/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

先核查 settings 的有效偏好和 format_check 的报告读回，分别记录对象身份、目标文件、配置版本、依赖指纹及失效条件。查明当前专题是否能审阅指定报告。
按工程包给需要审阅格式的专题提供受范围限制的只读投影，已具备的接口直接复用。将报告引用交给宿主的既有注册机制，普通写作继续使用有效偏好。

用两份报告证明请求只包含选定报告。改正文或配置后可指出过期原因，并核对普通写作、发布的条件。分别写明静态观察和实际复测结果。
起始用例（项目根目录相对路径）
tests/test_req017_settings.py::test_format_check_uses_effective_settings_and_is_non_blocking

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-018 外部论文 OA 导入

```text
请在 当前 PaperPilot 仓库 负责 REQ-018 外部论文 OA 导入，先实测现有行为，再落实工程包的所有权修正。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-018/v8/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

先用本地 OA 预览样本复核 app.confirm_oa_import 的事务，记录证据、语料首版、片段、授权、索引与导入回执。由 REQ-009 提供语料所有者的事务内写入。
在 OA 确认调用点传原连接和作者选定片段，回填所有者返回的对象 ID 与版本。导入尝试、预览、附件清理和取消仍由本模块处理。

分别验部分片段、确认重放、确认失败及取消。提交成功后消费方可定位同一来源，失败没有半份证据。仅有题录的样本保留原语义。
起始用例（项目根目录相对路径）
tests/test_req018_commit_cleanup.py::test_confirm_commit_failure_preserves_preview_and_file

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

## 公共接口变更后的兼容会话

按相关接口的交付时间复测。现有行为满足契约时登记证据，有本模块反例时再改相应代码。

### REQ-011 编译、PDF 与工程引用

```text
请在 当前 PaperPilot 仓库 负责 REQ-011 编译、PDF 与工程引用，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-011/v17/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

回归当前构建的论证检查、工程引用键、源码快照及 PDF 定版读取。用 REQ-004 和 REQ-025 已交付的节点路径准备前后两份构建记录。
在隔离论文保存第一份构建，再导入论点并生成第二份。比对两次检查所见的论证信息，回查第一份 PDF 的源码及哈希，核对工程书目与语义报告分别更新。

结果符合契约就登记证据。若只有图投影或引文报告呈现差异，把样本交给对应所有者，本会话只处理构建或 PDF 边界内能复现的问题。
起始用例（项目根目录相对路径）
tests/test_req011_reading.py::test_sealed_map_identity_and_source_are_scoped_to_own_paper

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-014 模型与提供方

```text
请在 当前 PaperPilot 仓库 负责 REQ-014 模型与提供方，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-014/v16/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 provider_runtime 的传输边界用本地替身捕获最终消息、run_id、call_id、用量和发送次数。AGENT-BASE 负责子阶段解析与材料授权，本模块核对提供方传输和计量。
用同阶段、跨阶段和工具内调用分别对账。取消、超预算或待发内容超出授权时，核对发送次数为零。已知完成的请求重放应返回原回执。

给宿主交付可定位的发送记录与差异。验收采用合成材料和隔离提供方，不需要真实凭据或外部模型。
起始用例（项目根目录相对路径）
tests/test_agent_module_context.py::test_two_model_calls_in_one_registered_tool_have_separate_receipts

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-016 工作区隔离与领域复用

```text
请在 当前 PaperPilot 仓库 负责 REQ-016 工作区隔离与领域复用，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-016/v27/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在两篇隔离论文中复用同名术语或语料，记录复制后的对象 ID、版本、来源和目标论文的授权状态。用 REQ-009 与红枫的现行读取接口核对实际用料。
目标副本未获授权时不得进入模型请求，获准后应引用目标 ID。原论文旧候选及固定历史目标不能读到另一篇论文的数据。

在 project_resources、domain_workspace 边界检查差异。回归通过就记录案例和回执，公共来源校验问题交 REQ-009。
起始用例（项目根目录相对路径）
tests/test_module_migration.py::test_copied_and_legacy_corpus_use_destination_permission_and_owner_versions

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-019 论文检索与候选

```text
请在 当前 PaperPilot 仓库 负责 REQ-019 论文检索与候选，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-019/v13/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

从同一份隔离检索快照分别交接到 REQ-005 的题录草稿和 REQ-018 的 OA 导入。保留候选 ID、查询来源及作者决定。
读回仅保存元数据的候选，再读回作者确认的全文片段。核对只有后者能作为相应原文证据交给 REQ-009 和写作请求。

验证过期会话、保存候选及重试后的交接身份。使用现有本地样本或替身完成，不需要真实检索请求。
起始用例（项目根目录相对路径）
tests/test_req019_snapshot_provenance.py::test_saved_summary_and_handoff_survive_snapshot_deletion

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-020 文风学习

```text
请在 当前 PaperPilot 仓库 负责 REQ-020 文风学习，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-020/v4/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

用 style_learning、style_profile 回归文风规则与术语、大纲的组合。对照已批准规则、待批准候选、未启用文风三种状态，按实际消费者核对送模内容和来源版本。
撤销或到期一条已用规则，受影响候选应指出变化。仅新增待批准规则时不能改变其他任务的发送范围。将实际规则身份和复核结果交给宿主与 REQ-001。

覆盖原同意记录、信号来源和档案版本。若问题仅在公共候选复核，保留最小样本并标明接手模块。
起始用例（项目根目录相对路径）
tests/test_req020_learning.py::test_expiry_checked_before_actual_model_send

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-021 五阶段规划与研究

```text
请在 当前 PaperPilot 仓库 负责 REQ-021 五阶段规划与研究，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-021/v10/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

用 startup_workflow、research_design 检验研究任务从第一阶段委派到第二阶段的身份、材料和确认前缀。AGENT-BASE 维护委派公共逻辑，REQ-003 维护结构正式提交。
对照直达第二阶段和委派进入第二阶段的实际消息。另从大纲提交读回阶段二草稿，确认修订、回退及正式工作流状态有各自的来源。

验证未确认阶段字段不会混入写作的确认材料，研究策略、工作待办和发布仍走原命令。把阶段、对象及版本交给宿主和大纲会话。
起始用例（项目根目录相对路径）
tests/test_req021_startup.py::test_five_stages_are_real_outputs_and_only_confirmed_prefix_enters_context

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-022 图像资产与版本

```text
请在 当前 PaperPilot 仓库 负责 REQ-022 图像资产与版本，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-022/v10/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

回归视觉资产的指定版本、权限和插入正文交接。固定可读的资产 v1，另建 v2，再通过指定目标请求 v1，核对仍是原校验值并拒绝跨论文读取。
与 REQ-023、REQ-026 核对作者保存图像后才建立正式资产。插入时由 REQ-015 校验文件基础版，历史构建继续回查原资产。

读回资产、正文和构建三个对象。正文并发变化只使本次插入冲突，将问题定位到实际持有该对象的模块。
起始用例（项目根目录相对路径）
tests/test_req022_manifest.py::test_editor_selection_is_separate_and_snapshot_keeps_fixed_version

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-023 绘图与编辑任务

```text
请在 当前 PaperPilot 仓库 负责 REQ-023 绘图与编辑任务，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-023/v10/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

用 visual_jobs、agent_media 回归绘图固定任务。选择指定参考图或遮罩，用本地媒体替身核对实际发送对象、单次授权、费用范围和候选身份。
模拟已知完成任务恢复，记录发送次数和原候选回执。换图版或撤权后须重新预检。未保存候选时图像库不产生正式版本。

确认本地渲染路径可用，保存后由 REQ-022 读回指定资产。宿主公共范围或传输问题分别交 AGENT-BASE、REQ-014。
起始用例（项目根目录相对路径）
tests/test_module_migration.py::test_drawing_bytes_stay_in_owner_and_recover_original_candidate

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-024 视觉证据与图文核验

```text
请在 当前 PaperPilot 仓库 负责 REQ-024 视觉证据与图文核验，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-024/v10/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

回归 visual_evidence 的报告与构建、引文的只读投影。固定资产版、已选语料、区域和规则版本。云视觉输入用本地替身，只在已授权范围内验证。
一份报告先只新增无关语料，再撤销它实际用过的来源。分别从核验和下游读回可用状态及失效原因，同时检查历史报告和非阻断构建语义。

记录 REQ-009 的来源引用和 REQ-011 接到的报告版本。若是下游读取差异，交付具体报告、调用点及样本。
起始用例（项目根目录相对路径）
tests/test_req024_evidence.py::test_corpus_permission_withdrawal_and_rule_updates_invalidate_report

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-026 结果与图表

```text
请在 当前 PaperPilot 仓库 负责 REQ-026 结果与图表，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-026/v2/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

在 results、result_conversations 回归固定数据集版本与匿名分组。指定 v1 后创建派生 v2，再请求 v1，核对摘要、版本 ID 和实际外发内容。
改变分组库存或布局，旧分组建议须重新预检。核对结果图保存和插入正文分别走 REQ-022 与 REQ-015 的审阅和回执。

用两个隔离论文验证跨论文拒绝及原件仍留在所有者。符合契约就记录结果，共享宿主问题移交 AGENT-BASE。
起始用例（项目根目录相对路径）
tests/test_result_conversation.py::test_chart_uses_pinned_source_and_can_recover_from_empty_range

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

### REQ-027 论文创新点

```text
请在 当前 PaperPilot 仓库 负责 REQ-027 论文创新点，执行兼容回归，发现本模块偏差时按实测结果修复。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 packages/REQ-027/v1/ENGINEERING-PACKAGE.md 的“写作主线接口修正”。

以 innovation_points.AGENT_INPUT 作为普通材料提供方，和术语、章节目标做组合回归。使用一个已确认主张、一个待确认候选和一篇没有创新点的论文。
比较大纲和正文调用实际使用的对象。确认主张可进入适用调用，待确认主张缺席。没有创新点的论文仍能正常起草。

分别改动已使用的创新版本、术语版本，核对正式大纲与待审候选能指出相应对象。正式成果丢失其他来源时将证据交给 REQ-003 与宿主。
起始用例（项目根目录相对路径）
tests/test_innovation_points.py::test_downstream_omits_draft_and_old_plan_and_binds_confirmed_version

使用隔离数据和进程内后端，模型用本地替身。本任务没有前端测试授权。
请把接口位置、实测命令和结果、下游读回及待联验方写入本包。
共享交接按开发文档根的 WRITING-HANDOFF-SESSION-PROMPTS.md「并行交接」更新 FRONTEND-MODULE-MIGRATION.md。
```

## 跨模块验收

有一条链路具备两端实作和样本即可复核。这个提示词也可以交给负责该链路的已有会话。

```text
请在 当前 PaperPilot 仓库 负责写作接口修正的跨模块验收。
先读根目录 AGENTS.md。开发文档根为 docs/handoff/project-development/。
打开 WRITING-HANDOFF-REMEDIATION.md 的“模块分工”和“复测与交接”，从各模块工程包最新记录取得实际接口和可复跑用例。

在当前根目录源码、临时 SQLite 和本地模型替身上逐项验证以下六种交接。
1. 语料 12 改为 8 后旧候选不能写入。只新增未用语料仍可采纳。核对正文版本及重放回执。
2. 同一中英选区在适用消费者中只收到当前章目标和各一次的术语定义，旧文本大纲有回退。
3. 节点建议与 Traceify 正式提交后可继续起草。已用术语换版后能指明外部来源。
4. 直接编辑、对话采纳、稿件导入的论证节点均能从大纲与引文两处读回相同 ID 和内容。
5. 导入术语读回 v1、v2 及新版稿件片段。验分组回滚和同请求重放。
6. 跨阶段委派使用子阶段获准材料。验直达、同阶段、提供方缺席及越权时零发送。

从下列两个已有样本起步，其他对照用模块交付的后端用例，缺少覆盖时补充可复跑的集成断言。
docs/handoff/project-development/evidence/writing-handoff-20261127/corpus_adoption.py
docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py
单看目录注册、HTTP 成功或工程包自报通过，都要继续追到实际发送、候选和正式下游读回。

把每项的结论、源码基线、实际执行命令、运行或版本回执及下游读回写入开发文档根的 FRONTEND-MODULE-MIGRATION.md。
通过、失败、待联验逐项登记。失败给出最小复现和负责模块，继续验证其他已就绪项。
本轮使用隔离后端和本地模型替身，注明实际验证范围。前端测试须由用户在本会话另行明确授权。
```
