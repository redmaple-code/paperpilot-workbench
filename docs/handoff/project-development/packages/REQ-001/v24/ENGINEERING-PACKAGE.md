# REQ-001 v24 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 接口待修复。目录入口 `manuscript`、`versions`、`tasks`、`agent`。

- 改 `build_ai_context_snapshot`、`complete_job`、`candidate_payload` 与后台 `decide_candidate`。发送时冻结调用和工具实际使用的来源。候选读回和首次采纳复用同一复核函数。把全论文 `project_revision` 和全库材料指纹限定到确实依赖整份快照的操作，局部候选按用到的对象判旧。
- 接上宿主的选区与正式成果来源接口。REQ-006/007/008/010 均消费同一候选协议，REQ-009 校验来源，REQ-015 在写锁内复核文件基础版并提交。重放按原请求和原决定读取回执，分项采纳保留原有作用范围。
- **验收。** 同一跟写候选分别验证已用语料 12 改为 8、只新增未用语料、撤权及目标文件并发修改。比对候选显示、决定响应、最终正文与版本增量，另验拒绝、分项采纳、重复请求和旧候选回看。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [章节与术语选材](../../../WRITING-HANDOFF-REMEDIATION.md#章节与术语选材) · [正式大纲的来源](../../../WRITING-HANDOFF-REMEDIATION.md#正式大纲的来源) · [跨阶段委派](../../../WRITING-HANDOFF-REMEDIATION.md#跨阶段委派)

**协作模块**　[红枫运行宿主](../../AGENT-BASE/v2/ENGINEERING-PACKAGE.md#写作主线接口修正) · [语料与证据版本](../../REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) · [编辑器与人工修订](../../REQ-015/v16/ENGINEERING-PACKAGE.md#写作主线接口修正)

[写作快照](../../../../../../paperpilot/services/context.py) · [后台候选](../../../../../../paperpilot/services/ai_jobs.py) · [决定入口](../../../../../../app.py) · [采纳正反例](../../../evidence/writing-handoff-20261127/corpus_adoption.py)
