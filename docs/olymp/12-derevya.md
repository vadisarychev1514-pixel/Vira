# Деревья: диаметр и LCA

Две классические задачи на деревьях. Диаметр — наибольшее расстояние между вершинами — находится двумя BFS. LCA (наименьший общий предок) — бинарными подъёмами: таблица `up[j][v]` позволяет прыгать на степени двойки, отвечая на запрос за $O(\log n)$.

## Диаметр двумя обходами

BFS из произвольной вершины находит самую далёкую `a`; BFS из `a` даёт самую далёкую `b`, и расстояние `a -> b` — диаметр. Факт верен только для деревьев (не для произвольных графов). В тестовом дереве диаметр — путь `3-1-0-2-5-7-8` из шести рёбер.

```va
// Деревья: диаметр двумя BFS и LCA бинарными подъёмами.
// Таблица предков хранится в плоском массиве up[j * n + v]:
// up[0][v] — родитель, up[j][v] — 2^j шагов вверх.
// Самопроверка: LCA сверяется с наивным подъёмом, расстояния — с BFS.

// BFS из src возвращает самую далёкую вершину, dist заполняет расстояниями.
i64 bfs_far(i64 n, dyn i64[] adj_start, dyn i64[] adj_dest, i64 src, dyn i64[] dist) {
    for v in range(n) { dist[v] = -1 }
    dist[src] = 0
    dyn i64[] q = []
    push(q, src)
    i64 head = 0
    i64 far = src
    while (head < len(q)) {
        i64 v = q[head]
        head++
        if (dist[v] > dist[far]) { far = v }
        for j in adj_start[v]..adj_start[v + 1] {
            i64 u = adj_dest[j]
            if (dist[u] == -1) {
                dist[u] = dist[v] + 1
                push(q, u)
            }
        }
    }
    return far
}

// LCA бинарными подъёмами: сначала выравниваем глубины,
// затем обе вершины поднимаются одновременно от старших степеней к младшим.
i64 lca_binary(i64 u, i64 v, i64 n, i64 LOG, dyn i64[] up, dyn i64[] depth) {
    if (depth[u] < depth[v]) { i64 t = u; u = v; v = t }
    i64 diff = depth[u] - depth[v]
    i64 j = 0
    while (j < LOG) {
        if (((diff >> j) & 1) == 1) { u = up[j * n + u] }
        j++
    }
    if (u == v) { return u }
    j = LOG - 1
    while (j >= 0) {
        if (up[j * n + u] != up[j * n + v]) {
            u = up[j * n + u]
            v = up[j * n + v]
        }
        j--
    }
    return up[0 * n + u]
}

// Наивная LCA: подъём по одному родителю за O(depth).
i64 lca_naive(i64 u, i64 v, i64 n, dyn i64[] up, dyn i64[] depth) {
    if (depth[u] < depth[v]) { i64 t = u; u = v; v = t }
    while (depth[u] > depth[v]) { u = up[0 * n + u] }
    while (u != v) {
        u = up[0 * n + u]
        v = up[0 * n + v]
    }
    return u
}

int main() {
    // Дерево из 10 вершин: 0-1, 0-2, 1-3, 1-4, 2-5, 5-6, 5-7, 7-8, 7-9
    i64 n = 10
    dyn i64[] eu = [0, 0, 1, 1, 2, 5, 5, 7, 7]
    dyn i64[] ev = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    i64 m = len(eu)

    dyn i64[] adj_start = []
    dyn i64[] adj_dest = []
    dyn i64[] deg = []
    for i in range(n + 1) { push(deg, 0) }
    for i in range(m) {
        deg[eu[i] + 1]++
        deg[ev[i] + 1]++
    }
    for i in range(n) { deg[i + 1] += deg[i] }
    for i in range(n + 1) { push(adj_start, deg[i]) }
    for i in range(2 * m) { push(adj_dest, 0) }
    dyn i64[] pos = []
    for i in range(n) { push(pos, deg[i]) }
    for i in range(m) {
        adj_dest[pos[eu[i]]] = ev[i]
        pos[eu[i]]++
        adj_dest[pos[ev[i]]] = eu[i]
        pos[ev[i]]++
    }

    // Диаметр: BFS из 0 находит самую далёкую вершину a, BFS из a даёт диаметр
    dyn i64[] dist = []
    for v in range(n) { push(dist, -1) }
    i64 a = bfs_far(n, adj_start, adj_dest, 0, dist)
    i64 b = bfs_far(n, adj_start, adj_dest, a, dist)
    print("diameter:", dist[b])

    // Подготовка LCA: глубины и родители BFS-ом от корня 0
    i64 LOG = 4   // 2^4 > 10
    dyn i64[] up = []
    for i in range(LOG * n) { push(up, -1) }
    dyn i64[] depth = []
    for v in range(n) { push(depth, -1) }
    depth[0] = 0
    dyn i64[] q = []
    push(q, 0)
    i64 head = 0
    while (head < len(q)) {
        i64 v = q[head]
        head++
        for j in adj_start[v]..adj_start[v + 1] {
            i64 u = adj_dest[j]
            if (depth[u] == -1) {
                depth[u] = depth[v] + 1
                up[0 * n + u] = v
                push(q, u)
            }
        }
    }
    for j in 1..LOG {
        for v in range(n) {
            if (up[(j - 1) * n + v] >= 0) {
                up[j * n + v] = up[(j - 1) * n + up[(j - 1) * n + v]]
            }
        }
    }

    dyn i64[] QU = [3, 6, 8, 9, 4]
    dyn i64[] QV = [4, 8, 9, 1, 2]
    bool ok = true
    for i in range(len(QU)) {
        i64 fast = lca_binary(QU[i], QV[i], n, LOG, up, depth)
        i64 slow = lca_naive(QU[i], QV[i], n, up, depth)
        i64 d = depth[QU[i]] + depth[QV[i]] - 2 * depth[fast]
        print("lca(", QU[i], ",", QV[i], ") =", fast, "naive:", slow, "dist =", d)
        if (fast != slow) { ok = false }
    }

    // Диаметр дерева — путь 3-1-0-2-5-7-8 из 6 рёбер
    if (dist[b] != 6) { print("diameter mismatch"); return 1 }
    if (!ok) { return 1 }
    return 0
}
```

```text
diameter: 6
lca( 3 , 4 ) = 1 naive: 1 dist = 2
lca( 6 , 8 ) = 5 naive: 5 dist = 3
lca( 8 , 9 ) = 7 naive: 7 dist = 2
lca( 9 , 1 ) = 0 naive: 0 dist = 5
lca( 4 , 2 ) = 0 naive: 0 dist = 3
```

## LCA бинарными подъёмами

Подготовка: BFS от корня заполняет глубины и `up[0][v]` — родителя; далее `up[j][v] = up[j-1][up[j-1][v]]`. Запрос: выравниваем глубины побитовым разложением разности, затем обе вершины поднимаются одновременно от старших степеней к младшим. Таблица хранится в плоском массиве `up[j * n + v]`. Самопроверка — сверка с наивным подъёмом по одному родителю на пяти запросах.

## Подводные камни

- **Вложенных функций нет.** Функции `lca_binary` и `lca_naive` вынесены на верхний уровень и получают `up`, `depth`, `n` параметрами — замыканий в Vira нет.
- **Корень дерева**: `up[j][root] = -1`; проверка `up[...] >= 0` в подготовке обязательна, иначе `-1` станет индексом (`VA414`).
- **Чтение результата после перезаписи.** Второй BFS перезаписывает массив `dist`: диаметр — это расстояние до вершины, которую вернул второй BFS, а не `dist[a]` (в первой попытке программа печатала `0`).
- **Нисходящие проходы — только `while`**: диапазон `LOG - 1..-1` в Vira пуст.
