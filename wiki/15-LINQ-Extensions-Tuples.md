# 15. LINQ, extension-методы и кортежи

## Extension-методы (`this T x`)

```csharp
static i32 Square(this i32 x) {
    return x * x;
}

i32 main() {
    i32 n = 9;
    print(n.Square());  # 81
    return 0;
}
```

---

## Встроенный LINQ (`.where`, `.select`, `.sum`, `.count`)

```csharp
i32 main() {
    dyn i32[] nums = [1, 2, 3, 4, 5, 6];
    print(nums.where(x => x % 2 == 0).sum());    # 12
    print(nums.select(x => x * 10).count());     # 6
    return 0;
}
```

---

## Кортежи и деструктуризация (`let (a, b) = ...`)

```csharp
(i32, i32) get_pair() {
    return (10, 20);
}

i32 main() {
    let (a, b) = get_pair();
    print($"a={a}, b={b}");
    return 0;
}
```

---

## Задачи

1. Напиши extension-метод `IsEven(this i32 x)` и проверь на числах.
2. Для массива `dyn i32[] a = [5, 12, 8, 21, 3, 18]` найди сумму элементов больше 10 через `.where(...).sum()`.
3. Верни кортеж из 3 элементов `(i32, i32, str)` и распакуй через `let (x, y, name) = ...`.
