#!/usr/bin/env python3
"""Генератор runtime/prelude.lang — автоподключаемой стандартной прелюдии Vira.

Каждая функция — обычный код на самом Vira: прелюдия подмешивается драйвером
перед исходником пользовательской программы (см. compile_file), поэтому
новые имена доступны без import и без ручного LLVM IR.
Запуск: python3 tools/gen_prelude.py
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "runtime" / "prelude.lang"
S64 = lambda x: x - 2**64 if x >= 2**63 else x

F = []  # (name, signature, body_lines)


def fn(name, sig, body):
    F.append((name, sig, body.strip("\n")))


# ============================ СТРОКИ ============================
fn("str_contains", "i32 str_contains(str s, str sub)", """
    if (str_find(s, sub) >= 0) { return 1 }
    return 0
""")
fn("str_rfind", "i64 str_rfind(str s, str sub)", """
    i64 n = len(s)
    i64 m = len(sub)
    if (m == 0) { return n }
    i64 i = n - m
    while (i >= 0) {
        i64 j = 0
        while (j < m && s[i + j] == sub[j]) { j++ }
        if (j == m) { return i }
        i--
    }
    return -1
""")
fn("str_count_occ", "i64 str_count_occ(str s, str sub)", """
    i64 m = len(sub)
    if (m == 0) { return 0 }
    i64 c = 0
    i64 i = 0
    i64 n = len(s)
    while (i <= n - m) {
        i64 j = 0
        while (j < m && s[i + j] == sub[j]) { j++ }
        if (j == m) { c++; i += m } else { i++ }
    }
    return c
""")
fn("str_slice", "str str_slice(str s, i64 a, i64 b)", """
    i64 n = len(s)
    if (a < 0) { a = 0 }
    if (b > n) { b = n }
    if (b <= a) { return "" }
    str r = mall(i8, b - a + 1)
    i64 k = 0
    i64 i = a
    while (i < b) { r[k] = s[i]; i++; k++ }
    r[k] = 0
    return r
""")
fn("str_take", "str str_take(str s, i64 n)", """
    if (n <= 0) { return "" }
    if (n >= len(s)) { return s }
    return str_slice(s, 0, n)
""")
fn("str_drop", "str str_drop(str s, i64 n)", """
    if (n <= 0) { return s }
    if (n >= len(s)) { return "" }
    return str_slice(s, n, len(s))
""")
fn("str_take_last", "str str_take_last(str s, i64 n)", """
    if (n <= 0) { return "" }
    if (n >= len(s)) { return s }
    return str_slice(s, len(s) - n, len(s))
""")
fn("str_drop_last", "str str_drop_last(str s, i64 n)", """
    if (n <= 0) { return s }
    if (n >= len(s)) { return "" }
    return str_slice(s, 0, len(s) - n)
""")
fn("str_trim_left", "str str_trim_left(str s)", """
    i64 i = 0
    i64 n = len(s)
    while (i < n && (s[i] == 32 || s[i] == 9 || s[i] == 10 || s[i] == 13)) { i++ }
    return str_slice(s, i, n)
""")
fn("str_trim_right", "str str_trim_right(str s)", """
    i64 j = len(s)
    while (j > 0 && (s[j - 1] == 32 || s[j - 1] == 9 || s[j - 1] == 10 || s[j - 1] == 13)) { j-- }
    return str_slice(s, 0, j)
""")
fn("str_trim_char", "str str_trim_char(str s, i32 c)", """
    i64 i = 0
    i64 j = len(s)
    while (i < j && s[i] == c) { i++ }
    while (j > i && s[j - 1] == c) { j-- }
    return str_slice(s, i, j)
""")
fn("str_trim_prefix", "str str_trim_prefix(str s, str p)", """
    if (str_starts_with(s, p) == 1) { return str_drop(s, len(p)) }
    return s
""")
fn("str_trim_suffix", "str str_trim_suffix(str s, str p)", """
    if (str_ends_with(s, p) == 1) { return str_drop_last(s, len(p)) }
    return s
""")
fn("str_ljust_c", "str str_ljust_c(str s, i64 w, i32 c)", """
    str r = s
    while (len(r) < w) { r = r + chr(c) }
    return r
""")
fn("str_rjust_c", "str str_rjust_c(str s, i64 w, i32 c)", """
    str r = s
    while (len(r) < w) { r = chr(c) + r }
    return r
""")
fn("str_center_c", "str str_center_c(str s, i64 w, i32 c)", """
    i64 n = len(s)
    if (n >= w) { return s }
    i64 total = w - n
    i64 left = total / 2
    str r = s
    i64 i = 0
    while (i < left) { r = chr(c) + r; i++ }
    while (len(r) < w) { r = r + chr(c) }
    return r
""")
fn("str_cmp", "i64 str_cmp(str a, str b)", """
    i64 n = len(a)
    i64 m = len(b)
    i64 lim = n
    if (m < lim) { lim = m }
    i64 i = 0
    while (i < lim) {
        if (a[i] != b[i]) {
            if (a[i] < b[i]) { return -1 }
            return 1
        }
        i++
    }
    if (n == m) { return 0 }
    if (n < m) { return -1 }
    return 1
""")
fn("str_lower_code", "i32 str_lower_code(i32 c)", """
    if (c >= 65 && c <= 90) { return c + 32 }
    return c
""")
fn("str_upper_code", "i32 str_upper_code(i32 c)", """
    if (c >= 97 && c <= 122) { return c - 32 }
    return c
""")
fn("str_cmp_ci", "i64 str_cmp_ci(str a, str b)", """
    str x = str_to_lower(a)
    str y = str_to_lower(b)
    return str_cmp(x, y)
""")
fn("str_is_blank", "i32 str_is_blank(str s)", """
    i64 i = 0
    while (i < len(s)) {
        if (s[i] != 32 && s[i] != 9 && s[i] != 10 && s[i] != 13) { return 0 }
        i++
    }
    return 1
""")
fn("str_is_lowercase", "i32 str_is_lowercase(str s)", """
    if (len(s) == 0) { return 0 }
    i64 i = 0
    while (i < len(s)) {
        if (s[i] >= 65 && s[i] <= 90) { return 0 }
        i++
    }
    return 1
""")
fn("str_is_uppercase", "i32 str_is_uppercase(str s)", """
    if (len(s) == 0) { return 0 }
    i64 i = 0
    while (i < len(s)) {
        if (s[i] >= 97 && s[i] <= 122) { return 0 }
        i++
    }
    return 1
""")
fn("str_count_char", "i64 str_count_char(str s, i32 c)", """
    i64 n = 0
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == c) { n++ }
        i++
    }
    return n
""")
fn("str_index_char", "i64 str_index_char(str s, i32 c)", """
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == c) { return i }
        i++
    }
    return -1
""")
fn("str_rindex_char", "i64 str_rindex_char(str s, i32 c)", """
    i64 i = len(s) - 1
    while (i >= 0) {
        if (s[i] == c) { return i }
        i--
    }
    return -1
""")
fn("str_remove_char", "i32 str_remove_char_marker(str s, i32 c)", """
    return 0
""")  # placeholder replaced below (удалён из выдачи)
F.pop()
fn("str_remove_char", "str str_remove_char(str s, i32 c)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        if (s[i] != c) { r = r + chr(s[i]) }
        i++
    }
    return r
""")
fn("str_replace_char", "str str_replace_char(str s, i32 from_c, i32 to_c)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == from_c) { r = r + chr(to_c) } else { r = r + chr(s[i]) }
        i++
    }
    return r
""")
fn("str_keep_range", "str str_keep_range(str s, i32 lo, i32 hi)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        if (s[i] >= lo && s[i] <= hi) { r = r + chr(s[i]) }
        i++
    }
    return r
""")
fn("str_digits_only", "str str_digits_only(str s)", """
    return str_keep_range(s, 48, 57)
""")
fn("str_words", "dyn str[] str_words(str s)", """
    dyn str[] out
    i64 n = len(s)
    i64 i = 0
    while (i < n) {
        while (i < n && (s[i] == 32 || s[i] == 9 || s[i] == 10 || s[i] == 13)) { i++ }
        i64 j = i
        while (j < n && s[j] != 32 && s[j] != 9 && s[j] != 10 && s[j] != 13) { j++ }
        if (j > i) { push(out, str_slice(s, i, j)) }
        i = j
    }
    return out
""")
fn("str_word_count", "i64 str_word_count(str s)", """
    dyn str[] w = str_words(s)
    return len(w)
""")
fn("str_nth_word", "str str_nth_word(str s, i64 k)", """
    dyn str[] w = str_words(s)
    if (k < 0 || k >= len(w)) { return "" }
    return w[k]
""")
fn("str_reverse_words", "str str_reverse_words(str s)", """
    dyn str[] w = str_words(s)
    dyn str[] r
    i64 i = len(w) - 1
    while (i >= 0) { push(r, w[i]); i-- }
    return str_join(r, " ")
""")
fn("str_cap_first", "str str_cap_first(str s)", """
    if (len(s) == 0) { return s }
    return chr(str_upper_code(s[0])) + str_drop(s, 1)
""")
fn("str_lower_first", "str str_lower_first(str s)", """
    if (len(s) == 0) { return s }
    return chr(str_lower_code(s[0])) + str_drop(s, 1)
""")
fn("str_title", "str str_title(str s)", """
    str r = ""
    i32 word_start = 1
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c == 32 || c == 9 || c == 10 || c == 13) {
            r = r + chr(c)
            word_start = 1
        } elif (word_start == 1) {
            r = r + chr(str_upper_code(c))
            word_start = 0
        } else {
            r = r + chr(str_lower_code(c))
        }
        i++
    }
    return r
""")
fn("str_trunc", "str str_trunc(str s, i64 n)", """
    if (len(s) <= n) { return s }
    if (n <= 3) { return str_take(s, n) }
    return str_slice(s, 0, n - 3) + "..."
""")
fn("str_to_codes", "dyn i32[] str_to_codes(str s)", """
    dyn i32[] out
    i64 i = 0
    while (i < len(s)) { push(out, s[i]); i++ }
    return out
""")
fn("str_from_codes", "str str_from_codes(dyn i32[] codes)", """
    str r = ""
    i64 i = 0
    while (i < len(codes)) { r = r + chr(codes[i]); i++ }
    return r
""")
fn("str_is_palindrome", "i32 str_is_palindrome(str s)", """
    i64 i = 0
    i64 j = len(s) - 1
    while (i < j) {
        if (s[i] != s[j]) { return 0 }
        i++
        j--
    }
    return 1
""")
fn("str_longest_word", "str str_longest_word(str s)", """
    dyn str[] w = str_words(s)
    str best = ""
    i64 i = 0
    while (i < len(w)) {
        if (len(w[i]) > len(best)) { best = w[i] }
        i++
    }
    return best
""")
fn("str_lines", "dyn str[] str_lines(str s)", """
    return str_split(s, "\\n")
""")
fn("str_join_lines", "str str_join_lines(dyn str[] lines)", """
    return str_join(lines, "\\n")
""")

# --- кодировки строк ---
fn("str_hex_encode", "str str_hex_encode(str s)", """
    str hexd = "0123456789abcdef"
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c < 0) { c += 256 }
        r = r + chr(hexd[c / 16]) + chr(hexd[c % 16])
        i++
    }
    return r
""")
fn("str_hex_decode", "str str_hex_decode(str s)", """
    str r = ""
    i64 i = 0
    while (i + 1 < len(s)) {
        i32 hi = s[i]
        i32 lo = s[i + 1]
        i32 a = 0
        i32 b = 0
        if (hi >= 97) { a = hi - 87 } elif (hi >= 65) { a = hi - 55 } else { a = hi - 48 }
        if (lo >= 97) { b = lo - 87 } elif (lo >= 65) { b = lo - 55 } else { b = lo - 48 }
        r = r + chr(a * 16 + b)
        i += 2
    }
    return r
""")
fn("str_base64_encode", "str str_base64_encode(str s)", """
    str alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    str r = ""
    i64 n = len(s)
    i64 i = 0
    while (i < n) {
        i32 b0 = s[i]
        i32 b1 = 0
        i32 b2 = 0
        i64 rem = n - i
        if (rem > 1) { b1 = s[i + 1] }
        if (rem > 2) { b2 = s[i + 2] }
        r = r + chr(alpha[b0 / 4])
        r = r + chr(alpha[(b0 % 4) * 16 + b1 / 16])
        if (rem > 1) { r = r + chr(alpha[(b1 % 16) * 4 + b2 / 64]) } else { r = r + "=" }
        if (rem > 2) { r = r + chr(alpha[b2 % 64]) } else { r = r + "=" }
        i += 3
    }
    return r
""")
fn("str_base64_val", "i32 str_base64_val(i32 c)", """
    if (c >= 65 && c <= 90) { return c - 65 }
    if (c >= 97 && c <= 122) { return c - 71 }
    if (c >= 48 && c <= 57) { return c + 4 }
    if (c == 43) { return 62 }
    if (c == 47) { return 63 }
    return 0
""")
fn("str_base64_decode", "str str_base64_decode(str s)", """
    str r = ""
    i64 n = len(s)
    i64 i = 0
    while (i + 3 < n + 1 && i < n) {
        i32 a = str_base64_val(s[i])
        i32 b = str_base64_val(s[i + 1])
        r = r + chr(a * 4 + b / 16)
        if (s[i + 2] != 61) {
            i32 c = str_base64_val(s[i + 2])
            r = r + chr((b % 16) * 16 + c / 4)
            if (s[i + 3] != 61) {
                i32 d = str_base64_val(s[i + 3])
                r = r + chr((c % 4) * 64 + d)
            }
        }
        i += 4
    }
    return r
""")
fn("str_rot13", "str str_rot13(str s)", """
    return str_caesar(s, 13)
""")
fn("str_caesar", "str str_caesar(str s, i64 shift)", """
    i64 sh = shift % 26
    if (sh < 0) { sh += 26 }
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c >= 65 && c <= 90) { r = r + chr(65 + (c - 65 + sh) % 26) }
        elif (c >= 97 && c <= 122) { r = r + chr(97 + (c - 97 + sh) % 26) }
        else { r = r + chr(c) }
        i++
    }
    return r
""")
fn("str_xor_byte", "str str_xor_byte(str s, i32 k)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) { r = r + chr(s[i] ^ (k & 255)); i++ }
    return r
""")
fn("str_percent_encode", "str str_percent_encode(str s)", """
    str hexd = "0123456789ABCDEF"
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        i32 ok = 0
        if (c >= 65 && c <= 90) { ok = 1 }
        if (c >= 97 && c <= 122) { ok = 1 }
        if (c >= 48 && c <= 57) { ok = 1 }
        if (c == 45 || c == 95 || c == 46 || c == 126) { ok = 1 }
        if (ok == 1) { r = r + chr(c) } else { r = r + "%" + chr(hexd[c / 16]) + chr(hexd[c % 16]) }
        i++
    }
    return r
""")
fn("str_percent_decode", "str str_percent_decode(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == 37 && i + 2 < len(s)) {
            i32 hi = s[i + 1]
            i32 lo = s[i + 2]
            i32 a = 0
            i32 b = 0
            if (hi >= 97) { a = hi - 87 } elif (hi >= 65) { a = hi - 55 } else { a = hi - 48 }
            if (lo >= 97) { b = lo - 87 } elif (lo >= 65) { b = lo - 55 } else { b = lo - 48 }
            r = r + chr(a * 16 + b)
            i += 3
        } else {
            r = r + chr(s[i])
            i++
        }
    }
    return r
""")
fn("str_escape", "str str_escape(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c == 34) { r = r + chr(92) + chr(34) }
        elif (c == 92) { r = r + chr(92) + chr(92) }
        elif (c == 10) { r = r + chr(92) + "n" }
        elif (c == 13) { r = r + chr(92) + "r" }
        elif (c == 9) { r = r + chr(92) + "t" }
        else { r = r + chr(c) }
        i++
    }
    return r
""")
fn("str_unescape", "str str_unescape(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == 92 && i + 1 < len(s)) {
            i32 c = s[i + 1]
            if (c == 110) { r = r + chr(10) }
            elif (c == 114) { r = r + chr(13) }
            elif (c == 116) { r = r + chr(9) }
            else { r = r + chr(c) }
            i += 2
        } else {
            r = r + chr(s[i])
            i++
        }
    }
    return r
""")

# ============================ МАТЕМАТИКА i64 ============================
fn("num_is_prime", "i32 num_is_prime(i64 n)", """
    if (n < 2) { return 0 }
    if (n % 2 == 0) {
        if (n == 2) { return 1 }
        return 0
    }
    i64 i = 3
    while (i * i <= n) {
        if (n % i == 0) { return 0 }
        i += 2
    }
    return 1
""")
fn("primes_upto", "dyn i64[] primes_upto(i64 n)", """
    dyn i64[] out
    if (n < 2) { return out }
    dyn i64[] comp
    i64 i = 2
    while (i <= n) { push(comp, 0); i++ }
    i64 p = 2
    while (p * p <= n) {
        if (comp[p - 2] == 0) {
            i64 j = p * p
            while (j <= n) { comp[j - 2] = 1; j += p }
        }
        p++
    }
    i64 k = 2
    while (k <= n) {
        if (comp[k - 2] == 0) { push(out, k) }
        k++
    }
    return out
""")
fn("prime_pi", "i64 prime_pi(i64 n)", """
    dyn i64[] p = primes_upto(n)
    return len(p)
""")
fn("nth_prime", "i64 nth_prime(i64 k)", """
    if (k < 1) { return 0 }
    i64 found = 0
    i64 cand = 2
    while (1 == 1) {
        if (num_is_prime(cand) == 1) {
            found++
            if (found == k) { return cand }
        }
        if (cand == 2) { cand = 3 } else { cand += 2 }
    }
    return 0
""")
fn("fib_i64", "i64 fib_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 a = 0
    i64 b = 1
    i64 i = 0
    while (i < n) {
        i64 t = a + b
        a = b
        b = t
        i++
    }
    return a
""")
fn("fib_mod", "i64 fib_mod(i64 n, i64 mod)", """
    if (mod == 1) { return 0 }
    i64 a = 0
    i64 b = 1
    i64 i = 0
    while (i < n) {
        i64 t = (a + b) % mod
        a = b
        b = t
        i++
    }
    return a
""")
fn("binomial_i64", "i64 binomial_i64(i64 n, i64 k)", """
    if (k < 0 || k > n) { return 0 }
    if (k > n - k) { k = n - k }
    i64 r = 1
    i64 i = 1
    while (i <= k) {
        i64 num = n - k + i
        i64 den = i
        i64 g = gcd(num, den)
        num /= g
        den /= g
        g = gcd(r, den)
        r /= g
        den /= g
        r = r * num / den
        i++
    }
    return r
""")
fn("catalan_i64", "i64 catalan_i64(i64 n)", """
    if (n < 0) { return 0 }
    return binomial_i64(2 * n, n) - binomial_i64(2 * n, n + 1)
""")
fn("modpow_i64", "i64 modpow_i64(i64 base, i64 exp, i64 mod)", """
    if (mod == 0) { return 0 }
    if (mod == 1) { return 0 }
    if (mod < 0) { mod = -mod }
    i64 r = 1
    i64 b = ((base % mod) + mod) % mod
    i64 e = exp
    while (e > 0) {
        if (e % 2 == 1) { r = (r * b) % mod }
        b = (b * b) % mod
        e /= 2
    }
    return r
""")
fn("bezout_i64", "dyn i64[] bezout_i64(i64 a, i64 b)", """
    dyn i64[] out
    i64 old_r = a
    i64 r = b
    i64 old_s = 1
    i64 s = 0
    i64 old_t = 0
    i64 t = 1
    while (r != 0) {
        i64 q = old_r / r
        i64 tmp = r
        r = old_r - q * r
        old_r = tmp
        tmp = s
        s = old_s - q * s
        old_s = tmp
        tmp = t
        t = old_t - q * t
        old_t = tmp
    }
    push(out, old_r)
    push(out, old_s)
    push(out, old_t)
    return out
""")
fn("modinv_i64", "i64 modinv_i64(i64 a, i64 mod)", """
    if (mod == 0) { return -1 }
    if (mod < 0) { mod = -mod }
    dyn i64[] bez = bezout_i64(((a % mod) + mod) % mod, mod)
    if (bez[0] != 1) { return -1 }
    return ((bez[1] % mod) + mod) % mod
""")
fn("gcd_arr_i64", "i64 gcd_arr_i64(dyn i64[] a)", """
    i64 g = 0
    i64 i = 0
    while (i < len(a)) { g = gcd(g, a[i]); i++ }
    return g
""")
fn("lcm_arr_i64", "i64 lcm_arr_i64(dyn i64[] a)", """
    i64 l = 1
    i64 i = 0
    while (i < len(a)) {
        i64 v = a[i]
        if (v == 0) { return 0 }
        i64 g = gcd(l, v)
        l = l / g * v
        i++
    }
    return l
""")
fn("icbrt_i64", "i64 icbrt_i64(i64 n)", """
    if (n < 0) { return -icbrt_i64(-n) }
    i64 lo = 0
    i64 hi = n
    if (hi > 3000000) { hi = 3000000 }
    while (lo < hi) {
        i64 mid = (lo + hi + 1) / 2
        if (mid * mid * mid <= n) { lo = mid } else { hi = mid - 1 }
    }
    return lo
""")
fn("digit_count_i64", "i64 digit_count_i64(i64 n)", """
    if (n == 0) { return 1 }
    if (n < 0) { n = -n }
    i64 c = 0
    while (n > 0) { n /= 10; c++ }
    return c
""")
fn("digit_sum_i64", "i64 digit_sum_i64(i64 n)", """
    if (n < 0) { n = -n }
    i64 s = 0
    while (n > 0) { s += n % 10; n /= 10 }
    return s
""")
fn("digit_reverse_i64", "i64 digit_reverse_i64(i64 n)", """
    i64 neg = 0
    if (n < 0) { neg = 1; n = -n }
    i64 r = 0
    while (n > 0) { r = r * 10 + n % 10; n /= 10 }
    if (neg == 1) { return -r }
    return r
""")
fn("num_is_palindrome", "i32 num_is_palindrome(i64 n)", """
    if (n < 0) { return 0 }
    if (n == digit_reverse_i64(n)) { return 1 }
    return 0
""")
fn("sum_1_to_n", "i64 sum_1_to_n(i64 n)", """
    if (n <= 0) { return 0 }
    return n * (n + 1) / 2
""")
fn("is_square_i64", "i32 is_square_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 r = isqrt(n)
    if (r * r == n) { return 1 }
    return 0
""")
fn("is_cube_i64", "i32 is_cube_i64(i64 n)", """
    i64 r = icbrt_i64(n)
    if (r * r * r == n) { return 1 }
    return 0
""")
fn("is_triangular_i64", "i32 is_triangular_i64(i64 n)", """
    if (n < 0) { return 0 }
    return is_square_i64(8 * n + 1)
""")
fn("divisors_i64", "dyn i64[] divisors_i64(i64 n)", """
    dyn i64[] sm
    dyn i64[] big
    if (n <= 0) { return sm }
    i64 i = 1
    while (i * i <= n) {
        if (n % i == 0) {
            push(sm, i)
            if (i * i != n) { push(big, n / i) }
        }
        i++
    }
    i64 j = len(big) - 1
    while (j >= 0) { push(sm, big[j]); j-- }
    return sm
""")
fn("divisor_count_i64", "i64 divisor_count_i64(i64 n)", """
    dyn i64[] d = divisors_i64(n)
    return len(d)
""")
fn("divisor_sum_i64", "i64 divisor_sum_i64(i64 n)", """
    dyn i64[] d = divisors_i64(n)
    i64 s = 0
    i64 i = 0
    while (i < len(d)) { s += d[i]; i++ }
    return s
""")
fn("aliquot_sum_i64", "i64 aliquot_sum_i64(i64 n)", """
    if (n <= 0) { return 0 }
    return divisor_sum_i64(n) - n
""")
fn("num_is_perfect", "i32 num_is_perfect(i64 n)", """
    if (n <= 0) { return 0 }
    if (aliquot_sum_i64(n) == n) { return 1 }
    return 0
""")
fn("perfects_upto_i64", "dyn i64[] perfects_upto_i64(i64 n)", """
    dyn i64[] out
    i64 i = 1
    while (i <= n) {
        if (num_is_perfect(i) == 1) { push(out, i) }
        i++
    }
    return out
""")
fn("collatz_steps_i64", "i64 collatz_steps_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 steps = 0
    while (n != 1) {
        if (n % 2 == 0) { n /= 2 } else { n = 3 * n + 1 }
        steps++
    }
    return steps
""")
fn("collatz_peak_i64", "i64 collatz_peak_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 peak = n
    while (n != 1) {
        if (n % 2 == 0) { n /= 2 } else { n = 3 * n + 1 }
        if (n > peak) { peak = n }
    }
    return peak
""")
fn("num_is_armstrong", "i32 num_is_armstrong(i64 n)", """
    if (n < 0) { return 0 }
    i64 d = digit_count_i64(n)
    i64 t = n
    i64 s = 0
    while (t > 0) {
        s += ipow(t % 10, d)
        t /= 10
    }
    if (n == 0 && s == 0) { return 1 }
    if (s == n) { return 1 }
    return 0
""")
fn("factorial_zeros", "i64 factorial_zeros(i64 n)", """
    i64 z = 0
    while (n > 0) {
        n /= 5
        z += n
    }
    return z
""")
fn("trailing_zeros_num", "i64 trailing_zeros_num(i64 n)", """
    if (n == 0) { return 1 }
    if (n < 0) { n = -n }
    i64 z = 0
    while (n % 10 == 0) { n /= 10; z++ }
    return z
""")
fn("log2_floor_i64", "i64 log2_floor_i64(i64 n)", """
    if (n <= 0) { return -1 }
    i64 r = 0
    while (n > 1) { n /= 2; r++ }
    return r
""")
fn("log10_floor_i64", "i64 log10_floor_i64(i64 n)", """
    if (n <= 0) { return -1 }
    i64 r = 0
    while (n >= 10) { n /= 10; r++ }
    return r
""")
fn("highest_set_bit", "i64 highest_set_bit(i64 n)", """
    return log2_floor_i64(n)
""")
fn("lowest_set_bit", "i64 lowest_set_bit(i64 n)", """
    if (n == 0) { return -1 }
    i64 i = 0
    while ((n & 1) == 0) { n >>= 1; i++ }
    return i
""")
fn("is_pow2_i64", "i32 is_pow2_i64(i64 n)", """
    if (n <= 0) { return 0 }
    if ((n & (n - 1)) == 0) { return 1 }
    return 0
""")
fn("next_pow2_i64", "i64 next_pow2_i64(i64 n)", """
    i64 p = 1
    while (p < n) { p *= 2 }
    return p
""")
fn("prev_pow2_i64", "i64 prev_pow2_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 p = 1
    while (p * 2 <= n) { p *= 2 }
    return p
""")
fn("reverse_bits_i64", "i64 reverse_bits_i64(i64 x, i64 width)", """
    i64 r = 0
    i64 i = 0
    while (i < width) {
        r = (r << 1) | (x & 1)
        x >>= 1
        i++
    }
    return r
""")
fn("gray_encode_i64", "i64 gray_encode_i64(i64 x)", """
    return x ^ (x >> 1)
""")
fn("gray_decode_i64", "i64 gray_decode_i64(i64 g)", """
    i64 x = g
    i64 s = g >>> 1
    while (s != 0) {
        x ^= s
        s = s >>> 1
    }
    return x
""")
fn("bit_parity_i64", "i32 bit_parity_i64(i64 x)", """
    return popcount(x) % 2
""")
fn("set_bit_i64", "i64 set_bit_i64(i64 x, i64 b)", """
    i64 k = b % 64
    if (k < 0) { k += 64 }
    return x | (1 << k)
""")
fn("clear_bit_i64", "i64 clear_bit_i64(i64 x, i64 b)", """
    i64 k = b % 64
    if (k < 0) { k += 64 }
    return x & (0 - (1 << k) - 1)
""")
fn("toggle_bit_i64", "i64 toggle_bit_i64(i64 x, i64 b)", """
    i64 k = b % 64
    if (k < 0) { k += 64 }
    return x ^ (1 << k)
""")
fn("test_bit_i64", "i32 test_bit_i64(i64 x, i64 b)", """
    i64 k = b % 64
    if (k < 0) { k += 64 }
    if ((x >>> k) & 1) { return 1 }
    return 0
""")
fn("morton_encode", "i64 morton_encode(i64 x, i64 y)", """
    i64 r = 0
    i64 i = 0
    while (i < 16) {
        r |= ((x >> i) & 1) << (2 * i)
        r |= ((y >> i) & 1) << (2 * i + 1)
        i++
    }
    return r
""")
fn("morton_decode_x", "i64 morton_decode_x(i64 m)", """
    i64 r = 0
    i64 i = 0
    while (i < 16) {
        r |= ((m >> (2 * i)) & 1) << i
        i++
    }
    return r
""")
fn("morton_decode_y", "i64 morton_decode_y(i64 m)", """
    i64 r = 0
    i64 i = 0
    while (i < 16) {
        r |= ((m >> (2 * i + 1)) & 1) << i
        i++
    }
    return r
""")

# ============================ FLOAT / ГЕОМЕТРИЯ ============================
fn("math_pi", "double math_pi()", """
    return 3.141592653589793
""")
fn("math_e", "double math_e()", """
    return 2.718281828459045
""")
fn("f_is_nan", "i32 f_is_nan(double x)", """
    if (x != x) { return 1 }
    return 0
""")
fn("f_sigmoid", "double f_sigmoid(double x)", """
    if (x >= 0.0) { return 1.0 / (1.0 + exp(-x)) }
    double e = exp(x)
    return e / (1.0 + e)
""")
fn("f_softplus", "double f_softplus(double x)", """
    if (x > 30.0) { return x }
    return log(1.0 + exp(x))
""")
fn("f_smoothstep", "double f_smoothstep(double x)", """
    double t = clampf(x, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)
""")
fn("f_angle_norm", "double f_angle_norm(double x)", """
    double two_pi = 2.0 * math_pi()
    double r = x
    while (r >= two_pi) { r -= two_pi }
    while (r < 0.0) { r += two_pi }
    return r
""")
fn("f_dist", "double f_dist(double x1, double y1, double x2, double y2)", """
    double dx = x2 - x1
    double dy = y2 - y1
    return sqrt(dx * dx + dy * dy)
""")
fn("f_dist3", "double f_dist3(double x1, double y1, double z1, double x2, double y2, double z2)", """
    double dx = x2 - x1
    double dy = y2 - y1
    double dz = z2 - z1
    return sqrt(dx * dx + dy * dy + dz * dz)
""")
fn("f_quadratic", "dyn f64[] f_quadratic(double a, double b, double c)", """
    dyn f64[] out
    return out
""")
F.pop()  # dyn f64[] не поддерживается языком — корни через отдельную функцию ниже нельзя вернуть массивом; заменено парой корней
fn("f_quadratic_disc", "double f_quadratic_disc(double a, double b, double c)", """
    return b * b - 4.0 * a * c
""")
fn("f_circle_area", "double f_circle_area(double r)", """
    return math_pi() * r * r
""")
fn("f_sphere_volume", "double f_sphere_volume(double r)", """
    return 4.0 * math_pi() * r * r * r / 3.0
""")
fn("f_cylinder_volume", "double f_cylinder_volume(double r, double h)", """
    return math_pi() * r * r * h
""")
fn("f_cone_volume", "double f_cone_volume(double r, double h)", """
    return math_pi() * r * r * h / 3.0
""")
fn("f_triangle_square", "double f_triangle_square(double a, double b, double c)", """
    double p = (a + b + c) / 2.0
    double v = p * (p - a) * (p - b) * (p - c)
    if (v <= 0.0) { return 0.0 }
    return sqrt(v)
""")
fn("f_to_celsius", "double f_to_celsius(double f)", """
    return (f - 32.0) * 5.0 / 9.0
""")
fn("f_to_fahrenheit", "double f_to_fahrenheit(double c)", """
    return c * 9.0 / 5.0 + 32.0
""")
fn("rect_area_i64", "i64 rect_area_i64(i64 w, i64 h)", """
    return w * h
""")
fn("rect_perimeter_i64", "i64 rect_perimeter_i64(i64 w, i64 h)", """
    return 2 * (w + h)
""")
fn("box_surface_area_i64", "i64 box_surface_area_i64(i64 w, i64 h, i64 d)", """
    return 2 * (w * h + h * d + w * d)
""")
fn("dist_sq_i64", "i64 dist_sq_i64(i64 x1, i64 y1, i64 x2, i64 y2)", """
    i64 dx = x2 - x1
    i64 dy = y2 - y1
    return dx * dx + dy * dy
""")
fn("manhattan_i64", "i64 manhattan_i64(i64 x1, i64 y1, i64 x2, i64 y2)", """
    return abs(x2 - x1) + abs(y2 - y1)
""")
fn("chebyshev_i64", "i64 chebyshev_i64(i64 x1, i64 y1, i64 x2, i64 y2)", """
    i64 dx = abs(x2 - x1)
    i64 dy = abs(y2 - y1)
    if (dx > dy) { return dx }
    return dy
""")
fn("is_right_triangle_i64", "i32 is_right_triangle_i64(i64 a, i64 b, i64 c)", """
    i64 x = a
    i64 y = b
    i64 z = c
    if (x > y) { i64 t = x; x = y; y = t }
    if (y > z) { i64 t = y; y = z; z = t }
    if (x > y) { i64 t = x; x = y; y = t }
    if (x * x + y * y == z * z) { return 1 }
    return 0
""")

# ============================ RNG ============================
fn("rng_lcg_next", "i64 rng_lcg_next(i64 x)", """
    return x * 6364136223846793005 + 1442695040888963407
""")
fn("rng_create", "dyn i64[] rng_create(i64 seed)", """
    dyn i64[] box
    push(box, seed)
    return box
""")
fn("rng_int", "i64 rng_int(dyn i64[] box, i64 lo, i64 hi)", """
    i64 v = rng_lcg_next(box[0])
    box[0] = v
    if (hi <= lo) { return lo }
    i64 span = hi - lo + 1
    i64 r = v % span
    if (r < 0) { r += span }
    return lo + r
""")
fn("rng_float", "double rng_float(dyn i64[] box)", """
    i64 v = rng_lcg_next(box[0])
    box[0] = v
    i64 r = v % 1000000000
    if (r < 0) { r += 1000000000 }
    return r / 1000000000.0
""")
fn("splitmix64_next", "i64 splitmix64_next(i64 x)", """
    i64 z = x + %d
    z = (z ^ (z >> 30)) * %d
    z = (z ^ (z >> 27)) * %d
    return z ^ (z >> 31)
""" % (S64(0x9E3779B97F4A7C15), S64(0xBF58476D1CE4E5B9), S64(0x94D049BB133111EB)))
fn("i64_mix64", "i64 i64_mix64(i64 x)", """
    i64 z = x
    z = (z ^ (z >> 30)) * %d
    z = (z ^ (z >> 27)) * %d
    return z ^ (z >> 31)
""" % (S64(0xBF58476D1CE4E5B9), S64(0x94D049BB133111EB)))

# ============================ ХЭШИ ============================
fn("str_djb2", "i64 str_djb2(str s)", """
    i64 h = 5381
    i64 i = 0
    while (i < len(s)) { h = h * 33 + s[i]; i++ }
    return h
""")
fn("str_sdbm", "i64 str_sdbm(str s)", """
    i64 h = 0
    i64 i = 0
    while (i < len(s)) { h = s[i] + h * 65599; i++ }
    return h
""")
fn("str_fnv1a64", "i64 str_fnv1a64(str s)", """
    i64 h = -3750763034362895579
    i64 i = 0
    while (i < len(s)) {
        h ^= s[i]
        h *= 1099511628211
        i++
    }
    return h
""")
fn("str_fnv1a32", "i64 str_fnv1a32(str s)", """
    i64 h = 2166136261
    i64 i = 0
    while (i < len(s)) {
        h ^= s[i]
        h = (h * 16777619) & 4294967295
        i++
    }
    return h
""")
fn("str_crc32", "i64 str_crc32(str s)", """
    i64 crc = 4294967295
    i64 i = 0
    while (i < len(s)) {
        crc ^= s[i]
        i64 j = 0
        while (j < 8) {
            if ((crc & 1) != 0) { crc = ((crc >>> 1) ^ 3988292384) & 4294967295 } else { crc = (crc >>> 1) & 4294967295 }
            j++
        }
        i++
    }
    return (crc ^ 4294967295) & 4294967295
""")
fn("str_adler32", "i64 str_adler32(str s)", """
    i64 a = 1
    i64 b = 0
    i64 i = 0
    while (i < len(s)) {
        a = (a + s[i]) % 65521
        b = (b + a) % 65521
        i++
    }
    return b * 65536 + a
""")

# ============================ ДАТЫ ============================
fn("is_leap_year", "i32 is_leap_year(i64 y)", """
    if (y % 400 == 0) { return 1 }
    if (y % 100 == 0) { return 0 }
    if (y % 4 == 0) { return 1 }
    return 0
""")
fn("days_in_month", "i64 days_in_month(i64 y, i64 m)", """
    if (m == 2) {
        if (is_leap_year(y) == 1) { return 29 }
        return 28
    }
    if (m == 4 || m == 6 || m == 9 || m == 11) { return 30 }
    return 31
""")
fn("days_from_civil", "i64 days_from_civil(i64 y, i64 m, i64 d)", """
    i64 yy = y
    if (m <= 2) { yy-- }
    i64 era = yy / 400
    if (yy < 0 && yy % 400 != 0) { era-- }
    i64 yoe = yy - era * 400
    i64 mp = m
    if (mp > 2) { mp -= 3 } else { mp += 9 }
    i64 doy = (153 * mp + 2) / 5 + d - 1
    i64 doe = yoe * 365 + yoe / 4 - yoe / 100 + doy
    return era * 146097 + doe - 719468
""")
fn("civil_from_days", "dyn i64[] civil_from_days(i64 z)", """
    dyn i64[] out
    i64 zz = z + 719468
    i64 era = zz / 146097
    if (zz < 0 && zz % 146097 != 0) { era-- }
    i64 doe = zz - era * 146097
    i64 yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365
    i64 y = yoe + era * 400
    i64 doy = doe - (365 * yoe + yoe / 4 - yoe / 100)
    i64 mp = (5 * doy + 2) / 153
    i64 d = doy - (153 * mp + 2) / 5 + 1
    i64 m = mp
    if (mp < 10) { m = mp + 3 } else { m = mp - 9 }
    if (m <= 2) { y++ }
    push(out, y)
    push(out, m)
    push(out, d)
    return out
""")
fn("weekday_from_days", "i64 weekday_from_days(i64 z)", """
    i64 r = z % 7
    if (r < 0) { r += 7 }
    return (r + 4) % 7
""")
fn("day_of_year", "i64 day_of_year(i64 y, i64 m, i64 d)", """
    i64 s = d
    i64 mm = 1
    while (mm < m) { s += days_in_month(y, mm); mm++ }
    return s
""")
fn("date_add_days", "dyn i64[] date_add_days(i64 y, i64 m, i64 d, i64 n)", """
    return civil_from_days(days_from_civil(y, m, d) + n)
""")
fn("format_int_pad", "str format_int_pad(i64 v, i64 width)", """
    str s = str_from_i64(v)
    while (len(s) < width) { s = "0" + s }
    return s
""")
fn("format_iso_date", "str format_iso_date(i64 y, i64 m, i64 d)", """
    return format_int_pad(y, 4) + "-" + format_int_pad(m, 2) + "-" + format_int_pad(d, 2)
""")
fn("parse_iso_date", "dyn i64[] parse_iso_date(str s)", """
    dyn i64[] out
    dyn str[] parts = str_split(s, "-")
    i64 i = 0
    while (i < len(parts)) {
        str t = str_trim(parts[i])
        if (len(t) == 0) { return out }
        i64 j = 0
        while (j < len(t)) { if (t[j] < 48 || t[j] > 57) { return out } j++ }
        push(out, str_to_i(t))
        i++
    }
    return out
""")
fn("weekday_name", "str weekday_name(i64 z)", """
    i64 w = weekday_from_days(z)
    if (w == 0) { return "Sunday" }
    if (w == 1) { return "Monday" }
    if (w == 2) { return "Tuesday" }
    if (w == 3) { return "Wednesday" }
    if (w == 4) { return "Thursday" }
    if (w == 5) { return "Friday" }
    return "Saturday"
""")

# ============================ ЧИСЛО <-> ТЕКСТ ============================
fn("format_int_commas", "str format_int_commas(i64 v)", """
    i64 neg = 0
    if (v < 0) { neg = 1; v = -v }
    str s = str_from_i64(v)
    str r = ""
    i64 n = len(s)
    i64 i = 0
    while (i < n) {
        if (i > 0 && (n - i) % 3 == 0) { r = r + "," }
        r = r + chr(s[i])
        i++
    }
    if (neg == 1) { return "-" + r }
    return r
""")
fn("pad_int_left", "str pad_int_left(i64 v, i64 width, i32 c)", """
    str s = str_from_i64(v)
    return str_rjust_c(s, width, c)
""")
fn("int_to_hex_str", "str int_to_hex_str(i64 v)", """
    str hexd = "0123456789ABCDEF"
    if (v == 0) { return "0" }
    str r = ""
    i64 x = v
    if (x < 0) { x = -x }
    while (x > 0) {
        r = chr(hexd[x % 16]) + r
        x /= 16
    }
    if (v < 0) { return "-" + r }
    return r
""")
fn("hex_str_to_int", "i64 hex_str_to_int(str s)", """
    i64 r = 0
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        i32 d = 0
        if (c >= 97) { d = c - 87 } elif (c >= 65) { d = c - 55 } else { d = c - 48 }
        r = r * 16 + d
        i++
    }
    return r
""")
fn("int_to_bin_str", "str int_to_bin_str(i64 v)", """
    if (v == 0) { return "0" }
    str r = ""
    i64 x = v
    if (x < 0) { x = -x }
    while (x > 0) {
        r = chr(48 + x % 2) + r
        x /= 2
    }
    if (v < 0) { return "-" + r }
    return r
""")
fn("bin_str_to_int", "i64 bin_str_to_int(str s)", """
    i64 r = 0
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == 49) { r = r * 2 + 1 } else { r = r * 2 }
        i++
    }
    return r
""")
fn("int_to_oct_str", "str int_to_oct_str(i64 v)", """
    if (v == 0) { return "0" }
    str r = ""
    i64 x = v
    if (x < 0) { x = -x }
    while (x > 0) {
        r = chr(48 + x % 8) + r
        x /= 8
    }
    if (v < 0) { return "-" + r }
    return r
""")
fn("oct_str_to_int", "i64 oct_str_to_int(str s)", """
    i64 r = 0
    i64 i = 0
    while (i < len(s)) { r = r * 8 + (s[i] - 48); i++ }
    return r
""")
fn("parse_i64_list", "dyn i64[] parse_i64_list(str s)", """
    dyn i64[] out
    if (len(str_trim(s)) == 0) { return out }
    dyn str[] parts = str_split(s, ",")
    i64 i = 0
    while (i < len(parts)) {
        str t = str_trim(parts[i])
        if (len(t) > 0) {
            i64 j = 0
            i32 ok = 1
            if (t[0] == 45 || t[0] == 43) { j = 1 }
            if (j >= len(t)) { ok = 0 }
            while (j < len(t)) { if (t[j] < 48 || t[j] > 57) { ok = 0 } j++ }
            if (ok == 1) { push(out, str_to_i(t)) }
        }
        i++
    }
    return out
""")
fn("join_i64_list", "str join_i64_list(dyn i64[] a, str sep)", """
    str r = ""
    i64 i = 0
    while (i < len(a)) {
        if (i > 0) { r = r + sep }
        r = r + str_from_i64(a[i])
        i++
    }
    return r
""")
fn("join_i32_list", "str join_i32_list(dyn i32[] a, str sep)", """
    str r = ""
    i64 i = 0
    while (i < len(a)) {
        if (i > 0) { r = r + sep }
        r = r + str_from_i64(a[i])
        i++
    }
    return r
""")

# ============================ МАССИВЫ (шаблоны i64/i32) ============================
def arr_family(T, zero):
    """T='i64'|'i32'"""
    P = T + "arr_"
    fn(P + "sum", f"{T} {P}sum(dyn {T}[] a)", f"""
        {T} s = {zero}
        i64 i = 0
        while (i < len(a)) {{ s += a[i]; i++ }}
        return s
    """)
    fn(P + "min", f"{T} {P}min(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} m = a[0]
        i64 i = 1
        while (i < len(a)) {{ if (a[i] < m) {{ m = a[i] }} i++ }}
        return m
    """)
    fn(P + "max", f"{T} {P}max(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} m = a[0]
        i64 i = 1
        while (i < len(a)) {{ if (a[i] > m) {{ m = a[i] }} i++ }}
        return m
    """)
    fn(P + "avg_floor", f"{T} {P}avg_floor(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        i64 s = 0
        i64 i = 0
        while (i < len(a)) {{ s += a[i]; i++ }}
        i64 n = len(a)
        i64 q = s / n
        if (s % n != 0 && s < 0) {{ q-- }}
        return q
    """)
    fn(P + "count", f"{T} {P}count(dyn {T}[] a, {T} v)", f"""
        i64 c = 0
        i64 i = 0
        while (i < len(a)) {{ if (a[i] == v) {{ c++ }} i++ }}
        return c
    """)
    fn(P + "count_gt", f"{T} {P}count_gt(dyn {T}[] a, {T} v)", f"""
        i64 c = 0
        i64 i = 0
        while (i < len(a)) {{ if (a[i] > v) {{ c++ }} i++ }}
        return c
    """)
    fn(P + "index_of", f"{T} {P}index_of(dyn {T}[] a, {T} v)", f"""
        i64 i = 0
        while (i < len(a)) {{ if (a[i] == v) {{ return i }} i++ }}
        return -1
    """)
    fn(P + "contains", f"i32 {P}contains(dyn {T}[] a, {T} v)", f"""
        if ({P}index_of(a, v) >= 0) {{ return 1 }}
        return 0
    """)
    fn(P + "prefix_sums", f"dyn {T}[] {P}prefix_sums(dyn {T}[] a)", f"""
        dyn {T}[] out
        {T} s = {zero}
        i64 i = 0
        while (i < len(a)) {{ s += a[i]; push(out, s); i++ }}
        return out
    """)
    fn(P + "deltas", f"dyn {T}[] {P}deltas(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 1
        while (i < len(a)) {{ push(out, a[i] - a[i - 1]); i++ }}
        return out
    """)
    fn(P + "window_sums", f"dyn {T}[] {P}window_sums(dyn {T}[] a, i64 k)", f"""
        dyn {T}[] out
        if (k <= 0 || k > len(a)) {{ return out }}
        {T} s = {zero}
        i64 i = 0
        while (i < k) {{ s += a[i]; i++ }}
        push(out, s)
        i = k
        while (i < len(a)) {{ s += a[i] - a[i - k]; push(out, s); i++ }}
        return out
    """)
    fn(P + "is_sorted", f"i32 {P}is_sorted(dyn {T}[] a)", f"""
        i64 i = 1
        while (i < len(a)) {{ if (a[i] < a[i - 1]) {{ return 0 }} i++ }}
        return 1
    """)
    fn(P + "reversed", f"dyn {T}[] {P}reversed(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = len(a) - 1
        while (i >= 0) {{ push(out, a[i]); i-- }}
        return out
    """)
    fn(P + "sorted_copy", f"dyn {T}[] {P}sorted_copy(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        sort(out)
        return out
    """)
    fn(P + "sort_desc", f"dyn {T}[] {P}sort_desc(dyn {T}[] a)", f"""
        dyn {T}[] out = {P}sorted_copy(a)
        i64 i = 0
        i64 j = len(out) - 1
        while (i < j) {{ {T} t = out[i]; out[i] = out[j]; out[j] = t; i++; j-- }}
        return out
    """)
    fn(P + "dedupe", f"dyn {T}[] {P}dedupe(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{
            if ({P}contains(out, a[i]) == 0) {{ push(out, a[i]) }}
            i++
        }}
        return out
    """)
    fn(P + "median", f"{T} {P}median(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        dyn {T}[] s = {P}sorted_copy(a)
        return s[len(s) / 2]
    """)
    fn(P + "mode", f"{T} {P}mode(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} best = a[0]
        i64 bestc = 0
        i64 i = 0
        while (i < len(a)) {{
            i64 c = {P}count(a, a[i])
            if (c > bestc) {{ bestc = c; best = a[i] }}
            i++
        }}
        return best
    """)
    fn(P + "dot", f"{T} {P}dot(dyn {T}[] a, dyn {T}[] b)", f"""
        {T} s = {zero}
        i64 n = len(a)
        if (len(b) < n) {{ n = len(b) }}
        i64 i = 0
        while (i < n) {{ s += a[i] * b[i]; i++ }}
        return s
    """)
    fn(P + "zip_sum", f"dyn {T}[] {P}zip_sum(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 n = len(a)
        if (len(b) < n) {{ n = len(b) }}
        i64 i = 0
        while (i < n) {{ push(out, a[i] + b[i]); i++ }}
        return out
    """)
    fn(P + "interleave", f"dyn {T}[] {P}interleave(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a) || i < len(b)) {{
            if (i < len(a)) {{ push(out, a[i]) }}
            if (i < len(b)) {{ push(out, b[i]) }}
            i++
        }}
        return out
    """)
    fn(P + "first_gt", f"{T} {P}first_gt(dyn {T}[] a, {T} v)", f"""
        i64 i = 0
        while (i < len(a)) {{ if (a[i] > v) {{ return a[i] }} i++ }}
        return {zero}
    """)
    fn(P + "index_min", f"i64 {P}index_min(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return -1 }}
        i64 bi = 0
        i64 i = 1
        while (i < len(a)) {{ if (a[i] < a[bi]) {{ bi = i }} i++ }}
        return bi
    """)
    fn(P + "index_max", f"i64 {P}index_max(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return -1 }}
        i64 bi = 0
        i64 i = 1
        while (i < len(a)) {{ if (a[i] > a[bi]) {{ bi = i }} i++ }}
        return bi
    """)
    fn(P + "count_runs", f"i64 {P}count_runs(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return 0 }}
        i64 r = 1
        i64 i = 1
        while (i < len(a)) {{ if (a[i] != a[i - 1]) {{ r++ }} i++ }}
        return r
    """)
    fn(P + "longest_nondecr_run", f"i64 {P}longest_nondecr_run(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return 0 }}
        i64 best = 1
        i64 cur = 1
        i64 i = 1
        while (i < len(a)) {{
            if (a[i] >= a[i - 1]) {{ cur++ }} else {{ cur = 1 }}
            if (cur > best) {{ best = cur }}
            i++
        }}
        return best
    """)
    fn(P + "rotate_left", f"dyn {T}[] {P}rotate_left(dyn {T}[] a, i64 k)", f"""
        dyn {T}[] out
        i64 n = len(a)
        if (n == 0) {{ return out }}
        i64 sh = k % n
        if (sh < 0) {{ sh += n }}
        i64 i = 0
        while (i < n) {{ push(out, a[(i + sh) % n]); i++ }}
        return out
    """)
    fn(P + "swap_min_max", f"dyn {T}[] {P}swap_min_max(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        i64 mn = {P}index_min(a)
        i64 mx = {P}index_max(a)
        if (mn >= 0 && mx >= 0) {{ {T} t = out[mn]; out[mn] = out[mx]; out[mx] = t }}
        return out
    """)
    fn(P + "trim_zeros", f"dyn {T}[] {P}trim_zeros(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        i64 j = len(a) - 1
        while (i <= j && a[i] == 0) {{ i++ }}
        while (j >= i && a[j] == 0) {{ j-- }}
        while (i <= j) {{ push(out, a[i]); i++ }}
        return out
    """)
    fn(P + "all_pos", f"i32 {P}all_pos(dyn {T}[] a)", f"""
        i64 i = 0
        while (i < len(a)) {{ if (a[i] <= 0) {{ return 0 }} i++ }}
        return 1
    """)
    fn(P + "any_neg", f"i32 {P}any_neg(dyn {T}[] a)", f"""
        i64 i = 0
        while (i < len(a)) {{ if (a[i] < 0) {{ return 1 }} i++ }}
        return 0
    """)
    fn(P + "shuffle_seed", f"dyn {T}[] {P}shuffle_seed(dyn {T}[] a, i64 seed)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        i64 st = seed
        i64 j = len(out) - 1
        while (j > 0) {{
            st = rng_lcg_next(st)
            i64 span = j + 1
            i64 r = st % span
            if (r < 0) {{ r += span }}
            {T} t = out[j]
            out[j] = out[r]
            out[r] = t
            j--
        }}
        return out
    """)


arr_family("i64", "0")
arr_family("i32", "0")

# str[] массивы (несколько полезных)
fn("strarr_dedupe", "dyn str[] strarr_dedupe(dyn str[] a)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) {
        if (strarr_contains(out, a[i]) == 0) { push(out, a[i]) }
        i++
    }
    return out
""")
fn("strarr_reversed", "dyn str[] strarr_reversed(dyn str[] a)", """
    dyn str[] out
    i64 i = len(a) - 1
    while (i >= 0) { push(out, a[i]); i-- }
    return out
""")
fn("strarr_sorted_copy", "dyn str[] strarr_sorted_copy(dyn str[] a)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    i64 n = len(out)
    i = 0
    while (i < n) {
        i64 j = 0
        while (j + 1 < n - i) {
            if (str_cmp(out[j], out[j + 1]) > 0) { str t = out[j]; out[j] = out[j + 1]; out[j + 1] = t }
            j++
        }
        i++
    }
    return out
""")
fn("strarr_index_of_maxlen", "i64 strarr_index_of_maxlen(dyn str[] a)", """
    if (len(a) == 0) { return -1 }
    i64 bi = 0
    i64 i = 1
    while (i < len(a)) {
        if (len(a[i]) > len(a[bi])) { bi = i }
        i++
    }
    return bi
""")
fn("strarr_join_uniq", "str strarr_join_uniq(dyn str[] a, str sep)", """
    dyn str[] u = strarr_dedupe(a)
    return str_join(u, sep)
""")

# ============================ МНОЖЕСТВА i64 (отсортированные уникальные) ============================
fn("set_from_i64", "dyn i64[] set_from_i64(dyn i64[] a)", """
    dyn i64[] s = i64arr_sorted_copy(a)
    return i64arr_dedupe(s)
""")
fn("set_contains_i64", "i32 set_contains_i64(dyn i64[] s, i64 v)", """
    i64 lo = 0
    i64 hi = len(s) - 1
    while (lo <= hi) {
        i64 mid = (lo + hi) / 2
        if (s[mid] == v) { return 1 }
        if (s[mid] < v) { lo = mid + 1 } else { hi = mid - 1 }
    }
    return 0
""")
fn("set_union_i64", "dyn i64[] set_union_i64(dyn i64[] a, dyn i64[] b)", """
    dyn i64[] out
    i64 i = 0
    i64 j = 0
    while (i < len(a) || j < len(b)) {
        if (j >= len(b)) { push(out, a[i]); i++ }
        elif (i >= len(a)) { push(out, b[j]); j++ }
        elif (a[i] < b[j]) { push(out, a[i]); i++ }
        elif (b[j] < a[i]) { push(out, b[j]); j++ }
        else { push(out, a[i]); i++; j++ }
    }
    return out
""")
fn("set_intersect_i64", "dyn i64[] set_intersect_i64(dyn i64[] a, dyn i64[] b)", """
    dyn i64[] out
    i64 i = 0
    i64 j = 0
    while (i < len(a) && j < len(b)) {
        if (a[i] < b[j]) { i++ }
        elif (b[j] < a[i]) { j++ }
        else { push(out, a[i]); i++; j++ }
    }
    return out
""")
fn("set_diff_i64", "dyn i64[] set_diff_i64(dyn i64[] a, dyn i64[] b)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) {
        if (set_contains_i64(b, a[i]) == 0) { push(out, a[i]) }
        i++
    }
    return out
""")
fn("set_symdiff_i64", "dyn i64[] set_symdiff_i64(dyn i64[] a, dyn i64[] b)", """
    dyn i64[] d1 = set_diff_i64(a, b)
    dyn i64[] d2 = set_diff_i64(b, a)
    return set_union_i64(d1, d2)
""")
fn("set_insert_i64", "dyn i64[] set_insert_i64(dyn i64[] s, i64 v)", """
    dyn i64[] out
    i64 done = 0
    i64 i = 0
    while (i < len(s)) {
        if (done == 0 && v < s[i]) { push(out, v); done = 1 }
        if (s[i] != v) { push(out, s[i]) }
        i++
    }
    if (done == 0) { push(out, v) }
    return out
""")
fn("set_remove_i64", "dyn i64[] set_remove_i64(dyn i64[] s, i64 v)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(s)) {
        if (s[i] != v) { push(out, s[i]) }
        i++
    }
    return out
""")
fn("set_equals_i64", "i32 set_equals_i64(dyn i64[] a, dyn i64[] b)", """
    if (len(a) != len(b)) { return 0 }
    i64 i = 0
    while (i < len(a)) {
        if (a[i] != b[i]) { return 0 }
        i++
    }
    return 1
""")
fn("set_subset_i64", "i32 set_subset_i64(dyn i64[] a, dyn i64[] b)", """
    i64 i = 0
    while (i < len(a)) {
        if (set_contains_i64(b, a[i]) == 0) { return 0 }
        i++
    }
    return 1
""")

# ============================ СТРОКИ-2 / ВАЛИДАТОРЫ / КОДИРОВКИ ============================
fn("str_reverse", "str str_reverse(str s)", """
    dyn i32[] codes
    i64 i = len(s) - 1
    while (i >= 0) { push(codes, s[i]); i-- }
    return str_from_codes(codes)
""")
fn("str_swap_case", "str str_swap_case(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c >= 65 && c <= 90) { r = r + chr(c + 32) }
        elif (c >= 97 && c <= 122) { r = r + chr(c - 32) }
        else { r = r + chr(c) }
        i++
    }
    return r
""")
fn("str_count_upper", "i64 str_count_upper(str s)", """
    i64 n = 0
    i64 i = 0
    while (i < len(s)) { if (s[i] >= 65 && s[i] <= 90) { n++ } i++ }
    return n
""")
fn("str_count_lower", "i64 str_count_lower(str s)", """
    i64 n = 0
    i64 i = 0
    while (i < len(s)) { if (s[i] >= 97 && s[i] <= 122) { n++ } i++ }
    return n
""")
fn("str_count_vowels", "i64 str_count_vowels(str s)", """
    i64 n = 0
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c == 97 || c == 101 || c == 105 || c == 111 || c == 117 || c == 65 || c == 69 || c == 73 || c == 79 || c == 85) { n++ }
        i++
    }
    return n
""")
fn("str_count_consonants", "i64 str_count_consonants(str s)", """
    i64 n = 0
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        i32 isv = 0
        if (c == 97 || c == 101 || c == 105 || c == 111 || c == 117 || c == 65 || c == 69 || c == 73 || c == 79 || c == 85) { isv = 1 }
        i32 isl = (c >= 97 && c <= 122) || (c >= 65 && c <= 90)
        if (isl == 1 && isv == 0) { n++ }
        i++
    }
    return n
""")
fn("str_is_all_digits", "i32 str_is_all_digits(str s)", """
    if (len(s) == 0) { return 0 }
    i64 i = 0
    while (i < len(s)) { if (s[i] < 48 || s[i] > 57) { return 0 } i++ }
    return 1
""")
fn("str_is_all_alpha", "i32 str_is_all_alpha(str s)", """
    if (len(s) == 0) { return 0 }
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (!((c >= 97 && c <= 122) || (c >= 65 && c <= 90))) { return 0 }
        i++
    }
    return 1
""")
fn("str_is_all_alnum", "i32 str_is_all_alnum(str s)", """
    if (len(s) == 0) { return 0 }
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (!((c >= 97 && c <= 122) || (c >= 65 && c <= 90) || (c >= 48 && c <= 57))) { return 0 }
        i++
    }
    return 1
""")
fn("str_is_all_space", "i32 str_is_all_space(str s)", """
    if (len(s) == 0) { return 0 }
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (!(c == 32 || c == 9 || c == 10 || c == 13)) { return 0 }
        i++
    }
    return 1
""")
fn("str_has_digit", "i32 str_has_digit(str s)", """
    i64 i = 0
    while (i < len(s)) { if (s[i] >= 48 && s[i] <= 57) { return 1 } i++ }
    return 0
""")
fn("str_has_alpha", "i32 str_has_alpha(str s)", """
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if ((c >= 97 && c <= 122) || (c >= 65 && c <= 90)) { return 1 }
        i++
    }
    return 0
""")
fn("str_starts_with_at", "i32 str_starts_with_at(str s, i64 pos, str sub)", """
    if (pos < 0 || pos + len(sub) > len(s)) { return 0 }
    i64 i = 0
    while (i < len(sub)) { if (s[pos + i] != sub[i]) { return 0 } i++ }
    return 1
""")
fn("str_starts_with", "i32 str_starts_with(str s, str sub)", """
    return str_starts_with_at(s, 0, sub)
""")
fn("str_ends_with", "i32 str_ends_with(str s, str sub)", """
    return str_starts_with_at(s, len(s) - len(sub), sub)
""")
fn("str_index_of_sub", "i64 str_index_of_sub(str s, str sub)", """
    if (len(sub) == 0) { return 0 }
    i64 i = 0
    while (i + len(sub) <= len(s)) { if (str_starts_with_at(s, i, sub) == 1) { return i } i++ }
    return -1
""")
fn("str_last_index_of_sub", "i64 str_last_index_of_sub(str s, str sub)", """
    if (len(sub) == 0) { return len(s) }
    i64 i = len(s) - len(sub)
    while (i >= 0) { if (str_starts_with_at(s, i, sub) == 1) { return i } i-- }
    return -1
""")
fn("str_count_sub", "i64 str_count_sub(str s, str sub)", """
    if (len(sub) == 0) { return 0 }
    i64 n = 0
    i64 i = 0
    while (i + len(sub) <= len(s)) {
        if (str_starts_with_at(s, i, sub) == 1) { n++; i += len(sub) } else { i++ }
    }
    return n
""")
fn("str_replace_sub", "str str_replace_sub(str s, str from, str to)", """
    str r = ""
    if (len(from) == 0) { return s }
    i64 i = 0
    while (i < len(s)) {
        if (str_starts_with_at(s, i, from) == 1) { r = r + to; i += len(from) }
        else { r = r + chr(s[i]); i++ }
    }
    return r
""")
fn("str_trim_ws", "str str_trim_ws(str s)", """
    i64 a = 0
    i64 b = len(s)
    while (a < b && (s[a] == 32 || s[a] == 9 || s[a] == 10 || s[a] == 13)) { a++ }
    while (b > a && (s[b - 1] == 32 || s[b - 1] == 9 || s[b - 1] == 10 || s[b - 1] == 13)) { b-- }
    return str_slice(s, a, b)
""")
fn("str_repeat_str", "str str_repeat_str(str s, i64 n)", """
    str r = ""
    i64 i = 0
    while (i < n) { r = r + s; i++ }
    return r
""")
fn("str_is_valid_ident", "i32 str_is_valid_ident(str s)", """
    if (len(s) == 0) { return 0 }
    i32 c0 = s[0]
    if (!((c0 >= 97 && c0 <= 122) || (c0 >= 65 && c0 <= 90) || c0 == 95)) { return 0 }
    i64 i = 1
    while (i < len(s)) {
        i32 c = s[i]
        if (!((c >= 97 && c <= 122) || (c >= 65 && c <= 90) || (c >= 48 && c <= 57) || c == 95)) { return 0 }
        i++
    }
    return 1
""")
fn("str_is_valid_int_str", "i32 str_is_valid_int_str(str s)", """
    i64 i = 0
    if (len(s) > 0 && s[0] == 45) { i = 1 }
    if (i >= len(s)) { return 0 }
    while (i < len(s)) { if (s[i] < 48 || s[i] > 57) { return 0 } i++ }
    return 1
""")
fn("str_is_valid_float_str", "i32 str_is_valid_float_str(str s)", """
    i64 i = 0
    if (len(s) > 0 && (s[0] == 45 || s[0] == 43)) { i = 1 }
    i64 digits = 0
    i64 dots = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c >= 48 && c <= 57) { digits++ }
        elif (c == 46) { dots++; if (dots > 1) { return 0 } }
        else { return 0 }
        i++
    }
    if (digits == 0) { return 0 }
    return 1
""")
fn("str_to_snake", "str str_to_snake(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c >= 65 && c <= 90) {
            if (len(r) > 0 && r[len(r) - 1] != 95) { r = r + "_" }
            r = r + chr(c + 32)
        } elif (c == 32 || c == 45) {
            if (len(r) > 0 && r[len(r) - 1] != 95) { r = r + "_" }
        } else { r = r + chr(c) }
        i++
    }
    return r
""")
fn("str_to_camel", "str str_to_camel(str s)", """
    str r = ""
    i32 cap = 0
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c == 95) { cap = 1 }
        elif (cap == 1 && c >= 97 && c <= 122) { r = r + chr(c - 32); cap = 0 }
        elif (len(r) == 0 && c >= 65 && c <= 90) { r = r + chr(c + 32) }
        else { r = r + chr(c) }
        i++
    }
    return r
""")
fn("str_slugify", "str str_slugify(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c >= 65 && c <= 90) { c += 32 }
        if ((c >= 97 && c <= 122) || (c >= 48 && c <= 57)) { r = r + chr(c) }
        elif (len(r) > 0 && r[len(r) - 1] != 45) { r = r + "-" }
        i++
    }
    if (len(r) > 0 && r[len(r) - 1] == 45) { r = str_slice(r, 0, len(r) - 1) }
    return r
""")
fn("str_mask_digits", "str str_mask_digits(str s, str repl)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        if (s[i] >= 48 && s[i] <= 57) { r = r + repl } else { r = r + chr(s[i]) }
        i++
    }
    return r
""")
fn("str_before_char", "str str_before_char(str s, str ch)", """
    if (len(ch) == 0) { return s }
    i64 i = 0
    while (i < len(s)) { if (s[i] == ch[0]) { return str_slice(s, 0, i) } i++ }
    return s
""")
fn("str_after_char", "str str_after_char(str s, str ch)", """
    if (len(ch) == 0) { return s }
    i64 i = 0
    while (i < len(s)) { if (s[i] == ch[0]) { return str_slice(s, i + 1, len(s)) } i++ }
    return ""
""")
fn("str_before_last_char", "str str_before_last_char(str s, str ch)", """
    if (len(ch) == 0) { return s }
    i64 i = len(s) - 1
    while (i >= 0) { if (s[i] == ch[0]) { return str_slice(s, 0, i) } i-- }
    return s
""")
fn("str_after_last_char", "str str_after_last_char(str s, str ch)", """
    if (len(ch) == 0) { return s }
    i64 i = len(s) - 1
    while (i >= 0) { if (s[i] == ch[0]) { return str_slice(s, i + 1, len(s)) } i-- }
    return ""
""")
fn("str_extract_between", "str str_extract_between(str s, str open_m, str close_m)", """
    i64 a = str_index_of_sub(s, open_m)
    if (a < 0) { return "" }
    a += len(open_m)
    i64 b = str_index_of_sub(str_slice(s, a, len(s)), close_m)
    if (b < 0) { return "" }
    return str_slice(s, a, a + b)
""")
fn("int_to_base_str_i64", "str int_to_base_str_i64(i64 x, i64 base)", """
    if (base < 2 || base > 36) { return "" }
    str alpha = "0123456789abcdefghijklmnopqrstuvwxyz"
    i32 neg = 0
    if (x < 0) { neg = 1; x = -x }
    dyn i32[] codes
    if (x == 0) { push(codes, alpha[0]) }
    while (x > 0) { push(codes, alpha[x % base]); x /= base }
    dyn i32[] rcodes
    i64 i = len(codes) - 1
    while (i >= 0) { push(rcodes, codes[i]); i-- }
    str r = str_from_codes(rcodes)
    if (neg == 1) { r = "-" + r }
    return r
""")
fn("str_to_int_base_i64", "i64 str_to_int_base_i64(str s, i64 base)", """
    if (base < 2 || base > 36) { return 0 }
    i64 i = 0
    i32 neg = 0
    if (len(s) > 0 && (s[0] == 45 || s[0] == 43)) { if (s[0] == 45) { neg = 1 } i = 1 }
    i64 v = 0
    i64 any = 0
    while (i < len(s)) {
        i32 c = s[i]
        i64 d = -1
        if (c >= 48 && c <= 57) { d = c - 48 }
        elif (c >= 97 && c <= 122) { d = c - 87 }
        elif (c >= 65 && c <= 90) { d = c - 55 }
        if (d < 0 || d >= base) { return 0 }
        v = v * base + d
        any = 1
        i++
    }
    if (any == 0) { return 0 }
    if (neg == 1) { v = -v }
    return v
""")
fn("str_base32_encode", "str str_base32_encode(str s)", """
    str alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    str r = ""
    i64 acc = 0
    i64 bits = 0
    i64 i = 0
    while (i < len(s)) {
        acc = (acc << 8) | (s[i] & 255)
        bits += 8
        while (bits >= 5) {
            bits -= 5
            r = r + chr(alpha[(acc >> bits) & 31])
            if (bits > 0) { acc &= (1 << bits) - 1 } else { acc = 0 }
        }
        i++
    }
    if (bits > 0) { r = r + chr(alpha[(acc << (5 - bits)) & 31]) }
    i64 pad = (8 - (len(r) % 8)) % 8
    i64 k = 0
    while (k < pad) { r = r + "="; k++ }
    return r
""")
fn("str_base32_decode", "str str_base32_decode(str s)", """
    str r = ""
    i64 acc = 0
    i64 bits = 0
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c == 61) { i++ } else {
            i64 v = -1
            if (c >= 65 && c <= 90) { v = c - 65 }
            elif (c >= 50 && c <= 55) { v = c - 24 }
            elif (c >= 97 && c <= 122) { v = c - 71 }
            if (v < 0) { return "" }
            acc = (acc << 5) | v
            bits += 5
            if (bits >= 8) {
                bits -= 8
                r = r + chr((acc >> bits) & 255)
                if (bits > 0) { acc &= (1 << bits) - 1 } else { acc = 0 }
            }
            i++
        }
    }
    return r
""")
fn("str_is_valid_ipv4", "i32 str_is_valid_ipv4(str s)", """
    dyn str[] parts = str_split(s, ".")
    if (len(parts) != 4) { return 0 }
    i64 i = 0
    while (i < 4) {
        str p = parts[i]
        if (len(p) == 0 || len(p) > 3) { return 0 }
        if (str_is_all_digits(p) == 0) { return 0 }
        i64 v = str_to_i(p)
        if (v < 0 || v > 255) { return 0 }
        i++
    }
    return 1
""")
fn("str_ipv4_to_i64", "i64 str_ipv4_to_i64(str s)", """
    if (str_is_valid_ipv4(s) == 0) { return -1 }
    dyn str[] parts = str_split(s, ".")
    i64 v = str_to_i(parts[0])
    v = v * 256 + str_to_i(parts[1])
    v = v * 256 + str_to_i(parts[2])
    v = v * 256 + str_to_i(parts[3])
    return v
""")
fn("str_i64_to_ipv4", "str str_i64_to_ipv4(i64 x)", """
    i64 a = (x >> 24) & 255
    i64 b = (x >> 16) & 255
    i64 c = (x >> 8) & 255
    i64 d = x & 255
    return str_from_i64(a) + "." + str_from_i64(b) + "." + str_from_i64(c) + "." + str_from_i64(d)
""")
fn("str_is_valid_email", "i32 str_is_valid_email(str s)", """
    i64 at = -1
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == 32) { return 0 }
        if (s[i] == 64) { if (at >= 0) { return 0 } at = i }
        i++
    }
    if (at <= 0 || at >= len(s) - 1) { return 0 }
    i64 j = at + 1
    i64 dot = -1
    while (j < len(s)) { if (s[j] == 46) { dot = j } j++ }
    if (dot <= at + 1 || dot >= len(s) - 1) { return 0 }
    return 1
""")
fn("str_is_valid_hex_color", "i32 str_is_valid_hex_color(str s)", """
    if (!(len(s) == 4 || len(s) == 7)) { return 0 }
    if (s[0] != 35) { return 0 }
    i64 i = 1
    while (i < len(s)) {
        i32 c = s[i]
        i32 ok = (c >= 48 && c <= 57) || (c >= 65 && c <= 70) || (c >= 97 && c <= 102)
        if (ok == 0) { return 0 }
        i++
    }
    return 1
""")
fn("hex_digit_val_i64", "i64 hex_digit_val_i64(i32 c)", """
    if (c >= 48 && c <= 57) { return c - 48 }
    if (c >= 65 && c <= 70) { return c - 55 }
    if (c >= 97 && c <= 102) { return c - 87 }
    return -1
""")
fn("str_parse_hex_color", "dyn i64[] str_parse_hex_color(str s)", """
    dyn i64[] out
    if (str_is_valid_hex_color(s) == 0) { return out }
    if (len(s) == 7) {
        push(out, hex_digit_val_i64(s[1]) * 16 + hex_digit_val_i64(s[2]))
        push(out, hex_digit_val_i64(s[3]) * 16 + hex_digit_val_i64(s[4]))
        push(out, hex_digit_val_i64(s[5]) * 16 + hex_digit_val_i64(s[6]))
    } else {
        push(out, hex_digit_val_i64(s[1]) * 17)
        push(out, hex_digit_val_i64(s[2]) * 17)
        push(out, hex_digit_val_i64(s[3]) * 17)
    }
    return out
""")
fn("str_is_valid_uuid", "i32 str_is_valid_uuid(str s)", """
    if (len(s) != 36) { return 0 }
    i64 i = 0
    while (i < 36) {
        if (i == 8 || i == 13 || i == 18 || i == 23) {
            if (s[i] != 45) { return 0 }
        } elif (hex_digit_val_i64(s[i]) < 0) { return 0 }
        i++
    }
    return 1
""")
fn("str_is_valid_time_str", "i32 str_is_valid_time_str(str s)", """
    if (len(s) != 8) { return 0 }
    if (s[2] != 58 || s[5] != 58) { return 0 }
    i64 i = 0
    while (i < 8) {
        if (i != 2 && i != 5) { if (s[i] < 48 || s[i] > 57) { return 0 } }
        i++
    }
    i64 h = str_to_i(str_slice(s, 0, 2))
    i64 m = str_to_i(str_slice(s, 3, 5))
    i64 sec = str_to_i(str_slice(s, 6, 8))
    if (h > 23 || m > 59 || sec > 59) { return 0 }
    return 1
""")
fn("str_parse_time_hms", "dyn i64[] str_parse_time_hms(str s)", """
    dyn i64[] out
    if (str_is_valid_time_str(s) == 0) { return out }
    push(out, str_to_i(str_slice(s, 0, 2)))
    push(out, str_to_i(str_slice(s, 3, 5)))
    push(out, str_to_i(str_slice(s, 6, 8)))
    return out
""")
fn("str_digit_values", "dyn i64[] str_digit_values(str s)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(s)) { if (s[i] >= 48 && s[i] <= 57) { push(out, s[i] - 48) } i++ }
    return out
""")
fn("str_parse_csv_line", "dyn str[] str_parse_csv_line(str s)", """
    return str_split(s, ",")
""")
fn("str_kv_pair", "dyn str[] str_kv_pair(str s)", """
    dyn str[] out
    i64 i = 0
    while (i < len(s)) {
        if (s[i] == 61) {
            push(out, str_slice(s, 0, i))
            push(out, str_slice(s, i + 1, len(s)))
            return out
        }
        i++
    }
    push(out, s)
    push(out, "")
    return out
""")
fn("str_quote", "str str_quote(str s)", """
    str r = chr(34)
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        if (c == 34 || c == 92) { r = r + chr(92) + chr(c) }
        elif (c == 10) { r = r + chr(92) + "n" }
        elif (c == 9) { r = r + chr(92) + "t" }
        elif (c == 13) { r = r + chr(92) + "r" }
        else { r = r + chr(c) }
        i++
    }
    r = r + chr(34)
    return r
""")

# ============================ ТЕОРИЯ ЧИСЕЛ-2 / КОМБИНАТОРИКА / БИТЫ ============================
fn("euler_phi_i64", "i64 euler_phi_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 cnt = 0
    i64 k = 1
    while (k <= n) { if (gcd(k, n) == 1) { cnt++ } k++ }
    return cnt
""")
fn("mobius_i64", "i64 mobius_i64(i64 n)", """
    if (n <= 0) { return 0 }
    if (n == 1) { return 1 }
    i64 x = n
    i64 cnt = 0
    i64 p = 2
    while (p * p <= x) {
        if (x % p == 0) {
            cnt++
            x /= p
            if (x % p == 0) { return 0 }
        }
        p++
    }
    if (x > 1) { cnt++ }
    if (cnt % 2 == 1) { return -1 }
    return 1
""")
fn("rad_i64", "i64 rad_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 x = n
    i64 r = 1
    i64 p = 2
    while (p * p <= x) {
        if (x % p == 0) { r *= p; while (x % p == 0) { x /= p } }
        p++
    }
    if (x > 1) { r *= x }
    return r
""")
fn("is_squarefree_i64", "i32 is_squarefree_i64(i64 n)", """
    if (n <= 0) { return 0 }
    if (mobius_i64(n) == 0) { return 0 }
    return 1
""")
fn("prime_factorization_flat_i64", "dyn i64[] prime_factorization_flat_i64(i64 n)", """
    dyn i64[] out
    if (n < 2) { return out }
    i64 x = n
    i64 p = 2
    while (p * p <= x) {
        if (x % p == 0) {
            i64 e = 0
            while (x % p == 0) { x /= p; e++ }
            push(out, p); push(out, e)
        }
        p++
    }
    if (x > 1) { push(out, x); push(out, 1) }
    return out
""")
fn("smallest_prime_factor_i64", "i64 smallest_prime_factor_i64(i64 n)", """
    if (n < 2) { return 0 }
    i64 p = 2
    while (p * p <= n) { if (n % p == 0) { return p } p++ }
    return n
""")
fn("largest_prime_factor_i64", "i64 largest_prime_factor_i64(i64 n)", """
    if (n < 2) { return 0 }
    i64 x = n
    i64 last = 1
    i64 p = 2
    while (p * p <= x) {
        if (x % p == 0) { last = p; while (x % p == 0) { x /= p } }
        p++
    }
    if (x > 1) { last = x }
    return last
""")
fn("big_omega_i64", "i64 big_omega_i64(i64 n)", """
    if (n < 2) { return 0 }
    i64 x = n
    i64 cnt = 0
    i64 p = 2
    while (p * p <= x) {
        while (x % p == 0) { x /= p; cnt++ }
        p++
    }
    if (x > 1) { cnt++ }
    return cnt
""")
fn("little_omega_i64", "i64 little_omega_i64(i64 n)", """
    if (n < 2) { return 0 }
    i64 x = n
    i64 cnt = 0
    i64 p = 2
    while (p * p <= x) {
        if (x % p == 0) { cnt++; while (x % p == 0) { x /= p } }
        p++
    }
    if (x > 1) { cnt++ }
    return cnt
""")
fn("is_semiprime_i64", "i32 is_semiprime_i64(i64 n)", """
    if (big_omega_i64(n) == 2) { return 1 }
    return 0
""")
fn("sopfr_i64", "i64 sopfr_i64(i64 n)", """
    if (n < 2) { return 0 }
    i64 x = n
    i64 s = 0
    i64 p = 2
    while (p * p <= x) {
        while (x % p == 0) { x /= p; s += p }
        p++
    }
    if (x > 1) { s += x }
    return s
""")
fn("next_prime_i64", "i64 next_prime_i64(i64 n)", """
    i64 c = n + 1
    if (c < 2) { c = 2 }
    while (num_is_prime(c) == 0) { c++ }
    return c
""")
fn("prev_prime_i64", "i64 prev_prime_i64(i64 n)", """
    i64 c = n - 1
    while (c >= 2) { if (num_is_prime(c) == 1) { return c } c-- }
    return 0
""")
fn("nth_composite_i64", "i64 nth_composite_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 cnt = 0
    i64 c = 4
    while (cnt < n) {
        if (c > 1 && num_is_prime(c) == 0) { cnt++ }
        if (cnt == n) { return c }
        c++
    }
    return c
""")
fn("is_emirp_i64", "i32 is_emirp_i64(i64 n)", """
    if (num_is_prime(n) == 0) { return 0 }
    i64 r = digit_reverse_i64(n)
    if (r == n) { return 0 }
    if (num_is_prime(r) == 1) { return 1 }
    return 0
""")
fn("digit_factorial_sum_i64", "i64 digit_factorial_sum_i64(i64 n)", """
    if (n < 0) { n = -n }
    i64 s = 0
    if (n == 0) { return 1 }
    while (n > 0) {
        i64 d = n % 10
        i64 f = 1
        i64 k = 2
        while (k <= d) { f *= k; k++ }
        s += f
        n /= 10
    }
    return s
""")
fn("is_harshad_i64", "i32 is_harshad_i64(i64 n)", """
    if (n <= 0) { return 0 }
    i64 ds = digit_sum_i64(n)
    if (ds == 0) { return 0 }
    if (n % ds == 0) { return 1 }
    return 0
""")
fn("is_kaprekar_i64", "i32 is_kaprekar_i64(i64 n)", """
    if (n <= 1) { return 0 }
    i64 sq = n * n
    i64 pw = 1
    i64 k = 1
    while (k < 19) {
        pw *= 10
        i64 right = sq % pw
        i64 left = sq / pw
        if (right > 0 && left + right == n) { return 1 }
        k++
        if (pw > sq) { k = 19 }
    }
    return 0
""")
fn("is_abundant_i64", "i32 is_abundant_i64(i64 n)", """
    if (n <= 0) { return 0 }
    if (divisor_sum_i64(n) > 2 * n) { return 1 }
    return 0
""")
fn("is_deficient_i64", "i32 is_deficient_i64(i64 n)", """
    if (n <= 0) { return 0 }
    if (divisor_sum_i64(n) < 2 * n) { return 1 }
    return 0
""")
fn("jacobi_symbol_i64", "i64 jacobi_symbol_i64(i64 a, i64 n)", """
    if (n <= 0 || n % 2 == 0) { return 0 }
    a %= n
    if (a < 0) { a += n }
    i64 r = 1
    while (a != 0) {
        while (a % 2 == 0) {
            a /= 2
            i64 mod8 = n % 8
            if (mod8 == 3 || mod8 == 5) { r = -r }
        }
        i64 t = a; a = n; n = t
        if (a % 4 == 3 && n % 4 == 3) { r = -r }
        a %= n
    }
    if (n == 1) { return r }
    return 0
""")
fn("legendre_symbol_i64", "i64 legendre_symbol_i64(i64 a, i64 p)", """
    if (p <= 1) { return 0 }
    i64 am = a % p
    if (am < 0) { am += p }
    if (am == 0) { return 0 }
    i64 v = modpow_i64(am, (p - 1) / 2, p)
    if (v == p - 1) { return -1 }
    return v
""")
fn("is_quadratic_residue_i64", "i32 is_quadratic_residue_i64(i64 a, i64 p)", """
    if (legendre_symbol_i64(a, p) == 1) { return 1 }
    return 0
""")
fn("smallest_primitive_root_i64", "i64 smallest_primitive_root_i64(i64 p)", """
    if (p == 2) { return 1 }
    if (num_is_prime(p) == 0) { return 0 }
    dyn i64[] facs
    i64 x = p - 1
    i64 q = 2
    while (q * q <= x) {
        if (x % q == 0) { push(facs, q); while (x % q == 0) { x /= q } }
        q++
    }
    if (x > 1) { push(facs, x) }
    i64 g = 2
    while (g < p) {
        i32 ok = 1
        i64 i = 0
        while (i < len(facs)) {
            if (modpow_i64(g, (p - 1) / facs[i], p) == 1) { ok = 0 }
            i++
        }
        if (ok == 1) { return g }
        g++
    }
    return 0
""")
fn("multiplicative_order_i64", "i64 multiplicative_order_i64(i64 a, i64 m)", """
    if (m <= 1) { return 0 }
    if (gcd(a, m) != 1) { return 0 }
    i64 cur = a % m
    if (cur < 0) { cur += m }
    i64 k = 1
    while (k <= m) {
        if (cur == 1) { return k }
        cur = (cur * (a % m)) % m
        k++
    }
    return 0
""")
fn("is_prime_power_i64", "i32 is_prime_power_i64(i64 n)", """
    if (n < 2) { return 0 }
    i64 p = smallest_prime_factor_i64(n)
    i64 x = n
    while (x % p == 0) { x /= p }
    if (x == 1) { return 1 }
    return 0
""")
fn("is_mersenne_prime_i64", "i32 is_mersenne_prime_i64(i64 n)", """
    if (n < 3) { return 0 }
    if (is_pow2_i64(n + 1) == 0) { return 0 }
    if (num_is_prime(n) == 1) { return 1 }
    return 0
""")
fn("multinomial_i64", "i64 multinomial_i64(dyn i64[] counts)", """
    i64 total = 0
    i64 i = 0
    while (i < len(counts)) { if (counts[i] < 0) { return 0 } total += counts[i]; i++ }
    i64 r = 1
    i64 rem = total
    i = 0
    while (i < len(counts)) { r *= binomial_i64(rem, counts[i]); rem -= counts[i]; i++ }
    return r
""")
fn("stirling2_i64", "i64 stirling2_i64(i64 n, i64 k)", """
    if (k < 0 || k > n || n < 0) { return 0 }
    dyn i64[] dp
    i64 w = k + 1
    i64 i = 0
    while (i < (n + 1) * (k + 1)) { push(dp, 0); i++ }
    dp[0] = 1
    i = 1
    while (i <= n) {
        i64 j = 1
        while (j <= k && j <= i) {
            dp[i * w + j] = j * dp[(i - 1) * w + j] + dp[(i - 1) * w + j - 1]
            j++
        }
        i++
    }
    return dp[n * w + k]
""")
fn("bell_number_i64", "i64 bell_number_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 s = 0
    i64 k = 0
    while (k <= n) { s += stirling2_i64(n, k); k++ }
    return s
""")
fn("derangements_i64", "i64 derangements_i64(i64 n)", """
    if (n < 0) { return 0 }
    if (n == 0) { return 1 }
    i64 d_prev2 = 1
    i64 d_prev1 = 0
    i64 i = 2
    while (i <= n) {
        i64 d = (i - 1) * (d_prev1 + d_prev2)
        d_prev2 = d_prev1
        d_prev1 = d
        i++
    }
    if (n == 1) { return 0 }
    return d_prev1
""")
fn("partitions_i64", "i64 partitions_i64(i64 n)", """
    if (n < 0) { return 0 }
    dyn i64[] dp
    i64 i = 0
    while (i <= n) { push(dp, 0); i++ }
    dp[0] = 1
    i64 c = 1
    while (c <= n) {
        i64 j = c
        while (j <= n) { dp[j] += dp[j - c]; j++ }
        c++
    }
    return dp[n]
""")
fn("partitions_distinct_i64", "i64 partitions_distinct_i64(i64 n)", """
    if (n < 0) { return 0 }
    dyn i64[] dp
    i64 i = 0
    while (i <= n) { push(dp, 0); i++ }
    dp[0] = 1
    i64 c = 1
    while (c <= n) {
        i64 j = n
        while (j >= c) { dp[j] += dp[j - c]; j-- }
        c++
    }
    return dp[n]
""")
fn("fib_array_i64", "dyn i64[] fib_array_i64(i64 n)", """
    dyn i64[] out
    i64 a = 0
    i64 b = 1
    i64 i = 0
    while (i < n) { push(out, a); i64 t = a + b; a = b; b = t; i++ }
    return out
""")
fn("tribonacci_i64", "i64 tribonacci_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 a = 0
    i64 b = 0
    i64 c = 1
    if (n == 0) { return a }
    if (n == 1) { return b }
    if (n == 2) { return c }
    i64 i = 3
    while (i <= n) { i64 t = a + b + c; a = b; b = c; c = t; i++ }
    return c
""")
fn("lucas_i64", "i64 lucas_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 a = 2
    i64 b = 1
    if (n == 0) { return a }
    i64 i = 1
    while (i < n) { i64 t = a + b; a = b; b = t; i++ }
    return b
""")
fn("pell_i64", "i64 pell_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 a = 0
    i64 b = 1
    if (n == 0) { return a }
    i64 i = 1
    while (i < n) { i64 t = 2 * b + a; a = b; b = t; i++ }
    return b
""")
fn("jacobsthal_i64", "i64 jacobsthal_i64(i64 n)", """
    if (n < 0) { return 0 }
    i64 a = 0
    i64 b = 1
    if (n == 0) { return a }
    i64 i = 1
    while (i < n) { i64 t = b + 2 * a; a = b; b = t; i++ }
    return b
""")
fn("pentagonal_i64", "i64 pentagonal_i64(i64 k)", """
    return k * (3 * k - 1) / 2
""")
fn("tri_number_i64", "i64 tri_number_i64(i64 k)", """
    return k * (k + 1) / 2
""")
fn("tetrahedral_i64", "i64 tetrahedral_i64(i64 k)", """
    return k * (k + 1) * (k + 2) / 6
""")
fn("pascal_row_i64", "dyn i64[] pascal_row_i64(i64 n)", """
    dyn i64[] out
    i64 j = 0
    while (j <= n) { push(out, binomial_i64(n, j)); j++ }
    return out
""")
fn("central_binomial_i64", "i64 central_binomial_i64(i64 n)", """
    if (n < 0) { return 0 }
    return binomial_i64(2 * n, n)
""")
fn("falling_factorial_i64", "i64 falling_factorial_i64(i64 n, i64 k)", """
    if (k < 0) { return 0 }
    i64 r = 1
    i64 i = 0
    while (i < k) { r *= (n - i); i++ }
    return r
""")
fn("rising_factorial_i64", "i64 rising_factorial_i64(i64 n, i64 k)", """
    if (k < 0) { return 0 }
    i64 r = 1
    i64 i = 0
    while (i < k) { r *= (n + i); i++ }
    return r
""")
fn("double_factorial_i64", "i64 double_factorial_i64(i64 n)", """
    if (n <= 0) { return 1 }
    i64 r = 1
    i64 k = n
    while (k > 1) { r *= k; k -= 2 }
    return r
""")
fn("popcount_i64", "i64 popcount_i64(i64 x)", """
    i64 n = 0
    while (x != 0) {
        if ((x & 1) != 0) { n++ }
        x = x >>> 1
    }
    return n
""")
fn("leading_zero_bits_i64", "i64 leading_zero_bits_i64(i64 x)", """
    if (x == 0) { return 64 }
    i64 n = 0
    i64 i = 63
    while (i >= 0) {
        if (((x >>> i) & 1) != 0) { return n }
        n++
        i--
    }
    return n
""")
fn("trailing_one_bits_i64", "i64 trailing_one_bits_i64(i64 x)", """
    i64 n = 0
    while ((x & 1) != 0) { n++; x = x >>> 1 }
    return n
""")
fn("bit_length_i64", "i64 bit_length_i64(i64 x)", """
    if (x == 0) { return 0 }
    i64 n = 0
    while (x != 0) { n++; x = x >>> 1 }
    return n
""")
fn("byteswap_i64", "i64 byteswap_i64(i64 x)", """
    i64 r = 0
    i64 i = 0
    while (i < 8) {
        r = (r << 8) | (x & 255)
        x = x >>> 8
        i++
    }
    return r
""")
fn("rotate_left_bits_i64", "i64 rotate_left_bits_i64(i64 x, i64 n)", """
    n %= 64
    if (n < 0) { n += 64 }
    if (n == 0) { return x }
    return (x << n) | (x >>> (64 - n))
""")
fn("rotate_right_bits_i64", "i64 rotate_right_bits_i64(i64 x, i64 n)", """
    n %= 64
    if (n < 0) { n += 64 }
    if (n == 0) { return x }
    return (x >>> n) | (x << (64 - n))
""")
fn("isolate_lowest_bit_i64", "i64 isolate_lowest_bit_i64(i64 x)", """
    return x & (-x)
""")
fn("clear_lowest_bit_i64", "i64 clear_lowest_bit_i64(i64 x)", """
    return x & (x - 1)
""")
fn("bit_smear_i64", "i64 bit_smear_i64(i64 x)", """
    x |= x >>> 1
    x |= x >>> 2
    x |= x >>> 4
    x |= x >>> 8
    x |= x >>> 16
    x |= x >>> 32
    return x
""")
fn("next_combination_bits_i64", "i64 next_combination_bits_i64(i64 x)", """
    if (x <= 0) { return 0 }
    i64 c = x & (-x)
    i64 r = x + c
    if (r == 0) { return 0 }
    return (((r ^ x) >>> 2) / c) | r
""")
fn("reverse_nibbles_i64", "i64 reverse_nibbles_i64(i64 x)", """
    i64 r = 0
    i64 i = 0
    while (i < 16) {
        r = (r << 4) | (x & 15)
        x = x >>> 4
        i++
    }
    return r
""")
fn("swap_halves_i64", "i64 swap_halves_i64(i64 x)", """
    return (x << 32) | (x >>> 32)
""")
fn("highest_bit_mask_i64", "i64 highest_bit_mask_i64(i64 x)", """
    if (x == 0) { return 0 }
    i64 n = 63
    while (n > 0 && (((x >>> n) & 1) == 0)) { n-- }
    return 1 << n
""")
fn("bit_is_sparse_i64", "i32 bit_is_sparse_i64(i64 x)", """
    if ((x & (x >>> 1)) == 0) { return 1 }
    return 0
""")

# ============================ МАССИВЫ-2 (шаблоны i64/i32) ============================
def arr_family2(T, zero):
    P = T + "arr_"
    fn(P + "second_max", f"{T} {P}second_max(dyn {T}[] a)", f"""
        if (len(a) < 2) {{ return {zero} }}
        dyn {T}[] s = {P}sorted_copy(a)
        return s[len(s) - 2]
    """)
    fn(P + "second_min", f"{T} {P}second_min(dyn {T}[] a)", f"""
        if (len(a) < 2) {{ return {zero} }}
        dyn {T}[] s = {P}sorted_copy(a)
        return s[1]
    """)
    fn(P + "kth_smallest", f"{T} {P}kth_smallest(dyn {T}[] a, i64 k)", f"""
        if (k < 0 || k >= len(a)) {{ return {zero} }}
        dyn {T}[] s = {P}sorted_copy(a)
        return s[k]
    """)
    fn(P + "kth_largest", f"{T} {P}kth_largest(dyn {T}[] a, i64 k)", f"""
        if (k < 0 || k >= len(a)) {{ return {zero} }}
        dyn {T}[] s = {P}sorted_copy(a)
        return s[len(s) - 1 - k]
    """)
    fn(P + "sum_sq", f"{T} {P}sum_sq(dyn {T}[] a)", f"""
        {T} s = {zero}
        i64 i = 0
        while (i < len(a)) {{ s += a[i] * a[i]; i++ }}
        return s
    """)
    fn(P + "prod", f"{T} {P}prod(dyn {T}[] a)", f"""
        {T} s = 1
        i64 i = 0
        while (i < len(a)) {{ s *= a[i]; i++ }}
        return s
    """)
    fn(P + "count_even", f"i64 {P}count_even(dyn {T}[] a)", f"""
        i64 n = 0
        i64 i = 0
        while (i < len(a)) {{ if (a[i] % 2 == 0) {{ n++ }} i++ }}
        return n
    """)
    fn(P + "count_odd", f"i64 {P}count_odd(dyn {T}[] a)", f"""
        i64 n = 0
        i64 i = 0
        while (i < len(a)) {{ if (a[i] % 2 != 0) {{ n++ }} i++ }}
        return n
    """)
    fn(P + "all_even", f"i32 {P}all_even(dyn {T}[] a)", f"""
        i64 i = 0
        while (i < len(a)) {{ if (a[i] % 2 != 0) {{ return 0 }} i++ }}
        return 1
    """)
    fn(P + "all_odd", f"i32 {P}all_odd(dyn {T}[] a)", f"""
        i64 i = 0
        while (i < len(a)) {{ if (a[i] % 2 == 0) {{ return 0 }} i++ }}
        return 1
    """)
    fn(P + "has_duplicate", f"i32 {P}has_duplicate(dyn {T}[] a)", f"""
        i64 i = 0
        while (i < len(a)) {{
            i64 j = i + 1
            while (j < len(a)) {{ if (a[j] == a[i]) {{ return 1 }} j++ }}
            i++
        }}
        return 0
    """)
    fn(P + "first_repeated_index", f"i64 {P}first_repeated_index(dyn {T}[] a)", f"""
        i64 j = 0
        while (j < len(a)) {{
            i64 i = 0
            while (i < j) {{ if (a[i] == a[j]) {{ return j }} i++ }}
            j++
        }}
        return -1
    """)
    fn(P + "longest_increasing_run", f"i64 {P}longest_increasing_run(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return 0 }}
        i64 cur = 1
        i64 best = 1
        i64 i = 1
        while (i < len(a)) {{
            if (a[i] > a[i - 1]) {{ cur++ }} else {{ cur = 1 }}
            if (cur > best) {{ best = cur }}
            i++
        }}
        return best
    """)
    fn(P + "longest_decreasing_run", f"i64 {P}longest_decreasing_run(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return 0 }}
        i64 cur = 1
        i64 best = 1
        i64 i = 1
        while (i < len(a)) {{
            if (a[i] < a[i - 1]) {{ cur++ }} else {{ cur = 1 }}
            if (cur > best) {{ best = cur }}
            i++
        }}
        return best
    """)
    fn(P + "max_subarray_sum", f"{T} {P}max_subarray_sum(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} cur = a[0]
        {T} best = a[0]
        i64 i = 1
        while (i < len(a)) {{
            {T} cand = cur + a[i]
            if (a[i] > cand) {{ cand = a[i] }}
            cur = cand
            if (cur > best) {{ best = cur }}
            i++
        }}
        return best
    """)
    fn(P + "min_subarray_sum", f"{T} {P}min_subarray_sum(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} cur = a[0]
        {T} best = a[0]
        i64 i = 1
        while (i < len(a)) {{
            {T} cand = cur + a[i]
            if (a[i] < cand) {{ cand = a[i] }}
            cur = cand
            if (cur < best) {{ best = cur }}
            i++
        }}
        return best
    """)
    fn(P + "max_product_subarray", f"{T} {P}max_product_subarray(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} mx = a[0]
        {T} mn = a[0]
        {T} best = a[0]
        i64 i = 1
        while (i < len(a)) {{
            {T} x = a[i]
            {T} t1 = mx * x
            {T} t2 = mn * x
            {T} nmx = x
            if (t1 > nmx) {{ nmx = t1 }}
            if (t2 > nmx) {{ nmx = t2 }}
            {T} nmn = x
            if (t1 < nmn) {{ nmn = t1 }}
            if (t2 < nmn) {{ nmn = t2 }}
            mx = nmx
            mn = nmn
            if (mx > best) {{ best = mx }}
            i++
        }}
        return best
    """)
    fn(P + "two_sum_index", f"dyn i64[] {P}two_sum_index(dyn {T}[] a, {T} target)", f"""
        dyn i64[] out
        i64 i = 0
        while (i < len(a)) {{
            i64 j = i + 1
            while (j < len(a)) {{
                if (a[i] + a[j] == target) {{ push(out, i); push(out, j); return out }}
                j++
            }}
            i++
        }}
        return out
    """)
    fn(P + "pairs_with_sum_count", f"i64 {P}pairs_with_sum_count(dyn {T}[] a, {T} target)", f"""
        i64 n = 0
        i64 i = 0
        while (i < len(a)) {{
            i64 j = i + 1
            while (j < len(a)) {{ if (a[i] + a[j] == target) {{ n++ }} j++ }}
            i++
        }}
        return n
    """)
    fn(P + "majority_element", f"{T} {P}majority_element(dyn {T}[] a)", f"""
        {T} cand = {zero}
        i64 cnt = 0
        i64 i = 0
        while (i < len(a)) {{
            if (cnt == 0) {{ cand = a[i]; cnt = 1 }}
            elif (a[i] == cand) {{ cnt++ }}
            else {{ cnt-- }}
            i++
        }}
        return cand
    """)
    fn(P + "has_majority", f"i32 {P}has_majority(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return 0 }}
        {T} cand = {P}majority_element(a)
        i64 cnt = 0
        i64 i = 0
        while (i < len(a)) {{ if (a[i] == cand) {{ cnt++ }} i++ }}
        if (cnt * 2 > len(a)) {{ return 1 }}
        return 0
    """)
    fn(P + "is_palindrome_arr", f"i32 {P}is_palindrome_arr(dyn {T}[] a)", f"""
        i64 i = 0
        i64 j = len(a) - 1
        while (i < j) {{
            if (a[i] != a[j]) {{ return 0 }}
            i++; j--
        }}
        return 1
    """)
    fn(P + "rotate_right_copy", f"dyn {T}[] {P}rotate_right_copy(dyn {T}[] a, i64 k)", f"""
        dyn {T}[] out
        i64 n = len(a)
        if (n == 0) {{ return out }}
        k %= n
        if (k < 0) {{ k += n }}
        i64 i = 0
        while (i < n) {{ push(out, a[(i - k + n) % n]); i++ }}
        return out
    """)
    fn(P + "zip_product", f"dyn {T}[] {P}zip_product(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 n = len(a)
        if (len(b) < n) {{ n = len(b) }}
        i64 i = 0
        while (i < n) {{ push(out, a[i] * b[i]); i++ }}
        return out
    """)
    fn(P + "cumulative_max", f"dyn {T}[] {P}cumulative_max(dyn {T}[] a)", f"""
        dyn {T}[] out
        if (len(a) == 0) {{ return out }}
        {T} cur = a[0]
        i64 i = 0
        while (i < len(a)) {{
            if (a[i] > cur) {{ cur = a[i] }}
            push(out, cur)
            i++
        }}
        return out
    """)
    fn(P + "cumulative_min", f"dyn {T}[] {P}cumulative_min(dyn {T}[] a)", f"""
        dyn {T}[] out
        if (len(a) == 0) {{ return out }}
        {T} cur = a[0]
        i64 i = 0
        while (i < len(a)) {{
            if (a[i] < cur) {{ cur = a[i] }}
            push(out, cur)
            i++
        }}
        return out
    """)
    fn(P + "count_distinct", f"i64 {P}count_distinct(dyn {T}[] a)", f"""
        dyn {T}[] d = {P}dedupe(a)
        return len(d)
    """)
    fn(P + "range_sum", f"{T} {P}range_sum(dyn {T}[] a, i64 lo, i64 hi)", f"""
        if (lo < 0) {{ lo = 0 }}
        if (hi >= len(a)) {{ hi = len(a) - 1 }}
        if (lo > hi) {{ return {zero} }}
        {T} s = {zero}
        i64 i = lo
        while (i <= hi) {{ s += a[i]; i++ }}
        return s
    """)
    fn(P + "subarray_copy", f"dyn {T}[] {P}subarray_copy(dyn {T}[] a, i64 lo, i64 hi)", f"""
        dyn {T}[] out
        if (lo < 0) {{ lo = 0 }}
        if (lo > len(a)) {{ lo = len(a) }}
        if (hi < lo) {{ hi = lo }}
        if (hi > len(a)) {{ hi = len(a) }}
        i64 i = lo
        while (i < hi) {{ push(out, a[i]); i++ }}
        return out
    """)
    fn(P + "insert_at", f"dyn {T}[] {P}insert_at(dyn {T}[] a, i64 idx, {T} v)", f"""
        dyn {T}[] out
        if (idx < 0) {{ idx = 0 }}
        if (idx > len(a)) {{ idx = len(a) }}
        i64 i = 0
        while (i < len(a)) {{
            if (i == idx) {{ push(out, v) }}
            push(out, a[i])
            i++
        }}
        if (idx == len(a)) {{ push(out, v) }}
        return out
    """)
    fn(P + "remove_at", f"dyn {T}[] {P}remove_at(dyn {T}[] a, i64 idx)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ if (i != idx) {{ push(out, a[i]) }} i++ }}
        return out
    """)
    fn(P + "replace_all", f"dyn {T}[] {P}replace_all(dyn {T}[] a, {T} old_v, {T} new_v)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{
            if (a[i] == old_v) {{ push(out, new_v) }} else {{ push(out, a[i]) }}
            i++
        }}
        return out
    """)
    fn(P + "prefix_xor", f"dyn {T}[] {P}prefix_xor(dyn {T}[] a)", f"""
        dyn {T}[] out
        {T} cur = {zero}
        i64 i = 0
        while (i < len(a)) {{ cur ^= a[i]; push(out, cur); i++ }}
        return out
    """)
    fn(P + "suffix_sums", f"dyn {T}[] {P}suffix_sums(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 n = len(a)
        i64 i = 0
        while (i < n) {{ push(out, {zero}); i++ }}
        {T} s = {zero}
        i = n - 1
        while (i >= 0) {{ s += a[i]; out[i] = s; i-- }}
        return out
    """)
    fn(P + "reverse_segment", f"dyn {T}[] {P}reverse_segment(dyn {T}[] a, i64 lo, i64 hi)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        if (lo < 0) {{ lo = 0 }}
        if (hi > len(out)) {{ hi = len(out) }}
        i64 x = lo
        i64 y = hi - 1
        while (x < y) {{
            {T} t = out[x]; out[x] = out[y]; out[y] = t
            x++; y--
        }}
        return out
    """)
    fn(P + "swap_adjacent_pairs", f"dyn {T}[] {P}swap_adjacent_pairs(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        i = 0
        while (i + 1 < len(out)) {{
            {T} t = out[i]; out[i] = out[i + 1]; out[i + 1] = t
            i += 2
        }}
        return out
    """)
    fn(P + "partition_even_first", f"dyn {T}[] {P}partition_even_first(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ if (a[i] % 2 == 0) {{ push(out, a[i]) }} i++ }}
        i = 0
        while (i < len(a)) {{ if (a[i] % 2 != 0) {{ push(out, a[i]) }} i++ }}
        return out
    """)
    fn(P + "sorted_by_abs_copy", f"dyn {T}[] {P}sorted_by_abs_copy(dyn {T}[] a)", f"""
        dyn {T}[] out
        i64 i = 0
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        i64 n = len(out)
        i = 0
        while (i < n) {{
            i64 j = 0
            while (j + 1 < n - i) {{
                {T} ax = out[j]
                if (ax < 0) {{ ax = -ax }}
                {T} ay = out[j + 1]
                if (ay < 0) {{ ay = -ay }}
                if (ax > ay) {{ {T} t = out[j]; out[j] = out[j + 1]; out[j + 1] = t }}
                j++
            }}
            i++
        }}
        return out
    """)

arr_family2("i64", "0")
arr_family2("i32", "0")

# ============================ STRARR-2 ============================
fn("strarr_contains_str", "i32 strarr_contains_str(dyn str[] a, str v)", """
    i64 i = 0
    while (i < len(a)) { if (str_cmp(a[i], v) == 0) { return 1 } i++ }
    return 0
""")
fn("strarr_count_value", "i64 strarr_count_value(dyn str[] a, str v)", """
    i64 n = 0
    i64 i = 0
    while (i < len(a)) { if (str_cmp(a[i], v) == 0) { n++ } i++ }
    return n
""")
fn("strarr_longest_value", "str strarr_longest_value(dyn str[] a)", """
    if (len(a) == 0) { return "" }
    str best = a[0]
    i64 i = 1
    while (i < len(a)) { if (len(a[i]) > len(best)) { best = a[i] } i++ }
    return best
""")
fn("strarr_shortest_value", "str strarr_shortest_value(dyn str[] a)", """
    if (len(a) == 0) { return "" }
    str best = a[0]
    i64 i = 1
    while (i < len(a)) { if (len(a[i]) < len(best)) { best = a[i] } i++ }
    return best
""")
fn("strarr_concat", "dyn str[] strarr_concat(dyn str[] a, dyn str[] b)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    i = 0
    while (i < len(b)) { push(out, b[i]); i++ }
    return out
""")
fn("strarr_slice_copy", "dyn str[] strarr_slice_copy(dyn str[] a, i64 lo, i64 hi)", """
    dyn str[] out
    if (lo < 0) { lo = 0 }
    if (lo > len(a)) { lo = len(a) }
    if (hi < lo) { hi = lo }
    if (hi > len(a)) { hi = len(a) }
    i64 i = lo
    while (i < hi) { push(out, a[i]); i++ }
    return out
""")
fn("strarr_prefix_filter", "dyn str[] strarr_prefix_filter(dyn str[] a, str prefix)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { if (str_starts_with(a[i], prefix) == 1) { push(out, a[i]) } i++ }
    return out
""")
fn("strarr_len_ge_filter", "dyn str[] strarr_len_ge_filter(dyn str[] a, i64 minlen)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { if (len(a[i]) >= minlen) { push(out, a[i]) } i++ }
    return out
""")
fn("strarr_upper_all", "dyn str[] strarr_upper_all(dyn str[] a)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) {
        str s = a[i]
        str r = ""
        i64 j = 0
        while (j < len(s)) {
            i32 c = s[j]
            if (c >= 97 && c <= 122) { r = r + chr(c - 32) } else { r = r + chr(c) }
            j++
        }
        push(out, r)
        i++
    }
    return out
""")
fn("strarr_lower_all", "dyn str[] strarr_lower_all(dyn str[] a)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) {
        str s = a[i]
        str r = ""
        i64 j = 0
        while (j < len(s)) {
            i32 c = s[j]
            if (c >= 65 && c <= 90) { r = r + chr(c + 32) } else { r = r + chr(c) }
            j++
        }
        push(out, r)
        i++
    }
    return out
""")
fn("strarr_trim_all", "dyn str[] strarr_trim_all(dyn str[] a)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { push(out, str_trim_ws(a[i])); i++ }
    return out
""")
fn("strarr_sort_desc_copy", "dyn str[] strarr_sort_desc_copy(dyn str[] a)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    i64 n = len(out)
    i = 0
    while (i < n) {
        i64 j = 0
        while (j + 1 < n - i) {
            if (str_cmp(out[j], out[j + 1]) < 0) { str t = out[j]; out[j] = out[j + 1]; out[j + 1] = t }
            j++
        }
        i++
    }
    return out
""")
fn("strarr_first_with_prefix", "str strarr_first_with_prefix(dyn str[] a, str prefix)", """
    i64 i = 0
    while (i < len(a)) { if (str_starts_with(a[i], prefix) == 1) { return a[i] } i++ }
    return ""
""")
fn("strarr_count_with_prefix", "i64 strarr_count_with_prefix(dyn str[] a, str prefix)", """
    i64 n = 0
    i64 i = 0
    while (i < len(a)) { if (str_starts_with(a[i], prefix) == 1) { n++ } i++ }
    return n
""")
fn("strarr_remove_value", "dyn str[] strarr_remove_value(dyn str[] a, str v)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) { if (str_cmp(a[i], v) != 0) { push(out, a[i]) } i++ }
    return out
""")
fn("strarr_insert_at", "dyn str[] strarr_insert_at(dyn str[] a, i64 idx, str v)", """
    dyn str[] out
    if (idx < 0) { idx = 0 }
    if (idx > len(a)) { idx = len(a) }
    i64 i = 0
    while (i < len(a)) {
        if (i == idx) { push(out, v) }
        push(out, a[i])
        i++
    }
    if (idx == len(a)) { push(out, v) }
    return out
""")
fn("strarr_replace_at", "dyn str[] strarr_replace_at(dyn str[] a, i64 idx, str v)", """
    dyn str[] out
    i64 i = 0
    while (i < len(a)) {
        if (i == idx) { push(out, v) } else { push(out, a[i]) }
        i++
    }
    return out
""")
fn("strarr_word_lengths", "dyn i64[] strarr_word_lengths(dyn str[] a)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, len(a[i])); i++ }
    return out
""")
fn("strarr_total_chars", "i64 strarr_total_chars(dyn str[] a)", """
    i64 s = 0
    i64 i = 0
    while (i < len(a)) { s += len(a[i]); i++ }
    return s
""")
fn("strarr_is_sorted_lex", "i32 strarr_is_sorted_lex(dyn str[] a)", """
    i64 i = 1
    while (i < len(a)) { if (str_cmp(a[i - 1], a[i]) > 0) { return 0 } i++ }
    return 1
""")
fn("strarr_max_lex", "str strarr_max_lex(dyn str[] a)", """
    if (len(a) == 0) { return "" }
    str best = a[0]
    i64 i = 1
    while (i < len(a)) { if (str_cmp(a[i], best) > 0) { best = a[i] } i++ }
    return best
""")
fn("strarr_min_lex", "str strarr_min_lex(dyn str[] a)", """
    if (len(a) == 0) { return "" }
    str best = a[0]
    i64 i = 1
    while (i < len(a)) { if (str_cmp(a[i], best) < 0) { best = a[i] } i++ }
    return best
""")

# ============================ МАТРИЦЫ (плоские dyn i64[]) ============================
fn("mat_transpose_i64", "dyn i64[] mat_transpose_i64(dyn i64[] a, i64 r, i64 c)", """
    dyn i64[] out
    i64 i = 0
    while (i < r) {
        i64 j = 0
        while (j < c) { push(out, a[j * r + i]); j++ }
        i++
    }
    return out
""")
fn("mat_add_i64", "dyn i64[] mat_add_i64(dyn i64[] a, dyn i64[] b)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a) && i < len(b)) { push(out, a[i] + b[i]); i++ }
    return out
""")
fn("mat_sub_i64", "dyn i64[] mat_sub_i64(dyn i64[] a, dyn i64[] b)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a) && i < len(b)) { push(out, a[i] - b[i]); i++ }
    return out
""")
fn("mat_scale_i64", "dyn i64[] mat_scale_i64(dyn i64[] a, i64 k)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i] * k); i++ }
    return out
""")
fn("mat_mul_vec_i64", "dyn i64[] mat_mul_vec_i64(dyn i64[] a, i64 r, i64 c, dyn i64[] v)", """
    dyn i64[] out
    i64 i = 0
    while (i < r) {
        i64 s = 0
        i64 j = 0
        while (j < c) { s += a[i * c + j] * v[j]; j++ }
        push(out, s)
        i++
    }
    return out
""")
fn("mat_row_sum_i64", "i64 mat_row_sum_i64(dyn i64[] a, i64 r, i64 c, i64 row)", """
    if (row < 0 || row >= r) { return 0 }
    i64 s = 0
    i64 j = 0
    while (j < c) { s += a[row * c + j]; j++ }
    return s
""")
fn("mat_col_sum_i64", "i64 mat_col_sum_i64(dyn i64[] a, i64 r, i64 c, i64 col)", """
    if (col < 0 || col >= c) { return 0 }
    i64 s = 0
    i64 i = 0
    while (i < r) { s += a[i * c + col]; i++ }
    return s
""")
fn("mat_diag_sum_i64", "i64 mat_diag_sum_i64(dyn i64[] a, i64 n)", """
    i64 s = 0
    i64 i = 0
    while (i < n) { s += a[i * n + i]; i++ }
    return s
""")
fn("mat_trace_i64", "i64 mat_trace_i64(dyn i64[] a, i64 n)", """
    return mat_diag_sum_i64(a, n)
""")
fn("mat_is_symmetric_i64", "i32 mat_is_symmetric_i64(dyn i64[] a, i64 n)", """
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) { if (a[i * n + j] != a[j * n + i]) { return 0 } j++ }
        i++
    }
    return 1
""")
fn("mat_identity_i64", "dyn i64[] mat_identity_i64(i64 n)", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { if (i == j) { push(out, 1) } else { push(out, 0) } j++ }
        i++
    }
    return out
""")
fn("mat_zero_i64", "dyn i64[] mat_zero_i64(i64 r, i64 c)", """
    dyn i64[] out
    i64 i = 0
    while (i < r * c) { push(out, 0); i++ }
    return out
""")
fn("mat_rotate_cw_i64", "dyn i64[] mat_rotate_cw_i64(dyn i64[] a, i64 n)", """
    dyn i64[] out
    i64 i = 0
    while (i < n * n) { push(out, 0); i++ }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { out[j * n + (n - 1 - i)] = a[i * n + j]; j++ }
        i++
    }
    return out
""")
fn("mat_flip_h_i64", "dyn i64[] mat_flip_h_i64(dyn i64[] a, i64 r, i64 c)", """
    dyn i64[] out
    i64 i = 0
    while (i < r) {
        i64 j = 0
        while (j < c) { push(out, a[i * c + (c - 1 - j)]); j++ }
        i++
    }
    return out
""")
fn("mat_flip_v_i64", "dyn i64[] mat_flip_v_i64(dyn i64[] a, i64 r, i64 c)", """
    dyn i64[] out
    i64 i = r - 1
    while (i >= 0) {
        i64 j = 0
        while (j < c) { push(out, a[i * c + j]); j++ }
        i--
    }
    return out
""")
fn("mat_spiral_order_i64", "dyn i64[] mat_spiral_order_i64(dyn i64[] a, i64 r, i64 c)", """
    dyn i64[] out
    i64 top = 0
    i64 bottom = r - 1
    i64 left = 0
    i64 right = c - 1
    while (top <= bottom && left <= right) {
        i64 j = left
        while (j <= right) { push(out, a[top * c + j]); j++ }
        top++
        i64 i = top
        while (i <= bottom) { push(out, a[i * c + right]); i++ }
        right--
        if (top <= bottom) {
            j = right
            while (j >= left) { push(out, a[bottom * c + j]); j-- }
            bottom--
        }
        if (left <= right) {
            i = bottom
            while (i >= top) { push(out, a[i * c + left]); i-- }
            left++
        }
    }
    return out
""")
fn("mat_mul_i64", "dyn i64[] mat_mul_i64(dyn i64[] a, dyn i64[] b, i64 n)", """
    dyn i64[] out
    i64 t = 0
    while (t < n * n) { push(out, 0); t++ }
    i64 i = 0
    while (i < n) {
        i64 k = 0
        while (k < n) {
            i64 j = 0
            while (j < n) { out[i * n + j] += a[i * n + k] * b[k * n + j]; j++ }
            k++
        }
        i++
    }
    return out
""")
fn("mat_det2_i64", "i64 mat_det2_i64(dyn i64[] a)", """
    if (len(a) < 4) { return 0 }
    return a[0] * a[3] - a[1] * a[2]
""")
fn("mat_det3_i64", "i64 mat_det3_i64(dyn i64[] a)", """
    if (len(a) < 9) { return 0 }
    i64 d = a[0] * (a[4] * a[8] - a[5] * a[7])
    d -= a[1] * (a[3] * a[8] - a[5] * a[6])
    d += a[2] * (a[3] * a[7] - a[4] * a[6])
    return d
""")
fn("mat_upper_triangular_sum_i64", "i64 mat_upper_triangular_sum_i64(dyn i64[] a, i64 n)", """
    i64 s = 0
    i64 i = 0
    while (i < n) {
        i64 j = i
        while (j < n) { s += a[i * n + j]; j++ }
        i++
    }
    return s
""")
fn("mat_lower_triangular_sum_i64", "i64 mat_lower_triangular_sum_i64(dyn i64[] a, i64 n)", """
    i64 s = 0
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j <= i) { s += a[i * n + j]; j++ }
        i++
    }
    return s
""")

# ============================ ГРАФЫ (матрица смежности, плоская) ============================
fn("graph_bfs_distances_i64", "dyn i64[] graph_bfs_distances_i64(dyn i64[] adj, i64 n, i64 src)", """
    dyn i64[] dist
    i64 i = 0
    while (i < n) { push(dist, -1); i++ }
    if (src < 0 || src >= n) { return dist }
    dyn i64[] q
    push(q, src)
    dist[src] = 0
    i64 head = 0
    while (head < len(q)) {
        i64 v = q[head]
        head++
        i64 j = 0
        while (j < n) {
            if (adj[v * n + j] != 0 && dist[j] < 0) { dist[j] = dist[v] + 1; push(q, j) }
            j++
        }
    }
    return dist
""")
fn("graph_bfs_order_i64", "dyn i64[] graph_bfs_order_i64(dyn i64[] adj, i64 n, i64 start)", """
    dyn i64[] out
    dyn i64[] vis
    i64 i = 0
    while (i < n) { push(vis, 0); i++ }
    if (start < 0 || start >= n) { return out }
    dyn i64[] q
    push(q, start)
    vis[start] = 1
    i64 head = 0
    while (head < len(q)) {
        i64 v = q[head]
        head++
        push(out, v)
        i64 j = 0
        while (j < n) {
            if (adj[v * n + j] != 0 && vis[j] == 0) { vis[j] = 1; push(q, j) }
            j++
        }
    }
    return out
""")
fn("graph_dfs_order_i64", "dyn i64[] graph_dfs_order_i64(dyn i64[] adj, i64 n, i64 start)", """
    dyn i64[] out
    dyn i64[] vis
    dyn i64[] st
    i64 i = 0
    while (i < n) { push(vis, 0); push(st, 0); i++ }
    if (start < 0 || start >= n) { return out }
    i64 sp = 0
    st[sp] = start
    sp++
    vis[start] = 1
    while (sp > 0) {
        sp--
        i64 v = st[sp]
        push(out, v)
        i64 j = n - 1
        while (j >= 0) {
            if (adj[v * n + j] != 0 && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
            j--
        }
    }
    return out
""")
fn("graph_shortest_path_len_i64", "i64 graph_shortest_path_len_i64(dyn i64[] adj, i64 n, i64 src, i64 dst)", """
    dyn i64[] d = graph_bfs_distances_i64(adj, n, src)
    if (dst < 0 || dst >= n) { return -1 }
    return d[dst]
""")
fn("graph_count_components_i64", "i64 graph_count_components_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] vis
    dyn i64[] st
    i64 i = 0
    while (i < n) { push(vis, 0); push(st, 0); i++ }
    i64 comp = 0
    i64 s = 0
    while (s < n) {
        if (vis[s] == 0) {
            comp++
            i64 sp = 0
            st[sp] = s
            sp++
            vis[s] = 1
            while (sp > 0) {
                sp--
                i64 v = st[sp]
                i64 j = 0
                while (j < n) {
                    if (adj[v * n + j] != 0 && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
                    j++
                }
            }
        }
        s++
    }
    return comp
""")
fn("graph_is_connected_i64", "i32 graph_is_connected_i64(dyn i64[] adj, i64 n)", """
    if (n <= 0) { return 0 }
    if (graph_count_components_i64(adj, n) == 1) { return 1 }
    return 0
""")
fn("graph_edge_count_i64", "i64 graph_edge_count_i64(dyn i64[] adj, i64 n)", """
    i64 cnt = 0
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) { if (adj[i * n + j] != 0) { cnt++ } j++ }
        i++
    }
    return cnt
""")
fn("graph_out_degrees_i64", "dyn i64[] graph_out_degrees_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 s = 0
        i64 j = 0
        while (j < n) { if (adj[i * n + j] != 0) { s++ } j++ }
        push(out, s)
        i++
    }
    return out
""")
fn("graph_in_degrees_i64", "dyn i64[] graph_in_degrees_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] out
    i64 j = 0
    while (j < n) {
        i64 s = 0
        i64 i = 0
        while (i < n) { if (adj[i * n + j] != 0) { s++ } i++ }
        push(out, s)
        j++
    }
    return out
""")
fn("graph_topo_order_i64", "dyn i64[] graph_topo_order_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] indeg
    dyn i64[] q
    dyn i64[] out
    i64 i = 0
    while (i < n) { push(indeg, 0); i++ }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { if (adj[i * n + j] != 0) { indeg[j]++ } j++ }
        i++
    }
    i = 0
    while (i < n) { if (indeg[i] == 0) { push(q, i) } i++ }
    i64 head = 0
    while (head < len(q)) {
        i64 v = q[head]
        head++
        push(out, v)
        i64 j = 0
        while (j < n) {
            if (adj[v * n + j] != 0) {
                indeg[j]--
                if (indeg[j] == 0) { push(q, j) }
            }
            j++
        }
    }
    return out
""")
fn("graph_has_cycle_directed_i64", "i32 graph_has_cycle_directed_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] t = graph_topo_order_i64(adj, n)
    if (len(t) < n) { return 1 }
    return 0
""")
fn("graph_is_bipartite_i64", "i32 graph_is_bipartite_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] color
    i64 i = 0
    while (i < n) { push(color, -1); i++ }
    dyn i64[] q
    i64 s = 0
    while (s < n) {
        if (color[s] < 0) {
            color[s] = 0
            i64 qh = len(q)
            push(q, s)
            i64 head = qh
            while (head < len(q)) {
                i64 v = q[head]
                head++
                i64 j = 0
                while (j < n) {
                    if (adj[v * n + j] != 0) {
                        if (color[j] < 0) { color[j] = 1 - color[v]; push(q, j) }
                        elif (color[j] == color[v]) { return 0 }
                    }
                    j++
                }
            }
        }
        s++
    }
    return 1
""")
fn("graph_diameter_i64", "i64 graph_diameter_i64(dyn i64[] adj, i64 n)", """
    if (n <= 0) { return -1 }
    i64 best = 0
    i64 s = 0
    while (s < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, s)
        i64 t = 0
        while (t < n) {
            if (d[t] < 0) { return -1 }
            if (d[t] > best) { best = d[t] }
            t++
        }
        s++
    }
    return best
""")
fn("graph_reachable_pairs_i64", "i64 graph_reachable_pairs_i64(dyn i64[] adj, i64 n)", """
    i64 total = 0
    i64 s = 0
    while (s < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, s)
        i64 t = 0
        while (t < n) { if (t != s && d[t] >= 0) { total++ } t++ }
        s++
    }
    return total
""")
fn("graph_is_tree_i64", "i32 graph_is_tree_i64(dyn i64[] adj, i64 n)", """
    if (n <= 0) { return 0 }
    if (graph_is_connected_i64(adj, n) == 0) { return 0 }
    if (graph_edge_count_i64(adj, n) == n - 1) { return 1 }
    return 0
""")
fn("graph_has_cycle_undirected_i64", "i32 graph_has_cycle_undirected_i64(dyn i64[] adj, i64 n)", """
    if (n <= 0) { return 0 }
    i64 comp = graph_count_components_i64(adj, n)
    i64 edges = graph_edge_count_i64(adj, n)
    if (edges > n - comp) { return 1 }
    return 0
""")

# ============================ ВЗВЕШЕННЫЕ ГРАФЫ ============================
fn("graph_dijkstra_distances_i64", "dyn i64[] graph_dijkstra_distances_i64(dyn i64[] wmat, i64 n, i64 src)", """
    dyn i64[] dist
    dyn i64[] used
    i64 i = 0
    while (i < n) { push(dist, -1); push(used, 0); i++ }
    if (src < 0 || src >= n) { return dist }
    dist[src] = 0
    i64 iter = 0
    while (iter < n) {
        i64 u = -1
        i64 best = 0
        i64 k = 0
        while (k < n) {
            if (used[k] == 0 && dist[k] >= 0 && (u < 0 || dist[k] < best)) { u = k; best = dist[k] }
            k++
        }
        if (u < 0) { break }
        used[u] = 1
        i64 v = 0
        while (v < n) {
            i64 w = wmat[u * n + v]
            if (w > 0) {
                i64 nd = dist[u] + w
                if (dist[v] < 0 || nd < dist[v]) { dist[v] = nd }
            }
            v++
        }
        iter++
    }
    return dist
""")
fn("graph_dijkstra_path_i64", "dyn i64[] graph_dijkstra_path_i64(dyn i64[] wmat, i64 n, i64 src, i64 dst)", """
    dyn i64[] out
    dyn i64[] dist
    dyn i64[] used
    dyn i64[] parent
    i64 i = 0
    while (i < n) { push(dist, -1); push(used, 0); push(parent, -1); i++ }
    if (src < 0 || src >= n || dst < 0 || dst >= n) { return out }
    dist[src] = 0
    i64 iter = 0
    while (iter < n) {
        i64 u = -1
        i64 best = 0
        i64 k = 0
        while (k < n) {
            if (used[k] == 0 && dist[k] >= 0 && (u < 0 || dist[k] < best)) { u = k; best = dist[k] }
            k++
        }
        if (u < 0) { break }
        used[u] = 1
        i64 v = 0
        while (v < n) {
            i64 w = wmat[u * n + v]
            if (w > 0) {
                i64 nd = dist[u] + w
                if (dist[v] < 0 || nd < dist[v]) { dist[v] = nd; parent[v] = u }
            }
            v++
        }
        iter++
    }
    if (dist[dst] < 0) { return out }
    dyn i64[] rev
    i64 cur = dst
    while (cur >= 0) {
        push(rev, cur)
        if (cur == src) { break }
        cur = parent[cur]
    }
    i64 j = len(rev) - 1
    while (j >= 0) { push(out, rev[j]); j-- }
    return out
""")
fn("graph_bellman_ford_i64", "dyn i64[] graph_bellman_ford_i64(dyn i64[] wmat, i64 n, i64 src)", """
    dyn i64[] dist
    i64 i = 0
    while (i < n) { push(dist, -1); i++ }
    if (src < 0 || src >= n) { return dist }
    dist[src] = 0
    i64 iter = 0
    while (iter < n) {
        i64 u = 0
        while (u < n) {
            if (dist[u] >= 0) {
                i64 v = 0
                while (v < n) {
                    i64 w = wmat[u * n + v]
                    if (w != 0 && u != v) {
                        i64 nd = dist[u] + w
                        if (dist[v] < 0 || nd < dist[v]) { dist[v] = nd }
                    }
                    v++
                }
            }
            u++
        }
        iter++
    }
    return dist
""")
fn("graph_floyd_warshall_i64", "dyn i64[] graph_floyd_warshall_i64(dyn i64[] wmat, i64 n)", """
    dyn i64[] dist
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (i == j) { push(dist, 0) }
            elif (wmat[i * n + j] != 0) { push(dist, wmat[i * n + j]) }
            else { push(dist, -1) }
            j++
        }
        i++
    }
    i64 k = 0
    while (k < n) {
        i = 0
        while (i < n) {
            if (dist[i * n + k] >= 0) {
                i64 j = 0
                while (j < n) {
                    if (dist[k * n + j] >= 0) {
                        i64 nd = dist[i * n + k] + dist[k * n + j]
                        if (dist[i * n + j] < 0 || nd < dist[i * n + j]) { dist[i * n + j] = nd }
                    }
                    j++
                }
            }
            i++
        }
        k++
    }
    return dist
""")
fn("graph_floyd_distance_i64", "i64 graph_floyd_distance_i64(dyn i64[] wmat, i64 n, i64 src, i64 dst)", """
    if (src < 0 || src >= n || dst < 0 || dst >= n) { return -1 }
    dyn i64[] d = graph_floyd_warshall_i64(wmat, n)
    return d[src * n + dst]
""")
fn("graph_prim_parents_i64", "dyn i64[] graph_prim_parents_i64(dyn i64[] wmat, i64 n)", """
    dyn i64[] parent
    dyn i64[] best
    dyn i64[] used
    i64 i = 0
    while (i < n) { push(parent, -1); push(best, -1); push(used, 0); i++ }
    if (n <= 0) { return parent }
    best[0] = 0
    i64 iter = 0
    while (iter < n) {
        i64 u = -1
        i64 bv = 0
        i64 k = 0
        while (k < n) {
            if (used[k] == 0 && best[k] >= 0 && (u < 0 || best[k] < bv)) { u = k; bv = best[k] }
            k++
        }
        if (u < 0) { break }
        used[u] = 1
        i64 v = 0
        while (v < n) {
            i64 w = wmat[u * n + v]
            if (w > 0 && used[v] == 0 && (best[v] < 0 || w < best[v])) { best[v] = w; parent[v] = u }
            v++
        }
        iter++
    }
    return parent
""")
fn("graph_prim_mst_cost_i64", "i64 graph_prim_mst_cost_i64(dyn i64[] wmat, i64 n)", """
    if (n <= 1) { return 0 }
    dyn i64[] parent = graph_prim_parents_i64(wmat, n)
    i64 total = 0
    i64 roots = 0
    i64 i = 0
    while (i < n) {
        if (parent[i] < 0) { roots++ } else { total += wmat[parent[i] * n + i] }
        i++
    }
    if (roots != 1) { return -1 }
    return total
""")
fn("graph_kruskal_mst_cost_i64", "i64 graph_kruskal_mst_cost_i64(dyn i64[] wmat, i64 n)", """
    if (n <= 1) { return 0 }
    dyn i64[] eu
    dyn i64[] ev
    dyn i64[] ew
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            if (wmat[i * n + j] > 0) { push(eu, i); push(ev, j); push(ew, wmat[i * n + j]) }
            j++
        }
        i++
    }
    i64 m = len(ew)
    i64 a = 0
    while (a < m) {
        i64 b = a + 1
        while (b < m) {
            if (ew[b] < ew[a]) {
                i64 tw = ew[a]; ew[a] = ew[b]; ew[b] = tw
                i64 tu = eu[a]; eu[a] = eu[b]; eu[b] = tu
                i64 tv = ev[a]; ev[a] = ev[b]; ev[b] = tv
            }
            b++
        }
        a++
    }
    dyn i64[] dsu
    i = 0
    while (i < n) { push(dsu, i); i++ }
    i64 total = 0
    i64 taken = 0
    i64 e = 0
    while (e < m) {
        i64 ru = eu[e]
        while (dsu[ru] != ru) { dsu[ru] = dsu[dsu[ru]]; ru = dsu[ru] }
        i64 rv = ev[e]
        while (dsu[rv] != rv) { dsu[rv] = dsu[dsu[rv]]; rv = dsu[rv] }
        if (ru != rv) { dsu[ru] = rv; total += ew[e]; taken++ }
        e++
    }
    if (taken != n - 1) { return -1 }
    return total
""")
fn("graph_weighted_edge_sum_i64", "i64 graph_weighted_edge_sum_i64(dyn i64[] wmat, i64 n)", """
    i64 total = 0
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) { total += wmat[i * n + j]; j++ }
        i++
    }
    return total
""")
fn("graph_min_edge_weight_i64", "i64 graph_min_edge_weight_i64(dyn i64[] wmat, i64 n)", """
    i64 best = -1
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 w = wmat[i * n + j]
            if (w > 0 && (best < 0 || w < best)) { best = w }
            j++
        }
        i++
    }
    return best
""")
fn("graph_max_edge_weight_i64", "i64 graph_max_edge_weight_i64(dyn i64[] wmat, i64 n)", """
    i64 best = -1
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 w = wmat[i * n + j]
            if (w > best) { best = w }
            j++
        }
        i++
    }
    return best
""")
fn("graph_is_strongly_connected_i64", "i32 graph_is_strongly_connected_i64(dyn i64[] adj, i64 n)", """
    if (n <= 0) { return 0 }
    i64 s = 0
    while (s < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, s)
        i64 t = 0
        while (t < n) { if (d[t] < 0) { return 0 } t++ }
        s++
    }
    return 1
""")
fn("graph_transitive_closure_i64", "dyn i64[] graph_transitive_closure_i64(dyn i64[] adj, i64 n)", """
    dyn i64[] out
    i64 i = 0
    while (i < n * n) { push(out, 0); i++ }
    i64 s = 0
    while (s < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, s)
        i64 t = 0
        while (t < n) {
            if (t != s && d[t] >= 0) { out[s * n + t] = 1 }
            t++
        }
        s++
    }
    return out
""")
fn("graph_shortest_path_count_i64", "i64 graph_shortest_path_count_i64(dyn i64[] adj, i64 n, i64 src, i64 dst)", """
    dyn i64[] dist
    dyn i64[] cnt
    i64 i = 0
    while (i < n) { push(dist, -1); push(cnt, 0); i++ }
    if (src < 0 || src >= n || dst < 0 || dst >= n) { return 0 }
    dyn i64[] q
    push(q, src)
    dist[src] = 0
    cnt[src] = 1
    i64 head = 0
    while (head < len(q)) {
        i64 u = q[head]
        head++
        i64 v = 0
        while (v < n) {
            if (adj[u * n + v] != 0) {
                if (dist[v] < 0) { dist[v] = dist[u] + 1; cnt[v] = cnt[u]; push(q, v) }
                elif (dist[v] == dist[u] + 1) { cnt[v] += cnt[u] }
            }
            v++
        }
    }
    return cnt[dst]
""")
fn("graph_multi_bfs_distances_i64", "dyn i64[] graph_multi_bfs_distances_i64(dyn i64[] adj, i64 n, dyn i64[] sources)", """
    dyn i64[] dist
    i64 i = 0
    while (i < n) { push(dist, -1); i++ }
    dyn i64[] q
    i = 0
    while (i < len(sources)) {
        i64 s = sources[i]
        if (s >= 0 && s < n && dist[s] < 0) { dist[s] = 0; push(q, s) }
        i++
    }
    i64 head = 0
    while (head < len(q)) {
        i64 u = q[head]
        head++
        i64 v = 0
        while (v < n) {
            if (adj[u * n + v] != 0 && dist[v] < 0) { dist[v] = dist[u] + 1; push(q, v) }
            v++
        }
    }
    return dist
""")
fn("graph_longest_path_dag_i64", "i64 graph_longest_path_dag_i64(dyn i64[] wmat, i64 n, i64 src)", """
    dyn i64[] indeg
    dyn i64[] dist
    i64 i = 0
    while (i < n) { push(indeg, 0); push(dist, -1); i++ }
    if (src < 0 || src >= n) { return -1 }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { if (wmat[i * n + j] != 0) { indeg[j]++ } j++ }
        i++
    }
    dyn i64[] q
    i = 0
    while (i < n) { if (indeg[i] == 0) { push(q, i) } i++ }
    dist[src] = 0
    i64 head = 0
    while (head < len(q)) {
        i64 u = q[head]
        head++
        i64 v = 0
        while (v < n) {
            i64 w = wmat[u * n + v]
            if (w != 0) {
                indeg[v]--
                if (dist[u] >= 0) {
                    i64 nd = dist[u] + w
                    if (nd > dist[v]) { dist[v] = nd }
                }
                if (indeg[v] == 0) { push(q, v) }
            }
            v++
        }
    }
    i64 best = 0
    i = 0
    while (i < n) { if (dist[i] > best) { best = dist[i] } i++ }
    return best
""")

# ============================ DP / ЖАДНЫЕ ============================
fn("coin_change_min_coins_i64", "i64 coin_change_min_coins_i64(dyn i64[] coins, i64 amount)", """
    if (amount < 0) { return -1 }
    dyn i64[] dp
    i64 i = 0
    while (i <= amount) { push(dp, -1); i++ }
    dp[0] = 0
    i64 a = 1
    while (a <= amount) {
        i64 c = 0
        while (c < len(coins)) {
            if (coins[c] > 0 && coins[c] <= a && dp[a - coins[c]] >= 0) {
                i64 cand = dp[a - coins[c]] + 1
                if (dp[a] < 0 || cand < dp[a]) { dp[a] = cand }
            }
            c++
        }
        a++
    }
    return dp[amount]
""")
fn("coin_change_ways_i64", "i64 coin_change_ways_i64(dyn i64[] coins, i64 amount)", """
    if (amount < 0) { return 0 }
    dyn i64[] dp
    i64 i = 0
    while (i <= amount) { push(dp, 0); i++ }
    dp[0] = 1
    i64 c = 0
    while (c < len(coins)) {
        if (coins[c] > 0) {
            i64 a = coins[c]
            while (a <= amount) { dp[a] += dp[a - coins[c]]; a++ }
        }
        c++
    }
    return dp[amount]
""")
fn("knapsack_01_value_i64", "i64 knapsack_01_value_i64(dyn i64[] weights, dyn i64[] values, i64 cap)", """
    if (cap < 0) { return 0 }
    dyn i64[] dp
    i64 i = 0
    while (i <= cap) { push(dp, 0); i++ }
    i = 0
    while (i < len(weights) && i < len(values)) {
        i64 w = cap
        while (w >= weights[i]) {
            i64 cand = dp[w - weights[i]] + values[i]
            if (cand > dp[w]) { dp[w] = cand }
            w--
        }
        i++
    }
    return dp[cap]
""")
fn("knapsack_01_items_i64", "dyn i64[] knapsack_01_items_i64(dyn i64[] weights, dyn i64[] values, i64 cap)", """
    dyn i64[] out
    dyn i64[] rev
    if (cap < 0) { return out }
    i64 n = len(weights)
    if (len(values) < n) { n = len(values) }
    i64 cols = cap + 1
    dyn i64[] dp
    i64 i = 0
    while (i < (n + 1) * cols) { push(dp, 0); i++ }
    i = 1
    while (i <= n) {
        i64 w = 0
        while (w <= cap) {
            i64 best = dp[(i - 1) * cols + w]
            if (weights[i - 1] <= w) {
                i64 cand = dp[(i - 1) * cols + (w - weights[i - 1])] + values[i - 1]
                if (cand > best) { best = cand }
            }
            dp[i * cols + w] = best
            w++
        }
        i++
    }
    i64 w = cap
    i = n
    while (i > 0) {
        if (dp[i * cols + w] != dp[(i - 1) * cols + w]) { push(rev, i - 1); w -= weights[i - 1] }
        i--
    }
    i64 j = len(rev) - 1
    while (j >= 0) { push(out, rev[j]); j-- }
    return out
""")
fn("stock_best_profit_1_i64", "i64 stock_best_profit_1_i64(dyn i64[] prices)", """
    if (len(prices) == 0) { return 0 }
    i64 mn = prices[0]
    i64 best = 0
    i64 i = 0
    while (i < len(prices)) {
        if (prices[i] < mn) { mn = prices[i] }
        if (prices[i] - mn > best) { best = prices[i] - mn }
        i++
    }
    return best
""")
fn("stock_best_profit_2_i64", "i64 stock_best_profit_2_i64(dyn i64[] prices)", """
    if (len(prices) == 0) { return 0 }
    i64 buy1 = -prices[0]
    i64 sell1 = 0
    i64 buy2 = -prices[0]
    i64 sell2 = 0
    i64 i = 0
    while (i < len(prices)) {
        i64 p = prices[i]
        if (-p > buy1) { buy1 = -p }
        if (buy1 + p > sell1) { sell1 = buy1 + p }
        if (sell1 - p > buy2) { buy2 = sell1 - p }
        if (buy2 + p > sell2) { sell2 = buy2 + p }
        i++
    }
    return sell2
""")
fn("stock_best_profit_unlimited_i64", "i64 stock_best_profit_unlimited_i64(dyn i64[] prices)", """
    i64 total = 0
    i64 i = 1
    while (i < len(prices)) {
        if (prices[i] > prices[i - 1]) { total += prices[i] - prices[i - 1] }
        i++
    }
    return total
""")
fn("house_robber_i64", "i64 house_robber_i64(dyn i64[] a)", """
    i64 prev2 = 0
    i64 prev1 = 0
    i64 i = 0
    while (i < len(a)) {
        i64 cur = prev1
        if (prev2 + a[i] > cur) { cur = prev2 + a[i] }
        prev2 = prev1
        prev1 = cur
        i++
    }
    return prev1
""")
fn("house_robber_circular_i64", "i64 house_robber_circular_i64(dyn i64[] a)", """
    i64 n = len(a)
    if (n == 0) { return 0 }
    if (n == 1) { return a[0] }
    i64 prev2 = 0
    i64 prev1 = 0
    i64 i = 0
    while (i < n - 1) {
        i64 cur = prev1
        if (prev2 + a[i] > cur) { cur = prev2 + a[i] }
        prev2 = prev1
        prev1 = cur
        i++
    }
    i64 best = prev1
    prev2 = 0
    prev1 = 0
    i = 1
    while (i < n) {
        i64 cur = prev1
        if (prev2 + a[i] > cur) { cur = prev2 + a[i] }
        prev2 = prev1
        prev1 = cur
        i++
    }
    if (prev1 > best) { best = prev1 }
    return best
""")
fn("rod_cutting_max_value_i64", "i64 rod_cutting_max_value_i64(dyn i64[] prices)", """
    i64 n = len(prices)
    dyn i64[] dp
    i64 i = 0
    while (i <= n) { push(dp, 0); i++ }
    i64 len = 1
    while (len <= n) {
        i64 best = prices[len - 1]
        i64 cut = 1
        while (cut < len) {
            i64 cand = dp[cut] + dp[len - cut]
            if (cand > best) { best = cand }
            cut++
        }
        dp[len] = best
        len++
    }
    return dp[n]
""")
fn("min_path_sum_grid_i64", "i64 min_path_sum_grid_i64(dyn i64[] grid, i64 r, i64 c)", """
    if (r <= 0 || c <= 0) { return 0 }
    dyn i64[] dp
    i64 i = 0
    while (i < r * c) { push(dp, 0); i++ }
    i = 0
    while (i < r) {
        i64 j = 0
        while (j < c) {
            if (i == 0 && j == 0) { dp[0] = grid[0] }
            elif (i == 0) { dp[j] = dp[j - 1] + grid[j] }
            elif (j == 0) { dp[i * c] = dp[(i - 1) * c] + grid[i * c] }
            else {
                i64 m = dp[(i - 1) * c + j]
                if (dp[i * c + j - 1] < m) { m = dp[i * c + j - 1] }
                dp[i * c + j] = m + grid[i * c + j]
            }
            j++
        }
        i++
    }
    return dp[r * c - 1]
""")
fn("max_path_sum_grid_i64", "i64 max_path_sum_grid_i64(dyn i64[] grid, i64 r, i64 c)", """
    if (r <= 0 || c <= 0) { return 0 }
    dyn i64[] dp
    i64 i = 0
    while (i < r * c) { push(dp, 0); i++ }
    i = 0
    while (i < r) {
        i64 j = 0
        while (j < c) {
            if (i == 0 && j == 0) { dp[0] = grid[0] }
            elif (i == 0) { dp[j] = dp[j - 1] + grid[j] }
            elif (j == 0) { dp[i * c] = dp[(i - 1) * c] + grid[i * c] }
            else {
                i64 m = dp[(i - 1) * c + j]
                if (dp[i * c + j - 1] > m) { m = dp[i * c + j - 1] }
                dp[i * c + j] = m + grid[i * c + j]
            }
            j++
        }
        i++
    }
    return dp[r * c - 1]
""")
fn("grid_max_subrect_sum_i64", "i64 grid_max_subrect_sum_i64(dyn i64[] grid, i64 r, i64 c)", """
    if (r <= 0 || c <= 0) { return 0 }
    i64 best = grid[0]
    i64 r1 = 0
    while (r1 < r) {
        i64 r2 = r1
        while (r2 < r) {
            i64 c1 = 0
            while (c1 < c) {
                i64 s = 0
                i64 c2 = c1
                while (c2 < c) {
                    i64 rr = r1
                    while (rr <= r2) { s += grid[rr * c + c2]; rr++ }
                    if (s > best) { best = s }
                    c2++
                }
                c1++
            }
            r2++
        }
        r1++
    }
    return best
""")
fn("min_meeting_rooms_i64", "i64 min_meeting_rooms_i64(dyn i64[] starts, dyn i64[] ends)", """
    i64 n = len(starts)
    if (len(ends) < n) { n = len(ends) }
    i64 best = 0
    i64 i = 0
    while (i < n) {
        i64 t = starts[i]
        i64 cnt = 0
        i64 j = 0
        while (j < n) {
            if (starts[j] <= t && t < ends[j]) { cnt++ }
            j++
        }
        if (cnt > best) { best = cnt }
        i++
    }
    return best
""")
fn("max_nonoverlap_intervals_i64", "i64 max_nonoverlap_intervals_i64(dyn i64[] starts, dyn i64[] ends)", """
    i64 n = len(starts)
    if (len(ends) < n) { n = len(ends) }
    dyn i64[] ss
    dyn i64[] ee
    i64 i = 0
    while (i < n) { push(ss, starts[i]); push(ee, ends[i]); i++ }
    i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            if (ee[j] < ee[i]) {
                i64 te = ee[i]; ee[i] = ee[j]; ee[j] = te
                i64 ts = ss[i]; ss[i] = ss[j]; ss[j] = ts
            }
            j++
        }
        i++
    }
    i64 cnt = 0
    i64 last_end = -9223372036854775807 - 1
    i = 0
    while (i < n) {
        if (ss[i] >= last_end) { cnt++; last_end = ee[i] }
        i++
    }
    return cnt
""")
fn("interval_union_length_i64", "i64 interval_union_length_i64(dyn i64[] starts, dyn i64[] ends)", """
    i64 n = len(starts)
    if (len(ends) < n) { n = len(ends) }
    if (n == 0) { return 0 }
    dyn i64[] ss
    dyn i64[] ee
    i64 i = 0
    while (i < n) { push(ss, starts[i]); push(ee, ends[i]); i++ }
    i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            if (ss[j] < ss[i] || (ss[j] == ss[i] && ee[j] < ee[i])) {
                i64 ts = ss[i]; ss[i] = ss[j]; ss[j] = ts
                i64 te = ee[i]; ee[i] = ee[j]; ee[j] = te
            }
            j++
        }
        i++
    }
    i64 total = 0
    i64 cur_s = ss[0]
    i64 cur_e = ee[0]
    i = 1
    while (i < n) {
        if (ss[i] > cur_e) {
            if (cur_e > cur_s) { total += cur_e - cur_s }
            cur_s = ss[i]
            cur_e = ee[i]
        } elif (ee[i] > cur_e) { cur_e = ee[i] }
        i++
    }
    if (cur_e > cur_s) { total += cur_e - cur_s }
    return total
""")
fn("job_sequencing_max_profit_i64", "i64 job_sequencing_max_profit_i64(dyn i64[] deadlines, dyn i64[] profits)", """
    i64 n = len(deadlines)
    if (len(profits) < n) { n = len(profits) }
    i64 slots = 0
    i64 i = 0
    while (i < n) { if (deadlines[i] > slots) { slots = deadlines[i] } i++ }
    dyn i64[] dl
    dyn i64[] pf
    i = 0
    while (i < n) { push(dl, deadlines[i]); push(pf, profits[i]); i++ }
    i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            if (pf[j] > pf[i]) {
                i64 tp = pf[i]; pf[i] = pf[j]; pf[j] = tp
                i64 td = dl[i]; dl[i] = dl[j]; dl[j] = td
            }
            j++
        }
        i++
    }
    dyn i64[] assigned
    i = 0
    while (i <= slots) { push(assigned, 0); i++ }
    i64 total = 0
    i = 0
    while (i < n) {
        i64 slot = dl[i]
        if (slot > slots) { slot = slots }
        while (slot > 0 && assigned[slot] == 1) { slot-- }
        if (slot > 0) { assigned[slot] = 1; total += pf[i] }
        i++
    }
    return total
""")

# ============================ СТРОКОВЫЕ АЛГОРИТМЫ / ПОСЛЕДОВАТЕЛЬНОСТИ ============================
fn("lis_length_i64", "i64 lis_length_i64(dyn i64[] a)", """
    dyn i64[] dp
    i64 i = 0
    while (i < len(a)) { push(dp, 1); i++ }
    i64 best = 0
    i = 0
    while (i < len(a)) {
        i64 j = 0
        while (j < i) {
            if (a[j] < a[i] && dp[j] + 1 > dp[i]) { dp[i] = dp[j] + 1 }
            j++
        }
        if (dp[i] > best) { best = dp[i] }
        i++
    }
    return best
""")
fn("lds_length_i64", "i64 lds_length_i64(dyn i64[] a)", """
    dyn i64[] dp
    i64 i = 0
    while (i < len(a)) { push(dp, 1); i++ }
    i64 best = 0
    i = 0
    while (i < len(a)) {
        i64 j = 0
        while (j < i) {
            if (a[j] > a[i] && dp[j] + 1 > dp[i]) { dp[i] = dp[j] + 1 }
            j++
        }
        if (dp[i] > best) { best = dp[i] }
        i++
    }
    return best
""")
fn("lcs_length_str", "i64 lcs_length_str(str a, str b)", """
    i64 na = len(a)
    i64 nb = len(b)
    dyn i64[] dp
    i64 i = 0
    while (i < (na + 1) * (nb + 1)) { push(dp, 0); i++ }
    i = 1
    while (i <= na) {
        i64 j = 1
        while (j <= nb) {
            if (a[i - 1] == b[j - 1]) { dp[i * (nb + 1) + j] = dp[(i - 1) * (nb + 1) + j - 1] + 1 }
            else {
                i64 m = dp[(i - 1) * (nb + 1) + j]
                if (dp[i * (nb + 1) + j - 1] > m) { m = dp[i * (nb + 1) + j - 1] }
                dp[i * (nb + 1) + j] = m
            }
            j++
        }
        i++
    }
    return dp[na * (nb + 1) + nb]
""")
fn("lcs_str", "str lcs_str(str a, str b)", """
    i64 na = len(a)
    i64 nb = len(b)
    dyn i64[] dp
    i64 i = 0
    while (i < (na + 1) * (nb + 1)) { push(dp, 0); i++ }
    i = 1
    while (i <= na) {
        i64 j = 1
        while (j <= nb) {
            if (a[i - 1] == b[j - 1]) { dp[i * (nb + 1) + j] = dp[(i - 1) * (nb + 1) + j - 1] + 1 }
            else {
                i64 m = dp[(i - 1) * (nb + 1) + j]
                if (dp[i * (nb + 1) + j - 1] > m) { m = dp[i * (nb + 1) + j - 1] }
                dp[i * (nb + 1) + j] = m
            }
            j++
        }
        i++
    }
    dyn i32[] codes
    i = na
    i64 j = nb
    while (i > 0 && j > 0) {
        if (a[i - 1] == b[j - 1]) { push(codes, a[i - 1]); i--; j-- }
        elif (dp[(i - 1) * (nb + 1) + j] >= dp[i * (nb + 1) + j - 1]) { i-- }
        else { j-- }
    }
    str r = ""
    i64 k = len(codes) - 1
    while (k >= 0) { r = r + chr(codes[k]); k-- }
    return r
""")
fn("edit_distance_str", "i64 edit_distance_str(str a, str b)", """
    i64 na = len(a)
    i64 nb = len(b)
    dyn i64[] dp
    i64 i = 0
    while (i < (na + 1) * (nb + 1)) { push(dp, 0); i++ }
    i = 0
    while (i <= na) { dp[i * (nb + 1)] = i; i++ }
    i64 j = 0
    while (j <= nb) { dp[j] = j; j++ }
    i = 1
    while (i <= na) {
        j = 1
        while (j <= nb) {
            if (a[i - 1] == b[j - 1]) { dp[i * (nb + 1) + j] = dp[(i - 1) * (nb + 1) + j - 1] }
            else {
                i64 m = dp[(i - 1) * (nb + 1) + j]
                if (dp[i * (nb + 1) + j - 1] < m) { m = dp[i * (nb + 1) + j - 1] }
                if (dp[(i - 1) * (nb + 1) + j - 1] < m) { m = dp[(i - 1) * (nb + 1) + j - 1] }
                dp[i * (nb + 1) + j] = m + 1
            }
            j++
        }
        i++
    }
    return dp[na * (nb + 1) + nb]
""")
fn("longest_common_substring_len_str", "i64 longest_common_substring_len_str(str a, str b)", """
    i64 na = len(a)
    i64 nb = len(b)
    dyn i64[] dp
    i64 i = 0
    while (i < (na + 1) * (nb + 1)) { push(dp, 0); i++ }
    i64 best = 0
    i = 1
    while (i <= na) {
        i64 j = 1
        while (j <= nb) {
            if (a[i - 1] == b[j - 1]) {
                dp[i * (nb + 1) + j] = dp[(i - 1) * (nb + 1) + j - 1] + 1
                if (dp[i * (nb + 1) + j] > best) { best = dp[i * (nb + 1) + j] }
            }
            j++
        }
        i++
    }
    return best
""")
fn("longest_common_substring_str", "str longest_common_substring_str(str a, str b)", """
    i64 na = len(a)
    i64 nb = len(b)
    dyn i64[] dp
    i64 i = 0
    while (i < (na + 1) * (nb + 1)) { push(dp, 0); i++ }
    i64 best = 0
    i64 bei = 0
    i64 bej = 0
    i = 1
    while (i <= na) {
        i64 j = 1
        while (j <= nb) {
            if (a[i - 1] == b[j - 1]) {
                dp[i * (nb + 1) + j] = dp[(i - 1) * (nb + 1) + j - 1] + 1
                if (dp[i * (nb + 1) + j] > best) { best = dp[i * (nb + 1) + j]; bei = i; bej = j }
            }
            j++
        }
        i++
    }
    if (best == 0) { return "" }
    return str_slice(a, bei - best, bei)
""")
fn("str_is_subsequence", "i32 str_is_subsequence(str sub, str s)", """
    i64 j = 0
    i64 i = 0
    while (i < len(s) && j < len(sub)) {
        if (s[i] == sub[j]) { j++ }
        i++
    }
    if (j == len(sub)) { return 1 }
    return 0
""")
fn("str_is_anagram", "i32 str_is_anagram(str a, str b)", """
    if (len(a) != len(b)) { return 0 }
    dyn i64[] cnt
    i64 i = 0
    while (i < 256) { push(cnt, 0); i++ }
    i = 0
    while (i < len(a)) { cnt[a[i] & 255]++; cnt[b[i] & 255]--; i++ }
    i = 0
    while (i < 256) { if (cnt[i] != 0) { return 0 } i++ }
    return 1
""")
fn("str_rle_encode", "str str_rle_encode(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i64 j = i + 1
        while (j < len(s) && s[j] == s[i]) { j++ }
        r = r + chr(s[i]) + str_from_i64(j - i)
        i = j
    }
    return r
""")
fn("str_rle_decode", "str str_rle_decode(str s)", """
    str r = ""
    i64 i = 0
    while (i < len(s)) {
        i32 c = s[i]
        i++
        i64 val = 0
        while (i < len(s) && s[i] >= 48 && s[i] <= 57) { val = val * 10 + (s[i] - 48); i++ }
        if (val == 0) { val = 1 }
        i64 k = 0
        while (k < val) { r = r + chr(c); k++ }
    }
    return r
""")
fn("str_min_rotation_index", "i64 str_min_rotation_index(str s)", """
    i64 n = len(s)
    if (n == 0) { return -1 }
    i64 best = 0
    i64 i = 1
    while (i < n) {
        i64 k = 0
        i64 cmp = 0
        while (k < n) {
            i32 ca = s[(i + k) % n]
            i32 cb = s[(best + k) % n]
            if (ca != cb) {
                if (ca < cb) { cmp = -1 } else { cmp = 1 }
                break
            }
            k++
        }
        if (cmp < 0) { best = i }
        i++
    }
    return best
""")
fn("str_min_rotation", "str str_min_rotation(str s)", """
    i64 n = len(s)
    if (n == 0) { return "" }
    if (n == 1) { return s }
    i64 idx = str_min_rotation_index(s)
    return str_slice(s, idx, n) + str_slice(s, 0, idx)
""")
fn("str_is_rotation_str", "i32 str_is_rotation_str(str a, str b)", """
    if (len(a) != len(b)) { return 0 }
    if (len(a) == 0) { return 1 }
    if (str_contains(a + a, b) == 1) { return 1 }
    return 0
""")
fn("str_count_overlapping", "i64 str_count_overlapping(str s, str sub)", """
    i64 m = len(sub)
    if (m == 0) { return 0 }
    i64 c = 0
    i64 i = 0
    while (i <= len(s) - m) {
        i64 j = 0
        while (j < m && s[i + j] == sub[j]) { j++ }
        if (j == m) { c++ }
        i++
    }
    return c
""")
fn("str_longest_unique_substring_len", "i64 str_longest_unique_substring_len(str s)", """
    i64 best = 0
    i64 i = 0
    while (i < len(s)) {
        dyn i64[] seen
        i64 k = 0
        while (k < 256) { push(seen, 0); k++ }
        i64 j = i
        while (j < len(s) && seen[s[j] & 255] == 0) { seen[s[j] & 255] = 1; j++ }
        if (j - i > best) { best = j - i }
        i++
    }
    return best
""")
fn("str_count_distinct_chars", "i64 str_count_distinct_chars(str s)", """
    dyn i64[] seen
    i64 i = 0
    while (i < 256) { push(seen, 0); i++ }
    i64 c = 0
    i = 0
    while (i < len(s)) {
        if (seen[s[i] & 255] == 0) { seen[s[i] & 255] = 1; c++ }
        i++
    }
    return c
""")
fn("str_first_unique_char", "i64 str_first_unique_char(str s)", """
    dyn i64[] cnt
    i64 i = 0
    while (i < 256) { push(cnt, 0); i++ }
    i = 0
    while (i < len(s)) { cnt[s[i] & 255]++; i++ }
    i = 0
    while (i < len(s)) {
        if (cnt[s[i] & 255] == 1) { return s[i] }
        i++
    }
    return -1
""")
fn("str_is_palindrome_range", "i32 str_is_palindrome_range(str s, i64 lo, i64 hi)", """
    i64 i = lo
    i64 j = hi - 1
    while (i < j) {
        if (s[i] != s[j]) { return 0 }
        i++; j--
    }
    return 1
""")
fn("str_longest_palindromic_substring", "str str_longest_palindromic_substring(str s)", """
    i64 best_len = 0
    i64 best_lo = 0
    i64 i = 0
    while (i < len(s)) {
        i64 j = i + 1
        while (j <= len(s)) {
            if (j - i > best_len && str_is_palindrome_range(s, i, j) == 1) { best_len = j - i; best_lo = i }
            j++
        }
        i++
    }
    return str_slice(s, best_lo, best_lo + best_len)
""")
fn("str_count_palindromic_substrings", "i64 str_count_palindromic_substrings(str s)", """
    i64 c = 0
    i64 i = 0
    while (i < len(s)) {
        i64 j = i + 1
        while (j <= len(s)) {
            if (str_is_palindrome_range(s, i, j) == 1) { c++ }
            j++
        }
        i++
    }
    return c
""")
fn("str_min_palindrome_cuts", "i64 str_min_palindrome_cuts(str s)", """
    i64 n = len(s)
    if (n == 0) { return 0 }
    dyn i64[] pal
    i64 i = 0
    while (i < n * n) { push(pal, 0); i++ }
    i = 0
    while (i < n) {
        i64 j = i
        while (j < n) {
            if (str_is_palindrome_range(s, i, j + 1) == 1) { pal[i * n + j] = 1 }
            j++
        }
        i++
    }
    dyn i64[] dp
    i = 0
    while (i < n) { push(dp, i); i++ }
    i = 0
    while (i < n) {
        if (pal[0 * n + i] == 1) { dp[i] = 0 }
        else {
            i64 j = 1
            while (j <= i) {
                if (pal[j * n + i] == 1 && dp[j - 1] + 1 < dp[i]) { dp[i] = dp[j - 1] + 1 }
                j++
            }
        }
        i++
    }
    return dp[n - 1]
""")
fn("str_word_break_possible", "i32 str_word_break_possible(str s, dyn str[] words)", """
    i64 n = len(s)
    dyn i64[] dp
    i64 i = 0
    while (i <= n) { push(dp, 0); i++ }
    dp[0] = 1
    i = 1
    while (i <= n) {
        i64 j = 0
        while (j < i) {
            if (dp[j] == 1) {
                str part = str_slice(s, j, i)
                i64 w = 0
                while (w < len(words)) {
                    if (str_cmp(part, words[w]) == 0) { dp[i] = 1 }
                    w++
                }
            }
            j++
        }
        i++
    }
    return dp[n]
""")
fn("str_common_prefix_len", "i64 str_common_prefix_len(str a, str b)", """
    i64 n = len(a)
    if (len(b) < n) { n = len(b) }
    i64 i = 0
    while (i < n && a[i] == b[i]) { i++ }
    return i
""")
fn("str_common_suffix_len", "i64 str_common_suffix_len(str a, str b)", """
    i64 n = 0
    while (n < len(a) && n < len(b) && a[len(a) - 1 - n] == b[len(b) - 1 - n]) { n++ }
    return n
""")
fn("str_common_prefix_str", "str str_common_prefix_str(str a, str b)", """
    return str_slice(a, 0, str_common_prefix_len(a, b))
""")
fn("str_common_suffix_str", "str str_common_suffix_str(str a, str b)", """
    i64 n = str_common_suffix_len(a, b)
    return str_slice(a, len(a) - n, len(a))
""")

# ============================ ХЭШИ-2 ============================
fn("str_fnv1_32", "i64 str_fnv1_32(str s)", """
    i64 h = 2166136261
    i64 i = 0
    while (i < len(s)) {
        h = (h * 16777619) & 4294967295
        h ^= s[i] & 255
        i++
    }
    return h
""")
fn("str_crc32c", "i64 str_crc32c(str s)", """
    i64 crc = 4294967295
    i64 i = 0
    while (i < len(s)) {
        crc ^= s[i] & 255
        i64 j = 0
        while (j < 8) {
            if ((crc & 1) != 0) { crc = ((crc >>> 1) ^ 2197175160) & 4294967295 } else { crc = (crc >>> 1) & 4294967295 }
            j++
        }
        i++
    }
    return (crc ^ 4294967295) & 4294967295
""")
fn("str_jenkins_hash", "i64 str_jenkins_hash(str s)", """
    i64 h = 0
    i64 i = 0
    while (i < len(s)) {
        h = (h + (s[i] & 255)) & 4294967295
        h = (h + ((h << 10) & 4294967295)) & 4294967295
        h ^= h >>> 6
        i++
    }
    h = (h + ((h << 3) & 4294967295)) & 4294967295
    h ^= h >>> 11
    h = (h + ((h << 15) & 4294967295)) & 4294967295
    return h & 4294967295
""")
fn("str_elf_hash", "i64 str_elf_hash(str s)", """
    i64 h = 0
    i64 i = 0
    while (i < len(s)) {
        h = ((h << 4) + (s[i] & 255)) & 4294967295
        i64 x = h & 4026531840
        if (x != 0) { h ^= x >>> 24 }
        if (x != 0) { h &= (4294967295 ^ x) }
        i++
    }
    return h & 4294967295
""")
fn("str_bkdr_hash", "i64 str_bkdr_hash(str s)", """
    i64 h = 0
    i64 i = 0
    while (i < len(s)) { h = (h * 131 + (s[i] & 255)) & 4294967295; i++ }
    return h
""")
fn("str_ap_hash", "i64 str_ap_hash(str s)", """
    i64 h = 0
    i64 i = 0
    while (i < len(s)) {
        if ((i & 1) == 0) { h ^= ((h << 7) ^ (s[i] & 255) ^ (h >>> 3)) & 4294967295 }
        else { h ^= (4294967295 ^ (((h << 11) + (s[i] & 255)) ^ (h >>> 5))) & 4294967295 }
        i++
    }
    return h & 4294967295
""")
fn("str_js_hash", "i64 str_js_hash(str s)", """
    i64 h = 1315423911
    i64 i = 0
    while (i < len(s)) {
        h ^= ((h << 5) + (s[i] & 255) + (h >>> 2)) & 4294967295
        h &= 4294967295
        i++
    }
    return h
""")
fn("str_rs_hash", "i64 str_rs_hash(str s)", """
    i64 b = 378551
    i64 a = 63689
    i64 h = 0
    i64 i = 0
    while (i < len(s)) {
        h = (h * a + (s[i] & 255)) & 4294967295
        a = (a * b) & 4294967295
        i++
    }
    return h
""")
fn("str_fx_hash", "i64 str_fx_hash(str s)", """
    i64 h = 0
    i64 i = 0
    while (i < len(s)) {
        h = (((h << 5) | (h >>> 59)) ^ (s[i] & 255)) * 668265261
        i++
    }
    return h
""")
fn("str_fnv64_rotate_hash", "i64 str_fnv64_rotate_hash(str s)", """
    i64 h = -3750763034362895579
    i64 i = 0
    while (i < len(s)) {
        h = ((h << 5) | (h >>> 59)) ^ (s[i] & 255)
        h = h * 1099511628211
        i++
    }
    return h
""")
fn("fmix64_i64", "i64 fmix64_i64(i64 x)", """
    i64 h = x
    h ^= h >>> 33
    h = h * -49064778989728563
    h ^= h >>> 33
    h = h * -4265267296055464877
    h ^= h >>> 33
    return h
""")
fn("wang_hash_i64", "i64 wang_hash_i64(i64 x)", """
    i64 h = x
    h = (h ^ 61) ^ (h >>> 16)
    h = h + (h << 3)
    h = h ^ (h >>> 4)
    h = h * 668265261
    h = h ^ (h >>> 15)
    return h
""")
fn("knuth_hash_32_i64", "i64 knuth_hash_32_i64(i64 x)", """
    return (x * 2654435761) & 4294967295
""")
fn("hash_combine_i64", "i64 hash_combine_i64(i64 a, i64 b)", """
    i64 h = a ^ (b + -7046029254386353131 + (a << 6) + (a >>> 2))
    return h
""")
fn("i64arr_djb2_hash", "i64 i64arr_djb2_hash(dyn i64[] a)", """
    i64 h = 5381
    i64 i = 0
    while (i < len(a)) { h = h * 33 + a[i]; i++ }
    return h
""")
fn("i64arr_crc32_hash", "i64 i64arr_crc32_hash(dyn i64[] a)", """
    i64 crc = 4294967295
    i64 i = 0
    while (i < len(a)) {
        crc ^= a[i] & 255
        i64 j = 0
        while (j < 8) {
            if ((crc & 1) != 0) { crc = ((crc >>> 1) ^ 3988292384) & 4294967295 } else { crc = (crc >>> 1) & 4294967295 }
            j++
        }
        i++
    }
    return (crc ^ 4294967295) & 4294967295
""")
fn("i64arr_fnv1a64_hash", "i64 i64arr_fnv1a64_hash(dyn i64[] a)", """
    i64 h = -3750763034362895579
    i64 i = 0
    while (i < len(a)) {
        i64 rest = a[i]
        i64 b = 0
        while (b < 8) {
            h ^= rest & 255
            h = h * 1099511628211
            rest = rest >>> 8
            b++
        }
        i++
    }
    return h
""")

# ============================ ДАТЫ / ВРЕМЯ-2 ============================
fn("hms_to_seconds_i64", "i64 hms_to_seconds_i64(i64 h, i64 m, i64 s)", """
    return h * 3600 + m * 60 + s
""")
fn("seconds_to_hms_i64", "dyn i64[] seconds_to_hms_i64(i64 sec)", """
    dyn i64[] out
    i64 t = sec % 86400
    if (t < 0) { t += 86400 }
    push(out, t / 3600)
    push(out, (t % 3600) / 60)
    push(out, t % 60)
    return out
""")
fn("time_add_seconds_str", "str time_add_seconds_str(str s, i64 delta)", """
    dyn i64[] p = str_parse_time_hms(s)
    if (len(p) < 3) { return s }
    dyn i64[] q = seconds_to_hms_i64(hms_to_seconds_i64(p[0], p[1], p[2]) + delta)
    return format_int_pad(q[0], 2) + ":" + format_int_pad(q[1], 2) + ":" + format_int_pad(q[2], 2)
""")
fn("time_seconds_between_str", "i64 time_seconds_between_str(str a, str b)", """
    dyn i64[] pa = str_parse_time_hms(a)
    dyn i64[] pb = str_parse_time_hms(b)
    if (len(pa) < 3 || len(pb) < 3) { return 0 }
    return hms_to_seconds_i64(pb[0], pb[1], pb[2]) - hms_to_seconds_i64(pa[0], pa[1], pa[2])
""")
fn("date_is_valid_ymd", "i32 date_is_valid_ymd(i64 y, i64 m, i64 d)", """
    if (m < 1 || m > 12) { return 0 }
    if (d < 1 || d > days_in_month(y, m)) { return 0 }
    return 1
""")
fn("date_days_between_iso", "i64 date_days_between_iso(str a, str b)", """
    dyn i64[] pa = parse_iso_date(a)
    dyn i64[] pb = parse_iso_date(b)
    if (len(pa) < 3 || len(pb) < 3) { return 0 }
    return days_from_civil(pb[0], pb[1], pb[2]) - days_from_civil(pa[0], pa[1], pa[2])
""")
fn("date_add_days_iso", "str date_add_days_iso(str s, i64 n)", """
    dyn i64[] p = parse_iso_date(s)
    if (len(p) < 3) { return s }
    dyn i64[] q = date_add_days(p[0], p[1], p[2], n)
    return format_iso_date(q[0], q[1], q[2])
""")
fn("date_add_months_ymd", "dyn i64[] date_add_months_ymd(i64 y, i64 m, i64 d, i64 months)", """
    dyn i64[] out
    i64 yy = y
    i64 mm = m
    i64 left = months
    while (left > 0) {
        mm++
        if (mm > 12) { mm = 1; yy++ }
        left--
    }
    while (left < 0) {
        mm--
        if (mm < 1) { mm = 12; yy-- }
        left++
    }
    i64 dd = d
    i64 dim = days_in_month(yy, mm)
    if (dd > dim) { dd = dim }
    push(out, yy)
    push(out, mm)
    push(out, dd)
    return out
""")
fn("date_add_months_iso", "str date_add_months_iso(str s, i64 months)", """
    dyn i64[] p = parse_iso_date(s)
    if (len(p) < 3) { return s }
    dyn i64[] q = date_add_months_ymd(p[0], p[1], p[2], months)
    return format_iso_date(q[0], q[1], q[2])
""")
fn("date_add_years_ymd", "dyn i64[] date_add_years_ymd(i64 y, i64 m, i64 d, i64 years)", """
    return date_add_months_ymd(y, m, d, years * 12)
""")
fn("date_quarter_i64", "i64 date_quarter_i64(i64 m)", """
    if (m < 1 || m > 12) { return 0 }
    return (m - 1) / 3 + 1
""")
fn("date_is_month_end_ymd", "i32 date_is_month_end_ymd(i64 y, i64 m, i64 d)", """
    if (d == days_in_month(y, m)) { return 1 }
    return 0
""")
fn("date_days_left_in_month_ymd", "i64 date_days_left_in_month_ymd(i64 y, i64 m, i64 d)", """
    return days_in_month(y, m) - d
""")
fn("date_age_years_iso", "i64 date_age_years_iso(str birth, str on)", """
    dyn i64[] pb = parse_iso_date(birth)
    dyn i64[] po = parse_iso_date(on)
    if (len(pb) < 3 || len(po) < 3) { return 0 }
    i64 age = po[0] - pb[0]
    if (po[1] < pb[1] || (po[1] == pb[1] && po[2] < pb[2])) { age-- }
    return age
""")
fn("date_weekday_name_iso", "str date_weekday_name_iso(str s)", """
    dyn i64[] p = parse_iso_date(s)
    if (len(p) < 3) { return "" }
    return weekday_name(days_from_civil(p[0], p[1], p[2]))
""")
fn("date_day_of_year_iso", "i64 date_day_of_year_iso(str s)", """
    dyn i64[] p = parse_iso_date(s)
    if (len(p) < 3) { return 0 }
    return day_of_year(p[0], p[1], p[2])
""")
fn("date_next_weekday_ymd", "dyn i64[] date_next_weekday_ymd(i64 y, i64 m, i64 d, i64 target)", """
    dyn i64[] out
    if (target < 0 || target > 6) { return out }
    i64 z = days_from_civil(y, m, d)
    i64 k = 1
    while (k <= 7) {
        if (weekday_from_days(z + k) == target) { return civil_from_days(z + k) }
        k++
    }
    return out
""")

# ============================ FLOAT-ХЕЛПЕРЫ ============================
fn("f_lerp_d", "double f_lerp_d(double a, double b, double t)", """
    return a + (b - a) * t
""")
fn("f_clamp_d", "double f_clamp_d(double x, double lo, double hi)", """
    if (x < lo) { return lo }
    if (x > hi) { return hi }
    return x
""")
fn("f_inverse_lerp_d", "double f_inverse_lerp_d(double a, double b, double x)", """
    if (b == a) { return 0.0 }
    return (x - a) / (b - a)
""")
fn("f_remap_d", "double f_remap_d(double x, double in0, double in1, double out0, double out1)", """
    return out0 + (out1 - out0) * f_inverse_lerp_d(in0, in1, x)
""")
fn("f_sign_d", "double f_sign_d(double x)", """
    if (x > 0.0) { return 1.0 }
    if (x < 0.0) { return -1.0 }
    return 0.0
""")
fn("f_abs_d", "double f_abs_d(double x)", """
    if (x < 0.0) { return -x }
    return x
""")
fn("f_min_d", "double f_min_d(double a, double b)", """
    if (a < b) { return a }
    return b
""")
fn("f_max_d", "double f_max_d(double a, double b)", """
    if (a > b) { return a }
    return b
""")
fn("f_deg_to_rad_d", "double f_deg_to_rad_d(double x)", """
    return x * math_pi() / 180.0
""")
fn("f_rad_to_deg_d", "double f_rad_to_deg_d(double x)", """
    return x * 180.0 / math_pi()
""")
fn("f_hypot2d_d", "double f_hypot2d_d(double x, double y)", """
    return sqrt(x * x + y * y)
""")
fn("f_frac_part_d", "double f_frac_part_d(double x)", """
    return x - floor(x)
""")
fn("f_is_integer_d", "i32 f_is_integer_d(double x)", """
    if (floor(x) == x) { return 1 }
    return 0
""")
fn("f_nearly_equal_d", "i32 f_nearly_equal_d(double a, double b, double eps)", """
    if (fabs(a - b) <= eps) { return 1 }
    return 0
""")
fn("f_wrap_degrees_d", "double f_wrap_degrees_d(double x)", """
    double r = f_angle_norm(f_deg_to_rad_d(x))
    double deg = f_rad_to_deg_d(r)
    if (deg >= 180.0) { deg -= 360.0 }
    return deg
""")
fn("f_shortest_angle_diff_deg_d", "double f_shortest_angle_diff_deg_d(double a, double b)", """
    return f_wrap_degrees_d(b - a)
""")
fn("f_lerp_angle_deg_d", "double f_lerp_angle_deg_d(double a, double b, double t)", """
    return a + f_shortest_angle_diff_deg_d(a, b) * t
""")
fn("f_bezier1d_d", "double f_bezier1d_d(double p0, double p1, double p2, double t)", """
    double u = 1.0 - t
    return u * u * p0 + 2.0 * u * t * p1 + t * t * p2
""")
fn("f_bezier2d_x_d", "double f_bezier2d_x_d(double p0, double p1, double p2, double t)", """
    return f_bezier1d_d(p0, p1, p2, t)
""")
fn("f_bezier2d_y_d", "double f_bezier2d_y_d(double p0, double p1, double p2, double t)", """
    return f_bezier1d_d(p0, p1, p2, t)
""")
fn("f_smootherstep_d", "double f_smootherstep_d(double x)", """
    double t = f_clamp_d(x, 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)
""")
fn("f_ease_in_quad_d", "double f_ease_in_quad_d(double t)", """
    return t * t
""")
fn("f_ease_out_quad_d", "double f_ease_out_quad_d(double t)", """
    return 1.0 - (1.0 - t) * (1.0 - t)
""")
fn("f_ease_in_out_quad_d", "double f_ease_in_out_quad_d(double t)", """
    if (t < 0.5) { return 2.0 * t * t }
    double u = -2.0 * t + 2.0
    return 1.0 - u * u / 2.0
""")
fn("f_ease_in_cubic_d", "double f_ease_in_cubic_d(double t)", """
    return t * t * t
""")
fn("f_ease_out_cubic_d", "double f_ease_out_cubic_d(double t)", """
    double u = 1.0 - t
    return 1.0 - u * u * u
""")
fn("f_ease_in_out_cubic_d", "double f_ease_in_out_cubic_d(double t)", """
    if (t < 0.5) { return 4.0 * t * t * t }
    double u = -2.0 * t + 2.0
    return 1.0 - u * u * u / 2.0
""")
fn("f_gaussian_d", "double f_gaussian_d(double x, double mu, double sigma)", """
    if (sigma <= 0.0) { return 0.0 }
    double z = (x - mu) / sigma
    return exp(-0.5 * z * z) / (sigma * sqrt(2.0 * math_pi()))
""")
fn("f_celsius_to_kelvin_d", "double f_celsius_to_kelvin_d(double c)", """
    return c + 273.15
""")
fn("f_kelvin_to_celsius_d", "double f_kelvin_to_celsius_d(double k)", """
    return k - 273.15
""")
fn("f_mph_to_kmh_d", "double f_mph_to_kmh_d(double mph)", """
    return mph * 1.609344
""")
fn("f_kmh_to_mph_d", "double f_kmh_to_mph_d(double kmh)", """
    return kmh / 1.609344
""")

# ============================ RNG-ХЕЛПЕРЫ ============================
fn("rng_float_range", "double rng_float_range(dyn i64[] box, double lo, double hi)", """
    return lo + (hi - lo) * rng_float(box)
""")
fn("rng_bool_percent", "i32 rng_bool_percent(dyn i64[] box, i64 pct)", """
    if (pct <= 0) { return 0 }
    if (pct >= 100) { return 1 }
    if (rng_int(box, 0, 99) < pct) { return 1 }
    return 0
""")
fn("rng_choice_i64", "i64 rng_choice_i64(dyn i64[] box, dyn i64[] a)", """
    if (len(a) == 0) { return 0 }
    return a[rng_int(box, 0, len(a) - 1)]
""")
fn("rng_choice_str", "str rng_choice_str(dyn i64[] box, dyn str[] a)", """
    if (len(a) == 0) { return "" }
    return a[rng_int(box, 0, len(a) - 1)]
""")
fn("rng_shuffle_i64", "dyn i64[] rng_shuffle_i64(dyn i64[] box, dyn i64[] a)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    i = len(out) - 1
    while (i > 0) {
        i64 j = rng_int(box, 0, i)
        i64 t = out[i]
        out[i] = out[j]
        out[j] = t
        i--
    }
    return out
""")
fn("rng_sample_i64", "dyn i64[] rng_sample_i64(dyn i64[] box, dyn i64[] a, i64 k)", """
    dyn i64[] out
    if (k <= 0 || len(a) == 0) { return out }
    dyn i64[] pool = rng_shuffle_i64(box, a)
    i64 take = k
    if (take > len(pool)) { take = len(pool) }
    i64 i = 0
    while (i < take) { push(out, pool[i]); i++ }
    return out
""")
fn("rng_bytes_i64", "dyn i64[] rng_bytes_i64(dyn i64[] box, i64 n)", """
    dyn i64[] out
    i64 i = 0
    while (i < n) { push(out, rng_int(box, 0, 255)); i++ }
    return out
""")
fn("rng_advance_i64", "i64 rng_advance_i64(dyn i64[] box, i64 steps)", """
    i64 i = 0
    while (i < steps && len(box) > 0) { box[0] = rng_lcg_next(box[0]); i++ }
    if (len(box) == 0) { return 0 }
    return box[0]
""")

# ============================ МАССИВЫ-3 (i64/i32) ============================
def arr_family3(T, zero):
    P = T + "arr_"
    fn(P + "lis_length", f"i64 {P}lis_length(dyn {T}[] a)", f"""
        dyn i64[] dp
        i64 i = 0
        while (i < len(a)) {{ push(dp, 1); i++ }}
        i64 best = 0
        i = 0
        while (i < len(a)) {{
            i64 j = 0
            while (j < i) {{
                if (a[j] < a[i] && dp[j] + 1 > dp[i]) {{ dp[i] = dp[j] + 1 }}
                j++
            }}
            if (dp[i] > best) {{ best = dp[i] }}
            i++
        }}
        return best
    """)
    fn(P + "count_inversions", f"i64 {P}count_inversions(dyn {T}[] a)", f"""
        i64 cnt = 0
        i64 i = 0
        while (i < len(a)) {{
            i64 j = i + 1
            while (j < len(a)) {{ if (a[i] > a[j]) {{ cnt++ }} j++ }}
            i++
        }}
        return cnt
    """)
    fn(P + "is_sorted_desc", f"i32 {P}is_sorted_desc(dyn {T}[] a)", f"""
        i64 i = 1
        while (i < len(a)) {{ if (a[i] > a[i - 1]) {{ return 0 }} i++ }}
        return 1
    """)
    fn(P + "merge_sorted_copy", f"dyn {T}[] {P}merge_sorted_copy(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 i = 0
        i64 j = 0
        while (i < len(a) && j < len(b)) {{
            if (a[i] <= b[j]) {{ push(out, a[i]); i++ }} else {{ push(out, b[j]); j++ }}
        }}
        while (i < len(a)) {{ push(out, a[i]); i++ }}
        while (j < len(b)) {{ push(out, b[j]); j++ }}
        return out
    """)
    fn(P + "intersect_sorted_copy", f"dyn {T}[] {P}intersect_sorted_copy(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 i = 0
        i64 j = 0
        while (i < len(a) && j < len(b)) {{
            if (a[i] == b[j]) {{
                if (len(out) == 0 || out[len(out) - 1] != a[i]) {{ push(out, a[i]) }}
                i++; j++
            }} elif (a[i] < b[j]) {{ i++ }} else {{ j++ }}
        }}
        return out
    """)
    fn(P + "union_sorted_copy", f"dyn {T}[] {P}union_sorted_copy(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 i = 0
        i64 j = 0
        while (i < len(a) && j < len(b)) {{
            {T} v = a[i]
            if (b[j] < a[i]) {{ v = b[j]; j++ }} elif (a[i] == b[j]) {{ i++; j++ }} else {{ i++ }}
            if (len(out) == 0 || out[len(out) - 1] != v) {{ push(out, v) }}
        }}
        while (i < len(a)) {{
            if (len(out) == 0 || out[len(out) - 1] != a[i]) {{ push(out, a[i]) }}
            i++
        }}
        while (j < len(b)) {{
            if (len(out) == 0 || out[len(out) - 1] != b[j]) {{ push(out, b[j]) }}
            j++
        }}
        return out
    """)
    fn(P + "difference_sorted_copy", f"dyn {T}[] {P}difference_sorted_copy(dyn {T}[] a, dyn {T}[] b)", f"""
        dyn {T}[] out
        i64 i = 0
        i64 j = 0
        while (i < len(a)) {{
            while (j < len(b) && b[j] < a[i]) {{ j++ }}
            if (j >= len(b) || b[j] != a[i]) {{
                if (len(out) == 0 || out[len(out) - 1] != a[i]) {{ push(out, a[i]) }}
            }}
            i++
        }}
        return out
    """)
    fn(P + "rotated_search_index", f"i64 {P}rotated_search_index(dyn {T}[] a, {T} target)", f"""
        i64 lo = 0
        i64 hi = len(a) - 1
        while (lo <= hi) {{
            i64 mid = (lo + hi) / 2
            if (a[mid] == target) {{ return mid }}
            if (a[lo] <= a[mid]) {{
                if (target >= a[lo] && target < a[mid]) {{ hi = mid - 1 }} else {{ lo = mid + 1 }}
            }} else {{
                if (target > a[mid] && target <= a[hi]) {{ lo = mid + 1 }} else {{ hi = mid - 1 }}
            }}
        }}
        return -1
    """)
    fn(P + "rotated_min_index", f"i64 {P}rotated_min_index(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return -1 }}
        i64 lo = 0
        i64 hi = len(a) - 1
        while (lo < hi) {{
            i64 mid = (lo + hi) / 2
            if (a[mid] > a[hi]) {{ lo = mid + 1 }} else {{ hi = mid }}
        }}
        return lo
    """)
    fn(P + "find_peak_index", f"i64 {P}find_peak_index(dyn {T}[] a)", f"""
        i64 n = len(a)
        if (n == 0) {{ return -1 }}
        if (n == 1) {{ return 0 }}
        if (a[0] > a[1]) {{ return 0 }}
        i64 i = 1
        while (i < n - 1) {{
            if (a[i] >= a[i - 1] && a[i] >= a[i + 1]) {{ return i }}
            i++
        }}
        return n - 1
    """)
    fn(P + "longest_bitonic_length", f"i64 {P}longest_bitonic_length(dyn {T}[] a)", f"""
        i64 n = len(a)
        if (n == 0) {{ return 0 }}
        dyn i64[] inc
        dyn i64[] dec
        i64 i = 0
        while (i < n) {{ push(inc, 1); push(dec, 1); i++ }}
        i = 0
        while (i < n) {{
            i64 j = 0
            while (j < i) {{
                if (a[j] < a[i] && inc[j] + 1 > inc[i]) {{ inc[i] = inc[j] + 1 }}
                j++
            }}
            i++
        }}
        i = n - 1
        while (i >= 0) {{
            i64 j = i + 1
            while (j < n) {{
                if (a[j] < a[i] && dec[j] + 1 > dec[i]) {{ dec[i] = dec[j] + 1 }}
                j++
            }}
            i--
        }}
        i64 best = 0
        i = 0
        while (i < n) {{
            if (inc[i] + dec[i] - 1 > best) {{ best = inc[i] + dec[i] - 1 }}
            i++
        }}
        return best
    """)
    fn(P + "count_subarrays_with_sum", f"i64 {P}count_subarrays_with_sum(dyn {T}[] a, {T} target)", f"""
        i64 cnt = 0
        i64 i = 0
        while (i < len(a)) {{
            {T} s = {zero}
            i64 j = i
            while (j < len(a)) {{
                s += a[j]
                if (s == target) {{ cnt++ }}
                j++
            }}
            i++
        }}
        return cnt
    """)
    fn(P + "smallest_missing_positive", f"{T} {P}smallest_missing_positive(dyn {T}[] a)", f"""
        dyn i64[] seen
        i64 i = 0
        while (i <= len(a) + 1) {{ push(seen, 0); i++ }}
        i = 0
        while (i < len(a)) {{
            if (a[i] >= 1 && a[i] <= len(a) + 1) {{ seen[a[i]] = 1 }}
            i++
        }}
        i = 1
        while (i <= len(a) + 1) {{
            if (seen[i] == 0) {{ return i }}
            i++
        }}
        return len(a) + 2
    """)
    fn(P + "max_abs_range", f"{T} {P}max_abs_range(dyn {T}[] a)", f"""
        if (len(a) == 0) {{ return {zero} }}
        {T} mx = a[0]
        {T} mn = a[0]
        i64 i = 1
        while (i < len(a)) {{
            if (a[i] > mx) {{ mx = a[i] }}
            if (a[i] < mn) {{ mn = a[i] }}
            i++
        }}
        return mx - mn
    """)
    fn(P + "trimmed_sum", f"{T} {P}trimmed_sum(dyn {T}[] a)", f"""
        if (len(a) < 3) {{ return {zero} }}
        {T} mx = a[0]
        {T} mn = a[0]
        i64 i = 1
        while (i < len(a)) {{
            if (a[i] > mx) {{ mx = a[i] }}
            if (a[i] < mn) {{ mn = a[i] }}
            i++
        }}
        {T} s = {zero}
        i32 skip_max = 1
        i32 skip_min = 1
        i = 0
        while (i < len(a)) {{
            if (a[i] == mx && skip_max == 1) {{ skip_max = 0 }}
            elif (a[i] == mn && skip_min == 1) {{ skip_min = 0 }}
            else {{ s += a[i] }}
            i++
        }}
        return s
    """)

arr_family3("i64", "0")
arr_family3("i32", "0")

# ============================ МАТРИЦЫ-2 ============================
fn("mat_det4_i64", "i64 mat_det4_i64(dyn i64[] a)", """
    if (len(a) < 16) { return 0 }
    i64 total = 0
    i64 jc = 0
    while (jc < 4) {
        dyn i64[] minor
        i64 i = 1
        while (i < 4) {
            i64 j = 0
            while (j < 4) {
                if (j != jc) { push(minor, a[i * 4 + j]) }
                j++
            }
            i++
        }
        i64 term = a[jc] * mat_det3_i64(minor)
        if (jc % 2 == 1) { total -= term } else { total += term }
        jc++
    }
    return total
""")
fn("mat_rotate_ccw_i64", "dyn i64[] mat_rotate_ccw_i64(dyn i64[] a, i64 n)", """
    dyn i64[] out
    i64 i = 0
    while (i < n * n) { push(out, 0); i++ }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { out[(n - 1 - j) * n + i] = a[i * n + j]; j++ }
        i++
    }
    return out
""")
fn("mat_swap_rows_copy_i64", "dyn i64[] mat_swap_rows_copy_i64(dyn i64[] a, i64 r, i64 c, i64 r1, i64 r2)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    if (r1 < 0 || r1 >= r || r2 < 0 || r2 >= r) { return out }
    i64 j = 0
    while (j < c) {
        i64 t = out[r1 * c + j]
        out[r1 * c + j] = out[r2 * c + j]
        out[r2 * c + j] = t
        j++
    }
    return out
""")
fn("mat_swap_cols_copy_i64", "dyn i64[] mat_swap_cols_copy_i64(dyn i64[] a, i64 r, i64 c, i64 c1, i64 c2)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    if (c1 < 0 || c1 >= c || c2 < 0 || c2 >= c) { return out }
    i = 0
    while (i < r) {
        i64 t = out[i * c + c1]
        out[i * c + c1] = out[i * c + c2]
        out[i * c + c2] = t
        i++
    }
    return out
""")
fn("mat_add_scalar_i64", "dyn i64[] mat_add_scalar_i64(dyn i64[] a, i64 k)", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i] + k); i++ }
    return out
""")
fn("mat_submatrix_sum_i64", "i64 mat_submatrix_sum_i64(dyn i64[] a, i64 r, i64 c, i64 r1, i64 c1, i64 r2, i64 c2)", """
    i64 s = 0
    i64 i = r1
    while (i <= r2) {
        i64 j = c1
        while (j <= c2) { s += a[i * c + j]; j++ }
        i++
    }
    return s
""")
fn("mat_row_max_i64", "i64 mat_row_max_i64(dyn i64[] a, i64 r, i64 c, i64 row)", """
    if (row < 0 || row >= r || c <= 0) { return 0 }
    i64 m = a[row * c]
    i64 j = 1
    while (j < c) { if (a[row * c + j] > m) { m = a[row * c + j] } j++ }
    return m
""")
fn("mat_col_min_i64", "i64 mat_col_min_i64(dyn i64[] a, i64 r, i64 c, i64 col)", """
    if (col < 0 || col >= c || r <= 0) { return 0 }
    i64 m = a[col]
    i64 i = 1
    while (i < r) { if (a[i * c + col] < m) { m = a[i * c + col] } i++ }
    return m
""")
fn("mat_is_diagonal_i64", "i32 mat_is_diagonal_i64(dyn i64[] a, i64 n)", """
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (i != j && a[i * n + j] != 0) { return 0 }
            j++
        }
        i++
    }
    return 1
""")
fn("mat_is_identity_i64", "i32 mat_is_identity_i64(dyn i64[] a, i64 n)", """
    if (len(a) < n * n) { return 0 }
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (i == j) {
                if (a[i * n + j] != 1) { return 0 }
            } elif (a[i * n + j] != 0) { return 0 }
            j++
        }
        i++
    }
    return 1
""")
fn("mat_count_negatives_i64", "i64 mat_count_negatives_i64(dyn i64[] a)", """
    i64 c = 0
    i64 i = 0
    while (i < len(a)) { if (a[i] < 0) { c++ } i++ }
    return c
""")
fn("mat_anti_diagonal_sum_i64", "i64 mat_anti_diagonal_sum_i64(dyn i64[] a, i64 n)", """
    i64 s = 0
    i64 i = 0
    while (i < n) { s += a[i * n + (n - 1 - i)]; i++ }
    return s
""")
fn("mat_diagonal_product_i64", "i64 mat_diagonal_product_i64(dyn i64[] a, i64 n)", """
    i64 p = 1
    i64 i = 0
    while (i < n) { p *= a[i * n + i]; i++ }
    return p
""")

# ============================ МАССИВЫ-3 (новые операции i64/i32) ============================
def _sub_tpl(tpl, P, T, **kw):
    s = tpl.replace("__P__", P).replace("__T__", T)
    for k, v in kw.items():
        s = s.replace("__" + k + "__", str(v))
    s = s.replace("__P__", P).replace("__T__", T)
    return s


def arr_family_new(T, zero):
    P = T + "arr_"

    def add(name, ret, params, tpl, **kw):
        fn(P + name, f"{ret} {P}{name}({params})", _sub_tpl(tpl, P, T, **kw))

    # --- подсчёты по сравнениям ---
    for nm, op in [("count_lt", "<"), ("count_le", "<="), ("count_ge", ">="), ("count_ne", "!=")]:
        add(nm, "i64", f"dyn {T}[] a, {T} v", """
            i64 c = 0
            i64 i = 0
            while (i < len(a)) { if (a[i] __OP__ v) { c++ } i++ }
            return c
        """, OP=op)
    add("count_between_incl", "i64", f"dyn {T}[] a, {T} lo, {T} hi", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] >= lo && a[i] <= hi) { c++ } i++ }
        return c
    """)
    add("count_between_excl", "i64", f"dyn {T}[] a, {T} lo, {T} hi", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] > lo && a[i] < hi) { c++ } i++ }
        return c
    """)
    add("count_divisible_by", "i64", f"dyn {T}[] a, {T} k", """
        if (k == __ZERO__) { return 0 }
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] % k == __ZERO__) { c++ } i++ }
        return c
    """, ZERO=zero)
    add("count_from", "i64", f"dyn {T}[] a, {T} v, i64 start", """
        if (start < 0) { start = 0 }
        i64 c = 0
        i64 i = start
        while (i < len(a)) { if (a[i] == v) { c++ } i++ }
        return c
    """)
    # --- суммы по условиям ---
    add("sum_abs", T, f"dyn {T}[] a", """
        __T__ s = __ZERO__
        i64 i = 0
        while (i < len(a)) { __T__ x = a[i]; if (x < __ZERO__) { x = -x } s += x; i++ }
        return s
    """, ZERO=zero)
    for nm, cond, neg in [("sum_even", "a[i] % 2 == __ZERO__", ""), ("sum_odd", "a[i] % 2 != __ZERO__", ""),
                          ("sum_pos", "a[i] > __ZERO__", ""), ("sum_neg", "a[i] < __ZERO__", ""),
                          ("sum_nonzero", "a[i] != __ZERO__", "")]:
        add(nm, T, f"dyn {T}[] a", """
            __T__ s = __ZERO__
            i64 i = 0
            while (i < len(a)) { if (__COND__) { s += a[i] } i++ }
            return s
        """, COND=cond, ZERO=zero)
    add("sum_cubes", T, f"dyn {T}[] a", """
        __T__ s = __ZERO__
        i64 i = 0
        while (i < len(a)) { s += a[i] * a[i] * a[i]; i++ }
        return s
    """, ZERO=zero)
    add("sum_between_values", T, f"dyn {T}[] a, {T} lo, {T} hi", """
        __T__ s = __ZERO__
        i64 i = 0
        while (i < len(a)) { if (a[i] >= lo && a[i] <= hi) { s += a[i] } i++ }
        return s
    """, ZERO=zero)
    add("sum_gt", T, f"dyn {T}[] a, {T} v", """
        __T__ s = __ZERO__
        i64 i = 0
        while (i < len(a)) { if (a[i] > v) { s += a[i] } i++ }
        return s
    """, ZERO=zero)
    add("sum_lt", T, f"dyn {T}[] a, {T} v", """
        __T__ s = __ZERO__
        i64 i = 0
        while (i < len(a)) { if (a[i] < v) { s += a[i] } i++ }
        return s
    """, ZERO=zero)
    add("sum_abs_deltas", T, f"dyn {T}[] a", """
        __T__ s = __ZERO__
        i64 i = 1
        while (i < len(a)) { __T__ d = a[i] - a[i - 1]; if (d < __ZERO__) { d = -d } s += d; i++ }
        return s
    """, ZERO=zero)
    add("range_value", T, f"dyn {T}[] a", """
        if (len(a) == 0) { return __ZERO__ }
        __T__ mn = a[0]
        __T__ mx = a[0]
        i64 i = 1
        while (i < len(a)) { if (a[i] < mn) { mn = a[i] } if (a[i] > mx) { mx = a[i] } i++ }
        return mx - mn
    """, ZERO=zero)
    add("variance_floor", "i64", f"dyn {T}[] a", """
        if (len(a) == 0) { return 0 }
        i64 sum = 0
        i64 i = 0
        while (i < len(a)) { sum += a[i]; i++ }
        i64 mean = sum / len(a)
        if (sum % len(a) != 0 && sum < 0) { mean-- }
        i64 acc = 0
        i = 0
        while (i < len(a)) { i64 d = a[i] - mean; acc += d * d; i++ }
        return acc / len(a)
    """)
    # --- произведения по условиям ---
    for nm, cond in [("prod_even_values", "a[i] % 2 == __ZERO__"), ("prod_odd_values", "a[i] % 2 != __ZERO__"),
                     ("prod_positive_values", "a[i] > __ZERO__"), ("prod_nonzero_values", "a[i] != __ZERO__")]:
        add(nm, T, f"dyn {T}[] a", """
            __T__ p = __ONE__
            i64 i = 0
            while (i < len(a)) { if (__COND__) { p *= a[i] } i++ }
            return p
        """, COND=cond, ZERO=zero, ONE=("0" if T == "never" else "1"))
    # --- экстремумы по модулю ---
    add("max_abs_value", T, f"dyn {T}[] a", """
        if (len(a) == 0) { return __ZERO__ }
        i64 bi = __P__index_max_abs(a)
        return a[bi]
    """, ZERO=zero)
    add("min_abs_value", T, f"dyn {T}[] a", """
        if (len(a) == 0) { return __ZERO__ }
        i64 bi = __P__index_min_abs(a)
        return a[bi]
    """, ZERO=zero)
    add("index_max_abs", "i64", f"dyn {T}[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 bv = a[0]
        if (bv < 0) { bv = -bv }
        i64 i = 1
        while (i < len(a)) { i64 v = a[i]; if (v < 0) { v = -v } if (v > bv) { bv = v; bi = i } i++ }
        return bi
    """)
    add("index_min_abs", "i64", f"dyn {T}[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 bv = a[0]
        if (bv < 0) { bv = -bv }
        i64 i = 1
        while (i < len(a)) { i64 v = a[i]; if (v < 0) { v = -v } if (v < bv) { bv = v; bi = i } i++ }
        return bi
    """)
    # --- первые/последние ---
    for nm, op in [("first_lt", "<"), ("first_le", "<="), ("first_ge", ">=")]:
        add(nm, T, f"dyn {T}[] a, {T} v", """
            i64 i = 0
            while (i < len(a)) { if (a[i] __OP__ v) { return a[i] } i++ }
            return __ZERO__
        """, OP=op, ZERO=zero)
    add("first_nonzero", T, f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) { if (a[i] != __ZERO__) { return a[i] } i++ }
        return __ZERO__
    """, ZERO=zero)
    add("last_gt", T, f"dyn {T}[] a, {T} v", """
        i64 i = len(a) - 1
        while (i >= 0) { if (a[i] > v) { return a[i] } i-- }
        return __ZERO__
    """, ZERO=zero)
    add("last_lt", T, f"dyn {T}[] a, {T} v", """
        i64 i = len(a) - 1
        while (i >= 0) { if (a[i] < v) { return a[i] } i-- }
        return __ZERO__
    """, ZERO=zero)
    add("last_index_of", "i64", f"dyn {T}[] a, {T} v", """
        i64 i = len(a) - 1
        while (i >= 0) { if (a[i] == v) { return i } i-- }
        return -1
    """)
    add("index_of_from", "i64", f"dyn {T}[] a, {T} v, i64 start", """
        if (start < 0) { start = 0 }
        i64 i = start
        while (i < len(a)) { if (a[i] == v) { return i } i++ }
        return -1
    """)
    # --- предикаты ---
    add("all_nonneg", "i32", f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) { if (a[i] < __ZERO__) { return 0 } i++ }
        return 1
    """, ZERO=zero)
    add("all_nonpos", "i32", f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) { if (a[i] > __ZERO__) { return 0 } i++ }
        return 1
    """, ZERO=zero)
    add("all_nonzero", "i32", f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) { if (a[i] == __ZERO__) { return 0 } i++ }
        return 1
    """, ZERO=zero)
    add("any_pos", "i32", f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) { if (a[i] > __ZERO__) { return 1 } i++ }
        return 0
    """, ZERO=zero)
    add("any_zero", "i32", f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) { if (a[i] == __ZERO__) { return 1 } i++ }
        return 0
    """, ZERO=zero)
    add("all_equal", "i32", f"dyn {T}[] a", """
        i64 i = 1
        while (i < len(a)) { if (a[i] != a[0]) { return 0 } i++ }
        return 1
    """)
    add("all_distinct", "i32", f"dyn {T}[] a", """
        i64 i = 0
        while (i < len(a)) {
            i64 j = i + 1
            while (j < len(a)) { if (a[j] == a[i]) { return 0 } j++ }
            i++
        }
        return 1
    """)
    add("is_strictly_increasing", "i32", f"dyn {T}[] a", """
        i64 i = 1
        while (i < len(a)) { if (a[i] <= a[i - 1]) { return 0 } i++ }
        return 1
    """)
    add("is_strictly_decreasing", "i32", f"dyn {T}[] a", """
        i64 i = 1
        while (i < len(a)) { if (a[i] >= a[i - 1]) { return 0 } i++ }
        return 1
    """)
    add("is_bitonic", "i32", f"dyn {T}[] a", """
        i64 n = len(a)
        i64 i = 0
        while (i + 1 < n && a[i + 1] >= a[i]) { i++ }
        while (i + 1 < n && a[i + 1] <= a[i]) { i++ }
        if (i == n - 1) { return 1 }
        return 0
    """)
    add("has_adjacent_equal", "i32", f"dyn {T}[] a", """
        i64 i = 1
        while (i < len(a)) { if (a[i] == a[i - 1]) { return 1 } i++ }
        return 0
    """)
    add("has_adjacent_increasing_pair", "i32", f"dyn {T}[] a", """
        i64 i = 1
        while (i < len(a)) { if (a[i] > a[i - 1]) { return 1 } i++ }
        return 0
    """)
    add("has_adjacent_decreasing_pair", "i32", f"dyn {T}[] a", """
        i64 i = 1
        while (i < len(a)) { if (a[i] < a[i - 1]) { return 1 } i++ }
        return 0
    """)
    # --- префиксные произведения / gcd / lcm ---
    add("prefix_products", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        __T__ p = 1
        i64 i = 0
        while (i < len(a)) { p *= a[i]; push(out, p); i++ }
        return out
    """)
    add("suffix_products", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        __T__ p = 1
        i64 i = len(a) - 1
        while (i >= 0) { p *= a[i]; push(out, p); i-- }
        i64 j = 0
        i64 k = len(out) - 1
        while (j < k) { __T__ t = out[j]; out[j] = out[k]; out[k] = t; j++; k-- }
        return out
    """)
    add("prefix_gcd", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 s = 0
        i64 i = 0
        while (i < len(a)) {
            i64 x = s
            i64 y = a[i]
            if (x < 0) { x = -x }
            if (y < 0) { y = -y }
            while (y != 0) { i64 t = x % y; x = y; y = t }
            s = x
            push(out, s)
            i++
        }
        return out
    """)
    add("suffix_gcd", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] rev
        i64 s = 0
        i64 i = len(a) - 1
        while (i >= 0) {
            i64 x = s
            i64 y = a[i]
            if (x < 0) { x = -x }
            if (y < 0) { y = -y }
            while (y != 0) { i64 t = x % y; x = y; y = t }
            s = x
            push(rev, s)
            i--
        }
        dyn __T__[] out
        i64 j = len(rev) - 1
        while (j >= 0) { push(out, rev[j]); j-- }
        return out
    """)
    add("prefix_lcm", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 s = 0
        i64 i = 0
        while (i < len(a)) {
            i64 x = s
            i64 y = a[i]
            if (y < 0) { y = -y }
            if (y == 0) { s = 0 } elif (x == 0) { s = y } else {
                i64 g = x
                i64 h = y
                while (h != 0) { i64 t = g % h; g = h; h = t }
                s = x / g * y
            }
            push(out, s)
            i++
        }
        return out
    """)
    add("suffix_lcm", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] rev
        i64 s = 0
        i64 i = len(a) - 1
        while (i >= 0) {
            i64 x = s
            i64 y = a[i]
            if (y < 0) { y = -y }
            if (y == 0) { s = 0 } elif (x == 0) { s = y } else {
                i64 g = x
                i64 h = y
                while (h != 0) { i64 t = g % h; g = h; h = t }
                s = x / g * y
            }
            push(rev, s)
            i--
        }
        dyn __T__[] out
        i64 j = len(rev) - 1
        while (j >= 0) { push(out, rev[j]); j-- }
        return out
    """)
    # --- окна ---
    add("window_products", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0 || k > len(a)) { return out }
        i64 i = 0
        while (i + k <= len(a)) {
            __T__ p = 1
            i64 j = 0
            while (j < k) { p *= a[i + j]; j++ }
            push(out, p)
            i++
        }
        return out
    """)
    add("window_xors", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0 || k > len(a)) { return out }
        i64 i = 0
        while (i + k <= len(a)) {
            __T__ x = __ZERO__
            i64 j = 0
            while (j < k) { x ^= a[i + j]; j++ }
            push(out, x)
            i++
        }
        return out
    """, ZERO=zero)
    add("window_gcds", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0 || k > len(a)) { return out }
        i64 i = 0
        while (i + k <= len(a)) {
            i64 x = 0
            i64 j = 0
            while (j < k) {
                i64 y = a[i + j]
                if (y < 0) { y = -y }
                i64 g = x
                i64 h = y
                while (h != 0) { i64 t = g % h; g = h; h = t }
                x = g
                j++
            }
            push(out, x)
            i++
        }
        return out
    """)
    add("window_max_list", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0 || k > len(a)) { return out }
        i64 i = 0
        while (i + k <= len(a)) {
            __T__ m = a[i]
            i64 j = 1
            while (j < k) { if (a[i + j] > m) { m = a[i + j] } j++ }
            push(out, m)
            i++
        }
        return out
    """)
    add("window_min_list", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0 || k > len(a)) { return out }
        i64 i = 0
        while (i + k <= len(a)) {
            __T__ m = a[i]
            i64 j = 1
            while (j < k) { if (a[i + j] < m) { m = a[i + j] } j++ }
            push(out, m)
            i++
        }
        return out
    """)
    add("window_distinct_counts", "dyn i64[]", f"dyn {T}[] a, i64 k", """
        dyn i64[] out
        if (k <= 0 || k > len(a)) { return out }
        i64 i = 0
        while (i + k <= len(a)) {
            i64 c = 0
            i64 j = 0
            while (j < k) {
                i32 seen = 0
                i64 t = 0
                while (t < j) { if (a[i + t] == a[i + j]) { seen = 1 } t++ }
                if (seen == 0) { c++ }
                j++
            }
            push(out, c)
            i++
        }
        return out
    """)
    add("max_window_sum", T, f"dyn {T}[] a, i64 k", """
        if (k <= 0 || k > len(a)) { return __ZERO__ }
        __T__ best = __ZERO__
        i64 first = 1
        i64 i = 0
        while (i + k <= len(a)) {
            __T__ s = __ZERO__
            i64 j = 0
            while (j < k) { s += a[i + j]; j++ }
            if (first == 1 || s > best) { best = s; first = 0 }
            i++
        }
        return best
    """, ZERO=zero)
    add("min_window_sum", T, f"dyn {T}[] a, i64 k", """
        if (k <= 0 || k > len(a)) { return __ZERO__ }
        __T__ best = __ZERO__
        i64 first = 1
        i64 i = 0
        while (i + k <= len(a)) {
            __T__ s = __ZERO__
            i64 j = 0
            while (j < k) { s += a[i + j]; j++ }
            if (first == 1 || s < best) { best = s; first = 0 }
            i++
        }
        return best
    """, ZERO=zero)
    # --- map ---
    for nm, expr in [("map_add", "a[i] + k"), ("map_sub", "a[i] - k"), ("map_mul", "a[i] * k")]:
        add(nm, f"dyn {T}[]", f"dyn {T}[] a, {T} k", """
            dyn __T__[] out
            i64 i = 0
            while (i < len(a)) { push(out, __EXPR__); i++ }
            return out
        """, EXPR=expr)
    add("map_divide_by", f"dyn {T}[]", f"dyn {T}[] a, {T} k", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { if (k == __ZERO__) { push(out, __ZERO__) } else { push(out, a[i] / k) } i++ }
        return out
    """, ZERO=zero)
    add("map_mod_by", f"dyn {T}[]", f"dyn {T}[] a, {T} k", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { if (k == __ZERO__) { push(out, __ZERO__) } else { push(out, pmod(a[i], k)) } i++ }
        return out
    """, ZERO=zero)
    for nm, body in [("map_neg", "push(out, -a[i])"), ("map_abs", "__T__ x = a[i]; if (x < __ZERO__) { x = -x } push(out, x)"),
                     ("map_square", "push(out, a[i] * a[i])"), ("map_cube", "push(out, a[i] * a[i] * a[i])"),
                     ("map_inc", "push(out, a[i] + 1)"), ("map_dec", "push(out, a[i] - 1)")]:
        add(nm, f"dyn {T}[]", f"dyn {T}[] a", """
            dyn __T__[] out
            i64 i = 0
            while (i < len(a)) { __BODY__; i++ }
            return out
        """, BODY=body, ZERO=zero)
    # --- фильтры ---
    for nm, cond in [("filter_gt", "a[i] > v"), ("filter_lt", "a[i] < v"), ("filter_ge", "a[i] >= v"),
                     ("filter_le", "a[i] <= v"), ("filter_even", "a[i] % 2 == __ZERO__"),
                     ("filter_odd", "a[i] % 2 != __ZERO__"), ("filter_pos", "a[i] > __ZERO__"),
                     ("filter_neg", "a[i] < __ZERO__"), ("filter_nonzero", "a[i] != __ZERO__"),
                     ("filter_not_equal", "a[i] != v")]:
        params = f"dyn {T}[] a" if nm in ("filter_even", "filter_odd", "filter_pos", "filter_neg", "filter_nonzero") else f"dyn {T}[] a, {T} v"
        add(nm, f"dyn {T}[]", params, """
            dyn __T__[] out
            i64 i = 0
            while (i < len(a)) { if (__COND__) { push(out, a[i]) } i++ }
            return out
        """, COND=cond, ZERO=zero)
    add("filter_between", f"dyn {T}[]", f"dyn {T}[] a, {T} lo, {T} hi", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { if (a[i] >= lo && a[i] <= hi) { push(out, a[i]) } i++ }
        return out
    """)
    add("filter_divisible_by", f"dyn {T}[]", f"dyn {T}[] a, {T} k", """
        dyn __T__[] out
        if (k == __ZERO__) { return out }
        i64 i = 0
        while (i < len(a)) { if (a[i] % k == __ZERO__) { push(out, a[i]) } i++ }
        return out
    """, ZERO=zero)
    # --- удаления / нарезки ---
    add("remove_all_value", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { if (a[i] != v) { push(out, a[i]) } i++ }
        return out
    """)
    add("remove_first_value", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        dyn __T__[] out
        i64 skipped = 0
        i64 i = 0
        while (i < len(a)) {
            if (a[i] == v && skipped == 0) { skipped = 1 } else { push(out, a[i]) }
            i++
        }
        return out
    """)
    add("remove_last_value", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        i64 idx = __P__last_index_of(a, v)
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { if (i != idx) { push(out, a[i]) } i++ }
        return out
    """)
    add("remove_at_range", f"dyn {T}[]", f"dyn {T}[] a, i64 lo, i64 hi", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { if (i < lo || i > hi) { push(out, a[i]) } i++ }
        return out
    """)
    add("take", f"dyn {T}[]", f"dyn {T}[] a, i64 n", """
        dyn __T__[] out
        if (n > len(a)) { n = len(a) }
        i64 i = 0
        while (i < n) { push(out, a[i]); i++ }
        return out
    """)
    add("drop", f"dyn {T}[]", f"dyn {T}[] a, i64 n", """
        dyn __T__[] out
        if (n < 0) { n = 0 }
        i64 i = n
        while (i < len(a)) { push(out, a[i]); i++ }
        return out
    """)
    add("take_last", f"dyn {T}[]", f"dyn {T}[] a, i64 n", """
        dyn __T__[] out
        if (n > len(a)) { n = len(a) }
        i64 i = len(a) - n
        while (i < len(a)) { push(out, a[i]); i++ }
        return out
    """)
    add("drop_last", f"dyn {T}[]", f"dyn {T}[] a, i64 n", """
        dyn __T__[] out
        i64 end = len(a) - n
        if (end > len(a)) { end = len(a) }
        if (end < 0) { end = 0 }
        i64 i = 0
        while (i < end) { push(out, a[i]); i++ }
        return out
    """)
    add("slice_from", f"dyn {T}[]", f"dyn {T}[] a, i64 start", """
        dyn __T__[] out
        if (start < 0) { start = 0 }
        i64 i = start
        while (i < len(a)) { push(out, a[i]); i++ }
        return out
    """)
    add("slice_until", f"dyn {T}[]", f"dyn {T}[] a, i64 end", """
        dyn __T__[] out
        if (end > len(a)) { end = len(a) }
        i64 i = 0
        while (i < end) { push(out, a[i]); i++ }
        return out
    """)
    add("concat_array_copy", f"dyn {T}[]", f"dyn {T}[] a, dyn {T}[] b", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        i = 0
        while (i < len(b)) { push(out, b[i]); i++ }
        return out
    """)
    add("append_value_copy", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        push(out, v)
        return out
    """)
    add("prepend_value_copy", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        dyn __T__[] out
        push(out, v)
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        return out
    """)
    add("swap_first_last_copy", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        if (len(out) >= 2) { __T__ t = out[0]; out[0] = out[len(out) - 1]; out[len(out) - 1] = t }
        return out
    """)
    add("repeat_each_copy", f"dyn {T}[]", f"dyn {T}[] a, i64 times", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) {
            i64 j = 0
            while (j < times) { push(out, a[i]); j++ }
            i++
        }
        return out
    """)
    add("repeat_pattern_copy", f"dyn {T}[]", f"dyn {T}[] a, i64 times", """
        dyn __T__[] out
        i64 t = 0
        while (t < times) {
            i64 i = 0
            while (i < len(a)) { push(out, a[i]); i++ }
            t++
        }
        return out
    """)
    add("move_first_to_end_copy", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 i = 1
        while (i < len(a)) { push(out, a[i]); i++ }
        if (len(a) > 0) { push(out, a[0]) }
        return out
    """)
    add("move_value_to_front_copy", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        dyn __T__[] out
        i64 idx = __P__index_of(a, v)
        if (idx < 0) { return __P__concat_array_copy(a, out) }
        push(out, v)
        i64 i = 0
        while (i < len(a)) { if (i != idx) { push(out, a[i]) } i++ }
        return out
    """)
    # --- отсортированный поиск ---
    add("lower_bound_sorted", "i64", f"dyn {T}[] a, {T} v", """
        i64 lo = 0
        i64 hi = len(a)
        while (lo < hi) {
            i64 mid = (lo + hi) / 2
            if (a[mid] < v) { lo = mid + 1 } else { hi = mid }
        }
        return lo
    """)
    add("upper_bound_sorted", "i64", f"dyn {T}[] a, {T} v", """
        i64 lo = 0
        i64 hi = len(a)
        while (lo < hi) {
            i64 mid = (lo + hi) / 2
            if (a[mid] <= v) { lo = mid + 1 } else { hi = mid }
        }
        return lo
    """)
    add("binary_search_sorted", "i64", f"dyn {T}[] a, {T} v", """
        i64 i = __P__lower_bound_sorted(a, v)
        if (i < len(a) && a[i] == v) { return i }
        return -1
    """)
    add("count_sorted_value", "i64", f"dyn {T}[] a, {T} v", """
        return __P__upper_bound_sorted(a, v) - __P__lower_bound_sorted(a, v)
    """)
    add("insert_sorted_copy", f"dyn {T}[]", f"dyn {T}[] a, {T} v", """
        i64 pos = __P__lower_bound_sorted(a, v)
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) {
            if (i == pos) { push(out, v) }
            push(out, a[i])
            i++
        }
        if (pos >= len(a)) { push(out, v) }
        return out
    """)
    add("sort_unique_copy", f"dyn {T}[]", f"dyn {T}[] a", """
        return __P__dedupe(__P__sorted_copy(a))
    """)
    # --- чанки ---
    for nm, opbody in [("chunk_sums", "s += a[i]"), ("chunk_products", "p *= a[i]")]:
        pass
    add("chunk_sums", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0) { return out }
        i64 i = 0
        while (i < len(a)) {
            __T__ s = __ZERO__
            i64 j = 0
            while (j < k && i + j < len(a)) { s += a[i + j]; j++ }
            push(out, s)
            i += k
        }
        return out
    """, ZERO=zero)
    add("chunk_products", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0) { return out }
        i64 i = 0
        while (i < len(a)) {
            __T__ p = 1
            i64 j = 0
            while (j < k && i + j < len(a)) { p *= a[i + j]; j++ }
            push(out, p)
            i += k
        }
        return out
    """)
    add("chunk_maxes", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0) { return out }
        i64 i = 0
        while (i < len(a)) {
            __T__ m = a[i]
            i64 j = 1
            while (j < k && i + j < len(a)) { if (a[i + j] > m) { m = a[i + j] } j++ }
            push(out, m)
            i += k
        }
        return out
    """)
    add("chunk_mins", f"dyn {T}[]", f"dyn {T}[] a, i64 k", """
        dyn __T__[] out
        if (k <= 0) { return out }
        i64 i = 0
        while (i < len(a)) {
            __T__ m = a[i]
            i64 j = 1
            while (j < k && i + j < len(a)) { if (a[i + j] < m) { m = a[i + j] } j++ }
            push(out, m)
            i += k
        }
        return out
    """)
    # --- пробеги и RLE ---
    add("longest_equal_run", "i64", f"dyn {T}[] a", """
        if (len(a) == 0) { return 0 }
        i64 best = 1
        i64 cur = 1
        i64 i = 1
        while (i < len(a)) {
            if (a[i] == a[i - 1]) { cur++ } else { cur = 1 }
            if (cur > best) { best = cur }
            i++
        }
        return best
    """)
    add("longest_zero_run", "i64", f"dyn {T}[] a", """
        i64 best = 0
        i64 cur = 0
        i64 i = 0
        while (i < len(a)) {
            if (a[i] == __ZERO__) { cur++ } else { cur = 0 }
            if (cur > best) { best = cur }
            i++
        }
        return best
    """, ZERO=zero)
    add("longest_nonzero_run", "i64", f"dyn {T}[] a", """
        i64 best = 0
        i64 cur = 0
        i64 i = 0
        while (i < len(a)) {
            if (a[i] != __ZERO__) { cur++ } else { cur = 0 }
            if (cur > best) { best = cur }
            i++
        }
        return best
    """, ZERO=zero)
    add("count_adjacent_equal_pairs", "i64", f"dyn {T}[] a", """
        i64 c = 0
        i64 i = 1
        while (i < len(a)) { if (a[i] == a[i - 1]) { c++ } i++ }
        return c
    """)
    add("count_adjacent_strict_inc_pairs", "i64", f"dyn {T}[] a", """
        i64 c = 0
        i64 i = 1
        while (i < len(a)) { if (a[i] > a[i - 1]) { c++ } i++ }
        return c
    """)
    add("count_adjacent_strict_dec_pairs", "i64", f"dyn {T}[] a", """
        i64 c = 0
        i64 i = 1
        while (i < len(a)) { if (a[i] < a[i - 1]) { c++ } i++ }
        return c
    """)
    add("rle_encode_flat", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 i = 0
        while (i < len(a)) {
            __T__ v = a[i]
            i64 c = 1
            i++
            while (i < len(a) && a[i] == v) { c++; i++ }
            push(out, v)
            push(out, c)
        }
        return out
    """)
    add("rle_decode_flat", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 i = 0
        while (i + 1 < len(a)) {
            i64 j = 0
            while (j < a[i + 1]) { push(out, a[i]); j++ }
            i += 2
        }
        return out
    """)
    # --- zip-операции ---
    for nm, expr in [("zip_sub", "a[i] - b[i]"), ("zip_max", "max(a[i], b[i])"), ("zip_min", "min(a[i], b[i])"),
                     ("zip_xor", "a[i] ^ b[i]"), ("zip_and", "a[i] & b[i]"), ("zip_or", "a[i] | b[i]")]:
        add(nm, f"dyn {T}[]", f"dyn {T}[] a, dyn {T}[] b", """
            dyn __T__[] out
            i64 n = len(a)
            if (len(b) < n) { n = len(b) }
            i64 i = 0
            while (i < n) { push(out, __EXPR__); i++ }
            return out
        """, EXPR=expr)
    add("zip_div", f"dyn {T}[]", f"dyn {T}[] a, dyn {T}[] b", """
        dyn __T__[] out
        i64 n = len(a)
        if (len(b) < n) { n = len(b) }
        i64 i = 0
        while (i < n) { if (b[i] == __ZERO__) { push(out, __ZERO__) } else { push(out, a[i] / b[i]) } i++ }
        return out
    """, ZERO=zero)
    add("zip_gcd", f"dyn {T}[]", f"dyn {T}[] a, dyn {T}[] b", """
        dyn __T__[] out
        i64 n = len(a)
        if (len(b) < n) { n = len(b) }
        i64 i = 0
        while (i < n) {
            i64 x = a[i]
            i64 y = b[i]
            if (x < 0) { x = -x }
            if (y < 0) { y = -y }
            while (y != 0) { i64 t = x % y; x = y; y = t }
            push(out, x)
            i++
        }
        return out
    """)
    # --- дельты / гистограмма / моды ---
    add("second_deltas", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        i64 i = 2
        while (i < len(a)) { push(out, a[i] - 2 * a[i - 1] + a[i - 2]); i++ }
        return out
    """)
    add("max_abs_delta", T, f"dyn {T}[] a", """
        if (len(a) < 2) { return __ZERO__ }
        __T__ best = __ZERO__
        i64 i = 1
        while (i < len(a)) { __T__ d = a[i] - a[i - 1]; if (d < __ZERO__) { d = -d } if (d > best) { best = d } i++ }
        return best
    """, ZERO=zero)
    add("histogram_counts", "dyn i64[]", f"dyn {T}[] a, {T} lo, {T} hi", """
        dyn i64[] out
        i64 i = lo
        while (i <= hi) { push(out, 0); i++ }
        i = 0
        while (i < len(a)) {
            if (a[i] >= lo && a[i] <= hi) { out[a[i] - lo]++ }
            i++
        }
        return out
    """)
    add("modes_all_copy", f"dyn {T}[]", f"dyn {T}[] a", """
        dyn __T__[] out
        if (len(a) == 0) { return out }
        i64 bestc = 0
        i64 i = 0
        while (i < len(a)) { i64 c = __P__count(a, a[i]); if (c > bestc) { bestc = c } i++ }
        i = 0
        while (i < len(a)) {
            if (__P__count(a, a[i]) == bestc && __P__contains(out, a[i]) == 0) { push(out, a[i]) }
            i++
        }
        return out
    """)


arr_family_new("i64", "0")
arr_family_new("i32", "0")


# ============================ STRARR-3 (новые операции) ============================
def strarr_family_new():
    def add(name, ret, params, body):
        fn("strarr_" + name, f"{ret} strarr_{name}({params})", body)

    # --- фильтры ---
    add("suffix_filter", "dyn str[]", "dyn str[] a, str suf", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_ends_with(a[i], suf) == 1) { push(out, a[i]) } i++ }
        return out
    """)
    add("contains_filter", "dyn str[]", "dyn str[] a, str sub", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_contains(a[i], sub) == 1) { push(out, a[i]) } i++ }
        return out
    """)
    add("not_contains_filter", "dyn str[]", "dyn str[] a, str sub", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_contains(a[i], sub) == 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("contains_char_filter", "dyn str[]", "dyn str[] a, i32 c", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_index_char(a[i], c) >= 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("prefix_filter_ci", "dyn str[]", "dyn str[] a, str p", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            if (len(a[i]) >= len(p) && str_cmp_ci(str_slice(a[i], 0, len(p)), p) == 0) { push(out, a[i]) }
            i++
        }
        return out
    """)
    add("suffix_filter_ci", "dyn str[]", "dyn str[] a, str p", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            str s = a[i]
            if (len(s) >= len(p) && str_cmp_ci(str_slice(s, len(s) - len(p), len(s)), p) == 0) { push(out, s) }
            i++
        }
        return out
    """)
    for nm, cond in [("len_eq_filter", "len(a[i]) == n"), ("len_le_filter", "len(a[i]) <= n"),
                     ("len_gt_filter", "len(a[i]) > n"), ("len_lt_filter", "len(a[i]) < n")]:
        add(nm, "dyn str[]", "dyn str[] a, i64 n", """
            dyn str[] out
            i64 i = 0
            while (i < len(a)) { if (__COND__) { push(out, a[i]) } i++ }
            return out
        """.replace("__COND__", cond))
    add("empty_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) == 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("nonempty_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) > 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("blank_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_is_blank(a[i]) == 1) { push(out, a[i]) } i++ }
        return out
    """)
    add("has_digit_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_has_digit(a[i]) == 1) { push(out, a[i]) } i++ }
        return out
    """)
    add("all_digits_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_is_all_digits(a[i]) == 1) { push(out, a[i]) } i++ }
        return out
    """)
    add("has_upper_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_count_upper(a[i]) > 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("has_lower_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_count_lower(a[i]) > 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("palindrome_filter", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_is_palindrome(a[i]) == 1) { push(out, a[i]) } i++ }
        return out
    """)
    add("word_count_ge_filter", "dyn str[]", "dyn str[] a, i64 k", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_word_count(a[i]) >= k) { push(out, a[i]) } i++ }
        return out
    """)
    # --- подсчёты ---
    add("count_empty", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) == 0) { c++ } i++ }
        return c
    """)
    add("count_nonempty", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) > 0) { c++ } i++ }
        return c
    """)
    add("count_with_suffix", "i64", "dyn str[] a, str suf", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (str_ends_with(a[i], suf) == 1) { c++ } i++ }
        return c
    """)
    add("count_containing", "i64", "dyn str[] a, str sub", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (str_contains(a[i], sub) == 1) { c++ } i++ }
        return c
    """)
    add("count_all_digits", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (str_is_all_digits(a[i]) == 1) { c++ } i++ }
        return c
    """)
    add("count_with_digit", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (str_has_digit(a[i]) == 1) { c++ } i++ }
        return c
    """)
    add("count_palindromes", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (str_is_palindrome(a[i]) == 1) { c++ } i++ }
        return c
    """)
    add("count_distinct_ci", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) {
            i32 seen = 0
            i64 j = 0
            while (j < i) { if (str_cmp_ci(a[j], a[i]) == 0) { seen = 1 } j++ }
            if (seen == 0) { c++ }
            i++
        }
        return c
    """)
    add("count_duplicates", "i64", "dyn str[] a", """
        dyn str[] u = strarr_dedupe(a)
        return len(a) - len(u)
    """)
    add("count_total_words", "i64", "dyn str[] a", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { c += str_word_count(a[i]); i++ }
        return c
    """)
    add("count_char_in_all", "i64", "dyn str[] a, i32 ch", """
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { c += str_count_char(a[i], ch); i++ }
        return c
    """)
    # --- предикаты ---
    add("all_nonempty", "i32", "dyn str[] a", """
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) == 0) { return 0 } i++ }
        return 1
    """)
    add("any_empty", "i32", "dyn str[] a", """
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) == 0) { return 1 } i++ }
        return 0
    """)
    add("all_start_with", "i32", "dyn str[] a, str p", """
        i64 i = 0
        while (i < len(a)) { if (str_starts_with(a[i], p) == 0) { return 0 } i++ }
        return 1
    """)
    add("all_end_with", "i32", "dyn str[] a, str p", """
        i64 i = 0
        while (i < len(a)) { if (str_ends_with(a[i], p) == 0) { return 0 } i++ }
        return 1
    """)
    add("any_start_with", "i32", "dyn str[] a, str p", """
        i64 i = 0
        while (i < len(a)) { if (str_starts_with(a[i], p) == 1) { return 1 } i++ }
        return 0
    """)
    add("any_end_with", "i32", "dyn str[] a, str p", """
        i64 i = 0
        while (i < len(a)) { if (str_ends_with(a[i], p) == 1) { return 1 } i++ }
        return 0
    """)
    add("all_equal_to", "i32", "dyn str[] a, str v", """
        i64 i = 0
        while (i < len(a)) { if (str_cmp(a[i], v) != 0) { return 0 } i++ }
        return 1
    """)
    add("all_distinct_str", "i32", "dyn str[] a", """
        i64 i = 0
        while (i < len(a)) {
            i64 j = i + 1
            while (j < len(a)) { if (str_cmp(a[j], a[i]) == 0) { return 0 } j++ }
            i++
        }
        return 1
    """)
    add("is_sorted_ci", "i32", "dyn str[] a", """
        i64 i = 1
        while (i < len(a)) { if (str_cmp_ci(a[i], a[i - 1]) < 0) { return 0 } i++ }
        return 1
    """)
    add("has_duplicate_ci", "i32", "dyn str[] a", """
        i64 i = 0
        while (i < len(a)) {
            i64 j = i + 1
            while (j < len(a)) { if (str_cmp_ci(a[j], a[i]) == 0) { return 1 } j++ }
            i++
        }
        return 0
    """)
    # --- экстремумы и статистики длин/слов ---
    add("index_of_minlen", "i64", "dyn str[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 i = 1
        while (i < len(a)) { if (len(a[i]) < len(a[bi])) { bi = i } i++ }
        return bi
    """)
    add("last_longest_value", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 i = 1
        while (i < len(a)) { if (len(a[i]) >= len(best)) { best = a[i] } i++ }
        return best
    """)
    add("last_shortest_value", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 i = 1
        while (i < len(a)) { if (len(a[i]) <= len(best)) { best = a[i] } i++ }
        return best
    """)
    add("min_lex_ci", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 i = 1
        while (i < len(a)) { if (str_cmp_ci(a[i], best) < 0) { best = a[i] } i++ }
        return best
    """)
    add("max_lex_ci", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 i = 1
        while (i < len(a)) { if (str_cmp_ci(a[i], best) > 0) { best = a[i] } i++ }
        return best
    """)
    add("index_of_min_lex", "i64", "dyn str[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 i = 1
        while (i < len(a)) { if (str_cmp(a[i], a[bi]) < 0) { bi = i } i++ }
        return bi
    """)
    add("index_of_max_lex", "i64", "dyn str[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 i = 1
        while (i < len(a)) { if (str_cmp(a[i], a[bi]) > 0) { bi = i } i++ }
        return bi
    """)
    add("average_len_floor", "i64", "dyn str[] a", """
        if (len(a) == 0) { return 0 }
        return strarr_total_chars(a) / len(a)
    """)
    add("median_len_floor", "i64", "dyn str[] a", """
        if (len(a) == 0) { return 0 }
        dyn i64[] lens
        i64 i = 0
        while (i < len(a)) { push(lens, len(a[i])); i++ }
        sort(lens)
        return lens[len(lens) / 2]
    """)
    add("max_word_count_value", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 bw = str_word_count(a[0])
        i64 i = 1
        while (i < len(a)) { i64 w = str_word_count(a[i]); if (w > bw) { bw = w; best = a[i] } i++ }
        return best
    """)
    add("index_of_max_words", "i64", "dyn str[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 bw = str_word_count(a[0])
        i64 i = 1
        while (i < len(a)) { i64 w = str_word_count(a[i]); if (w > bw) { bw = w; bi = i } i++ }
        return bi
    """)
    add("index_of_min_words", "i64", "dyn str[] a", """
        if (len(a) == 0) { return -1 }
        i64 bi = 0
        i64 bw = str_word_count(a[0])
        i64 i = 1
        while (i < len(a)) { i64 w = str_word_count(a[i]); if (w < bw) { bw = w; bi = i } i++ }
        return bi
    """)
    add("most_frequent_value", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 bc = strarr_count_value(a, a[0])
        i64 i = 1
        while (i < len(a)) { i64 c = strarr_count_value(a, a[i]); if (c > bc) { bc = c; best = a[i] } i++ }
        return best
    """)
    add("least_frequent_value", "str", "dyn str[] a", """
        if (len(a) == 0) { return "" }
        str best = a[0]
        i64 bc = strarr_count_value(a, a[0])
        i64 i = 1
        while (i < len(a)) { i64 c = strarr_count_value(a, a[i]); if (c < bc) { bc = c; best = a[i] } i++ }
        return best
    """)
    add("longest_word_in_all", "str", "dyn str[] a", """
        str best = ""
        i64 i = 0
        while (i < len(a)) {
            dyn str[] w = str_words(a[i])
            i64 j = 0
            while (j < len(w)) { if (len(w[j]) > len(best)) { best = w[j] } j++ }
            i++
        }
        return best
    """)
    add("first_with_word_count_ge", "str", "dyn str[] a, i64 k", """
        i64 i = 0
        while (i < len(a)) { if (str_word_count(a[i]) >= k) { return a[i] } i++ }
        return ""
    """)
    # --- карты по строкам ---
    for nm, expr in [("reverse_all", "str_reverse(a[i])"), ("title_all", "str_title(a[i])"),
                     ("capitalize_all", "str_cap_first(a[i])"), ("slugify_all", "str_slugify(a[i])"),
                     ("rot13_all", "str_rot13(a[i])"), ("swapcase_all", "str_swap_case(a[i])"),
                     ("digits_only_all", "str_digits_only(a[i])"), ("snake_all", "str_to_snake(a[i])"),
                     ("camel_all", "str_to_camel(a[i])"), ("quote_all", "str_quote(a[i])"),
                     ("percent_encode_all", "str_percent_encode(a[i])")]:
        add(nm, "dyn str[]", "dyn str[] a", """
            dyn str[] out
            i64 i = 0
            while (i < len(a)) { push(out, __EXPR__); i++ }
            return out
        """.replace("__EXPR__", expr))
    add("remove_spaces_all", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            str s = a[i]
            str r = ""
            i64 j = 0
            while (j < len(s)) { if (s[j] != 32) { r = r + chr(s[j]) } j++ }
            push(out, r)
            i++
        }
        return out
    """)
    add("letters_only_all", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            str s = a[i]
            str r = ""
            i64 j = 0
            while (j < len(s)) {
                i32 c = s[j]
                if ((c >= 65 && c <= 90) || (c >= 97 && c <= 122)) { r = r + chr(c) }
                j++
            }
            push(out, r)
            i++
        }
        return out
    """)
    add("truncate_all", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_trunc(a[i], n)); i++ }
        return out
    """)
    add("take_chars_all", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_take(a[i], n)); i++ }
        return out
    """)
    add("drop_chars_all", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_drop(a[i], n)); i++ }
        return out
    """)
    add("pad_right_all", "dyn str[]", "dyn str[] a, i64 w, i32 c", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_ljust_c(a[i], w, c)); i++ }
        return out
    """)
    add("pad_left_all", "dyn str[]", "dyn str[] a, i64 w, i32 c", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_rjust_c(a[i], w, c)); i++ }
        return out
    """)
    add("pad_center_all", "dyn str[]", "dyn str[] a, i64 w, i32 c", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_center_c(a[i], w, c)); i++ }
        return out
    """)
    add("caesar_all", "dyn str[]", "dyn str[] a, i64 shift", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_caesar(a[i], shift)); i++ }
        return out
    """)
    add("xor_byte_all", "dyn str[]", "dyn str[] a, i32 k", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_xor_byte(a[i], k)); i++ }
        return out
    """)
    add("mask_digits_all", "dyn str[]", "dyn str[] a, str repl", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, str_mask_digits(a[i], repl)); i++ }
        return out
    """)
    # --- поиск ---
    add("index_of_value", "i64", "dyn str[] a, str v", """
        i64 i = 0
        while (i < len(a)) { if (str_cmp(a[i], v) == 0) { return i } i++ }
        return -1
    """)
    add("index_of_value_ci", "i64", "dyn str[] a, str v", """
        i64 i = 0
        while (i < len(a)) { if (str_cmp_ci(a[i], v) == 0) { return i } i++ }
        return -1
    """)
    add("last_index_of_value", "i64", "dyn str[] a, str v", """
        i64 i = len(a) - 1
        while (i >= 0) { if (str_cmp(a[i], v) == 0) { return i } i-- }
        return -1
    """)
    add("index_of_prefix", "i64", "dyn str[] a, str p", """
        i64 i = 0
        while (i < len(a)) { if (str_starts_with(a[i], p) == 1) { return i } i++ }
        return -1
    """)
    add("last_index_of_prefix", "i64", "dyn str[] a, str p", """
        i64 i = len(a) - 1
        while (i >= 0) { if (str_starts_with(a[i], p) == 1) { return i } i-- }
        return -1
    """)
    add("index_of_suffix", "i64", "dyn str[] a, str p", """
        i64 i = 0
        while (i < len(a)) { if (str_ends_with(a[i], p) == 1) { return i } i++ }
        return -1
    """)
    add("index_of_contains", "i64", "dyn str[] a, str sub", """
        i64 i = 0
        while (i < len(a)) { if (str_contains(a[i], sub) == 1) { return i } i++ }
        return -1
    """)
    add("index_of_len_eq", "i64", "dyn str[] a, i64 n", """
        i64 i = 0
        while (i < len(a)) { if (len(a[i]) == n) { return i } i++ }
        return -1
    """)
    add("index_of_first_with_digit", "i64", "dyn str[] a", """
        i64 i = 0
        while (i < len(a)) { if (str_has_digit(a[i]) == 1) { return i } i++ }
        return -1
    """)
    # --- трансформации списка ---
    add("remove_all_matches", "dyn str[]", "dyn str[] a, str v", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (str_cmp(a[i], v) != 0) { push(out, a[i]) } i++ }
        return out
    """)
    add("remove_first_match", "dyn str[]", "dyn str[] a, str v", """
        dyn str[] out
        i32 skipped = 0
        i64 i = 0
        while (i < len(a)) {
            if (str_cmp(a[i], v) == 0 && skipped == 0) { skipped = 1 } else { push(out, a[i]) }
            i++
        }
        return out
    """)
    add("replace_all_value", "dyn str[]", "dyn str[] a, str from_v, str to_v", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            if (str_cmp(a[i], from_v) == 0) { push(out, to_v) } else { push(out, a[i]) }
            i++
        }
        return out
    """)
    add("dedupe_ci", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            if (strarr_index_of_value_ci(out, a[i]) < 0) { push(out, a[i]) }
            i++
        }
        return out
    """)
    add("sorted_copy_ci", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        i64 n = len(out)
        i = 0
        while (i < n) {
            i64 j = 0
            while (j + 1 < n - i) {
                if (str_cmp_ci(out[j], out[j + 1]) > 0) { str t = out[j]; out[j] = out[j + 1]; out[j + 1] = t }
                j++
            }
            i++
        }
        return out
    """)
    add("sorted_unique_copy", "dyn str[]", "dyn str[] a", """
        return strarr_dedupe(strarr_sorted_copy(a))
    """)
    add("sorted_by_len_copy", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        i64 n = len(out)
        i = 0
        while (i < n) {
            i64 j = 0
            while (j + 1 < n - i) {
                if (len(out[j]) > len(out[j + 1])) { str t = out[j]; out[j] = out[j + 1]; out[j + 1] = t }
                j++
            }
            i++
        }
        return out
    """)
    add("sorted_by_len_desc_copy", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { push(out, a[i]); i++ }
        i64 n = len(out)
        i = 0
        while (i < n) {
            i64 j = 0
            while (j + 1 < n - i) {
                if (len(out[j]) < len(out[j + 1])) { str t = out[j]; out[j] = out[j + 1]; out[j + 1] = t }
                j++
            }
            i++
        }
        return out
    """)
    add("join_plain", "str", "dyn str[] a, str sep", """
        str r = ""
        i64 i = 0
        while (i < len(a)) {
            if (i > 0) { r = r + sep }
            r = r + a[i]
            i++
        }
        return r
    """)
    add("join_numbered", "str", "dyn str[] a, str sep, i64 start", """
        str r = ""
        i64 i = 0
        while (i < len(a)) {
            if (i > 0) { r = r + sep }
            r = r + int_to_base_str_i64(start + i, 10) + ". " + a[i]
            i++
        }
        return r
    """)
    add("flatten_words", "dyn str[]", "dyn str[] a", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            dyn str[] w = str_words(a[i])
            i64 j = 0
            while (j < len(w)) { push(out, w[j]); j++ }
            i++
        }
        return out
    """)
    add("join_all_words", "str", "dyn str[] a, str sep", """
        return strarr_join_plain(strarr_flatten_words(a), sep)
    """)
    add("remove_at", "dyn str[]", "dyn str[] a, i64 idx", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (i != idx) { push(out, a[i]) } i++ }
        return out
    """)
    add("remove_range", "dyn str[]", "dyn str[] a, i64 lo, i64 hi", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) { if (i < lo || i > hi) { push(out, a[i]) } i++ }
        return out
    """)
    add("first_n_copy", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        if (n > len(a)) { n = len(a) }
        i64 i = 0
        while (i < n) { push(out, a[i]); i++ }
        return out
    """)
    add("last_n_copy", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        if (n > len(a)) { n = len(a) }
        i64 i = len(a) - n
        while (i < len(a)) { push(out, a[i]); i++ }
        return out
    """)
    add("drop_first_n_copy", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        if (n < 0) { n = 0 }
        i64 i = n
        while (i < len(a)) { push(out, a[i]); i++ }
        return out
    """)
    add("drop_last_n_copy", "dyn str[]", "dyn str[] a, i64 n", """
        dyn str[] out
        i64 end = len(a) - n
        if (end < 0) { end = 0 }
        if (end > len(a)) { end = len(a) }
        i64 i = 0
        while (i < end) { push(out, a[i]); i++ }
        return out
    """)
    add("swap_values_copy", "dyn str[]", "dyn str[] a, str v1, str v2", """
        dyn str[] out
        i64 i = 0
        while (i < len(a)) {
            if (str_cmp(a[i], v1) == 0) { push(out, v2) } elif (str_cmp(a[i], v2) == 0) { push(out, v1) } else { push(out, a[i]) }
            i++
        }
        return out
    """)


strarr_family_new()


# ============================ СТРОКИ-3 (новые операции) ============================
def str_family_new():
    def add(name, ret, params, body):
        fn("str_" + name, f"{ret} str_{name}({params})", body)

    # --- классы символов: count/first/last/nth/has/remove/keep ---
    cls_conds = {
        "digits": "c >= 48 && c <= 57",
        "letters": "(c >= 65 && c <= 90) || (c >= 97 && c <= 122)",
        "alnum": "(c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122)",
        "spaces": "c == 32 || c == 9 || c == 10 || c == 13",
        "punct": "(c >= 33 && c <= 47) || (c >= 58 && c <= 64) || (c >= 91 && c <= 96) || (c >= 123 && c <= 126)",
        "hexdigits": "(c >= 48 && c <= 57) || (c >= 65 && c <= 70) || (c >= 97 && c <= 102)",
        "bindigits": "c == 48 || c == 49",
        "octdigits": "c >= 48 && c <= 55",
        "newlines": "c == 10",
        "tabs": "c == 9",
        "uppercase_letters": "c >= 65 && c <= 90",
        "lowercase_letters": "c >= 97 && c <= 122",
    }
    for key, cond in cls_conds.items():
        add(f"count_{key}", "i64", "str s", """
            i64 cnt = 0
            i64 i = 0
            while (i < len(s)) { i32 c = s[i]; if (__COND__) { cnt++ } i++ }
            return cnt
        """.replace("__COND__", cond))
        add(f"first_{key}_index", "i64", "str s", """
            i64 i = 0
            while (i < len(s)) { i32 c = s[i]; if (__COND__) { return i } i++ }
            return -1
        """.replace("__COND__", cond))
        add(f"last_{key}_index", "i64", "str s", """
            i64 i = len(s) - 1
            while (i >= 0) { i32 c = s[i]; if (__COND__) { return i } i-- }
            return -1
        """.replace("__COND__", cond))
        add(f"nth_{key}_index", "i64", "str s, i64 k", """
            i64 seen = 0
            i64 i = 0
            while (i < len(s)) {
                i32 c = s[i]
                if (__COND__) { if (seen == k) { return i } seen++ }
                i++
            }
            return -1
        """.replace("__COND__", cond))
        add(f"has_{key}", "i32", "str s", """
            i64 i = 0
            while (i < len(s)) { i32 c = s[i]; if (__COND__) { return 1 } i++ }
            return 0
        """.replace("__COND__", cond))
        add(f"remove_{key}_chars", "str", "str s", """
            str r = ""
            i64 i = 0
            while (i < len(s)) { i32 c = s[i]; if (!(__COND__)) { r = r + chr(c) } i++ }
            return r
        """.replace("__COND__", cond))
        add(f"keep_{key}_chars", "str", "str s", """
            str r = ""
            i64 i = 0
            while (i < len(s)) { i32 c = s[i]; if (__COND__) { r = r + chr(c) } i++ }
            return r
        """.replace("__COND__", cond))

    vowel_cond = "c == 97 || c == 101 || c == 105 || c == 111 || c == 117 || c == 65 || c == 69 || c == 73 || c == 79 || c == 85"
    cons_cond = "((c >= 65 && c <= 90) || (c >= 97 && c <= 122)) && !(" + vowel_cond + ")"
    add("first_vowel_index", "i64", "str s", """
        i64 i = 0
        while (i < len(s)) { i32 c = s[i]; if (__COND__) { return i } i++ }
        return -1
    """.replace("__COND__", vowel_cond))
    add("last_vowel_index", "i64", "str s", """
        i64 i = len(s) - 1
        while (i >= 0) { i32 c = s[i]; if (__COND__) { return i } i-- }
        return -1
    """.replace("__COND__", vowel_cond))
    add("first_consonant_index", "i64", "str s", """
        i64 i = 0
        while (i < len(s)) { i32 c = s[i]; if (__COND__) { return i } i++ }
        return -1
    """.replace("__COND__", cons_cond))
    add("last_consonant_index", "i64", "str s", """
        i64 i = len(s) - 1
        while (i >= 0) { i32 c = s[i]; if (__COND__) { return i } i-- }
        return -1
    """.replace("__COND__", cons_cond))
    add("remove_vowels", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) { i32 c = s[i]; if (!(__COND__)) { r = r + chr(c) } i++ }
        return r
    """.replace("__COND__", vowel_cond))
    add("remove_consonants", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) { i32 c = s[i]; if (!(__COND__)) { r = r + chr(c) } i++ }
        return r
    """.replace("__COND__", cons_cond))
    add("reverse_vowels", "str", "str s", """
        dyn i32[] vs
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (__COND__) { push(vs, c) }
            i++
        }
        str r = ""
        i64 j = len(vs) - 1
        i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (__COND__) { r = r + chr(vs[j]); j-- } else { r = r + chr(c) }
            i++
        }
        return r
    """.replace("__COND__", vowel_cond))
    add("vowels_to_upper", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) { i32 c = s[i]; if (__COND__) { r = r + chr(str_upper_code(c)) } else { r = r + chr(c) } i++ }
        return r
    """.replace("__COND__", vowel_cond))

    # --- пробеги / частоты символов ---
    add("count_same_adjacent_pairs", "i64", "str s", """
        i64 cnt = 0
        i64 i = 1
        while (i < len(s)) { if (s[i] == s[i - 1]) { cnt++ } i++ }
        return cnt
    """)
    add("count_char_runs", "i64", "str s", """
        if (len(s) == 0) { return 0 }
        i64 runs = 1
        i64 i = 1
        while (i < len(s)) { if (s[i] != s[i - 1]) { runs++ } i++ }
        return runs
    """)
    add("longest_char_run_len", "i64", "str s", """
        if (len(s) == 0) { return 0 }
        i64 best = 1
        i64 cur = 1
        i64 i = 1
        while (i < len(s)) {
            if (s[i] == s[i - 1]) { cur++ } else { cur = 1 }
            if (cur > best) { best = cur }
            i++
        }
        return best
    """)
    add("most_frequent_char", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        i32 best = s[0]
        i64 bc = 0
        i64 i = 0
        while (i < len(s)) {
            i64 c = str_count_char(s, s[i])
            if (c > bc) { bc = c; best = s[i] }
            i++
        }
        return best
    """)
    add("rarest_char", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        i32 best = s[0]
        i64 bc = len(s) + 1
        i64 i = 0
        while (i < len(s)) {
            i64 c = str_count_char(s, s[i])
            if (c < bc) { bc = c; best = s[i] }
            i++
        }
        return best
    """)
    add("count_distinct_words", "i64", "str s", """
        dyn str[] w = str_words(s)
        return len(strarr_dedupe(w))
    """)
    add("longest_consecutive_letters_len", "i64", "str s", """
        i64 best = 0
        i64 cur = 0
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if ((c >= 65 && c <= 90) || (c >= 97 && c <= 122)) { cur++ } else { cur = 0 }
            if (cur > best) { best = cur }
            i++
        }
        return best
    """)
    add("longest_consecutive_digits_len", "i64", "str s", """
        i64 best = 0
        i64 cur = 0
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (c >= 48 && c <= 57) { cur++ } else { cur = 0 }
            if (cur > best) { best = cur }
            i++
        }
        return best
    """)
    add("count_words_of_len", "i64", "str s, i64 n", """
        dyn str[] w = str_words(s)
        i64 c = 0
        i64 i = 0
        while (i < len(w)) { if (len(w[i]) == n) { c++ } i++ }
        return c
    """)
    add("first_word_of_len", "str", "str s, i64 n", """
        dyn str[] w = str_words(s)
        i64 i = 0
        while (i < len(w)) { if (len(w[i]) == n) { return w[i] } i++ }
        return ""
    """)

    # --- предикаты ---
    add("is_mixed_case", "i32", "str s", """
        if (str_count_upper(s) > 0 && str_count_lower(s) > 0) { return 1 }
        return 0
    """)
    add("is_all_hex_str", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (!((c >= 48 && c <= 57) || (c >= 65 && c <= 70) || (c >= 97 && c <= 102))) { return 0 }
            i++
        }
        return 1
    """)
    add("is_all_binary_str", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        i64 i = 0
        while (i < len(s)) { if (s[i] != 48 && s[i] != 49) { return 0 } i++ }
        return 1
    """)
    add("is_all_octal_str", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        i64 i = 0
        while (i < len(s)) { if (s[i] < 48 || s[i] > 55) { return 0 } i++ }
        return 1
    """)
    add("is_unsigned_decimal_str", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        i64 i = 0
        while (i < len(s)) { if (s[i] < 48 || s[i] > 57) { return 0 } i++ }
        return 1
    """)
    add("is_valid_username", "i32", "str s", """
        if (len(s) < 3 || len(s) > 24) { return 0 }
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (!((c >= 65 && c <= 90) || (c >= 97 && c <= 122) || (c >= 48 && c <= 57) || c == 95)) { return 0 }
            i++
        }
        return 1
    """)
    add("is_valid_slug_str", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        if (s[0] == 45 || s[len(s) - 1] == 45) { return 0 }
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (!((c >= 97 && c <= 122) || (c >= 48 && c <= 57) || c == 45)) { return 0 }
            if (c == 45 && i + 1 < len(s) && s[i + 1] == 45) { return 0 }
            i++
        }
        return 1
    """)
    add("is_ascii_str", "i32", "str s", """
        i64 i = 0
        while (i < len(s)) { if (s[i] < 0 || s[i] > 127) { return 0 } i++ }
        return 1
    """)
    add("is_printable_ascii_str", "i32", "str s", """
        i64 i = 0
        while (i < len(s)) { if (s[i] < 32 || s[i] > 126) { return 0 } i++ }
        return 1
    """)
    add("is_valid_port_str", "i32", "str s", """
        if (str_is_unsigned_decimal_str(s) == 0) { return 0 }
        i64 v = str_to_int_base_i64(s, 10)
        if (v < 1 || v > 65535) { return 0 }
        return 1
    """)
    add("is_valid_ipv6_simple", "i32", "str s", """
        if (len(s) == 0) { return 0 }
        dyn str[] parts = str_split_by_char(s, 58)
        if (len(parts) < 2 || len(parts) > 8) { return 0 }
        i64 i = 0
        while (i < len(parts)) {
            if (len(parts[i]) == 0 || len(parts[i]) > 4) { return 0 }
            if (str_is_all_hex_str(parts[i]) == 0) { return 0 }
            i++
        }
        return 1
    """)

    # --- вставки / вырезания / повороты ---
    add("insert_at", "str", "str s, i64 pos, str ins", """
        if (pos < 0) { pos = 0 }
        if (pos > len(s)) { pos = len(s) }
        return str_slice(s, 0, pos) + ins + str_slice(s, pos, len(s))
    """)
    add("delete_range", "str", "str s, i64 a, i64 b", """
        if (a < 0) { a = 0 }
        if (b > len(s)) { b = len(s) }
        if (b <= a) { return s }
        return str_slice(s, 0, a) + str_slice(s, b, len(s))
    """)
    add("replace_range", "str", "str s, i64 a, i64 b, str repl", """
        if (a < 0) { a = 0 }
        if (b > len(s)) { b = len(s) }
        if (b < a) { b = a }
        return str_slice(s, 0, a) + repl + str_slice(s, b, len(s))
    """)
    add("rotate_left", "str", "str s, i64 k", """
        i64 n = len(s)
        if (n == 0) { return s }
        i64 sh = k % n
        if (sh < 0) { sh += n }
        return str_slice(s, sh, n) + str_slice(s, 0, sh)
    """)
    add("rotate_right", "str", "str s, i64 k", """
        return str_rotate_left(s, -k)
    """)
    add("sort_chars_asc", "str", "str s", """
        dyn i32[] codes = str_to_codes(s)
        i64 n = len(codes)
        i64 i = 0
        while (i < n) {
            i64 j = 0
            while (j + 1 < n - i) {
                if (codes[j] > codes[j + 1]) { i32 t = codes[j]; codes[j] = codes[j + 1]; codes[j + 1] = t }
                j++
            }
            i++
        }
        return str_from_codes(codes)
    """)
    add("sort_chars_desc", "str", "str s", """
        dyn i32[] codes = str_to_codes(s)
        i64 n = len(codes)
        i64 i = 0
        while (i < n) {
            i64 j = 0
            while (j + 1 < n - i) {
                if (codes[j] < codes[j + 1]) { i32 t = codes[j]; codes[j] = codes[j + 1]; codes[j + 1] = t }
                j++
            }
            i++
        }
        return str_from_codes(codes)
    """)
    add("dedupe_chars", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            if (str_index_char(r, s[i]) < 0) { r = r + chr(s[i]) }
            i++
        }
        return r
    """)
    add("remove_all_spaces", "str", "str s", """
        return str_remove_spaces_chars(s)
    """)
    add("remove_all_ws", "str", "str s", """
        return str_remove_spaces_chars(s)
    """)
    add("repeat_with_sep", "str", "str s, str sep, i64 n", """
        str r = ""
        i64 i = 0
        while (i < n) {
            if (i > 0) { r = r + sep }
            r = r + s
            i++
        }
        return r
    """)
    add("insert_sep_between_chars", "str", "str s, str sep", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            if (i > 0) { r = r + sep }
            r = r + chr(s[i])
            i++
        }
        return r
    """)
    add("swap_adjacent_chars", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            if (i + 1 < len(s)) { r = r + chr(s[i + 1]) + chr(s[i]); i += 2 } else { r = r + chr(s[i]); i++ }
        }
        return r
    """)
    add("duplicate_each_char", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) { r = r + chr(s[i]) + chr(s[i]); i++ }
        return r
    """)
    add("shuffle_chars_seed", "str", "str s, i64 seed", """
        dyn i32[] codes = str_to_codes(s)
        dyn i64[] box = rng_create(seed)
        i64 i = len(codes) - 1
        while (i > 0) {
            i64 j = rng_int(box, 0, i)
            i32 t = codes[i]
            codes[i] = codes[j]
            codes[j] = t
            i--
        }
        return str_from_codes(codes)
    """)
    add("add_byte", "str", "str s, i32 k", """
        dyn i32[] codes = str_to_codes(s)
        i64 i = 0
        while (i < len(codes)) { codes[i] = pmod(codes[i] + k, 256); i++ }
        return str_from_codes(codes)
    """)
    add("sub_byte", "str", "str s, i32 k", """
        return str_add_byte(s, -k)
    """)
    add("atbash", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (c >= 65 && c <= 90) { r = r + chr(155 - c) } elif (c >= 97 && c <= 122) { r = r + chr(219 - c) } else { r = r + chr(c) }
            i++
        }
        return r
    """)

    # --- регистры / слова-токены ---
    def token_case_body(mode):
        return """
            str r = ""
            i64 i = 0
            i64 n = len(s)
            i32 firsttok = 1
            while (i < n) {
                while (i < n) { i32 cc = s[i]; if ((cc >= 65 && cc <= 90) || (cc >= 97 && cc <= 122) || (cc >= 48 && cc <= 57)) { break } i++ }
                i64 j = i
                while (j < n) { i32 cc = s[j]; if (!((cc >= 65 && cc <= 90) || (cc >= 97 && cc <= 122) || (cc >= 48 && cc <= 57))) { break } j++ }
                if (j > i) {
                    if (firsttok == 0) { r = r + "__SEP__" }
                    firsttok = 0
                    i64 t = i
                    i32 first = 1
                    while (t < j) {
                        i32 c = s[t]
                        __MAP__
                        t++
                    }
                }
                i = j
            }
            return r
        """
    add("to_kebab", "str", "str s", token_case_body("k").replace("__SEP__", "-").replace("__MAP__", "r = r + chr(str_lower_code(c))"))
    add("to_pascal", "str", "str s", token_case_body("p").replace("__SEP__", "").replace("__MAP__", "if (first == 1) { r = r + chr(str_upper_code(c)); first = 0 } else { r = r + chr(str_lower_code(c)) }"))
    add("to_screaming_snake", "str", "str s", token_case_body("s").replace("__SEP__", "_").replace("__MAP__", "r = r + chr(str_upper_code(c))"))
    add("to_train_case", "str", "str s", token_case_body("t").replace("__SEP__", "-").replace("__MAP__", "if (first == 1) { r = r + chr(str_upper_code(c)); first = 0 } else { r = r + chr(str_lower_code(c)) }"))
    add("sentence_case", "str", "str s", """
        str r = ""
        i32 cap = 1
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if ((c >= 65 && c <= 90) || (c >= 97 && c <= 122)) {
                if (cap == 1) { r = r + chr(str_upper_code(c)) } else { r = r + chr(str_lower_code(c)) }
                cap = 0
            } else {
                r = r + chr(c)
                if (c == 46 || c == 33 || c == 63) { cap = 1 }
            }
            i++
        }
        return r
    """)
    add("swap_first_case", "str", "str s", """
        if (len(s) == 0) { return s }
        i32 c = s[0]
        if (c >= 65 && c <= 90) { return chr(str_lower_code(c)) + str_drop(s, 1) }
        if (c >= 97 && c <= 122) { return chr(str_upper_code(c)) + str_drop(s, 1) }
        return s
    """)
    add("initials", "str", "str s", """
        dyn str[] w = str_words(s)
        str r = ""
        i64 i = 0
        while (i < len(w)) {
            if (len(w[i]) > 0) { r = r + chr(str_upper_code(w[i][0])) }
            i++
        }
        return r
    """)
    add("sort_words", "str", "str s", """
        dyn str[] w = str_words(s)
        dyn str[] u = strarr_sorted_copy(w)
        return str_join(u, " ")
    """)
    add("unique_words", "str", "str s", """
        dyn str[] w = str_words(s)
        dyn str[] u = strarr_dedupe(w)
        return str_join(u, " ")
    """)
    add("word_count_pairs", "str", "str s", """
        dyn str[] w = str_words(s)
        dyn str[] u = strarr_dedupe(w)
        str r = ""
        i64 i = 0
        while (i < len(u)) {
            i64 c = 0
            i64 j = 0
            while (j < len(w)) { if (str_cmp(w[j], u[i]) == 0) { c++ } j++ }
            if (i > 0) { r = r + "," }
            r = r + u[i] + "=" + int_to_base_str_i64(c, 10)
            i++
        }
        return r
    """)
    add("reverse_each_word", "str", "str s", """
        str r = ""
        i64 i = 0
        i64 n = len(s)
        while (i < n) {
            i32 c = s[i]
            if (c == 32 || c == 9 || c == 10 || c == 13) {
                r = r + chr(c)
                i++
            } else {
                i64 j = i
                while (j < n) { i32 cc = s[j]; if (cc == 32 || cc == 9 || cc == 10 || cc == 13) { break } j++ }
                i64 t = j - 1
                while (t >= i) { r = r + chr(s[t]); t-- }
                i = j
            }
        }
        return r
    """)
    add("rotate_words_left", "str", "str s, i64 k", """
        dyn str[] w = str_words(s)
        i64 n = len(w)
        if (n == 0) { return "" }
        i64 sh = k % n
        if (sh < 0) { sh += n }
        dyn str[] out
        i64 i = 0
        while (i < n) { push(out, w[(i + sh) % n]); i++ }
        return str_join(out, " ")
    """)
    add("wrap_words", "str", "str s, i64 width", """
        if (width <= 0) { return s }
        dyn str[] w = str_words(s)
        dyn str[] lines
        str cur = ""
        i64 i = 0
        while (i < len(w)) {
            if (len(cur) == 0) {
                cur = w[i]
            } elif (len(cur) + 1 + len(w[i]) <= width) {
                cur = cur + " " + w[i]
            } else {
                push(lines, cur)
                cur = w[i]
            }
            i++
        }
        if (len(cur) > 0) { push(lines, cur) }
        return strarr_join_plain(lines, chr(10))
    """)
    add("indent_lines", "str", "str s, str prefix", """
        dyn str[] lines = str_lines(s)
        dyn str[] out
        i64 i = 0
        while (i < len(lines)) { push(out, prefix + lines[i]); i++ }
        return strarr_join_plain(out, chr(10))
    """)
    add("strip_tags", "str", "str s", """
        str r = ""
        i32 intag = 0
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (intag == 1) {
                if (c == 62) { intag = 0 }
            } elif (c == 60) {
                intag = 1
            } else {
                r = r + chr(c)
            }
            i++
        }
        return r
    """)
    add("html_escape", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (c == 38) { r = r + "&amp;" } elif (c == 60) { r = r + "&lt;" } elif (c == 62) { r = r + "&gt;" }
            elif (c == 34) { r = r + "&quot;" } elif (c == 39) { r = r + "&#39;" } else { r = r + chr(c) }
            i++
        }
        return r
    """)
    add("html_unescape", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            if (s[i] == 38) {
                i64 j = i + 1
                while (j < len(s) && s[j] != 59 && j - i <= 8) { j++ }
                if (j < len(s) && s[j] == 59) {
                    str ent = str_slice(s, i + 1, j)
                    if (str_cmp(ent, "amp") == 0) { r = r + "&" } elif (str_cmp(ent, "lt") == 0) { r = r + "<" }
                    elif (str_cmp(ent, "gt") == 0) { r = r + ">" } elif (str_cmp(ent, "quot") == 0) { r = r + chr(34) }
                    elif (str_cmp(ent, "apos") == 0 || str_cmp(ent, "#39") == 0) { r = r + chr(39) }
                    else { r = r + str_slice(s, i, j + 1) }
                    i = j + 1
                } else { r = r + "&"; i++ }
            } else {
                r = r + chr(s[i])
                i++
            }
        }
        return r
    """)
    add("escape_regex", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (c == 92 || c == 46 || c == 94 || c == 36 || c == 124 || c == 63 || c == 42 || c == 43 || c == 40 || c == 41 || c == 91 || c == 93 || c == 123 || c == 125) {
                r = r + chr(92)
            }
            r = r + chr(c)
            i++
        }
        return r
    """)
    add("truncate_ellipsis", "str", "str s, i64 n", """
        if (len(s) <= n) { return s }
        if (n < 4) { return str_take(s, n) }
        return str_take(s, n - 3) + "..."
    """)
    add("truncate_middle", "str", "str s, i64 n", """
        if (len(s) <= n) { return s }
        if (n < 5) { return str_take(s, n) }
        i64 left = (n - 3) / 2
        i64 right = n - 3 - left
        return str_take(s, left) + "..." + str_drop(s, len(s) - right)
    """)

    # --- поиск / разбиения ---
    add("find_all_indices", "dyn i64[]", "str s, str pat", """
        dyn i64[] out
        i64 m = len(pat)
        if (m == 0) { return out }
        i64 i = 0
        while (i + m <= len(s)) {
            if (str_cmp(str_slice(s, i, i + m), pat) == 0) { push(out, i) }
            i++
        }
        return out
    """)
    add("nth_occurrence_index", "i64", "str s, str pat, i64 k", """
        dyn i64[] idx = str_find_all_indices(s, pat)
        if (k < 0 || k >= len(idx)) { return -1 }
        return idx[k]
    """)
    add("index_of_from", "i64", "str s, str sub, i64 start", """
        if (start < 0) { start = 0 }
        i64 i = start
        while (i < len(s)) {
            if (str_starts_with_at(s, i, sub) == 1) { return i }
            i++
        }
        return -1
    """)
    add("kmp_prefix_function", "dyn i64[]", "str s", """
        dyn i64[] pi
        i64 n = len(s)
        i64 i = 0
        while (i < n) { push(pi, 0); i++ }
        i = 1
        i64 lenp = 0
        while (i < n) {
            if (s[i] == s[lenp]) {
                lenp++
                pi[i] = lenp
                i++
            } elif (lenp != 0) {
                lenp = pi[lenp - 1]
            } else {
                pi[i] = 0
                i++
            }
        }
        return pi
    """)
    add("split_by_char", "dyn str[]", "str s, i32 delim", """
        dyn str[] out
        str cur = ""
        i64 i = 0
        while (i < len(s)) {
            if (s[i] == delim) { push(out, cur); cur = "" } else { cur = cur + chr(s[i]) }
            i++
        }
        push(out, cur)
        return out
    """)
    add("split_by_newline", "dyn str[]", "str s", """
        return str_split_by_char(s, 10)
    """)
    add("split_by_tab", "dyn str[]", "str s", """
        return str_split_by_char(s, 9)
    """)
    add("split_by_comma", "dyn str[]", "str s", """
        return str_split_by_char(s, 44)
    """)
    add("replace_nth_occurrence", "str", "str s, str from_v, str to_v, i64 k", """
        i64 idx = str_nth_occurrence_index(s, from_v, k)
        if (idx < 0) { return s }
        return str_slice(s, 0, idx) + to_v + str_slice(s, idx + len(from_v), len(s))
    """)
    add("strip_prefix_repeat", "str", "str s, str p", """
        str r = s
        while (len(p) > 0 && str_starts_with(r, p) == 1) { r = str_drop(r, len(p)) }
        return r
    """)
    add("strip_suffix_repeat", "str", "str s, str p", """
        str r = s
        while (len(p) > 0 && str_ends_with(r, p) == 1) { r = str_drop_last(r, len(p)) }
        return r
    """)
    add("hamming_distance", "i64", "str a, str b", """
        i64 n = len(a)
        if (len(b) > n) { n = len(b) }
        i64 d = 0
        i64 i = 0
        while (i < n) {
            i32 ca = 0
            i32 cb = 0
            if (i < len(a)) { ca = a[i] }
            if (i < len(b)) { cb = b[i] }
            if (ca != cb) { d++ }
            i++
        }
        return d
    """)
    add("longest_k_distinct_substr_len", "i64", "str s, i64 k", """
        if (k <= 0) { return 0 }
        i64 best = 0
        i64 n = len(s)
        i64 a = 0
        while (a < n) {
            dyn i32[] seen
            i64 b = a
            while (b < n) {
                i32 c = s[b]
                i32 found = 0
                i64 t = 0
                while (t < len(seen)) { if (seen[t] == c) { found = 1 } t++ }
                if (found == 0) {
                    if (len(seen) >= k) { break }
                    push(seen, c)
                }
                b++
                if (b - a > best) { best = b - a }
            }
            a++
        }
        return best
    """)
    add("is_palindrome_ci", "i32", "str s", """
        str t = str_to_codes(s).__dummy__ if False else s
        return str_is_palindrome(s)
    """.replace('str t = str_to_codes(s).__dummy__ if False else s\n        ', ""))

    # --- Морзе ---
    morse_table = {
        'a': ".-", 'b': "-...", 'c': "-.-.", 'd': "-..", 'e': ".", 'f': "..-.", 'g': "--.", 'h': "....",
        'i': "..", 'j': ".---", 'k': "-.-", 'l': ".-..", 'm': "--", 'n': "-.", 'o': "---", 'p': ".--.",
        'q': "--.-", 'r': ".-.", 's': "...", 't': "-", 'u': "..-", 'v': "...-", 'w': ".--", 'x': "-..-",
        'y': "-.--", 'z': "--..", '0': "-----", '1': ".----", '2': "..---", '3': "...--", '4': "....-",
        '5': ".....", '6': "-....", '7': "--...", '8': "---..", '9': "----.",
    }
    enc_chain = "        i64 i2 = 0"
    parts = []
    parts.append('            str code = ""')
    first = True
    for ch, code in morse_table.items():
        kw = "if" if first else "elif"
        first = False
        parts.append(f'            {kw} (c == {ord(ch) if ch.isalpha() else ord(ch)}) {{ code = "{code}" }}')
    # верхний регистр сводим к нижнему перед сравнением
    enc_chain = "\n".join(parts)
    add("morse_encode", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (c >= 65 && c <= 90) { c += 32 }
            if (c == 32) {
                r = r + "/ "
            } else {
__CHAIN__
                if (len(code) > 0) { r = r + code + " " }
            }
            i++
        }
        if (len(r) > 0 && r[len(r) - 1] == 32) { r = str_drop_last(r, 1) }
        return r
    """.replace("__CHAIN__", enc_chain))
    dec_parts = []
    first = True
    for ch, code in morse_table.items():
        kw = "if" if first else "elif"
        first = False
        outch = ch.upper() if ch.isalpha() else ch
        dec_parts.append(f'            {kw} (str_cmp(tok, "{code}") == 0) {{ r = r + "{outch}" }}')
    dec_chain = "\n".join(dec_parts)
    add("morse_decode", "str", "str s", """
        dyn str[] toks = str_words(s)
        str r = ""
        i64 i = 0
        while (i < len(toks)) {
            str tok = toks[i]
            if (str_cmp(tok, "/") == 0) {
                r = r + " "
            } else {
__CHAIN__
            }
            i++
        }
        return r
    """.replace("__CHAIN__", dec_chain))
    add("is_palindrome_ignore_case", "i32", "str s", """
        i64 i = 0
        i64 j = len(s) - 1
        while (i < j) {
            if (str_lower_code(s[i]) != str_lower_code(s[j])) { return 0 }
            i++
            j--
        }
        return 1
    """)
    add("is_palindrome_alnum", "i32", "str s", """
        str t = str_keep_alnum_chars(s)
        i64 a = 0
        i64 b = len(t) - 1
        while (a < b) {
            if (str_lower_code(t[a]) != str_lower_code(t[b])) { return 0 }
            a++
            b--
        }
        return 1
    """)
    add("longest_palindromic_prefix_len", "i64", "str s", """
        i64 n = len(s)
        i64 L = n
        while (L > 0) {
            if (str_is_palindrome(str_slice(s, 0, L)) == 1) { return L }
            L--
        }
        return 0
    """)

    # --- римские числа ---
    fn("roman_char_value_i32", "i64 roman_char_value_i32(i32 c)", """
        if (c == 73) { return 1 }
        if (c == 86) { return 5 }
        if (c == 88) { return 10 }
        if (c == 76) { return 50 }
        if (c == 67) { return 100 }
        if (c == 68) { return 500 }
        if (c == 77) { return 1000 }
        return 0
    """)
    fn("int_to_roman_str", "str int_to_roman_str(i64 n)", """
        if (n <= 0 || n > 3999) { return "" }
        dyn i64[] vals = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
        dyn str[] syms = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
        str r = ""
        i64 i = 0
        while (i < len(vals)) {
            while (n >= vals[i]) { r = r + syms[i]; n -= vals[i] }
            i++
        }
        return r
    """)
    fn("roman_str_to_int", "i64 roman_str_to_int(str s)", """
        if (len(s) == 0) { return -1 }
        i64 total = 0
        i64 i = 0
        while (i < len(s)) {
            i64 v = roman_char_value_i32(s[i])
            if (v == 0) { return -1 }
            if (i + 1 < len(s)) {
                i64 nx = roman_char_value_i32(s[i + 1])
                if (nx == 0) { return -1 }
                if (v < nx) { total -= v } else { total += v }
            } else {
                total += v
            }
            i++
        }
        return total
    """)

    # --- url-формы / base64url / csv / semver / ipv4 / длительности ---
    add("base64url_encode", "str", "str s", """
        str b = str_base64_encode(s)
        str r = ""
        i64 i = 0
        while (i < len(b)) {
            i32 c = b[i]
            if (c == 43) { r = r + "-" } elif (c == 47) { r = r + "_" } elif (c == 61) { } else { r = r + chr(c) }
            i++
        }
        return r
    """)
    add("base64url_decode", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if (c == 45) { r = r + "+" } elif (c == 95) { r = r + "/" } else { r = r + chr(c) }
            i++
        }
        while (len(r) % 4 != 0) { r = r + "=" }
        return str_base64_decode(r)
    """)
    add("form_url_encode", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) {
            i32 c = s[i]
            if ((c >= 65 && c <= 90) || (c >= 97 && c <= 122) || (c >= 48 && c <= 57) || c == 45 || c == 95 || c == 46 || c == 126) {
                r = r + chr(c)
            } elif (c == 32) {
                r = r + "+"
            } else {
                r = r + "%" + str_hex(c)
            }
            i++
        }
        return r
    """)
    add("form_url_decode", "str", "str s", """
        str r = ""
        i64 i = 0
        while (i < len(s)) { if (s[i] == 43) { r = r + " " } else { r = r + chr(s[i]) } i++ }
        return str_percent_decode(r)
    """)
    add("csv_join_fields", "str", "dyn str[] fields", """
        str r = ""
        i64 i = 0
        while (i < len(fields)) {
            if (i > 0) { r = r + "," }
            str f = fields[i]
            if (str_contains(f, ",") == 1 || str_contains(f, chr(34)) == 1 || str_contains(f, chr(10)) == 1) {
                r = r + chr(34)
                i64 j = 0
                while (j < len(f)) {
                    if (f[j] == 34) { r = r + chr(34) }
                    r = r + chr(f[j])
                    j++
                }
                r = r + chr(34)
            } else {
                r = r + f
            }
            i++
        }
        return r
    """)
    add("csv_escape_field", "str", "str f", """
        dyn str[] one
        push(one, f)
        return str_csv_join_fields(one)
    """)
    add("parse_semver", "dyn i64[]", "str s", """
        dyn str[] parts = str_split_by_char(s, 46)
        dyn i64[] out
        if (len(parts) != 3) { return out }
        i64 i = 0
        while (i < 3) {
            if (str_is_unsigned_decimal_str(parts[i]) == 0) { return out }
            push(out, str_to_int_base_i64(parts[i], 10))
            i++
        }
        return out
    """)
    add("compare_semver", "i64", "str a, str b", """
        dyn i64[] va = str_parse_semver(a)
        dyn i64[] vb = str_parse_semver(b)
        if (len(va) != 3 || len(vb) != 3) { return 0 }
        i64 i = 0
        while (i < 3) {
            if (va[i] < vb[i]) { return -1 }
            if (va[i] > vb[i]) { return 1 }
            i++
        }
        return 0
    """)
    add("ipv4_octets", "dyn i64[]", "str s", """
        dyn i64[] out
        if (str_is_valid_ipv4(s) == 0) { return out }
        dyn str[] parts = str_split_by_char(s, 46)
        i64 i = 0
        while (i < len(parts)) { push(out, str_to_int_base_i64(parts[i], 10)); i++ }
        return out
    """)
    add("ipv4_is_loopback", "i32", "str s", """
        dyn i64[] o = str_ipv4_octets(s)
        if (len(o) != 4) { return 0 }
        if (o[0] == 127) { return 1 }
        return 0
    """)
    add("ipv4_is_private", "i32", "str s", """
        dyn i64[] o = str_ipv4_octets(s)
        if (len(o) != 4) { return 0 }
        if (o[0] == 10) { return 1 }
        if (o[0] == 172 && o[1] >= 16 && o[1] <= 31) { return 1 }
        if (o[0] == 192 && o[1] == 168) { return 1 }
        return 0
    """)
    add("format_duration_hms", "str", "i64 sec", """
        if (sec < 0) { sec = 0 }
        i64 h = sec / 3600
        i64 m = (sec % 3600) / 60
        i64 ss = sec % 60
        return format_int_pad(h, 2) + ":" + format_int_pad(m, 2) + ":" + format_int_pad(ss, 2)
    """)
    add("format_duration_days", "str", "i64 sec", """
        if (sec < 0) { sec = 0 }
        i64 d = sec / 86400
        return int_to_base_str_i64(d, 10) + "d " + str_format_duration_hms(sec % 86400)
    """)


str_family_new()


# ============================ СКАЛЯРЫ-4 (теория чисел) ============================
def scalar_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)

    # --- базовые целочисленные операции ---
    add("gcd2_i64", "i64", "i64 a, i64 b", """
        if (a < 0) { a = -a }
        if (b < 0) { b = -b }
        while (b != 0) { i64 t = a % b; a = b; b = t }
        return a
    """)
    add("lcm2_i64", "i64", "i64 a, i64 b", """
        if (a == 0 || b == 0) { return 0 }
        i64 g = gcd2_i64(a, b)
        i64 r = (a / g) * b
        if (r < 0) { r = -r }
        return r
    """)
    add("factorial_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        i64 r = 1
        i64 i = 2
        while (i <= n) { r *= i; i++ }
        return r
    """)
    add("multifactorial_i64", "i64", "i64 n, i64 k", """
        if (k <= 0) { return 0 }
        if (n < 0) { return 0 }
        i64 r = 1
        i64 m = n
        while (m > 0) { r *= m; m -= k }
        return r
    """)
    add("primorial_i64", "i64", "i64 n", """
        i64 r = 1
        i64 i = 2
        while (i <= n) { if (num_is_prime(i) == 1) { r *= i } i++ }
        return r
    """)
    add("pow_limit_i64", "i64", "i64 base, i64 exp, i64 limit", """
        if (exp < 0) { return 0 }
        if (base == 1) { return 1 }
        if (base == 0) { if (exp == 0) { return 1 } return 0 }
        i64 r = 1
        i64 i = 0
        i64 b = base
        if (b < 0) { b = -b }
        while (i < exp) {
            if (r > limit / b) { return limit + 1 }
            r *= b
            i++
        }
        if (base < 0 && exp % 2 != 0) { r = -r }
        return r
    """)
    add("isqrt_i64", "i64", "i64 n", """
        if (n < 0) { return -1 }
        if (n < 2) { return n }
        i64 lo = 1
        i64 hi = n
        if (hi > 3037000500) { hi = 3037000500 }
        while (lo < hi) {
            i64 mid = lo + (hi - lo + 1) / 2
            if (mid <= n / mid) { lo = mid } else { hi = mid - 1 }
        }
        return lo
    """)
    add("int_nth_root_i64", "i64", "i64 n, i64 k", """
        if (k <= 0) { return -1 }
        if (n < 0) { return -1 }
        if (k == 1) { return n }
        if (n < 2) { return n }
        i64 lo = 1
        i64 hi = n
        if (hi > 1000000000) { hi = 1000000000 }
        while (lo < hi) {
            i64 mid = lo + (hi - lo + 1) / 2
            i64 p = pow_limit_i64(mid, k, n)
            if (p <= n) { lo = mid } else { hi = mid - 1 }
        }
        return lo
    """)
    add("is_perfect_power_i64", "i32", "i64 n", """
        if (n < 4) { return 0 }
        i64 e = 2
        while (e <= 60) {
            i64 r = int_nth_root_i64(n, e)
            if (r >= 2 && pow_limit_i64(r, e, n) == n) { return 1 }
            if (e > 60) { break }
            if (pow_limit_i64(2, e, n) > n) { break }
            e++
        }
        return 0
    """)
    add("perfect_power_parts_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        if (n < 4) { return out }
        i64 e = 60
        while (e >= 2) {
            i64 r = int_nth_root_i64(n, e)
            if (r >= 2 && pow_limit_i64(r, e, n) == n) { push(out, r); push(out, e); return out }
            e--
        }
        return out
    """)
    add("int_log_base_floor_i64", "i64", "i64 n, i64 base", """
        if (base <= 1 || n <= 0) { return -1 }
        i64 c = 0
        i64 m = n
        while (m >= base) { m /= base; c++ }
        return c
    """)
    add("log2_ceil_i64", "i64", "i64 n", """
        if (n <= 1) { return 0 }
        i64 c = 0
        i64 p = 1
        while (p < n) { p *= 2; c++ }
        return c
    """)
    add("fermat_number_i64", "i64", "i64 k", """
        if (k < 0 || k > 5) { return -1 }
        i64 e = 1
        i64 i = 0
        while (i < k) { e *= 2; i++ }
        i64 p = 1
        i = 0
        while (i < e) { p *= 2; i++ }
        return p + 1
    """)
    add("is_fermat_prime_i64", "i32", "i64 n", """
        if (num_is_prime(n) == 0) { return 0 }
        i64 m = n - 1
        if (m <= 0) { return 0 }
        i64 e = 0
        i64 t = m
        while (t > 1) { if (t % 2 != 0) { return 0 } t /= 2; e++ }
        if (e == 0) { return 1 }
        if ((e & (e - 1)) == 0) { return 1 }
        return 0
    """)
    # --- модульная арифметика ---
    add("addmod_i64", "i64", "i64 a, i64 b, i64 mod", """
        if (mod <= 0) { return 0 }
        i64 x = pmod(a, mod)
        i64 y = pmod(b, mod)
        i64 s = x + y
        if (s >= mod) { s -= mod }
        return s
    """)
    add("mulmod_i64", "i64", "i64 a, i64 b, i64 mod", """
        if (mod <= 0) { return 0 }
        i64 x = pmod(a, mod)
        i64 y = pmod(b, mod)
        i64 r = 0
        while (y > 0) {
            if (y % 2 == 1) { r = addmod_i64(r, x, mod) }
            y /= 2
            if (y > 0 || x != 0) { x = addmod_i64(x, x, mod) }
        }
        return r
    """)
    add("powmod_i64", "i64", "i64 base, i64 exp, i64 mod", """
        if (mod <= 0) { return 0 }
        if (exp < 0) { return 0 }
        i64 r = pmod(1, mod)
        i64 b = pmod(base, mod)
        i64 e = exp
        while (e > 0) {
            if (e % 2 == 1) { r = mulmod_i64(r, b, mod) }
            e /= 2
            if (e > 0) { b = mulmod_i64(b, b, mod) }
        }
        return r
    """)
    add("egcd_coeffs_i64", "dyn i64[]", "i64 a, i64 b", """
        dyn i64[] out
        i64 old_r = a
        i64 r = b
        i64 old_s = 1
        i64 s = 0
        i64 old_t = 0
        i64 t = 1
        while (r != 0) {
            i64 q = old_r / r
            i64 tmp = r
            r = old_r - q * r
            old_r = tmp
            tmp = s
            s = old_s - q * s
            old_s = tmp
            tmp = t
            t = old_t - q * t
            old_t = tmp
        }
        push(out, old_r)
        push(out, old_s)
        push(out, old_t)
        return out
    """)
    add("crt_i64", "i64", "i64 r1, i64 m1, i64 r2, i64 m2", """
        if (m1 <= 0 || m2 <= 0) { return -1 }
        i64 a1 = pmod(r1, m1)
        i64 a2 = pmod(r2, m2)
        dyn i64[] eg = egcd_coeffs_i64(m1, m2)
        i64 g = eg[0]
        if (g < 0) { g = -g }
        if (g == 0) { return -1 }
        i64 diff = a2 - a1
        if (pmod(diff, g) != 0) { return -1 }
        i64 lcm = m1 / g * m2
        i64 inv = eg[1]
        i64 m2g = m2 / g
        i64 k = mulmod_i64(pmod(diff / g, m2g), pmod(inv, m2g), m2g)
        i64 x = a1 + m1 * k
        return pmod(x, lcm)
    """)
    add("solve_congruence_i64", "dyn i64[]", "i64 a, i64 b, i64 mod", """
        dyn i64[] out
        if (mod <= 0) { return out }
        i64 aa = pmod(a, mod)
        i64 bb = pmod(b, mod)
        dyn i64[] eg = egcd_coeffs_i64(aa, mod)
        i64 g = eg[0]
        if (g <= 0) { return out }
        if (bb % g != 0) { return out }
        i64 step = mod / g
        i64 x0 = mulmod_i64(eg[1], bb / g, step)
        push(out, x0)
        push(out, step)
        return out
    """)
    add("inv_mod_prime_i64", "i64", "i64 a, i64 p", """
        if (p <= 1) { return -1 }
        if (num_is_prime(p) == 0) { return -1 }
        i64 aa = pmod(a, p)
        if (aa == 0) { return -1 }
        return powmod_i64(aa, p - 2, p)
    """)
    add("factorial_mod_prime_i64", "i64", "i64 n, i64 p", """
        if (p <= 1 || n < 0) { return 0 }
        if (n >= p) { return 0 }
        i64 r = 1
        i64 i = 2
        while (i <= n) { r = mulmod_i64(r, i, p); i++ }
        return r
    """)
    add("wilson_prime_i64", "i32", "i64 p", """
        if (num_is_prime(p) == 0) { return 0 }
        i64 mod = p * p
        i64 r = 1
        i64 i = 2
        while (i < p) { r = mulmod_i64(r, i, mod); i++ }
        if (r == mod - 1) { return 1 }
        return 0
    """)
    add("binomial_mod_prime_i64", "i64", "i64 n, i64 k, i64 p", """
        if (p <= 1 || k < 0 || n < 0) { return 0 }
        if (k > n) { return 0 }
        dyn i64[] fact
        dyn i64[] invfact
        i64 i = 0
        while (i < p) { push(fact, 1); push(invfact, 1); i++ }
        fact[0] = 1
        i = 1
        while (i < p) { fact[i] = mulmod_i64(fact[i - 1], i, p); i++ }
        invfact[p - 1] = inv_mod_prime_i64(fact[p - 1], p)
        i = p - 2
        while (i >= 0) { invfact[i] = mulmod_i64(invfact[i + 1], i + 1, p); i-- }
        i64 res = 1
        i64 nn = n
        i64 kk = k
        while (nn > 0 || kk > 0) {
            i64 ni = nn % p
            i64 ki = kk % p
            if (ki > ni) { return 0 }
            i64 c = fact[ni]
            c = mulmod_i64(c, invfact[ki], p)
            c = mulmod_i64(c, invfact[ni - ki], p)
            res = mulmod_i64(res, c, p)
            nn /= p
            kk /= p
        }
        return res
    """)
    add("sqrt_mod_prime_i64p3", "i64", "i64 a, i64 p", """
        if (p <= 2) { return -1 }
        if (p % 4 != 3) { return -1 }
        i64 aa = pmod(a, p)
        if (aa == 0) { return 0 }
        if (legendre_symbol_i64(aa, p) != 1) { return -1 }
        i64 r = powmod_i64(aa, (p + 1) / 4, p)
        return r
    """)
    add("tonelli_shanks_i64", "i64", "i64 a, i64 p", """
        if (p == 2) { return pmod(a, 2) }
        if (p <= 1) { return -1 }
        i64 aa = pmod(a, p)
        if (aa == 0) { return 0 }
        if (legendre_symbol_i64(aa, p) != 1) { return -1 }
        i64 q = p - 1
        i64 s = 0
        while (q % 2 == 0) { q /= 2; s++ }
        if (s == 1) { return powmod_i64(aa, (p + 1) / 4, p) }
        i64 z = 2
        while (legendre_symbol_i64(z, p) != -1) { z++ }
        i64 c = powmod_i64(z, q, p)
        i64 r = powmod_i64(aa, (q + 1) / 2, p)
        i64 t = powmod_i64(aa, q, p)
        i64 m = s
        while (t != 1) {
            i64 i = 1
            i64 t2 = mulmod_i64(t, t, p)
            while (i < m) {
                if (t2 == 1) { break }
                t2 = mulmod_i64(t2, t2, p)
                i++
            }
            if (i >= m) { return -1 }
            i64 b = c
            i64 j = 0
            while (j < m - i - 1) { b = mulmod_i64(b, b, p); j++ }
            r = mulmod_i64(r, b, p)
            c = mulmod_i64(b, b, p)
            t = mulmod_i64(t, c, p)
            m = i
        }
        return r
    """)
    add("discrete_log_i64", "i64", "i64 g, i64 h, i64 p", """
        if (p <= 1) { return -1 }
        i64 hh = pmod(h, p)
        i64 gg = pmod(g, p)
        if (hh == 1) { return 0 }
        i64 m = isqrt_i64(p) + 1
        dyn i64[] vals
        dyn i64[] idxs
        i64 cur = 1
        i64 j = 0
        while (j < m) { push(vals, cur); push(idxs, j); cur = mulmod_i64(cur, gg, p); j++ }
        i64 factor = powmod_i64(gg, m, p)
        i64 invf = inv_mod_prime_i64(factor, p)
        if (invf < 0) { return -1 }
        i64 cur2 = hh
        i64 i = 0
        while (i < m) {
            i64 t = 0
            while (t < len(vals)) {
                if (vals[t] == cur2) { return idxs[t] + i * m }
                t++
            }
            cur2 = mulmod_i64(cur2, invf, p)
            i++
        }
        return -1
    """)
    add("is_strong_pseudoprime_base_i64", "i32", "i64 n, i64 a", """
        if (n < 2) { return 0 }
        if (n == 2 || n == 3) { return 1 }
        if (n % 2 == 0) { return 0 }
        i64 aa = pmod(a, n)
        if (aa == 0) { return 1 }
        i64 d = n - 1
        i64 r = 0
        while (d % 2 == 0) { d /= 2; r++ }
        i64 x = powmod_i64(aa, d, n)
        if (x == 1 || x == n - 1) { return 1 }
        i64 i = 0
        while (i < r - 1) {
            x = mulmod_i64(x, x, n)
            if (x == n - 1) { return 1 }
            i++
        }
        return 0
    """)
    add("is_pseudoprime_base_i64", "i32", "i64 n, i64 a", """
        if (n < 4) { return 0 }
        if (num_is_prime(n) == 1) { return 0 }
        i64 aa = pmod(a, n)
        if (aa == 0) { return 0 }
        if (powmod_i64(aa, n - 1, n) == 1) { return 1 }
        return 0
    """)
    add("is_euler_pseudoprime_base_i64", "i32", "i64 n, i64 a", """
        if (n < 4 || n % 2 == 0) { return 0 }
        if (num_is_prime(n) == 1) { return 0 }
        i64 aa = pmod(a, n)
        if (aa == 0) { return 0 }
        if (gcd2_i64(aa, n) != 1) { return 0 }
        i64 lhs = powmod_i64(aa, (n - 1) / 2, n)
        i64 rhs = jacobi_symbol_i64(aa, n)
        if (rhs < 0) { rhs += n }
        if (lhs == rhs) { return 1 }
        return 0
    """)
    add("miller_rabin_i64", "i32", "i64 n", """
        if (n < 2) { return 0 }
        dyn i64[] small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        i64 i = 0
        while (i < len(small)) {
            if (n == small[i]) { return 1 }
            if (n % small[i] == 0) { return 0 }
            i++
        }
        dyn i64[] bases = [2, 3, 5, 7, 11, 13, 17]
        i = 0
        while (i < len(bases)) {
            if (bases[i] < n && is_strong_pseudoprime_base_i64(n, bases[i]) == 0) { return 0 }
            i++
        }
        return 1
    """)
    add("is_carmichael_i64", "i32", "i64 n", """
        if (n < 4) { return 0 }
        if (num_is_prime(n) == 1) { return 0 }
        i64 a = 2
        while (a < n) {
            if (gcd2_i64(a, n) == 1) {
                if (powmod_i64(a, n - 1, n) != 1) { return 0 }
            }
            a++
        }
        return 1
    """)
    add("korselt_criterion_i64", "i32", "i64 n", """
        if (n < 4) { return 0 }
        if (num_is_prime(n) == 1) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 i = 0
        while (i < len(fl)) {
            i64 p = fl[i]
            i64 e = fl[i + 1]
            if (e != 1) { return 0 }
            if ((n - 1) % (p - 1) != 0) { return 0 }
            i += 2
        }
        return 1
    """)
    add("order_mod_prime_i64", "i64", "i64 g, i64 p", """
        if (p <= 1) { return -1 }
        if (num_is_prime(p) == 0) { return -1 }
        i64 gg = pmod(g, p)
        if (gg == 0) { return -1 }
        i64 ord = p - 1
        dyn i64[] fl = prime_factors_with_exp_i64(ord)
        i64 i = 0
        while (i < len(fl)) {
            i64 q = fl[i]
            while (ord % q == 0 && powmod_i64(gg, ord / q, p) == 1) { ord /= q }
            i += 2
        }
        return ord
    """)
    add("is_quadratic_residue_prime_i64", "i32", "i64 a, i64 p", """
        if (num_is_prime(p) == 0) { return 0 }
        if (legendre_symbol_i64(pmod(a, p), p) == 1) { return 1 }
        return 0
    """)
    # --- разложение на простые ---
    add("prime_factors_with_exp_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        if (n < 0) { n = -n }
        if (n < 2) { return out }
        i64 m = n
        if (m < 0) { m = -m }
        i64 p = 2
        while (p * p <= m) {
            if (m % p == 0) {
                i64 c = 0
                while (m % p == 0) { m /= p; c++ }
                push(out, p)
                push(out, c)
            }
            if (p == 2) { p = 3 } else { p += 2 }
        }
        if (m > 1) { push(out, m); push(out, 1) }
        return out
    """)
    add("carmichael_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        if (n == 1) { return 1 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 lam = 1
        i64 i = 0
        while (i < len(fl)) {
            i64 p = fl[i]
            i64 e = fl[i + 1]
            i64 cur = 1
            if (p == 2) {
                if (e <= 2) { cur = 1
                    if (e == 2) { cur = 2 }
                } else {
                    cur = 1
                    i64 j = 0
                    while (j < e - 2) { cur *= 2; j++ }
                }
            } else {
                cur = p - 1
                i64 j = 1
                while (j < e) { cur *= p; j++ }
            }
            lam = lcm2_i64(lam, cur)
            i += 2
        }
        return lam
    """)
    add("liouville_lambda_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 tot = 0
        i64 i = 0
        while (i < len(fl)) { tot += fl[i + 1]; i += 2 }
        if (tot % 2 == 0) { return 1 }
        return -1
    """)
    add("divisor_sigma_k_i64", "i64", "i64 n, i64 k", """
        if (n < 1 || k < 0) { return 0 }
        dyn i64[] ds = divisors_i64(n)
        i64 s = 0
        i64 i = 0
        while (i < len(ds)) {
            i64 p = 1
            i64 j = 0
            while (j < k) { p *= ds[i]; j++ }
            s += p
            i++
        }
        return s
    """)
    add("dedekind_psi_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 r = 1
        i64 i = 0
        while (i < len(fl)) {
            i64 p = fl[i]
            i64 e = fl[i + 1]
            i64 pe = 1
            i64 j = 0
            while (j < e) { pe *= p; j++ }
            r *= pe / p * (p + 1)
            i += 2
        }
        return r
    """)
    add("jordan_totient_i64", "i64", "i64 n, i64 k", """
        if (n < 1 || k < 0) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 r = 1
        i64 j = 0
        while (j < k) { r *= n; j++ }
        i64 i = 0
        while (i < len(fl)) {
            i64 p = fl[i]
            i64 pk = 1
            j = 0
            while (j < k) { pk *= p; j++ }
            r = r / pk * (pk - 1)
            i += 2
        }
        return r
    """)
    add("lcm_range_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 r = 1
        i64 i = 2
        while (i <= n) { r = lcm2_i64(r, i); i++ }
        return r
    """)
    add("totient_chain_len_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 c = 0
        i64 m = n
        while (m > 1) { m = euler_phi_i64(m); c++ }
        return c
    """)
    add("menon_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) {
            if (gcd2_i64(i, n) == 1) { s += gcd2_i64(i - 1, n) }
            i++
        }
        return s
    """)
    # --- цифры ---
    add("digit_prod_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        if (m == 0) { return 0 }
        i64 r = 1
        while (m > 0) { r *= m % 10; m /= 10 }
        return r
    """)
    add("digit_square_sum_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        i64 s = 0
        while (m > 0) { i64 d = m % 10; s += d * d; m /= 10 }
        return s
    """)
    add("digit_cube_sum_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        i64 s = 0
        while (m > 0) { i64 d = m % 10; s += d * d * d; m /= 10 }
        return s
    """)
    add("digital_root_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        while (m >= 10) { m = digit_sum_i64(m) }
        return m
    """)
    add("additive_persistence_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        i64 c = 0
        while (m >= 10) { m = digit_sum_i64(m); c++ }
        return c
    """)
    add("multiplicative_persistence_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        i64 c = 0
        while (m >= 10) { m = digit_prod_i64(m); c++ }
        return c
    """)
    add("digit_max_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        if (m == 0) { return 0 }
        i64 best = 0
        while (m > 0) { i64 d = m % 10; if (d > best) { best = d } m /= 10 }
        return best
    """)
    add("digit_min_i64", "i64", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        if (m == 0) { return 0 }
        i64 best = 9
        while (m > 0) { i64 d = m % 10; if (d < best) { best = d } m /= 10 }
        return best
    """)
    add("count_digit_i64", "i64", "i64 n, i64 d", """
        if (d < 0 || d > 9) { return 0 }
        i64 m = n
        if (m < 0) { m = -m }
        if (m == 0) { if (d == 0) { return 1 } return 0 }
        i64 c = 0
        while (m > 0) { if (m % 10 == d) { c++ } m /= 10 }
        return c
    """)
    add("digit_at_i64", "i64", "i64 n, i64 pos", """
        if (pos < 0) { return -1 }
        if (pos >= digit_count_i64(n)) { return -1 }
        i64 m = n
        if (m < 0) { m = -m }
        i64 i = 0
        while (i < pos) { m /= 10; i++ }
        return m % 10
    """)
    add("has_zero_digit_i64", "i32", "i64 n", """
        if (count_digit_i64(n, 0) > 0) { return 1 }
        return 0
    """)
    add("is_spy_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        if (digit_sum_i64(n) == digit_prod_i64(n)) { return 1 }
        return 0
    """)
    add("is_neon_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        if (digit_sum_i64(n * n) == n) { return 1 }
        return 0
    """)
    add("is_pronic_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        i64 k = isqrt_i64(n)
        if (k * (k + 1) == n) { return 1 }
        return 0
    """)
    add("pow10_i64", "i64", "i64 e", """
        i64 r = 1
        i64 i = 0
        while (i < e) { r *= 10; i++ }
        return r
    """)
    add("is_automorphic_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        i64 mod = pow10_i64(digit_count_i64(n))
        if (pmod(n * n, mod) == n) { return 1 }
        return 0
    """)
    add("is_disarium_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        i64 dcount = digit_count_i64(n)
        i64 s = 0
        i64 idx = 0
        while (idx < dcount) {
            i64 place = pow10_i64(dcount - 1 - idx)
            i64 digit = (n / place) % 10
            i64 p = 1
            i64 j = 0
            while (j < idx + 1) { p *= digit; j++ }
            s += p
            idx++
        }
        if (s == n) { return 1 }
        return 0
    """)
    add("is_strong_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        i64 m = n
        if (m == 0) { if (factorial_i64(0) == n) { return 1 } return 0 }
        i64 s = 0
        while (m > 0) { s += factorial_i64(m % 10); m /= 10 }
        if (s == n) { return 1 }
        return 0
    """)
    add("is_munchausen_i64", "i32", "i64 n", """
        if (n < 0) { return 0 }
        i64 m = n
        if (m == 0) { return 1 }
        i64 s = 0
        while (m > 0) {
            i64 d = m % 10
            if (d != 0) {
                i64 p = 1
                i64 j = 0
                while (j < d) { p *= d; j++ }
                s += p
            }
            m /= 10
        }
        if (s == n) { return 1 }
        return 0
    """)
    add("is_smith_i64", "i32", "i64 n", """
        if (n < 4) { return 0 }
        if (num_is_prime(n) == 1) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 s = 0
        i64 i = 0
        while (i < len(fl)) {
            i64 p = fl[i]
            i64 e = fl[i + 1]
            i64 j = 0
            while (j < e) { s += digit_sum_i64(p); j++ }
            i += 2
        }
        if (s == digit_sum_i64(n)) { return 1 }
        return 0
    """)
    add("is_evil_i64", "i32", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        if (popcount_i64(m) % 2 == 0) { return 1 }
        return 0
    """)
    add("is_odious_i64", "i32", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        if (popcount_i64(m) % 2 == 1) { return 1 }
        return 0
    """)
    add("is_pernicious_i64", "i32", "i64 n", """
        i64 m = n
        if (m < 0) { m = -m }
        if (num_is_prime(popcount_i64(m)) == 1) { return 1 }
        return 0
    """)
    add("is_happy_i64", "i32", "i64 n", """
        if (n <= 0) { return 0 }
        i64 slow = n
        i64 fast = n
        i64 steps = 0
        while (steps < 10000) {
            slow = digit_square_sum_i64(slow)
            fast = digit_square_sum_i64(digit_square_sum_i64(fast))
            if (slow == 1 && fast == 1) { return 1 }
            if (slow == fast) { return 0 }
            steps++
        }
        return 0
    """)
    add("is_keith_i64", "i32", "i64 n", """
        if (n < 10) { return 0 }
        dyn i64[] seq
        i64 dcount = digit_count_i64(n)
        i64 idx = 0
        while (idx < dcount) {
            i64 place = pow10_i64(dcount - 1 - idx)
            push(seq, (n / place) % 10)
            idx++
        }
        i64 steps = 0
        while (steps < 100000) {
            i64 s = 0
            i64 j = 0
            while (j < dcount) { s += seq[len(seq) - dcount + j]; j++ }
            if (s == n) { return 1 }
            if (s > n) { return 0 }
            push(seq, s)
            steps++
        }
        return 0
    """)
    add("is_palindrome_base_i64", "i32", "i64 n, i64 base", """
        if (base < 2) { return 0 }
        if (n < 0) { return 0 }
        dyn i64[] ds
        i64 m = n
        if (m == 0) { push(ds, 0) }
        while (m > 0) { push(ds, m % base); m /= base }
        i64 i = 0
        i64 j = len(ds) - 1
        while (i < j) {
            if (ds[i] != ds[j]) { return 0 }
            i++
            j--
        }
        return 1
    """)
    add("repunit_i64", "i64", "i64 digits, i64 base", """
        if (digits < 0 || base < 1) { return 0 }
        i64 r = 0
        i64 i = 0
        while (i < digits) { r = r * base + 1; i++ }
        return r
    """)
    # --- биты ---
    add("is_power_of_four_i64", "i32", "i64 n", """
        if (n <= 0) { return 0 }
        if (is_pow2_i64(n) == 0) { return 0 }
        if ((bit_length_i64(n) - 1) % 2 == 0) { return 1 }
        return 0
    """)
    add("reverse_bits_n_i64", "i64", "i64 x, i64 n", """
        if (n <= 0 || n > 63) { return 0 }
        i64 m = x
        if (m < 0) { m = -m }
        i64 r = 0
        i64 i = 0
        while (i < n) {
            r = r * 2 + m % 2
            m /= 2
            i++
        }
        return r
    """)
    add("prev_combination_bits_i64", "i64", "i64 x", """
        if (x <= 0) { return -1 }
        dyn i64[] pos
        i64 m = x
        i64 i = 0
        while (m > 0) {
            if (m % 2 == 1) { push(pos, i) }
            m /= 2
            i++
        }
        if (len(pos) == 0) { return -1 }
        i64 k = 0
        while (k < len(pos)) {
            if (pos[k] > k) {
                pos[k] = pos[k] - 1
                i64 j = 0
                while (j < k) { pos[j] = pos[k] - (k - j); j++ }
                i64 r = 0
                j = 0
                while (j < len(pos)) {
                    i64 t = 0
                    while (t < pos[j]) { t++ }
                    i64 bit = 1
                    i64 u = 0
                    while (u < pos[j]) { bit *= 2; u++ }
                    r += bit
                    j++
                }
                return r
            }
            k++
        }
        return -1
    """)
    add("popcount_upto_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        i64 s = 0
        i64 i = 0
        while (i <= n) { s += popcount_i64(i); i++ }
        return s
    """)
    # --- делители / цепочки ---
    add("aliquot_steps_i64", "i64", "i64 n, i64 cap", """
        if (n < 1) { return 0 }
        i64 cur = n
        i64 steps = 0
        while (cur > 1 && steps < cap) {
            cur = aliquot_sum_i64(cur)
            steps++
            if (cur == 0) { return -1 }
        }
        if (cur == 1) { return steps }
        return -1
    """)
    add("are_amicable_i64", "i32", "i64 a, i64 b", """
        if (a == b) { return 0 }
        if (a < 1 || b < 1) { return 0 }
        if (aliquot_sum_i64(a) == b && aliquot_sum_i64(b) == a) { return 1 }
        return 0
    """)
    add("amicable_pairs_upto_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        i64 a = 2
        while (a <= n) {
            i64 b = aliquot_sum_i64(a)
            if (b > a && b <= n && aliquot_sum_i64(b) == a) { push(out, a); push(out, b) }
            a++
        }
        return out
    """)
    add("is_sphenic_i64", "i32", "i64 n", """
        if (n < 30) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        if (len(fl) != 6) { return 0 }
        i64 i = 0
        while (i < len(fl)) { if (fl[i + 1] != 1) { return 0 } i += 2 }
        return 1
    """)
    add("is_smooth_i64", "i32", "i64 n, i64 bound", """
        if (n < 2) { return 1 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 worst = 0
        i64 i = 0
        while (i < len(fl)) { if (fl[i] > worst) { worst = fl[i] } i += 2 }
        if (worst <= bound) { return 1 }
        return 0
    """)
    add("is_rough_i64", "i32", "i64 n, i64 bound", """
        if (n < 2) { return 0 }
        dyn i64[] fl = prime_factors_with_exp_i64(n)
        i64 i = 0
        while (i < len(fl)) { if (fl[i] < bound) { return 0 } i += 2 }
        return 1
    """)
    add("is_semiperfect_i64", "i32", "i64 n", """
        if (n < 1) { return 0 }
        dyn i64[] ds = divisors_i64(n)
        dyn i32[] reach
        i64 i = 0
        while (i <= n) { push(reach, 0); i++ }
        reach[0] = 1
        i = 0
        while (i < len(ds)) {
            i64 d = ds[i]
            if (d < n) {
                i64 s = n - d
                while (s >= 0) {
                    if (reach[s] == 1) { reach[s + d] = 1 }
                    s--
                }
            }
            i++
        }
        return reach[n]
    """)
    add("is_weird_i64", "i32", "i64 n", """
        if (n < 1) { return 0 }
        if (is_abundant_i64(n) == 0) { return 0 }
        if (is_semiperfect_i64(n) == 1) { return 0 }
        return 1
    """)
    add("is_practical_i64", "i32", "i64 n", """
        if (n < 1) { return 0 }
        if (n == 1) { return 1 }
        dyn i64[] ds = divisors_i64(n)
        dyn i32[] reach
        i64 i = 0
        while (i < n) { push(reach, 0); i++ }
        reach[0] = 1
        i = 0
        while (i < len(ds)) {
            i64 d = ds[i]
            if (d < n) {
                i64 s = n - 1 - d
                while (s >= 0) {
                    if (reach[s] == 1) { reach[s + d] = 1 }
                    s--
                }
            }
            i++
        }
        i = 1
        while (i < n) {
            if (reach[i] == 0) { return 0 }
            i++
        }
        return 1
    """)
    add("is_untouchable_i64", "i32", "i64 n", """
        if (n < 2) { return 0 }
        i64 m = 2
        i64 bound = 5 * n + 5
        while (m <= bound) {
            if (aliquot_sum_i64(m) == n) { return 0 }
            m++
        }
        return 1
    """)
    add("count_abundant_upto_i64", "i64", "i64 n", """
        i64 c = 0
        i64 i = 1
        while (i <= n) { if (is_abundant_i64(i) == 1) { c++ } i++ }
        return c
    """)
    add("exponent_of_two_i64", "i64", "i64 n", """
        if (n == 0) { return -1 }
        i64 m = n
        if (m < 0) { m = -m }
        i64 c = 0
        while (m % 2 == 0) { m /= 2; c++ }
        return c
    """)
    add("valuation_p_i64", "i64", "i64 n, i64 p", """
        if (n == 0 || p < 2) { return -1 }
        i64 m = n
        if (m < 0) { m = -m }
        i64 c = 0
        while (m % p == 0) { m /= p; c++ }
        return c
    """)
    add("factorial_p_exponent_i64", "i64", "i64 n, i64 p", """
        if (n < 0 || p < 2) { return 0 }
        i64 s = 0
        i64 m = n / p
        while (m > 0) { s += m; m /= p }
        return s
    """)
    add("binom_p_exponent_i64", "i64", "i64 n, i64 k, i64 p", """
        if (k < 0 || k > n || p < 2) { return 0 }
        return factorial_p_exponent_i64(n, p) - factorial_p_exponent_i64(k, p) - factorial_p_exponent_i64(n - k, p)
    """)
    # --- простые числа: дополнительные предикаты/счёты ---
    add("is_twin_prime_i64", "i32", "i64 n", """
        if (num_is_prime(n) == 0) { return 0 }
        if (num_is_prime(n + 2) == 1) { return 1 }
        return 0
    """)
    add("is_cousin_prime_i64", "i32", "i64 n", """
        if (num_is_prime(n) == 0) { return 0 }
        if (num_is_prime(n + 4) == 1) { return 1 }
        return 0
    """)
    add("is_sexy_prime_i64", "i32", "i64 n", """
        if (num_is_prime(n) == 0) { return 0 }
        if (num_is_prime(n + 6) == 1) { return 1 }
        return 0
    """)
    add("twin_prime_count_upto_i64", "i64", "i64 n", """
        i64 c = 0
        i64 i = 3
        while (i + 2 <= n) {
            if (is_twin_prime_i64(i) == 1) { c++ }
            i++
        }
        return c
    """)
    add("next_twin_prime_i64", "i64", "i64 n", """
        i64 i = n
        if (i < 3) { i = 3 }
        while (i < 10000000) {
            if (is_twin_prime_i64(i) == 1) { return i }
            i++
        }
        return -1
    """)
    add("goldbach_ways_i64", "i64", "i64 n", """
        if (n < 4 || n % 2 != 0) { return 0 }
        i64 c = 0
        i64 p = 2
        while (p <= n / 2) {
            if (num_is_prime(p) == 1 && num_is_prime(n - p) == 1) { c++ }
            p++
        }
        return c
    """)
    add("prime_between_i64", "i64", "i64 n", """
        i64 i = n + 1
        if (i < 2) { i = 2 }
        while (i < 2 * n) {
            if (num_is_prime(i) == 1) { return i }
            i++
        }
        if (n < 2) { return 2 }
        return -1
    """)
    add("prime_gap_after_i64", "i64", "i64 n", """
        if (n < 2) { return 0 }
        i64 lo = n
        while (lo >= 2 && num_is_prime(lo) == 0) { lo-- }
        if (lo < 2) { return 0 }
        i64 hi = n + 1
        while (num_is_prime(hi) == 0) { hi++ }
        return hi - lo
    """)
    add("max_prime_gap_upto_i64", "i64", "i64 n", """
        i64 best = 0
        i64 prev = 0
        i64 i = 2
        while (i <= n) {
            if (num_is_prime(i) == 1) {
                if (prev != 0) { i64 gap = i - prev; if (gap > best) { best = gap } }
                prev = i
            }
            i++
        }
        return best
    """)
    add("nth_squarefree_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 c = 0
        i64 x = 1
        while (x < 100000000) {
            i64 ok = 1
            i64 d = 2
            while (d * d <= x) {
                if (x % (d * d) == 0) { ok = 0 }
                d++
            }
            if (ok == 1) {
                c++
                if (c == n) { return x }
            }
            x++
        }
        return -1
    """)
    # --- факториальная система / перестановки ---
    add("to_factoradic_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        if (n < 0) { return out }
        if (n == 0) { push(out, 0); return out }
        i64 m = n
        i64 k = 2
        while (m > 0) {
            push(out, m % k)
            m /= k
            k++
        }
        return out
    """)
    add("from_factoradic_i64", "i64", "dyn i64[] d", """
        i64 s = 0
        i64 i = 0
        while (i < len(d)) {
            s += d[i] * factorial_i64(i + 1)
            i++
        }
        return s
    """)
    add("perm_rank_i64", "i64", "dyn i64[] p", """
        i64 rank = 0
        i64 i = 0
        while (i < len(p)) {
            i64 cnt = 0
            i64 j = i + 1
            while (j < len(p)) { if (p[j] < p[i]) { cnt++ } j++ }
            rank += cnt * factorial_i64(len(p) - 1 - i)
            i++
        }
        return rank
    """)
    add("perm_unrank_i64", "dyn i64[]", "dyn i64[] elems, i64 rank", """
        dyn i64[] pool = i64arr_sorted_copy(elems)
        dyn i64[] out
        i64 r = rank
        i64 n = len(pool)
        i64 fact = factorial_i64(n)
        if (r < 0 || r >= fact) { return out }
        i64 i = 0
        while (i < n) {
            fact = fact / (n - i)
            i64 idx = r / fact
            r = r % fact
            push(out, pool[idx])
            dyn i64[] npool
            i64 j = 0
            while (j < len(pool)) { if (j != idx) { push(npool, pool[j]) } j++ }
            pool = npool
            i++
        }
        return out
    """)
    add("next_permutation_num_i64", "i64", "i64 n", """
        if (n < 0) { return -1 }
        dyn i64[] ds
        i64 m = n
        if (m == 0) { push(ds, 0) }
        dyn i64[] rev
        while (m > 0) { push(rev, m % 10); m /= 10 }
        i64 i = len(rev) - 1
        while (i >= 0) { push(ds, rev[i]); i-- }
        i64 k = len(ds) - 2
        while (k >= 0 && ds[k] >= ds[k + 1]) { k-- }
        if (k < 0) { return -1 }
        i64 l = len(ds) - 1
        while (ds[l] <= ds[k]) { l-- }
        i64 t = ds[k]
        ds[k] = ds[l]
        ds[l] = t
        i = k + 1
        i64 j = len(ds) - 1
        while (i < j) { t = ds[i]; ds[i] = ds[j]; ds[j] = t; i++; j-- }
        if (ds[0] == 0) { return -1 }
        i64 r = 0
        i = 0
        while (i < len(ds)) { r = r * 10 + ds[i]; i++ }
        return r
    """)
    add("prev_permutation_num_i64", "i64", "i64 n", """
        if (n <= 0) { return -1 }
        dyn i64[] ds
        dyn i64[] rev
        i64 m = n
        while (m > 0) { push(rev, m % 10); m /= 10 }
        i64 i = len(rev) - 1
        while (i >= 0) { push(ds, rev[i]); i-- }
        i64 k = len(ds) - 2
        while (k >= 0 && ds[k] <= ds[k + 1]) { k-- }
        if (k < 0) { return -1 }
        i64 l = len(ds) - 1
        while (ds[l] >= ds[k]) { l-- }
        i64 t = ds[k]
        ds[k] = ds[l]
        ds[l] = t
        i = k + 1
        i64 j = len(ds) - 1
        while (i < j) { t = ds[i]; ds[i] = ds[j]; ds[j] = t; i++; j-- }
        if (ds[0] == 0) { return -1 }
        i64 r = 0
        i = 0
        while (i < len(ds)) { r = r * 10 + ds[i]; i++ }
        return r
    """)
    # --- цепные дроби / египетские / Фарей ---
    add("cf_expand_i64", "dyn i64[]", "i64 num, i64 den", """
        dyn i64[] out
        if (den == 0) { return out }
        if (den < 0) { den = -den; num = -num }
        i64 a = num
        i64 b = den
        i64 guard = 0
        while (b != 0 && guard < 10000) {
            i64 rem = pmod(a, b)
            i64 q = (a - rem) / b
            push(out, q)
            a = b
            b = rem
            guard++
        }
        return out
    """)
    add("cf_sqrt_period_i64", "i64", "i64 n", """
        if (n < 2) { return 0 }
        i64 a0 = isqrt_i64(n)
        if (a0 * a0 == n) { return 0 }
        i64 m = 0
        i64 d = 1
        i64 a = a0
        i64 period = 0
        while (period < 10000) {
            m = d * a - m
            d = (n - m * m) / d
            a = (a0 + m) / d
            period++
            if (a == 2 * a0) { return period }
        }
        return period
    """)
    add("egyptian_denoms_i64", "dyn i64[]", "i64 num, i64 den", """
        dyn i64[] out
        if (num <= 0 || den <= 0 || num >= den) { return out }
        i64 a = num
        i64 b = den
        i64 guard = 0
        while (a != 0 && guard < 10000) {
            i64 d = (b + a - 1) / a
            push(out, d)
            a = a * d - b
            b = b * d
            i64 g = gcd2_i64(a, b)
            if (g > 1) { a /= g; b /= g }
            guard++
        }
        return out
    """)
    add("totient_summatory_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) { s += euler_phi_i64(i); i++ }
        return s
    """)
    add("farey_length_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        return totient_summatory_i64(n) + 1
    """)
    add("mertens_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) { s += mobius_i64(i); i++ }
        return s
    """)
    add("sigma_range_sum_i64", "i64", "i64 a, i64 b", """
        i64 s = 0
        i64 i = a
        while (i <= b) { s += divisor_sum_i64(i); i++ }
        return s
    """)
    add("divisor_summatory_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) {
            i64 q = n / i
            i64 nxt = n / q
            s += q * (nxt - i + 1)
            i = nxt + 1
        }
        return s
    """)
    # --- рекуррентные последовательности и комбинаторика ---
    add("padovan_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        if (n <= 2) { return 1 }
        i64 a = 1
        i64 b = 1
        i64 c = 1
        i64 i = 3
        while (i <= n) {
            i64 t = a + b
            a = b
            b = c
            c = t
            i++
        }
        return c
    """)
    add("perrin_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        if (n == 0) { return 3 }
        if (n == 1) { return 0 }
        if (n == 2) { return 2 }
        i64 a = 3
        i64 b = 0
        i64 c = 2
        i64 i = 3
        while (i <= n) {
            i64 t = a + b
            a = b
            b = c
            c = t
            i++
        }
        return c
    """)
    add("motzkin_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        dyn i64[] dp
        i64 i = 0
        while (i <= n) { push(dp, 0); i++ }
        dp[0] = 1
        if (n >= 1) { dp[1] = 1 }
        i = 2
        while (i <= n) {
            i64 s = dp[i - 1]
            i64 k = 0
            while (k < i - 1) { s += dp[k] * dp[i - 2 - k]; k++ }
            dp[i] = s
            i++
        }
        return dp[n]
    """)
    add("stirling1_i64", "i64", "i64 n, i64 k", """
        if (k < 0 || k > n) { return 0 }
        if (n == 0) { if (k == 0) { return 1 } return 0 }
        dyn i64[] row
        i64 i = 0
        while (i <= n) { push(row, 0); i++ }
        row[0] = 1
        i64 nn = 1
        while (nn <= n) {
            i64 j = nn
            while (j >= 1) {
                row[j] = row[j - 1] + (nn - 1) * row[j]
                j--
            }
            row[0] = 0
            nn++
        }
        return row[k]
    """)
    add("lah_number_i64", "i64", "i64 n, i64 k", """
        if (k < 1 || k > n) { return 0 }
        i64 c = binomial_i64(n - 1, k - 1)
        i64 num = factorial_i64(n)
        i64 den = factorial_i64(k)
        return c * (num / den)
    """)
    add("eulerian_number_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        if (n < 0) { return out }
        if (n == 0) { push(out, 1); return out }
        i64 w = n + 1
        dyn i64[] dp
        i64 i = 0
        while (i < w * w) { push(dp, 0); i++ }
        dp[0] = 1
        i64 nn = 1
        while (nn <= n) {
            i64 m = 0
            while (m < nn) {
                i64 left = 0
                i64 right = dp[(nn - 1) * w + m]
                if (m > 0) { left = dp[(nn - 1) * w + m - 1] }
                dp[nn * w + m] = (nn - m) * left + (m + 1) * right
                m++
            }
            nn++
        }
        i = 0
        while (i < n) { push(out, dp[n * w + i]); i++ }
        return out
    """)
    add("narayana_i64", "i64", "i64 n, i64 k", """
        if (n < 1 || k < 1 || k > n) { return 0 }
        return binomial_i64(n, k) * binomial_i64(n, k - 1) / n
    """)
    add("ballot_number_i64", "i64", "i64 p, i64 q", """
        if (p < q || q < 0) { return 0 }
        return (p - q + 1) * binomial_i64(p + q, q) / (p + 1)
    """)
    add("involution_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        if (n == 0) { return 1 }
        dyn i64[] dp
        i64 i = 0
        while (i <= n) { push(dp, 0); i++ }
        dp[0] = 1
        if (n >= 1) { dp[1] = 1 }
        i = 2
        while (i <= n) { dp[i] = dp[i - 1] + (i - 1) * dp[i - 2]; i++ }
        return dp[n]
    """)
    add("fubini_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        if (n == 0) { return 1 }
        dyn i64[] dp
        i64 i = 0
        while (i <= n) { push(dp, 0); i++ }
        dp[0] = 1
        i = 1
        while (i <= n) {
            i64 s = 0
            i64 k = 0
            while (k < i) { s += binomial_i64(i, k) * dp[k]; k++ }
            dp[i] = s
            i++
        }
        return dp[n]
    """)
    add("stern_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        if (n == 0) { return 0 }
        i64 a = 1
        i64 b = 1
        i64 bl = bit_length_i64(n)
        i64 i = bl - 2
        while (i >= 0) {
            i64 pow2 = 1
            i64 j = 0
            while (j < i) { pow2 *= 2; j++ }
            i64 bit = (n / pow2) % 2
            if (bit == 0) { b = a + b } else { a = a + b }
            i--
        }
        return a
    """)
    add("calkin_wilf_term_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        push(out, 1)
        push(out, 1)
        if (n < 1) { return out }
        i64 num = 1
        i64 den = 1
        i64 bl = bit_length_i64(n)
        i64 i = bl - 2
        while (i >= 0) {
            i64 pow2 = 1
            i64 j = 0
            while (j < i) { pow2 *= 2; j++ }
            i64 bit = (n / pow2) % 2
            if (bit == 0) { den = num + den } else { num = num + den }
            i--
        }
        out[0] = num
        out[1] = den
        return out
    """)
    add("zeckendorf_terms_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        if (n <= 0) { return out }
        dyn i64[] fibs
        i64 a = 1
        i64 b = 2
        while (a <= n) {
            push(fibs, a)
            i64 t = a + b
            a = b
            b = t
        }
        i64 m = n
        i64 i = len(fibs) - 1
        while (i >= 0) {
            if (fibs[i] <= m) { push(out, fibs[i]); m -= fibs[i] }
            i--
        }
        return out
    """)
    add("integer_break_i64", "i64", "i64 n", """
        if (n <= 1) { return 0 }
        dyn i64[] dp
        i64 i = 0
        while (i <= n) { push(dp, 0); i++ }
        dp[1] = 1
        i = 2
        while (i <= n) {
            i64 best = 1
            i64 j = 1
            while (j < i) {
                i64 cand = j * dp[i - j]
                if (j * (i - j) > cand) { cand = j * (i - j) }
                if (cand > best) { best = cand }
                j++
            }
            dp[i] = best
            i++
        }
        return dp[n]
    """)
    add("prime_partitions_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        dyn i64[] dp
        i64 i = 0
        while (i <= n) { push(dp, 0); i++ }
        dp[0] = 1
        i64 p = 2
        while (p <= n) {
            if (num_is_prime(p) == 1) {
                i64 s = p
                while (s <= n) { dp[s] += dp[s - p]; s++ }
            }
            p++
        }
        return dp[n]
    """)
    add("polygonal_number_i64", "i64", "i64 sides, i64 n", """
        if (sides < 3 || n < 1) { return 0 }
        return ((sides - 2) * n * n - (sides - 4) * n) / 2
    """)
    add("square_pyramidal_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) { s += i * i; i++ }
        return s
    """)
    add("centered_square_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        return 2 * n * n - 2 * n + 1
    """)
    add("is_lucky_i64", "i32", "i64 n", """
        if (n < 1) { return 0 }
        dyn i64[] lst = lucky_numbers_upto_i64(n)
        if (i64arr_index_of(lst, n) >= 0) { return 1 }
        return 0
    """)
    add("lucky_numbers_upto_i64", "dyn i64[]", "i64 n", """
        dyn i64[] lst
        if (n < 1) { return lst }
        i64 i = 1
        while (i <= n) { push(lst, i); i += 2 }
        i64 idx = 1
        while (idx < len(lst)) {
            i64 step = lst[idx]
            dyn i64[] nlst
            i64 cnt = 0
            i64 j = 0
            while (j < len(lst)) {
                cnt++
                if (cnt % step != 0) { push(nlst, lst[j]) }
                j++
            }
            lst = nlst
            idx++
            if (step > len(lst)) { break }
        }
        return lst
    """)
    # --- суммы и ряды ---
    add("floor_sum_i64", "i64", "i64 n, i64 m, i64 a, i64 b", """
        if (m <= 0 || n < 0) { return 0 }
        i64 s = 0
        i64 i = 0
        while (i < n) { s += (a * i + b) / m; i++ }
        return s
    """)
    add("arith_series_sum_i64", "i64", "i64 first, i64 last, i64 count", """
        if (count <= 0) { return 0 }
        if (count % 2 == 0) { return (count / 2) * (first + last) }
        return count * ((first + last) / 2)
    """)
    add("geom_series_sum_i64", "i64", "i64 first, i64 ratio, i64 count", """
        if (count <= 0) { return 0 }
        i64 s = 0
        i64 term = first
        i64 i = 0
        while (i < count) { s += term; term *= ratio; i++ }
        return s
    """)
    add("geom_series_mod_i64", "i64", "i64 first, i64 ratio, i64 count, i64 mod", """
        if (mod <= 0 || count <= 0) { return 0 }
        i64 s = 0
        i64 term = pmod(first, mod)
        i64 r = pmod(ratio, mod)
        i64 i = 0
        while (i < count) {
            s = addmod_i64(s, term, mod)
            term = mulmod_i64(term, r, mod)
            i++
        }
        return s
    """)
    add("sum_squares_upto_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) { s += i * i; i++ }
        return s
    """)
    add("sum_cubes_upto_i64", "i64", "i64 n", """
        if (n < 1) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) { s += i * i * i; i++ }
        return s
    """)
    add("sum_kth_powers_upto_i64", "i64", "i64 n, i64 k", """
        if (n < 1 || k < 0) { return 0 }
        i64 s = 0
        i64 i = 1
        while (i <= n) {
            i64 p = 1
            i64 j = 0
            while (j < k) { p *= i; j++ }
            s += p
            i++
        }
        return s
    """)
    add("binom_odd_count_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        i64 c = popcount_i64(n)
        i64 r = 1
        i64 i = 0
        while (i < c) { r *= 2; i++ }
        return r
    """)

scalar_family_new()

# ============================ ГЕОМЕТРИЯ-5 ============================
def geom_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)

    # --- точки ---
    add("pt_dx_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return x2 - x1
    """)
    add("pt_dy_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return y2 - y1
    """)
    add("pt_manhattan_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(x2 - x1) + abs(y2 - y1)
    """)
    add("pt_dist_sq_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 dx = x2 - x1
        i64 dy = y2 - y1
        return dx * dx + dy * dy
    """)
    add("pt_mid_x2_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return x1 + x2
    """)
    add("pt_mid_y2_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return y1 + y2
    """)
    add("pt_mid_x_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return (x1 + x2) / 2
    """)
    add("pt_mid_y_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return (y1 + y2) / 2
    """)
    add("pt_quadrant_i64", "i64", "i64 x, i64 y", """
        if (x == 0 || y == 0) { return 0 }
        if (x > 0 && y > 0) { return 1 }
        if (x < 0 && y > 0) { return 2 }
        if (x < 0 && y < 0) { return 3 }
        return 4
    """)
    add("pt_axis_i64", "i64", "i64 x, i64 y", """
        if (x == 0 && y == 0) { return 0 }
        if (y == 0) { return 1 }
        if (x == 0) { return 2 }
        return 3
    """)
    add("pt_lex_cmp_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (x1 < x2) { return -1 }
        if (x1 > x2) { return 1 }
        if (y1 < y2) { return -1 }
        if (y1 > y2) { return 1 }
        return 0
    """)
    add("pt_rot90_ccw_x_i64", "i64", "i64 x, i64 y", """
        return -y
    """)
    add("pt_rot90_ccw_y_i64", "i64", "i64 x, i64 y", """
        return x
    """)
    add("pt_rot90_cw_x_i64", "i64", "i64 x, i64 y", """
        return y
    """)
    add("pt_rot90_cw_y_i64", "i64", "i64 x, i64 y", """
        return -x
    """)
    add("pt_dot_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return x1 * x2 + y1 * y2
    """)
    add("pt_cross_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return x1 * y2 - y1 * x2
    """)

    # --- отрезки ---
    add("seg_len_sq_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 dx = x2 - x1
        i64 dy = y2 - y1
        return dx * dx + dy * dy
    """)
    add("seg_manhattan_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(x2 - x1) + abs(y2 - y1)
    """)
    add("seg_orientation_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 cr = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (cr > 0) { return 1 }
        if (cr < 0) { return -1 }
        return 0
    """)
    add("seg_dot_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        return (x2 - x1) * (x3 - x1) + (y2 - y1) * (y3 - y1)
    """)
    add("seg_parallel_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4", """
        i64 cr = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
        if (cr == 0) { return 1 }
        return 0
    """)
    add("seg_perpendicular_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4", """
        i64 dt = (x2 - x1) * (x4 - x3) + (y2 - y1) * (y4 - y3)
        if (dt == 0) { return 1 }
        return 0
    """)
    add("seg_is_horizontal_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (y1 == y2) { return 1 }
        return 0
    """)
    add("seg_is_vertical_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (x1 == x2) { return 1 }
        return 0
    """)
    add("seg_is_diagonal_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 dx = x2 - x1
        i64 dy = y2 - y1
        if (dx == 0) { return 0 }
        if (abs(dx) == abs(dy)) { return 1 }
        return 0
    """)
    add("seg_direction_octant_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 dx = x2 - x1
        i64 dy = y2 - y1
        if (dx == 0 && dy == 0) { return -1 }
        if (dy == 0) { if (dx > 0) { return 0 } return 4 }
        if (dx == 0) { if (dy > 0) { return 2 } return 6 }
        if (dx > 0 && dy > 0) {
            if (dx == dy) { return 1 }
            if (dx > dy) { return 0 }
            return 2
        }
        if (dx < 0 && dy > 0) {
            if (-dx == dy) { return 3 }
            if (-dx > dy) { return 4 }
            return 2
        }
        if (dx < 0 && dy < 0) {
            if (-dx == -dy) { return 5 }
            if (-dx > -dy) { return 4 }
            return 6
        }
        if (dx == -dy) { return 7 }
        if (dx > -dy) { return 0 }
        return 6
    """)
    add("seg_projection_dot_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4", """
        return (x2 - x1) * (x4 - x3) + (y2 - y1) * (y4 - y3)
    """)
    add("seg_point_on_i64", "i64", "i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 cr = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
        if (cr != 0) { return 0 }
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        if (px < lox || px > hix) { return 0 }
        if (py < loy || py > hiy) { return 0 }
        return 1
    """)
    add("seg_point_on_strict_i64", "i64", "i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2", """
        if (seg_point_on_i64(px, py, x1, y1, x2, y2) == 0) { return 0 }
        if (px == x1 && py == y1) { return 0 }
        if (px == x2 && py == y2) { return 0 }
        return 1
    """)
    add("seg_bbox_width_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(x2 - x1)
    """)
    add("seg_bbox_height_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(y2 - y1)
    """)
    add("seg_bbox_area_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(x2 - x1) * abs(y2 - y1)
    """)
    add("seg_intersects_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4", """
        i64 o1 = seg_orientation_i64(x1, y1, x2, y2, x3, y3)
        i64 o2 = seg_orientation_i64(x1, y1, x2, y2, x4, y4)
        i64 o3 = seg_orientation_i64(x3, y3, x4, y4, x1, y1)
        i64 o4 = seg_orientation_i64(x3, y3, x4, y4, x2, y2)
        if (o1 != 0 && o2 != 0 && o1 != o2 && o3 != 0 && o4 != 0 && o3 != o4) { return 1 }
        if (o1 == 0 && seg_point_on_i64(x3, y3, x1, y1, x2, y2) == 1) { return 1 }
        if (o2 == 0 && seg_point_on_i64(x4, y4, x1, y1, x2, y2) == 1) { return 1 }
        if (o3 == 0 && seg_point_on_i64(x1, y1, x3, y3, x4, y4) == 1) { return 1 }
        if (o4 == 0 && seg_point_on_i64(x2, y2, x3, y3, x4, y4) == 1) { return 1 }
        return 0
    """)
    add("seg_proper_intersects_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4", """
        i64 o1 = seg_orientation_i64(x1, y1, x2, y2, x3, y3)
        i64 o2 = seg_orientation_i64(x1, y1, x2, y2, x4, y4)
        i64 o3 = seg_orientation_i64(x3, y3, x4, y4, x1, y1)
        i64 o4 = seg_orientation_i64(x3, y3, x4, y4, x2, y2)
        if (o1 * o2 < 0 && o3 * o4 < 0) { return 1 }
        return 0
    """)
    add("seg_lattice_count_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return gcd2_i64(abs(x2 - x1), abs(y2 - y1)) + 1
    """)
    add("seg_lattice_interior_count_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 g = gcd2_i64(abs(x2 - x1), abs(y2 - y1))
        if (g <= 1) { return 0 }
        return g - 1
    """)
    add("seg_collinear_point_i64", "i64", "i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 cr = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
        if (cr == 0) { return 1 }
        return 0
    """)
    add("seg_has_lattice_midpoint_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if ((x1 + x2) % 2 == 0 && (y1 + y2) % 2 == 0) { return 1 }
        return 0
    """)
    # --- треугольники ---
    add("tri_area2_signed_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        return (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
    """)
    add("tri_area2_abs_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        return abs(a)
    """)
    add("tri_side_sq_sum_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 ab = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        i64 bc = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
        i64 ca = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
        return ab + bc + ca
    """)
    add("tri_side_sq_max_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 ab = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        i64 bc = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
        i64 ca = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
        i64 m = ab
        if (bc > m) { m = bc }
        if (ca > m) { m = ca }
        return m
    """)
    add("tri_side_sq_min_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 ab = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        i64 bc = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
        i64 ca = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
        i64 m = ab
        if (bc < m) { m = bc }
        if (ca < m) { m = ca }
        return m
    """)
    add("tri_is_degenerate_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return 1 }
        return 0
    """)
    add("tri_is_right_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return 0 }
        i64 da = (x2 - x1) * (x3 - x1) + (y2 - y1) * (y3 - y1)
        i64 db = (x1 - x2) * (x3 - x2) + (y1 - y2) * (y3 - y2)
        i64 dc = (x1 - x3) * (x2 - x3) + (y1 - y3) * (y2 - y3)
        if (da == 0 || db == 0 || dc == 0) { return 1 }
        return 0
    """)
    add("tri_is_acute_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return 0 }
        i64 da = (x2 - x1) * (x3 - x1) + (y2 - y1) * (y3 - y1)
        i64 db = (x1 - x2) * (x3 - x2) + (y1 - y2) * (y3 - y2)
        i64 dc = (x1 - x3) * (x2 - x3) + (y1 - y3) * (y2 - y3)
        if (da > 0 && db > 0 && dc > 0) { return 1 }
        return 0
    """)
    add("tri_is_obtuse_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return 0 }
        i64 da = (x2 - x1) * (x3 - x1) + (y2 - y1) * (y3 - y1)
        i64 db = (x1 - x2) * (x3 - x2) + (y1 - y2) * (y3 - y2)
        i64 dc = (x1 - x3) * (x2 - x3) + (y1 - y3) * (y2 - y3)
        if (da < 0 || db < 0 || dc < 0) { return 1 }
        return 0
    """)
    add("tri_side_type_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return -1 }
        i64 ab = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        i64 bc = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
        i64 ca = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
        if (ab == bc && bc == ca) { return 2 }
        if (ab == bc || bc == ca || ca == ab) { return 1 }
        return 0
    """)
    add("tri_centroid_x3_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        return x1 + x2 + x3
    """)
    add("tri_centroid_y3_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        return y1 + y2 + y3
    """)
    add("tri_centroid_x_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        return (x1 + x2 + x3) / 3
    """)
    add("tri_centroid_y_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        return (y1 + y2 + y3) / 3
    """)
    add("tri_point_on_side_i64", "i64", "i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        if (seg_point_on_i64(px, py, x1, y1, x2, y2) == 1) { return 1 }
        if (seg_point_on_i64(px, py, x2, y2, x3, y3) == 1) { return 1 }
        if (seg_point_on_i64(px, py, x3, y3, x1, y1) == 1) { return 1 }
        return 0
    """)
    add("tri_point_inside_i64", "i64", "i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return tri_point_on_side_i64(px, py, x1, y1, x2, y2, x3, y3) }
        i64 d1 = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
        i64 d2 = (x3 - x2) * (py - y2) - (y3 - y2) * (px - x2)
        i64 d3 = (x1 - x3) * (py - y3) - (y1 - y3) * (px - x3)
        if (d1 >= 0 && d2 >= 0 && d3 >= 0) { return 1 }
        if (d1 <= 0 && d2 <= 0 && d3 <= 0) { return 1 }
        return 0
    """)
    add("tri_bbox_width_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 lo = x1
        i64 hi = x1
        if (x2 < lo) { lo = x2 }
        if (x2 > hi) { hi = x2 }
        if (x3 < lo) { lo = x3 }
        if (x3 > hi) { hi = x3 }
        return hi - lo
    """)
    add("tri_bbox_height_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 lo = y1
        i64 hi = y1
        if (y2 < lo) { lo = y2 }
        if (y2 > hi) { hi = y2 }
        if (y3 < lo) { lo = y3 }
        if (y3 > hi) { hi = y3 }
        return hi - lo
    """)
    add("tri_bbox_area_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 lox = x1
        i64 hix = x1
        if (x2 < lox) { lox = x2 }
        if (x2 > hix) { hix = x2 }
        if (x3 < lox) { lox = x3 }
        if (x3 > hix) { hix = x3 }
        i64 loy = y1
        i64 hiy = y1
        if (y2 < loy) { loy = y2 }
        if (y2 > hiy) { hiy = y2 }
        if (y3 < loy) { loy = y3 }
        if (y3 > hiy) { hiy = y3 }
        return (hix - lox) * (hiy - loy)
    """)
    add("tri_is_equilateral_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 ab = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        i64 bc = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
        i64 ca = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
        if (ab == bc && bc == ca) { return 1 }
        return 0
    """)
    add("tri_is_isosceles_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 ab = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
        i64 bc = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
        i64 ca = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
        if (ab == bc || bc == ca || ca == ab) { return 1 }
        return 0
    """)
    add("tri_right_vertex_index_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3", """
        i64 a = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        if (a == 0) { return -1 }
        i64 da = (x2 - x1) * (x3 - x1) + (y2 - y1) * (y3 - y1)
        if (da == 0) { return 0 }
        i64 db = (x1 - x2) * (x3 - x2) + (y1 - y2) * (y3 - y2)
        if (db == 0) { return 1 }
        i64 dc = (x1 - x3) * (x2 - x3) + (y1 - y3) * (y2 - y3)
        if (dc == 0) { return 2 }
        return -1
    """)
    # --- многоугольники (плоский dyn i64[] p = [x0,y0,x1,y1,...]) ---
    add("poly_area2_signed_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            s += p[2 * i] * p[2 * j + 1] - p[2 * j] * p[2 * i + 1]
            i++
        }
        return s
    """)
    add("poly_area2_abs_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            s += p[2 * i] * p[2 * j + 1] - p[2 * j] * p[2 * i + 1]
            i++
        }
        return abs(s)
    """)
    add("poly_perimeter_manhattan_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            s += abs(p[2 * j] - p[2 * i]) + abs(p[2 * j + 1] - p[2 * i + 1])
            i++
        }
        return s
    """)
    add("poly_edge_len_sq_sum_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            i64 dx = p[2 * j] - p[2 * i]
            i64 dy = p[2 * j + 1] - p[2 * i + 1]
            s += dx * dx + dy * dy
            i++
        }
        return s
    """)
    add("poly_bbox_width_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 lo = p[0]
        i64 hi = p[0]
        i64 i = 1
        while (i < n) {
            if (p[2 * i] < lo) { lo = p[2 * i] }
            if (p[2 * i] > hi) { hi = p[2 * i] }
            i++
        }
        return hi - lo
    """)
    add("poly_bbox_height_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 lo = p[1]
        i64 hi = p[1]
        i64 i = 1
        while (i < n) {
            if (p[2 * i + 1] < lo) { lo = p[2 * i + 1] }
            if (p[2 * i + 1] > hi) { hi = p[2 * i + 1] }
            i++
        }
        return hi - lo
    """)
    add("poly_bbox_area_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 lox = p[0]
        i64 hix = p[0]
        i64 loy = p[1]
        i64 hiy = p[1]
        i64 i = 1
        while (i < n) {
            if (p[2 * i] < lox) { lox = p[2 * i] }
            if (p[2 * i] > hix) { hix = p[2 * i] }
            if (p[2 * i + 1] < loy) { loy = p[2 * i + 1] }
            if (p[2 * i + 1] > hiy) { hiy = p[2 * i + 1] }
            i++
        }
        return (hix - lox) * (hiy - loy)
    """)
    add("poly_centroid_num_x_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            i64 cr = p[2 * i] * p[2 * j + 1] - p[2 * j] * p[2 * i + 1]
            s += cr * (p[2 * i] + p[2 * j])
            i++
        }
        return s
    """)
    add("poly_centroid_num_y_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            i64 cr = p[2 * i] * p[2 * j + 1] - p[2 * j] * p[2 * i + 1]
            s += cr * (p[2 * i + 1] + p[2 * j + 1])
            i++
        }
        return s
    """)
    add("poly_orientation_sign_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        i64 s = 0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            s += p[2 * i] * p[2 * j + 1] - p[2 * j] * p[2 * i + 1]
            i++
        }
        if (s > 0) { return 1 }
        if (s < 0) { return -1 }
        return 0
    """)
    add("poly_is_convex_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        i64 sgn = 0
        i64 i = 0
        while (i < n) {
            i64 pv = i - 1
            if (pv < 0) { pv = n - 1 }
            i64 nx = i + 1
            if (nx >= n) { nx = 0 }
            i64 e1x = p[2 * i] - p[2 * pv]
            i64 e1y = p[2 * i + 1] - p[2 * pv + 1]
            i64 e2x = p[2 * nx] - p[2 * i]
            i64 e2y = p[2 * nx + 1] - p[2 * i + 1]
            i64 cr = e1x * e2y - e1y * e2x
            if (cr != 0) {
                if (sgn == 0) {
                    if (cr > 0) { sgn = 1 } else { sgn = -1 }
                } else {
                    if (sgn > 0 && cr < 0) { return 0 }
                    if (sgn < 0 && cr > 0) { return 0 }
                }
            }
            i++
        }
        if (sgn == 0) { return 0 }
        return 1
    """)
    add("poly_is_strictly_convex_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        i64 sgn = 0
        i64 i = 0
        while (i < n) {
            i64 pv = i - 1
            if (pv < 0) { pv = n - 1 }
            i64 nx = i + 1
            if (nx >= n) { nx = 0 }
            i64 e1x = p[2 * i] - p[2 * pv]
            i64 e1y = p[2 * i + 1] - p[2 * pv + 1]
            i64 e2x = p[2 * nx] - p[2 * i]
            i64 e2y = p[2 * nx + 1] - p[2 * i + 1]
            i64 cr = e1x * e2y - e1y * e2x
            if (cr == 0) { return 0 }
            if (sgn == 0) {
                if (cr > 0) { sgn = 1 } else { sgn = -1 }
            } else {
                if (sgn > 0 && cr < 0) { return 0 }
                if (sgn < 0 && cr > 0) { return 0 }
            }
            i++
        }
        return 1
    """)
    add("poly_point_on_boundary_i64", "i64", "dyn i64[] p, i64 px, i64 py", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        if (n == 1) {
            if (px == p[0] && py == p[1]) { return 1 }
            return 0
        }
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            if (seg_point_on_i64(px, py, p[2 * i], p[2 * i + 1], p[2 * j], p[2 * j + 1]) == 1) { return 1 }
            i++
        }
        return 0
    """)
    add("poly_point_inside_i64", "i64", "dyn i64[] p, i64 px, i64 py", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        if (poly_point_on_boundary_i64(p, px, py) == 1) { return 1 }
        if (n < 3) { return 0 }
        i64 inside = 0
        i64 j = n - 1
        i64 i = 0
        while (i < n) {
            i64 xi = p[2 * i]
            i64 yi = p[2 * i + 1]
            i64 xj = p[2 * j]
            i64 yj = p[2 * j + 1]
            i64 bi = 0
            if (yi > py) { bi = 1 }
            i64 bj = 0
            if (yj > py) { bj = 1 }
            if (bi != bj) {
                i64 dy = yj - yi
                i64 lhs = (px - xi) * dy
                i64 rhs = (py - yi) * (xj - xi)
                i64 crossing = 0
                if (dy > 0) { if (lhs < rhs) { crossing = 1 } } else { if (lhs > rhs) { crossing = 1 } }
                if (crossing == 1) {
                    if (inside == 0) { inside = 1 } else { inside = 0 }
                }
            }
            j = i
            i++
        }
        return inside
    """)
    add("poly_max_x_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 m = p[0]
        i64 i = 1
        while (i < n) {
            if (p[2 * i] > m) { m = p[2 * i] }
            i++
        }
        return m
    """)
    add("poly_min_x_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 m = p[0]
        i64 i = 1
        while (i < n) {
            if (p[2 * i] < m) { m = p[2 * i] }
            i++
        }
        return m
    """)
    add("poly_max_y_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 m = p[1]
        i64 i = 1
        while (i < n) {
            if (p[2 * i + 1] > m) { m = p[2 * i + 1] }
            i++
        }
        return m
    """)
    add("poly_min_y_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n == 0) { return 0 }
        i64 m = p[1]
        i64 i = 1
        while (i < n) {
            if (p[2 * i + 1] < m) { m = p[2 * i + 1] }
            i++
        }
        return m
    """)
    add("poly_diagonals_count_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        return n * (n - 3) / 2
    """)
    add("poly_interior_angle_sum_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        return (n - 2) * 180
    """)
    add("poly_all_edges_equal_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        i64 dx0 = p[2] - p[0]
        i64 dy0 = p[3] - p[1]
        i64 ref = dx0 * dx0 + dy0 * dy0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            if (j >= n) { j = 0 }
            i64 dx = p[2 * j] - p[2 * i]
            i64 dy = p[2 * j + 1] - p[2 * i + 1]
            if (dx * dx + dy * dy != ref) { return 0 }
            i++
        }
        return 1
    """)
    add("poly_count_right_angles_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        i64 cnt = 0
        i64 i = 0
        while (i < n) {
            i64 pv = i - 1
            if (pv < 0) { pv = n - 1 }
            i64 nx = i + 1
            if (nx >= n) { nx = 0 }
            i64 dt = (p[2 * pv] - p[2 * i]) * (p[2 * nx] - p[2 * i]) + (p[2 * pv + 1] - p[2 * i + 1]) * (p[2 * nx + 1] - p[2 * i + 1])
            if (dt == 0) { cnt++ }
            i++
        }
        return cnt
    """)
    add("poly_count_acute_angles_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        i64 cnt = 0
        i64 i = 0
        while (i < n) {
            i64 pv = i - 1
            if (pv < 0) { pv = n - 1 }
            i64 nx = i + 1
            if (nx >= n) { nx = 0 }
            i64 dt = (p[2 * pv] - p[2 * i]) * (p[2 * nx] - p[2 * i]) + (p[2 * pv + 1] - p[2 * i + 1]) * (p[2 * nx + 1] - p[2 * i + 1])
            if (dt > 0) { cnt++ }
            i++
        }
        return cnt
    """)
    add("poly_count_obtuse_angles_i64", "i64", "dyn i64[] p", """
        i64 n = len(p) / 2
        if (n < 3) { return 0 }
        i64 cnt = 0
        i64 i = 0
        while (i < n) {
            i64 pv = i - 1
            if (pv < 0) { pv = n - 1 }
            i64 nx = i + 1
            if (nx >= n) { nx = 0 }
            i64 dt = (p[2 * pv] - p[2 * i]) * (p[2 * nx] - p[2 * i]) + (p[2 * pv + 1] - p[2 * i + 1]) * (p[2 * nx + 1] - p[2 * i + 1])
            if (dt < 0) { cnt++ }
            i++
        }
        return cnt
    """)
    # --- прямоугольники (x1,y1,x2,y2 — противоположные углы, порядок не важен) ---
    add("rect_width_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(x2 - x1)
    """)
    add("rect_height_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(y2 - y1)
    """)
    add("rect_area_corners_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return abs(x2 - x1) * abs(y2 - y1)
    """)
    add("rect_perimeter_corners_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return 2 * (abs(x2 - x1) + abs(y2 - y1))
    """)
    add("rect_is_square_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (abs(x2 - x1) == abs(y2 - y1)) { return 1 }
        return 0
    """)
    add("rect_is_degenerate_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (x1 == x2 || y1 == y2) { return 1 }
        return 0
    """)
    add("rect_min_x_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (x1 < x2) { return x1 }
        return x2
    """)
    add("rect_max_x_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (x1 > x2) { return x1 }
        return x2
    """)
    add("rect_min_y_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (y1 < y2) { return y1 }
        return y2
    """)
    add("rect_max_y_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        if (y1 > y2) { return y1 }
        return y2
    """)
    add("rect_contains_point_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 px, i64 py", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        if (px >= lox && px <= hix && py >= loy && py <= hiy) { return 1 }
        return 0
    """)
    add("rect_contains_point_strict_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 px, i64 py", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        if (px > lox && px < hix && py > loy && py < hiy) { return 1 }
        return 0
    """)
    add("rect_contains_rect_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        if (ilox >= lox && ihix <= hix && iloy >= loy && ihiy <= hiy) { return 1 }
        return 0
    """)
    add("rect_intersects_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        if (hix < ilox) { return 0 }
        if (ihix < lox) { return 0 }
        if (hiy < iloy) { return 0 }
        if (ihiy < loy) { return 0 }
        return 1
    """)
    add("rect_intersection_width_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 lo = lox
        if (ilox > lo) { lo = ilox }
        i64 hi = hix
        if (ihix < hi) { hi = ihix }
        i64 w = hi - lo
        if (w < 0) { return 0 }
        return w
    """)
    add("rect_intersection_height_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        i64 lo = loy
        if (iloy > lo) { lo = iloy }
        i64 hi = hiy
        if (ihiy < hi) { hi = ihiy }
        i64 h = hi - lo
        if (h < 0) { return 0 }
        return h
    """)
    add("rect_intersection_area_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        i64 lo = lox
        if (ilox > lo) { lo = ilox }
        i64 hi = hix
        if (ihix < hi) { hi = ihix }
        i64 w = hi - lo
        if (w < 0) { w = 0 }
        i64 lo2 = loy
        if (iloy > lo2) { lo2 = iloy }
        i64 hi2 = hiy
        if (ihiy < hi2) { hi2 = ihiy }
        i64 h = hi2 - lo2
        if (h < 0) { h = 0 }
        return w * h
    """)
    add("rect_union_area_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 area_a = abs(x2 - x1) * abs(y2 - y1)
        i64 area_b = abs(a2 - a1) * abs(b2 - b1)
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        i64 lo = lox
        if (ilox > lo) { lo = ilox }
        i64 hi = hix
        if (ihix < hi) { hi = ihix }
        i64 w = hi - lo
        if (w < 0) { w = 0 }
        i64 lo2 = loy
        if (iloy > lo2) { lo2 = iloy }
        i64 hi2 = hiy
        if (ihiy < hi2) { hi2 = ihiy }
        i64 h = hi2 - lo2
        if (h < 0) { h = 0 }
        return area_a + area_b - w * h
    """)
    add("rect_center_x2_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return x1 + x2
    """)
    add("rect_center_y2_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return y1 + y2
    """)
    add("rect_center_x_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return (x1 + x2) / 2
    """)
    add("rect_center_y_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return (y1 + y2) / 2
    """)
    add("rect_diagonal_sq_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        i64 w = abs(x2 - x1)
        i64 h = abs(y2 - y1)
        return w * w + h * h
    """)
    add("rect_gap_dx_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        if (hix < ilox) { return ilox - hix }
        if (ihix < lox) { return lox - ihix }
        return 0
    """)
    add("rect_gap_dy_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        if (hiy < iloy) { return iloy - hiy }
        if (ihiy < loy) { return loy - ihiy }
        return 0
    """)
    add("rect_gap_manhattan_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        i64 gx = 0
        if (hix < ilox) { gx = ilox - hix }
        if (ihix < lox) { gx = lox - ihix }
        i64 gy = 0
        if (hiy < iloy) { gy = iloy - hiy }
        if (ihiy < loy) { gy = loy - ihiy }
        return gx + gy
    """)
    add("rect_gap_chebyshev_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        i64 gx = 0
        if (hix < ilox) { gx = ilox - hix }
        if (ihix < lox) { gx = lox - ihix }
        i64 gy = 0
        if (hiy < iloy) { gy = iloy - hiy }
        if (ihiy < loy) { gy = loy - ihiy }
        if (gx > gy) { return gx }
        return gy
    """)
    add("rect_adjacent_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 lox = x1
        i64 hix = x2
        if (lox > hix) { i64 t = lox; lox = hix; hix = t }
        i64 loy = y1
        i64 hiy = y2
        if (loy > hiy) { i64 t = loy; loy = hiy; hiy = t }
        i64 ilox = a1
        i64 ihix = a2
        if (ilox > ihix) { i64 t = ilox; ilox = ihix; ihix = t }
        i64 iloy = b1
        i64 ihiy = b2
        if (iloy > ihiy) { i64 t = iloy; iloy = ihiy; ihiy = t }
        i64 xlo = lox
        if (ilox > xlo) { xlo = ilox }
        i64 xhi = hix
        if (ihix < xhi) { xhi = ihix }
        i64 xov = xhi - xlo
        i64 ylo = loy
        if (iloy > ylo) { ylo = iloy }
        i64 yhi = hiy
        if (ihiy < yhi) { yhi = ihiy }
        i64 yov = yhi - ylo
        if ((hix == ilox || ihix == lox) && yov > 0) { return 1 }
        if ((hiy == iloy || ihiy == loy) && xov > 0) { return 1 }
        return 0
    """)
    add("rect_aspect_cmp_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2", """
        i64 wa = abs(x2 - x1)
        i64 ha = abs(y2 - y1)
        i64 wb = abs(a2 - a1)
        i64 hb = abs(b2 - b1)
        i64 lhs = wa * hb
        i64 rhs = wb * ha
        if (lhs > rhs) { return 1 }
        if (lhs < rhs) { return -1 }
        return 0
    """)

    # --- окружности (r берётся по модулю) ---
    add("circle_diameter_i64", "i64", "i64 cx, i64 cy, i64 r", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        return 2 * rr
    """)
    add("circle_point_class_i64", "i64", "i64 cx, i64 cy, i64 r, i64 px, i64 py", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        i64 dx = px - cx
        i64 dy = py - cy
        i64 d2 = dx * dx + dy * dy
        i64 r2 = rr * rr
        if (d2 < r2) { return -1 }
        if (d2 == r2) { return 0 }
        return 1
    """)
    add("circle_chord_len_sq_i64", "i64", "i64 cx, i64 cy, i64 r, i64 d", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        i64 dd = d
        if (dd < 0) { dd = -dd }
        i64 v = rr * rr - dd * dd
        if (v <= 0) { return 0 }
        return 4 * v
    """)
    add("circle_bbox_area_i64", "i64", "i64 cx, i64 cy, i64 r", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        return 4 * rr * rr
    """)
    add("circle_lattice_on_count_i64", "i64", "i64 cx, i64 cy, i64 r", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        i64 r2 = rr * rr
        i64 cnt = 0
        i64 dx = -rr
        while (dx <= rr) {
            i64 dy = -rr
            while (dy <= rr) {
                if (dx * dx + dy * dy == r2) { cnt++ }
                dy++
            }
            dx++
        }
        return cnt
    """)
    add("circle_lattice_inside_count_i64", "i64", "i64 cx, i64 cy, i64 r", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        i64 r2 = rr * rr
        i64 cnt = 0
        i64 dx = -rr
        while (dx <= rr) {
            i64 dy = -rr
            while (dy <= rr) {
                if (dx * dx + dy * dy <= r2) { cnt++ }
                dy++
            }
            dx++
        }
        return cnt
    """)
    add("circle_intersect_count_i64", "i64", "i64 c1x, i64 c1y, i64 r1, i64 c2x, i64 c2y, i64 r2", """
        i64 a1 = r1
        if (a1 < 0) { a1 = -a1 }
        i64 a2 = r2
        if (a2 < 0) { a2 = -a2 }
        i64 dx = c2x - c1x
        i64 dy = c2y - c1y
        i64 d2 = dx * dx + dy * dy
        i64 sum = a1 + a2
        i64 dif = a1 - a2
        if (dif < 0) { dif = -dif }
        if (d2 == 0 && a1 == a2) { return -1 }
        if (d2 > sum * sum) { return 0 }
        if (d2 < dif * dif) { return 0 }
        if (d2 == sum * sum) { return 1 }
        if (d2 == dif * dif) { return 1 }
        return 2
    """)
    add("circle_area_pi1e6_i64", "i64", "i64 cx, i64 cy, i64 r", """
        i64 rr = r
        if (rr < 0) { rr = -rr }
        return rr * rr * 3141592 / 1000000
    """)
    add("circle_annulus_pi1e6_i64", "i64", "i64 cx, i64 cy, i64 ri, i64 ro", """
        i64 a = ri
        if (a < 0) { a = -a }
        i64 b = ro
        if (b < 0) { b = -b }
        if (b <= a) { return 0 }
        return (b * b - a * a) * 3141592 / 1000000
    """)
    add("circle_sector_pi1e6_i64", "i64", "i64 cx, i64 cy, i64 r, i64 k, i64 parts", """
        if (parts <= 0) { return 0 }
        i64 kk = k
        if (kk < 0) { kk = 0 }
        if (kk > parts) { kk = parts }
        i64 rr = r
        if (rr < 0) { rr = -rr }
        return rr * rr * 3141592 * kk / (1000000 * parts)
    """)

    # --- решётка и сетка ---
    add("lattice_rect_count_i64", "i64", "i64 x1, i64 y1, i64 x2, i64 y2", """
        return (abs(x2 - x1) + 1) * (abs(y2 - y1) + 1)
    """)
    add("grid_neighbors4_count_i64", "i64", "i64 r, i64 c, i64 rows, i64 cols", """
        if (rows <= 0 || cols <= 0) { return -1 }
        if (r < 0 || r >= rows || c < 0 || c >= cols) { return -1 }
        i64 cnt = 0
        if (r > 0) { cnt++ }
        if (r < rows - 1) { cnt++ }
        if (c > 0) { cnt++ }
        if (c < cols - 1) { cnt++ }
        return cnt
    """)
    add("grid_neighbors8_count_i64", "i64", "i64 r, i64 c, i64 rows, i64 cols", """
        if (rows <= 0 || cols <= 0) { return -1 }
        if (r < 0 || r >= rows || c < 0 || c >= cols) { return -1 }
        i64 cnt = 0
        i64 dr = -1
        while (dr <= 1) {
            i64 dc = -1
            while (dc <= 1) {
                if (dr != 0 || dc != 0) {
                    i64 nr = r + dr
                    i64 nc = c + dc
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols) { cnt++ }
                }
                dc++
            }
            dr++
        }
        return cnt
    """)


geom_family_new()

# ============================ UTF8/SET/CONV-8 ============================
# Definitions fixed here and mirrored in gen_b8.py:
# - UTF-8 decode: valid lead bytes are C2-DF (2), E0-EF (3), F0-F4 (4) with
#   continuation bytes 80-BF and overlong/surrogate/range guards on byte 2
#   (E0: A0.., ED: ..9F, F0: 90.., F4: ..8F). Any other byte, any element
#   outside 0..255, truncated or bad continuation gives codepoint -1 and
#   advances exactly 1 byte. codepoints_to_utf8_str maps every invalid
#   codepoint (-1, surrogate, >10FFFF) to one '?' (63).
# - str_utf8_slice/take/drop/take_last/drop_last are byte preserving (they
#   cut on codepoint boundaries); str_utf8_reverse goes through codepoints,
#   so invalid bytes become '?' there (their original bytes are lost in
#   the codepoints list by definition).
# - str bytes are unsigned-converted: i64 b = s[i]; if (b < 0) { b += 256 }.
#   Raw byte strings are built only with mall(i8, n+1) buffers, never chr().
# - iset_to_bitmask returns -1 when any element is outside 0..62 (checked
#   on the normalized set); powerset with n>20 returns empty.
# - bytes_rle pairs are [count, value]; decode returns empty on odd
#   length, count<=0 or value outside 0..255; encode returns empty when
#   any input element is outside 0..255.
# - bytes_histogram counts only values 0..255; distinct/most_frequent use
#   that histogram (most_frequent: tie goes to the smaller byte, -1 if none).
# - str_parse_grouped_int removes every '_' byte, then parses decimal with
#   the existing str_to_int_base_i64 semantics (invalid or empty gives 0).
# - parse_bool_str_i32: exact "true"/"1"/"yes" -> 1, "false"/"0"/"no" -> 0,
#   anything else -> -1.

def misc_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)

    # ---------------- UTF-8 core ----------------
    add("utf8_is_valid_cp_i64", "i32", "i64 cp", """
    if (cp < 0) { return 0 }
    if (cp > 1114111) { return 0 }
    if (cp >= 55296 && cp <= 57343) { return 0 }
    return 1
    """)

    add("utf8_bytes_len_cp_i64", "i64", "i64 cp", """
    if (utf8_is_valid_cp_i64(cp) == 0) { return 0 }
    if (cp < 128) { return 1 }
    if (cp < 2048) { return 2 }
    if (cp < 65536) { return 3 }
    return 4
    """)

    add("utf8_encode_cp_i64", "dyn i64[]", "i64 cp", """
    dyn i64[] out
    if (utf8_is_valid_cp_i64(cp) == 0) { return out }
    if (cp < 128) { push(out, cp) } elif (cp < 2048) { push(out, 192 + cp / 64); push(out, 128 + cp % 64) } elif (cp < 65536) { push(out, 224 + cp / 4096); push(out, 128 + (cp / 64) % 64); push(out, 128 + cp % 64) } else { push(out, 240 + cp / 262144); push(out, 128 + (cp / 4096) % 64); push(out, 128 + (cp / 64) % 64); push(out, 128 + cp % 64) }
    return out
    """)

    add("utf8_decode_len_at_i64", "i64", "dyn i64[] bs, i64 pos", """
    if (pos < 0) { return 0 }
    if (pos >= len(bs)) { return 0 }
    i64 b0 = bs[pos]
    if (b0 < 0 || b0 > 255) { return 1 }
    if (b0 < 128) { return 1 }
    i64 need = 0
    if (b0 >= 194 && b0 <= 223) { need = 2 } elif (b0 >= 224 && b0 <= 239) { need = 3 } elif (b0 >= 240 && b0 <= 244) { need = 4 } else { return 1 }
    if (pos + need > len(bs)) { return 1 }
    i64 j = 1
    while (j < need) {
        i64 bj = bs[pos + j]
        if (bj < 128 || bj > 191) { return 1 }
        j++
    }
    i64 b1 = bs[pos + 1]
    if (need == 3 && b0 == 224 && b1 < 160) { return 1 }
    if (need == 3 && b0 == 237 && b1 > 159) { return 1 }
    if (need == 4 && b0 == 240 && b1 < 144) { return 1 }
    if (need == 4 && b0 == 244 && b1 > 143) { return 1 }
    return need
    """)

    add("utf8_decode_at_i64", "i64", "dyn i64[] bs, i64 pos", """
    if (pos < 0 || pos >= len(bs)) { return -1 }
    i64 b0 = bs[pos]
    if (b0 < 0 || b0 > 255) { return -1 }
    if (b0 < 128) { return b0 }
    i64 need = utf8_decode_len_at_i64(bs, pos)
    if (need == 1) { return -1 }
    if (need == 2) { return (b0 & 31) * 64 + (bs[pos + 1] & 63) }
    if (need == 3) { return (b0 & 15) * 4096 + (bs[pos + 1] & 63) * 64 + (bs[pos + 2] & 63) }
    return (b0 & 7) * 262144 + (bs[pos + 1] & 63) * 4096 + (bs[pos + 2] & 63) * 64 + (bs[pos + 3] & 63)
    """)

    add("utf8_codepoints_i64", "dyn i64[]", "dyn i64[] bs", """
    dyn i64[] out
    i64 i = 0
    while (i < len(bs)) {
        push(out, utf8_decode_at_i64(bs, i))
        i64 step = utf8_decode_len_at_i64(bs, i)
        if (step <= 0) { step = 1 }
        i += step
    }
    return out
    """)

    add("str_to_bytes_i64", "dyn i64[]", "str s", """
    dyn i64[] out
    i64 i = 0
    while (i < len(s)) { i64 b = s[i]; if (b < 0) { b += 256 } push(out, b); i++ }
    return out
    """)

    add("str_utf8_from_bytes_i64", "str", "dyn i64[] bs", """
    str r = mall(i8, len(bs) + 1)
    i64 k = 0
    while (k < len(bs)) { i64 v = bs[k]; if (v < 0) { v = 0 } if (v > 255) { v = 255 } r[k] = v; k++ }
    r[k] = 0
    return r
    """)

    add("str_utf8_codepoints_i64", "dyn i64[]", "str s", """
    dyn i64[] bs = str_to_bytes_i64(s)
    return utf8_codepoints_i64(bs)
    """)

    add("codepoints_to_utf8_str_i64", "str", "dyn i64[] cps", """
    str r = ""
    i64 i = 0
    while (i < len(cps)) {
        i64 cp = cps[i]
        if (utf8_is_valid_cp_i64(cp) == 1) { r = r + chr(cp) } else { r = r + chr(63) }
        i++
    }
    return r
    """)

    add("str_utf8_char_count_i64", "i64", "str s", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    return len(cps)
    """)

    add("str_utf8_is_valid_i64", "i32", "str s", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    i64 i = 0
    while (i < len(cps)) {
        if (cps[i] == -1) { return 0 }
        i++
    }
    return 1
    """)

    add("str_utf8_nth_cp_i64", "i64", "str s, i64 n", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    if (n < 0 || n >= len(cps)) { return -1 }
    return cps[n]
    """)

    add("str_utf8_byte_offset_of_char_i64", "i64", "str s, i64 n", """
    if (n < 0) { return -1 }
    dyn i64[] bs = str_to_bytes_i64(s)
    i64 chars = 0
    i64 i = 0
    while (i < len(bs)) {
        if (chars == n) { return i }
        i64 step = utf8_decode_len_at_i64(bs, i)
        if (step <= 0) { step = 1 }
        i += step
        chars++
    }
    return -1
    """)

    add("str_utf8_slice_i64", "str", "str s, i64 a, i64 b", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    i64 n = len(cps)
    if (a < 0) { a = 0 }
    if (b > n) { b = n }
    if (b <= a) { return "" }
    i64 ba = str_utf8_byte_offset_of_char_i64(s, a)
    i64 bb = len(s)
    if (b < n) { bb = str_utf8_byte_offset_of_char_i64(s, b) }
    if (ba < 0) { ba = len(s) }
    if (bb < 0) { bb = len(s) }
    return str_slice(s, ba, bb)
    """)

    add("str_utf8_reverse_i64", "str", "str s", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    dyn i64[] rev
    i64 i = len(cps) - 1
    while (i >= 0) { push(rev, cps[i]); i-- }
    return codepoints_to_utf8_str_i64(rev)
    """)

    add("str_utf8_take_i64", "str", "str s, i64 n", """
    if (n <= 0) { return "" }
    return str_utf8_slice_i64(s, 0, n)
    """)

    add("str_utf8_drop_i64", "str", "str s, i64 n", """
    if (n <= 0) { return s }
    return str_utf8_slice_i64(s, n, str_utf8_char_count_i64(s))
    """)

    add("str_utf8_take_last_i64", "str", "str s, i64 n", """
    if (n <= 0) { return "" }
    i64 cnt = str_utf8_char_count_i64(s)
    if (n >= cnt) { return s }
    return str_utf8_slice_i64(s, cnt - n, cnt)
    """)

    add("str_utf8_drop_last_i64", "str", "str s, i64 n", """
    if (n <= 0) { return s }
    i64 cnt = str_utf8_char_count_i64(s)
    if (n >= cnt) { return "" }
    return str_utf8_slice_i64(s, 0, cnt - n)
    """)

    add("str_utf8_index_of_cp_i64", "i64", "str s, i64 cp", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    i64 i = 0
    while (i < len(cps)) {
        if (cps[i] == cp) { return i }
        i++
    }
    return -1
    """)

    add("str_utf8_last_index_of_cp_i64", "i64", "str s, i64 cp", """
    dyn i64[] cps = str_utf8_codepoints_i64(s)
    i64 i = len(cps) - 1
    while (i >= 0) {
        if (cps[i] == cp) { return i }
        i--
    }
    return -1
    """)

    add("str_utf8_chars_i64", "dyn str[]", "str s", """
    dyn str[] out
    i64 n = str_utf8_char_count_i64(s)
    i64 i = 0
    while (i < n) { push(out, str_utf8_slice_i64(s, i, i + 1)); i++ }
    return out
    """)

    # ---------------- integer sets (iset) ----------------
    add("iset_normalize_copy_i64", "dyn i64[]", "dyn i64[] a", """
    return i64arr_dedupe(i64arr_sorted_copy(a))
    """)

    add("iset_contains_i64", "i32", "dyn i64[] a, i64 v", """
    i64 i = 0
    while (i < len(a)) {
        if (a[i] == v) { return 1 }
        i++
    }
    return 0
    """)

    add("iset_union_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] both = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    i64 i = 0
    while (i < len(bn)) { push(both, bn[i]); i++ }
    return iset_normalize_copy_i64(both)
    """)

    add("iset_intersect_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    dyn i64[] out
    i64 i = 0
    while (i < len(an)) {
        if (iset_contains_i64(bn, an[i]) == 1) { push(out, an[i]) }
        i++
    }
    return out
    """)

    add("iset_diff_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    dyn i64[] out
    i64 i = 0
    while (i < len(an)) {
        if (iset_contains_i64(bn, an[i]) == 0) { push(out, an[i]) }
        i++
    }
    return out
    """)

    add("iset_symdiff_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] d1 = iset_diff_copy_i64(a, b)
    dyn i64[] d2 = iset_diff_copy_i64(b, a)
    i64 i = 0
    while (i < len(d2)) { push(d1, d2[i]); i++ }
    return iset_normalize_copy_i64(d1)
    """)

    add("iset_subset_i64", "i32", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    i64 i = 0
    while (i < len(an)) {
        if (iset_contains_i64(bn, an[i]) == 0) { return 0 }
        i++
    }
    return 1
    """)

    add("iset_superset_i64", "i32", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    i64 i = 0
    while (i < len(bn)) {
        if (iset_contains_i64(an, bn[i]) == 0) { return 0 }
        i++
    }
    return 1
    """)

    add("iset_equals_i64", "i32", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    if (len(an) != len(bn)) { return 0 }
    i64 i = 0
    while (i < len(an)) {
        if (an[i] != bn[i]) { return 0 }
        i++
    }
    return 1
    """)

    add("iset_disjoint_i64", "i32", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    i64 i = 0
    while (i < len(an)) {
        if (iset_contains_i64(bn, an[i]) == 1) { return 0 }
        i++
    }
    return 1
    """)

    add("iset_insert_copy_i64", "dyn i64[]", "dyn i64[] a, i64 v", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (iset_contains_i64(an, v) == 1) { return an }
    push(an, v)
    return iset_normalize_copy_i64(an)
    """)

    add("iset_remove_copy_i64", "dyn i64[]", "dyn i64[] a, i64 v", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] out
    i64 i = 0
    while (i < len(an)) {
        if (an[i] != v) { push(out, an[i]) }
        i++
    }
    return out
    """)

    add("iset_toggle_copy_i64", "dyn i64[]", "dyn i64[] a, i64 v", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (iset_contains_i64(an, v) == 1) {
        dyn i64[] out
        i64 i = 0
        while (i < len(an)) {
            if (an[i] != v) { push(out, an[i]) }
            i++
        }
        return out
    }
    push(an, v)
    return iset_normalize_copy_i64(an)
    """)

    add("iset_from_range_i64", "dyn i64[]", "i64 lo, i64 hi", """
    dyn i64[] out
    i64 v = lo
    while (v <= hi) { push(out, v); v++ }
    return out
    """)

    add("iset_to_bitmask_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    i64 mask = 0
    i64 i = 0
    while (i < len(an)) {
        i64 v = an[i]
        if (v < 0 || v > 62) { return -1 }
        i64 p = 1
        i64 k = 0
        while (k < v) { p = p * 2; k++ }
        mask += p
        i++
    }
    return mask
    """)

    add("iset_from_bitmask_i64", "dyn i64[]", "i64 mask", """
    dyn i64[] out
    if (mask < 0) { return out }
    i64 p = 1
    i64 v = 0
    while (v <= 62) {
        if ((mask & p) != 0) { push(out, v) }
        if (v < 62) { p = p * 2 }
        v++
    }
    return out
    """)

    add("iset_complement_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] universe", """
    dyn i64[] un = iset_normalize_copy_i64(universe)
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] out
    i64 i = 0
    while (i < len(un)) {
        if (iset_contains_i64(an, un[i]) == 0) { push(out, un[i]) }
        i++
    }
    return out
    """)

    add("iset_cardinality_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    return len(an)
    """)

    add("iset_sum_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    i64 s = 0
    i64 i = 0
    while (i < len(an)) { s += an[i]; i++ }
    return s
    """)

    add("iset_min_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (len(an) == 0) { return 0 }
    return an[0]
    """)

    add("iset_max_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (len(an) == 0) { return 0 }
    return an[len(an) - 1]
    """)

    add("iset_cartesian_flat_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] bn = iset_normalize_copy_i64(b)
    dyn i64[] out
    i64 i = 0
    while (i < len(an)) {
        i64 j = 0
        while (j < len(bn)) { push(out, an[i]); push(out, bn[j]); j++ }
        i++
    }
    return out
    """)

    add("iset_powerset_flat_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    dyn i64[] out
    i64 n = len(an)
    if (n > 20) { return out }
    i64 total = 1
    i64 t = 0
    while (t < n) { total = total * 2; t++ }
    i64 mask = 0
    while (mask < total) {
        i64 sz = 0
        i64 j = 0
        while (j < n) {
            i64 p = 1
            i64 k = 0
            while (k < j) { p = p * 2; k++ }
            if ((mask & p) != 0) { sz++ }
            j++
        }
        push(out, sz)
        j = 0
        while (j < n) {
            i64 p = 1
            i64 k = 0
            while (k < j) { p = p * 2; k++ }
            if ((mask & p) != 0) { push(out, an[j]) }
            j++
        }
        mask++
    }
    return out
    """)

    add("iset_median_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (len(an) == 0) { return 0 }
    return an[(len(an) - 1) / 2]
    """)

    add("iset_is_empty_i64", "i32", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (len(an) == 0) { return 1 }
    return 0
    """)

    add("iset_count_missing_i64", "i64", "dyn i64[] a, i64 lo, i64 hi", """
    if (lo > hi) { return 0 }
    dyn i64[] an = iset_normalize_copy_i64(a)
    i64 cnt = 0
    i64 v = lo
    while (v <= hi) {
        if (iset_contains_i64(an, v) == 0) { cnt++ }
        v++
    }
    return cnt
    """)

    add("iset_smallest_missing_nonneg_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    i64 v = 0
    while (iset_contains_i64(an, v) == 1) { v++ }
    return v
    """)

    add("iset_largest_gap_i64", "i64", "dyn i64[] a", """
    dyn i64[] an = iset_normalize_copy_i64(a)
    if (len(an) < 2) { return 0 }
    i64 best = 0
    i64 i = 1
    while (i < len(an)) {
        i64 g = an[i] - an[i - 1]
        if (g > best) { best = g }
        i++
    }
    return best
    """)

    add("iset_sum_between_i64", "i64", "dyn i64[] a, i64 lo, i64 hi", """
    if (lo > hi) { return 0 }
    dyn i64[] an = iset_normalize_copy_i64(a)
    i64 s = 0
    i64 i = 0
    while (i < len(an)) {
        if (an[i] >= lo && an[i] <= hi) { s += an[i] }
        i++
    }
    return s
    """)

    # ---------------- conversions ----------------
    add("int_to_binary_str_i64", "str", "i64 v", """
    return int_to_base_str_i64(v, 2)
    """)

    add("int_to_octal_str_i64", "str", "i64 v", """
    return int_to_base_str_i64(v, 8)
    """)

    add("int_to_hex_str_i64", "str", "i64 v", """
    return int_to_base_str_i64(v, 16)
    """)

    add("parse_binary_str_i64", "i64", "str s", """
    return str_to_int_base_i64(s, 2)
    """)

    add("parse_octal_str_i64", "i64", "str s", """
    return str_to_int_base_i64(s, 8)
    """)

    add("parse_hex_str_i64", "i64", "str s", """
    return str_to_int_base_i64(s, 16)
    """)

    add("parse_bool_str_i32", "i32", "str s", """
    if (str_cmp(s, "true") == 0) { return 1 }
    if (str_cmp(s, "1") == 0) { return 1 }
    if (str_cmp(s, "yes") == 0) { return 1 }
    if (str_cmp(s, "false") == 0) { return 0 }
    if (str_cmp(s, "0") == 0) { return 0 }
    if (str_cmp(s, "no") == 0) { return 0 }
    return -1
    """)

    add("str_parse_grouped_int_i64", "i64", "str s", """
    str clean = ""
    i64 i = 0
    while (i < len(s)) {
        i64 c = s[i]
        if (c < 0) { c += 256 }
        if (c >= 0 && c != 95) { clean = clean + chr(c) }
        i++
    }
    return str_to_int_base_i64(clean, 10)
    """)

    # ---------------- byte arrays ----------------
    add("bytes_sum_i64", "i64", "dyn i64[] a", """
    i64 s = 0
    i64 i = 0
    while (i < len(a)) { s += a[i]; i++ }
    return s
    """)

    add("bytes_xor_all_i64", "i64", "dyn i64[] a", """
    i64 x = 0
    i64 i = 0
    while (i < len(a)) { x = x ^ a[i]; i++ }
    return x
    """)

    add("bytes_to_hex_str_i64", "str", "dyn i64[] a", """
    str hexd = "0123456789abcdef"
    str r = ""
    i64 i = 0
    while (i < len(a)) { i64 v = a[i] & 255; r = r + chr(hexd[v / 16]) + chr(hexd[v % 16]); i++ }
    return r
    """)

    add("bytes_from_hex_str_i64", "dyn i64[]", "str s", """
    dyn i64[] out
    if (len(s) % 2 == 1) { return out }
    i64 i = 0
    while (i < len(s)) {
        i64 hi = hex_digit_val_i64(s[i])
        i64 lo = hex_digit_val_i64(s[i + 1])
        if (hi < 0 || lo < 0) { dyn i64[] bad; return bad }
        push(out, hi * 16 + lo)
        i += 2
    }
    return out
    """)

    add("bytes_histogram_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    i64 i = 0
    while (i < 256) { push(out, 0); i++ }
    i = 0
    while (i < len(a)) {
        if (a[i] >= 0 && a[i] <= 255) { out[a[i]] = out[a[i]] + 1 }
        i++
    }
    return out
    """)

    add("bytes_count_distinct_i64", "i64", "dyn i64[] a", """
    dyn i64[] hist = bytes_histogram_i64(a)
    i64 cnt = 0
    i64 i = 0
    while (i < 256) {
        if (hist[i] > 0) { cnt++ }
        i++
    }
    return cnt
    """)

    add("bytes_most_frequent_i64", "i64", "dyn i64[] a", """
    dyn i64[] hist = bytes_histogram_i64(a)
    i64 best = -1
    i64 bestc = 0
    i64 i = 0
    while (i < 256) {
        if (hist[i] > bestc) { bestc = hist[i]; best = i }
        i++
    }
    return best
    """)

    add("bytes_rle_encode_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) {
        if (a[i] < 0 || a[i] > 255) { dyn i64[] bad; return bad }
        i++
    }
    i = 0
    while (i < len(a)) {
        i64 v = a[i]
        i64 c = 1
        i++
        while (i < len(a) && a[i] == v) { c++; i++ }
        push(out, c)
        push(out, v)
    }
    return out
    """)

    add("bytes_rle_decode_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) {
        if (i + 1 >= len(a)) { dyn i64[] bad; return bad }
        i64 cnt = a[i]
        i64 v = a[i + 1]
        if (cnt <= 0 || v < 0 || v > 255) { dyn i64[] bad; return bad }
        i64 j = 0
        while (j < cnt) { push(out, v); j++ }
        i += 2
    }
    return out
    """)

    add("bytes_rotate_left_copy_i64", "dyn i64[]", "dyn i64[] a, i64 k", """
    dyn i64[] out
    i64 n = len(a)
    if (n == 0) { return out }
    i64 sh = k % n
    if (sh < 0) { sh += n }
    i64 i = 0
    while (i < n) { push(out, a[(i + sh) % n]); i++ }
    return out
    """)

    add("bytes_rotate_right_copy_i64", "dyn i64[]", "dyn i64[] a, i64 k", """
    return bytes_rotate_left_copy_i64(a, -k)
    """)

    add("bytes_reverse_copy_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    i64 i = len(a) - 1
    while (i >= 0) { push(out, a[i]); i-- }
    return out
    """)

    add("bytes_count_byte_i64", "i64", "dyn i64[] a, i64 v", """
    i64 cnt = 0
    i64 i = 0
    while (i < len(a)) {
        if (a[i] == v) { cnt++ }
        i++
    }
    return cnt
    """)

    add("bytes_index_of_i64", "i64", "dyn i64[] a, i64 v", """
    i64 i = 0
    while (i < len(a)) {
        if (a[i] == v) { return i }
        i++
    }
    return -1
    """)

    add("bytes_last_index_of_i64", "i64", "dyn i64[] a, i64 v", """
    i64 i = len(a) - 1
    while (i >= 0) {
        if (a[i] == v) { return i }
        i--
    }
    return -1
    """)

    add("bytes_take_i64", "dyn i64[]", "dyn i64[] a, i64 n", """
    dyn i64[] out
    if (n <= 0) { return out }
    i64 i = 0
    while (i < len(a) && i < n) { push(out, a[i]); i++ }
    return out
    """)

    add("bytes_drop_i64", "dyn i64[]", "dyn i64[] a, i64 n", """
    dyn i64[] out
    i64 i = 0
    if (n > 0) { i = n }
    while (i < len(a)) { push(out, a[i]); i++ }
    return out
    """)

    add("bytes_take_last_i64", "dyn i64[]", "dyn i64[] a, i64 n", """
    dyn i64[] out
    if (n <= 0) { return out }
    i64 start = 0
    if (n < len(a)) { start = len(a) - n }
    i64 i = start
    while (i < len(a)) { push(out, a[i]); i++ }
    return out
    """)

    add("bytes_drop_last_i64", "dyn i64[]", "dyn i64[] a, i64 n", """
    dyn i64[] out
    i64 end = len(a)
    if (n <= 0) { end = len(a) } elif (n >= len(a)) { end = 0 } else { end = len(a) - n }
    i64 i = 0
    while (i < end) { push(out, a[i]); i++ }
    return out
    """)

    add("bytes_concat_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    i = 0
    while (i < len(b)) { push(out, b[i]); i++ }
    return out
    """)

    add("bytes_slice_i64", "dyn i64[]", "dyn i64[] a, i64 x, i64 y", """
    dyn i64[] out
    if (x < 0) { x = 0 }
    if (y > len(a)) { y = len(a) }
    if (y <= x) { return out }
    i64 i = x
    while (i < y) { push(out, a[i]); i++ }
    return out
    """)

    add("bytes_is_valid_i64", "i32", "dyn i64[] a", """
    i64 i = 0
    while (i < len(a)) {
        if (a[i] < 0 || a[i] > 255) { return 0 }
        i++
    }
    return 1
    """)


misc_family_new()

# ============================ КОНВЕРСИИ/ВЕРОЯТНОСТИ-9 ============================
def convprob_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)































































    # Помощники для prob_*: переполнение i64 при степени/произведении.
    # Возвращают 1, если результат не влезает в i64 (тогда prob_* отдают 0
    # вместо аварийного деления на ноль).
    add("prob_mul_overflows_i64", "i32", "i64 a, i64 b", """
        if (a == 0 || b == 0) { return 0 }
        if (a == -1 && b == -9223372036854775808 - 1) { return 1 }
        if (b == -1 && a == -9223372036854775808 - 1) { return 1 }
        i64 r = a * b
        if (a != 0 && r / a != b) { return 1 }
        return 0
    """)

    add("prob_pow_overflows_i64", "i32", "i64 base, i64 n", """
        if (n <= 0) { return 0 }
        if (base == 0 || base == 1) { return 0 }
        if (base == -1) { return 0 }
        i64 r = 1
        i64 i = 0
        while (i < n) {
            if (prob_mul_overflows_i64(r, base) == 1) { return 1 }
            r = r * base
            i++
        }
        return 0
    """)

    add("prob_binomial_pmf_x1000000_i64", "i64", "i64 n, i64 k, i64 pn, i64 pd", """
        if (pd <= 0 || pn < 0 || pn > pd || n < 0) { return 0 }
        if (k < 0 || k > n) { return 0 }
        if (prob_pow_overflows_i64(pd, n) == 1) { return 0 }
        i64 den = 1
        i64 i = 0
        while (i < n) { den *= pd; i++ }
        # Считаем числитель по слогам, сокращая на den на каждом шаге, чтобы
        # binomial(n,k)*pn^k*(pd-pn)^(n-k) не переполнял i64 раньше времени.
        i64 acc = 1
        i64 j = 0
        while (j < k) {
            acc = acc * pn
            if (acc > den) { acc = den }
            j++
        }
        j = 0
        while (j < n - k) {
            acc = acc * (pd - pn)
            if (acc > den) { acc = den }
            j++
        }
        return binomial_i64(n, k) * 1000000 * acc / den
    """)

    add("prob_binomial_cdf_le_x1000000_i64", "i64", "i64 n, i64 k, i64 pn, i64 pd", """
        if (pd <= 0 || pn < 0 || pn > pd || n < 0) { return 0 }
        if (prob_pow_overflows_i64(pd, n) == 1) { return 0 }
        i64 den = 1
        i64 i = 0
        while (i < n) { den *= pd; i++ }
        i64 num = 0
        i64 kk = 0
        while (kk <= k && kk <= n) {
            i64 p1 = 1
            i64 j = 0
            while (j < kk) { p1 *= pn; j++ }
            i64 p2 = 1
            j = 0
            while (j < n - kk) { p2 *= (pd - pn); j++ }
            num += binomial_i64(n, kk) * p1 * p2
            kk++
        }
        return num * 1000000 / den
    """)

    add("prob_at_least_one_success_x1000000_i64", "i64", "i64 n, i64 pn, i64 pd", """
        if (pd <= 0 || n < 0) { return 0 }
        if (prob_pow_overflows_i64(pd, n) == 1 || prob_pow_overflows_i64(pd - pn, n) == 1) { return 0 }
        i64 den = 1
        i64 i = 0
        while (i < n) { den *= pd; i++ }
        i64 q = 1
        i = 0
        while (i < n) { q *= (pd - pn); i++ }
        return (den - q) * 1000000 / den
    """)

    add("prob_binomial_expected_x1000_i64", "i64", "i64 n, i64 pn, i64 pd", """
        if (pd == 0) { return 0 }
        return n * pn * 1000 / pd
    """)

    add("prob_binomial_variance_x1000000_i64", "i64", "i64 n, i64 pn, i64 pd", """
        if (pd == 0) { return 0 }
        if (prob_mul_overflows_i64(pd, pd) == 1) { return 0 }
        return n * pn * (pd - pn) * 1000000 / (pd * pd)
    """)

    add("prob_fraction_to_percent_x100_i64", "i64", "i64 num, i64 den", """
        if (den == 0) { return 0 }
        return num * 10000 / den
    """)

    add("prob_and_independent_x1000000_i64", "i64", "i64 pn1, i64 pd1, i64 pn2, i64 pd2", """
        if (pd1 == 0 || pd2 == 0) { return 0 }
        return pn1 * pn2 * 1000000 / (pd1 * pd2)
    """)

    add("prob_or_independent_x1000000_i64", "i64", "i64 pn1, i64 pd1, i64 pn2, i64 pd2", """
        if (pd1 == 0 || pd2 == 0) { return 0 }
        return (pn1 * pd2 + pn2 * pd1 - pn1 * pn2) * 1000000 / (pd1 * pd2)
    """)

    add("prob_conditional_x1000000_i64", "i64", "i64 an, i64 ad, i64 bn, i64 bd", """
        if (ad == 0 || bn == 0) { return 0 }
        return an * bd * 1000000 / (ad * bn)
    """)


convprob_family_new()

# ============================ ДАТЫ/ВРЕМЯ-6 ============================
def date_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)

    add("ordinal_from_ymd", "i64", "i64 y, i64 m, i64 d", """
        return days_from_civil(y, m, d) + 719163
    """)
    add("ymd_from_ordinal", "dyn i64[]", "i64 ord", """
        return civil_from_days(ord - 719163)
    """)
    add("julian_day_number_ymd", "i64", "i64 y, i64 m, i64 d", """
        return ordinal_from_ymd(y, m, d) + 1721425
    """)
    add("ymd_from_julian_day_number", "dyn i64[]", "i64 jdn", """
        return civil_from_days(jdn - 1721425 - 719163)
    """)
    add("ordinal_to_yyyymmdd_i64", "i64", "i64 ord", """
        dyn i64[] p = ymd_from_ordinal(ord)
        return p[0] * 10000 + p[1] * 100 + p[2]
    """)
    add("yyyymmdd_to_ordinal_i64", "i64", "i64 v", """
        i64 y = v / 10000
        i64 m = (v / 100) % 100
        i64 d = v % 100
        return ordinal_from_ymd(y, m, d)
    """)
    add("yyyymmdd_from_ymd_i64", "i64", "i64 y, i64 m, i64 d", """
        return y * 10000 + m * 100 + d
    """)
    add("weekday_from_ordinal_i64", "i64", "i64 ord", """
        return weekday_from_days(ord - 719163)
    """)
    add("weekday_ymd", "i64", "i64 y, i64 m, i64 d", """
        return weekday_from_days(days_from_civil(y, m, d))
    """)
    add("weekday_iso_number_ymd", "i64", "i64 y, i64 m, i64 d", """
        i64 w = weekday_ymd(y, m, d)
        if (w == 0) { return 7 }
        return w
    """)
    add("weekday_name_ymd", "str", "i64 y, i64 m, i64 d", """
        i64 w = weekday_ymd(y, m, d)
        if (w == 0) { return "Sunday" }
        if (w == 1) { return "Monday" }
        if (w == 2) { return "Tuesday" }
        if (w == 3) { return "Wednesday" }
        if (w == 4) { return "Thursday" }
        if (w == 5) { return "Friday" }
        return "Saturday"
    """)
    add("is_weekend_ymd", "i32", "i64 y, i64 m, i64 d", """
        i64 w = weekday_ymd(y, m, d)
        if (w == 0 || w == 6) { return 1 }
        return 0
    """)
    add("is_business_day_ymd", "i32", "i64 y, i64 m, i64 d", """
        i64 w = weekday_ymd(y, m, d)
        if (w >= 1 && w <= 5) { return 1 }
        return 0
    """)
    add("sunday_of_week_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        i64 z = days_from_civil(y, m, d)
        return civil_from_days(z - weekday_from_days(z))
    """)
    add("monday_of_week_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        i64 z = days_from_civil(y, m, d)
        i64 off = (weekday_from_days(z) + 6) % 7
        return civil_from_days(z - off)
    """)
    add("saturday_of_week_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        i64 z = days_from_civil(y, m, d)
        return civil_from_days(z + 6 - weekday_from_days(z))
    """)
    add("add_weeks_ymd", "dyn i64[]", "i64 y, i64 m, i64 d, i64 weeks", """
        return date_add_days(y, m, d, weeks * 7)
    """)
    add("sub_days_ymd", "dyn i64[]", "i64 y, i64 m, i64 d, i64 n", """
        return date_add_days(y, m, d, 0 - n)
    """)
    add("sub_months_ymd", "dyn i64[]", "i64 y, i64 m, i64 d, i64 n", """
        return date_add_months_ymd(y, m, d, 0 - n)
    """)
    add("sub_years_ymd", "dyn i64[]", "i64 y, i64 m, i64 d, i64 n", """
        return date_add_years_ymd(y, m, d, 0 - n)
    """)
    add("days_between_ymd", "i64", "i64 y1, i64 m1, i64 d1, i64 y2, i64 m2, i64 d2", """
        return days_from_civil(y2, m2, d2) - days_from_civil(y1, m1, d1)
    """)
    add("full_months_between_ymd", "i64", "i64 y1, i64 m1, i64 d1, i64 y2, i64 m2, i64 d2", """
        i64 za = days_from_civil(y1, m1, d1)
        i64 zb = days_from_civil(y2, m2, d2)
        if (zb < za) { return 0 - full_months_between_ymd(y2, m2, d2, y1, m1, d1) }
        i64 k = (y2 - y1) * 12 + (m2 - m1)
        dyn i64[] cand = date_add_months_ymd(y1, m1, d1, k)
        i64 zc = days_from_civil(cand[0], cand[1], cand[2])
        if (zc > zb) { k-- }
        return k
    """)
    add("full_years_between_ymd", "i64", "i64 y1, i64 m1, i64 d1, i64 y2, i64 m2, i64 d2", """
        i64 za = days_from_civil(y1, m1, d1)
        i64 zb = days_from_civil(y2, m2, d2)
        if (zb < za) { return 0 - full_years_between_ymd(y2, m2, d2, y1, m1, d1) }
        i64 k = y2 - y1
        dyn i64[] cand = date_add_years_ymd(y1, m1, d1, k)
        i64 zc = days_from_civil(cand[0], cand[1], cand[2])
        if (zc > zb) { k-- }
        return k
    """)
    add("age_ymd", "dyn i64[]", "i64 yb, i64 mb, i64 db, i64 yo, i64 mo, i64 dayo", """
        dyn i64[] out
        i64 yrs = full_years_between_ymd(yb, mb, db, yo, mo, dayo)
        dyn i64[] anchor = date_add_years_ymd(yb, mb, db, yrs)
        i64 mos = full_months_between_ymd(anchor[0], anchor[1], anchor[2], yo, mo, dayo)
        dyn i64[] anchor2 = date_add_months_ymd(anchor[0], anchor[1], anchor[2], mos)
        i64 dys = days_between_ymd(anchor2[0], anchor2[1], anchor2[2], yo, mo, dayo)
        push(out, yrs)
        push(out, mos)
        push(out, dys)
        return out
    """)
    add("quarter_start_month_i64", "i64", "i64 m", """
        if (m < 1 || m > 12) { return 0 }
        return (m - 1) / 3 * 3 + 1
    """)
    add("quarter_start_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        dyn i64[] out
        push(out, y)
        push(out, quarter_start_month_i64(m))
        push(out, 1)
        return out
    """)
    add("quarter_end_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        dyn i64[] out
        i64 em = quarter_start_month_i64(m) + 2
        push(out, y)
        push(out, em)
        push(out, days_in_month(y, em))
        return out
    """)
    add("day_of_quarter_ymd", "i64", "i64 y, i64 m, i64 d", """
        i64 qm = quarter_start_month_i64(m)
        return days_from_civil(y, m, d) - days_from_civil(y, qm, 1) + 1
    """)
    add("days_left_in_quarter_ymd", "i64", "i64 y, i64 m, i64 d", """
        i64 em = quarter_start_month_i64(m) + 2
        return days_from_civil(y, em, days_in_month(y, em)) - days_from_civil(y, m, d)
    """)
    add("is_quarter_start_ymd", "i32", "i64 y, i64 m, i64 d", """
        if (d != 1) { return 0 }
        if (m == 1 || m == 4 || m == 7 || m == 10) { return 1 }
        return 0
    """)
    add("is_quarter_end_ymd", "i32", "i64 y, i64 m, i64 d", """
        i64 em = quarter_start_month_i64(m) + 2
        if (m == em && d == days_in_month(y, m)) { return 1 }
        return 0
    """)
    add("is_year_start_ymd", "i32", "i64 y, i64 m, i64 d", """
        if (m == 1 && d == 1) { return 1 }
        return 0
    """)
    add("is_year_end_ymd", "i32", "i64 y, i64 m, i64 d", """
        if (m == 12 && d == 31) { return 1 }
        return 0
    """)
    add("is_month_start_ymd", "i32", "i64 y, i64 m, i64 d", """
        if (d == 1) { return 1 }
        return 0
    """)
    add("half_year_of_month_i64", "i64", "i64 m", """
        if (m < 1 || m > 12) { return 0 }
        if (m <= 6) { return 1 }
        return 2
    """)
    add("season_code_ymd", "i64", "i64 y, i64 m, i64 d", """
        if (m < 1 || m > 12) { return 0 }
        if (m == 12 || m <= 2) { return 4 }
        if (m <= 5) { return 1 }
        if (m <= 8) { return 2 }
        return 3
    """)
    add("decade_of_year_i64", "i64", "i64 y", """
        return y / 10
    """)
    add("century_of_year_i64", "i64", "i64 y", """
        if (y <= 0) { return 0 }
        return (y - 1) / 100 + 1
    """)
    add("month_name_str", "str", "i64 m", """
        if (m == 1) { return "January" }
        if (m == 2) { return "February" }
        if (m == 3) { return "March" }
        if (m == 4) { return "April" }
        if (m == 5) { return "May" }
        if (m == 6) { return "June" }
        if (m == 7) { return "July" }
        if (m == 8) { return "August" }
        if (m == 9) { return "September" }
        if (m == 10) { return "October" }
        if (m == 11) { return "November" }
        if (m == 12) { return "December" }
        return ""
    """)
    add("month_abbr_str", "str", "i64 m", """
        if (m == 1) { return "Jan" }
        if (m == 2) { return "Feb" }
        if (m == 3) { return "Mar" }
        if (m == 4) { return "Apr" }
        if (m == 5) { return "May" }
        if (m == 6) { return "Jun" }
        if (m == 7) { return "Jul" }
        if (m == 8) { return "Aug" }
        if (m == 9) { return "Sep" }
        if (m == 10) { return "Oct" }
        if (m == 11) { return "Nov" }
        if (m == 12) { return "Dec" }
        return ""
    """)
    add("days_in_year_i64", "i64", "i64 y", """
        if (is_leap_year(y) == 1) { return 366 }
        return 365
    """)
    add("days_left_in_year_ymd", "i64", "i64 y, i64 m, i64 d", """
        return days_in_year_i64(y) - day_of_year(y, m, d)
    """)
    add("last_day_of_month_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        dyn i64[] out
        push(out, y)
        push(out, m)
        push(out, days_in_month(y, m))
        return out
    """)
    add("first_day_of_year_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        dyn i64[] out
        push(out, y)
        push(out, 1)
        push(out, 1)
        return out
    """)
    add("last_day_of_year_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        dyn i64[] out
        push(out, y)
        push(out, 12)
        push(out, 31)
        return out
    """)
    add("iso_week_number_ymd", "i64", "i64 y, i64 m, i64 d", """
        i64 z = days_from_civil(y, m, d)
        i64 mon0 = (weekday_from_days(z) + 6) % 7
        dyn i64[] thu = civil_from_days(z + 3 - mon0)
        i64 doy = day_of_year(thu[0], thu[1], thu[2])
        return (doy - 1) / 7 + 1
    """)
    add("iso_weeks_in_year_i64", "i64", "i64 y", """
        return iso_week_number_ymd(y, 12, 28)
    """)
    add("iso_week_year_ymd", "i64", "i64 y, i64 m, i64 d", """
        i64 z = days_from_civil(y, m, d)
        i64 mon0 = (weekday_from_days(z) + 6) % 7
        dyn i64[] thu = civil_from_days(z + 3 - mon0)
        return thu[0]
    """)
    add("iso_week_date_ymd", "dyn i64[]", "i64 y, i64 m, i64 d", """
        dyn i64[] out
        push(out, iso_week_year_ymd(y, m, d))
        push(out, iso_week_number_ymd(y, m, d))
        push(out, weekday_iso_number_ymd(y, m, d))
        return out
    """)
    add("nth_weekday_of_month_ymd", "i64", "i64 y, i64 m, i64 wd, i64 n", """
        if (m < 1 || m > 12) { return -1 }
        if (wd < 0 || wd > 6) { return -1 }
        if (n < 1 || n > 5) { return -1 }
        i64 first_wd = weekday_ymd(y, m, 1)
        i64 off = wd - first_wd
        while (off < 0) { off += 7 }
        i64 day = 1 + off + (n - 1) * 7
        if (day > days_in_month(y, m)) { return -1 }
        return day
    """)
    add("last_weekday_of_month_ymd", "i64", "i64 y, i64 m, i64 wd", """
        if (m < 1 || m > 12) { return -1 }
        if (wd < 0 || wd > 6) { return -1 }
        i64 dim = days_in_month(y, m)
        i64 last_wd = weekday_ymd(y, m, dim)
        i64 off = last_wd - wd
        while (off < 0) { off += 7 }
        return dim - off
    """)
    add("count_weekday_in_month_ymd", "i64", "i64 y, i64 m, i64 wd", """
        if (m < 1 || m > 12) { return 0 }
        if (wd < 0 || wd > 6) { return 0 }
        i64 dim = days_in_month(y, m)
        i64 cnt = 0
        i64 day = 1
        while (day <= dim) {
            if (weekday_ymd(y, m, day) == wd) { cnt++ }
            day++
        }
        return cnt
    """)
    add("easter_ymd", "dyn i64[]", "i64 y", """
        dyn i64[] out
        i64 a = y % 19
        i64 b = y / 100
        i64 c = y % 100
        i64 dd = b / 4
        i64 e = b % 4
        i64 f = (b + 8) / 25
        i64 g = (b - f + 1) / 3
        i64 h = (19 * a + b - dd - g + 15) % 30
        i64 ii = c / 4
        i64 k = c % 4
        i64 l = (32 + 2 * e + 2 * ii - h - k) % 7
        i64 mm = (a + 11 * h + 22 * l) / 451
        i64 mon = (h + l - 7 * mm + 114) / 31
        i64 day = (h + l - 7 * mm + 114) % 31 + 1
        push(out, y)
        push(out, mon)
        push(out, day)
        return out
    """)
    add("days_until_weekday_ymd", "i64", "i64 y, i64 m, i64 d, i64 target", """
        if (target < 0 || target > 6) { return -1 }
        i64 delta = target - weekday_ymd(y, m, d)
        while (delta < 0) { delta += 7 }
        return delta
    """)
    add("days_since_weekday_ymd", "i64", "i64 y, i64 m, i64 d, i64 target", """
        if (target < 0 || target > 6) { return -1 }
        i64 delta = weekday_ymd(y, m, d) - target
        while (delta < 0) { delta += 7 }
        return delta
    """)
    add("add_business_days_ymd", "dyn i64[]", "i64 y, i64 m, i64 d, i64 n", """
        i64 z = days_from_civil(y, m, d)
        if (n == 0) { return civil_from_days(z) }
        i64 step = 1
        i64 rem = n
        if (n < 0) { step = 0 - 1; rem = 0 - n }
        while (rem > 0) {
            z += step
            i64 w = weekday_from_days(z)
            if (w >= 1 && w <= 5) { rem-- }
        }
        return civil_from_days(z)
    """)
    add("business_days_between_ymd", "i64", "i64 y1, i64 m1, i64 d1, i64 y2, i64 m2, i64 d2", """
        i64 za = days_from_civil(y1, m1, d1)
        i64 zb = days_from_civil(y2, m2, d2)
        if (zb < za) { return 0 - business_days_between_ymd(y2, m2, d2, y1, m1, d1) }
        i64 cnt = 0
        i64 z = za + 1
        while (z <= zb) {
            i64 w = weekday_from_days(z)
            if (w >= 1 && w <= 5) { cnt++ }
            z++
        }
        return cnt
    """)
    add("count_weekend_days_in_month_ymd", "i64", "i64 y, i64 m", """
        if (m < 1 || m > 12) { return 0 }
        i64 dim = days_in_month(y, m)
        i64 cnt = 0
        i64 day = 1
        while (day <= dim) {
            if (is_weekend_ymd(y, m, day) == 1) { cnt++ }
            day++
        }
        return cnt
    """)
    add("count_business_days_in_month_ymd", "i64", "i64 y, i64 m", """
        if (m < 1 || m > 12) { return 0 }
        return days_in_month(y, m) - count_weekend_days_in_month_ymd(y, m)
    """)
    add("date_add_weeks_iso", "str", "str s, i64 weeks", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return s }
        dyn i64[] q = add_weeks_ymd(p[0], p[1], p[2], weeks)
        return format_iso_date(q[0], q[1], q[2])
    """)
    add("date_sub_days_iso", "str", "str s, i64 n", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return s }
        dyn i64[] q = sub_days_ymd(p[0], p[1], p[2], n)
        return format_iso_date(q[0], q[1], q[2])
    """)
    add("date_monday_of_week_iso", "str", "str s", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return s }
        dyn i64[] q = monday_of_week_ymd(p[0], p[1], p[2])
        return format_iso_date(q[0], q[1], q[2])
    """)
    add("date_sunday_of_week_iso", "str", "str s", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return s }
        dyn i64[] q = sunday_of_week_ymd(p[0], p[1], p[2])
        return format_iso_date(q[0], q[1], q[2])
    """)
    add("date_is_weekend_iso", "i32", "str s", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return 0 }
        return is_weekend_ymd(p[0], p[1], p[2])
    """)
    add("date_ordinal_from_iso_str", "i64", "str s", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return 0 }
        return ordinal_from_ymd(p[0], p[1], p[2])
    """)
    add("date_from_ordinal_iso_str", "str", "i64 ord", """
        dyn i64[] q = ymd_from_ordinal(ord)
        return format_iso_date(q[0], q[1], q[2])
    """)
    add("time_is_valid_hms_i64", "i32", "i64 h, i64 m, i64 s", """
        if (h < 0 || h > 23) { return 0 }
        if (m < 0 || m > 59) { return 0 }
        if (s < 0 || s > 59) { return 0 }
        return 1
    """)
    add("time_add_minutes_str", "str", "str s, i64 delta", """
        return time_add_seconds_str(s, delta * 60)
    """)
    add("time_add_hours_str", "str", "str s, i64 delta", """
        return time_add_seconds_str(s, delta * 3600)
    """)
    add("time_sub_seconds_str", "str", "str s, i64 delta", """
        return time_add_seconds_str(s, 0 - delta)
    """)
    add("time_sub_minutes_str", "str", "str s, i64 delta", """
        return time_add_seconds_str(s, 0 - delta * 60)
    """)
    add("time_sub_hours_str", "str", "str s, i64 delta", """
        return time_add_seconds_str(s, 0 - delta * 3600)
    """)
    add("time_diff_minutes_str", "i64", "str a, str b", """
        dyn i64[] pa = str_parse_time_hms(a)
        dyn i64[] pb = str_parse_time_hms(b)
        if (len(pa) < 3 || len(pb) < 3) { return 0 }
        return (hms_to_seconds_i64(pb[0], pb[1], pb[2]) - hms_to_seconds_i64(pa[0], pa[1], pa[2])) / 60
    """)
    add("time_diff_hours_str", "i64", "str a, str b", """
        dyn i64[] pa = str_parse_time_hms(a)
        dyn i64[] pb = str_parse_time_hms(b)
        if (len(pa) < 3 || len(pb) < 3) { return 0 }
        return (hms_to_seconds_i64(pb[0], pb[1], pb[2]) - hms_to_seconds_i64(pa[0], pa[1], pa[2])) / 3600
    """)
    add("time_of_day_permille_i64", "i64", "i64 h, i64 m, i64 s", """
        return (h * 3600 + m * 60 + s) * 1000 / 86400
    """)
    add("str_is_valid_hm_str", "i32", "str s", """
        if (len(s) != 5) { return 0 }
        if (s[2] != 58) { return 0 }
        i64 i = 0
        while (i < 5) {
            if (i != 2) { if (s[i] < 48 || s[i] > 57) { return 0 } }
            i++
        }
        i64 h = str_to_i(str_slice(s, 0, 2))
        i64 m = str_to_i(str_slice(s, 3, 5))
        if (h > 23 || m > 59) { return 0 }
        return 1
    """)
    add("time_parse_hm_str", "dyn i64[]", "str s", """
        dyn i64[] out
        if (str_is_valid_hm_str(s) == 0) { return out }
        push(out, str_to_i(str_slice(s, 0, 2)))
        push(out, str_to_i(str_slice(s, 3, 5)))
        return out
    """)
    add("time_format_hm_str", "str", "i64 h, i64 m", """
        return format_int_pad(h, 2) + ":" + format_int_pad(m, 2)
    """)
    add("time_add_seconds_wrap_days_i64", "dyn i64[]", "i64 h, i64 m, i64 s, i64 delta", """
        dyn i64[] out
        i64 total = h * 3600 + m * 60 + s + delta
        i64 days = total / 86400
        i64 rem = total % 86400
        if (rem < 0) { days--; rem += 86400 }
        push(out, days)
        push(out, rem / 3600)
        push(out, (rem % 3600) / 60)
        push(out, rem % 60)
        return out
    """)
    add("time_to_12h_str", "str", "str s", """
        dyn i64[] p = str_parse_time_hms(s)
        if (len(p) < 3) { return s }
        str suf = "AM"
        if (p[0] >= 12) { suf = "PM" }
        i64 h12 = p[0] % 12
        if (h12 == 0) { h12 = 12 }
        return format_int_pad(h12, 2) + ":" + format_int_pad(p[1], 2) + ":" + format_int_pad(p[2], 2) + " " + suf
    """)
    add("time_parse_12h_str", "dyn i64[]", "str s", """
        dyn i64[] out
        if (len(s) != 11) { return out }
        if (s[2] != 58 || s[5] != 58 || s[8] != 32) { return out }
        i64 i = 0
        while (i < 11) {
            if (i != 2 && i != 5 && i != 8 && i != 9 && i != 10) { if (s[i] < 48 || s[i] > 57) { return out } }
            i++
        }
        i64 hh = str_to_i(str_slice(s, 0, 2))
        i64 mm = str_to_i(str_slice(s, 3, 5))
        i64 ss = str_to_i(str_slice(s, 6, 8))
        if (hh < 1 || hh > 12 || mm > 59 || ss > 59) { return out }
        i64 pm = 0
        if (s[9] == 80) {
            if (s[10] != 77) { return out }
            pm = 1
        } elif (s[9] == 65) {
            if (s[10] != 77) { return out }
        } else { return out }
        i64 h24 = hh
        if (pm == 1 && hh != 12) { h24 = hh + 12 }
        if (pm == 0 && hh == 12) { h24 = 0 }
        push(out, h24)
        push(out, mm)
        push(out, ss)
        return out
    """)
    add("duration_str_to_seconds_i64", "i64", "str s", """
        dyn str[] sp = str_split(s, " ")
        dyn str[] tp
        i64 days = 0
        if (len(sp) == 1) {
            tp = str_split(s, ":")
        } elif (len(sp) == 2) {
            str dp = sp[0]
            if (len(dp) < 2) { return -1 }
            if (dp[len(dp) - 1] != 100) { return -1 }
            str num = str_slice(dp, 0, len(dp) - 1)
            if (str_is_all_digits(num) == 0) { return -1 }
            days = str_to_i(num)
            tp = str_split(sp[1], ":")
        } else { return -1 }
        if (len(tp) != 3) { return -1 }
        if (len(tp[1]) != 2 || len(tp[2]) != 2) { return -1 }
        if (str_is_all_digits(tp[0]) == 0) { return -1 }
        if (str_is_all_digits(tp[1]) == 0) { return -1 }
        if (str_is_all_digits(tp[2]) == 0) { return -1 }
        i64 hh = str_to_i(tp[0])
        i64 mm = str_to_i(tp[1])
        i64 ss = str_to_i(tp[2])
        if (mm > 59 || ss > 59) { return -1 }
        return days * 86400 + hh * 3600 + mm * 60 + ss
    """)


date_family_new()

# ============================ СТАТИСТИКА-9 ============================
def stats_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)

    add("stats_mean_trunc_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 s = 0
        i64 i = 0
        while (i < len(a)) { s += a[i]; i++ }
        return s / len(a)
    """)

    add("stats_median_low_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        return s[(len(s) - 1) / 2]
    """)

    add("stats_percentile_i64", "i64", "dyn i64[] a, i64 p", """
        if (len(a) == 0) { return 0 }
        if (p < 0) { p = 0 }
        if (p > 100) { p = 100 }
        dyn i64[] s = i64arr_sorted_copy(a)
        if (p == 0) { return s[0] }
        i64 rank = (p * len(s) + 99) / 100
        i64 idx = rank - 1
        if (idx < 0) { idx = 0 }
        if (idx > len(s) - 1) { idx = len(s) - 1 }
        return s[idx]
    """)

    add("stats_percentile10_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 10)
    """)

    add("stats_percentile25_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 25)
    """)

    add("stats_percentile75_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 75)
    """)

    add("stats_percentile90_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 90)
    """)

    add("stats_q1_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 25)
    """)

    add("stats_q3_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 75)
    """)

    add("stats_iqr_i64", "i64", "dyn i64[] a", """
        return stats_percentile_i64(a, 75) - stats_percentile_i64(a, 25)
    """)

    add("stats_decile_i64", "i64", "dyn i64[] a, i64 d", """
        if (d < 0) { d = 0 }
        if (d > 10) { d = 10 }
        return stats_percentile_i64(a, d * 10)
    """)

    add("stats_quartile_i64", "i64", "dyn i64[] a, i64 q", """
        if (q < 1) { q = 1 }
        if (q > 3) { q = 3 }
        return stats_percentile_i64(a, q * 25)
    """)

    add("stats_mad_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 med = i64arr_median(a)
        dyn i64[] devs
        i64 i = 0
        while (i < len(a)) { push(devs, abs(a[i] - med)); i++ }
        return i64arr_median(devs)
    """)

    add("stats_variance_sample_floor_i64", "i64", "dyn i64[] a", """
        if (len(a) < 2) { return 0 }
        i64 m = i64arr_avg_floor(a)
        i64 acc = 0
        i64 i = 0
        while (i < len(a)) { i64 d = a[i] - m; acc += d * d; i++ }
        return acc / (len(a) - 1)
    """)

    add("stats_stddev_pop_floor_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 m = i64arr_avg_floor(a)
        i64 acc = 0
        i64 i = 0
        while (i < len(a)) { i64 d = a[i] - m; acc += d * d; i++ }
        return isqrt_i64(acc / len(a))
    """)

    add("stats_stddev_sample_floor_i64", "i64", "dyn i64[] a", """
        if (len(a) < 2) { return 0 }
        i64 m = i64arr_avg_floor(a)
        i64 acc = 0
        i64 i = 0
        while (i < len(a)) { i64 d = a[i] - m; acc += d * d; i++ }
        return isqrt_i64(acc / (len(a) - 1))
    """)

    add("stats_rms_floor_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 acc = 0
        i64 i = 0
        while (i < len(a)) { acc += a[i] * a[i]; i++ }
        return isqrt_i64(acc / len(a))
    """)

    add("stats_gini_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 i = 0
        while (i < len(a)) { if (a[i] < 0) { return 0 } i++ }
        dyn i64[] s = i64arr_sorted_copy(a)
        i64 tot = 0
        i = 0
        while (i < len(s)) { tot += s[i]; i++ }
        if (tot <= 0) { return 0 }
        i64 w = 0
        i = 0
        while (i < len(s)) { w += (i + 1) * s[i]; i++ }
        return (2 * w - (len(s) + 1) * tot) * 1000 / (len(s) * tot)
    """)

    add("stats_covariance_pop_x1000_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        if (len(a) != len(b) || len(a) == 0) { return 0 }
        i64 sx = 0
        i64 sy = 0
        i64 sxy = 0
        i64 sxx = 0
        i64 i = 0
        while (i < len(a)) { sx += a[i]; sy += b[i]; sxy += a[i] * b[i]; sxx += a[i] * a[i]; i++ }
        return (len(a) * sxy - sx * sy) * 1000 / (len(a) * len(a))
    """)

    add("stats_covariance_sample_x1000_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        if (len(a) != len(b) || len(a) < 2) { return 0 }
        i64 sx = 0
        i64 sy = 0
        i64 sxy = 0
        i64 sxx = 0
        i64 i = 0
        while (i < len(a)) { sx += a[i]; sy += b[i]; sxy += a[i] * b[i]; sxx += a[i] * a[i]; i++ }
        return (len(a) * sxy - sx * sy) * 1000 / (len(a) * (len(a) - 1))
    """)

    add("stats_regression_slope_x1000000_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        if (len(a) != len(b) || len(a) < 2) { return 0 }
        i64 sx = 0
        i64 sy = 0
        i64 sxy = 0
        i64 sxx = 0
        i64 i = 0
        while (i < len(a)) { sx += a[i]; sy += b[i]; sxy += a[i] * b[i]; sxx += a[i] * a[i]; i++ }
        i64 den = len(a) * sxx - sx * sx
        if (den == 0) { return 0 }
        return (len(a) * sxy - sx * sy) * 1000000 / den
    """)

    add("stats_regression_intercept_x1000000_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        if (len(a) != len(b) || len(a) < 2) { return 0 }
        i64 sx = 0
        i64 sy = 0
        i64 sxy = 0
        i64 sxx = 0
        i64 i = 0
        while (i < len(a)) { sx += a[i]; sy += b[i]; sxy += a[i] * b[i]; sxx += a[i] * a[i]; i++ }
        i64 den = len(a) * sxx - sx * sx
        if (den == 0) { return 0 }
        i64 num = len(a) * sxy - sx * sy
        return (sy * den - num * sx) * 1000000 / (len(a) * den)
    """)

    add("stats_mean_abs_deviation_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 m = i64arr_avg_floor(a)
        i64 acc = 0
        i64 i = 0
        while (i < len(a)) { acc += abs(a[i] - m); i++ }
        return acc / len(a)
    """)

    add("stats_sum_abs_deviation_from_median_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 med = i64arr_median(a)
        i64 acc = 0
        i64 i = 0
        while (i < len(a)) { acc += abs(a[i] - med); i++ }
        return acc
    """)

    add("stats_count_above_mean_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 m = i64arr_avg_floor(a)
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] > m) { c++ } i++ }
        return c
    """)

    add("stats_count_below_mean_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 m = i64arr_avg_floor(a)
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] < m) { c++ } i++ }
        return c
    """)

    add("stats_count_above_median_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 med = i64arr_median(a)
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] > med) { c++ } i++ }
        return c
    """)

    add("stats_mode_frequency_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 best = 0
        i64 i = 0
        while (i < len(a)) { i64 c = i64arr_count(a, a[i]); if (c > best) { best = c } i++ }
        return best
    """)

    add("stats_count_outliers_iqr_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 q1 = stats_percentile_i64(a, 25)
        i64 q3 = stats_percentile_i64(a, 75)
        i64 iqr = q3 - q1
        i64 lo2 = 2 * q1 - 3 * iqr
        i64 hi2 = 2 * q3 + 3 * iqr
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (2 * a[i] < lo2 || 2 * a[i] > hi2) { c++ } i++ }
        return c
    """)

    add("stats_trimmed_mean_floor_i64", "i64", "dyn i64[] a, i64 k", """
        if (len(a) == 0) { return 0 }
        if (k < 0) { k = 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        if (2 * k >= len(s)) { return 0 }
        dyn i64[] mid
        i64 i = k
        while (i < len(s) - k) { push(mid, s[i]); i++ }
        return i64arr_avg_floor(mid)
    """)

    add("stats_winsorized_mean_floor_i64", "i64", "dyn i64[] a, i64 k", """
        if (len(a) == 0) { return 0 }
        if (k < 0) { k = 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        if (k >= len(s)) { return i64arr_avg_floor(a) }
        i64 lo = s[k]
        i64 hi = s[len(s) - 1 - k]
        dyn i64[] vals
        i64 i = 0
        while (i < len(a)) {
            i64 v = a[i]
            if (v < lo) { v = lo }
            if (v > hi) { v = hi }
            push(vals, v)
            i++
        }
        return i64arr_avg_floor(vals)
    """)

    add("stats_midhinge_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        return (stats_percentile_i64(a, 25) + stats_percentile_i64(a, 75)) / 2
    """)

    add("stats_interquartile_mean_floor_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        i64 n = len(s)
        i64 lo = (25 * n + 99) / 100 - 1
        i64 hi = (75 * n + 99) / 100 - 1
        if (lo < 0) { lo = 0 }
        if (hi > n - 1) { hi = n - 1 }
        dyn i64[] mid
        i64 i = lo
        while (i <= hi) { push(mid, s[i]); i++ }
        return i64arr_avg_floor(mid)
    """)

    add("stats_percentile_of_value_x1000_i64", "i64", "dyn i64[] a, i64 v", """
        if (len(a) == 0) { return 0 }
        i64 c = 0
        i64 i = 0
        while (i < len(a)) { if (a[i] <= v) { c++ } i++ }
        return c * 1000 / len(a)
    """)


stats_family_new()

# ============================ МАТРИЦЫ/ГРАФЫ-7 ============================
def matgraph_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)
    add("mat_col_max_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 col", """
    if (col < 0 || col >= c || r <= 0 || c <= 0) { return 0 }
    i64 m = a[col]
    i64 i = 1
    while (i < r) { if (a[i * c + col] > m) { m = a[i * c + col] } i++ }
    return m
""")
    add("mat_row_min_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r || c <= 0) { return 0 }
    i64 m = a[row * c]
    i64 j = 1
    while (j < c) { if (a[row * c + j] < m) { m = a[row * c + j] } j++ }
    return m
""")
    add("mat_row_product_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r || c <= 0) { return 0 }
    i64 p = 1
    i64 j = 0
    while (j < c) { p = p * a[row * c + j]; j++ }
    return p
""")
    add("mat_col_product_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 col", """
    if (col < 0 || col >= c || r <= 0) { return 0 }
    i64 p = 1
    i64 i = 0
    while (i < r) { p = p * a[i * c + col]; i++ }
    return p
""")
    add("mat_row_count_nonneg_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r) { return 0 }
    i64 cnt = 0
    i64 j = 0
    while (j < c) { if (a[row * c + j] >= 0) { cnt++ } j++ }
    return cnt
""")
    add("mat_row_count_pos_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r) { return 0 }
    i64 cnt = 0
    i64 j = 0
    while (j < c) { if (a[row * c + j] > 0) { cnt++ } j++ }
    return cnt
""")
    add("mat_row_count_neg_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r) { return 0 }
    i64 cnt = 0
    i64 j = 0
    while (j < c) { if (a[row * c + j] < 0) { cnt++ } j++ }
    return cnt
""")
    add("mat_row_count_even_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r) { return 0 }
    i64 cnt = 0
    i64 j = 0
    while (j < c) { if (a[row * c + j] % 2 == 0) { cnt++ } j++ }
    return cnt
""")
    add("mat_row_count_odd_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 row", """
    if (row < 0 || row >= r) { return 0 }
    i64 cnt = 0
    i64 j = 0
    while (j < c) { if (a[row * c + j] % 2 != 0) { cnt++ } j++ }
    return cnt
""")
    add("mat_col_count_neg_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 col", """
    if (col < 0 || col >= c) { return 0 }
    i64 cnt = 0
    i64 i = 0
    while (i < r) { if (a[i * c + col] < 0) { cnt++ } i++ }
    return cnt
""")
    add("mat_col_count_pos_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 col", """
    if (col < 0 || col >= c) { return 0 }
    i64 cnt = 0
    i64 i = 0
    while (i < r) { if (a[i * c + col] > 0) { cnt++ } i++ }
    return cnt
""")
    add("mat_col_count_zero_i64", "i64", "dyn i64[] a, i64 r, i64 c, i64 col", """
    if (col < 0 || col >= c) { return 0 }
    i64 cnt = 0
    i64 i = 0
    while (i < r) { if (a[i * c + col] == 0) { cnt++ } i++ }
    return cnt
""")
    add("mat_sum_all_i64", "i64", "dyn i64[] a", """
    i64 s = 0
    i64 i = 0
    while (i < len(a)) { s += a[i]; i++ }
    return s
""")
    add("mat_sum_sq_entries_i64", "i64", "dyn i64[] a", """
    i64 s = 0
    i64 i = 0
    while (i < len(a)) { s += a[i] * a[i]; i++ }
    return s
""")
    add("mat_max_abs_entry_i64", "i64", "dyn i64[] a", """
    if (len(a) == 0) { return 0 }
    i64 m = a[0]
    if (m < 0) { m = 0 - m }
    i64 i = 1
    while (i < len(a)) {
        i64 v = a[i]
        if (v < 0) { v = 0 - v }
        if (v > m) { m = v }
        i++
    }
    return m
""")
    add("mat_min_abs_entry_i64", "i64", "dyn i64[] a", """
    if (len(a) == 0) { return -1 }
    i64 m = a[0]
    if (m < 0) { m = 0 - m }
    i64 i = 1
    while (i < len(a)) {
        i64 v = a[i]
        if (v < 0) { v = 0 - v }
        if (v < m) { m = v }
        i++
    }
    return m
""")
    add("mat_count_zero_i64", "i64", "dyn i64[] a", """
    i64 cnt = 0
    i64 i = 0
    while (i < len(a)) { if (a[i] == 0) { cnt++ } i++ }
    return cnt
""")
    add("mat_count_positive_i64", "i64", "dyn i64[] a", """
    i64 cnt = 0
    i64 i = 0
    while (i < len(a)) { if (a[i] > 0) { cnt++ } i++ }
    return cnt
""")
    add("mat_count_even_i64", "i64", "dyn i64[] a", """
    i64 cnt = 0
    i64 i = 0
    while (i < len(a)) { if (a[i] % 2 == 0) { cnt++ } i++ }
    return cnt
""")
    add("mat_is_upper_triangular_i64", "i32", "dyn i64[] a, i64 n", """
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < i) { if (a[i * n + j] != 0) { return 0 } j++ }
        i++
    }
    return 1
""")
    add("mat_is_lower_triangular_i64", "i32", "dyn i64[] a, i64 n", """
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) { if (a[i * n + j] != 0) { return 0 } j++ }
        i++
    }
    return 1
""")
    add("mat_is_antisymmetric_i64", "i32", "dyn i64[] a, i64 n", """
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { if (a[i * n + j] != 0 - a[j * n + i]) { return 0 } j++ }
        i++
    }
    return 1
""")
    add("mat_hadamard_product_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a) && i < len(b)) { push(out, a[i] * b[i]); i++ }
    return out
""")
    add("mat_transpose_mul_self_i64", "dyn i64[]", "dyn i64[] a, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            i64 s = 0
            i64 k = 0
            while (k < n) { s += a[k * n + i] * a[k * n + j]; k++ }
            push(out, s)
            j++
        }
        i++
    }
    return out
""")
    add("mat_mul_transpose_self_i64", "dyn i64[]", "dyn i64[] a, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            i64 s = 0
            i64 k = 0
            while (k < n) { s += a[i * n + k] * a[j * n + k]; k++ }
            push(out, s)
            j++
        }
        i++
    }
    return out
""")
    add("mat_extract_row_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 row", """
    dyn i64[] out
    if (row < 0 || row >= r) { return out }
    i64 j = 0
    while (j < c) { push(out, a[row * c + j]); j++ }
    return out
""")
    add("mat_extract_col_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 col", """
    dyn i64[] out
    if (col < 0 || col >= c) { return out }
    i64 i = 0
    while (i < r) { push(out, a[i * c + col]); i++ }
    return out
""")
    add("mat_replace_row_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 row, dyn i64[] repl", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    if (row < 0 || row >= r || len(repl) < c) { return out }
    i64 j = 0
    while (j < c) { out[row * c + j] = repl[j]; j++ }
    return out
""")
    add("mat_replace_col_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 col, dyn i64[] repl", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) { push(out, a[i]); i++ }
    if (col < 0 || col >= c || len(repl) < r) { return out }
    i = 0
    while (i < r) { out[i * c + col] = repl[i]; i++ }
    return out
""")
    add("mat_delete_row_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 row", """
    dyn i64[] out
    i64 i = 0
    while (i < r) {
        if (i != row) {
            i64 j = 0
            while (j < c) { push(out, a[i * c + j]); j++ }
        }
        i++
    }
    return out
""")
    add("mat_delete_col_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 col", """
    dyn i64[] out
    i64 i = 0
    while (i < r) {
        i64 j = 0
        while (j < c) { if (j != col) { push(out, a[i * c + j]) } j++ }
        i++
    }
    return out
""")
    add("mat_submatrix_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 r1, i64 c1, i64 r2, i64 c2", """
    dyn i64[] out
    i64 lo_r = r1
    if (lo_r < 0) { lo_r = 0 }
    i64 hi_r = r2
    if (hi_r > r - 1) { hi_r = r - 1 }
    i64 lo_c = c1
    if (lo_c < 0) { lo_c = 0 }
    i64 hi_c = c2
    if (hi_c > c - 1) { hi_c = c - 1 }
    i64 i = lo_r
    while (i <= hi_r) {
        i64 j = lo_c
        while (j <= hi_c) { push(out, a[i * c + j]); j++ }
        i++
    }
    return out
""")
    add("mat_pad_zero_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 p", """
    dyn i64[] out
    if (p <= 0) {
        i64 t = 0
        while (t < r * c) { push(out, a[t]); t++ }
        return out
    }
    i64 nr = r + 2 * p
    i64 nc = c + 2 * p
    i64 i = 0
    while (i < nr) {
        i64 j = 0
        while (j < nc) {
            if (i >= p && i < p + r && j >= p && j < p + c) { push(out, a[(i - p) * c + (j - p)]) } else { push(out, 0) }
            j++
        }
        i++
    }
    return out
""")
    add("mat_rotate_rows_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 k", """
    dyn i64[] out
    if (r <= 0) { return out }
    i64 shift = k
    while (shift < 0) { shift += r }
    while (shift >= r) { shift -= r }
    i64 i = 0
    while (i < r) {
        i64 src = i - shift
        if (src < 0) { src += r }
        i64 j = 0
        while (j < c) { push(out, a[src * c + j]); j++ }
        i++
    }
    return out
""")
    add("mat_rotate_cols_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c, i64 k", """
    dyn i64[] out
    if (c <= 0) { return out }
    i64 shift = k
    while (shift < 0) { shift += c }
    while (shift >= c) { shift -= c }
    i64 i = 0
    while (i < r) {
        i64 j = 0
        while (j < c) {
            i64 src = j - shift
            if (src < 0) { src += c }
            push(out, a[i * c + src])
            j++
        }
        i++
    }
    return out
""")
    add("mat_sort_each_row_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c", """
    dyn i64[] out
    i64 t = 0
    while (t < r * c) { push(out, a[t]); t++ }
    i64 i = 0
    while (i < r) {
        i64 p = 0
        while (p < c) {
            i64 j = 0
            while (j + 1 < c - p) {
                if (out[i * c + j] > out[i * c + j + 1]) {
                    i64 tmp = out[i * c + j]
                    out[i * c + j] = out[i * c + j + 1]
                    out[i * c + j + 1] = tmp
                }
                j++
            }
            p++
        }
        i++
    }
    return out
""")
    add("mat_sort_each_col_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c", """
    dyn i64[] out
    i64 t = 0
    while (t < r * c) { push(out, a[t]); t++ }
    i64 j = 0
    while (j < c) {
        i64 p = 0
        while (p < r) {
            i64 i = 0
            while (i + 1 < r - p) {
                if (out[i * c + j] > out[(i + 1) * c + j]) {
                    i64 tmp = out[i * c + j]
                    out[i * c + j] = out[(i + 1) * c + j]
                    out[(i + 1) * c + j] = tmp
                }
                i++
            }
            p++
        }
        j++
    }
    return out
""")
    add("mat_is_row_sorted_i64", "i32", "dyn i64[] a, i64 r, i64 c", """
    i64 i = 0
    while (i < r) {
        i64 j = 1
        while (j < c) { if (a[i * c + j] < a[i * c + j - 1]) { return 0 } j++ }
        i++
    }
    return 1
""")
    add("mat_is_col_sorted_i64", "i32", "dyn i64[] a, i64 r, i64 c", """
    i64 j = 0
    while (j < c) {
        i64 i = 1
        while (i < r) { if (a[i * c + j] < a[(i - 1) * c + j]) { return 0 } i++ }
        j++
    }
    return 1
""")
    add("mat_determinant_bareiss_i64", "i64", "dyn i64[] a, i64 n", """
    if (n == 0) { return 1 }
    if (n < 0) { return 0 }
    if (len(a) < n * n) { return 0 }
    dyn i64[] m
    i64 t = 0
    while (t < n * n) { push(m, a[t]); t++ }
    i64 sign = 1
    i64 prev = 1
    i64 k = 0
    while (k + 1 < n) {
        if (m[k * n + k] == 0) {
            i64 piv = -1
            i64 p = k + 1
            while (p < n) { if (m[p * n + k] != 0 && piv < 0) { piv = p } p++ }
            if (piv < 0) { return 0 }
            i64 j = 0
            while (j < n) {
                i64 tmp = m[k * n + j]
                m[k * n + j] = m[piv * n + j]
                m[piv * n + j] = tmp
                j++
            }
            sign = 0 - sign
        }
        i64 i = k + 1
        while (i < n) {
            i64 j = k + 1
            while (j < n) {
                i64 num = m[i * n + j] * m[k * n + k] - m[i * n + k] * m[k * n + j]
                m[i * n + j] = num / prev
                j++
            }
            i++
        }
        prev = m[k * n + k]
        k++
    }
    return sign * m[(n - 1) * n + (n - 1)]
""")
    add("mat_cofactor_i64", "i64", "dyn i64[] a, i64 n, i64 row, i64 col", """
    if (n <= 0 || row < 0 || row >= n || col < 0 || col >= n) { return 0 }
    if (n == 1) { return 1 }
    dyn i64[] minor
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (i != row && j != col) { push(minor, a[i * n + j]) }
            j++
        }
        i++
    }
    i64 d = mat_determinant_bareiss_i64(minor, n - 1)
    if ((row + col) % 2 == 1) { return 0 - d }
    return d
""")
    add("mat_adjugate2_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    if (len(a) < 4) { return out }
    push(out, a[3])
    push(out, 0 - a[1])
    push(out, 0 - a[2])
    push(out, a[0])
    return out
""")
    add("mat_adjugate3_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    if (len(a) < 9) { return out }
    i64 i = 0
    while (i < 3) {
        i64 j = 0
        while (j < 3) { push(out, mat_cofactor_i64(a, 3, j, i)); j++ }
        i++
    }
    return out
""")
    add("mat_laplacian_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (i == j) {
                i64 deg = 0
                i64 w = 0
                while (w < n) { if (w != i && adj[i * n + w] != 0) { deg++ } w++ }
                push(out, deg)
            } elif (adj[i * n + j] != 0) { push(out, -1) } else { push(out, 0) }
            j++
        }
        i++
    }
    return out
""")
    add("mat_clamp_values_copy_i64", "dyn i64[]", "dyn i64[] a, i64 lo, i64 hi", """
    dyn i64[] out
    i64 lo2 = lo
    i64 hi2 = hi
    if (lo2 > hi2) { i64 tmp = lo2; lo2 = hi2; hi2 = tmp }
    i64 i = 0
    while (i < len(a)) {
        i64 v = a[i]
        if (v < lo2) { v = lo2 }
        if (v > hi2) { v = hi2 }
        push(out, v)
        i++
    }
    return out
""")
    add("mat_abs_copy_i64", "dyn i64[]", "dyn i64[] a", """
    dyn i64[] out
    i64 i = 0
    while (i < len(a)) {
        i64 v = a[i]
        if (v < 0) { v = 0 - v }
        push(out, v)
        i++
    }
    return out
""")
    add("mat_kronecker_i64", "dyn i64[]", "dyn i64[] a, i64 r1, i64 c1, dyn i64[] b, i64 r2, i64 c2", """
    dyn i64[] out
    i64 i1 = 0
    while (i1 < r1) {
        i64 i2 = 0
        while (i2 < r2) {
            i64 j1 = 0
            while (j1 < c1) {
                i64 j2 = 0
                while (j2 < c2) { push(out, a[i1 * c1 + j1] * b[i2 * c2 + j2]); j2++ }
                j1++
            }
            i2++
        }
        i1++
    }
    return out
""")
    add("mat_anti_diagonal_product_i64", "i64", "dyn i64[] a, i64 n", """
    i64 p = 1
    i64 i = 0
    while (i < n) { p = p * a[i * n + (n - 1 - i)]; i++ }
    return p
""")
    add("graph_reverse_edges_copy_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { push(out, adj[j * n + i]); j++ }
        i++
    }
    return out
""")
    add("graph_is_symmetric_adj_i64", "i32", "dyn i64[] adj, i64 n", """
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 a1 = 0
            if (adj[i * n + j] != 0) { a1 = 1 }
            i64 a2 = 0
            if (adj[j * n + i] != 0) { a2 = 1 }
            if (a1 != a2) { return 0 }
            j++
        }
        i++
    }
    return 1
""")
    add("graph_has_self_loop_i64", "i32", "dyn i64[] adj, i64 n", """
    i64 i = 0
    while (i < n) { if (adj[i * n + i] != 0) { return 1 } i++ }
    return 0
""")
    add("graph_self_loop_count_i64", "i64", "dyn i64[] adj, i64 n", """
    i64 cnt = 0
    i64 i = 0
    while (i < n) { if (adj[i * n + i] != 0) { cnt++ } i++ }
    return cnt
""")
    add("graph_leaves_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 deg = 0
        i64 j = 0
        while (j < n) { if (j != i && adj[i * n + j] != 0) { deg++ } j++ }
        if (deg == 1) { push(out, i) }
        i++
    }
    return out
""")
    add("graph_isolated_vertices_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 deg = 0
        i64 j = 0
        while (j < n) { if (j != i && adj[i * n + j] != 0) { deg++ } j++ }
        if (deg == 0) { push(out, i) }
        i++
    }
    return out
""")
    add("graph_vertices_by_degree_desc_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] deg
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 d = 0
        i64 j = 0
        while (j < n) { if (j != i && adj[i * n + j] != 0) { d++ } j++ }
        push(deg, d)
        push(out, i)
        i++
    }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j + 1 < n - i) {
            i64 x = out[j]
            i64 y = out[j + 1]
            i64 sw = 0
            if (deg[x] < deg[y]) { sw = 1 }
            if (deg[x] == deg[y] && x > y) { sw = 1 }
            if (sw == 1) { out[j] = y; out[j + 1] = x }
            j++
        }
        i++
    }
    return out
""")
    add("graph_complete_digraph_i64", "dyn i64[]", "i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) { if (i != j) { push(out, 1) } else { push(out, 0) } j++ }
        i++
    }
    return out
""")
    add("graph_eulerian_circuit_undirected_i64", "i32", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 a1 = 0
            if (adj[i * n + j] != 0) { a1 = 1 }
            i64 a2 = 0
            if (adj[j * n + i] != 0) { a2 = 1 }
            if (a1 != a2) { return 0 }
            j++
        }
        i++
    }
    dyn i64[] deg
    i = 0
    while (i < n) {
        i64 d = 0
        i64 j = 0
        while (j < n) { if (j != i && adj[i * n + j] != 0) { d++ } j++ }
        if (d % 2 == 1) { return 0 }
        push(deg, d)
        i++
    }
    i64 first = -1
    i = 0
    while (i < n) { if (deg[i] > 0 && first < 0) { first = i } i++ }
    if (first < 0) { return 1 }
    dyn i64[] vis
    dyn i64[] st
    i = 0
    while (i < n) { push(vis, 0); push(st, 0); i++ }
    i64 sp = 0
    st[sp] = first
    sp++
    vis[first] = 1
    while (sp > 0) {
        sp--
        i64 v = st[sp]
        i64 j = 0
        while (j < n) {
            if (j != v && adj[v * n + j] != 0 && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
            j++
        }
    }
    i = 0
    while (i < n) { if (deg[i] > 0 && vis[i] == 0) { return 0 } i++ }
    return 1
""")
    add("graph_eulerian_path_undirected_i64", "i32", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 a1 = 0
            if (adj[i * n + j] != 0) { a1 = 1 }
            i64 a2 = 0
            if (adj[j * n + i] != 0) { a2 = 1 }
            if (a1 != a2) { return 0 }
            j++
        }
        i++
    }
    dyn i64[] deg
    i64 odd = 0
    i = 0
    while (i < n) {
        i64 d = 0
        i64 j = 0
        while (j < n) { if (j != i && adj[i * n + j] != 0) { d++ } j++ }
        if (d % 2 == 1) { odd++ }
        push(deg, d)
        i++
    }
    if (odd != 0 && odd != 2) { return 0 }
    i64 first = -1
    i = 0
    while (i < n) { if (deg[i] > 0 && first < 0) { first = i } i++ }
    if (first < 0) { return 1 }
    dyn i64[] vis
    dyn i64[] st
    i = 0
    while (i < n) { push(vis, 0); push(st, 0); i++ }
    i64 sp = 0
    st[sp] = first
    sp++
    vis[first] = 1
    while (sp > 0) {
        sp--
        i64 v = st[sp]
        i64 j = 0
        while (j < n) {
            if (j != v && adj[v * n + j] != 0 && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
            j++
        }
    }
    i = 0
    while (i < n) { if (deg[i] > 0 && vis[i] == 0) { return 0 } i++ }
    return 1
""")
    add("graph_eulerian_circuit_directed_i64", "i32", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    dyn i64[] indeg
    dyn i64[] outdeg
    dyn i64[] vis
    dyn i64[] st
    i64 i = 0
    while (i < n) { push(indeg, 0); push(outdeg, 0); push(vis, 0); push(st, 0); i++ }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (adj[i * n + j] != 0) { outdeg[i]++; indeg[j]++ }
            j++
        }
        i++
    }
    i = 0
    while (i < n) { if (indeg[i] != outdeg[i]) { return 0 } i++ }
    i64 first = -1
    i = 0
    while (i < n) { if (indeg[i] + outdeg[i] > 0 && first < 0) { first = i } i++ }
    if (first < 0) { return 1 }
    i64 sp = 0
    st[sp] = first
    sp++
    vis[first] = 1
    while (sp > 0) {
        sp--
        i64 v = st[sp]
        i64 j = 0
        while (j < n) {
            if (j != v && (adj[v * n + j] != 0 || adj[j * n + v] != 0) && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
            j++
        }
    }
    i = 0
    while (i < n) { if (indeg[i] + outdeg[i] > 0 && vis[i] == 0) { return 0 } i++ }
    return 1
""")
    add("graph_eulerian_path_directed_i64", "i32", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    dyn i64[] indeg
    dyn i64[] outdeg
    dyn i64[] vis
    dyn i64[] st
    i64 i = 0
    while (i < n) { push(indeg, 0); push(outdeg, 0); push(vis, 0); push(st, 0); i++ }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (adj[i * n + j] != 0) { outdeg[i]++; indeg[j]++ }
            j++
        }
        i++
    }
    i64 start = 0
    i64 finish = 0
    i = 0
    while (i < n) {
        i64 diff = outdeg[i] - indeg[i]
        if (diff == 1) { start++ } else {
            if (diff == 0 - 1) { finish++ } else {
                if (diff != 0) { return 0 }
            }
        }
        i++
    }
    if ((start != 0 || finish != 0) && (start != 1 || finish != 1)) { return 0 }
    i64 first = -1
    i = 0
    while (i < n) { if (indeg[i] + outdeg[i] > 0 && first < 0) { first = i } i++ }
    if (first < 0) { return 1 }
    i64 sp = 0
    st[sp] = first
    sp++
    vis[first] = 1
    while (sp > 0) {
        sp--
        i64 v = st[sp]
        i64 j = 0
        while (j < n) {
            if (j != v && (adj[v * n + j] != 0 || adj[j * n + v] != 0) && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
            j++
        }
    }
    i = 0
    while (i < n) { if (indeg[i] + outdeg[i] > 0 && vis[i] == 0) { return 0 } i++ }
    return 1
""")
    add("graph_triangle_count_undirected_i64", "i64", "dyn i64[] adj, i64 n", """
    i64 cnt = 0
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 k = j + 1
            while (k < n) {
                i64 e1 = 0
                if (adj[i * n + j] != 0 || adj[j * n + i] != 0) { e1 = 1 }
                i64 e2 = 0
                if (adj[i * n + k] != 0 || adj[k * n + i] != 0) { e2 = 1 }
                i64 e3 = 0
                if (adj[j * n + k] != 0 || adj[k * n + j] != 0) { e3 = 1 }
                if (e1 == 1 && e2 == 1 && e3 == 1) { cnt++ }
                k++
            }
            j++
        }
        i++
    }
    return cnt
""")
    add("graph_triangles_flat_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 k = j + 1
            while (k < n) {
                i64 e1 = 0
                if (adj[i * n + j] != 0 || adj[j * n + i] != 0) { e1 = 1 }
                i64 e2 = 0
                if (adj[i * n + k] != 0 || adj[k * n + i] != 0) { e2 = 1 }
                i64 e3 = 0
                if (adj[j * n + k] != 0 || adj[k * n + j] != 0) { e3 = 1 }
                if (e1 == 1 && e2 == 1 && e3 == 1) { push(out, i); push(out, j); push(out, k) }
                k++
            }
            j++
        }
        i++
    }
    return out
""")
    add("graph_bridges_flat_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    dyn i64[] vis
    dyn i64[] st
    i64 i = 0
    while (i < n) { push(vis, 0); push(st, 0); i++ }
    i64 orig = 0
    i64 s = 0
    while (s < n) {
        if (vis[s] == 0) {
            orig++
            i64 sp = 0
            st[sp] = s
            sp++
            vis[s] = 1
            while (sp > 0) {
                sp--
                i64 v = st[sp]
                i64 j = 0
                while (j < n) {
                    if (j != v && (adj[v * n + j] != 0 || adj[j * n + v] != 0) && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
                    j++
                }
            }
        }
        s++
    }
    i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            i64 has = 0
            if (adj[i * n + j] != 0 || adj[j * n + i] != 0) { has = 1 }
            if (has == 1) {
                i64 t = 0
                while (t < n) { vis[t] = 0; t++ }
                i64 comp = 0
                s = 0
                while (s < n) {
                    if (vis[s] == 0) {
                        comp++
                        i64 sp2 = 0
                        st[sp2] = s
                        sp2++
                        vis[s] = 1
                        while (sp2 > 0) {
                            sp2--
                            i64 v = st[sp2]
                            i64 w = 0
                            while (w < n) {
                                i64 skip = 0
                                if ((v == i && w == j) || (v == j && w == i)) { skip = 1 }
                                if (skip == 0 && w != v && (adj[v * n + w] != 0 || adj[w * n + v] != 0) && vis[w] == 0) { vis[w] = 1; st[sp2] = w; sp2++ }
                                w++
                            }
                        }
                    }
                    s++
                }
                if (comp > orig) { push(out, i); push(out, j) }
            }
            j++
        }
        i++
    }
    return out
""")
    add("graph_articulation_points_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    dyn i64[] vis
    dyn i64[] st
    i64 i = 0
    while (i < n) { push(vis, 0); push(st, 0); i++ }
    i64 orig = 0
    i64 s = 0
    while (s < n) {
        if (vis[s] == 0) {
            orig++
            i64 sp = 0
            st[sp] = s
            sp++
            vis[s] = 1
            while (sp > 0) {
                sp--
                i64 v = st[sp]
                i64 j = 0
                while (j < n) {
                    if (j != v && (adj[v * n + j] != 0 || adj[j * n + v] != 0) && vis[j] == 0) { vis[j] = 1; st[sp] = j; sp++ }
                    j++
                }
            }
        }
        s++
    }
    i64 rem = 0
    while (rem < n) {
        i64 t = 0
        while (t < n) { vis[t] = 0; t++ }
        i64 comp = 0
        s = 0
        while (s < n) {
            if (s != rem && vis[s] == 0) {
                comp++
                i64 sp2 = 0
                st[sp2] = s
                sp2++
                vis[s] = 1
                while (sp2 > 0) {
                    sp2--
                    i64 v = st[sp2]
                    i64 w = 0
                    while (w < n) {
                        if (w != rem && w != v && (adj[v * n + w] != 0 || adj[w * n + v] != 0) && vis[w] == 0) { vis[w] = 1; st[sp2] = w; sp2++ }
                        w++
                    }
                }
            }
            s++
        }
        if (comp > orig) { push(out, rem) }
        rem++
    }
    return out
""")
    add("graph_core_numbers_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] core
    i64 i = 0
    while (i < n) { push(core, 0); i++ }
    i64 kk = 1
    while (kk <= n) {
        dyn i64[] alive
        i = 0
        while (i < n) { push(alive, 1); i++ }
        i64 changed = 1
        while (changed == 1) {
            changed = 0
            i64 v = 0
            while (v < n) {
                if (alive[v] == 1) {
                    i64 deg = 0
                    i64 w = 0
                    while (w < n) {
                        if (w != v && alive[w] == 1 && (adj[v * n + w] != 0 || adj[w * n + v] != 0)) { deg++ }
                        w++
                    }
                    if (deg < kk) { alive[v] = 0; changed = 1 }
                }
                v++
            }
        }
        i = 0
        while (i < n) { if (alive[i] == 1) { core[i] = kk } i++ }
        kk++
    }
    return core
""")
    add("graph_degeneracy_i64", "i64", "dyn i64[] adj, i64 n", """
    dyn i64[] core = graph_core_numbers_i64(adj, n)
    i64 best = 0
    i64 i = 0
    while (i < len(core)) { if (core[i] > best) { best = core[i] } i++ }
    return best
""")
    add("graph_greedy_coloring_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] colors
    i64 i = 0
    while (i < n) { push(colors, -1); i++ }
    i64 v = 0
    while (v < n) {
        i64 c = 0
        while (c < n + 1) {
            i64 used = 0
            i64 u = 0
            while (u < n) {
                if (u != v && (adj[v * n + u] != 0 || adj[u * n + v] != 0) && colors[u] == c) { used = 1 }
                u++
            }
            if (used == 0) { break }
            c++
        }
        colors[v] = c
        v++
    }
    return colors
""")
    add("graph_color_by_degree_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] deg
    dyn i64[] order
    dyn i64[] colors
    i64 i = 0
    while (i < n) {
        i64 d = 0
        i64 j = 0
        while (j < n) { if (j != i && (adj[i * n + j] != 0 || adj[j * n + i] != 0)) { d++ } j++ }
        push(deg, d)
        push(order, i)
        push(colors, -1)
        i++
    }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j + 1 < n - i) {
            i64 x = order[j]
            i64 y = order[j + 1]
            i64 sw = 0
            if (deg[x] < deg[y]) { sw = 1 }
            if (deg[x] == deg[y] && x > y) { sw = 1 }
            if (sw == 1) { order[j] = y; order[j + 1] = x }
            j++
        }
        i++
    }
    i64 pos = 0
    while (pos < n) {
        i64 v = order[pos]
        i64 c = 0
        while (c < n + 1) {
            i64 used = 0
            i64 u = 0
            while (u < n) {
                if (u != v && (adj[v * n + u] != 0 || adj[u * n + v] != 0) && colors[u] == c) { used = 1 }
                u++
            }
            if (used == 0) { break }
            c++
        }
        colors[v] = c
        pos++
    }
    return colors
""")
    add("graph_chromatic_upper_i64", "i64", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    dyn i64[] colors = graph_greedy_coloring_i64(adj, n)
    i64 best = 0
    i64 i = 0
    while (i < len(colors)) { if (colors[i] + 1 > best) { best = colors[i] + 1 } i++ }
    return best
""")
    add("graph_is_valid_coloring_i64", "i32", "dyn i64[] adj, i64 n, dyn i64[] colors", """
    if (len(colors) < n) { return 0 }
    i64 i = 0
    while (i < n) { if (colors[i] < 0) { return 0 } i++ }
    i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (i != j && adj[i * n + j] != 0 && colors[i] == colors[j]) { return 0 }
            j++
        }
        i++
    }
    return 1
""")
    add("graph_max_clique_size_bruteforce_i64", "i64", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    i64 total = 1
    i64 t = 0
    while (t < n) { total = total * 2; t++ }
    dyn i64[] bits
    i64 i = 0
    while (i < n) { push(bits, 0); i++ }
    i64 best = 0
    i64 mask = 0
    while (mask < total) {
        i64 tmp = mask
        i64 pop = 0
        i64 v = 0
        while (v < n) { bits[v] = tmp % 2; if (bits[v] == 1) { pop++ } tmp = tmp / 2; v++ }
        i64 ok = 1
        i64 a = 0
        while (a < n) {
            i64 b = a + 1
            while (b < n) {
                if (bits[a] == 1 && bits[b] == 1 && adj[a * n + b] == 0 && adj[b * n + a] == 0) { ok = 0 }
                b++
            }
            a++
        }
        if (ok == 1 && pop > best) { best = pop }
        mask++
    }
    return best
""")
    add("graph_independent_set_size_bruteforce_i64", "i64", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    i64 total = 1
    i64 t = 0
    while (t < n) { total = total * 2; t++ }
    dyn i64[] bits
    i64 i = 0
    while (i < n) { push(bits, 0); i++ }
    i64 best = 0
    i64 mask = 0
    while (mask < total) {
        i64 tmp = mask
        i64 pop = 0
        i64 v = 0
        while (v < n) { bits[v] = tmp % 2; if (bits[v] == 1) { pop++ } tmp = tmp / 2; v++ }
        i64 ok = 1
        i64 a = 0
        while (a < n) {
            i64 b = a + 1
            while (b < n) {
                if (bits[a] == 1 && bits[b] == 1 && (adj[a * n + b] != 0 || adj[b * n + a] != 0)) { ok = 0 }
                b++
            }
            a++
        }
        if (ok == 1 && pop > best) { best = pop }
        mask++
    }
    return best
""")
    add("graph_vertex_cover_size_bruteforce_i64", "i64", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    return n - graph_independent_set_size_bruteforce_i64(adj, n)
""")
    add("graph_dominating_set_greedy_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    dyn i64[] covered
    dyn i64[] chosen
    i64 i = 0
    while (i < n) { push(covered, 0); push(chosen, 0); i++ }
    i64 covered_cnt = 0
    while (covered_cnt < n) {
        i64 bestv = -1
        i64 bestgain = -1
        i64 v = 0
        while (v < n) {
            if (chosen[v] == 0) {
                i64 gain = 0
                i64 u = 0
                while (u < n) {
                    if (covered[u] == 0 && (u == v || adj[v * n + u] != 0 || adj[u * n + v] != 0)) { gain++ }
                    u++
                }
                if (gain > bestgain) { bestgain = gain; bestv = v }
            }
            v++
        }
        if (bestv < 0) { break }
        chosen[bestv] = 1
        push(out, bestv)
        i64 u2 = 0
        while (u2 < n) {
            if ((u2 == bestv || adj[bestv * n + u2] != 0 || adj[u2 * n + bestv] != 0) && covered[u2] == 0) { covered[u2] = 1; covered_cnt++ }
            u2++
        }
    }
    return out
""")
    add("graph_dominating_set_size_greedy_i64", "i64", "dyn i64[] adj, i64 n", """
    dyn i64[] ds = graph_dominating_set_greedy_i64(adj, n)
    return len(ds)
""")
    add("graph_eccentricities_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, i)
        i64 mx = 0
        i64 bad = 0
        i64 j = 0
        while (j < n) {
            if (d[j] < 0) { bad = 1 } else {
                if (d[j] > mx) { mx = d[j] }
            }
            j++
        }
        if (bad == 1) { push(out, -1) } else { push(out, mx) }
        i++
    }
    return out
""")
    add("graph_radius_i64", "i64", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return -1 }
    dyn i64[] ecc = graph_eccentricities_i64(adj, n)
    i64 best = -1
    i64 i = 0
    while (i < n) {
        if (ecc[i] < 0) { return -1 }
        if (best < 0 || ecc[i] < best) { best = ecc[i] }
        i++
    }
    return best
""")
    add("graph_center_vertices_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    if (n <= 0) { return out }
    dyn i64[] ecc = graph_eccentricities_i64(adj, n)
    i64 best = -1
    i64 i = 0
    while (i < n) {
        if (ecc[i] < 0) { return out }
        if (best < 0 || ecc[i] < best) { best = ecc[i] }
        i++
    }
    i = 0
    while (i < n) { if (ecc[i] == best) { push(out, i) } i++ }
    return out
""")
    add("graph_all_pairs_distances_flat_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, i)
        i64 j = 0
        while (j < n) { push(out, d[j]); j++ }
        i++
    }
    return out
""")
    add("graph_wiener_index_i64", "i64", "dyn i64[] adj, i64 n", """
    if (n <= 1) { return 0 }
    dyn i64[] sym
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (adj[i * n + j] != 0 || adj[j * n + i] != 0) { push(sym, 1) } else { push(sym, 0) }
            j++
        }
        i++
    }
    i64 total = 0
    i = 0
    while (i < n) {
        dyn i64[] d = graph_bfs_distances_i64(sym, n, i)
        i64 j = i + 1
        while (j < n) {
            if (d[j] < 0) { return -1 }
            total += d[j]
            j++
        }
        i++
    }
    return total
""")
    add("graph_betweenness_pair_count_i64", "i64", "dyn i64[] adj, i64 n, i64 v", """
    if (v < 0 || v >= n) { return 0 }
    dyn i64[] dv = graph_bfs_distances_i64(adj, n, v)
    i64 cnt = 0
    i64 s = 0
    while (s < n) {
        if (s != v) {
            dyn i64[] ds = graph_bfs_distances_i64(adj, n, s)
            i64 t = 0
            while (t < n) {
                if (t != v && t != s && ds[t] >= 0 && ds[v] >= 0 && dv[t] >= 0) {
                    if (ds[t] == ds[v] + dv[t]) { cnt++ }
                }
                t++
            }
        }
        s++
    }
    return cnt
""")
    add("graph_reachable_set_i64", "dyn i64[]", "dyn i64[] adj, i64 n, i64 src", """
    dyn i64[] out
    if (src < 0 || src >= n) { return out }
    dyn i64[] d = graph_bfs_distances_i64(adj, n, src)
    i64 j = 0
    while (j < n) { if (d[j] >= 0) { push(out, j) } j++ }
    return out
""")
    add("graph_scc_ids_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] reach
    i64 s = 0
    while (s < n) {
        dyn i64[] d = graph_bfs_distances_i64(adj, n, s)
        i64 t = 0
        while (t < n) {
            if (d[t] >= 0) { push(reach, 1) } else { push(reach, 0) }
            t++
        }
        s++
    }
    dyn i64[] out
    i64 i = 0
    while (i < n) {
        i64 mn = i
        i64 j = 0
        while (j < n) {
            if (reach[i * n + j] == 1 && reach[j * n + i] == 1 && j < mn) { mn = j }
            j++
        }
        push(out, mn)
        i++
    }
    return out
""")
    add("graph_condensation_edge_count_i64", "i64", "dyn i64[] adj, i64 n", """
    dyn i64[] ids = graph_scc_ids_i64(adj, n)
    dyn i64[] seen_a
    dyn i64[] seen_b
    i64 cnt = 0
    i64 i = 0
    while (i < n) {
        i64 j = 0
        while (j < n) {
            if (adj[i * n + j] != 0 && ids[i] != ids[j]) {
                i64 dup = 0
                i64 k = 0
                while (k < len(seen_a)) {
                    if (seen_a[k] == ids[i] && seen_b[k] == ids[j]) { dup = 1 }
                    k++
                }
                if (dup == 0) { push(seen_a, ids[i]); push(seen_b, ids[j]); cnt++ }
            }
            j++
        }
        i++
    }
    return cnt
""")
    add("graph_topological_levels_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
    dyn i64[] out
    i64 i = 0
    while (i < n) { push(out, 0); i++ }
    if (graph_has_cycle_directed_i64(adj, n) == 1) {
        i = 0
        while (i < n) { out[i] = -1; i++ }
        return out
    }
    i64 iter = 0
    while (iter < n) {
        i64 a = 0
        while (a < n) {
            i64 b = 0
            while (b < n) {
                if (adj[a * n + b] != 0 && out[b] < out[a] + 1) { out[b] = out[a] + 1 }
                b++
            }
            a++
        }
        iter++
    }
    return out
""")
    add("graph_hamiltonian_path_exists_i64", "i32", "dyn i64[] adj, i64 n", """
    if (n <= 0) { return 0 }
    if (n == 1) { return 1 }
    dyn i64[] perm
    i64 i = 0
    while (i < n) { push(perm, i); i++ }
    i64 done = 0
    while (done == 0) {
        i64 ok = 1
        i64 k = 0
        while (k + 1 < n) {
            if (adj[perm[k] * n + perm[k + 1]] == 0) { ok = 0 }
            k++
        }
        if (ok == 1) { return 1 }
        i64 p = n - 2
        while (p >= 0 && perm[p] >= perm[p + 1]) { p-- }
        if (p < 0) { done = 1 } else {
            i64 q = n - 1
            while (perm[q] <= perm[p]) { q-- }
            i64 tmp = perm[p]
            perm[p] = perm[q]
            perm[q] = tmp
            i64 lo = p + 1
            i64 hi = n - 1
            while (lo < hi) {
                i64 t2 = perm[lo]
                perm[lo] = perm[hi]
                perm[hi] = t2
                lo++
                hi--
            }
        }
    }
    return 0
""")
    add("graph_tsp_bruteforce_i64", "i64", "dyn i64[] wmat, i64 n", """
    if (n <= 0) { return -1 }
    if (n == 1) { return 0 }
    dyn i64[] perm
    i64 i = 1
    while (i < n) { push(perm, i); i++ }
    i64 m = n - 1
    i64 best = -1
    i64 done = 0
    while (done == 0) {
        i64 ok = 1
        i64 cost = 0
        i64 prev = 0
        i64 k = 0
        while (k < m) {
            i64 cur = perm[k]
            i64 w = wmat[prev * n + cur]
            if (w <= 0) { ok = 0 } else { cost += w }
            prev = cur
            k++
        }
        i64 wb = wmat[prev * n + 0]
        if (wb <= 0) { ok = 0 } else { cost += wb }
        if (ok == 1 && (best < 0 || cost < best)) { best = cost }
        i64 p = m - 2
        while (p >= 0 && perm[p] >= perm[p + 1]) { p-- }
        if (p < 0) { done = 1 } else {
            i64 q = m - 1
            while (perm[q] <= perm[p]) { q-- }
            i64 tmp = perm[p]
            perm[p] = perm[q]
            perm[q] = tmp
            i64 lo = p + 1
            i64 hi = m - 1
            while (lo < hi) {
                i64 t2 = perm[lo]
                perm[lo] = perm[hi]
                perm[hi] = t2
                lo++
                hi--
            }
        }
    }
    return best
""")
    add("graph_tsp_path_bruteforce_i64", "dyn i64[]", "dyn i64[] wmat, i64 n", """
    dyn i64[] out
    if (n <= 0) { return out }
    if (n == 1) { push(out, 0); return out }
    dyn i64[] perm
    dyn i64[] bestperm
    i64 i = 1
    while (i < n) { push(perm, i); push(bestperm, i); i++ }
    i64 m = n - 1
    i64 best = -1
    i64 done = 0
    while (done == 0) {
        i64 ok = 1
        i64 cost = 0
        i64 prev = 0
        i64 k = 0
        while (k < m) {
            i64 cur = perm[k]
            i64 w = wmat[prev * n + cur]
            if (w <= 0) { ok = 0 } else { cost += w }
            prev = cur
            k++
        }
        if (ok == 1 && (best < 0 || cost < best)) {
            best = cost
            i64 t = 0
            while (t < m) { bestperm[t] = perm[t]; t++ }
        }
        i64 p = m - 2
        while (p >= 0 && perm[p] >= perm[p + 1]) { p-- }
        if (p < 0) { done = 1 } else {
            i64 q = m - 1
            while (perm[q] <= perm[p]) { q-- }
            i64 tmp = perm[p]
            perm[p] = perm[q]
            perm[q] = tmp
            i64 lo = p + 1
            i64 hi = m - 1
            while (lo < hi) {
                i64 t2 = perm[lo]
                perm[lo] = perm[hi]
                perm[hi] = t2
                lo++
                hi--
            }
        }
    }
    if (best < 0) { return out }
    push(out, 0)
    i = 0
    while (i < m) { push(out, bestperm[i]); i++ }
    return out
""")
    add("graph_tsp_cycle_path_i64", "dyn i64[]", "dyn i64[] wmat, i64 n", """
    dyn i64[] out
    if (n <= 0) { return out }
    if (n == 1) { push(out, 0); return out }
    dyn i64[] perm
    dyn i64[] bestperm
    i64 i = 1
    while (i < n) { push(perm, i); push(bestperm, i); i++ }
    i64 m = n - 1
    i64 best = -1
    i64 done = 0
    while (done == 0) {
        i64 ok = 1
        i64 cost = 0
        i64 prev = 0
        i64 k = 0
        while (k < m) {
            i64 cur = perm[k]
            i64 w = wmat[prev * n + cur]
            if (w <= 0) { ok = 0 } else { cost += w }
            prev = cur
            k++
        }
        i64 wb = wmat[prev * n + 0]
        if (wb <= 0) { ok = 0 } else { cost += wb }
        if (ok == 1 && (best < 0 || cost < best)) {
            best = cost
            i64 t = 0
            while (t < m) { bestperm[t] = perm[t]; t++ }
        }
        i64 p = m - 2
        while (p >= 0 && perm[p] >= perm[p + 1]) { p-- }
        if (p < 0) { done = 1 } else {
            i64 q = m - 1
            while (perm[q] <= perm[p]) { q-- }
            i64 tmp = perm[p]
            perm[p] = perm[q]
            perm[q] = tmp
            i64 lo = p + 1
            i64 hi = m - 1
            while (lo < hi) {
                i64 t2 = perm[lo]
                perm[lo] = perm[hi]
                perm[hi] = t2
                lo++
                hi--
            }
        }
    }
    if (best < 0) { return out }
    push(out, 0)
    i = 0
    while (i < m) { push(out, bestperm[i]); i++ }
    push(out, 0)
    return out
""")
    add("graph_common_neighbors_i64", "dyn i64[]", "dyn i64[] adj, i64 n, i64 u, i64 v", """
    dyn i64[] out
    if (u < 0 || u >= n || v < 0 || v >= n || u == v) { return out }
    i64 w = 0
    while (w < n) {
        if (w != u && w != v) {
            i64 eu = 0
            if (adj[u * n + w] != 0 || adj[w * n + u] != 0) { eu = 1 }
            i64 ev = 0
            if (adj[v * n + w] != 0 || adj[w * n + v] != 0) { ev = 1 }
            if (eu == 1 && ev == 1) { push(out, w) }
        }
        w++
    }
    return out
""")
    add("graph_common_neighbor_count_i64", "i64", "dyn i64[] adj, i64 n, i64 u, i64 v", """
    dyn i64[] cn = graph_common_neighbors_i64(adj, n, u, v)
    return len(cn)
""")
    add("graph_neighbors_flat_i64", "dyn i64[]", "dyn i64[] adj, i64 n, i64 v", """
    dyn i64[] out
    if (v < 0 || v >= n) { return out }
    i64 j = 0
    while (j < n) {
        if (j != v && adj[v * n + j] != 0) { push(out, j) }
        j++
    }
    return out
""")
    add("graph_in_neighbors_flat_i64", "dyn i64[]", "dyn i64[] adj, i64 n, i64 v", """
    dyn i64[] out
    if (v < 0 || v >= n) { return out }
    i64 j = 0
    while (j < n) {
        if (j != v && adj[j * n + v] != 0) { push(out, j) }
        j++
    }
    return out
""")
    add("graph_distance_sum_i64", "i64", "dyn i64[] adj, i64 n, i64 src", """
    if (src < 0 || src >= n) { return -1 }
    dyn i64[] d = graph_bfs_distances_i64(adj, n, src)
    i64 total = 0
    i64 j = 0
    while (j < n) {
        if (d[j] < 0) { return -1 }
        total += d[j]
        j++
    }
    return total
""")
    add("graph_undirected_edge_count_i64", "i64", "dyn i64[] adj, i64 n", """
    i64 cnt = 0
    i64 i = 0
    while (i < n) {
        i64 j = i + 1
        while (j < n) {
            if (adj[i * n + j] != 0 || adj[j * n + i] != 0) { cnt++ }
            j++
        }
        i++
    }
    return cnt
""")


matgraph_family_new()

# ============================ ПОЛЕЗНЫЕ-63 (замена conv_*/clock_*) ============================
# Дроби [num, den] нормированные (den > 0), комплексные [re, im], полиномы
# (коэффициенты от младшего к старшему), статистика/вероятности, графы/матрицы,
# строки, массивы и ISO-даты. Невалидный вход: dyn-функции -> пустой массив,
# скаляры -> 0 (кроме специально оговорённых -1).
def useful_family_new():
    def add(name, ret, params, body):
        fn(name, f"{ret} {name}({params})", body)

    add("frac_make_i64", "dyn i64[]", "i64 n, i64 d", """
        dyn i64[] out
        if (d == 0) { return out }
        if (n == 0) { push(out, 0); push(out, 1); return out }
        i64 g = gcd2_i64(n, d)
        n = n / g
        d = d / g
        if (d < 0) { n = 0 - n; d = 0 - d }
        push(out, n)
        push(out, d)
        return out
    """)

    add("frac_add_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        return frac_make_i64(a[0] * b[1] + b[0] * a[1], a[1] * b[1])
    """)

    add("frac_sub_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        return frac_make_i64(a[0] * b[1] - b[0] * a[1], a[1] * b[1])
    """)

    add("frac_mul_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        return frac_make_i64(a[0] * b[0], a[1] * b[1])
    """)

    add("frac_div_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        if (b[0] == 0) { return out }
        return frac_make_i64(a[0] * b[1], a[1] * b[0])
    """)

    add("frac_cmp_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        if (len(a) < 2 || len(b) < 2) { return 0 }
        i64 left = a[0] * b[1]
        i64 right = b[0] * a[1]
        if (left < right) { return -1 }
        if (left > right) { return 1 }
        return 0
    """)

    add("icplx_add_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        push(out, a[0] + b[0])
        push(out, a[1] + b[1])
        return out
    """)

    add("icplx_sub_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        push(out, a[0] - b[0])
        push(out, a[1] - b[1])
        return out
    """)

    add("icplx_mul_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) < 2 || len(b) < 2) { return out }
        push(out, a[0] * b[0] - a[1] * b[1])
        push(out, a[0] * b[1] + a[1] * b[0])
        return out
    """)

    add("icplx_conj_i64", "dyn i64[]", "dyn i64[] a", """
        dyn i64[] out
        if (len(a) < 2) { return out }
        push(out, a[0])
        push(out, 0 - a[1])
        return out
    """)

    add("icplx_pow_i64", "dyn i64[]", "dyn i64[] a, i64 k", """
        dyn i64[] out
        if (len(a) < 2) { return out }
        if (k < 0) { return out }
        i64 re = 1
        i64 im = 0
        i64 i = 0
        while (i < k) {
            i64 nre = re * a[0] - im * a[1]
            i64 nim = re * a[1] + im * a[0]
            re = nre
            im = nim
            i++
        }
        push(out, re)
        push(out, im)
        return out
    """)

    add("polynomial_eval_i64", "i64", "dyn i64[] c, i64 x", """
        i64 r = 0
        i64 i = len(c) - 1
        while (i >= 0) { r = r * x + c[i]; i-- }
        return r
    """)

    add("polynomial_derivative_copy_i64", "dyn i64[]", "dyn i64[] c", """
        dyn i64[] out
        if (len(c) <= 1) { push(out, 0); return out }
        i64 i = 1
        while (i < len(c)) { push(out, c[i] * i); i++ }
        return out
    """)

    add("polynomial_add_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        i64 n = len(a)
        if (len(b) > n) { n = len(b) }
        i64 i = 0
        while (i < n) {
            i64 av = 0
            i64 bv = 0
            if (i < len(a)) { av = a[i] }
            if (i < len(b)) { bv = b[i] }
            push(out, av + bv)
            i++
        }
        return out
    """)

    add("polynomial_mul_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        if (len(a) == 0 || len(b) == 0) { push(out, 0); return out }
        i64 i = 0
        while (i < len(a) + len(b) - 1) { push(out, 0); i++ }
        i = 0
        while (i < len(a)) {
            i64 j = 0
            while (j < len(b)) { out[i + j] = out[i + j] + a[i] * b[j]; j++ }
            i++
        }
        return out
    """)

    add("polynomial_trim_copy_i64", "dyn i64[]", "dyn i64[] c", """
        dyn i64[] out
        if (len(c) == 0) { push(out, 0); return out }
        i64 top = len(c) - 1
        while (top > 0 && c[top] == 0) { top-- }
        i64 i = 0
        while (i <= top) { push(out, c[i]); i++ }
        return out
    """)

    add("stats_entropy_bits_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        i64 n = len(s)
        double e = 0.0
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            while (j < n && s[j] == s[i]) { j++ }
            double p = ((j - i) * 1.0) / (n * 1.0)
            e = e - p * (log(p) / log(2.0))
            i = j
        }
        return (i64)(e * 1000.0)
    """)

    add("stats_harmonic_mean_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        double sum = 0.0
        i64 i = 0
        while (i < len(a)) {
            if (a[i] <= 0) { return 0 }
            sum = sum + 1.0 / (a[i] * 1.0)
            i++
        }
        double hm = (len(a) * 1.0) / sum
        return (i64)(hm * 1000.0)
    """)

    add("stats_geometric_mean_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        double sum = 0.0
        i64 i = 0
        while (i < len(a)) {
            if (a[i] <= 0) { return 0 }
            sum = sum + log(a[i] * 1.0)
            i++
        }
        return (i64)(exp(sum / (len(a) * 1.0)) * 1000.0)
    """)

    add("stats_skewness_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        double mean = 0.0
        i64 i = 0
        while (i < len(a)) { mean = mean + a[i] * 1.0; i++ }
        mean = mean / (len(a) * 1.0)
        double m2 = 0.0
        double m3 = 0.0
        i = 0
        while (i < len(a)) {
            double d = (a[i] * 1.0) - mean
            m2 = m2 + d * d
            m3 = m3 + d * d * d
            i++
        }
        m2 = m2 / (len(a) * 1.0)
        m3 = m3 / (len(a) * 1.0)
        if (m2 == 0.0) { return 0 }
        return (i64)((m3 / (m2 * sqrt(m2))) * 1000.0)
    """)

    add("stats_kurtosis_excess_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        double mean = 0.0
        i64 i = 0
        while (i < len(a)) { mean = mean + a[i] * 1.0; i++ }
        mean = mean / (len(a) * 1.0)
        double m2 = 0.0
        double m4 = 0.0
        i = 0
        while (i < len(a)) {
            double d = (a[i] * 1.0) - mean
            m2 = m2 + d * d
            m4 = m4 + d * d * d * d
            i++
        }
        m2 = m2 / (len(a) * 1.0)
        m4 = m4 / (len(a) * 1.0)
        if (m2 == 0.0) { return 0 }
        return (i64)(((m4 / (m2 * m2)) - 3.0) * 1000.0)
    """)

    add("stats_range_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 mn = a[0]
        i64 mx = a[0]
        i64 i = 1
        while (i < len(a)) {
            if (a[i] < mn) { mn = a[i] }
            if (a[i] > mx) { mx = a[i] }
            i++
        }
        return mx - mn
    """)

    add("stats_midrange_x1000_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        i64 mn = a[0]
        i64 mx = a[0]
        i64 i = 1
        while (i < len(a)) {
            if (a[i] < mn) { mn = a[i] }
            if (a[i] > mx) { mx = a[i] }
            i++
        }
        return ((mn + mx) * 1000) / 2
    """)

    add("stats_mode_smallest_i64", "i64", "dyn i64[] a", """
        if (len(a) == 0) { return 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        i64 best = s[0]
        i64 bestc = 1
        i64 i = 0
        while (i < len(s)) {
            i64 j = i + 1
            while (j < len(s) && s[j] == s[i]) { j++ }
            if ((j - i) > bestc) { bestc = j - i; best = s[i] }
            i = j
        }
        return best
    """)

    add("prob_hypergeometric_expected_x1000_i64", "i64", "i64 N, i64 K, i64 n", """
        if (N <= 0 || K < 0 || K > N || n < 0 || n > N) { return 0 }
        return n * K * 1000 / N
    """)

    add("prob_negative_binomial_expected_x1000_i64", "i64", "i64 r, i64 pn, i64 pd", """
        if (pn <= 0 || pd <= 0 || r < 0) { return 0 }
        return r * pd * 1000 / pn
    """)

    add("graph_bfs_path_i64", "dyn i64[]", "dyn i64[] adj, i64 n, i64 src, i64 dst", """
        dyn i64[] out
        if (n <= 0 || src < 0 || src >= n || dst < 0 || dst >= n) { return out }
        if (len(adj) < n * n) { return out }
        dyn i64[] parent
        i64 i = 0
        while (i < n) { push(parent, -1); i++ }
        dyn i64[] q
        push(q, src)
        parent[src] = src
        i64 head = 0
        while (head < len(q)) {
            i64 v = q[head]
            head++
            i64 j = 0
            while (j < n) {
                if (adj[v * n + j] != 0 && parent[j] < 0) { parent[j] = v; push(q, j) }
                j++
            }
        }
        if (parent[dst] < 0) { return out }
        dyn i64[] rev
        i64 cur = dst
        i64 done = 0
        while (done == 0) {
            push(rev, cur)
            if (cur == src) { done = 1 }
            if (done == 0) { cur = parent[cur] }
        }
        i64 k = len(rev) - 1
        while (k >= 0) { push(out, rev[k]); k-- }
        return out
    """)

    add("graph_component_labels_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
        dyn i64[] lab
        if (n <= 0) { return lab }
        if (len(adj) < n * n) { return lab }
        i64 i = 0
        while (i < n) { push(lab, -1); i++ }
        i64 comp = 0
        i64 s0 = 0
        while (s0 < n) {
            if (lab[s0] < 0) {
                dyn i64[] q
                push(q, s0)
                lab[s0] = comp
                i64 head = 0
                while (head < len(q)) {
                    i64 v = q[head]
                    head++
                    i64 j = 0
                    while (j < n) {
                        if (adj[v * n + j] != 0 && lab[j] < 0) { lab[j] = comp; push(q, j) }
                        j++
                    }
                }
                comp++
            }
            s0++
        }
        return lab
    """)

    add("graph_min_degree_vertex_i64", "i64", "dyn i64[] adj, i64 n", """
        if (n <= 0 || len(adj) < n * n) { return -1 }
        i64 best = 0
        i64 bestd = 0
        i64 i = 0
        while (i < n) {
            i64 d = 0
            i64 j = 0
            while (j < n) {
                if (j != i && adj[i * n + j] != 0) { d++ }
                j++
            }
            if (i == 0 || d < bestd) { bestd = d; best = i }
            i++
        }
        return best
    """)

    add("graph_max_degree_vertex_i64", "i64", "dyn i64[] adj, i64 n", """
        if (n <= 0 || len(adj) < n * n) { return -1 }
        i64 best = 0
        i64 bestd = 0
        i64 i = 0
        while (i < n) {
            i64 d = 0
            i64 j = 0
            while (j < n) {
                if (j != i && adj[i * n + j] != 0) { d++ }
                j++
            }
            if (i == 0 || d > bestd) { bestd = d; best = i }
            i++
        }
        return best
    """)

    add("graph_is_complete_undirected_i64", "i64", "dyn i64[] adj, i64 n", """
        if (n <= 0 || len(adj) < n * n) { return 0 }
        i64 i = 0
        while (i < n) {
            i64 j = 0
            while (j < n) {
                if (i != j && adj[i * n + j] == 0) { return 0 }
                j++
            }
            i++
        }
        return 1
    """)

    add("graph_edges_flat_i64", "dyn i64[]", "dyn i64[] adj, i64 n", """
        dyn i64[] out
        if (n <= 0 || len(adj) < n * n) { return out }
        i64 i = 0
        while (i < n) {
            i64 j = i + 1
            while (j < n) {
                if (adj[i * n + j] != 0) { push(out, i); push(out, j) }
                j++
            }
            i++
        }
        return out
    """)

    add("mat_count_distinct_i64", "i64", "dyn i64[] a, i64 r, i64 c", """
        if (r <= 0 || c <= 0 || len(a) < r * c) { return 0 }
        i64 total = r * c
        i64 cnt = 0
        i64 i = 0
        while (i < total) {
            i64 seen = 0
            i64 j = 0
            while (j < i) {
                if (a[j] == a[i]) { seen = 1 }
                j++
            }
            if (seen == 0) { cnt++ }
            i++
        }
        return cnt
    """)

    add("mat_is_orthogonal_i64", "i64", "dyn i64[] a, i64 n", """
        if (n <= 0 || len(a) < n * n) { return 0 }
        i64 i = 0
        while (i < n) {
            i64 j = 0
            while (j < n) {
                i64 s = 0
                i64 k = 0
                while (k < n) { s += a[i * n + k] * a[j * n + k]; k++ }
                i64 want = 0
                if (i == j) { want = 1 }
                if (s != want) { return 0 }
                j++
            }
            i++
        }
        return 1
    """)

    add("mat_is_permutation_matrix_i64", "i64", "dyn i64[] a, i64 n", """
        if (n <= 0 || len(a) < n * n) { return 0 }
        i64 i = 0
        while (i < n) {
            i64 ones = 0
            i64 j = 0
            while (j < n) {
                i64 v = a[i * n + j]
                if (v != 0 && v != 1) { return 0 }
                if (v == 1) { ones++ }
                j++
            }
            if (ones != 1) { return 0 }
            i++
        }
        i64 cj = 0
        while (cj < n) {
            i64 ones = 0
            i64 ri = 0
            while (ri < n) {
                if (a[ri * n + cj] == 1) { ones++ }
                ri++
            }
            if (ones != 1) { return 0 }
            cj++
        }
        return 1
    """)

    add("mat_sum_abs_i64", "i64", "dyn i64[] a, i64 r, i64 c", """
        if (r <= 0 || c <= 0 || len(a) < r * c) { return 0 }
        i64 total = r * c
        i64 s = 0
        i64 i = 0
        while (i < total) {
            i64 b = a[i]
            if (b < 0) { b = 0 - b }
            s += b
            i++
        }
        return s
    """)

    add("mat_count_odd_i64", "i64", "dyn i64[] a, i64 r, i64 c", """
        if (r <= 0 || c <= 0 || len(a) < r * c) { return 0 }
        i64 total = r * c
        i64 cnt = 0
        i64 i = 0
        while (i < total) {
            if (a[i] % 2 != 0) { cnt++ }
            i++
        }
        return cnt
    """)

    add("mat_negate_copy_i64", "dyn i64[]", "dyn i64[] a, i64 r, i64 c", """
        dyn i64[] out
        if (r <= 0 || c <= 0 || len(a) < r * c) { return out }
        i64 total = r * c
        i64 i = 0
        while (i < total) { push(out, 0 - a[i]); i++ }
        return out
    """)

    add("mat_is_strictly_diagonally_dominant_i64", "i64", "dyn i64[] a, i64 n", """
        if (n <= 0 || len(a) < n * n) { return 0 }
        i64 i = 0
        while (i < n) {
            i64 dg = a[i * n + i]
            if (dg < 0) { dg = 0 - dg }
            i64 off = 0
            i64 j = 0
            while (j < n) {
                if (j != i) {
                    i64 v = a[i * n + j]
                    if (v < 0) { v = 0 - v }
                    off += v
                }
                j++
            }
            if (dg <= off) { return 0 }
            i++
        }
        return 1
    """)

    add("str_longest_common_prefix_many", "str", "dyn str[] a", """
        str r = ""
        if (len(a) == 0) { return r }
        r = a[0]
        i64 i = 1
        while (i < len(a)) { r = str_common_prefix_str(r, a[i]); i++ }
        return r
    """)

    add("str_longest_common_suffix_many", "str", "dyn str[] a", """
        str r = ""
        if (len(a) == 0) { return r }
        r = a[0]
        i64 i = 1
        while (i < len(a)) { r = str_common_suffix_str(r, a[i]); i++ }
        return r
    """)

    add("str_is_identifier_i64", "i64", "str s", """
        i64 n = len(s)
        if (n == 0) { return 0 }
        i32 c0 = s[0]
        i64 ok0 = 0
        if ((c0 >= 65 && c0 <= 90) || (c0 >= 97 && c0 <= 122) || c0 == 95) { ok0 = 1 }
        if (ok0 == 0) { return 0 }
        i64 i = 1
        while (i < n) {
            i32 c = s[i]
            i64 ok = 0
            if ((c >= 65 && c <= 90) || (c >= 97 && c <= 122) || (c >= 48 && c <= 57) || c == 95) { ok = 1 }
            if (ok == 0) { return 0 }
            i++
        }
        return 1
    """)

    add("str_extract_ints_i64", "dyn i64[]", "str s", """
        dyn i64[] out
        i64 n = len(s)
        i64 i = 0
        while (i < n) {
            i32 c = s[i]
            if (c >= 48 && c <= 57) {
                i64 start = i
                i64 v = 0
                while (i < n && s[i] >= 48 && s[i] <= 57) { v = v * 10 + (s[i] - 48); i++ }
                i64 neg = 0
                if (start > 0 && s[start - 1] == 45) { neg = 1 }
                if (neg == 1 && start >= 2 && s[start - 2] >= 48 && s[start - 2] <= 57) { neg = 0 }
                if (neg == 1) { v = 0 - v }
                push(out, v)
            }
            if (c < 48 || c > 57) { i++ }
        }
        return out
    """)

    add("str_sum_ints_i64", "i64", "str s", """
        dyn i64[] v = str_extract_ints_i64(s)
        i64 sum = 0
        i64 i = 0
        while (i < len(v)) { sum += v[i]; i++ }
        return sum
    """)

    add("str_natural_cmp_i64", "i64", "str a, str b", """
        i64 i = 0
        i64 j = 0
        i64 na = len(a)
        i64 nb = len(b)
        while (i < na && j < nb) {
            i32 ca = a[i]
            i32 cb = b[j]
            i64 da = 0
            i64 db = 0
            if (ca >= 48 && ca <= 57) { da = 1 }
            if (cb >= 48 && cb <= 57) { db = 1 }
            if (da == 1 && db == 1) {
                i64 sa = i
                while (i < na && a[i] >= 48 && a[i] <= 57) { i++ }
                i64 sb = j
                while (j < nb && b[j] >= 48 && b[j] <= 57) { j++ }
                i64 qa = sa
                while (qa < i && a[qa] == 48) { qa++ }
                i64 qb = sb
                while (qb < j && b[qb] == 48) { qb++ }
                i64 la = i - qa
                i64 lb = j - qb
                if (la < lb) { return -1 }
                if (la > lb) { return 1 }
                i64 k = 0
                while (k < la) {
                    if (a[qa + k] < b[qb + k]) { return -1 }
                    if (a[qa + k] > b[qb + k]) { return 1 }
                    k++
                }
            }
            if (da == 0 || db == 0) {
                if (ca < cb) { return -1 }
                if (ca > cb) { return 1 }
                i++
                j++
            }
        }
        if (i < na) { return 1 }
        if (j < nb) { return -1 }
        return 0
    """)

    add("str_longest_palindromic_substring_len_i64", "i64", "str s", """
        i64 n = len(s)
        i64 best = 0
        i64 c = 0
        while (c < n) {
            i64 l = c
            i64 r = c
            while (l >= 0 && r < n && s[l] == s[r]) {
                if ((r - l + 1) > best) { best = r - l + 1 }
                l--
                r++
            }
            l = c
            r = c + 1
            while (l >= 0 && r < n && s[l] == s[r]) {
                if ((r - l + 1) > best) { best = r - l + 1 }
                l--
                r++
            }
            c++
        }
        return best
    """)

    add("str_count_distinct_chars_i64", "i64", "str s", """
        i64 n = len(s)
        i64 cnt = 0
        i64 i = 0
        while (i < n) {
            i64 seen = 0
            i64 j = 0
            while (j < i) {
                if (s[j] == s[i]) { seen = 1 }
                j++
            }
            if (seen == 0) { cnt++ }
            i++
        }
        return cnt
    """)

    add("str_first_non_repeated_char_i64", "i64", "str s", """
        i64 n = len(s)
        i64 i = 0
        while (i < n) {
            i64 cnt = 0
            i64 j = 0
            while (j < n) {
                if (s[j] == s[i]) { cnt++ }
                j++
            }
            if (cnt == 1) {
                i64 b = s[i]
                if (b < 0) { b += 256 }
                return b
            }
            i++
        }
        return -1
    """)

    add("i64arr_is_permutation_of_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        if (len(a) != len(b)) { return 0 }
        dyn i64[] sa = i64arr_sorted_copy(a)
        dyn i64[] sb = i64arr_sorted_copy(b)
        i64 i = 0
        while (i < len(sa)) {
            if (sa[i] != sb[i]) { return 0 }
            i++
        }
        return 1
    """)

    add("i64arr_all_distinct_i64", "i64", "dyn i64[] a", """
        i64 i = 0
        while (i < len(a)) {
            i64 j = i + 1
            while (j < len(a)) {
                if (a[j] == a[i]) { return 0 }
                j++
            }
            i++
        }
        return 1
    """)

    add("i64arr_dedupe_sorted_copy_i64", "dyn i64[]", "dyn i64[] a", """
        dyn i64[] out
        dyn i64[] s = i64arr_sorted_copy(a)
        i64 i = 0
        while (i < len(s)) {
            i64 take = 1
            if (len(out) > 0 && s[i] == out[len(out) - 1]) { take = 0 }
            if (take == 1) { push(out, s[i]) }
            i++
        }
        return out
    """)

    add("i64arr_interleave_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        i64 n = len(a)
        if (len(b) > n) { n = len(b) }
        i64 i = 0
        while (i < n) {
            if (i < len(a)) { push(out, a[i]) }
            if (i < len(b)) { push(out, b[i]) }
            i++
        }
        return out
    """)

    add("i64arr_zip_sum_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        i64 n = len(a)
        if (len(b) < n) { n = len(b) }
        i64 i = 0
        while (i < n) { push(out, a[i] + b[i]); i++ }
        return out
    """)

    add("i64arr_zip_product_copy_i64", "dyn i64[]", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] out
        i64 n = len(a)
        if (len(b) < n) { n = len(b) }
        i64 i = 0
        while (i < n) { push(out, a[i] * b[i]); i++ }
        return out
    """)

    add("i64arr_kth_smallest_i64", "i64", "dyn i64[] a, i64 k", """
        if (k < 1 || k > len(a)) { return 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        return s[k - 1]
    """)

    add("i64arr_median2_two_sorted_i64", "i64", "dyn i64[] a, dyn i64[] b", """
        dyn i64[] m
        i64 i = 0
        i64 j = 0
        while (i < len(a) || j < len(b)) {
            i64 take_a = 0
            if (i < len(a) && j >= len(b)) { take_a = 1 }
            if (i < len(a) && j < len(b) && a[i] <= b[j]) { take_a = 1 }
            if (take_a == 1) { push(m, a[i]); i++ }
            if (take_a == 0) { push(m, b[j]); j++ }
        }
        if (len(m) == 0) { return 0 }
        if (len(m) % 2 == 1) { return 2 * m[len(m) / 2] }
        return m[len(m) / 2 - 1] + m[len(m) / 2]
    """)

    add("i64arr_max_gap_sorted_i64", "i64", "dyn i64[] a", """
        if (len(a) < 2) { return 0 }
        dyn i64[] s = i64arr_sorted_copy(a)
        i64 best = 0
        i64 i = 1
        while (i < len(s)) {
            if ((s[i] - s[i - 1]) > best) { best = s[i] - s[i - 1] }
            i++
        }
        return best
    """)

    add("collatz_sequence_i64", "dyn i64[]", "i64 n", """
        dyn i64[] out
        if (n <= 0) { return out }
        i64 x = n
        push(out, x)
        i64 steps = 0
        while (x != 1 && steps < 100000) {
            i64 rem = x % 2
            if (rem == 0) { x = x / 2 }
            if (rem != 0) { x = 3 * x + 1 }
            push(out, x)
            steps++
        }
        return out
    """)

    add("aliquot_sequence_i64", "dyn i64[]", "i64 n, i64 max_steps", """
        dyn i64[] out
        if (n <= 0 || max_steps <= 0) { return out }
        push(out, n)
        i64 cur = n
        i64 steps = 0
        i64 done = 0
        while (steps < max_steps && done == 0) {
            i64 nxt = aliquot_sum_i64(cur)
            if (nxt <= 0) { done = 1 }
            if (done == 0) { push(out, nxt); steps++; cur = nxt }
            if (nxt == 1) { done = 1 }
        }
        return out
    """)

    add("digit_occurrences_upto_i64", "i64", "i64 n, i64 d", """
        if (n < 0 || d < 0 || d > 9) { return 0 }
        i64 cnt = 0
        i64 x = 0
        while (x <= n) {
            if (x == 0 && d == 0) { cnt++ }
            if (x > 0) {
                i64 y = x
                while (y > 0) {
                    if (y % 10 == d) { cnt++ }
                    y = y / 10
                }
            }
            x++
        }
        return cnt
    """)

    add("sum_digit_sums_upto_i64", "i64", "i64 n", """
        if (n < 0) { return 0 }
        i64 s = 0
        i64 x = 0
        while (x <= n) { s += digit_sum_i64(x); x++ }
        return s
    """)

    add("date_is_business_day_iso", "i64", "str s", """
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return 0 }
        i64 r = is_business_day_ymd(p[0], p[1], p[2])
        return r
    """)

    add("date_add_business_days_iso", "str", "str s, i64 n", """
        str bad = ""
        dyn i64[] p = parse_iso_date(s)
        if (len(p) < 3) { return bad }
        dyn i64[] r = add_business_days_ymd(p[0], p[1], p[2], n)
        return format_iso_date(r[0], r[1], r[2])
    """)


useful_family_new()

names = [n for n, _, _ in F]
assert len(names) == len(set(names)), [n for n in names if names.count(n) > 1]

header = """# === runtime/prelude.lang — автоподключаемая стандартная библиотека Vira. ===
# Генерируется tools/gen_prelude.py. Подмешивается драйвером перед исходником
# каждой программы (compile_file), доступна без import. Только чистые функции:
# глобалок нет, коллизий с именами в compiler/*.lang нет (проверено grep-ом).

"""
with open(OUT, "w", encoding="utf-8") as f:
    f.write(header)
    for name, sig, body in F:
        f.write(sig + " {\n" + body + "\n}\n\n")
print(f"generated {OUT.name}: {len(F)} functions")

# --- Библиотеки: раскладка прелюдии по файлам runtime/prelude/<lib>.lang ---
# Драйвер при компиляции подмешивает только используемые функции (ленивая
# прелюдия: manifest.txt + маркеры "#@@fn <name>"), а runtime/prelude.lang выше
# остаётся полной версией (fallback, если библиотек нет, + источник справочника).
LIB_ORDER = ["arr_i64", "arr_i32", "strarr", "mat", "graph", "frac", "icplx",
             "polynomial", "prob", "stats", "utf8", "bytes", "iset", "geom",
             "date", "str", "float", "set", "scalar"]
DATE_EXACT = {
    "is_leap_year", "day_of_year", "format_iso_date", "parse_iso_date",
    "hms_to_seconds_i64", "seconds_to_hms_i64", "str_parse_time_hms",
    "str_is_valid_time_str", "str_format_duration_hms", "str_format_duration_days",
    "str_format_duration", "date_add_months_ymd",
}
GEO_EXCLUDE = {"tri_number_i64"}


def lib_of(name):
    if name.startswith("i64arr_"): return "arr_i64"
    if name.startswith("i32arr_"): return "arr_i32"
    if name.startswith("strarr_"): return "strarr"
    if name.startswith("mat_"): return "mat"
    if name.startswith("graph_"): return "graph"
    if name.startswith("frac_"): return "frac"
    if name.startswith("icplx_"): return "icplx"
    if name.startswith("polynomial_"): return "polynomial"
    if name.startswith("prob_"): return "prob"
    if name.startswith("stats_"): return "stats"
    if name.startswith("utf8_"): return "utf8"
    if name.startswith("bytes_"): return "bytes"
    if name.startswith("iset_"): return "iset"
    if name.startswith(("pt_", "seg_", "tri_", "poly_", "rect_", "circle_", "grid_")) and name not in GEO_EXCLUDE:
        return "geom"
    if name.startswith(("date_", "time_", "days_", "civil_", "weekday_", "ordinal_", "easter_")) or name in DATE_EXACT:
        return "date"
    if name.startswith("str_"): return "str"
    if name.startswith("f_"): return "float"
    if name.startswith("set_"): return "set"
    return "scalar"


LIBDIR = OUT.parent / "prelude"
LIBDIR.mkdir(exist_ok=True)
buckets = {lib: [] for lib in LIB_ORDER}
for _name, _sig, _body in F:
    buckets[lib_of(_name)].append((_name, _sig, _body))
assert sum(len(v) for v in buckets.values()) == len(F)
_manifest = []
for _lib in LIB_ORDER:
    _items = buckets[_lib]
    if not _items:
        continue
    with open(LIBDIR / (_lib + ".lang"), "w", encoding="utf-8") as _f:
        _f.write(f"# Библиотека прелюдии Vira: {_lib} ({len(_items)} функций). Генерируется tools/gen_prelude.py;\n")
        _f.write("# драйвер подмешивает только используемые функции (ленивая прелюдия).\n")
        if _lib == "mat":
            _f.write("#\n# КОНТРАКТ: размеры должны быть согласованы с данными —\n")
            _f.write("#   len(a) == r*c (для *_i64(a, r, c)), len(a) == n*n (для квадратных, *_i64(a, n)).\n")
            _f.write("# На рассогласованных размерах поведение — IndexOutOfBounds (VA414):\n")
            _f.write("# это предусловие вызывающего, проверка не дублируется в каждой функции.\n")
        if _lib == "graph":
            _f.write("#\n# КОНТРАКТ: adj — плоская матрица смежности n x n,\n")
            _f.write("#   len(adj) == n*n, вершины 0..n-1, adj[v*n+w] != 0 <=> ребро v->w.\n")
            _f.write("# На рассогласованных размерах/номерах — IndexOutOfBounds (VA414):\n")
            _f.write("# это предусловие вызывающего, проверка не дублируется в каждой функции.\n")
        _f.write("\n")
        for _name, _sig, _body in _items:
            _actual = _sig.split("(")[0].rsplit(" ", 1)[-1]
            assert _actual == _name, (_name, _actual)
            _f.write(f"#@@fn {_name}\n")
            _f.write(_sig + " {\n" + _body + "\n}\n\n")
    _manifest.append(_lib + ".lang")
    print(f"  lib {_lib}: {len(_items)}")
(LIBDIR / "manifest.txt").write_text("\n".join(_manifest) + "\n", encoding="utf-8")
print(f"generated {len(_manifest)} libraries in runtime/prelude/ (+manifest.txt)")
