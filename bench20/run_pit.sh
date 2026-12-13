#!/usr/bin/env bash
# bench20/run_pit.sh — бенчмарк-пит OD-2 D3 (Vira vs C++ vs Rust).
#
# Конфигурации:
#   vira_def   — ./langc build (дефолт после OD-2 D3: оптимизирующий пайплайн)
#   vira_fast  — ./langc build --fast
#   vira_debug — ./langc build --debug (прежнее opt0-поведение)
#   cpp_o2     — g++ -O2
#   rust_o     — rustc -O
#
# Протокол (спека OD-2 D3 + корректировка владельца от 2026-12-13):
#   1) пробный замер каждой решающей конфигурации (vira_def, cpp_o2, rust_o):
#      3 прогона, прогрев 1;
#   2) классификация аспекта: если ОБА критериальных отношения (vira_def/cpp_o2
#      и vira_def/rust_o) расходятся больше чем в ~2 раза в любую сторону —
#      аспект «явный», финальные прогоны 12; иначе (есть близкая пара, ≤25%,
#      либо средняя зона) — полные 30 с прогревом 3: критерий решается на
#      близких парах, там статистику не ужимать;
#   3) конфигурация с пробной медианой > 10 с — 3 прогона (правило спеки
#      для тяжёлых прогонов, напр. vira_debug у 18_strstr);
#   4) замеры строго последовательные, пин ядер taskset; готовые JSON
#      (полный валидный bench_<aspect>_<cfg>.json) не перезамеряются —
#      можно докатывать матрицу частями.
# Результаты — в results_<дата>/ (legacy results_stable.json не перезаписывается).
#
# Использование: bench20/run_pit.sh [список аспектов, напр. "04_fib 09_matmul"]
set -eu
cd "$(dirname "$0")/.."

LANGC=./langc
CXX=g++
RUSTC=rustc
CORES=${CORES:-2,3}
WARMUP=3
RUNS_FULL=30
RUNS_SHORT=12
RUNS_PROBE=3
RUNS_HEAVY=3
HEAVY_S=10              # пробная медиана больше этого — тяжёлый прогон
DATE=$(date +%F)
OUT="bench20/results_$DATE"
BINS="$OUT/bins"
mkdir -p "$BINS"

med_of() { python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["results"][0]["median"])' "$1"; }
json_ok() { python3 -c 'import json,sys
try:
    d=json.load(open(sys.argv[1])); d["results"][0]["median"]
except Exception:
    sys.exit(1)' "$1" >/dev/null 2>&1; }

ASPECTS="$*"
if [ -z "$ASPECTS" ]; then
    ASPECTS=$(ls -d bench20/[0-9][0-9]_* | sed 's|bench20/||')
fi

echo "== Сборка конфигураций (существующие бинари не пересобираются) =="
for n in $ASPECTS; do
    d="bench20/$n"
    echo "--- $n"
    [ -x "$BINS/${n}_vira_def" ]  || $LANGC build "$d/main.lang" -o "$BINS/${n}_vira_def"      >/dev/null
    [ -x "$BINS/${n}_vira_fast" ] || $LANGC build "$d/main.lang" --fast  -o "$BINS/${n}_vira_fast"  >/dev/null
    [ -x "$BINS/${n}_vira_debug" ]|| $LANGC build "$d/main.lang" --debug -o "$BINS/${n}_vira_debug" >/dev/null
    [ -x "$BINS/${n}_cpp_o2" ]    || $CXX -O2 -o "$BINS/${n}_cpp_o2" "$d/main.cpp"
    [ -x "$BINS/${n}_rust_o" ]    || $RUSTC -O  -o "$BINS/${n}_rust_o" "$d/main.rs"
done

echo "== Сверка вывода перед замерами =="
# нормализация: пробелы схлопываются (print в Vira пишет хвостовой пробел)
norm() { tr -s ' \t' ' ' | sed 's/ *$//'; }
for n in $ASPECTS; do
    ref=$("$BINS/${n}_vira_def" | norm)
    for cfg in vira_fast vira_debug cpp_o2 rust_o; do
        out=$("$BINS/${n}_$cfg" | norm)
        if [ "$ref" != "$out" ]; then
            echo "ВЕРДИКТ: $n/$cfg MISMATCH — пит останавливается"; exit 1
        fi
    done
    echo "$n: MATCH ($ref)"
done

echo "== Замеры hyperfine (ядра $CORES, последовательно) =="
mkdir -p "$OUT"
meta="$OUT/meta.txt"
{
    echo "date: $(date -Is)"
    echo "host: $(uname -n) $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | sed 's/^ *//')"
    echo "cores_pinned: $CORES"
    echo "protocol: adaptive (owner directive 2026-12-13)"
    echo "  probe: $RUNS_PROBE runs, warmup 1 (vira_def, cpp_o2, rust_o)"
    echo "  clear aspect (both criterion ratios diverge >2x): $RUNS_SHORT runs, warmup 1"
    echo "  otherwise (close pair <=25% or middle zone): $RUNS_FULL runs, warmup $WARMUP"
    echo "  probe median > ${HEAVY_S}s: $RUNS_HEAVY runs for that config"
    echo "toolchains: $($LANGC --version) | $($CXX --version | head -1) | $($RUSTC --version) | hyperfine $(hyperfine --version)"
    echo "aspects: $ASPECTS"
} > "$meta"

measure() { # aspect cfg runs warmup
    local n="$1" cfg="$2" r="$3" w="$4"
    local j="$OUT/bench_${n}_${cfg}.json"
    echo "--- $n / $cfg (min-runs $r, warmup $w)"
    hyperfine --warmup "$w" --min-runs "$r" -N --style basic \
        --export-json "$j" \
        "taskset -c $CORES '$BINS/${n}_$cfg'" >/dev/null
}

for n in $ASPECTS; do
    # проба: решающие конфигурации, 3 прогона; пустой/битый/недостающий — перезапуск тройки
    p_def="$OUT/probe_${n}_vira_def.json"; p_cpp="$OUT/probe_${n}_cpp_o2.json"; p_rust="$OUT/probe_${n}_rust_o.json"
    if ! json_ok "$p_def" || ! json_ok "$p_cpp" || ! json_ok "$p_rust"; then
        echo "--- $n / probe ($RUNS_PROBE runs)"
        hyperfine --warmup 1 --min-runs "$RUNS_PROBE" -N --style basic \
            --export-json "$p_def"  "taskset -c $CORES '$BINS/${n}_vira_def'" >/dev/null
        hyperfine --warmup 1 --min-runs "$RUNS_PROBE" -N --style basic \
            --export-json "$p_cpp"  "taskset -c $CORES '$BINS/${n}_cpp_o2'"  >/dev/null
        hyperfine --warmup 1 --min-runs "$RUNS_PROBE" -N --style basic \
            --export-json "$p_rust" "taskset -c $CORES '$BINS/${n}_rust_o'"  >/dev/null
    fi
    m_def=$(med_of "$p_def"); m_cpp=$(med_of "$p_cpp"); m_rust=$(med_of "$p_rust")
    clear=$(python3 -c "
r_cpp=$m_def/$m_cpp; r_rust=$m_def/$m_rust
print(1 if max(r_cpp,1/r_cpp)>2 and max(r_rust,1/r_rust)>2 else 0)")
    if [ "$clear" = "1" ]; then base_runs=$RUNS_SHORT; base_w=1; else base_runs=$RUNS_FULL; base_w=$WARMUP; fi
    echo "--- $n: probe def=${m_def}s cpp=${m_cpp}s rust=${m_rust}s -> runs=$base_runs"
    for cfg in vira_def vira_fast vira_debug cpp_o2 rust_o; do
        j="$OUT/bench_${n}_${cfg}.json"
        if json_ok "$j"; then echo "--- $n / $cfg: готово, пропускаю"; continue; fi
        r=$base_runs; w=$base_w
        # тяжёлые прогоны: пробная медиана конфигурации > HEAVY_S (пустая/битая проба — перезапуск)
        pj="$OUT/probe_${n}_${cfg}.json"
        if ! json_ok "$pj"; then
            hyperfine --warmup 1 --min-runs "$RUNS_PROBE" -N --style basic \
                --export-json "$pj" "taskset -c $CORES '$BINS/${n}_$cfg'" >/dev/null
        fi
        pm=$(med_of "$pj")
        heavy=$(python3 -c "print(1 if $pm > $HEAVY_S else 0)")
        if [ "$heavy" = "1" ]; then r=$RUNS_HEAVY; w=1; fi
        measure "$n" "$cfg" "$r" "$w"
    done
done

echo "== Сводка =="
python3 bench20/summarize.py "$OUT"
echo "Готово: $OUT"
