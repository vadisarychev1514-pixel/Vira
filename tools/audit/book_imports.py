#!/usr/bin/env python3
"""Добавляет import-строки в каждый ```lang-блок docs/*.md под строгий импорт."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add_imports as A

names = A.load_names()


def fix_block(code):
    stripped = A.strip_code(code)
    imported = set()
    for m in re.finditer(r'(?:lazy\s+)?import\s+(?:"std/(\w+)\.va"|(\w+))\s*;?', code):
        nm = m.group(1) or m.group(2)
        nm = {"strlib": "str", "floatlib": "float"}.get(nm, nm)
        imported.add(nm)
    used = set()
    for tok in re.findall(r'[A-Za-z_]\w*', stripped):
        if tok in A.BUILTINS:
            continue
        if tok in names:
            used.add(names[tok])
    need = sorted(used - imported)
    if not need:
        return code, []
    ins = "".join("import %s;\n" % l for l in need)
    return ins + code, need


def process(path, dry=False):
    text = open(path, encoding="utf-8").read()
    lines = text.split("\n")
    out = []
    i = 0
    total = []
    while i < len(lines):
        ln = lines[i]
        if ln.strip() in ("```lang", "```vira", "```va"):
            fence = ln
            i += 1
            code = []
            while i < len(lines) and lines[i].strip() != "```":
                code.append(lines[i])
                i += 1
            newcode, need = fix_block("\n".join(code))
            total.append(need)
            out.append(fence)
            out.extend(newcode.split("\n"))
            out.append("```")
            i += 1
        else:
            out.append(ln)
            i += 1
    changed = sum(1 for n in total if n)
    print("%s: blocks=%d changed=%d" % (path, len(total), changed))
    if not dry:
        open(path, "w", encoding="utf-8").write("\n".join(out))


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    for p in sys.argv[1:]:
        if p.startswith("--"):
            continue
        process(p, dry)
