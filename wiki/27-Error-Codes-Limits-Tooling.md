# 27. Коды ошибок VA, известные ограничения и инструменты

> Код ошибки — маленький интерфейс диагностики: назовите сбой точно, и его можно починить.

## Цели главы

- Расшифровать диапазон кода `VA###` (1xx–5xx) и найти строку таблицы по сообщению компилятора.
- Воспроизвести три кода на минимальных примерах (`VA201`, `VA217`, исключение деления) и отличить код времени компиляции от кода рантайма.
- Назвать известные ограничения языка, не выдавая их за ошибки пользователя: нет унарного `~`, нет `>>>=`.
- Прогнать `./lang book` по учебнику и `./lang check` по файлу, а также назвать факты LSP, ноутбука и запуска на школьном ПК.

## 1. Регламент кодов ошибок VA

Как `CS####` в C#, каждая ошибка Vira имеет код `VA###: <вид ошибки>` (3 цифры). Коды компиляции печатает `./lang check` (и сборка), тот же код уходит в LSP-диагностику полем `code`. В исходниках компилятора встречается **89 distinct-кодов**; таблица ниже — по этому факту. Регрессии: компиляция — `tests2/67`–`70_va_codes*`, рантайм — `tests2/66_runtime_errors`, `tests2/73_raw_ptr`.

Проверено в этой главе на минимальном примере: программа с необъявленным именем `ne_suschestvuet` печатает `VA201: undefined variable ne_suschestvuet` и в `run`, и в `check` — один и тот же код в обоих режимах.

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

## 2. Известные ограничения (честный список)

- Унарного `~` нет (инверсию делать xor-ом). `>>>=` нет — только `x = x >>> n`.
- Литерал dyn-массива в аргументах вызова поддерживается (`f([1, 2, 3])`): тип элемента берётся из объявления параметра; при вызове через делегат (без объявленной сигнатуры) тип элемента выводится по первому элементу литерала.
- Встроенный `sort()` работает для `dyn i64[]`, `dyn i32[]`, `dyn double[]` и `dyn str[]` (в прелюдии также есть `strarr_sorted_copy`).
- Составные присваивания (`%=`, `<<=` и т.п.) для `bi`/`%__Dyn` генератором не обрабатываются и молча дают неверный результат; для `bi` используйте явные формы (`big = big % x`).
- Запись по индексу в строку-литерал запрещена компилятором (VA326); комментарии — `#` и `//` до конца строки, `###…###` — блочный.
- `s[i]` — байт (≥128 отрицателен); `print` добавляет пробел между аргументами, `stdout` буферизуется (при падении вывод теряется).
- `pop(a)` возвращает удалённый последний элемент (и укорачивает массив): проверено — для `[10, 20, 30]` печатает `30`, после вызова `len(a) == 2`.
- Импорт `std/`-модулей целиком дорог (все 19 — ~20–23 с; глава 26: [26-Std-Modules-and-Prelude](26-Std-Modules-and-Prelude.md)).
- `main` с аргументами разрешён только в канонической форме `main(i32 argc, str* argv)`; остальные сигнатуры — `VA412`. (Скрипт-режим с top-level операторами — наоборот, легальная фича: компилятор синтезирует `main`.)

По статическому анализу исходников компилятора (`compiler/*.lang`) — **НЕ ПРОВЕРЕНО ИСПОЛНЕНИЕМ**: bootstrap-бинарник `./lang` в репозитории отсутствует, пункты ниже получены чтением кода, а не прогоном:

- **Атрибуты `[...]`**: парсер их принимает и молча пропускает — ни кодогенерации, ни рефлексии за ними нет (поддержка обрывается сразу после парсера).
- **Пользовательские литералы (`100_K`)**: лексер превращает литерал в вызов `__lit_<суффикс>(число)`, а парсер регистрирует оператор по строке после слова `operator` без добавления подчёркивания — оператор нужно объявлять со строкой, включающей подчёркивание (`operator "_K"`); формы вида `operator "K"` или `operator "" _K` с ним не совпадают.
- **Делегаты**: объявление и вызов через переменную работают, но совместимость сигнатуры вызываемой функции с типом делегата не проверяется.
- **`union`**: реализован как 16-байтовый сырой буфер без дискриминанта — перезапись поля значением другого типа переинтерпретирует те же байты, защиты типов нет.

Остальные конструкции, попадавшие в «сомнительный» список аудита (`also if`, `do-while`, `out`/`in`/`params`, `: this(...)`/`: base(...)`, `using`, `abstract`/`sealed`/`partial`, `with`, `implicit`/`explicit operator`, extension-методы, кортежи, `let (a, b)`, `checked`/`unchecked`, `>>>`, raw-строки, f-строки, `UdpClient`), по статическому анализу имеют кодогенерацию — ограничениями не являются. HTTPS требует установленной OpenSSL (глава [22](22-Networking-HTTP-TCP.md)); препроцессор `#if`/`#ifdef`/`#else`/`#endif` реализован (`compiler/01_lexer.lang`).

## 3. Исполняемый учебник и ноутбук

- `./lang book <file.md>`: без флагов — проверка всех блоков ` ```lang `/` ```vira `; `--write`/`-w` — вывод после блока между маркерами `<!-- vira:output -->`; `--block N`/`--line L` — один блок. При ошибке любого блока документ не переписывается.
- `docs/УЧЕБНИК.ipynb` генерируется нативной утилитой `tools/gen_ipynb.lang` на самой Vira (Python/Jupyter-kernel не нужны).
- VSCode-расширение `tools/vscode-vira/`: нативный `NotebookController` (`supportedLanguages=['vira','langconc']`, исполнение через `./lang build`), CodeLens «▶ Run Vira block N», команды `vira.runBlock`/`vira.bookCheck`/`vira.bookWrite` (нужен builtin `vscode.markdown-language-features`).

## 4. LSP: встроенный сервер и расширение VSCode

- `./lang lsp` (stdio JSON-RPC): на `didOpen`/`didChange` гоняет `./lang check` того же бинаря и шлёт настоящий `publishDiagnostics` (range по строке ошибки, для undefined-variable — по имени токена; `severity`/`code`/`source`). Completion: ключевые слова, типы, все 178 встроенных и 1866 функций прелюдии с сигнатурой в `detail` (триггеры `.` и `:`). Hover — сигнатура/определение; есть `definition`, `documentSymbol`, `rename`, `formatting`.
- Оба уровня знают модули `std/*.va` (индекс: файлы, module-имена, pub-члены с сигнатурами): после `mod.` completion даёт только публичных членов модуля; внутри `import "..."` — пути `std/*.va`; hover по `mod.member` показывает сигнатуру и файл модуля, по имени модуля — файл и число pub-членов; definition по `mod.member`/модулю ведёт в `std/*.va`; в общем completion имена модулей имеют kind 9; `documentSymbol` знает `module` (kind 2) и `pub`.
- Диагностика модульного кода не даёт ложных `VA202`: проверка подмешивает содержимое импортов в хвост временного текста (строки документа не сдвигаются, ошибки хвоста фильтруются), а CLI `./lang check` сам разрешает импорты относительно файла и подмешивает ленивую прелюдию в конец — номера строк в `check` совпадают со строками файла пользователя, а затенение имени прелюдии даёт тот же `VA209`, что и `build`.
- Расширение повторяет это ин-процесс провайдерами: completion/hover берут сигнатуры из сгенерированного `prelude-index.json`, std-индекс читается из `std/*.va` функцией `loadStdIndex`, диагностика парсит все строки ошибок `./lang`. Регрессии: `tests2/64_lsp`, `tests2/65_vscode_lsp`, `tests2/79_lsp_modules`, `node tools/vscode-vira/test/lsp.test.js`.

## 5. Запуск на школьном ПК, репозиторий и самосборка

Пересборка не нужна: готовый `./lang` (самостоятельный бинарь со встроенными LLVM/LLD) + `./langc` + `runtime/` рядом (библиотеки `prelude/` или запасная полная `prelude.lang`; рантаймы ищутся от каталога бинаря). Требования: Linux x86_64, glibc ≥ 2.38, libstdc++ ≥ GLIBCXX_3.4.30. Если такой машины нет — на той же флешке лежит Fedora Live ISO (загрузка через Ventoy с USB). Запуск с флешки проверен на прежнем дереве (`./lang test` 76/76, `./lang test2` 79/79); в текущем дереве `./lang test` — 76 прогонов из 77 файлов, `./lang test2` — 86 файлов (85 со сверкой stdout с `.expected`, `43_prelude.lang` — по коду возврата).

- Исходники компилятора: `compiler/*.lang` (14 014 строк) + `compiler/llvm_bridge.cpp`; рантаймы `runtime/*.ll` (`sd`, `bi`, `dec`, `net`); прелюдия `runtime/prelude/*.lang`; тесты `tests/` (76 прогонов из 77 файлов — `t19_inc.lang` включаемый фрагмент), `tests2/` (86 файлов, 85 со сверкой `.expected`), учебник — 180 исполняемых блоков, бенчмарк `bench20/` (глава 21).
- Самосборка: `bash selfbuild.sh` дважды — до неподвижной точки (компилятор компилирует сам себя; `./lang` и `./langc` md5-совпадают). При `ETXTBSY` на `cp langc lang` — через промежуточный файл: `cp langc lang.new && mv lang.new lang`.
- Сьюты проверки: `./lang test` (76 прогонов из 77 файлов), `./lang test2` (86 файлов, 85 со сверкой `.expected`), `./lang book docs/УЧЕБНИК.md` (180 блоков), node-тесты VSCode-расширения, `./lang words` (75 ключевых слов, 40 типов, 178 встроенных функций), `./lang --version` = `Vira v2.0 (self-hosted, LLVM 19 + LLD)`.

## Совершенный код

- Первую строку ошибки читайте как договор: код `VA###` + диапазон из раздела 1 говорят, в каком слое чинить (лексер, имена, типы, драйвер, рантайм).
- Минимальный воспроизводимый пример перед исправлением: одно необъявленное имя уже даёт проверяемый `VA201` в `check` и в `run`.
- Каскад диагностик не чините по очереди наугад: сначала корневой код младшего диапазона, затем перепрогон `./lang check`.
- Внутри `try` ожидайте рантайм-имя без кода (`catch (str e)` получает `DivisionByZero`); код `VA413` добавляется только непойманной печатью.
- Перед коммитом прогоняйте `./lang book <file.md>` по документу: ошибка любого блока не даёт переписать документ.
- LSP не спорьте с CLI: `didOpen`/`didChange` гоняют тот же `./lang check`, а поле `code` диагностики — тот же `VA###`.
- Известное ограничение из раздела 2 не обходите молчаливой конструкцией: для `bi` пишите явные формы вместо `%=`, для `>>>` — присваивание справа.

## Упражнения

1. ★ Создайте программу с необъявленным именем, выполните `./lang check` и `./lang run`; запишите код и убедитесь, что он одинаков.
2. ★★ Вызовите приватный член модуля из главы 23 (`math.secret(5)`) и запишите код; объясните, почему это не `VA202`.
3. ★★ Прогоните `./lang book` без флагов по копии небольшой главы с одним блоком `lang`; затем сломайте блок и убедитесь, что документ не перезаписан.
4. ★★★ На копии дерева рантайма уберите `net_runtime.ll` и запустите сетевую программу из главы 22; запишите код, затем верните файл на место.

## Типичные ошибки

- Читать только текст после `VA###` и пропускать диапазон: `VA1xx` — синтаксис, `VA2xx` — имена и доступ, `VA3xx` — типы, `VA4xx` — драйвер и рантайм программы, `VA5xx` — рантайм стандартной библиотеки.
- Искать код внутри `catch (str e)`: пойманное рантайм-имя приходит без кода, код появляется только в непойманной печати (например, `VA413` для деления на ноль).
- Путать известное ограничение с ошибкой: отсутствия унарного `~` и `>>>=` в таблице кодов нет — это границы языка из раздела 2, а не `VA`-диагностика.
- Менять кодовые строки таблицы «по памяти»: регрессии `tests2/67`–`70_va_codes*` и `tests2/66_runtime_errors`, `tests2/73_raw_ptr` держат именно этот список из 89 distinct-кодов.

## Резюме и контрольные вопросы

- Каждый сбой Vira именуется кодом `VA###`; `./lang check`, сборка и LSP-поле `code` несут один и тот же код.
- Диапазоны: 1xx лексер/парсер, 2xx имена/модули/доступ (231–235 — запрещённые импорты), 3xx типы, 4xx драйвер/кодоген/рантайм программы, 5xx рантайм стандартной библиотеки.
- Таблица раздела 1 — полный ценз из 89 distinct-кодов исходников компилятора; внутри `try` код не добавляется.
- Инструменты: `./lang book` (исполняемый учебник), ноутбук из `tools/gen_ipynb.lang`, `./lang lsp` и VSCode-расширение, сьюты `test`/`test2`.
- Запуск без пересборки: `./lang` + `./langc` + `runtime/` рядом; самосборка `selfbuild.sh` дважды до неподвижной точки.

1. Чем `VA201` отличается от `VA202` и каким диапазоном таблицы они покрыты?
2. Почему пойманное исключение не несёт кода, а непойманное печатает `VA413`–`VA420`?
3. Какая команда докажет, что все блоки главы выполняются, не перезаписывая документ?

## Задачи к главе

1. **Реестр кодов:** по таблице раздела 1 составьте карточки для `VA201`, `VA217`, `VA221`, `VA324`, `VA410`, `VA501` — код, диапазон, слой, минимальное воспроизведение.
2. **Диагностика по шагам:** три программы с одним сбоем каждая; для каждой запишите первый код `./lang check` и исправление одним изменением.
3. **Book-прогон:** копия главы с двумя блоками `lang`; `./lang book` зелёный, затем `--write` дописывает блоки вывода между маркерами.
4. **Проверка сьютов:** `./lang test` (76 прогонов из 77 файлов), `./lang test2` (86 файлов, 85 со сверкой `.expected`) и `./lang book docs/УЧЕБНИК.md` (180 блоков) — три числа одной строкой в отчёте.
