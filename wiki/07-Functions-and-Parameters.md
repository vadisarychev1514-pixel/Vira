# 7. Функции, рекурсия и параметры (`ref`, `out`, `in`, `params`)

## Объявление и рекурсия

```csharp
i64 fact(i64 n) {
    if (n <= 1) { return 1; }
    return n * fact(n - 1);
}

void greet(string name = "Мир") {
    print($"Привет, {name}!");
}
```

---

## Параметры `ref`, `out`, `in`, `params` и именованные аргументы

```csharp
void inc_ref(ref i32 x) {
    x += 1;
}

void div_mod(i32 a, i32 b, out i32 q, out i32 r) {
    q = a / b;
    r = a % b;
}

i32 sum_in(in i32 a, in i32 b) {
    # a и b передаются по ссылке, но защищены от перезаписи (readonly)
    return a + b;
}

i32 sum_all(params i32[] args) {
    i32 s = 0;
    for x in args { s += x; }
    return s;
}

i32 main() {
    i32 v = 10;
    inc_ref(ref v);
    i32 q; i32 r;
    div_mod(17, 5, out q, out r);
    print(v, q, r, sum_in(3, 4), sum_all(1, 2, 3, 4));
    greet(name: "Vira");
    return 0;
}
```

Также поддерживаются **возврат ссылки** (`ref i32 get_elem(...)`) и хвостовая рекурсия (оптимизируется LLVM в цикл).

---

## Задачи

1. Напиши функцию `swap_vals(ref i32 a, ref i32 b)`, которая меняет местами две переменные.
2. Напиши функцию `min_max(params i32[] nums)`, которая возвращает `min` (или использует `out i32 mn, out i32 mx`).
3. Реализуй рекурсивную функцию `gcd(i64 a, i64 b)` (алгоритм Евклида).
