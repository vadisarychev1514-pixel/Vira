"""Python-обёртка над скомпилированным модулем Vira (libvira_fast.so)."""

import array
import ctypes
from pathlib import Path

_LIB_PATH = Path(__file__).with_name("libvira_fast.so")
_lib = ctypes.CDLL(str(_LIB_PATH))

_lib.count_primes.argtypes = [ctypes.c_int64]
_lib.count_primes.restype = ctypes.c_int64

_lib.fib_mod.argtypes = [ctypes.c_int64, ctypes.c_int64]
_lib.fib_mod.restype = ctypes.c_int64

_lib.collatz_max_steps.argtypes = [ctypes.c_int64]
_lib.collatz_max_steps.restype = ctypes.c_int64

_lib.sum_i64.argtypes = [ctypes.POINTER(ctypes.c_int64), ctypes.c_int64]
_lib.sum_i64.restype = ctypes.c_int64

_lib.dot_f64.argtypes = [ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_double), ctypes.c_int64]
_lib.dot_f64.restype = ctypes.c_double


def count_primes(n: int) -> int:
    return int(_lib.count_primes(n))


def fib_mod(n: int, mod: int = 1_000_000_007) -> int:
    return int(_lib.fib_mod(n, mod))


def collatz_max_steps(n: int) -> int:
    return int(_lib.collatz_max_steps(n))


def sum_i64(arr: "array.array[int]") -> int:
    ptr = (ctypes.c_int64 * len(arr)).from_buffer(arr)
    return int(_lib.sum_i64(ptr, len(arr)))


def dot_f64(a: "array.array[float]", b: "array.array[float]") -> float:
    n = len(a)
    pa = (ctypes.c_double * n).from_buffer(a)
    pb = (ctypes.c_double * n).from_buffer(b)
    return float(_lib.dot_f64(pa, pb, n))
