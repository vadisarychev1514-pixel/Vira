# Строки: хеши и поиск подстрок

Три инструмента работы со строками: полиномиальный хеш для сравнения подстрок за $O(1)$ после предпосчёта, префикс-функция и Z-функция как основа линейного поиска KMP. Строки в Vira байтовые: `len(s)` — длина в байтах, `s[i]` — знаковый байт `i32` (для байтов `>= 128` добавляйте `256`).

## Полиномиальный хеш с двумя модулями

Хеш префикса: `pref[i] = pref[i-1] * B + s[i]` по модулю. Хеш подстроки `[l, r)`: `pref[r] - pref[l] * B^(r-l)`, нормированный `pmod` в неотрицательный диапазон. Один модуль уязвим для коллизий на анти-тестах, поэтому в примере — двойное хеширование двумя парами (основание, модуль). Самопроверка сверяет равенство хешей с прямым посимвольным сравнением, включая заведомо разные подстроки.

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

## Префикс-функция, Z-функция и KMP

Префикс-функция `pi[k]` — длина наибольшего собственного суффикса `s[0..k]`, совпадающего с префиксом. Z-функция `z[i]` — длина наибольшего общего префикса `s` и `s[i..]`. KMP ищет все вхождения образца за $O(n + m)$, поддерживая `j` — число совпавших символов. Самопроверка: позиции сверяются с ожидаемым списком и посимвольно.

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

## Подводные камни

- **Отрицательные хеши.** Разность `pref[r] - pref[l] * pw[...]` отрицательна примерно в половине случаев; `pmod` обязателен, `%` в Vira сохраняет знак делимого.
- **Кириллица — два байта.** Хеш по байтам работает корректно и для UTF-8 (байтовая последовательность детерминирована), но длина подстроки в байтах не равна числу символов.
- **Сравнение строк `==` и `!=`** сравнивает содержимое; сортировка `sort` упорядочивает `dyn str[]` лексикографически.
