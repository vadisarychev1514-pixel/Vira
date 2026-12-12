# 10. Структуры, `enum` и `union`

## `struct` vs `raw struct`

- `struct` — **автоупакованная** структура (packed `<{...}>`), минимизирует размер в памяти.
- `raw struct` — структура с **C-ABI выравниванием** (для совместимости с C-библиотеками).

```csharp
struct Compact {
    i8 flag;
    i64 value;
}

raw struct CPoint {
    i32 x;
    i32 y;
}
```

---

## `enum` и `union`

```csharp
enum Color {
    Red = 1,
    Green = 2,
    Blue = 5
}

union Number {
    i32 as_int;
    double as_double;
}

i32 main() {
    print(Color::Blue);  # 5
    Number n;
    n.as_int = 42;
    print(n.as_int);
    return 0;
}
```

---

## Задачи

1. Сравни `sizeof(Compact)` для `struct` и `raw struct` с полями `i8`, `i64`, `i8`.
2. Создай `enum HttpStatus { Ok = 200, NotFound = 404, Error = 500 }` и выведи его значения в `switch` или `match`.
3. Создай `union` с `i64` и `double` и посмотри на `sizeof`.
