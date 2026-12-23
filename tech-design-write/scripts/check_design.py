#!/usr/bin/env python3
"""检查技术方案 Markdown 的结构、编号引用、图源和基线记录，不渲染图表。"""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

TITLES = ("", "项目背景与目标", "变更点梳理", "推荐方案与关键取舍", "整体架构",
          "链路时序", "详细设计", "非功能需求", "测试与验收", "上线与回滚", "基线合规性")
FIELDS = {
    1: ("PRD 链接", "背景", "业务目标", "技术目标", "范围与非目标"),
    7: ("耗时", "吞吐", "机器容量", "限流", "重试", "监控"),
}
COLUMNS = {
    2: ("需求 ID", "影响模块及上下游", "现状", "本次改动", "验收用例 ID"),
    6: ("需求 ID", "原型版本与页面", "路由与组件", "状态与交互", "验收用例 ID"),
    7: ("维度", "基线与目标", "设计与依据", "验证方法"),
    8: ("用例 ID", "需求 ID", "前置条件与操作", "预期结果及核验方式"),
    10: ("规范来源", "约束项", "方案落实位置", "验证结果"),
}


def cells(line):
    return [cell.strip().strip("*`").strip()
            for cell in re.split(r"(?<!\\)\|", line.removeprefix("|").removesuffix("|"))]


def table_rows(section, lines, error):
    """只读取目标表格，保留源文件行号。"""
    required = COLUMNS.get(section, ())
    found = False
    for i in range(len(lines) - 1):
        start, header = lines[i]
        if "|" not in header:
            continue
        names, rule = cells(header), cells(lines[i + 1][1])
        if not set(required).issubset(names) or len(names) < 2:
            continue
        if len(names) != len(rule) or not all(re.fullmatch(r":?-+:?", c) for c in rule):
            continue
        found = True
        got = set()
        for num, line in lines[i + 2:]:
            if "|" not in line:
                break
            values = cells(line)
            if len(values) != len(names):
                error(num, "表格列数与表头不符，单元格内的竖线需转义")
                continue
            row = dict(zip(names, values))
            got.add(values[0])
            for name in required or names[:2]:
                value = row[name]
                if section == 10 and name == "验证结果":
                    continue  # 由基线检查核对枚举，允许“不适用”
                if value in ("", "-", "—", "/", "不适用", "N/A"):
                    if section == 7 and name in required[2:] and value == "—" and re.match(r"不适用.*\w", row["基线与目标"]):
                        continue
                    error(num, f"请填写「{name}」，不适用时说明原因")
            yield num, row
        if not got:
            error(start, "表格无数据行")
        for field in FIELDS.get(section, ()):
            if field not in got:
                error(start, f"表格缺少「{field}」行")
        if section != 6:  # 每个 UI 页面可以有独立的映射表
            return
    if not found:
        error(lines[0][0], "缺少有效表格，请核对表头和分隔行 " + "、".join(required))


def design_scope(lines, scope, error, warn):
    declared = []
    for num, row in table_rows(1, lines, error):
        values = list(row.values())
        if values[0] == "方案归属" and len(values) >= 2:
            declared.append((num, values[1]))
    if not declared:
        warn(lines[0][0], "旧稿缺少方案归属，请补充 frontend、backend 或 general")
        return scope
    if len(declared) > 1:
        error(declared[1][0], "方案归属仅允许一行，请分端撰写独立方案")
    num, owner = declared[0]
    if owner not in ("frontend", "backend", "general"):
        error(num, "方案归属只能为 frontend、backend 或 general")
        return scope
    if scope and scope != owner:
        error(num, f"方案归属 {owner} 与 --scope {scope} 不一致")
    return scope or owner


def has_er_entity(code):
    """只核验图类型、实体块和类型/字段名，不解析关系或要求单表存在连线。"""
    code = re.sub(r"(?m)^%%.*$", "", code).strip()
    if code.partition("\n")[0] != "erDiagram":
        return False
    entity = r'(?m)^(?:[\w-]+|"[^"\n]+")(?:\s*\[[^\]\n]+\])?\s*\{([^{}]*)\}'
    attribute = r"(?m)^[ \t]*[^\W\d][\w()\[\],.-]*[ \t]+\*?[\w-]+(?=\s|$)"
    return any(re.search(attribute, match[1]) for match in re.finditer(entity, code))


def check_architecture(base, lines, error, warn):
    found = preview = False
    for num, line in lines:
        for href in re.findall(r'!\[[^\]]*\]\(\s*<?([^>)]+?)>?(?:\s+"[^"]*")?\s*\)', line):
            try:
                url = urlsplit(href)
                if url.path.lower().endswith(".drawio"):
                    continue
                preview = True
                if url.scheme or url.netloc:
                    warn(num, "非本地预览，请另行验证是否可见")
                    continue
                image = base / unquote(url.path)
                if not image.is_file() or not image.stat().st_size:
                    error(num, f"架构图预览不存在或为空 {href}")
            except (OSError, ValueError) as exc:
                error(num, f"无法读取架构图预览（{exc}）")
        for href in re.findall(r"\]\(\s*<?([^>)\n]+?\.drawio(?:[?#][^\s)>]*)?)>?(?=\s|\))", line, re.I):
            found = True
            try:
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    warn(num, "非本地图源，请另行验证链接及可编辑性")
                    continue
                root = ET.parse(base / unquote(url.path)).getroot()
                if root.tag not in ("mxfile", "mxGraphModel"):
                    error(num, f"无法识别 draw.io 根元素 {root.tag}")
                elif not any((d.text or "").strip() for d in root.findall("diagram")) and not any(
                    cell.get("vertex") == "1" or cell.get("edge") == "1" for cell in root.iter("mxCell")
                ):
                    error(num, f"图源缺少图形节点或压缩图内容 {href}")
            except (OSError, ValueError, ET.ParseError, LookupError) as exc:
                error(num, f"无法读取 .drawio 图源 {href}（{exc}）")
    if not found:
        error(lines[0][0], "缺少指向 .drawio 源文件的 Markdown 链接")
    if not preview:
        warn(lines[0][0], "缺少 Markdown 架构图预览")


def has_baseline_body(path):
    """标题与 HTML 注释不能用作合规证据。"""
    if not path.is_file():
        return False
    text = re.sub(r"<!--.*?(?:-->|\Z)", "", path.read_text(encoding="utf-8-sig"), flags=re.S)
    text = re.sub(r"(?m)^[^\n]+\n[ \t]*[=-]+[ \t]*$", "", text)  # Setext 标题
    return any(line and not line.startswith("#") for line in map(str.strip, text.splitlines()))


def check_baseline(base, scope, lines, error, ui=False):
    required = {"architecture.md"}
    if scope in ("frontend", "backend"):
        required.add(f"{scope}.md")
    if ui:
        required.add("ui-design.md")
    for num, row in table_rows(10, lines, error):
        source, status = row["规范来源"], row["验证结果"]
        if status not in ("符合", "不符合", "待确认", "不适用"):
            error(num, "验证结果只能为符合、不符合、待确认或不适用")
        elif status == "不符合":
            error(num, f"存在不符合基线的约束 {source} {row['约束项']}")
        elif status in ("待确认", "不适用") and row["方案落实位置"] in ("待确认", "待验证", "TBD", "无", "暂无"):
            error(num, "请在方案落实位置说明待确认的影响或不适用的理由")
        # 待确认已由全文扫描给出警告。即使不读取内容，也检查来源边界。
        relative = Path(source)
        if (relative.is_absolute() or ".." in relative.parts or relative.suffix != ".md"
                or any(c in source for c in ("\\", ":", "\x00"))):
            error(num, f"规范来源须为基线目录内的相对 .md 路径 {source}")
            continue
        if status != "不适用":
            required.discard(str(relative))
        try:
            file = (base / relative).resolve() if base else None
            if file and not file.is_relative_to(base):
                error(num, f"规范来源越出基线目录 {source}")
            elif status == "符合" and (not file or not has_baseline_body(file)):
                error(num, f"{source} 缺失或没有规范正文，不能标为符合，请记录为待确认")
        except (OSError, UnicodeError, RuntimeError) as exc:
            error(num, f"无法核验规范 {source}（{exc}）")
    for missing in sorted(required):
        error(lines[0][0], f"缺少适用规范 {missing} 的核验记录，不能全部标为不适用")


def check(path, baseline_dir=None, scope=None, ui=False, database=False):
    errors, warnings = [], []

    def error(num, message):
        errors.append(f"{path}:{num} 错误　{message}")

    def warn(num, message):
        warnings.append(f"{path}:{num} 警告　{message}")

    sections = {}
    current, fence, sequence_count = 0, None, 0
    found_er = False
    for num, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if re.search(r"〈[^〉]*〉", line):
            error(num, "遗留模板占位符")
        if re.search(r"待确认|待验证|\bTBD\b", line, re.I):
            warn(num, "存在待核实内容")
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                if current == 5 and language == "mermaid":
                    if not re.search(r"(?m)^sequenceDiagram\s*$", code):
                        error(opening, "时序图缺少 sequenceDiagram")
                    elif not re.search(r"(?m)^(?!%%)\S+?\s*(?:<<)?--?(?:>>?|x|\))\s*[^:\n]+:\s*\S", code):
                        error(opening, "时序图缺少消息箭头和消息内容")
                    sequence_count += 1
                elif current == 6 and database and language == "mermaid" and has_er_entity(code):
                    found_er = True
                fence = None
            else:
                code += line + "\n"
            continue
        match = re.match(r"^(`{3,}|~{3,})\s*(.*)", line)
        if match:
            fence, language = match.groups()
            opening, code = num, ""
            if current:
                sections[current].append((num, fence))
            continue
        if line.startswith("## "):
            current = 0
            for idx, title in enumerate(TITLES[1:], 1):
                if re.match(rf"##\s+{idx}\.\s*{title}", line):
                    if idx in sections:
                        error(num, f"第 {idx} 节重复")
                    elif idx < max(sections, default=0):
                        error(num, f"第 {idx} 节顺序不符")
                    current = idx
                    sections[idx] = [(num, line)]
                    break
        elif current:
            sections[current].append((num, line))
    if fence:
        error(opening, "代码块未闭合")

    if baseline_dir is None:
        baseline_dir = next((p / "baseline" for p in path.resolve().parents if (p / "baseline").is_dir()), None)
    pairs = {2: {}, 8: {}}
    if ui:
        pairs[6] = {}
    case_ids = set()
    for idx, title in enumerate(TITLES[1:], 1):
        if idx not in sections:
            if idx == 10 and baseline_dir is None and not scope:
                warn(1, "未找到 baseline/，已跳过基线合规性检查")
            elif idx not in (4, 5, 6) or (idx == 6 and (ui or database)):
                error(1, f"缺少章节 ## {idx}. {title}")
            continue
        lines = sections[idx]
        if not any(line for _, line in lines[1:]):
            error(lines[0][0], f"「{title}」为空")
        elif idx == 1:
            scope = design_scope(lines, scope, error, warn)
        elif idx == 4:
            check_architecture(path.parent, lines, error, warn)
        elif idx == 5 and not sequence_count:
            error(lines[0][0], "缺少 Mermaid 时序图代码块")
        elif idx == 6 and database and not found_er:
            error(lines[0][0], "数据库设计缺少 Mermaid erDiagram，请至少给出一个实体及其字段类型和名称")
        elif idx == 10:
            check_baseline(baseline_dir.resolve() if baseline_dir else None, scope, lines, error, ui)
        elif idx in pairs or idx == 7:
            for num, row in table_rows(idx, lines, error):
                if idx not in pairs:
                    continue
                req = row["需求 ID"]
                cases = row["用例 ID" if idx == 8 else "验收用例 ID"]
                if re.search(r"[,、，]", req) or (idx == 8 and re.search(r"[,、，]", cases)):
                    error(num, "每行只写一个需求 ID，验收表每行只写一个用例 ID")
                if idx == 8:
                    if cases in case_ids:
                        error(num, f"验收用例 ID 重复 {cases}")
                    case_ids.add(cases)
                for case in re.split(r"[,、，]", cases):
                    pairs[idx][req, case.strip().strip("`")] = num
    checks = [(2, 8), (8, 2)]
    if ui:
        checks.extend([(6, 2), (6, 8)])  # 非界面需求无需出现在第 6 节
    for source, target in checks:
        for pair, num in pairs[source].items():
            if pair not in pairs[target]:
                error(num, f"第 {target} 节缺少对应关系 {pair[0]} → {pair[1]}")
    for issue in errors + warnings:
        print(issue)
    print(f"结构检查发现 {len(errors)} 个错误，{len(warnings)} 个警告。仍需语义核验，图表未渲染。")
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="技术方案 Markdown 文件")
    parser.add_argument("--baseline-dir", type=Path, help="基线目录，默认向上查找最近的 baseline/")
    parser.add_argument("--scope", choices=("frontend", "backend", "general"),
                        help="核对方案归属及适用规范，默认从第 1 节推断")
    parser.add_argument("--ui", action="store_true", help="核验 UI 映射表和 ui-design.md，仅用于前端")
    parser.add_argument("--database", action="store_true", help="核验第 6 节数据库 ER 图，仅用于后端")
    args = parser.parse_args()
    if args.ui and args.scope != "frontend":
        parser.error("--ui 需要同时指定 --scope frontend")
    if args.database and args.scope != "backend":
        parser.error("--database 需要同时指定 --scope backend")
    try:
        raise SystemExit(check(args.path, args.baseline_dir, args.scope, args.ui, args.database))
    except (OSError, UnicodeError, RuntimeError) as exc:
        print(f"读取方案失败（{exc}）")
        raise SystemExit(1)
