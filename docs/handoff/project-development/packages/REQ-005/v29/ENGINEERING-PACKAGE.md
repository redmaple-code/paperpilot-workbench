# REQ-005 v29 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待作行为对照。目录入口 `references`、`release`、`papers`。

- 核查 `manuscript_apply._replace_reference` 直接操作论文题录链接及其历史的分支。由 `reference_library` 提供支持调用方事务的替换，接收论文、原链接和期望版本、目标题录版与请求 ID。REQ-025 保留批次和片段证据。继续由作者显式提交工程书目。
- **验收。** 先在隔离论文记录替换前后题录、引用键及链接历史，再走新接口对照。过期目标退回原预览，分组失败回滚，重试只有一份回执。发布模块仍从选定构建和正式图取证，按原规则处理论证告警。

**对应方案**　[静态核查事项](../../../WRITING-HANDOFF-REMEDIATION.md#静态核查事项) · [论证节点的下游读取](../../../WRITING-HANDOFF-REMEDIATION.md#论证节点的下游读取) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[已有稿件导入](../../REQ-025/v4/ENGINEERING-PACKAGE.md#写作主线接口修正) · [论证图](../../REQ-004/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [编译、PDF 与工程引用](../../REQ-011/v17/ENGINEERING-PACKAGE.md#写作主线接口修正)

[题录链接](../../../../../../paperpilot/services/reference_library.py) · [发布条件](../../../../../../paperpilot/services/project_lifecycle.py) · [书目交接回归](../../../../../../tests/test_stage4_bibliography.py)
