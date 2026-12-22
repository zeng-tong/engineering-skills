# Engineering Skills

从产品想法、PRD 或技术工单出发，澄清需求、交接原型并分端评审技术方案，交付**一份共享业务规格（Spec）和一组可独立验收的开发任务（Tickets）**。交接后等待实现，不自动编码或创建远程工单。页面可运行后，可对照确认版原型验收 UI。

[研发流程](#研发流程) · [安装与配置](#安装与配置) · [使用示例](#使用示例) · [交付物与依赖](#交付物与依赖) · [技术方案自检](#技术方案自检)

| 你想做什么 | 使用哪个技能 | 配套资料 |
| --- | --- | --- |
| 从需求推进到可分派的开发任务，或接着上次评审继续 | [engineering-workflow](engineering-workflow/SKILL.md) | [外部技能与交接](engineering-workflow/references/external-skills.md) |
| 把想法写成 PRD，补齐范围、优先级和验收标准 | [prd-expert](prd-expert/SKILL.md) | [PRD 模板](prd-expert/references/prd-template.md) |
| 核对原型与 PRD，冻结确认版并映射页面、组件、状态和用例 | [ui-design-handoff](ui-design-handoff/SKILL.md) | [交接清单](ui-design-handoff/assets/design-manifest.md) · [UI 基线示例](baseline/ui-design.md) |
| 按项目规范编写或评审前端、后端技术方案 | [tech-design-write](tech-design-write/SKILL.md) | [技术方案模板](tech-design-write/assets/tech-design-template.md) · [验证清单](tech-design-write/references/verification.md) |
| 对照确认版原型检查实现页面的视觉、交互和状态 | [ui-design-verify](ui-design-verify/SKILL.md) | [场景配置](ui-design-verify/assets/cases.example.json) · [验收记录](ui-design-verify/assets/review.md) |

## 研发流程

```mermaid
flowchart TD
    idea["产品想法"] --> prd["编写 PRD"]
    prd --> clarify["结合项目基线澄清需求"]
    existing["已有 PRD 或技术工单"] --> clarify
    clarify --> scope{"范围和验收标准已确认？"}
    scope -->|否| clarify
    scope -->|已确认，涉及 UI| ui["核对原型与 PRD"]
    ui -->|存在冲突| clarify
    ui -->|版本与范围已确认| freeze["冻结快照并记录映射"]
    freeze --> fe["前端方案与独立评审"]
    scope -->|已确认，前端无 UI 变更| fe
    scope -->|已确认，涉及后端| be["后端方案与独立评审"]
    fe --> review{"各端评审通过且符合基线与契约？"}
    be --> review
    review -->|否| revise["修订并复审受影响的方案"]
    revise --> review
    review -->|是| spec["汇总一份共享业务 Spec"]
    spec --> plan["按业务场景拆分任务并核对依赖"]
    plan -->|确认拆分后| tickets["保存本地 Tickets，交接后待实现"]
    tickets -.->|提供可运行页面后| verify["高保真 UI 验收与回归"]
```

**纯后端需求跳过原型交接和 UI 验收。** 跨端需求共用需求编号和接口契约，前后端分别设计和评审。业务规则与权限以 PRD 为准，视觉与交互细节以确认版原型为准。有实质冲突时回到 `grill-with-docs` 澄清，再冻结受影响的页面。

| 阶段 | Agent 做什么 | 你需要确认什么 |
| --- | --- | --- |
| 需求澄清 | `grill-with-docs` 对照 PRD、代码和项目规范找出歧义，按需记录术语与架构决策 | 做什么、排除什么、异常时用户看到什么、怎样验收 |
| 原型交接 | `ui-design-handoff` 通过已授权的 Open Design MCP 或本地导出读取原型，整理映射与缺口 | 原型版本、页面范围和冲突处理决定。确认后才冻结快照并记录清单摘要 |
| 技术评审 | `tech-design-write` 分端出方案和基线合规表，交叉核对接口、错误处理、幂等和埋点 | 每一端通过评审的方案版本与结论。自检通过不能代替人工评审 |
| 任务拆分 | `to-spec` 汇总已评审的实现与测试约定，`to-tickets` 先展示任务及依赖 | 任务粒度、阻塞关系、联调归属和验收条件。确认后再逐张保存 |
| 实现后验收 | `ui-design-verify` 在相同条件下对照截图和关键操作，逐项记录差异 | 提供可运行的测试页面、实现版本和测试数据，复核差异及修复结果 |

**生成正式 Spec 前，所有受影响端都要通过人工评审，强制基线冲突必须解决，跨端契约必须对齐。** 例如，前端已通过、后端仍待评审时，可以先核对契约并准备后端评审材料。若后端修订改变了共享契约，需要复查受影响的前端结论。

## 安装与配置

### 1. 安装本仓库的技能

在 macOS 或 Linux 终端中克隆仓库，进入目录后执行安装命令。

```sh
git clone https://github.com/zeng-tong/engineering-skills.git
cd engineering-skills
```

| Agent | 用户级安装目录 | 调用示例 |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills` | `/engineering-workflow` |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills` | `$engineering-workflow` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/)、[OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills` | 在请求中点名 `engineering-workflow` |

命令默认将五个技能安装到 Claude Code。使用 Codex、Gemini CLI 或 OpenCode 时，将第一行换成 `dest="$HOME/.agents/skills"`。两种目录都要安装时，分别执行一次。只需要单个技能时，在 `for` 行只保留对应名称。

```sh
dest="$HOME/.claude/skills"
for skill in prd-expert tech-design-write engineering-workflow ui-design-handoff ui-design-verify; do
  target="$dest/$skill"
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo "已存在，跳过安装 $target"
  elif [ -f "$PWD/$skill/SKILL.md" ]; then
    mkdir -p "$dest" && ln -s "$PWD/$skill" "$target"
  else
    echo "未找到 $skill/SKILL.md，请检查仓库路径和版本"
  fi
done
```

安装后重新打开 Agent 会话。软链接指向本地仓库，请保留仓库目录。更新时在这里运行 `git pull --ff-only`，新增的技能需再执行安装命令。已有同名目录或链接会被跳过。若使用复制安装，更新时需重新复制完整的技能目录。

### 2. 准备业务项目的规范

**从这一步开始，在要开发的业务项目里工作。** 流程读取该项目的 `baseline/`，技术选型和规则由项目维护。

| 文件 | 需要约定的内容 |
| --- | --- |
| `baseline/architecture.md` | 模块职责、依赖方向、架构裁剪条件及评审要求 |
| `baseline/frontend.md` | 前端技术选型、交互规范、展示与操作埋点、计时和去重 |
| `baseline/ui-design.md` | 涉及 UI 时约定原型版本、设计令牌、视口、交互状态和验收条件，可复制[基线示例](baseline/ui-design.md)后按项目调整 |
| `baseline/backend.md` | 接口与存储、事务与重试、业务生效埋点、离线采集与重跑对账 |

按影响范围补充安全、测试、AI 等规范。数据采集规则跟随负责端维护，无需单独的 `data.md`。例如，前端记录用户点击提交，后端记录订单成功创建，同一笔订单只计一次成功。

### 3. 配置完整流程所需的外部技能

仅使用 `prd-expert` 或 `tech-design-write` 时可跳过此步。

1. 按 [Matt Pocock 的安装说明](https://github.com/mattpocock/skills#installation-30-second-setup) 安装 `grill-with-docs`、`to-spec`、`to-tickets` 和 `setup-matt-pocock-skills`。确认澄清环节依赖的 `grilling`、`domain-modeling` 也可用。
2. 在业务项目中检查任务跟踪配置。首次配置时运行 `setup-matt-pocock-skills`，选择 **Local Markdown**。如果团队已配置远端任务系统，先核实能否单独写本地文件，保留团队原设置。
3. 外部技能独立更新。若当前版本要求手动调用，按流程给出的命令交接，再用同一需求名继续。插件命令可能带命名空间，以当前 Agent 的技能列表为准。缺少依赖时，也可以明确授权 Agent 按[相同验收要求](engineering-workflow/references/external-skills.md)手工整理本地产物。

## 使用示例

下面用订单防重复提交演示。示例采用 Codex 的 `$技能名`，在 Claude Code 中换成 `/技能名`。按已有材料选择起点，无需从头执行。

### 已有 PRD，启动完整流程

```text
$engineering-workflow 根据 PRD.md 中的 FR-001 推进订单防重，需求名用 order-submit。
先检查 baseline/ 和现有下单流程，澄清双击提交、响应丢失后重试的行为。
核对本地原型 prototype/，确认版本后再冻结并分端设计。等我分别评审通过，再汇总一份 Spec 并提议任务拆分。
```

只有技术工单时，用工单内容和可验证的技术目标替换 PRD。流程可以直接进入澄清阶段。

### 交接原型，待实现后再验收

交接时可把本地目录换成已授权 MCP 中的项目名和版本。未确认的原型只生成候选清单。

```text
$ui-design-handoff 对照 PRD.md 的 FR-001 和 baseline/ 核对 prototype/ 中的订单提交页。
列出正常、提交中、超时重试的状态和用例映射，等我确认后冻结为 v1 并更新 docs/design/design-manifest.md。
```

实现完成后，提供获准访问的测试地址。以下示例假设确认版原型和实现页面均已启动。缺少确认记录或无法核实快照时，仅做预检。

```text
$ui-design-verify 验收 order-submit 的 FR-001。对照 v1 原型 http://127.0.0.1:4174/index.html
和测试页面 http://127.0.0.1:5173/order，使用相同的合成订单数据，复查重复点击和超时重试，保存截图与报告。
```

高保真验收允许不影响体验的抗锯齿、亚像素舍入等差异，报告中需说明理由。遮挡、错误状态或操作路径改变需要修复或重新确认。不能只按像素差异比例判定通过。

### 从上次评审继续

提供实际的评审版本和结论。已有明确记录时可直接引用记录路径。

```text
$engineering-workflow 继续 order-submit，读取 .scratch/order-submit/handoff.md。
前端方案 v2、后端方案 v3 已通过人工评审，共用接口契约 v2。
请核对版本和 FR-001 的验收覆盖，先保存本地 Spec。展示任务拆分和依赖，等我确认后再逐张保存 Tickets。
```

如果上游需求有变化，说明变更点。流程会回到最早受影响的阶段，保留仍有效的评审结论、任务编号和完成记录。

### 只写 PRD 或只评审方案

```text
$prd-expert 为订单提交页编写 PRD.md，明确重复点击、超时重试和主动再次下单的区别。
```

```text
$tech-design-write 对照 PRD.md 和 baseline/ 评审 .scratch/order-submit/design/backend.md。
重点检查请求重试是否会重复创建订单，只列出问题、证据和修改建议，保留原稿。
```

## 交付物与依赖

新需求默认按短名组织本地文件。项目已有约定时可沿用原路径，跨会话或显式交接时再写 `handoff.md`。

```text
.scratch/order-submit/
├── handoff.md                 # 当前阶段、确认依据、未决问题与下一步
├── design/
│   ├── frontend.md            # 前端方案及基线合规表
│   └── backend.md             # 后端方案及基线合规表
├── spec.md                    # 同一份业务规格，引用两端已评审版本
└── issues/
    ├── 01-submit-button.md
    ├── 02-create-order.md
    └── 03-retry-integration.md
```

以 `FR-001` 为例，用户重复提交同一次下单请求时只能生成一笔订单。共享契约确定后，前两张任务可以并行，第三张验证完整链路。

| 任务 | 执行端 | 阻塞任务 | 可独立核验的结果 |
| --- | --- | --- | --- |
| 01 提交反馈 | 前端 | 无 | 模拟慢响应，重复点击只发一次请求，超时重试复用提交号 |
| 02 创建订单 | 后端 | 无 | 同一用户用同一提交号并发请求，最终只有一笔订单 |
| 03 丢失响应后重试 | 联调 | 01、02 | 首次已成功但响应丢失，重试返回原订单，订单总数仍为一 |

每张任务保留需求 ID、关联方案、用例 ID 和阻塞关系。编号用于定位任务，实际执行顺序由依赖决定。

### UI 证据与工具

- **原型交接**。业务项目的 `docs/design/prototype/<version>/` 保存快照和 `snapshot.json`。`docs/design/design-manifest.md` 单独记录确认依据、清单 SHA-256 和需求到用例的映射。[快照脚本](ui-design-handoff/scripts/snapshot.py) 使用 Python 3.9+ 标准库。
- **场景配置**。可沿用项目浏览器测试，或按[验收工具说明](ui-design-verify/SKILL.md)准备 Node.js 22+、Playwright、Chromium 和 pngjs。复制[场景示例](ui-design-verify/assets/cases.example.json)，替换原型与实现地址、视口、选择器和操作步骤。两侧使用相同的主题、字体和合成数据。
- **验收输出**。每轮在 `.scratch/order-submit/ui-verification/<run>/` 保存原型截图、实现截图、差异图和 `report.md`。[截图比较脚本](ui-design-verify/scripts/compare.cjs) 另写 `results.json`。脚本成功只说明采集与比较完成，仍需核对交互、焦点和业务结果。

## 技术方案自检

默认中文 Markdown 方案可用[检查脚本](tech-design-write/scripts/check_design.py)逐端检查。需要 Python 3.9 或更高版本，仅使用标准库。在业务项目根目录执行，将第一行改成技能仓库的实际路径。

```sh
skills_dir="/path/to/engineering-skills"
design_dir=".scratch/order-submit/design"
python3 "$skills_dir/tech-design-write/scripts/check_design.py" "$design_dir/frontend.md" --baseline-dir baseline --scope frontend --ui
python3 "$skills_dir/tech-design-write/scripts/check_design.py" "$design_dir/backend.md" --baseline-dir baseline --scope backend
```

- **检查范围**包括必填章节、表格、遗留占位符、需求与用例双向对应、图源和第 10 节「基线合规性」。省略 `--baseline-dir` 时从方案所在目录向上查找最近的 `baseline/`。
- **UI 变更**使用 `--scope frontend --ui`，额外检查第 6 节的 UI 映射表和第 10 节的 `ui-design.md` 合规记录。无 UI 变更时去掉 `--ui`。
- **基线核验**要求每项适用约束对应方案中的具体位置。发现基线目录或指定目录、端时必须填写第 10 节。基线文件缺失或为空时列为待确认，不能写成符合。
- **退出码 `0`** 表示没有结构错误，仍可能有警告。按[验证清单](tech-design-write/references/verification.md)复核条款、跨端契约与验收覆盖。脚本不检查 PRD，也不会渲染图表或执行压测。

整体架构图优先使用 draw.io AI，需要另行配置。工具不可用时可生成本地可编辑的 `.drawio` 文件。链路时序图使用 Mermaid。
