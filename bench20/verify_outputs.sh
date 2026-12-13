#!/usr/bin/env bash
# bench20/verify_outputs.sh — сверка вывода всех аспектов до замеров (OD-2 D3).
# Собирает каждый аспект тремя компиляторами и сравнивает нормализованный вывод
# (пробелы схлопываются: print в Vira пишет хвостовой пробел — конвенция языка,
# та же, что в .expected-файлах test2). Несовпадение = стоп: аспект бракуется
# до замеров (см. ДОКУМЕНТАЦИЯ.md §11 — историческое расхождение >>/>>>).
#
# Использование: bench20/verify_outputs.sh [языки: v,c,r]
# Коды выхода: 0 — все совпали; 1 — есть несовпадения/ошибки сборки.
set -u
cd "$(dirname "$0")"

VIRA_LANG=${VIRA_LANG:-../lang}
CXX=${CXX:-g++}
CXXFLAGS=${CXXFLAGS:--O2}
RUSTC=${RUSTC:-rustc}
RUSTFLAGS=${RUSTFLAGS:--O}

fail=0
for d in [0-9][0-9]_* 2[0-2]_*; do
    [ -d "$d" ] || continue
    [ -f "$d/main.lang" ] || continue
    n="$d"
    bin_v="/tmp/bv_$n" bin_c="/tmp/bc_$n" bin_r="/tmp/br_$n"
    skip_v=0; skip_c=0; skip_r=0
    case "${1:-vcr}" in *v*) ;; *) skip_v=1;; esac
    case "${1:-vcr}" in *c*) ;; *) skip_c=1;; esac
    case "${1:-vcr}" in *r*) ;; *) skip_r=1;; esac

    if [ "$skip_v" = 0 ]; then
        "$VIRA_LANG" build "$d/main.lang" -o "$bin_v" >/dev/null 2>&1 || { echo "$n: VIRA_BUILD_FAIL"; fail=1; continue; }
    fi
    if [ "$skip_c" = 0 ]; then
        $CXX $CXXFLAGS -o "$bin_c" "$d/main.cpp" 2>/dev/null || { echo "$n: CPP_BUILD_FAIL"; fail=1; continue; }
    fi
    if [ "$skip_r" = 0 ]; then
        $RUSTC $RUSTFLAGS -o "$bin_r" "$d/main.rs" 2>/dev/null || { echo "$n: RUST_BUILD_FAIL"; fail=1; continue; }
    fi

    norm() { tr -s ' \t' ' ' | sed 's/ *$//'; }
    ref=""
    if [ "$skip_v" = 0 ]; then ref=$("$bin_v" | norm); fi
    if [ "$skip_c" = 0 ]; then
        c=$("$bin_c" | norm)
        if [ -n "$ref" ] && [ "$ref" != "$c" ]; then echo "$n: MISMATCH v=[$ref] c=[$c]"; fail=1; continue; fi
        ref=${ref:-$c}
    fi
    if [ "$skip_r" = 0 ]; then
        r=$("$bin_r" | norm)
        if [ -n "$ref" ] && [ "$ref" != "$r" ]; then echo "$n: MISMATCH v=[$ref] r=[$r]"; fail=1; continue; fi
    fi
    echo "$n: MATCH ($ref)"
done
if [ "$fail" = 0 ]; then echo "VERIFY_OK: all aspects match"; else echo "VERIFY_FAILED"; exit 1; fi
