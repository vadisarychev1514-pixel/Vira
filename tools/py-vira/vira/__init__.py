"""
vira — нативный сверхбыстрый Python-модуль на языке Vira (LLVM PIC .so).

Возможности:
- Готовые zero-copy функции для массивов i64 / f64 и математики:
  sum_i64, min_i64, max_i64, prefix_sum_i64, reverse_i64, sort_i64,
  sum_f64, dot_f64, mean_f64, variance_f64, saxpy_f64,
  count_primes, fib_mod, collatz_max_steps, gcd
- Прямая компиляция любого Vira-кода из Python:
  mod = vira.compile(code) -> mod.my_fn(...)
- Запуск Vira-скрипта прямо из Python:
  out = vira.run('print(2 + 2)')
"""

from __future__ import annotations

import array
import ctypes
import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable, Optional

__version__ = "0.2.0"
__all__ = [
    "array_i64",
    "array_f64",
    "sum_i64",
    "min_i64",
    "max_i64",
    "prefix_sum_i64",
    "reverse_i64",
    "sort_i64",
    "sum_f64",
    "dot_f64",
    "mean_f64",
    "variance_f64",
    "saxpy_f64",
    "count_primes",
    "fib_mod",
    "collatz_max_steps",
    "gcd",
    "compile",
    "run",
    "find_compiler",
]

_PKG_DIR = Path(__file__).resolve().parent
_CORE_SO = _PKG_DIR / "libvira_core.so"
_CACHE_DIR = Path(tempfile.gettempdir()) / "vira_py_cache"

if not _CORE_SO.is_file():
    raise RuntimeError(
        f"libvira_core.so не найден ({_CORE_SO}). Запустите: bash tools/py-vira/build.sh"
    )

_core = ctypes.CDLL(str(_CORE_SO))

_I64_P = ctypes.POINTER(ctypes.c_int64)
_F64_P = ctypes.POINTER(ctypes.c_double)

_core.v_sum_i64.argtypes = [_I64_P, ctypes.c_int64]
_core.v_sum_i64.restype = ctypes.c_int64

_core.v_min_i64.argtypes = [_I64_P, ctypes.c_int64]
_core.v_min_i64.restype = ctypes.c_int64

_core.v_max_i64.argtypes = [_I64_P, ctypes.c_int64]
_core.v_max_i64.restype = ctypes.c_int64

_core.v_prefix_sum_i64.argtypes = [_I64_P, _I64_P, ctypes.c_int64]
_core.v_prefix_sum_i64.restype = None

_core.v_reverse_i64.argtypes = [_I64_P, ctypes.c_int64]
_core.v_reverse_i64.restype = None

_core.v_sort_i64.argtypes = [_I64_P, ctypes.c_int64]
_core.v_sort_i64.restype = None

_core.v_sum_f64.argtypes = [_F64_P, ctypes.c_int64]
_core.v_sum_f64.restype = ctypes.c_double

_core.v_dot_f64.argtypes = [_F64_P, _F64_P, ctypes.c_int64]
_core.v_dot_f64.restype = ctypes.c_double

_core.v_mean_f64.argtypes = [_F64_P, ctypes.c_int64]
_core.v_mean_f64.restype = ctypes.c_double

_core.v_variance_f64.argtypes = [_F64_P, ctypes.c_int64]
_core.v_variance_f64.restype = ctypes.c_double

_core.v_saxpy_f64.argtypes = [ctypes.c_double, _F64_P, _F64_P, ctypes.c_int64]
_core.v_saxpy_f64.restype = None

_core.v_count_primes.argtypes = [ctypes.c_int64]
_core.v_count_primes.restype = ctypes.c_int64

_core.v_fib_mod.argtypes = [ctypes.c_int64, ctypes.c_int64]
_core.v_fib_mod.restype = ctypes.c_int64

_core.v_collatz_max_steps.argtypes = [ctypes.c_int64]
_core.v_collatz_max_steps.restype = ctypes.c_int64

_core.v_gcd.argtypes = [ctypes.c_int64, ctypes.c_int64]
_core.v_gcd.restype = ctypes.c_int64


def array_i64(values: Iterable[int] = ()) -> array.array:
    """Создаёт непрерывный буфер int64 для zero-copy передачи в Vira."""
    if isinstance(values, array.array) and values.typecode == "q":
        return values
    return array.array("q", values)


def array_f64(values: Iterable[float] = ()) -> array.array:
    """Создаёт непрерывный буфер float64 для zero-copy передачи в Vira."""
    if isinstance(values, array.array) and values.typecode == "d":
        return values
    return array.array("d", values)


def _as_i64_buf(arr):
    if not (isinstance(arr, array.array) and arr.typecode == "q"):
        arr = array.array("q", arr)
    n = len(arr)
    if n == 0:
        return arr, None, 0
    return arr, (ctypes.c_int64 * n).from_buffer(arr), n


def _as_f64_buf(arr):
    if not (isinstance(arr, array.array) and arr.typecode == "d"):
        arr = array.array("d", arr)
    n = len(arr)
    if n == 0:
        return arr, None, 0
    return arr, (ctypes.c_double * n).from_buffer(arr), n


# --- Массивы i64 ---

def sum_i64(arr) -> int:
    _, ptr, n = _as_i64_buf(arr)
    return 0 if n == 0 else int(_core.v_sum_i64(ptr, n))


def min_i64(arr) -> int:
    _, ptr, n = _as_i64_buf(arr)
    if n == 0:
        raise ValueError("min_i64: empty array")
    return int(_core.v_min_i64(ptr, n))


def max_i64(arr) -> int:
    _, ptr, n = _as_i64_buf(arr)
    if n == 0:
        raise ValueError("max_i64: empty array")
    return int(_core.v_max_i64(ptr, n))


def prefix_sum_i64(arr) -> array.array:
    _, ptr, n = _as_i64_buf(arr)
    out = array.array("q", [0]) * n
    if n > 0:
        optr = (ctypes.c_int64 * n).from_buffer(out)
        _core.v_prefix_sum_i64(ptr, optr, n)
    return out


def reverse_i64(arr) -> array.array:
    """Разворачивает массив на месте (если передан array('q') — zero-copy)."""
    buf, ptr, n = _as_i64_buf(arr)
    if n > 1:
        _core.v_reverse_i64(ptr, n)
    return buf


def sort_i64(arr) -> array.array:
    """Сортирует массив на месте (quicksort на LLVM; array('q') — zero-copy)."""
    buf, ptr, n = _as_i64_buf(arr)
    if n > 1:
        _core.v_sort_i64(ptr, n)
    return buf


# --- Массивы f64 ---

def sum_f64(arr) -> float:
    _, ptr, n = _as_f64_buf(arr)
    return 0.0 if n == 0 else float(_core.v_sum_f64(ptr, n))


def dot_f64(a, b) -> float:
    _, pa, na = _as_f64_buf(a)
    _, pb, nb = _as_f64_buf(b)
    if na != nb:
        raise ValueError(f"dot_f64: length mismatch ({na} != {nb})")
    return 0.0 if na == 0 else float(_core.v_dot_f64(pa, pb, na))


def mean_f64(arr) -> float:
    _, ptr, n = _as_f64_buf(arr)
    if n == 0:
        raise ValueError("mean_f64: empty array")
    return float(_core.v_mean_f64(ptr, n))


def variance_f64(arr) -> float:
    _, ptr, n = _as_f64_buf(arr)
    if n <= 1:
        return 0.0
    return float(_core.v_variance_f64(ptr, n))


def saxpy_f64(a: float, x, y) -> array.array:
    """Вычисляет y[i] = a * x[i] + y[i] на месте."""
    _, px, nx = _as_f64_buf(x)
    by, py, ny = _as_f64_buf(y)
    if nx != ny:
        raise ValueError(f"saxpy_f64: length mismatch ({nx} != {ny})")
    if nx > 0:
        _core.v_saxpy_f64(float(a), px, py, nx)
    return by


# --- Математика ---

def count_primes(n: int) -> int:
    return int(_core.v_count_primes(n))


def fib_mod(n: int, mod: int = 1_000_000_007) -> int:
    return int(_core.v_fib_mod(n, mod))


def collatz_max_steps(n: int) -> int:
    return int(_core.v_collatz_max_steps(n))


def gcd(a: int, b: int) -> int:
    return int(_core.v_gcd(a, b))


# --- Компилятор Vira прямо из Python ---

_TY_MAP = {
    "void": None,
    "i1": ctypes.c_bool,
    "bool": ctypes.c_bool,
    "i8": ctypes.c_int8,
    "i16": ctypes.c_int16,
    "i32": ctypes.c_int32,
    "int": ctypes.c_int32,
    "i64": ctypes.c_int64,
    "iint": ctypes.c_int64,
    "u": ctypes.c_uint64,
    "u8": ctypes.c_uint8,
    "u16": ctypes.c_uint16,
    "u32": ctypes.c_uint32,
    "u64": ctypes.c_uint64,
    "float": ctypes.c_float,
    "f32": ctypes.c_float,
    "double": ctypes.c_double,
    "f64": ctypes.c_double,
    "str": ctypes.c_char_p,
    "ptr": ctypes.c_void_p,
    "i64*": _I64_P,
    "double*": _F64_P,
    "f64*": _F64_P,
}

_FN_RE = re.compile(
    r"^\s*(void|i1|bool|i8|i16|i32|int|i64|iint|u|u8|u16|u32|u64|float|f32|double|f64|str|ptr)\s+"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*\{",
    re.MULTILINE,
)


def find_compiler() -> str:
    env = os.environ.get("VIRA_LANG")
    if env and os.path.isfile(env) and os.access(env, os.X_OK):
        return env
    repo_lang = _PKG_DIR.parents[2] / "lang"
    if repo_lang.is_file() and os.access(repo_lang, os.X_OK):
        return str(repo_lang)
    found = shutil.which("vira-run") or shutil.which("lang") or shutil.which("vira")
    if found:
        return found
    raise FileNotFoundError("Vira compiler binary not found. Set VIRA_LANG=/path/to/lang")


class ViraModule:
    """Обёртка над динамически скомпилированной Vira .so библиотекой."""

    def __init__(self, so_path: Path, source: str):
        self._so_path = so_path
        self._lib = ctypes.CDLL(str(so_path))
        self._funcs: dict[str, object] = {}
        for m in _FN_RE.finditer(source):
            rty_s, name, params_s = m.group(1), m.group(2), m.group(3).strip()
            if name == "main" or not hasattr(self._lib, name):
                continue
            fn = getattr(self._lib, name)
            fn.restype = _TY_MAP.get(rty_s)
            argtypes = []
            if params_s:
                for p in params_s.split(","):
                    toks = p.strip().split()
                    if toks:
                        t_tok = toks[0]
                        if t_tok in _TY_MAP and _TY_MAP[t_tok] is not None:
                            argtypes.append(_TY_MAP[t_tok])
                        else:
                            argtypes.append(ctypes.c_int64)
            fn.argtypes = argtypes
            self._funcs[name] = fn
            setattr(self, name, fn)

    def __repr__(self) -> str:
        names = ", ".join(sorted(self._funcs))
        return f"<ViraModule {self._so_path.name} [{names}]>"


def compile(source: str, *, name: Optional[str] = None, release: bool = True) -> ViraModule:
    """Компилирует Vira-код в .so (с кэшированием) и возвращает объект с функциями."""
    lang = find_compiler()
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]
    stem = f"{name or 'mod'}_{digest}"
    so_path = _CACHE_DIR / f"lib{stem}.so"
    if not so_path.is_file():
        src_path = _CACHE_DIR / f"{stem}.va"
        obj_path = _CACHE_DIR / f"{stem}.o"
        full_src = source if re.search(r"\bmain\s*\(", source) else source + "\ni32 main() { return 0 }\n"
        src_path.write_text(full_src, encoding="utf-8")
        cmd = [lang, "build", str(src_path), "--emit-obj"]
        if release:
            cmd.append("--release")
        proc = subprocess.run(cmd, cwd=str(_CACHE_DIR), capture_output=True, text=True)
        if proc.returncode != 0 or not obj_path.is_file():
            raise RuntimeError(f"Vira compile failed:\n{proc.stdout}\n{proc.stderr}")
        link = subprocess.run(
            ["g++", "-shared", "-o", str(so_path), str(obj_path), "-lm"],
            capture_output=True,
            text=True,
        )
        if link.returncode != 0:
            raise RuntimeError(f"Link failed:\n{link.stderr}")
        obj_path.unlink(missing_ok=True)
    return ViraModule(so_path, source)


def run(source: str, *, stdin_data: str = "") -> str:
    """Запускает Vira-код и возвращает stdout."""
    lang = find_compiler()
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".va", dir=str(_CACHE_DIR), delete=False, encoding="utf-8"
    ) as tf:
        tf.write(source)
        src_path = Path(tf.name)
    try:
        proc = subprocess.run(
            [lang, "run", str(src_path)],
            input=stdin_data,
            capture_output=True,
            text=True,
            cwd=str(_CACHE_DIR),
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Vira run failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
        return proc.stdout
    finally:
        src_path.unlink(missing_ok=True)
        src_path.with_suffix("").unlink(missing_ok=True)
