<div align="center">

![ логотип Vira](assets/logo.svg)

# Vira (LANG CONC)

Само-хостуемый компилятор: исходники на самой Vira → свой LLVM IR →
исполняемый файл через встроенные LLVM + LLD. Без внешних линкеров
и без Python-прослоек.

**Сайт документации:** [vadisarychev1514-pixel.github.io/Vira](https://vadisarychev1514-pixel.github.io/Vira/) — учебник, олимпиадный сборник и справочник в браузере.

</div>

## Быстрый старт

```sh
./lang run examples/01_fib.lang
./lang build hello.va -o hello && ./hello
./lang test                        # основной сьют (76 прогонов из 77 файлов,
                                   # t19_inc.lang — include-фрагмент)
./lang test2                       # второй сьют (86 тестов, 85 из них —
                                   # сверка stdout с .expected)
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

- **Сайт:** [vadisarychev1514-pixel.github.io/Vira](https://vadisarychev1514-pixel.github.io/Vira/) — та же документация собранная в веб-страницы (GitHub Pages, деплой при каждом пуше в `main`).
- [`docs/ДОКУМЕНТАЦИЯ.md`](docs/ДОКУМЕНТАЦИЯ.md) — язык, CLI, рантаймы, прелюдия (1866 функций), самосборка, тесты, бенчмарки.
- [`docs/УЧЕБНИК.md`](docs/УЧЕБНИК.md) — учебник из 25 уроков; каждый пример компилируется и запускается (`./lang book`).
- [`docs/УЧЕБНИК.ipynb`](docs/УЧЕБНИК.ipynb) — тот же учебник ноутбуком (генератор `tools/gen_ipynb.lang`, исполнение — расширение `tools/vscode-vira/`).

## Структура

| Каталог | Что внутри |
|---|---|
| `compiler/` | точка входа `langc.lang`, модули компилятора `00`–`09`, C++-мост `llvm_bridge.cpp` |
| `runtime/` | LLVM IR рантаймов (`sd_`, `bi_`, `dec_`, `arena_`, `net_`) и прелюдия: полная `prelude.lang` + ленивые библиотеки `prelude/<lib>.lang` |
| `docs/` | документация и учебник (ровно два `.md` + `.ipynb`) |
| `tests/`, `tests2/` | два тестовых сьюта: 76 прогонов из 77 файлов (`t19_inc.lang` — include-фрагмент) + 86, из них 85 со сверкой stdout с `.expected` |
| `bench20/` | бенчмарки против C++ / C# / Go (19 аспектов) |
| `std/` | 29 модулей: 19 сгенерированных из прелюдии (`arr_i64`, `arr_i32`, `strarr`, `mat`, `graph`, `frac`, `icplx`, `polynomial`, `prob`, `stats`, `utf8`, `bytes`, `iset`, `geom`, `date`, `str`, `float`, `set`, `scalar`) + 10 рукописных (`collections`, `json`, `path`, `process`, `time`, `http`, `http_server`, `regex`, `fs`, `olymp`) |
| `tools/` | генератор ноутбука, VSCode-расширение, плейграунд-сервер сайта (`playground_server.lang`: статика + исполнение блоков `/api/run`) |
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
