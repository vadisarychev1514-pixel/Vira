#!/usr/bin/env python3
"""Генератор import-модулей std/ из библиотек прелюдии.

Источник правды — runtime/prelude/*.lang (лениво подмешиваются драйвером
в каждую программу как глобальные функции). Этот скрипт дополнительно
генерирует из тех же файлов отдельные модули std/<name>.va с обёрткой
`module <name> { pub ... }`, чтобы либу можно было подключить явно:

    import "std/frac.va";
    dyn i64[] f = frac.frac_make_i64(1, 2)

Имена модулей совпадают с именами файлов либ, кроме str -> strlib и
float -> floatlib (str/float — имена типов языка, модуль так не назвать).
Прелюдия при этом не меняется: глобальные функции и модульные — два
доступа к одной реализации, тесты на прелюдию продолжают работать.

Запуск: python3 tools/gen_std_modules.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRELUDE_DIR = os.path.join(ROOT, "runtime", "prelude")
STD_DIR = os.path.join(ROOT, "std")

# Имя файла либы прелюдии -> имя модуля (и файла std/<name>.va).
MODULE_NAMES = {
    "str": "strlib",
    "float": "floatlib",
}

# Сигнатура функции на верхнем уровне: колонка 0, тип(ы) + имя + '('.
SIG_RE = re.compile(r"^(?:dyn\s+)?[A-Za-z_][\w\[\]\*]*(?:\s+[A-Za-z_][\w\[\]\*]*)*\s+[A-Za-z_]\w*\s*\(")


def gen_module(lib_base):
    src_path = os.path.join(PRELUDE_DIR, lib_base + ".lang")
    with open(src_path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    mod = MODULE_NAMES.get(lib_base, lib_base)
    out = []
    out.append("# std/%s.va — модуль %s (import \"std/%s.va\"), сгенерирован из" % (mod, mod, mod))
    out.append("# runtime/prelude/%s.lang скриптом tools/gen_std_modules.py." % lib_base)
    out.append("# Не править вручную: правки вносить в прелюдию и перегенерировать.")
    deps = detect_deps(lines, lib_base)
    if deps:
        out.append("")
        for d in deps:
            out.append("import %s;" % d)
    out.append("")
    out.append("module %s {" % mod)
    nfn = 0
    for ln in lines:
        if ln.startswith("#@@fn"):
            continue
        if ln and not ln[0].isspace() and ln[0] != "#" and ln != "}" and SIG_RE.match(ln):
            out.append("    pub " + ln)
            nfn += 1
        else:
            # Тело не переформатируем: байт-в-байт как в прелюдии
            # (безопасно для многострочных строковых литералов).
            out.append(ln)
    out.append("}")
    out.append("")
    return mod, "\n".join(out), nfn


def _all_prelude_names():
    names = {}
    man = open(os.path.join(PRELUDE_DIR, "manifest.txt"), encoding="utf-8").read().split()
    for lf in man:
        base = lf[:-5] if lf.endswith(".lang") else lf
        for ln in open(os.path.join(PRELUDE_DIR, lf), encoding="utf-8"):
            if ln.startswith("#@@fn "):
                names[ln[6:].split()[0]] = base
    return names, [lf[:-5] for lf in man]

def detect_deps(lines, self_base):
    all_names, order = _all_prelude_names()
    text = "\n".join(lines)
    deps = set()
    for tok in re.findall(r"[A-Za-z_]\w*", text):
        lib = all_names.get(tok)
        if lib and lib != self_base:
            deps.add(lib)
    return sorted(deps, key=lambda x: order.index(x) if x in order else 999)


def main():
    with open(os.path.join(PRELUDE_DIR, "manifest.txt"), encoding="utf-8") as f:
        libs = [ln.strip() for ln in f.read().split("\n") if ln.strip()]
    total = 0
    for lf in libs:
        lib_base = lf[:-5] if lf.endswith(".lang") else lf
        mod, text, nfn = gen_module(lib_base)
        dst = os.path.join(STD_DIR, mod + ".va")
        with open(dst, "w", encoding="utf-8") as f:
            f.write(text)
        total += nfn
        print("%-28s -> std/%s.va (%d функций)" % (lf, mod, nfn))
    print("Итого: %d модулей, %d функций" % (len(libs), total))


if __name__ == "__main__":
    sys.exit(main())
