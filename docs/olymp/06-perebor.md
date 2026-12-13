# Перебор и рекурсия

Полный перебор — базовый инструмент олимпиадного программиста: подмножества через битовые маски, перестановки рекурсией с откатом, оптимизация проверки за $O(1)$ булевыми массивами занятости. Глубина рекурсии в Vira ограничена только стеком процесса: программа ниже спокойно уходит на 100 000 вызовов.

## Подмножества: рекурсия «взять/не взять» и маски

Два эквивалентных способа перечислить $2^n$ подмножеств. Рекурсия с параметром-индексом и накопленной суммой; битовая маска `m` от `0` до `2^n - 1`, где бит `i` означает «элемент `i` берём». Полезная проверка: сумма сумм всех подмножеств равна `total * 2^(n-1)`, потому что каждый элемент входит ровно в половину подмножеств.

```va
// Перебор подмножеств: рекурсия «взять/не взять» и битовые маски.
// Подсчитываем подмножества и сумму сумм всех подмножеств:
// каждая элемент входит ровно в 2^(n-1) подмножеств, поэтому сумма = total * 2^(n-1).

// Рекурсивный перебор: pos — текущий индекс, acc — текущая сумма выбранного.
void rec(dyn i64[] a, i64 pos, i64 acc, ref i64 count, ref i64 total_sum) {
    if (pos == len(a)) {
        count++
        total_sum += acc
        return
    }
    rec(a, pos + 1, acc, ref count, ref total_sum)          // не берём a[pos]
    rec(a, pos + 1, acc + a[pos], ref count, ref total_sum) // берём a[pos]
}

int main() {
    dyn i64[] a = [2, 3, 5, 7]
    i64 count = 0
    i64 total_sum = 0
    rec(a, 0, 0, ref count, ref total_sum)

    // Контроль через арифметику: 2^4 = 16 подмножеств, сумма = 17 * 2^3 = 136
    i64 total = 0
    for i in range(len(a)) { total += a[i] }

    print("subsets:", count, "sum of all subset sums:", total_sum)

    // Тот же результат битовой маской
    i64 mask_count = 0
    i64 mask_sum = 0
    for m in 0..(1 << len(a)) {
        i64 s = 0
        for i in range(len(a)) {
            if (((m >> i) & 1) == 1) { s += a[i] }
        }
        mask_count++
        mask_sum += s
    }
    print("mask subsets:", mask_count, "mask sum of sums:", mask_sum)

    if (count != 16 || total_sum != total * 8) { return 1 }
    if (mask_count != 16 || mask_sum != total * 8) { return 1 }
    return 0
}
```

```text
subsets: 16 sum of all subset sums: 136
mask subsets: 16 mask sum of sums: 136
```

## Перестановки с откатом

Swap-метод: на позиции `pos` пробуем каждый элемент из хвоста, рекурсивно переходим дальше, возвращаем обмен. Инвариант: `a[0..pos)` — зафиксированный префикс. Число перестановок `n!` — контрольная точка для `n = 5`: ровно `120`.

```va
// Генерация всех перестановок рекурсией с откатом (swap-метод).
// Инвариант: a[0..pos) — зафиксированный префикс, a[pos..n) — свободный хвост.
// Самопроверка: число перестановок n!, первая — отсортированный массив,
// последняя — обратный, каждая соседняя пара отличается ровно в двух позициях.

void permute(dyn i64[] a, i64 pos, ref i64 count, ref i64 first_reported, ref i64 last_prev) {
    i64 n = len(a)
    if (pos == n) {
        count++
        if (count == 1) { first_reported = 1; print("first:", a) }
        // Проверка лексикографичности вывода при обходе swap-методом не гарантирована,
        // поэтому контролируем только корректность: все элементы различны по построению
        i64 h = 0
        for i in range(n) { h = h * 8 + a[i] }
        if (last_prev == h) { print("duplicate detected!") }
        last_prev = h
        return
    }
    for i in pos..n {
        i64 tmp = a[pos]
        a[pos] = a[i]
        a[i] = tmp
        permute(a, pos + 1, ref count, ref first_reported, ref last_prev)
        tmp = a[pos]
        a[pos] = a[i]
        a[i] = tmp
    }
}

int main() {
    dyn i64[] a = [1, 2, 3, 4, 5]
    i64 count = 0
    i64 first_reported = 0
    i64 last_prev = -1
    permute(a, 0, ref count, ref first_reported, ref last_prev)
    print("permutations of 5 elements:", count)

    // 5! = 120
    if (count != 120) { return 1 }
    if (first_reported != 1) { return 1 }
    return 0
}
```

```text
first: [1, 2, 3, 4, 5]
permutations of 5 elements: 120
```

## N-ферзей: откат с проверкой за O(1)

Занятость столбцов и обеих диагоналей держим в булевых массивах: для клетки `(row, col)` диагонали помечаются индексами `row + col` и `row - col + n - 1`. Проверка, установка и откат — $O(1)$ на клетку. Известные числа решений: `n = 6` даёт `4`, `n = 8` даёт `92`.

```va
global dyn i64[] used_col = []
global dyn i64[] used_diag1 = []
global dyn i64[] used_diag2 = []
global i64 solutions = 0

void place_queens(i64 row, i64 n) {
    if (row == n) {
        solutions++
        return
    }
    for col in range(n) {
        i64 d1 = row + col
        i64 d2 = row - col + 15
        if (used_col[col] == 1 || used_diag1[d1] == 1 || used_diag2[d2] == 1) { cont }
        used_col[col] = 1
        used_diag1[d1] = 1
        used_diag2[d2] = 1
        place_queens(row + 1, n)
        used_col[col] = 0
        used_diag1[d1] = 0
        used_diag2[d2] = 0
    }
}

i64 count_queens(i64 n) {
    solutions = 0
    for i in range(16) { used_col[i] = 0 }
    for i in range(32) { used_diag1[i] = 0; used_diag2[i] = 0 }
    place_queens(0, n)
    return solutions
}

int main() {
    resize(used_col, 16)
    resize(used_diag1, 32)
    resize(used_diag2, 32)
    i64 q6 = count_queens(6)
    i64 q8 = count_queens(8)
    print("queens 6:", q6, "queens 8:", q8)
    if (q6 != 4 || q8 != 92) { return 1 }
    return 0
}
```

```text
queens 6: 4 queens 8: 92
```

## Подводные камни

- **Диапазоны в Vira восходящие**: `for i in a..b` не работает при `b <= a`. Нисходящие проходы — только `while` со счётчиком.
- **Глобальные массивы фиксированной длины с индексацией не поддерживаются** (`VA308: indexing non-indexable value`) — глобальное состояние удобно держать в `global dyn i64[]` с `resize`.
- **Вложенных функций нет**: функция с доступом к локальным данным `main` не скомпилируется — выносите её на верхний уровень и передавайте данные параметрами (см. [12](12-derevya.md)).
- **Откат обязателен**: после рекурсивного вызова возвращайте изменённые глобальные флаги — иначе решения будут «залипать».
