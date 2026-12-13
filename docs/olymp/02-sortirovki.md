# Сортировки

Встроенная функция `sort` закрывает большинство задач: она работает на месте для `dyn i64[]`, `dyn i32[]`, `dyn double[]` и `dyn str[]` (для строк — лексикографически). Но у неё нет компаратора, поэтому для нестандартных порядков нужны либо кодирование ключа, либо собственная сортировка. В этой странице — встроенная сортировка, сортировка подсчётом и сортировка слиянием с компаратором.

## Встроенная сортировка и двоичный поиск

`sort(a)` упорядочивает массив по возрастанию. Проверка корректности — монотонность после сортировки; поиск — встроенный `arr_binsearch` (возвращает индекс или `-1`) и собственный `lower_bound` на полуинтервале `[lo, hi)`.

```va
// Встроенная сортировка и двоичный поиск.
// sort(a) работает in-place для dyn i64[], dyn i32[], dyn double[] и dyn str[].
// arr_binsearch(a, x) возвращает индекс найденного элемента или -1.

int main() {
    dyn i64[] a = [9, -3, 7, 0, 9, -3, 2]
    sort(a)
    print("sorted:", a)

    // Проверка монотонности: a[i-1] <= a[i] для всех i
    bool ok = true
    for i in 1..len(a) {
        if (a[i - 1] > a[i]) { ok = false }
    }
    print("monotone:", ok)

    // Поиск существующих и отсутствующих значений
    print("binsearch(7):", arr_binsearch(a, 7), "binsearch(5):", arr_binsearch(a, 5))

    // lower_bound: первый индекс i, для которого a[i] >= x
    i64 lo = 0
    i64 hi = len(a)
    i64 x = 5
    while (lo < hi) {
        i64 mid = lo + (hi - lo) / 2
        if (a[mid] < x) {
            lo = mid + 1
        } else {
            hi = mid
        }
    }
    print("lower_bound(5) =", lo)

    if (!ok || arr_binsearch(a, 7) < 0 || lo != 4) { return 1 }
    return 0
}
```

```text
sorted: [-3, -3, 0, 2, 7, 9, 9]
monotone: 1
binsearch(7): 4 binsearch(5): -1
lower_bound(5) = 4
```

## Сортировка подсчётом

Когда значения лежат в узком диапазоне `[0, C)`, сортировка подсчётом делает работу за $O(n + C)$ времени и $O(C)$ памяти — быстрее любого сравнения на основе сравнений с их $O(n \log n)$. Считаем вхождения, затем восстанавливаем массив по порядку значений.

```va
// Сортировка подсчётом: значения в узком диапазоне [0, C).
// Сложность O(n + C) времени и O(C) памяти — не зависит от n по памяти.
// После подсчёта восстанавливаем отсортированный массив.

int main() {
    dyn i64[] a = [57, 32, 99, 5, 57, 0, 32, 5, 99, 57]
    i64 n = len(a)
    i64 C = 100

    dyn i64[] cnt = []
    for i in range(C) { push(cnt, 0) }
    for i in range(n) {
        cnt[a[i]] = cnt[a[i]] + 1
    }

    dyn i64[] sorted_a = []
    for v in range(C) {
        i64 k = cnt[v]
        while (k > 0) {
            push(sorted_a, v)
            k--
        }
    }

    print("counting sort:", sorted_a)

    // Самопроверка против встроенной сортировки
    dyn i64[] ref = []
    for i in range(n) { push(ref, a[i]) }
    sort(ref)
    bool ok = len(ref) == len(sorted_a)
    for i in range(n) {
        if (ref[i] != sorted_a[i]) { ok = false }
    }
    print("matches builtin sort:", ok)
    if (!ok) { return 1 }
    return 0
}
```

```text
counting sort: [0, 5, 5, 32, 32, 57, 57, 57, 99, 99]
matches builtin sort: 1
```

## Своя сортировка с компаратором: устойчивое слияние

Для произвольного порядка (пары «по x, при равенстве по y», структуры по нескольким полям) нужен компаратор. Делегат `delegate i64 Cmp(i64, i64)` позволяет передавать функцию сравнения аргументом; сравнение `cmp <= 0` в слиянии делает сортировку устойчивой. Тот же приём «пары одним числом» показан в примере: точка $(x, y)$ кодируется $x \cdot 100 + y$, и обычный `sort` упорядочивает её лексикографически.

```va
// Сортировка пары (ключ, значение) устойчивым слиянием с компаратором.
// В Vira нет sort с компаратором, поэтому:
//   1) свой merge sort с делегатом-компаратором — O(n log n), устойчивая;
//   2) трюк кодирования пары: упорядочить по (x, y) можно одним числом
//      x * BASE + y, если y гарантированно лежит в [0, BASE).

delegate i64 Cmp(i64 a, i64 b)

i64 cmp_asc(i64 x, i64 y) {
    return x - y
}

void merge_halves(dyn i64[] a, dyn i64[] buf, i64 lo, i64 mid, i64 hi, Cmp cmp) {
    i64 i = lo
    i64 j = mid
    i64 k = lo
    while (i < mid && j < hi) {
        // cmp <= 0 даёт устойчивость: левый элемент уходит раньше при равенстве
        if (cmp(a[i], a[j]) <= 0) {
            buf[k] = a[i]
            i++
        } else {
            buf[k] = a[j]
            j++
        }
        k++
    }
    while (i < mid) { buf[k] = a[i]; i++; k++ }
    while (j < hi) { buf[k] = a[j]; j++; k++ }
    for t in lo..hi {
        a[t] = buf[t]
    }
}

void merge_sort(dyn i64[] a, dyn i64[] buf, i64 lo, i64 hi, Cmp cmp) {
    if (hi - lo <= 1) { return }
    i64 mid = (lo + hi) / 2
    merge_sort(a, buf, lo, mid, cmp)
    merge_sort(a, buf, mid, hi, cmp)
    merge_halves(a, buf, lo, mid, hi, cmp)
}

int main() {
    // Точки как закодированные пары (x, y): точка -> x * 100 + y, y в [0, 100)
    // Сортируем по x, при равенстве x — по y.
    dyn i64[] pts = [305, 102, 307, 100, 5, 0, 5, 1]
    i64 n = len(pts)

    dyn i64[] buf = []
    for i in range(n) { push(buf, 0) }

    dyn i64[] work = []
    for i in range(n) { push(work, pts[i]) }
    merge_sort(work, buf, 0, n, cmp_asc)

    print("pairs sorted by (x, y):", work)

    // Самопроверка: ожидаемый порядок пар (0,0), (0,1), (0,5), (0,5),
    // (1,0), (1,2), (3,5), (3,7)
    dyn i64[] expect = [0, 1, 5, 5, 100, 102, 305, 307]
    bool ok = n == len(expect)
    for i in range(n) {
        if (work[i] != expect[i]) { ok = false }
    }
    print("pair order correct:", ok)
    if (!ok) { return 1 }
    return 0
}
```

```text
pairs sorted by (x, y): [0, 1, 5, 5, 100, 102, 305, 307]
pair order correct: 1
```

## Подводные камни

- **Компаратора у `sort` нет.** Порядок по двум ключам делают кодированием ключа в одно число (`end * 1000 + start`, `(x + OFF) * BASE + (y + OFF)`) — приём используется в [05](05-zhadnye.md) и [15](15-geometriya.md).
- **`swap(a[i], a[j])` — синтаксическая ошибка `VA101`.** Встроенные функции, меняющие свои аргументы (`swap`, `push`, `sort`), требуют переменную; обмен значений элементов пишите через временную переменную.
- **`arr_unique` сломан** в компиляторе v0.3.0: любой вызов генерирует некорректный LLVM IR (`VA404: LLVM IR parse error ... store ptr 0`). Дедупликацию делайте вручную: отсортируйте и уберите соседние дубликаты.
- **Пустые значения после `arr_unique`-подобных «умных» вызовов лучше перепроверять**: если встроенная функция ведёт себя подозрительно, сверяйте результат с `sort` и явным проходом.
