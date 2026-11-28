# REQ-021 v10 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `research`、`release`、`progress`、`resources`。

- 以研究和规划任务核对子阶段身份、研究策略与已确认的连续阶段字段。Traceify 提交正式大纲时与阶段二草稿协调，阶段确认仍由原工作流负责。对阶段建议采纳后的外部来源读回做对照，记录按提供方回调建立索引的实际覆盖。
- **验收。** 同论文先在第一阶段研究，再委派第二阶段制作大纲，对照直接进入第二阶段的实际材料。供写作使用的确认材料只含已确认字段。正式大纲提交、阶段草稿保存及回退不混淆，资源待办和显式发布仍走原命令。

**对应方案**　[跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正)

[五阶段规划](../../../../../../paperpilot/services/startup_workflow.py) · [阶段研究](../../../../../../paperpilot/services/research_design.py) · [阶段策略回归](../../../../../../tests/test_research_stage_policies.py) · [确认前缀回归](../../../../../../tests/test_req021_startup.py)
