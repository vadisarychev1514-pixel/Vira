# Графы I: обходы, компоненты, топологическая сортировка

Графы в Vira хранят в плоских массивах. Рабочая лошадка — формат CSR (Compressed Sparse Row): соседи вершины `v` лежат в `adj_dest[adj_start[v] .. adj_start[v + 1])`. Формат экономит память, дружит с кэшем и обходит ограничение на запись по двойному индексу. Библиотека `graph` из прелюдии использует плоскую матрицу смежности `adj[v * n + u]` — для плотных графов удобно её, для разреженных — CSR.

## Построение CSR, BFS и DFS

Счёт степеней, префиксные суммы, заполнение — три прохода по рёбрам, $O(n + m)$. BFS идёт очередью на массиве с индексом головы; DFS — явным стеком: итеративная версия не зависит от глубины стека вызовов и работает на деревьях с миллионом вершин.

```va
// Графы I: список смежности в формате CSR, BFS, итеративный DFS,
// компоненты связности. CSR — плоские массивы adj_dest и adj_start:
// соседи вершины v лежат в adj_dest[adj_start[v] .. adj_start[v+1]).
// Самопроверка: расстояния и число компонент сверяются с ожидаемыми.
// Динамические массивы передаются по ссылке без ключевого слова ref.

// Построение CSR по списку рёбер неориентированного графа:
// степени -> префиксные суммы -> заполнение плоского массива dest.
void build_csr(i64 n, dyn i64[] eu, dyn i64[] ev, dyn i64[] adj_start, dyn i64[] adj_dest) {
    i64 m = len(eu)
    dyn i64[] deg = []
    for i in range(n + 1) { push(deg, 0) }
    for i in range(m) {
        deg[eu[i] + 1]++
        deg[ev[i] + 1]++
    }
    for i in range(n) {
        deg[i + 1] += deg[i]
    }
    for i in range(n + 1) { push(adj_start, deg[i]) }
    for i in range(2 * m) { push(adj_dest, 0) }   // неориентированный граф: 2m записей
    dyn i64[] pos = []
    for i in range(n) { push(pos, deg[i]) }
    for i in range(m) {
        adj_dest[pos[eu[i]]] = ev[i]
        pos[eu[i]]++
        adj_dest[pos[ev[i]]] = eu[i]
        pos[ev[i]]++
    }
}

// BFS от src: dist[v] = -1 означает «не посещена».
// Очередь — массив с индексом головы head (дешёвое извлечение за O(1)).
void bfs(i64 n, dyn i64[] adj_start, dyn i64[] adj_dest, i64 src, dyn i64[] dist) {
    for v in range(n) { dist[v] = -1 }
    dist[src] = 0
    dyn i64[] q = []
    push(q, src)
    i64 head = 0
    while (head < len(q)) {
        i64 v = q[head]
        head++
        for j in adj_start[v]..adj_start[v + 1] {
            i64 u = adj_dest[j]
            if (dist[u] == -1) {
                dist[u] = dist[v] + 1
                push(q, u)
            }
        }
    }
}

// Итеративный DFS на явном стеке: не зависит от глубины стека вызовов.
i64 dfs_reachable(i64 n, dyn i64[] adj_start, dyn i64[] adj_dest, i64 src, dyn i64[] seen) {
    for v in range(n) { seen[v] = 0 }
    dyn i64[] st = []
    push(st, src)
    seen[src] = 1
    i64 visited = 0
    while (len(st) > 0) {
        i64 v = pop(st)
        visited++
        for j in adj_start[v]..adj_start[v + 1] {
            i64 u = adj_dest[j]
            if (seen[u] == 0) {
                seen[u] = 1
                push(st, u)
            }
        }
    }
    return visited
}

int main() {
    // Граф: 8 вершин; цепочка 0-1-2-3 и пары 4-5, 6-7
    i64 n = 8
    dyn i64[] eu = [0, 1, 2, 4, 6]
    dyn i64[] ev = [1, 2, 3, 5, 7]

    dyn i64[] adj_start = []
    dyn i64[] adj_dest = []
    build_csr(n, eu, ev, adj_start, adj_dest)
    print("csr starts:", adj_start, "dests:", adj_dest)

    dyn i64[] dist = []
    for v in range(n) { push(dist, -1) }
    bfs(n, adj_start, adj_dest, 0, dist)
    print("bfs dist from 0:", dist)

    dyn i64[] seen = []
    for v in range(n) { push(seen, 0) }
    i64 vis = dfs_reachable(n, adj_start, adj_dest, 0, seen)
    print("dfs visited from 0:", vis)

    // Число компонент: BFS из каждой ещё не помеченной вершины
    dyn i64[] comp = []
    for v in range(n) { push(comp, -1) }
    i64 comps = 0
    for v in range(n) {
        if (comp[v] != -1) { cont }
        comps++
        dyn i64[] d2 = []
        for u in range(n) { push(d2, -1) }
        bfs(n, adj_start, adj_dest, v, d2)
        for u in range(n) {
            if (d2[u] != -1) { comp[u] = comps }
        }
    }
    print("components:", comps, "labels:", comp)

    if (dist[3] != 3 || dist[4] != -1 || dist[5] != -1) { return 1 }
    if (vis != 4) { return 1 }
    if (comps != 3 || comp[0] != 1 || comp[4] != 2 || comp[6] != 3) { return 1 }
    return 0
}
```

```text
csr starts: [0, 1, 3, 5, 6, 7, 8, 9, 10] dests: [1, 0, 2, 1, 3, 2, 5, 4, 7, 6]
bfs dist from 0: [0, 1, 2, 3, -1, -1, -1, -1]
dfs visited from 0: 4
components: 3 labels: [1, 1, 1, 1, 2, 2, 3, 3]
```

Инвариант BFS, на котором держится корректность: дистанция ставится **в момент постановки в очередь**, а не при извлечении — иначе вершина попадает в очередь дважды.

## Компоненты связности

BFS из каждой ещё не помеченной вершины; каждая новая компонента получает номер. Три запуска на тестовом графе дают метки `[1, 1, 1, 1, 2, 2, 3, 3]`.

## Топологическая сортировка: алгоритм Кана

Считаем степени захода, вершины с нулевой степенью кладём в очередь, при извлечении снимаем исходящие рёбра. Если в графе есть цикл, порядок не покроет все вершины — это встроенная проверка ацикличности. Самопроверка: у результата `n` позиций и каждое ребро `u -> v` идёт слева направо.

```va
// Топологическая сортировка DAG алгоритмом Кана: вершины с нулевой
// степенью захода кладём в очередь, при извлечении снимаем исходящие рёбра.
// Самопроверка: у результата n позиций, каждая вершина один раз,
// и для каждого ребра u -> v позиция u меньше позиции v.

int main() {
    // DAG: 6 вершин, рёбра: 5->2, 5->0, 4->0, 4->1, 2->3, 3->1
    i64 n = 6
    dyn i64[] eu = [5, 5, 4, 4, 2, 3]
    dyn i64[] ev = [2, 0, 0, 1, 3, 1]
    i64 m = len(eu)

    // CSR и степени захода
    dyn i64[] adj_start = []
    dyn i64[] adj_dest = []
    dyn i64[] deg = []
    for i in range(n + 1) { push(deg, 0) }
    for i in range(m) { deg[eu[i] + 1]++ }
    for i in range(n) { deg[i + 1] += deg[i] }
    for i in range(n + 1) { push(adj_start, deg[i]) }
    for i in range(m) { push(adj_dest, 0) }   // ориентированный граф: m записей
    dyn i64[] pos = []
    for i in range(n) { push(pos, deg[i]) }
    for i in range(m) {
        adj_dest[pos[eu[i]]] = ev[i]
        pos[eu[i]]++
    }

    dyn i64[] indeg = []
    for v in range(n) { push(indeg, 0) }
    for i in range(m) { indeg[ev[i]]++ }

    dyn i64[] order = []
    dyn i64[] q = []
    for v in range(n) {
        if (indeg[v] == 0) { push(q, v) }
    }
    while (len(q) > 0) {
        i64 v = q[0]
        // Дешёвое извлечение из головы: копируем хвост — граф мал,
        // для больших n держите индекс головы, как в BFS
        dyn i64[] rest = []
        for i in 1..len(q) { push(rest, q[i]) }
        q = rest
        push(order, v)
        for j in adj_start[v]..adj_start[v + 1] {
            i64 u = adj_dest[j]
            indeg[u]--
            if (indeg[u] == 0) { push(q, u) }
        }
    }

    print("topo order:", order)

    // Проверка: длина n и все рёбра идут слева направо
    bool ok = len(order) == n
    dyn i64[] rank = []
    for v in range(n) { push(rank, -1) }
    for i in range(n) { rank[order[i]] = i }
    for i in range(m) {
        if (rank[eu[i]] >= rank[ev[i]]) { ok = false }
    }
    print("valid topo order:", ok)

    if (!ok) { return 1 }
    return 0
}
```

```text
topo order: [4, 5, 2, 0, 3, 1]
valid topo order: 1
```

## Подводные камни

- **`ref` для динамических массивов не пишется** в вызове: `build_csr(..., ref adj_start)` — синтаксическая ошибка. `dyn`-массивы и так передаются по ссылке; `ref` нужен скалярным параметрам.
- **Печать вложенного массива печатает мусор**: `print(adj)` для `dyn i64[][]` выводит адрес, а не содержимое. Печатайте построчно `print(adj[v])`.
- **Голову очереди дешевле индексом**: копирование хвоста `q = rest` стоит $O(len)$; в программе Кана это допустимо для малого графа, в BFS держите `head`-индекс.
