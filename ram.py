"""Read-only access to the R&M vault."""
import argparse
import re
from pathlib import Path

import yaml

VAULT = Path(__file__).resolve().parent / "Vault"
OPEN = {"pending", "explain", "revision"}
WORK = {"decision", "work", "experiment"}
LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")


def load(root):
    notes = {}
    for folder in ("01 记忆库", "02 记录库", "03 知识笔记"):
        for path in sorted((root / folder).rglob("*.md")):
            text = path.read_text(encoding="utf-8-sig")
            header, sep, body = text[4:].partition("\n---\n")
            if not text.startswith("---\n") or not sep:
                raise ValueError(f"{path} 缺少属性区")
            meta = yaml.safe_load(header)
            if not isinstance(meta, dict):
                raise ValueError(f"{path} 属性格式错误")
            if meta.get("example") is True:
                continue
            if path.stem in notes:
                raise ValueError(f"双链标题重复：{path.stem}")
            kind = meta.get("type")
            if folder == "01 记忆库":
                scope = meta.get("scope")
                expected = ("全局",) if scope == "global" else ("项目", scope)
                if kind != "memory" or path.parent.relative_to(root / folder).parts != expected:
                    raise ValueError(f"{path} 记忆范围与目录不符")
                if meta.get("status") not in {"candidate", "active", "superseded"}:
                    raise ValueError(f"{path} 记忆状态错误")
            elif folder == "02 记录库":
                if kind not in WORK | {"project"} or path.relative_to(root).parts[1] != meta.get("project"):
                    raise ValueError(f"{path} 项目或记录类型错误")
                if meta.get("review") not in OPEN | {"accepted", "rejected", None}:
                    raise ValueError(f"{path} 审阅状态错误")
            elif kind != "knowledge":
                raise ValueError(f"{path} 知识类型错误")
            if kind in {"memory", "knowledge"} and not str(meta.get("source") or "").strip():
                raise ValueError(f"{path} 缺少来源")
            notes[path.stem] = meta, body.strip()
    return notes


def handoff(notes, meta):
    link = LINK.fullmatch(meta.get("handoff") or "")
    title = link[1] if link else None
    target = notes.get(title, ({}, ""))[0]
    if target.get("type") not in WORK or target["project"] != meta["project"]:
        raise ValueError(f"{meta['project']} 交接链接缺失或跨项目")
    return title


def context(notes, project):
    projects = [name for name, (m, _) in notes.items()
                if m["type"] == "project" and m["project"] == project]
    if len(projects) != 1:
        raise ValueError(f"{project} 需要唯一的项目概览")
    overview = projects[0]
    titles = [overview, handoff(notes, notes[overview][0])]
    for name, (m, _) in notes.items():
        if m["type"] == "memory" and m["status"] == "active" and m["scope"] in ("global", project):
            titles.append(name)
        if m["type"] in WORK and m["project"] == project and m.get("review") in OPEN:
            titles.append(name)
    return list(dict.fromkeys(titles))


def check(notes):
    projects = {m["project"] for m, _ in notes.values() if m["type"] in WORK | {"project"}}
    for project in projects:
        context(notes, project)
    for name, (meta, body) in notes.items():
        for target in LINK.findall(str(meta) + "\n" + body):
            if target not in notes and target != "首页":
                raise ValueError(f"{name} 链接失效：{target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("check")
    commands.add_parser("context").add_argument("project")
    commands.add_parser("search").add_argument("query")
    args = parser.parse_args()
    try:
        notes = load(VAULT)
        if args.command == "check":
            check(notes)
            print(f"{len(notes)} 篇正式笔记通过结构检查")
        elif args.command == "context":
            for name in context(notes, args.project):
                meta, body = notes[name]
                print(f"\n[[{name}]]\n{yaml.safe_dump(meta, allow_unicode=True)}\n{body}")
        else:
            for name, (meta, body) in notes.items():
                if args.query.casefold() in f"{name}\n{meta}\n{body}".casefold():
                    print(f"[{meta['type']} · {meta.get('status', '知识')}] {name}")
    except (ValueError, yaml.YAMLError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
