#!/bin/bash
# stage/run.sh — 20-ступенчатое сравнение Vira vs C++
set -u
cd "$(dirname "$0")"

LANG_BIN="${LANG_BIN:-../lang}"
CXX="${CXX:-g++}"
CXXFLAGS="${CXXFLAGS:--O3 -march=native -flto}"
RUNS="${RUNS:-3}"
STAGES="${STAGES:-20}"

pass=0
fail=0
bad=""

printf '%-4s %10s %10s %8s %8s\n' "№" "Vira" "C++" "V/C++" "статус"
printf '%-4s %10s %10s %8s %8s\n' "----" "----------" "----------" "--------" "--------"

best_ms() {
    local bin="$1" inp="$2" best=999999999 t0 t1 dt
    for _ in $(seq "$RUNS"); do
        t0=$(date +%s%N)
        "$bin" < "$inp" >/dev/null 2>&1
        t1=$(date +%s%N)
        dt=$(( (t1 - t0) / 1000000 ))
        [ "$dt" -lt "$best" ] && best=$dt
    done
    echo "$best"
}

for i in $(seq 1 "$STAGES"); do
    n=$(printf '%02d' "$i")
    src="stage$n.lang"
    cs="stage$n.cpp"
    inp="stage$n.in"
    [ -f "$src" ] || continue

    if ! "$LANG_BIN" build "$src" --release -o "stage$n.v" >/dev/null 2>&1; then
        printf '%-4s %10s %10s %8s %8s\n' "$n" "-" "-" "-" "BUILD"
        fail=$((fail + 1)); bad="$bad $n"; continue
    fi
    if ! "$CXX" $CXXFLAGS "$cs" -o "stage$n.c" >/dev/null 2>&1; then
        printf '%-4s %10s %10s %8s %8s\n' "$n" "-" "-" "-" "BUILD"
        fail=$((fail + 1)); bad="$bad $n"; continue
    fi

    vo=$(./"stage$n.v" < "$inp" 2>/dev/null | tr -d "[:space:]")
    co=$(./"stage$n.c" < "$inp" 2>/dev/null | tr -d "[:space:]")

    v=$(best_ms "./stage$n.v" "$inp")
    c=$(best_ms "./stage$n.c" "$inp")
    ratio=$(awk -v v="$v" -v c="$c" 'BEGIN { if (c > 0) printf "%.2f", v / c; else print "n/a" }')

    if [ "$vo" = "$co" ]; then st="PASS"; pass=$((pass + 1)); else st="DIFF"; fail=$((fail + 1)); bad="$bad $n"; fi
    printf '%-4s %8s ms %8s ms %8s %8s\n' "$n" "$v" "$c" "$ratio" "$st"
done

echo
echo "Итого: PASS $pass, FAIL $fail (из $STAGES)"
[ "$fail" -ne 0 ] && { echo "Не прошли:$bad"; exit 1; }
exit 0