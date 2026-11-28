# REQ-002 v17 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 · 接口待修复。目录入口 `terms`。

- 在 `terminology.AGENT_INPUT` 所属模块接收显式术语 ID 和局部选区。显式项按授权保留，自动匹配覆盖中文句内名称和别名。按术语 ID 和版本去重。全篇任务及单独的术语分类继续使用各自获准的范围。
- 从 `term_comparison.edit_term` 抽取或扩展事务内写入能力，接受目标论文、术语 ID、期望版本、变更、请求身份和稿件 `source_id` / `fragment_id`。保留原编辑入口的命名冲突检查和旧版快照，给新版挂本次片段。REQ-025 使用原连接调用，`history` 提供读回。
- **验收。** 同一中英混合选区使相位裕度、Fluxmeter 及命中别名各归到相应定义，无关项缺席。导入替换后读回 v1 与 v2 及新版片段，重试不升到 v3。已用术语换版后，正式大纲能指出对应术语。

**对应方案**　[章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材) · [导入术语的版本与片段](../../../WRITING-HANDOFF-REMEDIATION.md#导入术语的版本与片段) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源)

**协作模块**　[写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [已有稿件导入](../../REQ-025/v4/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正)

[术语提供方](../../../../../../paperpilot/services/terminology.py) · [版本与写入](../../../../../../paperpilot/services/term_comparison.py) · [术语编辑回归](../../../../../../tests/test_term_comparison.py) · [导入反例](../../../evidence/writing-handoff-20261127/import_handoffs.py)

### 2026-11-28 实施交接

- REQ-025 在 `manuscript_group` 保存点内调用 `term_comparison.write_imported_term(conn, project_id, term_id, expected_version=current['version'], definition=data['definition'], request_id=request, batch_id=bid, evidence=item['evidence'])`。沿用预览中的 `source_id`、`fragment_id` 和 `quote`；返回值含正式术语 `id` 和 `version`。旧版冲突为 `term_version_conflict`，同请求改参为 `idempotency_key_reused`，来源不可用时按原分组协议回滚。[术语所有者](../../../../../../paperpilot/services/term_comparison.py)
- `terminology.AGENT_INPUT` 修订 3 通过 `select_ids(conn, scope, instruction, selection)` 合并本论文有效的显式术语 ID 与选区命中。对话预检和运行接收 `selected_ids.terms`，后台继续接收 `context_source_ids`。写作直接使用提供方渲染的术语。旧修订 2 回查沿用原投影。大纲的引用包含术语名称、ID、版本和历史入口。[术语选材](../../../../../../paperpilot/services/terminology.py) · [写作快照](../../../../../../paperpilot/services/context.py) · [对话请求](../../../../../../paperpilot/domain/agent_conversation_schemas.py)
- 起始反例复现为 `1 failed`。替换后的历史只读到 `[2]`，v2 `sources=[]`。接线后由 REQ-025 的原导入入口读回两个版本和新版证据。[导入采纳](../../../../../../paperpilot/services/manuscript_apply.py) · [复现用例](../../../evidence/writing-handoff-20261127/import_handoffs.py)

#### WENO-AS 模块验证

使用项目登记的 30 页 WENO-AS 原件，先校验原件 SHA-256，再导入测试临时 SQLite。进程内调用根目录应用的业务 API，生成环节使用本地模型替身。独立入口 `/modules/terms?project=<ID>`、原入口 `/terms?project=<ID>` 和对话 `#chat/knowledge/terms` 按共用组件与 API 的源码核对。浏览器验收待授权。样稿指纹 · [前端基准](../../../FRONTEND-BASELINE.md#当前页面与-agent-接线)

| 模块 | 实测结果 |
| --- | --- |
| 术语选材 | 原始对照覆盖中文句内的「相位裕度」、`Fluxmeter`、多个别名、显式 ID、跨论文过滤、分类范围及旧修订 2 回查。 |
| 跟写 | 用第 1 页中英选区选中变分权重格式、一阶临界点、`WENO-Z+`，另显式选中分辨率后验。四项定义在模型入参中各出现一次，候选来源指向对应条目。另有 40 个旧预筛相关条目时，显式选择仍进入实际请求。 |
| 红枫对话 | 总对话、写作委派和起草工具的模型请求各收到同样的四项定义与章目标。卸下术语提供方后，大纲仍可预检。 |
| 已有稿件导入 | 用第 13 页定位 `WENO-AS` 的权重原文。历史显示 v1 原定义及 v2 新定义，v2 可按原件与片段 ID 回查。同请求重放仍返回 v2。核对片段缺失、基础版冲突、同请求改参和保存点回滚。 |
| 正式大纲 | 节点建议及 Traceify 两条路径均从大纲 v1 提交到 v2，初次读回可用。新增未用术语后仍可用。已用「一阶临界点」从 v1 升至 v2 后，两条路径均提示复核「一阶临界点 v1」。 |

Python 3.11.4 下三批合计 `79 passed`，包括 WENO-AS 专项 5 项和原中英选材对照 1 项。最后调整术语失效提示后，专项和动态读取复测 `7 passed`。根目录 561 个文件按前端基准在 04:20（北京时间）复核，汇总 SHA-256 为 `6d44cd877e62bcf4f9468098e8ca22cf6cab0074544605c815152a669ccb3f90`。[专项用例](../../../../../../tests/test_req002_weno.py) · [指纹算法](../../../FRONTEND-BASELINE.md#开发基准) · [迁移记录](../../../FRONTEND-MODULE-MIGRATION.md#当前状态)

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
python -X utf8 -m pytest -q -p no:cacheprovider tests/test_req002_weno.py --tb=short
python -X utf8 -m pytest -q -p no:cacheprovider tests/test_req002.py tests/test_term_comparison.py tests/test_domain_reference_terms.py tests/test_manuscript_import.py tests/test_agent_module_context.py tests/test_structure_workspace.py tests/test_req007_008_context.py tests/test_innovation_points.py docs/handoff/project-development/evidence/writing-handoff-20261127/import_handoffs.py::test_imported_term_replacement_preserves_versions_and_source --tb=short
python -X utf8 -m pytest -q -p no:cacheprovider tests/test_agent_conversations.py::test_legacy_turn_replay_survives_paper_root_adoption tests/test_agent_conversations.py::test_same_request_replays_without_model_send_and_rejects_different_input tests/test_agent_conversations.py::test_project_conversation_and_target_isolation tests/test_module_migration.py::test_dynamic_reads_expire_after_term_edit_or_reference_unlink tests/test_module_migration.py::test_outline_recover_after_provider_commit_and_scope_checks tests/test_module_migration.py::test_background_writing_receipt_restores_only_candidate --tb=short
python -X utf8 -m pytest -q -p no:cacheprovider tests/test_req002_weno.py tests/test_module_migration.py::test_dynamic_reads_expire_after_term_edit_or_reference_unlink --tb=short
```
