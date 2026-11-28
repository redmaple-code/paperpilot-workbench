# REQ-019 v13 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `search`。

- 在题录与 OA 接口收回所有者后，复核保存的检索候选、查询快照和交接回执。选择题录时进入 REQ-005 草稿，选择可用原文时进入 REQ-018，确认片段后由 REQ-009 提供写作引用。
- **验收。** 使用同一隔离检索快照分别交接到两条路径。只保存候选时写作调用不出现原文证据，明确确认的导入片段可定位到来源版本。重试与过期会话沿用原处理。

**对应方案**　[静态核查事项](../../../WRITING-HANDOFF-REMEDIATION.md#静态核查事项) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[论文库、题录与发布](../../REQ-005/v29/ENGINEERING-PACKAGE.md#写作主线接口修正) · [外部论文 OA 导入](../../REQ-018/v8/ENGINEERING-PACKAGE.md#写作主线接口修正) · [语料与证据版本](../../REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正)

[检索交接](../../../../../../paperpilot/services/academic_handoff.py) · [快照来源回归](../../../../../../tests/test_req019_snapshot_provenance.py)
