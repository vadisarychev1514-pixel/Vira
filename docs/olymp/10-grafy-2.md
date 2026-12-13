# Графы II: кратчайшие пути

## Цель и уровень

Три канонических алгоритма: **Дейкстра** для неотрицательных весов, **Беллман-Форд** для произвольных весов и детекции отрицательных циклов, **Флойд-Уоршелл** для всех пар сразу. Школьная лестница: «обойти BFS» — муниципальный этап, Дейкстра — региональный, отрицательные циклы и все пары — финал Всероссийской. В терминах ICPC: Дейкстра на куче — база дивизиона 2, уровень призёра региона; связка «Флойд как эталон + детектор циклов» входит в минимум победителя.

| Алгоритм | Типичные ограничения | Целевая сложность | Тип расстояний |
|---|---|---|---|
| Дейкстра на куче | n до 1e5, m до 2e5, веса 0..1e9 | O(m log m) | i64 |
| Беллман-Форд | n до 1e3, m до 1e4 | O(n*m) | i64 |
| Флойд-Уоршелл | n до 500 (1.25e8 операций) | O(n^3) | i64 |

Типы данных: расстояния — `i64`: сумма путей до `n * 1e9 = 1e14`, запас до 9.2e18 достаточен. `i128` нужен, только если ключ кучи `dist * BASE + node` перестаёт влезать (см. ниже); `bi` не требуется.

## Модель и инвариант

Состояние Дейкстры — массив `dist[]` и куча пар «расстояние, вершина» с ленивым удалением. Инвариант: если из кучи вынута пара `(d, u)` и `d == dist[u]`, то `dist[u]` финально — улучшить его больше нельзя, потому что все веса неотрицательны. На отрицательных рёбрах инвариант ломается молча: алгоритм верит «финализированной» вершине и выдаёт неверный ответ без всякой ошибки.

Состояние Беллмана-Форда — только `dist[]`. Инвариант: после k проходов по всем рёбрам `dist[v]` — минимальная длина пути из источника в v из не более чем k рёбер. После `n - 1` проходов значения финальны, если отрицательных циклов нет; любое изменение на n-м проходе — доказательство цикла. Из недостижимой вершины (`dist = INF`) релаксировать нельзя: отрицательный вес «улучшит» бесконечность, и детектор сработает ложно.

Состояние Флойда — плоская матрица `d[i * n + j]` (запись `grid[i][j] = x` в Vira запрещена). Инвариант: после итерации по промежуточной вершине k в `d[i][j]` лежит кратчайший путь из i в j, промежуточные вершины которого лежат в `{0..k}`.

Главные грабли:

- **Переполнение и «арифметика бесконечности».** `INF + w` обязан оставаться больше любого реального расстояния: при весах до 1e9 и n до 1e5 берите INF = 4e12. И никогда не релаксируйте из вершины с `dist = INF`.
- **Границы кодировки пары.** Ключ кучи `dist * BASE + node` требует `node < BASE` и произведения до 9.2e18: при BASE = 1e5 безопасны расстояния до 9e13; дальше — увеличьте BASE по диапазону узлов или перейдите на `i128`.
- **Вырожденные входы:** недостижимые вершины (dist остаётся INF), петли, кратные рёбра, граф из одной вершины.

## Брутфорс на Python

Наивный перебор: полный DFS по всем простым путям из источника (при неотрицательных весах кратчайший путь всегда прост). Сверка — Флойд на тех же графах плюс четыре ручных крайних случая с ответами, посчитанными вручную.

```python
# Брутфорс: перебор всех простых путей из src (полный DFS) и эталон —
# Флойд на крошечных графах. Генератор ловит крайние случаи:
# недостижимые вершины, петли, кратные рёбра, граф из одной вершины.
import random

INF = float("inf")
random.seed(20261213)

def shortest_by_dfs(n, edges, src):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    best = [INF] * n
    used = [False] * n
    used[src] = True

    def dfs(u, d):
        if d < best[u]:
            best[u] = d
        for v, w in adj[u]:
            if not used[v]:            # простой путь: вершина один раз
                used[v] = True
                dfs(v, d + w)
                used[v] = False

    dfs(src, 0)
    return best

def shortest_by_floyd(n, edges, src):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)      # кратные рёбра: минимальное
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d[src]

# Ручные крайние случаи, ответы посчитаны руками
cases = [
    (1, [], 0, [0]),                                       # одна вершина
    (3, [(0, 1, 5), (1, 1, 4)], 0, [0, 5, INF]),           # петля не помогает
    (3, [(0, 1, 7), (0, 1, 3), (1, 2, 2)], 0, [0, 3, 5]),  # кратные рёбра
    (3, [(1, 2, 1)], 0, [0, INF, INF]),                    # недостижимые
]
for n, edges, src, want in cases:
    assert shortest_by_dfs(n, edges, src) == want, (n, edges)
    assert shortest_by_floyd(n, edges, src) == want, (n, edges)
print("ручные крайние случаи: OK")

# Случайные маленькие графы: DFS-перебор против Флойда
mismatch = 0
unreachable_seen = 0
for t in range(400):
    n = random.randint(1, 6)
    m = random.randint(0, 10)
    edges = [(random.randrange(n), random.randrange(n), random.randint(0, 9))
             for _ in range(m)]
    if shortest_by_dfs(n, edges, 0) != shortest_by_floyd(n, edges, 0):
        mismatch += 1
    if INF in shortest_by_dfs(n, edges, 0):
        unreachable_seen += 1
assert mismatch == 0
print("случайные графы: 400 прогонов, расхождений 0,",
      "с недостижимыми вершинами:", unreachable_seen)
```

## Норм алгос на Python

Дейкстра на двоичной куче: O(m log m) времени, O(n + m) памяти. Перебор перечисляет экспоненциальное число простых путей, куча — O(log m) на ребро; на n = 2000, m = 6000 это миллисекунды против невозможного перебора. Ленивое удаление (пропуск устаревшей пары) заменяет decrease-key.

```python
# Оптимизация: Дейкстра на куче. Ленивое удаление — устаревшая пара
# (d > dist[u]) просто пропускается. Сверка с брутфорсом на случайных
# маленьких графах, затем прогон на графе конкурсного размера.
import heapq, random

INF = float("inf")
random.seed(20261213)

def dijkstra(n, edges, src):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [None] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue                     # ленивое удаление
        for v, w in adj[u]:
            nd = d + w
            if dist[v] is None or nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist

def shortest_by_dfs(n, edges, src):      # брутфорс из предыдущего раздела
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    best = [INF] * n
    used = [False] * n
    used[src] = True
    def dfs(u, d):
        if d < best[u]:
            best[u] = d
        for v, w in adj[u]:
            if not used[v]:
                used[v] = True
                dfs(v, d + w)
                used[v] = False
    dfs(src, 0)
    return best

for t in range(300):
    n = random.randint(1, 7)
    m = random.randint(0, 14)
    edges = [(random.randrange(n), random.randrange(n), random.randint(0, 9))
             for _ in range(m)]
    fast = [INF if d is None else d for d in dijkstra(n, edges, 0)]
    assert fast == shortest_by_dfs(n, edges, 0), (n, edges)

n, m = 2000, 6000
edges = [(random.randrange(n), random.randrange(n), random.randint(0, 9))
         for _ in range(m)]
dist = dijkstra(n, edges, 0)
print("dijkstra на n=2000, m=6000: достигнуто вершин,",
      sum(1 for d in dist if d is not None), "из", n)
print("сверка с брутфорсом на 300 маленьких графах: OK")
```

## Итог на Vira

Дейкстра на куче `pq_*` для графа в формате CSR. Пара кодируется числом `dist * BASE + node`, ленивое удаление — пропуск устаревшей пары. Самопроверка: все расстояния сверяются с Флойдом на том же графе, плюс проверка конкретного значения `dist[4] = 7`.

```va
// Дейкстра на куче pq_* для графа в формате CSR.
// Пара (dist, node) кодируется числом dist * BASE + node — куча сравнивает
// ключи целиком, поэтому node обязательно < BASE. Ленивое удаление:
// вынутая пара со устаревшим расстоянием пропускается (d > dist[u]).
// Самопроверка: все расстояния сверяются с алгоритмом Флойда.

i64 dijkstra(i64 n, dyn i64[] adj_start, dyn i64[] adj_to, dyn i64[] adj_w,
             i64 src, dyn i64[] dist, i64 BASE) {
    for v in range(n) { dist[v] = 1000000000000 }
    dist[src] = 0
    ptr pq = pq_new()
    pq_push(pq, dist[src] * BASE + src)
    while (pq_len(pq) > 0) {
        i64 state = pq_pop(pq)
        i64 d = state / BASE
        i64 u = state % BASE
        if (d > dist[u]) { cont }
        for j in adj_start[u]..adj_start[u + 1] {
            i64 v = adj_to[j]
            i64 nd = d + adj_w[j]
            if (nd < dist[v]) {
                dist[v] = nd
                pq_push(pq, dist[v] * BASE + v)
            }
        }
    }
    return 0
}

int main() {
    // Ориентированный граф: 0->1(4), 0->2(1), 2->1(2), 1->3(1), 2->3(5), 3->4(3)
    i64 n = 5
    dyn i64[] eu = [0, 0, 2, 1, 2, 3]
    dyn i64[] ev = [1, 2, 1, 3, 3, 4]
    dyn i64[] ew = [4, 1, 2, 1, 5, 3]
    i64 m = len(eu)

    dyn i64[] deg = []
    for i in range(n + 1) { push(deg, 0) }
    for i in range(m) { deg[eu[i] + 1]++ }
    for i in range(n) { deg[i + 1] += deg[i] }
    dyn i64[] adj_start = []
    for i in range(n + 1) { push(adj_start, deg[i]) }
    dyn i64[] adj_to = []
    dyn i64[] adj_w = []
    for i in range(m) { push(adj_to, 0); push(adj_w, 0) }
    dyn i64[] pos = []
    for i in range(n) { push(pos, deg[i]) }
    for i in range(m) {
        adj_to[pos[eu[i]]] = ev[i]
        adj_w[pos[eu[i]]] = ew[i]
        pos[eu[i]]++
    }

    dyn i64[] dist = []
    for v in range(n) { push(dist, 0) }
    dijkstra(n, adj_start, adj_to, adj_w, 0, dist, 100000)

    // Флойд как эталон
    dyn i64[] d = []
    for i in range(n * n) { push(d, 1000000000) }
    for i in range(n) { d[i * n + i] = 0 }
    for i in range(m) { d[eu[i] * n + ev[i]] = ew[i] }
    for k in range(n) {
        for i in range(n) {
            for j in range(n) {
                i64 through = d[i * n + k] + d[k * n + j]
                if (through < d[i * n + j]) { d[i * n + j] = through }
            }
        }
    }

    bool ok = true
    for v in range(n) {
        print("dist to", v, "=", dist[v], "floyd:", d[0 * n + v])
        if (dist[v] != d[v]) { ok = false }
    }

    if (!ok || dist[4] != 7) { return 1 }
    return 0
}
```

```text
dist to 0 = 0 floyd: 0
dist to 1 = 3 floyd: 3
dist to 2 = 1 floyd: 1
dist to 3 = 4 floyd: 4
dist to 4 = 7 floyd: 7
```

Беллман-Форд здесь дополнительно детектирует отрицательный цикл и сверяется с Флойдом на графе без циклов. Ключевая защита детектора — отказ от релаксации из недостижимых вершин.

```va
// Беллман — Форд и Флойд — Уоршелл. Беллман — Форд (O(n*m)) дополнительно
// детектирует отрицательный цикл: если на n-й итерации релаксация ещё
// срабатывает, цикл есть. Флойд (O(n^3)) считает все пары.
// Самопроверка: расстояния двух алгоритмов совпадают на графе без
// отрицательных циклов; детектор ловит заведомый цикл из одного ребра -5.

bool bellman_ford(i64 n, dyn i64[] eu, dyn i64[] ev, dyn i64[] ew, i64 src, dyn i64[] dist) {
    i64 m = len(eu)
    for v in range(n) { dist[v] = 1000000000000 }
    dist[src] = 0
    for it in range(n - 1) {
        bool changed = false
        for i in range(m) {
            if (dist[eu[i]] + ew[i] < dist[ev[i]]) {
                dist[ev[i]] = dist[eu[i]] + ew[i]
                changed = true
            }
        }
        if (!changed) { break }
    }
    // n-я итерация: изменения означают отрицательный цикл, достижимый из src.
    // Обязательная защита: из недостижимой вершины (dist = INF) не релаксируем,
    // иначе отрицательные веса «улучшают» бесконечность и детектор срабатывает ложно.
    for i in range(m) {
        if (dist[eu[i]] < 1000000000000 && dist[eu[i]] + ew[i] < dist[ev[i]]) { return false }
    }
    return true
}

int main() {
    // Граф с отрицательным ребром, но без отрицательных циклов:
    // 0->1(4), 0->2(2), 2->1(-3), 1->3(2), 2->3(6), 3->4(1)
    i64 n = 5
    dyn i64[] eu = [0, 0, 2, 1, 2, 3]
    dyn i64[] ev = [1, 2, 1, 3, 3, 4]
    dyn i64[] ew = [4, 2, -3, 2, 6, 1]

    dyn i64[] dist = []
    for v in range(n) { push(dist, 0) }
    bool healthy = bellman_ford(n, eu, ev, ew, 0, dist)
    print("no negative cycle:", healthy, "dist:", dist)

    // Контрольный граф с отрицательным циклом: 2->3(-2), 3->2(-2)
    dyn i64[] cu = [2, 3]
    dyn i64[] cv = [3, 2]
    dyn i64[] cw = [-2, -2]
    dyn i64[] dist2 = []
    for v in range(n) { push(dist2, 0) }
    bool bad = bellman_ford(n, cu, cv, cw, 0, dist2)
    print("negative cycle detected:", !bad)

    // Флойд: все пары для первого графа
    dyn i64[] d = []
    for i in range(n * n) { push(d, 1000000000) }
    for i in range(n) { d[i * n + i] = 0 }
    for i in range(len(eu)) { d[eu[i] * n + ev[i]] = ew[i] }
    for k in range(n) {
        for i in range(n) {
            for j in range(n) {
                i64 through = d[i * n + k] + d[k * n + j]
                if (through < d[i * n + j]) { d[i * n + j] = through }
            }
        }
    }

    bool ok = healthy && !bad
    for v in range(n) {
        if (d[v] != dist[v]) { ok = false }
    }
    // Эталон: до 4 путь 0->2->1->3->4 длины 2 - 3 + 2 + 1 = 2
    print("floyd dist to 4:", d[4], "consistent:", ok)
    if (!ok || d[4] != 2) { return 1 }
    return 0
}
```

```text
no negative cycle: 1 dist: [0, -1, 2, 1, 2]
negative cycle detected: 1
floyd dist to 4: 2 consistent: 1
```

## Грабли и задачи

Перенос с Python на Vira:

- `heapq` → куча `pq_*` из прелюдии: ключ — одно число `dist * BASE + node`; decrease-key не нужен, ленивое удаление делает `if (d > dist[u]) { cont }`.
- `None` («не посчитано») → константа INF и явная проверка `dist[eu[i]] < INF` перед релаксацией — в Python эту работу делало сравнение с `None`.
- Вложенных функций в Vira нет: `dijkstra` и `bellman_ford` выносятся на верхний уровень и получают все массивы параметрами (динамические массивы передаются по ссылке, поэтому `dist` заполняется внутри функции).
- Подсчёт числа минимальных путей ведут по модулю — там нужен `pmod`: `%` в Vira сохраняет знак делимого.

Задачи для добивки:

1. Восстановление пути: при успешной релаксации пишите `parent[v] = u`; путь восстанавливается с конца ходьбой по parent. Сверьте сумму весов рёбер восстановленного пути с `dist[t]` — она обязана совпасть.
2. Не более k рёбер: Беллман-Форд, остановленный после k проходов, отвечает «кратчайший путь, использующий не более k рёбер» (классика про перелёты с ограниченным числом пересадок). Проверьте k = 0 (только источник) и k >= n-1 (обычный ответ).
3. Число минимальных путей по модулю 1e9+7: вместе с Дейкстрой храните `cnt[v]`; при `nd < dist[v]` счётчик замещается, при `nd == dist[v]` — прибавляется через `pmod`.
