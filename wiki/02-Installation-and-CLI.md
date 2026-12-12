# 2. Установка, CLI и проекты `vira.proj`

## Установка компилятора `vira`

Скачай дистрибутив из ветки `CE` или Releases и запусти:

```bash
./install.sh            # пользовательская установка в ~/.local/bin и ~/.local/share/vira (без sudo)
sudo ./install.sh --system   # системная установка в /usr/local
```

Скрипт также автоматически установит расширение **VS Code** (`~/.vscode/extensions/vira-lang`) с подсветкой `.va` / `.lang`, автодополнением, F12 Go-to-Definition, Rename, форматированием (`vira fmt`) и проверкой ошибок на лету (`vira check`). Для удаления используй `./uninstall.sh`.

---

## Команды CLI (в стиле `dotnet`)

| Команда | Описание |
|---|---|
| `vira new console [dir]` | Создать проект (`vira.proj` + `main.va` + `.gitignore`) |
| `vira new class <Name>` | Создать шаблон класса `<Name>.va` |
| `vira new <file.va>` | Создать одиночный файл |
| `vira build [file\|proj] [flags]` | Собрать проект или файл (ищет `vira.proj` / `lang.proj` / `main.va`) |
| `vira run [file\|proj] [flags]` | Собрать и сразу выполнить |
| `vira test [file]` | Запустить тесты |
| `vira check <file.va>` | Быстрая проверка синтаксиса и переменных |
| `vira fmt <file.va>` | Быстрое форматирование файла |
| `vira lsp` | Запустить встроенный JSON-RPC LSP-сервер (stdio) |
| `vira pkg install [proj]` | Установить зависимости из `vira.proj` |
| `vira clean` | Удалить `bin/`, `*.ll`, `*.o`, `*.out` |
| `vira words` | Показать все ключевые слова, типы и встроенные функции |
| `vira zen` | Вывести *The Zen of Vira* |
| `vira --version` / `--help` | Версия и справка |

### Флаги сборки
- `-o <path>` / `--out <path>` — задать путь к выходному файлу.
- `--fast` / `--release` / `-c Release` — максимальная оптимизация (`-O3`, `-march=native` AVX2/FMA, Bump Arena, развёртка рекурсии).
- `--debug` / `-c Debug` — быстрая сборка (`mem2reg` без тяжёлых проходов).
- `--emit-ll` — сохранить сгенерированный LLVM IR (`.ll`).
- `--emit-obj` — собрать только объектный файл (`.o`).
- `--target <triple>` — кросс-компиляция (`aarch64-linux-gnu`, `x86_64-pc-windows-gnu`, `aarch64-apple-darwin`).

---

## Пример проекта `vira.proj`

```ini
name=myapp
entry=main.va
out=bin/myapp
fast=0

[dependencies]
mylib = { path = "../mylib" }
weblib = { git = "https://github.com/user/weblib.git" }
```

Когда в папке есть `vira.proj`, достаточно просто писать `vira build`, `vira run` или `vira clean` без указания имени файла.

---

## Задания к главе
1. Установи `ct` через `./install.sh` и проверь `vira --version` и `vira zen`.
2. Создай проект `vira new console hello_app`, перейди в папку `hello_app` и запусти `vira run`.
3. Собери `main.va` с сохранением LLVM IR (`vira build main.va --emit-ll`) и посмотри на сгенерированный `main.ll`, затем очисти папку командой `vira clean`.
