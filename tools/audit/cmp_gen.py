#!/usr/bin/env python3
"""Генератор программ эталонной сверки (режим compare харнесса OD-2).

На каждую библиотеку прелюдии строит .va-программу: каждый вызов печатает
тег @@lib::fn#i и результат в однозначном рендеринге:
  i64/i32/i1/i8/i16 -> str_from_i64(...)      (десятичное, со знаком)
  double            -> str_from_f64_exact(...) (%.17g, IEEE-754 round-trip)
  str               -> str_hex_encode(...)     (hex байтов UTF-8)
  dyn i64[]/i32[]   -> print(...)              ([1, 2, 3] — числа однозначны)
  dyn str[]         -> длина + hex каждой строки (построчно)
Исключения ловятся try/catch и печатаются как EXC:<код>.

Аргументы — те же edge-таблицы и эвристика coherent_args, что в harness.py
(детерминированный seed), поэтому прогоны воспроизводимы.

Usage: python3 tools/audit/cmp_gen.py --libs arr_i64 --out /tmp/audit_cmp/arr_i64.va
"""
import os, sys, json, random

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse_libs as P
from harness import coherent_args, vira_literal  # переиспользуем генерацию аргументов

manifest = open(os.path.join(ROOT, "runtime/prelude/manifest.txt")).read().split()

CASES = 6
SEED = 7


def render_call(idx, case_i, f, argv, tys, lib):
    """Строки программы для одного вызова: тег + однозначный рендер результата.
    idx — глобальный счётчик (уникальные имена temp-переменных), case_i — номер
    кейса функции (0..5), он же в теге и в records."""
    ret = f["ret"]
    args = ", ".join(vira_literal(t, v) for t, v in zip(tys, argv))
    call = f"{f['name']}({args})"
    tag = f"@@{lib}::{f['name']}#{case_i}"
    L = [f'    print("{tag}")', "    try {"]
    if ret in ("i64", "i32", "i1", "i8", "i16"):
        L.append(f"        print(str_from_i64({call}))")
    elif ret == "double":
        L.append(f"        print(str_from_f64_exact({call}))")
    elif ret == "str":
        L.append(f"        print(str_hex_encode({call}))")
    elif ret in ("dyn i64[]", "dyn i32[]"):
        L.append(f"        print({call})")
    elif ret == "dyn str[]":
        v = f"r{idx}"
        L.append(f"        dyn str[] {v} = {call}")
        L.append(f"        print(str_from_i64(len({v})))")
        L.append(f"        i64 i{idx} = 0")
        L.append(f"        while (i{idx} < len({v})) {{ print(str_hex_encode({v}[i{idx}])); i{idx}++ }}")
    else:
        raise ValueError(f"неизвестный тип возврата: {ret}")
    L.append("    } catch (str e) {")
    L.append('        print("EXC:" + e)')
    L.append("    }")
    return L


def fix_shapes(tys, argv):
    """Согласование форм: dyn-параметрам — списки, скалярам — скаляры.

    Эвристика coherent_args строит (a, r, c) под матрицы; сигнатуры вида
    (adj, n, sources) получают скаляр на dyn-позиции — чиним точечно,
    сохраняя матричные раскладки как есть.
    """
    out = list(argv)
    for i, (t, v) in enumerate(zip(tys, out)):
        if t.startswith("dyn") and not isinstance(v, list):
            el = t.replace("dyn", "").replace("[]", "").strip()
            out[i] = [] if el == "str" else [0]
        elif not t.startswith("dyn") and isinstance(v, list):
            out[i] = 0
    return out


def build(lib, cases=CASES, seed=SEED):
    fns = P.parse_file(os.path.join(ROOT, "runtime/prelude", lib + ".lang"))
    rng = random.Random(seed)
    lines = ["import str;"]  # str_hex_encode; остальные либы подключает lib-импорт
    imp = [f"import {lib};"] if lib != "str" else []
    lines = imp + ["import str;", ""]
    body = []
    records = []
    idx = 0
    skipped = []
    for f in fns:
        tys = [p[0] for p in f["params"]]
        for i in range(cases):
            argv = coherent_args(f["name"], tys, rng, i)
            if argv is None:
                continue
            argv = list(argv) + [None] * (len(tys) - len(argv))
            argv = fix_shapes(tys, argv[:len(tys)])
            try:
                body += render_call(idx, i, f, argv, tys, lib)
            except Exception as e:
                # пропуск не молчалив: имя и причина — в stderr и в отчёт
                skipped.append({"fn": f["name"], "i": i, "err": f"{type(e).__name__}: {e}"})
                print(f"cmp_gen: SKIP {lib}.{f['name']}#{i}: {e}", file=sys.stderr)
                continue
            records.append({"lib": lib, "fn": f["name"], "i": i,
                            "args": argv[:len(tys)], "tys": tys, "ret": f["ret"]})
            idx += 1
    if skipped:
        json.dump(skipped, open(f"/tmp/audit_cmp/{lib}.skipped.json", "w"), ensure_ascii=False, indent=1)
    src = lines + ["i32 main() {"] + body + ["    return 0", "}", ""]
    return "\n".join(src), records


def main():
    if "--libs" not in sys.argv:
        print("usage: cmp_gen.py --libs <lib> [--out file.va]", file=sys.stderr)
        return 2
    lib = sys.argv[sys.argv.index("--libs") + 1]
    out = f"/tmp/audit_cmp/{lib}.va"
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    src, recs = build(lib)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(src)
    json.dump(recs, open(out + ".recs.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{out}: {len(recs)} calls, {len(src.splitlines())} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
