# REQ-023 v10 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `draw`。

- 以媒体任务验证公共范围绑定不会扩大图像、遮罩、费用或提供方范围。绘图所有者保存任务与候选，图像字节由领域模块管理，作者采纳后交给 REQ-022。
- **验收。** 对同一绘图任务回填原候选，核对请求 ID 和发送次数。选定的参考图版本或授权变化时重新预检。纯本地渲染路径可照常完成，未保存候选不增加正式资产版。

**对应方案**　[跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [模型与提供方](../../REQ-014/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [图像资产与版本](../../REQ-022/v10/ENGINEERING-PACKAGE.md#写作主线接口修正)

[绘图任务](../../../../../../paperpilot/services/visual_jobs.py) · [媒体发送](../../../../../../paperpilot/services/agent_media.py) · [绘图回归](../../../../../../tests/test_req023_jobs.py) · [恢复对照](../../../../../../tests/test_module_migration.py)
