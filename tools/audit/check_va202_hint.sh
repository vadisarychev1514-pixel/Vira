#!/usr/bin/env bash
# Проверка подсказки VA202 при строгом импорте.
# Ожидается:
#   1) вызов функции прелюдии без import -> VA202 + "возможно, нужен import scalar;"
#   2) вызов несуществующей функции      -> VA202 без подсказки
set -u
cd "$(dirname "$0")/../.."
BIN=./lang
fail=0

t1=$(mktemp); t2=$(mktemp)
printf 'i32 main() { print(gcd2_i64(1, 2)) return 0 }\n' > "$t1"
printf 'i32 main() { print(nosuch_fn_xyz(1)) return 0 }\n' > "$t2"

out1=$("$BIN" check "$t1" 2>&1)
out2=$("$BIN" check "$t2" 2>&1)

if echo "$out1" | grep -q 'VA202' && echo "$out1" | grep -q 'import scalar;'; then
    echo "PASS hint-with-import"
else
    echo "FAIL hint-with-import: $out1"; fail=1
fi

if echo "$out2" | grep -q 'VA202' && ! echo "$out2" | grep -q 'возможно'; then
    echo "PASS hint-absent-for-unknown"
else
    echo "FAIL hint-absent-for-unknown: $out2"; fail=1
fi

rm -f "$t1" "$t2"
exit $fail
