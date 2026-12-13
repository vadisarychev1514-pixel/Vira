# Семантика Vira для эталонных моделей: i64-заворачивание, i32, C-подобные div/mod.
# Числа в Vira — i64 с заворачиванием при переполнении (как в gen_prelude.py: S64).


def S64(x: int) -> int:
    """Заворачивание Python-int в i64 (дополнение до двух)."""
    x &= (1 << 64) - 1
    return x - (1 << 64) if x >= (1 << 63) else x


def U64(x: int) -> int:
    return x & ((1 << 64) - 1)


def I32(x: int) -> int:
    x &= (1 << 32) - 1
    return x - (1 << 32) if x >= (1 << 31) else x


def U32(x: int) -> int:
    return x & ((1 << 32) - 1)


class ViraDivZero(ArithmeticError):
    pass


def i64_div(a: int, b: int) -> int:
    """Деление C-стиля (к нулю). Vira бросает DivisionByZero при b==0."""
    if b == 0:
        raise ViraDivZero("DivisionByZero")
    q = abs(a) // abs(b)
    return S64(-q if (a < 0) != (b < 0) else q)


def i64_mod(a: int, b: int) -> int:
    """Остаток C-стиля (знак делимого)."""
    if b == 0:
        raise ViraDivZero("DivisionByZero")
    r = abs(a) % abs(b)
    return S64(-r if a < 0 else r)


def i32_div(a: int, b: int) -> int:
    if b == 0:
        raise ViraDivZero("DivisionByZero")
    q = abs(a) // abs(b)
    return I32(-q if (a < 0) != (b < 0) else q)


def i32_mod(a: int, b: int) -> int:
    if b == 0:
        raise ViraDivZero("DivisionByZero")
    r = abs(a) % abs(b)
    return I32(-r if a < 0 else r)


def shl(a: int, b: int) -> int:
    if b < 0 or b >= 64:
        raise ViraDivZero("ShiftOutOfRange")
    return S64(a << b)


def shr(a: int, b: int) -> int:
    """Логический сдвиг вправо Vira (>> на i64 — арифметический? см. модели)."""
    if b < 0 or b >= 64:
        raise ViraDivZero("ShiftOutOfRange")
    return S64(U64(a) >> b)


def sar(a: int, b: int) -> int:
    """Арифметический сдвиг вправо (знак сохраняется)."""
    if b < 0 or b >= 64:
        raise ViraDivZero("ShiftOutOfRange")
    return a >> b


def vb(a: int) -> int:
    """i1 -> 0/1."""
    return 1 if a else 0


def vb_not(a: int) -> int:
    return 0 if a else 1


def to_bytes(s: str) -> bytes:
    return s.encode("utf-8")


def from_bytes(b: bytes) -> str:
    return b.decode("utf-8", errors="replace")
