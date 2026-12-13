#!/bin/sh
# Per-library sweep: small programs compile fast. Usage: tools/audit/sweep.sh lib1,lib2
set -e
LIBS="${1:-}"
D=/tmp/audit_sweep
mkdir -p "$D"
BIN="$PWD/lang"
run_lib() {
  l="$1"
  python3 tools/audit/harness.py gen --libs "$l" --out "$D/$l.va" >/dev/null
  timeout 180 "$BIN" run "$D/$l.va" > "$D/$l.out" 2>&1 || true
  n=$(grep -c '^@@' "$D/$l.out" || true)
  e=$(grep -c 'EXC:' "$D/$l.out" || true)
  echo "$l calls=$n exc=$e"
}
if [ -n "$LIBS" ]; then
  IFS=','; for l in $LIBS; do run_lib "$l"; done
else
  for l in arr_i64 arr_i32 strarr mat graph frac icplx polynomial prob stats utf8 bytes iset geom date str float set scalar; do
    run_lib "$l"
  done
fi
