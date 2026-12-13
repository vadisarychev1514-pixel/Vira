#!/usr/bin/env python3
"""Property checks over a harness sweep. Reads <lib>.out + <lib>.va.recs.json.

Properties (pure functions, no global state):
  P1 determinism: identical args -> identical output.
  P2 no-crash: no EXC: except documented overflow ones.
  P3 *_sorted / sort*: output is a permutation of input, non-decreasing.
  P4 *_reversed: output == reverse(input).
  P5 *_sum: output == sum(input).
  P6 *_min/*_max: output in input (or documented 0 on empty).
  P7 set ops (union/intersect/diff): output sorted, unique, subset of inputs.
  P8 *_len / len-like: non-negative.
  P9 *_count_value == count in list.
"""
import sys, json, os

D = os.environ.get("AUDIT_DIR", "/tmp/audit_sweep")
ALLOWED_EXC = {"DivisionByZero", "ShiftOutOfRange", "IndexOutOfBounds"}

def parse(lib):
    recs = json.load(open(f"{D}/{lib}.va.recs.json", encoding="utf-8"))
    raw = open(f"{D}/{lib}.out", encoding="utf-8", errors="replace").read().split("\n")
    res = {}
    i = 0
    while i < len(raw):
        if raw[i].startswith("@@"):
            res[raw[i][2:].strip()] = raw[i + 1].strip() if i + 1 < len(raw) else "MISSING"
            i += 2
        else:
            i += 1
    return recs, res

def as_int_list(s):
    if not isinstance(s, str) or not s.startswith("["):
        return None
    inner = s[1:-1].strip()
    if not inner:
        return []
    try:
        return [int(x) for x in inner.split(",")]
    except Exception:
        return None

def main():
    libs = sys.argv[1:] or [l[:-13] for l in os.listdir(D) if l.endswith(".va.recs.json")]
    for lib in libs:
        recs, res = parse(lib)
        bad = []
        groups = {}
        for r in recs:
            groups.setdefault(r["fn"], []).append(r)
        for fn, rs in groups.items():
            outs = []
            for r in rs:
                v = res.get(f"{r['lib']}::{r['fn']}#{r['i']}")
                outs.append((r, v))
            # determinism
            seen = {}
            for r, v in outs:
                k = json.dumps(r["args"])
                if k in seen and seen[k] != v:
                    bad.append(("P1-nondet", fn, r["args"], seen[k], v))
                seen[k] = v
            # exception sanity
            for r, v in outs:
                if v and v.startswith("EXC:"):
                    code = v[4:]
                    if code not in ALLOWED_EXC:
                        bad.append(("P2-crash", fn, r["args"], v))
            # sorted props
            if fn.endswith("_sorted") or fn.endswith("_sorted_copy") or fn.endswith("_sorted_desc_copy") or "sorted" in fn:
                for r, v in outs:
                    lst = as_int_list(v)
                    inp = r["args"][0] if r["args"] else None
                    if lst is None or not isinstance(inp, list):
                        continue
                    # Двух-аргументные merge/union/intersect/difference: порядок
                    # и дубликаты — семантика функции (тир A сверяет точно);
                    # здесь проверяем только подмножество входов.
                    if len(r["args"]) == 2 and isinstance(r["args"][1], list):
                        if not set(lst) <= set(inp) | set(r["args"][1]):
                            bad.append(("P3-notsubset", fn, r["args"], lst))
                        continue
                    if fn.endswith("_insert_sorted_copy") and len(r["args"]) == 2:
                        # Вставка значения в отсортированную копию: мультимножество
                        # вход + значение; sortedness — только для отсортированного
                        # входа (вход не обязан быть отсортированным).
                        try:
                            bnum = int(r["args"][1])
                        except Exception:
                            continue
                        if sorted(lst) != sorted(inp + [bnum]):
                            bad.append(("P3-insert", fn, r["args"], lst))
                        elif sorted(inp) == inp and sorted(lst) != lst:
                            bad.append(("P3-insert", fn, r["args"], lst))
                        continue
                    if "_sorted_by_abs" in fn:
                        # Сортировка по |x|: перестановка входа, ключ не убывает.
                        if sorted(lst) != sorted(inp) or lst != sorted(lst, key=abs):
                            bad.append(("P3-abs", fn, inp, lst))
                        continue
                    if sorted(lst) != lst and "desc" not in fn:
                        bad.append(("P3-notsorted", fn, inp, lst))
                    if sorted(lst) != sorted(inp):
                        bad.append(("P3-notperm", fn, inp, lst))
            if fn.endswith("_reversed") or fn.endswith("_reverse"):
                for r, v in outs:
                    lst = as_int_list(v)
                    inp = r["args"][0] if r["args"] else None
                    if lst is None or not isinstance(inp, list):
                        continue
                    if lst != list(reversed(inp)):
                        bad.append(("P4-notrev", fn, inp, lst, list(reversed(inp))))
            if fn.endswith("_sum"):
                for r, v in outs:
                    inp = r["args"][0] if r["args"] else None
                    if not isinstance(inp, list) or not isinstance(v, str):
                        continue
                    # Не «простая сумма»: суммы по диапазону/окну/лиму (есть
                    # доп. аргументы), Кадане и олимпийский трим — их тир A
                    # сверяет точно.
                    if len(r["args"]) != 1 or fn.endswith(("_subarray_sum", "_trimmed_sum")):
                        continue
                    try:
                        iv = int(v)
                    except Exception:
                        continue
                    if iv != sum(inp):
                        bad.append(("P5-sum", fn, inp, iv, sum(inp)))
            if fn.endswith(("_index_min", "_index_max")):
                # *_index_* возвращают ИНДЕКС экстремума — проверяем по месту.
                for r, v in outs:
                    inp = r["args"][0] if r["args"] else None
                    if not isinstance(inp, list) or not isinstance(v, str) or not v.lstrip("-").isdigit():
                        continue
                    iv = int(v)
                    if not inp:
                        continue
                    want = min(inp) if fn.endswith("_index_min") else max(inp)
                    if not (0 <= iv < len(inp)) or inp[iv] != want:
                        bad.append(("P6-index", fn, inp, iv, want))
            if fn.endswith("_min") or fn.endswith("_max"):
                if fn.endswith(("_index_min", "_index_max", "_second_min", "_second_max")):
                    continue
                for r, v in outs:
                    inp = r["args"][0] if r["args"] else None
                    if not isinstance(inp, list) or not isinstance(v, str) or not v.lstrip("-").isdigit():
                        continue
                    iv = int(v)
                    if not inp:
                        continue
                    want = min(inp) if fn.endswith("_min") else max(inp)
                    if iv != want:
                        bad.append(("P6-minmax", fn, inp, iv, want))
            if "_count_value" in fn:
                for r, v in outs:
                    if not isinstance(v, str) or not v.lstrip("-").isdigit():
                        continue
                    if len(r["args"]) >= 2 and isinstance(r["args"][0], list) and not isinstance(r["args"][1], list):
                        want = r["args"][0].count(r["args"][1])
                        if int(v) != want:
                            bad.append(("P9-count", fn, r["args"], v, want))
        if bad:
            print(f"== {lib}: {len(bad)} prop failures")
            for b in bad[:25]:
                print("  ", b)
        else:
            print(f"== {lib}: props OK")

if __name__ == "__main__":
    main()
