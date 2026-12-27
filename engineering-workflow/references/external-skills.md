# 外部技能与交接

本仓库提供 `prd-expert`、`tech-design-write`、`ui-design-handoff`、`ui-design-verify` 和 `engineering-workflow`。Matt 的技能独立安装，按 [上游安装说明](https://github.com/mattpocock/skills#installation-30-second-setup) 选择宿主和技能。建议团队记录通过验证的上游版本或提交号。运行项目流程时不要自动联网升级或复制第三方技能内容。

当 UI 设计来自 [Open Design](https://github.com/nexu-io/open-design) 时，核对当前宿主是否能读取获准的 MCP 项目。也可以提供本地导出目录。交给外部技能的上下文只需包含必要的需求、交接清单、设计版本和用例 ID。不要交出访问令牌、整份工具数据目录或含个人信息的截图。

## 每次执行前检查调用设置

[启动脚本](../scripts/check_matt_skills.py) 使用 Python 3.9+ 标准库。读取 `CLAUDE_CONFIG_DIR`（默认 `~/.claude`）下的 `plugins/installed_plugins.json`，定位 `mattpocock-skills@claude-plugins-official` 唯一的用户级安装。每次按当前 `.claude-plugin/plugin.json` 的 `skills` 清单逐项检查，不凭版本号排序或扫描旧缓存。记录本次路径、版本和改动的技能名。

- `--fix` 只修改声明为 `true` 的顶层调用字段，保留正文、注释、未声明字段、其他宿主策略和未发布目录。独立安装在同一配置目录 `skills/<名称>/SKILL.md` 的副本须与插件文件除该布尔值外完全一致。内容不同的同名技能只提示，先核实当前宿主使用哪一份。不要覆盖其自定义内容。
- **退出码 0** 表示检查范围内无待修复项，或已修复并回读验证。**退出码 1** 表示只读检查发现待修复项。**退出码 2** 表示检查未完成，例如安装记录缺失、用户已禁用、路径不明确、格式变化或写入失败。报告具体原因，不自动重装、升级、启用插件或修改其他配置。
- 未安装此 Claude 插件、没有 Python 或改用其他宿主时，直接核对本机实际可用的同名技能、调用限制和版本。未运行脚本时不能声称已自动修复。当前会话仍受限时使用下方交接方式，可在重新加载技能或新会话后复查。

## 核对本机版本与实际能力

查宿主实际暴露的技能、安装位置和调用限制。按需读取当前安装的说明以及它委托的技能，核实输入、写入目标、人工步骤和输出文件。能读取版本或提交号时记录它，缺少时标为未知。下表仅用于识别上游角色，更新后以本机实际能力为准。

| 阶段 | 上游入口 | 开始前核对 |
| --- | --- | --- |
| 澄清 | [grill-with-docs](https://github.com/mattpocock/skills/blob/main/docs/engineering/grill-with-docs.md) | 核实其委托的 grilling、domain-modeling 可用，明确术语表与决策记录的写入位置。 |
| 本地配置 | [setup-matt-pocock-skills](https://github.com/mattpocock/skills/blob/main/docs/engineering/setup-matt-pocock-skills.md) | 读取项目已有的任务跟踪配置和标签。需要配置时选择本地 Markdown，保留原有项目设置，避免覆盖团队使用的远端配置。 |
| 分端规格 | [to-spec](https://github.com/mattpocock/skills/blob/main/docs/engineering/to-spec.md) | 提供共享需求、契约与本端评审结果，确认本端测试边界和目标路径。 |
| 拆分 | [to-tickets](https://github.com/mattpocock/skills/blob/main/docs/engineering/to-tickets.md) | 显式传入本端 Spec，按本端可验证的业务行为拆分，先审拆分和阻塞关系再逐张写入。 |

## 限定 Matt 技能的写入范围

每端分别调用 `to-spec`、`to-tickets`。先核对当前宿主的任务跟踪配置与上游技能正文。使用 Local Markdown 时，对照实际目标确认能否把需求子目录作为独立工作单元。例如上游采用 `.scratch/<feature-slug>/` 时，前端单元为 `order-submit/frontend`，后端单元为 `order-submit/backend`。先验证当前版本允许嵌套目录，不能假设它会保留斜杠。

| 执行端 | `to-spec` 唯一输出及 `to-tickets` 输入 | `to-tickets` 唯一输出目录 |
| --- | --- | --- |
| 前端 | `.scratch/order-submit/frontend/spec.md` | `.scratch/order-submit/frontend/issues/` |
| 后端 | `.scratch/order-submit/backend/spec.md` | `.scratch/order-submit/backend/issues/` |

只交接本端已通过的范围和必要的共享依据。读取本端已有文件，保留人工改动与稳定编号。每张任务在本端内形成可独立验证的行为，前端可用 Mock，后端可用契约测试。不要把双方实现塞进同一张任务。写后核对实际路径与变更范围，发现越界立即停止相关写入并报告，不擅自清理已有文件。由 `engineering-workflow` 更新本端 Handoff。

对于检查后宿主仍要求用户显式触发的入口，只准备好交接内容，给出符合当前宿主的调用指令并等待。不得绕过限制、猜测已执行或把读取说明等同于调用。尽量在同一会话交接，恢复时从磁盘重新读取证据。

缺失、改名或能力不兼容时，指出具体差异与受影响阶段。可以先完成独立工作。若上游会对外发布、只支持根级文件、强制跨端混拆、会覆盖已有 Spec 或重排对端任务，停止该步骤。提供配置本地环境或明确改用手工整理的选项。用户同意手工替代时遵守相同的确认点、产物和校验要求，记录实际执行方式。已有本地文件时检查内容、复用稳定编号，避免重复创建。

## 获准手工整理时的最低要求

沿用主流程的确认点与本地路径。本端 Spec 至少记录需求来源、版本和编号、本端业务行为与例外、范围、本端评审依据、共享契约版本、验收用例及验证方法。每张 Ticket 至少写明唯一编号及标题、业务切片与需求 ID、执行端、关联 Spec 与已评审方案、可验证的交付结果、阻塞任务编号（无依赖也注明）、状态及带用例编号的验收清单。状态以真实进度为准，阻塞未解除的任务不列为可开工。

涉及界面时，在 Spec 和相关任务中保留设计交接清单、原型版本或替代依据、关键页面状态、视口及验收用例。原型还原未验证的范围要明确标记。

## 交接示例

按当前环境替换命令前缀、文件路径和需求名。Claude Code 插件安装可能带命名空间，例如 `/mattpocock-skills:to-spec`，以当前技能列表为准。先核实目标为本地，不能依赖提示词来阻止已配置的外部发布。恢复时同时指定需求名和端，例如“使用 engineering-workflow 继续 order-submit 前端，核对 frontend/handoff.md 和刚生成的产物”。

- `/grill-with-docs 结合 PRD、baseline 和现有实现，澄清订单重复提交的边界。优先查证事实，逐轮确认未决行为，保留已确认结论。`
- `/to-spec 结合 order-submit 的 requirements.md、contract.md 与前端方案 v2 的评审记录，确认 Mock 测试边界，只写 .scratch/order-submit/frontend/spec.md。`
- `/to-tickets 读取 .scratch/order-submit/frontend/spec.md。按前端行为列出拆分、依赖和用例，等我确认后逐张保存到 .scratch/order-submit/frontend/issues/。`
- `/to-spec 结合 order-submit 的 requirements.md、contract.md 与后端方案 v3 的评审记录，确认并发和数据断言，只写 .scratch/order-submit/backend/spec.md。`
- `/to-tickets 读取 .scratch/order-submit/backend/spec.md。按后端行为列出拆分、依赖和用例，等我确认后逐张保存到 .scratch/order-submit/backend/issues/。`

升级后用双端小需求验证两端分别生成独立文件，允许各自从 01 编号。一端未评审时另一端能单独拆单。恢复一端时另一端与共享输入应保持不变。若技能行为变化，先更新写入约定再用于团队项目。
