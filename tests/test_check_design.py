"""独立运行 python3 tests/test_check_design.py，所有输入都在临时目录内。"""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "tech-design-write/scripts/check_design.py"
LEGACY = """# 说明文案修订

## 1. 项目背景与目标
| 项目 | 内容 |
| --- | --- |
| PRD 链接 | issue-1 |
| 背景 | 入口难找 |
| 业务目标 | 降低查找时间 |
| 技术目标 | 统一说明 |
| 范围与非目标 | 只改提示 |

## 2. 变更点梳理
| 需求 ID | 影响模块及上下游 | 现状 | 本次改动 | 验收用例 ID |
| --- | --- | --- | --- | --- |
| R1 | 首页 | 无提示 | 新增提示 | T1 |

## 3. 推荐方案与关键取舍
沿用已有提示组件。

## 7. 非功能需求
| 维度 | 基线与目标 | 设计与依据 | 验证方法 |
| --- | --- | --- | --- |
""" + "".join(f"| {name} | 不适用，仅文案 | — | — |\n"
              for name in ("耗时", "吞吐", "机器容量", "限流", "重试", "监控")) + """
## 8. 测试与验收
| 用例 ID | 需求 ID | 前置条件与操作 | 预期结果及核验方式 |
| --- | --- | --- | --- |
| T1 | R1 | 打开首页 | 看见提示 |

## 9. 上线与回滚
抽查首页，异常则回退版本。
"""
HEADER = """
## 10. 基线合规性
| 规范来源 | 约束项 | 方案落实位置 | 验证结果 |
| --- | --- | --- | --- |
"""
ARCH = "| architecture.md | 组件复用 | 第 3 节沿用组件 | 符合 |\n"
PENDING = "| architecture.md | 组件复用 | 缺规范，无法确认组件选型 | 待确认 |\n"
UI_ARGS = ("--scope", "frontend", "--ui")
DB_ARGS = ("--scope", "backend", "--database")
ER = """```mermaid
%% 订单表
erDiagram
    PURCHASE_ORDER {
        bigint id PK
    }
```
"""
UI_TABLE = """| 需求 ID | 原型版本与页面 | 路由与组件 | 状态与交互 | 验收用例 ID |
| --- | --- | --- | --- | --- |
| R1 | v1 首页 | /home 与提示组件 | 初次打开显示提示 | T1 |
"""


class DesignCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.doc = self.root / "docs/feature/design.md"
        self.doc.parent.mkdir(parents=True)
        self.base = self.root / "baseline"

    def invoke(self, text, *args, code=0):
        self.doc.write_text(text, encoding="utf-8")
        result = subprocess.run([sys.executable, str(CHECK), str(self.doc), *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def baseline(self):
        self.base.mkdir()
        (self.base / "architecture.md").write_text("# 设计\n复用组件。", encoding="utf-8")

    def test_legacy_and_traceability(self):
        self.assertIn("跳过基线", self.invoke(LEGACY))
        self.assertIn("对应关系", self.invoke(LEGACY.replace("T1 | R1", "T2 | R1"), code=1))

    def test_required_by_flag_or_detection(self):
        for args in (("--scope", "frontend"), ("--baseline-dir", "missing")):
            self.assertIn("基线合规性", self.invoke(LEGACY, *args, code=1))
        self.baseline()
        self.assertIn("基线合规性", self.invoke(LEGACY, code=1))
        self.assertIn("表格无数据行", self.invoke(LEGACY + HEADER, code=1))
        self.assertIn("缺少有效表格", self.invoke(LEGACY + HEADER.replace("验证结果", "结果") + ARCH, code=1))

    def test_scope_and_generic(self):
        self.baseline()
        text = LEGACY + HEADER + ARCH
        self.invoke(text)
        for scope in ("frontend", "backend"):
            args = ("--scope", scope)
            self.assertIn(scope + ".md", self.invoke(text, *args, code=1))
            (self.base / (scope + ".md")).write_text("复用已有组件。", encoding="utf-8")
            row = ARCH.replace("architecture", scope)
            self.invoke(text + row, *args)
            self.assertIn("architecture.md", self.invoke(LEGACY + HEADER + row, *args, code=1))
            self.assertIn("不适用", self.invoke(text + row.replace("符合", "不适用"), *args, code=1))

    def test_templates_work_with_only_their_own_baselines(self):
        self.baseline()
        for scope, options, sources in (
                ("frontend", UI_ARGS, ("frontend", "ui-design")),
                ("backend", DB_ARGS, ("backend",))):
            with self.subTest(scope=scope):
                for source in sources:
                    (self.base / f"{source}.md").write_text("测试规范正文", encoding="utf-8")
                path = CHECK.parents[1] / "assets" / f"{scope}-template.md"
                draft = path.read_text(encoding="utf-8")
                self.assertIn(f"| 方案归属 | {scope} |", draft)
                # 仅填充结构校验所需的字段，保留模板自带的时序图与详细设计。
                draft = re.sub(r"## 4\. 整体架构.*?(?=## 5\.)", "", draft, flags=re.S)
                draft = draft.replace("〈结果〉", "符合")
                draft = re.sub(r"〈(?:FE|BE) 用例编号〉", "T1", draft)
                draft = draft.replace("〈需求编号〉", "R1")
                draft = re.sub(r"〈[^〉]*〉", "测试内容", draft)
                self.assertIn("0 个警告", self.invoke(draft, *options))
                for source in sources:
                    (self.base / f"{source}.md").unlink()

    def test_declared_scope_infers_baseline_and_checks_cli(self):
        self.baseline()
        text = LEGACY + HEADER + ARCH
        self.assertIn("方案归属", self.invoke(text))
        for scope, other in (("frontend", "backend"), ("backend", "frontend")):
            row = f"| 方案归属 | {scope} |\n"
            doc = text.replace("| 背景 |", row + "| 背景 |")
            self.assertIn(scope + ".md", self.invoke(doc, code=1))
            (self.base / (scope + ".md")).write_text("约束正文", encoding="utf-8")
            doc += ARCH.replace("architecture", scope)
            self.assertIn("0 个警告", self.invoke(doc))
            self.invoke(doc, "--scope", scope)
            self.assertIn("方案归属", self.invoke(doc + ARCH.replace("architecture", other).replace(
                "符合", "待确认"), "--scope", other, code=1))
            for duplicate in (scope, other):
                self.assertIn("方案归属", self.invoke(doc.replace(row, row + f"| 方案归属 | {duplicate} |\n"),
                                                 code=1))

    def test_general_and_invalid_scope(self):
        self.baseline()
        text = LEGACY.replace("| 背景 |", "| 方案归属 | general |\n| 背景 |") + HEADER + ARCH
        self.assertIn("0 个警告", self.invoke(text))
        self.invoke(text, "--scope", "general")
        self.assertIn("方案归属", self.invoke(text, "--scope", "frontend", code=1))
        for value in ("", "frontend/backend", "其他"):
            self.assertIn("方案归属", self.invoke(text.replace("general", value), code=1))

    def test_database_requires_explicit_backend_and_section_six(self):
        self.baseline()
        (self.base / "backend.md").write_text("约束正文", encoding="utf-8")
        text = (LEGACY.replace("| 背景 |", "| 方案归属 | backend |\n| 背景 |")
                + HEADER + ARCH + ARCH.replace("architecture", "backend"))
        self.invoke(text)
        for args in (("--database",), ("--database", "--scope", "frontend")):
            self.invoke(text, *args, code=2)
        self.assertIn("详细设计", self.invoke(text, *DB_ARGS, code=1))
        doc = text.replace("## 7.", "## 6. 详细设计\n" + ER + "\n## 7.")
        self.invoke(doc, *DB_ARGS)
        self.invoke(doc.replace("erDiagram", "erDiagram\nCUSTOMER ||..o{ PURCHASE_ORDER : places\n"
                                              "CUSTOMER { bigint id PK }"), *DB_ARGS)
        self.invoke(doc.replace(ER, "```mermaid\nerDiagram\n订单 { bigint 编号 PK }\n```\n"), *DB_ARGS)
        for invalid in ("", "ITEM {}", "ITEM { id }", "%% ITEM { bigint id PK }",
                        "ITEM {\n%% bigint id PK\n}", "ITEM ||--o{ DETAIL : has",
                        "ITEM {\nbigint id PK", "ITEM\nstring id"):
            with self.subTest(invalid=invalid):
                broken = doc.replace(ER, f"```mermaid\nerDiagram\n{invalid}\n```\n")
                self.assertIn("erDiagram", self.invoke(broken, *DB_ARGS, code=1))
        for broken in (doc.replace("mermaid", "text"), doc.replace("erDiagram", "sequenceDiagram"),
                       doc.replace(ER, "数据库见附录") + "\n## 附录\n" + ER):
            self.assertIn("erDiagram", self.invoke(broken, *DB_ARGS, code=1))

    def test_nearest_and_explicit_override(self):
        self.baseline()
        near = self.doc.parent / "baseline"
        near.mkdir()
        text = LEGACY + HEADER + ARCH
        self.assertIn("缺失", self.invoke(text, code=1))
        self.invoke(text, "--baseline-dir", str(self.base))

    def ui_doc(self):
        self.baseline()
        for name in ("frontend.md", "ui-design.md"):
            (self.base / name).write_text("复用已有组件。", encoding="utf-8")
        design = LEGACY.replace("## 7.", "## 6. 详细设计\n" + UI_TABLE + "\n## 7.")
        return (design + HEADER + ARCH + ARCH.replace("architecture", "frontend")
                + ARCH.replace("architecture", "ui-design"))

    def test_ui_scope_and_baselines(self):
        for args in (("--ui",), ("--ui", "--scope", "backend")):
            self.invoke(LEGACY, *args, code=2)
        text = self.ui_doc()
        self.invoke(text, *UI_ARGS)
        for source in ("architecture", "frontend", "ui-design"):
            row = ARCH.replace("architecture", source)
            self.assertIn(source + ".md", self.invoke(text.replace(row, ""), *UI_ARGS, code=1))
        (self.base / "ui-design.md").write_text("# 标题", encoding="utf-8")
        self.assertIn("没有规范正文", self.invoke(text, *UI_ARGS, code=1))

    def test_ui_table_required_only_when_requested(self):
        text = self.ui_doc()
        for value in (text.replace("## 6. 详细设计\n" + UI_TABLE, ""),
                      text.replace("原型版本与页面", "空白"),
                      text.replace(UI_TABLE.splitlines()[-1], ""),
                      text.replace("初次打开显示提示", "")):
            self.invoke(value, "--scope", "frontend")
            self.invoke(value, *UI_ARGS, code=1)

    def test_ui_check_each_pair_allow_non_ui_work(self):
        text = self.ui_doc().replace("新增提示 | T1 |", "新增提示 | T1、T2 |\n| R2 | 日志 | 无 | 记录 | T3 |")
        text = text.replace("看见提示 |", "看见提示 |\n| T2 | R1 | 关闭 | 隐藏 |\n| T3 | R2 | 检查 | 已记录 |")
        self.invoke(text.replace("显示提示 | T1", "显示提示 | T1，T2"), *UI_ARGS)
        invalid = UI_TABLE.replace("显示提示 | T1", "显示提示 | T1、T3")
        output = self.invoke(text.replace(UI_TABLE, UI_TABLE + "\n" + invalid), *UI_ARGS, code=1)
        for section in (2, 8):
            self.assertIn(f"第 {section} 节缺少对应关系 R1 → T3", output)
        self.assertIn("一个需求 ID", self.invoke(text.replace("| R1 | v1", "| R1、R2 | v1"),
                                              *UI_ARGS, code=1))

    def test_missing_and_empty_evidence(self):
        self.assertIn("缺失", self.invoke(LEGACY + HEADER + ARCH, code=1))
        self.assertIn("警告", self.invoke(LEGACY + HEADER + PENDING))
        self.base.mkdir()
        for content in ("", "   \n", "# 架构\n## 原则", "标题\n====", "# 规则\n<!--\n样例\n-->"):
            with self.subTest(content=content):
                (self.base / "architecture.md").write_text(content, encoding="utf-8")
                self.assertIn("没有规范正文", self.invoke(LEGACY + HEADER + ARCH, code=1))
                self.assertIn("待核实内容", self.invoke(LEGACY + HEADER + PENDING))

    def test_status_and_explanation(self):
        self.baseline()
        for status in ("不符合", "已通过"):
            self.assertIn("错误　", self.invoke(LEGACY + HEADER + ARCH.replace("符合", status), code=1))
        for status in ("待确认", "不适用"):
            row = f"| frontend.md | 样式 | 待确认 | {status} |\n"
            self.assertIn("理由", self.invoke(LEGACY + HEADER + ARCH + row, code=1))
            self.invoke(LEGACY + HEADER + ARCH + row.replace(" 待确认 |", " 未涉及样式 |", 1))

    def test_path_escape(self):
        self.baseline()
        outside = self.root / "extra.md"
        outside.write_text("外部规范", encoding="utf-8")
        (self.base / "link.md").symlink_to(outside)
        for source in ("../extra.md", str(outside), "link.md", "..\\extra.md", "https://a/b.md"):
            with self.subTest(source=source):
                row = ARCH.replace("architecture.md", source)
                self.assertIn("基线目录", self.invoke(LEGACY + HEADER + ARCH + row, code=1))


if __name__ == "__main__":
    unittest.main()
