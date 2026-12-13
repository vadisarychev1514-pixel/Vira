# 03. Бинарный поиск и два указателя

**Цель.** Освоить бинарный поиск в двух ролях: поиск в отсортированном массиве (lower_bound/upper_bound) и поиск по ответу, когда проверка монотонна. Плюс метод двух указателей для задач на подотрезках. Это инструменты с самыми низкими «ценой входа и ценой ошибки» во всём олимпиадном арсенале — и самыми обидными ошибками на единицу.

**Уровень.** От школьных олимпиад к ICPC: уровень призера. На ICPC бинарный поиск по ответу — стандартный первый шаг в задачах «минимизируй максимум / максимизируй минимум».

**Входные ограничения.** Массив до 10^6 элементов; границы поиска по ответу — до 10^18 (логарифм всё равно съедает); значения элементов — до |10^18| в `i64`.

**Типы данных.** Индексы и границы — `i64`. Сумма в скользящем окне — `i64` для типовых ограничений (n до 10^6, значения до 10^12), но при значениях до 10^18 сумма окна выходит за `i64` — держите её в `i128` (`(i128)0` + каст слагаемых). Целевая сложность: O(log n) на запрос в отсортированном массиве, O(n log C) на поиск по ответу, O(n) на два указателя.

## Модель и инвариант

Состояние бинарного поиска — полуинтервал `[lo, hi)`. Инвариант lower_bound: «левее `lo` всё строго меньше x, начиная с `hi` — всё не меньше x». Каждая итерация строго сужает интервал, сохраняя инвариант; когда `lo == hi`, ответ найден. В поиске по ответу инвариант другой: «значение `lo` заведомо достижимо (проверка прошла), значение больше `hi` — заведомо нет»; шаг `mid = (lo + hi + 1) / 2` со сдвигом вверх гарантирует продвижение при схеме `lo = mid / hi = mid - 1`.

Главные грабли:

- **Переполнение середины.** `mid = (lo + hi) / 2` при границах порядка 10^18 переполняет `i64` ещё до деления. Пишите `mid = lo + (hi - lo) / 2`.
- **Направление округления.** Целочисленное деление округляет к нулю: `-7 / 2 == -3`. Для неотрицательных остатков используйте встроенную `pmod(a, m)`. В поиске по ответу на максимум нужен сдвиг вверх `mid = (lo + hi + 1) / 2`, иначе цикл зацикливается на паре `lo, lo+1`.
- **Границы.** Пустой массив: lower_bound возвращает 0, upper_bound 0 — это корректные ответы («вставить в начало»). Окно нулевой длины не может иметь сумму >= S, если S > 0 — ответ «не существует» надо кодировать (например, `-1`).
- **Вырожденные входы.** Все элементы равны x: count = n. Элемента нет: lb == ub. Окно с отрицательными числами теряет монотонность суммы — двух указателей там нет, нужны префиксные суммы (страница 04).

## Брутфорс на Python

Наивный уровень: линейные проходы вместо бисекции и полный перебор ответа для «коров». Это эталон, с которым сверяется быстрое решение на малых N.

```python
# Брутфорс: линейный поиск границ, перебор ответа, O(n^2) окно.
import random

def brute_lb(a, x):
    for i, v in enumerate(a):
        if v >= x:
            return i
    return len(a)

def brute_ub(a, x):
    for i, v in enumerate(a):
        if v > x:
            return i
    return len(a)

def brute_cow_distance(stalls, k):
    # максимальное d, при котором k коров размещаются: перебор всех d
    best = 0
    for d in range(1, stalls[-1] - stalls[0] + 1):
        taken, last = 1, stalls[0]
        for s in stalls[1:]:
            if s - last >= d:
                taken += 1
                last = s
        if taken >= k:
            best = d
    return best

def brute_min_window(a, S):
    n, best = len(a), -1
    for l in range(n):
        for r in range(l + 1, n + 1):
            if sum(a[l:r]) >= S:
                best = min(best, r - l) if best != -1 else r - l
    return best

def gen_tests():
    tests = [[], [5], [3, 3, 3], [1, 2, 4, 4, 4, 7, 9]]
    for _ in range(15):
        tests.append(sorted(random.randint(-8, 8) for _ in range(random.randint(0, 10))))
    return tests

for a in gen_tests():
    for x in range(-10, 11):
        assert brute_lb(a, x) == brute_ub(a, x) or a, (a, x)
        # lb <= ub всегда; на пустом оба равны 0
        assert brute_lb(a, x) <= brute_ub(a, x)
print("19 arrays x 21 values: lb/ub consistent")
assert brute_cow_distance([1, 2, 8, 9, 12, 16], 4) == 4
assert brute_min_window([2, 3, 1, 2, 4, 3], 7) == 2
print("cow distance and min window: brute answers confirmed")
```

## Норм алгос на Python

Оптимизированная версия: бисекция O(log n), поиск по ответу O(n log C), окно O(n). Сверка с брутфорсом на случайных тестах — та же пара «быстро против наивно», что и в Vira-программах.

```python
# Норм алгос: бисекция, бинарный поиск по ответу, окно за O(n).
import random

def brute_lb(a, x):                # эталон из предыдущего блока
    for i, v in enumerate(a):
        if v >= x:
            return i
    return len(a)

def brute_ub(a, x):
    for i, v in enumerate(a):
        if v > x:
            return i
    return len(a)

def brute_cow_distance(stalls, k):
    best = 0
    for d in range(1, stalls[-1] - stalls[0] + 1):
        taken, last = 1, stalls[0]
        for s in stalls[1:]:
            if s - last >= d:
                taken += 1
                last = s
        if taken >= k:
            best = d
    return best

def brute_min_window(a, S):
    n, best = len(a), -1
    for l in range(n):
        for r in range(l + 1, n + 1):
            if sum(a[l:r]) >= S:
                best = min(best, r - l) if best != -1 else r - l
    return best

def lb(a, x):                      # первый индекс с a[i] >= x
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2  # без (lo+hi)//2 — гигиена переполнения
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo

def ub(a, x):                      # первый индекс с a[i] > x
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] <= x: lo = mid + 1
        else: hi = mid
    return lo

def cow_distance(stalls, k):       # поиск по ответу: O(n log C)
    def can(d):
        taken, last = 1, stalls[0]
        for s in stalls[1:]:
            if s - last >= d:
                taken += 1
                last = s
        return taken >= k
    lo, hi = 1, stalls[-1] - stalls[0]
    while lo < hi:
        mid = (lo + hi + 1) // 2   # сдвиг вверх для поиска максимума
        if can(mid): lo = mid
        else: hi = mid - 1
    return lo if can(lo) else 0

def min_window(a, S):              # два указателя: O(n)
    best, s, left = -1, 0, 0
    for right, v in enumerate(a):
        s += v
        while s - a[left] >= S:
            s -= a[left]; left += 1
        if s >= S:
            w = right - left + 1
            best = w if best == -1 or w < best else best
    return best

random.seed(42)
for _ in range(300):
    a = sorted(random.randint(-50, 50) for _ in range(random.randint(0, 20)))
    x = random.randint(-60, 60)
    assert lb(a, x) == brute_lb(a, x) and ub(a, x) == brute_ub(a, x), (a, x)
for _ in range(50):
    stalls = sorted(random.randint(0, 40) for _ in range(random.randint(2, 8)))
    k = random.randint(2, len(stalls))
    assert cow_distance(stalls, k) == brute_cow_distance(stalls, k), (stalls, k)
for _ in range(50):
    a = [random.randint(0, 6) for _ in range(random.randint(1, 12))]
    S = random.randint(1, 15)
    assert min_window(a, S) == brute_min_window(a, S), (a, S)
print("400 random tests: fast == brute")
```

Почему лучше перебора: запрос в отсортированном массиве — микросекунды вместо линейного прохода; поиск по ответу — ~60 проверок вместо перебора 10^18 значений d; окно — один проход вместо O(n^2) подотрезков.

## Итог на Vira

Программа объединяет lower_bound/upper_bound на полуинтервале и бинарный поиск по ответу («агрессивные коровы»); каждая проверка снабжена самоконтролем:

```va
// Бинарный поиск по отсортированному массиву (нижняя и верхняя границы)
// и бинарный поиск по ответу («агрессивные коровы»).

// Первый индекс i, для которого a[i] >= x. Полуинтервал [lo, hi).
i64 lower_bound(dyn i64[] a, i64 x) {
    i64 lo = 0
    i64 hi = len(a)
    while (lo < hi) {
        i64 mid = lo + (hi - lo) / 2
        if (a[mid] < x) { lo = mid + 1 } else { hi = mid }
    }
    return lo
}

// Первый индекс i, для которого a[i] > x.
i64 upper_bound(dyn i64[] a, i64 x) {
    i64 lo = 0
    i64 hi = len(a)
    while (lo < hi) {
        i64 mid = lo + (hi - lo) / 2
        if (a[mid] <= x) { lo = mid + 1 } else { hi = mid }
    }
    return lo
}

// Можно ли расставить k коров по стойлам coords на расстоянии >= d?
bool can_place(dyn i64[] coords, i64 k, i64 d) {
    i64 taken = 1
    i64 last = coords[0]
    for i in 1..len(coords) {
        if (coords[i] - last >= d) {
            taken++
            last = coords[i]
        }
    }
    return taken >= k
}

int main() {
    dyn i64[] a = [1, 2, 4, 4, 4, 7, 9]
    // Число элементов <= x: upper_bound; число элементов == x: ub - lb
    i64 lb4 = lower_bound(a, 4)
    i64 ub4 = upper_bound(a, 4)
    print("lb(4) =", lb4, "ub(4) =", ub4, "count(4) =", ub4 - lb4)

    // Бинарный поиск по ответу: максимальный d, при котором коровы размещаются
    dyn i64[] stalls = [1, 2, 8, 9, 12, 16]
    i64 k = 4
    i64 lo = 1
    i64 hi = 100
    while (lo < hi) {
        i64 mid = (lo + hi + 1) / 2
        if (can_place(stalls, k, mid)) { lo = mid } else { hi = mid - 1 }
    }
    print("max min-distance for 4 cows =", lo)

    // Контроль: lb/ub на отсутствующем элементе
    if (lower_bound(a, 5) != 5 || upper_bound(a, 5) != 5) { return 1 }
    if (lb4 != 2 || ub4 != 5 || ub4 - lb4 != 3) { return 1 }
    // Ответ для коров: позиции 1, 8, 12, 16 с шагами 7, 4, 4 -> d = 4
    if (lo != 4) { return 1 }
    return 0
}
```

```text
lb(4) = 2 ub(4) = 5 count(4) = 3
max min-distance for 4 cows = 4
```

Две детали реализации: `mid = lo + (hi - lo) / 2` не переполняется даже на границах порядка 10^18, а в поиске по ответу `mid = (lo + hi + 1) / 2` — сдвиг вверх, чтобы цикл при схеме `lo = mid / hi = mid - 1` гарантированно продвигался.

Метод двух указателей: минимальное окно с суммой не меньше S и слияние двух отсортированных массивов:

```va
// Метод двух указателей: два классических приёма.
//   1) Минимальная длина окна с суммой >= S на неотрицательных числах:
//      правый указатель расширяет окно, левый — сжимает, пока инвариант держится.
//   2) Слияние двух отсортированных массивов за O(n + m).

i64 min_window_sum(dyn i64[] a, i64 S) {
    i64 n = len(a)
    i64 best = -1
    i64 sum = 0
    i64 left = 0
    for right in range(n) {
        sum += a[right]
        while (sum - a[left] >= S) {
            sum -= a[left]
            left++
        }
        if (sum >= S) {
            i64 window = right - left + 1
            if (best == -1 || window < best) { best = window }
        }
    }
    return best
}

void merge_two(dyn i64[] x, dyn i64[] y, dyn i64[] out) {
    i64 i = 0
    i64 j = 0
    while (i < len(x) || j < len(y)) {
        bool take_x = false
        if (i < len(x) && j < len(y)) {
            take_x = x[i] <= y[j]
        } elif (i < len(x)) {
            take_x = true
        }
        if (take_x) {
            push(out, x[i])
            i++
        } else {
            push(out, y[j])
            j++
        }
    }
}

int main() {
    dyn i64[] a = [2, 3, 1, 2, 4, 3]
    i64 w = min_window_sum(a, 7)
    print("min window sum >= 7:", w)

    dyn i64[] x = [1, 3, 5, 7]
    dyn i64[] y = [2, 4, 6, 8, 10]
    dyn i64[] merged = []
    merge_two(x, y, merged)
    print("merged:", merged)

    // Самопроверка: окно [4, 3] длины 2; слияние даёт точную последовательность
    dyn i64[] expect = [1, 2, 3, 4, 5, 6, 7, 8, 10]
    bool ok = (w == 2) && len(merged) == len(expect)
    for i in range(len(expect)) {
        if (merged[i] != expect[i]) { ok = false }
    }
    if (!ok) { return 1 }
    return 0
}
```

```text
min window sum >= 7: 2
merged: [1, 2, 3, 4, 5, 6, 7, 8, 10]
```

Проверка границ: при значениях элементов до 10^18 сумма окна из 10^6 элементов не помещается в `i64` — держите `sum` в `i128` (`i128 sum = (i128)0` и `sum += a[right]`), логика не меняется.

## Грабли и задачи

Частые ошибки при переносе с Python на Vira:

- **`mid = (lo + hi) / 2` переполняется.** Python не переполняется никогда; Vira — честно. Только `lo + (hi - lo) / 2` для бисекции; в поиске по ответу — `(lo + hi + 1) / 2`, где сумма тоже может переполнить: при границах до 10^18 считайте границы в `i128` или сдвигайте по частям.
- **Деление округляет к нулю**: `-7 / 2 == -3`, а не `-4`. Для «математического» остатка — `pmod(a, m)`.
- **Окно с отрицательными числами** не монотонно по сумме — приём двух указателей там неприменим; используйте префиксные суммы и дерево отрезков. Python-прототип на отрицательных числах даст «почти верный» ответ — тестируйте генератором с отрицательными значениями.
- **`while (lo < hi)` против `while (lo <= hi)`.** Форма полуинтервала `[lo, hi)` не оставляет шансов на вечный цикл при выдержанном инварианте; формы с `lo <= hi` чаще порождают ошибки на единицу. Переносите шаблон целиком, не смешивая стили.
- **Пустой массив в `can_place`** обращается к `coords[0]` — рантайм-ошибка `VA414`. Если пустой вход возможен, проверьте `len(coords) == 0` до цикла.
- **`swap(a[i], a[j])` — `VA101`**: обмен только через временную переменную.

Задачи для добивки:

1. Дан отсортированный массив с повторами: за O(log n) ответить, сколько раз встречается x, и найти любой индекс за пределами `[lb, ub)`. Сверить с брутфорсом на малых N.
2. «Кровельный дренаж»: даны высоты, найти максимальную воду между стенками (задача о контейнере) двумя указателями за O(n). Эталон для `[1, 8, 6, 2, 5, 4, 8, 3, 7]` — 49.
3. Бинарный поиск по ответу: минимальная ёмкость бака, чтобы проехать маршрут с заправками (проверка — жадный проход). Границы поиска до 10^18 — проверить отсутствие переполнения в `mid`.
