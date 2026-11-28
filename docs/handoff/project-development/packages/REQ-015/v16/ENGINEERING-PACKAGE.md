# REQ-015 v16 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 · 待接入或联验。目录入口 `manuscript`、`revision`、`versions`、`revisions`、`recovery`。

- 由 REQ-001 交付候选、已用来源记录、作者决定与请求 ID。复用 `apply_bundle` / 文件版本存储及现有对话 `application` 协议，在同一提交事务内检查目标路径、基础版和适用的选区哈希。对话插入或替换、后台分项采纳均留下原决定、修订与文件版本。
- **验收。** 来源撤权、文件并发改动和选区偏移分别复测，冲突不产生正文版本。显式重新定位沿用既有审批。有效请求只生成一次版本和修订事件。历史恢复副本仍可回查，拒绝候选不写正文。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[写作任务与候选](../../REQ-001/v24/ENGINEERING-PACKAGE.md#写作主线接口修正) · [语料与证据版本](../../REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正) · [分段续写](../../REQ-008/v14/ENGINEERING-PACKAGE.md#写作主线接口修正)

[文件版本与批量提交](../../../../../../paperpilot/services/content_versions.py) · [编辑器](../../../../../../paperpilot/services/editor.py) · [编辑回归](../../../../../../tests/test_req015_editor.py) · [对话提交事务](../../../../../../tests/test_module_migration.py)
