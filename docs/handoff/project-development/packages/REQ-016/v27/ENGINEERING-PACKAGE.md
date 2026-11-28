# REQ-016 v27 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 3 · 待回归。目录入口 `domain`、`papers`。

- 在材料及成果记录加入更精确的作用域后，验证领域资源复制、切换论文和历史回查。向另一篇论文复制语料、术语或题录时，继续由目标所有者创建其本地对象并记录来源。
- **验收。** 复制来源后分别读取两篇论文的同名资源。目标语料处于未授权状态时不进入模型请求，获准后只引用目标 ID。源论文的旧候选与固定目标无法越过论文边界。

**对应方案**　[后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳) · [旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复)

**协作模块**　[术语库](../../REQ-002/v17/ENGINEERING-PACKAGE.md#写作主线接口修正) · [论文库、题录与发布](../../REQ-005/v29/ENGINEERING-PACKAGE.md#写作主线接口修正) · [语料与证据版本](../../REQ-009/v13/ENGINEERING-PACKAGE.md#写作主线接口修正)

[资源复制](../../../../../../paperpilot/services/project_resources.py) · [领域工作区](../../../../../../paperpilot/services/domain_workspace.py) · [复制与旧语料回归](../../../../../../tests/test_module_migration.py)
