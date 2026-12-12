# 24. Дженерики, `Result<T, E>`, `std/`, `vira.proj` и Турбо-оптимизации (`--fast`)

---

## 1. Обработка ошибок: `Result<T, E>` и оператор проброса `?`

Вместо цепей `if/else` или исключений функции могут возвращать `Result<T, E>`, а оператор `expr?` автоматически распаковывает `Ok(v)` либо возвращает `Err(e)` наружу (выполняя все `defer`):

```lang
Result<i32, str> safe_div(i32 a, i32 b) {
    if (b == 0) { return Err("div by zero") }
    return Ok(a / b)
}

Result<i32, str> calc_chain(i32 x) {
    i32 v = safe_div(100, x)?
    return Ok(v + 5)
}

i32 main() {
    var r = calc_chain(5)
    print(r.is_ok(), r.unwrap(), safe_div(10, 0).unwrap_or(-1))
    return 0
}
```

---

## 2. Полноценные дженерики (`Box<T>`, `List<T>`, `Dict<K, V>`, `fn<T>`)

Обобщённые классы и функции мономорфизируются в нативный LLVM IR под конкретные типы без упаковки в `object`:

```lang
class Box<T> {
    T val
    Box(T v) { this.val = v }
    T get() { return this.val }
}

T id<T>(T x) { return x }

i32 main() {
    var b = new Box<i32>(42)
    List<i32> xs = new List<i32>()
    push(xs, 10)
    Dict<str, str> cfg = new Dict<str, str>()
    cfg["lang"] = "vira"
    print(b.get(), id<str>("ok"), xs[0], cfg["lang"])
    return 0
}
```

---

## 3. Стандартная библиотека (`std/*.va`)

Модули написаны на самой Vira и подключаются как `import "std/path.va";` или кратко `import path`. Рукописные модули:

- `time` (`time.now()`, `time.elapsed(t0)`, `time.sleep(ms)`)
- `path` (`path.join`, `basename`, `dirname`, `ext`, `exists`)
- `json` (`json.get`, `json.get_required`, `json.kv`)
- `collections` (`Stack<T>`, очереди)
- `process` (`process.run`, `process.checked_run`)
- `http` / `http_server` — keep-alive сервер и `Client` с `get`/`post` (см. главу 22)
- `regex`, `fs` — регулярные выражения и файловая система
- `olymp` — олимпиадная математика (суммы степеней/прогрессий, пифагоровы тройки, монеты Фробениуса, инверсии)

Кроме того, каждая из 19 библиотек стандартной прелюдии доступна как импортируемый модуль `std/<lib>.va` (1864 функции в квалифицированном виде `lib.fn(...)`) — подробности и цены импорта в главе 26, полный справочник сигнатур — в главе 28.

---

## 4. Зависимости в `vira.proj`, `vira fmt` и `vira lsp`

В `vira.proj` поддерживается секция `[dependencies]`:

```ini
name=myapp
entry=main.va
out=bin/myapp

[dependencies]
mylib = { path = "../mylib" }
weblib = { git = "https://github.com/user/weblib.git" }
```

- `vira pkg install` — скачивает Git-зависимости в `.vira_pkgs/`.
- `vira fmt file.va` — быстрое форматирование кода.
- `vira lsp` — встроенный stdio JSON-RPC LSP-сервер (`definition` F12, `rename`, `completion`, `formatting`, `diagnostics`), интегрированный в VS Code-расширение.

---

## 5. Турбо-оптимизации (`--fast` / `--release`)

В режиме `--fast` (opt2) Vira активирует:
- нативный таргетинг под хост-CPU (`AVX2` / `FMA`) и `fast-math` для `double`
- whole-program `internal` + `nounwind`, `noalias` для аллокатора и `readonly` для `strlen`
- bump/арена-аллокатор со сбросом на итерациях циклов (compile-time escape-анализ)
- авто-мемоизацию чистых одноаргументных рекурсивных функций с ≥2 самовызовами (только opt2): повторные вызовы с тем же аргументом берутся из кэша `@__mk_*`/`@__mv_*`/`@__mo_*` вокруг оригинала `@__orig_*`
- инкрементальный кэш `.vira_cache/` (хэш исходника + рантаймов + прелюдии; быстрый путь — для файлов без `import`/`#include`)

Честные медианы бенчмарка `bench20` (19 аспектов; Vira opt0 / Vira `--fast` / C++ `-O2`, вывод совпадает 19/19) — в главе 21. Две сноски, которые важно понимать:

- `04_fib` при `--fast` ≈ 0 мс — это мемоизация выше, а не скорость «чистого» дерева рекурсии: сравнивайте opt0 (0,0411) с C++ (0,0110).
- `18_strstr` при opt0 = 50,2 мс: каждый доступ к строке платит `strlen`-проверку, которую opt0 не выносит из цикла; `--fast` снимает это полностью (0,0043).

Скорость компиляции (программа на 3005 строк): cold build ≈ 0,76 с, cached build 1–3 мс, `check` ≈ 0,39 с; hello — cached ≈ 1–2 мс. Подробности и вся таблица — глава 21.
