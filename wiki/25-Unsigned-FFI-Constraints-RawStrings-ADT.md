# 25. Беззнаковые целые, C-FFI (`extern "C"`), `where`-констрейнты, Raw-строки и ADT (`enum` с данными)

## 1. Беззнаковые целые (`u8`–`u128`, `usize`, `isize`) и `>>>`

- Типы: `u8`, `u16`, `u24`, `u32`, `u48`, `u64`, `u96`, `u128`, `usize`, `isize`.
- Беззнаковая семантика в LLVM: `udiv`, `urem`, `zext`, `ult`/`ule`/`ugt`/`uge`, `uitofp`, `lshr`, `%llu` в `print`.
- Операторы сдвига и битовые операции: `<<`, `>>`, `>>>` (логический беззнаковый сдвиг вправо для любого целого), `&`, `^`, `|`.
- Идеально для полиномиальных хэшей по модулю $2^{64}$, криптографии, битовых масок и сетевых протоколов.

```lang
u64 poly_hash(str s) {
    u64 h = u64(0)
    u64 p = u64(1315423911)
    for i in 0..len(s) {
        h = h * p + u64(s[i])
    }
    return h
}

print(i32(-1) >>> 1)   # 2147483647
```

## 2. Простой C-FFI (`extern "C"`)

Прямой вызов C-функций без написания обёрток в компиляторе:

```lang
extern "C" i32 puts(str s);

extern "C" {
    usize strlen(str s);
    i32 atoi(str s);
    i32 abs(i32 x);
}
```

## 3. Констрейнты на дженерики (`where T : IComparable`)

```lang
interface IComparable {
    i32 cmp_val();
}

T max_of<T>(T a, T b) where T : IComparable {
    if (a > b) { return a }
    return b
}
```

При мономорфизации компилятор проверяет, что `T` удовлетворяет указанным интерфейсам (числа и строки автоматически удовлетворяют `IComparable`, `IEquatable`, `IAddable`, `IPrintable`, `INumeric`; классы проверяются по `implements`).

## 4. Raw-строки (`@"..."` и `"""..."""`)

```lang
str path = @"C:\Users\vadim\file.txt"
str regex = @"\d+\.\d+"
str json = """{"ok": true, "path": "a\b"}"""
```

## 5. Алгебраические типы (ADT `enum` с данными) в паре с `match`

```lang
enum Event {
    Click(i32, i32),
    Key(i8),
    Text(str),
    Quit
}

i32 handle(Event ev) {
    return match ev {
        Click(x, y) => x + y,
        Key(k) => i32(k),
        Text(s) => i32(len(s)),
        Quit => -1
    }
}
```
