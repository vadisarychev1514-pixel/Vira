# 9. Указатели, память (`stack`, `heap`, `scope`) и `unsafe`

## Стек, куча и RAII (`scope`)

В Vira нет сборщика мусора (GC) и пауз stop-the-world. Управление памятью явное и предсказуемое:

```csharp
i32 main() {
    # scope автоматически освободит память при выходе из блока (и при return/break/cont)
    scope heap i32* buf = mall(i32, 4);
    buf[0] = 100;
    buf[1] = 200;
    print(buf[0] + buf[1]);
    return 0;
}
```

- `mall(Type, count)` — выделить память в куче (`malloc`).
- `reall(ptr, bytes)` — перевыделить память (`realloc`).
- `clear(ptr)` — освободить вручную (`free`).
- `stack` — строгое размещение на стеке (побег адреса наружу запрещён escape-анализом).

---

## `unsafe`, `fixed`, `stackalloc` и `weak`

```csharp
i32 main() {
    unsafe {
        i32 x = 10;
        i32* p = &x;
        *p = 42;
        print(x);  # 42

        i32* arr = stackalloc i32[5];
        arr[0] = 7;
        print(arr[0]);
    }
    return 0;
}
```

> Внимание: перед строкой с унарным `*p = ...` предыдущую инструкцию нужно завершать `;`, чтобы `*` не прочитался как умножение.

Для предотвращения циклических ссылок есть слабые ссылки `weak`:

```csharp
Node n = new Node();
n.v = 99;
weak Node w = n;
Node t = w.target();
print(t.v);
```

---

## Задачи

1. Выдели массив на 5 `i64` через `scope heap`, заполни квадратами `i * i` и выведи сумму.
2. Внутри `unsafe` создай `stackalloc i32[4]`, заполни через указатель `*p` и выведи элементы.
3. Поэкспериментируй с `fixed` на массиве внутри `unsafe`.
