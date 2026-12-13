#!/usr/bin/env python3
"""Parse runtime/prelude/*.lang into {lib: [ {name, ret, params:[(ty,name)]} ]}."""
import os, re, json, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRE = os.path.join(ROOT, "runtime", "prelude")

SIG = re.compile(r'^((?:dyn\s+)?\w+(?:\[\])?)\s+(\w+)\s*\((.*)\)\s*\{?\s*$')

def parse_params(s):
    if s.strip() == "":
        return []
    out = []
    depth = 0
    cur = ""
    for ch in s:
        if ch in "[]":
            depth += 1 if ch == "[" else -1
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    res = []
    for p in out:
        m = re.match(r'^((?:dyn\s+)?\w+(?:\[\])?)\s+(\w+)$', p)
        if m:
            res.append((m.group(1), m.group(2)))
        else:
            res.append((p, "?"))
    return res

def canon_ret(ret):
    # канонизация dyn-возвратов: 'dyni64[]' -> 'dyn i64[]'
    # (слепое удаление пробелов склеивало слово с элементом)
    dm = re.match(r'^dyn(\w+)\[\]$', ret)
    if dm:
        return f"dyn {dm.group(1)}[]"
    return ret

def parse_file(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    fns = []
    cur = None
    for ln in lines:
        if ln.startswith("#@@fn "):
            cur = ln[6:].strip()
            continue
        if cur and ln and not ln[0].isspace() and ln[0] != "#" and "(" in ln:
            m = SIG.match(ln.rstrip())
            if m:
                ret = canon_ret(m.group(1).replace(" ", ""))
                nm = m.group(2)
                params = parse_params(m.group(3))
                fns.append({"name": nm, "ret": ret, "params": params,
                            "sig": ln.rstrip().rstrip("{").rstrip()})
            cur = None
    return fns

def main():
    libs = {}
    man = open(os.path.join(PRE, "manifest.txt"), encoding="utf-8").read().split()
    for lf in man:
        base = lf[:-5] if lf.endswith(".lang") else lf
        libs[base] = parse_file(os.path.join(PRE, lf))
    print(json.dumps(libs, ensure_ascii=False))

if __name__ == "__main__":
    main()
