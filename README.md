# Engineering Skills

[tech-design-write](tech-design-write/SKILL.md) 帮助开发者从 PRD、技术工单和现有代码编写技术方案，也可以只评审已有方案，保留原稿。

方案用需求 ID 串起变更点和验收用例，按需补充架构图、时序图和详细设计。评审时，Agent 对照原始需求检查遗漏，推演失败场景，复核容量估算和回滚步骤，并给出「通过」「有条件通过」或「需修改」的结论及依据。

[技术方案模板](tech-design-write/assets/tech-design-template.md) · [验证清单](tech-design-write/references/verification.md)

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

以下命令默认安装到 Claude Code。使用第二组工具时，将第一行改成 `dest="$HOME/.agents/skills"`。两组都用时，分别执行一次。

```sh
dest="$HOME/.claude/skills"
target="$dest/tech-design-write"
if [ -e "$target" ] || [ -L "$target" ]; then
  echo "已存在，跳过安装：$target"
elif [ -f "$PWD/tech-design-write/SKILL.md" ]; then
  mkdir -p "$dest" && ln -s "$PWD/tech-design-write" "$target"
else
  echo "请在 engineering-skills 仓库根目录执行"
fi
```

软链接指向本地仓库，请保留仓库目录。更新时在仓库根目录运行 `git pull --ff-only`，再重新打开 Agent 会话。也可以将整个 `tech-design-write/` 目录复制到安装目录，更新时需重新复制。

## 使用示例

在目标项目中打开 Agent，将示例中的文件名替换为实际路径。

**Claude Code · 撰写方案**

```text
/tech-design-write 根据 PRD.md 和现有代码编写 TECH_DESIGN.md，完成自检并列出待确认项。
```

**Codex · 只评审**

```text
$tech-design-write 对照 PRD.md 评审 TECH_DESIGN.md，重点检查超时重试是否会重复写入。只列问题和修改建议，保留原稿。
```

在 Gemini CLI 或 OpenCode 中，可以直接说明「请使用 tech-design-write 评审当前项目的技术方案」。

架构图使用 draw.io AI 时需另行配置相应工具。工具不可用时，Agent 可在本地生成可编辑的 `.drawio` 文件。链路时序图使用 Mermaid。

## 单独运行静态检查

[检查脚本](tech-design-write/scripts/check_design.py) 适用于默认中文 Markdown 模板，需要 Python 3.9 或更高版本，仅使用标准库。在仓库根目录执行，传入已填写的方案路径。

```sh
python3 tech-design-write/scripts/check_design.py /path/to/TECH_DESIGN.md
```

脚本检查必填章节、表格、占位符、需求与验收用例的双向对应，以及图源的基本结构。退出码 `0` 表示未发现结构错误，仍可能有警告。脚本不会渲染图表或运行压测，也无法发现变更表和验收表同时漏掉的需求。请结合原始需求和验证清单复核。
