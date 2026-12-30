#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"

"$ROOT/lang" build "$DIR/vira_fast.va" --emit-obj --release -o "$DIR/vira_fast.o"
if [ ! -f "$DIR/vira_fast.o" ] && [ -f "$PWD/vira_fast.o" ]; then
    mv "$PWD/vira_fast.o" "$DIR/vira_fast.o"
fi
g++ -shared -o "$DIR/libvira_fast.so" "$DIR/vira_fast.o" -lm
rm -f "$DIR/vira_fast.o"
echo "Built: $DIR/libvira_fast.so"
