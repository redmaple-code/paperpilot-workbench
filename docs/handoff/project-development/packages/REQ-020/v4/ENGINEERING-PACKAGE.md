# REQ-020 v4 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `style`。

- 以 `style` 提供方参加与术语、大纲的组合验证。由本模块判断批准、暂停、撤权、到期和规则版本。检查局部选区及跨阶段调用传入的用途，保持档案、同意记录和信号来源可追溯。
- **验收。** 让一条已批准规则进入起草，再撤权，受影响的候选必须提示复核。未启用文风的论文仍可起草。新增一条待批准学习候选不会给另一个写作任务附加规则。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材) · [跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [论文配置与格式检查](../../REQ-017/v20/ENGINEERING-PACKAGE.md#写作主线接口修正)

[文风规则](../../../../../../paperpilot/services/style_learning.py) · [档案提供方](../../../../../../paperpilot/services/style_profile.py) · [撤权回归](../../../../../../tests/test_req020_learning.py)
