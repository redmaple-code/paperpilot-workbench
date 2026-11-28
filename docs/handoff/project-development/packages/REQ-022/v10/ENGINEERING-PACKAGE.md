# REQ-022 v10 工程包

收录现行工程包的写作主线交接段落。涉及原稿的验证使用作者本机隔离样本。

## 写作主线接口修正

2026-11-27 · 工程修订 2 · 待回归。目录入口 `images`。

- 用图像的指定对象读取器检验历史固定版本的复核语义。图像替换后历史版按原许可和校验值可读。结果图与绘图候选经作者保存成为资产，再向编辑器交付插入目标。
- **验收。** 固定资产 v1 后新建 v2。以 v1 讨论仍只读取 v1，跨论文请求被拒。正文并发变化时插入冲突，图像本身的原版本和构建固定的引用均可回查。

**对应方案**　[旧数据与恢复](../../../WRITING-HANDOFF-REMEDIATION.md#旧数据与恢复) · [后台候选采纳](../../../WRITING-HANDOFF-REMEDIATION.md#后台候选采纳)

**协作模块**　[编辑器与人工修订](../../REQ-015/v16/ENGINEERING-PACKAGE.md#写作主线接口修正) · [绘图与编辑任务](../../REQ-023/v10/ENGINEERING-PACKAGE.md#写作主线接口修正) · [结果与图表](../../REQ-026/v2/ENGINEERING-PACKAGE.md#写作主线接口修正)

[资产版本](../../../../../../paperpilot/services/visual_assets.py) · [插入正文](../../../../../../paperpilot/services/visual_insertion.py) · [资产清单回归](../../../../../../tests/test_req022_manifest.py)
