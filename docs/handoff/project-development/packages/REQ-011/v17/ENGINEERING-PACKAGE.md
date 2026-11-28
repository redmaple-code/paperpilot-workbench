# REQ-011 v17 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 4 · 待回归。目录入口 `citation`、`compile`、`pdf`。

- 核对新建构建时记录的正式论证信息，以及读取历史 PDF 时使用的构建 ID、快照和校验值。工程缺失引用键仍从工程定义计算，语义上下文由 REQ-013 接收。
- **验收。** 先构建并保留快照，再由稿件导入新论点并创建下一份构建。比较两次构建检查记录中的论证信息，回查第一份 PDF 仍对应第一份源码和哈希。更新语义报告不会自行修改工程书目。

**对应方案**　[论证节点的下游读取](../../../WRITING-HANDOFF-REMEDIATION.md#论证节点的下游读取) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[论证图](../../REQ-004/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [引文与支撑审查](../../REQ-013/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) · [图像资产与版本](../../REQ-022/v10/ENGINEERING-PACKAGE.md#写作主线接口修正)

[构建快照](../../../../../../paperpilot/services/build_snapshots.py) · [工程引用](../../../../../../paperpilot/services/citation_engineering.py) · [阅读与定版回归](../../../../../../tests/test_req011_reading.py)
