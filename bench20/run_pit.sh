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
# Протокол (спека OD-2 D3): hyperfine, --warmup 3, --min-runs 30 (аспекты
# дольше 10 с — 3), медиана, пин ядер taskset. Результаты — в
# results_<дата>/ (legacy results_stable.json не перезаписывается).
#
# Использование: bench20/run_pit.sh [список аспектов, напр. "04_fib 09_matmul"]
set -eu
cd "$(dirname "$0")/.."

LANGC=./langc
CXX=g++
RUSTC=rustc
CORES=${CORES:-2,3}
WARMUP=3
RUNS=30
RUNS_SLOW=3
SLOW="18_strstr"          # аспект >10 c на opt0: 3 прогона вместо 30
DATE=$(date +%F)
OUT="bench20/results_$DATE"
BINS="$OUT/bins"
mkdir -p "$BINS"

ASPECTS="$*"
if [ -z "$ASPECTS" ]; then
    ASPECTS=$(ls -d bench20/[0-9][0-9]_* | sed 's|bench20/||')
fi

echo "== Сборка конфигураций =="
for n in $ASPECTS; do
    d="bench20/$n"
    echo "--- $n"
    $LANGC build "$d/main.lang" -o "$BINS/${n}_vira_def"      >/dev/null
    $LANGC build "$d/main.lang" --fast  -o "$BINS/${n}_vira_fast"  >/dev/null
    $LANGC build "$d/main.lang" --debug -o "$BINS/${n}_vira_debug" >/dev/null
    $CXX -O2 -o "$BINS/${n}_cpp_o2" "$d/main.cpp"
    $RUSTC -O  -o "$BINS/${n}_rust_o" "$d/main.rs"
done

echo "== Сверка вывода перед замерами =="
# нормализация: пробелы схлопываются (print в Vira пишет хвостовой пробел)
norm() { tr -s ' \t' ' ' | sed 's/ *$//'; }
for n in $ASPECTS; do
    ref=$("$BINS/${n}_vira_def" | norm)
    for cfg in vira_fast vira_debug cpp_o2 rust_o; do
        out=$("$BINS/${n}_$cfg" | norm)
        if [ "$ref" != "$out" ]; then
            echo "ВЕРДикт: $n/$cfg MISMATCH — пит останавливается"; exit 1
        fi
    done
    echo "$n: MATCH ($ref)"
done

echo "== Замеры hyperfine (ядра $CORES) =="
mkdir -p "$OUT"
meta="$OUT/meta.txt"
{
    echo "date: $(date -Is)"
    echo "host: $(uname -n) $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | sed 's/^ *//')"
    echo "cores_pinned: $CORES"
    echo "warmup: $WARMUP  min_runs: $RUNS (slow: $RUNS_SLOW for $SLOW)"
    echo "toolchains: $($LANGC --version) | $($CXX --version | head -1) | $($RUSTC --version) | hyperfine $(hyperfine --version)"
    echo "aspects: $ASPECTS"
} > "$meta"

for n in $ASPECTS; do
    for cfg in vira_def vira_fast vira_debug cpp_o2 rust_o; do
        case " $SLOW " in *" $n "*) r=$RUNS_SLOW;; *) r=$RUNS;; esac
        echo "--- $n / $cfg (min-runs $r)"
        hyperfine --warmup "$WARMUP" --min-runs "$r" -N --style basic \
            --export-json "$OUT/bench_${n}_${cfg}.json" \
            "taskset -c $CORES '$BINS/${n}_$cfg'" >/dev/null
    done
done

echo "== Сводка =="
python3 bench20/summarize.py "$OUT"
echo "Готово: $OUT"
