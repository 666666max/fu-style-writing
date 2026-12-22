#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""赋体技能 · 增补库维护工具（只用标准库）

增补库位置：references/ledger.md
条目字段：类型 | 条目 | 释义与用法 | 出处 | 来源 | 日期

用法：
  python3 scripts/lexicon.py add --type 词 --entry 荏苒 --gloss "时光流逝" \
      --source "潘岳《悼亡》" --origin "本会话" [--date 2026-12-22]
  python3 scripts/lexicon.py merge --from /path/to/other/fu-style-writing
  python3 scripts/lexicon.py stats
  python3 scripts/lexicon.py list --type 词

规则：
  - 只追加，不改写既有条目（同类型同条目视为重复，自动跳过）
  - 类型限定：词 / 意象 / 典故 / 句式
  - 日期缺省为当天
"""

import argparse
import datetime
import os
import re
import sys

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(SKILL_ROOT, "references", "ledger.md")

TYPES = ("词", "意象", "典故", "句式")

HEADER = """# 增补库（追加式累积，勿删旧条）

> 这里存放每一次实际写作中沉淀下来的好词、好意象、好句式。
> **只追加、不改写**：同类型同条目自动判重跳过；确有错字才手动修正。
> 精选条目累计被复用 3 次以上，可提升进 vocabulary.md / imagery-and-allusions.md / sample-patterns.md，并在本表末尾标 `↑`。

| 类型 | 条目 | 释义与用法 | 出处 | 来源 | 日期 |
| --- | --- | --- | --- | --- | --- |
"""

SEP_RE = re.compile(r"^\|[\s\-:|]+\|$")


def clean(text):
    if text is None:
        return ""
    return str(text).replace("|", "／").replace("\n", " ").strip()


def read_rows(path):
    """返回 [(type, entry, gloss, source, origin, date)]"""
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.startswith("|") or SEP_RE.match(line):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 6:
                continue
            if cells[0] in ("类型",) or cells[1] in ("条目",):
                continue
            rows.append(tuple(cells[:6]))
    return rows


def ensure_ledger(path=LEDGER):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(HEADER)


def key(row):
    return (row[0].strip(), row[1].strip())


def cmd_add(args):
    if args.type not in TYPES:
        print("错误：--type 只能是 " + " / ".join(TYPES), file=sys.stderr)
        return 2
    ensure_ledger(args.ledger)
    rows = read_rows(args.ledger)
    exists = {key(r) for r in rows}
    new = (args.type, clean(args.entry), clean(args.gloss), clean(args.source),
           clean(args.origin) or "本会话", args.date or datetime.date.today().isoformat())
    if not new[1]:
        print("错误：--entry 不能为空", file=sys.stderr)
        return 2
    if key(new) in exists:
        print("已存在，跳过：%s（如需修订请手动编辑 ledger.md）" % new[1])
        return 0
    with open(args.ledger, "a", encoding="utf-8") as f:
        f.write("| " + " | ".join(new) + " |\n")
    print("已收录：%s ｜ %s" % (new[1], new[2] or "（未填释义）"))
    return 0


def cmd_merge(args):
    src = args.source_dir
    candidates = [os.path.join(src, "references", "ledger.md")]
    if os.path.isfile(src):
        candidates = [src]
    src_ledger = next((p for p in candidates if os.path.exists(p)), None)
    if not src_ledger:
        print("未找到对方的 ledger.md：%s" % src, file=sys.stderr)
        return 2
    ensure_ledger(args.ledger)
    mine = read_rows(args.ledger)
    have = {key(r) for r in mine}
    added = 0
    with open(args.ledger, "a", encoding="utf-8") as f:
        for row in read_rows(src_ledger):
            if key(row) in have:
                continue
            f.write("| " + " | ".join(row) + " |\n")
            have.add(key(row))
            added += 1
    print("合并完成：新增 %d 条，跳过重复 %d 条" % (added, len(read_rows(src_ledger)) - added))
    return 0


def cmd_stats(args):
    rows = read_rows(args.ledger)
    if not rows:
        print("增补库为空。")
        return 0
    counts = {}
    for r in rows:
        counts[r[0]] = counts.get(r[0], 0) + 1
    print("增补库共 %d 条" % len(rows))
    for t in TYPES:
        if t in counts:
            print("  %s：%d 条" % (t, counts[t]))
    return 0


def cmd_list(args):
    rows = read_rows(args.ledger)
    if args.type:
        rows = [r for r in rows if r[0] == args.type]
    for r in rows:
        print("%s ｜ %s ｜ %s ｜ %s" % (r[0], r[1], r[2], r[3]))
    if not rows:
        print("无匹配条目。")
    return 0


def main():
    p = argparse.ArgumentParser(description="赋体技能增补库维护工具")
    p.add_argument("--ledger", default=LEDGER, help="ledger.md 路径")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add", help="追加一条")
    a.add_argument("--type", required=True, help="词 / 意象 / 典故 / 句式")
    a.add_argument("--entry", required=True)
    a.add_argument("--gloss", default="", help="释义与用法")
    a.add_argument("--source", default="", help="出处")
    a.add_argument("--origin", default="本会话", help="来源（本会话 / 公开库 / 某篇赋）")
    a.add_argument("--date", default="")
    a.set_defaults(func=cmd_add)

    m = sub.add_parser("merge", help="合并他人/旧版增补库")
    m.add_argument("--from", dest="source_dir", required=True)
    m.set_defaults(func=cmd_merge)

    s = sub.add_parser("stats", help="统计")
    s.set_defaults(func=cmd_stats)

    l = sub.add_parser("list", help="列出")
    l.add_argument("--type", default="")
    l.set_defaults(func=cmd_list)

    args = p.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
