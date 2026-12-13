#!/usr/bin/env python3
"""Тир C: ручные golden-эталоны (OD-2, D2).

Файлы tools/audit/golden/<lib>.json — список записей:
  {"fn": "<имя функции>", "args": [...], "expected": "<точная строка вывода>"}

expected — вывод в рендеринге cmp_gen (i64/i32 — десятичное со знаком, double —
%.17g (str_from_f64_exact), str — hex байтов UTF-8 (str_hex_encode),
массивы — [1, 2, 3]). Значения выверены вручную по математике/справочникам;
каждое независимо от кода прелюдии — это и есть смысл тира C.

Прогон: строит одну .va-программу со всеми golden-вызовами, исполняет,
сверяет точным равенством строк. Usage: python3 tools/audit/golden_check.py
"""
import os, sys, json, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse_libs as P
from cmp_gen import render_call, vira_literal  # noqa: E402

GDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")
OUT = "/tmp/audit_cmp/golden"


def load():
    entries = []
    for fn in sorted(os.listdir(GDIR)):
        if fn.endswith(".json"):
            for e in json.load(open(os.path.join(GDIR, fn), encoding="utf-8")):
                e["lib"] = fn[:-5]
                entries.append(e)
    return entries


def build(entries):
    """Одна программа со всеми golden-вызовами, сгруппированными по импорту."""
    body, records, idx = [], [], 0
    libs = sorted({e["lib"] for e in entries})
    sig = {}
    for lib in libs:
        sig[lib] = {f["name"]: f for f in
                    P.parse_file(os.path.join(ROOT, "runtime/prelude", lib + ".lang"))}
    for e in entries:
        f = sig[e["lib"]].get(e["fn"])
        if f is None:
            raise SystemExit(f"golden: нет функции {e['lib']}.{e['fn']}")
        tys = [p[0] for p in f["params"]]
        if len(e["args"]) != len(tys):
            raise SystemExit(f"golden: {e['lib']}.{e['fn']}: аргументов "
                             f"{len(e['args'])}, сигнатура {tys}")
        body += render_call(idx, e.get("case", idx), f, e["args"], tys, e["lib"])
        records.append({"lib": e["lib"], "fn": e["fn"], "i": e.get("case", idx),
                        "args": e["args"], "expected": e["expected"]})
        idx += 1
    lines = [f"import {lib};" for lib in libs if lib != "str"] + ["import str;", ""]
    src = lines + ["i32 main() {"] + body + ["    return 0", "}", ""]
    return "\n".join(src), records


def main():
    os.makedirs(OUT, exist_ok=True)
    entries = load()
    src, records = build(entries)
    va = os.path.join(OUT, "golden.va")
    open(va, "w", encoding="utf-8").write(src)
    p = subprocess.run([os.path.join(ROOT, "langc"), "run", va],
                       capture_output=True, text=True, timeout=600)
    lines = p.stdout.split("\n")
    res, i = {}, 0
    while i < len(lines):
        if lines[i].startswith("@@"):
            res[lines[i][2:].strip()] = lines[i + 1].strip() if i + 1 < len(lines) else ""
            i += 2
        else:
            i += 1
    ok = bad = exc = 0
    fails = []
    for r in records:
        got = res.get(f"{r['lib']}::{r['fn']}#{r['i']}", "MISSING")
        if got.startswith("EXC:"):
            exc += 1
            fails.append((r, got))
        elif got == r["expected"]:
            ok += 1
        else:
            bad += 1
            fails.append((r, got))
    report = {"tier": "C", "entries": len(records), "pass": ok, "fail": bad, "exc": exc}
    if fails:
        report["fails"] = [{"fn": f"{r['lib']}.{r['fn']}", "args": r["args"],
                            "expected": r["expected"], "got": got} for r, got in fails[:30]]
    json.dump(report, open(os.path.join(OUT, "golden.report.json"), "w"), ensure_ascii=False, indent=1)
    print(f"golden (tier C): entries={len(records)} pass={ok} fail={bad} exc={exc}")
    for r, got in fails[:12]:
        print(f"  MISMATCH {r['lib']}.{r['fn']}{r['args']}: expected={r['expected']!r} got={got!r}")
    sys.exit(0 if bad == 0 and exc == 0 else 1)


if __name__ == "__main__":
    main()
