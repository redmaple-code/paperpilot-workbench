# 红枫 Agent 完整基座工程契约

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 接口待修复。适用于论文宿主的所有模型发送入口。

- 扩展 `TaskScope` 的本地选区信息，给既有调用者保留默认值。让 `redmaple_runtime.delegate` 把子阶段、用途和消费者交给发送入口。`agent_runtime.invoke_model` 按子作用域重选预检已覆盖的材料，主轮、委派和工具内调用分别记入同一运行的调用账本。
- 在 `call_id` 上保存实际材料的对象、版本、接口修订及授权范围引用。`remember_candidates` 固定调用与读取截止位置。扩展成果继承与复核接口，使所有者能把本次写入取代的具体目标版标为历史基础，其余外部引用继续复核。REQ-001 接收该记录，REQ-014 负责已绑定提供方的传输。
- **验收。** 用两个分别限定第一、第二阶段的提供方，比对直接进入第二阶段和从第一阶段委派的实发材料。再验同阶段、可选模块缺席、超出授权时零发送，以及候选形成后的另一次读取不影响前一候选。

**对应方案**　[跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派) · [后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源) · [章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材)

**协作模块**　[写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [章节大纲与 Traceify](../../REQ-003/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [模型与提供方](../../REQ-014/v16/ENGINEERING-PACKAGE.md#写作主线接口修正)

[运行宿主](../../../../../../paperpilot/services/agent_runtime.py) · [委派](../../../../../../paperpilot/services/redmaple_runtime.py) · [材料与成果](../../../../../../paperpilot/services/agent_module_context.py) · [组合回归](../../../../../../tests/test_agent_module_context.py)
