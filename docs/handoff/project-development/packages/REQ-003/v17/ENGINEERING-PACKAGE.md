# REQ-003 v17 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 的设计基线。目录入口 `outline`。

- 对写作调用以 `read_outline` 读取当前结构，只有文本大纲的论文由同一接口返回兼容视图。将章节节点、目标和版本交给 REQ-001/008。`list_linkable_resources` 与已有链接的 `_resource_state` 同时改读 REQ-004 的节点投影。
- 在 `outline.decide_candidate` 和 `structure_integration.apply` 的原事务中记录候选实际来源、原运行及截止位置。把此次推进的目标大纲旧版记为历史基础，保留术语、创新、其他对象的外部依赖。另按静态核查为 REQ-025 包装公开的事务内章节写入，并保留旧文本投影。
- **验收。** 两种采纳均从 v1 得到可立即继续使用的 v2。换版一个已用术语后都能读出该术语和版本。验证只有文本大纲的论文、导入节点的关联和编辑后状态，再验结构提交失败时回滚工作区与大纲。

**对应方案**　[章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源) · [论证节点的下游读取](../../../WRITING-HANDOFF-REMEDIATION.md#论证节点的下游读取) · [静态核查事项](../../../WRITING-HANDOFF-REMEDIATION.md#静态核查事项)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [术语库](../../REQ-002/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [论证图](../../REQ-004/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [已有稿件导入](../../REQ-025/v4/ENGINEERING-PACKAGE.md#写作主线接口修正)

[大纲所有者](../../../../../../paperpilot/services/outline.py) · [结构提交](../../../../../../paperpilot/services/structure_integration.py) · [结构事务回归](../../../../../../tests/test_structure_workspace.py) · [旧大纲并发回归](../../../../../../tests/test_req003_legacy_outline_concurrency.py)

### 2026-11-28 实作与 WENO-AS 分模块验证

工程修订 4。独立入口为 `/outline?project=<论文ID>#outline/nodes` 与 `/modules/outline?project=<论文ID>`，总对话从「资料与工具」进入同一大纲工作台。旧文本入口读取同一论文，由 `read_outline` 返回 `legacy_text`。独立页、对话提案和稿件导入使用同一个大纲所有者。续写在预检中带入作者所选章节 ID，提交时按相同选择重建上下文。[前端入口](../../../FRONTEND-BASELINE.md) · [续写预检](../../../../../../static/workflow-ui.js)

| 模块交接 | 调用与版本约定 | WENO-AS 下游读回 |
|---|---|---|
| REQ-003 → REQ-001、REQ-008 | `outline.writing_view` 以 `read_outline` 取得当前正式版本，按显式章节 ID、文件关联或导入的文件锚点选材。章节不属于当前大纲时返回 `422 outline_node_missing`。文本旧稿返回版本 0 的兼容视图。 | 同一中英选区的对话起草和后台续写实际请求均包含 v2 的方法章目标，以及按别名匹配的中文术语和英文术语各一次。只含文本的大纲仍可构建跟写上下文，术语提供方缺席时也可读取。 |
| 节点建议、对话提案和 Traceify → 正式大纲 | `outline.decide_candidate` 和 `structure_integration.apply` 在原事务提交正式版。对话的节点提案调用同一节点决定接口，在提交事务内由大纲登记成果。红枫 `inherit_artifact` 保存原运行的模型调用、工具读取截止位置和被本次写入取代的目标版本。 | 三条入口均从 v1 提交到 v2，读回原运行及 v1 历史基础。同请求回执仍对应 v2，候选形成后的无关读取缺席。新增未用术语时 v2 仍可用，已用「光滑度量」换版后返回 `module_context_stale`，注明原术语 v1。Traceify 写回阶段二草稿和工作区绑定。注入工作流写入异常时，大纲、工作区与来源记录一起回滚。 |
| REQ-004 → REQ-003 | `logic_graph.node_resources` 提供当前论证节点的 ID、内容和图版本，覆盖图所有者的旧图读取。大纲资源列表以及现有节点链接使用同一投影。 | 真实 WENO-AS 原稿导入的论证节点在正式图和大纲资源中具有相同 ID、内容和版本。创建链接后改名得到 `stale`，删除得到 `missing`。 |
| REQ-025 → REQ-003、Traceify | `outline.write_import_section` 使用调用方事务，检查 `base_version`，同时保存正式节点、旧文本投影和请求回执。基础版变化返回 `409 outline_conflict`。 | 固定样稿 30 页恢复 32 个章节，保留方法章的父子关系、来源文件和版本。从同一导入批次进入 Traceify 可读回原稿身份和正式章节 ID。重复采纳返回原回执。 |

验证采用根目录、临时 SQLite、进程内业务 API 和本地模型替身。真实 PDF 按既有 SHA-256 清单核验。生成与采纳场景采用据此建立的小型 WENO-AS 工作副本。REQ-001、REQ-004、REQ-008、REQ-021、REQ-025 的上述边已读回。引文分析侧的图投影联验归 REQ-013。浏览器与真实模型验收待授权。固定样稿清单 · [WENO-AS 专项](../../../../../../tests/test_req003_weno_handoff.py)

本轮两批 Python 回归分别通过 42 项和 79 项，含 5 项 WENO-AS 专项。Traceify 离线 JavaScript 回归通过 16 项，15 个 Python 文件与 `workflow-ui.js` 的静态语法通过。环境为 Python 3.11.4、pytest 8.4.1、Node 22.19.0。按前端基准计算的 561 个源码文件汇总 SHA-256 为 `5a7b649064db49bb0c65e05e53a578ff9f31696a030a102822be1fd62d5ef493`。WENO-AS 测试文件 SHA-256 为 `205d513554737c4f1c31b508ca5a0108bcddea130c7888340b1dcfe05cd08f93`。[前端基准指纹算法](../../../FRONTEND-BASELINE.md#开发基准)

项目阶段检查 `pm.py --project-root . check --stage verification --requirement REQ-003 --strict` 返回 1。整项 REQ 的实施覆盖和阶段回执仍需按 AC 复核，当前阶段状态为 `needs_review`。

#### 复跑命令

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
python -X utf8 -m pytest -q -p no:cacheprovider --tb=short tests/test_req003_weno_handoff.py tests/test_structure_workspace.py tests/test_stage3_corpus_outline.py tests/test_req003_legacy_outline_concurrency.py tests/test_manuscript_import.py
python -X utf8 -m pytest -q -p no:cacheprovider --tb=short tests/test_req007_008_context.py tests/test_req008_continuation.py tests/test_stage3_continuation.py tests/test_innovation_points.py tests/test_agent_module_context.py tests/test_module_migration.py tests/test_term_comparison.py tests/test_req021_startup.py tests/test_agent_actions.py tests/test_agent_business_tools.py
node --check static/workflow-ui.js
node --test --test-concurrency=1 tests/structure-native.test.mjs tests/traceify-host.test.mjs
```
