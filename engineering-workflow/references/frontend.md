# 前端流程

1. **界面交接**　先读 `baseline/frontend.md`。有 UI 变化时加读 `baseline/ui-design.md`。用 `ui-design-handoff` 核对获准的 Open Design MCP 或本地导出，复用有效清单。业务规则、权限与验收条件遵循 PRD，视觉与交互遵循确认版原型。冲突交回澄清步骤。确认后冻结到 `docs/design/prototype/<version>/`，在快照外的 `docs/design/design-manifest.md` 记录证据、摘要、场景及存量页面变更的现状对照与保留项。缺少已确认对照时只能保留为候选版本。缺原型时标明替代依据和未验证范围。无 UI 变化跳过原型步骤。
2. **前端设计与评审**　用 `tech-design-write` 的 `frontend-template.md` 编写 `frontend/tech-design.md`。依据 `frontend.md` 说明页面、状态、接口消费、Mock、交互埋点、体验预算与资源回退。存量页面变更须引用已确认的现状对照、主要差异与保留项。独立完成合规表和 `--scope frontend` 检查，有 UI 变化加 `--ui`。记录前端人工评审版本和结论。
3. **前端任务**　按[本端评审与拆单规则](../SKILL.md#每端分别执行的评审与拆单规则)用 `to-spec` 将前端已评审范围写入 `frontend/spec.md`。用 `to-tickets` 只读取该规格拆单，确认后保存为 `frontend/issues/<NN>-<slug>.md`，跨端引用如 `FE-01`。涉及 UI 时带上版本或替代依据、入口、组件、视口、状态、夹具、允许差异和 FE 用例 ID。
4. **开发与自验**　依据契约样例和 Mock 实现与验证组件、请求、错误恢复和埋点。有界面变化且实现可运行后用 `ui-design-verify` 在同一条件下核验高保真还原与交互，按需求和用例保存截图、操作记录、差异、复测与未测项到 `frontend/ui-verification/<run>/`。存量页面变更还须核对确认的保留项相对现状不回归；缺少已确认现状对照时只做预检。无确认版原型时不宣称还原通过。记录前端灰度、缓存兼容、回退和复测结果。Mock 通过不能代替真实联调。
5. **前端交接**　按[交接模板](../assets/handoff.md)维护 `frontend/handoff.md`，引用原型清单与 UI 证据。恢复时核对共享需求与契约版本，依据前端任务和实测结果继续，不需要对端交接记录。
