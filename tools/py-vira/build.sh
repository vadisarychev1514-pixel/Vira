#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"

"$ROOT/lang" build "$DIR/vira_core.va" --emit-obj --release -o "$DIR/vira_core.o"
if [ ! -f "$DIR/vira_core.o" ] && [ -f "$PWD/vira_core.o" ]; then
    mv "$PWD/vira_core.o" "$DIR/vira_core.o"
fi
g++ -shared -o "$DIR/vira/libvira_core.so" "$DIR/vira_core.o" -lm
rm -f "$DIR/vira_core.o"
echo "Built: $DIR/vira/libvira_core.so"
