#!/usr/bin/env python3
"""Автоматически добавляет import-строки в .lang/.va файлы, которые используют
функции прелюдии без объявления библиотеки. Строгий импорт по умолчанию.

Usage: python3 tools/audit/add_imports.py file1 [file2 ...] [--dry-run]
Библиотеки сопоставляются по префиксу имён (i64arr_, strarr_, mat_, graph_,
frac_, icplx_, polynomial_, prob_, stats_, utf8_, bytes_, iset_, pt_/seg_/tri_/
poly_/rect_/circle_/grid_ -> geom, date_/time_/days_/civil_/weekday_/ordinal_/
easter_ -> date, str_ -> str, f_ -> float, set_ -> set, иначе scalar).
"""
import sys, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRE = os.path.join(ROOT, "runtime", "prelude")

LIB_RULES = [
    ("arr_i64", re.compile(r"^i64arr_")),
    ("arr_i32", re.compile(r"^i32arr_")),
    ("strarr", re.compile(r"^strarr_")),
    ("mat", re.compile(r"^mat_")),
    ("graph", re.compile(r"^graph_")),
    ("frac", re.compile(r"^frac_")),
    ("icplx", re.compile(r"^icplx_")),
    ("polynomial", re.compile(r"^polynomial_")),
    ("prob", re.compile(r"^prob_")),
    ("stats", re.compile(r"^stats_")),
    ("utf8", re.compile(r"^utf8_")),
    ("bytes", re.compile(r"^bytes_")),
    ("iset", re.compile(r"^iset_")),
    ("geom", re.compile(r"^(pt_|seg_|tri_|poly_|rect_|circle_|grid_)")),
    ("date", re.compile(r"^(date_|time_|days_|civil_|weekday_|ordinal_|easter_)")),
    ("str", re.compile(r"^str_")),
    ("float", re.compile(r"^f_")),
    ("set", re.compile(r"^set_")),
]

def load_names():
    names = {}
    for lf in open(os.path.join(PRE, "manifest.txt")).read().split():
        base = lf[:-5]
        for ln in open(os.path.join(PRE, lf), encoding="utf-8"):
            if ln.startswith("#@@fn "):
                names[ln[6:].split()[0]] = base
    return names

def lib_of(name, names):
    if name in names:
        return names[name]
    for lib, rx in LIB_RULES:
        if rx.match(name):
            return lib
    return "scalar"

BUILTINS = set("""print read typeof mall reall clear len push pop resize min max abs swap sqrt floor ceil round fabs sin cos tan log exp pow str_to_i str_to_f str_sub str_at str_split str_join str_trim str_find str_replace str_to_upper str_to_lower strbuf_new strbuf_append strbuf_str rand srand time exit sort sizeof nameof get_fields map_new map_set map_get map_has dict_new dict_set dict_get dict_has list_new pq_new pq_push pq_pop pq_top pq_len isqrt factorial sign popcount clz ctz byteswap gcd lcm ipow pmod rotl rotr clamp asin acos atan trunc fract log10 log2 exp2 sinh cosh tanh deg2rad rad2deg hypot atan2 minf maxf signf clampf lerp absf powf min3 max3 str_repeat str_reverse str_count str_starts_with str_ends_with str_pad_left str_pad_right str_capitalize str_swapcase str_is_digit str_is_alpha str_is_alnum chr ord str_hex str_bin str_oct basename dirname str_replace_all arr_sum arr_max arr_min arr_contains arr_index_of arr_count arr_reverse arr_fill arr_binsearch arr_unique arr_rotate arr_concat arr_clone arr_slice arr_join arr_parse strarr_contains strarr_index_of""".split())

def strip_code(text):
    # Удаляем строки и комментарии, чтобы не ловить имена из текста.
    out = []
    i = 0; n = len(text); in_str = False; in_triple = False
    while i < n:
        c = text[i]
        if in_triple:
            if text.startswith('"""', i) or text.startswith("'''", i):
                in_triple = False; i += 3; continue
            i += 1; continue
        if text.startswith('"""', i) or text.startswith("'''", i):
            in_triple = True; i += 3; continue
        if in_str:
            if c == "\\": i += 2; continue
            if c == '"':
                in_str = False
            i += 1; continue
        if c == '"':
            in_str = True; i += 1; continue
        if c == "#":
            while i < n and text[i] != "\n": i += 1
            continue
        out.append(c); i += 1
    return "".join(out)

def main():
    dry = "--dry-run" in sys.argv
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = load_names()
    for f in files:
        src = open(f, encoding="utf-8").read()
        code = strip_code(src)
        # Уже импортированные библиотеки
        imported = set()
        for m in re.finditer(r'(?:lazy\s+)?import\s+"?std/(\w+)\.va"?\s*;?|(?:lazy\s+)?import\s+(\w+)\s*;', src):
            nm = m.group(1) or m.group(2)
            if nm:
                nm = {"strlib": "str", "floatlib": "float"}.get(nm, nm)
                imported.add(nm)
        used = set()
        for tok in re.findall(r'[A-Za-z_]\w*', code):
            if tok in BUILTINS:
                continue
            if tok in names:
                used.add(names[tok])
        need = sorted(used - imported)
        # Не добавлять, если файл сам объявляет эти функции (compiler/prelude)
        defined = set(re.findall(r'(?m)^[A-Za-z_][\w\[\]\s\*]*\s+([A-Za-z_]\w*)\s*\(', code))
        if defined and any(n in names for n in defined):
            need = [l for l in need if l not in set(names.get(n) for n in defined)]
        if not need:
            print(f"{f}: ok ({len(imported)} imports)")
            continue
        lines = "".join(f"import {l};\n" for l in need)
        print(f"{f}: +{', '.join(need)}")
        if dry:
            continue
        # Вставляем после последней строки с комментариями/в начале, перед первым кодом
        L = src.split("\n")
        ins = 0
        # после отступного блока комментариев в начале файла
        for i, ln in enumerate(L):
            if ln.startswith("#") or ln.strip() == "":
                ins = i + 1
            else:
                break
        L[ins:ins] = lines.rstrip("\n").split("\n")
        open(f, "w", encoding="utf-8").write("\n".join(L))

if __name__ == "__main__":
    main()
