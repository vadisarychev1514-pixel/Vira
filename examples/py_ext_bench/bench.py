"""Честный бенчмарк: чистый Python vs нативный модуль на Vira (LLVM -O3 PIC .so)."""

import array
import time
import vira_fast


def py_count_primes(n: int) -> int:
    if n < 2:
        return 0
    count = 1
    if n >= 3:
        count += 1
    x = 5
    while x <= n:
        is_p = True
        d = 3
        while d * d <= x:
            if x % d == 0:
                is_p = False
                break
            d += 2
        if is_p:
            count += 1
        x += 2
    return count


def py_collatz_max_steps(n: int) -> int:
    best = 0
    for i in range(1, n + 1):
        x = i
        steps = 0
        while x != 1:
            if (x & 1) == 0:
                x >>= 1
            else:
                x = x * 3 + 1
            steps += 1
        if steps > best:
            best = steps
    return best


def py_dot_f64(a, b) -> float:
    s = 0.0
    for i in range(len(a)):
        s += a[i] * b[i]
    return s


def bench(name, py_fn, vira_fn, check=None):
    t0 = time.perf_counter()
    py_res = py_fn()
    t1 = time.perf_counter()
    vi_res = vira_fn()
    t2 = time.perf_counter()

    if check is None:
        assert py_res == vi_res, f"{name}: mismatch {py_res} != {vi_res}"
    else:
        assert check(py_res, vi_res), f"{name}: mismatch {py_res} != {vi_res}"

    py_ms = (t1 - t0) * 1000.0
    vi_ms = (t2 - t1) * 1000.0
    speedup = py_ms / vi_ms if vi_ms > 0 else float("inf")
    print(f"{name:22s} | Python: {py_ms:8.2f} ms | Vira: {vi_ms:6.2f} ms | {speedup:6.1f}x faster")


def main():
    n_primes = 200_000
    n_collatz = 100_000
    n_arr = 2_000_000

    arr_i = array.array("q", range(n_arr))
    a_f = array.array("d", (i * 0.001 for i in range(n_arr)))
    b_f = array.array("d", (1.0 + i * 0.0005 for i in range(n_arr)))

    print("Vira (LLVM PIC .so) vs Pure Python")
    print("-" * 70)
    bench(
        f"count_primes({n_primes})",
        lambda: py_count_primes(n_primes),
        lambda: vira_fast.count_primes(n_primes),
    )
    bench(
        f"collatz_max({n_collatz})",
        lambda: py_collatz_max_steps(n_collatz),
        lambda: vira_fast.collatz_max_steps(n_collatz),
    )
    bench(
        f"sum_i64({n_arr})",
        lambda: sum(arr_i),
        lambda: vira_fast.sum_i64(arr_i),
    )
    bench(
        f"dot_f64({n_arr})",
        lambda: py_dot_f64(a_f, b_f),
        lambda: vira_fast.dot_f64(a_f, b_f),
        check=lambda x, y: abs(x - y) < 1e-3,
    )


if __name__ == "__main__":
    main()
