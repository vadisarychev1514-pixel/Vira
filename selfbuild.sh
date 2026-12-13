#!/bin/sh
# Полная пересборка self-hosted компилятора.
#
# Драйвер (lang/langc) генерирует LLVM IR и вызывает встроенный LLD, но НЕ
# передаёт линкеру мост compiler/llvm_bridge.cpp -> линковка падает с
#   ld.lld: error: undefined symbol: lang_compile_ir
# Поэтому объектник собираем драйвером, а линкуем вручную (clang++ + LLVM/LLD).
#
# Использование: ./selfbuild.sh [LLVM_PREFIX]
#   LLVM_PREFIX — каталог LLVM: сборка из исходников (<prefix>/build/bin/llvm-config,
#   по умолчанию ~/.cache/lang-llvm) или каталог дистрибутивных пакетов
#   (например, /usr/lib/llvm-19; нужны llvm-19-dev, lld-19, liblld-19, clang-19)

set -e

LLVM_PREFIX="${1:-$HOME/.cache/lang-llvm}"
BRIDGE_SRC="compiler/llvm_bridge.cpp"

# Два поддерживаемых макета префикса:
#   from-source:    <prefix>/build/{bin,lib,include} (+ install/include, src)
#   дистрибутивный: <prefix>/{bin,lib,include} (apt llvm-19-dev, lld-19, liblld-19)
if [ -x "$LLVM_PREFIX/build/bin/llvm-config" ]; then
    LLVM_BIN="$LLVM_PREFIX/build/bin"
    LLVM_LIB="$LLVM_PREFIX/build/lib"
    LLVM_INC="-I$LLVM_PREFIX/build/include -I$LLVM_PREFIX/install/include -I$LLVM_PREFIX/src"
    # from-source: объектник моста кэшируется в префиксе (перезаписывается,
    # только если исходник моста новее)
    BRIDGE_OBJ="$LLVM_PREFIX/llvm_bridge.o"
    BRIDGE_OBJ_KEEP=1
elif [ -x "$LLVM_PREFIX/bin/llvm-config" ]; then
    LLVM_BIN="$LLVM_PREFIX/bin"
    LLVM_LIB="$LLVM_PREFIX/lib"
    LLVM_INC="-I$LLVM_PREFIX/include"
    # дистрибутивный: каталог префикса не для записи (/usr/lib/llvm-19) —
    # объектник моста кладём в текущий каталог и убираем в конце
    BRIDGE_OBJ="$PWD/llvm_bridge.o"
    BRIDGE_OBJ_KEEP=0
else
    echo "Не найден llvm-config: $LLVM_PREFIX/{build/bin,bin}/llvm-config" >&2
    echo "Укажи LLVM_PREFIX: сборка LLVM 19 из исходников (build/bin/llvm-config)" >&2
    echo "или каталог дистрибутивных пакетов (например, /usr/lib/llvm-19)." >&2
    exit 1
fi
LLVM_CONFIG="$LLVM_BIN/llvm-config"

if [ ! -f "$BRIDGE_OBJ" ] || [ "$BRIDGE_SRC" -nt "$BRIDGE_OBJ" ]; then
    echo "Сборка моста: $BRIDGE_OBJ"
    c++ -std=c++17 -O2 -c "$BRIDGE_SRC" \
        $( "$LLVM_CONFIG" --cxxflags ) \
        $LLVM_INC -o "$BRIDGE_OBJ"
fi

echo "1/2  генерация объектника компилятора"
# Компилятор активно конкатенирует строки; ограничиваем арены аллокатора,
# чтобы освобождённые блоки не копились в RSS до конца процесса.
( ulimit -v 6291456; MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536 \
./lang build compiler/langc.lang --emit-obj )

echo "2/2  линковка (clang++ + LLVM + LLD)"
# CXX_LINKER позволяет задать версионированный драйвер (clang++-19), когда
# unversioned clang++ указывает на другой выпуск LLVM.
CXX_LINKER="${CXX_LINKER:-clang++}"
# LLD вместо GNU ld: на 496 МБ статик-библиотек LLVM BFD держит в памяти
# все архивы и символы; --no-keep-memory дополнительно освобождает файлы.
MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536 \
"$CXX_LINKER" -s -fuse-ld="$LLVM_BIN/ld.lld" -Wl,--no-keep-memory -o langc langc.o "$BRIDGE_OBJ" \
    -Wl,--start-group \
    -L"$LLVM_LIB" \
    -l:liblldELF.a -l:liblldCommon.a \
    $( "$LLVM_CONFIG" --libs ) \
    -Wl,--end-group \
    -lrt -ldl -lm -lz -lzstd

rm -f langc.o
if [ "$BRIDGE_OBJ_KEEP" = 0 ]; then
    rm -f "$BRIDGE_OBJ"
fi
echo "Готово: ./langc"