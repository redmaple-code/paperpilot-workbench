# PaperPilot 开发规范

所有 PaperPilot 开发以当前项目根目录的 `start.py → app.py → static/、paperpilot/、agent-base/` 为唯一源码基准，默认产品入口是 `/#chat`。开工先读[开发手册的 Agent 与模块契约](docs/handoff/project-development/DEVELOPMENT-MANUAL-v1.md#agent-与模块契约)，再按任务查[前端基准](docs/handoff/project-development/FRONTEND-BASELINE.md)。旧 PR、历史快照、原型、发布打包和临时端口只作参考。开发和验证使用根目录基准。

- **运行时基线。** 论文 AI 统一使用红枫 Agent。宿主负责预检、运行身份、授权、预算、模型发送、委派、回执和恢复，REQ-014 负责提供方。独立页、对话和后台任务提交到同一运行时，工具内的模型调用也使用该运行的发送接口。
- **功能模块。** 每个模块拥有自己的对象、版本、权限和业务规则。按需用 `InputProvider` 提供版本化材料，`TaskProfile` 声明任务提示，`Policy` 限定专题范围，`ModuleTask` 运行固定协议任务。工具和候选通过 `get_tools()`、`register_operation` 装配。指定对象用 `module_targets`，派生草稿继承调用和来源记录，固定任务注册原回执恢复。新增组件在本模块和宿主装配处登记，禁止在调度循环增加模块特判、跨模块读表或自行调用模型。修改公共接口须回归已有模块。
- **交付。** 用隔离数据核对每次模型调用实际收到的材料。候选固定原运行和已用来源，作者采纳时复核这些来源的版本、授权及写入目标的基础版。由所属模块提交正式版本，再从下游消费接口读回。新接口须验证多个模块可组合以及单个模块缺席时的行为。[模块契约与代码入口](docs/handoff/project-development/DEVELOPMENT-MANUAL-v1.md#agent-与模块契约)
- **前端入口。** 「模块测试版」与「对话产品版」共用业务组件、API、论文数据和红枫运行。同一模块先提供独立子页，再接入对话目录或成果。模块主操作可在独立页完成。开工说明受影响入口并查阅[模块规范](docs/handoff/project-development/FRONTEND-MODULE-TEST.md)和[对话规范](docs/handoff/project-development/FRONTEND-CONVERSATION.md)。
- 迁移旧功能先查[独立子页迁移台账](docs/handoff/project-development/FRONTEND-MODULE-MIGRATION.md)。每批落盘旧入口、新入口、共用组件和 API、Agent 交接、实际验证与下一步；其他会话从台账接续。浏览器验收前保留旧入口。
- 未经用户本轮明确授权，禁止为前端验证启动、重启或切换任何服务，打开浏览器或预览页面，或执行会访问 Web 界面的烟测、Playwright 和其他自动化。已有端口、脚本说明、临时副本及前端开发授权均不能替代测试授权。可继续静态检查并记录待验路径。
- 获准后仅在根目录基准内使用约定的入口和隔离数据；浏览器自动化沿用[基准中的测试约定](docs/handoff/project-development/FRONTEND-BASELINE.md#前端测试授权)，如实注明替身或真实模型。发现其他实例时记录来源与用途，关闭或切换现有实例前由用户明确指定。

修改模块前，按目录入口查本模块现行工程包的“写作主线接口修正”，核对上游对象、使用阶段、下游消费者和正式写入者。六处已复现偏差按手册验收，取得实际结果后回填迁移台账。[修正方案与模块分工](docs/handoff/project-development/WRITING-HANDOFF-REMEDIATION.md#模块分工) · [功能依赖表](docs/handoff/project-development/WRITING-MODULE-DEPENDENCIES.md) · [六处交接修订](docs/handoff/project-development/DEVELOPMENT-MANUAL-v1.md#六处交接修订) · [Agent 接口归属](docs/handoff/project-development/AGENT-INTEGRATION-UPDATE-PLAN.md) · [迁移台账](docs/handoff/project-development/FRONTEND-MODULE-MIGRATION.md#当前状态)
