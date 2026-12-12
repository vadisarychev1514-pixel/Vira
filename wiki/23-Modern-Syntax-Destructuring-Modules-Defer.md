# 23. Деструктуризация, Pattern Matching, Срезы, Модули и Defer

В **Vira v2.0** добавлены современные конструкции для лаконичного и безопасного кода без сборки мусора.

---

## 1. Деструктуризация (`var (a, b) = ...`, `var [x, y] = ...`)

Поддерживается распаковка кортежей, `record` / структур / классов, фиксированных массивов (`fix`) и динамических массивов (`dyn`). Для пропуска ненужных элементов используйте `_`.

```lang
record Point(i32 x, i32 y);

i32 main() {
    var (a, b) = (10, 20)
    var p = Point(3, 4)
    var (x, y) = p
    var (_, second) = (99, 77)

    dyn i32[] arr = [5, 6, 7]
    var [first, mid, _] = arr
    return 0
}
```

---

## 2. Pattern Matching по типам и с условиями (`when`)

В `match` можно сопоставлять типы (`i32 n`, `str s`), `null`, а также добавлять условия `when`:

```lang
str classify(object x) {
    return match (x) {
        i32 n when n > 10 => "big",
        i32 n when n > 0 => "pos",
        i32 n => "nonpos",
        str s => s,
        _ => "other"
    }
}

i32? q = null
str res = match (q) {
    null => "empty",
    i32 v when v > 40 => "large",
    _ => "other"
}
```

---

## 3. Диапазоны (`..`, `..=`) и срезы (`s[a..b]`, `arr[a..b]`)

- `0..5` — полуоткрытый диапазон `[0, 5)` (`0, 1, 2, 3, 4`)
- `1..=5` — включительный диапазон `[1, 5]` (`1, 2, 3, 4, 5`)

```lang
for i in 0..4 { print(i) }
for j in 1..=3 { print(j) }

str s = "abcdef"
print(s[1..4])   // bcd
print(s[..3])    // abc
print(s[3..])    // def
print(s[1..=3])  // bcd

dyn i32[] arr = [10, 20, 30, 40, 50]
dyn i32[] sub = arr[1..4]   // [20, 30, 40]
```

---

## 4. Модули (`module`), видимость (`pub`) и `import`

Члены модуля приватны по умолчанию. Для экспорта наружу используйте `pub`. Подключение других файлов — `import "path.va"`.

```lang
module math {
    i32 secret(i32 x) { return x * 2 }
    pub i32 calc(i32 x) { return secret(x) + 1 }
}

i32 main() {
    print(math.calc(5))   // 11
    // math.secret(5)     // Ошибка доступа: private module member
    return 0
}
```

---

## 5. Сокращённые лямбды и `defer`

- **Сокращённые лямбды**: `x => x * x`, `(a, b) => a + b`
- **`defer`**: выполняется в обратном порядке (LIFO) при выходе из блока `}` или при `return` / `break` / `cont`.

```lang
i32 work() {
    defer print("cleanup 1")
    defer {
        print("cleanup 2")
    }
    print("running")
    return 7
}
// Вывод: running -> cleanup 2 -> cleanup 1

var sq = x => x * x
var add = (a, b) => a + b
print(sq(5), add(3, 4)) // 25 7
```
