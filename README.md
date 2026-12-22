# Engineering Skills

可以单独编写 PRD 或评审技术方案，也可以用 `engineering-workflow` 澄清需求、评审方案并按端拆分开发任务。

| 技能 | 用途 | 参考资料 |
| --- | --- | --- |
| [prd-expert](prd-expert/SKILL.md) | 从产品想法或已有草稿梳理用户场景、范围、优先级和验收标准 | [PRD 模板](prd-expert/references/prd-template.md) |
| [tech-design-write](tech-design-write/SKILL.md) | 结合 PRD、技术工单或现有代码编写和评审技术方案，核对异常处理、容量估算与回滚步骤 | [技术方案模板](tech-design-write/assets/tech-design-template.md) · [验证清单](tech-design-write/references/verification.md) |
| [engineering-workflow](engineering-workflow/SKILL.md) | 协调需求澄清、分端设计与评审、共享业务规格和任务拆分 | [外部技能与交接](engineering-workflow/references/external-skills.md) |

串联使用时，技术方案沿用 PRD 的需求 ID。例如，`FR-001` 要求用户重复提交订单时只生成一笔订单。方案的变更表用 `FR-001` 标记提交逻辑的改动，验收表再将双击提交、超时重试两个用例都关联到 `FR-001`。

## 安装与更新

在 macOS 或 Linux 上克隆仓库并进入根目录。

```sh
git clone https://github.com/zeng-tong/engineering-skills.git
cd engineering-skills
```

按使用的 Agent 选择用户级安装目录。

| Agent | 安装目录 |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills` |
| [Codex](https://developers.openai.com/codex/skills/)、[Gemini CLI](https://geminicli.com/docs/cli/skills/)、[OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills` |

以下命令默认给 Claude Code 安装本仓库的三个技能。使用第二组工具时，将第一行改成 `dest="$HOME/.agents/skills"`。只安装一个技能时，在 `for` 行保留所需的技能名即可。

```sh
dest="$HOME/.claude/skills"
for skill in prd-expert tech-design-write engineering-workflow; do
  target="$dest/$skill"
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo "已存在，跳过安装：$target"
  elif [ -f "$PWD/$skill/SKILL.md" ]; then
    mkdir -p "$dest" && ln -s "$PWD/$skill" "$target"
  else
    echo "未找到 $skill/SKILL.md，请检查仓库路径和版本"
  fi
done
```

软链接指向本地仓库，请保留仓库目录。更新时在仓库根目录运行 `git pull --ff-only`。**要添加新技能，拉取后请重新执行上面的安装命令**，已有目录和链接会自动跳过。也可以复制完整的技能目录，更新时需重新复制。完成后重新打开 Agent 会话。

## 默认流程 · 从需求澄清到分端任务

Matt 的 `grill-with-docs`、`to-spec` 和 `to-tickets` 需要另行安装。请按[外部技能与交接](engineering-workflow/references/external-skills.md)核对本机能力，在各阶段明确交接输入和确认结果。能否直接调用取决于所用 Agent。

1. **澄清需求**。用 `grill-with-docs` 对照项目文档澄清范围、业务规则和验收标准，请需求方确认。
2. **分端设计**。用 `tech-design-write` 按端分别编写技术方案，逐份完成人工评审。
3. **统一业务规格**。用 `to-spec` 汇总评审结论，生成一份各端共享的业务 Spec，保留需求 ID。
4. **拆分任务**。用 `to-tickets` 按业务场景切片，再在每个切片内按端拆成可独立执行和验收的任务。

每个阶段都核对目标项目的 `baseline/`。前端埋点查 `frontend.md`，后端埋点和离线采集查 `backend.md`，无需单独的数据基线文件。确认后仅将 Spec 和任务写入本地 Markdown，默认位置为 `.scratch/<feature>/spec.md` 和 `.scratch/<feature>/issues/`，不向外部平台发布。

在 Codex 中可以这样开始。Claude Code 使用 `/engineering-workflow`。

```text
$engineering-workflow 根据 PRD.md 推进订单防重复提交，涉及前端和后端。先澄清双击和超时重试的行为，等我确认再分端设计。人工评审后整理共享 Spec 和本地任务。
```

## 单独使用 · 从 PRD 到技术方案

在目标项目中打开 Agent，按顺序发送两条请求。先确认 PRD 的范围和验收标准，再生成方案。已有 PRD 时可直接执行第二步。

**Claude Code**

```text
/prd-expert 为订单提交页编写 PRD.md，明确双击提交、网络超时后重试的用户体验和验收标准。
```

```text
/tech-design-write 根据 PRD.md 和现有下单流程编写 TECH_DESIGN.md，沿用需求 ID，补充异常时序、验收用例并完成自检。
```

**Codex**

```text
$prd-expert 为报表批量导出编写 PRD.md，明确权限、部分失败和重试时的预期结果。
```

```text
$tech-design-write 根据 PRD.md 和现有导出模块编写 TECH_DESIGN.md，按需求 ID 核对变更和验收覆盖，列出待验证的容量假设。
```

在 Gemini CLI 或 OpenCode 中，可直接点名技能，例如「请使用 tech-design-write 对照 PRD.md 评审 TECH_DESIGN.md，只列问题和修改建议，保留原稿」。

架构图使用 draw.io AI 时需另行配置相应工具。工具不可用时，Agent 可在本地生成可编辑的 `.drawio` 文件。链路时序图使用 Mermaid。

## 单独运行技术方案静态检查

[检查脚本](tech-design-write/scripts/check_design.py) 仅适用于按默认中文 Markdown 模板编写的技术方案，不检查 PRD。脚本需要 Python 3.9 或更高版本，仅使用标准库。在仓库根目录执行，传入已填写的方案路径。

```sh
python3 tech-design-write/scripts/check_design.py /path/to/TECH_DESIGN.md
```

脚本检查必填章节、表格、占位符、需求与验收用例的双向对应、图源的基本结构及第 10 节「基线合规性」。默认从方案所在目录逐级向上查找 `baseline/`。也可以在目标项目根目录显式指定基线目录和端，后端方案将 `frontend` 换成 `backend`。

```sh
python3 /path/to/engineering-skills/tech-design-write/scripts/check_design.py FRONTEND.md --baseline-dir baseline --scope frontend
```

发现基线目录或指定上述任一参数时，方案必须有第 10 节。每个适用约束单列一行，至少核对 `architecture.md` 和指定端的规范。已有方案可从[技术方案模板](tech-design-write/assets/tech-design-template.md)补入该表。基线缺失或为空时写明待确认的影响，不可标为符合。

退出码 `0` 表示未发现结构错误，仍可能有警告。脚本不会渲染图表或运行压测，也无法发现变更表和验收表同时漏掉的需求。请对照原始需求、项目基线和验证清单，逐项核实方案是否满足要求。
