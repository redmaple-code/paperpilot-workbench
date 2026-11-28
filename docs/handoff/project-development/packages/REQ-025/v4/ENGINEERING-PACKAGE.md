# REQ-025 v4 工程设计与验证

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 接口待修复。目录入口 `manuscript-import`。

- 在 `manuscript_apply._write_logic` 经 REQ-004 的图写入提交节点，以正式节点 ID 回填。把 `_write` 的术语替换分支交给 REQ-002，携带期望版本、请求 ID 和预览中可定位的原件及片段。维持 `manuscript_group` 保存点，所有者使用调用方连接。
- 题录和大纲另走静态核查。将 `_replace_reference` 的链接与历史写入交 REQ-005，`_write_outline` 经 REQ-003 的公开命令同步正式结构和旧稿回退。批次保留目标论文、分组结果、来源、失败组和原回执。
- **验收。** 导入论点后立即从大纲与引文两处读回。替换术语后从术语历史读回 v1、v2 和稿件片段。组内失败全部回滚、已完成组可读、同请求重试无重复写入。再验建论文前的逐片授权和原回执恢复。

**对应方案**　[论证节点的下游读取](../../../WRITING-HANDOFF-REMEDIATION.md#论证节点的下游读取) · [导入术语的版本与片段](../../../WRITING-HANDOFF-REMEDIATION.md#导入术语的版本与片段) · [静态核查事项](../../../WRITING-HANDOFF-REMEDIATION.md#静态核查事项)

**协作模块**　[术语库](../../REQ-002/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [论证图](../../REQ-004/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [论文库、题录与发布](../../REQ-005/v29/ENGINEERING-PACKAGE.md#写作主线接口修正)

[分组采纳](../../../../../../paperpilot/services/manuscript_apply.py) · [导入批次](../../../../../../paperpilot/services/manuscript_import.py) · [分组回滚](../../../../../../tests/test_manuscript_import.py) · [导入对照](../../../evidence/writing-handoff-20261127/import_handoffs.py)
