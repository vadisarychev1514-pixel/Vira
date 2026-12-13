# DSU и минимальный остов

Система непересекающихся множеств (DSU) с сжатием путей и объединением по рангу — структура с амортизированной стоимостью операции $O(\alpha(n))$, практически константой. На DSU строится алгоритм Краскала: сортируем рёбра и добавляем те, что соединяют разные компоненты.

## DSU: сжатие путей и ранги

`p[x]` — родитель; для корня `p[x] == x`. Сжатие пути пополам `p[x] = p[p[x]]` в цикле поиска, ранг корня растёт только при равенстве рангов. Проверка корректности ниже — сверка веса Краскала с алгоритмом Прима.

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

## Краскал и Прим: перекрёстная проверка

Краскал сортирует рёбра кодировкой `weight * m + i` (вес первичен, номер ребра — тайбрейкер) и копит рёбра, объединяющие компоненты. Прим $O(n^2)$ на каждом шаге выбирает минимальное ребро из дерева наружу. На тестовом графе оба алгоритма дают остов веса `40` из `n - 1 = 6` рёбер — совпадение весов двух независимых алгоритмов надёжная проверка реализации.

## Подводные камни

- **Сортировка рёбер без компаратора.** Кодировка `w * m + i` требует `i < m` и весов, произведение которых влезает в `i64`; для больших весов — собственная сортировка слиянием с компаратором (см. [02](02-sortirovki.md)).
- **Обмен значений через временную переменную**: `swap(rank[ra], rank[rb])` не скомпилируется (`VA101`) — lvalue-встроенные функции требуют переменные.
- **Проверка `taken == n - 1`**: если граф несвязен, Краскал наберёт меньше рёбер — это способ детектировать несвязность.
