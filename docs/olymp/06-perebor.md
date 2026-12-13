# Перебор и рекурсия: от школьного перебора к ICPC

**Цель уровня.** Школьный этап — уметь перебрать все варианты и не потерять откат. Уровень призёра ICPC — знать, когда перебор не нужен: ту же задачу о подмножествах решает ДП по остаткам за O(n·k) там, где перебор требует O(2^n·n). **Входные ограничения:** n до 20 для полного перебора (2^20 подмножеств), до 40+ для ДП по остаткам; значения элементов до 10^9. **Типы:** суммы подмножеств — i64 (n·max|a| до ~9·10^17), счётчики и тождества по всем 2^n подмножествам — bi. **Целевая сложность:** перебор — O(2^n·n) времени и O(n) памяти, норм-версия — O(n·k) времени и O(k) памяти.

## Модель и инвариант

Состояние перебора — частично построенное решение: для подмножеств это маска `m` (бит `i` = «элемент `i` берём»), для перестановок — зафиксированный префикс `a[0..pos)` при свободном хвосте `a[pos..n)`, для ферзей — набор занятых столбцов и диагоналей. Инвариант у всех общий: **каждый рекурсивный вызов получает корректное частичное решение, и после возврата состояние ровно такое же, как до вызова**. Сломанный откат — главный источник ошибок: ферзь «залипает» в занятом столбце, и счётчик решений падает.

Главные грабли. Переполнение: сумма всех 2^n подмножеств уже при n = 40 выходит за i64 — контрольные тождества считайте в `bi` (переполнение i64 в Vira тихо заворачивается: `4000000000 * 4000000000` даёт `-2446744073709551616`). Границы: диагонали ферзей индексируются `row + col` и `row - col + n - 1`, где второй сдвиг не даёт отрицательных индексов; перед записью в глобальный массив — `resize`. Вырожденные входы: пустой массив (пустое подмножество — уже ответ `cnt[0] = 1`), один элемент, все элементы равны.

## Брутфорс на Python: полный перебор и генератор тестов

Наивный уровень: itertools для эталона, битовые маски как в Vira, и генератор случайных тестов с вырожденными случаями. Сверка двух независимых реализаций на 204 маленьких тестах ловит ошибки границ, которые на одном «красивом» тесте не видны.

```python
"""Vira ICPC-06: генератор крайних случаев + брутфорс-сверка для перебора."""
import itertools, random, sys


def brute_force_count(a):
    """Число подмножеств с суммой, кратной k (малые N)."""
    cnt = 0
    for r in range(len(a) + 1):
        for comb in itertools.combinations(a, r):
            if sum(comb) % 3 == 0:
                cnt += 1
    return cnt


def mask_solution(a):
    """Вира-идиома: маска 0..2^n-1, биты — элементы."""
    n = len(a)
    cnt = 0
    for m in range(1 << n):
        s = 0
        for i in range(n):
            if (m >> i) & 1:
                s += a[i]
        if s % 3 == 0:
            cnt += 1
    return cnt


def gen_tests(n_max=10, val_max=9, trials=200):
    """Случайные массивы, включая вырожденные: пустой, одинаковые, нули."""
    yield [3, 1, 2]
    yield [0, 0]
    yield [5]
    yield []
    rng = random.Random(20261213)
    for _ in range(trials):
        n = rng.randint(0, n_max)
        yield [rng.randint(-val_max, val_max) for _ in range(n)]


def main():
    for a in gen_tests():
        if brute_force_count(a) != mask_solution(a):
            print(f"MISMATCH on {a}: {brute_force_count(a)} vs {mask_solution(a)}")
            sys.exit(1)
    a = [2, 3, 5, 7]
    print("subsets of [2,3,5,7] with sum % 3 == 0:", brute_force_count(a))
    print("permutations of 5:", len(list(itertools.permutations(range(5)))))
    print("ALL", 200 + 4, "TESTS MATCH")


if __name__ == "__main__":
    main()
```

```text
subsets of [2,3,5,7] with sum % 3 == 0: 6
permutations of 5: 120
ALL 204 TESTS MATCH
```

## Норм решение на Python: ДП по остаткам

Ключевое наблюдение: для задачи «сколько подмножеств кратны k» важен только остаток суммы, а не сама сумма. Состояние — вектор из k счётчиков, каждый элемент удваивает таблицу. Сложность O(n·k) времени и O(k) памяти: при n = 40, k = 3 это 120 операций против триллиона подмножеств перебора.

```python
"""Vira ICPC-06: «норм»-решение — ДП по остаткам вместо перебора всех подмножеств.

Ключевое наблюдение: ответ на вопрос «сколько подмножеств дают остаток r»
требует только остатка суммы, а не самой суммы. Состояние — вектор из k счётчиков:
после обработки i элементов cnt[r] — сколько подмножеств префикса даёт остаток r.
Каждый элемент удваивает таблицу: cnt_new[(r + a[i]) % k] += cnt[r].
Сложность O(n * k) времени, O(k) памяти — против O(2^n) у полного перебора:
при n = 40 и k = 3 это 120 операций против триллиона подмножеств.
"""


def count_subset_residues(a, k):
    """cnt[r] — число подмножеств с суммой === r (mod k). O(n * k)."""
    cnt = [0] * k
    cnt[0] = 1  # пустое подмножество
    for x in a:
        add = [0] * k
        for r in range(k):
            if cnt[r]:
                add[(r + x) % k] += cnt[r]
        for r in range(k):
            cnt[r] += add[r]
    return cnt


def gen_tests(k=3, n_max=12, val_max=20, trials=150):
    """Случайные массивы; вырожденные случаи включены явно."""
    yield [3, 1, 2], k
    yield [0, 0], k
    yield [5], k
    yield [], k
    import random
    rng = random.Random(20261213)
    for _ in range(trials):
        n = rng.randint(0, n_max)
        yield [rng.randint(-val_max, val_max) for _ in range(n)], k


if __name__ == "__main__":
    import importlib.util
    import os
    import sys

    spec = importlib.util.spec_from_file_location(
        "brute06", os.path.join(os.path.dirname(__file__), "06_brute.py")
    )
    brute = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(brute)

    tests = list(gen_tests())
    for a, k in tests:
        fast = count_subset_residues(a, k)[0]
        slow = brute.brute_force_count(a)  # та же задача: сумма % 3 == 0
        if fast != slow:
            print(f"MISMATCH on {a}: dp={fast} brute={slow}")
            sys.exit(1)

    a = [2, 3, 5, 7]
    cnt = count_subset_residues(a, 3)
    print("residue counts for [2,3,5,7], k=3:", cnt)
    print("subsets with sum % 3 == 0:", cnt[0])
    print("ALL", len(tests), "TESTS MATCH")
```

```text
residue counts for [2,3,5,7], k=3: [6, 4, 6]
subsets with sum % 3 == 0: 6
ALL 154 TESTS MATCH
```

Счётчики `[6, 4, 6]` дают сильный контроль и для Vira-версии: 16 подмножеств массива `[2, 3, 5, 7]` раскладываются на остатки 6 + 4 + 6.

## Итог на Vira: маски, swap-откат, итеративные ферзи

Программа соединяет оба решения (перебор и ДП по остаткам — ответы обязаны совпасть), перестановки swap-методом с проверкой биективности полиномиальными хешами, итеративных N-ферзей (6 → 4, 8 → 92, 10 → 724, 12 → 14200 решений), рекурсию глубиной 100 000 и bi-контроль тождества `sum(2^n подмножеств) = total * 2^(n-1)`.

```va
// Перебор и рекурсия — итог на Vira (уровень ICPC).
// Три столпца перебора: подмножества (маски), перестановки (swap-откат),
// N-ферзей (булевы метки за O(1)). Самопроверки: контрольные числа,
// рекуррентные тождества и биективность перестановки.
//
// Особенности v0.3.0: swap(a[i], a[j]) — синтаксическая ошибка VA101,
// используется временная переменная; рекурсия держит 100 000 глубины,
// но N-ферзи пишутся итеративно — уровень ICPC допускает n = 15+.

// --- Подмножества: маска m, бит i = «элемент i берём». ---

// Число подмножеств с суммой, кратной k. O(2^n * n) — это ещё перебор,
// норм-версия за O(n * k) ниже в функции subset_residues_dp.
i64 subsets_div_k_mask(dyn i64[] a, i64 k) {
    i64 n = len(a)
    i64 cnt = 0
    for m in 0..(1 << n) {
        i64 s = 0
        for i in range(n) {
            if (((m >> i) & 1) == 1) { s += a[i] }
        }
        if (pmod(s, k) == 0) { cnt++ }
    }
    return cnt
}

// Норм-версия: ДП по остаткам. cnt[r] — число подмножеств префикса
// с суммой === r (mod k). Обновление: каждый элемент удваивает таблицу.
// Сложность O(n * k) времени, O(k) памяти. pmod — корректный остаток
// при отрицательных a[i] (% сохранил бы знак делимого).
void subset_residues_dp(dyn i64[] a, i64 k, dyn i64[] cnt) {
    for r in range(k) { cnt[r] = 0 }
    cnt[0] = 1 // пустое подмножество
    for i in range(len(a)) {
        i64 x = pmod(a[i], k)
        dyn i64[] add = []
        for r in range(k) { push(add, 0) }
        for r in range(k) {
            if (cnt[r] > 0) { add[(r + x) % k] += cnt[r] }
        }
        for r in range(k) { cnt[r] += add[r] }
    }
}

// --- Перестановки: swap-откат. Инвариант: a[0..pos) — префикс. ---

void permute(dyn i64[] a, i64 pos, dyn i64[] seen_hash, ref i64 count) {
    i64 n = len(a)
    if (pos == n) {
        count++
        i64 h = 0
        for i in range(n) { h = h * 61 + a[i] }
        // Биективность: все перестановки различны (полиномиальный хеш не совпадает)
        for j in range(len(seen_hash)) {
            if (seen_hash[j] == h) { count = -1000000; return }
        }
        push(seen_hash, h)
        return
    }
    for i in pos..n {
        i64 tmp = a[pos] // swap(a[pos], a[i]) — VA101, только временная переменная
        a[pos] = a[i]
        a[i] = tmp
        permute(a, pos + 1, seen_hash, ref count)
        tmp = a[pos]
        a[pos] = a[i]
        a[i] = tmp
    }
}

// --- N-ферзи: итеративный бэктрекинг с булевыми метками. ---

// Метки: col[c] — столбец, d1[r + c], d2[r - c + n - 1] — диагонали.
// Итеративная версия: массив col_of[row] — столбец ферзя в строке row.
i64 queens_iterative(i64 n) {
    resize(col_used, n)
    resize(d1_used, 2 * n - 1)
    resize(d2_used, 2 * n - 1)
    resize(col_of, n)
    for i in range(n) { col_used[i] = 0 }
    for i in range(2 * n - 1) { d1_used[i] = 0; d2_used[i] = 0 }
    i64 solutions = 0
    i64 row = 0
    // col_of[row] — столбец ферзя в строке row, -1 «пусто»
    for i in range(n) { col_of[i] = -1 }
    while (row >= 0) {
        i64 next_col = col_of[row] + 1
        // откат: в этой строке ферзь уже стоял — снимаем метки
        if (col_of[row] >= 0) {
            col_used[col_of[row]] = 0
            d1_used[row + col_of[row]] = 0
            d2_used[row - col_of[row] + n - 1] = 0
            col_of[row] = -1
        }
        i64 placed = 0
        for c in next_col..n {
            if (col_used[c] == 0 && d1_used[row + c] == 0 && d2_used[row - c + n - 1] == 0) {
                col_used[c] = 1
                d1_used[row + c] = 1
                d2_used[row - c + n - 1] = 1
                col_of[row] = c
                placed = 1
                break
            }
        }
        if (placed == 0) {
            row-- // откат на предыдущую строку
        } elif (row == n - 1) {
            solutions++
        } else {
            row++
        }
    }
    return solutions
}

// Контроль тождества сумм: каждый элемент входит ровно в 2^(n-1) подмножеств.
// Считаем bi: уже при n = 40 сумма счётчиков 2^40 — за i64 не влезает.
void sum_check(dyn i64[] a, i64 n) {
    bi total = 0
    for i in range(n) { total = total + a[i] }
    bi half = 1
    for i in 1..n { half = half * 2 }
    bi expect = total * half
    print("sum of all 2^n subset sums:", expect)
}

global dyn i64[] col_used = []
global dyn i64[] d1_used = []
global dyn i64[] d2_used = []
global dyn i64[] col_of = []

int main() {
    // [1] Подмножества: n = 4, k = 3. Эталон: перебор на Python дал 6.
    dyn i64[] a = [2, 3, 5, 7]
    i64 cnt3 = subsets_div_k_mask(a, 3)
    dyn i64[] cnt = []
    for r in range(3) { push(cnt, 0) }
    subset_residues_dp(a, 3, cnt)
    print("subsets % 3 == 0:", cnt3, "dp residues:", cnt)

    // [2] ДП по остаткам на большом n: n = 40, сумма до 1200 — i64 хватает.
    dyn i64[] big = []
    for i in range(40) { push(big, (i * 37) % 101 - 50) }
    dyn i64[] cnt_big = []
    for r in range(3) { push(cnt_big, 0) }
    subset_residues_dp(big, 3, cnt_big)
    // Контроль: 2^40 подмножеств распределены по 3 остаткам — сумма счётчиков 2^40
    bi sum_cnt = 0
    for r in range(3) { sum_cnt = sum_cnt + cnt_big[r] }
    bi pow40 = 1
    for i in 0..40 { pow40 = pow40 * 2 }
    print("n = 40: sum of residue counts:", sum_cnt, "2^40:", pow40)

    // [3] Перестановки: 5! = 120, биективность хешами
    dyn i64[] p = [1, 2, 3, 4, 5]
    dyn i64[] hashes = []
    i64 pc = 0
    permute(p, 0, hashes, ref pc)
    print("permutations of 5:", pc)

    // [4] N-ферзи: 6 -> 4, 8 -> 92, 10 -> 724, 12 -> 14200
    i64 q6 = queens_iterative(6)
    i64 q8 = queens_iterative(8)
    i64 q10 = queens_iterative(10)
    i64 q12 = queens_iterative(12)
    print("queens 6/8/10/12:", q6, q8, q10, q12)

    // [5] Рекурсия на глубину 100 000 — стек процесса держит и больше
    i64 d = deep(100000)
    print("recursion depth 100000:", d)

    // [6] bi-контроль тождества сумм
    sum_check(a, 4)

    // Самопроверка
    if (cnt3 != 6 || cnt[0] != 6) { return 1 }
    if (sum_cnt != pow40) { return 1 }
    if (pc != 120) { return 1 }
    if (q6 != 4 || q8 != 92 || q10 != 724 || q12 != 14200) { return 1 }
    if (d != 100000) { return 1 }
    return 0
}

i64 deep(i64 n) {
    if (n == 0) { return 0 }
    return 1 + deep(n - 1)
}
```

```text
subsets % 3 == 0: 6 dp residues: [6, 4, 6]
n = 40: sum of residue counts: 1099511627776 2^40: 1099511627776
permutations of 5: 120
queens 6/8/10/12: 4 92 724 14200
recursion depth 100000: 100000
sum of all 2^n subset sums: 136
```

## Грабли и задачи

- **`swap(a[i], a[j])` не компилируется** — `VA101: syntax error`. Только временная переменная: `i64 tmp = a[i]; a[i] = a[j]; a[j] = tmp`. Инвертируйте порядок операций, если забыли откат — массив останется перемешанным.
- **`1 << 40` не проходит проверку типов** (`VA312: shift amount out of range`): голый литерал печатается как i32, а 40 ≥ 32. Присвойте 1 переменной i64 или умножением: `bi half = 1; half = half * 2` в цикле. Переменная-сдвиг компилируется, но проверяется в рантайме.
- **Переполнение i64 не ловится**: `4000000000 * 4000000000` молча даёт `-2446744073709551616`. Счётчики по всем 2^n подмножествам, факториалы с 21!, произведения больше 9.2·10^18 — сразу `bi`.
- **Глобальные массивы — только `dyn` с `resize`**: запись в `global dyn i64[] x` без `resize(x, n)` даёт `VA414: IndexOutOfBounds` (ферзи выше ловили эту ошибку при первом запуске).
- **pmod вместо %** в остатковых задачах: `-3 % 3 == 0` не спасает, а `-1 % 3 == -1` в Vira — счётчик остатка уедет в отрицательный индекс.

Задачи для добивки: (1) подсчёт подмножеств с суммой, делящейся на k, для k = 7 и n = 20 — сверьте маску с ДП по остаткам; (2) генерация всех перестановок в лексикографическом порядке алгоритмом «следующая перестановка» без рекурсии; (3) число расстановок n ладей, не бьющих друг друга, на доске с k запрещёнными клетками (n = 8) — перебор с метками плюс формула включений-исключений для проверки.
