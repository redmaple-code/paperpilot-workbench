# REQ-008 v14 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 · 待接入或联验。目录入口 `continue`、`tasks`。

- 创建批次时沿用 REQ-003 的正式节点 ID 和版本。把当段的节点、选区、显式资料与目标基础版传到公共发送入口。各段候选关联自己的调用及来源截止位置，通过同一决定接口写入。续写所有者继续负责段状态、预算预留及恢复。
- **验收。** 两段选择不同资料并分别生成。仅第二段使用的语料换版时，第一段在其余依赖有效时可采纳。修改所选大纲节点或目标文件时阻断受影响段。恢复同一段回到原候选与预算记录。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [编辑器与人工修订](../../REQ-015/v16/ENGINEERING-PACKAGE.md#写作主线接口修正)

[分段与节点](../../../../../../paperpilot/services/continuation.py) · [预算恢复](../../../../../../paperpilot/services/continuation_budget.py) · [续写回归](../../../../../../tests/test_req008_continuation.py)
