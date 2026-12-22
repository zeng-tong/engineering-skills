#!/usr/bin/env python3
"""为明确选定的原型文件创建本地快照，或对照快照清单核验文件。"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys


MANIFEST = "snapshot.json"


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def check_name(name):
    # 拆分原始字符串，避免路径规范化掩盖空段、相对跳转或别名。
    parts = name.split("/")
    if (any(not p or p.startswith(".") for p in parts)
            or parts[0].casefold() == MANIFEST or re.search(r"[\\:\x00-\x1f]", name)):
        raise ValueError(f"非法文件路径 {name!r}，请使用非隐藏文件的相对路径")


def local_file(root, name):
    path = root
    for part in name.split("/"):
        path /= part
        if path.is_symlink():
            raise ValueError(f"不允许符号链接 {name}")
    if not path.is_file():
        raise ValueError(f"文件缺失或不是普通文件 {name}")
    return path


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("清单中存在重复键")
    return obj


def verify(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("快照必须是本地目录，不能是符号链接")
    manifest = local_file(root, MANIFEST)
    data = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    if not isinstance(data, dict) or set(data) != {"files"}:
        raise ValueError("清单顶层必须仅包含 files")
    files = data["files"]
    if not isinstance(files, dict) or not files:
        raise ValueError("清单 files 必须是非空的文件摘要映射")
    expected = {MANIFEST}
    for name, sha in files.items():
        check_name(name)
        if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise ValueError(f"摘要格式错误 {name}")
        if digest(local_file(root, name)) != sha:
            raise ValueError(f"内容已变更 {name}")
        expected.add(name)
        expected.update(p.as_posix() for p in Path(name).parents if p != Path("."))
    # 连空目录、隐藏文件和指向目录的符号链接也要核查。
    dirs = [root]
    while dirs:
        for path in dirs.pop().iterdir():
            name = path.relative_to(root).as_posix()
            if path.is_symlink() or name not in expected:
                raise ValueError(f"发现新增项或符号链接 {name}")
            expected.remove(name)
            if path.is_dir():
                dirs.append(path)
    if expected:
        raise ValueError(f"缺失或名称不匹配 {sorted(expected)}")
    print(f"核验通过，{len(files)} 个文件。清单 SHA-256 {digest(manifest)}")


def create(source, target, names):
    if source.is_symlink() or not source.is_dir():
        raise ValueError("源目录无效或为符号链接")
    if len(set(names)) != len(names):
        raise ValueError("指定了重复文件")
    selected = {}
    for name in names:
        check_name(name)
        selected[name] = local_file(source, name)
    # 目标已存在时直接失败。只清理本次成功新建的目录。
    target.mkdir(parents=True, exist_ok=False)
    try:
        files = {}
        for name, src in selected.items():
            dst = target / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            with src.open("rb") as reader, dst.open("xb") as writer:
                shutil.copyfileobj(reader, writer)
            files[name] = digest(dst)
        with (target / MANIFEST).open("x", encoding="utf-8") as out:
            json.dump({"files": files}, out, ensure_ascii=False, sort_keys=True, indent=2)
            out.write("\n")
        verify(target)
    except BaseException:
        shutil.rmtree(target)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser("create", help="创建一个新版本，禁止覆盖")
    capture.add_argument("source", type=Path)
    capture.add_argument("target", type=Path)
    capture.add_argument("--file", action="append", required=True, help="允许复制的相对文件名，可重复")
    commands.add_parser("verify", help="校验已有快照").add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "create":
            create(args.source, args.target, args.file)
        else:
            verify(args.target)
    except (ValueError, OSError, RecursionError) as exc:
        print(f"快照操作失败　{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
