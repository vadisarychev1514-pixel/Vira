# 16. Исключения (`try`/`catch`/`throw`) и `checked`/`unchecked`

## Обработка исключений (`try` / `catch` / `throw`)

Реализована через быстрые нелокальные переходы `setjmp` / `longjmp`:

```csharp
void check_age(i32 age) {
    if (age < 0) {
        throw "Возраст не может быть отрицательным!";
    }
}

i32 main() {
    try {
        check_age(-5);
    } catch (str err) {
        print($"Поймана ошибка: {err}");
    }
    return 0;
}
```

---

## Контроль переполнения (`checked` / `unchecked`)

Внутри `checked { ... }` используются LLVM-интринсики `llvm.sadd/ssub/smul.with.overflow.i64`, выбрасывающие исключение или аварийно завершающие программу при переполнении:

```csharp
i32 main() {
    i64 big = 9223372036854775807;
    unchecked {
        i64 wrap = big + 1;
        print(wrap);
    }
    return 0;
}
```

---

## Задачи

1. Напиши функцию безопасного деления `safe_div(i32 a, i32 b)`, выбрасывающую `throw "division by zero"` при `b == 0`.
2. Оберни вызов `safe_div` в `try { ... } catch (str e)` и выведи сообщение.
3. Проверь поведение `checked` и `unchecked` на граничных значениях.
