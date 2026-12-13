#!/usr/bin/env python3
"""Fuzz/dev harness: run every prelude function on edge inputs and store results.

Emits one Vira program that calls all selected functions, runs it with ./lang,
and produces a JSON oracle of results: {func: {input_desc: output_str}}.

Usage:
  python3 tools/audit/harness.py gen   [--libs a,b] [--out file.va]
  python3 tools/audit/harness.py run   [--libs a,b] [--json out.json]
"""
import os, sys, json, subprocess, random, itertools

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_libs import main as _pl  # noqa

manifest = open(os.path.join(ROOT, "runtime/prelude/manifest.txt")).read().split()

def load_libs():
    out = {}
    import parse_libs as P
    for lf in manifest:
        base = lf[:-5]
        out[base] = P.parse_file(os.path.join(ROOT, "runtime/prelude", lf))
    return out

I64_EDGE = [0, 1, -1, 2, -2, 3, 7, -7, 10, 100, -100,
            2**31, -(2**31), 2**62, -(2**62),
            2**63 - 1, -(2**63)]
I32_EDGE = [0, 1, -1, 2, -2, 7, -7, 100, -100, 2**31 - 1, -(2**31)]

def scalar_vals(ty, rng):
    if ty == "i64":
        v = list(I64_EDGE)
        v += [rng.randint(-10**6, 10**6) for _ in range(2)]
        return v
    if ty in ("i32", "i1", "i8", "i16"):
        v = list(I32_EDGE)
        v += [rng.randint(-10**5, 10**5) for _ in range(2)]
        return v
    if ty == "double":
        return [0.0, 1.0, -1.0, 0.5, -0.5, 2.0, 1e-6, 1e6, -3.25]
    if ty == "str":
        return ["", "a", "abc", "hello world", " ", "a,b,,c", "Привет", "0123", "<>"]
    return None

def arr_vals(elem, rng):
    if elem == "i64":
        base = [[], [0], [1], [1, 2, 3], [3, 2, 1], [1, 1, 1], [-1, 0, 1], [5, -3, 5]]
        base += [[rng.randint(-20, 20) for _ in range(rng.randint(0, 6))] for _ in range(3)]
        return base
    if elem == "i32":
        base = [[], [0], [1, 2, 3], [3, 2, 1], [1, 1, 1], [-1, 0, 1]]
        base += [[rng.randint(-20, 20) for _ in range(rng.randint(0, 6))] for _ in range(3)]
        return base
    if elem in ("str", "i8*"):
        return [[], ["a"], ["a", "b"], ["b", "a"], ["", "x"], ["x", "x"], ["Привет", "мир"]]
    return None

def lit_str(s):
    out = '"'
    for ch in s:
        b = ch.encode("utf-8")
        for ch2 in ch:
            pass
    # Vira strings are UTF-8 bytes; escape via \xNN through chr() is safer.
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'

def vira_literal(ty, val):
    if ty == "str":
        return lit_str(val)
    if ty == "double":
        s = repr(float(val))
        return s
    if ty.startswith("dyn"):
        elem = ty.replace("dyn", "").replace("[]", "").strip()
        if not val:
            return "[]"
        return "[" + ", ".join(vira_literal(elem, x) for x in val) + "]"
    return str(val)

def call_expr(ty, val, expr_ty):
    """Build a callable expression, using named temps for empty dyn arrays."""
    return vira_literal(ty, val)

def coherent_args(fname, tys, rng, call_i):
    """Build argument tuples. If fn takes (dyn i64[], ..., i64 n[, i64 r, i64 c])
    make the array length match the declared dimensions so we test logic, not OOB."""
    # dims: names r,c,n and matrix-like first arg
    n_p = len(tys)
    # choose small dims
    N = [0, 1, 2, 3][call_i % 4]
    R = [0, 1, 2, 3][call_i % 4]
    C = [0, 1, 2, 3][(call_i // 2) % 4]
    args = []
    # identify which params are dimensions
    # heuristics: param names come from signature; we do not have names here -> use types order
    all_i64 = all(t in ("i64",) for t in tys)
    # build matrices
    def mkmat(r_, c_):
        return [rng.randint(-9, 9) for _ in range(max(0, r_ * c_))]
    if n_p > 0 and tys[0].startswith("dyn i64"):
        rest = tys[1:]
        if rest and rest[0] == "i64" and len(rest) >= 2:
            # matrix: a, r, c, ...
            args.append(mkmat(R, C))
            args.append(R); args.append(C)
            rest2 = rest[2:]
            for t in rest2:
                if t == "i64": args.append(rng.randint(0, max(0, R - 1)) if R > 0 else 0)
                elif t.startswith("dyn i64"): args.append([rng.randint(-3, 3) for _ in range(C)])
                elif t.startswith("dyn str"): args.append(["a"])
                elif t == "str": args.append("x")
                else: args.append(0)
            return args
        elif rest and rest[0] == "i64":
            # flat vector + n (graph adjacency / square matrix)
            args.append(mkmat(N, N))
            args.append(N)
            rest2 = rest[1:]
            for t in rest2:
                if t == "i64": args.append(rng.randint(0, max(0, N - 1)) if N > 0 else 0)
                elif t.startswith("dyn"): args.append([])
                elif t == "str": args.append("x")
                else: args.append(0)
            return args
        else:
            elem = tys[0].replace("dyn", "").replace("[]", "").strip()
            args.append([rng.randint(-9, 9) for _ in range(N)] if elem == "i64" else (["a", "b"][:N] if elem != "i32" else [rng.randint(-3, 3) for _ in range(N)]))
            for t in tys[1:]:
                if t == "i64": args.append(rng.randint(-2, 3))
                elif t.startswith("dyn"):
                    el2 = t.replace("dyn", "").replace("[]", "").strip()
                    args.append([rng.randint(-3, 3) for _ in range(N)] if el2 != "str" else ["a", "b"])
                elif t == "str": args.append("ab")
                else: args.append(0)
            return args
    # plain scalars/strings (fallback): dyn-only signatures land here
    pools = []
    for t in tys:
        if t.startswith("dyn"):
            el = t.replace("dyn", "").replace("[]", "").strip()
            if el in ("str", "i8*"):
                pools.append([["x"], ["a", "b"], [], ["Привет"]])
            else:
                pools.append([[], [1], [3, 1, 2], [-1, 0, 1]])
        else:
            pools.append(scalar_vals(t, rng))
    return [pools[i][call_i % len(pools[i])] for i in range(n_p)]

def build(libs_sel, cases=1, seed=7):
    cases_n = 6
    rng = random.Random(seed)
    libs = load_libs()
    if libs_sel:
        libs = {k: v for k, v in libs.items() if k in libs_sel}
    lines = []
    records = []
    idx = 0
    for lib, fns in libs.items():
        for f in fns:
            params = f["params"]
            tys = [p[0] for p in params]
            if any(t not in ("i64","i32","i1","i8","i16","double","str") and not t.startswith("dyn") for t in tys):
                continue
            for i in range(cases_n):
                try:
                    argv = coherent_args(f["name"], tys, rng, i)
                except Exception:
                    continue
                args = []
                if argv is None:
                    continue
                for p_i, t in enumerate(tys):
                    if p_i >= len(argv): break
                    v = argv[p_i]
                    if t.startswith("dyn") and not isinstance(v, list):
                        v = [v] if t.startswith("dyn i64") or t.startswith("dyn i32") else [str(v)]
                    if isinstance(v, list):
                        var = f"e{idx}_{p_i}"
                        ek = t.replace("dyn", "").replace("[]", "").strip()
                        lines.append(f"    dyn {ek}[] {var} = {vira_literal('dyn '+ek+'[]', v) if v else '[]'}")
                        args.append(var)
                    else:
                        args.append(vira_literal(t, v))
                tag = f"{lib}::{f['name']}#{i}"
                idx += 1
                call = f"{f['name']}({', '.join(args)})"
                if f["ret"] in ("i64", "i32", "i1", "i8", "i16"):
                    call = f"str_from_i64({call})"
                lines.append(f'    print("@@{tag}")')
                lines.append("    try {")
                lines.append(f"        print({call})")
                lines.append("    } catch (str e) {")
                lines.append('        print("EXC:" + e)')
                lines.append("    }")
                records.append({"lib": lib, "fn": f["name"], "i": i, "args": argv, "tys": tys, "ret": f["ret"]})
    # Строгий импорт: подключаем ровно те библиотеки, что попали в выборку.
    imp = ["import %s;" % l for l in libs.keys()]
    src = imp + ["", "i32 main() {"] + lines + ["    return 0", "}", ""]
    return "\n".join(src), records

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "gen"
    sel = None
    if "--libs" in sys.argv:
        sel = set(sys.argv[sys.argv.index("--libs") + 1].split(","))
    src, recs = build(sel)
    if mode == "gen":
        out = "/tmp/audit_prog.va"
        if "--out" in sys.argv:
            out = sys.argv[sys.argv.index("--out") + 1]
        open(out, "w", encoding="utf-8").write(src)
        json.dump(recs, open(out + ".recs.json", "w"), ensure_ascii=False)
        print(f"{out}: {len(recs)} calls, {len(src.splitlines())} lines")
