# 写作主线接口修正方案

本页记录 11 月 27 日的复现或设计基线。最新实作与验证见[迁移台账](FRONTEND-MODULE-MIGRATION.md#当前状态)。

2026-11-27 · 方案已分发，六处代码修复待实施。**先修正文采纳**。隔离论文的校正值已从 12 更正为 8，旧候选仍能写回 12。本方案把公共接口、交付顺序和复测责任落到红枫宿主与 26 份现行功能工程包。按模块分给不同会话时，可直接复制对应提示词。[各模块的会话提示词](WRITING-HANDOFF-SESSION-PROMPTS.md) · [各模块的开发任务](#模块分工) · [规范与六项复现](DEVELOPMENT-MANUAL-v1.md#六处交接修订)

## 实施顺序

| 何时开工 | 负责模块 | 可以交给下游的结果 |
|---|---|---|
| 首批处理正文采纳 | 红枫宿主、写作候选、语料与编辑器 | 冻结一次实际调用用过的来源，展示和写入共用复核。先让语料两项反例通过，再接伴写、跟写、续写和指定修改。 |
| 写作输入接口确定后 | 大纲和术语提供材料，写作入口及红枫宿主消费 | 同一选区在相同用途、授权和消费者下取得同版材料。对话主轮、委派及工具各按自己的声明发送。 |
| 有实际调用记录和选材接口后 | 宿主负责跨阶段委派及成果来源，大纲负责两条正式提交 | 委派得到子阶段的获准材料。正式成果保留旧目标及外部来源，可从作者审阅接口读回。两项分别验收。 |
| 可与首批同时开展 | 论证图、术语分别交付所有者接口，稿件导入、大纲及引文审查接入 | 导入节点能从两个消费者读回，导入定义能从术语历史读回。沿用原导入组的事务和回执。 |
| 对应所有者接口可用后 | 题录、大纲、语料、OA 导入、论文配置分别核查 | 先取得静态发现的行为对照，再接入相应所有者。其余模块按工程包中的具体用例做兼容回归。 |

若一项同时涉及多个工程包，以末端读回作为该项的关闭条件。根目录 `/#chat`、`/modules/<ID>?project=<论文ID>` 和后台任务共用业务服务。接口已有足够输入的消费模块直接执行本包的回归场景，缺少选区、版本或回执时再补接调用。[根目录开发基准](FRONTEND-BASELINE.md#开发基准)

## 后台候选采纳

- **交付接口。** REQ-001 和红枫宿主在实际发送边界按论文、运行、调用、消费者保存材料引用、版本及授权范围。工具动态读取也保留来源。生成候选时固定 `through_seq` 与 `through_read_seq`。REQ-009 逐项核对实际已用语料，REQ-015 负责目标文件基础版与写入事务。已有来源校验可复用 `authorized_source`。[候选与快照](../../../paperpilot/services/ai_jobs.py) · [语料校验](../../../paperpilot/services/corpus_lifecycle.py)
- **改动顺序。** 从 `build_ai_context_snapshot` 的选材到实际发送登记，再改 `complete_job`、`candidate_payload` 与 `decide_candidate`。首次写入在同一事务内复查来源可用性、目标文件、写入权限及原决定。来源错误指向具体对象，目标冲突指向文件。拒绝和同请求重放沿用原协议。[写作快照](../../../paperpilot/services/context.py) · [正文决定](../../../app.py)
- **关闭条件。** 语料 v1 的值 12 更正为 v2 的 8，旧候选显示过期，采纳后正文版本增量为零。仅新增未发送语料时仍可采纳，同一请求重放只保留一次写入。再验撤权、文件并发改动和后台分项应用。[两项可复跑反例](evidence/writing-handoff-20261127/corpus_adoption.py)

## 章节与术语选材

- **交付接口。** REQ-001 把论文、实际阶段与用途、章节或文件、选区及作者显式选择传给公共选材入口。复用 `TaskScope`、`InputProvider.select_ids` 和固定任务已有的 `selection` 参数。选区供所有者本地匹配，持久引用绑定文件版、范围及哈希。按已选 ID 和版本复核，维持隔离专题原有发送范围。[作用域与提供方](../../../paperpilot/services/agent_module_context.py) · [固定任务选材](../../../paperpilot/services/agent_module_tasks.py)
- **所有者分工。** REQ-003 只返回一个当前结构，缺少结构版的旧稿回退到文本。REQ-002 按选区匹配中文句内名称、英文术语和别名，合并授权的显式选择，同一术语版本只呈现一次。写作快照移除已由提供方接管的重复拼接。伴写、跟写、续写和指定修改保留各自的目标、锚点及提示。[大纲](../../../paperpilot/services/outline.py) · [术语](../../../paperpilot/services/terminology.py)
- **关闭条件。** 用含“相位裕度”和 Fluxmeter 的同稿选区比较后台、对话、委派和起草工具的实际请求。对适用消费者，只有当前章目标、两种定义各出现一次，未选无关项缺席。另验显式选择、别名、提供方缺席及只有旧文本大纲的论文。[同稿复现](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#同一段方法正文模型实际收到了什么)

## 正式大纲的来源

- **交付接口。** 宿主为每个成果版本关联原运行和候选形成时的两个截止位置。REQ-003 在 `outline.decide_candidate` 与 `structure_integration.apply` 的原提交事务内继承这些记录，并标明本次实际取代的目标对象及旧版本。提交前仍校验目标基础版。提交后该条用于历史追溯，其余外部引用按其版本与授权继续复核。同一提供方的其他引用仍逐项检查。[成果记录](../../../paperpilot/services/agent_module_context.py) · [结构提交](../../../paperpilot/services/structure_integration.py)
- **关闭条件。** 两个入口均可在 v2 提交后立即从当前结构继续起草，作者能查到 v1 及使用过的术语、创新等来源。再改一项已用术语，两条路径都提示该对象和版本。候选形成后才发生的调用或读取不应算到它名下。阶段草稿和正式论证建议用同一读回方式复核。[大纲决定](../../../paperpilot/services/outline.py) · [结构工作区回归](../../../tests/test_structure_workspace.py)

## 论证节点的下游读取

- **交付接口。** REQ-004 以正式图为来源提供当前节点 ID、图或节点版本、内容和状态，在所有者内处理旧表回退。REQ-003 同时切换可关联节点列表与已保存链接的状态读取。REQ-013 同时切换报告的依赖指纹与实际分析上下文。REQ-025 通过同一图写入保存稿件节点，直接编辑、对话采纳及导入均交回正式 ID。[图所有者](../../../paperpilot/services/logic_graph.py) · [大纲关联](../../../paperpilot/services/outline.py) · [引文审查](../../../paperpilot/services/citation_support.py)
- **关闭条件。** 通过三个写入入口分别提交节点，再从大纲和引文两处比较实际读到的 ID 与内容。编辑或删除节点后检查旧链接及报告状态，并用只有兼容图的旧论文对照。论证图给写作提供 `evidence`。[导入与对话对照](evidence/writing-handoff-20261127/import_handoffs.py)

## 导入术语的版本与片段

- **交付接口。** REQ-002 扩展术语所有者的事务内写入，接收论文、术语 ID、期望版本、定义、原件与片段引用、请求身份，返回实际版本。直接编辑继续用原入口。REQ-025 在 `manuscript_group` 保存点内传入原连接和预览里选中的来源。术语保存旧版快照、新版定义与出处，导入保存分组结果。[术语版本](../../../paperpilot/services/term_comparison.py) · [导入保存点](../../../paperpilot/services/manuscript_apply.py)
- **关闭条件。** 替换后 `history` 读回 v1 原定义与 v2 新定义，v2 能定位本次 `source_id` 和 `fragment_id`。同请求重放返回原回执，相同请求号改参按冲突处理。组内后项失败时整组回滚，独立成功组仍可读。[导入术语反例](evidence/writing-handoff-20261127/import_handoffs.py) · [分组回滚回归](../../../tests/test_manuscript_import.py)

## 跨阶段委派

- **交付接口。** `redmaple_runtime.delegate` 在确定子任务身份后，将实际阶段、用途、消费者和目标传给宿主。宿主按子作用域和原授权的材料、版本、接收方取交集，只发送交集中的适用材料。需要使用超出原范围的输入时，在发送前取得新的预检和授权。子任务及工具调用沿用父运行预算和回执，各自记录实际用料。REQ-014 继续承担已绑定提供方的传输。[委派](../../../paperpilot/services/redmaple_runtime.py) · [发送守卫](../../../paperpilot/services/agent_runtime.py)
- **关闭条件。** 注册两个分阶段材料提供方，对照直达与委派到第二阶段的请求。已授权时两者都得到第二阶段材料，第一阶段专用材料缺席。再验同阶段、可选模块缺席、越权时零发送，以及子阶段工具内调用仍遵循该工具的消费者声明。[扩展接口复现](AGENT-WRITING-HANDOFF-AUDIT-20261127.md#需要整改的接口)

## 静态核查事项

| 交接 | 行为对照与落点 |
|---|---|
| 导入替换题录、导入大纲 | REQ-025 先记录替换前后论文链接、历史、正式章节与旧文本视图。REQ-005、REQ-003 分别提供事务内公开写入，再复验旧链接、分组失败和重放。 |
| OA 确认写语料 | REQ-018 保留抓取、附件和确认请求，REQ-009 持有选中证据、语料首版、授权和索引。用同一次确认的事务、回滚和重复请求检查两端。 |
| 格式报告供 Agent 审阅 | REQ-017 先核对报告 ID、目标文件与有效配置的依赖和过期读回。需要审阅格式的专题注册版本化只读报告，单独核对普通写作的有效偏好、授权范围和发布条件。 |

这些入口有源码证据，行为对照待执行。分工中另外列有公共接口变更影响的消费者。[静态核查证据与源码](WRITING-MODULE-DEPENDENCIES.md#需要特别辨认的接口)

## 旧数据与恢复

1. 先让读取端识别旧快照、旧产物和新调用记录，再按接口修订写入新记录。旧候选按原协议和原快照回查。有足够历史引用时按所有者校验，来源不足以证明可采纳时保留回看并从当前材料重新生成。回退读新字段的版本前，先确认待审记录仍能安全复核。
2. 固定到历史版本的结果、图像、PDF、内容历史和恢复副本，验证所选对象仍可读并获授权。需当前有效的术语、语料或文风规则则复核原引用。原记录保存的模型回执用于重放和对账，继续派生草稿继承此前的来源截止位置。
3. 导入目标的兼容读取和写入都归所有者。用旧文本大纲、旧论证表、缺术语历史的论文验证首轮读取和下一次合法写入。已有历史缺口只记录可从原快照或批次核实的出处。实施和复测优先使用隔离库，迁移设计不批量重写正式论文。

## 模块分工

点击工程包可直达该模块的接口、上游与下游、验收用例。目录入口按源码中的需求归属列出，共 37 个唯一入口、45 条入口与需求的对应关系。红枫基座另有宿主工程包。REQ-012 已拆分为 REQ-022、023、024。[目录源码](../../../paperpilot/services/workspace_catalog.py)

| 当前工程包 | 目录入口 | 本轮分工 | 模块交付 |
|---|---|---|---|
| [AGENT-BASE 红枫运行宿主 v2](packages/AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) | 运行宿主 | 接口修复 | 按实际调用绑定材料，在候选与正式成果上保留原运行和两个截止位置。 |
| [REQ-001 写作任务与候选 v24](packages/REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) | `manuscript`、`versions`、`tasks`、`agent` | 接口修复 | 送模、候选读回与决定都以实际使用的来源为准，提交时复核目标版本。 |
| [REQ-002 术语库 v17](packages/REQ-002/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) | `terms` | 接口修复 | 统一局部选区的术语选择，由术语所有者保存导入替换的两个版本及来源。 |
| [REQ-003 章节大纲与 Traceify v17](packages/REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) | `outline` | 接口修复 | 提供唯一的当前章节，两个正式提交入口继承原运行，通过论证所有者读取可关联节点。 |
| [REQ-004 论证图 v16](packages/REQ-004/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) | `logic` | 接口修复 | 正式图与历史兼容图共用所有者的节点读取接口，供大纲和引文读取。 |
| [REQ-005 论文库、题录与发布 v29](packages/REQ-005/v29/ENGINEERING-PACKAGE.md#写作主线接口修正) | `references`、`release`、`papers` | 静态核查 | 将稿件替换题录链接和历史的写入交给参考文献所有者，联验发布读取。 |
| [REQ-006 自动伴写 v16](packages/REQ-006/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) | `companion` | 接入与联验 | 伴写使用公共选材、候选复核和文件基础版，保留局部任务范围。 |
| [REQ-007 局部跟写 v13](packages/REQ-007/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) | `follow` | 接入与联验 | 让跟写选区和显式来源进入公共选材接口，逐项检验来源过期。 |
| [REQ-008 分段续写 v14](packages/REQ-008/v14/ENGINEERING-PACKAGE.md#写作主线接口修正) | `continue`、`tasks` | 接入与联验 | 分段保留各自的正式大纲节点、目标基础版、实际来源和预算回执。 |
| [REQ-009 语料与证据版本 v13](packages/REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) | `corpus` | 接口修复 | 逐项验证已用语料的论文、版本和授权，并给 OA 确认提供事务内证据写入。 |
| [REQ-010 指定部分修改 v11](packages/REQ-010/v11/ENGINEERING-PACKAGE.md#写作主线接口修正) | `modify` | 接入与联验 | 修改指令、指定范围和实际来源进入同一预检，逐项采纳继续校验目标版本。 |
| [REQ-011 编译、PDF 与工程引用 v17](packages/REQ-011/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) | `citation`、`compile`、`pdf` | 兼容回归 | 构建读取当前正式图，已冻结的源码、题录、资产和 PDF 按原快照回查。 |
| [REQ-013 引文与支撑审查 v13](packages/REQ-013/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) | `compare`、`citation` | 接口修复 | 报告依赖指纹和实际分析输入从同一正式论证图读取。 |
| [REQ-014 模型与提供方 v16](packages/REQ-014/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) | `model`、`agent` | 兼容回归 | 使用宿主已绑定的提供方和调用守卫，观测实际发送范围、预算和回执。 |
| [REQ-015 编辑器与人工修订 v16](packages/REQ-015/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) | `manuscript`、`revision`、`versions`、`revisions`、`recovery` | 接入与联验 | 在实际正文写入事务内同时核对候选来源、文件基础版和选区。 |
| [REQ-016 工作区隔离与领域复用 v27](packages/REQ-016/v27/ENGINEERING-PACKAGE.md#写作主线接口修正) | `domain`、`papers` | 兼容回归 | 跨论文复制取得目标论文的对象身份、版本和授权，原论文的运行独立。 |
| [REQ-017 论文配置与格式检查 v20](packages/REQ-017/v20/ENGINEERING-PACKAGE.md#写作主线接口修正) | `domain`、`paper` | 静态核查 | 有效偏好继续作为约束，格式报告的只读接入须保留报告自身的依赖版本。 |
| [REQ-018 外部论文 OA 导入 v8](packages/REQ-018/v8/ENGINEERING-PACKAGE.md#写作主线接口修正) | `import` | 静态核查 | OA 确认在原事务内调用语料所有者写入原文、选中片段和首版授权。 |
| [REQ-019 论文检索与候选 v13](packages/REQ-019/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) | `search` | 兼容回归 | 检索候选经作者选择交题录或 OA 导入，写作来源引用实际确认后的对象。 |
| [REQ-020 文风学习 v4](packages/REQ-020/v4/ENGINEERING-PACKAGE.md#写作主线接口修正) | `style` | 兼容回归 | 仅将获批且仍获授权的文风规则交给相应消费者，并保留其版本来源。 |
| [REQ-021 五阶段规划与研究 v10](packages/REQ-021/v10/ENGINEERING-PACKAGE.md#写作主线接口修正) | `research`、`release`、`progress`、`resources` | 兼容回归 | 委派遵循子阶段，阶段草稿与确认前缀保留各自的来源和状态。 |
| [REQ-022 图像资产与版本 v10](packages/REQ-022/v10/ENGINEERING-PACKAGE.md#写作主线接口修正) | `images` | 兼容回归 | 保留作者选定图像的资产 ID、版本与校验值，插入正文独立校验文件。 |
| [REQ-023 绘图与编辑任务 v10](packages/REQ-023/v10/ENGINEERING-PACKAGE.md#写作主线接口修正) | `draw` | 兼容回归 | 媒体固定任务只发送已授权的绘图规格与选定图像，继续按原候选恢复。 |
| [REQ-024 视觉证据与图文核验 v10](packages/REQ-024/v10/ENGINEERING-PACKAGE.md#写作主线接口修正) | `vision` | 兼容回归 | 核验报告绑定所选图像、语料与权限，下游读取本次有效的报告投影。 |
| [REQ-025 已有稿件导入 v4](packages/REQ-025/v4/ENGINEERING-PACKAGE.md#写作主线接口修正) | `manuscript-import` | 接口修复 | 在既有导入组内通过目标所有者提交论证节点、术语版本、稿件片段与幂等回执。 |
| [REQ-026 结果与图表 v2](packages/REQ-026/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) | `results` | 兼容回归 | 固定的数据集版本保持可读，匿名分组和制图分别沿用原授权及人工采纳。 |
| [REQ-027 论文创新点 v1](packages/REQ-027/v1/ENGINEERING-PACKAGE.md#写作主线接口修正) | `innovations` | 兼容回归 | 已确认创新作为普通约束与术语和章节目标组合，正式成果保留各自引用。 |

## 复测与交接

这次分发对应的根目录源码共 561 个文件，汇总 SHA-256 为 `7f32d429deed836aaab3f866c93ef9968b18ee3a5a28f1a3f2b7531658acf96d`。模块工程修订只登记方案，原有测试和阶段回执按其原日期与指纹回查。

从项目根目录用临时 SQLite、隔离论文和本地模型替身复跑两个已保存的后端样本。上次同基线记录是语料两项失败，导入两项失败、对话采纳对照一项通过。其余三种交接的送模或正式成果对照见复审记录，实施时分别补进选区、结构工作区和运行宿主的回归。下列命令及各工程包的“验收”均为待执行的修复检查。[同基线验证记录](WRITING-MODULE-DEPENDENCIES.md#验证与接续) · [同稿、正式成果与委派记录](AGENT-WRITING-HANDOFF-AUDIT-20261127.md)

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
python -X utf8 -m pytest -q -p no:cacheprovider docs/handoff/project-development/evidence/writing-handoff-20261127/corpus_adoption.py docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py
```

每项关闭时在迁移台账记入源码指纹、实施模块、隔离样本、真实执行的命令和结果。涉及发送时同时记录消费者及所用对象版本，涉及写入时记录原请求、目标基础版、提交回执及下游读回。浏览器联调另按本轮授权执行。[迁移台账](FRONTEND-MODULE-MIGRATION.md#当前状态) · [前端测试授权](FRONTEND-BASELINE.md#前端测试授权)
