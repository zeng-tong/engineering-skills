# Engineering Skills

**前端和后端可独立启动、评审、拆单、开发和验收。** 单端需求只走对应流程。跨端需求共用一份业务规格（Spec），每端维护自己的技术方案和开发任务（Tickets），按实际依赖安排联调。规划默认止于本地任务交接。

[研发流程](#研发流程) · [安装与配置](#安装与配置) · [使用示例](#使用示例) · [交付物与依赖](#交付物与依赖) · [技术方案自检](#技术方案自检)

| 你想做什么 | 使用哪个技能 | 配套资料 |
| --- | --- | --- |
| 从需求推进到可分派的开发任务，或接着上次评审继续 | [engineering-workflow](engineering-workflow/SKILL.md) | [外部技能与交接](engineering-workflow/references/external-skills.md) |
| 把想法写成 PRD，补齐范围、优先级和验收标准 | [prd-expert](prd-expert/SKILL.md) | [PRD 模板](prd-expert/references/prd-template.md) |
| 核对原型与 PRD，含存量页面前后对照，冻结确认版并映射页面、组件、状态和用例 | [ui-design-handoff](ui-design-handoff/SKILL.md) | [交接清单](ui-design-handoff/assets/design-manifest.md) · [UI 基线示例](baseline/ui-design.md) |
| 按项目规范编写或评审前端、后端技术方案 | [tech-design-write](tech-design-write/SKILL.md) | [前端模板](tech-design-write/assets/frontend-template.md) · [后端模板](tech-design-write/assets/backend-template.md) · [验证清单](tech-design-write/references/verification.md) |
| 对照确认版原型检查实现页面的视觉、交互、状态及存量保留项回归 | [ui-design-verify](ui-design-verify/SKILL.md) | [场景配置](ui-design-verify/assets/cases.example.json) · [验收记录](ui-design-verify/assets/review.md) |

## 研发流程

每次启动或恢复 `engineering-workflow` 都会先[检查 Matt 插件](#启动前检查-matt-插件)。用 `prd-expert` 整理想法，已有 PRD 或技术工单可直接使用。用 `grill-with-docs` 结合项目基线与代码澄清需求。指定只做前端或后端时，直接进入对应流程。

```mermaid
flowchart TD
    req["已澄清的需求与适用契约"]
    req -->|涉及前端| ui["前端基线 · 按需交接原型"]
    req -->|涉及后端| api["后端基线 · 接口与数据边界"]
    ui --> fe["前端方案与人工评审"]
    api --> be["后端方案与人工评审"]
    fe -->|本端通过| ft["更新 Spec 前端范围 · 确认前端任务"]
    be -->|本端通过| bt["更新 Spec 后端范围 · 确认后端任务"]
    ft --> fv["前端开发 · Mock 自验 · 按需验收 UI"]
    bt --> bv["后端开发 · 契约与数据验证"]
    fv -.需要真实交互.-> integration["按需联调与端到端验收"]
    bv -.需要真实交互.-> integration
```

### [前端流程](engineering-workflow/references/frontend.md)

1. 有界面变化时用 `ui-design-handoff` 交接 Open Design 原型。业务规则与权限以 PRD 为准，视觉与交互以确认版原型为准。存量系统已有页面或入口变更须在冻结前记录同条件的变更前/变更后对照及保留项；实质冲突先澄清再冻结。
2. 用[前端模板](tech-design-write/assets/frontend-template.md)编写页面状态、组件、接口消费与交互埋点，独立评审。存量页面变更须引用已确认的现状对照、差异与保留项。评审通过后更新 Spec 的前端范围，确认并保存前端任务。
3. 用契约样例和 Mock 开发、自验，页面可运行后用 `ui-design-verify` 检查还原度、交互及存量保留项不回归；缺少确认版现状对照时只做预检。记录前端发布、缓存兼容与回退验证。

### [后端流程](engineering-workflow/references/backend.md)

1. 确认服务职责、接口、权限、数据边界和指标。后端流程无需 UI 原型或可运行页面。
2. 用[后端模板](tech-design-write/assets/backend-template.md)编写服务方案。**关系型建模或表、字段、关系、索引、约束变更时，第 6.2 节必须有 Mermaid ER 图**，同时说明字段与键、索引、迁移、回填和恢复。单表只画该表和属性。无相关改动时说明裁剪理由。
3. 后端评审通过后更新 Spec 的后端范围，确认并保存后端任务。用契约、集成、并发、迁移和回滚测试独立验收。

### 跨端协作

两端沿用同一需求 ID 和契约版本，分别使用 `to-spec` 增补同一份 `spec.md`，再用 `to-tickets` 提议本端任务，确认拆分后才逐张写入。自检通过不能代替人工评审。契约变化时只重新核对受影响的部分。

例如，接口已确认、前端评审已通过、后端仍在评审时，前端可以先拆任务并按 Mock 开发。后端也可以先行。真实联调单独记录依赖与验收结果。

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
| `baseline/ui-design.md` | 涉及 UI 时约定原型版本、设计令牌、视口、交互状态、存量页面前后对照与验收条件，可复制[基线示例](baseline/ui-design.md)后按项目调整 |
| `baseline/backend.md` | 接口与存储、ER 图与表结构、迁移、事务与重试、业务生效埋点、离线采集与重跑对账 |

按影响范围补充安全、测试、AI 等规范。数据采集规则跟随负责端维护，无需单独的 `data.md`。例如，前端记录用户点击提交，后端记录订单成功创建，同一笔订单只计一次成功。

### 3. 配置完整流程所需的外部技能

仅使用 `prd-expert` 或 `tech-design-write` 时可跳过此步。

1. 按 [Matt Pocock 的安装说明](https://github.com/mattpocock/skills#installation-30-second-setup) 安装 `grill-with-docs`、`to-spec`、`to-tickets` 和 `setup-matt-pocock-skills`。确认澄清环节依赖的 `grilling`、`domain-modeling` 也可用。
2. 在业务项目中检查任务跟踪配置。首次配置时运行 `setup-matt-pocock-skills`，选择 **Local Markdown**。如果团队已配置远端任务系统，先核实能否单独写本地文件，保留团队原设置。
3. 外部技能独立更新。若检查后当前宿主仍要求手动调用，按流程给出的命令交接，再用同一需求名继续。插件命令可能带命名空间，以当前 Agent 的技能列表为准。缺少依赖时，也可以明确授权 Agent 按[相同验收要求](engineering-workflow/references/external-skills.md)手工整理本地产物。

### 启动前检查 Matt 插件

每次启动或恢复 `engineering-workflow`，Agent 都会运行[检查脚本](engineering-workflow/scripts/check_matt_skills.py)并自动修复。插件升级可能重置调用设置，下次执行会重新读取 Claude Code 的用户级安装记录和当前版本的技能清单。

- 检查 `mattpocock-skills@claude-plugins-official` 清单中的**全部已发布技能**，以及除该设置外内容一致的同名用户副本。仅将 `SKILL.md` 文件头的 `disable-model-invocation: true` 改成 `false`，允许模型按需调用。已有 `false`、未声明字段、正文、旧版缓存和自定义副本保持原样。
- 该检查由工作流触发，不在后台运行。修复后若当前会话仍要求手动调用，可重新加载技能或新开会话。评审、任务拆分确认和对外发布权限保持不变。
- 使用其他宿主、未安装 Claude 插件或无法写入时，按[外部技能与交接](engineering-workflow/references/external-skills.md)核对实际入口，只暂停受影响的步骤。

正常使用无需手动执行。如需排查，可在本仓库根目录运行以下命令，要求 Python 3.9+，无需额外安装依赖。

```sh
# 只检查，不修改
python3 engineering-workflow/scripts/check_matt_skills.py

# 自动修复并复查，与工作流启动时相同
python3 engineering-workflow/scripts/check_matt_skills.py --fix
```

脚本默认读取 `~/.claude`，支持 `CLAUDE_CONFIG_DIR`。退出码 `0` 表示通过，`1` 表示只读检查发现待修复项，`2` 表示无法完成检查。只希望检查时，可在调用工作流时明确要求只读。

## 使用示例

下面用订单防重复提交演示。示例采用 Codex 的 `$技能名`，在 Claude Code 中换成 `/技能名`。按已有材料选择起点，无需从头执行。

### 已有 PRD，启动完整流程

```text
$engineering-workflow 根据 PRD.md 中的 FR-001 推进订单防重，需求名用 order-submit。
先检查 baseline/ 和现有下单流程，澄清双击提交、响应丢失后重试的行为。
前端核对本地原型 prototype/，确认后冻结。后端同步设计，不等原型。
各端独立评审，哪端先通过就更新该端 Spec 内容并提议该端任务拆分。
```

只有技术工单时，用工单内容和可验证的技术目标替换 PRD。流程可以直接进入澄清阶段。

### 单独启动前端或后端

```text
$engineering-workflow 只推进 order-submit 的前端。按契约 v2 准备 Mock 和前端方案，
对照已确认原型设计超时重试反馈，停在前端评审。
```

```text
$engineering-workflow 只推进 order-submit 的后端。用后端模板设计订单防重，
给出 ER 图、唯一索引、存量迁移、并发用例和回滚步骤，停在后端评审。
```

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

高保真验收允许不影响体验的抗锯齿、亚像素舍入等差异，报告中需说明理由。遮挡、错误状态或操作路径改变需要修复或重新确认。不能只按像素差异比例判定通过。存量系统已有页面或入口变更还须核对确认的保留项相对现状不回归，缺少已确认前后对照时只做预检。

### 从上次评审继续

提供实际的评审版本和结论。已有明确记录时可直接引用记录路径。

```text
$engineering-workflow 继续 order-submit，读取 .scratch/order-submit/handoff.md。
只继续后端，后端方案 v3 已通过人工评审，契约 v2 已确认。
核对 FR-001 后只更新共享 Spec 中的后端范围。展示后端任务和依赖，等我确认后再保存，保留前端记录。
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
├── handoff.md                 # 分端阶段、确认依据、未决问题与下一步
├── design/
│   ├── frontend.md            # 前端方案及基线合规表
│   └── backend.md             # 后端方案及基线合规表
├── spec.md                    # 同一份业务规格，按端增补已评审范围
└── issues/
    ├── 01-fe-submit-button.md
    ├── 02-be-create-order.md
    └── 03-int-retry-integration.md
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

前端和后端各用自己的模板。其他独立工程改造可用[通用模板](tech-design-write/assets/tech-design-template.md)。默认中文 Markdown 方案可用[检查脚本](tech-design-write/scripts/check_design.py)逐端检查。需要 Python 3.9 或更高版本，仅使用标准库。在业务项目根目录执行，将第一行改成技能仓库的实际路径，只运行适用的命令。

```sh
skills_dir="/path/to/engineering-skills"
design_dir=".scratch/order-submit/design"
python3 "$skills_dir/tech-design-write/scripts/check_design.py" "$design_dir/frontend.md" --baseline-dir baseline --scope frontend --ui
python3 "$skills_dir/tech-design-write/scripts/check_design.py" "$design_dir/backend.md" --baseline-dir baseline --scope backend --database
```

- **检查范围**包括必填章节、表格、遗留占位符、需求与用例双向对应、图源和第 10 节「基线合规性」。省略 `--baseline-dir` 时从方案所在目录向上查找最近的 `baseline/`。
- **UI 变更**使用 `--scope frontend --ui`，额外检查第 6 节的 UI 映射表和第 10 节的 `ui-design.md` 合规记录。无 UI 变更时去掉 `--ui`。
- **关系型结构变更**使用 `--scope backend --database`，检查第 6 节是否有包含实体属性的 Mermaid `erDiagram`。无相关改动去掉 `--database`。图中基数与约束、字段表、索引和迁移是否一致需另行复核。
- **方案归属**填写 `frontend`、`backend` 或 `general`，必须与指定端一致。旧稿缺少此行会收到提示。
- **基线核验**要求每项适用约束对应方案中的具体位置。发现基线目录或指定目录、端时必须填写第 10 节。基线文件缺失或为空时列为待确认，不能写成符合。
- **退出码 `0`** 表示没有结构错误，仍可能有警告。按[验证清单](tech-design-write/references/verification.md)复核条款、跨端契约与验收覆盖。脚本不检查 PRD，也不会渲染图表或执行压测。

整体架构图优先使用 draw.io AI，需要另行配置。工具不可用时可生成本地可编辑的 `.drawio` 文件。链路时序图使用 Mermaid。
