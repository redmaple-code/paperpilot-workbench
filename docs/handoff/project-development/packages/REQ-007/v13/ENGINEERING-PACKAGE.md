# REQ-007 v13 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待接入或联验。目录入口 `follow`。

- 保留跟写的示例选区、相邻正文和范围。把选区、文件与 `context_source_ids` 传给共享写作入口，读取 REQ-003 当前章目标与 REQ-002 匹配的定义。候选使用与发送相同的语料版本，由 REQ-001 接收采纳。
- **验收。** 复用含“相位裕度”和 Fluxmeter 的同稿样本，核对跟写真正收到的定义各一次、只有当前章目标，旧文本大纲单独可用。跑 12 改 8 与新增无关语料两个对照，同时比对正文和版本号。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材)

**协作模块**　[写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [术语库](../../REQ-002/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [语料与证据版本](../../REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正)

[后台快照](../../../../../../paperpilot/services/context.py) · [选区回归](../../../../../../tests/test_req007_008_context.py) · [跟写采纳反例](../../../evidence/writing-handoff-20261127/corpus_adoption.py)
