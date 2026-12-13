#!/bin/sh
# Эталонная сверка всех 19 библиотек прелюдии (критерий D2).
# Одной командой: tools/audit/cmp_sweep.sh
#   без аргумента — все библиотеки, СТРОГО последовательно (параллельные
#   прогоны конкурируют за память и искажают время; см. sweep.sh OD-1).
#   Аргумент — подмножество через запятую: cmp_sweep.sh set,frac
# Артефакты: /tmp/audit_cmp/<lib>.{va,va.recs.json,out,report.json}
# Код возврата 0, если все библиотеки без FAIL и без MISSING.
set -u
cd "$(dirname "$0")/../.." || exit 2

D=/tmp/audit_cmp
mkdir -p "$D"
BIN="${BIN:-./langc}"
if [ ! -x "$BIN" ]; then echo "нет $BIN — собери компилятор (selfbuild.sh)" >&2; exit 2; fi

ALL="arr_i64 arr_i32 strarr mat graph frac icplx polynomial prob stats utf8 bytes iset geom date str float set scalar"
if [ "${1:-}" = "" ]; then
  set -- $ALL
else
  OLDIFS=$IFS; IFS=','; set -- $1; IFS=$OLDIFS
fi

rc=0
summary="$D/summary.txt"
: > "$summary"
for l in "$@"; do
  python3 tools/audit/cmp_run.py --libs "$l" --bin "$BIN" --dir "$D" || rc=1
done
cat "$D"/lib_*.report.json >/dev/null 2>&1 || true
python3 - "$D" <<'EOF' >> "$summary"
import json, glob, sys, os
d = sys.argv[1]
tot = {"pass": 0, "fail": 0, "exc": 0, "interp_err": 0, "missing": 0}
fns = set()
for p in sorted(glob.glob(os.path.join(d, "*.report.json"))):
    r = json.load(open(p))
    for k in tot:
        tot[k] += r[k]
    fns.add((r["lib"], r.get("lib")))
print(f"ИТОГО: pass={tot['pass']} exc={tot['exc']} fail={tot['fail']} "
      f"interp_err={tot['interp_err']} missing={tot['missing']}")
EOF
cat "$summary"
exit $rc
