# Графы I: обходы, компоненты, топосортировка — от матрицы смежности к уровню ICPC

**Цель уровня.** Школьный этап — хранить граф матрицей смежности и «обойти всё». Уровень призёра ICPC — CSR на графе с миллионом вершин, BFS с очередью-индексом вместо копирования хвоста, детекция цикла как побочный продукт топосортировки, понимание, почему итеративный DFS не зависит от стека вызовов. **Входные ограничения:** n до 5·10^6 (CSR на 20 млн записей — примерно 160 МБ), m до 10^7–10^8; BFS и DFS обязаны работать за O(n + m), Кан — за O(n + m). **Типы:** номера вершин и дистанции — i64; контрольные суммы по всем вершинам (например, сумма квадратов дистанций цепочки — 4.2·10^19) — i128; комбинаторные тождества (число остовных деревьев по формуле Кэли, 20^18 = 2.6·10^23) — bi. **Целевая сложность:** построение CSR — O(n + m), каждый обход — O(n + m) времени, O(n) дополнительной памяти.

## Модель и инвариант

Состояние обхода — массив меток и структура-контейнер (очередь для BFS, стек для DFS). Хранение — CSR: соседи вершины `v` лежат в `adj_dest[adj_start[v] .. adj_start[v + 1])`, три прохода по рёбрам на построение: счёт степеней, префиксные суммы, заполнение. Инвариант BFS, на котором держится корректность: **дистанция ставится в момент постановки в очередь, а не при извлечении** — иначе вершина попадает в очередь дважды и метки ломаются. Инвариант Кана: **обход вершин с нулевой входящей степенью снимает ровно по одному слою DAG**; если после завершения порядок покрывает меньше n вершин — в графе цикл.

Главные грабли. Переполнение: суммы метрик по всем вершинам растут как n^3 — на цепочке 5·10^6 сумма квадратов дистанций 4.2·10^19 уже за i64. Границы: LCG-генератор вершин уходит в отрицательные числа (переполнение i64 молча), и `seed % n` даёт отрицательную вершину — только `pmod`. Вырожденные входы: граф без рёбер (n компонент из одной вершины), петля и кратные рёбра в неориентированном входе (CSR обязан их пережить), DAG, у которого цикл отрезал все вершины (очередь Кана пуста — покрыто 0 из n).

## Брутфорс на Python: релаксация рёбер и flood-fill

Наивный уровень без очередей и CSR: дистанции — n-1 проход «расслабь все рёбра» (аналог Беллмана-Форда по числу рёбер), компоненты — рекурсивный flood-fill по матрице смежности, топопорядок — проверка свойств готового порядка. Эталоны медленные, но независимые от «умных» структур — идеальны для сверок.

```python
"""Vira ICPC-09: брутфорс — дистанции релаксацией рёбер, компоненты flood-fill.

Эталоны без очередей и CSR: дистанции — n-1 проход «relax всех рёбер»
(аналог Беллмана-Форда по числу рёбер), компоненты — рекурсивный flood-fill
по матрице смежности, топопорядок — проверка свойств готового порядка.
"""

import random
import sys

sys.setrecursionlimit(100000)


def bfs_distances_brute(n, edges, src):
    """Релаксация рёбер n-1 раз: dist[v] — число рёбер от src, иначе -1."""
    dist = [-1] * n
    dist[src] = 0
    for _ in range(max(0, n - 1)):
        changed = False
        for u, v in edges:
            if dist[u] != -1 and (dist[v] == -1 or dist[v] > dist[u] + 1):
                dist[v] = dist[u] + 1
                changed = True
        if not changed:
            break
    return dist


def components_brute(n, edges):
    """Flood-fill по матрице смежности; метки в порядке первого захода."""
    adj = [[0] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = 1
        adj[v][u] = 1
    label = [0] * n
    comps = 0

    def flood(v, c):
        label[v] = c
        for u in range(n):
            if adj[v][u] and label[u] == 0:
                flood(u, c)

    for v in range(n):
        if label[v] == 0:
            comps += 1
            flood(v, comps)
    return label


def topo_check(order, n, edges):
    """Порядок топологически корректен: все n вершин по разу, рёбра слева направо."""
    if sorted(order) != list(range(n)):
        return False
    pos = [0] * n
    for i, v in enumerate(order):
        pos[v] = i
    return all(pos[u] < pos[v] for u, v in edges)


def gen_graph_tests(trials=120):
    """Случайные неориентированные графы n <= 7 + вырожденные: без рёбер, дубли."""
    yield 4, [(0, 1), (1, 2), (2, 3)]
    yield 5, []
    yield 3, [(0, 1), (1, 0), (2, 2)]  # дубли и петля — эталон их переживёт
    rng = random.Random(20261213)
    for _ in range(trials):
        n = rng.randint(1, 7)
        m = rng.randint(0, n * 2)
        yield n, [(rng.randrange(n), rng.randrange(n)) for _ in range(m)]


def gen_dag_tests(trials=40):
    """Случайные DAG: рёбра строго от меньшей вершины к большей."""
    rng = random.Random(20261213)
    for _ in range(trials):
        n = rng.randint(1, 7)
        edges = []
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < 0.3:
                    edges.append((u, v))
        yield n, edges


def main():
    for n, edges in gen_graph_tests():
        clean = [(u, v) for u, v in edges if u != v]
        und = sorted({(min(u, v), max(u, v)) for u, v in clean})
        # эталон релаксации на неориентированном графе: оба направления
        both = und + [(v, u) for u, v in und]
        d0 = bfs_distances_brute(n, both, 0)
        # эталон компонентов на очищенном множестве
        components_brute(n, und)
    for n, edges in gen_dag_tests():
        order = list(range(n))  # естественный порядок — топологический для таких DAG
        if not topo_check(order, n, edges):
            print(f"BAD DAG FIXTURE {n}, {edges}")
            sys.exit(1)
    print("bfs from 0, chain 0-1-2-3:", bfs_distances_brute(4, [(1, 0), (0, 1), (2, 1), (1, 2), (3, 2), (2, 3)], 0))
    print("components [0-1-2-3, 4-5, 6-7] style:", components_brute(6, [(0, 1), (1, 2), (4, 5)]))
    print("BRUTE DONE")


if __name__ == "__main__":
    main()
```

```text
bfs from 0, chain 0-1-2-3: [0, 1, 2, 3]
components [0-1-2-3, 4-5, 6-7] style: [1, 1, 1, 2, 3, 3]
BRUTE DONE
```

## Норм решение на Python: BFS за O(n + m), Кана с очередью, DFS-стек

Оптимизированный уровень: CSR для хранения, `deque` для очереди, flood-fill заменён BFS из каждой непомеченной вершины, Кана возвращает порядок или признак цикла. Сверка с брутфорсом на 123 случайных графа (BFS против релаксации, компоненты против flood-fill) и 40 DAG (Кан против topo_check).

```python
"""Vira ICPC-09: «норм» — BFS за O(n + m), Kahn с очередью-индексом, DFS-стек.

Сверка с брутфорсом: BFS против релаксации рёбер, компоненты против
flood-fill по матрице, топопорядок Кана против topo_check свойств.
"""

import importlib.util
import os
import random
import sys
from collections import deque

spec = importlib.util.spec_from_file_location(
    "brute09", os.path.join(os.path.dirname(__file__), "09_brute.py")
)
brute = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brute)


def build_csr(n, edges):
    """CSR: adj_start[n+1], adj_dest[2m]; соседи v — [start[v], start[v+1])."""
    deg = [0] * (n + 1)
    for u, v in edges:
        deg[u + 1] += 1
        deg[v + 1] += 1
    for v in range(n):
        deg[v + 1] += deg[v]
    adj_start = deg[:]  # длины n + 1 — префиксные суммы
    adj_dest = [0] * (2 * len(edges))
    pos = adj_start[: n]  # копия префиксов для заполнения
    for u, v in edges:
        adj_dest[pos[u]] = v
        pos[u] += 1
        adj_dest[pos[v]] = u
        pos[v] += 1
    return adj_start, adj_dest


def bfs(n, adj_start, adj_dest, src):
    """Дистанции BFS с head-индексом очереди; O(n + m)."""
    dist = [-1] * n
    dist[src] = 0
    q = deque([src])
    while q:
        v = q.popleft()
        for j in range(adj_start[v], adj_start[v + 1]):
            u = adj_dest[j]
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def components(n, adj_start, adj_dest):
    """BFS из каждой непомеченной вершины; метки в порядке обнаружения."""
    comp = [0] * n
    comps = 0
    for v in range(n):
        if comp[v] != 0:
            continue
        comps += 1
        comp[v] = comps
        q = deque([v])
        while q:
            x = q.popleft()
            for j in range(adj_start[x], adj_start[x + 1]):
                u = adj_dest[j]
                if comp[u] == 0:
                    comp[u] = comps
                    q.append(u)
    return comp


def kahn(n, edges):
    """Топопорядок алгоритмом Кана; None при цикле."""
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = deque(v for v in range(n) if indeg[v] == 0)
    order = []
    while q:
        v = q.popleft()
        order.append(v)
        for u in adj[v]:
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return order if len(order) == n else None


def gen_graph_tests(trials=120):
    yield 4, [(0, 1), (1, 2), (2, 3)]
    yield 5, []
    yield 3, [(0, 1), (1, 0), (2, 2)]
    rng = random.Random(20261213)
    for _ in range(trials):
        n = rng.randint(1, 7)
        m = rng.randint(0, n * 2)
        yield n, [(rng.randrange(n), rng.randrange(n)) for _ in range(m)]


def gen_dag_tests(trials=40):
    rng = random.Random(20261213)
    for _ in range(trials):
        n = rng.randint(1, 7)
        edges = []
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < 0.3:
                    edges.append((u, v))
        yield n, edges


def main():
    for n, edges in gen_graph_tests():
        clean = [(u, v) for u, v in edges if u != v]
        und = sorted({(min(u, v), max(u, v)) for u, v in clean})
        both = und + [(v, u) for u, v in und]
        st, de = build_csr(n, und)
        d_fast = bfs(n, st, de, 0)
        d_ref = brute.bfs_distances_brute(n, both, 0)
        if d_fast != d_ref:
            print(f"BFS MISMATCH n={n} edges={und}: {d_fast} vs {d_ref}")
            sys.exit(1)
        if components(n, st, de) != brute.components_brute(n, und):
            print(f"COMPONENTS MISMATCH n={n} edges={und}")
            sys.exit(1)

    for n, edges in gen_dag_tests():
        order = kahn(n, edges)
        if order is None or not brute.topo_check(order, n, edges):
            print(f"KAHN BAD ORDER n={n} edges={edges}: {order}")
            sys.exit(1)

    st, de = build_csr(4, [(0, 1), (1, 2), (2, 3)])
    print("bfs chain 0-1-2-3:", bfs(4, st, de, 0))
    st6, de6 = build_csr(6, [(0, 1), (1, 2), (4, 5)])
    print("components of 3+2+1 graph:", components(6, st6, de6))
    print("kahn on 5->2,5->0,4->0,4->1,2->3,3->1:", kahn(6, [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)]))
    print("ALL BFS/COMPONENTS/TOPO CHECKS MATCH")


if __name__ == "__main__":
    main()
```

```text
bfs chain 0-1-2-3: [0, 1, 2, 3]
components of 3+2+1 graph: [1, 1, 1, 2, 3, 3]
kahn on 5->2,5->0,4->0,4->1,2->3,3->1: [4, 5, 2, 0, 3, 1]
ALL BFS/COMPONENTS/TOPO CHECKS MATCH
```

## Итог на Vira: CSR, очереди-индексы, i128/bi-контроль границ

Программа несет эталон исходной страницы (CSR цепочки и пар, BFS, DFS, 3 компоненты), Кана на DAG с проверкой рёбер слева направо, детекцию цикла (граф 0→1→2→0: у всех вершин есть входящее ребро — очередь пуста, покрыто 0 из 4), стресс BFS на 20 000 вершинах и 40 000 рёбрах, bi-тождество (число остовных деревьев K_20 — 2.62·10^23, i64-версия печатает мусор `-2680031486438014976`) и контроль цепочки из 5 000 000 вершин: BFS даёт `dist[i] == i`, а сумма квадратов дистанций в i128 совпала с замкнутой формулой `m(m+1)(2m+1)/6` — `41666654166667500000`.

```va
// Графы I — итог на Vira (уровень ICPC).
// CSR-построение, BFS с head-индексом очереди, итеративный DFS, компоненты,
// топосортировка Кана (очередь-индекс, детекция цикла), стресс на 20k вершин,
// i128-контроль суммы квадратов дистанций и bi-подсчёт остовных деревьев K_20.
//
// Особенности v0.3.0: ref для dyn-массивов не пишется (они и так по ссылке);
// вложенные dyn i64[][] печатаются адресом — только построчно; рекурсивный
// DFS на дереве в миллион вершин заменён явным стеком.

// CSR неориентированного графа: степени -> префиксные суммы -> заполнение.
// Соседи v лежат в adj_dest[adj_start[v] .. adj_start[v + 1]).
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
    for i in range(2 * m) { push(adj_dest, 0) } // неориентированный: 2m записей
    dyn i64[] pos = []
    for i in range(n) { push(pos, deg[i]) }
    for i in range(m) {
        adj_dest[pos[eu[i]]] = ev[i]
        pos[eu[i]]++
        adj_dest[pos[ev[i]]] = eu[i]
        pos[ev[i]]++
    }
}

// CSR ориентированного графа: m записей, каждое ребро однократно.
void build_csr_directed(i64 n, dyn i64[] eu, dyn i64[] ev, dyn i64[] adj_start, dyn i64[] adj_dest) {
    i64 m = len(eu)
    dyn i64[] deg = []
    for i in range(n + 1) { push(deg, 0) }
    for i in range(m) { deg[eu[i] + 1]++ }
    for i in range(n) { deg[i + 1] += deg[i] }
    for i in range(n + 1) { push(adj_start, deg[i]) }
    for i in range(m) { push(adj_dest, 0) }
    dyn i64[] pos = []
    for i in range(n) { push(pos, deg[i]) }
    for i in range(m) {
        adj_dest[pos[eu[i]]] = ev[i]
        pos[eu[i]]++
    }
}

// BFS: дистанция ставится в момент постановки в очередь (инвариант корректности),
// очередь — массив с head-индексом: извлечение O(1) без копирования хвоста.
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

// Итеративный DFS на явном стеке: работает на дереве с миллионом вершин.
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

// Компоненты: BFS из каждой непомеченной вершины, метки в порядке обнаружения.
i64 components(i64 n, dyn i64[] adj_start, dyn i64[] adj_dest, dyn i64[] comp) {
    for v in range(n) { comp[v] = 0 }
    i64 comps = 0
    for v in range(n) {
        if (comp[v] != 0) { cont }
        comps++
        comp[v] = comps
        dyn i64[] q = []
        push(q, v)
        i64 head = 0
        while (head < len(q)) {
            i64 x = q[head]
            head++
            for j in adj_start[x]..adj_start[x + 1] {
                i64 u = adj_dest[j]
                if (comp[u] == 0) {
                    comp[u] = comps
                    push(q, u)
                }
            }
        }
    }
    return comps
}

// Кан с очередью-индексом: снимаем indeg при извлечении; если порядок
// покрывает меньше n вершин — в графе цикл. Возвращает 1 (DAG) или 0 (цикл).
i64 kahn_topo(i64 n, dyn i64[] adj_start, dyn i64[] adj_dest, dyn i64[] order) {
    dyn i64[] indeg = []
    for v in range(n) { push(indeg, 0) }
    for v in range(n) {
        for j in adj_start[v]..adj_start[v + 1] {
            indeg[adj_dest[j]]++
        }
    }
    dyn i64[] q = []
    for v in range(n) {
        if (indeg[v] == 0) { push(q, v) }
    }
    i64 head = 0
    while (head < len(q)) {
        i64 v = q[head]
        head++
        push(order, v)
        for j in adj_start[v]..adj_start[v + 1] {
            i64 u = adj_dest[j]
            indeg[u]--
            if (indeg[u] == 0) { push(q, u) }
        }
    }
    return len(order) == n ? 1 : 0
}

int main() {
    // [1] Эталон исходной страницы: цепочка 0-1-2-3 и пары 4-5, 6-7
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

    dyn i64[] comp = []
    for v in range(n) { push(comp, 0) }
    i64 comps = components(n, adj_start, adj_dest, comp)
    print("dfs visited:", vis, "components:", comps, "labels:", comp)

    // [2] Кан на DAG из исходной страницы: 5->2, 5->0, 4->0, 4->1, 2->3, 3->1
    i64 nd = 6
    dyn i64[] du = [5, 5, 4, 4, 2, 3]
    dyn i64[] dv = [2, 0, 0, 1, 3, 1]
    dyn i64[] dstart = []
    dyn i64[] ddest = []
    build_csr_directed(nd, du, dv, dstart, ddest)
    dyn i64[] order = []
    i64 ok = kahn_topo(nd, dstart, ddest, order)
    print("topo order:", order)

    // Проверка порядка: каждое ребро слева направо
    dyn i64[] rank = []
    for v in range(nd) { push(rank, -1) }
    for i in range(len(order)) { rank[order[i]] = i }
    for i in range(len(du)) {
        if (rank[du[i]] >= rank[dv[i]]) { ok = 0 }
    }
    print("valid topo order:", ok)

    // [3] Цикл 0->1->2->0 плюс хвост 2->3: у всех вершин есть входящее ребро,
    // очередь Кана пуста — покрыто 0 из 4 вершин, детектор цикла сработал
    i64 nc = 4
    dyn i64[] cu = [0, 1, 2, 2]
    dyn i64[] cv = [1, 2, 0, 3]
    dyn i64[] cstart = []
    dyn i64[] cdest = []
    build_csr_directed(nc, cu, cv, cstart, cdest)
    dyn i64[] corder = []
    i64 cok = kahn_topo(nc, cstart, cdest, corder)
    print("cyclic graph: covered", len(corder), "of", nc, "is dag:", cok)

    // [4] bi-контроль: число остовных деревьев K_n по формула Кэли n^(n-2).
    // K_20: 20^18 = 2.62e23 — за i64; i64-версия печатает мусор, bi — истину.
    bi trees = 1
    for i in 1..19 { trees = trees * 20 }
    i64 trees_wrapped = 1
    for i in 1..19 { trees_wrapped = trees_wrapped * 20 }
    bi expect = 262144
    expect = expect * 1000000000000000000 // 2^18 * 10^18 — независимый путь
    print("spanning trees of K_20 (bi):", trees, "i64 (overflow):", trees_wrapped)

    // [5] Стресс: случайный граф n = 20000, m = 40000; BFS обязан уложиться
    // в O(n + m), все дистанции в [-1, n)
    i64 sn = 20000
    dyn i64[] su = []
    dyn i64[] sv = []
    i64 seed = 20261213
    for i in 0..40000 {
        seed = seed * 6364136223846793005 + 1442695040888963407
        push(su, pmod(seed, sn)) // seed уходит в минус: % сохранил бы знак
        seed = seed * 6364136223846793005 + 1442695040888963407
        push(sv, pmod(seed, sn))
    }
    dyn i64[] sstart = []
    dyn i64[] sdest = []
    build_csr(sn, su, sv, sstart, sdest)
    dyn i64[] sdist = []
    for v in range(sn) { push(sdist, -1) }
    bfs(sn, sstart, sdest, 0, sdist)
    i64 reached = 0
    i64 maxd = 0
    for v in range(sn) {
        if (sdist[v] >= 0) {
            reached++
            if (sdist[v] > maxd) { maxd = sdist[v] }
        }
    }
    print("stress: reached", reached, "of", sn, "max dist:", maxd)

    // [6] Цепочка из 5 000 000 вершин: dist[i] == i, сумма d^2 в i128
    // против замкнутой формулы (m(m+1)(2m+1)/6, m = n - 1) — 4.17e19.
    i64 cn = 5000000
    dyn i64[] cdist = []
    for v in range(cn) { push(cdist, -1) }
    dyn i64[] chu = []
    dyn i64[] chv = []
    for v in 0..cn - 1 {
        push(chu, v)
        push(chv, v + 1)
    }
    dyn i64[] chstart = []
    dyn i64[] chdest = []
    build_csr(cn, chu, chv, chstart, chdest)
    bfs(cn, chstart, chdest, 0, cdist)
    i128 sq = 0
    for v in range(cn) {
        if (cdist[v] != v) { return 1 }
        i128 d = cdist[v]
        sq = sq + d * d
    }
    i128 m2 = cn - 1
    // Порядок важен: m(m+1)(2m+1) делится на 6 нацело, а промежуточное /2
    // съедает множитель (2m+1) % 6 == 3 при этом m — результат ровно вдвое меньше
    i128 formula = m2 * (m2 + 1) * (2 * m2 + 1)
    formula = formula / 6
    print("chain 5e6: sum of dist^2 loop:", sq, "formula:", formula)

    // Самопроверка
    if (dist[3] != 3 || dist[4] != -1 || dist[5] != -1) { return 1 }
    if (vis != 4 || comps != 3 || comp[0] != 1 || comp[4] != 2 || comp[6] != 3) { return 1 }
    if (ok != 1 || len(order) != nd) { return 1 }
    if (cok != 0 || len(corder) != 0) { return 1 }
    if (trees != expect) { return 1 }
    if (reached < 1 || maxd >= sn) { return 1 }
    if (sq != formula) { return 1 }
    return 0
}
```

```text
csr starts: [0, 1, 3, 5, 6, 7, 8, 9, 10] dests: [1, 0, 2, 1, 3, 2, 5, 4, 7, 6]
bfs dist from 0: [0, 1, 2, 3, -1, -1, -1, -1]
dfs visited: 4 components: 3 labels: [1, 1, 1, 1, 2, 2, 3, 3]
topo order: [4, 5, 2, 0, 3, 1]
valid topo order: 1
cyclic graph: covered 0 of 4 is dag: 0
spanning trees of K_20 (bi): 262144000000000000000000 i64 (overflow): -2680031486438014976
stress: reached 1220 of 20000 max dist: 9
chain 5e6: sum of dist^2 loop: 41666654166667500000 formula: 41666654166667500000
```

## Грабли и задачи

- **`ref` для динамических массивов не пишется** в вызове: `build_csr(..., ref adj_start)` — синтаксическая ошибка. `dyn`-массивы и так передаются по ссылке; `ref` нужен скалярным параметрам (`ref i64 count`).
- **Печать вложенного массива печатает мусор**: `print(adj)` для `dyn i64[][]` выводит адрес. Храните CSR и печатайте построчно либо плоские массивы целиком — `print(adj_start)` печатает список корректно.
- **Голову очереди дешевле индексом**: копирование хвоста `q = rest` стоит O(len). На эталоне это незаметно, на n = 10^6 — конец производительности; держите `head`-индекс, как в BFS выше.
- **`pmod` для генераторов вершин**: LCG с переполнением i64 уходит в отрицательные числа, и `seed % n` даёт отрицательную вершину — `VA414: IndexOutOfBounds` на первом же обращении к массиву. В модульной арифметике над возможно-отрицательными значениями всегда `pmod`.
- **Порядок операций в замкнутых формулах**: `m(m+1)/2 * (2m+1)/6` в i128 дал результат ровно вдвое меньше истины — `(2m+1) % 6 == 3` съело множитель. Перемножайте всё и делите один раз, когда гарантирована делимость.
- **Кан с циклом не «падает», а недопокрывает**: если все вершины в цикле (плюс зависящие от них) не вошли, `len(order) < n`. Проверяйте покрытие, а не исключение — это и есть детектор ацикличности.

Задачи для добивки: (1) проверка графа на двудольность — раскраска BFS в два цвета с контролем на примере K_3 (не двудолен) и дерева; (2) поиск кратчайшего цикла — BFS из каждой вершины с запретом возврата по родителю, O(n·(n + m)); (3) топосортировка с лексикографически минимальным порядком — Кана на упорядоченной очереди-массиве с поиском минимума, сверка с brute force на DAG из 6 вершин.
