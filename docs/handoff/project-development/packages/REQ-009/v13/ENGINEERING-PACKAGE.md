# REQ-009 v13 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 · 接口方案。目录入口 `corpus`。

- 以 `authorized_source` / `validate_agent_reference` 统一解释写作来源，返回本论文对象 ID、实际原文版和可用状态。让后台已选语料与动态工具读取使用相同的校验规则，给 REQ-001 明确指出被更正、撤权或不可读的那项来源。
- OA 确认另列为所有权核查。与 REQ-018 复核后，把作者确认的原文、选中片段、首版授权与索引写入封装为同连接调用。导入任务和尝试状态由 REQ-018 提交。
- **验收。** 同一候选下已用语料换版或撤权均阻断写入，新增未发送语料仍能采纳。复制到另一论文的语料依目标论文授权。OA 另验确认重试和组内失败后证据、语料、索引一致。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [静态核查事项](../../../WRITING-HANDOFF-REMEDIATION.md#静态核查事项)

**协作模块**　[写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [外部论文 OA 导入](../../REQ-018/v8/ENGINEERING-PACKAGE.md#写作主线接口修正) · [引文与支撑审查](../../REQ-013/v13/ENGINEERING-PACKAGE.md#写作主线接口修正)

[来源与授权](../../../../../../paperpilot/services/corpus_lifecycle.py) · [生命周期回归](../../../../../../tests/test_req009_lifecycle.py) · [实际采纳反例](../../../evidence/writing-handoff-20261127/corpus_adoption.py)

### 2026-11-28 实作交接

工程修订 4。独立页 `/modules/corpus?project=<ID>` 和对话 `/?project=<ID>#chat/knowledge/corpus` 共用语料检索、来源血缘和刷新 API。写作候选显示引用的语料版本及过期原因。[语料组件](../../../../../../static/resource-workbench-ui.js) · [检索组件](../../../../../../static/development-ui.js) · [候选展示](../../../../../../static/workflow-ui.js)

| 交接 | 可调用接口和结果 |
|---|---|
| 写作与红枫工具 | `corpus_lifecycle.authorized_source(conn, project_id, ref, with_text=False)` 接收 `id` 和整数原文 `version`，允许附 `project_id` 作归属复核。返回本论文来源、版本、状态和权限，按需返回原文。无效引用为 `422 invalid_source`，跨论文、撤权或不可读为 `403 access_denied`，可用原文已换版为 `409 stale_version`。 `validate_agent_reference` 用于显式引用及动态读取回执。 |
| REQ-001 后台候选 | `writing_source_conflicts(conn, project_id, manifest)` 逐项复核送模快照中的语料；候选和采纳冲突返回 `source_conflicts`，包含来源 ID、原文版本和原因。非语料材料继续核对快照，旧记录沿用原项目版本基线。采纳在已有写入事务中复核这些来源与目标版本，重放读回首次写入的版本号。 |
| 对话候选 | `read_knowledge(kind=corpus)` 返回实际命中片段和来源版本，红枫保存读取顺序及候选截止位置。已发送的语料目录按原引用逐项复核。新增条目后，已用来源完整且仍获准的候选可继续审阅。 |
| REQ-018 OA 确认 | `commit_import_evidence(conn, project_id, import_id, ...)` 在原连接中写入所选片段、证据、已授权 v1 和索引，返回 `evidence_id`、`corpus_id`、`source_version`。刷新后同次确认仍可用 `import_evidence_receipt` 读回首版。取消通过 `revoke_import_sources` 撤回原文授权并清除索引。导入状态、事务提交和附件清理由 OA 入口负责。 |

[语料所有者](../../../../../../paperpilot/services/corpus_lifecycle.py) · [写作快照](../../../../../../paperpilot/services/context.py) · [后台候选](../../../../../../paperpilot/services/ai_jobs.py) · [采纳及 OA 调用点](../../../../../../app.py)

#### WENO-AS 语料与验证

从项目固定的 30 页 WENO-AS 样稿抽取 9 段原文，覆盖双后验、阶跃反例、计算设置、线性平流、Riemann 算例、Shu–Osher、消融、计算量和局限。样本保留 PDF 页码、章节和原件 SHA-256，合并了 PDF 的换行与汉字间排版空格。摘录与来源 · 原稿登记

| 验证链路 | 下游读回 |
|---|---|
| 自抽语料 → 所有者 → 检索与研究 | 9 段各生成一个授权 v1 和对应索引。研究资料目录读回同一批 ID 与版本。检索命中阶跃反例 `49/48`，返回原文。跨论文复制得到新 ID，目的地确认授权后读取该副本 v2。 |
| 后台写作 → 候选 → 正文 | 模型替身收到阶跃原文一次。候选绑定原运行、调用截止位置及语料 v1。模拟换版或撤权后采纳返回 409，正文无版本增量。新增未用语料仍可采纳并从正文读回新版本，作者随后编辑再重放也返回原写入版本。 |
| 对话 → 按需读取 → 起草工具 | 红枫动态读取的回执及模型实际收到的工具结果指向同一原文 v1，起草调用实收相同片段。新增未用语料后可接受候选。已用来源刷新后应用报 `stale_version`。 |
| OA 确认 → 证据与检索 | 对替身预览只确认所选段，检索返回来源页码。索引写入后注入故障，证据、语料、首版和索引随同一次事务回滚。重试成功，复报原证据与首版 ID。固定原件的 30 页均由实际 PDF 解析器提取到文本。确认第 1 和第 8 页后读回 v1，刷新到 v2 后重放确认仍返回原证据及 v1。 |

从根目录以进程内业务 API、临时 SQLite 和本地模型替身验证。实际 PDF 解析使用本机固定原件，OA 下载使用本地替身。供 REQ-001 和 REQ-018 复用上述接口与回执。浏览器交互、真实模型和外部 OA 下载待验。WENO-AS 用例 · [前端验收规则](../../../FRONTEND-BASELINE.md#前端测试授权)

#### 复跑命令与结果

使用 Python 3.11.4、SQLite 3.42.0、Node 22.19.0。根目录 561 个文件按既定方法复核为 `5a7b649064db49bb0c65e05e53a578ff9f31696a030a102822be1fd62d5ef493`。[源码指纹算法](../../../FRONTEND-BASELINE.md#开发基准)

开工时原反例两项均失败，更正后的旧值写入正文且新增未用语料阻断采纳。联验后两个反例通过。跨模块回归把两条依赖旧输出格式的断言更新为实际章目标、术语定义及来源版本核对。[对照用例](../../../evidence/writing-handoff-20261127/corpus_adoption.py) · [写作回归](../../../../../../tests/test_req001.py)

以下命令依次通过 43 项写作与 WENO-AS 后端用例、105 项语料及相邻模块回归和 8 项离线 JavaScript 用例。WENO-AS 专项含 7 项。前端候选组件亦通过语法检查。

```powershell
$env:PYTHON_DOTENV_DISABLED='1'
python -X utf8 -m pytest -q -p no:cacheprovider --tb=short tests/test_req009_weno_as.py tests/test_req001.py tests/test_req007_008_context.py tests/test_req008_continuation.py tests/test_req010_modifications.py tests/test_req015_editor.py docs/handoff/project-development/evidence/writing-handoff-20261127/corpus_adoption.py
python -X utf8 -m pytest -q -p no:cacheprovider --tb=short tests/test_req009_lifecycle.py tests/test_stage3_corpus_outline.py tests/test_imports.py tests/test_req018_commit_cleanup.py tests/test_req018_cleanup.py tests/test_req018_isolation.py tests/test_req018_recovery.py tests/test_module_migration.py tests/test_agent_module_context.py tests/test_agent_actions.py tests/test_req013_citation_support.py tests/test_req024_evidence.py tests/test_req020_learning.py tests/test_req020_and_edge_cases.py
node --test --test-concurrency=1 tests/agent_conversation_store.test.cjs tests/editor_live.test.cjs
node --check static/workflow-ui.js
```
