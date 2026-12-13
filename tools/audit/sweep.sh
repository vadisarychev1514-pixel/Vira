#!/bin/sh
# Per-library sweep: маленькие программы компилируются быстро.
# Usage: tools/audit/sweep.sh [lib1,lib2,...]
#   без аргумента — все 19 библиотек, СТРОГО последовательно (параллельные
#   прогоны конкурируют за память и замедляют друг друга в 3-5 раз).
# Идемпотентно: каждый запуск перезаписывает /tmp/audit_sweep/<lib>.{va,out,recs.json}.
# Код возврата 0, если во всех библиотеках 0 исключений (EXC:).
set -u
LIBS="${1:-}"
D=/tmp/audit_sweep
mkdir -p "$D"
BIN="$PWD/lang"
if [ ! -x "$BIN" ]; then echo "нет $BIN — собери: bash selfbuild.sh" >&2; exit 2; fi

ALL="arr_i64 arr_i32 strarr mat graph frac icplx polynomial prob stats utf8 bytes iset geom date str float set scalar"
if [ -z "$LIBS" ]; then
  set -- $ALL
else
  OLDIFS=$IFS; IFS=','; set -- $LIBS; IFS=$OLDIFS
fi

total_exc=0
for l in "$@"; do
  python3 tools/audit/harness.py gen --libs "$l" --out "$D/$l.va" >/dev/null || {
    echo "$l GEN-FAIL"; total_exc=$((total_exc+1)); continue; }
  timeout 300 "$BIN" run "$D/$l.va" > "$D/$l.out" 2>&1 || true
  n=$(grep -c '^@@' "$D/$l.out" 2>/dev/null | tr -dc '0-9' || true); n=${n:-0}
  e=$(grep -c 'EXC:' "$D/$l.out" 2>/dev/null | tr -dc '0-9' || true); e=${e:-0}
  total_exc=$((total_exc+e))
  echo "$l calls=$n exc=$e"
done

if [ "$total_exc" -ne 0 ]; then
  echo "ИТОГО: $total_exc исключений — см. $D/*.out" >&2
  exit 1
fi
echo "ИТОГО: 0 исключений"
exit 0
