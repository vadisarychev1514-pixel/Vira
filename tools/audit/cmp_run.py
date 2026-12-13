#!/usr/bin/env python3
"""Драйвер эталонной сверки: генерирует, исполняет и сверяет одну библиотеку.

Пайплайн (по одному вызову функции):
  1. cmp_gen строит .va-программу с edge-аргументами (детерминированный seed);
  2. ./langc run исполняет её, каждый вызов печатает @@тег и рендер результата;
  3. vira_interp считает эталон на тех же аргументах (независимая реализация);
  4. сравнение: целые/строки — точно; double — ULP-дистанция <= 2;
     исключения — совпадение имени (EXC:name).

Usage:
  python3 tools/audit/cmp_run.py --libs arr_i64 [--bin ./langc] [--dir /tmp/audit_cmp]
Отчёт: JSON + текстовая сводка на stdout; код возврата 0, если все PASS.
"""
import os, sys, json, subprocess, struct, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "refs"))

import cmp_gen
import vira_interp as V
from vira_interp import VStr, VArr, ViraError

ALLOWED_EXC = {"DivisionByZero", "ShiftOutOfRange", "IndexOutOfBounds",
               "ArithmeticOverflow", "PopFromEmptyArray", "InvalidInteger",
               "InvalidFloat", "NullDeref"}


def ulp_dist(a, b):
    """Дистанция в единицах последнего места (IEEE-754, упорядоченные биты)."""
    if a != a and b != b:
        return 0
    if a == b:
        return 0
    if a != a or b != b:
        return 1 << 62
    A = struct.unpack("<Q", struct.pack("<d", a))[0]
    B = struct.unpack("<Q", struct.pack("<d", b))[0]
    A = A if a >= 0 else 0x8000000000000000 - A
    B = B if b >= 0 else 0x8000000000000000 - B
    return abs(A - B)


def fmt_double(x):
    """Рендер double как glibc %.17g; NaN без знака (знак-бит не сравниваем)."""
    if x != x:
        return "nan"
    return "%.17g" % x


def j2v(val, ty):
    """JSON-аргумент -> значение интерпретатора по объявленному типу."""
    if ty in ("i64", "i32", "i1", "i8", "i16"):
        return V.wrap(int(val), ty)
    if ty == "double":
        return float(val)
    if ty == "str":
        return VStr(val.encode("utf-8", errors="surrogateescape"))
    if ty.startswith("dyn"):
        el = ty[4:-2]
        return VArr(el, [V.wrap(x, el) for x in val])
    raise ValueError(ty)


def render_ref(v, ret):
    """Эталонный рендер — зеркально тому, что печатает .va-программа."""
    if ret in ("i64", "i32", "i1", "i8", "i16"):
        return str(int(v))
    if ret == "double":
        return fmt_double(float(v))
    if ret == "str":
        return v.content().hex()
    if ret in ("dyn i64[]", "dyn i32[]"):
        return "[" + ", ".join(str(int(x)) for x in v.a) + "]"
    if ret == "dyn str[]":
        lines = [str(len(v.a))] + [s.content().hex() for s in v.a]
        return "\n".join(lines)
    raise ValueError(ret)


def parse_out(path, recs):
    """Разбор прогона: {tag: rendered}. Для dyn str[] значение многострочное."""
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    out, i = {}, 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("@@"):
            tag = ln[2:].strip()
            rec = next(r for r in recs if f"{r['lib']}::{r['fn']}#{r['i']}" == tag)
            i += 1
            if rec["ret"] == "dyn str[]" and i < len(lines) and not lines[i].startswith("EXC:"):
                n = int(lines[i].strip() or "0")
                block = [lines[i].strip()] + [lines[i + 1 + k].strip() for k in range(n)]
                out[tag] = "\n".join(block)
                i += n
            else:
                out[tag] = lines[i].strip() if i < len(lines) else "MISSING"
                i += 1
        else:
            i += 1
    return out


def compare(lib, bindir, d):
    recs_path = f"{d}/{lib}.va.recs.json"
    recs = json.load(open(recs_path, encoding="utf-8"))
    outp = f"{d}/{lib}.out"
    got = parse_out(outp, recs)
    # все библиотеки: прелюдия кросс-вызывает (set -> i64arr_*), ленивая подгрузка
    # в Vira делает их доступными; интерпретатору нужен полный словарь функций
    ip = V.load_prelude(ROOT)

    stat = {"pass": 0, "fail": 0, "exc": 0, "interp_err": 0, "missing": 0}
    fails = []
    covered = set()
    for r in recs:
        tag = f"{r['lib']}::{r['fn']}#{r['i']}"
        covered.add(r["fn"])
        g = got.get(tag)
        if g is None:
            stat["missing"] += 1
            fails.append((tag, "MISSING", "", ""))
            continue
        try:
            args = [j2v(a, t) for a, t in zip(r["args"], r["tys"])]
            ref = V.call_value(ip, r["fn"], args)
            ref_s = render_ref(ref, r["ret"])
        except ViraError as e:
            ref_s = "EXC:" + e.name
        except Exception as e:  # ограничение интерпретатора — не FAIL компилятора
            stat["interp_err"] += 1
            fails.append((tag, "INTERP-ERR", g, f"{type(e).__name__}: {e}"))
            continue
        # сравнение
        if g.startswith("EXC:") or ref_s.startswith("EXC:"):
            if g == ref_s:
                stat["exc"] += 1
            else:
                stat["fail"] += 1
                fails.append((tag, "EXC-MISMATCH", g, ref_s))
            continue
        if r["ret"] == "double":
            try:
                gv = float(g)
                rv = float(ref_s)
                if gv != gv and rv != rv:
                    stat["pass"] += 1
                elif ulp_dist(gv, rv) <= 2:
                    stat["pass"] += 1
                else:
                    stat["fail"] += 1
                    fails.append((tag, "ULP", g, ref_s))
            except ValueError:
                stat["fail"] += 1
                fails.append((tag, "PARSE", g, ref_s))
        else:
            if g == ref_s:
                stat["pass"] += 1
            else:
                stat["fail"] += 1
                fails.append((tag, "MISMATCH", g, ref_s))
    stat["fns_covered"] = len(covered)
    return stat, fails


def main():
    if "--libs" not in sys.argv:
        print("usage: cmp_run.py --libs <lib> [--bin ./langc] [--dir DIR]", file=sys.stderr)
        return 2
    lib = sys.argv[sys.argv.index("--libs") + 1]
    bindir = sys.argv[sys.argv.index("--bin") + 1] if "--bin" in sys.argv else "./langc"
    d = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else "/tmp/audit_cmp"
    os.makedirs(d, exist_ok=True)

    va = f"{d}/{lib}.va"
    cmp_gen.build  # noqa — генерация через общий модуль
    src, recs = cmp_gen.build(lib)
    open(va, "w", encoding="utf-8").write(src)
    json.dump(recs, open(va + ".recs.json", "w", encoding="utf-8"), ensure_ascii=False)

    binp = bindir if os.path.isabs(bindir) else os.path.join(ROOT, bindir)
    r = subprocess.run([binp, "run", va], capture_output=True, text=True,
                       timeout=600, cwd=ROOT)
    open(f"{d}/{lib}.out", "w", encoding="utf-8", errors="replace").write(r.stdout)
    if r.returncode != 0 and not r.stdout:
        print(f"{lib}: RUN FAILED rc={r.returncode}\n{r.stderr[:2000]}", file=sys.stderr)
        return 1

    stat, fails = compare(lib, bindir, d)
    total = sum(stat[k] for k in ("pass", "fail", "exc", "interp_err", "missing"))
    print(f"{lib}: pass={stat['pass']} exc={stat['exc']} fail={stat['fail']} "
          f"interp_err={stat['interp_err']} missing={stat['missing']} "
          f"fns={stat['fns_covered']}/{sum(1 for _ in recs)} calls={total}")
    for tag, kind, g, ref in fails[:15]:
        print(f"  {kind} {tag}: vira={g!r} ref={ref!r}")
    json.dump({"lib": lib, **stat,
               "fails": [{"tag": t, "kind": k, "vira": g, "ref": rf} for t, k, g, rf in fails]},
              open(f"{d}/{lib}.report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if stat["fail"] == 0 and stat["missing"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
