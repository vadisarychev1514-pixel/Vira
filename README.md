<div align="center">

![ логотип Vira](assets/logo.svg)

# Vira (LANG CONC)

Само-хостуемый компилятор: исходники на самой Vira → свой LLVM IR →
исполняемый файл через встроенные LLVM + LLD. Без внешних линкеров
и без Python-прослоек.

</div>

## Быстрый старт

```sh
./lang run examples/01_fib.lang
./lang build hello.va -o hello && ./hello
./lang test                        # основной сьют (76 тестов)
./lang test2                       # второй сьют (67 тестов, stdout vs .expected)
./lang book docs/УЧЕБНИК.md       # проверить все блоки учебника
```

Первый файл:

```vira
int main() {
    print("Привет, Vira!")
    return 0
}
```

## Документация

- [`docs/ДОКУМЕНТАЦИЯ.md`](docs/ДОКУМЕНТАЦИЯ.md) — язык, CLI, рантаймы, прелюдия (1864 функции), самосборка, тесты, бенчмарки.
- [`docs/УЧЕБНИК.md`](docs/УЧЕБНИК.md) — учебник из 25 уроков; каждый пример компилируется и запускается (`./lang book`).
- [`docs/УЧЕБНИК.ipynb`](docs/УЧЕБНИК.ipynb) — тот же учебник ноутбуком (генератор `tools/gen_ipynb.lang`, исполнение — расширение `tools/vscode-vira/`).

## Структура

| Каталог | Что внутри |
|---|---|
| `compiler/` | точка входа `langc.lang`, модули компилятора `00`–`09`, C++-мост `llvm_bridge.cpp` |
| `runtime/` | LLVM IR рантаймов (`sd_`, `bi_`, `dec_`, `arena_`, `net_`) и прелюдия: полная `prelude.lang` + ленивые библиотеки `prelude/<lib>.lang` |
| `docs/` | документация и учебник (ровно два `.md` + `.ipynb`) |
| `tests/`, `tests2/` | два тестовых сьюта (76 + 67) |
| `bench20/` | бенчмарки против C++ / C# / Go (19 аспектов) |
| `std/` | модули `http` и `http_server` |
| `tools/` | генератор прелюдии, VSCode-расширение, генератор ноутбука |
| `assets/` | логотипы |

## Сборка компилятора с исходников

Нужен собранный LLVM 19 (`~/.cache/lang-llvm` по умолчанию, путь можно
передать аргументом):

```sh
bash selfbuild.sh              # собирает ./langc из compiler/langc.lang
./langc build compiler/langc.lang --emit-obj   # проверка самосборки
cp langc lang                  # только при rc=0
```

Готовый бинарь `lang` запускается с флешки без пересборки: рядом должны
лежать `runtime/` (портативная копия — в корне флешки).

## Лицензия

См. `LICENSE`.
