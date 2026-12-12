#!/bin/sh
# Полная пересборка self-hosted компилятора.
#
# Драйвер (lang/langc) генерирует LLVM IR и вызывает встроенный LLD, но НЕ
# передаёт линкеру мост compiler/llvm_bridge.cpp -> линковка падает с
#   ld.lld: error: undefined symbol: lang_compile_ir
# Поэтому объектник собираем драйвером, а линкуем вручную (clang++ + LLVM/LLD).
#
# Использование: ./selfbuild.sh [LLVM_PREFIX]
#   LLVM_PREFIX — каталог сборки LLVM (по умолчанию ~/.cache/lang-llvm)

set -e

LLVM_PREFIX="${1:-$HOME/.cache/lang-llvm}"
LLVM_CONFIG="$LLVM_PREFIX/build/bin/llvm-config"
BRIDGE_OBJ="$LLVM_PREFIX/llvm_bridge.o"
BRIDGE_SRC="compiler/llvm_bridge.cpp"

if [ ! -x "$LLVM_CONFIG" ]; then
    echo "Не найден llvm-config: $LLVM_CONFIG" >&2
    echo "Укажи LLVM_PREFIX с собранным LLVM 19 (build/bin/llvm-config)." >&2
    exit 1
fi

if [ ! -f "$BRIDGE_OBJ" ] || [ "$BRIDGE_SRC" -nt "$BRIDGE_OBJ" ]; then
    echo "Сборка моста: $BRIDGE_OBJ"
    c++ -std=c++17 -O2 -c "$BRIDGE_SRC" \
        $( "$LLVM_CONFIG" --cxxflags ) \
        -I"$LLVM_PREFIX/build/include" -I"$LLVM_PREFIX/install/include" -I"$LLVM_PREFIX/src" -o "$BRIDGE_OBJ"
fi

echo "1/2  генерация объектника компилятора"
# Компилятор активно конкатенирует строки; ограничиваем арены аллокатора,
# чтобы освобождённые блоки не копились в RSS до конца процесса.
( ulimit -v 6291456; MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536 \
./lang build compiler/langc.lang --emit-obj )

echo "2/2  линковка (clang++ + LLVM + LLD)"
# LLD вместо GNU ld: на 496 МБ статик-библиотек LLVM BFD держит в памяти
# все архивы и символы; --no-keep-memory дополнительно освобождает файлы.
MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536 \
clang++ -s -fuse-ld="$LLVM_PREFIX/build/bin/ld.lld" -Wl,--no-keep-memory -o langc langc.o "$BRIDGE_OBJ" \
    -Wl,--start-group \
    -L"$LLVM_PREFIX/build/lib" \
    -l:liblldELF.a -l:liblldCommon.a \
    $( "$LLVM_CONFIG" --libs ) \
    -Wl,--end-group \
    -lrt -ldl -lm -lz -lzstd

rm -f langc.o
echo "Готово: ./langc"