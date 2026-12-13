#!/usr/bin/env python3
# bench20/summarize.py — сводка бенчмарк-пита OD-2 D3.
# Читает bench_<aspect>_<config>.json из каталога результатов (hyperfine
# --export-json), печатает markdown-таблицу медиан и отношений и пишет
# summary.csv / summary.txt рядом.
#
# Мемоизация: на уровне opt2 (теперь и на дефолте) компилятор мемоизирует
# чистые одноаргументные рекурсивные функции — 04_fib на vira_def/vira_fast
# меряет чтение кэша, а не рекурсию. Такие аспекты помечаются звёздочкой;
# для честного сравнения рекурсии рядом печатается геосреднее с подстановкой
# vira_debug (opt0) вместо мемоизированного def.
import csv
import glob
import json
import math
import os
import statistics
import sys

CONFIGS = ["vira_def", "vira_fast", "vira_debug", "cpp_o2", "rust_o"]
CFG_LABEL = {
    "vira_def": "Vira (def)",
    "vira_fast": "Vira --fast",
    "vira_debug": "Vira --debug",
    "cpp_o2": "C++ -O2",
    "rust_o": "Rust -O",
}
MEMOIZED = {"04_fib"}  # def/fast меряют кэш; рекурсия честно видна в --debug


def median_of(path):
    with open(path) as f:
        data = json.load(f)
    res = data["results"][0]
    if "median" in res and res["median"]:
        return float(res["median"])
    return statistics.median(res["times"])


def geomean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    table = {}
    for path in glob.glob(os.path.join(out_dir, "bench_*_*.json")):
        base = os.path.basename(path)[len("bench_"):-len(".json")]
        # имена аспектов содержат «_»: отделяем конфиг по известному суффиксу
        cfg = next((c for c in CONFIGS if base.endswith("_" + c)), None)
        if cfg is None:
            continue
        aspect = base[: -(len(cfg) + 1)]
        table.setdefault(aspect, {})[cfg] = median_of(path)

    aspects = sorted(table)
    missing = [(a, c) for a in aspects for c in CONFIGS if c not in table[a]]
    if missing:
        print(f"НЕПОЛНО: нет замеров {missing}", file=sys.stderr)
        sys.exit(1)

    header = "| Аспект | " + " | ".join(CFG_LABEL[c] for c in CONFIGS) + \
        " | Vira(def)/C++ × | Vira(def)/Rust × |"
    sep = "|---" * (len(CONFIGS) + 3) + "|"
    lines = [header, sep]
    rows_csv = []
    ratios_cpp, ratios_rust = [], []
    ratios_cpp_honest, ratios_rust_honest = [], []
    for a in aspects:
        m = table[a]
        star = "*" if a in MEMOIZED else ""
        r_cpp = m["vira_def"] / m["cpp_o2"]
        r_rust = m["vira_def"] / m["rust_o"]
        lines.append(
            f"| {a}{star} | " + " | ".join(f"{m[c]:.4f}" for c in CONFIGS) +
            f" | {r_cpp:.2f} | {r_rust:.2f} |"
        )
        rows_csv.append([a] + [m[c] for c in CONFIGS] + [r_cpp, r_rust, star])
        if a in MEMOIZED:
            # честное сравнение рекурсии: вместо мемоизированного def — debug
            r_cpp = m["vira_debug"] / m["cpp_o2"]
            r_rust = m["vira_debug"] / m["rust_o"]
        else:
            ratios_cpp.append(r_cpp)
            ratios_rust.append(r_rust)
        ratios_cpp_honest.append(r_cpp)
        ratios_rust_honest.append(r_rust)

    note = "\n".join(
        f"* {a} — мемоизация opt2: vira_def/vira_fast меряют кэш; "
        "рекурсия честно сравнивается по vira_debug." for a in sorted(MEMOIZED)
    )
    agg = (
        f"\nГеосреднее Vira(def)/C++ -O2: {geomean(ratios_cpp):.2f} × "
        f"(все аспекты), {geomean(ratios_cpp_honest):.2f} × "
        f"(рекурсия честно, через --debug)\n"
        f"Геосреднее Vira(def)/Rust -O: {geomean(ratios_rust):.2f} × "
        f"(все аспекты), {geomean(ratios_rust_honest):.2f} × "
        f"(рекурсия честно, через --debug)"
    )
    verdict_cpp = "ВЫПОЛНЕН" if geomean(ratios_cpp_honest) <= 1.0 else "НЕ выполнен"
    verdict_rust = "ВЫПОЛНЕН" if geomean(ratios_rust_honest) <= 1.0 else "НЕ выполнен"
    crit = (f"\nКритерий «медиана Vira(def) по набору не медленнее C++ -O2»: {verdict_cpp}\n"
            f"Критерий «медиана Vira(def) по набору не медленнее Rust -O»: {verdict_rust}\n")

    report = "\n".join(lines) + "\n\n" + note + agg + "\n" + crit
    print(report)

    with open(os.path.join(out_dir, "summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["aspect"] + [CFG_LABEL[c] for c in CONFIGS] +
                   ["x_def_cpp", "x_def_rust", "memoized"])
        w.writerows(rows_csv)
    with open(os.path.join(out_dir, "summary.txt"), "w") as f:
        f.write(report)


if __name__ == "__main__":
    main()
