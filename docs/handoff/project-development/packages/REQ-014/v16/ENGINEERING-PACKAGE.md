# REQ-014 v16 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `model`、`agent`。

- 保持已绑定模型、能力检查、传输与用量记录。由宿主在调用守卫中交付已通过授权核验的消息及 run/call 身份。以本地替身在传输边界捕获最终请求，供跨阶段委派和工具内调用对照。
- **验收。** 同阶段、跨阶段、工具内调用均可对齐原运行的调用 ID 和成本。超出授权、取消或预算不足时核对发送计数为零，已知完成的重试只回放原回执。媒体任务继续使用其专用授权。

**对应方案**　[跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派) · [复测与交接](../../../WRITING-HANDOFF-REMEDIATION.md#复测与交接)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [绘图与编辑任务](../../REQ-023/v10/ENGINEERING-PACKAGE.md#写作主线接口修正)

[提供方传输](../../../../../../paperpilot/services/provider_runtime.py) · [宿主调用](../../../../../../paperpilot/services/agent_runtime.py) · [提供方回归](../../../../../../tests/test_req014_provider_runtime.py)
