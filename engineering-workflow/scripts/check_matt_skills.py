#!/usr/bin/env python3
"""检查当前用户安装的 Matt Pocock 插件。默认只读，--fix 仅修复文件头布尔值。"""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

PLUGIN = "mattpocock-skills"
KEY = PLUGIN + "@claude-plugins-official"
HEADER = re.compile(rb"\A(?:\xef\xbb\xbf)?---[ \t]*\r?\n(.*?)^---[ \t]*\r?$", re.M | re.S)
FIELD = b"disable-model-invocation"


def load(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"需要 JSON 对象 {path}")
    return value


def installation(config):
    """只认安装记录。旧缓存可能在升级后继续存在。"""
    settings = config / "settings.json"
    if settings.exists() and load(settings).get("enabledPlugins", {}).get(KEY) is False:
        raise ValueError(f"用户已禁用 {KEY}")
    plugins = config / "plugins"
    records = load(plugins / "installed_plugins.json")["plugins"].get(KEY, [])
    users = [item for item in records if item["scope"] == "user"]
    if len(users) != 1:
        raise ValueError(f"找到 {len(users)} 条 {KEY} 用户级安装记录，无法唯一定位")
    root = Path(users[0]["installPath"])
    cache = plugins / "cache" / "claude-plugins-official" / PLUGIN
    if not root.is_absolute() or root.parent != cache or root.resolve(strict=True) != root:
        raise ValueError(f"无法确认插件缓存路径 {root}")
    manifest = load(root / ".claude-plugin" / "plugin.json")
    skills = manifest["skills"]
    if manifest["name"] != PLUGIN or not isinstance(skills, list) or not skills:
        raise ValueError(f"插件名称或技能清单异常 {root}")
    return root, skills


def inspect_header(path, data):
    """仅识别上游使用的顶层标量，保留 BOM、换行、注释、嵌套字段和正文。"""
    header = HEADER.match(data)
    if not header:
        raise ValueError(f"缺少完整的 YAML 文件头 {path}")
    text = header[1]
    names = re.findall(rb"^name[ \t]*:[ \t]*([^\r\n#]+)", text, re.M)
    if len(names) != 1 or names[0].strip().strip(b"\"'").decode() != path.parent.name:
        raise ValueError(f"名称与目录不匹配 {path}")
    keys = re.findall(rb"^[\"']?" + FIELD + rb"[\"']?[ \t]*:", text, re.M)
    if not keys:
        return data
    value = re.search(rb"^" + FIELD + rb"[ \t]*:[ \t]*(true|false)(?:[ \t]+#[^\r\n]*)?[ \t]*\r?$",
                      text, re.M)
    if len(keys) != 1 or value is None:
        raise ValueError(f"调用字段重复或格式不支持 {path}")
    start, end = value.span(1)
    return data[:header.start(1) + start] + b"false" + data[header.start(1) + end:]


def scan(config):
    root, skills = installation(config)
    files = {}
    for entry in skills:
        relative = Path(entry)
        path = root / relative / "SKILL.md"
        if (relative.is_absolute() or ".." in relative.parts or not relative.parts
                or relative.parts[0] != "skills" or path.resolve(strict=True) != path
                or path in files):
            raise ValueError(f"不安全或重复的清单路径 {entry}")
        original = path.read_bytes()
        expected = inspect_header(path, original)
        files[path] = (original, expected)

        # 同名自定义技能不属于插件。仅处理除该布尔值外完全相同的用户副本。
        copy = config / "skills" / path.parent.name / "SKILL.md"
        if not copy.is_file() or copy.resolve() == path:
            continue
        if copy.resolve() != copy:
            print(f"跳过外部链接 {copy}", file=sys.stderr)
            continue
        content = copy.read_bytes()
        try:
            identical = inspect_header(copy, content) == expected
        except ValueError:
            identical = False
        if identical:
            files[copy] = (content, expected)
        else:
            print(f"同名副本内容不同，保留原文件，请核对实际调用入口 {copy}", file=sys.stderr)
    changes = {p: pair for p, pair in files.items() if pair[0] != pair[1]}
    return root, skills, len(files) - len(skills), changes


def replace(path, original, expected):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(expected)
            f.flush()
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
            if path.resolve() != path or path.read_bytes() != original:
                raise ValueError(f"检查期间文件已变化，请重试 {path}")
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    if path.read_bytes() != expected:
        raise ValueError(f"写入后回读不一致 {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="将已声明的 true 改为 false 并复核")
    args = parser.parse_args()
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude").expanduser().resolve()
    try:
        root, skills, copies, changes = scan(config)
        print(f"{root}，清单 {len(skills)} 项，同源副本 {copies} 份，待修复 {len(changes)} 份")
        for path, pair in changes.items():
            if args.fix:
                replace(path, *pair)
                print(f"已修复 {path}")
            else:
                print(f"待修复 {path}")
        if changes and args.fix:
            current, entries, _, pending = scan(config)
            if current != root or entries != skills or pending:
                raise ValueError("插件或文件在检查中变化，请重新运行")
            print(f"复核通过，已修复 {len(changes)} 份")
        return int(bool(changes) and not args.fix)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError) as exc:
        print(f"无法完成 {PLUGIN} 检查，{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
