# REQ-026 v2 结果与图表

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 待回归。目录入口 `results`。

- 根目录总对话和 `/modules/results` 共用数据集与图表服务。将数据集 ID 和版本 ID 作为固定目标用例。分组仍只交付预检中的匿名结构，图表保存和插入正文分别由资产与编辑器处理。
- **验收。** 固定 v1 后建立派生 v2，再请求 v1，读回原先选定的版本及摘要。改变分组库存或布局后旧分组建议须重新预检。保存和插入仍需各自回执，跨论文拒绝。

**对应方案**　[旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复) · [跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [编辑器与人工修订](../../REQ-015/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [图像资产与版本](../../REQ-022/v10/ENGINEERING-PACKAGE.md#写作主线接口修正)

[数据集版本](../../../../../../paperpilot/services/results.py) · [分组与图表审阅](../../../../../../paperpilot/services/result_conversations.py) · [结果回归](../../../../../../tests/test_result_conversation.py)
