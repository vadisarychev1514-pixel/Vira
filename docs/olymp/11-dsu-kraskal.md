# DSU и минимальный остов

## Цель и уровень

Система непересекающихся множеств (DSU) со сжатием путей и объединением по рангу — структура с амортизированной стоимостью операции O(alpha(n)), практически константой. На ней стоит алгоритм Краскала: сортируем рёбра по весу и берём те, что соединяют разные компоненты. Прим O(n^2) ниже служит перекрёстным эталоном. Школьная лестница: «кто с кем в одной команде» (компоненты) — муниципальный этап, минимальный остов — региональный, оффлайн-обработка запросов через DSU — финал Всероссийской. В терминах ICPC: DSU + Краскал — база дивизиона 3 и вход в дивизион 2, уровень призёра региона; связка «DSU + обратный ход времени» — минимум победителя.

| Вариант | Типичные ограничения | Целевая сложность | Типы |
|---|---|---|---|
| Краскал + DSU | n, m до 2e5, веса до 1e9 | O(m log m) | i64 |
| Прим по матрице (эталон) | n до 3e3, плотный граф | O(n^2) | i64 |

Типы данных: сумма весов до `m * 1e9 = 2e14` — `i64` с запасом (9.2e18). Кодировка веса `w * m + i` даёт до `1e9 * 2e5 = 2e14` — тоже влезает. При весах до 1e15 кодировка переезжает на сортировку слиянием с компаратором (см. [02](02-sortirovki.md)) или на `i128`; `bi` не требуется.

## Модель и инвариант

Состояние — массивы `p[]` (родитель; корень дерева является представителем множества) и `rank[]`. Инвариант DSU: множество задаётся его корнем; `find` возвращает корень, а сжатие пути пополам `p[x] = p[p[x]]` представителей не меняет — только укорачивает пути для будущих запросов. Объединение по рангу вешает низкое дерево на высокое, поэтому глубина растёт логарифмически даже без сжатия.

Инвариант Краскала (лемма о безопасном ребре): в момент обработки веса w все уже взятые рёбра образуют минимальный остовный лес подграфа из рёбер веса меньше w. Поэтому ребро, соединяющее две разные компоненты, всегда безопасно взять, а ребро внутри одной — всегда лишнее.

Главные грабли:

- **Обмен значений.** `swap(rank[ra], rank[rb])` в Vira не компилируется (VA101 — встроенной функции нужны переменные, а не элементы массива): только временная переменная.
- **Переполнение кодировки** `w * m + i` при больших весах (см. таблицу выше) — кодировка молча переполняется и сортировка ломается.
- **Несвязный граф.** Краскал возьмёт меньше `n - 1` рёбер — это не сбой, а способ детектировать несвязность; проверка `taken == n - 1` обязательна.
- **Вырожденные входы:** одна вершина (остов веса 0 из 0 рёбер), петли (пропускаются DSU сами), кратные рёбра (берётся минимальное, остальные отсекутся как дубликаты).

## Брутфорс на Python

Перебор всех подмножеств из `n - 1` рёбер: любой остов содержит ровно `n - 1` рёбер, поэтому подмножества других размеров проверять не нужно — это и делает перебор возможным хотя бы на крошечных m. Связность — наивным обходом, без DSU. Генератор подмешивает несвязные графы, петли и кратные рёбра.

```python
# Брутфорс: перебор всех (n-1)-подмножеств рёбер + наивная проверка
# связности обходом. Генератор ловит несвязные графы, петли и кратные рёбра.
import itertools, random

random.seed(20261213)

def connected(n, picked):
    if n <= 1:
        return True
    adj = [[] for _ in range(n)]
    for u, v, w in picked:
        if u != v:                     # петля в остове бессмысленна
            adj[u].append(v)
            adj[v].append(u)
    seen = [False] * n
    seen[0] = True
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    return all(seen)

def mst_bruteforce(n, edges):
    if n <= 1:
        return 0
    best = None
    for comb in itertools.combinations(range(len(edges)), n - 1):
        picked = [edges[i] for i in comb]
        if connected(n, picked):
            w = sum(e[2] for e in picked)
            if best is None or w < best:
                best = w
    return best                        # None — остова не существует

def mst_kruskal_naive(n, edges):
    # «наивный» Краскал для сверки: сортировка + поиск корня циклом
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total, taken = 0, 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
            taken += 1
    return total if taken == n - 1 else None

# Ручные крайние случаи
assert mst_bruteforce(1, []) == 0                          # одна вершина
assert mst_bruteforce(2, [(0, 0, 5)]) is None              # только петля
assert mst_bruteforce(3, [(0, 1, 2), (0, 1, 9)]) is None   # вершина 2 изолирована
assert mst_bruteforce(2, [(0, 1, 4), (0, 1, 1)]) == 1      # кратные: минимальное
print("ручные крайние случаи: OK")

mismatch = 0
forest_seen = 0
for t in range(200):
    n = random.randint(1, 5)
    m = random.randint(0, 8)
    edges = [(random.randrange(n), random.randrange(n), random.randint(1, 20))
             for _ in range(m)]
    slow = mst_bruteforce(n, edges)
    fast = mst_kruskal_naive(n, edges)
    if slow != fast:
        mismatch += 1
    if fast is None:
        forest_seen += 1
assert mismatch == 0
print("случайные графы: 200 прогонов, расхождений 0,",
      "графов без остова:", forest_seen)
```

## Норм алгос на Python

DSU со сжатием путей и рангами: O(m log m) — доминирует сортировка рёбер, сами объединения почти бесплатны; память O(n + m). Против перебора C(m, n-1) подмножеств (для m = 40 это уже триллионы вариантов) Краскал линейно-логарифмический. Для плотных графов удобен Прим по матрице смежности: при m ~ n^2 его O(n^2) выигрывает у сортировки m рёбер.

```python
# Оптимизация: DSU (сжатие путей пополам + ранги) и Краскал.
# Сверка с Примом O(n^2) на случайных связных графах; затем прогон
# Краскала на графе конкурсного размера.
import random

random.seed(20261213)

class DSU:
    def __init__(self, n):
        self.p = list(range(n))
        self.rank = [0] * n

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]   # сжатие пути пополам
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True

def kruskal(n, edges):
    dsu = DSU(n)
    total, taken = 0, 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if dsu.union(u, v):
            total += w
            taken += 1
    return total if taken == n - 1 else None

def connected_random(n, rng):
    # связный граф: остовное дерево + случайные лишние рёбра
    edges = [(rng.randrange(v), v, rng.randint(1, 100)) for v in range(1, n)]
    extra = rng.randint(0, n)
    for _ in range(extra):
        edges.append((rng.randrange(n), rng.randrange(n), rng.randint(1, 100)))
    return edges

def prim_dense(n, edges):
    INF = float("inf")
    w = [[INF] * n for _ in range(n)]
    for u, v, c in edges:
        if c < w[u][v]:
            w[u][v] = w[v][u] = c
    best = [INF] * n
    best[0] = 0
    in_tree = [False] * n
    total = 0
    for _ in range(n):
        v = min((u for u in range(n) if not in_tree[u]), key=lambda u: best[u])
        in_tree[v] = True
        total += best[v]
        for u in range(n):
            if not in_tree[u] and w[v][u] < best[u]:
                best[u] = w[v][u]
    return total

for t in range(300):
    n = random.randint(2, 8)
    edges = connected_random(n, random)
    assert kruskal(n, edges) == prim_dense(n, edges), (n, edges)

n = 3000
edges = connected_random(n, random)
print("kruskal на n=3000 (остов +", len(edges) - (n - 1), "лишних рёбер): вес остова",
      kruskal(n, edges))
print("сверка с Примом на 300 связных графах: OK")
```

## Итог на Vira

Краскал сортирует рёбра кодировкой `weight * m + i` (вес первичен, номер ребра — тайбрейкер), обмен рангов — через временную переменную. Самопроверка: вес остова Краскала сверяется с алгоритмом Прима O(n^2), плюс проверка `taken == n - 1`.

```va
// DSU (сжатие путей + объединение по рангу) и минимальный остов Краскала.
// Рёбра сортируем кодировкой weight * m + i (устойчивость по номеру ребра).
// Самопроверка: вес остова Краскала сверяется с алгоритмом Прима O(n^2).

i64 dsu_find(dyn i64[] p, i64 x) {
    while (p[x] != x) {
        p[x] = p[p[x]]   // сжатие пути пополам
        x = p[x]
    }
    return x
}

bool dsu_union(dyn i64[] p, dyn i64[] rank, i64 a, i64 b) {
    i64 ra = dsu_find(p, a)
    i64 rb = dsu_find(p, b)
    if (ra == rb) { return false }
    if (rank[ra] < rank[rb]) { i64 t = ra; ra = rb; rb = t }
    p[rb] = ra
    if (rank[ra] == rank[rb]) { rank[ra]++ }
    return true
}

int main() {
    // Неориентированный взвешенный граф, 7 вершин, 9 рёбер
    i64 n = 7
    dyn i64[] eu = [0, 0, 1, 1, 2, 3, 3, 4, 5]
    dyn i64[] ev = [1, 2, 2, 3, 3, 4, 5, 5, 6]
    dyn i64[] ew = [7, 5, 8, 9, 5, 15, 6, 8, 9]
    i64 m = len(eu)

    // Краскал: сортируем рёбра по весу кодировкой w * m + i
    dyn i64[] order = []
    for i in range(m) {
        push(order, ew[i] * m + i)
    }
    sort(order)

    dyn i64[] p = []
    dyn i64[] rank = []
    for i in range(n) { push(p, i); push(rank, 0) }

    i64 mst_weight = 0
    i64 taken = 0
    for i in range(m) {
        i64 idx = order[i] % m
        if (dsu_union(p, rank, eu[idx], ev[idx])) {
            mst_weight += ew[idx]
            taken++
        }
    }
    print("kruskal MST weight:", mst_weight, "edges taken:", taken)

    // Прим O(n^2): на каждом шаге берём минимальное ребро из дерева наружу
    dyn i64[] in_tree = []
    for i in range(n) { push(in_tree, 0) }
    dyn i64[] best = []
    for i in range(n) { push(best, 1000000000) }
    best[0] = 0
    i64 prim_weight = 0
    for step in range(n) {
        i64 v = -1
        for u in range(n) {
            if (in_tree[u] == 0 && (v == -1 || best[u] < best[v])) { v = u }
        }
        in_tree[v] = 1
        prim_weight += best[v]
        for j in range(m) {
            i64 a = eu[j]
            i64 b = ev[j]
            i64 w = ew[j]
            if (a == v && in_tree[b] == 0 && w < best[b]) { best[b] = w }
            if (b == v && in_tree[a] == 0 && w < best[a]) { best[a] = w }
        }
    }
    print("prim MST weight:", prim_weight)

    if (taken != n - 1) { return 1 }
    if (mst_weight != prim_weight || mst_weight != 40) { return 1 }
    return 0
}
```

```text
kruskal MST weight: 40 edges taken: 6
prim MST weight: 40
```

Совпадение весов двух независимых алгоритмов — надёжнее любого отдельного теста: чтобы оба ошиблись одинаково, нужно две разные ошибки.

## Грабли и задачи

Перенос с Python на Vira:

- Питоновский класс DSU → верхнеуровневые функции с параметрами: `dsu_find(p, x)`, `dsu_union(p, rank, a, b)`; динамические массивы передаются по ссылке, изменения видны снаружи.
- `swap(rank[ra], rank[rb])` — ошибка VA101: только временная переменная `t`, как в программе выше.
- Сортировка с ключом `key=lambda e: e[2]` → кодировка `w * m + i` или собственная сортировка слиянием с компаратором (см. [02](02-sortirovki.md)).
- `Dict` с нестроковыми ключами в Vira падает — любые таблицы «вершина → представитель» держите массивами, а не Dict.
- Вложенных функций нет: `find` из питоновского блока становится `dsu_find` на верхнем уровне с `p` параметром.

Задачи для добивки:

1. Обратный ход: рёбра только удаляются, запросы «сколько компонент» — обработайте удаления в обратном порядке как объединения (оффлайн DSU). Сверьте счётчик компонент с числом корней `p[i] == i`.
2. Второй по весу остов: по построенному остову для каждого невзятого ребра `(u, v, w)` найдите максимальное ребро на пути u-v в дереве и проверьте замену; ответ — минимум по всем заменам.
3. Размеры компонент онлайн: храните вместо ранга размер множества; при объединении большее дерево поглощает меньшее, размер обновляется суммой. Сверьте размеры после серии объединений с подсчётом по одному.
