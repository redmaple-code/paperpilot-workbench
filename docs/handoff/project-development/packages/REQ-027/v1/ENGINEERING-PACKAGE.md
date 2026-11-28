# REQ-027 v1 论文创新点开发包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `innovations`。

- 继续通过 `innovation_points.AGENT_INPUT` 声明适用的主张、范围和确认版本。把创新点作为组合样本，与术语及大纲分别提供材料，核对正式大纲和正文候选的记录同时包含本次真正用到的各方引用。
- **验收。** 用一个已确认创新和一个待确认候选起草。仅前者进入适用请求。修改用过的创新后提示受影响的候选，未启用或未确认创新时普通写作可继续。术语换版也能在同一正式大纲上定位。

**对应方案**　[章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源) · [后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳)

**协作模块**　[术语库](../../REQ-002/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正)

[已确认创新提供方](../../../../../../paperpilot/services/innovation_points.py) · [来源与支撑](../../../../../../paperpilot/services/innovation_sources.py) · [创新回归](../../../../../../tests/test_innovation_points.py)
