#!/bin/bash
# bench/run.sh — Vira (--release) vs C++ (-O3 -march=native -flto)
set -u
cd "$(dirname "$0")"

LANG_BIN="${LANG_BIN:-../lang}"
CXX="${CXX:-g++}"
CXXFLAGS="${CXXFLAGS:--O3 -march=native -flto}"
RUNS="${RUNS:-3}"

BENCH="int_sum ack list_push matmul"

input_for() {
    case "$1" in
        int_sum)   echo 40000000 ;;
        ack)       echo "3 10" ;;
        list_push) echo 1000000 ;;
        matmul)    echo 7 ;;
    esac
}

build_all() {
    for b in $BENCH; do
        printf '  build %-10s ' "$b"
        if [ ! -x "$b.v" ] || [ "$b.lang" -nt "$b.v" ]; then
            "$LANG_BIN" build "$b.lang" --release -o "$b.v" >/dev/null 2>&1 || { echo "FAIL"; return 1; }
        fi
        echo "vira ok"
        printf '  build %-10s ' "$b"
        if [ ! -x "$b.c" ] || [ "$b.cpp" -nt "$b.c" ]; then
            "$CXX" $CXXFLAGS "$b.cpp" -o "$b.c" || { echo "FAIL"; return 1; }
        fi
        echo "c++  ok"
    done
}

# лучшее время из RUNS прогонов, мс
best_ms() {
    local bin="$1" inp="$2" best=999999999 t0 t1 dt
    for _ in $(seq "$RUNS"); do
        t0=$(date +%s%N)
        echo "$inp" | "$bin" >/dev/null
        t1=$(date +%s%N)
        dt=$(( (t1 - t0) / 1000000 ))
        [ "$dt" -lt "$best" ] && best=$dt
    done
    echo "$best"
}

echo "=== сборка ==="
build_all || exit 1

echo
echo "=== результаты (лучшее из $RUNS, мс) ==="
printf '%-12s %12s %12s %10s\n' "бенчмарк" "Vira" "C++" "Vira/C++"
printf '%-12s %12s %12s %10s\n' "------------" "------------" "------------" "----------"
for b in $BENCH; do
    inp=$(input_for "$b")
    v=$(best_ms "./$b.v" "$inp")
    c=$(best_ms "./$b.c" "$inp")
    ratio=$(awk -v v="$v" -v c="$c" 'BEGIN { if (c > 0) printf "%.2fx", v / c; else print "n/a" }')
    printf '%-12s %10s ms %10s ms %10s\n' "$b" "$v" "$c" "$ratio"
done