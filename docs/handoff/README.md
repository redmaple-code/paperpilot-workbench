# PaperPilot 模块化交接

2026-11-29 · 本分支以 GitHub `main` 的 `a08639e` 为起点，从当前项目根目录同步 `start.py`、`app.py`、`paperpilot/`、`static/` 和 `agent-base/`。

## 入口和接口

- 论文总对话从 `/#chat` 进入。打开「资料与工具 → 打开独立页」或访问 `/modules/<目录ID>?project=<论文ID>` 可进入对应模块。目录覆盖 37 个入口和 26 项现行业务需求。[前端目录与操作定位](project-development/FRONTEND-MODULE-STATUS.md)
- 总对话、独立子页和后台任务共用代码、论文对象、红枫运行和采纳流程。看一次任务怎样读取、发送和保存带版本的模块材料。[Agent 与模块契约](project-development/DEVELOPMENT-MANUAL-v1.md#agent-与模块契约) · [所有者和下游读回表](project-development/WRITING-MODULE-DEPENDENCIES.md#全部入口的依赖表)
- 红枫宿主和 26 个功能模块各有现行工程包的交接段落，含负责接口和可核对的复测条件。[模块分工及工程包](project-development/WRITING-HANDOFF-REMEDIATION.md#模块分工) · [按模块接续的说明](project-development/WRITING-HANDOFF-SESSION-PROMPTS.md)

## 本次范围与验证状态

- 11 月 28 日的定向后端验证覆盖当前大纲选材、正式大纲来源继承、术语版本与稿件片段、语料引用过期或撤权的采纳阻断，以及 OA 证据与索引提交。[迁移台账](project-development/FRONTEND-MODULE-MIGRATION.md#验证记录)
- 引文审查读取正式论证投影和委派跨阶段选材仍有联验任务。格式报告与稿件导入所有者接口沿用工程包的核查安排。[任务表](../task-tracker.xlsx) · [实施与复测顺序](project-development/WRITING-HANDOFF-REMEDIATION.md#实施顺序)
- 本次从根目录复跑 103 项 Python 定向回归与 42 项 Node 离线回归。稿件专项使用本机隔离样本，模型相关测试使用本地替身。前端浏览器、真实模型及作者验收待安排。[前端验收约定](project-development/FRONTEND-BASELINE.md#前端测试授权)

公开快照包含通用源码、合成测试与工程交接资料。稿件、工作区数据和模型配置由本机环境提供。
