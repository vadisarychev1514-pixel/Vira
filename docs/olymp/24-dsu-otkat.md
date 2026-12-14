# DSU с откатом и офлайн-связность

## Цель и уровень

Динамическая связность офлайн — классика уровня победителя ICPC: рёбра вставляются и удаляются во времени, запросы — «связаны ли u и v в момент t». Решение — DSU с откатом (без path compression, с журналом изменений) плюс сегмент-дерево по времени: каждое ребро активно на интервале, интервалы раскладываются по узлам дерева, DFS по дереву применяет/откатывает объединения.

| Метод | Ограничения | Сложность |
|---|---|---|
| DSU с откатом | n до 1e5, операций до 1e5 | O(log n) на find/unite (дерево без сжатия, по размеру) |
| Офлайн-связность | T событий до 1e5, рёбер до 1e5 | O((T + E log T) log n) |

Типы данных: вершины и времена — `i64`; журнал откатов — плоские массивы записей.

## Модель и инвариант

DSU с откатом: path compression запрещён (его нельзя откатить), вместо него union by size держит глубину дерева O(log n) — find без сжатия остаётся логарифмическим. Каждое объединение пишет запись в журнал: ребёнок, родитель, старый размер родителя, флаг «было ли слияние». Откат до высоты журнала отменяет последние изменения в обратном порядке.

Сегмент по времени: ребро активно на полуинтервале `[l, r)`; оно кладётся в O(log T) узлов дерева, полностью покрывающих интервал. DFS обходит дерево: в узле применяются все его рёбра (snapshot высоты журнала), в листе — момент времени, ответ на запросы листа читается из DSU. Инвариант: на пути от корня к листу DSU содержит ровно рёбра, активные в момент листа.

Главные грабли:

- **Path compression и откат несовместимы:** сжатие путей меняет родителей массово и не журналируется по одной записи на объединение; высота дерева при union by size и так логарифмическая.
- **Записи журнала для неуспешных объединений:** unite уже связанных вершин тоже оставляет запись (пустую), иначе высоты снепшотов на разных ветвях DFS разъезжаются.
- **Восстановление размера:** откат обязан вернуть и родителя, и размер; забытый размер ломает инвариант union by size и глубину растёт линейно молча.
- **Интервалы рёбер:** remove закрывает интервал моментом удаления; ребро, не удалённое до конца, активно до T. Непарная пара (min,max) нормируется при записи интервала, иначе remove не найдёт свой add.

## Итог на Vira

DSU с откатом (union by size, журнал записей) и офлайн-связность сегмент-деревом по времени на CSR-раскладке интервалов. Самопроверка: таймлайн из 11 событий, ответы запросов `[1, 0, 1, 0, 1]`.

```va
// DSU с откатом + офлайн-связность: сегментное дерево по времени (CSR-раскладка).
// Журнал: child/parent/старый размер/merged на каждое unite (даже без слияния).
// Самопроверка: ответы запросов таймлайна равны [1,0,1,0,1].

global dyn i64[] dsu_p = []
global dyn i64[] dsu_sz = []
global dyn i64[] h_child = []
global dyn i64[] h_parent = []
global dyn i64[] h_size = []
global dyn i64[] h_merged = []

void dsu_init(i64 n) {
    dsu_p = []
    dsu_sz = []
    h_child = []
    h_parent = []
    h_size = []
    h_merged = []
    i64 i = 0
    while (i < n) { push(dsu_p, i); push(dsu_sz, 1); i++ }
}

i64 dsu_find(i64 x) {
    while (dsu_p[x] != x) { x = dsu_p[x] }
    return x
}

void dsu_unite(i64 a, i64 b) {
    a = dsu_find(a)
    b = dsu_find(b)
    if (a == b) {
        push(h_child, -1); push(h_parent, -1); push(h_size, 0); push(h_merged, 0)
        return
    }
    if (dsu_sz[a] > dsu_sz[b]) {
        i64 t = a
        a = b
        b = t
    }
    push(h_child, a); push(h_parent, b); push(h_size, dsu_sz[b]); push(h_merged, 1)
    dsu_p[a] = b
    dsu_sz[b] += dsu_sz[a]
}

i64 dsu_snapshot() { return len(h_child) }

void dsu_rollback(i64 snap) {
    while (len(h_child) > snap) {
        i64 child = pop(h_child)
        i64 parent = pop(h_parent)
        i64 oldsize = pop(h_size)
        i64 merged = pop(h_merged)
        if (merged == 1) {
            dsu_p[child] = child
            dsu_sz[parent] = oldsize
        }
    }
}

// --- сегментное дерево по времени ---
global dyn i64[] seg_start = []
global dyn i64[] seg_cnt = []
global dyn i64[] seg_u = []
global dyn i64[] seg_v = []
global dyn i64[] ev_type = []
global dyn i64[] ev_u = []
global dyn i64[] ev_v = []
global dyn i64[] answers = []

void seg_add_count(i64 node, i64 l, i64 r, i64 ql, i64 qr) {
    if (qr <= l || r <= ql) { return }
    if (ql <= l && r <= qr) { seg_cnt[node] += 1; return }
    i64 mid = (l + r) / 2
    seg_add_count(node * 2, l, mid, ql, qr)
    seg_add_count(node * 2 + 1, mid, r, ql, qr)
}

void seg_add_fill(i64 node, i64 l, i64 r, i64 ql, i64 qr, i64 u, i64 v, dyn i64[] cursor) {
    if (qr <= l || r <= ql) { return }
    if (ql <= l && r <= qr) {
        i64 p = cursor[node]
        seg_u[p] = u
        seg_v[p] = v
        cursor[node] += 1
        return
    }
    i64 mid = (l + r) / 2
    seg_add_fill(node * 2, l, mid, ql, qr, u, v, cursor)
    seg_add_fill(node * 2 + 1, mid, r, ql, qr, u, v, cursor)
}

void seg_dfs(i64 node, i64 l, i64 r) {
    i64 snap = dsu_snapshot()
    i64 e = seg_start[node]
    i64 end = seg_start[node] + seg_cnt[node]
    while (e < end) {
        dsu_unite(seg_u[e], seg_v[e])
        e++
    }
    if (r - l == 1) {
        if (ev_type[l] == 2) {
            push(answers, dsu_find(ev_u[l]) == dsu_find(ev_v[l]) ? 1 : 0)
        }
    } else {
        i64 mid = (l + r) / 2
        seg_dfs(node * 2, l, mid)
        seg_dfs(node * 2 + 1, mid, r)
    }
    dsu_rollback(snap)
}

dyn i64[] offline_conn(i64 T, dyn i64[] types, dyn i64[] us, dyn i64[] vs) {
    ev_type = types
    ev_u = us
    ev_v = vs
    // интервалы активности рёбер: стек открытых add'ов
    dyn i64[] iu = []
    dyn i64[] iv = []
    dyn i64[] il = []
    dyn i64[] ir = []
    dyn i64[] open_u = []
    dyn i64[] open_v = []
    dyn i64[] open_t = []
    i64 t = 0
    while (t < T) {
        i64 u = us[t]
        i64 v = vs[t]
        if (u > v) { i64 tmp = u; u = v; v = tmp }
        if (types[t] == 0) {
            push(open_u, u); push(open_v, v); push(open_t, t)
        } elif (types[t] == 1) {
            i64 k = len(open_u) - 1
            while (k >= 0 && !(open_u[k] == u && open_v[k] == v)) { k-- }
            if (k >= 0) {
                push(iu, u); push(iv, v); push(il, open_t[k]); push(ir, t)
                i64 last = len(open_u) - 1
                open_u[k] = open_u[last]
                open_v[k] = open_v[last]
                open_t[k] = open_t[last]
                pop(open_u); pop(open_v); pop(open_t)
            }
        }
        t++
    }
    i64 k = 0
    while (k < len(open_u)) {
        push(iu, open_u[k]); push(iv, open_v[k]); push(il, open_t[k]); push(ir, T)
        k++
    }
    // CSR-раскладка сегментного дерева: 4*T узлов (1-индексация кучи)
    i64 nodes = 4 * T + 5
    seg_cnt = []
    seg_start = []
    i64 i = 0
    while (i < nodes) { push(seg_cnt, 0); push(seg_start, 0); i++ }
    k = 0
    while (k < len(iu)) {
        seg_add_count(1, 0, T, il[k], ir[k])
        k++
    }
    i64 acc = 0
    i = 0
    while (i < nodes) {
        seg_start[i] = acc
        acc += seg_cnt[i]
        i++
    }
    seg_u = []
    seg_v = []
    i = 0
    while (i < acc) { push(seg_u, 0); push(seg_v, 0); i++ }
    dyn i64[] cursor = []
    i = 0
    while (i < nodes) { push(cursor, seg_start[i]); i++ }
    k = 0
    while (k < len(iu)) {
        seg_add_fill(1, 0, T, il[k], ir[k], iu[k], iv[k], cursor)
        k++
    }
    answers = []
    dsu_init(64)
    seg_dfs(1, 0, T)
    return answers
}

int main() {
    // t: 0 add01, 1 add12, 2 q02=1, 3 rem12, 4 q02=0, 5 add23,
    //    6 add03, 7 q13=1, 8 rem01, 9 q01=0, 10 q02=1
    dyn i64[] types = [0, 0, 2, 1, 2, 0, 0, 2, 1, 2, 2]
    dyn i64[] us =    [0, 1, 0, 1, 0, 2, 0, 1, 0, 0, 0]
    dyn i64[] vs =    [1, 2, 2, 2, 2, 3, 3, 3, 1, 1, 2]
    dyn i64[] ans = offline_conn(11, types, us, vs)
    dyn i64[] exp = [1, 0, 1, 0, 1]
    for i in range(5) { if (ans[i] != exp[i]) { print("fail", i); return 1 } }
    print("offline connectivity ok")
    return 0
}
```

## Грабли и задачи

Частые ошибки в DSU с откатом:

- **Сжатие путей «для скорости»:** даёт O(α) find, но откатить его структурами на запись в журнал нельзя — глубина по размеру уже логарифмическая, сжатие не нужно.
- **Пропуск пустой записи при неуспешном unite:** снепшоты соседних ветвей DFS обязаны совпадать по высоте, иначе откат одной ветви съест чужие изменения.
- **Непарная нормализация рёбер:** add(2,1) и remove(1,2) должны совпадать после нормализации (min, max), иначе интервал не закроется и ребро «зависнет» активным до конца.
- **Размер в журнале:** откат восстанавливает и родителя, и размер; только родителя — и union by size перестаёт работать, глубина деградирует до линейной молча.

Задачи для добивки:

1. Динамический MST офлайн: тот же приём по времени с сортировкой рёбер по весу внутри периода активности и DSU с откатом для проверки связности порогов.
2. Двусторонняя связность офлайн: офлайн-мосты через DSU с откатом и счётчиком количества мостов в дереве (Komponent/e-maxx техника CP-algorithms).
3. Параллельный бинарный поиск: вместо ответов «связаны ли» — поиск момента первого соединения пары вершин при монотонных добавлениях рёбер.
