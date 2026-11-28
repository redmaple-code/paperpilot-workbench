# REQ-004 v16 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 接口待修复。目录入口 `logic`。

- 在 `logic_graph.read_graph` / `save_graph` 旁提供当前节点读取，可按论文列出节点或按 ID 取一个。提供稳定 ID、可比较的版本、标签、内容与适用关系。旧论文由所有者处理 `logic_nodes` 回退，并保留旧资源链接的版本语义。写作材料仍声明为 `evidence`。
- 把直接编辑和对话中的兼容同步收回到所有者边界。由 REQ-025 写正式图，REQ-003 和 REQ-013 从所有者读回。另读回正式论证建议所保留的运行来源，核对调用 `record_usage` 的路径。
- **验收。** 分别从直接编辑、对话采纳和稿件导入写一个节点。大纲可关联资源与引文分析都返回当次 ID 和内容。再改名、删除并读回旧链接，确认下游能识别更新或缺失。

**对应方案**　[论证节点的下游读取](../../../WRITING-HANDOFF-REMEDIATION.md#论证节点的下游读取) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源)

**协作模块**　[章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [引文与支撑审查](../../REQ-013/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) · [已有稿件导入](../../REQ-025/v4/ENGINEERING-PACKAGE.md#写作主线接口修正)

[图版本](../../../../../../paperpilot/services/logic_graph.py) · [对话写入](../../../../../../paperpilot/services/agent_business_integration.py) · [旧投影装配](../../../../../../app.py) · [两个消费者的对照](../../../evidence/writing-handoff-20261127/import_handoffs.py)
