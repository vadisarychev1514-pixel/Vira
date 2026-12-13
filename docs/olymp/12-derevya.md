# Деревья: диаметр и LCA

## Цель и уровень

Две классики на деревьях: **диаметр** (наибольшее расстояние между вершинами) двумя обходами BFS и **LCA** — наименьший общий предок — бинарными подъёмами. Школьная лестница: диаметр — региональный этап, LCA подъёмами — финал Всероссийской. В терминах ICPC: оба приёма — база дивизиона 2, уровень призёра региона; LCA обязателен победителю — на нём строятся расстояния на пути, k-й предок и предок-проверки.

| Приём | Типичные ограничения | Целевая сложность | Типы |
|---|---|---|---|
| Диаметр двумя BFS | n до 2e5 | O(n) | i64 |
| LCA бинарными подъёмами | n, q до 2e5, LOG = 18 | O((n + q) log n) | i64 |

Типы данных: везде `i64`. Память таблицы подъёмов — `LOG * n` значений i64 = `18 * 2e5 * 8` байт ≈ 29 МБ, влезает в лимит 256 МБ. Если n доходит до 1e6, LOG = 20 и память уже 160 МБ — переходите к LCA по Эйлерову обходу со sparse table или считайте запросы оффлайн (Тарьян).

## Модель и инвариант

Состояние — CSR-список смежности (`adj_start`, `adj_dest`), массив глубин `depth[]` и плоская таблица предков `up[j * n + v]`. Запись по двойному индексу `grid[i][j] = x` в Vira запрещена — таблица живёт в одном плоском массиве.

- Инвариант таблицы: `up[0][v]` — родитель v, `up[j][v]` — предок v на 2^j шагов вверх или -1 (у корня и «за корнем»). Заполнение `up[j][v] = up[j-1][up[j-1][v]]` обязано проверять `up[j-1][v] >= 0`: без проверки -1 становится индексом (VA414).
- Инвариант BFS по дереву: каждая вершина открывается ровно один раз, `dist[u] = dist[родитель] + 1`.
- Инвариант запроса LCA: после выравнивания глубин обе вершины стоят на одной глубине; после одновременного подъёма от старших степеней двойки к младшим обе стоят на максимальных ещё-различных предках; ответ — их родитель `up[0][u]`.

Главные грабли:

- **Второй BFS перезаписывает dist.** Диаметр — это `dist[b]`, где `b` — вершина, которую вернул второй BFS, а не `dist[a]` (первая версия этой страницы печатала 0).
- **Нисходящий проход — только while.** Диапазон `LOG - 1..-1` в Vira пуст: убывающих диапазонов нет.
- **Корень живёт в таблице как -1.** Каждый подъём из корня обязан опираться на проверку `>= 0` в предпосчёте — иначе рано или поздно -1 станет индексом.
- **Вырожденные входы:** одна вершина (диаметр 0, `lca(v, v) = v`), корень в запросе, звезда (все глубины 1), бамбук (глубина n-1 — наивная LCA деградирует до O(n) на запрос, таблица подъёмов спасает).

## Брутфорс на Python

Диаметр — максимум по всем парам через BFS из каждой вершины; LCA — наивный подъём по одному родителю. Генератор деревьев: случайное (родитель строго меньше вершины), звезда, бамбук, дерево из одной вершины.

```python
# Брутфорс: диаметр — n BFS по всем вершинам O(n^2); LCA — подъём по одному
# родителю. Генератор: случайные деревья, звезда, бамбук, одна вершина.
import random

random.seed(20261213)

def build_parents(n, mode):
    parent = [-1] * n
    for v in range(1, n):
        if mode == "star":
            parent[v] = 0
        elif mode == "bamboo":
            parent[v] = v - 1
        else:                          # random: родитель строго меньше
            parent[v] = random.randrange(v)
    return parent

def build_adj(n, parent):
    adj = [[] for _ in range(n)]
    for v in range(1, n):
        adj[v].append(parent[v])
        adj[parent[v]].append(v)
    return adj

def bfs_dist(n, adj, src):
    dist = [-1] * n
    dist[src] = 0
    q = [src]
    head = 0
    while head < len(q):
        v = q[head]
        head += 1
        for u in adj[v]:
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist

def depths(n, adj):
    return bfs_dist(n, adj, 0)         # корень — вершина 0

def diameter_naive(n, adj):
    best = 0
    for u in range(n):
        best = max(best, max(bfs_dist(n, adj, u)))
    return best

def lca_naive(u, v, parent, depth):
    while depth[u] > depth[v]:
        u = parent[u]
    while depth[v] > depth[u]:
        v = parent[v]
    while u != v:
        u = parent[u]
        v = parent[v]
    return u

# Ручные крайние случаи
adj = build_adj(1, build_parents(1, "random"))
assert diameter_naive(1, adj) == 0 and lca_naive(0, 0, [-1], [0]) == 0
parent = build_parents(5, "star")
adj = build_adj(5, parent)
d = depths(5, adj)
assert diameter_naive(5, adj) == 2 and lca_naive(3, 4, parent, d) == 0
parent = build_parents(5, "bamboo")
adj = build_adj(5, parent)
d = depths(5, adj)
assert diameter_naive(5, adj) == 4 and lca_naive(4, 2, parent, d) == 2
print("ручные крайние случаи: OK")

# Случайные деревья: согласованность диаметра и LCA между режимами
checks = 0
for mode in ("random", "star", "bamboo"):
    for t in range(30):
        n = random.randint(1, 12)
        parent = build_parents(n, mode)
        adj = build_adj(n, parent)
        d = depths(n, adj)
        dia = diameter_naive(n, adj)
        for u in range(n):
            for v in range(n):
                w = lca_naive(u, v, parent, d)
                # инварианты LCA: симметрия, w не глубже обоих, w — предок обоих
                assert w == lca_naive(v, u, parent, d)
                assert d[w] <= min(d[u], d[v])
                assert lca_naive(u, w, parent, d) == w
                assert lca_naive(v, w, parent, d) == w
                checks += 1
        assert 0 <= dia <= n - 1
print("случайные деревья: наивная LCA и диаметр согласованы,", checks, "запросов")
```

## Норм алгос на Python

Диаметр: два BFS за O(n) вместо O(n^2) обходов — BFS из произвольной вершины находит самую далёкую `a`, BFS из `a` даёт диаметр (факт верен только для деревьев). LCA: предпосчёт таблицы O(n log n), запрос O(log n) против O(глубина) у наивного подъёма — при q запросах по бамбуку это O(n*q) против O((n + q) log n). Память — O(n log n) на таблицу.

```python
# Оптимизация: диаметр двумя BFS за O(n), LCA бинарными подъёмами —
# предпосчёт O(n log n), запрос O(log n). Сверка с брутфорсом на
# случайных деревьях, затем проверка формулы расстояния на n = 5000.
import random

random.seed(20261213)

def build_parents(n, mode):
    parent = [-1] * n
    for v in range(1, n):
        parent[v] = 0 if mode == "star" else (
            v - 1 if mode == "bamboo" else random.randrange(v))
    return parent

def build_adj(n, parent):
    adj = [[] for _ in range(n)]
    for v in range(1, n):
        adj[v].append(parent[v])
        adj[parent[v]].append(v)
    return adj

def bfs_far(n, adj, src):
    dist = [-1] * n
    dist[src] = 0
    q = [src]
    head = 0
    far = src
    while head < len(q):
        v = q[head]
        head += 1
        if dist[v] > dist[far]:
            far = v
        for u in adj[v]:
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return far, dist

def diameter_two_bfs(n, adj):
    a, _ = bfs_far(n, adj, 0)
    b, dist = bfs_far(n, adj, a)
    return dist[b], a, b

def depths(n, adj):
    dist = [-1] * n
    dist[0] = 0
    q = [0]
    head = 0
    while head < len(q):
        v = q[head]
        head += 1
        for u in adj[v]:
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist

def build_up(n, parent, LOG):
    up = [[-1] * n for _ in range(LOG)]
    up[0] = parent[:]
    for j in range(1, LOG):
        prev, cur = up[j - 1], up[j]
        for v in range(n):
            if prev[v] != -1:
                cur[v] = prev[prev[v]]
    return up

def lca_binary(u, v, up, depth):
    if depth[u] < depth[v]:
        u, v = v, u
    diff = depth[u] - depth[v]
    j = 0
    while diff:
        if diff & 1:
            u = up[j][u]
        diff >>= 1
        j += 1
    if u == v:
        return u
    for j in range(len(up) - 1, -1, -1):
        if up[j][u] != up[j][v]:
            u = up[j][u]
            v = up[j][v]
    return up[0][u]

def bfs_dist_from(n, adj, src):        # для независимой сверки расстояний
    return bfs_far(n, adj, src)[1]

def lca_naive(u, v, parent, depth):
    while depth[u] > depth[v]:
        u = parent[u]
    while depth[v] > depth[u]:
        v = parent[v]
    while u != v:
        u = parent[u]
        v = parent[v]
    return u

# Сверка с брутфорсом на случайных деревьях
for mode in ("random", "star", "bamboo"):
    for t in range(30):
        n = random.randint(1, 12)
        parent = build_parents(n, mode)
        adj = build_adj(n, parent)
        d_fast, _, _ = diameter_two_bfs(n, adj)
        assert d_fast == max(max(bfs_dist_from(n, adj, u)) for u in range(n))
        depth = depths(n, adj)
        up = build_up(n, parent, 5)
        for u in range(n):
            for v in range(n):
                assert lca_binary(u, v, up, depth) == lca_naive(u, v, parent, depth)

# Граница масштаба: бамбук и случайное дерево на 5000 вершинах
for mode in ("bamboo", "random"):
    n = 5000
    parent = build_parents(n, mode)
    adj = build_adj(n, parent)
    LOG = max(1, (n - 1).bit_length())
    depth = depths(n, adj)
    up = build_up(n, parent, LOG)
    dia, a, b = diameter_two_bfs(n, adj)
    bad = 0
    for t in range(200):
        u = random.randrange(n)
        v = random.randrange(n)
        w = lca_binary(u, v, up, depth)
        if depth[u] + depth[v] - 2 * depth[w] != bfs_dist_from(n, adj, u)[v]:
            bad += 1
    assert bad == 0
    print(f"{mode}: n=5000, диаметр {dia}, формула расстояния через LCA: OK")
print("сверка с брутфорсом на случайных деревьях: OK")
```

## Итог на Vira

Диаметр двумя BFS и LCA бинарными подъёмами в одной программе. Таблица предков — плоский массив `up[j * n + v]`; самопроверка — пять запросов сверяются с наивным подъёмом, диаметр — с фактическим путём `3-1-0-2-5-7-8` из шести рёбер.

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

## Грабли и задачи

Перенос с Python на Vira:

- Питоновский список списков `up[j][v]` → плоский массив `up[j * n + v]`: запись по двойному индексу в Vira запрещена (чтение `up[j][v]` тоже не скомпилируется для массивов).
- Замыканий нет: `bfs_far`, `lca_binary`, `lca_naive` вынесены на верхний уровень и получают `up`, `depth`, `n` параметрами.
- `for j in range(LOG - 1, -1, -1)` → цикл `while (j >= 0)` с ручным `j--`: убывающие диапазоны в Vira пусты.
- Выравнивание глубин — побитовым разложением разности `(diff >> j) & 1`, как в программе выше; в Python ту же работу делает цикл по битам diff.
- Признак «u — ребёнок v» из генератора (`parent[u] == v`) в Vira не нужен: BFS от корня с проверкой `depth[u] == -1` сам раздаёт глубины и родителей.

Задачи для добивки:

1. Расстояние между u и v за O(log n): `depth[u] + depth[v] - 2 * depth[lca]` — вынесите в отдельную программу с q запросами и сверйте каждый ответ наивным BFS.
2. Проверка «u — предок v» за O(1): времена входа и выхода (tin/tout) по обходу в глубину; u — предок v тогда и только тогда, когда `tin[u] <= tin[v] && tout[v] <= tout[u]`.
3. k-й предок: разложите k по степеням двойки и пройдите таблицу `up` от старших степеней к младшим; для k больше глубины ответ -1.
