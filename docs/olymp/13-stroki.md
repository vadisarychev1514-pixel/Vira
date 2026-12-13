# Строки: хеши и поиск подстрок

## Цель и уровень

Четыре инструмента: **полиномиальный хеш** (сравнение подстрок за O(1) после предпосчёта), **префикс-функция**, **Z-функция** и **KMP** (все вхождения образца за O(n + m)). Школьная лестница: наивный поиск — муниципальный этап, хеши и префикс-функция — региональный, устойчивость к анти-тестам и «число различных подстрок» — финал Всероссийской. В терминах ICPC: KMP и хеши — база дивизиона 2, уровень призёра региона; двойное хеширование против анти-тестов — предмет дивизиона 1, минимум победителя.

| Инструмент | Типичные ограничения | Целевая сложность | Типы |
|---|---|---|---|
| Двойной полиномиальный хеш | длина до 1e6, запросов до 1e5 | предпосчёт O(n), запрос O(1) | i64 |
| KMP и префикс-функция | n + m до 2e6 | O(n + m) | i64 |

Типы данных: `i64`. Модули около 1e9 дают произведения `pref[l] * pw[r-l]` до ~1e18 — влезает в i64 (9.2e18). Если свести двойной хеш через CRT к одному модулю ~1e18, произведение вырастает до ~1e36 — нужен `i128`. `bi` не требуется: модульную арифметику закрывает `pmod`.

## Модель и инвариант

Хеш: массивы `pref[i]` (хеш префикса длины i) и `pw[i]` (степени основания B). Инвариант: `pref[i] = pref[i-1] * B + s[i]` по модулю; хеш подстроки `[l, r)` восстанавливается как `pmod(pref[r] - pref[l] * pw[r - l], M)`. Знак критичен: разность отрицательна примерно в половине запросов, а `%` в Vira сохраняет знак делимого — без `pmod` ответ уходит в минус и хеши начинают «равномерно врать».

KMP: `j` — сколько символов образца совпало к моменту обработки `text[i]` (инвариант: `text[i-j..i) == pat[0..j)`); `pi[k]` — длина наибольшей границы `s[0..k]`, совпадающей суффиксом и префиксом; откат `j = pi[j-1]` — переход к следующей по длине границе, поэтому суммарно амортизация линейна. Z-функция: `z[i]` — длина общего префикса `s` и `s[i..]`; окно `[l, r)` — самый правый совпавший сегмент, из него берётся стартовое значение `z[i]` до добивания.

Главные грабли:

- **Один модуль ломается анти-тестами** — коллизии на периодических строках ищутся генераторами за минуты. Обязателен двойной хеш двумя парами (основание, модуль).
- **Знаковые байты.** `s[i]` в Vira — знаковый байт `i32`: байты >= 128 приходят отрицательными; для хеша прибавляйте 256. Кириллица занимает два байта — `len(s)` считает байты, не символы.
- **Dict с нестроковыми ключами в Vira падает** — таблицы «этот хеш уже видел» держите сортированными массивами или Dict со строковыми ключами.
- **Вырожденные входы:** пустой образец, образец длиннее текста, образец равен тексту, строки `aaaa...` — худший случай наивного поиска O(n * m) и лучший для KMP.

## Брутфорс на Python

Посимвольное сравнение подстрок, поиск вхождений за O(n * m), префикс-функция и Z-функция по определению. Две демонстрации: слабый модуль (M = 97, B = 3) ловится коллизией на коротком алфавите; двойной хеш с модулями из текста не расходится с посимвольной сверкой.

```python
# Брутфорс: посимвольное сравнение подстрок, поиск O(n*m), префикс-функция
# и Z-функция по определению. Плюс модельная демонстрация коллизий хеша.
import random

random.seed(20261213)

def substr_eq(s, l1, r1, l2, r2):
    if r1 - l1 != r2 - l2:
        return False
    for i in range(r1 - l1):
        if s[l1 + i] != s[l2 + i]:
            return False
    return True

def find_naive(s, pat):
    hits = []
    for i in range(len(s) - len(pat) + 1):
        if s[i:i + len(pat)] == pat:       # посимвольное сравнение внутри
            hits.append(i)
    return hits

def prefix_fn_naive(s):
    n = len(s)
    pi = [0] * n
    for k in range(n):
        for length in range(k, 0, -1):     # наибольшая граница по определению
            if s[:length] == s[k - length + 1:k + 1]:
                pi[k] = length
                break
    return pi

def z_fn_naive(s):
    n = len(s)
    z = [0] * n
    for i in range(n):
        j = 0
        while i + j < n and s[j] == s[i + j]:
            j += 1
        z[i] = j
    return z

# Ручные крайние случаи
assert find_naive("aaaa", "aa") == [0, 1, 2]        # перекрывающиеся
assert find_naive("abc", "abcd") == []              # образец длиннее текста
assert find_naive("abc", "") == [0, 1, 2, 3]        # пустой образец: n+1 позиций
assert find_naive("abc", "abc") == [0]              # образец равен тексту
assert prefix_fn_naive("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
assert z_fn_naive("aabxaab") == [7, 1, 0, 0, 3, 1, 0]
assert substr_eq("abacabad", 0, 4, 4, 8) is False   # abac vs abad
print("ручные крайние случаи: OK")

def weak_hash(s, l, r, B, M):
    h = 0
    for i in range(l, r):
        h = (h * B + ord(s[i])) % M
    return h

# Слабый модуль: коллизии на алфавите {a, b} ищутся мгновенно
M, B = 97, 3
collisions = 0
example = None
for t in range(60):
    s = "".join(random.choice("ab") for _ in range(12))
    done = False
    for l1 in range(12):
        for r1 in range(l1 + 1, 13):
            for l2 in range(12):
                for r2 in range(l2 + 1, 13):
                    if r1 - l1 == r2 - l2 and (l1, r1) != (l2, r2):
                        if weak_hash(s, l1, r1, B, M) == weak_hash(s, l2, r2, B, M) \
                           and not substr_eq(s, l1, r1, l2, r2):
                            collisions += 1
                            if example is None:
                                example = s[l1:r1] + " vs " + s[l2:r2]
                            done = True
                            break
                if done:
                    break
            if done:
                break
        if done:
            break
print("коллизий слабого хеша (M=97, B=3) поймано:", collisions, "; пример:", example)

# Двойной хеш с модулями из текста против посимвольной сверки
M1, M2, HB = 1000000007, 998244353, 131

def build_hash(s, M):
    pref, pw = [0], [1]
    for ch in s:
        c = ord(ch)                    # байт, как s[i] в Vira
        pref.append((pref[-1] * HB + c) % M)
        pw.append(pw[-1] * HB % M)
    return pref, pw

def hash_range(pref, pw, l, r, M):
    return (pref[r] - pref[l] * pw[r - l]) % M   # Python % всегда >= 0

tests = 0
false_eq = 0
for t in range(120):
    s = "".join(random.choice("ab") for _ in range(random.randint(1, 24)))
    if t % 3 == 0:                     # периодические — худший случай
        base = "".join(random.choice("ab") for _ in range(random.randint(1, 4)))
        s = (base * 8)[:24]
    p1, w1 = build_hash(s, M1)
    p2, w2 = build_hash(s, M2)
    for q in range(8):
        l1 = random.randrange(len(s))
        r1 = random.randrange(l1 + 1, len(s) + 1)
        l2 = random.randrange(len(s))
        r2 = random.randrange(l2 + 1, len(s) + 1)
        tests += 1
        heq = (hash_range(p1, w1, l1, r1, M1) == hash_range(p1, w1, l2, r2, M1)
               and hash_range(p2, w2, l1, r1, M2) == hash_range(p2, w2, l2, r2, M2))
        if heq != substr_eq(s, l1, r1, l2, r2):
            false_eq += 1
assert false_eq == 0
print(f"двойной хеш против посимвольной сверки: {tests} запросов, расхождений 0")
```

## Норм алгос на Python

Хеши: предпосчёт O(n), каждый запрос сравнения подстрок O(1) против O(длина) у посимвольной сверки. KMP: O(n + m) против O(n * m) у наивного поиска — на тексте 1e6 и образце 1e3 это миллионы против миллиардов сравнений. Память обоих — O(n).

```python
# Оптимизация: префиксные хеши (предпосчёт O(n), запрос O(1)) и KMP
# (все вхождения за O(n+m)). Сверка с брутфорсом на случайных строках
# над {a, b}, затем прогон на строке конкурсного размера.
import random

random.seed(20261213)

M1, M2, HB = 1000000007, 998244353, 131

def build_hash(s, M):
    pref, pw = [0], [1]
    for ch in s:
        c = ord(ch)                    # байт, как s[i] в Vira
        pref.append((pref[-1] * HB + c) % M)
        pw.append(pw[-1] * HB % M)
    return pref, pw

def hash_range(pref, pw, l, r, M):
    return (pref[r] - pref[l] * pw[r - l]) % M

def hashes_eq(p1, w1, p2, w2, l1, r1, l2, r2):
    return (hash_range(p1, w1, l1, r1, M1) == hash_range(p1, w1, l2, r2, M1)
            and hash_range(p2, w2, l1, r1, M2) == hash_range(p2, w2, l2, r2, M2))

def prefix_fn(s):
    n = len(s)
    pi = [0] * n
    for i in range(1, n):
        j = pi[i - 1]
        while j > 0 and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
        pi[i] = j
    return pi

def kmp_find_all(text, pat):
    hits = []
    m = len(pat)
    if m == 0 or len(text) < m:
        return hits
    pi = prefix_fn(pat)
    j = 0
    for i in range(len(text)):
        while j > 0 and text[i] != pat[j]:
            j = pi[j - 1]
        if text[i] == pat[j]:
            j += 1
        if j == m:
            hits.append(i - m + 1)
            j = pi[j - 1]
    return hits

def prefix_fn_naive(s):                # эталон по определению
    n = len(s)
    pi = [0] * n
    for k in range(n):
        for length in range(k, 0, -1):
            if s[:length] == s[k - length + 1:k + 1]:
                pi[k] = length
                break
    return pi

def find_naive(s, pat):
    return [i for i in range(len(s) - len(pat) + 1) if s[i:i + len(pat)] == pat]

# Сверка KMP и префикс-функции с наивными версиями
for t in range(150):
    text = "".join(random.choice("ab") for _ in range(random.randint(1, 30)))
    pat = "".join(random.choice("ab") for _ in range(random.randint(1, 6)))
    assert kmp_find_all(text, pat) == find_naive(text, pat), (text, pat)
    if len(text) <= 18:
        assert prefix_fn(text) == prefix_fn_naive(text), text

# Сверка хеш-равенства с посимвольным сравнением
for t in range(150):
    s = "".join(random.choice("ab") for _ in range(random.randint(1, 24)))
    if t % 2 == 0:
        base = "".join(random.choice("ab") for _ in range(random.randint(1, 3)))
        s = (base * 10)[:24]
    p1, w1 = build_hash(s, M1)
    p2, w2 = build_hash(s, M2)
    for q in range(6):
        l1 = random.randrange(len(s)); r1 = random.randrange(l1 + 1, len(s) + 1)
        l2 = random.randrange(len(s)); r2 = random.randrange(l2 + 1, len(s) + 1)
        assert hashes_eq(p1, w1, p2, w2, l1, r1, l2, r2) == (s[l1:r1] == s[l2:r2])

# Граница масштаба: текст 200 000, периодический паттерн
text = ("ab" * 100000)                     # ababab...ab длины 200000
pat = "abab"
hits = kmp_find_all(text, pat)
p1, w1 = build_hash(text, M1)
print("kmp на n=200000, m=4: вхождений", len(hits),
      ", хеш начала текста:", p1[-1])
print("сверка с наивными версиями на случайных строках: OK")
```

## Итог на Vira

Двойной полиномиальный хеш: два модуля из текста (`M1 = 1000000007`, `M2 = 998244353`, основание `B = 131`), разность нормируется `pmod`. Самопроверка сверяет равенство хешей с прямым посимвольным сравнением, включая заведомо разные подстроки.

```va
// Полиномиальный хеш подстрок: двойное хеширование двумя модулями.
// pref[i] — хеш префикса; хеш подстроки [l, r):
// (pref[r] - pref[l] * B^(r-l)) по модулю, нормированный pmod в [0, M).
// Самопроверка: равенство хешей сверяется с прямым посимвольным сравнением
// на серии запросов, включая заведомо разные подстроки.

i64 hash_range(i64 l, i64 r, dyn i64[] pref, i64 B, i64 M, dyn i64[] pw) {
    i64 h = pref[r] - pref[l] * pw[r - l]
    return pmod(h, M)
}

int main() {
    str s = "abacabadabacaba"
    i64 n = len(s)

    i64 M1 = 1000000007
    i64 M2 = 998244353
    i64 B = 131

    // Префиксные хеши и степени основания для обоих модулей
    dyn i64[] pref1 = []
    dyn i64[] pref2 = []
    push(pref1, 0)
    push(pref2, 0)
    for i in range(n) {
        push(pref1, pmod(pref1[i] * B + s[i], M1))
        push(pref2, pmod(pref2[i] * B + s[i], M2))
    }
    dyn i64[] pw1 = []
    dyn i64[] pw2 = []
    push(pw1, 1)
    push(pw2, 1)
    for i in range(n) {
        push(pw1, pmod(pw1[i] * B, M1))
        push(pw2, pmod(pw2[i] * B, M2))
    }

    // Серия запросов: пары подстрок [l1, r1) и [l2, r2)
    dyn i64[] Q = [
        0, 4, 8, 12,   // "abac" == "abac" — начало и повтор
        0, 3, 4, 7,    // "aba" == "aba"
        1, 3, 9, 11,   // "ba" == "ba"
        0, 4, 4, 8,    // "abac" == "abad" — разные!
        2, 5, 10, 13   // "aca" == "aca"
    ]
    bool ok = true
    for q in range(5) {
        i64 l1 = Q[q * 4 + 0]
        i64 r1 = Q[q * 4 + 1]
        i64 l2 = Q[q * 4 + 2]
        i64 r2 = Q[q * 4 + 3]
        bool eq = (r1 - l1) == (r2 - l2)
        if (eq) {
            for i in 0..r1 - l1 {
                if (s[l1 + i] != s[l2 + i]) { eq = false }
            }
        }
        bool h1 = hash_range(l1, r1, pref1, B, M1, pw1) == hash_range(l2, r2, pref1, B, M1, pw1)
        bool h2 = hash_range(l1, r1, pref2, B, M2, pw2) == hash_range(l2, r2, pref2, B, M2, pw2)
        bool heq = h1 && h2
        print("q", q, ": bytes", eq, "hashes", heq)
        if (eq != heq) { ok = false }
    }

    if (!ok) { return 1 }
    return 0
}
```

```text
q 0 : bytes 1 hashes 1
q 1 : bytes 1 hashes 1
q 2 : bytes 1 hashes 1
q 3 : bytes 0 hashes 0
q 4 : bytes 1 hashes 1
```

KMP и Z-функция: линейный поиск всех вхождений. Самопроверка — найденные позиции сверяются с ожидаемым списком, каждое вхождение дополнительно проверяется посимвольно.

```va
// KMP и Z-функция: линейный поиск всех вхождений образца.
// prefix_fn — префикс-функция, z_fn — Z-функция.
// Самопроверка: найденные позиции сверяются с ожидаемым списком, и каждое
// вхождение дополнительно проверяется посимвольно.

dyn i64[] prefix_fn(str s) {
    i64 n = len(s)
    dyn i64[] pi = []
    for i in range(n) { push(pi, 0) }
    for i in 1..n {
        i64 j = pi[i - 1]
        while (j > 0 && s[i] != s[j]) {
            j = pi[j - 1]
        }
        if (s[i] == s[j]) { j++ }
        pi[i] = j
    }
    return pi
}

dyn i64[] z_fn(str s) {
    i64 n = len(s)
    dyn i64[] z = []
    for i in range(n) { push(z, 0) }
    z[0] = n
    i64 l = 0
    i64 r = 0
    for i in 1..n {
        if (i < r) {
            i64 inside = z[i - l]
            if (r - i < inside) { inside = r - i }
            z[i] = inside
        }
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) {
            z[i]++
        }
        if (i + z[i] > r) {
            l = i
            r = i + z[i]
        }
    }
    return z
}

dyn i64[] kmp_find_all(str text, str pat) {
    dyn i64[] hits = []
    i64 m = len(pat)
    if (m == 0 || len(text) < m) { return hits }
    dyn i64[] pi = prefix_fn(pat)
    i64 j = 0
    for i in range(len(text)) {
        while (j > 0 && text[i] != pat[j]) {
            j = pi[j - 1]
        }
        if (text[i] == pat[j]) { j++ }
        if (j == m) {
            push(hits, i - m + 1)
            j = pi[j - 1]
        }
    }
    return hits
}

int main() {
    str text = "ababaababa"
    str pat = "aba"
    dyn i64[] hits = kmp_find_all(text, pat)
    print("kmp hits:", hits)

    // Префикс-функция образца и Z-функция составного текста
    print("prefix_fn(aba):", prefix_fn(pat))
    print("z(ababaababa):", z_fn(text))

    // Самопроверка: ожидаем [0, 2, 5, 7]; каждое вхождение сверяем посимвольно
    dyn i64[] expect = [0, 2, 5, 7]
    bool ok = len(hits) == len(expect)
    for i in range(len(hits)) {
        if (hits[i] != expect[i]) { ok = false }
        for j in 0..len(pat) {
            if (text[hits[i] + j] != pat[j]) { ok = false }
        }
    }
    print("all hits verified:", ok)

    if (!ok) { return 1 }
    return 0
}
```

```text
kmp hits: [0, 2, 5, 7]
prefix_fn(aba): [0, 0, 1]
z(ababaababa): [10, 0, 3, 0, 1, 5, 0, 3, 0, 1]
all hits verified: 1
```

## Грабли и задачи

Перенос с Python на Vira:

- `(a - b) % M` в Vira может дать минус (`%` сохраняет знак делимого) — только `pmod(a - b, M)`. В Python `%` всегда неотрицателен, поэтому перенос «в лоб» молча ломает хеш.
- `s[i]` — знаковый байт `i32`: для байтов >= 128 прибавляйте 256, иначе хеши «расширенных» строк разъедутся со сверкой.
- Срезов `s[l:r]` нет — их и заменяет хеш: сравнение подстрок двумя префиксными значениями вместо копирования.
- Функции возвращают массивы напрямую (`dyn i64[] prefix_fn(str s)`); приёмник объявляется как `dyn i64[]` — без явного типа не скомпилируется.
- Для подсчёта «видел ли такой хеш» Dict с числовыми ключами не годится — сортируйте массив хешей и ищите `lower_bound` (см. [03](03-binpoisk.md)).

Задачи для добивки:

1. Число различных подстрок длины k: снимите хеши всех подстрок длины k, отсортируйте, посчитайте соседние различные. Сложность O(n log n); сверьте на "aaaa" (ответ 1) и "abab" (ответ 2 для k = 2).
2. Минимальный циклический сдвиг: склейте s с самим собой, снимите хеши всех n кандидатов и сравните кандидатами через бинпоиск по длине совпадающего префикса.
3. Наибольший палиндром-суффикс: прямой хеш строки и обратный хеш; для каждого правого конца бинпоиском найдите наибольшую длину палиндрома, оканчивающегося там.
