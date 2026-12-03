# ТЗ v2: LANG CONC / CT — паритет с C# + доработка

### 1. Контекст
- Репозитории: `/home/vadim/Документы/LANG` (dev), `/home/vadim/Документы/CT` (дистрибутив).
- Компилятор: 100% self-hosted `langc.lang`, бэкенд — `@lang_compile_ir` (clang/LLVM 22), линковка ELF.
- Бинарники: `LANG/lang`, `CT/ct`. Рантаймы: `bi_runtime.ll`, `dec_runtime.ll` (читаются в рантайме).
- Пересборка: `./lang build langc.lang --fast --emit-obj` + линковка `lang_clang.o`/`lib` → `lang`; stage2; `./lang test`.

### 2. Задачи

#### Задача 1: Актуализация `lang words` (5 мин)
- Файл: `langc.lang` (функция `main`, команда `words`).
- Добавить в Builtins: `floor ceil round fabs sin cos tan log exp pow str_to_i str_to_f rand srand time exit`.
- Добавить в Типы: `var_int`, `var_dyn_int`.
- Тест: `t1.lang` (проверка вывода `lang words`).

#### Задача 2: Исключения `try/catch/throw`
- Синтаксис: `try { } catch (type e) { }`, `throw expr`.
- Реализация: `setjmp/longjmp` или LLVM `landingpad` (preferred: `invoke`+`landingpad`).
- Файлы: `langc.lang` (lexer/parser/gen_stmt), `hdr` (объявления).
- Тест: `t2.lang` — try/catch ловит throw, программа не падает.

#### Задача 3: Конструкторы и `static`
- Конструктор: метод с именем класса `ClassName(args){}` → возвращает struct, вызывает `__ctor`.
- `static` метод/поле: без `this`, глобальное поле класса.
- Файлы: `langc.lang` (is_fn_def, gen_stmt, gen_postfix).
- Тест: `t3.lang` — `Vec2 v = Vec2(1,2)` (или `new`), static-поле.

#### Задача 4: `scope`/RAII на всех выходах
- Авто-`clear`/`free` для `scope heap` на `}` и на `return`/`break`/`cont`.
- Файл: `langc.lang` (gen_block, gen_return, scope_frees).
- Тест: `t4.lang` — scope-переменная освобождается (проверка через счётчик/повтор).

#### Задача 5: Коллекции `list`/`dict`
- `list` = `dyn[]` с итератором; `dict` = `map_*` с ключом-строкой.
- Итератор: `for x in list` (уже есть foreach) + `for k,v in dict`.
- Файлы: `langc.lang` (gen_builtin, gen_foreach).
- Тест: `t5.lang` — list/dict, foreach по ним.

#### Задача 6: Строковая библиотека
- `str_split`, `str_join`, `str_trim`, `str_find`, `str_replace`, `str_to_upper/lower`.
- Файл: `langc.lang` (gen_builtin + рантайм `__str_*`).
- Тест: `t6.lang`.

#### Задача 7: Модификаторы доступа (парсинг)
- `public/private/protected` перед полями/методами — парсятся, private проверяется на этапе typecheck (базово).
- Файл: `langc.lang` (parse).
- Тест: `t7.lang` (public/private поля, private недоступен извне).

#### Задача 8: Типы `string` и `char`
- `char` → `i8`, символьные литералы `'a'`, `'\\n'`, `'\\0'`; печать как число/символ.
- `string` → алиас `str` (`i8*`), но отдельное ключевое слово для читаемости; совместимо со `str_*`.
- Файлы: `langc.lang` (is_type_kw, to_llvm_ty, lexer для `'...'`, gen_primary).
- Тест: `t8.lang` — `char c = 'A'`, `string s = "hi"`, `print(c, s)`.

#### Задача 9: Интерфейсы и `implements`
- `interface I { void m(); i32 n(); }`, `class C : I, Base { }`.
- Методы интерфейса без тела; класс обязан реализовать (проверка).
- Файлы: `langc.lang` (parse, gen). Тест: `t9.lang`.

#### Задача 10: Перегрузка операторов
- `i32 operator+(C a, C b) { }`, `operator==`, `operator[]` (индексатор).
- Файлы: `langc.lang` (gen_expr, gen_bin). Тест: `t10.lang` — `v1 + v2`.

#### Задача 11: Индексаторы `this[...]`
- `i32 this(i32 i) { }` внутри класса → `obj[i]`.
- Файлы: `langc.lang` (gen_postfix `[`). Тест: `t11.lang`.

#### Задача 12: Аргументы — `params`, optional, named, `out`/`ref`
- `f(params i32[] xs)`, `f(i32 a = 5)`, `f(a: 1, b: 2)`, `f(out i32 x)`.
- Файлы: `langc.lang` (parse_func, gen_call). Тест: `t12.lang`.

#### Задача 13: Кортежи и деконструкция
- `(i32, str) t = (1, "a")`, `let (a, b) = t`.
- Файлы: `langc.lang` (parse, gen). Тест: `t13.lang`.

#### Задача 14: Pattern matching + switch-выражения
- `match x { 1 => ..., _ => ... }`, `switch` как выражение.
- Файлы: `langc.lang` (gen_stmt, gen_expr). Тест: `t14.lang`.

#### Задача 15: `async`/`await` + `yield` итераторы
- Корутины через LLVM coroutines (`llvm.coro.*`).
- Файлы: `langc.lang` (parse, gen), `hdr`. Тест: `t15.lang`.

#### Задача 16: Делегаты/события
- `delegate void D(i32)`, `event`, `+=`/`-=` подписка.
- Файлы: `langc.lang`. Тест: `t16.lang`.

#### Задача 17: Nullable `T?` + Elvis `?.`/`??`
- `i32? x`, `x?.m()`, `x ?? 0`.
- Файлы: `langc.lang` (parse, gen). Тест: `t17.lang`.

#### Задача 18: Атрибуты/аннотации + рефлексия
- `[Attr]` перед объявлениями; `typeof(x).name`, `get_fields()`.
- Файлы: `langc.lang`. Тест: `t18.lang`.

#### Задача 19: Препроцессор `#if/#define/#include`
- Файлы: `langc.lang` (lexer). Тест: `t19.lang`.

#### Задача 20: Деструкторы/`using`/`IDisposable`
- `~C() { }`, `using (var x = ...) { }`.
- Файлы: `langc.lang`. Тест: `t20.lang`.

#### Задача 21: Вложенные/анонимные классы, `abstract`/`sealed`
- Файлы: `langc.lang`. Тест: `t21.lang`.

#### Задача 22: Extension-методы + LINQ
- `static i32 Ext(this C c)`, `list.where(...).select(...)`.
- Файлы: `langc.lang`. Тест: `t22.lang`.

#### Задача 23: `enum`
- `enum Color { Red, Green = 5, Blue }`, `Color c = Color::Green`.
- Файлы: `langc.lang` (parse, gen). Тест: `t23.lang`.

#### Задача 24: `union`
- `union U { i32 i; f32 f; }` — общая память.
- Файлы: `langc.lang`. Тест: `t24.lang`.

#### Задача 25: `ref`-локали и `ref`-возврат
- `ref i32 r = ref arr[i]`, `ref i32 f()`.
- Файлы: `langc.lang`. Тест: `t25.lang`.

#### Задача 26: `fixed`/`stackalloc`
- `fixed i32[4] a`, `stackalloc i32(n)`.
- Файлы: `langc.lang`. Тест: `t26.lang`.

#### Задача 27: `unsafe`-блоки
- `unsafe { }` — разрешить сырые указатели/арифметику.
- Файлы: `langc.lang`. Тест: `t27.lang`.

#### Задача 28: `checked`/`unchecked`
- `checked { x = a + b }` — overflow-исключение.
- Файлы: `langc.lang` (llvm.sadd.with.overflow). Тест: `t28.lang`.

#### Задача 29: Compile-time `const`-выражения
- `const i32 N = 3 * 4`, использование в `fix i32[N]`.
- Файлы: `langc.lang`. Тест: `t29.lang`.

#### Задача 30: `static`-конструкторы
- `static C() { }` — однократная инициализация класса.
- Файлы: `langc.lang`. Тест: `t30.lang`.

#### Задача 31: `partial`-классы
- `partial class C { }` в нескольких местах — слияние.
- Файлы: `langc.lang`. Тест: `t31.lang`.

#### Задача 32: `record`-типы
- `record Point(i32 x, i32 y)` — value-равенство, `ToString`.
- Файлы: `langc.lang`. Тест: `t32.lang`.

#### Задача 33: `init`-свойства
- `i32 X { get; init; }` — set только в init.
- Файлы: `langc.lang`. Тест: `t33.lang`.

#### Задача 34: `with`-выражения
- `var p2 = p with { X = 5 }` — копия с изменением.
- Файлы: `langc.lang`. Тест: `t34.lang`.

#### Задача 35: `nameof`
- `nameof(x)` → "x".
- Файлы: `langc.lang`. Тест: `t35.lang`.

#### Задача 36: `sizeof`
- `sizeof(i32)` → 4.
- Файлы: `langc.lang`. Тест: `t36.lang`.

#### Задача 37: `default`-литерал
- `i32 x = default`, `C c = default`.
- Файлы: `langc.lang`. Тест: `t37.lang`.

#### Задача 38: `this`/`base`-конструкторы
- `: this(...)`, `: base(...)` — цепочка.
- Файлы: `langc.lang`. Тест: `t38.lang`.

#### Задача 39: `lock`/`Monitor`
- `lock (obj) { }` — мьютекс.
- Файлы: `langc.lang` (pthread_mutex). Тест: `t39.lang`.

#### Задача 40: `Thread`
- `Thread t = Thread(f)`, `t.start()`, `t.join()`.
- Файлы: `langc.lang` (pthread). Тест: `t40.lang`.

#### Задача 41: `weak`-ссылки
- `weak C w = c`, `w.target()`.
- Файлы: `langc.lang`. Тест: `t41.lang`.

#### Задача 42: `IDisposable`/`Dispose`-паттерн
- `void Dispose() { }`, авто-вызов в `using`.
- Файлы: `langc.lang`. Тест: `t42.lang`.

#### Задача 43: `in`-параметры
- `f(in i32 x)` — readonly-ссылка.
- Файлы: `langc.lang`. Тест: `t43.lang`.

#### Задача 44: `readonly`-поля
- `readonly i32 x` — set только в конструкторе.
- Файлы: `langc.lang`. Тест: `t44.lang`.

#### Задача 45: `static readonly`
- `static readonly i32 X = 5`.
- Файлы: `langc.lang`. Тест: `t45.lang`.

#### Задача 46: `volatile`
- `volatile i32 x` — барьеры памяти.
- Файлы: `langc.lang`. Тест: `t46.lang`.

#### Задача 47: `threadlocal`
- `threadlocal i32 x` — TLS.
- Файлы: `langc.lang` (`__thread`). Тест: `t47.lang`.

#### Задача 48: `object`/`any`-тип
- `object o = 5`, `any a = "s"` — базовый тип.
- Файлы: `langc.lang`. Тест: `t48.lang`.

#### Задача 49: Неявные/явные конверсии
- `implicit operator int(C)`, `explicit operator C(int)`.
- Файлы: `langc.lang`. Тест: `t49.lang`.

#### Задача 50: Пользовательские литералы
- `i32 x = 100_K`, `f64 y = 1.5_m`.
- Файлы: `langc.lang` (lexer). Тест: `t50.lang`.

### 3. Критерии приёмки
1. Двухстадийный бутстрап `./lang build langc.lang --fast --emit-obj` + чистый `./lang`.
2. `./lang test` — exit 0, PASS для hello, t1–t50.
3. `./ct run hello.lang` — корректно (встроенный clang/LLVM).
4. Нет Python/clang-внешних ссылок в README.
5. `lang words` показывает актуальные builtin'ы и типы (вкл. `string`, `char`, `var_int`, `var_dyn_int`).

### 4. Порядок
1 → 2 → … → 50 (после каждой — бутстрап + тест).