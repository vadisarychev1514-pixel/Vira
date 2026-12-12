# 8. Массивы, строки и словари

## Массивы: `fix`, `dyn` и 2D

```csharp
# Фиксированный массив (на стеке)
fix i32[3] fixed_arr = [1, 2, 3];

# Динамический массив
dyn i32[] arr = [10, 5, 30];
push(arr, 20);
sort(arr);
print(len(arr), pop(arr));

# Двумерный массив
dyn i32[][] mat = [[1, 2], [3, 4]];
print(mat[1][0]);  # 3
```

---

## Строки (`str` / `string`)

Доступны встроенные функции из `sd_runtime.ll`:
- `len(s)` — длина строки
- `str_sub(s, l, r)` — подстрока `[l, r)`
- `str_split(s, sep)` — разбить строку в `dyn str[]`
- `str_join(parts, sep)` — склеить массив строк
- `str_trim(s)` — убрать пробелы по краям
- `str_find(s, sub)` — поиск подстроки (`-1`, если не найдена)
- `str_replace(s, old, new)` — замена всех вхождений
- `str_to_upper(s)` / `str_to_lower(s)` — смена регистра
- `str_to_i(s)` / `str_to_f(s)` — парсинг числа

---

## Словари (`dict`), хеш-таблицы (`map_*`) и очереди (`pq_*`)

```csharp
dict<str, i32> ages = dict_new();
dict_set(ages, "Alice", 25);
dict_set(ages, "Bob", 30);

for k, v in ages {
    print($"{k}: {v}");
}
```

Для числовых хеш-таблиц (`i64 -> i64`) есть `map_new`, `map_set`, `map_get`, `map_has`, а для min-heap очередей с приоритетом — `pq_new`, `pq_push`, `pq_pop`, `pq_top`, `pq_len`.

---

## Задачи

1. Разбей строку `"apple,banana,cherry"` по `","`, переведи элементы в верхний регистр и склей через `" | "`.
2. Посчитай частоту слов в массиве строк `dyn str[] words` с помощью `dict_new()` / `dict_get()` / `dict_set()`.
3. Отсортируй 10 чисел с помощью `pq_push` и `pq_pop`.
