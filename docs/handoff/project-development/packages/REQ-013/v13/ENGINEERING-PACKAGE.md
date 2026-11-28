# REQ-013 v13 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 · 接口待修复。目录入口 `compare`、`citation`。

- 将 `citation_support.dependencies` 与 `analyze` 中直接查询 `logic_nodes` 的两处读取一起替换为 REQ-004 的版本化节点投影。保留报告已有字段、文件锚点与失效说明，让报告指纹覆盖实际参与分析的节点内容。
- 逐项文献支撑审查仍只发送作者预检选中的论断和许可来源，建议经审阅进入人工修订。引文键扫描仍由工程检查路径执行。
- **验收。** 导入或对话采纳论点后，分析上下文与依赖计算都可定位同一节点。修改该节点后旧报告提示重新核对。逐项来源撤权及固定任务恢复沿用原论断与回执。

**对应方案**　[论证节点的下游读取](../../../WRITING-HANDOFF-REMEDIATION.md#论证节点的下游读取) · [后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳)

**协作模块**　[论证图](../../REQ-004/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [语料与证据版本](../../REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) · [已有稿件导入](../../REQ-025/v4/ENGINEERING-PACKAGE.md#写作主线接口修正)

[报告依赖与分析](../../../../../../paperpilot/services/citation_support.py) · [逐项审查](../../../../../../paperpilot/services/citation_review.py) · [现有审查回归](../../../../../../tests/test_req013_citation_support.py) · [导入论证对照](../../../evidence/writing-handoff-20261127/import_handoffs.py)
