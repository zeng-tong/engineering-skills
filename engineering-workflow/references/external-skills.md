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
| 汇总 | [to-spec](https://github.com/mattpocock/skills/blob/main/docs/engineering/to-spec.md) | 提供完整决策上下文及评审结果，核对测试边界和唯一的本地 Spec 路径。 |
| 拆分 | [to-tickets](https://github.com/mattpocock/skills/blob/main/docs/engineering/to-tickets.md) | 交接已核对的 Spec，确认按业务切片分端执行、先审拆分再逐文件写入、明确阻塞关系。 |

对于检查后宿主仍要求用户显式触发的入口，只准备好交接内容，给出符合当前宿主的调用指令并等待。不得绕过限制、猜测已执行或把读取说明等同于调用。尽量在同一会话交接，恢复时从磁盘重新读取证据。

缺失、改名或能力不兼容时，指出具体差异与受影响阶段。可以先完成独立工作。若当前任务系统会对外发布、无法限定本端范围、会整份覆盖已有 Spec 或重排另一端任务，停止该步骤。提供配置本地环境或明确改用手工整理的选项。用户同意手工替代时遵守相同的确认点、产物和校验要求，记录实际执行方式。已有本地文件时检查内容、复用稳定编号，避免重复创建。

## 获准手工整理时的最低要求

沿用主流程的确认点与本地路径。Spec 至少记录需求来源和编号、业务行为与例外、范围、分端评审依据、共享契约、验收用例及验证方法。每张 Ticket 至少写明唯一编号及标题、业务切片与需求 ID、执行端、关联 Spec 与已评审方案、可验证的交付结果、阻塞任务编号（无依赖也注明）、状态及带用例编号的验收清单。状态以真实进度为准，阻塞未解除的任务不列为可开工。

涉及界面时，在 Spec 和相关任务中保留设计交接清单、原型版本或替代依据、关键页面状态、视口及验收用例。原型还原未验证的范围要明确标记。

## 交接示例

按当前环境替换命令前缀、文件路径和需求名。Claude Code 插件安装可能带命名空间，例如 `/mattpocock-skills:to-spec`，以当前技能列表为准。先核实目标为本地，不能依赖提示词来阻止已配置的外部发布。每次交接后提示用户用同一个需求名恢复流程，例如“使用 engineering-workflow 继续 order-submit，核对刚生成的产物”。

- `/grill-with-docs 结合 PRD、baseline 和现有实现，澄清订单重复提交的边界。优先查证事实，逐轮确认未决行为，保留已确认结论。`
- `/to-spec 结合已确认需求、前端 v2 评审记录和契约 v2，先重读本地 .scratch/order-submit/spec.md（如有），按需求 ID 仅增补前端已通过范围，保留后端状态及人工修改。`
- `/to-tickets 读取 .scratch/order-submit/spec.md。只拆前端已通过范围，按业务行为分组，注明 Mock 和真实联调边界。先列依赖与验收供确认，再保存到本地 issues/<NN>-fe-<slug>.md，保留已有任务。`

后端可先于前端执行上述步骤，换用后端评审依据、接口与数据断言及 `<NN>-be-<slug>.md`。升级后用一个双端小需求验证一端待评审时另一端能独立更新同一份 Spec、确认拆分和写入本地任务，复查已有内容和依赖关系。发现行为变化先更新交接说明，再将该版本用于团队项目。
