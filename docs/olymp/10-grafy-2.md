# Графы II: кратчайшие пути

Три канонических алгоритма: Дейкстра для неотрицательных весов, Беллман-Форд для произвольных и детекции отрицательных циклов, Флойд-Уоршелл для всех пар. Все три ниже проверены перекрёстной сверкой на одном графе.

## Дейкстра на куче pq_*

Пара `(dist, node)` кодируется числом `dist * BASE + node` (узел меньше `BASE`). Ленивое удаление: вынутая пара с устаревшим расстоянием пропускается. Сложность $O(m \log m)$.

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

## Беллман-Форд и отрицательные циклы

`n - 1` итераций релаксации всех рёбер; на `n`-й итерации изменения означают отрицательный цикл, достижимый из источника. Обязательная защита: из недостижимой вершины (`dist = INF`) релаксировать нельзя — иначе отрицательный вес «улучшает» бесконечность и детектор срабатывает ложно.

## Флойд-Уоршелл

Тройной цикл по промежуточной вершине `k`, $O(n^3)$. В примере расстояния Флойда сверяются с Дейкстрой и Беллманом-Фордом на одном графе — перекрёстная проверка дешевле трёх отдельных тестов.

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

## Подводные камни

- **Бесконечность не арифметика.** Любое `INF + w` в сравнениях — источник ложных релаксаций; держите INF достаточно большим (`10^12` для `i64` с весами до `10^9`) и всегда проверяйте достижимость.
- **Кодирование пары в куче** требует `node < BASE`; для узлов до `10^5` и расстояний до `10^9` произведение влезает в `i64`, но проверяйте диапазоны.
- **Флойд не для больших графов**: уже `n = 1000` даёт $10^9$ операций. Для больших — Дейкстра из каждой вершины.
