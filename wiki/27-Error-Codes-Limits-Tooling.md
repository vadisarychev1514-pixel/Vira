# 27. Коды ошибок VA, известные ограничения и инструменты

## Регламент кодов ошибок VA###

Как `CS####` в C#, каждая ошибка Vira имеет код `VA###: <вид ошибки>` (3 цифры). Коды компиляции печатает `./lang check` (и сборка), тот же код уходит в LSP-диагностику полем `code`. В исходниках компилятора встречается **89 distinct-кодов**; таблица ниже — по этому факту. Регрессии: компиляция — `tests2/67`–`70_va_codes*`, рантайм — `tests2/66_runtime_errors`, `tests2/73_raw_ptr`.

| Диапазон | Что |
|---|---|
| VA1xx | лексер, парсер, синтаксис |
| VA2xx | имена, области видимости, модули, доступ, интерфейсы, дубли |
| VA231–VA235 | запрещённые импорты (своя подгруппа в 2xx) |
| VA3xx | типы, приведения, аргументы, операторы |
| VA4xx | драйвер/CLI, кодоген, LLVM, линковка, сигнатура `main`, рантайм запускаемой программы (VA401–VA420) |
| VA5xx | рантайм стандартной библиотеки (VA501–VA503) |

| Код | Ошибка |
|---|---|
| VA101 | syntax error: expected … got … |
| VA102 | block nesting limit exceeded |
| VA103 | invalid character … |
| VA104 | unterminated string |
| VA105 | unterminated char literal |
| VA106 | unterminated raw / f-string |
| VA107 | invalid numeric literal |
| VA108 | integer literal out of range (>39 цифр) |
| VA109 | unknown escape sequence (в строковом/символьном литерале) |
| VA110 | unexpected character @ |
| VA111 | empty expression in declaration |
| VA114 | unterminated ### comment |
| VA201 | undefined variable … |
| VA202 | undefined function … |
| VA203 | unknown type … (с заглавной буквы) |
| VA204 | unknown field … of … |
| VA205 | unknown method … |
| VA206 | unknown enum member … |
| VA208 | import not found: … |
| VA209 | duplicate function/method (по полной сигнатуре) |
| VA210 | duplicate type … |
| VA211 | duplicate variable … |
| VA212 | duplicate parameter … |
| VA213 | duplicate field … in … |
| VA214 | duplicate case value |
| VA216 | access error: private member … |
| VA217 | access error: private module member … |
| VA218 | cannot instantiate abstract class … |
| VA219 | cannot inherit from sealed class … |
| VA220 | interface error: class … missing method … from … |
| VA221 | type constraint violation |
| VA222 | ambiguous interface method … |
| VA223 | no class implementing method … for interface receiver |
| VA224 | init-only property … |
| VA225 | cannot modify 'in' parameter … |
| VA226 | break outside loop |
| VA227 | continue outside loop |
| VA231 | import slow (запрещён) |
| VA232 | import future / __future__ (запрещён) |
| VA233 | import gc (запрещён) |
| VA234 | import hyprland (запрещён) |
| VA235 | import pep8 (запрещён) |
| VA301 | type mismatch in declaration of … |
| VA302 | assignment type mismatch … |
| VA303 | return type mismatch |
| VA304 | argument type mismatch in call to … |
| VA305 | too many / too few arguments in call to … |
| VA306 | calling non-function … |
| VA307 | void value used as print() argument |
| VA308 | indexing non-indexable value … |
| VA309 | index / len() argument type mismatch |
| VA310 | invalid operands for operator … (в т.ч. bool в арифметике) |
| VA311 | cannot dereference non-pointer value / invalid operand for unary '-'/'!' |
| VA312 | invalid shift operands / shift amount out of range |
| VA313 | invalid comparison operands |
| VA314 | invalid operand for logical operator |
| VA315 | cannot print value of type … (struct/class/tuple и т.п.) |
| VA316 | return with expression in void function |
| VA317 | bare return in value-returning function |
| VA318 | push/pop/resize/clear: target is not a collection |
| VA319 | push() element type mismatch |
| VA320 | unknown constructor … with argument |
| VA321 | constructor argument count mismatch for … |
| VA322 | unknown static member … |
| VA324 | operator ? used in function without Result return type |
| VA326 | invalid assignment target / cannot assign … (в т.ч. запись в индекс строки-литерала) |
| VA401 | cannot read … / no lang blocks … |
| VA402 | usage: vira … / cannot read project … |
| VA403 | build failed |
| VA404 | LLVM IR parse error … |
| VA405 | LLVM target error … |
| VA406 | LLVMCreateTargetMachine failed |
| VA407 | LLVM pass error … |
| VA408 | LLVM emit error … / link failed |
| VA409 | internal bridge error: null input |
| VA410 | missing runtime net_runtime.ll |
| VA411 | missing main function (только сборка; скрипт-режим с top-level операторами разрешён) |
| VA412 | invalid main signature (разрешены только `main()` и каноническая `main(i32, str*)`) |
| VA413 | RuntimeError: DivisionByZero |
| VA414 | RuntimeError: IndexOutOfBounds |
| VA415 | RuntimeError: ArithmeticOverflow |
| VA416 | RuntimeError: UncaughtException (непойманный throw int) |
| VA417 | RuntimeError: <текст> (непойманный throw str) |
| VA418 | RuntimeError: ShiftOutOfRange |
| VA419 | RuntimeError: NullDeref |
| VA420 | RuntimeError: InvalidFree (таблица рантайма; вызовов в текущей кодогенерации нет) |
| VA501 | RuntimeError: PopFromEmptyArray |
| VA502 | RuntimeError: InvalidInteger (строгий `str_to_i`) |
| VA503 | RuntimeError: InvalidFloat (строгий `str_to_f`) |

Внутри `try` рантайм-имя ловится без кода (`catch (str e)` получает `DivisionByZero`); код добавляется только в непойманной печати. Запрещённые импорты — пасхалка/дисциплина: `import slow` даёт `VA231: don't even dream — Vira compiles in 10 ms and runs native!`.

## Известные ограничения (честный список)

- Унарного `~` нет (инверсию делать xor-ом). `>>>=` нет — только `x = x >>> n`.
- Литерал dyn-массива в аргументах вызова поддерживается (`f([1, 2, 3])`): тип элемента берётся из объявления параметра; при вызове через делегат (без объявленной сигнатуры) тип элемента выводится по первому элементу литерала.
- Встроенный `sort()` работает для `dyn i64[]`, `dyn i32[]`, `dyn double[]` и `dyn str[]` (в прелюдии также есть `strarr_sorted_copy`).
- Составные присваивания (`%=`, `<<=` и т.п.) для `bi`/`%__Dyn` генератором не обрабатываются и молча дают неверный результат; для `bi` используйте явные формы (`big = big % x`).
- Запись по индексу в строку-литерал запрещена компилятором (VA326); комментарии — `#` и `//` до конца строки, `###…###` — блочный.
- `s[i]` — байт (≥128 отрицателен); `print` добавляет пробел между аргументами, `stdout` буферизуется (при падении вывод теряется).
- `pop(` значение не возвращает: это void-очистка хвоста массива.
- Импорт `std/`-модулей целиком дорог (все 19 — ~23 с; глава 26).
- `main` с аргументами разрешён только в канонической форме `main(i32 argc, str* argv)`; остальные сигнатуры — `VA412`. (Скрипт-режим с top-level операторами — наоборот, легальная фича: компилятор синтезирует `main`.)

## Исполняемый учебник и ноутбук

- `./lang book <file.md>`: без флагов — проверка всех блоков ` ```lang `/` ```vira `; `--write`/`-w` — вывод после блока между маркерами `<!-- vira:output -->`; `--block N`/`--line L` — один блок. При ошибке любого блока документ не переписывается.
- `docs/УЧЕБНИК.ipynb` генерируется нативной утилитой `tools/gen_ipynb.lang` на самой Vira (Python/Jupyter-kernel не нужны).
- VSCode-расширение `tools/vscode-vira/`: нативный `NotebookController` (`supportedLanguages=['vira','langconc']`, исполнение через `./lang build`), CodeLens «▶ Run Vira block N», команды `vira.runBlock`/`vira.bookCheck`/`vira.bookWrite` (нужен builtin `vscode.markdown-language-features`).

## LSP: встроенный сервер и расширение VSCode

- `./lang lsp` (stdio JSON-RPC): на `didOpen`/`didChange` гоняет `./lang check` того же бинаря и шлёт настоящий `publishDiagnostics` (range по строке ошибки, для undefined-variable — по имени токена; `severity`/`code`/`source`). Completion: ключевые слова, типы, все 178 встроенных и 1864 функции прелюдии с сигнатурой в `detail` (триггеры `.` и `:`). Hover — сигнатура/определение; есть `definition`, `documentSymbol`, `rename`, `formatting`.
- Оба уровня знают модули `std/*.va` (индекс: файлы, module-имена, pub-члены с сигнатурами): после `mod.` completion даёт только публичных членов модуля; внутри `import "..."` — пути `std/*.va`; hover по `mod.member` показывает сигнатуру и файл модуля, по имени модуля — файл и число pub-членов; definition по `mod.member`/модулю ведёт в `std/*.va`; в общем completion имена модулей имеют kind 9; `documentSymbol` знает `module` (kind 2) и `pub`.
- Диагностика модульного кода не даёт ложных `VA202`: проверка подмешивает содержимое импортов в хвост временного текста (строки документа не сдвигаются, ошибки хвоста фильтруются), а CLI `./lang check` сам разрешает импорты относительно файла и подмешивает ленивую прелюдию в конец — номера строк в `check` совпадают со строками файла пользователя, а затенение имени прелюдии даёт тот же `VA209`, что и `build`.
- Расширение повторяет это ин-процесс провайдерами: completion/hover берут сигнатуры из сгенерированного `prelude-index.json`, std-индекс читается из `std/*.va` функцией `loadStdIndex`, диагностика парсит все строки ошибок `./lang`. Регрессии: `tests2/64_lsp`, `tests2/65_vscode_lsp`, `tests2/79_lsp_modules`, `node tools/vscode-vira/test/lsp.test.js`.

## Запуск на школьном ПК

Пересборка не нужна: готовый `./lang` (самостоятельный бинарь со встроенными LLVM/LLD) + `./langc` + `runtime/` рядом (библиотеки `prelude/` или запасная полная `prelude.lang`; рантаймы ищутся от каталога бинаря). Требования: Linux x86_64, glibc ≥ 2.38, libstdc++ ≥ GLIBCXX_3.4.30. Если такой машины нет — на той же флешке лежит Fedora Live ISO (загрузка через Ventoy с USB). Запуск с флешки проверен: `./lang test` 76/76, `./lang test2` 79/79.

## Репозиторий и самосборка

- Исходники компилятора: `compiler/*.lang` (12 813 строк) + `compiler/llvm_bridge.cpp`; рантаймы `runtime/*.ll` (`sd`, `bi`, `dec`, `net`); прелюдия `runtime/prelude/*.lang`; тесты `tests/` (76), `tests2/` (79), учебник — 24 исполняемых блока, бенчмарк `bench20/` (глава 21).
- Самосборка: `bash selfbuild.sh` дважды — до неподвижной точки (компилятор компилирует сам себя; `./lang` и `./langc` md5-совпадают). При `ETXTBSY` на `cp langc lang` — через промежуточный файл: `cp langc lang.new && mv lang.new lang`.
- Сьюты проверки: `./lang test` (76), `./lang test2` (79), `./lang book docs/УЧЕБНИК.md` (24 блока), node-тесты VSCode-расширения, `./lang words` (75 ключевых слов, 40 типов, 178 встроенных функций), `./lang --version` = `Vira v2.0 (self-hosted, LLVM 19 + LLD)`.
